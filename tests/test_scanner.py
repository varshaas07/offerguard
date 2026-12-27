import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from app.scanner import scan

HEXAWARE = ("talent@careers-hexaware.com",
    "Dear candidate, you have been shortlisted to participate in the Online Technical Test at Hexaware. "
    "Python PyTorch NumPy. Total Questions: 150 MCQs Duration: 60 Minutes.", "Hexaware")

def test_real_hexaware_scam_is_high_risk():
    r = scan(*HEXAWARE)
    assert r.score >= 60, r
    assert any("Look-alike" in x for x in r.reasons)

def test_lookalike_domain():
    assert scan("hr@infosys-careers-india.com","Infosys offer","Infosys").score >= 40

def test_free_email_claiming_company():
    r = scan("recruiter@gmail.com","Google offer, direct selection, send Aadhaar","Google")
    assert r.score >= 60

def test_fee_phrase():
    r = scan("hr@unknowncorp.com","Pay Rs 4,999 training fee to join","")
    assert r.score >= 35 and any("fee" in x.lower() for x in r.reasons)

def test_real_domain_low_score():
    r = scan("talent@hexaware.com",
             "Hexaware assessment invite for the role of AI Engineer, Job ID HEX-1. "
             "40 questions, duration 60 minutes. Deadline 3 January.","Hexaware")
    assert r.score < 30, r

def test_reasons_always_present():
    assert scan("a@b.com","hello","").reasons
