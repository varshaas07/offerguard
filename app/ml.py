"""ML layer: TF-IDF + Logistic Regression, exported to JSON at train time.

Inference is pure Python (no sklearn needed at runtime) so every
contribution can be shown: top phrases pushing toward scam/real.
Trained on a SYNTHETIC corpus (see evals/train_ml.py) - treat the
probability as a supporting signal, never proof.
"""
import json, math, pathlib, re
MODEL_PATH = pathlib.Path(__file__).resolve().parent.parent / "models" / "ml_model.json"
_model = None

def _load():
    global _model
    if _model is None and MODEL_PATH.exists():
        _model = json.loads(MODEL_PATH.read_text())
    return _model

def ml_score(text: str):
    """Return dict(probability, top_scam_phrases, top_real_phrases) or None if untrained."""
    m = _load()
    if not m:
        return None
    tokens = re.findall(r"[a-z][a-z0-9]+", (text or "").lower())
    grams = tokens + [f"{a} {b}" for a, b in zip(tokens, tokens[1:])]
    vocab, idf, coef = m["vocab"], m["idf"], m["coef"]
    counts = {}
    for g in grams:
        if g in vocab:
            counts[g] = counts.get(g, 0) + 1
    vec, contribs = {}, []
    for g, c in counts.items():
        i = vocab[g]
        v = (1 + math.log(c)) * idf[i]  # sublinear tf, matches training
        vec[g] = v
        contribs.append((g, v * coef[i]))
    norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
    logit = m["intercept"] + sum(c for _, c in contribs) / norm
    prob = 1 / (1 + math.exp(-logit))
    contribs.sort(key=lambda x: x[1], reverse=True)
    return {
        "probability": round(prob, 3),
        "top_scam_phrases": [g for g, c in contribs if c > 0][:5],
        "top_real_phrases": [g for g, c in reversed(contribs) if c < 0][:5],
        "trained_on": m.get("trained_on", "synthetic corpus"),
    }

def combine(rule_score: int, ml) -> int:
    """Explainable combination: ML can only add up to +20, never hide rule signals."""
    if not ml:
        return rule_score
    bonus = round(20 * ml["probability"]) if ml["probability"] >= 0.5 else 0
    return min(100, rule_score + bonus)
