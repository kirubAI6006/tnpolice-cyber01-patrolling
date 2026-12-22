import pytest

from app.services.capture.ssrf import UnsafeURL, assert_public_url
from app.services.extraction.rules import extract
from app.services.reporting.export import safe_cell
from app.services.scoring.engine import assess


def types(text):
    return {(h.type, h.normalised) for h in extract(text)}


def test_extract_core_types():
    t = types("pay to task.pay01@okaxis visit hxxps://evil-site[.]online/x call 98765 43210 mail a.b@x.com t.me/scam_hr")
    assert ("UPI", "task.pay01@okaxis") in t
    assert ("URL", "evil-site.online/x") in t
    assert ("PHONE", "+919876543210") in t
    assert ("EMAIL", "a.b@x.com") in t
    assert ("TELEGRAM", "t.me/scam_hr") in t


def test_spans_trace_to_source():
    text = "website quick-loan-approve.xyz and wa.me/919999988888"
    for h in extract(text):
        assert text[h.start:h.end] == h.raw


def test_no_false_positive_on_plain_text():
    assert extract("I lost money yesterday, please help.") == []


@pytest.mark.parametrize("url", ["http://127.0.0.1/", "http://localhost/", "http://10.0.0.5/",
                                 "http://192.168.1.1/", "http://169.254.169.254/latest", "http://[::1]/",
                                 "http://224.0.0.1/", "file:///etc/passwd", "http://user:p@example.com/",
                                 "http://2130706433/", "http://example.com:8080/"])
def test_ssrf_blocked(url):
    with pytest.raises(UnsafeURL):
        assert_public_url(url, resolve=False)


def test_ssrf_public_ok():
    assert assert_public_url("https://example.com/a", resolve=False)


def test_scoring_not_assessed_when_no_applicable():
    r = assess("PAYMENT", {})
    assert r["level"] == "NOT_ASSESSED" and r["percentage"] is None


def test_scoring_formula():
    r = assess("PAYMENT", {"PAY-01": {"status": "OBSERVED"}, "PAY-02": {"status": "NOT_ESTABLISHED"}})
    # 8*1.2 / (8*1.2 + 7*1.0)
    assert r["percentage"] == round(9.6 / 16.6 * 100, 2)
    assert r["level"] == "HIGH" and r["triggered_count"] == 1 and r["applicable_count"] == 2


def test_formula_injection_guard():
    assert safe_cell("=HYPERLINK(1)") == "'=HYPERLINK(1)"
    assert safe_cell("normal") == "normal"
