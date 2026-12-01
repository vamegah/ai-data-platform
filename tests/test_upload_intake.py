from collections.abc import Iterator
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
from typing import BinaryIO
from uuid import uuid4

import pytest

from universal_ai_data_transformer.connectors import SourceObject
from universal_ai_data_transformer.ingestion import (
    QuarantineReason,
    ScannerProtocolError,
    ScannerUnavailableError,
    ScanStatus,
    UploadIntake,
    UploadRejectedError,
    UploadStatus,
)


class FakeScanner:
    def __init__(
        self,
        verdict: ScanStatus | Exception,
        events: list[str] | None = None,
    ) -> None:
        self.verdict = verdict
        self.scanned_bytes: bytes | None = None
        self.events = events if events is not None else []

    def scan(self, stream: BinaryIO) -> ScanStatus:
        self.events.append("scan")
        self.scanned_bytes = stream.read()
        if isinstance(self.verdict, Exception):
            raise self.verdict
        return self.verdict


class PartialScanner:
    def scan(self, stream: BinaryIO) -> ScanStatus:
        stream.read(1)
        return ScanStatus.CLEAN


class FakeObjectStore:
    def __init__(self, events: list[str] | None = None) -> None:
        self.raw_objects: list[tuple[str, bytes, str, int]] = []
        self.quarantined_objects: list[
            tuple[str, bytes, str, int, QuarantineReason]
        ] = []
        self.events = events if events is not None else []

    def store_raw(
        self,
        object_key: str,
        stream: BinaryIO,
        *,
        checksum_sha256: str,
        size_bytes: int,
    ) -> str:
        self.events.append("raw")
        self.raw_objects.append(
            (object_key, stream.read(), checksum_sha256, size_bytes),
        )
        return f"s3://raw/{object_key}"

    def store_quarantine(
        self,
        object_key: str,
        stream: BinaryIO,
        *,
        checksum_sha256: str,
        size_bytes: int,
        reason: QuarantineReason,
    ) -> str:
        self.events.append("quarantine")
        self.quarantined_objects.append(
            (object_key, stream.read(), checksum_sha256, size_bytes, reason),
        )
        return f"s3://quarantine/{object_key}"


@contextmanager
def source_stream(contents: bytes) -> Iterator[BytesIO]:
    with BytesIO(contents) as stream:
        yield stream


def make_source_object(contents: bytes) -> SourceObject:
    return SourceObject(
        source_key="untrusted/source-key",
        filename="../../customer-data.csv",
        media_type="text/csv",
        size_bytes=len(contents),
        open_stream=lambda: source_stream(contents),
    )


def test_clean_upload_is_scanned_hashed_and_stored_under_generated_key() -> None:
    contents = b"customer_id,name\n1,Ada\n"
    events: list[str] = []
    scanner = FakeScanner(ScanStatus.CLEAN, events)
    store = FakeObjectStore(events)
    intake = UploadIntake(scanner, store, max_upload_size_bytes=1024)
    source_id = uuid4()

    result = intake.accept("tenant/acme", source_id, make_source_object(contents))

    assert result.status is UploadStatus.STORED
    assert events == ["scan", "raw"]
    assert result.checksum_sha256 == sha256(contents).hexdigest()
    assert result.size_bytes == len(contents)
    assert scanner.scanned_bytes == contents
    assert len(store.raw_objects) == 1
    object_key, stored_bytes, checksum, size = store.raw_objects[0]
    tenant_key = sha256(b"tenant/acme").hexdigest()
    assert object_key.startswith(f"raw/{tenant_key}/{source_id}/")
    assert "customer-data.csv" not in object_key
    assert "tenant/acme" not in object_key
    assert stored_bytes == contents
    assert checksum == result.checksum_sha256
    assert size == result.size_bytes
    assert store.quarantined_objects == []


def test_infected_upload_is_quarantined_and_never_written_to_raw() -> None:
    contents = b"infected test content"
    events: list[str] = []
    scanner = FakeScanner(ScanStatus.INFECTED, events)
    store = FakeObjectStore(events)
    intake = UploadIntake(scanner, store, max_upload_size_bytes=1024)
    source_id = uuid4()

    result = intake.accept("tenant-a", source_id, make_source_object(contents))

    assert result.status is UploadStatus.QUARANTINED
    assert events == ["scan", "quarantine"]
    assert store.raw_objects == []
    assert len(store.quarantined_objects) == 1
    object_key, quarantined_bytes, checksum, size, reason = store.quarantined_objects[0]
    tenant_key = sha256(b"tenant-a").hexdigest()
    assert object_key.startswith(f"quarantine/{tenant_key}/{source_id}/")
    assert quarantined_bytes == contents
    assert checksum == sha256(contents).hexdigest()
    assert size == len(contents)
    assert reason is QuarantineReason.MALWARE_DETECTED


@pytest.mark.parametrize(
    ("scanner", "contents", "declared_size", "limit", "expected_error"),
    [
        (
            FakeScanner(ScannerUnavailableError("scanner unavailable")),
            b"file bytes",
            10,
            100,
            ScannerUnavailableError,
        ),
        (
            FakeScanner(ScanStatus.CLEAN),
            b"file bytes",
            10,
            4,
            UploadRejectedError,
        ),
        (
            FakeScanner(ScanStatus.CLEAN),
            b"actual bytes",
            1,
            100,
            UploadRejectedError,
        ),
    ],
)
def test_rejected_uploads_do_not_reach_object_storage(
    scanner: FakeScanner,
    contents: bytes,
    declared_size: int,
    limit: int,
    expected_error: type[Exception],
) -> None:
    store = FakeObjectStore()
    intake = UploadIntake(scanner, store, max_upload_size_bytes=limit)
    source_object = SourceObject(
        source_key="source-key",
        filename="file.csv",
        media_type="text/csv",
        size_bytes=declared_size,
        open_stream=lambda: source_stream(contents),
    )

    with pytest.raises(expected_error):
        intake.accept("tenant-a", uuid4(), source_object)

    assert store.raw_objects == []
    assert store.quarantined_objects == []
    if isinstance(scanner.verdict, ScannerUnavailableError):
        assert scanner.scanned_bytes == contents
    else:
        assert scanner.scanned_bytes is None


def test_upload_requires_tenant_context() -> None:
    scanner = FakeScanner(ScanStatus.CLEAN)
    store = FakeObjectStore()
    intake = UploadIntake(scanner, store, max_upload_size_bytes=1024)

    with pytest.raises(ValueError, match="Tenant ID"):
        intake.accept(" ", uuid4(), make_source_object(b"content"))

    assert scanner.scanned_bytes is None
    assert store.raw_objects == []
    assert store.quarantined_objects == []


def test_upload_limit_must_be_positive() -> None:
    with pytest.raises(ValueError, match="Maximum upload size"):
        UploadIntake(FakeScanner(ScanStatus.CLEAN), FakeObjectStore(), max_upload_size_bytes=0)


def test_clean_verdict_requires_scanner_to_consume_all_bytes() -> None:
    store = FakeObjectStore()
    intake = UploadIntake(PartialScanner(), store, max_upload_size_bytes=1024)

    with pytest.raises(ScannerProtocolError, match="complete upload"):
        intake.accept("tenant-a", uuid4(), make_source_object(b"more than one byte"))

    assert store.raw_objects == []
    assert store.quarantined_objects == []
