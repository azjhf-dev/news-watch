"""Rules-based triage: classify an item into domains + action tags. Pure functions."""
import triage_rules as R


def classify(title, summary="", source=""):
    text = (" %s %s " % (title, source)).lower()  # domain: title only (summaries are noisy)
    full = (" %s %s %s " % (title, summary, source)).lower()
    has_ctx = any(k in text for k in R.CONTEXT)
    def hits(c):
        return sum(1 for k in c["keywords"] if k in text and (k not in R.WEAK or has_ctx))
    domains = [d for d, c in R.DOMAINS.items() if hits(c) >= R.MIN_DOMAIN_HITS]
    if not domains:
        return [], []
    actions = [a for a, c in R.ACTIONS.items() if c["keywords"] and any(k in full for k in c["keywords"])]
    # a bare-hype claim with no other evidence still gets "debunk"; keep the list short and ordered
    order = list(R.ACTIONS)
    actions = sorted(set(actions), key=order.index) or ["read"]
    return domains, actions


if __name__ == "__main__":
    import sys
    print(classify(" ".join(sys.argv[1:])))
