from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import BinaryIO, Final, Protocol, TypeVar

CONNECTOR_SDK_VERSION: Final = "1.0"
ConfigT = TypeVar("ConfigT", contravariant=True)
StreamFactory = Callable[[], AbstractContextManager[BinaryIO]]


@dataclass(frozen=True, slots=True)
class SourceObject:
    source_key: str
    filename: str
    media_type: str
    size_bytes: int
    open_stream: StreamFactory

    def __post_init__(self) -> None:
        if not self.source_key.strip():
            raise ValueError("Source object key must not be empty")
        if not self.filename.strip():
            raise ValueError("Source object filename must not be empty")
        if not self.media_type.strip():
            raise ValueError("Source object media type must not be empty")
        if self.size_bytes < 0:
            raise ValueError("Source object size must not be negative")


class SourceConnector(Protocol[ConfigT]):
    @property
    def source_type(self) -> str: ...

    def iter_objects(self, configuration: ConfigT) -> Iterator[SourceObject]: ...
