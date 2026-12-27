"""Run rule-scanner evals on data/eval_cases.json. Usage: python -m evals.run_evals"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from app.scanner import scan

def main():
    cases = json.loads((pathlib.Path(__file__).parent.parent / "data/eval_cases.json").read_text())
    tp=fp=tn=fn=0; errors=[]
    for c in cases:
        r = scan(c["sender"], c["text"], c["company"])
        pred_high = r.score >= 60
        actual = c["label"] == "scam"
        if pred_high and actual: tp+=1
        elif pred_high and not actual: fp+=1; errors.append(("FP",c,r.score))
        elif not pred_high and actual: fn+=1; errors.append(("FN",c,r.score))
        else: tn+=1
    n=len(cases); acc=(tp+tn)/n
    prec=tp/(tp+fp) if tp+fp else 0; rec=tp/(tp+fn) if tp+fn else 0
    f1=2*prec*rec/(prec+rec) if prec+rec else 0
    print(f"Cases: {n} ({tp+fn} scam, {tn+fp} real)  threshold: score>=60 = high risk")
    print(f"Accuracy {acc:.3f}  Precision {prec:.3f}  Recall {rec:.3f}  F1 {f1:.3f}")
    print(f"TP {tp}  FP {fp}  TN {tn}  FN {fn}")
    for kind,c,score in errors:
        print(f"{kind} score={score} {c['sender']} label={c['label']}: {c['text'][:90]}")
    print("Note: hand-written cases incl. 1 real scam (Hexaware, 27 Dec 2026). Not a field accuracy claim.")
    return acc
if __name__=="__main__":
    main()
