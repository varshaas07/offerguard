"""OfferGuard API + web UI. Run: uvicorn app.main:app --reload"""
import pathlib
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from .scanner import scan
from .ml import ml_score, combine
from .domain_checks import check_domain

app = FastAPI(title="OfferGuard", description="Explainable fake offer-letter scanner")
STATIC = pathlib.Path(__file__).parent / "static"

class ScanRequest(BaseModel):
    sender_email: str = ""
    company: str = ""
    text: str = ""
    check_domain_live: bool = False

@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/scan")
def scan_offer(req: ScanRequest):
    r = scan(req.sender_email, req.text, req.company)
    ml = ml_score(req.text)
    combined = combine(r.score, ml)
    verdict = ("High risk — likely scam" if combined >= 60 else
               "Suspicious — verify before replying" if combined >= 30 else
               "No strong scam signals found")
    out = {"score": combined, "rule_score": r.score, "verdict": verdict,
           "reasons": r.reasons, "ml": ml,
           "note": "A low score is not a guarantee. Always verify on the official careers page."}
    if req.check_domain_live:
        domain = req.sender_email.rsplit("@", 1)[-1] if "@" in req.sender_email else ""
        out["domain_checks"] = check_domain(domain)
    return out
