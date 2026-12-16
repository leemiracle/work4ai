<!-- source: DeepWiki mcp.deepwiki.com · repo zilliztech/claude-context · extra page Configuration and Settings Management · fetched 2026-11-19 -->

# Configuration and Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/tsconfig.json](packages/core/tsconfig.json)
- [packages/vscode-extension/copy-assets.js](packages/vscode-extension/copy-assets.js)
- [packages/vscode-extension/src/config/configManager.ts](packages/vscode-extension/src/config/configManager.ts)
- [packages/vscode-extension/src/webview/scripts/semanticSearch.js](packages/vscode-extension/src/webview/scripts/semanticSearch.js)
- [packages/vscode-extension/src/webview/styles/semanticSearch.css](packages/vscode-extension/src/webview/styles/semanticSearch.css)
- [packages/vscode-extension/src/webview/templates/semanticSearch.html](packages/vscode-extension/src/webview/templates/semanticSearch.html)
- [packages/vscode-extension/webpack.config.js](packages/vscode-extension/webpack.config.js)
- [tsconfig.json](tsconfig.json)

</details>



This document describes the configuration and settings management system for the VS Code extension. It covers the architecture of the `ConfigManager` class, the dynamic form generation system for embedding providers, the webview-based settings UI, and the persistence mechanism that stores configuration in VS Code's workspace settings.

For general environment variables and configuration options across all packages, see [Environment Variables and Configuration](6.1). For the core library's configuration interfaces, see [Core Indexing Engine](2.1).

## Configuration Architecture Overview

The VS Code extension implements a three-layer configuration architecture: a backend `ConfigManager` class that handles VS Code workspace configuration, a webview-based settings UI that dynamically generates forms based on provider schemas, and a communication layer that synchronizes state between the two.

### Configuration Components and Data Flow

The following diagram illustrates the interaction between the VS Code extension host and the sandboxed Webview process.

Title: Configuration Data Flow and Entity Mapping
```mermaid
graph TB
    subgraph "VS_Code_Extension_Host"
        ExtensionJS["extension.ts<br/>Extension activation<br/>Command handlers"]
        
        ConfigManager["ConfigManager<br/>packages/vscode-extension/src/config/configManager.ts<br/>━━━━━━━━━━<br/>• getEmbeddingProviderConfig()<br/>• saveEmbeddingProviderConfig()<br/>• getMilvusFullConfig()<br/>• getSplitterConfig()"]
        
        ProviderRegistry["EMBEDDING_PROVIDERS<br/>Static provider definitions<br/>━━━━━━━━━━<br/>• OpenAI<br/>• VoyageAI<br/>• Ollama<br/>• Gemini"]
        
        WorkspaceConfig["VS Code WorkspaceConfiguration<br/>━━━━━━━━━━<br/>semanticCodeSearch.*<br/>Global settings storage"]
    end
    
    subgraph "Webview_Process_Sandboxed"
        WebviewController["SemanticSearchController<br/>packages/vscode-extension/src/webview/scripts/semanticSearch.js<br/>━━━━━━━━━━<br/>• handleProviderChange()<br/>• generateDynamicFields()<br/>• validateForm()"]
        
        DynamicForm["Dynamic Form Generator<br/>━━━━━━━━━━<br/>• createFormField()<br/>• loadCurrentValues()<br/>• collectDynamicFieldValues()"]
        
        SettingsUI["Settings View HTML<br/>semanticSearch.html<br/>━━━━━━━━━━<br/>Provider select<br/>#dynamicFields container<br/>Milvus config<br/>Splitter config"]
    end
    
    ExtensionJS --> ConfigManager
    ConfigManager --> ProviderRegistry
    ConfigManager --> WorkspaceConfig
    
    ExtensionJS <-->|"postMessage()<br/>'getConfig' / 'saveConfig'"| WebviewController
    
    WebviewController --> DynamicForm
    DynamicForm --> SettingsUI
    
    ConfigManager -.->|"Load: workspace.getConfiguration()"| WorkspaceConfig
    ConfigManager -.->|"Save: config.update()"| WorkspaceConfig
```

**Sources:** [packages/vscode-extension/src/config/configManager.ts:139-145](), [packages/vscode-extension/src/webview/scripts/semanticSearch.js:5-55]()

### ConfigManager Class Architecture

The `ConfigManager` class acts as the primary interface for accessing and persisting configuration within the VS Code environment. It utilizes a static `EMBEDDING_PROVIDERS` registry to define the metadata required for each supported provider [packages/vscode-extension/src/config/configManager.ts:49-107]().

