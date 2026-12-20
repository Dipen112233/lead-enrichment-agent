from urllib.parse import urlparse


def format_company_name(domain: str) -> str:
    base = domain.replace("www.", "").split(".")[0]
    return base.replace("-", " ").title()


def format_page_label(url: str) -> str:
    path = urlparse(url).path.strip("/")
    if not path:
        return "Homepage"
    last_part = path.split("/")[-1]
    return last_part.replace("-", " ").replace("_", " ").title()


def save_text_report(results: list[dict], filename: str = "report.txt") -> None:
    lines = ["Company Research and Intelligence Report", ""]
    summary_rows = []

    for index, item in enumerate(results, start=1):
        domain = item.get("domain", "Unknown")
        name = format_company_name(domain)
        status = item.get("status", "failed")
        pages = item.get("pages_visited", [])
        intel = item.get("intelligence")

        lines.append(f"{index}. {name}")
        lines.append(f"Website: https://{domain}")

        if status == "success" and intel:
            lines.append("Research Status: Successfully completed")
        else:
            error_msg = item.get("error") or "Unable to retrieve website data"
            lines.append(f"Research Status: Failed ({error_msg})")
            lines.append("")
            summary_rows.append((name, "Not available", "0%"))
            continue

        lines.append("Pages Reviewed:")
        for page_url in pages:
            lines.append(f"- {format_page_label(page_url)}")

        lines.append("")
        lines.append("Company Overview")
        lines.append(intel.get("company_overview", "Not available."))

        lines.append("")
        lines.append("Target Audience")
        audience = intel.get("target_audience", "")
        parts = [p.strip() for p in audience.replace(" and ", ", ").split(",") if p.strip()]
        if len(parts) > 1:
            for part in parts:
                lines.append(f"- {part.rstrip('.')}")
        else:
            lines.append(f"- {audience}")

        lines.append("")
        lines.append("Available Contact Information")
        emails = intel.get("contact_points", [])
        if emails:
            for email in emails:
                lines.append(f"- {email}")
        else:
            lines.append("No direct contact email addresses were identified during the research.")

        lines.append("")
        lines.append("Key Leadership")
        leaders = intel.get("key_leadership", [])
        if leaders:
            lines.append(f"{'Name':<24} {'Position':<34} {'LinkedIn'}")
            for member in leaders:
                m_name = member.get("name", "Unknown")
                m_role = member.get("role", "Unknown").replace("&", "and")
                m_link = member.get("linkedin_url") or "Not verified"
                lines.append(f"{m_name:<24} {m_role:<34} {m_link}")
        else:
            lines.append("No verified leadership details were listed on the reviewed pages.")

        confidence_pct = int(round(float(intel.get("data_confidence_score", 0.0)) * 100))
        lines.append("")
        lines.append(f"Research Confidence: {confidence_pct}%")
        if confidence_pct < 80 or not emails or not leaders:
            lines.append("Note: Missing leadership details or direct contact information require additional verification.")
        lines.append("")

        overview_short = intel.get("company_overview", "").split(".")[0]
        summary_rows.append((name, overview_short, f"{confidence_pct}%"))

    lines.append("Overall Research Summary")
    lines.append(f"The research covered {len(results)} companies based on their publicly available websites.")
    lines.append("")
    lines.append(f"{'Company':<18} {'Confidence':<14} {'Primary Focus'}")
    for comp_name, focus, conf in summary_rows:
        lines.append(f"{comp_name:<18} {conf:<14} {focus}")

    lines.append("")
    lines.append("Final Notes")
    lines.append("The information in this report is based strictly on the public pages reviewed during the automated run.")
    lines.append("Any details marked as not verified or missing should be checked before business outreach or further analysis.")

    with open(filename, "w", encoding="utf-8") as file:
        file.write("\n".join(lines))