<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/pyvideotrans · page 6 Translation System · fetched 2026-11-17 -->

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/language/en.json](videotrans/language/en.json)
- [videotrans/language/zh.json](videotrans/language/zh.json)
- [videotrans/recognition/__init__.py](videotrans/recognition/__init__.py)
- [videotrans/recognition/_gemini.py](videotrans/recognition/_gemini.py)
- [videotrans/translator/__init__.py](videotrans/translator/__init__.py)
- [videotrans/translator/_ai302.py](videotrans/translator/_ai302.py)
- [videotrans/translator/_azure.py](videotrans/translator/_azure.py)
- [videotrans/translator/_chatgpt.py](videotrans/translator/_chatgpt.py)
- [videotrans/translator/_gemini.py](videotrans/translator/_gemini.py)
- [videotrans/translator/_huoshan.py](videotrans/translator/_huoshan.py)
- [videotrans/translator/_localllm.py](videotrans/translator/_localllm.py)
- [videotrans/tts/__init__.py](videotrans/tts/__init__.py)

</details>



## Purpose and Scope

The Translation System provides a unified interface for text translation across multiple translation providers, supporting both traditional translation APIs and modern Large Language Model (LLM) services. This system serves as the central translation orchestrator for the video translation pipeline, handling subtitle text translation from source to target languages.

