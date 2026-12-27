import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from app.ml import ml_score, combine

def test_ml_scores_scam_text_higher():
    scam = ml_score("Selected without interview pay training fee immediate joining whatsapp only")
    real = ml_score("Following your interview rounds offer for the role of ML Engineer job ID review on official portal")
    assert scam and real
    assert scam["probability"] > real["probability"]

def test_combine_never_lowers_rule_score():
    assert combine(65, {"probability": 0.1}) == 65
    assert combine(65, {"probability": 0.9}) == 83
    assert combine(95, {"probability": 1.0}) == 100
