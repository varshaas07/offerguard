"""OfferGuard core scanner — explainable rules, no black box.

Every point in the score comes with a human-readable reason.
A low score means "no known scam signals", never "guaranteed real".
"""
import re
from dataclasses import dataclass, field
from .companies import KNOWN_COMPANIES, FREE_EMAIL

SCAM_PHRASES = [
    (r"(training|registration|security|processing|onboarding|refundable)\s+(fee|deposit|charge|amount)", 35, "Asks you to pay a fee/deposit — genuine employers do not charge candidates to join."),
    (r"pay\s+(rs\.?|inr|₹)?\s*[\d,]+", 30, "Asks for a payment amount."),
    (r"(immediate joining|join immediately|offer expires today|respond within \d+ hours|limited seats)", 15, "Creates artificial urgency to stop you verifying."),
    (r"(no interview|without interview|direct selection|selected without)", 25, "Claims selection without an interview."),
    (r"(send|share).{0,30}(aadhaar|pan card|bank account|otp|password)", 25, "Asks for sensitive ID/banking details early."),
    (r"(whatsapp|telegram)\s+(only|us|me|on)", 10, "Pushes communication to WhatsApp/Telegram only."),
    (r"(work from home).{0,40}(earn|salary).{0,20}(lakh|lakhs)", 15, "Unrealistically high pay promise for vague work."),
]

def levenshtein(a, b):
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, dp[0] = dp[0], i
        for j, cb in enumerate(b, 1):
            cur = dp[j]
            dp[j] = min(dp[j] + 1, dp[j-1] + 1, prev + (ca != cb))
            prev = cur
    return dp[-1]

@dataclass
class Result:
    score: int
    verdict: str
    reasons: list = field(default_factory=list)

def scan(sender_email: str, text: str, claimed_company: str = "") -> Result:
    score, reasons = 0, []
    domain = sender_email.rsplit("@", 1)[-1].strip().lower() if "@" in sender_email else ""
    body = (text or "").lower()
    claimed = (claimed_company or "").strip().lower()

    # Infer claimed company from text if not given
    if not claimed:
        for name in KNOWN_COMPANIES:
            if name in body:
                claimed = name
                break

    if domain in FREE_EMAIL and claimed:
        score += 30
        reasons.append(f"Sender uses free email ({domain}) while claiming to be {claimed.title()} — real recruiters use company domains.")
    elif domain in FREE_EMAIL:
        score += 15
        reasons.append(f"Sender uses free email ({domain}), not a company domain.")

    if claimed and claimed in KNOWN_COMPANIES and domain and domain not in FREE_EMAIL:
        real = KNOWN_COMPANIES[claimed]
        if domain == real or domain.endswith("." + real):
            reasons.append(f"Sender domain matches {claimed.title()}'s real domain ({real}).")
            score -= 10
        else:
            root = domain.split(".")[0]
            dist = levenshtein(root, claimed)
            if dist <= 2 or claimed in root or root in claimed:
                score += 40
                reasons.append(f"Look-alike domain: {domain} is not {claimed.title()}'s real domain ({real}).")
            else:
                score += 20
                reasons.append(f"Sender domain {domain} does not match {claimed.title()}'s real domain ({real}).")

    # Subdomain trick: real domain appears but is not the ending
    # e.g. hr@infosys.com.evil-example.net (real: infosys.com)
    if claimed and claimed in KNOWN_COMPANIES and domain:
        real = KNOWN_COMPANIES[claimed]
        if (real + ".") in domain and domain != real and not domain.endswith("." + real):
            score += 30
            reasons.append(f"Subdomain trick: {domain} contains {real} but does not end with it — the real owner is the ending domain.")

    # Generic look-alike pattern: careers-<company>.com / <company>-careers.com etc.
    root = domain.split(".")[0] if domain else ""
    if root and domain not in FREE_EMAIL:
        m = re.match(r"(careers|jobs|hr|recruitment|talent)[-_](.+)", root) or re.match(r"(.+)[-_](careers|jobs|hr|recruitment|talent|india)", root)
        if m:
            guess = m.group(2) if m.group(1) in ("careers","jobs","hr","recruitment","talent") else m.group(1)
            real = KNOWN_COMPANIES.get(guess)
            if real and domain != real and not domain.endswith("." + real):
                if not any("Look-alike" in r for r in reasons):
                    score += 40
                    reasons.append(f"Look-alike domain: {domain} mimics {guess.title()} but real mail comes from @{real} (careers.{real} would be a subdomain; careers-{guess}.com is a different domain anyone can register).")
            elif not real and claimed and guess == claimed:
                score += 30
                reasons.append(f"Suspicious domain pattern: {domain} adds a careers/jobs prefix to the company name — verify the real domain on the official careers page.")

    # Assessment-invite red flags (real case: Hexaware, 27 Dec 2026)
    if re.search(r"(online technical test|assessment|shortlisted)", body):
        q = re.search(r"(\d+)\s*(mcqs|questions)", body)
        d = re.search(r"(\d+)\s*minutes", body)
        if q and d and int(q.group(1)) / max(int(d.group(1)),1) >= 2:
            score += 15
            reasons.append(f"Unrealistic test design: {q.group(1)} questions in {d.group(1)} minutes ({int(d.group(1))*60//int(q.group(1))} seconds each).")
        if not re.search(r"(job id|requisition|application id|role|position|deadline|last date|by \d)", body):
            score += 10
            reasons.append("No role title, job ID, application reference or deadline — real assessment invites include these.")

    for pattern, points, why in SCAM_PHRASES:
        if re.search(pattern, body):
            score += points
            reasons.append(why)

    score = max(0, min(100, score))
    verdict = "High risk — likely scam" if score >= 60 else "Suspicious — verify before replying" if score >= 30 else "No strong scam signals found"
    if not reasons:
        reasons.append("No known scam patterns matched. Still verify on the company's official careers page.")
    return Result(score, verdict, reasons)

if __name__ == "__main__":  # pragma: no cover
    demo = scan("hr@infosys-careers-india.com",
                "Congratulations! You are selected without interview at Infosys. Pay Rs 4,999 training fee for immediate joining. WhatsApp us only.",
                "Infosys")
    print(demo.score, demo.verdict)
    for r in demo.reasons:
        print("-", r)
