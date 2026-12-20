from report_writer import save_text_report
import json
import sys
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

from cleaner import clean_page
from extractor import extract_company_info
from models import DomainResult
from scraper import get_page_html

TARGET_DOMAINS = ["postman.com", "supabase.com", "vapi.ai"]


def process_domain(context, domain: str) -> DomainResult:
    clean_domain = domain.replace("https://", "").replace("http://", "").strip("/")
    home_url = f"https://{clean_domain}"
    pages_visited = []

    print(f"\n--- Processing: {clean_domain} ---")
    home_html, error = get_page_html(context, home_url)

    if error or not home_html:
        print(f"Skipping {clean_domain}: {error}")
        return DomainResult(domain=clean_domain, status="failed", error=error)

    pages_visited.append(home_url)
    home_data = clean_page(home_html, home_url, max_chars=3000)

    all_text = [f"PAGE: {home_url}\n{home_data['text']}"]
    all_emails = set(home_data["emails"])
    all_linkedin = set(home_data["linkedin_urls"])

    # Visit discovered subpages (/about, /pricing, /contact, /team, etc.)
    for sub_url in home_data["subpages"]:
        print(f"  Visiting subpage: {sub_url}")
        sub_html, sub_err = get_page_html(context, sub_url)
        if sub_err or not sub_html:
            print(f"  Skipped subpage ({sub_err})")
            continue

        pages_visited.append(sub_url)
        sub_data = clean_page(sub_html, sub_url, max_chars=2000)
        all_text.append(f"PAGE: {sub_url}\n{sub_data['text']}")
        all_emails.update(sub_data["emails"])
        all_linkedin.update(sub_data["linkedin_urls"])

    print(" Extracting structured data with Groq LLM...")
    combined_text = "\n\n".join(all_text)
    intel = extract_company_info(
        domain=clean_domain,
        combined_text=combined_text,
        emails=sorted(all_emails),
        linkedin_urls=sorted(all_linkedin),
    )

    print(f"  Done! Confidence score: {intel.data_confidence_score}")
    return DomainResult(
        domain=clean_domain,
        status="success",
        pages_visited=pages_visited,
        intelligence=intel,
    )


def main():
    load_dotenv()
    domains = sys.argv[1:] if len(sys.argv) > 1 else TARGET_DOMAINS
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/128.0.0.0 Safari/537.36"
            )
        )

        for domain in domains:
            try:
                result = process_domain(context, domain)
            except Exception as err:
                # Never let one failing domain crash the remaining domains
                print(f"Unexpected error on {domain}: {err}")
                result = DomainResult(domain=domain, status="failed", error=str(err))

            results.append(result.model_dump())

        browser.close()

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
        save_text_report(results, "report.txt")
    print("\nAll done! Saved results to output.json and report.txt")



if __name__ == "__main__":
    main()
