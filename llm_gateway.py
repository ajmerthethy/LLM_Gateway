
import constants
import os
import requests

class LLMGatewayError(Exception):
    pass

def generate(provider, model, messages, max_tokens=constants.DEFAULT_MAX_TOKENS):
    provider = provider.lower() # OpenAI vs. openai
    if provider == "openai":
        text = _call_openai(model, messages, max_tokens)
    elif provider == "anthropic":
        text = _call_anthropic(model, messages, max_tokens)
    else:
        raise LLMGatewayError(f"Unsupported provider: {provider}")
    
    return {"provider": provider, "model": model, "text": text}
    
def _call_openai(model, messages, max_tokens):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise LLMGatewayError("OPENAI_API_KEY environment variable not set")
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens
    }

    response = requests.post(constants.OPENAI_URL, headers = headers, json = payload,timeout=constants.DEFAULT_TIMEOUT)

    if response.status_code != 200:
        raise LLMGatewayError(f"OpenAI API request failed with status code {response.status_code}: {response.text}")
    
    data = response.json()
    choices = data.get("choices", [])
    content = choices[0].get("message", {}).get("content") if choices else None


    return content

def _call_anthropic(model, messages, max_tokens):
    api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        raise LLMGatewayError("ANTHROPIC_API_KEY environment variable not set")

    headers = {
        "x-api-key": api_key,
        "Content-Type": "application/json",
        "Anthropic.version": constants.ANTHROPIC_VERSION
    }

    system_text = None
    non_system_messages = []

    for msg in messages:
        if msg.get("role") == "system":
            system_text = msg.get("content")
        else:
            non_system_messages.append(msg)

    payload = {
        "model": model,
        "messages": non_system_messages,
        "max_tokens": max_tokens
    }

    if system_text:
        payload["system"] == system_text

    response = requests.post(constants.ANTHROPIC_URL, headers=headers, json=payload,
    timeout=constants.DEFAULT_TIMEOUT)

    if response.status_code != 200:
        raise LLMGatewayError(f"Anthropic API reqeust failed with status code {response.
        status_code}: {response.text}")
    
    data = response.json()
    content = data.get("content", [])
    text_block = next((block for block in content if block.get("type") == "text"), None)
    return text_block.get("text") if text_block else None

