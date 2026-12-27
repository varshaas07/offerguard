"""Phase 2 domain checks: SPF / DMARC / DKIM (common selectors) + domain age (RDAP).

Live-network dependent. Every check fails gracefully to status="unknown"
with the error noted - results are never faked. A missing SPF/DMARC record
is a weak signal on its own; many legitimate small domains lack them.
"""
import json, urllib.request, datetime

def _txt(name):
    import dns.resolver
    answers = dns.resolver.resolve(name, "TXT", lifetime=5)
    return ["".join(p.decode() if isinstance(p, bytes) else str(p) for p in r.strings) for r in answers]

def check_domain(domain: str) -> dict:
    domain = (domain or "").strip().lower().lstrip("@")
    out = {"domain": domain, "spf": "unknown", "dmarc": "unknown",
           "dkim_common_selectors": "unknown", "domain_age_days": None, "notes": []}
    if not domain or "." not in domain:
        out["notes"].append("No valid domain to check.")
        return out
    try:
        txts = _txt(domain)
        out["spf"] = "present" if any(t.lower().startswith("v=spf1") for t in txts) else "missing"
    except Exception as e:
        out["notes"].append(f"SPF lookup failed: {type(e).__name__}")
    try:
        txts = _txt(f"_dmarc.{domain}")
        out["dmarc"] = "present" if any("v=dmarc1" in t.lower() for t in txts) else "missing"
    except Exception as e:
        out["notes"].append(f"DMARC lookup failed: {type(e).__name__}")
    found = []
    for sel in ("google", "default", "selector1", "selector2", "k1", "mail"):
        try:
            if any("v=dkim1" in t.lower() or "p=" in t.lower() for t in _txt(f"{sel}._domainkey.{domain}")):
                found.append(sel)
        except Exception:
            pass
    out["dkim_common_selectors"] = found if found else "none of the common selectors found (may use a custom selector)"
    try:
        req = urllib.request.Request(f"https://rdap.org/domain/{domain}",
                                     headers={"Accept": "application/json", "User-Agent": "OfferGuard/1.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.loads(r.read())
        for ev in data.get("events", []):
            if ev.get("eventAction") == "registration":
                reg = datetime.datetime.fromisoformat(ev["eventDate"].replace("Z", "+00:00"))
                out["domain_age_days"] = (datetime.datetime.now(datetime.timezone.utc) - reg).days
    except Exception as e:
        out["notes"].append(f"RDAP/domain-age lookup failed: {type(e).__name__}")
    return out
