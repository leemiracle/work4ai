<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-llm-chat · page 3 Configuration System · fetched 2026-11-18 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/config/build.ts](app/config/build.ts)
- [app/config/client.ts](app/config/client.ts)
- [app/constant.ts](app/constant.ts)
- [app/layout.tsx](app/layout.tsx)
- [app/store/config.ts](app/store/config.ts)
- [next.config.mjs](next.config.mjs)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



The Configuration System in WebLLM Chat manages application settings, model parameters, and user preferences. This system enables users to customize their experience while providing sensible defaults for quick startup. This page documents the architecture, components, and usage of the configuration system.

## Architecture Overview

The configuration system is built around a central store using Zustand with persistence capabilities. Configuration data is stored in the browser's localStorage, allowing settings to persist between sessions.

```mermaid
flowchart TB
    subgraph "Configuration System"
        config["useAppConfig Store"]
        default["DEFAULT_CONFIG"]
        validators["ModalConfigValidator"]
        model_defaults["DEFAULT_MODEL_CONFIG"]
        store_mechanism["createPersistStore"]
    end

    subgraph "Storage"
        localStorage["localStorage\n(StoreKey.Config)"]
    end

    subgraph "Components"
        settings["Settings UI"]
        model_config["ModelConfigList"]
    end

    default --> config
    model_defaults --> config
    config <--> store_mechanism
    store_mechanism <--> localStorage
    validators --> model_config
    config <--> settings
    config <--> model_config
```

Sources: [app/store/config.ts:170-232](), [app/constant.ts:32-40]()

The configuration system is initialized with default values and can be updated through UI components. Changes are automatically persisted to localStorage using the key defined in `StoreKey.Config`.

## Configuration Data Structure

The core configuration is defined by the `ConfigType` interface, which contains all configurable aspects of the application.

```mermaid
classDiagram
    class ConfigType {
        lastUpdate: number
        submitKey: SubmitKey
        avatar: string
        fontSize: number
        theme: Theme
        tightBorder: boolean
        sendPreviewBubble: boolean
        enableAutoGenerateTitle: boolean
        sidebarWidth: number
        disablePromptHint: boolean
        hideBuiltinTemplates: boolean
        sendMemory: boolean
        historyMessageCount: number
        compressMessageLengthThreshold: number
        enableInjectSystemPrompts: boolean
        template: string
        modelClientType: ModelClient
        models: ModelRecord[]
        cacheType: CacheType
        logLevel: LogLevel
        modelConfig: ModelConfig
    }

    class ModelConfig {
        model: Model
        temperature: number
        context_window_size?: number
        top_p: number
        max_tokens: number
        presence_penalty: number
        frequency_penalty: number
        mlc_endpoint: string
    }

    ConfigType --> ModelConfig: contains
```

Sources: [app/store/config.ts:37-50](), [app/store/config.ts:52-79]()

## Default Configuration Values

The system provides default configuration values to ensure the application works correctly without user configuration. These defaults include:

| Configuration Category | Default Values |
|------------------------|----------------|
| UI Settings | Theme: Auto, Font Size: 14px, Sidebar Width: 320px |
| Input Settings | Submit Key: Enter, Send Preview Bubble: true |
| Model Settings | Model: Llama-3.2-1B-Instruct-q4f32_1-MLC, Temperature: 1.0, Top P: 1 |
| Memory Settings | History Message Count: 4, Compress Message Threshold: 1000 |
| Client Type | WebLLM (in-browser inference) |

Sources: [app/store/config.ts:83-100](), [app/store/config.ts:102-129]()

## Configuration Store API

The configuration store (`useAppConfig`) provides methods to interact with the configuration:

