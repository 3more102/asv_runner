import pickle

import pytest

from asv_runner.setup_cache import _setup_cache


@pytest.mark.parametrize("existing", [False, True])
def test_unpickleable_cache_preserves_destination(tmp_path, monkeypatch, existing):
    suite = tmp_path / "benchmarks"
    suite.mkdir()
    (suite / "__init__.py").write_text("")
    (suite / "bench.py").write_text(
        "def setup_cache():\n    return {'value': lambda: 7}\n"
        "def track_value(cache):\n    return cache['value']\n"
    )
    monkeypatch.chdir(tmp_path)
    cache = tmp_path / "cache.pickle"
    saved = pickle.dumps({"previous": 123})
    if existing:
        cache.write_bytes(saved)
    with pytest.raises((AttributeError, pickle.PicklingError)):
        _setup_cache((str(suite), "bench.track_value", "{}"))
    if existing:
        assert cache.read_bytes() == saved
    else:
        assert not cache.exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == (
        ["benchmarks", "cache.pickle"] if existing else ["benchmarks"]
    )
