#!/usr/bin/env python3
"""Generate deterministic 150-row synthetic TN NCRP dataset (CSV + XLSX). SYNTHETIC DEMO ONLY."""
import csv
from datetime import date, timedelta
from pathlib import Path
import random

from openpyxl import Workbook

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "demo"
HEADERS = ["Acknowledgement No", "Complaint Date", "Category", "District", "Crime Additional Information", "Suspect Details"]

DISTRICTS = [
    "Chennai", "Coimbatore", "Madurai", "Trichy", "Salem", "Tirunelveli",
    "Erode", "Vellore", "Tiruppur", "Thanjavur", "Kanchipuram", "Chengalpattu",
]

# Shared fraud rings so repeat indicators and correlations appear realistically
RINGS = [
    ("Online Financial Fraud", "Part-time job task scam. Joined Telegram t.me/{tg} and registered on {url}. Paid Rs {amt} to UPI {upi} to unlock daily tasks.",
     ["dailytaskearn_hr", "taskvip_tn01", "likeearn_desk"],
     ["hxxps://dailytask-earn[.]online/register", "https://task-bonus-vip.top/join", "hxxps://daily-like-pay[.]site/login"],
     ["task.pay01@okaxis", "task.pay02@ybl", "vip.unlock@paytm"],
     ["Mobile 98765 43210", "+91 98401 11223", "WhatsApp wa.me/919876543210"]),
    ("Online Financial Fraud", "Investment group on WhatsApp {wa} promised double returns in IPO trading app. Website {url}. Sent USDT to {wallet}.",
     ["chat.whatsapp.com/AbCdEfGhIjKlMn", "chat.whatsapp.com/XyZaBcDeFgHiJkL123"],
     ["https://stockpro-trading.top/app", "hxxps://ipo-profit-max[.]vip/trade", "https://bullrun-india.online/login"],
     ["0x52908400098527886E0F7030069857D2E4169EE7", "bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq"],
     ["support email: help@stockpro-trading.top", "advisor@ipo-profit-max.vip"]),
    ("Online Financial Fraud", "Electricity bill disconnect SMS. Indha link click pannen {url} asked card details and OTP. Lost Rs {amt}.",
     ["tnebillpay-update.in/pay", "tneb-bill(dot)online/quickpay", "hxxp[:]//eb-disconnect[.]site/pay"],
     ["Called from +91 98765 00011", "SMS from +91 90031 44556", "Helpline 09876543211"]),
    ("Online Financial Fraud", "Instant loan app approval fee. Website {url} said instant credit 2 lakh, pay processing fee to {upi}. Romba pressure kuduthanga, phone la mirattinanga.",
     ["quick-loan-approve.xyz", "fast-credit-tn.site", "easy-emi-now.shop"],
     ["rewards.claim@ybl", "loan.fee09@okhdfcbank", "credit.desk@icici"],
     ["Instagram instagram.com/quickloan_offers", "Facebook facebook.com/fastloan.tn.help", "Mobile 88776 65544"]),
    ("Online Financial Fraud", "Bank KYC update message. Opened {url} and entered login password and OTP. Rs {amt} debited.",
     ["sbi-kyc-verfy.com", "sbi-kyc-update.in", "hdfc-pan-verify.online"],
     ["support@sbi-kyc-update.in", "Called from +91 77665 54433", "Telegram id: @bank_kyc_desk"]),
    ("Online Financial Fraud", "Fake customer care number {phone} found on {url} for refund. Asked to pay verification Rs {amt} via {upi}.",
     ["98402 33445", "+91 81234 56789", "+44 7911 123456"],
     ["https://refund-portal.co.in/claim", "courier-helpdesk.info", "airlines-refund-desk.site"],
     ["refund.verify@ybl", "helpdesk.pay@okaxis"]),
    ("Cyber Crime - E-Commerce", "Ordered discounted electronics on {url}, paid Rs {amt} via {upi}. No delivery received and page stopped responding.",
     ["mega-deals-mart.shop", "festival-sale-tn.club", "factory-direct-deals.online"],
     ["merchant.pay@icici", "deals.store@paytm"],
     ["Instagram instagram.com/gold_offers_tn", "support@mega-deals-mart.shop"]),
    ("Online Gambling / Betting", "Betting and rummy app promoted on {social}. Deposited Rs {amt} via {url} and UPI {upi}, withdrawal blocked.",
     ["facebook.com/win.big.rummy.tn", "instagram.com/cricket_bet_vip", "t.me/satta_king_tips"],
     ["https://royal-bet365.vip/deposit", "rummy-cash-win.club"],
     ["bet.deposit@ybl", "win.cash@okaxis"]),
]