```mermaid
flowchart LR
    subgraph "useAppConfig Store API"
        direction TB
        reset["reset()"]
        selectModel["selectModel(model: Model)"]
        setModels["setModels(models: ModelRecord[])"]
        updateModelConfig["updateModelConfig(config: Partial<ModelConfig>)"]
    end

    UI["User Interface"] --> reset
    UI --> selectModel
    UI --> setModels
    UI --> updateModelConfig

    reset --> Store["Configuration Store"]
    selectModel --> Store
    setModels --> Store
    updateModelConfig --> Store
    
    Store --> localStorage["localStorage (persistence)"]
```

Sources: [app/store/config.ts:170-217]()

The store is created using the custom `createPersistStore` utility, which handles automatic persistence to localStorage.

## Model Configuration

The model configuration is a central part of the overall configuration system. It controls which LLM is used and how it behaves during inference.

### Model Client Types

WebLLM Chat supports two modes of operation:

```mermaid
flowchart TB
    subgraph "Model Client Types"
        WEBLLM["WebLLM\n(In-Browser Inference)"]
        MLCLLM_API["MLC-LLM API\n(Remote Inference)"]
    end

    WEBLLM --> WebGPU["WebGPU API"]
    MLCLLM_API --> APIEndpoint["Custom API Endpoint"]

    WebGPU --> LocalProcessing["Local Model Processing"]
    APIEndpoint --> RemoteProcessing["Remote Model Processing"]
```

Sources: [app/store/config.ts:32-35](), [app/components/model-config.tsx:52-58]()

### Model Parameters

The model configuration includes several parameters that affect generation behavior:

| Parameter | Description | Valid Range | Default |
|-----------|-------------|------------|---------|
| Temperature | Controls randomness of outputs | 0.0 - 2.0 | 1.0 |
| Top P | Controls token sampling probability threshold | 0.0 - 1.0 | 1.0 |
| Max Tokens | Maximum number of tokens to generate | 1024 - 512000 | 4000 |
| Presence Penalty | Reduces repetition by penalizing already-used tokens | -2.0 - 2.0 | 0.0 |
| Frequency Penalty | Reduces repetition by penalizing frequently used tokens | -2.0 - 2.0 | 0.0 |
| Context Window Size | Maximum context window length | 1K - 128K | Varies by model |

Sources: [app/components/model-config.tsx:114-211](), [app/store/config.ts:37-50]()

## Model Selection System

WebLLM Chat provides a comprehensive model selection system with numerous pre-configured models organized by family.

```mermaid
flowchart TB
    subgraph "Model Selection"
        ModelSelect["ModelSelect Component"] 
        ModelConfig["ModelConfig Component"]
        ModelStore["Model Configuration in Store"]
    end

    subgraph "Model Families"
        LLAMA["LLAMA Models"]
        PHI["PHI Models"]
        MISTRAL["MISTRAL Models"]
        GEMMA["GEMMA Models"]
        QWEN["QWEN Models"]
        OTHERS["Other Model Families"]
    end

    ModelSelect --> ModelStore
    ModelConfig --> ModelStore
    
    ModelStore --> LLAMA
    ModelStore --> PHI
    ModelStore --> MISTRAL
    ModelStore --> GEMMA
    ModelStore --> QWEN
    ModelStore --> OTHERS
```

Sources: [app/constant.ts:69-80](), [app/components/model-config.tsx:249-258]()

Each model comes with recommended configuration values for optimal performance, which are automatically applied when a model is selected.

## Configuration Validation

The system includes validation for model configuration parameters to ensure values are within acceptable ranges.

```mermaid
flowchart LR
    subgraph "Model Configuration Validators"
        model["model(x: string)"]
        max_tokens["max_tokens(x: number)"]
        context_window_size["context_window_size(x: number)"]
        presence_penalty["presence_penalty(x: number)"]
        frequency_penalty["frequency_penalty(x: number)"]
        temperature["temperature(x: number)"]
        top_p["top_p(x: number)"]
    end

    UserInput["User Input"] --> Validators["ModalConfigValidator"]
    Validators --> model
    Validators --> max_tokens
    Validators --> context_window_size
    Validators --> presence_penalty
    Validators --> frequency_penalty
    Validators --> temperature
    Validators --> top_p
    
    model --> ValidatedConfig["Validated Configuration"]
    max_tokens --> ValidatedConfig
    context_window_size --> ValidatedConfig
    presence_penalty --> ValidatedConfig
    frequency_penalty --> ValidatedConfig
    temperature --> ValidatedConfig
    top_p --> ValidatedConfig
```

