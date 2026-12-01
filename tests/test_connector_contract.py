from collections.abc import Iterator
from io import BytesIO

import pytest

from universal_ai_data_transformer.connectors import SourceConnector, SourceObject


class FixtureUploadConnector:
    source_type = "upload"

    def iter_objects(self, configuration: dict[str, bytes]) -> Iterator[SourceObject]:
        for filename, contents in configuration.items():
            yield SourceObject(
                source_key=filename,
                filename=filename,
                media_type="application/octet-stream",
                size_bytes=len(contents),
                open_stream=lambda contents=contents: BytesIO(contents),
            )


def assert_connector_contract(
    connector: SourceConnector[dict[str, bytes]],
    configuration: dict[str, bytes],
) -> None:
    assert connector.source_type
    for source_object in connector.iter_objects(configuration):
        assert source_object.source_key
        assert source_object.filename
        assert source_object.media_type
        assert source_object.size_bytes >= 0

        with source_object.open_stream() as stream:
            contents = stream.read()
        assert isinstance(contents, bytes)
        assert len(contents) == source_object.size_bytes

        with source_object.open_stream() as stream:
            assert stream.read() == contents


def test_upload_connector_satisfies_read_only_streaming_contract() -> None:
    connector = FixtureUploadConnector()
    configuration = {"customers.csv": b"id,name\n1,Ada\n"}

    assert_connector_contract(connector, configuration)


def test_source_object_rejects_invalid_metadata() -> None:
    with pytest.raises(ValueError):
        SourceObject(
            source_key="source-1",
            filename="customers.csv",
            media_type="text/csv",
            size_bytes=-1,
            open_stream=lambda: BytesIO(b"x"),
        )
