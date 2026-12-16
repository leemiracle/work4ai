<!-- source: DeepWiki mcp.deepwiki.com · repo PDFMathTranslate/PDFMathTranslate · page 4 Translation Services · fetched 2026-11-19 -->

# Translation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/pdf2zh.py](pdf2zh/pdf2zh.py)
- [pdf2zh/translator.py](pdf2zh/translator.py)

</details>



This document describes the translation services layer in PDFMathTranslate, which provides a plugin architecture for integrating 20+ translation backends ranging from free web services to commercial APIs to local LLM deployments. For information about how to configure specific services, see [Service Configuration](#4.1). For details on custom prompt templates, see [Custom Prompts](#4.5).

The translation services layer abstracts all translation backends behind a common `BaseTranslator` interface, enabling runtime selection and transparent caching. This design allows users to choose services based on quality requirements, cost constraints, privacy needs, and network availability.

## Abstract Translator Interface

All translation services in PDFMathTranslate implement the `BaseTranslator` abstract base class, which defines the core translation contract. The class provides cache management, configuration handling, and language mapping capabilities that all concrete translators inherit.

### BaseTranslator Class Structure

```mermaid
classDiagram
    class BaseTranslator {
        +String name
        +Dict envs
        +Dict lang_map
        +Boolean CustomPrompt
        +String lang_in
        +String lang_out
        +String model
        +Boolean ignore_cache
        +TranslationCache cache
        +__init__(lang_in, lang_out, model, ignore_cache)
        +set_envs(envs)
        +translate(text, ignore_cache) String
        +do_translate(text) String*
        +prompt(text, prompt_template) List
        +add_cache_impact_parameters(k, v)
        +get_formular_placeholder(id) String
        +get_rich_text_left_placeholder(id) String
        +get_rich_text_right_placeholder(id) String
    }
    
    class TranslationCache {
        +String service_name
        +Dict params
        +get(text) String
        +set(text, translation)
        +add_params(k, v)
    }
    
    class ConfigManager {
        +get_translator_by_name(name) Dict
        +set_translator_by_name(name, envs)
    }
    
    BaseTranslator --> TranslationCache : "uses"
    BaseTranslator --> ConfigManager : "uses"
```

**Sources:** [pdf2zh/translator.py:39-165](), [pdf2zh/cache.py:1-125](), [pdf2zh/config.py:1-60]()

The `BaseTranslator` class defines several key methods:

- `translate(text, ignore_cache)`: Entry point for all translations. Checks cache before calling `do_translate()`. [pdf2zh/translator.py:89-102]()
- `do_translate(text)`: Abstract method that concrete translators must implement with their actual translation logic. [pdf2zh/translator.py:104-110]()
- `set_envs(envs)`: Merges environment variables from multiple sources (class defaults, `ConfigManager`, OS environment, explicit arguments). [pdf2zh/translator.py:62-79]()
- `prompt(text, prompt_template)`: Generates message arrays for LLM-based translators, with customizable templates. [pdf2zh/translator.py:112-149]()
- Placeholder methods: `get_formular_placeholder()`, `get_rich_text_left_placeholder()`, `get_rich_text_right_placeholder()` provide translation-safe markers for formulas and rich text. [pdf2zh/translator.py:154-165]()

Each translator instance maintains a `TranslationCache` object keyed by service name, language pair, model, and any additional parameters that affect translation quality (e.g., temperature, custom prompts). [pdf2zh/translator.py:53-60]()

**Sources:** [pdf2zh/translator.py:40-165]()

## Service Categories

PDFMathTranslate integrates 23 concrete translator implementations organized into five functional categories:

| Category | Service Name | Class | Authentication | Custom Prompt |
|----------|-------------|-------|----------------|---------------|
| **Free Services** | Google | `GoogleTranslator` | None | No |
| | Bing | `BingTranslator` | None | No |
| **Commercial Cloud APIs** | DeepL | `DeepLTranslator` | `DEEPL_AUTH_KEY` | No |
| | DeepLX | `DeepLXTranslator` | `DEEPLX_ACCESS_TOKEN` (optional) | No |
| | Azure Translator | `AzureTranslator` | `AZURE_API_KEY` | No |
| | Tencent | `TencentTranslator` | `TENCENTCLOUD_SECRET_ID/KEY` | No |
| **OpenAI-Compatible APIs** | OpenAI | `OpenAITranslator` | `OPENAI_API_KEY` | Yes |
| | Azure OpenAI | `AzureOpenAITranslator` | `AZURE_OPENAI_API_KEY` | Yes |
| | Gemini | `GeminiTranslator` | `GEMINI_API_KEY` | Yes |
| | Zhipu | `ZhipuTranslator` | `ZHIPU_API_KEY` | Yes |
| | ModelScope | `ModelScopeTranslator` | `MODELSCOPE_API_KEY` | Yes |
| | Silicon | `SiliconTranslator` | `SILICON_API_KEY` | Yes |
| | 302.AI | `X302AITranslator` | `X302AI_API_KEY` | Yes |
| | Grok | `GrokTranslator` | `GROK_API_KEY` | Yes |
| | Groq | `GroqTranslator` | `GROQ_API_KEY` | Yes |
| | Deepseek | `DeepseekTranslator` | `DEEPSEEK_API_KEY` | Yes |
| | Qwen-MT | `QwenMtTranslator` | `ALI_API_KEY` | Yes |
| | Generic OpenAI | `OpenAIlikedTranslator` | `OPENAILIKED_API_KEY` | Yes |
| **Local/Self-Hosted** | Ollama | `OllamaTranslator` | None (local) | Yes |
| | Xinference | `XinferenceTranslator` | None (local) | Yes |
| | Argos Translate | `ArgosTranslator` | None (offline) | No |
| **Specialized Platforms** | AnythingLLM | `AnythingLLMTranslator` | `AnythingLLM_APIKEY` | Yes |
| | Dify | `DifyTranslator` | `DIFY_API_KEY` | No |

**Sources:** [pdf2zh/translator.py:167-1078]()

### Free Services

Free services require no authentication but have limitations on text length and rate limits:

- **GoogleTranslator**: Uses Google Translate's public mobile endpoint with a 5000-character limit per request. Employs web scraping to extract translations from HTML responses. [pdf2zh/translator.py:167-194]()
- **BingTranslator**: Uses Bing Translator's public API with a 1000-character limit. Dynamically extracts session tokens (IG, IID, key, token) from the webpage before each translation. [pdf2zh/translator.py:197-236]()

**Sources:** [pdf2zh/translator.py:167-236]()

### Commercial Cloud APIs

Commercial services provide higher quality translations with dedicated APIs:

- **DeepLTranslator**: Uses the official DeepL Python SDK. Supports source and target language specification with high-quality neural machine translation. [pdf2zh/translator.py:239-266]()
- **DeepLXTranslator**: Connects to DeepLX API endpoints (free or self-hosted). Optional access token authentication. [pdf2zh/translator.py:539-573]()
- **AzureTranslator**: Uses Azure Cognitive Services Text Translation API with the official Python SDK. Configurable endpoint for global or China regions. [pdf2zh/translator.py:269-293]()
- **TencentTranslator**: Integrates with Tencent Cloud Machine Translation service. Supports credential-based authentication with automatic credential discovery. [pdf2zh/translator.py:718-749]()

**Sources:** [pdf2zh/translator.py:239-749]()

### OpenAI-Compatible APIs

Nine LLM-based services share a common OpenAI-compatible interface through inheritance from `OpenAITranslator`:

```mermaid
graph TB
    OpenAITranslator["OpenAITranslator<br/>(base implementation)"]
    
    AzureOpenAITranslator["AzureOpenAITranslator<br/>Azure endpoint + deployment"]
    GeminiTranslator["GeminiTranslator<br/>Gemini via OpenAI API"]
    ZhipuTranslator["ZhipuTranslator<br/>Zhipu BigModel API"]
    ModelScopeTranslator["ModelScopeTranslator<br/>ModelScope inference API"]
    SiliconTranslator["SiliconTranslator<br/>SiliconFlow API"]
    X302AITranslator["X302AITranslator<br/>302.AI platform"]
    GrokTranslator["GrokTranslator<br/>X.AI Grok models"]
    GroqTranslator["GroqTranslator<br/>Groq fast inference"]
    DeepseekTranslator["DeepseekTranslator<br/>Deepseek models"]
    QwenMtTranslator["QwenMtTranslator<br/>Alibaba Qwen-MT specialized"]
    OpenAIlikedTranslator["OpenAIlikedTranslator<br/>Generic OpenAI API compatible"]
    
    OpenAITranslator --> AzureOpenAITranslator
    OpenAITranslator --> GeminiTranslator
    OpenAITranslator --> ZhipuTranslator
    OpenAITranslator --> ModelScopeTranslator
    OpenAITranslator --> SiliconTranslator
    OpenAITranslator --> X302AITranslator
    OpenAITranslator --> GrokTranslator
    OpenAITranslator --> GroqTranslator
    OpenAITranslator --> DeepseekTranslator
    OpenAITranslator --> QwenMtTranslator
    OpenAITranslator --> OpenAIlikedTranslator
```

**Sources:** [pdf2zh/translator.py:399-1078]()

The `OpenAITranslator` base class provides:
- Temperature control (set to 0 by default to prevent random sampling from breaking formula markers) [pdf2zh/translator.py:421]()
- Chain-of-thought filtering using regex to remove `<think>` blocks [pdf2zh/translator.py:452-456]()
- Custom prompt template support via the `prompt()` method [pdf2zh/translator.py:112-149]()
- Rate limit retry logic using the `tenacity` library with exponential backoff [pdf2zh/translator.py:436-439]()
- Formula placeholder customization using `{{v0}}`, `{{v1}}` notation [pdf2zh/translator.py:458-465]()

**Sources:** [pdf2zh/translator.py:399-466]()

### Local/Self-Hosted Services

Three services enable offline or local deployment:

- **OllamaTranslator**: Connects to a local Ollama server (default `http://127.0.0.1:11434`). Dynamically adjusts `num_predict` token limit based on input length. [pdf2zh/translator.py:296-352]()
- **XinferenceTranslator**: Connects to Xinference model server. Supports semicolon-separated model fallback list for robustness. [pdf2zh/translator.py:355-396]()
- **ArgosTranslator**: Fully offline neural machine translation. Automatically downloads and installs language pair packages on first use. [pdf2zh/translator.py:834-883]()

**Sources:** [pdf2zh/translator.py:296-396](), [pdf2zh/translator.py:834-883]()

## Translation Flow with Caching

The translation process follows a consistent flow across all service implementations:

```mermaid
sequenceDiagram
    participant App as "CLI/GUI<br/>(pdf2zh.py)"
    participant Conv as "TranslateConverter<br/>(converter.py)"
    participant Trans as "BaseTranslator<br/>(translator.py)"
    participant Cache as "TranslationCache<br/>(cache.py)"
    participant Service as "Translation Service<br/>(API/Local)"
    
    App->>Conv: "translate(pdf, service, lang_out)"
    Conv->>Trans: "translate(text_block)"
    
    alt ignore_cache = False
        Trans->>Cache: "get(text)"
        alt Cache Hit
            Cache-->>Trans: "cached_translation"
            Trans-->>Conv: "cached_translation"
        else Cache Miss
            Trans->>Service: "do_translate(text)"
            Service-->>Trans: "translation"
            Trans->>Cache: "set(text, translation)"
            Trans-->>Conv: "translation"
        end
    else ignore_cache = True
        Trans->>Service: "do_translate(text)"
        Service-->>Trans: "translation"
        Trans->>Cache: "set(text, translation)"
        Trans-->>Conv: "translation"
    end
    
    Conv-->>App: "translated_pdf"
```

**Sources:** [pdf2zh/translator.py:89-102](), [pdf2zh/pdf2zh.py:255-300](), [pdf2zh/cache.py:75-103]()

The cache system generates cache keys from:
1. Service name (e.g., `"openai"`, `"deepl"`)
2. Language pair (`lang_in`, `lang_out`)
3. Model identifier
4. Additional quality-affecting parameters (temperature, custom prompts, etc.)

**Sources:** [pdf2zh/cache.py:18-39](), [pdf2zh/translator.py:53-60](), [pdf2zh/translator.py:81-88]()

## Configuration Management

Translator configuration follows a precedence system managed by `set_envs()`:

```mermaid
graph LR
    ClassDefaults["Class Defaults<br/>(translator.py:envs)"]
    ConfigFile["config.json<br/>(ConfigManager)"]
    EnvVars["Environment Variables<br/>(os.environ)"]
    ExplicitArgs["Explicit Arguments<br/>(function params)"]
    
    ClassDefaults -->|"Override"| ConfigFile
    ConfigFile -->|"Override"| EnvVars
    EnvVars -->|"Override"| ExplicitArgs
    
    ExplicitArgs -->|"Final Config"| TranslatorInstance["Translator Instance"]
```

**Sources:** [pdf2zh/translator.py:62-80](), [pdf2zh/config.py:1-60]()

## Language Mapping

Some services require language code transformations. The `lang_map` class attribute provides bidirectional mappings. For example, Google maps `zh` to `zh-CN` [pdf2zh/translator.py:168](), while Bing maps it to `zh-Hans` [pdf2zh/translator.py:199]().

Language mapping occurs in the `__init__()` method:
```python
lang_in = self.lang_map.get(lang_in.lower(), lang_in)
lang_out = self.lang_map.get(lang_out.lower(), lang_out)
```
[pdf2zh/translator.py:46-47]()

## Custom Prompt Support

Translators with `CustomPrompt = True` support user-defined prompt templates via Python's `string.Template` system. The `prompt()` method substitutes variables `${lang_in}`, `${lang_out}`, and `${text}`. [pdf2zh/translator.py:112-149]()

For details, see [Custom Prompts](#4.5).

## Formula and Rich Text Placeholders

To protect formulas and rich text from translation, PDFMathTranslate replaces them with placeholders before sending text to translators. [pdf2zh/translator.py:154-165]()

- `get_formular_placeholder(id)`: Combined placeholder (default: `<b{id}></b{id}>`)
- `get_rich_text_left_placeholder(id)`: Opening marker (default: `<b{id}>`)
- `get_rich_text_right_placeholder(id)`: Closing marker (default: `</b{id}>`)

`OpenAITranslator` overrides these to use `{{v0}}`, `{{v1}}` notation. [pdf2zh/translator.py:458-465]()

---

