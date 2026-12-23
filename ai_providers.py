"""Real multimodal Vision LLM provider clients using Python stdlib urllib."""

from __future__ import annotations

import base64
import json
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


PROVIDERS = {
    "gemini": {
        "id": "gemini",
        "name": "Google Gemini",
        "default_model": "gemini-2.5-flash",
        "suggested_models": [
            "gemini-2.5-flash",
            "gemini-2.5-pro",
            "gemini-2.0-flash",
            "gemini-2.5-flash-lite",
        ],
        "requires_key": True,
        "supports_pdf": True,
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
        "notes": "Best default for accurate diagram reading with generous context, native JSON mode, and direct PDF/image vision.",
    },
    "openai": {
        "id": "openai",
        "name": "OpenAI",
        "default_model": "gpt-4o",
        "suggested_models": [
            "gpt-4o",
            "gpt-4.1",
            "gpt-4.1-mini",
            "o4-mini",
        ],
        "requires_key": True,
        "supports_pdf": False,
        "base_url": "https://api.openai.com/v1",
        "notes": "High-precision vision reading with GPT-4o / GPT-4.1 and structured JSON output.",
    },
    "anthropic": {
        "id": "anthropic",
        "name": "Anthropic Claude",
        "default_model": "claude-sonnet-4-20250514",
        "suggested_models": [
            "claude-sonnet-4-20250514",
            "claude-3-7-sonnet-latest",
            "claude-3-5-sonnet-latest",
        ],
        "requires_key": True,
        "supports_pdf": True,
        "base_url": "https://api.anthropic.com/v1",
        "notes": "Strong architectural reasoning, trade-off analysis, and native image/PDF reading.",
    },
    "openrouter": {
        "id": "openrouter",
        "name": "OpenRouter",
        "default_model": "google/gemini-2.5-flash",
        "suggested_models": [
            "google/gemini-2.5-flash",
            "google/gemini-2.5-pro",
            "anthropic/claude-sonnet-4",
            "openai/gpt-4o",
            "qwen/qwen2.5-vl-72b-instruct",
        ],
        "requires_key": True,
        "supports_pdf": False,
        "base_url": "https://openrouter.ai/api/v1",
        "notes": "Single API key for Gemini, Claude, GPT-4o, Qwen-VL, and other vision models.",
    },
    "ollama": {
        "id": "ollama",
        "name": "Local Ollama / OpenAI-Compatible",
        "default_model": "qwen2.5vl:7b",
        "suggested_models": [
            "qwen2.5vl:7b",
            "llama3.2-vision:11b",
            "gemma3:12b",
            "llava:13b",
        ],
        "requires_key": False,
        "supports_pdf": False,
        "base_url": "http://localhost:11434/v1",
        "notes": "Run a real local vision model privately on your machine (Ollama, LM Studio, vLLM, or any OpenAI-compatible server).",
    },
}


class ProviderError(Exception):
    """Structured error raised when an AI provider call fails."""


def _http_json(
    url: str,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    payload: dict[str, Any] | None = None,
    timeout: int = 180,
    retries: int = 2,
) -> dict[str, Any]:
    data = None
    req_headers = {"Accept": "application/json", "User-Agent": "ArchLens/2.0"}
    if headers:
        req_headers.update(headers)
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        req_headers.setdefault("Content-Type", "application/json")

    ctx = ssl.create_default_context()
    last_err: Exception | None = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                if not raw.strip():
                    return {}
                return json.loads(raw)
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            detail = body
            try:
                err_json = json.loads(body)
                if isinstance(err_json, dict):
                    if "error" in err_json:
                        err_obj = err_json["error"]
                        detail = err_obj.get("message", str(err_obj)) if isinstance(err_obj, dict) else str(err_obj)
                    elif "message" in err_json:
                        detail = str(err_json["message"])
            except json.JSONDecodeError:
                pass
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(1.5 * (2 ** attempt))
                last_err = ProviderError(f"HTTP {exc.code}: {detail[:600]}")
                continue
            raise ProviderError(f"HTTP {exc.code}: {detail[:600]}") from exc
        except urllib.error.URLError as exc:
            if attempt < retries:
                time.sleep(1.2 * (2 ** attempt))
                last_err = ProviderError(f"Connection failed: {exc.reason}")
                continue
            raise ProviderError(f"Connection failed: {exc.reason}") from exc
        except TimeoutError as exc:
            raise ProviderError(f"Request timed out after {timeout}s. Try a faster model or smaller image.") from exc
        except json.JSONDecodeError as exc:
            raise ProviderError(f"Provider returned non-JSON response: {exc}") from exc
    raise last_err or ProviderError("Request failed after retries.")


