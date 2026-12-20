from typing import Optional
from playwright.sync_api import BrowserContext, TimeoutError as PlaywrightTimeout

BLOCK_WORDS = [
    "just a moment",
    "verify you are human",
    "access denied",
    "attention required! | cloudflare",
]


def get_page_html(
    context: BrowserContext, url: str, timeout_ms: int = 15000
) -> tuple[Optional[str], Optional[str]]:
    page = context.new_page()

    # Block images, fonts, and CSS so the headless browser loads much faster
    page.route(
        "**/*",
        lambda route: route.abort()
        if route.request.resource_type in ("image", "media", "font", "stylesheet")
        else route.continue_(),
    )

    try:
        response = page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)

        if response is None:
            return None, f"No response from {url}"

        if response.status >= 400:
            return None, f"HTTP error {response.status} on {url}"

        # Wait briefly for JavaScript content to finish rendering
        try:
            page.wait_for_load_state("networkidle", timeout=4000)
        except PlaywrightTimeout:
            # Some sites keep live trackers open; continue with loaded DOM
            pass

        html = page.content()

        # Check if a bot blocker intercepted the page
        sample = html[:4000].lower()
        for word in BLOCK_WORDS:
            if word in sample:
                return None, f"Bot blocker detected on {url}"

        return html, None

    except PlaywrightTimeout:
        return None, f"Timed out while loading {url}"
    except Exception as err:
        return None, f"Failed to load {url}: {err}"
    finally:
        page.close()