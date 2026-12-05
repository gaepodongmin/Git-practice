from generate_report import build_report


def test_report_created(tmp_path, sample_csv):
    index = build_report(sample_csv, tmp_path / "site")
    assert index.exists()
    assert index.name == "index.html"


def test_report_shows_revenue(tmp_path, sample_csv):
    index = build_report(sample_csv, tmp_path / "site")
    html = index.read_text(encoding="utf-8")
    assert "<h1>OrderLab Report</h1>" in html
    assert "Revenue: 35,000 KRW" in html


def test_report_from_sample_data(tmp_path):
    # regression: the deployed report must match the committed sample data
    index = build_report("data/sample_orders.csv", tmp_path / "site")
    assert "Revenue: 108,000 KRW" in index.read_text(encoding="utf-8")