Title: ConfigManager Class Structure and Registries
```mermaid
graph TB
    subgraph "ConfigManager_Internal_Structure"
        ConfigManagerClass["ConfigManager<br/>packages/vscode-extension/src/config/configManager.ts<br/>━━━━━━━━━━<br/>CONFIG_KEY: 'semanticCodeSearch'<br/>context: ExtensionContext"]
        
        EmbeddingMethods["Embedding Provider Methods<br/>━━━━━━━━━━<br/>• getEmbeddingProviderConfig()<br/>• saveEmbeddingProviderConfig()<br/>• createEmbeddingInstance()"]
        
        MilvusMethods["Milvus Methods<br/>━━━━━━━━━━<br/>• getMilvusConfig()<br/>• saveMilvusConfig()<br/>• getMilvusFullConfig()"]
        
        SplitterMethods["Splitter Methods<br/>━━━━━━━━━━<br/>• getSplitterConfig()<br/>• saveSplitterConfig()"]
        
        StaticMethods["Static Methods<br/>━━━━━━━━━━<br/>• getProviderInfo()<br/>• getSplitterProviderInfo()"]
        
        BuildConfig["Private Helpers<br/>━━━━━━━━━━<br/>• buildConfigObject()<br/>Field validation<br/>Default value merging"]
    end
    
    subgraph "Provider_Registry"
        EmbedProviders["EMBEDDING_PROVIDERS<br/>━━━━━━━━━━<br/>const object with:<br/>• OpenAIEmbedding<br/>• VoyageAIEmbedding<br/>• OllamaEmbedding<br/>• GeminiEmbedding"]
        
        SplitProviders["SPLITTER_PROVIDERS<br/>━━━━━━━━━━<br/>const object with:<br/>• AstCodeSplitter<br/>• LangChainCodeSplitter"]
    end
    
    ConfigManagerClass --> EmbeddingMethods
    ConfigManagerClass --> MilvusMethods
    ConfigManagerClass --> SplitterMethods
    ConfigManagerClass --> StaticMethods
    
    EmbeddingMethods --> BuildConfig
    StaticMethods --> EmbedProviders
    StaticMethods --> SplitProviders
```

**Sources:** [packages/vscode-extension/src/config/configManager.ts:139-165](), [packages/vscode-extension/src/config/configManager.ts:49-137]()

## Configuration Schema

The extension defines its configuration schema under the `semanticCodeSearch.*` namespace. Persistence is managed via the `ConfigManager` class using `vscode.workspace.getConfiguration(CONFIG_KEY)` [packages/vscode-extension/src/config/configManager.ts:140-140]().

### Embedding Provider Configuration

The `EmbeddingProviderConfig` union type defines the structure for different providers [packages/vscode-extension/src/config/configManager.ts:10-22]().

| Setting Path | Type | Enum Values | Description |
|-------------|------|-------------|-------------|
| `embeddingProvider.provider` | string | `OpenAI`, `VoyageAI`, `Ollama`, `Gemini` | Embedding service provider |
| `embeddingProvider.model` | string | - | Embedding model to use |
| `embeddingProvider.apiKey` | string | - | API key for the embedding provider |
| `embeddingProvider.baseURL` | string | - | Custom API endpoint URL (optional) |
| `embeddingProvider.host` | string | - | Ollama server host URL (optional) |
| `embeddingProvider.keepAlive` | string | - | Keep model alive duration for Ollama (optional) |
| `embeddingProvider.outputDimensionality` | number | - | Output dimension for Gemini |

**Sources:** [packages/vscode-extension/src/config/configManager.ts:49-107]()

### Milvus Configuration

The `MilvusWebConfig` interface provides a simplified view for the webview UI [packages/vscode-extension/src/config/configManager.ts:5-8]().

