import socket
import struct
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from io import BytesIO

import pytest

from universal_ai_data_transformer.ingestion import (
    ClamAVScanner,
    MalwareScanner,
    ScannerProtocolError,
    ScannerUnavailableError,
    ScanStatus,
)


@contextmanager
def fake_clamd(response: bytes) -> Iterator[tuple[int, bytearray]]:
    received = bytearray()
    errors: list[Exception] = []
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(3)
        port = listener.getsockname()[1]

        def serve() -> None:
            try:
                with listener.accept()[0] as connection:
                    command = bytearray()
                    while not command.endswith(b"\x00"):
                        byte = connection.recv(1)
                        if not byte:
                            raise ConnectionError("Client closed before completing the command")
                        command.extend(byte)
                    assert command == b"zINSTREAM\x00"

                    while True:
                        chunk_size = struct.unpack("!I", _receive_exact(connection, 4))[0]
                        if chunk_size == 0:
                            break
                        received.extend(_receive_exact(connection, chunk_size))
                    connection.sendall(response)
            except Exception as exc:
                errors.append(exc)

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        try:
            yield port, received
        finally:
            thread.join(timeout=3)
            assert not thread.is_alive()
            assert not errors


def _receive_exact(connection: socket.socket, size: int) -> bytes:
    result = bytearray()
    while len(result) < size:
        chunk = connection.recv(size - len(result))
        if not chunk:
            raise ConnectionError("Client closed before completing the request")
        result.extend(chunk)
    return bytes(result)


@pytest.mark.parametrize(
    ("response", "expected_status"),
    [
        (b"stream: OK\x00", ScanStatus.CLEAN),
        (b"stream: Eicar-Signature FOUND\x00", ScanStatus.INFECTED),
    ],
)
def test_scanner_streams_content_and_returns_verdict(
    response: bytes,
    expected_status: ScanStatus,
) -> None:
    content = b"x" * (64 * 1024 + 5)
    with fake_clamd(response) as (port, received):
        scanner = ClamAVScanner("127.0.0.1", port, timeout_seconds=1)
        assert isinstance(scanner, MalwareScanner)
        result = scanner.scan(BytesIO(content))

    assert result is expected_status
    assert received == content


@pytest.mark.parametrize(
    "response",
    [
        b"stream: ERROR\x00",
        b"x" * 4097,
    ],
)
def test_scanner_rejects_invalid_responses(response: bytes) -> None:
    with fake_clamd(response) as (port, _):
        scanner = ClamAVScanner("127.0.0.1", port, timeout_seconds=1)
        with pytest.raises(ScannerProtocolError):
            scanner.scan(BytesIO(b"content"))


def test_scanner_fails_closed_when_unavailable() -> None:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]

    scanner = ClamAVScanner("127.0.0.1", port, timeout_seconds=1)
    with pytest.raises(ScannerUnavailableError):
        scanner.scan(BytesIO(b"content"))


@pytest.mark.parametrize(
    ("host", "port", "timeout"),
    [
        (" ", 3310, 1),
        ("127.0.0.1", 0, 1),
        ("127.0.0.1", 3310, 0),
        ("127.0.0.1", 3310, float("inf")),
    ],
)
def test_scanner_rejects_invalid_configuration(
    host: str,
    port: int,
    timeout: float,
) -> None:
    with pytest.raises(ValueError):
        ClamAVScanner(host, port, timeout)
