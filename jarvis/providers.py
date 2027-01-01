"""Talks to the chosen provider. Standard library only."""
import json
import urllib.error
import urllib.parse
import urllib.request

# name: (label, base URL, where to get a key)
PROVIDERS = {
    "openai": ("OpenAI", "https://api.openai.com/v1", "https://platform.openai.com/api-keys"),
    "anthropic": ("Anthropic (Claude)", "https://api.anthropic.com/v1", "https://console.anthropic.com/settings/keys"),
    "openrouter": ("OpenRouter (many models, one key)", "https://openrouter.ai/api/v1", "https://openrouter.ai/keys"),
    "gemini": ("Google Gemini", "https://generativelanguage.googleapis.com/v1beta/openai", "https://aistudio.google.com/apikey"),
    "ollama": ("Ollama (runs on this computer, no key)", "http://localhost:11434/v1", ""),
    "custom": ("Other OpenAI-compatible service", "", ""),
}


class ProviderError(Exception):
    """A message that is safe to show: it never contains the key."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    # Following a redirect could hand the key to another host.
    def redirect_request(self, *args):
        return None


_open = urllib.request.build_opener(_NoRedirect).open


def check_url(url: str) -> str:
    url = url.strip().rstrip("/")
    u = urllib.parse.urlsplit(url)
    local = u.hostname in ("localhost", "127.0.0.1", "::1")
    if not u.hostname or u.username or not (u.scheme == "https" or u.scheme == "http" and local):
        raise ProviderError("The address must start with https:// (http:// is allowed only for this computer).")
    return url


def _call(cfg: dict, path: str, body: dict | None = None, timeout: int = 90) -> dict:
    key = cfg.get("api_key")
    if cfg["provider"] == "anthropic":
        headers = {"x-api-key": key or "", "anthropic-version": "2023-06-01"}
    else:
        headers = {"Authorization": f"Bearer {key}"} if key else {}
    return fetch(check_url(cfg["base_url"]) + path, headers, body, timeout)


def fetch(url: str, headers: dict, body: dict | None = None, timeout: int = 90) -> dict:
    headers = {"Content-Type": "application/json", "User-Agent": "jarvis-kit", **headers}
    data = None if body is None else json.dumps(body).encode()
    try:
        with _open(urllib.request.Request(url, data, headers), timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        hint = {400: "the request or the key was not accepted", 401: "the key was not accepted", 403: "this key has no access", 404: "address or model not found",
                402: "the account has no credit", 429: "rate limit or quota reached"}.get(e.code, "the service returned an error")
        raise ProviderError(f"{hint} (HTTP {e.code})") from None
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        raise ProviderError("could not reach the service") from None
    except ValueError:
        raise ProviderError("the service sent an unreadable answer") from None


def models(cfg: dict) -> list[str]:
    query = "?limit=1000" if cfg["provider"] == "anthropic" else ""
    try:
        return [m["id"].removeprefix("models/") for m in _call(cfg, "/models" + query, timeout=20)["data"]]
    except (KeyError, TypeError, AttributeError):
        raise ProviderError("the service did not return a model list") from None


def ask(cfg: dict, messages: list[dict], system: str) -> str:
    try:
        if cfg["provider"] == "anthropic":
            r = _call(cfg, "/messages", {"model": cfg["model"], "max_tokens": 4096, "system": system, "messages": messages})
            text = "".join(b["text"] for b in r["content"] if b["type"] == "text")
        else:
            r = _call(cfg, "/chat/completions", {"model": cfg["model"], "messages": [{"role": "system", "content": system}, *messages]})
            text = r["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise ProviderError("the service sent an unexpected answer") from None
    if not text:
        raise ProviderError("the model returned an empty answer")
    return text.strip()
