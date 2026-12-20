# Autonomous Lead Enrichment Agent

A modular Python pipeline that crawls company websites using headless Playwright, cleans DOM noise to optimize LLM tokens, and extracts structured B2B intelligence using a Groq-hosted LLM with strict Pydantic validation.

## Project Structure

- `main.py` - Runs the end-to-end pipeline across target domains, isolates errors per domain, and writes `output.json` and `report.txt`.
- `scraper.py` - Headless Playwright browser loader that blocks images, CSS, and fonts for speed and handles timeouts, HTTP 4xx/5xx errors, and bot blockers gracefully.
- `cleaner.py` - BeautifulSoup DOM cleaner that extracts internal subpage links, emails, and LinkedIn URLs before removing scripts, styles, SVGs, navigation, and footer boilerplate.
- `models.py` - Pydantic schemas (`TeamMember`, `CompanyIntel`, `DomainResult`) enforcing strict structured output and `0.0` to `1.0` confidence score bounds.
- `extractor.py` - Groq LLM client (via the OpenAI Python SDK) enforcing JSON output validated against `CompanyIntel`.
- `report_writer.py` - Converts the structured JSON output into a clean, human-readable text summary (`report.txt`).
- `output.json` - Sample structured output generated for `postman.com`, `supabase.com`, and `vapi.ai`.

## Prerequisites

- Python 3.10 or higher
- A free Groq API key from [console.groq.com](https://console.groq.com)

## Setup Instructions

1. Clone the repository:
   ```bash
   git clone [https://github.com/Dipen112233/lead-enrichment-agent.git](https://github.com/Dipen112233/lead-enrichment-agent.git)
   cd lead-enrichment-agent