For information about the overall video processing workflow, see [TransCreate Workflow Orchestration](#4.1). For details on the orchestration logic, see [Translation Service Orchestration](#6.1).

## Translation Service Architecture

The translation system uses a centralized dispatcher pattern that routes translation requests to appropriate providers based on configuration and language requirements.

Title: Translation Provider Dispatch Architecture
```mermaid
graph TB
    subgraph "Translation Entry Point"
        RunFunc["translator.run()"]
        TransType["translate_type (index)"]
        TextList["text_list (srt items)"]
    end
    
    subgraph "Validation Layer"
        IsAllow["is_allow_translate()"]
        SourceTarget["get_source_target_code()"]
        LangValidation["Language code validation"]
    end
    
    subgraph "Traditional Translation APIs"
        Google["_google.Google"]
        Microsoft["_microsoft.Microsoft"] 
        Baidu["_baidu.Baidu"]
        DeepL["_deepl.DeepL"]
        Tencent["_tencent.Tencent"]
    end
    
    subgraph "LLM Translation Services"
        ChatGPT["_chatgpt.ChatGPT"]
        Gemini["_gemini.Gemini"]
        AzureGPT["_azure.AzureGPT"]
        LocalLLM["_localllm.LocalLLM"]
        ZhipuAI["_zhipuai.ZhipuAI"]
        HuoShan["_huoshan.HuoShan"]
    end
    
    subgraph "Self-Hosted & Specialized"
        DeepLX["_deeplx.DeepLX"]
        Libre["_libre.Libre"]
        TransAPI["_transapi.TransAPI"]
        CambAI["_camb.Camb"]
    end
    
    RunFunc --> IsAllow
    RunFunc --> SourceTarget
    IsAllow --> LangValidation
    
    RunFunc --> Google
    RunFunc --> Microsoft
    RunFunc --> Baidu
    RunFunc --> DeepL
    RunFunc --> Tencent
    
    RunFunc --> ChatGPT
    RunFunc --> Gemini
    RunFunc --> AzureGPT
    RunFunc --> LocalLLM
    RunFunc --> ZhipuAI
    RunFunc --> HuoShan
    
    RunFunc --> DeepLX
    RunFunc --> Libre
    RunFunc --> TransAPI
    RunFunc --> CambAI
```
**Sources:** [videotrans/translator/__init__.py:11-90](), [videotrans/translator/__init__.py:714-825]()

## Translation Provider Registry

The system maintains a centralized registry of translation providers using indices and `ChannelProvider` metadata.

| Provider Index | Provider Name | Type | Key Configuration Parameter |
|----------------|---------------|------|-----------------------------|
| `GOOGLE_INDEX` (0) | Google | Traditional | None (free) |
| `CHATGPT_INDEX` (3) | OpenAI ChatGPT | LLM | `chatgpt_key` |
| `DEEPL_INDEX` (16) | DeepL | Traditional | `deepl_authkey` |
| `GEMINI_INDEX` (5) | Gemini AI | LLM | `gemini_key` |
| `LOCALLLM_INDEX` (8) | Local LLM | LLM | `localllm_api` |
| `ZIJIE_INDEX` (13) | VolcEngine LLM | LLM | `zijiehuoshan_key` |
| `BAIDU_INDEX` (15) | Baidu | Traditional | `baidu_miyue` |

The `AI_TRANS_CHANNELS` list specifically tracks which providers are LLM-based to apply prompt-based translation logic and glossary injection.

**Sources:** [videotrans/translator/__init__.py:11-57](), [videotrans/translator/__init__.py:60-90]()

## Language Code Management

The translation system implements a sophisticated language code mapping system to handle different provider requirements. The `LANG_CODE` dictionary maps internal language keys to provider-specific formats.

Title: Language Code Mapping Flow
```mermaid
graph LR
    subgraph "Internal Keys"
        ZHC["zh-cn"]
        EN["en"]
        JA["ja"]
    end
    
    subgraph "Resolution"
        LANGCODE["LANG_CODE Dictionary"]
    end
    
    subgraph "Provider-Specific Targets"
        GoogleCode["Index 0: Google (zh-cn)"]
        SubEmbed["Index 1: Subtitle (zho)"] 
        BaiduCode["Index 2: Baidu (zh)"]
        DeepLCode["Index 3: DeepL (ZH-HANS)"]
        AICode["Index 7: AI (Simplified Chinese)"]
        MicrosoftCode["Index 6: Microsoft (zh-Hans)"]
    end
    
    ZHC --> LANGCODE
    EN --> LANGCODE
    JA --> LANGCODE
    
    LANGCODE --> GoogleCode
    LANGCODE --> SubEmbed
    LANGCODE --> BaiduCode
    LANGCODE --> DeepLCode
    LANGCODE --> AICode
    LANGCODE --> MicrosoftCode
```

The `LANG_CODE` list structure (containing 11+ variants) ensures that the same language is correctly identified by services ranging from traditional APIs (using ISO codes) to LLMs (using natural language names).

**Sources:** [videotrans/translator/__init__.py:158-184](), [videotrans/translator/__init__.py:107-143]()

## Provider Categories and Implementation

### Traditional Translation APIs
Traditional providers implement direct API calls to established translation services. These often require specific language codes and API keys.
For details, see [Traditional Translation APIs](#6.3).

### LLM-Based Translation Services
LLM providers use natural language prompts for contextual translation. Many of these (ChatGPT, Azure, LocalLLM, DeepSeek, etc.) inherit from `OpenAICampat` to reuse standard OpenAI-style request logic.
For details, see [LLM-based Translation Services](#6.2).

### Specialized and Custom Services
- **Camb.ai** (`_camb.Camb`): Integrated for specialized high-fidelity translation.
- **TransAPI** (`_transapi.TransAPI`): Allows users to define custom API endpoints for translation.

**Sources:** [videotrans/translator/_openaicompat.py:1-20](), [videotrans/translator/_chatgpt.py:11-18](), [videotrans/translator/_gemini.py:14-23]()

## Configuration and Validation

The system implements comprehensive validation via `is_allow_translate()`. This function checks if the required `params` (like `chatgpt_key` or `baidu_miyue`) are present before initiating a task. If a key is missing, it triggers the corresponding configuration window (`winform.get_win().openwin()`).

**Sources:** [videotrans/translator/__init__.py:531-695](), [videotrans/translator/__init__.py:149-156]()

## Integration Points

The Translation System integrates with other components through:
- **Task Pipeline**: Called during the `trans` stage of the 9-stage video processing pipeline in `TransCreate`.
- **Glossary System**: Injects user-defined terms into LLM prompts via `tools.get_prompt()`.
- **MD5 Caching**: `BaseTrans` handles caching of translated segments to prevent redundant API calls and save costs.

For details on orchestration and caching, see [Translation Service Orchestration](#6.1).

**Sources:** [videotrans/translator/_base.py:1-50](), [videotrans/translator/_gemini.py:21-22]()

---

