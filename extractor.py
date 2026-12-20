import json
import os
from openai import OpenAI
from models import CompanyIntel


def extract_company_info(
    domain: str,
    combined_text: str,
    emails: list[str],
    linkedin_urls: list[str],
) -> CompanyIntel:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing in your .env file.")

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )
    model_name = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    schema = json.dumps(CompanyIntel.model_json_schema(), indent=2)

    prompt = f"""
You are analyzing the public website of: {domain}

Rules:
- Use ONLY the facts provided below. Never invent names, emails, or URLs.
- Write a clear 2-sentence company_overview.
- If no emails or leadership members appear in the text, return an empty list [].
- Set data_confidence_score between 0.0 and 1.0 based on how complete the found info is.
- Return ONLY a valid JSON object matching this exact schema:
{schema}

Emails found on site: {emails}
LinkedIn URLs found on site: {linkedin_urls}

Cleaned Website Text:
{combined_text[:10000]}
"""

    last_error = None
    for _ in range(2):
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0,
            )
            content = response.choices[0].message.content or "{}"
            return CompanyIntel.model_validate_json(content)
        except Exception as err:
            last_error = err

    raise RuntimeError(f"Groq extraction failed for {domain}: {last_error}")