def extract_json_object(text: str) -> dict[str, Any]:
    """Robustly parse a JSON object returned by an LLM (handles fenced blocks and preamble)."""
    if not text or not text.strip():
        raise ProviderError("Model returned an empty response.")
    cleaned = text.strip()

    try:
        obj = json.loads(cleaned)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass

    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, re.IGNORECASE)
    if fence_match:
        candidate = fence_match.group(1).strip()
        try:
            obj = json.loads(candidate)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            cleaned = candidate

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = cleaned[start : end + 1]
        try:
            obj = json.loads(candidate)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError as exc:
            fixed = re.sub(r",\s*([}\]])", r"\1", candidate)
            try:
                obj = json.loads(fixed)
                if isinstance(obj, dict):
                    return obj
            except json.JSONDecodeError:
                raise ProviderError(
                    f"Model output could not be parsed as valid JSON ({exc}). Snippet: {candidate[:300]}"
                ) from exc

    raise ProviderError(f"No JSON object found in model output. Snippet: {cleaned[:300]}")


def _call_gemini(
    *,
    api_key: str,
    model: str,
    base_url: str,
    system_prompt: str,
    user_prompt: str,
    image_b64: str | None = None,
    mime_type: str | None = None,
    expect_json: bool = True,
    temperature: float = 0.15,
    max_tokens: int = 16384,
    history: list[dict[str, str]] | None = None,
) -> str:
    if not api_key:
        raise ProviderError("Google Gemini API key is required. Configure it in Model Settings.")
    base = (base_url or PROVIDERS["gemini"]["base_url"]).rstrip("/")
    model_path = model if model.startswith("models/") else f"models/{model}"
    url = f"{base}/{model_path}:generateContent?key={urllib.parse.quote(api_key, safe='')}"

    contents: list[dict[str, Any]] = []
    if history:
        for turn in history:
            role = "user" if turn.get("role") == "user" else "model"
            contents.append({"role": role, "parts": [{"text": turn.get("content", "")}]})

    user_parts: list[dict[str, Any]] = []
    if image_b64 and mime_type:
        user_parts.append({"inline_data": {"mime_type": mime_type, "data": image_b64}})
    user_parts.append({"text": user_prompt})
    contents.append({"role": "user", "parts": user_parts})

    gen_config: dict[str, Any] = {
        "temperature": temperature,
        "maxOutputTokens": max_tokens,
    }
    if expect_json:
        gen_config["responseMimeType"] = "application/json"

    payload: dict[str, Any] = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": contents,
        "generationConfig": gen_config,
    }

    resp = _http_json(url, method="POST", payload=payload, timeout=240)
    candidates = resp.get("candidates") or []
    if not candidates:
        block = resp.get("promptFeedback", {})
        raise ProviderError(f"Gemini returned no candidates. Feedback: {block}")
    parts = candidates[0].get("content", {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    if not text:
        text = "".join(p.get("text", "") for p in parts)
    if not text:
        raise ProviderError(f"Gemini returned empty text (finishReason={candidates[0].get('finishReason')}).")
    return text


def _call_openai_compat(
    *,
    api_key: str,
    model: str,
    base_url: str,
    system_prompt: str,
    user_prompt: str,
    image_b64: str | None = None,
    mime_type: str | None = None,
    expect_json: bool = True,
    temperature: float = 0.15,
    max_tokens: int = 12000,
    history: list[dict[str, str]] | None = None,
    extra_headers: dict[str, str] | None = None,
    require_key: bool = True,
    supports_json_mode: bool = True,
) -> str:
    if require_key and not api_key:
        raise ProviderError("API key is required for this provider. Configure it in Model Settings.")

    base = base_url.rstrip("/")
    url = f"{base}/chat/completions"

    headers: dict[str, str] = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    if extra_headers:
        headers.update(extra_headers)

    messages: list[dict[str, Any]] = [{"role": "system", "content": system_prompt}]
    if history:
        for turn in history:
            role = "user" if turn.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": turn.get("content", "")})

    if image_b64 and mime_type:
        if mime_type == "application/pdf":
            raise ProviderError(
                "This provider requires an image (PNG/JPG/WEBP). Convert the PDF page in the browser or switch to Gemini / Claude for native PDF reading."
            )
        user_content: Any = [
            {"type": "text", "text": user_prompt},
            {
                "type": "image_url",
                "image_url": {"url": f"data:{mime_type};base64,{image_b64}", "detail": "high"},
            },
        ]
    else:
        user_content = user_prompt

    messages.append({"role": "user", "content": user_content})

    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
    }
    is_reasoning = bool(re.match(r"^(o1|o3|o4)", model.split("/")[-1]))
    if not is_reasoning:
        payload["temperature"] = temperature
        payload["max_tokens"] = max_tokens
    else:
        payload["max_completion_tokens"] = max_tokens

    if expect_json and supports_json_mode:
        payload["response_format"] = {"type": "json_object"}

    try:
        resp = _http_json(url, method="POST", headers=headers, payload=payload, timeout=240)
    except ProviderError as exc:
        if "response_format" in str(exc).lower() and "response_format" in payload:
            payload.pop("response_format", None)
            resp = _http_json(url, method="POST", headers=headers, payload=payload, timeout=240)
        else:
            raise

    choices = resp.get("choices") or []
    if not choices:
        raise ProviderError(f"Provider returned no choices: {str(resp)[:300]}")
    content = choices[0].get("message", {}).get("content", "")
    if isinstance(content, list):
        content = "".join(item.get("text", "") for item in content if isinstance(item, dict))
    if not content:
        raise ProviderError("Provider returned empty message content.")
    return str(content)


def _call_anthropic(
    *,
    api_key: str,
    model: str,
    base_url: str,
    system_prompt: str,
    user_prompt: str,
    image_b64: str | None = None,
    mime_type: str | None = None,
    expect_json: bool = True,
    temperature: float = 0.15,
    max_tokens: int = 12000,
    history: list[dict[str, str]] | None = None,
) -> str:
    if not api_key:
        raise ProviderError("Anthropic API key is required. Configure it in Model Settings.")
    base = (base_url or PROVIDERS["anthropic"]["base_url"]).rstrip("/")
    url = f"{base}/messages"
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
    }

    messages: list[dict[str, Any]] = []
    if history:
        for turn in history:
            role = "user" if turn.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": turn.get("content", "")})

    content_blocks: list[dict[str, Any]] = []
    if image_b64 and mime_type:
        if mime_type == "application/pdf":
            content_blocks.append(
                {
                    "type": "document",
                    "source": {"type": "base64", "media_type": "application/pdf", "data": image_b64},
                }
            )
        else:
            content_blocks.append(
                {
                    "type": "image",
                    "source": {"type": "base64", "media_type": mime_type, "data": image_b64},
                }
            )
    prompt_text = user_prompt
    if expect_json:
        prompt_text += "\n\nRespond with ONLY valid JSON starting with { and ending with }."
    content_blocks.append({"type": "text", "text": prompt_text})
    messages.append({"role": "user", "content": content_blocks})

    payload = {
        "model": model,
        "system": system_prompt,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }
    resp = _http_json(url, method="POST", headers=headers, payload=payload, timeout=240)
    blocks = resp.get("content") or []
    text = "".join(b.get("text", "") for b in blocks if b.get("type") == "text")
    if not text:
        raise ProviderError(f"Anthropic returned empty content: {str(resp)[:300]}")
    return text


