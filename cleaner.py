import re
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

# Words we look for in internal links to find key company pages
SUBPAGE_WORDS = ["about", "team", "company", "leadership", "contact", "pricing"]

# HTML tags that add noise and waste LLM tokens
JUNK_TAGS = ["script", "style", "svg", "noscript", "iframe", "nav", "footer", "aside"]

EMAIL_PATTERN = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"


def clean_page(html: str, page_url: str, max_chars: int = 3000) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    base_domain = urlparse(page_url).netloc.lower().replace("www.", "")

    useful_links = []
    emails = set()
    linkedin_links = set()

    # Step 1: Grab links, emails, and LinkedIn URLs BEFORE deleting nav/footer
    for link in soup.find_all("a", href=True):
        href = link["href"].strip()

        if href.startswith("mailto:"):
            email = href.replace("mailto:", "").split("?")[0].strip().lower()
            if email:
                emails.add(email)
            continue

        full_url = urljoin(page_url, href).split("#")[0].rstrip("/")

        if "linkedin.com/in/" in full_url.lower():
            linkedin_links.add(full_url.split("?")[0])
            continue

        parsed = urlparse(full_url)
        link_domain = parsed.netloc.lower().replace("www.", "")

        # Keep only links on the same website that match our target subpages
        if parsed.scheme in ("http", "https") and link_domain == base_domain:
            path_lower = parsed.path.lower()
            if any(word in path_lower for word in SUBPAGE_WORDS):
                if full_url != page_url.rstrip("/") and full_url not in useful_links:
                    useful_links.append(full_url)

    # Also check visible page text for plain email addresses
    for found in re.findall(EMAIL_PATTERN, soup.get_text(" ")):
        email = found.lower()
        if not email.endswith((".png", ".jpg", ".svg", ".webp", ".js", ".css")):
            emails.add(email)

    # Step 2: Remove junk tags so raw HTML never goes to the LLM
    for tag_name in JUNK_TAGS:
        for tag in soup.find_all(tag_name):
            tag.decompose()

    # Step 3: Extract clean, non-duplicate text lines and cap the length
    lines = []
    seen = set()
    for line in soup.get_text(separator="\n").splitlines():
        text = line.strip()
        if len(text) > 2 and text not in seen:
            seen.add(text)
            lines.append(text)

    clean_text = "\n".join(lines)[:max_chars]

    return {
        "text": clean_text,
        "subpages": useful_links[:4],  # Visit up to 4 subpages to stay fast
        "emails": sorted(emails),
        "linkedin_urls": sorted(linkedin_links),
    }