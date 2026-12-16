<!-- source: DeepWiki mcp.deepwiki.com · repo immersive-translate/immersive-translate · page 3 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [dist/firefox/default_config.json](dist/firefox/default_config.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



The Configuration System implements a three-tier hierarchical configuration management architecture that controls all aspects of the Immersive Translate extension. The system merges configurations from three sources with priority order: user settings (highest) → remote configuration → built-in defaults (lowest). This page documents the structure, merge logic, and conditional override mechanisms.

For information about how configuration values are used in the translation pipeline, see [Translation Pipeline](#5). For UI-specific configuration, see [User Interface](#4).

## Configuration Architecture

The configuration system is structured as a layered hierarchy where higher-priority sources override lower-priority ones:

```mermaid
graph TB
    subgraph "Configuration Sources (Priority Order)"
        DEFAULT["default_config.json<br/>(Priority: 3 - Lowest)"]
        REMOTE["config.immersivetranslate.com<br/>(Priority: 2)"]
        USER["browser.storage.sync<br/>(Priority: 1 - Highest)"]
    end
    
    subgraph "Merge Process"
        MERGE["Configuration Merger"]
        CONDITION["advanceMergeConfig<br/>Condition Evaluator"]
    end
    
    subgraph "Configuration Layers"
        GENERAL["General Settings<br/>translationMode, targetLanguage"]
        SERVICES["Translation Services<br/>60+ Provider Configs"]
        RULES["Site Rules<br/>Domain-Specific Configs"]
        AI["AI Enhancement<br/>Prompts, Models"]
        UI["UI Components<br/>Float Ball, Side Panel"]
    end
    
    subgraph "Runtime Application"
        RUNTIME["Active Configuration<br/>Used by Extension"]
    end
    
    DEFAULT --> MERGE
    REMOTE --> MERGE
    USER --> MERGE
    
    MERGE --> CONDITION
    
    CONDITION --> GENERAL
    CONDITION --> SERVICES
    CONDITION --> RULES
    CONDITION --> AI
    CONDITION --> UI
    
    GENERAL --> RUNTIME
    SERVICES --> RUNTIME
    RULES --> RUNTIME
    AI --> RUNTIME
    UI --> RUNTIME
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Configuration Priority and Merge Strategy

The system applies configurations in the following order:

1. **Built-in defaults** from `default_config.json` are loaded first
2. **Remote configuration** from `config.immersivetranslate.com` overrides matching keys
3. **User settings** from `browser.storage.sync` override all previous values
4. **Conditional overrides** from `advanceMergeConfig` apply based on runtime conditions

The merge operation is a deep merge where nested objects are recursively combined. Array values are replaced entirely (not merged element-by-element).

**Sources:** [dist/chrome/default_config.json:1-1]()

## Default Configuration Structure

The `default_config.json` file serves as the foundational configuration containing all default values, service definitions, and baseline behaviors.

### Core Configuration Fields

```mermaid
graph LR
    subgraph "Global Settings"
        VERSION["releaseVersion: '1.13.5'"]
        MODE["translationMode: 'dual'"]
        SERVICE["translationService: 'bing'"]
        ENABLED["enabled: true"]
        CACHE["cache: true"]
    end
    
    subgraph "Performance Settings"
        TIMEOUT["domReadyDetectTimeout: 3000"]
        IMMEDIATE["immediateTranslationTextCount: 4999"]
        INTERVAL["interval: 3600000"]
        DEBOUNCE["translationDebounce: 300"]
    end
    
    subgraph "Feature Flags"
        AI_ASSIST["enableAiAssistant: true"]
        INPUT["enableInputTranslation: true"]
        CONTEXT["isShowContextMenu: true"]
        FLOAT["enableFloatShare: true"]
    end
```

| Configuration Key | Type | Default | Purpose |
|------------------|------|---------|---------|
| `releaseVersion` | string | "1.13.5" | Version compatibility marker |
| `translationMode` | string | "dual" | Display mode: dual/translation |
| `translationService` | string | "bing" | Default translation provider |
| `enabled` | boolean | true | Extension enabled state |
| `cache` | boolean | true | Enable translation caching |
| `telemetry` | boolean | true | Usage analytics enabled |
| `domReadyDetectTimeout` | number | 3000 | DOM readiness timeout (ms) |
| `immediateTranslationTextCount` | number | 4999 | Auto-translate text length threshold |

**Sources:** [dist/chrome/default_config.json:1-1]()

### Translation Behavior Configuration

```mermaid
graph TB
    subgraph "Translation Triggers"
        MODE_START["translationStartMode: 'dynamic'"]
        IMMEDIATE_PATTERN["immediateTranslationPattern"]
        AUTO_PARAMS["autoTranslateParams"]
    end
    
    subgraph "Content Detection"
        SAME_LANG["sameLangCheck: true"]
        AI_CHECK["aiTranslatedCheck: true"]
        EXCLUDE_TAGS["excludeTranslationHtmlTags"]
    end
    
    subgraph "Display Options"
        POSITION["translationPosition: 'after'"]
        THEME["loadingTheme: 'spinner'"]
        RTL_LANGS["rtlLanguages"]
    end
    
    MODE_START --> IMMEDIATE_PATTERN
    IMMEDIATE_PATTERN --> AUTO_PARAMS
    
    SAME_LANG --> AI_CHECK
    AI_CHECK --> EXCLUDE_TAGS
    
    POSITION --> THEME
    THEME --> RTL_LANGS
```

**Key Fields:**

- `translationStartMode`: Controls when translation begins (`"dynamic"` = on-demand, `"immediate"` = automatic)
- `sameLangCheck`: Skip translation when source/target languages match
- `aiTranslatedCheck`: Detect and skip already-translated content
- `excludeTranslationHtmlTags`: HTML elements excluded from translation (e.g., `["textarea", "input", "body", "marquee"]`)
- `translationPosition`: Position of translated text relative to original (`"after"` or `"before"`)
- `rtlLanguages`: Languages requiring right-to-left rendering (`["ar", "arc", "az", "dv", "he", "ckb", "fa", "ur", "ug"]`)

**Sources:** [dist/chrome/default_config.json:1-1]()

### URL Pattern Matching

The configuration includes several URL pattern arrays that control where features are enabled:

| Pattern Field | Purpose | Example Values |
|--------------|---------|----------------|
| `blockUrls` | URLs where extension is disabled | `"https://dash.immersivetranslate.*/auth-done/"` |
| `immediateTranslationPattern.matches` | URLs with automatic translation | `"twitter.com"`, `"*.medium.com"` |
| `inputTranslationBlockUrls` | URLs where input translation is disabled | `"*.larkoffice.com"`, `"www.notion.so"` |
| `mutationBlockUrls` | URLs where DOM mutation observation is disabled | `"*.larksuite.com"` |

**Sources:** [dist/chrome/default_config.json:1-1]()

## Translation Services Configuration

The `translationServices` object contains configuration for 60+ translation providers, organized by service ID. Each service configuration defines API parameters, rate limits, prompts, and language-specific overrides.

### Service Configuration Structure

```mermaid
graph TB
    subgraph "Service Entry Structure"
        ID["Service ID (key)"]
        VISIBLE["visible: boolean"]
        PROVIDER["provider: 'free'|'pro'|'custom'"]
        MODEL["model/models: string"]
    end
    
    subgraph "API Configuration"
        URL["apiUrl: string"]
        TIMEOUT["requestTimeout: number"]
        RETRY["retry: number"]
        LIMIT["limit: number (requests/sec)"]
    end
    
    subgraph "Translation Parameters"
        DELIMITERS["placeholderDelimiters: array"]
        SEPARATOR["translationTextSeparator: string"]
        MAX_TEXT["maxTextLengthPerRequest: number"]
        MAX_GROUP["maxTextGroupLengthPerRequest: number"]
    end
    
    subgraph "AI-Specific"
        SYSTEM["systemPrompt: string"]
        PROMPT["prompt: string"]
        MULTI["multiplePrompt: string"]
        SUBTITLE["subtitlePrompt: string"]
    end
    
    ID --> VISIBLE
    VISIBLE --> PROVIDER
    PROVIDER --> MODEL
    
    URL --> TIMEOUT
    TIMEOUT --> RETRY
    RETRY --> LIMIT
    
    DELIMITERS --> SEPARATOR
    SEPARATOR --> MAX_TEXT
    MAX_TEXT --> MAX_GROUP
    
    SYSTEM --> PROMPT
    PROMPT --> MULTI
    MULTI --> SUBTITLE
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Common Service Fields

| Field | Type | Purpose |
|-------|------|---------|
| `visible` | boolean | Show in service selection UI |
| `defaultVisible` | boolean | Show by default for free users |
| `provider` | string | Service tier: `"free"`, `"pro"`, or `"custom"` |
| `limit` | number | Rate limit (requests per second) |
| `requestTimeout` | number | API request timeout in milliseconds |
| `retry` | number | Number of retry attempts on failure |
| `placeholderDelimiters` | array | Markers for preserving text segments: `[openDelimiter, closeDelimiter, mode]` |
| `maxTextLengthPerRequest` | number | Maximum characters per API request |
| `maxTextGroupLengthPerRequest` | number | Maximum number of text segments per request |
| `enableRichTranslate` | boolean | Preserve HTML formatting in translation |

**Sources:** [dist/chrome/default_config.json:1-1]()

### Traditional Translation Services

Traditional services use direct API calls without AI prompts:

```json
{
  "bing": {
    "defaultVisible": true,
    "maxTextLengthPerRequest": 1800,
    "requestTimeout": 10000,
    "retry": 1,
    "placeholderDelimiters": ["<code>", "</code>", "b"],
    "enableRichTranslate": true,
    "enableRichGlossaries": false,
    "richTag": "c"
  },
  "google": {
    "defaultVisible": true,
    "requestTimeout": 15000,
    "retry": 1,
    "placeholderDelimiters": ["{", "}"],
    "maxTextGroupLengthPerRequest": 50,
    "enableRichTranslate": true,
    "enableBrowserApi": true
  },
  "deepl": {
    "visible": true,
    "requestTimeout": 30000,
    "maxTextLengthPerRequest": 1800,
    "maxTextGroupLengthPerRequest": 50,
    "placeholderDelimiters": ["{{", "}}", "b"],
    "limit": 10,
    "tag_handling": "none",
    "html": "smart",
    "enableRichTranslate": true
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### AI Translation Services

AI services include prompt templates and model configurations:

```mermaid
graph TB
    subgraph "AI Service Configuration"
        BASE["ai (base config)"]
        OPENAI["openai"]
        CLAUDE["claude"]
        GEMINI["gemini"]
    end
    
    subgraph "Prompt System"
        SYSTEM["systemPrompt"]
        NORMAL["prompt"]
        MULTI["multiplePrompt"]
        SUB["subtitlePrompt"]
        SELECT["selectionPrompt"]
    end
    
    subgraph "Prompt Variables"
        TO["{{to}} - target language"]
        TEXT["{{text}} - source text"]
        YAML["{{yaml}} - YAML formatted input"]
        TITLE["{{imt_title}} - document title"]
        THEME["{{imt_theme}} - document summary"]
        TERMS["{{imt_terms}} - terminology list"]
    end
    
    BASE --> OPENAI
    BASE --> CLAUDE
    BASE --> GEMINI
    
    SYSTEM --> NORMAL
    NORMAL --> MULTI
    MULTI --> SUB
    SUB --> SELECT
    
    TO --> TEXT
    TEXT --> YAML
    YAML --> TITLE
    TITLE --> THEME
    THEME --> TERMS
```

**AI Service Example (OpenAI):**

```json
{
  "openai": {
    "model": "gpt-4o-mini",
    "models": "gpt-5.1|gpt-5|gpt-4o-mini|gpt-4o",
    "proModel": "gpt-4.1-mini",
    "visible": true,
    "requestTimeout": 101000,
    "systemPrompt": "You are a professional, authentic translation engine, only returns translations.",
    "prompt": "Translate the text to {{to}} Language, please do not explain my original text.:\n\n{{text}}",
    "multiplePrompt": "Please translate these subtitles into {{to}}...",
    "bodyConfigs": {
      "max_tokens": 2048,
      "temperature": 0
    }
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### AI Prompt Environment Variables

The `ai.env` object defines reusable prompt components:

| Variable | Purpose |
|----------|---------|
| `{{imt_source_field}}` | YAML field name for source text (default: "text") |
| `{{imt_trans_field}}` | YAML field name for translation (default: "text") |
| `{{imt_title}}` | Document title for context |
| `{{imt_theme}}` | Document summary for context |
| `{{imt_terms}}` | Terminology/glossary list |
| `{{html_only}}` | HTML handling instruction |
| `{{title_prompt}}` | Injected title context block |
| `{{summary_prompt}}` | Injected summary context block |
| `{{terms_prompt}}` | Injected terminology block |

**Prompt Template Example:**

```
You are a professional {{to}} native translator...

## Context Awareness
Document Metadata:
Title: 《{{imt_title}}》

Required Terminology: {{imt_terms}}

Translate to {{to}}:

{{text}}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Language-Specific Overrides

Services can define `langOverrides` to customize behavior for specific language pairs:

```json
{
  "ai": {
    "langOverrides": [
      {
        "id": "auto2zh-CN",
        "prompt": ";; 把下一行文本作为纯文本输入，并将其翻译为简体中文...",
        "systemPrompt": "你是一个专业的简体中文母语译者..."
      },
      {
        "id": "ja2zh-CN",
        "selectionSystemPrompt": "You are a professional Japanese translation engine..."
      }
    ]
  }
}
```

The `id` field follows the pattern `{sourceLanguage}2{targetLanguage}`, where `auto` represents automatic language detection.

**Sources:** [dist/chrome/default_config.json:1-1]()

### Service Versioning with `.add_v.[version]`

The configuration supports versioned service modifications using special keys with the pattern `{serviceName}.add_v.[version]`:

```json
{
  "gemini.add_v.[1.3.4]": {
    "extends": "ai",
    "translationTextSeparator": "\n\n%%\n\n",
    "assistantId": "common"
  },
  "gemini.add_v.[1.15.3]": {
    "defaultMaxTextGroupLengthPerRequest": 4,
    "modelsOverrides": [...]
  }
}
```

These versioned entries are merged into the base service configuration when the extension version matches or exceeds the specified version. This allows gradual rollout of configuration changes.

**Sources:** [dist/chrome/default_config.json:1-1]()

## Site-Specific Rules

Site-specific rules allow fine-grained control over translation behavior for individual websites. The configuration system uses URL pattern matching to apply custom settings.

### Rule Matching Structure

```mermaid
graph LR
    subgraph "Pattern Types"
        MATCHES["matches: array<string>"]
        EXCLUDE["excludeMatches: array<string>"]
        SELECTOR["selectorMatches: array<string>"]
        SEL_EXCLUDE["selectorExcludeMatches: array<string>"]
    end
    
    subgraph "Rule Application"
        URL["Current Page URL"]
        DOM["DOM Elements"]
        CHECK["Pattern Matcher"]
        APPLY["Apply Rule Settings"]
    end
    
    URL --> CHECK
    DOM --> CHECK
    MATCHES --> CHECK
    EXCLUDE --> CHECK
    SELECTOR --> CHECK
    SEL_EXCLUDE --> CHECK
    
    CHECK --> APPLY
```

**Pattern Matching Fields:**

| Field | Purpose | Example |
|-------|---------|---------|
| `matches` | URL patterns to include | `["twitter.com", "*.medium.com"]` |
| `excludeMatches` | URL patterns to exclude | `["twitter.com/settings/*"]` |
| `selectorMatches` | CSS selectors to include | `["meta[property='og:type']"]` |
| `selectorExcludeMatches` | CSS selectors to exclude | `["div.sidebar"]` |

**Sources:** [dist/chrome/default_config.json:1-1]()

### Immediate Translation Pattern

The `immediateTranslationPattern` defines URLs where translation starts automatically without user action:

```json
{
  "immediateTranslationPattern": {
    "matches": [
      "twitter.com",
      "x.com",
      "*.twitter.com",
      "*.x.com",
      "medium.com",
      "*.medium.com",
      "https://old.reddit.com/",
      "https://www.reddit.com/r/popular/",
      "https://app.immersivetranslate.*/pdf*"
    ],
    "excludeMatches": [],
    "selectorMatches": [
      "meta[property='al:ios:url'][content^='medium://']"
    ],
    "selectorExcludeMatches": []
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Translation Mode URL Pattern

Controls display mode (dual-language vs translation-only) based on URL:

```json
{
  "translationModeUrlPattern": {
    "dualMatches": [],
    "translationMatches": [
      "https://app.immersivetranslate.*/pdf/"
    ]
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Input Translation Configuration

Controls where the input translation feature is available:

```json
{
  "inputTranslationUrlPattern": {
    "matches": [],
    "excludeMatches": []
  },
  "inputTranslationBlockUrls": [
    "*.larkoffice.com",
    "*.larksuite.com",
    "www.notion.so",
    "www.figma.com/file/*",
    "*.lanhuapp.com"
  ]
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Supported Content Sites

The configuration maintains lists of supported sites for specialized translation features:

**Manga Translation Sites (`supportedMangaSites`):**
```
"https://www.pixiv.net/manga[Pixiv][chrome,firefox,imtAndroid]"
"https://mangaplus.shueisha.co.jp[MANGA Plus by SHUEISHA][chrome,firefox,safari,userscript,imtAndroid,imtIOS,imtIOSNew]"
```

**Video Subtitle Sites (`supportedVideoSubtitleSites`):**
```
"https://www.youtube.com[YouTube]"
"https://www.netflix.com[Netflix]"
"https://www.bilibili.com[Bilibili]"
```

Format: `URL[Display Name][Supported Platforms]`

**Sources:** [dist/chrome/default_config.json:1-1]()

## Conditional Overrides System

The `advanceMergeConfig` array implements a powerful conditional configuration override mechanism that modifies settings based on runtime conditions.

### Override Entry Structure

```mermaid
graph TB
    subgraph "Override Entry"
        CONDITION["condition: string<br/>(JavaScript expression)"]
        CONFIG["advanceConfig: object<br/>(Configuration to merge)"]
    end
    
    subgraph "Condition Variables"
        AB["abTagNumber"]
        VERSION["versionNumber"]
        PLATFORM["platform"]
        PRO["isPro"]
        MOBILE["isMobile"]
        INSTALLED["installedAtTimestamp"]
        REWARD["hasOpenedRewardCenter"]
    end
    
    subgraph "Evaluation Process"
        EVAL["Evaluate condition"]
        MERGE["Deep merge advanceConfig"]
        RESULT["Updated Configuration"]
    end
    
    CONDITION --> EVAL
    CONFIG --> MERGE
    
    AB --> EVAL
    VERSION --> EVAL
    PLATFORM --> EVAL
    PRO --> EVAL
    MOBILE --> EVAL
    INSTALLED --> EVAL
    REWARD --> EVAL
    
    EVAL -->|true| MERGE
    MERGE --> RESULT
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Condition Variables

The condition string is a JavaScript expression evaluated with these variables:

| Variable | Type | Description |
|----------|------|-------------|
| `abTagNumber` | number | A/B testing group (0-9) |
| `versionNumber` | number | Extension version as integer (e.g., 12345 for 1.23.45) |
| `platform` | string | Platform identifier: `"chrome"`, `"firefox"`, `"safari"`, `"imtAndroid"`, `"imtIOS"`, `"imtIOSNew"` |
| `isPro` | boolean | User has Pro subscription |
| `isMax` | boolean | User has Max subscription |
| `isMobile` | boolean | Running on mobile device |
| `installedAtTimestamp` | number | Installation timestamp (milliseconds) |
| `iosSystemVersion` | string | iOS version (e.g., `"18_3"`) |
| `imtAndroidVersionNumber` | number | Android app version number |
| `imtIOSVersionNumber` | number | iOS app version number |
| `hasOpenedRewardCenter` | boolean | User has opened reward center |

**Sources:** [dist/chrome/default_config.json:1-1]()

### Configuration Merge Syntax

The `advanceConfig` object uses special key suffixes to control merge behavior:

| Suffix | Behavior | Example |
|--------|----------|---------|
| `.add` | Add or override keys | `"floatBall.add": {...}` |
| `.remove` | Remove keys | `"telemetry.remove": ""` |
| (none) | Replace entire value | `"limit": 10` |

**Example Override Entry:**

```json
{
  "condition": "abTagNumber<1",
  "advanceConfig": {
    "translationServices.add": {
      "siliconcloud-free.add_v.[1.12.8]": {
        "enableImtServe": true
      }
    }
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### A/B Testing Overrides

A/B testing groups enable gradual feature rollout:

```json
{
  "condition": "abTagNumber<1",
  "advanceConfig": {
    "generalRule": {
      "selectionTranslation.add": {
        "enable": true
      }
    }
  }
}
```

This enables selection translation for 10% of users (abTagNumber 0).

**Sources:** [dist/chrome/default_config.json:1-1]()

### Platform-Specific Overrides

```json
{
  "condition": "imtAndroidVersionNumber>10107",
  "advanceConfig": {
    "monkeyH5FloatBall.add": {
      "enable": false
    },
    "pcFloatBall.add": {
      "enable": false
    }
  }
}
```

This disables float ball UI for Android app version > 1.01.07.

**Sources:** [dist/chrome/default_config.json:1-1]()

### Version Gating

```json
{
  "condition": "versionNumber > 12006 && installedAtTimestamp>1754438400000",
  "advanceConfig": {
    "generalRule": {
      "selectionTranslation.add": {
        "enable": true
      }
    }
  }
}
```

Enables features for versions above 1.20.06 installed after a specific date.

**Sources:** [dist/chrome/default_config.json:1-1]()

### Subscription-Based Feature Gates

```json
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
}
```

Changes service provider status based on subscription tier.

**Sources:** [dist/chrome/default_config.json:1-1]()

### Notification System Overrides

Conditional overrides control when and where notifications appear:

```json
{
  "condition": "isPro==false && isMobile==false && hasOpenedRewardCenter==false && abTagNumber<1",
  "advanceConfig": {
    "notificationList.add": [
      {
        "enable": true,
        "displayPosition": "sidePanel",
        "forcePinSidePanel": true,
        "expireTime": "2025-08-15",
        "id": "reward-center",
        "excludeMatches": ["*.immersivetranslate.com"],
        "content": {
          "zh-CN": {
            "bannerUrl": "https://s.immersivetranslate.com/...",
            "title": "奖励中心已上线",
            "updateDetail": "...",
            "buttonText": "立即查看",
            "buttonLink": "imt://sendToExt/openRewardCenter?trigger=notification"
          }
        }
      }
    ]
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

## Configuration Loading and Application Flow

```mermaid
sequenceDiagram
    participant EXT as Extension Startup
    participant LOCAL as Local Storage
    participant REMOTE as config.immersivetranslate.com
    participant MERGER as Config Merger
    participant RUNTIME as Runtime Config
    
    EXT->>LOCAL: Load default_config.json
    LOCAL-->>EXT: Base configuration
    
    EXT->>REMOTE: Fetch remote config
    REMOTE-->>EXT: Remote overrides
    
    EXT->>LOCAL: Load browser.storage.sync
    LOCAL-->>EXT: User settings
    
    EXT->>MERGER: Merge all configurations
    
    MERGER->>MERGER: Apply priority order<br/>(user > remote > default)
    
    MERGER->>MERGER: Evaluate advanceMergeConfig conditions
    
    MERGER->>MERGER: Apply conditional overrides
    
    MERGER->>RUNTIME: Final merged configuration
    
    RUNTIME->>EXT: Configuration ready
```

**Configuration Resolution Process:**

1. **Load Defaults**: Read `default_config.json` from extension bundle
2. **Fetch Remote**: HTTP GET to `config.immersivetranslate.com/config.json`
3. **Load User Settings**: Read from `browser.storage.sync` or `browser.storage.local`
4. **Deep Merge**: Recursively merge objects with user settings taking highest priority
5. **Evaluate Conditions**: Process each `advanceMergeConfig` entry in order
6. **Apply Overrides**: Merge matching override configurations
7. **Cache Result**: Store final configuration in memory for runtime access

**Sources:** [dist/chrome/default_config.json:1-1]()

## Configuration Update Mechanisms

The configuration system supports multiple update mechanisms:

### Remote Configuration Updates

- **URL**: `config.immersivetranslate.com`
- **Interval**: Controlled by `interval` field (default: 3600000ms = 1 hour)
- **Caching**: Enabled via `cache: true`
- **Update Trigger**: Automatic periodic check + manual refresh

### User Settings Persistence

- **Storage API**: `browser.storage.sync` for cross-device sync, fallback to `browser.storage.local`
- **Save Trigger**: Immediate on user changes in options page
- **Sync Scope**: Profile-specific across devices (Chrome/Firefox sync)

### Version-Based Updates

Configuration keys with version suffixes (`.add_v.[version]`) are conditionally applied:

```json
{
  "gemini.add_v.[1.15.3]": {
    "maxTextGroupLengthPerRequest": 4
  }
}
```

Applied only when extension version >= 1.15.3.

**Sources:** [dist/chrome/default_config.json:1-1]()

## Configuration Access in Code

The configuration is accessed through a centralized getter that returns the merged, condition-evaluated configuration:

```mermaid
graph LR
    subgraph "Code Modules"
        BG["Background Script"]
        CS["Content Script"]
        POPUP["Popup UI"]
        OPTIONS["Options Page"]
    end
    
    subgraph "Config Access"
        GET["getConfig()"]
        STORAGE["Config Cache"]
    end
    
    subgraph "Configuration Keys"
        GENERAL["config.translationMode"]
        SERVICE["config.translationServices.bing"]
        RULES["config.immediateTranslationPattern"]
        UI["config.pcFloatBall.enable"]
    end
    
    BG --> GET
    CS --> GET
    POPUP --> GET
    OPTIONS --> GET
    
    GET --> STORAGE
    
    STORAGE --> GENERAL
    STORAGE --> SERVICE
    STORAGE --> RULES
    STORAGE --> UI
```

**Configuration key access patterns:**
- `config.translationMode` - Global translation mode
- `config.translationServices.openai.model` - Service-specific settings
- `config.advanceMergeConfig[0].condition` - Conditional override rules
- `config.pcFloatBall.enable` - UI component visibility

**Sources:** [dist/chrome/default_config.json:1-1](), [docs/options/options.js:1-169]()

## Special Configuration Features

### Input Translation Configuration

Controls the input box translation feature:

```json
{
  "enableInputTranslation": true,
  "enableInputTranslationWithoutTriggerKey": true,
  "inputStartingTriggerKey": "/",
  "inputTrailingTriggerKey": "space",
  "inputTrailingTriggerKeyRepeatTimes": 3,
  "inputTrailingTriggerKeyTimeout": 200,
  "inputStartingTriggerKeyAlias": {
    "/": ["、", "slash"],
    ".": ["。", "period"]
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Float Ball Configuration

Separate configurations for PC and mobile floating action button:

```json
{
  "pcFloatBall": {
    "enable": true,
    "enableSidePanel": true,
    "fixedPosition": "right",
    "clickType": "translate",
    "transparency": 30,
    "upgradeVisible": true,
    "blockUrls": ["*immersivetranslate.*/preview"]
  },
  "monkeyH5FloatBall": {
    "enable": true,
    "enableSidePanel": true,
    "defaultShowGuideNums": 2,
    "clickType": "translate"
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Cache Configuration

```json
{
  "cache": true,
  "cacheCleanIntervalDay": 1,
  "cacheMaxAgeDay": 30
}
```

Translation results are cached locally with automatic cleanup based on age.

**Sources:** [dist/chrome/default_config.json:1-1]()

### Sensitive Data Configuration

```json
{
  "sensitiveConfig": {
    "telemetry": true,
    "sensitiveMode": "close",
    "maskConfig": {
      "maskPhoneNumber": true,
      "maskBankNumber": true,
      "maskPayment": true,
      "maskPassword": true,
      "maskEmail": true
    }
  }
}
```

Controls privacy protection features that mask sensitive data before sending to translation APIs.

**Sources:** [dist/chrome/default_config.json:1-1]()

---

