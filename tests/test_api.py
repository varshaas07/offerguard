import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_scan_hexaware_scam():
    d = client.post("/scan", json={
        "sender_email": "talent@careers-hexaware.com", "company": "Hexaware",
        "text": "Shortlisted for Online Technical Test at Hexaware. 150 MCQs Duration: 60 Minutes."}).json()
    assert d["score"] >= 60 and d["reasons"]

def test_scan_real_offer_low():
    d = client.post("/scan", json={
        "sender_email": "careers@razorpay.com", "company": "Razorpay",
        "text": "Following your interview rounds, offer for the role of ML Engineer, Job ID RZ-1, review on our portal."}).json()
    assert d["score"] < 30