def call_model(
    *,
    provider: str,
    model: str,
    api_key: str,
    base_url: str,
    system_prompt: str,
    user_prompt: str,
    image_bytes: bytes | None = None,
    mime_type: str | None = None,
    expect_json: bool = True,
    temperature: float = 0.15,
    max_tokens: int = 16384,
    history: list[dict[str, str]] | None = None,
) -> str:
    """Unified multimodal call across all supported real AI providers."""
    if provider not in PROVIDERS:
        raise ProviderError(f"Unsupported provider: {provider}")

    meta = PROVIDERS[provider]
    model = (model or meta["default_model"]).strip()
    base_url = (base_url or meta["base_url"]).strip()
    image_b64 = base64.b64encode(image_bytes).decode("ascii") if image_bytes else None

    if mime_type == "image/jpg":
        mime_type = "image/jpeg"

    if provider == "gemini":
        return _call_gemini(
            api_key=api_key,
            model=model,
            base_url=base_url,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            image_b64=image_b64,
            mime_type=mime_type,
            expect_json=expect_json,
            temperature=temperature,
            max_tokens=max_tokens,
            history=history,
        )
    if provider == "openai":
        return _call_openai_compat(
            api_key=api_key,
            model=model,
            base_url=base_url,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            image_b64=image_b64,
            mime_type=mime_type,
            expect_json=expect_json,
            temperature=temperature,
            max_tokens=min(max_tokens, 16384),
            history=history,
            require_key=True,
            supports_json_mode=True,
        )
    if provider == "openrouter":
        return _call_openai_compat(
            api_key=api_key,
            model=model,
            base_url=base_url,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            image_b64=image_b64,
            mime_type=mime_type,
            expect_json=expect_json,
            temperature=temperature,
            max_tokens=min(max_tokens, 16384),
            history=history,
            extra_headers={"HTTP-Referer": "http://localhost:8765", "X-Title": "ArchLens"},
            require_key=True,
            supports_json_mode=True,
        )
    if provider == "ollama":
        return _call_openai_compat(
            api_key=api_key,
            model=model,
            base_url=base_url,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            image_b64=image_b64,
            mime_type=mime_type,
            expect_json=expect_json,
            temperature=temperature,
            max_tokens=min(max_tokens, 8192),
            history=history,
            require_key=False,
            supports_json_mode=False,
        )
    if provider == "anthropic":
        return _call_anthropic(
            api_key=api_key,
            model=model,
            base_url=base_url,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            image_b64=image_b64,
            mime_type=mime_type,
            expect_json=expect_json,
            temperature=temperature,
            max_tokens=min(max_tokens, 8192),
            history=history,
        )
    raise ProviderError(f"Provider handler not implemented: {provider}")


