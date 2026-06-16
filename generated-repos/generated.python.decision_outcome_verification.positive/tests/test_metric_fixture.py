from metric_fixture import *


def test_metric_fixture_smoke_path():
    public_names = [name for name in globals() if not name.startswith("_")]
    assert public_names
