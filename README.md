# OfferGuard 🛡️ — Fake Offer-Letter Scanner

**Simple words:** a student pastes a suspicious job offer or assessment email.
OfferGuard gives a **risk score (0–100) with exact reasons** — like
"look-alike domain: careers-hexaware.com is not hexaware.com" or
"asks for a training fee — real companies never charge you to join".
No black box: every point is explained.

Built after a real scam email (Hexaware impersonation, Dec 2026:
`talent@careers-hexaware.com`, 150 MCQs in 60 minutes, no role or job ID).
That case is a permanent test — it scores **65/100, high risk**.

## How it works

1. **Explainable rules** (`app/scanner.py`)
   - Look-alike domain vs 40 known companies (edit distance + name-in-domain)
   - Generic pattern: `careers-<company>.com` / `<company>-jobs.com` etc.
   - Subdomain trick: `infosys.com.evil-example.net`
   - Free email (Gmail/Yahoo/…) claiming to be a company
   - Scam phrases: training/registration/security fee, payment amounts,
     no-interview selection, urgency, Aadhaar/PAN/bank/OTP requests,
     WhatsApp/Telegram-only, unrealistic pay
   - Assessment red flags: unrealistic questions-per-minute,
     no role title / job ID / deadline
2. **ML supporting signal** (`app/ml.py`, `evals/train_ml.py`)
   TF-IDF (1–2 grams) + Logistic Regression. Exported to JSON, inference is
   pure Python and shows top phrases. It can only **add up to +20** to the
   rule score — it can never hide a rule signal.
3. **Domain checks, optional/live** (`app/domain_checks.py`)
   SPF, DMARC, DKIM common selectors, domain age via RDAP.
   Fails gracefully to `unknown` — never fakes a result.

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload   # http://127.0.0.1:8000
```

API:

```bash
curl -X POST localhost:8000/scan -H 'Content-Type: application/json' -d '{
  "sender_email": "talent@careers-hexaware.com", "company": "Hexaware",
  "text": "Shortlisted for Online Technical Test. 150 MCQs, 60 Minutes."}'
```

Tests and evals:

```bash
.venv/bin/python -m pytest tests/ -q     # 11 tests
.venv/bin/python -m evals.run_evals      # rule evals
.venv/bin/python -m evals.train_ml       # retrain ML (synthetic corpus)
```

## Measured results (actual runs, 27 Dec 2026)

| Check | Result |
|---|---|
| Unit/API/ML tests | **11/11 passed** |
| Rule evals, 56 labelled cases (28 scam / 28 real, threshold ≥60) | Accuracy **0.946**, Precision **1.000**, Recall **0.893**, F1 **0.943** (TP 25, FP 0, TN 28, FN 3) |
| Real Hexaware scam email | **65/100 high risk** (look-alike domain, 24 sec/question, no role/job ID/deadline) |
| ML test split (synthetic corpus, 560 docs, 140 test) | Accuracy 1.000, F1 1.000 — see limits |
| Live server check | `/health` ok, UI HTTP 200, Hexaware scan high-risk, real Razorpay-style offer 0/100 |

The 3 missed scams (false negatives) are polite, fee-free emails from
unknown-company domains with plausible wording — rules alone cannot catch
those; that is exactly what domain-age/community reports (next phases) are for.

## Honest limits

- **Eval cases are hand-written** (plus 1 real scam). 0.946 is not field accuracy.
- **ML corpus is synthetic templates** generated in `evals/train_ml.py`.
  Perfect test score means the pipeline separates those templates — nothing more.
  Real labelled scam/real emails are needed before claiming ML accuracy.
- Known-company list is 40 companies; unknown companies get generic checks only.
- Domain checks are **live-network dependent and were not verified end-to-end**
  in the build sandbox (DNS/RDAP blocked there; code returned `unknown`
  gracefully for both a scam and a real domain). Verify on a normal network.
- A low score means "no known scam signals" — **never** "guaranteed real".
  Always verify on the company's official careers page. Never pay to join.

## Structure

```
app/            scanner.py (rules) · companies.py · ml.py · domain_checks.py
                main.py (FastAPI) · static/index.html (web UI)
data/           eval_cases.json (56 labelled cases)
evals/          run_evals.py · train_ml.py (synthetic corpus + training)
models/         ml_model.json (exported TF-IDF + Logistic Regression)
tests/          test_scanner.py · test_api.py · test_ml.py
```

## Roadmap

- Phase 2: verify SPF/DKIM/DMARC + domain age on live network, score them
- Phase 3: train ML on real labelled emails, report honest metrics
- Phase 4: community scam-domain reports (report once, warn everyone)
- RAG assistant over cybercrime advisories, with citations

Report job scams in India: cybercrime.gov.in / helpline 1930.
