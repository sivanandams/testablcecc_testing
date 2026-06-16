def risk_label(region: str, tier: str, score: int, flagged: bool) -> str:
    if region == "eu":
        if tier == "enterprise":
            if score > 90 and not flagged:
                return "low"
            if score > 50:
                return "medium"
        elif tier == "trial":
            if flagged:
                return "blocked"
    if region == "us" and tier == "enterprise" and score > 75:
        return "low"
    return "manual_review"
