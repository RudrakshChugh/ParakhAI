from backend.app.failures import append_failure


def test_failure_registry_writes_header_and_row(tmp_path):
    path = tmp_path / "failure_registry.csv"
    append_failure({"failure_id":"f1","case_id":"case_001","failure_category":"leakage","severity":"high"}, path)
    text = path.read_text(encoding="utf-8")
    assert "failure_id" in text
    assert "leakage" in text