| Setting Path | Type | Description |
|-------------|------|-------------|
| `milvusConfig.address` | string | Milvus server address (e.g., http://localhost:19530) |
| `milvusConfig.token` | string | Milvus authentication token (optional) |

**Sources:** [packages/vscode-extension/src/config/configManager.ts:5-8](), [packages/vscode-extension/src/webview/templates/semanticSearch.html:110-118]()

### Splitter Configuration

Configured via the `SplitterProviderConfig` type and the `SPLITTER_PROVIDERS` registry [packages/vscode-extension/src/config/configManager.ts:24-30](), [packages/vscode-extension/src/config/configManager.ts:110-137]().

| Setting Path | Type | Enum Values | Default (AST) | Default (LC) |
|-------------|------|-----------|---------|-------------|
| `splitterProvider.provider` | string | `AST`, `LangChain` | `AST` | `LangChain` |
| `splitterProvider.config.chunkSize` | number | - | `2500` | `1000` |
| `splitterProvider.config.chunkOverlap` | number | - | `300` | `200` |

**Sources:** [packages/vscode-extension/src/config/configManager.ts:110-137](), [packages/vscode-extension/src/webview/templates/semanticSearch.html:88-104]()

## Dynamic Form Generation System

The extension uses a dynamic form generation system to automatically create configuration forms based on provider schemas defined in `ConfigManager`.

### Provider Registry Structure

The `EMBEDDING_PROVIDERS` constant defines the schema for each provider using the `FieldDefinition` type [packages/vscode-extension/src/config/configManager.ts:39-46]().

Title: FieldDefinition Schema
```mermaid
graph TB
    subgraph "FieldDefinition_Structure"
        FieldDef["FieldDefinition<br/>packages/vscode-extension/src/config/configManager.ts:39-46"]
        
        FName["name: string<br/>Field identifier"]
        FType["type: string<br/>'string' | 'number'"]
        FDesc["description: string<br/>Label text"]
        FInput["inputType: string<br/>'text' | 'password' | 'url' | 'select' | 'select-with-custom'"]
        FPlaceholder["placeholder?: string<br/>Placeholder text"]
        FRequired["required?: boolean<br/>Validation flag"]
    end
```

**Sources:** [packages/vscode-extension/src/config/configManager.ts:39-46]()

### Dynamic Field Generation Flow

The `SemanticSearchController` in the webview manages the lifecycle of dynamic fields. When a provider is selected in the UI, `handleProviderChange()` clears the existing fields and rebuilds the form into the `#dynamicFields` container [packages/vscode-extension/src/webview/scripts/semanticSearch.js:91](), [packages/vscode-extension/src/webview/templates/semanticSearch.html:78]().

Title: Webview Dynamic Form Generation Sequence
```mermaid
sequenceDiagram
    participant User
    participant WebviewController as "SemanticSearchController"
    participant DOM as "DOM (#dynamicFields)"
    
    User->>WebviewController: Select provider from dropdown
    WebviewController->>WebviewController: handleProviderChange()
    
    loop For each field in providerInfo
        WebviewController->>WebviewController: createFormField(field, providerInfo)
        WebviewController->>DOM: Append field container
    end
```

**Sources:** [packages/vscode-extension/src/webview/scripts/semanticSearch.js:91](), [packages/vscode-extension/src/webview/scripts/semanticSearch.js:540-620]()

## Settings Persistence and Communication

Persistence is handled by the `ConfigManager` using `vscode.workspace.getConfiguration`. Communication between the webview and extension host uses `postMessage` [packages/vscode-extension/src/webview/scripts/semanticSearch.js:7](), [packages/vscode-extension/src/webview/scripts/semanticSearch.js:114-119]().

### Message Protocol

The `SemanticSearchController` handles messages from the extension host via a message event listener [packages/vscode-extension/src/webview/scripts/semanticSearch.js:101](). Key commands include:

- **`getConfig`**: Webview requests settings; extension host reads via `ConfigManager` and sends configuration back [packages/vscode-extension/src/webview/scripts/semanticSearch.js:168-171]().
- **`saveConfig`**: Webview sends form data via `handleFormSubmit`; extension host persists settings [packages/vscode-extension/src/webview/scripts/semanticSearch.js:98]().
- **`checkIndex`**: Webview requests the current indexing status to update UI buttons [packages/vscode-extension/src/webview/scripts/semanticSearch.js:136-140]().

**Sources:** [packages/vscode-extension/src/webview/scripts/semanticSearch.js:101-171](), [packages/vscode-extension/src/webview/scripts/semanticSearch.js:46-49]()

## Webpack Build Pipeline

The VS Code extension uses Webpack to bundle dependencies. Because the extension runs in a Node.js context but needs to handle WebAssembly and avoid native binary issues, the build pipeline includes specific stubs and exclusions.

### Build Configuration Key Points

- **Target**: `node` [packages/vscode-extension/webpack.config.js:6]().
- **Externals**: `vscode` is excluded as it is provided by the extension host [packages/vscode-extension/webpack.config.js:24]().
- **Stubs**: Native modules like `@zilliz/milvus2-sdk-node` and native `tree-sitter` are replaced with stubs to prevent runtime errors in the VS Code context [packages/vscode-extension/webpack.config.js:72-94]().
- **WASM Support**: `web-tree-sitter.wasm` and language parsers are copied to the `dist` directory for runtime loading [packages/vscode-extension/webpack.config.js:97-112](), [packages/vscode-extension/copy-assets.js:49-66]().
- **Path Aliasing**: Core packages are resolved directly to their source or distribution files [packages/vscode-extension/webpack.config.js:33-38]().

**Sources:** [packages/vscode-extension/webpack.config.js:1-114](), [packages/vscode-extension/copy-assets.js:1-68]()

---

