<!-- source: DeepWiki mcp.deepwiki.com · repo GaiZhenbiao/ChuanhuChatGPT · page 7 Internationalization and Localization · fetched 2026-11-19 -->

# Internationalization and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locale/en_US.json](locale/en_US.json)
- [locale/ja_JP.json](locale/ja_JP.json)
- [locale/ko_KR.json](locale/ko_KR.json)
- [locale/ru_RU.json](locale/ru_RU.json)
- [locale/sv_SE.json](locale/sv_SE.json)
- [locale/vi_VN.json](locale/vi_VN.json)

</details>



This document covers the internationalization (i18n) and localization (l10n) system used in Chuanhu Chat. The system provides multi-language support for the user interface, error messages, configuration prompts, and model descriptions. For information about user interface components and styling, see [User Interface System](#3).

## Overview

Chuanhu Chat implements a JSON-based translation system that supports multiple languages through locale files. The system uses Chinese text as translation keys and provides localized strings for six languages. All translations are stored in individual JSON files within the `locale/` directory and are integrated into the Gradio interface to provide a fully localized user experience.

## Translation File Structure

The localization system is organized around individual JSON files for each supported language:

```mermaid
graph LR
    LocaleDir["locale/"]
    LocaleDir --> EnUS["en_US.json"]
    LocaleDir --> JaJP["ja_JP.json"] 
    LocaleDir --> KoKR["ko_KR.json"]
    LocaleDir --> RuRU["ru_RU.json"]
    LocaleDir --> SvSE["sv_SE.json"]
    LocaleDir --> ViVN["vi_VN.json"]
    
    EnUS --> UIText["UI Labels & Messages"]
    EnUS --> ErrorMsg["Error Messages"]
    EnUS --> ConfigText["Configuration Prompts"]
    EnUS --> ModelDesc["Model Descriptions"]
```

**Sources:** [locale/en_US.json:1-288](), [locale/ja_JP.json:1-202](), [locale/ko_KR.json:1-201](), [locale/ru_RU.json:1-201](), [locale/sv_SE.json:1-201](), [locale/vi_VN.json:1-201]()

## Supported Languages

The system currently supports six languages with their respective locale identifiers:

| Language | Locale Code | File | Translation Coverage |
|----------|-------------|------|---------------------|
| English (US) | `en_US` | `en_US.json` | Complete (288 entries) |
| Japanese | `ja_JP` | `ja_JP.json` | Comprehensive (202 entries) |
| Korean | `ko_KR` | `ko_KR.json` | Comprehensive (201 entries) |
| Russian | `ru_RU` | `ru_RU.json` | Comprehensive (201 entries) |
| Swedish | `sv_SE` | `sv_SE.json` | Comprehensive (201 entries) |
| Vietnamese | `vi_VN` | `vi_VN.json` | Comprehensive (201 entries) |

**Sources:** [locale/en_US.json:1](), [locale/ja_JP.json:1](), [locale/ko_KR.json:1](), [locale/ru_RU.json:1](), [locale/sv_SE.json:1](), [locale/vi_VN.json:1]()

## Translation Key System

### Key Structure

The translation system uses Chinese text as the primary key, with translations provided as values. This approach allows for intuitive key identification and maintains consistency across all locale files:

```mermaid
graph TD
    ChineseKey["Chinese Text Key<br/>川虎Chat"]
    ChineseKey --> EnTrans["English: 'Chuanhu Chat'"]
    ChineseKey --> JaTrans["Japanese: '川虎Chat'"]
    ChineseKey --> KoTrans["Korean: 'Chuanhu Chat'"]
    ChineseKey --> RuTrans["Russian: 'Chuanhu Чат'"]
    ChineseKey --> SvTrans["Swedish: 'Chuanhu Chat'"]
    ChineseKey --> ViTrans["Vietnamese: 'Chuanhu Chat'"]
```

**Sources:** [locale/en_US.json:79](), [locale/ja_JP.json:79](), [locale/ko_KR.json:79](), [locale/ru_RU.json:79](), [locale/sv_SE.json:79](), [locale/vi_VN.json:79]()

### Translation Categories

The translation keys are organized into several functional categories:

#### User Interface Elements
- Application titles and branding
- Button labels and menu items
- Dialog box messages and prompts
- Status indicators and notifications

Examples from [locale/en_US.json:1-288]():
- `"川虎Chat 🚀": "Chuanhu Chat 🚀"`
- `"🧹 新的对话": "🧹 New Dialogue"`
- `"💾 保存对话": "💾 Save Dialog"`

#### Configuration and Setup
- Interactive setup prompts
- API configuration messages
- Network and proxy settings
- User account management

Examples from [locale/en_US.json:15-48]():
- `"如果不设置，将无法使用GPT模型和知识库在线索引功能...": "If not set, you will not be able to use the GPT model and the knowledge base online indexing function..."`
- `"是否设置 HTTP 代理？[Y/N]：": "Do you want to set up an HTTP proxy? [Y/N]:"`

#### Error Messages and Notifications
- API error responses
- Network connectivity issues
- File upload and processing errors
- Authentication and authorization messages

Examples from [locale/en_US.json:79-89]():
- `"API key为空，请检查是否输入正确。": "API key is empty, check whether it is entered correctly."`
- `"SSL错误，无法获取对话。": "SSL error, unable to get dialogue."`

#### Model Descriptions
- Detailed descriptions for each supported LLM
- Model capabilities and specifications
- Usage recommendations and limitations

Examples from [locale/en_US.json:260-287]():
- `"gpt4turbo_description": "GPT-4 Turbo is a multimodal large language model..."`
- `"claude3_opus_description": "Claude3 Opus is a multimodal large language model..."`

**Sources:** [locale/en_US.json:142-143](), [locale/en_US.json:260-287](), [locale/en_US.json:15-48](), [locale/en_US.json:79-89]()

## Integration with Application Components

### Gradio Interface Integration

The localization system integrates with the Gradio web interface to provide runtime language switching and localized content rendering:

```mermaid
graph TB
    GradioUI["Gradio Web Interface<br/>ChuanhuChatbot.py"]
    LocaleLoader["Locale Loading System"]
    LocaleFiles["Locale JSON Files"]
    
    GradioUI --> LocaleLoader
    LocaleLoader --> LocaleFiles
    
    LocaleFiles --> EnUS["en_US.json"]
    LocaleFiles --> JaJP["ja_JP.json"]
    LocaleFiles --> Others["Other Locales..."]
    
    LocaleLoader --> UIRender["UI Component Rendering"]
    LocaleLoader --> ErrorHandle["Error Message Display"]
    LocaleLoader --> ConfigWiz["Configuration Wizard"]
    
    UIRender --> ButtonLabels["Button Labels"]
    UIRender --> MenuItems["Menu Items"]
    UIRender --> StatusText["Status Messages"]
```

**Sources:** [locale/en_US.json:1-288](), [locale/ja_JP.json:1-202]()

### Configuration System Localization

The configuration setup wizard extensively uses the localization system to provide multi-language support for interactive configuration:

```mermaid
graph LR
    ConfigSetup["Configuration Setup<br/>modules/config.py"]
    LocaleKeys["Translation Keys"]
    
    ConfigSetup --> APISetup["API Configuration"]
    ConfigSetup --> NetworkSetup["Network Setup"] 
    ConfigSetup --> UserSetup["User Account Setup"]
    
    APISetup --> LocaleKeys
    NetworkSetup --> LocaleKeys
    UserSetup --> LocaleKeys
    
    LocaleKeys --> SetupPrompts["Setup Prompts"]
    LocaleKeys --> ValidationMsg["Validation Messages"]
    LocaleKeys --> SuccessMsg["Success Notifications"]
```

**Sources:** [locale/en_US.json:182-239]()

## Model Description Localization

The system includes comprehensive localized descriptions for all supported language models, providing users with detailed information in their preferred language:

### LLM Model Descriptions

| Model | Description Key | Languages Supported |
|-------|----------------|-------------------|
| GPT-3.5 Turbo | `gpt3.5turbo_description` | All 6 languages |
| GPT-4 Turbo | `gpt4turbo_description` | All 6 languages |
| Claude3 Opus | `claude3_opus_description` | All 6 languages |
| Groq LLaMA | `groq_llama3_8b_description` | All 6 languages |
| Chuanhu Agent | `chuanhu_description` | All 6 languages |

Example model description structure from [locale/en_US.json:260-287]():
```json
{
  "gpt4turbo_description": "GPT-4 Turbo is a multimodal large language model developed by OpenAI. It offers state-of-the-art performance on a wide range of natural language processing tasks, including text generation, translation, summarization, visual question answering, and more. GPT-4 Turbo has a context window of up to 128k tokens and a maximum response length of 4096 tokens. This model always uses the latest version of GPT-4 Turbo that is available."
}
```

**Sources:** [locale/en_US.json:260-287](), [locale/ja_JP.json:197-201](), [locale/ko_KR.json:197-200]()

## Translation Consistency and Standards

### Key Naming Conventions

The system maintains consistency through standardized key naming patterns:

- **Status Messages**: Use emoji prefixes for visual consistency
  - `"🔄 刷新": "🔄 Refresh"`
  - `"🗑️ 删除最新对话": "🗑️ Delete latest dialog"`

- **Configuration Sections**: Use delimiter patterns for organization
  - `"== API 配置 ==": "== API Configuration =="`
  - `"== 基础配置 ==": "== Basic Settings =="`

- **Question Prompts**: Maintain question format across languages
  - `"是否设置用户账户？...": "Set user account? ..."`

**Sources:** [locale/en_US.json:76-78](), [locale/en_US.json:252-258](), [locale/en_US.json:164]()

### Translation Quality Standards

All translations maintain:
- **Functional equivalence** - Preserves the original meaning and intent
- **Cultural appropriateness** - Uses language patterns natural to each locale
- **Technical accuracy** - Correctly translates technical terms and concepts
- **UI consistency** - Maintains consistent terminology within each language

**Sources:** [locale/en_US.json:1-288](), [locale/ja_JP.json:1-202](), [locale/ko_KR.json:1-201](), [locale/ru_RU.json:1-201](), [locale/sv_SE.json:1-201](), [locale/vi_VN.json:1-201]()

---

