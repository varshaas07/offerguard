"""Train TF-IDF + Logistic Regression on a SYNTHETIC corpus.

The corpus is generated from templates below (transparent, in-repo).
Metrics therefore show the pipeline works and separates these templates -
they are NOT real-world accuracy. Real labelled data is the next step.
Exports models/ml_model.json (vocab/idf/coef) for pure-Python inference.
Usage: python -m evals.train_ml
"""
import json, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

COMPANIES = ["Infosys","TCS","Wipro","Google","Amazon","Hexaware","Flipkart","Razorpay","Accenture","Microsoft"]
ROLES = ["ML Engineer","Data Scientist","Software Engineer","AI Engineer","Analyst","Developer"]
SCAM_T = [
    "Congratulations you are selected without interview at {c}. Pay Rs {n} training fee for immediate joining.",
    "Dear candidate direct selection at {c}. Pay security deposit of {n} today offer expires today.",
    "{c} offer letter. Send Aadhaar and bank account details and pay registration fee {n}.",
    "Work from home at {c} earn {n} lakhs monthly. WhatsApp only to confirm your seat limited seats.",
    "You have been shortlisted for online technical test at {c}. 150 questions 60 minutes start now.",
    "{c} urgent hiring no interview required. Pay processing charge {n} respond within 2 hours.",
    "Selected candidate pay onboarding fee {n} for laptop and training at {c}. Telegram us only.",
    "{c} offer confirmed without any interview. Share PAN card OTP and pay refundable amount {n}.",
]
REAL_T = [
    "Hi following your interview rounds we are pleased to share your offer from {c} for the role of {r}. Job ID {n}. Please review on our official portal.",
    "Dear candidate your {c} assessment invite for the position of {r} is scheduled. 40 questions duration 60 minutes deadline Friday requisition {n}.",
    "{c} interview update for the role of {r}. Your recruiter will share next steps application ID {n}.",
    "Thank you for applying to {c}. Your application for {r} moved to the next stage. No fee is ever charged.",
    "{c} offer letter for the position of {r} is available on the official careers portal after your interviews.",
    "Reminder: {c} technical assessment for {r}, 35 questions in 75 minutes, last date to complete is Monday, job ID {n}.",
]
def corpus(seed=42, per_template=40):
    rng = random.Random(seed); rows=[]
    for t in SCAM_T:
        for _ in range(per_template):
            rows.append((t.format(c=rng.choice(COMPANIES), r=rng.choice(ROLES), n=rng.choice([1999,2999,4999,7500,10000,2,3])), 1))
    for t in REAL_T:
        for _ in range(per_template):
            rows.append((t.format(c=rng.choice(COMPANIES), r=rng.choice(ROLES), n=rng.randint(100,9999)), 0))
    rng.shuffle(rows); return rows

def main():
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
    rows = corpus(); X=[r[0] for r in rows]; y=[r[1] for r in rows]
    Xtr,Xte,ytr,yte = train_test_split(X,y,test_size=0.25,random_state=42,stratify=y)
    vec = TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True, lowercase=True)
    clf = LogisticRegression(max_iter=1000)
    clf.fit(vec.fit_transform(Xtr), ytr)
    pred = clf.predict(vec.transform(Xte))
    acc, f1 = accuracy_score(yte,pred), f1_score(yte,pred)
    cm = confusion_matrix(yte,pred).tolist()
    print(f"Synthetic corpus: {len(rows)} docs ({sum(y)} scam / {len(y)-sum(y)} real), train {len(Xtr)} / test {len(Xte)}")
    print(f"Test accuracy {acc:.3f}  F1 {f1:.3f}  confusion [[TN,FP],[FN,TP]] = {cm}")
    print("WARNING: synthetic template data - pipeline check only, not real-world accuracy.")
    # refit on all data for the shipped model, export JSON
    vec2 = TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True, lowercase=True)
    clf2 = LogisticRegression(max_iter=1000).fit(vec2.fit_transform(X), y)
    model = {"vocab": {k:int(v) for k,v in vec2.vocabulary_.items()},
             "idf": [float(x) for x in vec2.idf_],
             "coef": [float(x) for x in clf2.coef_[0]],
             "intercept": float(clf2.intercept_[0]),
             "trained_on": f"synthetic template corpus, {len(rows)} docs (see evals/train_ml.py)",
             "synthetic_test_accuracy": round(float(acc),3), "synthetic_test_f1": round(float(f1),3)}
    out = pathlib.Path(__file__).parent.parent/"models/ml_model.json"
    out.write_text(json.dumps(model))
    pairs = sorted(zip(vec2.get_feature_names_out(), clf2.coef_[0]), key=lambda p:p[1], reverse=True)
    print("Top scam phrases:", [p[0] for p in pairs[:8]])
    print("Top real phrases:", [p[0] for p in pairs[-8:]])
    print(f"Exported {out} ({out.stat().st_size//1024} KB)")
if __name__=="__main__":
    main()
