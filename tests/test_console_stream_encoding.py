import io

import pytest

from asv_runner.console import color_print


@pytest.mark.parametrize("encoding", ["ascii", "latin-1", "cp1252"])
def test_fallback_respects_stream_encoding(encoding):
    raw = io.BytesIO()
    with io.TextIOWrapper(raw, encoding=encoding) as stream:
        color_print("μ·±漢", "green", file=stream)
        stream.flush()
        expected = "u-~漢\n".encode(encoding, errors="replace")
        assert raw.getvalue() == expected


def test_utf8_preserves_characters():
    raw = io.BytesIO()
    with io.TextIOWrapper(raw, encoding="utf-8") as stream:
        color_print("μ·±漢", "green", file=stream)
        stream.flush()
        assert raw.getvalue() == "μ·±漢\n".encode()