def test_connection(provider: str, model: str, api_key: str, base_url: str) -> dict[str, Any]:
    """Verify real connectivity to the chosen provider and return available models if supported."""
    if provider not in PROVIDERS:
        raise ProviderError(f"Unknown provider: {provider}")
    meta = PROVIDERS[provider]
    model = (model or meta["default_model"]).strip()
    base = (base_url or meta["base_url"]).strip().rstrip("/")
    discovered_models: list[str] = []

    if provider == "gemini":
        if not api_key:
            raise ProviderError("Please enter your Google Gemini API key.")
        url = f"{base}/models?key={urllib.parse.quote(api_key, safe='')}"
        resp = _http_json(url, timeout=20)
        for m in resp.get("models") or []:
            name = m.get("name", "").replace("models/", "")
            methods = m.get("supportedGenerationMethods") or []
            if "generateContent" in methods and ("gemini" in name.lower()):
                discovered_models.append(name)
        return {
            "ok": True,
            "provider": provider,
            "model": model,
            "message": f"Connected to Google Gemini ({len(discovered_models)} generative models found).",
            "available_models": discovered_models[:40],
        }

    if provider in ("openai", "openrouter", "ollama"):
        headers: dict[str, str] = {}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        elif meta["requires_key"]:
            raise ProviderError(f"Please enter your {meta['name']} API key.")
        try:
            resp = _http_json(f"{base}/models", headers=headers, timeout=15)
            for m in resp.get("data") or []:
                mid = m.get("id")
                if mid:
                    discovered_models.append(mid)
            return {
                "ok": True,
                "provider": provider,
                "model": model,
                "message": f"Connected to {meta['name']} ({len(discovered_models)} models listed).",
                "available_models": sorted(discovered_models)[:50],
            }
        except ProviderError as exc:
            if provider == "ollama":
                reply = call_model(
                    provider=provider,
                    model=model,
                    api_key=api_key,
                    base_url=base_url,
                    system_prompt="Reply strictly with OK.",
                    user_prompt="Ping",
                    expect_json=False,
                    max_tokens=16,
                )
                return {
                    "ok": True,
                    "provider": provider,
                    "model": model,
                    "message": f"Connected to {meta['name']} (model replied: {reply[:40]}).",
                    "available_models": [],
                }
            raise exc

    if provider == "anthropic":
        if not api_key:
            raise ProviderError("Please enter your Anthropic API key.")
        reply = call_model(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
            system_prompt="Reply with the single word OK.",
            user_prompt="Connection check.",
            expect_json=False,
            max_tokens=16,
        )
        return {
            "ok": True,
            "provider": provider,
            "model": model,
            "message": f"Connected to Anthropic Claude (model {model} replied: {reply[:40]}).",
            "available_models": meta["suggested_models"],
        }

    raise ProviderError(f"Unsupported provider: {provider}")

