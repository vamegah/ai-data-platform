import math
import socket
import struct
from dataclasses import dataclass
from enum import StrEnum
from typing import BinaryIO, Protocol, runtime_checkable

_CHUNK_SIZE = 64 * 1024
_MAX_RESPONSE_BYTES = 4096


class ScanStatus(StrEnum):
    CLEAN = "clean"
    INFECTED = "infected"


class ScannerUnavailableError(RuntimeError):
    pass


class ScannerProtocolError(RuntimeError):
    pass


@runtime_checkable
class MalwareScanner(Protocol):
    """A clean verdict requires consuming the complete input stream."""

    def scan(self, stream: BinaryIO) -> ScanStatus: ...


@dataclass(frozen=True, slots=True)
class ClamAVScanner:
    host: str
    port: int
    timeout_seconds: float

    def __post_init__(self) -> None:
        if not self.host.strip():
            raise ValueError("ClamAV host must not be empty")
        if not 1 <= self.port <= 65535:
            raise ValueError("ClamAV port must be between 1 and 65535")
        if not math.isfinite(self.timeout_seconds) or self.timeout_seconds <= 0:
            raise ValueError("ClamAV timeout must be a positive finite number")

    def scan(self, stream: BinaryIO) -> ScanStatus:
        connection = self._connect()
        with connection:
            self._send(connection, b"zINSTREAM\x00")
            while chunk := stream.read(_CHUNK_SIZE):
                if not isinstance(chunk, bytes):
                    raise TypeError("ClamAV input stream must return bytes")
                if len(chunk) > _CHUNK_SIZE:
                    raise ValueError("ClamAV input stream exceeded the requested read size")
                self._send(connection, struct.pack("!I", len(chunk)))
                self._send(connection, chunk)

            self._send(connection, b"\x00\x00\x00\x00")
            return self._read_result(connection)

    def _connect(self) -> socket.socket:
        try:
            connection = socket.create_connection(
                (self.host, self.port),
                timeout=self.timeout_seconds,
            )
            return connection
        except OSError as exc:
            raise ScannerUnavailableError("Unable to connect to the ClamAV scanner") from exc

    @staticmethod
    def _send(connection: socket.socket, payload: bytes) -> None:
        try:
            connection.sendall(payload)
        except OSError as exc:
            raise ScannerUnavailableError("ClamAV scanner connection failed") from exc

    @staticmethod
    def _read_result(connection: socket.socket) -> ScanStatus:
        response = bytearray()
        while len(response) <= _MAX_RESPONSE_BYTES:
            try:
                chunk = connection.recv(min(1024, _MAX_RESPONSE_BYTES + 1 - len(response)))
            except OSError as exc:
                raise ScannerUnavailableError("ClamAV scanner connection failed") from exc
            if not chunk:
                raise ScannerProtocolError("ClamAV scanner closed without a result")
            response.extend(chunk)
            if b"\x00" not in response:
                continue

            message = bytes(response).partition(b"\x00")[0]
            result = message.decode("ascii", errors="replace")
            if result == "stream: OK":
                return ScanStatus.CLEAN
            if result.startswith("stream: ") and result.endswith(" FOUND"):
                return ScanStatus.INFECTED
            raise ScannerProtocolError("ClamAV scanner returned an invalid result")

        raise ScannerProtocolError("ClamAV scanner response exceeded the size limit")
