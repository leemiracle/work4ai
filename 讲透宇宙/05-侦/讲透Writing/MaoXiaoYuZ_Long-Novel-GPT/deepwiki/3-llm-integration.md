<!-- source: DeepWiki mcp.deepwiki.com · repo MaoXiaoYuZ/Long-Novel-GPT · page 3 LLM Integration · fetched 2026-11-12 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- backend/healthcheck.py
- docker_run.sh
- llm_api/baidu_api.py
- llm_api/chat_messages.py
- llm_api/openai_api.py

</details>



## Purpose and Scope

This document describes the LLM Integration component of Long-Novel-GPT, which provides a unified interface to multiple Large Language Model (LLM) providers. This abstraction layer handles authentication, request formatting, streaming responses, token counting, and cost calculation across different LLM APIs. For information about how this integration is used in novel generation, see [Novel Generation Pipeline](#2.2).

Sources: [llm_api/chat_messages.py](), [llm_api/baidu_api.py](), [llm_api/openai_api.py]()

## Architecture Overview

The LLM Integration layer serves as an abstraction between the application logic and various LLM provider APIs.

### LLM Provider Interface Diagram

```mermaid
graph TD
    Application["Application Logic"] -->|"Uses"| LLMInterface["LLM Interface"]
    
    LLMInterface -->|"Routes to"| ProviderSelector{"Provider Selection"}
    
    ProviderSelector -->|"wenxin/*"| WenxinAPI["stream_chat_with_wenxin()"]
    ProviderSelector -->|"gpt/*"| OpenAIAPI["stream_chat_with_gpt()"]
    ProviderSelector -->|"doubao/*"| DoubaoAPI["stream_chat_with_doubao()"]
    ProviderSelector -->|"zhipuai/*"| ZhipuAIAPI["stream_chat_with_zhipuai()"]
    ProviderSelector -->|"local/*"| LocalLLM["Local LLM Interface"]
    
    WenxinAPI -->|"API Request"| BaiduCloud["Baidu Wenxin API"]
    OpenAIAPI -->|"API Request"| OpenAICloud["OpenAI API"]
    DoubaoAPI -->|"API Request"| DoubaoCloud["Doubao API"]
    ZhipuAIAPI -->|"API Request"| ZhipuCloud["ZhipuAI API"]
    LocalLLM -->|"API Request"| LocalAPI["Local API Server"]
    
    ChatMessages["ChatMessages Class"] -.->|"Used by"| WenxinAPI & OpenAIAPI & DoubaoAPI & ZhipuAIAPI & LocalLLM
```

Sources: [llm_api/chat_messages.py:32-46](), [llm_api/baidu_api.py:24-44](), [llm_api/openai_api.py:26-63]()

## Provider-Specific Implementations

The system provides consistent implementations for different LLM providers. Each implementation follows a similar pattern:

1. Define model-specific pricing configuration
2. Implement a streaming chat function that handles:
   - Credential validation
   - API client initialization
   - Request formatting
   - Stream handling
   - Response formatting

### Baidu Wenxin API

Baidu Wenxin integration uses the `qianfan` library to interact with Baidu's LLM services.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant WenxinFunc as "stream_chat_with_wenxin()"
    participant QianfanClient as "qianfan.ChatCompletion"
    participant BaiduAPI as "Baidu Wenxin API"
    
    App->>WenxinFunc: "messages, model, ak, sk"
    WenxinFunc->>WenxinFunc: "Validate credentials"
    WenxinFunc->>QianfanClient: "Initialize(ak, sk)"
    
    alt "system message exists"
        WenxinFunc->>WenxinFunc: "Extract system message"
    end
    
    WenxinFunc->>QianfanClient: "do(model, messages, stream=True)"
    QianfanClient->>BaiduAPI: "API Request"
    
    WenxinFunc->>WenxinFunc: "Append assistant placeholder"
    
    loop "For each response chunk"
        BaiduAPI-->>QianfanClient: "Stream Response"
        QianfanClient-->>WenxinFunc: "Part of response"
        WenxinFunc->>WenxinFunc: "Append to content"
        WenxinFunc-->>App: "Yield updated messages"
    end
```

Sources: [llm_api/baidu_api.py:8-21](), [llm_api/baidu_api.py:24-44]()

### OpenAI API

The OpenAI integration provides additional features like proxy support and custom base URL configuration.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GPTFunc as "stream_chat_with_gpt()"
    participant OpenAIClient as "OpenAI Client"
    participant OpenAIAPI as "OpenAI API"
    
    App->>GPTFunc: "messages, model, api_key, base_url, proxies"
    GPTFunc->>GPTFunc: "Validate api_key"
    
    alt "proxies provided"
        GPTFunc->>GPTFunc: "Create httpx_client with proxy"
    end
    
    GPTFunc->>OpenAIClient: "Initialize with client_params"
    
    alt "model is o1-preview with system"
        GPTFunc->>GPTFunc: "Convert system to user-assistant pair"
    end
    
    GPTFunc->>OpenAIClient: "chat.completions.create(model, messages, stream=True)"
    OpenAIClient->>OpenAIAPI: "API Request"
    
    GPTFunc->>GPTFunc: "Append assistant placeholder"
    
    loop "For each response chunk"
        OpenAIAPI-->>OpenAIClient: "Stream Response"
        OpenAIClient-->>GPTFunc: "Part of response"
        GPTFunc->>GPTFunc: "Append to content"
        GPTFunc-->>App: "Yield updated messages"
    end
```

Sources: [llm_api/openai_api.py:6-23](), [llm_api/openai_api.py:26-63]()

## ChatMessages System

The `ChatMessages` class extends Python's native `list` type to provide specialized functionality for managing LLM message exchanges.

```mermaid
classDiagram
    class List {
        +append()
        +__getitem__()
        +__add__()
    }
    
    class ChatMessages {
        +model: str
        +finished: bool
        +count_message_tokens()
        +get_estimated_tokens()
        +get_prompt_messages_hash()
        +cost: float
        +response: str
        +prompt_messages: list
        +currency_symbol: str
        +cost_info: str
        +print()
    }
    
    List <|-- ChatMessages
```

Key capabilities of the `ChatMessages` class include:

1. **Token Estimation**: Approximates token counts based on character types
2. **Cost Calculation**: Computes API costs based on token counts and provider pricing
3. **Message Management**: Provides easy access to prompt messages and responses
4. **Cost Reporting**: Formats cost information with appropriate currency symbols

### Token Estimation Logic

The system uses a character-based approach to estimate token counts:

```mermaid
graph TD
    Input["Input Text"] -->|"Pass to"| CountFunc["count_characters()"]
    
    CountFunc -->|"Identify"| ChineseChars["Chinese Characters"]
    CountFunc -->|"Identify"| EnglishChars["English Characters"]
    CountFunc -->|"Identify"| OtherChars["Other Characters"]
    
    ChineseChars -->|"Count"| ChineseCount["Chinese Count"]
    EnglishChars -->|"Count"| EnglishCount["English Count"] 
    OtherChars -->|"Count"| OtherCount["Other Count"]
    
    ChineseCount -->|"÷ 2"| ChineseTokens["Chinese Tokens"]
    EnglishCount -->|"÷ 5"| EnglishTokens["English Tokens"]
    OtherCount -->|"÷ 2"| OtherTokens["Other Tokens"]
    
    ChineseTokens & EnglishTokens & OtherTokens -->|"Sum"| TotalTokens["Total Estimated Tokens"]
```

Sources: [llm_api/chat_messages.py:6-19](), [llm_api/chat_messages.py:65-71]()

### Cost Calculation

The cost calculation considers:
- Different rates for input (prompt) vs. output (completion) tokens
- Provider-specific pricing for each model
- Currency symbols for proper cost display

```python
@property
def cost(self):
    if len(self) == 0:
        return 0
    
    if self.model in model_config:
        return model_config[self.model]["Pricing"][0] * self[:-1].count_message_tokens() / 1_000 + \
               model_config[self.model]["Pricing"][1] * self[-1:].count_message_tokens() / 1_000
    elif self.model in model_prices:
        return (
            model_prices[self.model]["input_cost_per_token"] * self[:-1].count_message_tokens() +
            model_prices[self.model]["output_cost_per_token"] * self[-1:].count_message_tokens()
        )
    return 0
```

Sources: [llm_api/chat_messages.py:78-90]()

## Model Configuration

Each provider module defines a configuration dictionary with pricing information:

### Baidu Wenxin Configuration

```python
wenxin_model_config = {
    "ERNIE-3.5-8K": {
        "Pricing": (0.0008, 0.002),  # (Input price, Output price)
        "currency_symbol": '￥',
    },
    "ERNIE-4.0-8K": {
        "Pricing": (0.03, 0.09),
        "currency_symbol": '￥',
    },
    "ERNIE-Novel-8K": {
        "Pricing": (0.04, 0.12),
        "currency_symbol": '￥',
    }
}
```

Sources: [llm_api/baidu_api.py:8-21]()

### OpenAI Configuration

```python
gpt_model_config = {
    "gpt-4o": {
        "Pricing": (2.50/1000, 10.00/1000),
        "currency_symbol": '$',
    },
    "gpt-4o-mini": {
        "Pricing": (0.15/1000, 0.60/1000),
        "currency_symbol": '$',
    },
    "o1-preview": {
        "Pricing": (15/1000, 60/1000),
        "currency_symbol": '$',
    },
    "o1-mini": {
        "Pricing": (3/1000, 12/1000),
        "currency_symbol": '$',
    },
}
```

Sources: [llm_api/openai_api.py:6-23]()

## Environment Configuration

The LLM Integration is configured through environment variables that specify API credentials and available models:

| Provider | Configuration Variables | Description |
|----------|-------------------------|-------------|
| Baidu Wenxin | `WENXIN_AK`, `WENXIN_SK`, `WENXIN_AVAILABLE_MODELS` | API credentials and available models |
| OpenAI | `GPT_BASE_URL`, `GPT_API_KEY`, `GPT_AVAILABLE_MODELS` | API base URL, credentials, and available models |
| Doubao | `DOUBAO_API_KEY`, `DOUBAO_ENDPOINT_IDS`, `DOUBAO_AVAILABLE_MODELS` | API credentials, endpoint IDs, and available models |
| ZhipuAI | `ZHIPUAI_API_KEY`, `ZHIPUAI_AVAILABLE_MODELS` | API credentials and available models |
| Local LLM | `LOCAL_BASE_URL`, `LOCAL_API_KEY`, `LOCAL_AVAILABLE_MODELS` | Local API server URL, credentials, and available models |
| Default | `DEFAULT_MAIN_MODEL`, `DEFAULT_SUB_MODEL` | Default models for main and sub tasks |

Sources: [.env.example:54-87]()

## API Cost Management

The system includes functionality to control API costs:

```mermaid
graph TD
    CostTracking["Cost Tracking"] -->|"Implemented by"| ChatMessages["ChatMessages Class"]
    CostLimits["Cost Limits"] -->|"Configured by"| EnvVars["Environment Variables"]
    
    EnvVars -->|"Sets"| HourlyLimit["API_HOURLY_LIMIT_RMB"]
    EnvVars -->|"Sets"| DailyLimit["API_DAILY_LIMIT_RMB"]
    EnvVars -->|"Sets"| ExchangeRate["API_USD_TO_RMB_RATE"]
    
    ChatMessages -->|"Calculates"| TokenCounts["Token Counts"]
    TokenCounts -->|"Input to"| CostCalc["Cost Calculation"]
    
    ModelPricing["Model Pricing"] -->|"Input to"| CostCalc
    CostCalc -->|"Outputs"| TotalCost["Total API Cost"]
    
    TotalCost -->|"Compared to"| HourlyLimit
    TotalCost -->|"Compared to"| DailyLimit
```

Key environment variables for cost management:

```
API_HOURLY_LIMIT_RMB=100
API_DAILY_LIMIT_RMB=500
API_USD_TO_RMB_RATE=7
```

Sources: [.env.example:46-51](), [llm_api/chat_messages.py:78-111]()

## Usage Example

Here's an example of how the LLM Integration layer is typically used in the application:

```python
# Initialize messages
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Tell me about yourself."}
]

# Create ChatMessages object
chat_messages = ChatMessages(messages, model="gpt-4o")

# Stream chat response
for updated_messages in stream_chat_with_gpt(
    messages=chat_messages,
    model="gpt-4o",
    api_key="your-api-key"
):
    # Process streaming response
    current_response = updated_messages[-1]['content']
    print(current_response, end="\r")

# Get cost information after completion
print(f"API call cost: {chat_messages.cost_info}")
```

The integration system provides a consistent interface regardless of which LLM provider is being used, allowing the rest of the application to work with LLMs in a provider-agnostic manner.

For more details on provider-specific features and the ChatMessages system, see [ChatMessages System](#3.1) and [API Configuration](#3.2).

---

