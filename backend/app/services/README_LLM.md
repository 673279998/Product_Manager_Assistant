# LLM Service Documentation

## Overview

The `LLMService` class provides a unified interface for interacting with multiple LLM providers (OpenAI and Anthropic compatible APIs).

## Features

- ✅ Support for OpenAI official API and compatible services
- ✅ Support for Anthropic official API and compatible services
- ✅ Automatic retry logic with exponential backoff (3 attempts)
- ✅ Streaming and non-streaming generation
- ✅ Multiple provider management
- ✅ Custom base URLs for third-party providers
- ✅ System prompts and temperature control

## Usage

### Initialization

```python
from app.services import LLMService

# Configure providers
config = {
    "openai": {
        "api_key": "sk-...",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4",
        "api_type": "openai",
        "enabled": True
    },
    "anthropic": {
        "api_key": "sk-ant-...",
        "base_url": "https://api.anthropic.com",
        "model": "claude-3-opus-20240229",
        "api_type": "anthropic",
        "enabled": True
    },
    "deepseek": {
        "api_key": "sk-...",
        "base_url": "https://api.deepseek.com/v1",
        "model": "deepseek-chat",
        "api_type": "openai",  # DeepSeek uses OpenAI-compatible API
        "enabled": True
    }
}

service = LLMService(config)
```

### Basic Text Generation

```python
# Generate text
response = await service.generate(
    prompt="What are the latest trends in healthy snacks?",
    provider_name="openai",
    system_prompt="You are a food industry expert.",
    temperature=0.7
)
print(response)
```

### Streaming Generation

```python
# Stream text generation
async for chunk in service.stream_generate(
    prompt="Analyze the market for plant-based proteins",
    provider_name="anthropic",
    system_prompt="You are a market analyst."
):
    print(chunk, end="", flush=True)
```

### Provider Management

```python
# List all configured providers
providers = service.list_providers()
# Returns: [{"name": "openai", "model": "gpt-4", "type": "openai"}, ...]

# Check if provider is available
is_available = service.is_provider_available("openai")

# Get provider info
info = service.get_provider_info("openai")
# Returns: {"name": "openai", "model": "gpt-4", "type": "openai"}
```

## Integration with ConfigService

```python
from app.services import get_config_service, LLMService

# Get LLM providers from encrypted config
config_service = get_config_service()
llm_providers = config_service.get_llm_providers()

# Initialize LLM service
llm_service = LLMService(llm_providers)

# Use default provider
default_provider = config_service.get_default_provider()
response = await llm_service.generate(
    prompt="Your prompt here",
    provider_name=default_provider
)
```

## Error Handling

```python
from app.services import LLMAPIException

try:
    response = await service.generate(
        prompt="Your prompt",
        provider_name="nonexistent"
    )
except LLMAPIException as e:
    print(f"LLM API error: {e}")
```

## Retry Logic

The service automatically retries failed API calls up to 3 times with exponential backoff:
- First retry: 2 seconds
- Second retry: 4 seconds
- Third retry: 8 seconds (max 10 seconds)

## Supported API Types

### OpenAI Format (`api_type: "openai"`)
- OpenAI official API
- DeepSeek
- Any OpenAI-compatible service

### Anthropic Format (`api_type: "anthropic"`)
- Anthropic official API
- Any Anthropic-compatible service

## Parameters

### `generate()` and `stream_generate()`

- `prompt` (str): User prompt text
- `provider_name` (str): Name of the provider to use
- `system_prompt` (str, optional): System prompt for context
- `temperature` (float, optional): Sampling temperature (0.0-2.0), default 0.7
- `max_tokens` (int, optional): Maximum tokens to generate

## Notes

- API keys should be managed through `ConfigService` with encryption
- Streaming is useful for real-time user feedback
- Temperature controls randomness (lower = more deterministic)
- System prompts help set the AI's role and behavior
