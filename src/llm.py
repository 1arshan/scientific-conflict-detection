"""Thin wrapper around the Gemini API. Change the model with the GEMINI_MODEL environment variable."""
import json, os, re, time

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")


def _client():
    from google import genai
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("Set GEMINI_API_KEY first (export GEMINI_API_KEY=...). Never commit the key.")
    return genai.Client(api_key=key)


def ask_json(prompt: str, model: str = DEFAULT_MODEL, retries: int = 5) -> tuple[dict, str]:
    """Send the prompt, return (parsed_json, raw_text). Retries on rate limits."""
    client = _client()
    last = None
    for attempt in range(retries):
        try:
            resp = client.models.generate_content(
                model=model, contents=prompt,
                config={"temperature": 0, "response_mime_type": "application/json"})
            raw = resp.text or ""
            return parse_json(raw), raw
        except Exception as exc:  # rate limit, transient error, bad JSON
            last = exc
            wait = 5 * (attempt + 1)
            print(f"  [retry {attempt + 1}/{retries}] {type(exc).__name__}: {str(exc)[:120]} (waiting {wait}s)")
            time.sleep(wait)
    raise RuntimeError(f"LLM call failed after {retries} attempts: {last}")


def parse_json(raw: str) -> dict:
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.M).strip()
    return json.loads(raw)
