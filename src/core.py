"""Core logic for free-contest-trial-boundary. Pure functions, no I/O."""


def evaluate_entry(entry, trial):
    """Classify one contest entry against the free-only trial boundaries."""
    name = entry.get("name", "")
    if float(entry.get("entry_fee", 0)) > 0:
        return {"name": name, "verdict": "blocked_paid_entry",
                "reasons": ["Entry fee is above zero; the trial is free-only."]}
    if entry.get("requires_social_post"):
        return {"name": name, "verdict": "blocked_social_post",
                "reasons": ["Entry requires a social post, which the trial forbids."]}
    if entry.get("requires_recruiting"):
        return {"name": name, "verdict": "blocked_recruiting",
                "reasons": ["Entry requires recruiting others, which the trial forbids."]}
    date = entry.get("date", "")
    if date < trial["start_date"] or date > trial["review_date"]:
        return {"name": name, "verdict": "outside_trial_window",
                "reasons": ["Entry date is outside the trial window."]}
    return {"name": name, "verdict": "allowed_free",
            "reasons": ["Free entry inside the trial window, no strings attached."]}


def summarize_trial(entries, trial, today, profit):
    """Aggregate entries plus the reporting and keep/drop rules."""
    evaluated = [evaluate_entry(e, trial) for e in entries]
    counts = {}
    for ev in evaluated:
        counts[ev["verdict"]] = counts.get(ev["verdict"], 0) + 1
    allowed = counts.get("allowed_free", 0)
    blocked = sum(v for k, v in counts.items() if k.startswith("blocked_"))
    reporting = "report_now" if profit > 0 else "silent_until_review"
    if today >= trial["review_date"]:
        review = "decision_due"
        recommendation = "keep_candidate" if profit > 0 else "drop_candidate"
    else:
        review = "in_trial"
        recommendation = "keep_running"
    return {
        "counts": counts,
        "allowed": allowed,
        "blocked": blocked,
        "entries": evaluated,
        "reporting": reporting,
        "review": review,
        "recommendation": recommendation,
    }