def build_rows(total_valid: int = 140) -> list[list[str]]:
    rng = random.Random(20261221)
    start = date(2026, 9, 1)
    rows: list[list[str]] = []

    for i in range(1, total_valid + 1):
        ack = f"SYN-TN-2026-{i:04d}"
        dt = (start + timedelta(days=rng.randint(0, 105))).isoformat()
        dist = rng.choice(DISTRICTS)
        amt = rng.choice([2500, 5000, 12400, 18500, 25000, 48000, 75000, 125000, 240000])
        kind = i % len(RINGS)
        r = RINGS[kind]

        if kind == 0:
            cat, tmpl, tgs, urls, upis, sups = r
            narr = tmpl.format(tg=rng.choice(tgs), url=rng.choice(urls), amt=amt, upi=rng.choice(upis))
            sup = rng.choice(sups)
        elif kind == 1:
            cat, tmpl, was, urls, wallets, sups = r
            narr = tmpl.format(wa=rng.choice(was), url=rng.choice(urls), wallet=rng.choice(wallets))
            sup = rng.choice(sups)
        elif kind == 2:
            cat, tmpl, urls, sups = r
            narr = tmpl.format(url=rng.choice(urls), amt=amt)
            sup = rng.choice(sups)
        elif kind == 3:
            cat, tmpl, urls, upis, sups = r
            narr = tmpl.format(url=rng.choice(urls), upi=rng.choice(upis))
            sup = rng.choice(sups)
        elif kind == 4:
            cat, tmpl, urls, sups = r
            narr = tmpl.format(url=rng.choice(urls), amt=amt)
            sup = rng.choice(sups)
        elif kind == 5:
            cat, tmpl, phones, urls, upis = r
            ph = rng.choice(phones)
            narr = tmpl.format(phone=ph, url=rng.choice(urls), amt=amt, upi=rng.choice(upis))
            sup = f"Caller {ph}"
        elif kind == 6:
            cat, tmpl, urls, upis, sups = r
            narr = tmpl.format(url=rng.choice(urls), amt=amt, upi=rng.choice(upis))
            sup = rng.choice(sups)
        else:
            cat, tmpl, socials, urls, upis = r
            soc = rng.choice(socials)
            narr = tmpl.format(social=soc, amt=amt, url=rng.choice(urls), upi=rng.choice(upis))
            sup = soc
        rows.append([ack, dt, cat, dist, narr, sup])

    # Add 6 exact duplicate rows (to exercise duplicate detection)
    for idx in (0, 5, 12, 24, 41, 77):
        rows.append(list(rows[idx]))

    # Add 4 rejected rows (missing narrative & suspect details / empty)
    rows.append(["SYN-TN-2026-ERR1", "2026-11-15", "Other", "Chennai", "", ""])
    rows.append(["SYN-TN-2026-ERR2", "2026-11-16", "Other", "Madurai", "", ""])
    rows.append(["", "", "", "", "", ""])
    rows.append(["SYN-TN-2026-ERR4", "2026-11-17", "Other", "Salem", "   ", "   "])
    return rows


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = build_rows(140)
    csv_path = OUT_DIR / "ncrp_synthetic_150.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(HEADERS)
        w.writerows(rows)

    xlsx_path = OUT_DIR / "ncrp_synthetic_150.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "NCRP_Synthetic_Demo"
    ws.append(HEADERS)
    for r in rows:
        ws.append(r)
    wb.save(xlsx_path)
    print(f"Generated {len(rows)} rows -> {csv_path.name} and {xlsx_path.name}")


if __name__ == "__main__":
    main()