Sources: [app/store/config.ts:146-168](), [app/store/config.ts:133-144]()

The `limitNumber` function ensures numeric parameters stay within their specified ranges, returning a default value if the input is invalid.

## UI Components for Configuration

The primary UI component for model configuration is `ModelConfigList`, which renders different options based on the selected model client type.

```mermaid
flowchart TB
    subgraph "ModelConfigList Component"
        clientType["Model Client Type Selector"]
        webLLMConfig["WebLLM Configuration Options"]
        mlcLLMConfig["MLC-LLM API Configuration Options"]
        modelSelector["Model Selector"]
        parameterControls["Parameter Input Controls"]
    end

    clientType --> choiceLogic["Client Type Decision"]
    choiceLogic -- "If WebLLM" --> webLLMConfig
    choiceLogic -- "If MLC-LLM API" --> mlcLLMConfig
    
    webLLMConfig --> modelSelector
    webLLMConfig --> parameterControls
    
    mlcLLMConfig --> apiEndpoint["API Endpoint Configuration"]
    mlcLLMConfig --> modelSelector

    modelSelector --> ModelSelectModal["Model Selection Modal"]
    apiEndpoint --> APIConnectModal["API Connection Modal"]
```

Sources: [app/components/model-config.tsx:20-322]()

## Configuration Persistence and Migration

The configuration system supports version-based migration to ensure compatibility when the application structure changes.

```mermaid
flowchart LR
    OldConfig["Old Configuration\n(version < 0.62)"] --> MigrationFunc["migrate() Function"]
    MigrationFunc --> NewConfig["New Configuration\n(version >= 0.62)"]
    
    MigrationFunc -- "If older version" --> ApplyDefaults["Apply Default Models"]
    MigrationFunc -- "If current version" --> ReturnAsIs["Return Unchanged"]
    
    ApplyDefaults --> NewConfig
    ReturnAsIs --> NewConfig
```

Sources: [app/store/config.ts:218-231]()

The migration function ensures that configuration data from previous versions is properly updated to match the current application structure. For example, when upgrading from a version before 0.62, the system will apply the default models list while preserving other user settings.

## Integration with Other Systems

The configuration system integrates with other parts of the application, particularly the chat system and model loading mechanism.

```mermaid
flowchart TB
    subgraph "Configuration System"
        appConfig["useAppConfig Store"]
        modelConfig["Model Configuration"]
    end
    
    subgraph "Chat System"
        chatStore["useChatStore"]
        chatMessages["Chat Messages"]
    end
    
    subgraph "Model System"
        webLLMClient["WebLLM Client"]
        mlcLLMClient["MLC-LLM API Client"]
        modelLoader["Model Loading Process"]
    end
    
    appConfig --> modelConfig
    modelConfig --> ClientSelection["Client Type Selection"]
    
    ClientSelection -- "If WebLLM" --> webLLMClient
    ClientSelection -- "If MLC-LLM API" --> mlcLLMClient
    
    modelConfig --> modelLoader
    modelConfig --> chatStore
    
    webLLMClient --> chatMessages
    mlcLLMClient --> chatMessages
```

The configuration system serves as the central repository for user preferences and model settings, affecting how the chat system operates and how models are loaded and used.

## Conclusion

The WebLLM Chat configuration system provides a flexible, user-friendly way to customize the application experience. It handles everything from UI preferences to detailed model parameters, with appropriate defaults and validation to ensure the application works correctly. The Zustand-based persistent store ensures that user preferences are saved between sessions, providing a seamless experience.

---

