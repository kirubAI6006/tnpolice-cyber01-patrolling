"""Passive website evidence capture worker (Phase 5).
Mandatory safety rules:
- Never enters credentials, personal data, OTPs, or payment details.
- Never submits forms or clicks login/payment/submit buttons.
- Never bypasses CAPTCHA, auth walls, or bot protection.
- SSRF-checks initial URL and every redirect hop.
- Disabled offline unless EXTERNAL_NETWORK_ENABLED=true and Playwright installed.
"""
import hashlib, os, uuid
from urllib.parse import urlsplit

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import CaptureRedirect, EvidenceFile, PaymentFinding, WebsiteCapture
from app.services.capture.ssrf import UnsafeURL, assert_public_url
from app.services.payment.extractor import extract_payment_findings

WORKER_VERSION = "passive-playwright-1.0"
MAX_TEXT_BYTES = 100_000
BLOCK_CUES = {
    "CAPTCHA_OR_BOT_PROTECTION": ("captcha", "verify you are human", "cloudflare", "turnstile", "hcaptcha"),
    "LOGIN_REQUIRED": ("sign in to continue", "login required", "log in to your account"),
    "ACCESS_DENIED": ("access denied", "403 forbidden", "request blocked"),
}


def detect_block_code(http_status: int | None, text: str) -> str | None:
    if http_status in (401,):
        return "LOGIN_REQUIRED"
    if http_status in (403,):
        return "ACCESS_DENIED"
    if http_status in (404, 410):
        return "PAGE_UNAVAILABLE"
    low = (text or "").lower()[:5000]
    for code, cues in BLOCK_CUES.items():
        if any(c in low for c in cues):
            return code
    return None


def execute_capture(db: Session, capture_id: str) -> WebsiteCapture:
    cap = db.get(WebsiteCapture, capture_id)
    if not cap:
        raise ValueError("capture not found")
    s = get_settings()
    cap.worker_version = WORKER_VERSION
    if not s.external_network:
        cap.status, cap.failure_code = "FAILED", "NOT_RUN_OFFLINE"
        db.commit()
        return cap
    try:
        assert_public_url(cap.requested_url, resolve=True)
    except UnsafeURL:
        cap.status, cap.failure_code = "FAILED", "ACCESS_DENIED"
        db.commit()
        return cap

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        cap.status, cap.failure_code = "FAILED", "SOURCE_UNAVAILABLE"
        db.commit()
        return cap

    redirects: list[tuple[str, int | None]] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-gpu"])
            ctx = browser.new_context(java_script_enabled=True, accept_downloads=False,
                                      viewport={"width": 1280, "height": 800})
            page = ctx.new_page()

            def _route(route):
                try:
                    assert_public_url(route.request.url, resolve=True)
                except UnsafeURL:
                    route.abort("blockedbyclient")
                    return
                route.continue_()

            page.route("**/*", _route)
            page.on("response", lambda r: redirects.append((r.url, r.status)) if r.request.is_navigation_request() else None)
            resp = page.goto(cap.requested_url, wait_until="domcontentloaded", timeout=15_000)
            cap.final_url = page.url
            cap.http_status = resp.status if resp else None
            cap.title = (page.title() or "")[:500]
            vis = (page.inner_text("body") or "")[:MAX_TEXT_BYTES]
            cap.visible_text = vis
            cap.text_sha256 = hashlib.sha256(vis.encode()).hexdigest()

            shot = page.screenshot(full_page=False, type="png")
            shot_sha = hashlib.sha256(shot).hexdigest()
            store = s.data_dir / "evidence" / "screenshots"
            store.mkdir(parents=True, exist_ok=True)
            path = store / f"{uuid.uuid4()}.png"
            path.write_bytes(shot)
            os.chmod(path, 0o444)
            ev = EvidenceFile(kind="screenshot", original_name=f"{urlsplit(cap.requested_url).hostname}.png",
                              stored_path=str(path), size_bytes=len(shot), mime="image/png",
                              sha256=shot_sha, created_by=cap.requested_by)
            db.add(ev)
            db.flush()
            cap.screenshot_file_id, cap.screenshot_sha256 = ev.id, shot_sha
            browser.close()

        for seq, (u, st) in enumerate(redirects, start=1):
            db.add(CaptureRedirect(capture_id=cap.id, seq=seq, url=u[:2000], status=st))
        for pf in extract_payment_findings(cap.visible_text or ""):
            db.add(PaymentFinding(capture_id=cap.id, method=pf["method"], value=pf["value"], context=pf["context"]))

        blk = detect_block_code(cap.http_status, cap.visible_text or "")
        cap.status = "FAILED" if blk else "DONE"
        cap.failure_code = blk
    except Exception:
        cap.status, cap.failure_code = "FAILED", "TIMEOUT"
    db.commit()
    return cap
