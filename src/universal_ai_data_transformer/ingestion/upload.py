import hashlib
import tempfile
from dataclasses import dataclass
from enum import StrEnum
from typing import BinaryIO, Protocol
from uuid import UUID, uuid4

from universal_ai_data_transformer.connectors import SourceObject
from universal_ai_data_transformer.ingestion.antivirus import (
    MalwareScanner,
    ScannerProtocolError,
    ScanStatus,
)

_CHUNK_SIZE = 64 * 1024
_SPOOL_MEMORY_LIMIT = 1024 * 1024


class UploadRejectedError(ValueError):
    pass


class UploadStatus(StrEnum):
    STORED = "stored"
    QUARANTINED = "quarantined"


class QuarantineReason(StrEnum):
    MALWARE_DETECTED = "malware_detected"


class SourceObjectStore(Protocol):
    """Raw keys are write-once; quarantine objects are stored outside the raw namespace."""

    def store_raw(
        self,
        object_key: str,
        stream: BinaryIO,
        *,
        checksum_sha256: str,
        size_bytes: int,
    ) -> str: ...

    def store_quarantine(
        self,
        object_key: str,
        stream: BinaryIO,
        *,
        checksum_sha256: str,
        size_bytes: int,
        reason: QuarantineReason,
    ) -> str: ...


@dataclass(frozen=True, slots=True)
class UploadResult:
    object_id: UUID
    status: UploadStatus
    checksum_sha256: str
    size_bytes: int
    storage_uri: str


class UploadIntake:
    """Scan and stage one object after the caller authorizes its tenant and source."""

    def __init__(
        self,
        scanner: MalwareScanner,
        object_store: SourceObjectStore,
        *,
        max_upload_size_bytes: int,
    ) -> None:
        if max_upload_size_bytes < 1:
            raise ValueError("Maximum upload size must be positive")
        self._scanner = scanner
        self._object_store = object_store
        self._max_upload_size_bytes = max_upload_size_bytes

    def accept(
        self,
        tenant_id: str,
        source_id: UUID,
        source_object: SourceObject,
    ) -> UploadResult:
        if not tenant_id.strip():
            raise ValueError("Tenant ID must not be empty")

        object_id = uuid4()
        checksum = hashlib.sha256()
        size_bytes = 0

        with tempfile.SpooledTemporaryFile(
            max_size=_SPOOL_MEMORY_LIMIT,
            mode="w+b",
        ) as staged_content:
            with source_object.open_stream() as input_stream:
                while chunk := input_stream.read(_CHUNK_SIZE):
                    if not isinstance(chunk, bytes):
                        raise TypeError("Source stream must return bytes")
                    size_bytes += len(chunk)
                    if size_bytes > self._max_upload_size_bytes:
                        raise UploadRejectedError("Upload exceeds the configured size limit")
                    checksum.update(chunk)
                    staged_content.write(chunk)

            if size_bytes != source_object.size_bytes:
                raise UploadRejectedError("Uploaded size does not match the declared source size")

            checksum_hex = checksum.hexdigest()
            staged_content.seek(0)
            verdict = self._scanner.scan(staged_content)
            if verdict is ScanStatus.CLEAN and staged_content.tell() != size_bytes:
                raise ScannerProtocolError("Scanner did not consume the complete upload")
            staged_content.seek(0)

            tenant_path = hashlib.sha256(tenant_id.encode("utf-8")).hexdigest()
            if verdict is ScanStatus.INFECTED:
                storage_uri = self._object_store.store_quarantine(
                    f"quarantine/{tenant_path}/{source_id}/{object_id}",
                    staged_content,
                    checksum_sha256=checksum_hex,
                    size_bytes=size_bytes,
                    reason=QuarantineReason.MALWARE_DETECTED,
                )
                status = UploadStatus.QUARANTINED
            elif verdict is ScanStatus.CLEAN:
                storage_uri = self._object_store.store_raw(
                    f"raw/{tenant_path}/{source_id}/{object_id}",
                    staged_content,
                    checksum_sha256=checksum_hex,
                    size_bytes=size_bytes,
                )
                status = UploadStatus.STORED
            else:
                raise RuntimeError("Scanner returned an unsupported verdict")

            if not storage_uri:
                raise RuntimeError("Object store returned an empty storage URI")

        return UploadResult(
            object_id=object_id,
            status=status,
            checksum_sha256=checksum_hex,
            size_bytes=size_bytes,
            storage_uri=storage_uri,
        )
