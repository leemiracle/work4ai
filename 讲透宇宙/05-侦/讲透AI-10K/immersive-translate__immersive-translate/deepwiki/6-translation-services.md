<!-- source: DeepWiki mcp.deepwiki.com · repo immersive-translate/immersive-translate · page 6 Translation Services · fetched 2026-11-19 -->

# Translation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



## Purpose and Scope

This document describes the translation service ecosystem in Immersive Translate. The system integrates 60+ translation providers across traditional machine translation APIs (Google, Bing, DeepL) and AI-powered language models (OpenAI, Claude, Gemini, DeepSeek, etc.). Each service is configured with specific parameters for API communication, rate limiting, prompt engineering, and text processing rules.

For information about the translation pipeline that uses these services, see [Translation Pipeline](#5). For configuration system details, see [Configuration System](#3).

## Service Architecture Overview

```mermaid
graph TB
    subgraph "Service Tiers"
        FREE["Free Services<br/>google-free<br/>bing-free<br/>zhipu-free<br/>siliconcloud-free"]
        PRO["Pro Services<br/>openai-pro<br/>claude-pro<br/>deepseek-pro<br/>gemini-pro"]
        MAX["Max Services<br/>openai-max<br/>claude-max<br/>gemini-max"]
        CUSTOM["Custom Services<br/>ollama<br/>azure-openai<br/>openrouter"]
    end
    
    subgraph "Service Base Types"
        TRADITIONAL["Traditional MT<br/>google, bing, deepl<br/>yandex, transmart"]
        AI_BASED["AI-Based<br/>openai, claude<br/>gemini, zhipu<br/>deepseek, qwen"]
    end
    
    subgraph "Core Components"
        CONFIG["translationServices<br/>default_config.json"]
        PROVIDER["Provider Logic<br/>pro/custom/free"]
        API["API Abstraction<br/>apiUrl, bodyConfigs"]
        PROMPT["Prompt System<br/>systemPrompt, prompt<br/>langOverrides"]
    end
    
    FREE --> TRADITIONAL
    FREE --> AI_BASED
    PRO --> AI_BASED
    MAX --> AI_BASED
    CUSTOM --> AI_BASED
    CUSTOM --> TRADITIONAL
    
    CONFIG --> FREE
    CONFIG --> PRO
    CONFIG --> MAX
    CONFIG --> CUSTOM
    
    PROVIDER --> API
    PROVIDER --> PROMPT
    
    API --> TRADITIONAL
    PROMPT --> AI_BASED
```

**Service Architecture Diagram**

The system organizes services into tiers based on access level and capabilities. Free services are available to all users, Pro services require a subscription, Max services provide the highest quality at premium rates, and Custom services allow user-configured endpoints.

Sources: [dist/chrome/default_config.json:1-28]()

## Service Configuration Structure

### Configuration Schema

Each translation service in `translationServices` object follows this structure:

| Property | Type | Description |
|----------|------|-------------|
| `type` | string | Base service type identifier |
| `group` | string | Tier: "free", "pro", "max", "custom" |
| `provider` | string | Provider mode: "custom", "pro", "free" |
| `model` | string | Default model identifier |
| `models` | string | Pipe-delimited available models |
| `apiUrl` | string | API endpoint URL |
| `limit` | number | Requests per second rate limit |
| `requestTimeout` | number | Timeout in milliseconds |
| `visible` | boolean | Show in service selector UI |
| `extends` | string | Inherit config from another service |

```mermaid
graph LR
    subgraph "Service Definition"
        BASE["Base Service<br/>e.g., 'openai'"]
        VARIANT["Service Variant<br/>e.g., 'openai-pro'"]
    end
    
    subgraph "Configuration Inheritance"
        BASE_CONFIG["Base Config<br/>model: gpt-4o-mini<br/>apiUrl: default"]
        VARIANT_CONFIG["Variant Config<br/>extends: 'openai'<br/>provider: 'pro'<br/>proModel: gpt-5-mini"]
        MERGED["Merged Config<br/>Combined properties"]
    end
    
    BASE --> BASE_CONFIG
    VARIANT --> VARIANT_CONFIG
    VARIANT_CONFIG --> MERGED
    BASE_CONFIG --> MERGED
    
    subgraph "Runtime Resolution"
        MERGED --> API_CALL["API Call<br/>Final parameters"]
    end
```

**Configuration Inheritance Pattern**

Services use an `extends` property to inherit configuration from base services, enabling efficient variant definitions.

Sources: [dist/chrome/default_config.json:1-28]()

### Traditional Translation Services

Traditional MT services use direct API calls without complex prompting:

```mermaid
graph TB
    subgraph "Traditional MT Services"
        GOOGLE["google/google-free<br/>defaultVisible: true<br/>enableRichTranslate: true<br/>enableBrowserApi: true"]
        BING["bing/bing-free<br/>placeholderDelimiters: code<br/>enableRichTranslate: true<br/>richTag: c"]
        DEEPL["deepl/deepl-pro<br/>tag_handling: smart<br/>immediateTranslationTextCount: 50000<br/>richIdName: data-dl-uid"]
        TRANSMART["transmart/transmart-free<br/>limit: 20<br/>enableRichTranslate: true"]
        YANDEX["yandex/yandex-free<br/>placeholderDelimiters: code<br/>enableRichTranslate: true"]
    end
    
    subgraph "Common Features"
        PLACEHOLDER["Placeholder System<br/>Protect formatting"]
        RICH["Rich Text Support<br/>HTML tag handling"]
        RATE["Rate Limiting<br/>Per-service limits"]
    end
    
    GOOGLE --> PLACEHOLDER
    BING --> PLACEHOLDER
    DEEPL --> PLACEHOLDER
    GOOGLE --> RICH
    BING --> RICH
    DEEPL --> RICH
    GOOGLE --> RATE
    BING --> RATE
    DEEPL --> RATE
```

**Traditional MT Service Configuration**

Traditional services focus on placeholder protection and HTML tag preservation rather than AI prompting.

Sources: [dist/chrome/default_config.json:1-28]()

#### Google Translate Configuration

```javascript
"google": {
  "defaultVisible": true,
  "requestTimeout": 15000,
  "retry": 1,
  "placeholderDelimiters": ["{", "}"],
  "maxTextGroupLengthPerRequest": 50,
  "enableRichTranslate": true,
  "enableBrowserApi": true
}
```

Key features:
- `enableBrowserApi`: Uses Chrome's built-in translation API when available
- `placeholderDelimiters`: Protects text within `{` and `}` from translation
- `maxTextGroupLengthPerRequest`: Batches up to 50 text segments per request

Sources: [dist/chrome/default_config.json:1-28]()

#### DeepL Configuration

```javascript
"deepl": {
  "visible": true,
  "immediateTranslationTextCountForImmersiveDeepl": 50000,
  "requestTimeout": 30000,
  "maxTextLengthPerRequest": 1800,
  "placeholderDelimiters": ["{{", "}}", "b"],
  "tag_handling": "smart",
  "html": "smart",
  "enableRichTranslate": true,
  "richIdName": "data-dl-uid",
  "richIdSymbol": "\""
}
```

DeepL-specific features:
- `tag_handling: "smart"`: Intelligent HTML tag preservation
- `richIdName`: Uses `data-dl-uid` attributes for mapping translated segments
- `immediateTranslationTextCount`: Supports large documents up to 50,000 chars

Sources: [dist/chrome/default_config.json:1-28]()

### AI-Based Translation Services

AI services use sophisticated prompt engineering for translation:

```mermaid
graph TB
    subgraph "AI Service Configuration"
        BASE["ai Base Config<br/>systemPrompt<br/>prompt<br/>multiplePrompt"]
        OVERRIDES["langOverrides<br/>Language-specific prompts"]
        ENV["env Variables<br/>Template placeholders"]
    end
    
    subgraph "Prompt Templates"
        SYSTEM["System Prompt<br/>Role definition<br/>Translation rules"]
        USER["User Prompt<br/>Text to translate<br/>Context injection"]
        MULTI["Multiple Prompt<br/>YAML batch format"]
        SUBTITLE["Subtitle Prompt<br/>Subtitle-specific rules"]
    end
    
    subgraph "Context Injection"
        TITLE["title_prompt<br/>Document title"]
        SUMMARY["summary_prompt<br/>Document summary"]
        TERMS["terms_prompt<br/>Glossary terms"]
    end
    
    BASE --> SYSTEM
    BASE --> USER
    BASE --> MULTI
    BASE --> SUBTITLE
    OVERRIDES --> SYSTEM
    OVERRIDES --> USER
    ENV --> TITLE
    ENV --> SUMMARY
    ENV --> TERMS
    TITLE --> SYSTEM
    SUMMARY --> SYSTEM
    TERMS --> SYSTEM
```

**AI Service Prompt Engineering System**

AI services use a hierarchical prompt system with base prompts, language-specific overrides, and context injection.

Sources: [dist/chrome/default_config.json:1-28]()

#### Base AI Configuration

The `ai` service defines the base configuration inherited by all AI services:

```javascript
"ai": {
  "env": {
    "html_only": "\n\nPs. if the text contains html tags...",
    "imt_source_field": "text",
    "imt_trans_field": "text",
    "title_prompt": "\n\n## Context Awareness\nDocument Metadata:\nTitle: 《{{imt_title}}》",
    "summary_prompt": "\n\n## Context Awareness\nDocument Metadata:\nSummary: {{imt_theme}}...",
    "terms_prompt": "\n\nRequired Terminology: You MUST use the following terms..."
  },
  "systemPrompt": "You are a professional, authentic machine translation engine.{{title_prompt}}{{summary_prompt}}{{terms_prompt}}",
  "prompt": ";; Treat next line as plain text input and translate it into {{to}},{{html_only}} output translation ONLY...",
  "multipleSystemPrompt": "You are a professional multi-paragraph translation engine...",
  "multiplePrompt": "You will be given a YAML formatted input...",
  "subtitlePrompt": "You will be given a YAML formatted subtitles..."
}
```

Key prompt types:
- `systemPrompt`: Defines the AI's role and constraints
- `prompt`: Single-paragraph translation
- `multiplePrompt`: Batch translation with YAML format
- `subtitlePrompt`: Subtitle-specific translation with timing preservation

Sources: [dist/chrome/default_config.json:1-28]()

#### Language-Specific Overrides

The `langOverrides` array provides specialized prompts for specific language pairs:

```javascript
"langOverrides": [
  {
    "id": "auto2zh-CN",
    "systemPrompt": "你是一个专业的简体中文母语译者，需将文本流畅地翻译为简体中文...",
    "prompt": "翻译为简体中文（仅输出译文内容）：\n\n{{text}}"
  },
  {
    "id": "wyw2zh-CN",
    "systemPrompt": "你是一个精通古文的学者，只返回白话文",
    "prompt": "请将文言文用白话文解释:\n\n{{text}}"
  }
]
```

Override identifiers follow the pattern `{sourceLanguage}2{targetLanguage}`, where:
- `auto`: Auto-detected source language
- `zh-CN`: Simplified Chinese
- `zh-TW`: Traditional Chinese
- `wyw`: Classical Chinese (文言文)
- `ja`: Japanese
- `en`: English

Sources: [dist/chrome/default_config.json:1-28]()

#### OpenAI Service Configuration

```javascript
"openai": {
  "model": "gpt-4o-mini",
  "models": "gpt-5.1|gpt-5|gpt-5-chat|gpt-5-mini|gpt-4o-mini|gpt-4o",
  "proModel": "gpt-4.1-mini",
  "visible": true,
  "placeholderDelimiters": ["{", "}"],
  "immediateTranslationTextCount": 3000,
  "translationDebounce": 300,
  "interval": 1350,
  "requestTimeout": 101000,
  "systemPrompt": "You are a professional, authentic translation engine...",
  "prompt": "Translate the text to {{to}} Language...",
  "proLimit": 10
}
```

OpenAI variants:
- `openai`: Base service (custom API key)
- `openai-pro`: Pro tier using managed keys (`gpt-5-mini`)
- `openai-max`: Max tier with advanced models (`gpt-5.1`)
- `openai-custom`: User-configured custom endpoint

Sources: [dist/chrome/default_config.json:1-28]()

#### Claude Service Configuration

```javascript
"claude": {
  "visible": true,
  "extends": "ai",
  "model": "claude-3-5-haiku-20241022",
  "models": "claude-3-haiku-20240307|claude-3-5-sonnet-20240620|claude-3-opus-20240229",
  "placeholderDelimiters": ["{{", "}}", "code"],
  "requestTimeout": 101000,
  "interval": 1050,
  "limit": 0.3,
  "maxTextGroupLengthPerRequest": 1,
  "bodyConfigs": {
    "max_tokens": 2048
  },
  "headerConfigs": {
    "anthropic-version": "2023-06-01",
    "anthropic-dangerous-direct-browser-access": "true"
  },
  "proModel": "claude-3-5-haiku-20241022",
  "temperature": 0
}
```

Claude-specific features:
- `headerConfigs`: Required Anthropic API headers
- `anthropic-dangerous-direct-browser-access`: Enables browser-based API calls
- `limit: 0.3`: Conservative rate limit (0.3 requests/second)

Sources: [dist/chrome/default_config.json:1-28]()

#### Gemini Service Configuration

```javascript
"gemini": {
  "proModel": "gemini-2.0-flash",
  "model": "gemini-1.5-pro-latest",
  "models": "gemini-flash-latest|gemini-2.5-pro|gemini-2.5-flash",
  "visible": true,
  "placeholderDelimiters": ["{", "}"],
  "requestTimeout": 101000,
  "interval": 1050,
  "limit": 0.2,
  "bodyConfigs": {
    "generationConfig": {
      "temperature": 0,
      "topK": 1,
      "topP": 1,
      "maxOutputTokens": 2048
    },
    "safetySettings": [
      {
        "category": "HARM_CATEGORY_HARASSMENT",
        "threshold": "BLOCK_NONE"
      }
    ]
  }
}
```

Gemini-specific features:
- `safetySettings`: Disables content filtering for translation accuracy
- `generationConfig`: Low temperature (0) for deterministic output
- Model-specific overrides for thinking configuration

Sources: [dist/chrome/default_config.json:1-28]()

## Service Provider System

```mermaid
graph TB
    subgraph "Provider Types"
        FREE_PROVIDER["free Provider<br/>Public API keys<br/>Shared rate limits"]
        PRO_PROVIDER["pro Provider<br/>Managed API keys<br/>User quotas"]
        CUSTOM_PROVIDER["custom Provider<br/>User API keys<br/>No quotas"]
    end
    
    subgraph "Service Resolution"
        USER_CONFIG["User Config<br/>Selected service"]
        SUBSCRIPTION["Subscription Check<br/>isPro, isMax"]
        KEY_CHECK["API Key Check<br/>Custom services"]
        RESOLVED["Resolved Service<br/>API endpoint<br/>Authentication"]
    end
    
    subgraph "Request Routing"
        IMMERSIVE_API["Immersive Translate API<br/>api2.immersivetranslate.com"]
        DIRECT_API["Direct Provider API<br/>api.openai.com<br/>api.anthropic.com"]
        USER_ENDPOINT["User Endpoint<br/>Custom URL"]
    end
    
    USER_CONFIG --> SUBSCRIPTION
    SUBSCRIPTION --> KEY_CHECK
    KEY_CHECK --> RESOLVED
    
    FREE_PROVIDER --> IMMERSIVE_API
    PRO_PROVIDER --> IMMERSIVE_API
    CUSTOM_PROVIDER --> USER_ENDPOINT
    CUSTOM_PROVIDER --> DIRECT_API
    
    RESOLVED --> IMMERSIVE_API
    RESOLVED --> DIRECT_API
    RESOLVED --> USER_ENDPOINT
```

**Service Provider Resolution Flow**

The system routes requests based on provider type: free services use shared infrastructure, pro services use managed quotas, and custom services use user-provided endpoints.

Sources: [dist/chrome/default_config.json:1-28]()

### Free Service Providers

Free services are available to all users with shared rate limits:

```javascript
"google-free": {
  "type": "google",
  "group": "free",
  "extends": "google"
},
"zhipu-free": {
  "extends": "zhipu",
  "type": "zhipu",
  "group": "free",
  "name": "GLM-4 Flash",
  "model": "glm-4-flash-250414",
  "provider": "custom",
  "retry": 2,
  "apiUrl": "https://aigw1.immersivetranslate.com/api/paas/v4/chat/completions"
}
```

Free service characteristics:
- `apiUrl`: Routes through Immersive Translate proxy (`aigw1.immersivetranslate.com`)
- `retry: 2`: Automatic retry on failure
- Shared API keys managed by the extension

Sources: [dist/chrome/default_config.json:1-28]()

### Pro Service Providers

Pro services require subscription and provide higher quotas:

```javascript
"openai-pro": {
  "name": "GPT-5 mini",
  "type": "openai",
  "group": "pro",
  "proModel": "gpt-5-mini",
  "model": "gpt-4.1-mini",
  "extends": "openai",
  "provider": "pro",
  "visible": true,
  "limit": 10
},
"deepl-pro": {
  "name": "DeepL Pro",
  "type": "deepl",
  "group": "pro",
  "extends": "deepl",
  "provider": "pro",
  "visible": true,
  "limit": 8
}
```

Pro service features:
- `provider: "pro"`: Routes through subscription-managed endpoints
- `limit`: Higher rate limits (10 req/s for OpenAI, 8 for DeepL)
- `proModel`: Premium model selection
- Quota tracking per user account

Sources: [dist/chrome/default_config.json:1-28]()

### Custom Service Providers

Users can configure custom endpoints with their own API keys:

```javascript
"ollama": {
  "extends": "ai",
  "name": "Ollama",
  "model": "llama3.3",
  "models": "deepseek-chat|llama3.3|qwen2.5:7b",
  "provider": "custom",
  "limit": 5,
  "apiUrl": "http://localhost:11434/v1/chat/completions",
  "APIKEY": "ollama",
  "bodyConfigs": {
    "keep_alive": "5m"
  }
},
"azure-openai": {
  "extends": "ai",
  "model": "gpt-4o-mini",
  "provider": "custom",
  "apiUrl": "https://api.cognitive.microsofttranslator.com/"
}
```

Custom service features:
- User provides `apiUrl` and `APIKEY`
- No quota restrictions (user's own API limits apply)
- Supports local models (Ollama on `localhost:11434`)
- Flexible `bodyConfigs` for provider-specific parameters

Sources: [dist/chrome/default_config.json:1-28]()

## Request Configuration

### API Communication Parameters

```mermaid
graph LR
    subgraph "Request Config"
        URL["apiUrl<br/>Endpoint URL"]
        HEADERS["headerConfigs<br/>HTTP headers"]
        BODY["bodyConfigs<br/>Request body"]
        TIMEOUT["requestTimeout<br/>Timeout ms"]
    end
    
    subgraph "Rate Limiting"
        LIMIT["limit<br/>Requests/second"]
        INTERVAL["interval<br/>Milliseconds between"]
        RETRY["retry<br/>Retry attempts"]
    end
    
    subgraph "Batching"
        MAX_TEXT["maxTextLengthPerRequest<br/>Max chars per text"]
        MAX_GROUP["maxTextGroupLengthPerRequest<br/>Max texts per batch"]
        SEPARATOR["translationTextSeparator<br/>Batch delimiter"]
    end
    
    URL --> REQUEST["HTTP Request"]
    HEADERS --> REQUEST
    BODY --> REQUEST
    TIMEOUT --> REQUEST
    
    LIMIT --> QUEUE["Request Queue"]
    INTERVAL --> QUEUE
    RETRY --> QUEUE
    
    MAX_TEXT --> BATCH["Batch Processor"]
    MAX_GROUP --> BATCH
    SEPARATOR --> BATCH
    
    BATCH --> QUEUE
    QUEUE --> REQUEST
```

**Request Configuration Flow**

Request parameters control API communication, rate limiting, and text batching.

Sources: [dist/chrome/default_config.json:1-28]()

### Body Configuration

AI services use `bodyConfigs` to set model-specific parameters:

```javascript
"openai": {
  "bodyConfigs": {
    "temperature": 0,
    "max_tokens": 2048
  }
},
"gemini": {
  "bodyConfigs": {
    "generationConfig": {
      "temperature": 0,
      "topK": 1,
      "topP": 1,
      "maxOutputTokens": 2048
    },
    "safetySettings": [
      {
        "category": "HARM_CATEGORY_HARASSMENT",
        "threshold": "BLOCK_NONE"
      }
    ]
  }
}
```

Common parameters:
- `temperature`: 0 for deterministic translation
- `max_tokens` / `maxOutputTokens`: Output length limit
- `topK`, `topP`: Sampling parameters (set for consistency)
- `safetySettings`: Content filtering thresholds

Sources: [dist/chrome/default_config.json:1-28]()

### Model-Specific Overrides

The `modelsOverrides` array applies configuration changes for specific models:

```javascript
"modelsOverrides": [
  {
    "models": ["qwen3-.*", "Qwen3-.*"],
    "bodyConfigs": {
      "enable_thinking": false,
      "chat_template_kwargs": {
        "enable_thinking": false
      }
    }
  },
  {
    "models": ["gpt-5$", "gpt-5-mini", "gpt-5-nano"],
    "bodyConfigs": {
      "reasoning_effort": "minimal",
      "temperature.remove": ""
    }
  }
]
```

Override features:
- Regex pattern matching on model names
- `temperature.remove`: Removes the temperature parameter
- Model-specific API parameters (reasoning_effort, thinking configs)

Sources: [dist/chrome/default_config.json:1-28]()

## Text Processing Features

### Placeholder Protection System

Placeholders prevent specific text patterns from being translated:

```javascript
"google": {
  "placeholderDelimiters": ["{", "}"]
},
"bing": {
  "placeholderDelimiters": ["<code>", "</code>", "b"]
},
"deepl": {
  "placeholderDelimiters": ["{{", "}}", "b"]
}
```

The third parameter (`"b"` or `"code"`) indicates the tag type to wrap protected content:
- `"b"`: Uses `<b>` tags
- `"code"`: Uses `<code>` tags

Protected patterns include:
- Template variables: `{variable}`, `{{placeholder}}`
- Code blocks wrapped in delimiters
- Technical terms within specified boundaries

Sources: [dist/chrome/default_config.json:1-28]()

### Rich Text Translation

Rich text support preserves HTML structure during translation:

```javascript
"deepl": {
  "enableRichTranslate": true,
  "richIdName": "data-dl-uid",
  "richIdSymbol": "\"",
  "tag_handling": "smart",
  "html": "smart"
},
"bing": {
  "enableRichTranslate": true,
  "richTag": "c"
}
```

Rich text features:
- `enableRichTranslate`: Enables HTML-aware translation
- `richIdName`: Attribute name for segment mapping (`data-dl-uid`)
- `tag_handling: "smart"`: DeepL's intelligent tag preservation
- Different modes: `dualEnableRichTranslate`, `translationEnableRichTranslate`

Sources: [dist/chrome/default_config.json:1-28]()

### Text Batching Configuration

```mermaid
graph TB
    subgraph "Text Segmentation"
        INPUT["Input Text<br/>Long document"]
        SPLIT["Split by Paragraphs<br/>translationTextSeparator"]
        SEGMENTS["Text Segments<br/>Individual units"]
    end
    
    subgraph "Batch Formation"
        CHECK_LENGTH["Check Length<br/>maxTextLengthPerRequest"]
        CHECK_COUNT["Check Count<br/>maxTextGroupLengthPerRequest"]
        BATCH["Formed Batch<br/>API request unit"]
    end
    
    subgraph "Special Modes"
        SUBTITLE["Subtitle Mode<br/>maxTextGroupLengthPerRequestForSubtitle"]
        IMMEDIATE["Immediate Mode<br/>immediateTranslationTextCount"]
    end
    
    INPUT --> SPLIT
    SPLIT --> SEGMENTS
    SEGMENTS --> CHECK_LENGTH
    CHECK_LENGTH --> CHECK_COUNT
    CHECK_COUNT --> BATCH
    
    SEGMENTS --> SUBTITLE
    SEGMENTS --> IMMEDIATE
    SUBTITLE --> BATCH
    IMMEDIATE --> BATCH
```

**Text Batching Logic**

The system segments text into manageable batches based on length and count constraints, with specialized modes for subtitles and immediate translation.

Sources: [dist/chrome/default_config.json:1-28]()

Batching parameters:

```javascript
"openai": {
  "maxTextLengthPerRequest": 2000,
  "maxTextGroupLengthPerRequest": 1,
  "maxTextGroupLengthPerRequestForSubtitle": 3,
  "immediateTranslationTextCount": 3000,
  "translationTextSeparator": "\n\n%%\n\n"
},
"deepl": {
  "maxTextLengthPerRequest": 1800,
  "maxTextGroupLengthPerRequest": 50
}
```

Parameter meanings:
- `maxTextLengthPerRequest`: Maximum characters per individual text segment
- `maxTextGroupLengthPerRequest`: Maximum number of segments per API call
- `maxTextGroupLengthPerRequestForSubtitle`: Batch size for subtitle translation (often smaller for timing accuracy)
- `translationTextSeparator`: Delimiter between segments in batch (`%%` for parsing)

Sources: [dist/chrome/default_config.json:1-28]()

## Error Handling and Response Processing

### Error Pattern Detection

Services define regex patterns to identify and handle specific errors:

```javascript
"gemini": {
  "ignoreResRegexs": ["BlockedReasonProhibitedContent"]
},
"openai": {
  "ignoreResRegexs": [
    "^抱歉.*要求",
    "^I'm sorry, but I cannot",
    "地道的翻译引擎，你只返回译文，不含任何解释"
  ]
},
"zhipu": {
  "ignoreResRegexs": [
    "^系统检测到输入或生成内容可能包含不安全或敏感内容"
  ]
}
```

Error types:
- Content policy violations: Retry or fallback to different service
- Refusal patterns: AI refusing to translate (prompt needs adjustment)
- System safety checks: Content filtering false positives

Sources: [dist/chrome/default_config.json:1-28]()

### Response Cleaning

`removeResRegexs` cleans unwanted content from translation results:

```javascript
"ai": {
  "removeResRegexs": [
    "^\\<think\\>[\\s\\S]*\\<\\/think\\>",
    "翻译为简体中文（仅输出译文内容）：",
    "好吧，请把下一行内容翻译成简体中文"
  ]
}
```

Removed patterns include:
- Thinking tags from reasoning models: ``
- Echoed prompts: Translation instructions repeated in output
- Explanatory preambles: "Here is the translation:" prefixes

Sources: [dist/chrome/default_config.json:1-28]()

### Fallback Mechanisms

Services can enable fallback to alternative providers:

```javascript
"openai": {
  "enableFallback": true
},
"deepseek": {
  "enableFallback": true
}
```

When `enableFallback: true`:
1. Primary service request fails
2. Error pattern matching determines if fallback is appropriate
3. System tries alternative services from same tier
4. Fallback order defined in `detectionServiceOrder`

Sources: [dist/chrome/default_config.json:1-28]()

## Specialized Translation Modes

### Selection Translation

Configuration for selected text translation (word lookup and phrase translation):

```javascript
"selectionTranslation": {
  "enable": false,
  "urlPattern": {
    "matches": [],
    "excludeMatches": []
  },
  "triggerMode": "mini",
  "triggerModeForIcon": "hover",
  "proService": {
    "service": "openai-pro",
    "model": "gpt-5-mini"
  },
  "commonService": {
    "service": "zhipu-free",
    "model": "glm-4-flash"
  },
  "prompts": {
    "selectionSystemPrompt": "# Role Definition \nYou are a professional multilingual translation engine...",
    "selectionPrompt": "【Content to Translate】:\n\"{{text}}\""
  }
}
```

Selection-specific features:
- Separate prompts for dictionary vs. translation mode
- Different services for free vs. pro users
- JSON output format for structured word definitions
- Context-aware word analysis

Language-specific overrides for selection:

```javascript
"langOverrides": [
  {
    "id": "ja2zh-CN",
    "selectionSystemPrompt": "# Role Definition\nYou are a professional Japanese translation engine..."
  },
  {
    "id": "en2en",
    "selectionSystemPrompt": "# Role Definition \nYou are a professional English analysis engine..."
  }
]
```

Sources: [dist/chrome/default_config.json:1-28]()

### AI Writing Mode

Configuration for AI-assisted writing (email replies, content polishing):

```javascript
"aiWriting": {
  "enable": true,
  "prompts": {
    "summaryPrompt": "You are a professional {{ai_writing_scene}} analysis assistant...",
    "suggestionPrompt": "Your task is to generate exactly 3 concise, actionable reply suggestions...",
    "polishReplyPrompt": "You are a professional {{ai_writing_scene}} reply assistant...",
    "generalSystemPrompt": "You are a professional writing assistant..."
  },
  "promptStyle": {
    "length": {
      "selected": "auto",
      "options": ["auto", "short", "medium", "long"]
    },
    "formalityLevel": {
      "selected": "auto",
      "options": ["auto", "formal", "neutral", "casual"]
    },
    "tone": {
      "selected": "auto",
      "options": ["friendly", "kind", "enthusiastic", "caring"]
    }
  }
}
```

AI writing features:
- Context-aware reply generation
- Style customization (length, formality, tone)
- Scene-specific prompts (email, forum, chat)
- Content summarization and suggestion generation

Sources: [dist/chrome/default_config.json:1-28]()

## Service-Specific Integration Details

### Zhipu GLM Integration

```javascript
"zhipu": {
  "extends": "ai",
  "model": "glm-4-flash",
  "models": "glm-4.5|glm-4.5-air|glm-4-flash",
  "freeModels": ["glm-4-flash"],
  "provider": "custom",
  "limit": 10,
  "bodyConfigs": {
    "temperature": 0.01,
    "top_p": 0.1,
    "max_tokens": 2048
  },
  "apiUrl": "https://open.bigmodel.cn/api/paas/v4/chat/completions",
  "modelsOverrides.add": [
    {
      "models": ["glm-4.5", "glm-4.5.*"],
      "bodyConfigs": {
        "thinking": {
          "type": "disabled"
        }
      }
    }
  ]
}
```

Zhipu-specific features:
- Low temperature (0.01) and top_p (0.1) for consistency
- Thinking mode disabled for non-reasoning models
- Free model: `glm-4-flash`
- API endpoint: `open.bigmodel.cn`

Sources: [dist/chrome/default_config.json:1-28]()

### DeepSeek Integration

```javascript
"deepseek": {
  "visible": true,
  "extends": "ai",
  "name": "Deepseek",
  "model": "deepseek-chat",
  "models": "deepseek-chat|deepseek-reasoner",
  "limit": 10,
  "apiUrl": "https://api.deepseek.com/chat/completions",
  "provider": "custom",
  "proModel": "deepseek-chat",
  "enableFallback": true,
  "requestTimeout": 200000
}
```

DeepSeek features:
- Extended timeout (200s) for reasoning models
- Reasoning-specific model: `deepseek-reasoner`
- Fallback enabled for reliability
- Used in pro tier: `deepseek-pro`

Sources: [dist/chrome/default_config.json:1-28]()

### Ollama Local Model Integration

```javascript
"ollama": {
  "extends": "ai",
  "name": "Ollama",
  "model": "llama3.3",
  "models": "deepseek-chat|llama3.3|qwen2.5:7b",
  "provider": "custom",
  "limit": 5,
  "apiUrl": "http://localhost:11434/v1/chat/completions",
  "APIKEY": "ollama",
  "bodyConfigs": {
    "keep_alive": "5m"
  },
  "modelsOverrides.add": [
    {
      "models": ["deepseek-r1:.+b"],
      "bodyConfigs": {
        "think": "false"
      }
    }
  ]
}
```

Ollama-specific features:
- Local endpoint: `localhost:11434`
- `keep_alive: "5m"`: Model stays loaded for 5 minutes
- Supports quantized models (1.5b, 8b, 14b, 32b variants)
- No API key required (placeholder: "ollama")

Sources: [dist/chrome/default_config.json:1-28]()

### Silicon Cloud Free Tier

```javascript
"siliconcloud-free": {
  "type": "siliconcloud",
  "group": "free",
  "extends": "siliconcloud",
  "provider": "custom",
  "model": "THUDM/glm-4-9b-chat",
  "models": "Qwen/Qwen2.5-7B-Instruct|THUDM/glm-4-9b-chat",
  "modelsHidden": true,
  "retry": 2
}
```

Silicon Cloud provides free access to open-source models:
- Models: Qwen, GLM-4
- API endpoint: `api.siliconflow.cn`
- Model selector hidden in UI for simplicity
- 2 automatic retries on failure

Sources: [dist/chrome/default_config.json:1-28]()

## Service Tier Matrix

| Service | Free Model | Pro Model | Max Model | Provider | Features |
|---------|-----------|-----------|-----------|----------|----------|
| **Google** | ✓ (google-free) | - | - | free | Browser API, Rich text |
| **Bing** | ✓ (bing-free) | - | - | free | Rich text, Code preservation |
| **DeepL** | - | DeepL Pro | - | pro | Smart tags, 50K chars |
| **OpenAI** | - | gpt-5-mini | gpt-5.1 | pro | Reasoning, Context |
| **Claude** | - | claude-4.5-haiku | claude-4.5-sonnet | pro | Long context |
| **Gemini** | - | gemini-2.5-flash | gemini-3-pro | pro | Thinking, Safety off |
| **DeepSeek** | - | deepseek-chat | - | pro | Reasoning mode |
| **Zhipu** | glm-4-flash | GLM-4.6 | - | custom/pro | Low temp, Chinese |
| **Silicon Cloud** | ✓ (Qwen, GLM) | - | - | custom | Open-source models |
| **Ollama** | ✓ (local) | - | - | custom | Local deployment |

**Service Tier and Model Matrix**

Sources: [dist/chrome/default_config.json:1-28]()

## Configuration Version Management

Services use versioned additions for backward compatibility:

```javascript
"deepl.add_v.[1.7.8]": {
  "tag_handling": "smart",
  "enableRichTranslate": false
},
"gemini.add_v.[1.3.4]": {
  "extends": "ai",
  "translationTextSeparator": "\n\n%%\n\n"
},
"openai.add_v.[1.3.4]": {
  "extends": "ai",
  "maxTextGroupLengthPerRequest": 1
}
```

Version notation:
- `add_v.[X.Y.Z]`: Configuration added in version X.Y.Z
- Allows gradual rollout of new features
- Merges with base configuration at runtime
- Example: `add_v.[1.7.8]` = added in version 1.7.8

Sources: [dist/chrome/default_config.json:1-28]()

## Advanced Configuration Merging

The `advanceMergeConfig` system applies conditional configuration based on runtime conditions:

```javascript
"advanceMergeConfig": [
  {
    "condition": "isPro==true",
    "advanceConfig": {
      "translationServices.add": {
        "deepl.add_v.[1.21.7]": {
          "provider": "pro"
        },
        "deepseek.add_v.[1.21.7]": {
          "provider": "pro"
        }
      }
    }
  },
  {
    "condition": "abTagNumber<10",
    "advanceConfig": {
      "translationServices.add_v.[1.12.9]": {
        "siliconcloud.add_v.[1.12.9]": {
          "model": "Qwen/Qwen3-8B"
        }
      }
    }
  }
]
```

Conditional merge features:
- A/B testing: `abTagNumber<10` for feature rollout
- Subscription-based: `isPro==true`, `isMax==true`
- Platform detection: `platform==safari`
- Version gating: `versionNumber > 12006`
- Installation time: `installedAtTimestamp<1754438400000`

Sources: [dist/chrome/default_config.json:1-28]()

---

