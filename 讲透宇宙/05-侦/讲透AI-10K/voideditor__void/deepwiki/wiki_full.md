# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/README.md](.devcontainer/README.md)
- [.voidrules](.voidrules)

</details>



This document provides a high-level introduction to Void’s purpose, architecture, core systems, and organization within the VS Code fork codebase. Void is an AI-powered fork of Visual Studio Code that deeply integrates Large Language Model (LLM) capabilities to enhance code editing through chat, inline editing, autocomplete, and tool automation.

For detailed guidance on specific topics, see the linked child pages at the end of this overview.

---

## What is Void?

Void is an **open-source AI-augmented fork of VS Code** designed to integrate large-scale language models deeply into the developer workflow. It extends VS Code by embedding LLM-driven features such as conversational chat, inline quick edits, AI autocompletion, and programmatic code transformations.

Key points:

- Forked from the [microsoft/vscode](https://github.com/microsoft/vscode) repository
- Transparently adds AI features without sending code data beyond LLM requests
- Supports a wide range of LLM providers (OpenAI, Anthropic, Gemini, Ollama, Mistral, Groq, and more)
- Enables local hosting and “bring your own model” scenarios
- Source code fully available at [github.com/voideditor/void](https://github.com/voideditor/void)

Void targets developers who want AI-assisted coding integrated naturally into their editor with full control and transparency.

**Sources:** [.voidrules:1-5](), [README.md:1-42]()

---

## Project Status

Development of Void is currently paused while exploring new coding paradigms, but the existing codebase remains fully functional and serves as a comprehensive example of how to build a VS Code fork integrated with AI assistant capabilities.

**Sources:** [README.md:25-30]()

---

## Architecture Foundations

### VS Code Backbone

Void builds entirely on top of VS Code’s core architecture, which includes:

- **Electron-based desktop application**
- **Monaco Editor** as the text editor engine
- **Service-oriented architecture** with dependency injection
- **Multi-process design** with separation between main and renderer processes
- **Native VS Code extensions and contribution points**

Custom Void features are confined mostly within the `src/vs/workbench/contrib/void/` directory for maintainability and modularity.

**Sources:** [.voidrules:3-5](), [package.json:185]() 

---

### Process Separation and IPC

Void respects VS Code’s multi-process Electron model to isolate UI from Node.js native modules and preserve security.

```mermaid
graph TB
    subgraph "Renderer Process (Browser)"
        UI["React UI Components<br/>src/vs/workbench/contrib/void/browser/react/"]
        Services["Service Layer<br/>IChatThreadService,<br/>IEditCodeService,<br/>IVoidSettingsService"]
        VSCodeAPI["VS Code APIs<br/>ICodeEditor, ITextModel,<br/>IFileService, ITerminalService"]
    end
    
    subgraph "Main Process (Node.js)"
        LLMMain["LLM Dispatcher Service<br/>src/vs/workbench/contrib/void/electron-main/llmMessage/"]
        MCPMain["MCP Service<br/>src/vs/workbench/contrib/void/electron-main/mcp/"]
        UpdateMain["Update Service"]
        MetricsMain["Analytics Service"]
    end
    
    subgraph "External Systems"
        Providers["LLM Providers<br/>OpenAI, Anthropic, Gemini, ..."]
        MCPServers["MCP Servers (Tools)"]
    end
    
    UI --> Services
    Services --> VSCodeAPI
    Services -. IPC Channels .-> LLMMain
    Services -. IPC Channels .-> MCPMain
    Services -. IPC Channels .-> UpdateMain
    Services -. IPC Channels .-> MetricsMain
    
    LLMMain --> Providers
    MCPMain --> MCPServers
```

- **Renderer process** hosts UI components, uses React for interface in `src/vs/workbench/contrib/void/browser/react/`.
- **Services** in the renderer provide main business logic, communicate via IPC to main.
- **Main process** does LLM calls, law enforcement on native modules, update downloads, and metrics.
- **IPC channels** ensure clean boundaries between renderer UI and Node.js logic.

**Sources:** [.voidrules:3](), [VOID_CODEBASE_GUIDE.md:19-31, 55-68]()

---

### Key Codebase Directories

| Directory | Description |
|-----------|-------------|
| `src/vs/workbench/contrib/void/` | All Void-specific source code |
| `.../browser/` | Renderer-side services and UI |
| `.../browser/react/` | React components and build scripts |
| `.../electron-main/` | Main process services including LLM and MCP |
| `.../common/` | Shared types and utilities |
| `extensions/open-remote-ssh/` | Remote SSH development extension |
| `extensions/open-remote-wsl/` | Remote WSL development extension |

**Sources:** [.voidrules:3-5](), [VOID_CODEBASE_GUIDE.md:19-31]()

---

## Core Systems

### AI/LLM Integration Pipeline

Void’s AI features flow through a layered architecture coordinating UI, services, message conversion, and provider calls:

```mermaid
graph LR
    subgraph "User Actions"
        Chat["AI Chat Interface"]
        QuickEdit["Ctrl+K Quick Edit"]
        Autocomplete["Autocomplete Suggestions"]
        Apply["Code Apply Actions"]
    end
    
    subgraph "Core Services"
        ChatService["IChatThreadService<br/>browser/chatThread/chatThreadService.ts"]
        EditService["IEditCodeService<br/>browser/editCode/editCodeService.ts"]
        ToolsService["IToolsService<br/>browser/tools/toolsService.ts"]
    end
    
    subgraph "Message Processing"
        Convert["ConvertToLLMMessageService<br/>convertToLLMMessageService.ts"]
        Preprocess["Context Window & Preprocessing"]
    end
    
    subgraph "Main Process Handlers"
        Dispatcher["sendLLMMessage<br/>electron-main/llmMessage/sendLLMMessage.ts"]
        Providers["LLM Provider Implementations"]
    end
    
    Chat --> ChatService
    QuickEdit --> ChatService
    Apply --> ChatService
    Autocomplete --> Dispatcher
    
    ChatService --> Convert
    ChatService --> ToolsService
    Convert --> Preprocess
    Preprocess --> Dispatcher
    
    Dispatcher --> Providers
```

- **`IChatThreadService`** orchestrates chat conversations, tool executions, and edits.
- **`ConvertToLLMMessageService`** adapts internal chat formats to provider-specific message schemas.
- **`sendLLMMessage`** dispatches IPC calls in the main process to concrete LLM API implementations.
- Providers include OpenAI, Anthropic, Gemini, Ollama, Mistral, Groq, and others.

**Sources:** [VOID_CODEBASE_GUIDE.md:55-68](), [package.json:75-82, 112-113, 125, 127]()

---

### React UI Layer and Build Pipeline

Void employs React 19 to build its user interface integrated with VS Code’s DOM and style system.

```mermaid
graph TB
    subgraph "Source Code"
        SrcTSX["src/*.tsx React components"]
        SrcCSS["src/styles.css Tailwind CSS"]
    end
    
    subgraph "Stage 1: scope-tailwind"
        ScopeTool["scope-tailwind CLI (prefixes classes)"]
        ScoppedTSX["src2/*.tsx scoped components"]
        ScopedCSS["src2/styles.css scoped"]
    end
    
    subgraph "Stage 2: tsup bundler"
        Tsup["tsup bundler (TS -> ESM)"]
        Bundles["out/*/index.js component bundles"]
    end
    
    subgraph "VS Code Integration"
        Contrib["void.contribution.ts mounts components"]
        DOM["React.createRoot mounted in DOM"]
    end
    
    SrcTSX --> ScopeTool
    SrcCSS --> ScopeTool
    ScopeTool --> ScoppedTSX
    ScopeTool --> ScopedCSS
    ScoppedTSX --> Tsup
    ScopedCSS --> Tsup
    Tsup --> Bundles
    Bundles --> Contrib
    Contrib --> DOM
```

- The first build step scopes CSS to avoid collisions with VS Code’s global styles.
- The second step bundles components as ESM modules for VS Code to load.
- Components cover chat sidebar, settings, quick edit, tooltips, onboarding, diffs, and editor widgets.

**Sources:** [src/vs/workbench/contrib/void/browser/react/build.js:1-154](), [src/vs/workbench/contrib/void/browser/react/tsup.config.js:1-43](), [package.json:13-14]()

---

### Service Layer Architecture

Void implements singleton services following VS Code’s dependency injection conventions:

| Service | Folder | Process | Responsibility |
|---------|--------|---------|----------------|
| `IChatThreadService` | `browser/chatThread/` | Renderer | Manages chat conversations, LLM calls, tool integration |
| `IEditCodeService` | `browser/editCode/` | Renderer | Manages code diffs, streaming edits, apply workflows |
| `IVoidSettingsService` | `browser/voidSettings/` | Renderer | Stores provider configs, models, persists preferences |
| `ILLMMessageService` | `browser/llmMessage/` | Renderer (proxy) | IPC proxy to main process LLM dispatcher |
| `IToolsService` | `browser/tools/` | Renderer | Validates and executes built-in and MCP tools |
| `IMCPService` | `browser/mcp/` | Renderer (proxy) | Proxies MCP tool handling to main process |
| `IVoidUpdateService` | `browser/voidUpdate/` | Renderer (proxy) | Manages update checks and notifications |
| `IMetricsService` | `browser/metrics/` | Renderer (proxy) | Sends analytics to PostHog |

Proxy services handle bridging renderer and main process logic, especially for Node.js native modules and external APIs.

**Sources:** [VOID_CODEBASE_GUIDE.md:49]()

---

## Entry Points and User Interaction

Void initializes largely like standard VS Code:

1. Electron main process boots and launches VS Code workbench
2. The workbench loads user interface components
3. Void contributions activate in `src/vs/workbench/contrib/void/browser/void.contribution.ts`, registering services and UI elements

Commands (actions) are registered for user interaction via keyboard shortcuts and command palette:

```mermaid
graph TB
    subgraph "User Input"
        Keyboard["Keyboard (e.g. Cmd+L, Cmd+K, Cmd+Shift+L)"]
        CmdPalette["Command Palette (Cmd+Shift+P)"]
    end
    
    subgraph "Actions Layer"
        ActionsDef["Action Definitions<br/>void-*.action.ts"]
        ActionsImpl["Action Implementations<br/>addToChat(), openQuickEdit(), newThread()"]
    end
    
    subgraph "Services"
        Services["ChatThreadService, EditCodeService, etc."]
    end
    
    Keyboard --> ActionsDef
    CmdPalette --> ActionsDef
    ActionsDef --> ActionsImpl
    ActionsImpl --> Services
```

Notable commands include adding code to chat, quick edit opening, new chat thread creation, and accepting or rejecting AI-suggested diffs.

**Sources:** [VOID_CODEBASE_GUIDE.md:51-52]()

---

## Build System Summary

Void uses a two-stage React build pipeline to integrate Tailwind CSS into VS Code:

- **Stage 1: scope-tailwind** prefixes all Tailwind CSS classes with `void-` to avoid conflicts with VS Code’s global CSS.
- **Stage 2: tsup** bundles the scoped React components into ESM modules for efficient loading.

These coordinated steps enable seamless embedding of React UI in the VS Code environment.

For the full VS Code build, Gulp orchestrates TypeScript compilation, extension building, and packaging.

**Sources:** [src/vs/workbench/contrib/void/browser/react/build.js:1-154](), [src/vs/workbench/contrib/void/browser/react/tsup.config.js:1-43](), [package.json:12-72]()

---

## Remote Development Capabilities

Void supports remote development workflows through extensions for SSH and WSL:

```mermaid
graph LR
    subgraph "Local Machine"
        VoidClient["Void IDE Client"]
        OpenRemoteSSH["open-remote-ssh Extension"]
        OpenRemoteWSL["open-remote-wsl Extension"]
    end
    
    subgraph "Remote Machine"
        ServerSetup["Server Installation Scripts"]
        VoidServer["Void Remote Server Binary"]
        ExtensionHost["VS Code Extension Host"]
    end
    
    subgraph "Binary Host"
        GitHubReleases["GitHub Releases for Binaries"]
    end
    
    VoidClient --> OpenRemoteSSH
    VoidClient --> OpenRemoteWSL
    OpenRemoteSSH --> ServerSetup
    OpenRemoteWSL --> ServerSetup
    ServerSetup --> GitHubReleases
    GitHubReleases --> VoidServer
    VoidServer --> ExtensionHost
```

Scripts automate server installation on remote hosts, downloading platform binaries from GitHub releases, enabling full remote VS Code experience with AI capabilities.

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:205-626](), [extensions/open-remote-wsl/src/serverSetup.ts:137-353](), [extensions/open-remote-ssh/package.json:70-75](), [extensions/open-remote-wsl/package.json:37-42]()

---

## Dependency Highlights

Void builds on critical dependencies aligned with AI and modern web development:

| Category | Package | Version | Role |
|----------|---------|---------|------|
| AI Providers | `@anthropic-ai/sdk` | ^0.40.0 | Anthropic client |
|  | `openai` | ^4.96.0 | OpenAI API client |
|  | `@google/genai` | ^0.13.0 | Google Gemini SDK |
|  | `ollama` | ^0.5.15 | Local Ollama client |
|  | `@mistralai/mistralai` | ^1.6.0 | Mistral AI client |
|  | `groq-sdk` | ^0.20.1 | Groq API client |
|  | `@modelcontextprotocol/sdk` | ^1.11.2 | MCP integration |
| UI Framework | `react` | ^19.1.0 | React UI library |
|  | `react-dom` | ^19.1.0 | React DOM rendering |
| Styling | `tailwindcss` | ^3.4.17 | CSS utilities |
|  | `scope-tailwind` | ^1.0.9 | CSS class scoping |
| Build | `tsup` | ^8.4.0 | Bundler |
| Core | `electron` | 34.3.2 | Electron desktop runtime |

---

## Next Steps

To learn more about Void in detail, explore the following child wiki pages:

- [Getting Started](#1.1) — Installation, prerequisites, and first run
- [Contributing to Void](#1.2) — Development workflow and build process
- [Architecture Overview](#1.3) — Detailed system architecture and process interaction

These pages will help you navigate setup, extend the codebase, and develop understanding of Void’s internals.

---

# Summary

Void is a robust open-source fork of VS Code that integrates LLM capabilities tightly into the developer experience. Its architecture preserves VS Code’s modularity and security boundaries while empowering LLM-powered chat, editing, autocomplete, and tooling. The codebase is designed for transparency, extensibility, and remote development, with modern React UI and a clean service layering approach.

---

**Sources:**

- [.voidrules:1-16]()
- [README.md:1-42, 25-30]()
- [package.json:1-10, 12-72, 74-138, 140-256]()
- [VOID_CODEBASE_GUIDE.md:1-168]()
- [src/vs/workbench/contrib/void/browser/react/build.js:1-154]()
- [src/vs/workbench/contrib/void/browser/react/tsup.config.js:1-43]()
- [extensions/open-remote-ssh/src/serverSetup.ts:1-626]()
- [extensions/open-remote-wsl/src/serverSetup.ts:1-353]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.configurations/configuration.dsc.yaml](.configurations/configuration.dsc.yaml)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)

</details>



This page guides you through installing Void, completing the initial setup, and using core features for the first time. For information about Void’s architecture and how systems interact, see [Architecture Overview](#1.3). For development and contribution instructions, see [Contributing to Void](#1.2).

## Purpose and Scope

This document covers:

- Downloading and installing Void
- First-time onboarding flow and provider configuration
- Model selection for different features
- Basic usage of Chat and Quick Edit features

After completing this guide, you will have Void installed with at least one LLM provider configured and be ready to use AI-powered coding features.

---

## Installation

### Downloading Void

Void distributes pre-built binaries for macOS, Windows, and Linux. Download the appropriate version for your platform from the [Void website](https://voideditor.com) or the [GitHub releases page](https://github.com/voideditor/binaries/releases).

**Platform-specific installers:**

- **macOS**: `.dmg` file for drag-and-drop installation
- **Windows**: `.exe` installer or portable `.zip`
- **Linux**: `.deb`, `.rpm`, or `.tar.gz` depending on distribution

The binary naming convention follows:

```
void-{platform}-{arch}-{version}
```

where `platform` is `darwin`, `win32`, or `linux`, and `arch` is typically `x64` or `arm64`.

### Development Environment Prerequisites

If you intend to build Void from source or develop on it, the following prerequisites are recommended:

- **Git**
- **Node.js 20** (LTS)
- **Python 3.10**
- **Visual Studio 2022 Build Tools** (Windows only)

These can be installed using the Windows winget package manager with the configuration manifest `.configurations/configuration.dsc.yaml`, which automates dependencies installation for Windows developers.

For cross-platform development, the repository includes a [Dev Container](.devcontainer/devcontainer.json) that sets up a containerized environment with Rust, desktop-lite features, and VNC support for GUI access. After opening the container, the post-create script (`.devcontainer/post-create.sh`) runs `npm install` and starts Void in development mode.

**Sources:**  
[.configurations/configuration.dsc.yaml:1-56]()  
[.devcontainer/devcontainer.json:1-53]()  
[.devcontainer/post-create.sh:1-4]()

### First Launch

On first launch, Void displays a full-screen onboarding interface. This onboarding flow is required before accessing the editor and ensures you have at least one Chat model configured.

**Sources:**  
[VoidOnboarding.tsx:18-40]()

---

## Onboarding Flow

### Overview

The onboarding process guides you through provider setup and model configuration. The flow consists of multiple pages to help you select and configure an LLM provider matching your requirements.

```mermaid
graph LR
    WelcomePage["VoidOnboardingContent: Welcome Page"] --> ProviderType["Provider Type Selection"]
    ProviderType --> AddProvider["Add Provider Page (Tabbed Interface)"]
    AddProvider --> Completion["Complete Onboarding"]
    Completion --> EditorEntry["Void Editor Main Interface"]
```

The onboarding state is driven by the `VoidOnboardingContent` React component, which tracks the current page index and manages selections of providers and models.

**Sources:**  
[VoidOnboarding.tsx:470-593]()

### Provider Type Selection

The first onboarding page presents options to select what type of provider to use:

| Option   | Providers Included               | Description                                      |
|----------|--------------------------------|-------------------------------------------------|
| **Smart** | Anthropic, OpenAI, Gemini, OpenRouter | Highest performing models on benchmarks         |
| **Private** | Ollama, vLLM, OpenAI-Compatible, LM Studio | Local/self-hosted models prioritizing privacy  |
| **Cheap** | Gemini, DeepSeek, OpenRouter, Ollama, vLLM | Free tiers or affordable options                 |
| **All** | All available providers          | Access to entire set of configured providers     |

```mermaid
graph TB
    wantToUseOption["wantToUseOption state"] --> Smart["smart → anthropic, openAI, gemini, openRouter"]
    wantToUseOption --> Private["private → ollama, vLLM, openAICompatible, lmStudio"]
    wantToUseOption --> Cheap["cheap → gemini, deepseek, openRouter, ollama, vLLM"]
    wantToUseOption --> All["all → providerNames (all providers)"]
```

**Sources:**  
[VoidOnboarding.tsx:468-517]()  
[voidSettingsTypes.ts:16-20]()

### Add Provider Page

The second onboarding page organizes providers into tabs:

- **Free:** Gemini, OpenRouter
- **Paid:** Cloud API providers requiring keys
- **Local:** Ollama, vLLM, LM Studio detected automatically
- **Cloud/Other:** Google Vertex, Azure, AWS Bedrock, LiteLLM, OpenAI-Compatible

Within each tab, users configure API keys or endpoints and select enabled models.

```mermaid
graph TB
    AddProviderPage["AddProvidersPage Component"]
    AddProviderPage --> TabSelection["Tab Selector: Free / Paid / Local / Cloud"]
    TabSelection --> ProviderList["List of Providers in Tab"]
    ProviderList --> ProviderSettings["SettingsForProvider Component"]
    ProviderSettings --> ModelSelection["Model List & Feature Enabling"]

    ModelSelection --> FeatureChecklist["Feature Enablement Checklist"]
    FeatureChecklist --> ChatModel["Chat Model"]
    FeatureChecklist --> CtrlKModel["Ctrl+K Model"]
    FeatureChecklist --> AutocompleteModel["Autocomplete Model"]
    FeatureChecklist --> ApplyModel["Apply Model"]
    FeatureChecklist --> SCMModel["SCM Model"]
```

Each provider’s settings include `SettingsAtProvider` data structures with fields such as:

- `apiKey` (for API providers)
- `models` (array of configured models with properties like `modelName`, `type` (`default`, `autodetected`, `custom`), and `isHidden`)
- `_didFillInProviderSettings` (boolean flag indicating configuration completion)

Validation enforces that at least one Chat model is enabled before proceeding.

**Example: Anthropic Provider Settings**

```mermaid
graph LR
    SettingsAtProvider["SettingsAtProvider<anthropic>"]
    SettingsAtProvider --> ApiKey["apiKey: string"]
    SettingsAtProvider --> Models["models: VoidStatefulModelInfo[]"]
    SettingsAtProvider --> DidFillFlag["_didFillInProviderSettings: boolean"]
```

**Sources:**  
[VoidOnboarding.tsx:96-273]()  
[voidSettingsTypes.ts:32-50]()  
[voidSettingsTypes.ts:398-430]()

### Local Provider Auto-Detection

Void automatically detects running local providers (Ollama, vLLM, LM Studio) and retrieves their available models.

**Detection Flow:**

```mermaid
graph TB
    RefreshModelsAction["User triggers Refresh Models"] --> VoidSettingsService["VoidSettingsService.setAutodetectedModels()"]
    VoidSettingsService --> SendRequests["Send API Requests"]
    SendRequests --> OllamaList["Call ollamaList()"]
    SendRequests --> OpenAIList["Call _openaiCompatibleList()"]
    
    OllamaList --> ParseResponse["Parse and Extract Model Info"]
    OpenAIList --> ParseResponse

    ParseResponse --> UpdateSettings["Update models array with type='autodetected'"]
    UpdateSettings --> Persist["Persist updated settings to storage"]
```

The Ollama detection uses the Ollama API to list available models at the configured endpoint, overwriting previous autodetected models but preserving user custom models.

**Sources:**  
[voidSettingsService.ts:74-104]()  
[sendLLMMessage.impl.ts:628-650]()  
[sendLLMMessage.impl.ts:398-423]()

---

## Model Selection and Feature Mapping

Void supports independent model selection per feature. The primary features requiring models include:

| Feature     | Display Name      | Requirements                   | Syncing Behavior          |
|-------------|-------------------|--------------------------------|--------------------------|
| `Chat`      | Chat              | Any model                      | Primary model selection   |
| `Ctrl+K`    | Quick Edit        | Any model                      | Independent               |
| `Autocomplete` | Autocomplete      | Requires Fill-In-Middle (FIM) support | Independent               |
| `Apply`     | Fast Apply        | Any model                      | Syncs to Chat by default  |
| `SCM`       | Commit Message Gen | Any model                      | Syncs to Chat by default  |

### Feature-to-Model Mapping Storage

Mappings are stored in the `VoidSettingsState`'s `modelSelectionOfFeature` property which maps feature names to a `ModelSelection` object or `null`.

```mermaid
graph TB
    VoidSettingsState["VoidSettingsState"]
    VoidSettingsState --> ModelSelectionOfFeature["modelSelectionOfFeature"]
    ModelSelectionOfFeature --> ChatFeature["'Chat': ModelSelection | null"]
    ModelSelectionOfFeature --> CtrlKFeature["'Ctrl+K': ModelSelection | null"]
    ModelSelectionOfFeature --> AutoFeature["'Autocomplete': ModelSelection | null"]
    ModelSelectionOfFeature --> ApplyFeature["'Apply': ModelSelection | null"]
    ModelSelectionOfFeature --> SCMFeature["'SCM': ModelSelection | null"]
    
    ModelSelection["ModelSelection type"]
    ModelSelection --> ProviderName["providerName: ProviderName"]
    ModelSelection --> ModelName["modelName: string"]
```

### Fill-In-Middle (FIM) Requirement for Autocomplete

The `Autocomplete` feature requires models supporting FIM. This is enforced via a filter function when validating model selections:

```typescript
// voidSettingsService.ts excerpt
'Autocomplete': {
  filter: (o, opts) => getModelCapabilities(o.providerName, o.modelName, opts.overridesOfModel).supportsFIM,
  emptyMessage: { message: 'No models support FIM', priority: 'always' }
}
```

Models known to support FIM include Codestral and Devstral from Mistral, Qwen 2.5 Coder, Starcoder2, and CodeGemma 2b.

**Sources:**  
[voidSettingsTypes.ts:365-385]()  
[voidSettingsService.ts:107-121]()  
[modelCapabilities.ts:162-203]()

### Model Capabilities System

Model capabilities are statically defined in `modelCapabilities.ts` as `VoidStaticModelInfo` objects. These capabilities describe each model’s features and behavior.

Key properties in `VoidStaticModelInfo`:

```mermaid
graph TB
    VoidStaticModelInfo["VoidStaticModelInfo"]
    VoidStaticModelInfo --> ContextWindow["contextWindow: number"]
    VoidStaticModelInfo --> ReservedOutputTokenSpace["reservedOutputTokenSpace: number | null"]
    VoidStaticModelInfo --> SystemMessageSupport["supportsSystemMessage: false | 'system-role' | 'developer-role' | 'separated'"]
    VoidStaticModelInfo --> ToolFormat["specialToolFormat?: 'openai-style' | 'anthropic-style' | 'gemini-style'"]
    VoidStaticModelInfo --> FIMSupport["supportsFIM: boolean"]
    VoidStaticModelInfo --> ReasoningCapabilities["reasoningCapabilities: false | ReasoningInfo"]
    VoidStaticModelInfo --> CostInfo["cost: { input:number, output:number, cache_read?:number, cache_write?:number }"]
```

Capabilities are organized into named sets by provider:

- `openAIModelOptions` (OpenAI models)
- `anthropicModelOptions` (Anthropic)
- `geminiModelOptions` (Gemini)
- `openSourceModelOptions_assumingOAICompat` (Open source models compatible with OpenAI API)

Fallback capabilities attempt pattern matching on model names for unmapped models.

**Sources:**  
[modelCapabilities.ts:162-252]()  
[modelCapabilities.ts:479-703]()

---

## Basic Usage

### Opening the Sidebar

Once onboarding is complete, Void opens to the main editor interface. The AI sidebar appears and can be toggled with:

- **Keybinding:** `Cmd+B` (Mac) or `Ctrl+B` (Windows/Linux)
- **Menu:** View → Sidebar

The sidebar includes:

- Chat interface for conversational AI
- Thread history for conversation management
- Settings button for model/provider configuration

```mermaid
graph LR
    VoidSidebar["VoidSidebar Component"] --> SidebarChat["SidebarChat Component"]
    SidebarChat --> MessageList["Chat Message List"]
    SidebarChat --> InputArea["Message Input Area"]
    SidebarChat --> ThreadControls["Thread Controls"]

    InputArea --> SendMessage["Send Message Action"]
    SendMessage --> ChatThreadService["IChatThreadService"]
```

**Sources:**  
[VOID_CODEBASE_GUIDE.md:56-68]()  
[SidebarChat.tsx:20-80]()

### Sending Your First Chat Message

User’s chat message handling flow:

1. Type message in the sidebar input.
2. Press Enter or click send.
3. Message is appended via `ChatThreadService.sendMessage()` to the current conversation.
4. Message is converted to provider-specific format by `ConvertToLLMMessageService`.
5. Sent to the main process via IPC channel `void-channel-llmMessage`.
6. Dispatched by `sendLLMMessage` to the corresponding provider’s SDK implementation.
7. Response streams back incrementally triggering `onText` callbacks.
8. UI updates show streaming response text in chat.

```mermaid
graph TB
    UserTyping["User Types Message"] --> SendMessage["ChatThreadService.sendMessage()"]
    SendMessage --> ConvertMessage["ConvertToLLMMessageService.convert()"]
    ConvertMessage --> IPCChannel["IPC void-channel-llmMessage"]
    IPCChannel --> Dispatcher["sendLLMMessage Dispatcher"]

    Dispatcher --> ProviderImpl["Provider Implementation"]
    ProviderImpl --> AnthropicSDK["Anthropic SDK"]
    ProviderImpl --> OpenAISDK["OpenAI SDK"]
    ProviderImpl --> OllamaSDK["Ollama SDK"]
    ProviderImpl --> GeminiSDK["Gemini SDK"]

    ProviderImpl --> StreamResponse["Stream Response"]
    StreamResponse --> OnTextCallback["onText() Callback"]
    OnTextCallback --> UIUpdate["Chat UI Update"]
```

If Chat is set to "agent" mode, LLM can initiate tool calls, which appear as special messages with approval mechanisms.

**Sources:**  
[sendLLMMessage.impl.ts:1-388]()  
[VOID_CODEBASE_GUIDE.md:55-68]()  
[ConvertToLLMMessageService.ts:10-55]()

### Using Quick Edit (Ctrl+K)

Quick Edit allows inline modification of code through AI assistance without leaving the editor or switching to the sidebar.

**Activation workflow:**

1. Place the text cursor where edits are desired.
2. Press `Ctrl+K` (`Cmd+K` on Mac).
3. An inline input widget appears.
4. Enter your instruction and press Enter.

**Processing flow:**

```mermaid
graph TB
    CtrlKPressed["Ctrl+K Pressed"] --> ShowInput["Show Inline Input Widget"]
    ShowInput --> UserInstruction["User Types Instruction"]
    UserInstruction --> CreateDiffZone["EditCodeService.startEdit()"]
    CreateDiffZone --> SendToLLM["Send instruction to Ctrl+K model"]
    SendToLLM --> StreamChanges["Stream LLM Response"]
    StreamChanges --> UpdateDiffZone["Update DiffZone with diffs"]
    UpdateDiffZone --> DisplayDiffs["Show red/green inline diffs"]
    DisplayDiffs --> CommandBar["Show Command Bar for Accept/Reject"]
```

The DiffZone concept tracks and manages regions of code under edit. Changes stream and appear as colored diffs.

- **Fast Apply:** LLM outputs search-and-replace blocks marking old and new code sections.
- **Slow Apply:** LLM rewrites entire file region. Slower but more thorough; configurable.

**Sources:**  
[VOID_CODEBASE_GUIDE.md:84-97]()  
[QuickEdit.tsx:10-45]()  
[editCodeService.ts:50-120]()

---

## Provider Configuration Details

### Default Provider Settings

Default endpoints and APIs for well-known providers include:

| Provider    | Default Endpoint                    | Notes                         |
|-------------|-----------------------------------|-------------------------------|
| Ollama      | `http://127.0.0.1:11434`          | Local API                     |
| vLLM        | `http://localhost:8000`            | Local API                     |
| LM Studio   | `http://localhost:1234`            | Local API                     |
| LiteLLM     | `http://localhost:4000`            | Local API                     |

API key formats vary by cloud provider (OpenAI, Anthropic, Gemini, Groq, DeepSeek, etc.)

**Sources:**  
[modelCapabilities.ts:12-69]()  
[voidSettingsTypes.ts:113-133]()

### Encrypted Storage of Settings

Void stores provider settings and sensitive data such as API keys encrypted in VS Code’s storage service.

Storage flow:

```mermaid
graph LR
    VoidSettingsState["VoidSettingsState"] --> Encrypt["IEncryptionService.encrypt()"]
    Encrypt --> Store["IStorageService.store() with key=VOID_SETTINGS_STORAGE_KEY"]
    Store --> EncryptedData["Encrypted JSON Blob"]

    OnStartup["Read Encrypted Blob"] --> Decrypt["IEncryptionService.decrypt()"]
    Decrypt --> ParseJSON["JSON.parse()"]
    ParseJSON --> InitializeState["Initialize VoidSettingsState"]
```

Scope: `StorageScope.APPLICATION` (global), Target: `StorageTarget.USER`.

**Sources:**  
[voidSettingsService.ts:350-366]()

---

## Summary Diagram: Bridging Natural Language to Code Entities (Getting Started)

```mermaid
graph TD
  subgraph Natural_Language_Space
    Onboarding["Onboarding Flow"]
    ProviderSelection["Provider Type Selection"]
    AddProviderPage["Add Provider Page"]
    ModelSelection["Model Selection per Feature"]
    BasicUsage["Basic Usage: Chat, Quick Edit"]
  end

  subgraph Code_Entity_Space
    VoidOnboardingComponent["VoidOnboarding.tsx"]
    SettingsAtProviderType["SettingsAtProvider Types"]
    VoidSettingsStateClass["VoidSettingsState"]
    ChatThreadServiceInterface["IChatThreadService"]
    ConvertLLMMessageService["ConvertToLLMMessageService"]
    SendLLMMessageDispatcher["sendLLMMessage Dispatcher"]
    EditCodeServiceClass["IEditCodeService"]
    QuickEditComponents["QuickEdit.tsx"]
    ModelCapabilitiesModule["modelCapabilities.ts"]
    VoidSettingsServiceClass["VoidSettingsService"]
  end

  Onboarding -->|Implemented by| VoidOnboardingComponent
  ProviderSelection -->|Uses settings types| SettingsAtProviderType
  AddProviderPage -->|Manages state in| VoidSettingsStateClass
  ModelSelection -->|Reads from/writes to| VoidSettingsStateClass
  BasicUsage -->|Chat messages via| ChatThreadServiceInterface
  BasicUsage -->|Message conversion| ConvertLLMMessageService
  BasicUsage -->|Message sending| SendLLMMessageDispatcher
  BasicUsage -->|Quick Edit UI| QuickEditComponents
  BasicUsage -->|Inline edits managed by| EditCodeServiceClass
  ModelSelection -->|Model info from| ModelCapabilitiesModule
  AddProviderPage -->|Model filtering| VoidSettingsServiceClass
  VoidOnboardingComponent -->|Calls| VoidSettingsServiceClass
```

---

## Next Steps

After completing initial setup, explore:

- **[Sidebar Chat and Thread Management](#2.1):** Managing conversations and chat features.
- **[Settings and Model Selection](#2.2):** Advanced configuration and per-feature model management.
- **[Quick Edit (Ctrl+K)](#2.3):** Inline editing with AI assistance.
- **[Code Editing and Apply System](#2.5):** Understanding diff application and workflows.
- **[Autocomplete and Inline Suggestions](#2.6):** Configuring AI autocomplete.

For development and contribution:

- **[Contributing to Void](#1.2):** Development environment setup and build pipelines.
- **[Architecture Overview](#1.3):** Deep dive into system design and architecture.

---

**Sources:**  
[.configurations/configuration.dsc.yaml]()  
[.devcontainer/devcontainer.json]()  
[.devcontainer/post-create.sh]()  
[VoidOnboarding.tsx]()  
[voidSettingsTypes.ts]()  
[voidSettingsService.ts]()  
[modelCapabilities.ts]()  
[sendLLMMessage.impl.ts]()  
[QuickEdit.tsx]()  
[editCodeService.ts]()  
[VOID_CODEBASE_GUIDE.md]()  
[ConvertToLLMMessageService.ts]()

---

# Page: Contributing to Void

# Contributing to Void

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer-lock.json](.devcontainer/devcontainer-lock.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/install-vscode.sh](.devcontainer/install-vscode.sh)
- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)

</details>



This document provides a comprehensive guide to contributing to the Void project, covering development environment setup, build processes, and contribution workflows. For information about the overall architecture of Void, see [Architecture Overview](#1.3). For detailed build system documentation, see [Build System and Pipeline](#5.1). For React component integration patterns, see [React Component Architecture](#5.2).

---

## Prerequisites by Platform

Before contributing to Void, you must install platform-specific dependencies required to build native modules and compile the project.

### macOS Prerequisites

**Requirements:**
- Python (typically pre-installed)
- Xcode Command Line Tools (typically pre-installed)

Verify installation with `xcode-select -p`. If not installed, run `xcode-select --install`.

### Windows Prerequisites

**Requirements:**
- Visual Studio 2022 (Community Edition) or VS Build Tools
- Specific workloads and components

**Installation Steps:**

1. Download and install [Visual Studio 2022](https://visualstudio.microsoft.com/thank-you-downloading-visual-studio/?sku=Community)

2. In the Workloads tab, select:
   - `Desktop development with C++`
   - `Node.js build tools`

3. In the Individual Components tab, select:
   - `MSVC v143 - VS 2022 C++ x64/x86 Spectre-mitigated libs (Latest)`
   - `C++ ATL for latest build tools with Spectre Mitigations`
   - `C++ MFC for latest build tools with Spectre Mitigations`

### Linux Prerequisites

**Debian/Ubuntu:**
```bash
sudo apt-get install build-essential g++ libx11-dev libxkbfile-dev libsecret-1-dev libkrb5-dev python-is-python3
```

**Red Hat/Fedora:**
```bash
sudo dnf install @development-tools gcc gcc-c++ make libsecret-devel krb5-devel libX11-devel libxkbfile-devel
```

**SUSE/openSUSE:**
```bash
sudo zypper install patterns-devel-C-C++-devel_C_C++ krb5-devel libsecret-devel libxkbfile-devel libX11-devel
```

Additionally, install `node-gyp` globally:
```bash
npm install -g node-gyp
```

**Node.js Version:**
Void requires Node.js version `20.18.2` as specified in [.nvmrc](). Use [nvm](https://github.com/nvm-sh/nvm) to manage Node versions:
```bash
nvm install
nvm use
```

**Sources:** [HOW_TO_CONTRIBUTE.md:27-53]()

---

## Development Environment Setup

### Initial Repository Setup

**Clone and Install:**
```bash
git clone https://github.com/voideditor/void
cd void
npm install
```

The `npm install` command executes essential scripts:
- `build/npm/preinstall.js` — performs pre-installation validation
- `build/npm/postinstall.js` — handles setup tasks post-installation

### Entering Developer Mode

Developer Mode initializes file watchers that automatically recompile source files upon changes, enabling continuous development. Note that the initial build may take approximately 5 minutes.

**Platform-specific shortcut keys to start Developer Mode:**

| Platform | Shortcut        |
|----------|-----------------|
| Windows  | <kbd>Ctrl+Shift+B</kbd> |
| macOS    | <kbd>Cmd+Shift+B</kbd>  |
| Linux    | <kbd>Ctrl+Shift+B</kbd> |

This triggers the VS Code task defined in `.vscode/tasks.json` which runs:

- `npm run watch-client` — watches and compiles core TypeScript sources under `src/vs/**`
- `npm run watch-extensions` — watches and compiles extension code under `extensions/**`

**Alternatively, run in terminal:**
```bash
npm run watch
```
This executes `npm-run-all -lp watch-client watch-extensions` (see [package.json:24-38]()).

### Development Workflow Diagram

```mermaid
graph TB
    Clone["git clone<br/>voideditor/void"]
    Install["npm install<br/>Executes pre/postinstall scripts"]
    DevMode["Developer Mode<br/>Cmd/Ctrl+Shift+B<br/>(npm run watch)"]
    
    WatchClient["watch-client<br/>Compiles src/vs/**/*.ts"]
    WatchExtensions["watch-extensions<br/>Compiles extensions/**/*.ts"]
    WatchReact["watchreact (optional)<br/>Rebuild React components"]
    
    LaunchDev["Launch Dev Window<br/>./scripts/code.sh / code.bat"]
    
    Reload["Reload Window<br/>Cmd/Ctrl+R"]
    
    Clone --> Install
    Install --> DevMode
    DevMode --> WatchClient
    DevMode --> WatchExtensions
    DevMode -.optional.-> WatchReact
    
    WatchClient --> LaunchDev
    WatchExtensions --> LaunchDev
    
    LaunchDev --> Reload
    Reload -.code changes.-> Reload
    
    style Clone fill:#f9f9f9
    style DevMode fill:#f9f9f9
    style LaunchDev fill:#f9f9f9
```

**Sources:** [HOW_TO_CONTRIBUTE.md:55-73](), [package.json:12-38]()

---

## Development Window Launch

After configuring Developer Mode, launch a development instance of Void.

**Launch Script by Platform:**

| Platform      | Script           | Location            |
|---------------|------------------|---------------------|
| Windows       | `./scripts/code.bat` | [scripts/code.bat]() |
| macOS/Linux   | `./scripts/code.sh`  | [scripts/code.sh]()  |

**Recommended Flags for Isolation:**

```bash
./scripts/code.sh --user-data-dir ./.tmp/user-data --extensions-dir ./.tmp/extensions
```

These flags isolate user data and extensions to the `.tmp` folder, allowing environment reset by deleting `.tmp`.

**Reload Changes:**

- Press <kbd>Cmd+R</kbd> (macOS) or <kbd>Ctrl+R</kbd> (Windows/Linux) to reload the active window.
- Or open the Command Palette <kbd>Cmd+Shift+P</kbd> / <kbd>Ctrl+Shift+P</kbd> and run `Reload Window`.

**Stopping Watch Processes:**
- Use <kbd>Ctrl+D</kbd> in the terminal to gracefully stop watch processes.
- **Avoid** <kbd>Ctrl+C</kbd>, which closes the terminal but leaves the watcher running in the background.

**Sources:** [HOW_TO_CONTRIBUTE.md:66-72]()

---

## Build System Architecture

Void extends the existing VS Code build system with a custom two-stage React build pipeline. It uses VS Code’s Gulp tasks for TypeScript compilation and a separate pipeline for React components with scoped Tailwind CSS.

### Core TypeScript Compilation

VS Code’s native Gulp tasks compile core and extension TypeScript:

| Task             | File           | Purpose                         |
|------------------|----------------|--------------------------------|
| `compile`        | gulpfile.js    | One-time full TypeScript build |
| `watch-client`   | gulpfile.js    | Watch core source files (`src/vs/**`)  |
| `watch-extensions`| gulpfile.js   | Watch extension files (`extensions/**`) |

---

### React Build Pipeline Overview

Void’s React UI components use a **two-stage build** to integrate:

1. **Scope Tailwind CSS and Component Prefixing** (to avoid style conflicts)
2. **Bundle with TSUP** to produce ESM modules consumable by the Void extension host

```mermaid
graph LR
    subgraph "Stage 1: CSS Scoping"
        Src["src/<br/>React .tsx + .css"]
        ScopeTailwind["scope-tailwind CLI"]
        Src2["src2/<br/>Scoped .tsx + .css<br/>(void- prefix)"]
    end
    
    subgraph "Stage 2: Bundling"
        Tsup["tsup bundler<br/>TypeScript + React bundling"]
        Out["out/<br/>ESM bundles<br/>7 main components"]
    end
    
    subgraph "Runtime Loading"
        Registry["Component Registry<br/>via void.contribution.ts"]
        MountFns["Mount Functions<br/>mountVoidSidebar(), mountVoidSettings(), etc."]
    end

    Src --> ScopeTailwind
    ScopeTailwind --> Src2
    Src2 --> Tsup
    Tsup --> Out
    Out --> Registry
    Registry --> MountFns
    
    style ScopeTailwind fill:#f9f9f9
    style Tsup fill:#f9f9f9
    style Out fill:#f9f9f9
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/build.js:1-154](), [VOID_CODEBASE_GUIDE.md:128-130]()

---

## React Component Build Pipeline

### Stage 1: CSS Scoping with `scope-tailwind`

The `scope-tailwind` CLI processes React component `.css` and `.tsx` files by prefixing all Tailwind CSS classes with `void-` and wrapping styles inside a `.void-scope` selector to prevent style conflicts with VS Code’s global CSS.

**Process Example:**

- Input CSS (`src/styles.css`):
  ```css
  .button {
    background: blue;
  }
  ```
- Transformed CSS (`src2/styles.css`):
  ```css
  .void-scope .void-button {
    background: blue;
  }
  ```

**Typical Command:**
```bash
npx scope-tailwind ./src -o ./src2/ -s void-scope -c styles.css -p "void-"
```

- **Input directory:** `src/`
- **Output directory:** `src2/`
- **Scope wrapper:** `.void-scope`
- **Class prefix:** `void-`

This ensures all React UI elements have uniquely namespaced CSS classes.

### Stage 2: Bundling with `tsup`

The `tsup` tool bundles the scoped `.tsx` React components from `src2/` into ES modules suitable for direct consumption in the VS Code extension environment.

**Configuration Highlights:** (in `tsup.config.js`)

- **Entry points:**  
  ```js
  [
    './src2/void-editor-widgets-tsx/index.tsx',
    './src2/sidebar-tsx/index.tsx',
    './src2/void-settings-tsx/index.tsx',
    './src2/void-tooltip/index.tsx',
    './src2/void-onboarding/index.tsx',
    './src2/quick-edit-tsx/index.tsx',
    './src2/diff/index.tsx',
  ]
  ```
- **Output:** `out/` directory with subfolders for each component
- **Output format:** ES modules (`esm`)
- **Platform:** Browser (React components target browser environment)
- **CSS Injection:** Inline via `injectStyle: true`
- **External modules:** All node_modules bundled, local imports preserved external
- **Watch mode support** for development rebuilds

**Output structure example:**
```
out/
├── sidebar-tsx/index.js
├── void-settings-tsx/index.js
├── ctrl-k-tsx/index.js
├── quick-edit-tsx/index.js
├── void-tooltip/index.js
├── void-onboarding/index.js
└── diff/index.js
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/tsup.config.js:1-43]()

---

### Watch Mode for React Components

For efficient development, run React watchers to automatically rebuild on source changes.

**Start React watcher:**
```bash
npm run watchreact
```

This runs two concurrent watchers defined in `build.js`:

- A `nodemon` process watches `src/**/*.{ts,tsx,css}`, triggering the `scope-tailwind` recompilation.
- A `tsup --watch` process watches `src2/**/*`, triggering re-bundling.

---

### Combined Development Setup

| Terminal 1                                 | Terminal 2                      |
|--------------------------------------------|--------------------------------|
| `npm run watch` (core TypeScript watcher)  | `npm run watchreact` (React watcher) |

---

### Key React Runtime Components

- `void.contribution.ts` registers component bundles with VS Code contribution points.
- Mount functions such as `mountVoidSidebar()`, `mountVoidSettings()` instantiate React components in their respective UI containers.

---

## Build System Troubleshooting

| Error or Issue                                                 | Cause                                         | Solution or Workaround                       |
|----------------------------------------------------------------|-----------------------------------------------|----------------------------------------------|
| `TypeError: Failed to fetch dynamically imported module`       | Import missing `.js` extension in source code | Ensure imports end with `.js` extension      |
| React build runs out of memory                                  | Insufficient Node.js memory                    | Run build with `NODE_OPTIONS="--max-old-space-size=8192"` |
| Styles missing or delayed loading                               | Styles not compiled or loaded yet              | Wait a few seconds, reload window             |
| `libtool: error: unrecognised option: '-static'` on macOS      | Default BSD libtool used instead of GNU libtool | Install GNU libtool: `brew install libtool`  |
| `SUID sandbox helper binary` permission errors                 | Incorrect permissions on sandbox binary       | Fix permissions with `sudo chown root:root .build/electron/chrome-sandbox && sudo chmod 4755 .build/electron/chrome-sandbox` |

**Important Path and Version Notes:**

- Void repository path **must not contain spaces**.
- Node.js version must match `.nvmrc` (20.18.2).

**Sources:** [HOW_TO_CONTRIBUTE.md:76-88]()

---

## Contributing Guidelines

### Contribution Methods

| Method              | Description                                    |
|---------------------|------------------------------------------------|
| **Roadmap Items**   | Implement features from the [Project Board](https://github.com/orgs/voideditor/projects/2) |
| **Suggestions**    | Discuss ideas and features on [Discord](https://discord.gg/RSNjgaugJs) |
| **Bug Reports**    | Submit issues on GitHub Issues page            |

### Pull Request Guidelines

**Process:**
1. Create a feature or fix branch.
2. Test thoroughly in Developer Mode.
3. Submit a pull request with descriptive summary (no AI-generated PR texts).
4. Avoid bundling unrelated changes.

**Notes:**
- You do not need to create an Issue before a PR unless it spans multiple issues.
- PRs should avoid upstream VS Code changes; focus on Void-specific code.

### Development Pause Notice

Active development on Void IDE is currently paused (see [README.md:25-29]()). The team responds to email inquiries at `hello@voideditor.com` concerning building and maintaining custom forks but may not review PRs or issues actively.

### Void-Specific Code Organization

Void's main code components reside under:
```
src/vs/workbench/contrib/void/
├── browser/          # Browser (renderer) process code
│   ├── react/        # React components
│   └── *.ts          # Services, actions, utilities
├── common/           # Code shared among processes
└── electron-main/    # Main Electron process code
```

**Sources:** [HOW_TO_CONTRIBUTE.md:1-11](), [HOW_TO_CONTRIBUTE.md:146-151](), [README.md:25-35]()

---

## Distribution and Packaging

### Production Build Pipeline

Void’s production and releases are managed via a specialized fork of the VSCodium build process, maintained in [void-builder](https://github.com/voideditor/void-builder).

Steps:

1. GitHub workflows trigger builds.
2. Platform-specific binaries are compiled.
3. Installers are created.
4. Releases are published to distribution channels.

### Local Executable Build (For Testing Only)

Developers can build local executable binaries; however, this is discouraged for distribution purposes.

**Build commands by platform:**

| Platform           | Command                             | Output Directory           |
|--------------------|-----------------------------------|----------------------------|
| macOS (Apple Silicon) | `npm run gulp vscode-darwin-arm64` | `../VSCode-darwin-arm64/`  |
| macOS (Intel)      | `npm run gulp vscode-darwin-x64`    | `../VSCode-darwin-x64/`    |
| Windows (x64)      | `npm run gulp vscode-win32-x64`     | `../VSCode-win32-x64/`     |
| Windows (ARM)      | `npm run gulp vscode-win32-arm64`   | `../VSCode-win32-arm64/`   |
| Linux (x64)        | `npm run gulp vscode-linux-x64`     | `../VSCode-linux-x64/`     |
| Linux (ARM)        | `npm run gulp vscode-linux-arm64`   | `../VSCode-linux-arm64/`   |

**Notes:**
- Outputs are placed **outside** the `void/` repository directory.
- Typical build time: ~25 minutes.

**Sources:** [HOW_TO_CONTRIBUTE.md:105-143]()

---

## Remote Development Support

Void integrates remote development support via its `open-remote-ssh` and `open-remote-wsl` extensions, allowing seamless development on SSH or WSL remotes.

### Remote Server Installation Flow

```mermaid
graph TB
    Client["Local Void Instance"]
    Connect["Connection Initiated<br/>via Extension"]
    Detect["Detect Platform (uname -s / arch)"]
    Download["Download Server Binary<br/>serverDownloadUrlTemplate"]
    Extract["Extract to ~/.vscode-server/bin/COMMIT"]
    StartServer["Start Server<br/>--start-server --host=127.0.0.1"]
    Token["Generate Connection Token<br/>crypto.randomUUID()"]
    Forward["Port/Socket Forwarding<br/>IPC Channel"]
    
    Client --> Connect
    Connect --> Detect
    Detect --> Download
    Download --> Extract
    Extract --> StartServer
    StartServer --> Token
    Token --> Forward
    
    style Detect fill:#f9f9f9
    style Download fill:#f9f9f9
    style StartServer fill:#f9f9f9
```

- On connection, the remote platform is determined.
- The appropriate server binary tarball is downloaded, extracted, and started.
- A unique connection token is created for secure IPC.
- Communication between client and server is forwarded over SSH/WSL tunnels.

**Server Binary URL Template:**

```
https://github.com/voideditor/binaries/releases/download/${version}/void-reh-${os}-${arch}-${version}.tar.gz
```

Supports variable substitution:

| Variable   | Description                            |
|------------|------------------------------------|
| `${version}` | Void version (e.g., 1.99.3)          |
| `${commit}`  | Git commit hash                      |
| `${quality}` | Release quality (stable, insiders)   |
| `${os}`      | Platform (`linux`, `darwin`, `win32`, `alpine`) |
| `${arch}`    | Architecture (`x64`, `arm64`, `armhf`) |
| `${release}` | Void-specific release number          |

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:42](), [extensions/open-remote-wsl/src/serverSetup.ts:42]()

---

### SSH and WSL Extension Configuration

| Setting                                  | Default                      | Description                      |
|------------------------------------------|------------------------------|----------------------------------|
| `remote.SSH.configFile`                   | `""`                         | Path to SSH config file           |
| `remote.SSH.connectTimeout`               | `60`                         | SSH connection timeout (seconds) |
| `remote.SSH.enableDynamicForwarding`     | `true`                       | Enable SSH dynamic forwarding     |
| `remote.SSH.serverDownloadUrlTemplate`   | See above URL template       | Server binary download URL        |
| `remote.SSH.remotePlatform`               | `{}`                         | Hostname to platform map          |
| `remote.SSH.remoteServerListenOnSocket`  | `false`                      | Use socket instead of port        |
| `remote.WSL.serverDownloadUrlTemplate`   | See above URL template       | Server binary download URL        |

**Sources:** [extensions/open-remote-ssh/package.json:36-101](), [extensions/open-remote-wsl/package.json:36-43]()

---

### Server Installation Scripts

The remote server installation process performs:

1. Platform detection (`uname -s`, system architecture)
2. Directory preparation (`~/.vscode-server/bin/COMMIT`)
3. Binary download (`wget` or `curl`)
4. Extraction (`tar -xf`)
5. Server startup with token-based authentication
6. Connection handshake returning port/socket and token info

**Server startup command snippet:**
```bash
$SERVER_SCRIPT \
  --start-server \
  --host=127.0.0.1 \
  --port=0 \
  --connection-token-file $SERVER_TOKENFILE \
  --telemetry-level off \
  --enable-remote-auto-shutdown \
  --accept-server-license-terms
```

**Sources:**  
- [extensions/open-remote-ssh/src/serverSetup.ts:205-426]()  
- [extensions/open-remote-wsl/src/serverSetup.ts:137-353]()

---

## Development Tips

### Useful NPM Scripts

| Script              | Purpose                          |
|---------------------|---------------------------------|
| `npm run buildreact` | One-time React components build |
| `npm run watchreact` | Watch React files for changes    |
| `npm run watch`      | Watch core and extension sources |
| `npm run compile`    | Compile entire codebase once     |

### Daemon Scripts (macOS/Linux)

Use the `deemon` package for background watchers.

| Script              | Purpose                             |
|---------------------|------------------------------------|
| `npm run watchd`    | Run core watch in daemon mode        |
| `npm run watchreactd` | Run React watcher as daemon          |
| `npm run kill-watchd` | Stop watch daemon                    |
| `npm run restart-watchd` | Restart watch daemon               |

### Codebase Navigation

Understanding the codebase structure and architectural patterns is essential:

- See [VOID_CODEBASE_GUIDE.md]() for an overview.
- Void code is mainly within `src/vs/workbench/contrib/void/`.
- React components live in `browser/react/src`.
- Services use VS Code pattern: singletons injected via `createDecorator` and `registerSingleton`.

**Sources:** [VOID_CODEBASE_GUIDE.md:1-168](), [HOW_TO_CONTRIBUTE.md:13-20]()

---

# Summary

To contribute effectively:

- Install platform prerequisites.
- Use Developer Mode to build/watch sources.
- Leverage the two-stage React pipeline (scope-tailwind + tsup).
- Build locally using VS Code scripts or rely on the official `void-builder` pipeline for release builds.
- Follow contribution guidelines closely and respect the codebase structure.
- Utilize remote development features for SSH/WSL workflows.

This detailed workflow ensures smooth development and integration of new features in the Void fork of VS Code.

---

**Sources:**  
- [HOW_TO_CONTRIBUTE.md:1-151]()  
- [README.md:25-35]()  
- [package.json:12-43]()  
- [src/vs/workbench/contrib/void/browser/react/build.js:1-154]()  
- [src/vs/workbench/contrib/void/browser/react/tsup.config.js:1-43]()  
- [.devcontainer/*]()  
- [extensions/open-remote-ssh/src/serverSetup.ts:42,205-426]()  
- [extensions/open-remote-wsl/src/serverSetup.ts:42,137-353]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.vscode/launch.json](.vscode/launch.json)

</details>



## Purpose and Scope

This page provides a comprehensive, high-level overview of Void's system architecture. Void extends Visual Studio Code (VS Code) by integrating large language model (LLM) capabilities via a multi-process Electron application structure, a layered service architecture, and React-driven UI components. We explain the separation between the renderer, main, and shared code, how services form the foundation for features, the role of IPC for inter-process communication, and how Void's contrib layer builds on top of the existing VS Code platform.

---

## Electron Multi-Process Architecture

Void operates as an Electron app inheriting VS Code’s architecture by splitting functionality across multiple processes to leverage security boundaries, performance, and platform APIs:

- **Renderer Process (Browser):** Runs UI components (React-based) and “renderer services” that interact with the DOM, VS Code workbench, and stateful feature logic. Code here avoids direct Node.js APIs for security and sandboxing. Files reside mainly in `browser/`.

- **Main Process (Node.js):** Responsible for native modules, file system access, networking, managing subprocesses, and integration with OS-level APIs and native SDKs. Void also installs main process LLM provider implementations here. Files reside in `electron-main/`.

- **Common Code:** Utilities, typings, and abstractions usable in both main and renderer processes. Located in `common/`.

This isolation ensures DOM code cannot access Node.js internals directly, and main process code avoids direct DOM manipulation.

### Process Structure Diagram

```mermaid
graph TB
    subgraph Renderer["Renderer Process (Browser)"]
        ReactUI["React UI Components<br/>SidebarChat, Settings, QuickEdit"]
        RendererServices["Renderer Services<br/>IChatThreadService<br/>IEditCodeService<br/>IVoidSettingsService<br/>IToolsService"]
        ProxyServices["Proxy Services<br/>ILLMMessageService (Proxy)<br/>IMCPService (Proxy)<br/>IVoidUpdateService (Proxy)"]
    end

    subgraph Main["Main Process (Node.js)"]
        LLMChannel["LLM IPC Channel<br/>LLMMessageChannel"]
        MCPChannel["MCP IPC Channel<br/>MCPChannel"]
        UpdateChannel["Update IPC Channel<br/>ProxyChannel"]
        MainImplementations["Main Implementations<br/>sendLLMMessage()<br/>MCP SDK Clients<br/>GitHub API Calls"]
    end

    subgraph ExtSystems["External Systems"]
        LLMProviders["LLM Providers (OpenAI, Anthropic, Gemini, etc.)"]
        MCPServers["MCP Servers"]
        GitHubAPI["GitHub Releases API"]
    end

    ReactUI --> RendererServices
    RendererServices --> ProxyServices
    ProxyServices -.IPC.-> LLMChannel
    ProxyServices -.IPC.-> MCPChannel
    ProxyServices -.IPC.-> UpdateChannel

    LLMChannel --> MainImplementations
    MCPChannel --> MainImplementations
    UpdateChannel --> MainImplementations

    MainImplementations --> LLMProviders
    MainImplementations --> MCPServers
    MainImplementations --> GitHubAPI
```

**Sources:** [.vscode/launch.json:1-260](), [VOID_CODEBASE_GUIDE.md:18-31](), [services.tsx:1-117]()

---

## Service Layer Architecture

Void structures functionality into a collection of singleton services following VS Code’s dependency injection and service registration pattern. Services encapsulate feature logic, state management, and cross-cutting concerns, allowing modular development and testability.

### Service Registration Example

```typescript
// Interface definition
export const IMyService = createDecorator<IMyService>('myService');

// Implementation class with injected dependencies
class MyService implements IMyService {
    constructor(@IOtherService private readonly otherService: IOtherService) {}
}

// Register as singleton with eager instantiation
registerSingleton(IMyService, MyService, InstantiationType.Eager);
```

### Core Services and Responsibilities

| Service Name               | Location                     | Process  | Responsibilities                                                       |
|----------------------------|------------------------------|----------|----------------------------------------------------------------------|
| `IChatThreadService`       | `browser/chatThreadService.ts` | Renderer | Manages chat threads, message states, orchestrates LLM calls, tools  |
| `IEditCodeService`         | `browser/editCodeService.ts`  | Renderer | Manages diff zones, applies code edits, integrates undo/redo         |
| `IVoidSettingsService`     | `common/voidSettingsService.ts`| Both     | Manages provider settings, model selection, persists global settings  |
| `IToolsService`            | `browser/toolsService.ts`     | Renderer | Validates and runs built-in tools (e.g. read_file, edit_file)         |
| `ILLMMessageService`       | `common/sendLLMMessageService.ts` | Proxy    | Sends LLM requests to main process, handles streaming responses       |
| `IMCPService`              | `common/mcpService.ts`        | Proxy    | Communicates with MCP servers, manages tool execution pipelines       |
| `IVoidModelService`        | `common/voidModelService.ts`  | Renderer | Manages text model lifecycles and access                              |

### Core Services Interaction Diagram

```mermaid
graph TB
    subgraph CoreServices["Void Core Services"]
        ChatThread["IChatThreadService<br/>chatThreadService.ts<br/>Manages conversations"]
        EditCode["IEditCodeService<br/>editCodeService.ts<br/>Diff management"]
        Settings["IVoidSettingsService<br/>voidSettingsService.ts<br/>Settings management"]
        Tools["IToolsService<br/>toolsService.ts<br/>Tool execution"]
    end
    
    subgraph ProxyServices["Proxy Services (IPC)"]
        LLMMessage["ILLMMessageService<br/>sendLLMMessageService.ts<br/>Dispatches LLM requests"]
        MCP["IMCPService<br/>mcpService.ts<br/>MCP communication"]
    end
    
    subgraph VSCodeNative["VS Code Platform Services"]
        Model["IModelService<br/>Source code text models"]
        Editor["ICodeEditorService<br/>Editor instances"]
        File["IFileService<br/>File operations"]
        Terminal["ITerminalService<br/>Terminal management"]
    end
    
    ChatThread --> LLMMessage
    ChatThread --> Tools
    ChatThread --> EditCode
    EditCode --> Model
    Tools --> File
    Tools --> Terminal
    Settings --> LLMMessage
```

**Sources:** [chatThreadService.ts:230-296](), [editCodeService.ts:157-245](), [toolsService.ts:127-156](), [VOID_CODEBASE_GUIDE.md:49-50]()

---

## IPC Communication Architecture

Inter-process communication (IPC) bridges the Renderer and Main processes. Void implements dedicated IPC channels to handle complex interactions in streaming and tool execution.

### Channel Types and Roles

| IPC Channel           | Channel Name                | Description                          | Direction             |
|-----------------------|-----------------------------|------------------------------------|-----------------------|
| **LLMMessageChannel**  | `void-channel-llmMessage`   | Streams LLM request/response data  | Renderer ↔ Main       |
| **MCPChannel**         | `void-channel-mcp`          | Manages MCP server and tool calls  | Renderer ↔ Main       |
| **ProxyChannel**       | e.g. `void-channel-update`  | Simple request-response (updates)  | Renderer ↔ Main       |

### IPC Architecture Diagram

```mermaid
graph LR
    subgraph Renderer["Renderer Process"]
        LLMProxy["ILLMMessageService Proxy"]
        MCPProxy["IMCPService Proxy"]
    end

    subgraph IPC["IPC Channels"]
        LLMChan["LLMMessageChannel (void-channel-llmMessage)"]
        MCPChan["MCPChannel (void-channel-mcp)"]
    end

    subgraph Main["Main Process"]
        LLMImpl["sendLLMMessage() Implementation"]
        MCPImpl["MCP SDK Clients (stdio/HTTP/SSE)"]
    end

    LLMProxy -->|invoke| LLMChan
    LLMChan -->|stream callbacks| LLMProxy
    LLMChan --> LLMImpl

    MCPProxy -->|invoke| MCPChan
    MCPChan --> MCPImpl
```

**Sources:** [services.tsx:88-117](), [VOID_CODEBASE_GUIDE.md:55-68]()

---

## Chat Message Handling Flow

The `IChatThreadService` orchestrates sending and receiving chat messages on the renderer side:

- User sends message through the React chat UI.
- `IChatThreadService` adds user message to thread state.
- Converts chat thread state to provider-specific message format using `IConvertToLLMMessageService`.
- Sends formatted messages to `ILLMMessageService` for dispatching through IPC.
- The main process deals with the actual API calls to LLM providers, streams back responses.
- Renderer streams incremental responses via callbacks, updating thread state and UI progressively.

### Chat Flow Sequence Diagram

```mermaid
sequenceDiagram
    participant UI as SidebarChat.tsx
    participant CT as IChatThreadService
    participant Conv as IConvertToLLMMessageService
    participant LLM as ILLMMessageService (Proxy)
    participant Main as Main Process (sendLLMMessage)
    participant Provider as LLM Provider API

    UI->>CT: addUserMessageAndStreamResponse()
    CT->>CT: update thread state with user message
    CT->>Conv: convertToLLMChatMessages()
    Conv-->>CT: formatted provider messages
    CT->>LLM: sendLLMMessage(formatted messages)
    LLM->>Main: invoke IPC channel
    Main->>Provider: HTTP/WebSocket request
    Provider-->>Main: streaming response
    Main-->>LLM: onText/onFinalMessage callbacks
    LLM-->>CT: stream updates
    CT-->>UI: re-render thread with partial response
```

**Sources:** [chatThreadService.ts:732-820](), [convertToLLMMessageService.ts:1-50]()

---

## React Integration and Component Lifecycle

React components form the main user interface layer in the renderer process. Void uses a custom React architecture tightly integrated with VS Code’s dependency injection system and service event propagation.

### Key React Components

| Component          | Bundle Path                      | Mount Function         | Description                          |
|--------------------|---------------------------------|-----------------------|------------------------------------|
| SidebarChat        | `out/sidebar-tsx/index.js`       | `mountVoidSidebar()`   | Chat sidebar panel UI               |
| Settings           | `out/void-settings-tsx/index.js` | `mountVoidSettings()`  | Provider and model configuration   |
| QuickEdit          | `out/quick-edit-tsx/index.js`    | `mountQuickEdit()`     | Inline Ctrl+K editing widget       |
| CommandBar         | `out/diff/index.js`              | `mountCommandBar()`    | Accept/reject diffs, navigation bar|
| Tooltip            | `out/void-tooltip/index.js`      | `mountVoidTooltip()`   | Hover tooltips                     |
| Onboarding         | `out/void-onboarding/index.js`   | `mountVoidOnboarding()`| First-run setup                    |

### React Service Accessor Pattern

React components access VS Code services through the `useAccessor()` hook, which returns a `ServicesAccessor` instance to fetch registered service implementations.

```typescript
const accessor = useAccessor();
const chatService = accessor.get(IChatThreadService);
const settingsService = accessor.get(IVoidSettingsService);
```

Services register once during component mount and expose state change events that React components subscribe to via hooks like `useChatThreadsState()`.

### React Architecture Diagram

```mermaid
graph TB
    subgraph ReactComponents["React Components"]
        Sidebar["SidebarChat.tsx"]
        Settings["Settings.tsx"]
        QuickEdit["QuickEditChat.tsx"]
        CommandBar["CommandBar.tsx"]
    end

    subgraph ServiceBridge["Service Bridge"]
        Accessor["useAccessor()<br/>ServicesAccessor"]
        StateHooks["State Hooks<br/>useChatThreadsState() etc."]
    end

    subgraph Services["Void Services"]
        ChatSvc["IChatThreadService"]
        SettingsSvc["IVoidSettingsService"]
        EditSvc["IEditCodeService"]
    end

    subgraph VSCodePlatform["VS Code Platform"]
        DI["Dependency Injection (IInstantiationService)"]
    end

    Sidebar --> Accessor
    Settings --> Accessor
    QuickEdit --> Accessor

    Sidebar --> StateHooks
    Settings --> StateHooks

    Accessor --> DI
    StateHooks --> ChatSvc
    StateHooks --> SettingsSvc

    DI --> ChatSvc
    DI --> SettingsSvc
    DI --> EditSvc
```

**Sources:** [services.tsx:60-117](), [SidebarChat.tsx:1-50]()

---

## Build Pipeline for React Components

Void's React components are built separately from the main VS Code build system to keep them isolated and maintainable. This build uses a two-stage pipeline:

- **Stage 1 - CSS Scoping:** Uses `scope-tailwind` to scope Tailwind CSS styles to prevent conflicts with VS Code core styles. Outputs scoped component files in `src2/`.

- **Stage 2 - Bundling:** Uses `tsup` to bundle scoped `.tsx` sources into individual JS bundles under `out/`.

### Build Pipeline Diagram

```mermaid
graph LR
    subgraph Source["src/"]
        TSX["React .tsx files"]
        CSS["Tailwind styles.css"]
    end

    subgraph Stage1["CSS Scoping"]
        ScopeTailwind["scope-tailwind tool"]
        ScopedSrc["src2/ (scoped .tsx)"]
    end

    subgraph Stage2["Bundling"]
        Tsup["tsup bundler"]
        BundledOutput["out/*/index.js (7 bundles)"]
    end

    subgraph Runtime["VS Code Runtime"]
        Registry["Component Registry<br/>mountVoidSidebar(), mountVoidSettings(), etc."]
        DOM["DOM Mounting"]
    end

    TSX --> ScopeTailwind
    CSS --> ScopeTailwind
    ScopeTailwind --> ScopedSrc
    ScopedSrc --> Tsup
    Tsup --> BundledOutput
    BundledOutput --> Registry
    Registry --> DOM
```

### Component Bundle Summary

| Bundle          | Mount Function       | Purpose                    |
|-----------------|----------------------|----------------------------|
| Sidebar Chat    | `mountVoidSidebar()`  | Main chat UI               |
| Settings        | `mountVoidSettings()` | Provider/model config UI   |
| Quick Edit      | `mountQuickEdit()`    | Inline quick edit widget   |
| Command Bar     | `mountCommandBar()`   | Diff accept/reject buttons |
| Tooltip         | `mountVoidTooltip()`  | Hover tooltips             |
| Onboarding      | `mountVoidOnboarding()`| Setup wizard             |

Each bundle includes inline CSS styles scoped for isolation.

**Sources:** [VOID_CODEBASE_GUIDE.md:99-122](), [editCodeService.ts:373-456](), [QuickEditChat.tsx:1-139]()

---

## Key Architectural Patterns

### 1. Service Singleton Pattern

Every major feature is provided by a singleton service registered with VS Code's dependency injection, ensuring single instances and well-defined startup order.

*Example services:* `IChatThreadService`, `IEditCodeService`.

### 2. IPC Proxy Pattern

Renderer process services that depend on main process functionality utilize proxy instances that forward calls asynchronously over IPC, handling streaming callbacks natively.

*Implemented in*: `sendLLMMessageService.ts` and `mcpService.ts` proxy layers.

### 3. Event-Driven State Updates

Services expose VS Code `Emitter` event patterns that enable React hooks and UI components to listen for state changes, enabling responsive UI updates without polling.

### 4. Diff Zone Abstraction

Code editing features maintain two types of diff zones that represent line ranges with pending edits or inline suggestions:

- `DiffZone`: supports full apply, undo/redo, visual diff highlighting.
- `CtrlKZone`: supports quick inline edits displayed via Ctrl+K keybindings.

### 5. Tool Execution Pipeline

Tools are executed through a pipeline that enforces parameter validation, approval workflows (e.g., for edits or terminal commands), execution on main or MCP servers, and result formatting for chat display.

---

## File Organization

Void's codebase extends VS Code under `src/vs/workbench/contrib/void/` and is organized as follows:

```
void/
├── browser/              # Renderer services and UI React components
│   ├── react/            # React source, scoped sources, and bundles
│   ├── chatThreadService.ts
│   ├── editCodeService.ts
│   ├── toolsService.ts
│   └── sidebarActions.ts
├── electron-main/        # Main process implementations
│   └── llmMessage/       # LLM providers and IPC channel handlers
├── common/               # Shared utilities, types, and protocol layers
│   ├── prompt/
│   ├── sendLLMMessageTypes.ts
│   ├── voidSettingsTypes.ts
│   └── modelCapabilities.ts
└── contribution.ts       # VS Code extension entry point, registers contrib
```

**Sources:** [VOID_CODEBASE_GUIDE.md:1-122](), [README.md:33-35]()

---

## Summary

Void leverages and extends VS Code’s Electron multi-process model, adding a rich AI-powered service layer that orchestrates chat threads, model calls, code edits, and tool execution. React components form a cohesive user interface built with a scoped CSS build pipeline. IPC channels enable streaming, stateful communication between renderer and main processes, abstracting away provider implementations. This modular, layered architecture provides strong separation of concerns, extensibility, and performance required for an advanced AI-assisted code editor experience.

---

# Diagrams Recap: From Natural Language to Code Entities

### 1. System Components Mapped to Code Entities

```mermaid
graph TB
    UI["User Interface<br/>SidebarChat.tsx, Settings.tsx, QuickEditChat.tsx"]
    ServiceLayer["Core Services<br/>IChatThreadService (chatThreadService.ts), IEditCodeService (editCodeService.ts), IToolsService(toolsService.ts)"]
    IPCProxies["Proxy Services<br/>ILLMMessageService (sendLLMMessageService.ts), IMCPService (mcpService.ts)"]
    MainProcess["Main Process Implementations<br/>llmMessage/ folder, MCP SDK Clients"]
    External["External Systems<br/>OpenAI API, MCP Servers, GitHub API"]

    UI --> ServiceLayer
    ServiceLayer --> IPCProxies
    IPCProxies --> MainProcess
    MainProcess --> External
```

### 2. Message Dispatch Flow Connecting Runtime Systems with Code

```mermaid
sequenceDiagram
    participant UserUI as SidebarChat.tsx
    participant ChatSvc as IChatThreadService
    participant ConvSvc as IConvertToLLMMessageService
    participant LLMProxy as ILLMMessageService (Proxy)
    participant MainImpl as sendLLMMessage()
    participant ProviderAPI as LLM Provider API

    UserUI->>ChatSvc: addUserMessageAndStreamResponse()
    ChatSvc->>ConvSvc: convertToLLMChatMessages()
    ConvSvc-->>ChatSvc: provider messages array
    ChatSvc->>LLMProxy: sendLLMMessage()
    LLMProxy->>MainImpl: IPC invoke
    MainImpl->>ProviderAPI: HTTP/WebSocket call
    ProviderAPI-->>MainImpl: stream response chunks
    MainImpl-->>LLMProxy: onText/onFinalMessage callbacks
    LLMProxy-->>ChatSvc: incremental message updates
    ChatSvc-->>UserUI: render updated messages
```

---

This detailed view links natural language concepts such as "chat UI," "message conversion," and "LLM providers" with precise code entities and files, enabling engineers to navigate the codebase efficiently.

---

**Sources**:  
- `.vscode/launch.json` (lines 1–260)  
- `services.tsx` (lines 1–117)  
- `chatThreadService.ts` (lines 230–296, 732–820)  
- `editCodeService.ts` (lines 157–245, 373–456)  
- `toolsService.ts` (lines 127–156)  
- `SidebarChat.tsx` (lines 1–50)  
- `convertToLLMMessageService.ts` (lines 1–50)  
- `VOID_CODEBASE_GUIDE.md` (sections 18–31, 49–68, 99–122)

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)
- [.vscode/extensions.json](.vscode/extensions.json)

</details>



This document describes the main user-facing features of Void, focusing on the chat interface, code editing, settings, and UI components. It explains how these features are structured, how they interact with backend services, and which code entities implement them.

For details on the backend services that power these features, see [Core Services and Architecture](#3). For information about LLM integration, see [LLM Integration](#4).

---

## Overview

Void provides several key user-facing features:

1. **Sidebar Chat** – The primary interface for conversing with LLMs, managing selections, and executing tools.
2. **Settings Interface** – Configuration for models, providers, and feature-specific options.
3. **Quick Edit (Ctrl+K)** – Inline code editing with streaming LLM responses.
4. **Command Bar** – Floating UI for navigating and accepting/rejecting diffs.
5. **Apply System** – Code change application with diff visualization.

These features are implemented as React components communicating with VS Code services through a standardized accessor pattern. The `useAccessor()` hook provides access to 30+ services including `IChatThreadService`, `IEditCodeService`, `IVoidSettingsService`, and others.

---

## Architecture: React-VSCode Integration

### Diagram: Core Feature Components and Services

```mermaid
graph TB
    subgraph "React UI Components"
        SidebarChat["SidebarChat<br/>(SidebarChat.tsx)"]
        QuickEdit["QuickEditChat<br/>(mounted via mountCtrlK)"]
        Settings["Settings<br/>(Settings.tsx)"]
        CommandBar["VoidCommandBar<br/>(floating overlay)"]
        ModelDropdown["ModelDropdown<br/>(ModelDropdown.tsx)"]
    end

    subgraph "React-VSCode Bridge"
        mountFnGenerator["mountFnGenerator<br/>(react-utils.tsx)"]
        useAccessor["useAccessor()<br/>Service Access Hook"]
        Accessor["Accessor Object<br/>(30+ services)"]
    end

    subgraph "VS Code Services"
        ChatThreadService["IChatThreadService"]
        EditCodeService["IEditCodeService"]
        VoidSettingsService["IVoidSettingsService"]
        ToolsService["IToolsService"]
        CommandBarService["IVoidCommandBarService"]
    end

    SidebarChat --> useAccessor
    QuickEdit --> useAccessor
    Settings --> useAccessor
    CommandBar --> useAccessor
    ModelDropdown --> useAccessor

    useAccessor --> Accessor
    Accessor --> ChatThreadService
    Accessor --> EditCodeService
    Accessor --> VoidSettingsService
    Accessor --> ToolsService
    Accessor --> CommandBarService

    mountFnGenerator --> SidebarChat
    mountFnGenerator --> Settings
```

Void's React components are mounted into VS Code using `mountFnGenerator`, which bridges React's component model with the VS Code extension host. Components access services through the `useAccessor()` hook pattern for seamless state and service integration.

Sources:
- [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:9]()
- [src/vs/workbench/contrib/void/browser/react/src/util/services.ts]()
- [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:10]()
- [src/vs/workbench/contrib/void/browser/editCodeService.ts:391-420]()

---

## Chat Interface

The chat interface is the primary user-facing feature to interact with LLMs, manage conversations, and execute code-related tools.

### Chat Input and Staging Area

The input system is based on the `VoidInputBox2` component, which provides:

- Multiline text input for extensive queries.
- An `@mention` mechanism for file and folder selection within the workspace.
- A staging area (`SelectedFiles` component) showing selected items ready for use.
- Submit and abort controls (`ButtonSubmit`, `ButtonStop`).

### Diagram: Chat Input Flow

```mermaid
graph TB
    User["User Input"]
    VoidChatArea["VoidChatArea<br/>(wrapper component)"]
    VoidInputBox["VoidInputBox2<br/>(textarea with @mentions)"]
    SelectedFiles["SelectedFiles<br/>(staging area)"]
    ChatThreadService["IChatThreadService"]

    User --> VoidInputBox
    VoidInputBox -->|"@ key pressed"| AtMentionMenu["@mention Menu<br/>(file/folder search)"]
    AtMentionMenu -->|"selection made"| SelectedFiles
    VoidInputBox -->|"Enter pressed"| VoidChatArea
    VoidChatArea -->|"onSubmit()"| ChatThreadService
    ChatThreadService -->|"addUserMessageAndStreamResponse()"| LLMStream["Stream LLM Response"]
```

This input system enables intuitive natural language requests augmented with precise code context selections.

Sources:
- [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:322-413]()
- [src/vs/workbench/contrib/void/browser/react/src/util/inputs.tsx:343-644]()
- [src/vs/workbench/contrib/void/browser/chatThreadService.ts:282-284]()

### Chat Modes

Void supports three chat modes controlled by the `chatMode` setting:

| Mode    | Description                                | Available Tools                  | Code Reference                             |
|---------|--------------------------------------------|--------------------------------|--------------------------------------------|
| normal  | Standard chat without tool calling          | None                           | Tools are `undefined`                               |
| gather  | Read-only mode for searching and reading file data | Read-only tools (search, read_file, ls_dir, etc.) | [prompts.ts:362-364]()                       |
| agent   | Full mode with file editing and command execution | All built-in + MCP tools       | [prompts.ts:365-366]()                         |

The mode selection UI is implemented in `ChatModeDropdown`.

Sources:
- [src/vs/workbench/contrib/void/common/prompt/prompts.ts:362-366]()
- [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:263-286]()

### Message Rendering

Messages are rendered through `ChatMarkdownRender`, supporting:

- Markdown with syntax highlighting.
- Code blocks including language detection.
- Interactive Apply buttons for code blocks.
- Clickable codespan links to symbols and files.
- (Optionally) LaTeX rendering (disabled by default).

### Diagram: Message Rendering Pipeline

```mermaid
graph LR
    RawMessage["ChatMessage<br/>(displayContent)"]
    MarkedTokens["Marked.js Tokens"]
    RenderToken["RenderToken<br/>(recursive)"]
    CodeBlock["BlockCode /<br/>BlockCodeApplyWrapper"]
    Codespan["CodespanWithLink"]
    FinalDOM["Rendered DOM"]

    RawMessage -->|"marked.lexer()"| MarkedTokens
    MarkedTokens -->|"map tokens"| RenderToken
    RenderToken -->|"type: 'code'"| CodeBlock
    RenderToken -->|"type: 'codespan'"| Codespan
    RenderToken --> FinalDOM
```

Sources:
- [src/vs/workbench/contrib/void/browser/react/src/markdown/ChatMarkdownRender.tsx:269-337]()
- [src/vs/workbench/contrib/void/browser/react/src/markdown/ChatMarkdownRender.tsx:110-166]()
- [src/vs/workbench/contrib/void/browser/react/src/markdown/ApplyBlockHoverButtons.tsx:180-376]()

### Thread Management

Threads hold message history and state such as staging selections and link metadata. Managed by `IChatThreadService`, threads have a structure like:

```typescript
type ThreadType = {
  id: string;
  createdAt: string;
  lastModified: string;
  messages: ChatMessage[];
  state: {
    currCheckpointIdx: number | null;
    stagingSelections: StagingSelectionItem[];
    focusedMessageIdx: number | undefined;
    linksOfMessageIdx: { [messageIdx: number]: { [codespanName: string]: CodespanLocationLink } };
  };
}
```

Users can switch between threads and browse history via the `PastThreadsList` UI.

Sources:
- [src/vs/workbench/contrib/void/browser/chatThreadService.ts:114-144]()
- [src/vs/workbench/contrib/void/browser/chatThreadService.ts:238-244]()
- [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarThreadSelector.tsx]()

For more, see [Sidebar Chat and Thread Management](#2.1).

---

## Settings Interface

Void provides a robust settings UI for managing LLM providers, models, and feature-specific options.

### Settings Tabs and Components

| Tab       | Purpose                                            | Components Involved                        |
|-----------|--------------------------------------------------|-------------------------------------------|
| Models    | Manage, add, or hide models; configure overrides | `ModelDump`                               |
| Providers | Configure API keys, endpoints, headers            | `SettingsForProvider`                      |
| Features  | Select models for each feature independently      | Multiple `ModelDropdown` components        |

### Model Selection System

Each feature (Chat, Autocomplete, Quick Edit, Apply, SCM) can independently select a model:

```typescript
type ModelSelectionOfFeature = {
  [K in FeatureName]: ModelSelection | null;
}

type ModelSelection = {
  providerName: ProviderName;
  modelName: string;
}
```

### Diagram: Model Selection Architecture

```mermaid
graph TB
    SettingsUI["Settings.tsx"]
    VoidSettingsService["IVoidSettingsService"]
    ModelDropdown["ModelDropdown<br/>(per feature)"]
    ModelCapabilities["modelCapabilities.ts"]
    
    subgraph "State Structure"
        settingsOfProvider["settingsOfProvider<br/>(API keys, endpoints)"]
        modelSelectionOfFeature["modelSelectionOfFeature<br/>(chosen models)"]
        optionsOfModelSelection["optionsOfModelSelection<br/>(reasoning, etc.)"]
        overridesOfModel["overridesOfModel<br/>(custom capabilities)"]
    end

    SettingsUI --> VoidSettingsService
    ModelDropdown --> VoidSettingsService
    VoidSettingsService --> settingsOfProvider
    VoidSettingsService --> modelSelectionOfFeature
    VoidSettingsService --> optionsOfModelSelection
    VoidSettingsService --> overridesOfModel
    
    ModelDropdown -->|"filter by capabilities"| ModelCapabilities
    overridesOfModel -->|"custom overrides"| ModelCapabilities
```

Sources:
- [src/vs/workbench/contrib/void/common/voidSettingsService.ts:40-49]()
- [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/ModelDropdown.tsx:25-47]()
- [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:374-607]()

### Model Filtering and Reasoning

Model availability per feature is filtered by capability:

- Autocomplete requires Fill-In-the-Middle (FIM).
- Chat modes like Agent require tool calling.

Reasoning-enabled models (e.g., Anthropic Claude) have configurable budget/effort sliders and enable toggles in the UI, implemented with `ReasoningOptionSlider`.

For details, see [Settings and Model Selection](#2.2).

---

## Quick Edit (Ctrl+K)

The Quick Edit feature enables inline code edits triggered by the keyboard shortcut `Ctrl+K`. It allows users to quickly generate code modifications powered by LLM responses.

### Quick Edit Flow

- User selects code and presses `Ctrl+K`.
- `QuickEditChat` React component is mounted inline via `mountCtrlK()`.
- User enters natural language prompts requesting changes.
- LLM responses stream and parse into code diffs.
- Changes are applied either with Fast Apply (structured search/replace blocks) or Slow Apply (full rewrite).

### Diagram: Quick Edit Architecture

```mermaid
graph TB
    Editor["VS Code Editor<br/>(selected code)"]
    CtrlKZone["CtrlKZone<br/>(inline input)"]
    QuickEditChat["QuickEditChat<br/>(React component)"]
    EditCodeService["IEditCodeService"]
    DiffZone["DiffZone<br/>(streaming diff view)"]
    
    Editor -->|"Ctrl+K pressed"| CtrlKZone
    CtrlKZone -->|"mounted via mountCtrlK()"| QuickEditChat
    QuickEditChat -->|"startApplying()"| EditCodeService
    EditCodeService -->|"create DiffZone"| DiffZone
    DiffZone -->|"stream chunks"| Editor
    DiffZone -->|"findDiffs()"| ComputedDiffs["Computed Diffs<br/>(additions, deletions, edits)"]
```

Sources:
- [src/vs/workbench/contrib/void/browser/editCodeService.ts:373-447]()
- [src/vs/workbench/contrib/void/browser/editCodeService.ts:697-858]()

### Fast vs Slow Apply

| Mode         | Description                         | Usage Scenario                     | Code Location                             |
|--------------|-----------------------------------|----------------------------------|------------------------------------------|
| Fast Apply   | Uses LLM output search/replace blocks | Default, preferred approach      | [editCodeService.ts:734-751]()            |
| Slow Apply   | Rewrites entire file as fallback  | When fast apply fails             | [editCodeService.ts:753-774]()            |
| Instant Apply| Direct application without UI     | Used for user-invoked chat apply | [editCodeService.ts:776-790]()            |

Sources:
- [src/vs/workbench/contrib/void/browser/editCodeService.ts:734-790]()

For comprehensive documentation see [Quick Edit (Ctrl+K)](#2.3).

---

## Command Bar and Diff Navigation

The Command Bar is a floating UI overlay that aids users in managing diffs generated from LLM responses or edits.

### Features

| Action            | Keybinding         | Description                      |
|-------------------|--------------------|---------------------------------|
| Accept current diff | Cmd+Shift+Y        | Accept currently highlighted diff |
| Reject current diff | Cmd+Shift+N        | Reject currently highlighted diff |
| Accept all diffs   | Cmd+Shift+A        | Accept all pending diffs          |
| Reject all diffs   | Cmd+Shift+X        | Reject all pending diffs          |
| Navigate next diff | Cmd+Shift+]        | Move cursor to the next diff      |
| Navigate previous diff | Cmd+Shift+[    | Move cursor to the previous diff  |

### Diagram: Command Bar State Management

```mermaid
graph TB
    VoidCommandBarService["IVoidCommandBarService"]
    DiffZone["DiffZone<br/>(per file)"]
    DiffArea["DiffArea<br/>(per diff region)"]
    CommandBarUI["VoidCommandBar<br/>(floating UI)"]
    
    VoidCommandBarService -->|"manages"| DiffZone
    DiffZone -->|"contains multiple"| DiffArea
    DiffArea -->|"tracks state"| DiffState["Diff State<br/>(accepted/rejected/pending)"]
    VoidCommandBarService -->|"updates"| CommandBarUI
    CommandBarUI -->|"user actions"| VoidCommandBarService
```

Sources:
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts]()
- [src/vs/workbench/contrib/void/browser/editCodeService.ts:157-180]()

For full details, see [Command Bar and Diff Navigation](#2.4).

---

## Apply System

The Apply system handles integrating LLM-suggested code changes into files while providing visual diff previews.

### Apply Button Flow

- Code blocks containing code changes are wrapped with `BlockCodeApplyWrapper`.
- The Apply button triggers `EditCodeService.startApplying()`.
- The code is parsed into diffs and streamed progressively in a `DiffZone`.
- The user reviews diffs and uses the Command Bar to accept or reject changes.

### Diagram: Apply Button Architecture

```mermaid
graph LR
    CodeBlock["Code Block<br/>(in chat message)"]
    ApplyButton["Apply Button<br/>(BlockCodeApplyWrapper)"]
    ApplyBoxId["applyBoxId<br/>(unique identifier)"]
    EditCodeService["IEditCodeService"]
    StreamState["Stream State<br/>(idle/streaming/done)"]
    
    CodeBlock -->|"wrapped with"| ApplyButton
    ApplyButton -->|"has unique"| ApplyBoxId
    ApplyButton -->|"onClick"| EditCodeService
    EditCodeService -->|"updates"| StreamState
    StreamState -->|"updates UI"| ApplyButton
```

### Edit Tool Integration

Special LLM tool messages like `edit_file` or `rewrite_file` produce apply-enabled UI components. The `EditTool` React component renders these with interactive Apply buttons.

Sources:
- [src/vs/workbench/contrib/void/browser/react/src/markdown/ApplyBlockHoverButtons.tsx:180-376]()
- [src/vs/workbench/contrib/void/browser/editCodeService.ts:697-858]()
- [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:906-976]()

For more, consult [Code Editing and Apply System](#2.5).

---

## Bridging Natural Language Features to Code Entities

This diagram maps user-facing systems (natural language space) to their key code components and services, helping engineers locate source files by feature.

### Diagram: Feature-to-Code Mapping

```mermaid
graph TD
    ChatInterface["Chat Interface"]
    QuickEdit["Quick Edit (Ctrl+K)"]
    CommandBar["Command Bar"]
    ApplySystem["Apply System"]
    Settings["Settings"]

    ChatInterface -->|"Component"| SidebarChat["SidebarChat.tsx"]
    ChatInterface -->|"Service"| IChatThreadService["IChatThreadService"]
    ChatInterface -->|"Input"| VoidInputBox2["VoidInputBox2 (inputs.tsx)"]
    ChatInterface -->|"Rendering"| ChatMarkdownRender["ChatMarkdownRender.tsx"]

    QuickEdit -->|"Component"| QuickEditChat["QuickEditChat.tsx"]
    QuickEdit -->|"Service"| IEditCodeService["IEditCodeService"]
    QuickEdit -->|"Zone"| CtrlKZone["CtrlKZone"]

    CommandBar -->|"Component"| VoidCommandBar["VoidCommandBar.tsx"]
    CommandBar -->|"Service"| IVoidCommandBarService["IVoidCommandBarService"]

    ApplySystem -->|"Component"| BlockCodeApplyWrapper["BlockCodeApplyWrapper"]
    ApplySystem -->|"Service"| IEditCodeService
    ApplySystem -->|"State"| useApplyStreamState["useApplyStreamState"]
    
    Settings -->|"Component"| SettingsTsx["Settings.tsx"]
    Settings -->|"Service"| IVoidSettingsService["IVoidSettingsService"]
    Settings -->|"Dropdown"| ModelDropdown["ModelDropdown.tsx"]
```

Sources:
- [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx]()
- [src/vs/workbench/contrib/void/browser/chatThreadService.ts]()
- [src/vs/workbench/contrib/void/browser/react/src/util/inputs.tsx]()
- [src/vs/workbench/contrib/void/browser/react/src/markdown/ChatMarkdownRender.tsx]()
- [src/vs/workbench/contrib/void/browser/editCodeService.ts]()
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts]()
- [src/vs/workbench/contrib/void/browser/react/src/markdown/ApplyBlockHoverButtons.tsx]()
- [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx]()
- [src/vs/workbench/contrib/void/common/voidSettingsService.ts]()
- [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/ModelDropdown.tsx]()

---

## Summary Table: Core Features and Code Entities

| Feature                 | Main UI Component(s)                  | Main Service(s) / Interface(s)            |
|-------------------------|-------------------------------------|-------------------------------------------|
| Sidebar Chat            | `SidebarChat.tsx`                   | `IChatThreadService`, `IToolsService`    |
| Quick Edit (Ctrl+K)     | `QuickEditChat.tsx`                 | `IEditCodeService`                        |
| Sidebar & Thread Mgmt   | `SidebarThreadSelector.tsx`         | `IChatThreadService`                      |
| Settings & Model Select | `Settings.tsx`, `ModelDropdown.tsx` | `IVoidSettingsService`                    |
| Command Bar             | `VoidCommandBar.tsx`                 | `IVoidCommandBarService`                  |
| Apply System            | `BlockCodeApplyWrapper`              | `IEditCodeService`, `useApplyStreamState`|
| Editor Watermark        | Various UI components                | `IEditCodeService`                        |

---

**For further details on each feature, see the child pages:**

- [Sidebar Chat and Thread Management](#2.1)
- [Settings and Model Selection](#2.2)
- [Quick Edit (Ctrl+K)](#2.3)
- [Command Bar and Diff Navigation](#2.4)
- [Code Editing and Apply System](#2.5)
- [Autocomplete and Inline Suggestions](#2.6)
- [Sidebar Actions and Keybindings](#2.7)
- [Editor Watermark and Welcome Screen](#2.8)

---

This overview aims to orient developers and contributors to the major interactive features, their UI components, and their corresponding backend services, illustrating how Void integrates AI-assisted coding experiences atop VS Code.

Sources:
- Aggregate of all cited files above

---

# Page: Sidebar Chat and Thread Management

# Sidebar Chat and Thread Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/README.md](.devcontainer/README.md)
- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This document thoroughly details the Sidebar Chat interface and Thread Management system within Void, focusing on the components and services responsible for chat interaction, thread lifecycle maintenance, message flow, and conversation history persistence. It covers the following major pieces:

- **SidebarChat.tsx:** React UI managing chat message input, rendering, streaming updates, user interactions, and displaying chat history.
- **SidebarThreadSelector.tsx:** UI component for listing, sorting, filtering, and managing multiple chat threads.
- **chatThreadService.ts:** The core service implementing `IChatThreadService`, which orchestrates chat threads, message addition, streaming responses, checkpointing, and persistent storage.

This page explains the data flow between these components, the internal data structures and APIs for managing chat threads and messages, as well as how the chat system interfaces with other core services like the LLM message service and code editing service.

---

## System Overview

The Sidebar Chat system provides a rich UI built with React that is tightly integrated with Void's chat thread service backend. It manages multi-threaded chat conversations where each thread maintains an independent history of exchanged messages, user selections, LLM assistant responses, and tool executions.

### High-level Architecture

```mermaid
flowchart TD
    subgraph ReactUI["React Components"]
        SidebarChat["SidebarChat<br/>(Chat container, message stream, input)"]
        PastThreadsList["PastThreadsList<br/>(Thread selector UI)"]
        UserMessage["UserMessageComponent<br/>(Editable user messages)"]
        AssistantMessage["AssistantMessageComponent<br/>(Rendered chat responses)"]
        ToolMessage["ToolMessageComponents<br/>(edit_file, search_*, etc)"]
        VoidChatArea["VoidChatArea<br/>(Input, model/mode selectors)"]
        SelectedFiles["SelectedFiles<br/>(File/folder/code selections attached to messages)"]
    end

    subgraph ServiceLayer["Backend Services"]
        IChatThreadService["IChatThreadService<br/>(chatThreadService.ts)"]
        ILLMMessageService["ILLMMessageService<br/>(sendLLMMessageService.ts)"]
        IEditCodeService["IEditCodeService<br/>(editCodeService.ts)"]
        IToolsService["IToolsService<br/>(toolsService.ts)"]
    end

    SidebarChat -->|Uses state hooks| IChatThreadService
    PastThreadsList -->|Invoke thread operations| IChatThreadService
    IChatThreadService -->|Manages messages| ILLMMessageService
    IChatThreadService -->|Executes tools| IToolsService
    IChatThreadService -->|Invokes code edits| IEditCodeService
    SidebarChat -->|Displays selections| SelectedFiles
    VoidChatArea -->|Submit input| IChatThreadService
    UserMessage -->|Edit message| IChatThreadService
    AssistantMessage -->|Render content| ReactUI

```

**Key points:**
- React components consume service state via hooks like `useChatThreadsState()` and `useChatThreadsStreamState()`.
- The `IChatThreadService` is the central orchestrator, managing thread lifecycle, message state, streaming LLM responses, and checkpoints.
- Chat messages are typed as unions (`user`, `assistant`, `tool`, `checkpoint`) handled in rendering and message flow.
- Tools invoked by the AI or user result in asynchronous message additions and UI updates.
- Selections specify files/folders or code snippets attached to user messages to provide chat context.

**Sources:**  
[src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:1-50](),  
[src/vs/workbench/contrib/void/browser/chatThreadService.ts:230-296](),  
[src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarThreadSelector.tsx:1-100]()  

---

## SidebarChat.tsx — Chat Interface Implementation

`SidebarChat.tsx` is the primary React component composing the chat UI, handling the user input area, message rendering, streaming state, and integration with the backend chat thread service. It uses custom hooks to subscribe to global thread state and stream updates.

### Component Structure and Data Flow

```mermaid
flowchart TD
    SidebarChat["SidebarChat Component"]
    PastThreadsList["PastThreadsList Component<br/>(thread history)"]
    ScrollContainer["ScrollToBottomContainer<br/>(auto scroll)"]
    MessageList["messages.map() to render ChatMessage React nodes"]
    VoidChatArea["VoidChatArea Component<br/>(input box, model selector, submit/abort)"]

    UserMsg["UserMessageComponent<br/>(role: user, editable)"]
    AssistantMsg["AssistantMessageComponent<br/>(role: assistant, markdown rendered)"]
    ToolMsg["Tool message components<br/>(edit_file, search, run_command, etc.)"]
    CheckpointMsg["Checkpoint UI displays"]

    SidebarChat --> PastThreadsList
    SidebarChat --> ScrollContainer
    ScrollContainer --> MessageList
    MessageList --> UserMsg
    MessageList --> AssistantMsg
    MessageList --> ToolMsg
    MessageList --> CheckpointMsg
    SidebarChat --> VoidChatArea
```

- `SidebarChat` coordinates fetching the current thread and its messages from `useChatThreadsState()`.
- Streaming state for the active thread is managed with `useChatThreadsStreamState()`.
- Messages are rendered using appropriate components based on their `role`.
- `VoidChatArea` supports user input, model/mode dropdowns, and submission handling.
- Scroll container ensures the chat view scrolls automatically on new messages.

**Sources:**  
[src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:1200-1300]()

### Message Submission Flow

When a user submits a new message:

```mermaid
sequenceDiagram
    participant User
    participant VoidChatArea as "VoidChatArea"
    participant SidebarChat
    participant ChatThreadService as "IChatThreadService"
    participant LLMService as "ILLMMessageService"
    participant UI as "Rendered Components"

    User->>VoidChatArea: Enters text and submits message
    VoidChatArea->>SidebarChat: onSubmit(userText, selections)
    SidebarChat->>ChatThreadService: addUserMessageAndStreamResponse({ userMessage, threadId })
    ChatThreadService->>ChatThreadService: _addMessageToThread(userMessage)
    ChatThreadService->>ChatThreadService: _addUserCheckpoint()
    ChatThreadService->>LLMService: sendLLMMessage({ messages, onText, onFinalMessage })

    loop Stream response tokens
        LLMService->>ChatThreadService: onText(partialText, reasoning, toolCalls)
        ChatThreadService->>ChatThreadService: Update streaming state
        ChatThreadService-->>UI: _onDidChangeStreamState fires for re-render
        UI->>AssistantMsg: Render partial assistant response
    end

    LLMService->>ChatThreadService: onFinalMessage()
    ChatThreadService->>ChatThreadService: _addMessageToThread(assistantMessage)
    ChatThreadService-->>UI: _onDidChangeCurrentThread fires for full update
```

- Messages are added optimistically to the thread.
- User checkpoints persist file states before LLM response.
- LLM streaming tokens update the UI in real time.
- Final assistant message appended upon streaming completion.
- All state changes emit events triggering React updates.

**Sources:**  
[src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:1440-1460](),  
[src/vs/workbench/contrib/void/browser/chatThreadService.ts:730-850]()

### Key Components in SidebarChat.tsx

| Component                   | Lines       | Role                                          |
|-----------------------------|-------------|-----------------------------------------------|
| `SidebarChat` main component | 1200-1800   | Orchestrates chat view, streaming state, message submission and abort |
| `VoidChatArea`               | 322-413     | Input form with textarea, model and mode selection, submit/abort buttons |
| `UserMessageComponent`       | 1020-1155   | Editable view of user messages, inline editing, staging selection management |
| `AssistantMessageComponent`  | 1157-1198   | Renders assistant LLM messages as markdown with reasoning and code blocks |
| `EditTool`                   | 906-976     | Specialized tool message for `edit_file` and `rewrite_file` with diff editor and apply controls |
| `ResultWrapper`              | 777-897     | Wraps simpler tool messages like file system listings or command output |
| `SelectedFiles`              | 580-758     | Displays files, folders, or code ranges attached to message draft for context |

**Sources:**  
[src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:580-1800]()

---

## Chat Thread Management in chatThreadService.ts

The `chatThreadService.ts` implements thread management, message orchestration, streaming state, checkpoints, and persistent conversation history.

### Thread Data Structures

`ThreadType` represents one chat thread with its history and UI state:

```typescript
type ThreadType = {
    id: string;                  // UUID unique identifier
    createdAt: string;           // ISO timestamp of creation
    lastModified: string;        // ISO timestamp of latest update
    messages: ChatMessage[];     // Array of messages in user/assistant/tool/checkpoint form
    filesWithUserChanges: Set<string>;  // Tracks which files have user edits (volatile, not persisted)

    state: {
        currCheckpointIdx: number | null;          // Index of currently active checkpoint
        stagingSelections: StagingSelectionItem[]; // Attached files/selections before sending message
        focusedMessageIdx: number | undefined;      // Which user message is being edited
        linksOfMessageIdx: Record<number, Record<string, CodespanLocationLink>>;  // Cache of code span links per message
        mountedInfo?: MountedInfo;                   // React mount coordination Promise for the thread UI
    };
};
```

The `ChatMessage` union allows multiple message roles:

- `user`: user message, possibly editable, attached selections
- `assistant`: LLM response with markdown content, reasoning
- `tool`: tool execution result messages (e.g. `edit_file`, `ls_dir`, `search_*`, `run_command`)
- `checkpoint`: snapshots of file states for history navigation
- `interrupted_streaming_tool`: interrupted streaming tool call state

### Thread State Management

Global thread state is stored in `ThreadsState`:

```typescript
type ThreadsState = {
    allThreads: Record<string, ThreadType | undefined>;
    currentThreadId: string;
}
```

The active thread ID determines which conversation is displayed and updated.

React components access state through hooks:

```typescript
const threadsState = useChatThreadsState();
const streamState = useChatThreadsStreamState();
const settingsState = useSettingsState();

const currentThread = threadsState.allThreads[threadsState.currentThreadId];
const threadStream = streamState[threadsState.currentThreadId];
```

### Thread Lifecycle API Methods

| Function                   | Location (lines)    | Description                                              |
|----------------------------|---------------------|----------------------------------------------------------|
| `openNewThread()`           | 343-344             | Creates a new empty thread and switches to it             |
| `switchToThread(threadId)` | 240-241             | Sets the active thread, resets mounted promise state      |
| `deleteThread(threadId)`   | 244                 | Deletes a thread; ensures one thread always exists        |
| `duplicateThread(threadId)`| 245                 | Deep clones an existing thread with a new ID              |

### Persistence of Threads

Threads are serialised to and from JSON using `IStorageService`. Special care is taken to serialize `URI` objects correctly:

- The storage key is `THREAD_STORAGE_KEY`.
- On saving, URIs are converted to JSON with `$mid === 1` markers.
- On loading, URIs are reinstantiated via `URI.revive()`.
- Stored threads include messages, selections, and timestamps.

Thread persistence methods include:

- `_storeAllThreads(allThreads: ChatThreads)`
- `_readAllThreads(): Promise<ChatThreads>`
- Constructor loads threads and ensures at least one thread exists at startup.

### Streaming State Updates

Streaming updates during LLM response follow this pattern:

- `addUserMessageAndStreamResponse()` adds user message and invokes LLM stream.
- As tokens arrive via `onText()`, the stream state object is updated with partial message content.
- On final completion via `onFinalMessage()`, the full assistant message is stored.

Streaming states allow the UI to render partial assistant responses and tool calls live.

**Sources:**  
[src/vs/workbench/contrib/void/browser/chatThreadService.ts:114-480](),  
[src/vs/workbench/contrib/void/common/chatThreadServiceTypes.ts:30-90]()  

---

## SidebarThreadSelector.tsx — Thread History and Management UI

This component displays a list of past chat threads at the top of the sidebar, allowing browsing, switching, duplicating, and deleting threads.

### Thread List UI

```mermaid
flowchart TD
    PastThreadsList["PastThreadsList"]
    PastThreadElement["PastThreadElement<br/>(per thread)"]
    
    PastThreadsList --> PastThreadElement

    PastThreadElement --> StatusIndicators["Status Indicators<br/>(running, awaiting user)"]
    PastThreadElement --> Controls["Controls<br/>(Duplicate, Delete on hover)"]
    PastThreadElement --> Metadata["Metadata<br/>(First message snippet, count, date)"]
```

Features:

- Sorts threads by `lastModified` descending.
- Filters out empty (zero messages) threads.
- Shows truncated first user message and message count.
- Displays a colored indicator for currently running threads.
- Hovering over a thread shows duplicate and delete icons.
- Clicking a thread switches to it via `switchToThread(threadId)` call.

### Pagination and Filtering

- Initially shows top 3 threads.
- "Show all" button toggles viewing all threads.
- Hover state managed locally to show controls only on hovered item.

### Interaction Methods

- **Duplicate**: calls `chatThreadsService.duplicateThread(pastThread.id)`.
- **Delete**: shows confirmation UI and calls `chatThreadsService.deleteThread(pastThread.id)`.
- **Click**: switches to clicked thread.

**Sources:**  
[src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarThreadSelector.tsx:1-275]()

---

## Message Rendering and Edit Handling

### Message Rendering by Role

```mermaid
flowchart TD
    ChatMessage[ChatMessage Union]

    UserMsg["role: user"]
    AssistantMsg["role: assistant"]
    ToolMsg["role: tool"]
    CheckpointMsg["role: checkpoint"]
    InterruptedMsg["role: interrupted_streaming_tool"]

    UserMsg --> UserMessageComponent
    AssistantMsg --> AssistantMessageComponent
    ToolMsg --> ToolMessageComponents
    CheckpointMsg --> CheckpointUI
    InterruptedMsg --> CheckpointUI

    AssistantMessageComponent --> ChatMarkdownRender
    ChatMarkdownRender --> BlockCode, CodespanWithLink, ReasoningUI
```

- User messages can be edited inline.
- Assistant messages are rendered with markdown, support code blocks with syntax highlighting, and display optional AI reasoning.
- Tool messages vary by tool type, some support special diff editors (`edit_file`) or simple lists (`ls_dir`).
- Checkpoint messages represent file snapshots shown as "ghost" messages in the UI.
- Streams update assistant and tool message content incrementally.

### Editing User Messages

- `UserMessageComponent` supports two modes:
  - **Display Mode:** Renders `displayContent` statically.
  - **Edit Mode:** Replaces the message with an editable `VoidInputBox2`. Submission re-triggers streaming.
- Editing is tracked per message index in thread state (`focusedMessageIdx`).
- Concurrent editing and focus tracking enabled.

### Tool Messages

Common tool messages (`edit_file`, `rewrite_file`, `read_file`, `ls_dir`, `search_*`, `run_command`) have corresponding React components:

- `edit_file` and `rewrite_file` show a diff editor with apply/reject buttons.
- Commands and searches show expandable result lists.
- Terminal commands show command outputs.

Tool message state transitions:

- `invalid_params` → `tool_request` → `running_now` → (`success` | `tool_error` | `rejected`).

Streaming updates update the tool content in-progress.

**Sources:**  
[src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:900-1198](),  
[src/vs/workbench/contrib/void/common/chatThreadServiceTypes.ts:11-66](),  
[src/vs/workbench/contrib/void/browser/react/src/markdown/ChatMarkdownRender.tsx:1-556]()

---

## Staging Selections — Attaching Context to Messages

Messages can include file, folder, or code selections as context. Users can build up these "staging selections" interactively before sending.

### Selection Data Types

```typescript
type StagingSelectionItem =
  | { type: 'File'; uri: URI; language: string; state: { wasAddedAsCurrentFile: boolean } }
  | { type: 'CodeSelection'; uri: URI; range: [number, number]; language: string; state: { wasAddedAsCurrentFile: boolean } }
  | { type: 'Folder'; uri: URI }
```

The `wasAddedAsCurrentFile` flag differentiates explicit selections from auto-added files (via Ctrl+L).

### Workflow

- **Add:** Ctrl+L adds current file or selection to staging via `addNewStagingSelection()`.
- **Remove:** Clicking the 'X' on selections removes them.
- **Attach:** When sending a message, `stagingSelections` are attached to the user message.
- **Clear:** After submission, staging selections are cleared.

### UI Display

- Files/folders/selections show as chips with icons and labels.
- Prospective files are shown with reduced opacity and can be added with clicks.
- Clicking selections opens the file/range in the editor.
- Staging selection state is mutable in the active thread state.

### Diagram of Selection Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant CtrlLAction as "SidebarActions: Ctrl+L"
    participant chatService as "IChatThreadService"
    participant SelectedFilesUI as "SelectedFiles Component"

    User->>CtrlLAction: Press Ctrl+L with active file/range
    CtrlLAction->>chatService: addNewStagingSelection(selection)
    chatService->>chatService: Add or replace selection in thread.state.stagingSelections
    chatService-->>SelectedFilesUI: Trigger UI rerender

    User->>SelectedFilesUI: Click X on selection chip
    SelectedFilesUI->>chatService: setCurrentThreadState(updatedSelections)
    chatService-->>SelectedFilesUI: Trigger UI rerender

    User->>SidebarChat: Submit message
    SidebarChat->>chatService: addUserMessageAndStreamResponse(selection + text)
    chatService->>chatService: Clear stagingSelections
```

**Sources:**  
[src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:580-760](),  
[src/vs/workbench/contrib/void/browser/sidebarActions.ts:79-143](),  
[src/vs/workbench/contrib/void/common/chatThreadServiceTypes.ts:60-90]()

---

## Checkpoint System — Capturing and Navigating Chat History

Checkpoints allow jumping back to a prior file state within a conversation by snapshotting code files at interesting points.

### Checkpoint Data Structure

```typescript
type CheckpointEntry = {
  role: 'checkpoint';
  type: 'user_edit' | 'tool_edit';
  voidFileSnapshotOfURI: Record<string, VoidFileSnapshot | undefined>;
  userModifications: {
    voidFileSnapshotOfURI: Record<string, VoidFileSnapshot | undefined>;
  };
};
```

`VoidFileSnapshot` stores:

- Whole file text at checkpoint time.
- Snapshots of diff zones/diffable areas for fine-grained edits.

### When Checkpoints Are Created

| Checkpoint Type | Creation Point                         | Files Captured                                   |
|-----------------|--------------------------------------|-------------------------------------------------|
| `user_edit`     | Before LLM response on user message  | All files with user changes                      |
| `tool_edit`     | Before tool editing message execution | Single file pre-edit snapshot                    |

### Using Checkpoints

- The UI displays checkpoint entries as semi-transparent "ghost" messages after the checkpoint.
- Users can invoke jump commands to restore snapshot states from a given checkpoint index.
- Restoration calls the edit code service to replace editor content with stored snapshots.
- The conversation history view updates to show messages up to the checkpoint.

### Diagram of Checkpoint and Message Flow

```mermaid
flowchart LR
    CP1["Checkpoint (user_edit)"]
    User1["User message"]
    Asst1["Assistant message"]
    CP2["Checkpoint (tool_edit)"]
    Tool1["Tool message (edit_file)"]
    CP3["Checkpoint (user_edit)"]
    User2["User message"]

    CP1 --> User1
    User1 --> Asst1
    Asst1 --> CP2
    CP2 --> Tool1
    Tool1 --> CP3
    CP3 --> User2
```

**Sources:**  
[src/vs/workbench/contrib/void/browser/chatThreadService.ts:280-320](),  
[src/vs/workbench/contrib/void/common/chatThreadServiceTypes.ts:38-46](),  
[src/vs/workbench/contrib/void/common/editCodeServiceTypes.ts:1-50](),  
[src/vs/workbench/contrib/void/browser/editCodeServiceInterface.ts:76-78]()

---

## Summary

The Sidebar Chat and Thread Management subsystem is a complex integration of React UI components and backend chat orchestration services. It provides a robust chat interface allowing natural text interaction empowered by LLMs, comprehensive multi-thread management, persistent history with snapshotting via checkpoints, and contextual chat input with file/code selections.

The combination of streaming LLM responses, inline user message editing, tool integrations, and checkpoint-managed navigation offers a powerful conversational development experience within Void's VS Code fork.

For deeper service internals, see the companion page [Chat Thread Service and Orchestration (#3.1)].

**Sources:**

All source citations referenced throughout this page including:  
[src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx](),  
[src/vs/workbench/contrib/void/browser/chatThreadService.ts](),  
[src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarThreadSelector.tsx](),  
[src/vs/workbench/contrib/void/browser/sidebarActions.ts](),  
[src/vs/workbench/contrib/void/common/chatThreadServiceTypes.ts](),  
[src/vs/workbench/contrib/void/browser/toolsService.ts](),  
[src/vs/workbench/contrib/void/browser/editCodeServiceInterface.ts](),  
[src/vs/workbench/contrib/void/browser/terminalToolService.ts]()

---

# Page: Settings and Model Selection

# Settings and Model Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)
- [.vscode/extensions.json](.vscode/extensions.json)

</details>



## Purpose and Scope

This document explains the implementation details of the settings system within Void, focusing on AI provider configuration, model management, model selection per feature, and the onboarding flow. It encompasses the core service `VoidSettingsService` responsible for state management and persistence, the React UI components `Settings.tsx`, `ModelDropdown.tsx`, and the onboarding component `VoidOnboarding.tsx`.

This page provides an in-depth technical overview of how settings state flows, how models are filtered and selected for each feature, user overrides, and how onboarding guides initial configuration.

---

## Settings Architecture Overview

The settings architecture is layered into:

- **Service Layer:** Singleton service `VoidSettingsService` managing immutable state (`VoidSettingsState`), providing setters and getters, performing validation, default merging, and persistence.
- **UI Layer:** React components (`Settings.tsx`, `ModelDropdown.tsx`, `VoidOnboarding.tsx`) using hooks to subscribe to the service state and dispatch updates.
- **Persistence/Encryption:** Settings are loaded and saved from VS Code's storage with encryption for sensitive fields (API keys).

### Settings Service and State Flow

```mermaid
graph TB
    subgraph UI_Layer
        Settings["Settings (Settings.tsx)"]
        ModelDropdown["ModelDropdown (ModelDropdown.tsx)"]
        VoidOnboarding["VoidOnboarding (VoidOnboarding.tsx)"]
    end
    
    subgraph Service_Layer
        IVoidSettingsService["IVoidSettingsService Interface"]
        VoidSettingsService["VoidSettingsService (Singleton)"]
        VoidSettingsState["VoidSettingsState (Immutable)"]
    end
    
    subgraph State_Properties
        settingsOfProvider["settingsOfProvider: SettingsOfProvider"]
        modelSelectionOfFeature["modelSelectionOfFeature: ModelSelectionOfFeature"]
        optionsOfModelSelection["optionsOfModelSelection: OptionsOfModelSelection"]
        overridesOfModel["overridesOfModel: OverridesOfModel"]
        globalSettings["globalSettings: GlobalSettings"]
        mcpUserStateOfName["mcpUserStateOfName: MCPUserStateOfName"]
        _modelOptions["_modelOptions: ModelOption[] (computed)"]
    end
    
    subgraph Methods
        setSettingOfProvider["setSettingOfProvider(providerName, settingName, value)"]
        setModelSelectionOfFeature["setModelSelectionOfFeature(featureName, selection)"]
        setOverridesOfModel["setOverridesOfModel(providerName, modelName, overrides)"]
        setGlobalSetting["setGlobalSetting(settingName, value)"]
    end
    
    subgraph Validation
        _validatedModelState["_validatedModelState() (recomputes derived state)"]
        _stateWithMergedDefaultModels["_stateWithMergedDefaultModels() (merges default models)"]
        modelFilterOfFeatureName["modelFilterOfFeatureName (feature requirements)"]
    end
    
    subgraph Persistence
        IStorageService["IStorageService"]
        IEncryptionService["IEncryptionService"]
        VOID_SETTINGS_STORAGE_KEY["'void.settings'"]
    end
    
    Settings --> IVoidSettingsService
    ModelDropdown --> IVoidSettingsService
    VoidOnboarding --> IVoidSettingsService
    
    IVoidSettingsService --> VoidSettingsService
    VoidSettingsService --> VoidSettingsState
    
    VoidSettingsState --> settingsOfProvider
    VoidSettingsState --> modelSelectionOfFeature
    VoidSettingsState --> optionsOfModelSelection
    VoidSettingsState --> overridesOfModel
    VoidSettingsState --> globalSettings
    VoidSettingsState --> mcpUserStateOfName
    VoidSettingsState --> _modelOptions
    
    VoidSettingsService --> setSettingOfProvider
    VoidSettingsService --> setModelSelectionOfFeature
    VoidSettingsService --> setOverridesOfModel
    VoidSettingsService --> setGlobalSetting
    
    setSettingOfProvider --> _validatedModelState
    setModelSelectionOfFeature --> _validatedModelState
    _validatedModelState --> _stateWithMergedDefaultModels
    _validatedModelState --> modelFilterOfFeatureName
    
    VoidSettingsService --> IStorageService
    VoidSettingsService --> IEncryptionService
    IStorageService --> VOID_SETTINGS_STORAGE_KEY
    
    IStorageService -.->|loadStateFromStorage| VoidSettingsService
    VoidSettingsService -.->|saveStateToStorage| IStorageService
```

- The `VoidSettingsService` — implemented in [voidSettingsService.ts:229-543]() — is a long-lived singleton managing all setting states as a single immutable object.
- State updates are immutable; methods like `setSettingOfProvider` produce a new `VoidSettingsState`.
- After each update, `_validatedModelState()` performs validation and recomputes derived data like `_modelOptions`.
- State is persisted encrypted in VS Code Storage using `IStorageService` and `IEncryptionService`.
- React UI components consume this service via hooks such as `useSettingsState()`.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:40-49](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:55-82](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:229-543]()

---

## Provider Configuration

Void supports many AI providers grouped by type and required settings:

| Provider Name    | Type    | Required Settings                        |
|------------------|---------|----------------------------------------|
| anthropic        | Cloud   | apiKey                                 |
| openAI           | Cloud   | apiKey                                 |
| gemini           | Cloud   | apiKey                                 |
| deepseek         | Cloud   | apiKey                                 |
| openRouter       | Cloud   | apiKey                                 |
| groq             | Cloud   | apiKey                                 |
| xAI              | Cloud   | apiKey                                 |
| mistral          | Cloud   | apiKey                                 |
| ollama           | Local   | endpoint (default: http://127.0.0.1:11434) |
| vLLM             | Local   | endpoint (default: http://localhost:8000)  |
| lmStudio         | Local   | endpoint (default: http://localhost:1234)  |
| liteLLM          | Proxy   | endpoint                               |
| openAICompatible | Generic | endpoint, apiKey, headersJSON          |
| googleVertex     | Cloud   | region, project                        |
| microsoftAzure   | Cloud   | project, apiKey, azureApiVersion       |
| awsBedrock       | Cloud   | endpoint, apiKey, region                |

### Provider Settings Structure

```mermaid
graph TB
    SettingsOfProvider["SettingsOfProvider: Record<ProviderName, SettingsAtProvider>"]
    
    SettingsAtProvider --> CustomProviderSettings
    SettingsAtProvider --> CommonProviderSettings
    
    CustomProviderSettings --> apiKey["apiKey? : string"]
    CustomProviderSettings --> endpoint["endpoint? : string"]
    CustomProviderSettings --> region["region? : string"]
    CustomProviderSettings --> project["project? : string"]
    CustomProviderSettings --> azureApiVersion["azureApiVersion? : string"]
    CustomProviderSettings --> headersJSON["headersJSON? : string"]
    
    CommonProviderSettings --> _didFillInProviderSettings["_didFillInProviderSettings : boolean | undefined"]
    CommonProviderSettings --> models["models: VoidStatefulModelInfo[]"]
    
    models --> modelName["modelName: string"]
    models --> type["type: 'default' | 'autodetected' | 'custom'"]
    models --> isHidden["isHidden: boolean"]
```

- Each provider's settings include a mix of custom fields unique to that provider (like API keys or endpoints) and common fields such as the current list of models and a flag `_didFillInProviderSettings` that reflects whether required fields have been filled in.
- The `_didFillInProviderSettings` boolean is primarily used to control whether the provider and its models are enabled and visible in the UI.
- Models within a provider are tracked as an array of `VoidStatefulModelInfo` entries, tagging each model by type (`default`, `autodetected`, or `custom`) and visibility (`isHidden`).
- This structure is defined and used in [voidSettingsTypes.ts:21-50](), and validation logic around filling settings is in [voidSettingsService.ts:151-165]().

### Provider Settings UI

The `SettingsForProvider` component renders a UI panel for each provider settings section:

```mermaid
graph TB
    SettingsForProvider["SettingsForProvider Component"]
    
    SettingsForProvider --> ProviderTitle["Provider Title"]
    SettingsForProvider --> ProviderSetting["Multiple ProviderSetting Components"]
    SettingsForProvider --> WarningBox["WarningBox (if needed)"]
    
    ProviderSetting --> InputBox["VoidSimpleInputBox (password masking with blur)"]
    ProviderSetting --> SubText["ChatMarkdownRender for documentation links"]
```

- Each setting is rendered with appropriate input controls respecting sensitive values (e.g., API keys are masked and only shown on blur).
- Documentation links help users understand which keys or endpoints are required.
- A warning may be shown if models depend on settings not filled in.
- Implementation is in [Settings.tsx:613-646]() and [Settings.tsx:694-744]().

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:16-50](), [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:613-646](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:151-165]()

---

## Model Management

Void organizes models per provider with three source categories:

- **Default models:** Hardcoded known models shipped with the app (`defaultModelsOfProvider`)
- **Autodetected models:** Models discovered dynamically from local endpoints or special providers (`ollama`, `vLLM`)
- **Custom models:** User-added models managed through the UI

### Model Types and Capabilities

```mermaid
graph TB
    SourceDefault["Default Models (defaultModelsOfProvider)"]
    SourceAuto["Autodetected Models (RefreshModelService)"]
    SourceCustom["Custom Models (user added)"]
    
    ModelInfo["VoidStatefulModelInfo"]
    ModelInfo --> Type["type: 'default' | 'autodetected' | 'custom'"]
    ModelInfo --> Hidden["isHidden: boolean"]
    ModelInfo --> Name["modelName: string"]
    
    Name --> Capabilities["getModelCapabilities()"]
    Capabilities --> StaticInfo["VoidStaticModelInfo (static capabilities)"]
    Capabilities --> Overrides["User Overrides"]
```

- Models carry minimal metadata for visibility and source.
- `getModelCapabilities()` fetches full capability metadata combining static info and user overrides.
- Static data is defined in `modelCapabilities.ts`, including token limits, system message support, tool calling format, fill-in-middle (FIM) availability, reasoning capabilities, and cost estimates.
- User overrides allow manually correcting or enhancing model metadata.

### Model Capabilities Lookup Algorithm

```mermaid
graph TB
    getModelCapabilities["getModelCapabilities(providerName, modelName, overrides)"]
    
    getModelCapabilities --> getProviderCapabilities["getProviderCapabilities(providerName)"]
    getProviderCapabilities --> VoidStaticProviderInfo["VoidStaticProviderInfo"]
    
    VoidStaticProviderInfo --> DirectMatch["modelOptions[modelName]"]
    DirectMatch -- match? --> BaseCapabilities["Base VoidStaticModelInfo"]
    DirectMatch -- no match --> ProviderFallback["modelOptionsFallback(modelName)"]
    ProviderFallback -- match? --> BaseCapabilities
    ProviderFallback -- no match --> ExtensiveFallback["extensiveModelOptionsFallback(modelName)"]
    ExtensiveFallback -- match? --> BaseCapabilities
    ExtensiveFallback -- no match --> DefaultFallback["defaultModelOptions"]
    
    BaseCapabilities --> RecognizedName["recognizedModelName"]
    BaseCapabilities --> IsUnrecognized["isUnrecognizedModel"]
    BaseCapabilities --> ApplyOverrides["Apply user overrides"]
    ApplyOverrides --> FinalCapabilities["Final VoidStaticModelInfo with overrides"]
```

- The function attempts to find the model capabilities progressively:
  - Direct lookup
  - Provider-specific pattern fallback
  - Extensive fallback matching
  - Default fallback
- Overrides are then merged to produce final capabilities.
- This lookup enables supporting unknown or dynamically added models.

### Model Overrides UI

- The `SimpleModelSettingsDialog` component allows users to edit model override JSON for any model, including unknown ones.
- Overrides include keys like `contextWindow`, `supportsSystemMessage`, `reasoningCapabilities` and more.
- Overrides are stored immutably inside the `overridesOfModel` state object.
- The dialog validates JSON input before saving or clearing.
- This flow is visualized below:

```mermaid
graph LR
    Dialog["SimpleModelSettingsDialog"]
    Dialog --> TextArea["JSON TextArea (model override)"]
    TextArea --> SaveButton["Save overrides"]
    SaveButton --> setOverrides["setOverridesOfModel(providerName, modelName, overrides)"]
    setOverrides --> overridesState["overridesOfModel"]
    overridesState --> getModelCapabilities["getModelCapabilities(providerName, modelName, overridesOfModel)"]
    getModelCapabilities --> ApplyOverrides["Override applied on base capabilities"]
```

**Sources:** [src/vs/workbench/contrib/void/common/modelCapabilities.ts:208-221](), [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:208-369](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:68-69]()

### Model Management Methods

- The settings service exposes methods to:
  - Add a custom model: `addModel(providerName, modelName)`
  - Remove a custom model: `deleteModel(providerName, modelName)`
  - Toggle visibility (show/hide) a model: `toggleModelHidden(providerName, modelName)`
  - Update the list of autodetected models: `setAutodetectedModels(providerName, modelNames)`

- When autodetected models set, the system replaces previous autodetected models keeping custom/default ones and preserves hidden flags. (`_modelsWithSwappedInNewModels()`)

- Model management maintains consistency by preserving user changes while updating dynamic info.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:87-104](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:394-464]()

---

## Per-Feature Model Selection

Void supports multiple AI-powered features, each potentially using different LLM models based on requirements or preferences.

### Features and Model Selection Mapping

```mermaid
graph TB
    Features["Features"]
    Features --> Chat["Chat"]
    Features --> CtrlK["Ctrl+K (Quick Edit)"]
    Features --> Autocomplete["Autocomplete"]
    Features --> Apply["Apply"]
    Features --> SCM["SCM (Commit Messages)"]
    
    ModelSelectionState["modelSelectionOfFeature: Record<FeatureName, ModelSelection | null>"]
    ModelSelection["ModelSelection"]
    ModelSelection --> ProviderName["providerName: ProviderName"]
    ModelSelection --> ModelName["modelName: string"]
    
    Features --> ModelSelectionState
    ModelSelectionState --> ModelSelection
```

- Each feature can have a model selected independently.
- The selections are stored in `modelSelectionOfFeature`.
- Features include Chat, Quick Edit (Ctrl+K), Autocomplete, Apply, and SCM.

### Model Requirement Filters per Feature

```typescript
export const modelFilterOfFeatureName = {
  Autocomplete: {
    filter: (o, opts) => getModelCapabilities(o.providerName, o.modelName, opts.overridesOfModel).supportsFIM,
    emptyMessage: { message: 'No models support FIM', priority: 'always' }
  },
  Chat: { filter: () => true, emptyMessage: null },
  CtrlK: { filter: () => true, emptyMessage: null },
  Apply: { filter: () => true, emptyMessage: null },
  SCM: { filter: () => true, emptyMessage: null },
}
```

- The Autocomplete feature requires models supporting fill-in-middle (FIM).
- Other features accept all models.
- The filters ensure only compatible models are shown for selection in the UI.

### Model Options Computation

```mermaid
graph TB
    ComputeOptions["_stateWithComputedModelOptions()"]
    ComputeOptions --> SettingsOfProvider["settingsOfProvider"]
    ComputeOptions --> OverridesOfModel["overridesOfModel"]
    
    ForEachProvider["for each provider with _didFillInProviderSettings=true"]
    ForEachModel["for each model with !isHidden"]
    CheckVisible["Check visibility"]
    CreateOption["Create ModelOption { name, selection }"]
    Accumulate["Accumulate model options into _modelOptions[]"]
    
    ComputeOptions --> ForEachProvider
    ForEachProvider --> ForEachModel
    ForEachModel --> CheckVisible
    CheckVisible --> CreateOption
    CreateOption --> Accumulate
```

- Computes a flat array of selectable models (`ModelOption[]`) combining all enabled providers and visible models.
- Used by dropdown components for model selection.
- Applies filters on `isHidden` and provider enabled state.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:107-121](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:181-212](), [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:365-367]()

---

## Settings UI

### Settings Component and Tabs

```mermaid
graph TB
    SettingsComponent["Settings Component (Settings.tsx:1032)"]
    
    SettingsComponent --> selectedSection["selectedSection (Tab state)"]
    SettingsComponent --> navItems["navItems (tab configuration)"]
    
    navItems --> modelsTab["'models' Tab"]
    navItems --> localProvidersTab["'localProviders' Tab"]
    navItems --> providersTab["'providers' Tab"]
    navItems --> featureOptionsTab["'featureOptions' Tab"]
    navItems --> mcpTab["'mcp' Tab"]
    navItems --> generalTab["'general' Tab"]
    navItems --> allTab["'all' Tab"]
    
    modelsTab --> ModelDump["ModelDump (Settings.tsx:374)"]
    localProvidersTab --> VoidProviderSettings["VoidProviderSettings (API keys, endpoints)"]
    featureOptionsTab --> FeatureModelDropdowns["Feature Model Dropdowns (Chat, Ctrl+K, Apply)"]
    mcpTab --> MCPServersList["MCPServersList (settings, connection)"]
    generalTab --> AIInstructionsBox["AIInstructionsBox (instruction box)"]
    generalTab --> FastApplyMethodDropdown["FastApplyMethodDropdown (apply mode)"]
    generalTab --> AutoDetectToggle["AutoDetectLocalModelsToggle (toggle autorefresh)"]
```

- The `Settings` React component manages multiple tabs, each rendering different controls.
- Tab navigation is controlled by `selectedSection` state and `navItems` array ([Settings.tsx:1032-1046]()).
- Each tab displays related subcomponents, e.g., `ModelDump` shows models and management buttons, `VoidProviderSettings` shows provider credentials.
- `FeatureModelDropdowns` allows per-feature model selection via the `ModelDropdown` component.
- Auto-detect toggle controls refreshing local models on startup.

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:1032-1046](), [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:1047-1528]()

### ModelDump Component

```mermaid
graph TB
    ModelDump["ModelDump (Settings.tsx:374)"]
    
    ModelDump --> settingsState["useSettingsState()"]
    settingsState --> modelDumpData["modelDump (VoidStatefulModelInfo + provider info)"]
    modelDumpData --> sortByEnabled["Sorted by provider enabled state"]
    
    sortByEnabled --> ProviderTitle["Provider title (shown only once/group)"]
    sortByEnabled --> ModelName["Model name"]
    sortByEnabled --> TypeIndicator["Asterisk icon (if autodetected/custom)"]
    sortByEnabled --> AdvancedSettingsBtn["Advanced settings button (opens override dialog)"]
    sortByEnabled --> VisibilitySwitch["Visibility toggle (VoidSwitch)"]
    sortByEnabled --> DeleteBtn["Delete model button (custom models only)"]
    
    ModelDump --> isAddModelOpen["isAddModelOpen (boolean)"]
    isAddModelOpen --> ProviderDropdown["VoidCustomDropdownBox (select provider)"]
    isAddModelOpen --> ModelNameInput["VoidSimpleInputBox (enter model name)"]
    isAddModelOpen --> AddButton["Add Button (calls addModel())"]
    AddButton --> AnimatedCheckmark["AnimatedCheckmarkButton (success feedback)"]
    
    VisibilitySwitch --> toggleModelHidden["toggleModelHidden(providerName, modelName)"]
    DeleteBtn --> deleteModel["deleteModel(providerName, modelName)"]
    AdvancedSettingsBtn --> openOverrideDialog["setOpenSettingsModel()"]
    AddButton --> addModel["addModel(providerName, modelName)"]
```

- Displays all models grouped by provider.
- Allows toggling visibility without deletion.
- Custom models can be deleted.
- Add Model form is toggled and allows adding new custom models.
- Advanced settings open the `SimpleModelSettingsDialog` for overrides.

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:374-607]()

### ModelDropdown Component

```mermaid
graph TB
    ModelDropdown["ModelDropdown (ModelDropdown.tsx)"]
    
    ModelDropdown --> Props["Props: featureName, className"]
    ModelDropdown --> useSettingsState["useSettingsState() hook"]
    useSettingsState --> isDisabled["isFeatureNameDisabled(featureName, settingsState)"]
    isDisabled --> CheckProviderAdded["Returns false or error codes: 'addProvider', 'notFilledIn', 'addModel', ..."]
    
    CheckProviderAdded -->|"Disabled"| WarningBox["WarningBox Component (click to open settings)"]
    CheckProviderAdded -->|"Enabled"| MemoizedDropdown["MemoizedModelDropdown (with filtering)"]
    
    MemoizedDropdown --> modelFilter["modelFilterOfFeatureName[featureName]"]
    modelFilter --> FilteredOptions["Filter settingsState._modelOptions"]
    FilteredOptions --> oldOptionsRef["useRef for memoization"]
    oldOptionsRef --> optionsEqual["Compare old/new options to avoid rerender"]
    optionsEqual --> ModelSelectBox["ModelSelectBox (VoidCustomDropdownBox)"]
    
    ModelSelectBox --> onChange["onChange callback"]
    onChange --> setModelSelectionOfFeature["voidSettingsService.setModelSelectionOfFeature(featureName, selection)"]
```

- Filters model options based on feature requirements.
- Prevents selecting models if providers or models are missing or disabled.
- Memoizes filtered list to avoid unnecessary UI re-renders.
- Shows warnings prompting user action when a feature is disabled due to missing configuration.

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/ModelDropdown.tsx:25-99](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:107-121]()

---

## Refreshing Local Provider Models

Local providers such as Ollama, vLLM, and LM Studio can auto-detect available models.

```mermaid
graph TB
    UI["UI Components"]
    UI --> RefreshButton["RefreshModelButton (Settings.tsx:48)"]
    UI --> AutoDetectToggle["AutoDetectLocalModelsToggle (Settings.tsx:757)"]
    
    State["State Management"]
    State --> useRefreshModelState["useRefreshModelState() Hook"]
    State --> refreshModelState["refreshModelState (idle, refreshing, finished, error)"]
    UI --> useRefreshModelListener["useRefreshModelListener(callback)"]
    
    ServiceLayer["Service Layer"]
    ServiceLayer --> IRefreshModelService["IRefreshModelService"]
    IRefreshModelService --> startRefresh["startRefreshingModels(providerName, options)"]
    
    BackendProcess["Backend Process"]
    startRefresh --> FetchFromEndpoint["Fetch /v1/models from local endpoint"]
    FetchFromEndpoint --> ParseModels["Parse model list"]
    ParseModels --> setAutodetect["voidSettingsService.setAutodetectedModels(providerName, modelNames)"]
    
    StateUpdates["State Updates"]
    setAutodetect --> SwapModels["_modelsWithSwappedInNewModels(type: 'autodetected')"]
    SwapModels --> UpdateState["Update settingsOfProvider[providerName].models"]
    UpdateState --> FireEvent["Fire onDidChangeState"]
    FireEvent --> refreshModelState
```

- Refresh button triggers a fetch to local provider's `/v1/models` endpoint.
- Model list returned is parsed and integrated via `setAutodetectedModels`.
- Autodetect toggle controls autosync on startup.
- State transitions show feedback during long-running refreshes.

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:48-96](), [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:757-782](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:394-414]()

---

## Settings Persistence and Validation

Settings are loaded/saved using VS Code's `IStorageService` and encrypted with `IEncryptionService`.

### Persistence Flow

```mermaid
graph TB
    Startup["On Startup"]
    Startup --> constructor["VoidSettingsService constructor"]
    constructor --> loadStorage["loadStateFromStorage()"]
    loadStorage --> decryptKeys["decryptApiKeys(encryptedStorage)"]
    decryptKeys --> validateState["_validatedModelState()"]
    validateState --> mergeDefaults["_stateWithMergedDefaultModels()"]
    mergeDefaults --> resolveInit["_resolver() - resolves waitForInitState"]
    resolveInit --> fireChange["fire onDidChangeState event"]
    
    Change["On Settings Change"]
    Change --> userAction["User calls setter e.g. setSettingOfProvider"]
    userAction --> updateState["Create new VoidSettingsState (immutable spread)"]
    updateState --> revalidate["_validatedModelState()"]
    revalidate --> saveStorage["saveStateToStorage()"]
    saveStorage --> encryptKeysSave["encryptApiKeys(toSaveState)"]
    encryptKeysSave --> storageSet["storageService.store()"]
    storageSet --> fireChangeUpdate["fire onDidChangeState"]
```

- On startup, stored settings are decrypted and validated, filling in default models.
- On change, the entire state is immutably replaced, validated, encrypted, and saved.
- Event `onDidChangeState` notifies the UI and listeners.

### Validation Pipeline

```mermaid
graph TB
    Validate["_validatedModelState(state)"]
    
    MergeDefaults["_stateWithMergedDefaultModels(state)"]
    MergeDefaults --> UpdateProviders["Update each provider's default models"]
    UpdateProviders --> SwapModels["_modelsWithSwappedInNewModels"]
    SwapModels --> UpdatedSettings["Updated settingsOfProvider"]
    
    Validate --> CheckProviders["Check _didFillInProviderSettings for each provider"]
    CheckProviders --> ComputeModelOptions["Compute model options for dropdown"]
    ComputeModelOptions --> ValidateFeatureSelection["Validate current selection per feature/filter"]
    ValidateFeatureSelection --> FixInvalidSelection["Reset to first option or null if invalid"]
    
    Validate --> ReturnState["Return new VoidSettingsState with computed '_modelOptions'"]
```

- Merges default models with current models, preserving hidden state.
- Validates required provider fields are filled.
- Computes model options for UI consumption.
- Ensures feature-specific model selections are valid; otherwise resets to fallback.
- Maintains data consistency and enforces UI constraints.

### Immutable Setting Updates

State changes follow immutable update patterns:

```typescript
const newState = {
  ...state,
  settingsOfProvider: {
    ...state.settingsOfProvider,
    [providerName]: {
      ...state.settingsOfProvider[providerName],
      [settingName]: newValue
    }
  }
};
```

This allows React hooks to detect changes efficiently and avoid redundant re-renders.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:264-392](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:214-262](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:466-542](), [src/vs/workbench/contrib/void/common/storageKeys.ts:8]()

---

## Model Selection Options

Beyond provider and model selection, features can customize detailed options per model selection.

```mermaid
graph TB
    OptionsOfModelSelection["optionsOfModelSelection:<br/>Record<FeatureName,<br/>Record<ProviderName,<br/>Record<ModelName, ModelSelectionOptions>>>"]
    
    ModelSelectionOptions["ModelSelectionOptions"]
    ModelSelectionOptions --> ReasoningEnabled["isReasoningEnabled: boolean"]
    ModelSelectionOptions --> ReasoningBudget["reasoningBudget: number (for Anthropic)"]
    ModelSelectionOptions --> ReasoningEffort["reasoningEffort: 'low' | 'medium' | 'high' (for OpenAI)"]
    ModelSelectionOptions --> ChatMode["chatMode: 'normal' | 'agent' (feature-level)"]
```

- Model selection options track flags like reasoning activation, budget or effort levels, and chat mode variants.
- These options influence how LLM calls are constructed.
- They are persisted with the rest of the settings and controlled from UI components.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:463-493](), [src/vs/workbench/contrib/void/common/sendLLMMessage.impl.ts:273-289]()

---

## Onboarding Flow

The onboarding flow implemented in `VoidOnboarding.tsx` guides new users through initial configuration steps, including:

- Selecting a provider and entering API keys or endpoints.
- Selecting initial default models for features.
- Understanding feature-specific model requirements.

In the `VoidOnboarding` component:

- State is synchronized with `VoidSettingsService`.
- Navigation between onboarding steps adapts to the user's configuration state.
- Offers quick links to open the full Settings UI for further customization.

This ensures a smooth first-run experience to reduce configuration complexity.

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/VoidOnboarding.tsx:1-154]()

---

## Summary

The settings and model selection system in Void is a robust and extensible architecture that includes:

- **Centralized immutable state management** with `VoidSettingsService`.
- **Provider configuration support** for 17+ AI providers with specific required fields.
- **Model lifecycle management** supporting default, autodetected, and custom models.
- **Comprehensive model capabilities system** with cascading fallbacks and user overrides.
- **Per-feature model selection** enforcing capability-based filtering.
- **Rich UI components** including multi-tab settings pages and dropdown selectors.
- **Secure encrypted persistence** using VS Code storage and encryption services.
- **A refresh mechanism** to dynamically detect local models.
- **An onboarding system** to assist first-time setup.

This modular design allows Void to support diverse AI models and provider ecosystems, providing granular control to users over model choice per feature.

---

# References

- `voidSettingsService.ts` lines 40-82, 107-212, 214-392, 394-464, 466-542
- `modelCapabilities.ts` lines 12-158, 208-221, 1160-1242
- `voidSettingsTypes.ts` lines 16-50, 358-367, 389-390, 411-464, 463-493
- `Settings.tsx` lines 48-96, 208-369, 374-607, 613-646, 694-744, 757-782, 1032-1528
- `ModelDropdown.tsx` lines 25-99
- `VoidOnboarding.tsx` lines 1-154
- `storageKeys.ts` line 8

**Sources:**  
[src/vs/workbench/contrib/void/common/voidSettingsService.ts](),  
[src/vs/workbench/contrib/void/common/modelCapabilities.ts](),  
[src/vs/workbench/contrib/void/common/voidSettingsTypes.ts](),  
[src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx](),  
[src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/ModelDropdown.tsx](),  
[src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/VoidOnboarding.tsx](),  
[src/vs/workbench/contrib/void/common/storageKeys.ts]()

---

# Page: Quick Edit (Ctrl+K)

# Quick Edit (Ctrl+K)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

Quick Edit (Ctrl+K) is an inline code modification feature that allows users to select code segments and supply natural language instructions to modify that code directly within the editor. Activating Ctrl+K opens an embedded chat interface aligned to the selected lines, facilitating rapid AI-assisted code transformations without interrupting the coding workflow.

This page covers the implementation and usage of the Quick Edit feature, describing its activation, UI components, data flow, and integration with the broader code editing service pipeline. It focuses on key source files: `quickEditActions.ts` (activation and action logic), `QuickEditChat.tsx` (React UI component), and their interaction with the `IEditCodeService`.

For related features such as diff navigation and code applying strategies, see [Command Bar and Diff Navigation](#2.4) and [Code Editing and Apply System](#2.5).

---

## Activation and User Interface

### Triggering Quick Edit

Quick Edit is triggered by the keybinding **Ctrl+K** (Cmd+K on macOS) when the editor is focused. The steps performed on activation are:

1. Capture the current selection or cursor position in the editor.
2. Normalize the selection to entire lines using the `roundRangeToLines` utility.
3. Call the service method `IEditCodeService.addCtrlKZone()` to create an inline edit zone at the computed lines.

During activation, a usage metric event `'Ctrl+K'` is captured for analytics.

```typescript
// Inside quickEditActions.ts (lines 35-69)
action.run = (accessor) => {
    const editor = ...; // get active editor
    const selection = editor.getSelection();
    const range = roundRangeToLines(selection, { emptySelectionBehavior: 'line' });
    if (!range) return;
    const editCodeService = accessor.get(IEditCodeService);
    editCodeService.addCtrlKZone({ startLineNumber: range.startLineNumber, endLineNumber: range.endLineNumber, editor });
    metricsService.capture('Ctrl+K', {});
}
```

This logic ensures that the Quick Edit zone always covers full lines, consistent with the inline editing UI concept.

**Sources:** [src/vs/workbench/contrib/void/browser/quickEditActions.ts:35-69]()

### Quick Edit Chat Interface

The inline UI is rendered by the `QuickEditChat` React component. This component provides:

| UI Element       | Description                                                                                  |
|------------------|----------------------------------------------------------------------------------------------|
| **Input Box**    | A multi-line text area (`VoidInputBox2`) for user natural language instructions to modify code. |
| **Submit Button** | Starts the code edit request. Disabled if input is empty or feature is disabled by settings. |
| **Stop Button**   | Interrupts ongoing streaming of AI code generation response.                                |
| **Close Button (X)**| Closes and removes the inline edit zone without applying changes.                          |
| **Loading Indicator** | Spinner shown while the AI model is generating a response.                               |

The component is wrapped in `VoidChatArea` for consistent UI styling with other chat features.

It uses the React hook `useCtrlKZoneStreamingState(diffareaid)` to subscribe to streaming events specific to that inline edit zone.

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:18-138]()

---

## Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant QuickEditAction
    participant EditCodeService
    participant QuickEditChat
    participant LLMService
    participant DiffZones

    User->>Editor: Select code + press Ctrl+K
    Editor->>QuickEditAction: Trigger action (VOID_CTRL_K_ACTION_ID)
    QuickEditAction->>QuickEditAction: roundRangeToLines(selection)
    QuickEditAction->>EditCodeService: addCtrlKZone({startLine, endLine, editor})
    EditCodeService->>QuickEditChat: Mount React component
    QuickEditChat->>User: Display input box with placeholder

    User->>QuickEditChat: Enter instructions + submit
    QuickEditChat->>EditCodeService: callBeforeApplyOrEdit({from: 'QuickEdit', diffareaid})
    QuickEditChat->>EditCodeService: startApplying({from: 'QuickEdit', diffareaid})
    EditCodeService->>LLMService: Send edit request
    LLMService-->>EditCodeService: Stream response
    EditCodeService->>DiffZones: Update diff zones in real-time
    DiffZones-->>User: Show inline diffs

    alt User interrupts
        User->>QuickEditChat: Click stop button
        QuickEditChat->>EditCodeService: interruptCtrlKStreaming({diffareaid})
        EditCodeService->>LLMService: Abort request
    end

    alt User closes
        User->>QuickEditChat: Click close (X) or press Escape
        QuickEditChat->>EditCodeService: removeCtrlKZone({diffareaid})
        EditCodeService->>QuickEditChat: Unmount component
    end
```

This sequence diagram outlines the user interaction and event flow from activation through the edit application or cancellation processes.

**Sources:** [src/vs/workbench/contrib/void/browser/quickEditActions.ts:50-68](), [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:63-92]()

---

## Architecture and Code Entities

### Component and Service Relationships

```mermaid
graph TB
    VOID_CTRL_K_ACTION_ID["VOID_CTRL_K_ACTION_ID<br/>(Action Registration)"]
    QuickEditAction["QuickEditAction<br/>(Action2 class)"]
    roundRangeToLines["roundRangeToLines()<br/>(Utility Function)"]
    IEditCodeService["IEditCodeService<br/>(Service Interface)"]
    QuickEditChat["QuickEditChat<br/>(React Component)"]
    VoidInputBox2["VoidInputBox2<br/>(Text Input Component)"]
    VoidChatArea["VoidChatArea<br/>(UI Container)"]
    useCtrlKZoneStreamingState["useCtrlKZoneStreamingState()<br/>(React Hook)"]

    VOID_CTRL_K_ACTION_ID --> QuickEditAction
    QuickEditAction --> roundRangeToLines
    QuickEditAction --> IEditCodeService
    IEditCodeService --> QuickEditChat
    QuickEditChat --> VoidChatArea
    QuickEditChat --> VoidInputBox2
    QuickEditChat --> useCtrlKZoneStreamingState
    QuickEditChat --> IEditCodeService
```

This graph highlights the layered structure:

- **Action Layer:** handles keyboard binding and initial logic.
- **Service Layer:** `IEditCodeService` manages inline zones, streaming, and apply operations.
- **UI Layer:** React components render the chat interface and interact with services/hooks.

**Sources:** [src/vs/workbench/contrib/void/browser/quickEditActions.ts:1-69](), [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:1-138]()

### Key Code Entities

| Entity                      | Type               | Location                                         | Role                                                    |
|-----------------------------|--------------------|-------------------------------------------------|---------------------------------------------------------|
| `VOID_CTRL_K_ACTION_ID`      | Constant Action ID  | [quickEditActions.ts:39]()                       | Identifier binding Ctrl+K shortcut                       |
| `QuickEditAction`            | Class (Action2)     | [quickEditActions.ts:35-69]()                    | Handles activation logic, keybinding                    |
| `roundRangeToLines()`        | Function           | [sidebarActions.ts:29-50]()                       | Normalizes editor selection to full lines                |
| `QuickEditChat`              | React Component     | [QuickEditChat.tsx:18-138]()                      | Renders inline chat UI, manages input and controls      |
| `useCtrlKZoneStreamingState` | React Hook          | (Imported by QuickEditChat)                       | Subscribes to streaming state for a specific inline zone|
| `IEditCodeService`           | Service Interface   | (External Service used across files)             | Manages inline edit zones, submitting and streaming edits|
| `VoidInputBox2`              | React Component     | (UI library component)                            | Multi-line input box used by QuickEditChat               |
| `VoidChatArea`               | React Component     | (UI library wrapper)                              | UI container for chat-like interaction                   |

**Sources:** [src/vs/workbench/contrib/void/browser/quickEditActions.ts:1-69](), [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:1-138](), [src/vs/workbench/contrib/void/browser/sidebarActions.ts:29-50]()

---

## Implementation Details

### Selection Rounding Logic (`roundRangeToLines`)

The function `roundRangeToLines` ensures the code selection for Quick Edit aligns to full lines:

```mermaid
flowchart TD
    Start["roundRangeToLines(range, options)"]
    CheckNull{Is range null?}
    ReturnNull["Return null"]
    CheckEmpty{Is selection empty?}
    EmptyBehavior{emptySelectionBehavior value}
    ReturnLine["Return line range for cursor line (startColumn=1)"]
    AdjustEnd["If endColumn == 1, decrease endLine by 1"]
    CreateRange["Create range from startLine 1 to endLine MAX_SAFE_INTEGER"]
    ReturnRange["Return new adjusted IRange"]

    Start --> CheckNull
    CheckNull -->|Yes| ReturnNull
    CheckNull -->|No| CheckEmpty
    CheckEmpty -->|Yes| EmptyBehavior
    EmptyBehavior -->|'null'| ReturnNull
    EmptyBehavior -->|'line'| ReturnLine
    CheckEmpty -->|No| AdjustEnd
    AdjustEnd --> CreateRange
    CreateRange --> ReturnRange
```

Key behaviors:

- If the selection is empty, and `emptySelectionBehavior` is `'line'`, the single cursor line is returned as a full-line range.
- If the selection spans multiple lines and the ending column is 1 (start of next line), the end line is adjusted down.
- The returned range always spans from column 1 to the maximum possible column to capture entire lines.

**Sources:** [src/vs/workbench/contrib/void/browser/sidebarActions.ts:29-50]()

### React Component `QuickEditChat`

#### State and References

- Maintains input text state for instructions.
- Uses `useRef` for textarea DOM ref and function refs to enable/disable input.
- Subscribes via `useCtrlKZoneStreamingState(diffareaid)` to know whether streaming is ongoing.
- Uses `ResizeObserver` attached to a div container (`sizerRef`) to track height changes dynamically.

#### Keyboard Handling

| Key            | Action                               |
|----------------|------------------------------------|
| Enter          | Submit instructions (if Shift not pressed) |
| Shift + Enter  | Insert newline                     |
| Escape         | Close the inline edit zone         |

#### Disabled Submit Conditions

Submission button is disabled if:

- Instructions input box is empty.
- The Ctrl+K feature is disabled in settings (checked via `isFeatureNameDisabled('Ctrl+K', settings)`).

#### Dynamic Height Adjustment

A `ResizeObserver` listens on the hidden `sizerRef` container, which mirrors input content size, then calls back into `IEditCodeService` to resize the editor inline zone, ensuring UI consistency as the user types.

```mermaid
flowchart LR
    SizerDiv["sizerRef div container"]
    ResizeObserver["ResizeObserver instance"]
    OnHeightChange["onChangeHeight(newHeight)"]
    EditCodeService["IEditCodeService: adjustQuickEditZoneHeight"]

    SizerDiv --> ResizeObserver
    ResizeObserver --> OnHeightChange
    OnHeightChange --> EditCodeService
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:18-138]()

### Edit Application Flow

Upon instruction submission in `QuickEditChat`:

1. The textarea is disabled to prevent further input during processing.
2. Calls `editCodeService.callBeforeApplyOrEdit()` with `{ from: 'QuickEdit', diffareaid, startBehavior: 'keep-conflicts' }` to prepare for edit.
3. Calls `editCodeService.startApplying()` initiating the code edit request.
4. The promise returned (`applyDonePromise`) is monitored for completion or error.
5. On error, the streaming is interrupted with `interruptCtrlKStreaming()`, and the input re-enabled for retry.

```mermaid
flowchart TD
    UserClickSubmit["User submits instructions"]
    DisableTextarea["Disable input"]
    CallBeforeApply["editCodeService.callBeforeApplyOrEdit()"]
    StartApplying["editCodeService.startApplying()"]
    LLMStreaming["LLM streams code diff"]
    ApplyDone["applyDonePromise resolves"]
    CatchError["Catch errors"]
    InterruptStreaming["editCodeService.interruptCtrlKStreaming()"]
    ReEnableInput["Re-enable input for user"]

    UserClickSubmit --> DisableTextarea --> CallBeforeApply --> StartApplying --> LLMStreaming --> ApplyDone
    ApplyDone -->|Error| CatchError --> InterruptStreaming --> ReEnableInput
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:63-80]()

---

## Integration with Edit Pipeline

Every Quick Edit inline zone is assigned a unique identifier `diffareaid` that tracks the state and streaming status throughout the lifecycle:

- Enables binding of UI streaming state via the React hook `useCtrlKZoneStreamingState(diffareaid)`.
- Routes streaming LLM responses to the correct inline zone.
- Allows selective interruption or removal of inline zones.

This identifier flows from `quickEditActions.ts` through to the `IEditCodeService` and the React components.

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:19](), [src/vs/workbench/contrib/void/browser/quickEditActions.ts:18-24]()

---

## Service Access Pattern

`QuickEditChat` obtains VS Code/ Void services using the `useAccessor` hook, which provides access to dependency-injected services from the VS Code extension host environment:

```typescript
const accessor = useAccessor();
const editCodeService = accessor.get(IEditCodeService);
const keybindingService = accessor.get(IKeybindingService);
```

This pattern bridges VS Code’s service-based architecture with React component logic, and is a consistent pattern used across Void's React UI components.

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:26-27](), [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:247-253]()

---

## Keyboard and Error Handling

- **Keyboard Shortcuts** are implemented to enhance UX:
  - **Enter** submits the instructions unless Shift is pressed.
  - **Shift+Enter** inserts a newline.
  - **Escape** closes the Quick Edit zone.

- **Error Handling** ensures graceful recovery from LLM call failures during applying:
  - The `applyDonePromise` from calling `startApplying()` is caught.
  - If an error occurs, `interruptCtrlKStreaming()` aborts the streaming.
  - The instruction input box is re-enabled for retry or editing.

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:74-77](), [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:115-131]()

---

# Summary

The Quick Edit feature (Ctrl+K) in Void provides an inline, AI-powered code editing interface accessible directly inside the editor. It leverages the `IEditCodeService` to manage inline edit zones, streaming of edits from large language models, and applies diffs in a manner integrated with the editor.

Key files defining this feature include:

- `quickEditActions.ts`: Handles keyboard shortcut binding, selection normalization, and zone creation.
- `QuickEditChat.tsx`: React UI for chat input, submission, streaming state, and display.
- Supporting utilities like `roundRangeToLines()` handle selection logic.

This tight coupling with services and input/output UI components offers a seamless and efficient AI editing experience embedded in Void's VS Code fork.

---

# References for Diagram Mapping: Natural Language Space to Code Entities

### Diagram 1: Feature Activation to UI Rendering

```mermaid
graph LR
  User["User Ctrl+K Keypress"]
  QuickEditAction["QuickEditAction (Action2)"]
  SelectionNormalize["roundRangeToLines()"]
  IEditCodeService["IEditCodeService.addCtrlKZone()"]
  QuickEditChat["QuickEditChat React Component"]

  User --> QuickEditAction
  QuickEditAction --> SelectionNormalize
  SelectionNormalize --> IEditCodeService
  IEditCodeService --> QuickEditChat
```

### Diagram 2: User Instruction Submission Flow

```mermaid
graph LR
  QuickEditChat["QuickEditChat React Component"]
  EditCodeService["IEditCodeService"]
  LLMService["LLMService (Streaming Calls)"]
  DiffZones["DiffZones Manager"]

  QuickEditChat -->|submit| EditCodeService
  EditCodeService -->|startApplying| LLMService
  LLMService -->|stream| EditCodeService
  EditCodeService -->|update| DiffZones
  DiffZones -->|render| QuickEditChat
```

**Sources:** [src/vs/workbench/contrib/void/browser/quickEditActions.ts](), [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx](), [src/vs/workbench/contrib/void/browser/sidebarActions.ts]()

---

# Page: Command Bar and Diff Navigation

# Command Bar and Diff Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This document explains the **Command Bar** system in Void, implemented as a floating UI widget that appears in the editor when AI-generated diffs (code changes) are present in a file. The command bar allows users to:

- Navigate between diff changes within the current file
- Navigate between files with pending diffs
- Accept or reject diffs individually, per file, or all at once

The system integrates closely with the diff and edit management provided by the `EditCodeService`. It tracks the diffs per URI, updates UI state for streaming or applying diffs, and handles user commands via button clicks or keyboard shortcuts.

This page covers the technical implementation details in `VoidCommandBar.tsx` (React UI component) and `voidCommandBarService.ts` (service managing state, navigation, and commands).

For context on how diffs are produced and applied, see the [Code Editing and Apply System](#2.5) documentation. For usage of Ctrl+K Quick Edit, see [Quick Edit (Ctrl+K)](#2.3).

---

## System Architecture Overview

The command bar system sits atop the Void editing environment and interacts with several key entities:

```mermaid
graph TB
    subgraph UILayer
        VoidCommandBar["VoidCommandBar (React)\nFloating command bar with buttons and navigation"]
    end

    subgraph ServiceLayer
        VoidCommandBarService["VoidCommandBarService\nManages stateOfURI, activeURI, navigation, commands"]
        EditCodeService["EditCodeService\nManages diffs and diff zones per URI"]
    end

    subgraph StateManagement
        CommandBarState["CommandBarStateType\nContains sortedDiffZoneIds, sortedDiffIds, diffIdx, isStreaming"]
        DiffZones["DiffArea\nstartLine/endLine, diffs in zone, streaming state"]
        DiffObjects["Diff\nType insertion/deletion/edit, range, original code"]
    end

    subgraph EventFlow
        DiffChange["onDidAddOrDeleteDiffZones"]
        StreamingChange["onDidChangeStreamingInDiffZone"]
        StateChange["onDidChangeState"]
    end

    VoidCommandBar -->|UI renders state, sends commands| VoidCommandBarService
    VoidCommandBarService -->|Reads diffs| EditCodeService
    EditCodeService --> DiffZones
    DiffZones --> DiffObjects

    EditCodeService -->|emits events| DiffChange
    EditCodeService -->|emits events| StreamingChange
    VoidCommandBarService -->|updates state| StateChange
    StateChange --> VoidCommandBar
```

- `VoidCommandBar` is a React component rendering the floating widget with navigation stepper controls and accept/reject buttons.
- `VoidCommandBarService` maintains per-URI command bar state, synchronizes with `EditCodeService`, and executes operations on diffs.
- `EditCodeService` manages the underlying diffs, grouped into "diff zones" (`DiffArea`). Diff zones indicate sections of changed lines, which may be streaming.
- Events from `EditCodeService` (diff additions/removals, streaming changes) propagate to `VoidCommandBarService` which updates UI state.

**Sources:**  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:1-600]()  
- [src/vs/workbench/contrib/void/browser/react/src/void-editor-widgets-tsx/VoidCommandBar.tsx:1-200]()  
- [src/vs/workbench/contrib/void/browser/editCodeService.ts:157-180]()

---

## VoidCommandBarService: Command Bar State and Logic

### Core State Structures

The command bar service tracks state per URI with active diffs via:

- `stateOfURI: Record<string, CommandBarStateType>`  
  Maps file URIs (as strings) to their command bar state.

- `sortedURIs: URI[]`  
  Sorted array of URIs currently containing diffs, ordered by the first diff line.

- `activeURI: URI | null`  
  The currently focused/open file URI in the editor, relevant for UI context.

Each `CommandBarStateType` contains:

```typescript
interface CommandBarStateType {
  sortedDiffZoneIds: string[];   // IDs of diff zones in ascending line order
  sortedDiffIds: string[];       // IDs of all individual diffs in ascending order
  isStreaming: boolean;          // True if any diff zone in file is streaming
  diffIdx: number | null;        // Index of currently selected diff in sortedDiffIds
}
```

This structure enables the command bar to display position information, handle navigation, and reflect streaming status.

**Sources:**  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:60-96]()

### State Synchronization with EditCodeService

The service watches `EditCodeService` events for updates:

- `onDidAddOrDeleteDiffZones`  
  When diff zones are added or removed in a file, `VoidCommandBarService` recomputes sorting of diff zones and diffs, validates `diffIdx`, and adjusts `stateOfURI` accordingly.

- `onDidChangeDiffsInDiffZoneNotStreaming`  
  When diffs change but no streaming occurs, updates `sortedDiffIds` in `stateOfURI`.

- `onDidChangeStreamingInDiffZone`  
  Updates `isStreaming` flag in `stateOfURI` when diff zones start or stop streaming.

This event-driven approach ensures the command bar UI always reflects the current diff landscape.

```mermaid
sequenceDiagram
    participant ECS as EditCodeService
    participant VCS as VoidCommandBarService
    
    ECS->>VCS: onDidAddOrDeleteDiffZones(uri)
    VCS->>VCS: _refreshStateOfURI(uri)
    VCS->>VCS: fire onDidChangeState(uri)
    
    ECS->>VCS: onDidChangeDiffsInDiffZoneNotStreaming(uri)
    VCS->>VCS: update sortedDiffIds
    VCS->>VCS: fire onDidChangeState(uri)
    
    ECS->>VCS: onDidChangeStreamingInDiffZone(uri)
    VCS->>VCS: update isStreaming
    VCS->>VCS: fire onDidChangeState(uri)
```

**Sources:**  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:141-240]()

### Navigation Methods

The service implements navigation methods:

- `goToDiffIdx(diffIdx: number)`  
  Moves selection inside the current file to the `diffIdx`-th diff, scrolling the editor to that diff's location.

- `goToURIIdx(uriIdx: number)`  
  Switches the editor to open the file at `sortedURIs[uriIdx]` and navigates to the first diff.

These methods perform bounds checks, handle wrap-around navigation, and dispatch necessary commands via VS Code.

**Sources:**  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:318-410]()

### Accept/Reject Commands

The core accept/reject actions delegate to `EditCodeService`:

- Single Diff: `acceptDiff({ diffid })` or `rejectDiff({ diffid })`
- All Diffs in File: `acceptOrRejectAllDiffAreas({ uri, behavior: 'accept' | 'reject' })`
- All Files: Iterates all URIs and calls above

The command bar service tracks state changes post-operation to update the UI.

**Operation scopes diagram:**

```mermaid
graph TB
    A["Single Diff Accept/Reject"]
    B["File-level Accept/Reject"]
    C["All files Accept/Reject"]

    C -->|for each uri| B
    B -->|calls EditCodeService| A
```

**Sources:**  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:291-316]()  
- [src/vs/workbench/contrib/void/browser/editCodeService.ts:1396-1450]()  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:163-176]()

### Streaming State Detection

The service maintains streaming state per URI to disable controls when diffs are being generated:

- `getStreamState(uri)` returns `'streaming' | 'idle-has-changes' | 'idle-no-changes'`
- Streaming blocks interaction until complete

```mermaid
graph LR
    EditCodeService -->|onDidChangeStreamingInDiffZone| VoidCommandBarService
    VoidCommandBarService -->|update isStreaming flag| VoidCommandBar
    VoidCommandBar -->|show loading UI and disable buttons| User
```

**Sources:**  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:268-289]()

---

## VoidCommandBar.tsx: UI Component

### Component Overview

`VoidCommandBar` is a React functional component responsible for rendering the floating command bar overlay:

- Shows navigation steppers for diffs and files (e.g., "3/7 diffs", "2/5 files")
- Accept/Reject buttons for current diff
- Drop-down menu for file-level and global accept/reject
- Updates its visual state based on streaming and command bar state

### Layout and Controls

```mermaid
graph LR
    VCB["VoidCommandBar"]

    subgraph LeftSide
        DiffStepper["Diff Stepper\n← 1/3 →"]
        FileStepper["File Stepper\n← 2/5 →"]
    end

    subgraph RightSide
        AcceptRejectBtns["Accept / Reject Current Diff"]
        MenuBtn["Menu\nAccept / Reject File / All"]
    end

    VCB --> LeftSide
    VCB --> RightSide
```

- Position indicators allow keyboard and button navigation within and across files.
- Accept/Reject buttons perform single diff operations.
- Menu provides bulk accept/reject for current file or all files.

**Sources:**  
- [src/vs/workbench/contrib/void/browser/react/src/void-editor-widgets-tsx/VoidCommandBar.tsx:86-200]()  
- [src/vs/workbench/contrib/void/browser/react/src/void-editor-widgets-tsx/VoidCommandBar.tsx:14-24]()  

### State Binding and Navigation Indicators

Component reads:

- `diffIdx`, `sortedDiffIds.length` for diff position `1/3`
- `activeURI` and `sortedURIs` for file position `2/5`
- `isStreaming` disables controls and shows a loading spinner

Example selector logic snippet:

```typescript
const diffIdx = state?.diffIdx ?? null;
const numDiffs = state?.sortedDiffIds.length ?? 0;
const currFileIdx = sortedCommandBarURIs.findIndex(e => e.fsPath === uri?.fsPath);
```

**Sources:**  
- [src/vs/workbench/contrib/void/browser/react/src/void-editor-widgets-tsx/VoidCommandBar.tsx:99-130]()  

### Button Actions and Keybindings

Buttons invoke commands identified by constants like:

| Button Label           | Command ID                       |
|-----------------------|---------------------------------|
| Previous Diff         | `VOID_GOTO_PREV_DIFF_ACTION_ID` |
| Next Diff             | `VOID_GOTO_NEXT_DIFF_ACTION_ID` |
| Previous File         | `VOID_GOTO_PREV_URI_ACTION_ID`  |
| Next File             | `VOID_GOTO_NEXT_URI_ACTION_ID`  |
| Accept Current Diff   | `VOID_ACCEPT_DIFF_ACTION_ID`    |
| Reject Current Diff   | `VOID_REJECT_DIFF_ACTION_ID`    |
| Accept Current File   | `VOID_ACCEPT_FILE_ACTION_ID`    |
| Reject Current File   | `VOID_REJECT_FILE_ACTION_ID`    |
| Accept All Files      | `VOID_ACCEPT_ALL_DIFFS_ACTION_ID`|
| Reject All Files      | `VOID_REJECT_ALL_DIFFS_ACTION_ID`|

Keyboard shortcuts are registered for many commands for quick access.

**Sources:**  
- [src/vs/workbench/contrib/void/browser/react/src/void-editor-widgets-tsx/VoidCommandBar.tsx:170-250]()  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:492-700]()  

---

## Command Bar Widget Mounting and Lifecycle

### Overlay Widget Implementation

The command bar UI is mounted on the active editor as an overlay widget:

- `VoidCommandBarOverlayWidget` implements `IOverlayWidget`
- Positioned in the editor's top-right corner using `OverlayWidgetPositionPreference.TOP_RIGHT_CORNER`
- On mount, creates a DOM container for the React component, renders it with props from the service

```mermaid
sequenceDiagram
    participant VCS as VoidCommandBarService
    participant Editor as ICodeEditor
    participant Widget as VoidCommandBarOverlayWidget
    participant React as VoidCommandBar UI

    VCS->>Editor: get editor for URI
    Editor->>Widget: new VoidCommandBarOverlayWidget()
    Widget->>React: mountVoidCommandBar(domNode, accessor, props)
    Editor->>Editor: addOverlayWidget(widget)
```

**Sources:**  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:119-139]()  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:412-490]()  

### Widget Lifecycle

- Widget is created and mounted lazily when diffs exist in the active file.
- If diffs are removed, the widget updates state to hide or disable controls.
- Maintains synchronization with command bar state via events.

**Sources:**  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:242-266]()  

---

## Integration with EditCodeService: Data Flow

The command bar service reads from, but does not directly modify, the diff data managed by `EditCodeService`. The flow of data is:

```mermaid
graph TB
    EditCodeService["EditCodeService"]
    DiffAreas["diffAreasOfURI: Map<URI, Set<diffAreaId>>"]
    DiffAreaOfId["diffAreaOfId: Map<diffAreaId, DiffArea>"]
    DiffOfId["diffOfId: Map<diffId, Diff>"]
    
    VoidCommandBarService["VoidCommandBarService"]
    CommandBarState["stateOfURI: Map<URI, CommandBarStateType>"]
    
    EditCodeService --> DiffAreas
    EditCodeService --> DiffAreaOfId
    EditCodeService --> DiffOfId
    
    VoidCommandBarService --> CommandBarState
    
    CommandBarState -->|Reads| DiffAreas
    CommandBarState -->|Reads| DiffAreaOfId
    CommandBarState -->|Reads| DiffOfId
```

All changes to diffs are invoked via public methods on `EditCodeService` and observed by `VoidCommandBarService` through events:

- `acceptDiff`, `rejectDiff`
- `acceptOrRejectAllDiffAreas`
- Events like `onDidAddOrDeleteDiffZones`

This separation ensures single source of truth and consistent state updates.

**Sources:**  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:141-240]()  
- [src/vs/workbench/contrib/void/browser/editCodeService.ts:160-180]()  

---

## Summary

The Command Bar and Diff Navigation system in Void provides a tightly integrated floating widget for reviewing and managing AI-generated diffs. It is composed of:

- **VoidCommandBarService**: Central service tracking command bar state per file, synchronizing with edits and streaming status, and performing navigation and accept/reject actions.
- **VoidCommandBar (React)**: UI component rendering navigation steppers and controls with keyboard and mouse interactivity.
- **Integration with EditCodeService**: The source of truth for diff data and the entrypoint for applying or rejecting changes.
- **Overlay Widget**: The UI is attached to the editor as an overlay widget positioned in the top-right corner.

This system provides users an efficient and clear mechanism to review code changes generated or suggested by Void's AI features, enhancing the editing workflow.

---

**Sources:**  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:1-600]()  
- [src/vs/workbench/contrib/void/browser/react/src/void-editor-widgets-tsx/VoidCommandBar.tsx:1-200]()  
- [src/vs/workbench/contrib/void/browser/editCodeService.ts:157-180]()

---

# Page: Code Editing and Apply System

# Code Editing and Apply System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This document provides an in-depth technical explanation of Void's Apply system for code editing, which applies AI-generated code modifications safely and efficiently. The system supports dual modes of operation:

- **Fast Apply**: Incremental search-and-replace block application
- **Slow Apply**: Full file rewrite

Additionally, there's an **Instant Apply** mode used by trusted tools to apply changes without user interaction.

Key components include:

- `editCodeService.ts`: Core service managing edits, diffs, streaming, snapshotting, and user interaction.
- `findDiffs.ts`: Utility for performing line-based diff computation between original and new code.
- `extractCodeFromResult.ts`: Parser for extracting search/replace blocks from AI-generated results.

This page details these components, application modes, data flow, diff management, streaming, undo snapshotting, and integration points.

---

## System Architecture

### Main Service and Responsibilities

The core editing orchestration is performed by the `EditCodeService` class, which implements the `IEditCodeService` interface. It manages:

- Applying code edits (Fast/Slow/Instant)
- Tracking and displaying diff zones within files
- Providing accept/reject operations for changes
- Streaming AI-generated edits incrementally
- Snapshotting file state for undo/redo integration

Additional supporting services it interacts with are:

- `IConsistentItemService`: For persistent UI elements in editors (view zones)
- `IVoidCommandBarService`: Command bar integration for diff navigation
- `IUndoRedoService`: Undo/redo history management
- `IVoidModelService`: Accessing and writing file models

#### Overall Service Overview

```mermaid
graph TB
    EditCodeService["EditCodeService (Main Service)"]

    subgraph ApplyOps["Apply Operations"]
        CallBefore["callBeforeApplyOrEdit()"]
        StartApplying["startApplying()"]
        InstantApply["instantlyApplySearchReplaceBlocks() / instantlyRewriteFile()"]
    end

    subgraph DiffManagement["Diff Management"]
        DiffAreasOfURI["diffAreasOfURI: Map<URI, Set<DiffAreaIds>>"]
        DiffAreaOfId["diffAreaOfId: Map<DiffAreaId, DiffArea>"]
        DiffOfId["diffOfId: Map<DiffId, Diff>"]
    end

    subgraph AcceptReject["Accept/Reject Actions"]
        AcceptDiff["acceptDiff(diffId)"]
        RejectDiff["rejectDiff(diffId)"]
        AcceptRejectAll["acceptOrRejectAllDiffAreas(uri, behavior)"]
    end

    subgraph SupportingServices["Supporting Services"]
        ConsistentItemService["IConsistentItemService (view zones)"]
        CommandBarService["IVoidCommandBarService (diff navigation)"]
        UndoRedoService["IUndoRedoService (history)"]
        ModelService["IVoidModelService (file model access)"]
    end

    EditCodeService --> ApplyOps
    EditCodeService --> DiffManagement
    EditCodeService --> AcceptReject
    EditCodeService --> SupportingServices
```

**Sources:** [editCodeService.ts:157-245](), [editCodeServiceInterface.ts:40-78]()

---

### Data Structures

Void tracks edits within hierarchical data structures to represent all active changes:

| Key Name           | Type                                  | Description                                 |
|--------------------|-------------------------------------|---------------------------------------------|
| `diffAreasOfURI`   | `Record<string, Set<string>>`       | Maps file URI to a set of active diff area IDs |
| `diffAreaOfId`     | `Record<string, DiffArea>`           | DiffArea contains a group of related diffs or editing zones |
| `diffOfId`         | `Record<string, Diff>`               | Individual diffs with line ranges and changes |

#### DiffArea Subtypes

There are three primary `DiffArea` subtypes:

```mermaid
graph TB
    DiffArea["DiffArea (base)"]

    DiffZone["DiffZone (visual diff display)"]
    CtrlKZone["CtrlKZone (Ctrl+K inline input)"]
    TrackingZone["TrackingZone (instant apply tracking)"]

    DiffArea --> DiffZone
    DiffArea --> CtrlKZone
    DiffArea --> TrackingZone

    DiffZone --> "_diffOfId (map of Diff objects)"
    DiffZone --> "_streamState (StreamLocationMutable)"
    DiffZone --> "originalCode (string)"

    CtrlKZone --> "_linkedStreamingDiffZone (DiffZone|null)"
    CtrlKZone --> "_mountInfo (UI mount metadata)"

    TrackingZone --> "No UI, used for Instant Apply"
```

- **DiffZone**: Represents a visual editing session with line highlights and decorations. Maintains original code snapshot and streaming state.
- **CtrlKZone**: Special inline input for quick edit feature (`Ctrl+K`), linked to a DiffZone that streams updates.
- **TrackingZone**: Invisible zone used internally for Instant Apply (no UI).

**Sources:** [editCodeServiceTypes.ts:1-100](), [editCodeService.ts:160-164]()

---

## Apply Modes

Void supports three main modes of applying code edits, chosen based on the nature of the AI output and user context:

---

### Mode Initialization And Validation

When a request to apply code edits is received (from chat "Apply" button, quick edit, or tool call), the service performs pre-checks via:

- `callBeforeApplyOrEdit()`: Validates current diff state, confirms behavior on conflicting diffs.
- `startApplying()`: Dispatches to Fast or Slow Apply modes.
- `instantlyApplySearchReplaceBlocks()` / `instantlyRewriteFile()`: For Instant Apply (no UI).

```mermaid
graph TB
    Entry["Apply Request Received"]

    CallBefore["callBeforeApplyOrEdit() Validate Conflicts"]

    CheckConflicts["Any Existing Diff Conflicts?"]
    StartBehavior["User Preference:<br>accept-conflicts / reject-conflicts / keep-conflicts"]

    FastApply["startApplying() → Fast Apply"]
    SlowApply["startApplying() → Slow Apply"]
    InstantApply["Instantly Apply (No UI)"]

    Entry --> CallBefore
    CallBefore --> CheckConflicts
    CheckConflicts -->|Yes| StartBehavior
    CheckConflicts -->|No| FastApply
    CheckConflicts -->|No| SlowApply

    StartBehavior --> FastApply
    StartBehavior --> SlowApply
```

**Sources:** [editCodeService.ts:808-882]()

---

### Fast Apply (Search/Replace Blocks)

Fast Apply targets AI responses formatted as multiple search/replace blocks indicating what exact code to find and replace in the file.

#### Search/Replace Block Format

Void expects blocks of this form, using prompt delimiters defined in `prompts.ts`:

```text
<<<<<<< ORIGINAL
// Code to find as-is in the file
=======
/* Replacement code */
>>>>>>> UPDATED
```

Multiple such blocks may be concatenated in the AI response.

#### Processing Steps

```mermaid
graph TB
    Input["AI Output (searchReplaceBlocks:string)"]

    ExtractBlocks["extractSearchReplaceBlocks() → ExtractedSearchReplaceBlock[]"]

    ForEachBlock["Iterate Each Block"]

    FindInFile["findTextInCode(block.orig, fileContents)<br>Locate code in file with fallback whitespace normalization"]

    CreateDiffZone["_createDiffZone() creates DiffZone for found range"]

    WriteNewCode["_writeURIText(uri, block.new, range) writes replacement text"]

    ComputeDiffs["findDiffs(originalCode, newCode) → ComputedDiff[]"]

    AddDiffs["_addDiff(computedDiff, diffArea) stores diffs in structures"]

    RenderDiffs["_addDiffStylesToURI(uri, diff) decorates editor UI"]

    Input --> ExtractBlocks
    ExtractBlocks --> ForEachBlock
    ForEachBlock --> FindInFile
    FindInFile --> CreateDiffZone
    CreateDiffZone --> WriteNewCode
    WriteNewCode --> ComputeDiffs
    ComputeDiffs --> AddDiffs
    AddDiffs --> RenderDiffs
```

#### Key Functions

- **`extractSearchReplaceBlocks()`**: Parses AI result string into `{orig, new}` tuples using delimiters [extractCodeFromResult.ts:141-231]()
- **`findTextInCode(orig, fileContents)`**: Tries exact and whitespace-normalized match for original code block [editCodeService.ts:113-148]()
- **`_startStreamFastApply()`**: Processes each block sequentially, streams code writes [editCodeService.ts:1031-1180]()
- **`_createDiffZone()`**: Creates a `DiffZone` object with original code snapshot and managing streaming metadata [editCodeService.ts:1348-1395]()

**Sources:** [editCodeService.ts:1031-1180](), [extractCodeFromResult.ts:141-231](), [prompts.ts:38-40](), [editCodeService.ts:113-148](), [editCodeService.ts:1348-1395]()

---

### Slow Apply (Rewrite File)

Used when AI returns full rewritten file content (no search/replace blocks). Creates one large DiffZone spanning the entire region.

#### Processing Pipeline

```mermaid
graph TB
    Input["AI Output: newContent string for entire file"]

    CreateDiffZone["Create DiffZone covering whole file"]

    SetOriginalCode["Assign originalCode as current file content"]

    StreamWrite["Stream-write new content line by line"]

    ComputeDiffs["findDiffs(originalCode, newContent) produces diff list"]

    RenderDiffs["Render diff zones and decorations in editor"]

    Input --> CreateDiffZone
    CreateDiffZone --> SetOriginalCode
    SetOriginalCode --> StreamWrite
    StreamWrite --> ComputeDiffs
    ComputeDiffs --> RenderDiffs
```

#### Key Functions

- **`_startStreamSlowApply()`**: Coordinates full rewrite streaming [editCodeService.ts:1182-1278]()
- **`_writeURIText()`**: Applies edits to document while maintaining streaming state [editCodeService.ts:626-659]()

**Sources:** [editCodeService.ts:1182-1278](), [editCodeService.ts:626-659]()

---

### Instant Apply (No UI)

Used by tools or auto-approved edits to immediately apply without tracking diffs or UI.

Characteristics:

- No DiffZone / visual decorations created (uses `TrackingZone`)
- Edits applied immediately to file
- Returns lint errors as output if any
- Bypasses user approval flow

Entry points:

- `instantlyApplySearchReplaceBlocks()` for `edit_file` tool [editCodeService.ts:884-917]()
- `instantlyRewriteFile()` for `rewrite_file` tool [editCodeService.ts:919-935]()

**Sources:** [editCodeService.ts:884-935]()

---

## Diff Computation and Rendering

### Diff Computation

Diff computation uses `findDiffs(originalCode, newCode)` from `findDiffs.ts` to produce a list of line-level diffs.

```mermaid
graph TB
    InputOriginal["originalCode string"]
    InputNew["newCode string"]

    findDiffs["findDiffs(originalCode, newCode)"]

    DiffInsertion["Diff: type 'insertion'<br>Add new lines between startLine and endLine"]
    DiffDeletion["Diff: type 'deletion'<br>Remove lines originalStartLine to originalEndLine"]
    DiffEdit["Diff: type 'edit'<br>Modify lines with new content"]

    CreateDiffs["For each diff:<br>Generate Diff object with unique diffid, parent diffareaid"]

    StoreDiffs["_addDiff(diff, diffArea) stores in diffOfId and diffArea._diffOfId"]

    InputOriginal --> findDiffs
    InputNew --> findDiffs
    findDiffs --> DiffInsertion
    findDiffs --> DiffDeletion
    findDiffs --> DiffEdit
    DiffInsertion --> CreateDiffs
    DiffDeletion --> CreateDiffs
    DiffEdit --> CreateDiffs
    CreateDiffs --> StoreDiffs
```

**Diff Object Properties:**

| Property          | Description                                 |
|-------------------|---------------------------------------------|
| `type`            | Kind of diff: `'insertion' | 'deletion' | 'edit'`  |
| `startLine`       | For insert/edit: starting (1-based) line     |
| `endLine`         | For insert/edit: ending (1-based) line       |
| `originalStartLine`| For deletions: original starting line        |
| `originalEndLine` | For deletions: original ending line          |
| `originalCode`    | Text from original file for edits/deletions |
| `diffid`          | Unique identifier for this diff               |
| `diffareaid`      | Parent DiffArea ID                            |

**Sources:** [editCodeServiceTypes.ts:32-50](), [findDiffs.ts:1-200]()

---

### Visual Rendering

Diffs are rendered in the editor via decorations and view zones:

- **Insertions/Edits:** Green background decorations on added/changed lines.
- **Deletions:** Red background view zone inserted to show removed lines.
- **Accept/Reject UI:** Inline overlay widgets with buttons to accept/reject per diff.

```mermaid
graph TB
    DiffObj["Diff object (from diffOfId)"]

    RenderFn["_addDiffStylesToURI(uri, diff)"]

    subgraph GreenRendering["Green Decoration (Insertion/Edit)"]
        LineDeco["_addLineDecoration(startLine, endLine)<br>class: 'void-greenBG'"]
    end

    subgraph RedRendering["Red ViewZone (Deletion/Edit)"]
        ConsistentItemSvc["IConsistentItemService.addConsistentItemToURI()"]
        ViewZone["IViewZone:<br>afterLineNumber = diff.startLine -1<br>heightInLines = deleted line count<br>DOM node with 'void-redBG'"]
        RenderText["Render originalCode in red zone"]
    end

    subgraph Buttons["Accept/Reject Buttons"]
        Widget["AcceptRejectInlineWidget (extends OverlayWidget)"]
        ButtonDOM["Accept / Reject buttons call acceptDiff/rejectDiff"]
    end

    DiffObj --> RenderFn
    RenderFn --> LineDeco
    RenderFn --> ConsistentItemSvc
    ConsistentItemSvc --> ViewZone
    ViewZone --> RenderText

    RenderFn -->|If not streaming| Widget
    Widget --> ButtonDOM
```

Key functions and components:

- `_addDiffStylesToURI()`: Creates the editor decorations and view zones for diffs [editCodeService.ts:475-613]()
- `_addLineDecoration()`: Adds inline green decorations for insertions and edits [editCodeService.ts:300-314]()
- `AcceptRejectInlineWidget`: Overlay widget with buttons [editCodeService.ts:1510-1627]()
- `IConsistentItemService`: Ensures view zones persist over document changes [editCodeService.ts:494-558]()

**Sources:** [editCodeService.ts:475-613](), [editCodeService.ts:300-314](), [editCodeService.ts:1510-1627](), [editCodeService.ts:494-558]()

---

## Streaming System

Code edits from the LLM are applied to files incrementally as streams of text data arrive.

### Streaming State

Each active `DiffZone` maintains a mutable streaming state:

- `isStreaming`: boolean flag if streaming is active
- `line` / `col`: current streaming insertion position
- `addedSplitYet`: Tracks if a partial line split was added
- `originalCodeStartLine`: Line offset to original code

An interrupt reference `_interruptStreamingRef` stores a function to abort streaming when user edits intervene or apply is canceled.

### Streaming Flow

```mermaid
graph TB
    subgraph StreamingState["DiffZone _streamState"]
        StreamStateObj["{ isStreaming, line, col, addedSplitYet, originalCodeStartLine }"]
        InterruptRef["_interruptStreamingRef (abort function)"]
        Events["_onDidChangeStreamingInDiffZone.fire()"]
    end

    subgraph WriteOps["Writing to document"]
        WriteURIText["_writeURIText(uri, text, range) { sets weAreWriting }"]
        WeAreWriting["weAreWriting flag prevents user edit interference"]
        AfterWrite["Update stream position; realign diff areas; fire event"]
    end

    subgraph DiffCompute["Diff recomputation during streaming"]
        RefreshStyles["_refreshStylesAndDiffsInURI(uri)"]
        ComputeLoop["For each DiffZone → get text → findDiffs → addDiff"]
        SweepStyles["Add sweep line styles: 'void-sweepIdxBG' (current) and 'void-sweepBG' (upcoming lines)"]
    end

    StreamStateObj --> WriteURIText
    WriteURIText --> WeAreWriting
    WriteURIText --> AfterWrite
    AfterWrite --> RefreshStyles
    RefreshStyles --> ComputeLoop
    RefreshStyles --> SweepStyles

    InterruptRef -.->|Abort| WriteURIText
```

### Streaming State Machine

```mermaid
stateDiagram-v2
    [*] --> NotStreaming

    NotStreaming --> Streaming: _startStreamFastApply() or _startStreamSlowApply() called

    Streaming --> Streaming: _writeURIText() called repeatedly to append chunks

    Streaming --> NotStreaming: Stream complete or interrupted, sets isStreaming=false

    NotStreaming --> [*]
```

**Important Notes:**

- The service-level `weAreWriting` flag suppresses user edits during streaming to avoid inconsistency.
- Streaming interrupts on user typing or explicit cancel.
- Sweep line styles visually indicate the streaming position within the diff areas.

**Sources:** [editCodeService.ts:626-685](), [editCodeService.ts:322-343](), [editCodeServiceTypes.ts:52-63]()

---

## Snapshot and Undo System

The editing system integrates deeply with VS Code's undo stack by snapshotting file states.

### Snapshot Structure

```mermaid
graph TB
    VoidFileSnapshot["VoidFileSnapshot"]

    FileContents["fileContents: full file text (string)"]
    DiffAreaSnapshots["diffAreaSnapshots: DiffAreaSnapshotEntry[]"]

    VoidFileSnapshot --> FileContents
    VoidFileSnapshot --> DiffAreaSnapshots

    DiffAreaSnapshotEntry["DiffAreaSnapshotEntry"]

    EntryType["type: 'DiffZone' | 'CtrlKZone'"]
    StartLine["startLine: number"]
    EndLine["endLine: number"]
    OriginalCode["originalCode: string"]
    DiffIds["diffIds: number[]"]

    DiffAreaSnapshots --> DiffAreaSnapshotEntry
    DiffAreaSnapshotEntry --> EntryType
    DiffAreaSnapshotEntry --> StartLine
    DiffAreaSnapshotEntry --> EndLine
    DiffAreaSnapshotEntry --> OriginalCode
    DiffAreaSnapshotEntry --> DiffIds
```

The snapshot captures:

- Complete file text at the time
- All diff areas and their relevant metadata
- All diffs within each area
- Original code of each DiffArea

Streaming state is not restored on undo; streaming always stops when snapshot is restored.

### Snapshot Operations and Undo Integration

```mermaid
graph TB
    GetSnapshot["getVoidFileSnapshot(uri)"]

    RestoreSnapshot["restoreVoidFileSnapshot(uri, snapshot)"]

    AddToHistory["_addToHistory(uri)"]

    UndoElement["VoidFileSnapshotUndoElement implements IUndoRedoElement"]

    UndoRedoStack["IUndoRedoService (VS Code undo stack)"]

    GetSnapshot --> UndoElement
    AddToHistory --> UndoElement
    UndoElement --> UndoRedoStack

    UndoRedoStack --> RestoreSnapshot
```

- `getVoidFileSnapshot()`: Creates snapshot capturing current file and diffs [editCodeService.ts:1397-1445]()
- `restoreVoidFileSnapshot()`: Restores snapshot state, replacing file contents and diffs [editCodeService.ts:1447-1494]()
- `_addToHistory()`: Creates undo element and adds to VS Code’s undo stack [editCodeService.ts:1629-1668]()

**Sources:** [editCodeService.ts:1397-1494](), [editCodeService.ts:1629-1668](), [editCodeServiceTypes.ts:65-88]()

---

## Entry Points and Integration

Void's editing system is triggered from various user and tool interactions:

```mermaid
graph TB
    subgraph UserActions
        CtrlK["Ctrl+K Quick Edit"]
        ApplyButton["Apply Button in Chat"]
        ToolCall["LLM Tool Call (edit_file / rewrite_file)"]
    end

    subgraph ServiceMethods
        AddCtrlK["addCtrlKZone()"]
        StartApplying["startApplying()"]
        InstantApply["instantlyApplySearchReplaceBlocks() / instantlyRewriteFile()"]
    end

    subgraph PreProcessing
        CallBefore["callBeforeApplyOrEdit()"]
        CheckConflicts["Check existing diffs"]
        HandleBehavior["Handle startBehavior options"]
    end

    subgraph ApplyExecution
        FastApply["_startStreamFastApply()"]
        SlowApply["_startStreamSlowApply()"]
        InstantExec["Instant application (no UI)"]
    end

    CtrlK --> AddCtrlK
    ApplyButton --> CallBefore
    ToolCall --> CallBefore

    AddCtrlK --> CtrlKZoneCreated["Create CtrlKZone and mount React input"]

    CallBefore --> CheckConflicts
    CheckConflicts --> HandleBehavior
    HandleBehavior --> StartApplying

    StartApplying --> FastApply
    StartApplying --> SlowApply

    ToolCall -->|Auto-approve enabled| InstantApply
    InstantApply --> InstantExec
```

- **Ctrl+K Quick Edit** invokes `addCtrlKZone()` to create inline input area, handled by React component mounting. User instructions trigger LLM streaming edits via Fast or Slow apply modes.
- **Apply button** dispatches edits through `callBeforeApplyOrEdit()` and `startApplying()`.
- **LLM Tool calls** (`edit_file` / `rewrite_file`) verify parameters and, if auto-approved, directly invoke Instant Apply.

**Sources:** [editCodeService.ts:937-1029](), [editCodeService.ts:808-882](), [quickEditActions.ts:35-69](), [toolsService.ts:259-410](), [chatThreadService.ts:605-727]()

---

## Accept and Reject Operations

Users can accept or reject single diffs or all diffs in a file.

### Workflow

```mermaid
graph TB
    subgraph UserActions
        AcceptOne["Accept Single Diff (UI button or keyboard shortcut)"]
        RejectOne["Reject Single Diff"]
        AcceptAll["Accept All Diffs"]
        RejectAll["Reject All Diffs"]
    end

    subgraph ServiceMethods
        AcceptDiffFn["acceptDiff(diffId)"]
        RejectDiffFn["rejectDiff(diffId)"]
        AcceptRejectAllFn["acceptOrRejectAllDiffAreas(uri, behavior)"]
    end

    subgraph Implementation
        FindDiff["Look up diff in diffOfId, get DiffArea"]
        WriteChange["_writeURIText() applies or reverts lines"]
        DeleteDiff["Remove diffId from data structures"]
        CleanupEmpty["If DiffZone empty, delete it"]
        AddToHistory["_addToHistory() pushes undo state"]
    end

    AcceptOne --> AcceptDiffFn
    RejectOne --> RejectDiffFn
    AcceptAll --> AcceptRejectAllFn
    RejectAll --> AcceptRejectAllFn

    AcceptDiffFn --> FindDiff
    RejectDiffFn --> FindDiff
    AcceptRejectAllFn --> FindDiff

    FindDiff --> WriteChange
    WriteChange --> DeleteDiff
    DeleteDiff --> CleanupEmpty
    CleanupEmpty --> AddToHistory
```

### Behavior By Operation

| Operation       | Effect on File               | Diff Cleanup            |
|-----------------|------------------------------|-------------------------|
| Accept Insertion | Keeps new inserted lines     | Diff removed            |
| Accept Deletion | Removes lines from original  | Diff removed            |
| Accept Edit     | Keeps replacement lines      | Diff removed            |
| Reject Insertion | Removes inserted lines       | Diff removed            |
| Reject Deletion | Restores original lines      | Diff removed            |
| Reject Edit     | Reverts to original lines    | Diff removed            |

If a DiffZone contains zero diffs after accept/reject, it is deleted automatically, disposing decorations and view zones.

**Sources:** [editCodeService.ts:685-771](), [editCodeService.ts:256-267]()

---

## Line Realignment System

When user edits or streaming writes change the document, diff areas and diffs must be realigned:

### Realignment Flow

```mermaid
graph TB
    ContentChange["IModelContentChangedEvent (user or streaming edit)"]

    RealignFn["_realignAllDiffAreasLines(uri, text, range)"]

    subgraph PerDiffArea
        CheckOverlap["Does change overlap this DiffArea?"]

        AdjustLines["Adjust DiffArea startLine/endLine by line delta"]

        UpdateDiffs["For all Diff objects, update their line numbers"]
    end

    RefreshStyles["_refreshStylesAndDiffsInURI(uri)"]

    ContentChange --> RealignFn
    RealignFn --> CheckOverlap
    CheckOverlap -->|Yes| AdjustLines
    AdjustLines --> UpdateDiffs
    UpdateDiffs --> RefreshStyles
    CheckOverlap -->|No| RefreshStyles
```

### Line Adjustment Logic

```typescript
const numLinesAdded = newText.split('\n').length;
const numLinesDeleted = range.endLineNumber - range.startLineNumber + 1;
const lineDelta = numLinesAdded - numLinesDeleted;

if (changeStartLine <= diffArea.startLine) {
    diffArea.startLine += lineDelta;
    diffArea.endLine += lineDelta;
} else if (changeStartLine <= diffArea.endLine) {
    diffArea.endLine += lineDelta;
}

// Similarly update all diffs inside diffArea
```

**Sources:** [editCodeService.ts:1280-1346](), [editCodeService.ts:248-269]()

---

## Command Bar Integration

The command bar (`IVoidCommandBarService`) allows keyboard navigation and execution of accept/reject actions on diffs.

```mermaid
graph TB
    VoidCommandBarService["IVoidCommandBarService"]

    EditCodeService["IEditCodeService"]

    KeyboardShortcuts["Keyboard: Ctrl+Y (accept), Ctrl+N (reject), Ctrl+Up/Down (navigate)"]

    CommandBar["VoidCommandBar UI component (floating)"]

    DiffNavigation["navigateToNextDiff(), navigateToPreviousDiff()"]

    StreamState["getStreamState(uri): streaming | idle-has-changes | idle-no-changes"]

    KeyboardShortcuts --> VoidCommandBarService
    VoidCommandBarService --> DiffNavigation
    VoidCommandBarService --> StreamState

    EditCodeService --> VoidCommandBarService

    CommandBar --> VoidCommandBarService
```

The command bar maintains state about:

- Current diff position in the file
- Overall diff count
- Streaming status

to facilitate rapid code review and application.

**Sources:** [voidCommandBarService.ts:1-500](), [editCodeService.ts:183-196]()

---

# Summary

The Void Apply system offers a robust multi-mode editing pipeline integrated with visual diff zones, streaming incremental text patches, undo snapshots, and user accept/reject workflows. It efficiently bridges AI-generated responses from natural language outputs into concrete code entity operations, coordinated primarily by `editCodeService.ts`. Diff computation and incremental rendering ensure clear feedback, and the snapshot system guarantees reliable undo/redo capabilities.

This design allows Void to safely apply AI code suggestions with good user control and transparency.

---

# Diagrams Bridging Natural Language to Code Entities

### 1. Natural Language "Apply" Request to Code Entities Flow

```mermaid
graph TD
    User["User or LLM 'Apply' request"]

    ServiceCall["editCodeService.callBeforeApplyOrEdit()"]

    ModeDecision["Determine Apply Mode:<br>Fast Apply / Slow Apply / Instant Apply"]

    FastApplyStart["_startStreamFastApply()"]
    SlowApplyStart["_startStreamSlowApply()"]
    InstantApplyStart["instantlyApplySearchReplaceBlocks() / instantlyRewriteFile()"]

    ExtractBlocks["extractSearchReplaceBlocks()<br>(from AI response)"]

    DiffCompute["findDiffs() from findDiffs.ts"]

    RenderDiffs["_addDiffStylesToURI()"]

    User --> ServiceCall
    ServiceCall --> ModeDecision

    ModeDecision --> FastApplyStart
    ModeDecision --> SlowApplyStart
    ModeDecision --> InstantApplyStart

    FastApplyStart --> ExtractBlocks
    ExtractBlocks --> DiffCompute
    DiffCompute --> RenderDiffs

    SlowApplyStart --> DiffCompute
    DiffCompute --> RenderDiffs
```

### 2. Data Structure Associations for Edits and Diffs

```mermaid
graph LR
    EditCodeService["EditCodeService"]

    diffAreasOfURI["diffAreasOfURI<br>Map<URI, Set<diffAreaId>>"]

    diffAreaOfId["diffAreaOfId<br>Map<diffAreaId, DiffArea>"]

    diffOfId["diffOfId<br>Map<diffId, Diff>"]

    DiffArea["DiffArea (base)"]
    DiffZone["DiffZone (visual)"]
    CtrlKZone["CtrlKZone (inline edit)"]
    TrackingZone["TrackingZone (instant apply)"]

    DiffArea --> DiffZone
    DiffArea --> CtrlKZone
    DiffArea --> TrackingZone

    DiffZone --> diffOfId
    diffAreasOfURI --> diffAreaOfId
    diffAreaOfId --> DiffArea
    DiffArea --> diffOfId
    EditCodeService --> diffAreasOfURI
```

---

# Citation of Sources

- `editCodeService.ts` lines: 1-200, 248-269, 300-314, 322-343, 475-613, 626-659, 661-685, 685-771, 808-882, 884-935, 937-1029, 1031-1180, 1182-1278, 1280-1346, 1348-1395, 1397-1494, 1510-1627, 1629-1668, 183-196
- `editCodeServiceInterface.ts` lines: 40-78
- `editCodeServiceTypes.ts` lines: 1-100, 32-50, 52-63, 65-88
- `extractCodeFromResult.ts` lines: 141-231
- `findDiffs.ts` lines: 1-200
- `prompts.ts` lines: 38-40
- `quickEditActions.ts` lines: 35-69
- `toolsService.ts` lines: 259-410
- `chatThreadService.ts` lines: 605-727
- `ApplyBlockHoverButtons.tsx` lines: 318-444
- `voidCommandBarService.ts` lines: 1-500

---

This concludes the detailed technical documentation of Void's Code Editing and Apply System.

---

# Page: Autocomplete and Inline Suggestions

# Autocomplete and Inline Suggestions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



This document describes Void's AI-powered autocomplete system, which provides inline code suggestions dynamically as the user types. The system leverages Fill-In-the-Middle (FIM) capable language models to generate contextually relevant completions, enhancing coding efficiency and accuracy.

**Scope**: This page covers the internal architecture of the autocomplete service, including caching, debouncing, completion type determination, concurrency controls, Fill-In-the-Middle (FIM) message construction, and the post-processing pipeline. For broader AI integration details, consult [LLM Integration](#4). For how models are selected and configured, see [Settings and Model Selection](#2.2).

---

## Architecture Overview

The core of Void's autocomplete feature is the `AutocompleteService` implemented in `autocompleteService.ts`. It integrates tightly with VS Code's language feature APIs by registering as an inline completions provider for all languages (`'*'` selector). The service manages:

- **Caching**: An LRUCache keyed by numerical IDs stores in-progress and completed completions per document, enabling quick re-display and abort handling.
- **Debouncing**: User input is debounced with a 500ms delay to avoid excessive LLM calls.
- **FIM Support**: Uses the Fill-In-the-Middle message format to supply prefix and suffix context effectively.
- **Post-processing**: Cleans and formats raw LLM output before converting to VS Code inline completions.

### Autocomplete System Architecture Diagram

```mermaid
graph TB
    subgraph "VS Code Extension Host"
        ILanguageFeaturesService["ILanguageFeaturesService<br/>VS Code API"]
        InlineCompletionsProvider["Inline Completions Provider<br/>('*' selector)"]
    end
    
    subgraph "AutocompleteService"
        ProvideInlineCompletions["_provideInlineCompletionItems()<br/>Main entry point on keystroke"]
        CacheManagement["LRUCache&lt;number, Autocompletion&gt;<br/>Caches completions per document"]
        DebounceLogic["Debounce logic (500ms)"]
        PrefixMatching["getAutocompletionMatchup()<br/>Cache prefix matching"]
        CompletionOptions["getCompletionOptions()<br/>Prediction type & model config"]
    end
    
    subgraph "Post-Processing Pipeline"
        Postprocess["postprocessAutocompletion()<br/>Trim and format"]
        ExtractCode["extractCodeFromRegular()<br/>Strip markdown"]
        BalanceParens["getStringUpToUnbalancedClosingParenthesis()<br/>Balance parens/brackets"]
        ToInlineCompletions["toInlineCompletions()<br/>Convert to VS Code format"]
    end
    
    subgraph "External Services"
        ILLMMessageService["ILLMMessageService<br/>sendLLMMessage()"]
        IConvertToLLMMessageService["IConvertToLLMMessageService<br/>prepareFIMMessage()"]
        IVoidSettingsService["IVoidSettingsService<br/>Model selection and settings"]
    end
    
    ILanguageFeaturesService --> InlineCompletionsProvider
    InlineCompletionsProvider --> ProvideInlineCompletions
    
    ProvideInlineCompletions --> CacheManagement
    ProvideInlineCompletions --> DebounceLogic
    ProvideInlineCompletions --> PrefixMatching
    ProvideInlineCompletions --> CompletionOptions
    
    CompletionOptions --> IConvertToLLMMessageService
    CompletionOptions --> ILLMMessageService
    
    ILLMMessageService --> Postprocess
    Postprocess --> ExtractCode
    Postprocess --> BalanceParens
    Postprocess --> ToInlineCompletions
    
    ToInlineCompletions --> InlineCompletionsProvider
    
    IVoidSettingsService -.provides.-> CompletionOptions
```

**Sources:** [src/vs/workbench/contrib/void/browser/autocompleteService.ts:618-947]()

---

## Service Registration and Lifecycle

`AutocompleteService` is registered as a workbench contribution during the `BlockRestore` startup phase, ensuring availability early in the extension lifecycle.

**Key registration points:**

| Component                                      | Purpose                            | Code Reference                                           |
|------------------------------------------------|----------------------------------|----------------------------------------------------------|
| `registerWorkbenchContribution2(AutocompleteService, LifecyclePhase.BlockRestore)` | Register service on startup       | [autocompleteService.ts:947]()                            |
| `ILanguageFeaturesService.inlineCompletionsProvider.register({ selector: '*' })` | Register provider for all languages | [autocompleteService.ts:902]()                            |
| `provideInlineCompletions()`                   | VS Code callback for completions | Calls internal `_provideInlineCompletionItems()`         |
| `freeInlineCompletions()`                       | Called on completion acceptance  | Removes from cache and triggers follow-up completions    |

The service receives dependencies via constructor injection from VS Code's dependency injection framework:

```typescript
constructor(
    @ILanguageFeaturesService private _langFeatureService: ILanguageFeaturesService,
    @ILLMMessageService private readonly _llmMessageService: ILLMMessageService,
    @IEditorService private readonly _editorService: IEditorService,
    @IModelService private readonly _modelService: IModelService,
    @IVoidSettingsService private readonly _settingsService: IVoidSettingsService,
    @IConvertToLLMMessageService private readonly _convertToLLMMessageService: IConvertToLLMMessageService,
)
```

**Sources:** [src/vs/workbench/contrib/void/browser/autocompleteService.ts:891-947]()

---

## Completion Request Flow

When the user types, VS Code calls the `provideInlineCompletions()` method, which forwards to `_provideInlineCompletionItems()`. This method manages the autocomplete lifecycle with caching, debouncing, and LLM calls if needed.

### Completion Flow Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant VSCode as "VS Code Editor"
    participant Provider as "_provideInlineCompletionItems()"
    participant Cache as "LRUCache"
    participant Debounce as "Debounce (500ms)"
    participant Options as "getCompletionOptions()"
    participant LLM as "ILLMMessageService"
    participant Postprocess as "Post-Processing"
    
    User->>VSCode: keystroke
    VSCode->>Provider: provideInlineCompletions()
    
    Provider->>Provider: check globalSettings.enableAutocomplete
    
    Provider->>Cache: look for cached completion
    Cache-->>Provider: cached or undefined
    
    alt cached completion exists
        Provider->>Provider: check prefix match with getAutocompletionMatchup()
        alt status = 'finished'
            Provider->>Postprocess: toInlineCompletions()
            Postprocess-->>VSCode: return completions
        else status = 'pending'
            Provider->>Provider: await LLM promise resolution
            Provider->>Postprocess: toInlineCompletions()
            Postprocess-->>VSCode: return completions
        end
    else no cached completion
        Provider->>Debounce: wait 500ms
        Debounce-->>Provider: if typing continued?
        
        alt user typed more
            Provider-->>VSCode: return empty []
        else
            Provider->>Provider: check pending request count
            Provider->>Options: getCompletionOptions()
            Options-->>Provider: predictionType, llmPrefix, llmSuffix
            
            Provider->>LLM: sendLLMMessage(FIMMessage)
            Provider->>Cache: store pending Autocompletion
            
            LLM-->>Provider: onFinalMessage callback with text
            Provider->>Postprocess: format and convert to InlineCompletion
            Postprocess-->>VSCode: return completions
        end
    end
```

### Key Constants Controlling Behavior

| Constant           | Value      | Purpose                         |
|--------------------|------------|--------------------------------|
| `DEBOUNCE_TIME`    | 500 ms     | Wait time before invoking LLM  |
| `TIMEOUT_TIME`     | 60000 ms   | Max wait time for LLM response |
| `MAX_CACHE_SIZE`   | 20         | Max cached completions per doc |
| `MAX_PENDING_REQUESTS` | 2      | Max concurrent LLM requests    |

**Sources:** [src/vs/workbench/contrib/void/browser/autocompleteService.ts:633-889](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:169-172]()

---

## Caching Strategy and Prefix Matching

The service maintains an LRU cache of `Autocompletion` entries per document to quickly reuse completions when the prefix and suffix align with cached entries.

### Autocompletion Object Structure

```typescript
type Autocompletion = {
    id: number,
    prefix: string,              // Prefix when completion was requested
    suffix: string,              // Suffix when completion was requested
    llmPrefix: string,           // Prefix sent to LLM (may be trimmed)
    llmSuffix: string,           // Suffix sent to LLM (may be trimmed)
    startTime: number,
    endTime: number | undefined,
    status: 'pending' | 'finished' | 'error',
    type: AutocompletionPredictionType,
    llmPromise: Promise<string> | undefined,
    insertText: string,          // Completion text generated by LLM
    requestId: string | null,    // ID for aborting requests via LLM service
    _newlineCount: number,       // Number of newlines in completion for stats
}
```

### Cache Lookup and Prefix Matching Mechanism

To determine whether a cached completion matches the current prefix at the cursor, the system removes leading tabs and trims suffixes, then compares prefixes with the cached ones extended by the insertText.

```mermaid
graph TB
    subgraph "Cache Lookup Process"
        NewPrefix["Current prefix at cursor"]
        NormalizePrefix["removeLeftTabsAndTrimEnds() — normalize"]
        IterateCache["Iterate LRUCache items"]
        MatchPrefix["getAutocompletionMatchup() comparison"]
        
        NewPrefix --> NormalizePrefix --> IterateCache --> MatchPrefix
    end
    
    subgraph "Prefix Matching Logic"
        TrimCurrent["Trim current prefix"]
        TrimCached["Trim cached prefix + insertText"]
        StartsWithCheck["Check if trimmedCached startsWith trimmedCurrent"]
        CalculateBounds["Calculate Bounds of matching region"]
        ReturnBounds["Return match bounds or undefined"]
        
        TrimCurrent & TrimCached --> StartsWithCheck
        StartsWithCheck -- match --> CalculateBounds --> ReturnBounds
        StartsWithCheck -- no match --> ReturnBounds
    end
    
    subgraph "Cache Eviction"
        CheckCacheSize["Cache size >= MAX_CACHE_SIZE?"]
        SelectOldest["Select oldest cache entry for eviction"]
        DisposeCallback["Call disposeCallback (abort LLM if pending)"]
        RemoveEntry["Remove cache entry"]
        
        CheckCacheSize -->|yes| SelectOldest --> DisposeCallback --> RemoveEntry
    end
    
    MatchPrefix --> StartsWithCheck
```

### Cache Operations Summary

| Operation          | Purpose                                                      | Reference                             |
|--------------------|--------------------------------------------------------------|---------------------------------------|
| `set(key, value)`  | Stores new completion; evicts least-recently-used if full     | [autocompleteService.ts:84-106]()     |
| `delete(key)`      | Removes completion and triggers dispose callback (abort LLM) | [autocompleteService.ts:108-123]()    |
| `clear()`          | Clears all completions and aborts pending requests            | [autocompleteService.ts:125-135]()    |
| Dispose Callback   | Aborts pending LLM requests using stored `requestId`         | [autocompleteService.ts:653-656]()    |

### Prefix Normalization

The function `removeLeftTabsAndTrimEnds()` normalizes prefixes for better cache hit rates by:

1. Removing all leading whitespace from each line.
2. Ensuring only a single trailing newline remains.

This leniency lets the cache match completions even if indentation or trailing whitespace changes slightly.

**Sources:** [src/vs/workbench/contrib/void/browser/autocompleteService.ts:69-144](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:460-526](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:666-676]()

---

## Prediction Types and LLM Request Parameters

`getCompletionOptions()` determines the type of prediction to request from the LLM based on the cursor context and recent user actions.

### Prediction Type Decision Flow

```mermaid
graph TD
    Start["getCompletionOptions()"]
    AcceptedRecent["Is a completion accepted within last 500ms?"]
    LineEmpty["Is current line empty (prefix and suffix trimmed)?"]
    SuffixShort["Is suffix ≤ 3 chars?"]
    HasPrefix["Is there a prefix on the line?"]
    
    Start --> AcceptedRecent
    
    AcceptedRecent -- yes & suffix empty --> MultiLineNext["multi-line-start-on-next-line<br/>Insert newline and stop at double newline"]
    AcceptedRecent -- no or suffix non-empty --> LineEmpty
    
    LineEmpty -- yes --> SingleLineFIM1["single-line-fill-middle<br/>Stop at newline"]
    LineEmpty -- no --> SuffixShort
    
    SuffixShort -- yes --> RedoSuffix["single-line-redo-suffix<br/>Ignore existing suffix, stop at newline"]
    SuffixShort -- no --> HasPrefix
    
    HasPrefix -- yes --> SingleLineFIM2["single-line-fill-middle"]
    HasPrefix -- no --> DoNotPredict["do-not-predict"]
```

### Prediction Types Summary

| Type                       | Description                                       | LLM Prefix               | LLM Suffix             | Stop Tokens            |
|----------------------------|-------------------------------------------------|--------------------------|------------------------|------------------------|
| `single-line-fill-middle`   | Fill in middle on a line with prefix and suffix  | `prefix`                 | `suffix`               | `['\r\n', '\n']`       |
| `single-line-redo-suffix`   | For very short suffixes, redo suffix ignoring it | `prefix`                 | suffix without current line | `['\r\n', '\n']`   |
| `multi-line-start-on-next-line` | After acceptance, start on next line with newline | `prefix + '\n'`          | `suffix`               | `['\n\n']` (double newline) |
| `do-not-predict`            | Don't generate completions if no line prefix      | N/A                      | N/A                    | N/A                    |

The selected prediction type controls how FIM messages are created and the LLM's stop tokens, shaping generation boundaries effectively.

**Sources:** [src/vs/workbench/contrib/void/browser/autocompleteService.ts:146-151](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:536-610]()

---

## Post-Processing Pipeline

Raw LLM-generated completions are post-processed extensively to improve usability and avoid disruptive editing.

### Post-Processing Steps Diagram

```mermaid
graph LR
    RawText["Raw LLM Response Text"] --> ExtractCode["extractCodeFromRegular() <br/>Remove markdown fences"]
    ExtractCode --> ProcessSpaces["processStartAndEndSpaces() <br/>Trim to single leading/trailing space"]
    ProcessSpaces --> TypeCheck["Check autocompletion.type"]
    TypeCheck -->|multi-line-start-on-next-line| AddNewline["Prepend newline char"]
    AddNewline --> PostprocessAuto["postprocessAutocompletion()"]
    TypeCheck -->|others| PostprocessAuto
    PostprocessAuto --> RemoveLeadingSpace["Remove leading spaces if user typed space"]
    RemoveLeadingSpace --> RemoveStartingNewlines["Remove starting newlines if on blank line"]
    RemoveStartingNewlines --> MatchSuffix["single-line-fill-middle: Stop at suffix match char"]
    MatchSuffix --> SingleLineStop["Stop at first newline if single-line and no suffix"]
    SingleLineStop --> BalanceParens["getStringUpToUnbalancedClosingParenthesis()"]
    BalanceParens --> ToInline["toInlineCompletions()"]
    ToInline --> HandleRedoSuffix["Handle single-line-redo-suffix subsequence check"]
    HandleRedoSuffix --> CreateRange["Create Range for insertion"]
    CreateRange --> InlineCompletion["Return InlineCompletion[]"]
```

### Important Post-Processing Functions

- **`extractCodeFromRegular()`** removes markdown fences (e.g., triple backticks), isolating pure code text.  
  Source: [autocompleteService.ts:180]()

- **`processStartAndEndSpaces()`** trims all spaces except allowing single leading/trailing spaces to avoid whitespace spam.  
  Source: [autocompleteService.ts:175-189]()

- **`postprocessAutocompletion()`** applies heuristics:  
  - Removes leading spaces if user typed space to avoid doubling.  
  - Removes start newlines when on blank line to avoid jumping.  
  - Stops completions at suffix match chars for single-line types.  
  - Stops on newlines if no suffix for single-line fills.  
  Source: [autocompleteService.ts:271-363]()

- **`getStringUpToUnbalancedClosingParenthesis()`** balances brackets and parentheses, truncating output at the first unbalanced closing bracket to avoid broken syntax completions.  
  Source: [autocompleteService.ts:234-267]()

- **`toInlineCompletions()`** converts cleaned strings into VS Code `InlineCompletion[]`, with logic to handle replacement ranges and suffix matching for redo suffix completions.  
  Source: [autocompleteService.ts:366-401]()

- **`getIsSubsequence()`** checks whether the new suffix is a subsequence of the old, critical for deciding when to reuse suffix in redo-suffix predictions.  
  Source: [autocompleteService.ts:213-231]()

**Sources:** [src/vs/workbench/contrib/void/browser/autocompleteService.ts:175-401]()

---

## Integration with Model Selection and FIM Message Preparation

Autocomplete depends on Fill-In-the-Middle (FIM) capable models, with model selection managed via the `IVoidSettingsService`.

### Model Selection and Message Preparation Flow

```mermaid
graph TB
    SettingsCheck["Check globalSettings.enableAutocomplete"]
    GetModelSel["Get modelSelectionOfFeature['Autocomplete']"]
    GetOptions["Get optionsOfModelSelection['Autocomplete']"]
    GetOverrides["Get overridesOfModel"]
    PrepareFIM["prepareFIMMessage() via IConvertToLLMMessageService"]
    CreateFIMMsg["Create FIMMessage with prefix, suffix, stopTokens"]
    SendLLM["sendLLMMessage() via ILLMMessageService"]
    PassParams["Params: modelSelection, options, overrides, logging"]
    
    SettingsCheck -- enabled --> GetModelSel --> GetOptions --> GetOverrides --> PrepareFIM --> CreateFIMMsg --> SendLLM --> PassParams
```

### Construction of LLM Request

```typescript
const requestId = this._llmMessageService.sendLLMMessage({
    messagesType: 'FIMMessage',
    messages: this._convertToLLMMessageService.prepareFIMMessage({
        messages: {
            prefix: llmPrefix,
            suffix: llmSuffix,
            stopTokens: stopTokens,
        }
    }),
    modelSelection,
    modelSelectionOptions,
    overridesOfModel,
    logging: { loggingName: 'Autocomplete' },
    onText: () => { },             // Not used for FIM
    onFinalMessage: ({ fullText }) => { /* process result */ },
    onError: ({ message }) => { /* handle error */ },
    onAbort: () => { /* handle abort */ },
})
```

The `prepareFIMMessage()` builds the provider-specific FIM format, e.g., wrapping the prefix/suffix with special tokens or system prompts depending on the provider's requirements.

**Sources:** [src/vs/workbench/contrib/void/browser/autocompleteService.ts:792-858]()

---

## Completion Acceptance and Follow-Up

When the user accepts a completion (typically by pressing Tab), VS Code calls `freeInlineCompletions()`, which:

1. Identifies the accepted completion by comparing the typed prefix to cached completions ignoring whitespace differences.  
2. Records the accept time `_lastCompletionAccept = Date.now()`.  
3. Removes the accepted completion from the cache to free memory and avoid stale re-showing.  
4. On the next typing event, triggers a `multi-line-start-on-next-line` prediction to continue the completion with a newline-aware completion.

### Acceptance Flow Snippet

```typescript
const matchup = removeAllWhitespace(prefix) === removeAllWhitespace(autocompletion.prefix + autocompletion.insertText);
if (matchup) {
    this._lastCompletionAccept = Date.now();
    this._cache.delete(autocompletion.id);
}
```

**Rationale**:

- Removing accepted completions avoids confusing stale suggestions if users undo changes.
- Initiates follow-up suggestions for multi-line completions to assist after acceptance.

**Sources:** [src/vs/workbench/contrib/void/browser/autocompleteService.ts:909-941](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:557-566]()

---

## Concurrent LLM Request Management

To avoid flooding the LLM API and degrade UX, the autocomplete system limits the number of concurrent LLM requests to `MAX_PENDING_REQUESTS = 2`.

### Concurrency Control Diagram

```mermaid
graph TD
    Start["Start Request"]
    CountPending["Count pending completions in cache"]
    CheckLimit["If pending ≥ MAX_PENDING_REQUESTS"]
    AbortOldest["Abort the oldest pending request"]
    DisposeCallback["Dispose callback aborts pending LLM request"]
    ProceedNew["Proceed with new LLM request"]

    Start --> CountPending
    CountPending --> CheckLimit
    CheckLimit -->|yes| AbortOldest --> DisposeCallback --> ProceedNew
    CheckLimit -->|no| ProceedNew
```

### Request Abortion Details

- Pending completions store a `requestId` returned from `sendLLMMessage()`.
- When entries are evicted from the cache, the dispose callback calls `this._llmMessageService.abort(requestId)` to cancel the LLM request if still pending.
- If an LLM request times out after `TIMEOUT_TIME` ms, it is rejected and the cache entry status is set to `'error'`.

**Sources:** [src/vs/workbench/contrib/void/browser/autocompleteService.ts:738-753](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:651-657](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:858-867]()

---

## Implementation Details and Utilities

### PrefixAndSuffixInfo Type

Captures document text context around the cursor:

```typescript
type PrefixAndSuffixInfo = {
    prefix: string,                // Text before cursor, full document
    suffix: string,                // Text after cursor
    prefixLines: string[],         // prefix split by lines
    suffixLines: string[],         // suffix split by lines
    prefixToTheLeftOfCursor: string,    // current line prefix before cursor
    suffixToTheRightOfCursor: string,   // current line suffix after cursor
}
```

### Helper Functions

| Function                    | Description                              | Code Location                              |
|-----------------------------|------------------------------------------|--------------------------------------------|
| `getPrefixAndSuffixInfo()`  | Extract prefix/suffix lines at cursor    | [autocompleteService.ts:426-443]()         |
| `getIndex()`                | Convert line/char to offset index        | [autocompleteService.ts:445-447]()         |
| `getLastLine()`             | Extract last line from string             | [autocompleteService.ts:448-451]()         |
| `removeAllWhitespace()`     | Strips all whitespace from a string      | [autocompleteService.ts:209]()              |
| `getIsSubsequence()`        | Checks if one string is subsequence of another | [autocompleteService.ts:213-231]()    |

### Cross-Platform Line Breaks

The system differentiates Windows (`\r\n`) and Linux (`\n`) line breaks for better compatibility:

```typescript
const allLinebreakSymbols = ['\r\n', '\n'];
const _ln = isWindows ? allLinebreakSymbols[0] : allLinebreakSymbols[1];
```

**Sources:** [src/vs/workbench/contrib/void/browser/autocompleteService.ts:28-29](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:209-451]()

---

# Concluding Notes

The autocomplete system in Void is a complex integration leveraging VS Code's inline completion infrastructure, advanced caching and prefix handling, and sophisticated LLM interactions using Fill-In-the-Middle models. It is engineered for latency reduction through caching and debouncing, user experience improvement via layered post-processing, and API efficiency by request concurrency controls.

---

**Sources:**  
[src/vs/workbench/contrib/void/browser/autocompleteService.ts]()

---

# Page: Sidebar Actions and Keybindings

# Sidebar Actions and Keybindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)
- [.vscode/launch.json](.vscode/launch.json)

</details>



This page documents the user-facing actions and keybindings that control sidebar interactions in Void. These actions enable users to add code selections to chat, create new chat threads, and manage chat history through keyboard shortcuts and sidebar menu buttons.

For details about the sidebar UI components (chat list, thread management, etc.), refer to [Sidebar Chat and Thread Management (2.1)]. For settings pane usage, see [Settings and Model Selection (2.2)].

---

## Overview

Void integrates with VS Code's command and keybinding system by registering a set of core commands that facilitate interaction with the sidebar chat feature. The key bindings and actions covered here include:

- **Ctrl+L**: Adds the current code selection (or entire file if none) to the active chat thread as a staging selection.
- **Ctrl+Shift+L**: Opens a new chat thread, preserving current staging selections and input text.
- **Sidebar Title Bar Buttons**: Includes New Chat, History, and Settings buttons, wired to corresponding commands.
- **Thread Actions**: Per-thread duplicate and delete buttons presented on hover in the thread list.

The actions and their implementations centrally reside in `sidebarActions.ts` and are identified by constants declared in `actionIDs.ts`.

Sources: [src/vs/workbench/contrib/void/browser/sidebarActions.ts:1-281](), [src/vs/workbench/contrib/void/browser/actionIDs.ts:1-20]()

---

## Action Registration System

Void leverages VS Code's `Action2` class and the `registerAction2()` helper to declare actions with metadata, keybindings, and menu placements. Each action:

- Has a unique **ID** string.
- Declares a **title** for command palette display.
- Specifies **keybindings**, using the `KeybindingWeight.VoidExtension` weight to override VS Code defaults.
- Registers in menus (e.g., sidebar view title bar) where applicable.
- May specify an icon for menu UI.

The relevant action IDs are declared as constants in `actionIDs.ts`:

| Constant                      | Command ID String          | Description                           |
|-------------------------------|---------------------------|-------------------------------------|
| `VOID_OPEN_SIDEBAR_ACTION_ID` | `'void.sidebar.open'`      | Command to open and focus sidebar   |
| `VOID_CTRL_L_ACTION_ID`        | `'void.cmdL'`              | Add selection to chat (Ctrl+L)      |
| `VOID_CMD_SHIFT_L_ACTION_ID`   | `'void.cmdShiftL'`         | New chat thread (Ctrl+Shift+L)      |
| `VOID_TOGGLE_SETTINGS_ACTION_ID` | `'workbench.action.toggleVoidSettings'` | Toggle settings pane             |

Actions are registered using calls to `registerAction2()` that instantiate classes extending `Action2`. These classes implement the action's behavior within their `run(accessor)` methods by accessing VS Code services via the `ServicesAccessor`.

```mermaid
graph TB
    subgraph VSCode
        Action2["Action2 base class"]
        registerAction2["registerAction2()"]
        KeybindingRegistry[/"Keybinding Registry"/]
        CommandPalette["Command Palette (F1)"]
        MenuId["MenuId ViewTitle (sidebar)"]
    end

    subgraph VoidActions
        CmdL["Ctrl+L Action ('void.cmdL')"]
        CmdShiftL["Ctrl+Shift+L Action ('void.cmdShiftL')"]
        OpenSidebar["Open Sidebar ('void.sidebar.open')"]
        SettingsToggle["Toggle Settings ('workbench.action.toggleVoidSettings')"]
    end

    CmdL --> registerAction2
    CmdShiftL --> registerAction2
    OpenSidebar --> registerAction2
    SettingsToggle --> registerAction2

    CmdL --> KeybindingRegistry
    CmdShiftL --> KeybindingRegistry
    CmdL --> CommandPalette
    CmdShiftL --> CommandPalette
    CmdL --> MenuId
    CmdShiftL --> MenuId
```

Sources: [src/vs/workbench/contrib/void/browser/sidebarActions.ts:64-75](), [src/vs/workbench/contrib/void/browser/sidebarActions.ts:79-143](), [src/vs/workbench/contrib/void/browser/sidebarActions.ts:147-206](), [src/vs/workbench/contrib/void/browser/actionIDs.ts:1-20]()

---

## Ctrl+L Keybinding: Add Selection to Chat

Pressing **Ctrl+L** adds the user's current editor selection as a staging selection to the active chat thread. If no text is selected, it adds the entire current file instead.

### Detailed Flow

```mermaid
graph TB
    UserInput["User presses Ctrl+L"]
    GetActiveEditor["Get Active Code Editor\n(ICodeEditorService.getActiveCodeEditor())"]
    CheckSelection["Check for Selection\n(roundRangeToLines())"]
    SelectionExists{"Non-empty Selection?"}
    OpenSidebar["Open Sidebar\n(registerAction2 calls 'void.sidebar.open')"]
    AddStagingSelection["Add Staging Selection\nIChatThreadService.addNewStagingSelection()"]
    FocusChat["Focus Current Chat\nIChatThreadService.focusCurrentChat()"]
    AddWholeFile["Add Whole File as Selection\n(type:'File')"]

    UserInput --> GetActiveEditor --> CheckSelection --> SelectionExists
    SelectionExists -->|Yes| OpenSidebar --> AddStagingSelection
    SelectionExists -->|No| AddWholeFile
    AddStagingSelection --> FocusChat
    AddWholeFile --> FocusChat
```

### Implementation Specifics

- **Selection rounding**: The helper function `roundRangeToLines()` rounds any partial text selection to full line spans, starting from column 1 through to `Number.MAX_SAFE_INTEGER`. It ensures entire lines are added, which is useful for coherent code context.

- **No selection behavior**: If the user has no selection (empty cursor), the action adds the entire current file as a `File` type staging selection.

- **Sidebar visibility**: The sidebar view container is opened automatically if it is closed.

- **Focus**: After adding the staging selection, the chat sidebar is focused so the user can continue interaction.

- **Metrics**: The action captures usage metrics such as the type "Add Selection" to aggregate user behavior data.

---

### The `roundRangeToLines()` utility function

This function converts editor selections (line and column based) into full line selections. It handles:

- Empty selections: Returns `null` when the `emptySelectionBehavior` is `'null'`.
- Single line selections: Returns the full line starting column 1, up to max column, effectively selecting the entire line.
- Multi-line selections: Adjusts the end line if the end column is 1 (which can occur from triple-clicks selecting whole lines).
- Always sets `startColumn = 1` and `endColumn = MAX_SAFE_INTEGER` for broad coverage.

```typescript
function roundRangeToLines(range: IRange, emptySelectionBehavior: 'null' | 'line' = 'null'): IRange | null {
  if (range.isEmpty()) {
    if (emptySelectionBehavior === 'null') return null;
    return { startLineNumber: range.startLineNumber, startColumn: 1, endLineNumber: range.startLineNumber, endColumn: Number.MAX_SAFE_INTEGER };
  }
  const startLineNumber = range.startLineNumber;
  let endLineNumber = range.endLineNumber;
  if (range.endColumn === 1 && endLineNumber > startLineNumber) {
    endLineNumber--;
  }
  return {
    startLineNumber,
    startColumn: 1,
    endLineNumber,
    endColumn: Number.MAX_SAFE_INTEGER
  };
}
```

Sources: [src/vs/workbench/contrib/void/browser/sidebarActions.ts:29-50](), [src/vs/workbench/contrib/void/browser/sidebarActions.ts:79-143]()

---

## Ctrl+Shift+L Keybinding: New Chat Thread

Pressing **Ctrl+Shift+L** creates a new chat thread while preserving any staging selections and input text from the current chat.

### Detailed Flow

```mermaid
sequenceDiagram
    participant User as User presses Ctrl+Shift+L
    participant OldThread as Current Chat Thread UI
    participant ChatService as IChatThreadService
    participant NewThreadUI as New Chat Thread UI
    
    User->>ChatService: Capture staging selections and textarea value
    ChatService->>ChatService: openNewThread()
    ChatService->>NewThreadUI: Trigger mount promise (whenMounted)
    NewThreadUI->>ChatService: Mounted event resolved
    ChatService->>NewThreadUI: Transfer captured selections and textarea value to new UI
    ChatService->>ICodeEditorService: Check editor selection
    ICodeEditorService->>ChatService: Provide current selection if any
    ChatService->>NewThreadUI: Add current selection if exists
    ChatService->>NewThreadUI: Focus chat input
```

### Implementation Details

- The action accesses the current chat thread's UI component via a stored React ref (`mountedUIRef`) to extract the current state:
  - `stagingSelections`
  - Text area content (`textAreaRef.current.value`)
  
- It calls `openNewThread()` from the `IChatThreadService` to instantiate a new chat thread.

- The action waits for the `whenMounted` promise on the new thread's UI to ensure it's ready before transferring state.

- After transfer, if the user has a code selection in the editor, it adds it to the new thread's staging selections.

- Finally, it focuses the chat input in the new thread.

This workflow preserves user context across thread creation, improving efficiency when starting new conversations related to the current work.

Sources: [src/vs/workbench/contrib/void/browser/sidebarActions.ts:147-206]()

---

## Sidebar Title Bar Menu Buttons

Void also registers three menu actions in the sidebar title bar (`MenuId.ViewTitle`) which render as buttons with icons:

```mermaid
graph LR
    NewChatBtn["New Chat Button (add icon)"]
    HistoryBtn["History Button (history icon)"]
    SettingsBtn["Settings Button (settings-gear icon)"]
    
    NewChatBtn --> NewChatAction["'void.cmdShiftL' (Ctrl+Shift+L)"]
    HistoryBtn --> HistoryAction["'void.historyAction'"]
    SettingsBtn --> SettingsAction["'void.settingsAction'"]

    HistoryAction -->|Calls| NewChatAction
```

### New Chat Button

- Acts identically to the Ctrl+Shift+L action (create new chat thread).
- Registered with a condition showing only for the Void sidebar view.
- Reports usage metrics as "Chat Navigation / Start New Chat".

### History Button

- Shows the chat history (past conversations).
- Maps to a command `'void.historyAction'`.
- Calls `'void.cmdShiftL'` internally to prompt a fresh chat thread.
- Protection logic prevents accidental clearing if current thread has no messages.

### Settings Button

- Toggles the settings pane open/close.
- Executes `VOID_TOGGLE_SETTINGS_ACTION_ID` command (`'workbench.action.toggleVoidSettings'`).

Sources: [src/vs/workbench/contrib/void/browser/sidebarActions.ts:209-252]()

---

## Thread List Actions: Duplicate and Delete

Within the sidebar's past thread list, each thread item displays duplicate and delete controls upon hover, enabling thread management.

### Interaction Flow

```mermaid
graph TB
    PastThreadsList["PastThreadsList Component"]
    ThreadItem["PastThreadElement"]
    HoverState["onMouseEnter/Leave"]
    DuplicateBtn["Duplicate Button"]
    TrashBtn["Trash/Delete Button"]
    ConfirmState["Delete Confirmation (X/Check icons)"]
    DeleteAction["IChatThreadService.deleteThread(threadId)"]
    DuplicateAction["IChatThreadService.duplicateThread(threadId)"]

    PastThreadsList --> ThreadItem
    ThreadItem --> HoverState
    HoverState --> DuplicateBtn
    HoverState --> TrashBtn
    TrashBtn --> ConfirmState
    ConfirmState --> DeleteAction
    DuplicateBtn --> DuplicateAction
```

### Duplicate Thread Button

- Displays a small 11px `Copy` icon.
- When clicked, invokes `duplicateThread(threadId)` on the `IChatThreadService`.
- Allows quick creation of an identical thread for branching the conversation.

### Delete Thread Button

- Displays a `Trash2` icon by default.
- Clicking the trash icon toggles a two-step confirmation UI:
  - Shows 'X' (cancel) and 'Check' (confirm) icons.
  - Confirming triggers thread deletion via `deleteThread(threadId)`.
  - cancelling restores the default trash icon state.
- Guards against accidental deletion.

### Additional Thread UI Features

- Displays the first user message truncated as the thread's label.
- Shows a tooltip with message counts.
- Displays last-modified dates in relative terms (Today, Yesterday, or MMM DD).
- Visual indicators for threads in running or waiting states.
- Allows switching threads by clicking on the thread row.
- Implements "Show N more/less" expansion for long thread lists.

Sources: [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarThreadSelector.tsx:16-278]()

---

## Service Integration and Key Interfaces

All sidebar keybindings and menu actions rely heavily on service objects accessed via VS Code's dependency injection system. These are passed through the `ServicesAccessor` interface in action handlers.

| Service Name            | Interface / Role                                   | Purpose in Sidebar Actions                                            |
|------------------------|--------------------------------------------------|---------------------------------------------------------------------|
| Chat Thread Service     | `IChatThreadService`                              | Manage threads, add/delete/duplicate staging selections, focus chat |
| Code Editor Service     | `ICodeEditorService`                              | Access active editor, get current selection and document info       |
| Views Service          | `IViewsService`                                   | Open/close sidebar containers                                        |
| Commands Service       | `ICommandService`                                 | Execute commands such as toggling settings                           |
| Metrics Service        | `IMetricsService`                                 | Capture telemetry events for analytics                               |
| Keybinding Service     | `IKeybindingService`                              | Lookup of keybinding labels for UI displays                         |

React-based sidebar components use the custom `useAccessor()` hook to retrieve these services similarly.

Example snippet from an action run method:

```typescript
async run(accessor: ServicesAccessor): Promise<void> {
  const chatThreadService = accessor.get(IChatThreadService);
  const editorService = accessor.get(ICodeEditorService);
  // use services...
}
```

Sources: [src/vs/workbench/contrib/void/browser/sidebarActions.ts:91-142](), [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:240-260]()

---

## Constants and Identifiers Reference

| Constant                     | Value/String                           | Usage                                                       |
|------------------------------|----------------------------------------|-------------------------------------------------------------|
| `VOID_OPEN_SIDEBAR_ACTION_ID` | `'void.sidebar.open'`                  | Command id to open sidebar and focus chat                   |
| `VOID_CTRL_L_ACTION_ID`       | `'void.cmdL'`                         | Ctrl+L add selection to chat                                |
| `VOID_CMD_SHIFT_L_ACTION_ID`  | `'void.cmdShiftL'`                    | Ctrl+Shift+L new chat thread                                |
| `VOID_TOGGLE_SETTINGS_ACTION_ID` | `'workbench.action.toggleVoidSettings'` | Toggle settings pane                                       |
| `VOID_VIEW_CONTAINER_ID`      | Sidebar container ID (defined in sidebarPane.ts) | Used with IViewsService to open sidebar             |
| `VOID_VIEW_ID`                | Sidebar view ID (defined in sidebarPane.ts)       | For menu item `when` clauses                               |
| `KeybindingWeight.VoidExtension` | Numeric weight constant             | Used to give Void keybindings precedence over defaults     |

These identifiers appear as keys throughout the action registration and invocation in `sidebarActions.ts`.

Sources: [src/vs/workbench/contrib/void/browser/sidebarActions.ts:17-21](), [src/vs/workbench/contrib/void/browser/actionIDs.ts:1-20](), [src/vs/workbench/contrib/void/browser/sidebarPane.ts:12-45]()

---

## Sidebar Actions and Keybindings: Code Entity Map

Below is a conceptual mermaid diagram bridging the domain concepts (user actions in the Natural Language Space) to the related code entities (classes, functions, constants).

```mermaid
graph TB
    subgraph "Natural Language Actions"
        NL_CtrlL["Press Ctrl+L to add selection to chat"]
        NL_CtrlShiftL["Press Ctrl+Shift+L to create new chat"]
        NL_NewChatBtn["Click New Chat button"]
        NL_HistoryBtn["Click History button"]
        NL_SettingsBtn["Click Settings gear button"]
        NL_DuplicateThread["Duplicate chat thread icon"]
        NL_DeleteThread["Delete chat thread icon"]
    end

    subgraph "Code Entities (sidebarActions.ts and related)"
        CA_registerAction2["registerAction2() calls\n(line 65, 79, 148, 209, 239)"]
        CA_CtrlLClass["class CmdLAction\n(line 79-143)"]
        CA_CtrlShiftLClass["class CmdShiftLAction\n(line 148-206)"]
        CA_roundRangeToLines["roundRangeToLines()\n(line 29-50)"]
        CA_openNewThread["IChatThreadService.openNewThread()"]
        CA_addNewStaging["IChatThreadService.addNewStagingSelection()"]
        CA_focusChat["IChatThreadService.focusCurrentChat()"]
        CA_duplicateThread["IChatThreadService.duplicateThread()"]
        CA_deleteThread["IChatThreadService.deleteThread()"]
        CA_sidebarViewID["VOID_VIEW_ID constant"]
        CA_actionIDs["Action ID Constants (actionIDs.ts)"]
    end

    NL_CtrlL --> CA_CtrlLClass
    NL_CtrlShiftL --> CA_CtrlShiftLClass
    NL_NewChatBtn --> CA_CtrlShiftLClass
    NL_HistoryBtn --> CA_registerAction2
    NL_SettingsBtn --> CA_registerAction2
    NL_DuplicateThread --> CA_duplicateThread
    NL_DeleteThread --> CA_deleteThread

    CA_CtrlLClass --> CA_roundRangeToLines
    CA_CtrlLClass --> CA_addNewStaging
    CA_CtrlLClass --> CA_focusChat
    CA_CtrlShiftLClass --> CA_openNewThread
    CA_CtrlShiftLClass --> CA_addNewStaging
```

Sources: [src/vs/workbench/contrib/void/browser/sidebarActions.ts:1-281](), [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarThreadSelector.tsx:16-278](), [src/vs/workbench/contrib/void/browser/actionIDs.ts:1-20]()

---

## Summary

This page detailed Void's sidebar keybindings and user actions:

- How **Ctrl+L** collects current editor selections or whole files into chat staging areas.
- How **Ctrl+Shift+L** creates new chat threads preserving user staging data.
- Menu button contributions and their mappings to commands.
- Thread management UI features for duplicating and deleting chat threads with confirmation flows.
- Service layer integration using VS Code's extensibility APIs.
- Core utility functions like `roundRangeToLines()` for selection processing.

Together, these actions unify Void's user experience, allowing fluid transition between code and AI-powered chat interactions within the sidebar.

---

# References and Sources

- `src/vs/workbench/contrib/void/browser/sidebarActions.ts:1-282`  
- `src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarThreadSelector.tsx:16-279`  
- `src/vs/workbench/contrib/void/browser/actionIDs.ts:1-20`  
- `src/vs/workbench/contrib/void/browser/sidebarPane.ts:12-45`  
- `src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:240-260`

---

# Page: Editor Watermark and Welcome Screen

# Editor Watermark and Welcome Screen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This document describes the Editor Watermark and Welcome Screen feature in Void, a fork of VS Code enhanced with AI-powered capabilities. This feature displays a custom welcome screen with Void branding and quick actions in empty editor groups. The content adapts dynamically based on the workbench state, offering contextual entry points such as workspace shortcuts when a folder is open, or welcome actions when no folder is open.

This page focuses on the implementation details located primarily in `editorGroupWatermark.ts` and relevant contributions in `miscWorkbenchContrib.ts`. For related UI and action details, see also [Sidebar Actions and Keybindings](#2.7) and [Settings and Model Selection](#2.2).

---

## System Overview

Void replaces the default VS Code empty editor watermark with a branded welcome screen shown inside empty editor groups. The screen displays the Void logo along with:

- When no workspace/folder is open: buttons for opening a folder, connecting via SSH, and a list of recent folders.
- When a workspace/folder is open: keybindings for core actions like "Chat" (Ctrl+L) and "Quick Edit" (Ctrl+K).

The welcome screen responds to configuration changes, theme switches, and dynamic keybinding updates.

### Roles and Responsibilities

| Aspect                 | Description                                                 |
|------------------------|-------------------------------------------------------------|
| Branding               | Renders Void logo in empty editor groups                    |
| Context Detection      | Reads workbench state to determine which UI to display     |
| Quick Actions          | Adds buttons/links for open folder, SSH, recent workspaces |
| Keyboard Shortcut Hints| Shows relevant keybindings for user guidance               |
| Theme Awareness        | Adapts logo styling based on color theme                    |
| Lifecycle Management   | Listens for events and disposes cleanly                     |

Sources: [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:1-342](), [src/vs/workbench/contrib/void/browser/miscWorkbenchContrib.ts:20-55]()

---

## Component Architecture

The core component is the `EditorGroupWatermark` class. It manages the DOM container for watermark content and responds to workspace state changes, keybinding updates, configuration updates, and theme changes.

```mermaid
graph TB
    subgraph "EditorGroupWatermark Class"
        Constructor["Constructor(container: HTMLElement)"]
        registerListeners["registerListeners()"]
        render["render()"]
        clear["clear()"]
        dispose["dispose()"]
    end

    subgraph "VS Code Services Injected"
        keybindingService["IKeybindingService"]
        contextService["IWorkspaceContextService"]
        configurationService["IConfigurationService"]
        themeService["IThemeService"]
        workspacesService["IWorkspacesService"]
        commandService["ICommandService"]
        hostService["IHostService"]
        labelService["ILabelService"]
        viewsService["IViewsService"]
    end

    subgraph "Internal State"
        workbenchState["workbenchState: WorkbenchState"]
        transientDisposables["transientDisposables: DisposableStore"]
        currentDisposables["currentDisposables: Set<IDisposable>"]
    end

    Constructor --> registerListeners
    Constructor --> render
    registerListeners --> configurationService
    registerListeners --> contextService
    render --> workbenchState
    render --> keybindingService
    render --> workspacesService
    render --> commandService
    clear --> transientDisposables
    dispose --> clear
    dispose --> currentDisposables
```

- The class extends `Disposable` for lifecycle management.
- `transientDisposables` track temporary listeners cleared every render.
- `currentDisposables` track keybinding label disposables to clean on render/dispose.
- The main entry point `render()` builds the UI based on `workbenchState` and keybindings.
- Listeners react to configuration, context, theme, and keybinding changes to trigger re-renders.

Sources: [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:84-131](), [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:332-341]()

---

## Workbench State Detection and Adaptation

The watermark adapts its rendering based on the workbench's current workspace state, retrieved via `contextService.getWorkbenchState()` which returns a `WorkbenchState` enum: `EMPTY`, `FOLDER`, or `WORKSPACE`.

```mermaid
graph LR
    workbenchStateCheck{{"contextService.getWorkbenchState()"}}
    emptyState["WorkbenchState.EMPTY"]
    nonEmptyState["WorkbenchState.FOLDER or WORKSPACE"]

    emptyUI["Empty Workspace UI:<br/>- Open Folder button<br/>- Open SSH button<br/>- Recent workspaces list"]
    folderUI["Workspace UI:<br/>- Chat (Ctrl+L) keybinding<br/>- Quick Edit (Ctrl+K) keybinding"]

    workbenchStateCheck -->|EMPTY| emptyState
    workbenchStateCheck -->|FOLDER or WORKSPACE| nonEmptyState
    emptyState --> emptyUI
    nonEmptyState --> folderUI
```

- When empty, the UI encourages opening a folder or remote connection and shows recent folders.
- When a folder/workspace is open, keybindings are shown for two main features.
- The system automatically re-renders when workbench state or relevant settings change.

Sources: [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:129-157]()

---

## Rendering Pipeline

The main `render()` method drives the entire painting process of the watermark:

```mermaid
graph TB
    Render["render()"]
    Clear["clear() - remove old DOM and disposables"]
    CreateContainers["Create main container elements: iconBox, recentsBox"]
    CheckWorkbenchState{"Is workbenchState EMPTY?"}

    RenderEmpty["Render Empty Workspace UI"]
    RenderWorkspace["Render Workspace UI"]

    CreateButtons["Create buttons: Open Folder, Open SSH"]
    FetchRecents["Fetch recent workspaces via workspacesService.getRecentlyOpened()"]
    RenderRecents["Display up to 5 recent folder workspaces"]

    CreateKeybindings["Create Keybinding Labels for Chat and Quick Edit"]
    RegisterKeybindingListener["Register listener for keybinding changes"]

    Render --> Clear
    Clear --> CreateContainers
    CreateContainers --> CheckWorkbenchState
    CheckWorkbenchState -->|Yes| RenderEmpty
    CheckWorkbenchState -->|No| RenderWorkspace

    RenderEmpty --> CreateButtons
    CreateButtons --> FetchRecents
    FetchRecents --> RenderRecents

    RenderWorkspace --> CreateKeybindings

    RenderEmpty --> RegisterKeybindingListener
    RenderWorkspace --> RegisterKeybindingListener
```

- It first clears the existing UI and disposables.
- Creates containers for logo and actionable items.
- Depending on state, renders either empty workspace UI or workspace UI.
- Registers listeners to update keybindings dynamically.

Sources: [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:161-330]()

---

## Empty Workspace UI Components

This state shows two main buttons and a list of recent workspaces.

### Open Folder and Open SSH Buttons

```mermaid
graph LR
    buttonContainer["Button container (flex column)"]
    openFolderButton["Open Folder Button (.void-openfolder-button)"]
    openSSHButton["Open SSH Button (.void-openssh-button)"]

    buttonContainer --> openFolderButton
    buttonContainer --> openSSHButton

    openFolderButton ---> handleOpenFolder["Executes OpenFileFolderAction.ID or OpenFolderAction.ID"]
    openSSHButton ---> handleOpenSSH["Opens remote explorer via viewsService.openViewContainer(REMOTE_EXPLORER_VIEWLET_ID)"]
```

- The Open Folder button triggers platform-specific commands to open folder picker.
- Open SSH button opens the remote explorer view for SSH connections.
- CSS classes define button styling consistent with Void branding.

Sources: [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:187-223](), [src/vs/workbench/contrib/void/browser/media/void.css:28-95]()

### Recent Workspaces List

```mermaid
graph TB
    getRecentlyOpened["workspacesService.getRecentlyOpened()"]
    filterFolders["Filter to folder type only (not workspaces)"]
    mapToLinkSpans["Map each entry to <span> with .void-link class"]
    clickHandler["On click: opens folder via hostService.openWindow(...)"]

    getRecentlyOpened --> filterFolders --> mapToLinkSpans --> clickHandler
```

- Retrieves recent workspaces asynchronously.
- Filters out non-folder entries.
- Displays max 5 entries with clickable folder names and parent paths.
- Ctrl/Cmd + click opens the folder in a new window.

Sources: [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:171-281]()

---

## Workspace UI Components (Folder/Workspace Open)

When a folder or workspace is open, the watermark displays keybindings to guide usage.

```mermaid
graph TB
    lookupChat["keybindingService.lookupKeybinding(VOID_CTRL_L_ACTION_ID)"]
    lookupQuickEdit["keybindingService.lookupKeybinding(VOID_CTRL_K_ACTION_ID)"]

    dlChat["<dl> for Chat"]
    dtChat["<dt>: 'Chat'"]
    ddChat["<dd>: KeybindingLabel showing shortcut"]

    dlQuickEdit["<dl> for Quick Edit"]
    dtQuickEdit["<dt>: 'Quick Edit'"]
    ddQuickEdit["<dd>: KeybindingLabel showing shortcut"]

    lookupChat --> dlChat
    dlChat --> dtChat
    dlChat --> ddChat

    lookupQuickEdit --> dlQuickEdit
    dlQuickEdit --> dtQuickEdit
    dlQuickEdit --> ddQuickEdit
```

- Utilizes `<dl>` lists with `<dt>` for label and `<dd>` for keybinding.
- `KeybindingLabel` renders dynamic keybinding for the user's platform.
- The two action IDs are `VOID_CTRL_L_ACTION_ID` for Chat and `VOID_CTRL_K_ACTION_ID` for Quick Edit.
- These labels update automatically when user changes keybindings.

Sources: [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:287-306](), [src/vs/workbench/contrib/void/browser/actionIDs.js:28-29]()

---

## Icon and Theme Integration

The Void logo is implemented as a DOM element with a background image `void_cube_noshadow.png`.

```mermaid
graph TB
    iconElement["elements.icon (.letterpress)"]

    getTheme["themeService.getColorTheme()"]
    isDark{"Is theme DARK or HIGH_CONTRAST_DARK?"}

    applyNoFilter["No CSS filter (show original colors)"]
    applyInvert["Apply CSS filter invert(1)"]
    applyOpacity["Set opacity 50% and max width 220px"]

    themeChangeListener["themeService.onDidColorThemeChange(updateTheme)"]

    iconElement --> getTheme
    getTheme --> isDark
    isDark -->|Yes| applyNoFilter
    isDark -->|No| applyInvert
    applyNoFilter & applyInvert --> applyOpacity

    themeChangeListener --> getTheme
```

- Dark themes show the logo image normally.
- Light themes invert colors to visually blend with light background.
- Opacity is set to 50% for subtle branding presence.
- Style updates automatically on theme changes.

Sources: [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:115-125](), [src/vs/workbench/browser/parts/editor/media/editorgroupview.css:53-77]()

---

## CSS Styling and Layout

### Core Watermark Layout

```mermaid
graph TB
    container[".editor-group-watermark"]
    letterpress[".letterpress (logo element)"]
    shortcuts[".shortcuts (container for keybinding/action lists)"]
    watermarkBox[".watermark-box (inline-table display)"]
    dlElements["<dl> elements (table-row)"]
    dtElements["<dt> (table-cell, right aligned)"]
    ddElements["<dd> (table-cell, left aligned)"]

    container --> letterpress
    container --> shortcuts
    shortcuts --> watermarkBox
    watermarkBox --> dlElements
    dlElements --> dtElements
    dlElements --> ddElements
```

| Selector                  | CSS Properties                                                     | Purpose                              |
|---------------------------|------------------------------------------------------------------|------------------------------------|
| `.editor-group-watermark` | `display:flex; flex-direction: column; align-items:center; justify-content:center; height:100%; max-width:290px;` | Centers content vertically/horizontally |
| `.letterpress`            | `aspect-ratio: 1/1; max-height: 100%; background-image: url(...)` | Void logo background image          |
| `.watermark-box`           | `display: inline-table; border-spacing: 11px 17px;`              | Contains `<dl>` as table rows       |
| `dl`                      | `display: table-row; opacity: 0.8;`                              | Each action + keybinding row        |
| `dt`                      | `display: table-cell; text-align: right; opacity: 0.6;`          | Label cell                         |
| `dd`                      | `display: table-cell; text-align: left;`                         | Keybinding cell                   |

Sources: [src/vs/workbench/browser/parts/editor/media/editorgroupview.css:32-112]()

### Button and Link Styles

| Element/Class                | Style Details                                           |
|-----------------------------|---------------------------------------------------------|
| `.void-openfolder-button`    | Background: #306dce, width: 124px, border-radius: 4px   |
| `.void-openssh-button`       | Background: #656565, width: 124px, border-radius: 4px   |
| `.void-openfolder-button:hover` | Background changes to #2563eb                            |
| `.void-openssh-button:hover` | Background changes to #474747                            |
| `.void-link`                 | Color: #3b82f6 (blue), cursor:pointer, opacity:0.8 hover|

Sources: [src/vs/workbench/contrib/void/browser/media/void.css:28-95]()

---

## Lifecycle and Disposal Management

The `EditorGroupWatermark` uses multiple disposable stores to manage listeners and UI elements cleanly.

```mermaid
graph TB
    ctor["Constructor<br/>Creates container DOM elements"]
    registerListeners["registerListeners()<br/>subscribe to config, workbench state, theme, keybindings"]
    configChange["Config change: workspace.tips.enabled"]
    workbenchChange["Workbench state change: folder open/close"]
    keybindingChange["Keybinding updates"]
    themeChange["Theme color change"]
    render["render(): Updates UI"]
    clear["clear(): clears DOM and disposables"]
    dispose["dispose(): cleans up all disposables"]

    ctor --> registerListeners
    registerListeners --> configChange
    registerListeners --> workbenchChange
    registerListeners --> keybindingChange
    registerListeners --> themeChange

    configChange --> render
    workbenchChange --> render
    keybindingChange --> render
    themeChange --> render

    render --> clear
    dispose --> clear
```

- Listeners trigger re-renders on state or config changes.
- `transientDisposables` only live for a single render cycle.
- `currentDisposables` store `KeybindingLabel` disposables between renders.
- The base `_register()` method manages permanent listeners cleared on dispose.

Sources: [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:86-90](), [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:332-341]()

---

## Integration with Editor Groups

Watermark is instantiated for each editor group container when empty.

```mermaid
graph LR
    editorGroupView["Editor Group View"]
    container["Empty Editor Group container (HTMLElement)"]
    watermarkInstance["EditorGroupWatermark instance"]

    isEmpty{"group.isEmpty()?"}
    showWatermark["Show watermark container"]
    hideWatermark["Hide watermark container (CSS display:none)"]

    editorGroupView --> container
    container --> watermarkInstance
    isEmpty -->|true| showWatermark
    isEmpty -->|false| hideWatermark
```

- The watermark container is only visible when the editor group has class `.empty`.
- CSS ensures it's hidden otherwise.
- Maximum width adjusts based on editor layout (single or multiple groups).
- Height adjusts for additional UI chrome or editor group headers.

Sources: [src/vs/workbench/browser/parts/editor/media/editorgroupview.css:42-50]()

---

## Color Registration

The watermark declares a custom color token `editorWatermark.foreground` to style the labels.

```typescript
registerColor(
  'editorWatermark.foreground',
  {
    dark: transparent(editorForeground, 0.6),
    light: transparent(editorForeground, 0.68),
    hcDark: editorForeground,
    hcLight: editorForeground
  },
  'Foreground color for the labels in the editor watermark.'
)
```

- Uses transparency to blend with editor foreground color.
- Adjusted opacity for light and dark themes.
- Sets full opacity for high contrast themes.

Sources: [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:344]()

---

## Summary

The Editor Watermark and Welcome Screen feature in Void presents an adaptive, branded UI inside empty editor groups comprising:

- The Void logo with theme-adaptive styling.
- Clear user calls-to-action when no workspace is open: open folder, SSH, recent folders.
- Keybinding guidance on core Void commands (Chat, Quick Edit) when a workspace is open.
- Responsive layout and dynamic reactivity via a well-managed lifecycle.
- Integration with VS Code’s services for workspace state, configuration, commands, keybindings, and theming.
- Clean unsecured resource management through multiple disposable stores.

Together, these components provide a smooth onboarding and ongoing contextual UI experience, gently encouraging users to leverage Void’s AI-powered editing features from their first blank editor.

---

# Additional Mermaid Diagram: Mapping Domain Names to Code Entities

```mermaid
graph LR
    "Editor Watermark and Welcome Screen" --> "EditorGroupWatermark (Class)"
    "EditorGroupWatermark" --> "render() (Method)"
    "EditorGroupWatermark" --> "registerListeners() (Method)"
    "VS Code Services" --> "IKeybindingService"
    "VS Code Services" --> "IWorkspaceContextService"
    "VS Code Services" --> "IConfigurationService"
    "EditorGroupWatermark" --> "IKeybindingService (Injected)"
    "EditorGroupWatermark" --> "contextService.getWorkbenchState()"
    "render()" --> "KeybindingLabel (Component)"
    "render()" --> "commandService.executeCommand()"
    "Open Folder Button" --> "OpenFileFolderAction.ID / OpenFolderAction.ID"
    "Open SSH Button" --> "viewsService.openViewContainer(REMOTE_EXPLORER_VIEWLET_ID)"
    "Keybinding Labels" --> "VOID_CTRL_L_ACTION_ID"
    "Keybinding Labels" --> "VOID_CTRL_K_ACTION_ID"
```

---

Sources:  
- [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:1-342]()  
- [src/vs/workbench/contrib/void/browser/miscWorkbenchContrib.ts:20-55]()  
- [src/vs/workbench/contrib/void/browser/actionIDs.js:28-29]()  
- [src/vs/workbench/browser/parts/editor/media/editorgroupview.css:32-112]()  
- [src/vs/workbench/contrib/void/browser/media/void.css:28-95]()  
- [src/vs/workbench/browser/parts/editor/editorGroupWatermark.ts:344]()

---

# Page: Core Services and Architecture

# Core Services and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslint-plugin-local/code-declare-service-brand.ts](.eslint-plugin-local/code-declare-service-brand.ts)
- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This page provides a deep dive into Void's core service layer architecture, explaining how essential functionality is implemented as singleton services. It outlines the service registration and dependency injection patterns, inter-service communication, state management, lifecycle, and the responsibilities of major services powering Void's AI-assisted code editing features.

Each key service is documented in dedicated child pages for detailed exploration. This page bridges the natural language feature spaces (chat, editing, tools) with the underlying code entities implementing them.

**Related pages:**
- For user-facing features built on these services, see [Core Features](#2)
- For detailed service implementations, see sub-pages [Chat Thread Service and Orchestration](#3.1) to [Settings Service and State Management](#3.8)
- For LLM provider integration, see [LLM Integration](#4)
- For VS Code integration patterns, see [VS Code Integration Patterns](#5.4)

---

## Service Architecture Overview

Void extends the VS Code dependency injection system to register and manage singleton services implementing core functionality. Services use a TypeScript interface and class pattern with identifiers created by `createDecorator<T>()` and registered as singletons for global injection.

### Service Registration Pattern

```mermaid
graph TB
    subgraph "Service Definition"
        Interface["IEditCodeService<br/>(Interface via createDecorator)"]
        Implementation["EditCodeService<br/>(Class implementing Interface)"]
        Registration["registerSingleton()<br/>(Registers service)"]
    end
    
    subgraph "Dependency Injection"
        Contribution["void.contribution.ts<br/>(Entry point)"]
        InstantiationService["VS Code IInstantiationService"]
        ServiceCollection["Service Collection"]
    end
    
    subgraph "Service Consumer"
        ReactComponent["React Component"]
        OtherService["Other Service"]
        Accessor["useAccessor() or @Inject"]
    end
    
    Interface --> Implementation
    Implementation --> Registration
    Registration --> ServiceCollection
    Contribution --> InstantiationService
    InstantiationService --> ServiceCollection
    
    Accessor --> InstantiationService
    ReactComponent --> Accessor
    OtherService --> Accessor
    
    InstantiationService --> Implementation
```

Services declare their interfaces with `_serviceBrand` for typing, implement logic in classes extending `Disposable` for lifecycle management, and register themselves for injection. Consumers obtain service instances in React components or other services.

**Sources:** [src/vs/workbench/contrib/void/browser/editCodeService.ts:157-245](), [src/vs/platform/instantiation/common/instantiation.ts]()

---

## Core Services Registry

The table below lists Void's primary services, their instantiation scope, and their main responsibilities. Each is covered in more depth in child pages:

| Service Interface | Implementation | Instantiation | Responsibility |
|-------------------|----------------|---------------|----------------|
| `IChatThreadService` | `ChatThreadService` | Eager | Manages chat conversations, LLM/tool orchestration, streaming, checkpoints |
| `IEditCodeService` | `EditCodeService` | Eager | Manages diff zones, streaming edits, undo/redo, Diff UI coordination |
| `IVoidSettingsService` | `VoidSettingsService` | Platform Singleton | Central management of settings, provider configs, model selections |
| `IToolsService` | `ToolsService` | Eager | Runs built-in tools, validation, terminal integration |
| `ITerminalToolService` | `TerminalToolService` | Eager | Terminal lifecycle and command execution |
| `ILLMMessageService` | `SendLLMMessageService` | Common | IPC proxy for main process LLM calls |
| `IConvertToLLMMessageService` | `ConvertToLLMMessageService` | Eager | Converts internal chat message formats to provider formats |
| `IMCPService` | `MCPService` | Common | MCP server management, tool discovery, RPC |
| `IVoidModelService` | `VoidModelService` | Platform Singleton | Manages text model references and disposal tracking |
| `IVoidCommandBarService` | `VoidCommandBarService` | Eager | Floating command bar for diff navigation |
| `IDirectoryStrService` | `DirectoryStrService` | Common | Builds directory context trees |
| `IMetricsService` | `MetricsService` | Delayed | Telemetry and usage analytics |
| `IRefreshModelService` | `RefreshModelService` | Delayed | Local model autodetection |
| `IAutocompleteService` | `AutocompleteService` | Delayed | Caching, debouncing, and FIM-based autocomplete |

**Sources:** [src/vs/workbench/contrib/void/browser/void.contribution.ts](), [src/vs/platform/instantiation/common/extensions.ts]()

---

## Core Service Dependency Graph

The graph below shows core Void services and their dependencies, illustrating the layered architecture from orchestration through message processing to state and VS Code native services:

```mermaid
graph TB
    subgraph "Orchestration Layer"
        CTS["ChatThreadService (IChatThreadService)"]
        ECS["EditCodeService (IEditCodeService)"]
    end
    
    subgraph "Execution Layer"
        Tools["ToolsService (IToolsService)"]
        Terminal["TerminalToolService (ITerminalToolService)"]
        MCP["MCPService (IMCPService)"]
    end
    
    subgraph "Message Processing"
        ConvertLLM["ConvertToLLMMessageService (IConvertToLLMMessageService)"]
        LLMProxy["SendLLMMessageService (ILLMMessageService)"]
    end
    
    subgraph "State Management"
        Settings["VoidSettingsService (IVoidSettingsService)"]
        ModelSvc["VoidModelService (IVoidModelService)"]
        DirStrSvc["DirectoryStrService (IDirectoryStrService)"]
    end
    
    subgraph "VS Code Services"
        CodeEditor["ICodeEditorService"]
        Model["IModelService"]
        FileSvc["IFileService"]
        TerminalSvc["ITerminalService"]
        Storage["IStorageService"]
        Search["ISearchService"]
    end
    
    CTS --> ConvertLLM
    CTS --> LLMProxy
    CTS --> Tools
    CTS --> ECS
    CTS --> Settings
    CTS --> DirStrSvc
    
    ECS --> CodeEditor
    ECS --> Model
    ECS --> ModelSvc
    ECS --> ConvertLLM
    
    Tools --> Terminal
    Tools --> ECS
    Tools --> FileSvc
    Tools --> Search
    Tools --> DirStrSvc
    
    Terminal --> TerminalSvc
    
    ConvertLLM --> Settings
    ConvertLLM --> DirStrSvc
    ConvertLLM --> Terminal
    ConvertLLM --> MCP
    
    Settings --> Storage
    ModelSvc --> Model
```

**Sources:** [src/vs/workbench/contrib/void/browser/chatThreadService.ts:315-330](), [src/vs/workbench/contrib/void/browser/editCodeService.ts:183-199](), [src/vs/workbench/contrib/void/browser/toolsService.ts:144-156]()

---

## Mapping Natural Language Spaces to Code Entities

The next two diagrams map key user-facing concepts to specific code entities, bridging the gap from natural language feature domains (Chat, Edit, Tools) to the core services providing these features.

### 1. Chat Thread Space → ChatThreadService and LLM Services

```mermaid
graph TB
    UserChat["\"User Messages: addUserMessageAndStreamResponse()\""]
    AssistantResp["\"Assistant Responses\""]
    ToolCalls["\"Tool Calls / Approvals\""]
    
    ChatThread["ChatThreadService<br/>(src/vs/workbench/contrib/void/browser/chatThreadService.ts)"]
    ConvertLLM["ConvertToLLMMessageService<br/>(convertToLLMMessageService.ts)"]
    LLMMsgService["SendLLMMessageService (IPC Proxy)<br/>(sendLLMMessageService.ts)"]
    ToolsSvc["ToolsService<br/>(toolsService.ts)"]
    
    UserChat --> ChatThread
    AssistantResp --> ChatThread
    ToolCalls --> ChatThread

    ChatThread --> ConvertLLM
    ChatThread --> LLMMsgService
    ChatThread --> ToolsSvc
```

- The `IChatThreadService` is the orchestration hub for managing conversations, streaming LLM responses, handling tool execution loops, and maintaining persistent state.
- It calls into `IConvertToLLMMessageService` to format chat messages per provider.
- IPC-based `ILLMMessageService` sends messages to the main process LLM handler.
- Tools invoked via `IToolsService` provide actions like file editing, terminal interaction, or MCP tools.

**Sources:** [src/vs/workbench/contrib/void/browser/chatThreadService.ts:230-294](), [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts](), [src/vs/workbench/contrib/void/common/sendLLMMessageService.ts](), [src/vs/workbench/contrib/void/browser/toolsService.ts]()

---

### 2. Edit Code Space → EditCodeService and Command Bar

```mermaid
graph TB
    EditUserRequest["\"Streaming edit requests\""]
    DiffZones["\"Diff zones and visual blocks\""]
    UndoRedo["\"Undo/Redo file snapshots\""]
    
    EditCode["EditCodeService<br/>(editCodeService.ts)"]
    VoidCmdBar["VoidCommandBarService<br/>(voidCommandBarService.ts)"]
    ModelSvc["VoidModelService<br/>(voidModelService.ts)"]
    
    VSCodeEditor["ICodeEditorService<br/>(VS Code API)"]
    VSCodeModel["IModelService<br/>(VS Code API)"]
    
    EditUserRequest --> EditCode
    DiffZones --> EditCode
    UndoRedo --> EditCode
    
    EditCode --> VoidCmdBar
    EditCode --> ModelSvc
    EditCode --> VSCodeEditor
    EditCode --> VSCodeModel
```

- `IEditCodeService` manages code changes with line-level diffing, streaming code modifications, and cursor tracking.
- It interacts with `IVoidModelService` to handle stable references to editor models.
- Collaborates with `IVoidCommandBarService` to provide UI for navigating and accepting/rejecting diffs.
- Relies on VS Code’s native editor and model services for text manipulation.

**Sources:** [src/vs/workbench/contrib/void/browser/editCodeService.ts](), [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts](), [src/vs/workbench/contrib/void/browser/voidModelService.ts]()

---

## Service Communication Patterns

Void services use these main communication patterns:

1. **Direct Method Calls:** Synchronous/asynchronous calls on injected service instances for coordinated logic sequences.

2. **Event Emitters:** Services expose VS Code-style `Emitter` events for reactive inter-service or UI updates.

3. **IPC Proxy Channels:** Renderer services acting as clients proxy calls to main process services over IPC for privileged or long-running operations (e.g. LLM APIs).

Example of IPC proxy pattern for LLM messages:

```typescript
export class SendLLMMessageService implements ILLMMessageService {
    private readonly proxy: ILLMMessageService;

    constructor(@IMainProcessService mainProcessService: IMainProcessService) {
        this.proxy = ProxyChannel.toService<ILLMMessageService>(
            mainProcessService.getChannel('llmMessage')
        );
    }

    sendLLMMessage(params: ServiceSendLLMMessageParams): void {
        return this.proxy.sendLLMMessage(params);
    }
}
```

**Sources:** [src/vs/workbench/contrib/void/common/sendLLMMessageService.ts](), [src/vs/workbench/contrib/void/browser/chatThreadService.ts:678-682](), [src/vs/workbench/contrib/void/browser/editCodeService.ts:173-176]()

---

## Service Lifecycle and State Management

Services follow VS Code’s `Disposable` pattern, automatically cleaning up event listeners, timers, and resources when disposed.

### Example: Disposable Registration in EditCodeService

```typescript
class EditCodeService extends Disposable implements IEditCodeService {
    constructor(/* injected deps */) {
        super();
        this._register(
            model.onDidChangeContent(e => { this._onUserChangeContent(uri, e); })
        );
        this._register(
            this._codeEditorService.onCodeEditorAdd(editor => this.initializeEditor(editor))
        );
    }
}
```

Key service state is stored in-memory, with persistence as needed via `IStorageService`. For example:

- **ChatThreadService:** stores chat threads and streaming states, persists in storage.
- **EditCodeService:** manages mappings of diff zones and diff objects by URI and ID.
- **VoidSettingsService:** maintains settings state with encrypted storage per provider.

These state objects emit change events consumed by UI layers to update displays.

**Sources:** [src/vs/workbench/contrib/void/browser/editCodeService.ts:203-244](), [src/vs/workbench/contrib/void/browser/chatThreadService.ts:151-206](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts]()

---

## Service Initialization Flow

The following diagram illustrates the initialization order of core services during startup:

```mermaid
graph TB
    Start["Workbench Startup"]
    
    subgraph "Phase 1: Platform Singletons"
        VoidSettings["VoidSettingsService"]
        VoidModels["VoidModelService"]
        IStorage["IStorageService"]
    end
    
    subgraph "Phase 2: Common Services"
        LLMMsg["SendLLMMessageService"]
        MCP["MCPService"]
        DirStr["DirectoryStrService"]
    end
    
    subgraph "Phase 3: Eager Services"
        ChatThread["ChatThreadService"]
        EditCode["EditCodeService"]
        Tools["ToolsService"]
        Terminal["TerminalToolService"]
        ConvertLLM["ConvertToLLMMessageService"]
        CmdBar["VoidCommandBarService"]
    end
    
    subgraph "Phase 4: Delayed Services"
        Metrics["MetricsService"]
        RefreshModels["RefreshModelService"]
        Autocomplete["AutocompleteService"]
    end
    
    subgraph "Phase 5: UI Mount"
        Sidebar["Sidebar View"]
        SettingsEditor["Settings Pane"]
    end
    
    Start --> IStorage
    IStorage --> VoidSettings
    IStorage --> VoidModels
    
    VoidSettings --> LLMMsg
    VoidSettings --> MCP
    VoidModels --> DirStr
    
    LLMMsg --> ChatThread
    MCP --> ConvertLLM
    DirStr --> Tools
    
    ChatThread --> Terminal
    Tools --> EditCode
    EditCode --> CmdBar
    
    CmdBar --> Metrics
    Metrics -.-> RefreshModels
    RefreshModels -.-> Autocomplete
    
    Autocomplete --> Sidebar
    Sidebar --> SettingsEditor
```

This phased startup ensures platform-level services and storage are ready before dependent messaging, chat, and editing services initialize. UI components mount only after core services are active.

**Sources:** [src/vs/workbench/contrib/void/browser/void.contribution.ts](), [src/vs/platform/instantiation/common/extensions.ts]()

---

## Summary

Void's core services form a layered and well-structured system supported by VS Code's dependency injection and eventing patterns. The orchestration layer coordinates AI-powered chat and tools, the edit layer manages code diffs and streaming, and underlying message services handle LLM communication with platform abstraction. This framework enables Void to deliver seamless, streaming AI-enhanced code assistance integrated tightly with VS Code.

For detailed breakdowns of each core service and their implementation, please refer to the dedicated child pages:

- [Chat Thread Service and Orchestration](#3.1)
- [Edit Code Service and Diff Management](#3.2)
- [LLM Message Service and Provider Abstraction](#3.3)
- [Tools Service and Terminal Integration](#3.4)
- [Autocomplete Service](#3.5)
- [Model Context Protocol (MCP) Service](#3.6)
- [Update Service and Release Management](#3.7)
- [Settings Service and State Management](#3.8)

---

**Sources:**  
[src/vs/workbench/contrib/void/browser/editCodeService.ts](),  
[src/vs/workbench/contrib/void/browser/chatThreadService.ts](),  
[src/vs/workbench/contrib/void/browser/toolsService.ts](),  
[src/vs/workbench/contrib/void/browser/void.contribution.ts](),  
[src/vs/workbench/contrib/void/common/sendLLMMessageService.ts](),  
[src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts](),  
[src/vs/workbench/contrib/void/browser/voidSettingsService.ts](),  
[src/vs/workbench/contrib/void/browser/terminalToolService.ts](),  
[src/vs/platform/instantiation/common/instantiation.ts](),  
[src/vs/platform/instantiation/common/extensions.ts]()

---

# Page: Chat Thread Service and Orchestration

# Chat Thread Service and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

`IChatThreadService` is the core service that manages conversations (chat threads) within Void. It orchestrates the entire chat experience by:

- Managing multiple conversation threads and their message histories.
- Coordinating calls to Large Language Models (LLMs) through IPC.
- Executing built-in and external tools based on LLM output.
- Maintaining checkpoints capturing file snapshots for undo/redo and state restoration.
- Persisting thread state and messages via the `IStorageService`.
- Managing streaming states and interruption/abort mechanics during LLM interactions and tool executions.

The main implementation is the `ChatThreadService` class found in `src/vs/workbench/contrib/void/browser/chatThreadService.ts` [lines 297-1293](). It exposes a rich public API as defined by the `IChatThreadService` interface to allow UI and other components to interact with conversation threads and message flows.

**Related pages:**

- Sidebar chat UI and thread management ([Sidebar Chat and Thread Management](#2.1))
- Tools and terminal integration ([Tools Service and Terminal Integration](#3.4))
- LLM message sending and provider abstraction ([LLM Message Service and Provider Abstraction](#3.3))
- Message format conversion ([Message Format Conversion](#4.5))

---

## Core Data Structures

### Thread State Model

Conversations are modeled as threads contained in an overarching application state structure:

```mermaid
graph TB
    ThreadsState["ThreadsState"]
    ThreadsState --> allThreads["allThreads: Map<string, ChatThread>"]
    ThreadsState --> currentThreadId["currentThreadId: string"]
    
    allThreads --> Thread["ChatThread"]
    Thread --> id["id: string"]
    Thread --> createdAt["createdAt: ISO string"]
    Thread --> lastModified["lastModified: ISO string"]
    Thread --> messages["messages: ChatMessage[]"]
    Thread --> filesWithUserChanges["filesWithUserChanges: Set<string>"]
    Thread --> state["state: ThreadState"]
    
    state --> currCheckpointIdx["currCheckpointIdx: number | null"]
    state --> stagingSelections["stagingSelections: StagingSelectionItem[]"]
    state --> focusedMessageIdx["focusedMessageIdx: number | undefined"]
    state --> linksOfMessageIdx["linksOfMessageIdx: Map<number, CodespanLocationLink>"]
    state --> mountedInfo["mountedInfo: WhenMounted Promise"]
```

Each `ChatThread` stores metadata, a message array, sets of files modified by the user, and a mutable `state` object for UI-related information such as the currently focused message, staging selections (for code/files to include with messages), codespan links for symbol navigation, and a mounting promise that tracks UI readiness.

Threads are instantiated via `newThreadObject()` which generates a UUID and timestamps the creation and last modification [src/vs/workbench/contrib/void/browser/chatThreadService.ts:208-223]().

**Sources:** [chatThreadService.ts:114-144](), [chatThreadService.ts:208-223]()

### Message Types

The conversation messages are represented by the discriminated union type `ChatMessage` with the following variants:

| Message Type            | Role        | Key Fields                      | Description                                   |
|------------------------|-------------|--------------------------------|-----------------------------------------------|
| `user` Message         | `'user'`    | `content`, `displayContent`, `selections` | User prompt input                             |
| `assistant` Message    | `'assistant'` | `displayContent`, `reasoning`, `anthropicReasoning` | LLM-generated response, possibly with reasoning info |
| `tool` Message         | `'tool'`    | `type` (e.g. `tool_request`, `running_now`), `name`, `params`, `result`, `id`, `rawParams` | Execution lifecycle of a tool, progressing through validation, approval, running, success, error, or cancellation |
| `checkpoint` Entry     | `'checkpoint'` | `type` (`user_edit` or `tool_edit`), `voidFileSnapshotOfURI`, and `userModifications` | File snapshots to allow restoration of workspace state |
| `interrupted_streaming_tool` | `'interrupted_streaming_tool'` | `name`, `mcpServerName` | Marker message when tool execution was aborted |

Tool message states transition through a state machine reflecting the execution lifecycle:

```mermaid
graph LR
    Start["LLM outputs tool call"] --> Validate["Validate params"]
    Validate -->|Invalid| InvalidParams["type: 'invalid_params'"]
    Validate -->|Valid| CheckApproval{"Require approval?"}
    CheckApproval -->|Yes| ToolRequest["type: 'tool_request'"]
    CheckApproval -->|No| RunningNow["type: 'running_now'"]
    ToolRequest -->|User approves| RunningNow
    ToolRequest -->|User rejects| Rejected["type: 'rejected'"]
    RunningNow -->|Success| Success["type: 'success'"]
    RunningNow -->|Error| ToolError["type: 'tool_error'"]
    RunningNow -->|User cancels| Rejected
```

This lifecycle is encoded in `ToolMessage<T>` [src/vs/workbench/contrib/void/common/chatThreadServiceTypes.ts:11-28]().

**Sources:** [chatThreadServiceTypes.ts:11-69]()

---

## Thread Lifecycle Management

### Creating and Switching Threads

Threads can be created and switched via these key methods:

- `openNewThread()` creates a new thread with fresh ID and timestamps and makes it current.
- `switchToThread(threadId)` sets the current active thread and handles transient streaming state resets.

The creation and switching flow:

```mermaid
sequenceDiagram
    participant User
    participant Service as ChatThreadService
    participant Storage as IStorageService
    participant UI as ReactUI

    User->>Service: openNewThread()
    Service->>Service: newThreadObject() generates UUID and timestamps
    Service->>Service: _setState() updates allThreads + currentThreadId
    Service->>Storage: _storeAllThreads(allThreads)
    Service->>UI: _onDidChangeCurrentThread.fire()
    
    User->>Service: switchToThread(threadId)
    Service->>Service: _setState({currentThreadId: threadId})
    Service->>Service: Handle last message streaming state:
     - Switch to 'awaiting_user' if tool_request
     - Mark 'rejected' if running_now tool (handles restart scenario)
    Service->>Service: Create new mountedInfo promise
    Service->>UI: _onDidChangeCurrentThread.fire()
```

`switchToThread` also resets streaming state according to the last message to ensure consistent UI state [chatThreadService.ts:427-479](), [chatThreadService.ts:461-476]().

**Sources:** [chatThreadService.ts:208-223](), [chatThreadService.ts:241](), [chatThreadService.ts:427-479](), [chatThreadService.ts:461-476]()

### Persistence and Restoration

Thread data is persisted in `IStorageService` under the key `THREAD_STORAGE_KEY` [storageKeys.ts:33](). Since threads contain URIs, the service handles custom serialization/deserialization logic converting URIs to/from JSON:

```typescript
JSON.parse(threadsStr, (key, value) => {
    if (value && typeof value === 'object' && value.$mid === 1) {
        return URI.from(value); // Deserialize URI
    }
    return value;
});
```

The service methods `_readAllThreads()` and `_storeAllThreads()` handle reading from and writing to storage respectively [chatThreadService.ts:405-423]().

This persistent storage ensures conversations survive restarts and are restored on activation.

**Sources:** [chatThreadService.ts:396-423](), [storageKeys.ts]()

---

## Message Flow and Orchestration

### From User Input to LLM Response and Tool Execution

The core operation feeding user input to the LLM and processing responses is initiated by these entry points:

| Method                              | Purpose                          |
|-----------------------------------|---------------------------------|
| `addUserMessageAndStreamResponse` | Handle new user messages and start streaming response |
| `editUserMessageAndStreamResponse`| Handle edits to existing messages |

A high-level message flow diagram illustrates the orchestration:

```mermaid
graph TB
    UserInput["addUserMessageAndStreamResponse()"]
    AddCheckpoint["_addUserCheckpoint()"]
    AddUserMsg["_addMessageToThread()"]
    WrapRunAgent["_wrapRunAgentToNotify()"]
    RunAgent["_runChatAgent()"]
    PrepareMessages["_convertToLLMMessagesService.prepareLLMChatMessages()"]
    SetStreamState["_setStreamState('idle')"]
    SendToLLM["_llmMessageService.sendLLMMessage()"]
    StreamingText["onText callback updates stream state"]
    DetectToolCall["Parse response for tool call"]

    ToolCallBranch{"toolCall present?"}
    NoTool["Add assistant message; Add checkpoint; Exit loop"]
    YesTool["_runToolCall()"]
    ToolLoop["Loop back with tool result"]

    UserInput --> AddCheckpoint --> AddUserMsg --> WrapRunAgent --> RunAgent
    RunAgent --> SetStreamState --> PrepareMessages --> SendToLLM
    SendToLLM --> StreamingText --> DetectToolCall --> ToolCallBranch
    ToolCallBranch -->|No| NoTool
    ToolCallBranch -->|Yes| YesTool --> ToolLoop --> PrepareMessages
```

This flow demonstrates how newly added user messages trigger the agent loop allowing LLM calls and tool executions iteratively until completion.

**Services involved:**

- `IConvertToLLMMessageService` for converting internal messages to provider-specific formats.
- `ILLMMessageService` for IPC-based communication with the LLM process.
- `IToolsService` and `IMCPService` for executing built-in and MCP tools.

**Sources:** [chatThreadService.ts:856-914](), [chatThreadService.ts:732-850](), [chatThreadService.ts:605-727]()

---

## Streaming State Management

### Tracking Execution State

Aside from the persistent thread message state, a separate transient streaming state maintains ongoing activity info for each thread, captured by the `ThreadStreamState` type:

```typescript
type ThreadStreamState = {
    [threadId: string]: {
        isRunning: 'LLM';
        llmInfo: {
            displayContentSoFar: string;
            reasoningSoFar: string;
            toolCallSoFar: RawToolCallObj | null;
        };
        interrupt: Promise<() => void>;
    } | {
        isRunning: 'tool';
        toolInfo: {
            toolName: ToolName;
            toolParams: ToolCallParams<ToolName>;
            id: string;
            content: string;
            rawParams: RawToolParamsObj;
            mcpServerName?: string;
        };
        interrupt: Promise<() => void>;
    } | {
        isRunning: 'awaiting_user';
    } | {
        isRunning: 'idle';
        interrupt: 'not_needed' | Promise<() => void>;
    } | {
        isRunning: undefined;
        error?: { message: string, fullError: Error | null };
    }
}
```

This state includes:

- **LLM streaming** info, partial text, reasoning, and partial tool calls while streamed.
- **Tool execution** info, accumulating tool output during execution.
- **Awaiting user** flag indicates the system is paused awaiting tool approval.
- **Idle** state denotes pauses between LLM-tool iterations.
- **Error** state captures terminal failures.

The service updates this state with `_setStreamState(threadId, newState)` which triggers events to notify the UI.

**Sources:** [chatThreadService.ts:163-206](), [chatThreadService.ts:482-485]()

### State Transitions

The state machine governing transitions during chat interactions:

```mermaid
stateDiagram-v2
    [*] --> Idle_Ready: Thread created
    
    Idle_Ready --> PreparingLLM: User submits message
    PreparingLLM --> StreamingLLM: Start LLM call
    
    StreamingLLM --> Idle_Ready: LLM completes with no tool call
    StreamingLLM --> ValidatingToolCall: Tool call detected
    
    ValidatingToolCall --> AwaitingApproval: Requires user approval
    ValidatingToolCall --> ToolRunning: Auto-approved
    
    AwaitingApproval --> ToolRunning: User approves
    AwaitingApproval --> Idle_Ready: User rejects
    
    ToolRunning --> PreparingLLM: Tool completes successfully
    ToolRunning --> Idle_Ready: Tool errors or rejected
    
    PreparingLLM --> StreamingLLM: Continue with tool result
    
    StreamingLLM --> [*]: User aborts
    ToolRunning --> [*]: User aborts
    AwaitingApproval --> [*]: User aborts
```

**Sources:** [chatThreadService.ts:557-590](), [chatThreadService.ts:482-485]()

---

## Tool Execution Loop

### Agent Loop Logic

The heart of the orchestration is `_runChatAgent()` which repeatedly sends messages, handles LLM responses, detects tool calls, and executes tools until completion or user interruption:

```mermaid
graph TB
    StartLoop["Start _runChatAgent() loop"]
    CheckSend{"Send another message?"}
    PrepareLLM["Prepare LLM messages"]
    SetIdle["Set stream state: 'idle'"]
    RetryLoop["Retry loop (max 3 attempts)"]
    SendLLM["Send message to LLM"]
    ProcessResp["Process LLM response"]
    ResponseType{"Response type?"}

    TextResponse["Add assistant message; Add checkpoint; Exit"]
    ToolCallDetected["Process tool call"]

    ParamValidation["Validate tool params"]
    ParamsValid{"Params valid?"}
    AddInvalidMsg["Add invalid_params; Continue loop"]

    CheckEditTool{"Is 'edit_file' or 'rewrite_file'?"}
    AddEditCheckpoint["Add tool_edit checkpoint"]

    CheckApproval["Tool needs approval?"]
    AutoApproveCheck["AutoApprove enabled?"]
    AddRequest["Add tool_request message; Pause awaiting user"]
    ExecuteTool["Execute tool"]

    InterruptCheck["User interrupted?"]
    InterruptHandled["Add interrupted message; Exit loop"]

    ToolResult{"Tool result?"}
    SuccessMsg["Add success message; Continue loop"]
    ErrorMsg["Add error message; Continue loop"]
    RejectedMsg["Add rejected message; Continue loop"]

    StartLoop --> CheckSend
    CheckSend -->|Yes| PrepareLLM
    CheckSend -->|No| TextResponse

    PrepareLLM --> SetIdle --> RetryLoop
    RetryLoop --> SendLLM --> ProcessResp
    ProcessResp --> ResponseType
    ResponseType -->|Text| TextResponse
    ResponseType -->|Tool call| ToolCallDetected

    ToolCallDetected --> ParamValidation
    ParamValidation --> ParamsValid
    ParamsValid -->|No| AddInvalidMsg
    AddInvalidMsg --> CheckSend
    ParamsValid -->|Yes| CheckEditTool

    CheckEditTool -->|Yes| AddEditCheckpoint --> CheckApproval
    CheckEditTool -->|No| CheckApproval
    CheckApproval -->|No| ExecuteTool
    CheckApproval -->|Yes| AutoApproveCheck
    AutoApproveCheck -->|Yes| ExecuteTool
    AutoApproveCheck -->|No| AddRequest

    ExecuteTool --> InterruptCheck
    InterruptCheck -->|Yes| InterruptHandled
    InterruptCheck -->|No| ToolResult

    ToolResult -->|Success| SuccessMsg
    ToolResult -->|Error| ErrorMsg
    ToolResult -->|Rejected| RejectedMsg

    SuccessMsg --> CheckSend
    ErrorMsg --> CheckSend
    RejectedMsg --> CheckSend
```

Key implementations:

- Retries up to 3 times on transient LLM errors with backoff delays.
- Before tool execution via `_runToolCall()`, validates parameters using `IToolsService.validateParams`.
- Adds checkpoints on file edit tool calls.
- Checks tool approval requirements and auto-approval settings.
- Executes tools with `_toolsService.callTool()` or `_mcpService.callMCPTool()`.
- Handles interruptions via `interrupt` promises that abort current execution.
- Updates thread messages reflecting tool execution lifecycle.

**Sources:** [chatThreadService.ts:45-46](), [chatThreadService.ts:732-850](), [chatThreadService.ts:605-727]()

### Tool Call Execution

The `_runToolCall()` method handles a single tool call life cycle:

| Phase         | Details                                                                                                     | Location                         |
|---------------|-------------------------------------------------------------------------------------------------------------|---------------------------------|
| Validation    | Calls `IToolsService.validateParams[toolName]` and bails with `invalid_params` message if errors.          | [chatThreadService.ts:622-637]() |
| Checkpoint    | If tool edits files (`edit_file` or `rewrite_file`), adds a `tool_edit` checkpoint capturing prior state.  | [chatThreadService.ts:639-640]() |
| Approval      | Checks `approvalTypeOfBuiltinToolName` and user settings. Pauses if manual approval needed.                 | [chatThreadService.ts:644-652]() |
| Execution    | Calls tool execution method, either built-in or MCP.                                                        | [chatThreadService.ts:677-696]() |
| Stringify     | Converts result to string for chat display.                                                                 | [chatThreadService.ts:710-722]() |
| Update       | Adds final tool message to thread and updates stream state accordingly.                                      | [chatThreadService.ts:725]() |

This method coordinates the validation, approval, execution, and messaging related to tool calls within the chat flow.

**Sources:** [chatThreadService.ts:605-727]()

---

## Checkpoint System

### File Snapshots for Time Travel

The checkpoint system stores complete file snapshots mapped by file path. The `CheckpointEntry` messages store:

| Property                  | Description                                   |
|---------------------------|-----------------------------------------------|
| `role` ('checkpoint')     | Message discriminator                         |
| `type` (`user_edit`/`tool_edit`) | Checkpoint category (manual user edit or tool-generated edit) |
| `voidFileSnapshotOfURI`   | Pre-edit snapshot of file contents and diffs |
| `userModifications`       | Updated snapshot after user manual changes   |

Checkpoints are created in two key places:

- `_addUserCheckpoint()` before and after user message submission to snapshot the workspace [chatThreadService.ts:1024-1079]()
- `_addToolEditCheckpoint()` before tool executions that modify files [chatThreadService.ts:1081-1119]()

The `VoidFileSnapshot` type captures full text, diffs, cursor zones, and streaming state — facilitating perfect restoration of editor state, including accept/reject diff areas [editCodeServiceTypes.ts]().

**Sources:** [chatThreadServiceTypes.ts:38-46](), [chatThreadService.ts:1024-1119]()

### Maintaining Checkpoint Invariant

A critical program invariant is that every user message is preceded by a `user_edit` checkpoint and every LLM-triggered file edit tool call is preceded by a `tool_edit` checkpoint. This invariant enables:

- Jumping back in conversation history at any point and restoring the exact workspace state.
- Auditing how files evolved based on chat messages and tool calls.

Example structure in conversation history:

```
[Checkpoint: user_edit]  <-- Initial empty workspace
User: "Create a React component"
[Checkpoint: user_edit]  <-- Pre-LLM response state
Assistant: "Created component files..."
[Checkpoint: tool_edit]  <-- Before 'create_file_or_folder' tool call
Tool: create_file_or_folder (files)
[Checkpoint: tool_edit]  <-- Before 'rewrite_file' tool call
Tool: rewrite_file (Component.tsx)
[Checkpoint: user_edit]  <-- After LLM completes
User: "Add a title prop"
...
```

This invariant is enforced by explicit calls to checkpoint creation at message and tool execution points.

**Sources:** [chatThreadService.ts:76-95](), [chatThreadService.ts:1024-1119]()

### Jumping to Checkpoints

The `jumpToCheckpointBeforeMessageIdx()` enables restoring the workspace state to any checkpoint preceding a message index:

```typescript
jumpToCheckpointBeforeMessageIdx(opts: {
    threadId: string;
    messageIdx: number;
    jumpToUserModified: boolean;
}): void
```

Execution flow:

1. Finds the last checkpoint at or before `messageIdx`.
2. Selects file snapshots:
   - `voidFileSnapshotOfURI` for original snapshot (if `jumpToUserModified === false`)
   - `userModifications.voidFileSnapshotOfURI` for user-modified snapshot (if `true`)
3. Calls `_editCodeService.restoreVoidFileSnapshot` per file to restore exact editor state.
4. Sets `currCheckpointIdx` in thread state.

This permits toggling between exact pre-edit and post-edit file states along the timeline.

**Sources:** [chatThreadService.ts:1121-1156]()

---

## Integration Points

### Service Dependencies

`ChatThreadService` depends on multiple interfaces to modularize concerns:

```mermaid
graph TB
    ChatThreadService["ChatThreadService (chatThreadService.ts)"]
    
    Storage["IStorageService\n(Persists thread data)"]
    LLMService["ILLMMessageService\n(Sends messages to LLM)"]
    ConvertService["IConvertToLLMMessageService\n(Formats messages)"]
    ToolsService["IToolsService\n(Validates & runs built-in tools)"]
    EditCodeService["IEditCodeService\n(Manages diffs & file snapshots)"]
    SettingsService["IVoidSettingsService\n(Stores model/provider settings)"]
    MCPService["IMCPService\n(Handles MCP tool execution)"]
    MetricsService["IMetricsService\n(Captures metrics/logs)"]
    NotificationService["INotificationService\n(Displays errors & notifications)"]
    
    ChatThreadService --> Storage
    ChatThreadService --> LLMService
    ChatThreadService --> ConvertService
    ChatThreadService --> ToolsService
    ChatThreadService --> EditCodeService
    ChatThreadService --> SettingsService
    ChatThreadService --> MCPService
    ChatThreadService --> MetricsService
    ChatThreadService --> NotificationService
```

Each dependency isolates a domain responsibility allowing the chat thread service to focus on orchestration.

**Sources:** [chatThreadService.ts:315-330]()

### Natural Language to Code Entity Mapping

This diagram bridges user-facing system terms with code artifacts in `ChatThreadService`:

```mermaid
graph LR
    UserInput["User Input"]
    ConversationThread["Conversation Thread<br/>(ThreadsState, ChatThread)"]
    LLMInteraction["LLM Interaction<br/>sendLLMMessageService.ts"]
    ToolExecution["Tool Execution<br/>toolsService.ts & mcpService.ts"]
    Checkpoints["Checkpoints & Snapshots<br/>_addUserCheckpoint, _addToolEditCheckpoint"]
    StoragePersist["Storage Persistence<br/>IStorageService, THREAD_STORAGE_KEY"]
    
    UserInput --> ConversationThread
    ConversationThread --> LLMInteraction
    LLMInteraction --> ToolExecution
    ToolExecution --> Checkpoints
    Checkpoints --> StoragePersist
```

This depicts the flow from user typing input, how the chat thread relates to LLM calls, tool runs, checkpoint creation, and storage.

**Sources:** [chatThreadService.ts:800-900](), [chatThreadService.ts:1024-1119]()

---

## Public API Surface of `IChatThreadService`

| Method                         | Description                                      | Returns/Effect                           |
|-------------------------------|------------------------------------------------|----------------------------------------|
| `getCurrentThread()`            | Retrieves the current active conversation thread | `ThreadType`                          |
| `openNewThread()`               | Creates and switches to a new thread           | `void`                                 |
| `switchToThread(threadId: string)` | Switches current thread                        | `void`                                 |
| `deleteThread(threadId: string)`| Deletes named thread                            | `void`                                 |
| `duplicateThread(threadId: string)` | Clones thread as new                           | `void`                                 |
| `addUserMessageAndStreamResponse(params)` | Adds new user message and starts response streaming | `Promise<void>`                    |
| `editUserMessageAndStreamResponse(params)`| Edits existing user message and streams response| `Promise<void>`                    |
| `abortRunning(threadId: string)`| Aborts current LLM or tool streaming             | `Promise<void>`                        |
| `dismissStreamError(threadId: string)`| Clears error from stream state                  | `void`                                 |
| `approveLatestToolRequest(threadId: string)` | Approves pending tool request                  | `void`                                 |
| `rejectLatestToolRequest(threadId: string)` | Rejects pending tool request                   | `void`                                 |
| `addNewStagingSelection(newSelection)` | Adds file or selection to staging (next msg)  | `void`                                 |
| `popStagingSelections(numPops?: number)` | Removes staging selections                     | `void`                                 |
| `jumpToCheckpointBeforeMessageIdx(opts)` | Restore state to checkpoint                      | `void`                                 |
| Event `onDidChangeCurrentThread` | Fired on thread switch or state/message change | Event payload: `void`                  |
| Event `onDidChangeStreamState`  | Fired on streaming state changes                | Event payload: `{ threadId: string }` |

The interface enables fine control over chat threads, messages, streaming state, tool approval flows, checkpoints, and UI state such as staging selections.

**Sources:** [chatThreadService.ts:230-294]()

---

## Implementation Highlights

### Adding and Updating Messages

Single source for adding messages is `_addMessageToThread(threadId, message)` which updates the thread's message array, last modified timestamp, persist state, and fires UI update events:

```typescript
private _addMessageToThread(threadId: string, message: ChatMessage) {
    const thread = this.state.allThreads[threadId];
    if (!thread) return;
    
    thread.messages.push(message);
    thread.lastModified = new Date().toISOString();
    
    this._storeAllThreads(this.state.allThreads);
    this._onDidChangeCurrentThread.fire();
}
```

For tool message lifecycle updates, helpers such as `_updateLatestTool()` and `_swapOutLatestStreamingToolWithResult()` maintain the last message consistency during streaming.

Streaming state updates are handled distinctly via `_setStreamState(threadId, newState)` that triggers `onDidChangeStreamState` events.

**Sources:** [chatThreadService.ts:1013-1023](), [chatThreadService.ts:482-485](), [chatThreadService.ts:502-518]()

### Error Handling and Retries

The agent loop implements retries (up to 3 by default) on LLM errors with delay and escalates to error states if retries fail.

Errors are surfaced via stream state's error object and can be dismissed by the user. Tool errors do not retry but add explicit error messages so the LLM can attempt corrections in subsequent messages.

**Sources:** [chatThreadService.ts:791-850](), [chatThreadService.ts:890-914]()

### Staging Selections and Ctrl+L Support

Staging selections allow users to add files or code excerpts to their next message (Ctrl+L). These selections are stored in:

- Thread state for new messages.
- Message state for message edits.

Key methods `addNewStagingSelection()`, `popStagingSelections()`, and `setCurrentlyFocusedMessageIdx()` allow managing these selections.

Message editing flow supports editing messages with attached staged selections leading to re-streaming LLM responses.

**Sources:** [chatThreadService.ts:939-1011](), [chatThreadServiceTypes.ts:73-89](), [SidebarChat.tsx:1020-1070]()

---

This service layer acts as the critical glue between user inputs, LLM reasoning, tool automation, and code modifications, providing a robust stateful conversation experience augmented with powerful developer tools and undo capabilities.

---

# Summary Diagrams

### Natural Language Conversation Orchestration Layer to Code Entity Mapping

```mermaid
graph LR
    UserInput["User Input<br/>(text, file selections)"]
    ChatThreadService["ChatThreadService<br/>_runChatAgent(), addUserMessageAndStreamResponse()"]
    LLMService["ILLMMessageService<br/>sendLLMMessageService.ts"]
    ConvertService["IConvertToLLMMessageService<br/>convertToLLMMessageService.ts"]
    ToolsService["IToolsService<br/>toolsService.ts<br/>validateParams(), callTool()"]
    MCPService["IMCPService<br/>mcpService.ts<br/>callMCPTool()"]
    EditCodeService["IEditCodeService<br/>editCodeService.ts<br/>getVoidFileSnapshot(), restoreVoidFileSnapshot()"]
    StorageService["IStorageService<br/>storageKeys.ts<br/>THREAD_STORAGE_KEY"]
    
    UserInput --> ChatThreadService
    ChatThreadService --> ConvertService
    ConvertService --> LLMService
    LLMService --> ChatThreadService
    ChatThreadService --> ToolsService
    ChatThreadService --> MCPService
    ToolsService --> EditCodeService
    MCPService --> EditCodeService
    ChatThreadService --> StorageService
```

### Chat Message and Thread State Flow

```mermaid
graph TB
    ChatThreadState["ThreadsState & ChatThread\n(allThreads, currentThreadId)"]
    Messages["ChatMessage[] (user, assistant, tool, checkpoint)"]
    StreamState["ThreadStreamState\n(isRunning, llmInfo, toolInfo, errors)"]
    UIEvents["UI Events\nonDidChangeCurrentThread, onDidChangeStreamState"]
    Storage["IStorageService\nPersist threads"]

    ChatThreadState --> Messages
    ChatThreadState --> StreamState
    Messages --> Storage
    ChatThreadState --> Storage
    
    StreamState --> UIEvents
    Messages --> UIEvents
```

---

**Sources:**

- `src/vs/workbench/contrib/void/browser/chatThreadService.ts:297-1293`
- `src/vs/workbench/contrib/void/common/chatThreadServiceTypes.ts`
- `src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts`
- `src/vs/workbench/contrib/void/common/sendLLMMessageService.ts`
- `src/vs/workbench/contrib/void/browser/toolsService.ts`
- `src/vs/workbench/contrib/void/common/mcpService.ts`
- `src/vs/workbench/contrib/void/common/storageKeys.ts`
- `src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx`

---

# Page: Edit Code Service and Diff Management

# Edit Code Service and Diff Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

The `IEditCodeService` is the core service responsible for managing AI-driven code modifications in Void. It handles:

- Multiple entry points for edits:
  - Ctrl+K Quick Edit zones
  - User-initiated Apply button clicks from chat suggestions
  - Direct tool calls (`edit_file` and `rewrite_file`) invoked by chat agents
- Coordinating three application modes:
  - **Fast Apply**: Incremental search/replace block application with streaming updates
  - **Slow Apply**: Full file rewrites streamed progressively
  - **Instant Apply**: Immediate application of tool-driven edits, without UI feedback
- Diff zone lifecycle and rendering of line-by-line diffs using VS Code model decorations, view zones, and widget overlays
- A snapshot system for full undo/redo support integrating with `IUndoRedoService`
- Streaming coordination to display incremental LLM-generated code changes
- Conflict detection and modal prompting to resolve overlapping diffs

This page details the architecture, data flow, key types, methods, and integration points of the service.

---

## System Architecture

The service orchestrates diff zone creation, diff computation, streaming edits, rendering, and snapshot management. Multiple subsystems enable reliable incremental application of AI code suggestions with rich UI feedback.

### High-Level Component Overview

```mermaid
graph TB
    subgraph Entry["Entry Points"]
        addCtrlKZone["addCtrlKZone()<br/>Quick Edit (Ctrl+K)"]
        ApplyBtn["Apply Button Click<br/>from Chat"]
        ToolCall["instantlyApply*()<br/>Tool calls (edit_file/rewrite_file)"]
    end
    
    subgraph Core["EditCodeService Core Methods"]
        callBefore["callBeforeApplyOrEdit()"]
        startApplying["startApplying()"]
        startFast["_startApplyingFast()"]
        startSlow["_startApplyingSlow()"]
        instantApply["instantlyApplySearchReplaceBlocks()<br/>instantlyRewriteFile()"]
    end
    
    subgraph DiffMgmt["Diff Zone Management"]
        createDiffZone["_createNewDiffZone()"]
        streamLocation["StreamLocationMutable state"]
        writeText["_writeText()"]
        computeDiffs["findDiffs()"]
        addDiff["_addDiff()"]
    end
    
    subgraph Rendering["Rendering System"]
        addStyles["_addDiffStylesToURI()"]
        viewZone["IViewZone<br/>Red deletions"]
        decoration["IModelDecoration<br/>Green insertions"]
        widget["AcceptRejectInlineWidget (IOverlayWidget)"]
    end
    
    subgraph State["State & History"]
        diffAreasOfURI["diffAreasOfURI (diff zone tracking)"]
        diffAreaOfId["diffAreaOfId"]
        diffOfId["diffOfId (individual diffs)"]
        snapshot["_createSnapshot()"]
        restore["_restoreSnapshot()"]
        undoRedo["IUndoRedoService integration"]
    end
    
    addCtrlKZone --> callBefore
    ApplyBtn --> callBefore
    ToolCall --> instantApply
    
    callBefore --> startApplying
    startApplying --> startFast
    startApplying --> startSlow
    
    startFast --> createDiffZone
    startSlow --> createDiffZone
    
    createDiffZone --> streamLocation
    streamLocation --> writeText
    writeText --> computeDiffs
    computeDiffs --> addDiff
    
    addDiff --> addStyles
    addStyles --> viewZone
    addStyles --> decoration
    addStyles --> widget
    
    createDiffZone --> diffAreasOfURI
    addDiff --> diffOfId
    
    callBefore --> snapshot
    snapshot --> undoRedo
    restore --> undoRedo
```

The service routes editing actions through pre-apply validation (`callBeforeApplyOrEdit`), then branches into Fast or Slow apply modes based on conflict resolution and parse success of search/replace blocks. Tool calls trigger instant applies directly.

Streaming API calls to the LLM progressively feed code text into diff zones. The `_writeText` method updates the text content, after which line diffs are computed via `findDiffs`. Diffs trigger updates to both the internal data structures and VS Code's rendering layers.

Undo/redo snapshots capture full file state before modifications and restore them on user demand.

Sources: [src/vs/workbench/contrib/void/browser/editCodeService.ts:157-1844](), [src/vs/workbench/contrib/void/browser/editCodeServiceInterface.ts:40-78]()

---

## Service Registration and Dependencies

`EditCodeService` is registered as a singleton provider and injected with numerous VS Code and Void-specific services:

| Service                         | Type                          | Purpose                                       |
|--------------------------------|-------------------------------|-----------------------------------------------|
| `ICodeEditorService`            | VS Code                       | Access to all editor instances                 |
| `IModelService`                 | VS Code                       | Track lifecycle and events of text models     |
| `IUndoRedoService`              | VS Code                       | Undo/redo stack management with custom edits  |
| `ILLMMessageService`            | Void                         | Interface for streaming LLM message content   |
| `IConsistentItemService`        | Void                         | Persistent UI decorations across editor splits|
| `IConsistentEditorItemService`  | Void                         | UI mounts for Ctrl+K zones                     |
| `IVoidModelService`             | Void                         | Safe model initialization wrapper             |
| `IConvertToLLMMessageService`  | Void                         | Convert internal messages to provider formats |
| `IInstantiationService`         | VS Code                       | Dependency injection for widgets               |
| `INotificationService`          | VS Code                       | User-facing notifications                      |
| `IVoidSettingsService`          | Void                         | Access to AI model selection and apply settings|

Sources: [src/vs/workbench/contrib/void/browser/editCodeService.ts:183-231](), [src/vs/workbench/contrib/void/browser/editCodeService.ts:2008-2009]()

---

## Core Data Structures

### DiffArea Hierarchy

`DiffArea` is the base type representing any tracked change area in a file. There are several subtypes:

```mermaid
graph TB
    subgraph "Base: DiffArea"
        Base["diffareaid: number<br/>uri: URI<br/>startLine: number<br/>endLine: number<br/>_removeStylesFns: Set<() => void>"]
    end
    
    subgraph "DiffZone (AI-generated edits)"
        DZ["type: 'DiffZone'<br/>originalCode: string<br/>_diffOfId: Record<diffid, Diff><br/>_streamState: StreamState"]
        DZStream["isStreaming: boolean<br/>line: number<br/>col: number<br/>interrupt: Promise"]
    end
    
    subgraph "CtrlKZone (Quick Edit)"
        CK["type: 'CtrlKZone'<br/>editorId: string<br/>_mountInfo: MountInfo|null<br/>_linkedStreamingDiffZone: DiffZone|null"]
    end
    
    subgraph "TrackingZone"
        TZ["type: 'TrackingZone'<br/>_userModificationsSnapshot"]
    end
    
    subgraph "Diff (Individual line change)"
        DiffNode["diffid: number<br/>diffareaid: number<br/>type: 'insertion'|'deletion'|'edit'<br/>startLine: number<br/>endLine: number<br/>originalCode: string"]
    end
    
    Base --> DZ
    Base --> CK
    Base --> TZ
    DZ --> DZStream
    DZ --> DiffNode
```

- **DiffZone** captures an active or completed AI-generated edit encompassing multiple diffs, with streaming progress and cancellation.
- **CtrlKZone** is the input area created when the user triggers quick edit (Ctrl+K), possibly linked to a streaming DiffZone showing real-time LLM output.
- **TrackingZone** can capture checkpoints for user modifications.
- Each `Diff` represents a single insertion, deletion, or combined edit, with precise line indexes and original content snapshots.

Sources: [src/vs/workbench/contrib/void/common/editCodeServiceTypes.ts:1-103]()

---

## Edit Apply Modes

### Entry Point Flow and Mode Selection

Entry points funnel into a common validation method that checks for conflicts with existing diff zones:

```mermaid
graph TB
    subgraph EntryPoints
        ctrlK["addCtrlKZone()<br/>User Ctrl+K"]
        applyButton["startApplying()<br/>Click Apply"]
        toolCall["instantlyApply*()<br/>Tools"]
    end
    
    subgraph Validation
        conflictCheck{"Conflicts with existing diffs?"}
        conflictModal["Show conflict modal"]
        userChoice{"User chooses start behavior"}
    end
    
    subgraph ApplyModes
        fastApply["_startApplyingFast()"]
        slowApply["_startApplyingSlow()"]
        instantApply["Direct write (_writeURIText)"]
    end
    
    subgraph BlockProcessing
        blockParse["extractSearchReplaceBlocks()"]
        parseFail["Call LLM to create blocks"]
        parseOk["Blocks parsed?"]
    end
    
    subgraph Streaming
        sendStream["sendLLMMessageStream()"]
        writeText["_writeText()"]
        computeDiffs["findDiffs()"]
    end
    
    ctrlK --> Validation
    applyButton --> Validation
    toolCall --> instantApply
    
    conflictCheck -->|Yes| conflictModal
    conflictCheck -->|No| fastApply
    conflictModal --> userChoice
    
    userChoice -->|reject-conflicts| fastApply
    userChoice -->|accept-conflicts| fastApply
    userChoice -->|keep-conflicts| slowApply
    
    fastApply --> blockParse
    blockParse --> parseOk
    blockParse -->|No| parseFail
    parseOk --> sendStream
    parseFail --> sendStream
    
    slowApply --> sendStream
    
    sendStream --> writeText
    writeText --> computeDiffs
```

- Ctrl+K and Apply button calls pass through conflict checks that block overlapping edits.
- Fast Apply attempts to parse search-replace blocks from AI suggestions.
- If parsing fails, LLM is called to convert raw suggestions into proper blocks.
- Slow Apply streams a complete file rewrite.
- Tool calls directly apply edits immediately without UI intermediates.

Sources: [src/vs/workbench/contrib/void/browser/editCodeService.ts:652-1144]()

---

### Fast Apply Mode

Fast Apply manages incremental search/replace edits, updating diffs as the AI streams new content.

**Key Steps:**

1. **Parse blocks** with `extractSearchReplaceBlocks` parsing `<<<<<<< ORIGINAL...=======...>>>>>>> UPDATED` format.

2. **Locate** each `original` snippet in current file using `findTextInCode`:
   - Returns `[startLine, endLine]` if unique match found,
   - Otherwise, returns errors ('not found' or 'not unique').
   - Whitespace-stripped fallback for matching lines.

3. **Create DiffZone** anchored to located range with `_createNewDiffZone`.

4. **Stream replacement text** via `sendLLMMessageStream` with `searchReplaceGivenDescription_systemMessage`.

5. **On text receipt**, `_writeText(diffZone, fullText)` progressively updates content.

6. **Recompute diffs** in `_writeText` using `findDiffs(originalCode, newCode)`.

If parsing search/replace blocks fails initially, the system calls LLM with `createSearchReplaceBlocks_systemMessage` to get valid blocks before proceeding.

Sources: [src/vs/workbench/contrib/void/browser/editCodeService.ts:837-1015](), [src/vs/workbench/contrib/void/common/helpers/extractCodeFromResult.ts:103-207](), [src/vs/workbench/contrib/void/common/prompt/prompts.ts:60-125]()

---

### Slow Apply Mode

Slow Apply streams a full rewrite of the file, used when blocks cannot be reliably applied or user prefers to keep conflicting changes.

**Key steps:**

1. Create a DiffZone spanning the entire file ([line 1, last line]).

2. Send prompt using `rewriteCode_systemMessage` to instruct the LLM to generate new full file content.

3. Stream chunks via `sendLLMMessageStream`, calling `_writeText` to update zone content in real-time.

4. Each `_writeText` recomputes all diffs for the file versus original code.

5. Diffs replace previous ones by deleting old diffs within the zone and adding fresh diffs via `_addDiff`.

6. Final state marks streaming complete and triggers UI refresh.

Used when:
- Fast apply fails to locate blocks,
- User opts to keep conflicting diffs,
- Ambiguous or unparseable search-replace blocks.

Sources: [src/vs/workbench/contrib/void/browser/editCodeService.ts:1017-1144](), [src/vs/workbench/contrib/void/common/prompt/prompts.ts:601-632]()

---

### Instant Apply Mode

Instant apply is a non-interactive mode used by tools (`edit_file` and `rewrite_file`) invoked by the chat agent to immediately apply changes.

**Behavior:**

- No `DiffZone` or streaming state created.
- Parses search/replace blocks or replaces file content immediately.
- Calls `_writeURIText` to write all edits to the VS Code model atomically.
- Returns lint errors synchronously for reporting to tools.
- Used internally by the tools system but the user-facing chat UI can still re-apply with visual diffs.

**Main operations:**

- `instantlyApplySearchReplaceBlocks(params)` parses blocks, locates original snippets, and applies patches.
- `instantlyRewriteFile(params)` replaces complete file content.

If locate fails, the tool call stops with an error message so the chat agent can fallback.

Sources: [src/vs/workbench/contrib/void/browser/editCodeService.ts:1146-1254](), [src/vs/workbench/contrib/void/browser/toolsService.ts:296-360]()

---

## Diff Computation and Rendering

### Diff Computation: `findDiffs`

The line-based diff algorithm is based on Myers’ longest common subsequence and adapted from VS Code internal code.

```mermaid
graph TB
    input["Input: originalCode, newCode"]
    split["Split on \\n into arrays: originalLines[], newLines[]"]
    lcs["diffSequences(): Myers’ LCS"]
    events["Callbacks: lineAdded, lineDeleted, lineCommon"]
    accumulate["Accumulate ComputedDiff[]"]
    diffTypes["Three types"]
    ins["Insertion"]
    del["Deletion"]
    edit["Edit (replace)"]
    
    input --> split --> lcs --> events --> accumulate --> diffTypes
    diffTypes --> ins
    diffTypes --> del
    diffTypes --> edit
```

- Outputs an array of `ComputedDiff` objects with 1-indexed line ranges.
- Insertions represent lines only in new code (rendered green).
- Deletions represent lines only in original (rendered red).
- Edits represent replacements (combination of insertion and deletion).

Sources: [src/vs/workbench/contrib/void/browser/helpers/findDiffs.ts:1-183]()

---

### Rendering Pipeline

The service uses VS Code’s editor APIs to render diffs:

| Rendering Component           | VS Code API           | Purpose                                    |
|------------------------------|----------------------|--------------------------------------------|
| Green Insertion Highlight     | `IModelDecoration`   | Highlights lines inserted or edited (green background) |
| Red Deletion View Zone        | `IViewZone`          | Creates a red background for deleted lines in a separate view zone |
| Accept/Reject Inline Widget   | `IOverlayWidget`     | Shows inline buttons for user response on diffs |
| Sweep Line Decoration         | `IModelDecoration`   | Marks current line being streamed          |
| Minimap Gutter Markers        | `minimap` options    | Shows gutter markers for diffs' presence   |

```mermaid
graph TB
    compute["findDiffs() → ComputedDiff[]"]
    addDiff["_addDiff() → add Diff to internal store"]
    store["Store in diffOfId and DiffZone _diffOfId"]
    addStyles["_addDiffStylesToURI()"]
    greenDeco["_addLineDecoration() green background"]
    redView["IConsistentItemService.addConsistentItemToURI red view zone"]
    widget["AcceptRejectInlineWidget OverlayWidget"]
    removeFns["Store dispose functions in _removeStylesFns"]
    
    compute --> addDiff --> store --> addStyles
    addStyles --> greenDeco
    addStyles --> redView
    addStyles --> widget
    greenDeco --> removeFns
    redView --> removeFns
    widget --> removeFns
```

- Each `DiffArea` keeps a set of cleanup functions `_removeStylesFns` to dispose decorations when diffs are deleted or updated.

Sources: [src/vs/workbench/contrib/void/browser/editCodeService.ts:299-612](), [src/vs/workbench/contrib/void/browser/editCodeService.ts:2011-2127]()

---

## Snapshot and Undo System

### Snapshot Structure and Lifecycle

A snapshot records the complete state of one file, including all diff areas and their contained diffs, plus the full file text.

```mermaid
graph TB
    subgraph VoidFileSnapshot
      uri[uri: URI]
      fileText[fileText: string (full file contents)]
      numDiffZones[numDiffZones: number]
      diffAreaSnapshot["diffAreaSnapshotOfId: Record<string, DiffAreaSnapshotEntry>"]
    end
    
    subgraph DiffAreaSnapshotEntry
      startEnd["startLine, endLine"]
      type["type: 'DiffZone' | 'CtrlKZone' | 'TrackingZone'"]
      DZFields["For DiffZone: originalCode, diffOfIdSnapshot, streamStateSnapshot"]
      CKFields["For CtrlKZone: editorId, linkedDiffZoneId"]
    end
    
    VoidFileSnapshot --> diffAreaSnapshot
    diffAreaSnapshot --> startEnd
    diffAreaSnapshot --> type
    diffAreaSnapshot --> DZFields
    diffAreaSnapshot --> CKFields
```

- Created before any edit and after completion by `_createSnapshot()`.
- Wrapped into an `IUndoRedoElement` called `SnapshotElement` injected into `IUndoRedoService`.
- On undo/redo, the service calls `_restoreSnapshot()` to restore file contents and all diff/ctrlK zones.
- The restored state includes the streamed position and cancellations to resume interrupted edits.

### Undo/Redo Integration

```mermaid
sequenceDiagram
    participant User
    participant EditSvc as EditCodeService
    participant UndoRedo as IUndoRedoService
    participant Model as ITextModel
    
    User->>EditSvc: Apply or reject diff
    EditSvc->>EditSvc: _addToHistory(uri)
    EditSvc->>EditSvc: _createSnapshot() before changes
    EditSvc->>Model: pushEditOperations()
    EditSvc->>EditSvc: _createSnapshot() after changes
    EditSvc->>UndoRedo: pushElement(SnapshotElement)
    
    User->>UndoRedo: Undo
    UndoRedo->>SnapshotElement: undo()
    SnapshotElement->>EditSvc: _restoreSnapshot(beforeSnapshot)
    EditSvc->>Model: set full text and recreate diffs
    
    User->>UndoRedo: Redo
    UndoRedo->>SnapshotElement: redo()
    SnapshotElement->>EditSvc: _restoreSnapshot(afterSnapshot)
```

Sources: [src/vs/workbench/contrib/void/browser/editCodeService.ts:1554-1685]()

---

## Command Bar and Diff Navigation

The `VoidCommandBarService` manages a floating command bar UI overlay that enables:

- Navigating diffs and files with keyboard shortcuts (e.g., Alt+], Alt+[)
- Accepting/rejecting diffs at file or global scope
- Tracking streaming states for apply buttons

### State Model

```mermaid
graph TB
    StateOfURI["stateOfURI: Record<URI, CommandBarStateType>"]
    SortedURIs["sortedURIs: URI[]"]
    ActiveURI["activeURI: URI | null"]
    
    subgraph CommandBarStateType
        SortedZones["sortedDiffZoneIds: string[]"]
        SortedDiffs["sortedDiffIds: string[]"]
        IsStreaming["isStreaming: boolean"]
        DiffIdx["diffIdx: number | null"]
    end
    
    StateOfURI --> SortedZones
    StateOfURI --> SortedDiffs
    StateOfURI --> IsStreaming
    StateOfURI --> DiffIdx
```

- The service listens to events from `EditCodeService` to update diff zone data and streaming status.
- Emits events for UI React hooks to consume and update button states.

Sources: [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:34-76]()

---

### State Computation Flow

```mermaid
sequenceDiagram
    participant Edit as EditCodeService
    participant Cmd as VoidCommandBarService
    participant UI as ReactCommandBar
    
    Edit->>Cmd: onDidAddOrDeleteDiffZones(uri)
    Cmd->>Cmd: _computeState(uri)
    
    Cmd->>Edit: read diffAreasOfURI[uri]
    Cmd->>Cmd: filter DiffZones
    Cmd->>Cmd: sort DiffZones by startLine
    Cmd->>Cmd: gather all diffs across zones
    
    Cmd->>Cmd: detect isStreaming state
    Cmd->>Cmd: set focused diff index (diffIdx)
    
    Cmd->>UI: emit onDidChangeState event
    UI->>UI: rerender using updated state
```

This flow ensures the command bar and UI components show consistent, navigable states of all diffs per file.

Sources: [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:128-274]()

---

## React UI Components and Streaming State

The service integrates with React UI components like `ApplyButtonsForEdit` and `StatusIndicatorForApplyButton`:

- Custom hook `useApplyStreamState` reads from `VoidCommandBarService` to determine streaming status (`idle-no-changes`, `streaming`, or `idle-has-changes`).
- `ApplyButtonsForEdit` components use this hook to display dynamic buttons and streaming indicators.
- Tool-driven edits show separate header buttons with accept/reject/undo, leveraging `AcceptRejectInlineWidget`.

```mermaid
graph TB
    BlockCodeApplyWrapper["BlockCodeApplyWrapper"]
    ApplyButtons["ApplyButtonsForEdit"]
    StatusIndicator["StatusIndicatorForApplyButton"]
    IconButtons["IconShell1 buttons: copy, jump"]
    StreamState["useApplyStreamState hook"]
    
    BlockCodeApplyWrapper --> ApplyButtons
    ApplyButtons --> StatusIndicator
    ApplyButtons --> IconButtons
    ApplyButtons --> StreamState
```

Sources: [src/vs/workbench/contrib/void/browser/react/src/markdown/ApplyBlockHoverButtons.tsx:73-424](), [src/vs/workbench/contrib/void/browser/react/src/markdown/ApplyBlockHoverButtons.tsx:134-239]() , [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:906-976]()

---

## Lifecycle and Events

### Model Initialization

When a text model is opened or added, `EditCodeService` initializes its state for that URI, sets up diff tracking, and listens to content changes.

```mermaid
sequenceDiagram
    participant Model as ITextModel
    participant ModelService as IModelService
    participant EditService as EditCodeService
    participant VoidModelSvc as IVoidModelService
    
    ModelService->>EditService: onModelAdded(model)
    EditService->>VoidModelSvc: initializeModel(uri)
    EditService->>EditService: register model URI
    EditService->>EditService: initialize diff areas data structures
    EditService->>Model: subscribe to onDidChangeContent
    EditService->>EditService: refresh all diff decorations/UI
```

### Content Change Realignment

User edits trigger `_realignAllDiffAreasLines` to update positions of all affected diff zones and diffs.

- This maintains consistency of diff positions despite text insertions/deletions.
- After realignment, `_refreshStylesAndDiffsInURI` recomputes and redraws decorations.

```typescript
model.onDidChangeContent(e => {
  if (this.weAreWriting) return // skip self edits
  
  for (const change of e.changes) {
    this._realignAllDiffAreasLines(uri, change.text, change.range)
  }
  
  this._refreshStylesAndDiffsInURI(uri);
  
  // Remove empty diff zones after user edits
  for (const diffArea of emptyDiffZones) {
    this._deleteDiffZone(diffArea);
  }
})
```

### Event Emission

The service emits several events for other layers to react:

| Event Name                         | Trigger                                    | Listener Example             |
|-----------------------------------|--------------------------------------------|-----------------------------|
| `onDidAddOrDeleteDiffZones`       | Diff zones added or removed                 | CommandBarService            |
| `onDidChangeDiffsInDiffZoneNotStreaming` | Diffs recomputed after edits                 | VS Code React UI components  |
| `onDidChangeStreamingInDiffZone`  | Streaming state changes in diff zones       | Command bar, apply buttons   |
| `onDidChangeStreamingInCtrlKZone` | Streaming state in Ctrl+K quick edit zones  | Quick edit UI                |

Sources: [src/vs/workbench/contrib/void/browser/editCodeService.ts:166-180](), [src/vs/workbench/contrib/void/browser/editCodeService.ts:218-268]()

---

## Integration with Chat and Tools

### Tool Calls for Edits

When agents invoke tools with calls like `edit_file` or `rewrite_file`, the following flow occurs:

```mermaid
sequenceDiagram
    participant ChatThread as ChatThreadService
    participant ToolsSvc as ToolsService
    participant EditSvc as EditCodeService
    participant MarkerSvc as IMarkerService
    participant SidebarUI as SidebarChat
    
    ChatThread->>ToolsSvc: Execute edit_file with params
    ToolsSvc->>ToolsSvc: Validate params
    ToolsSvc->>EditSvc: Call instantlyApplySearchReplaceBlocks()
    EditSvc->>EditSvc: Parse blocks and find locations
    EditSvc->>EditSvc: Call _writeURIText with replacements
    EditSvc->>MarkerSvc: Read markers for lint errors
    EditSvc-->>ToolsSvc: Return lint errors
    ToolsSvc-->>ChatThread: ToolResult with lintErrors
    ChatThread->>SidebarUI: Add tool message to history
    SidebarUI->>SidebarUI: Render tool UI components with accept buttons
```

- Tool calls use instant apply mode with no UI feedback initially.
- The chat UI still provides an "Apply" button that triggers full fast/slow apply with streaming diffs.

Sources: [src/vs/workbench/contrib/void/browser/toolsService.ts:296-360](), [src/vs/workbench/contrib/void/browser/editCodeService.ts:1146-1254](), [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:906-976]()

---

### Apply from Chat Button

When a user clicks apply on a chat code suggestion:

```mermaid
sequenceDiagram
    participant User
    participant ApplyBtn as ApplyButtonsForEdit
    participant EditService as EditCodeService
    participant CmdBar as VoidCommandBarService
    
    User->>ApplyBtn: Click Apply
    ApplyBtn->>ApplyBtn: Set applying state
    ApplyBtn->>EditService: callBeforeApplyOrEdit()
    EditService->>EditService: Check conflicts
    EditService-->>ApplyBtn: Return (may show modal)
    ApplyBtn->>EditService: startApplying()
    EditService->>EditService: startFast or startSlow
    EditService->>CmdBar: Fire update events
    CmdBar->>ApplyBtn: Update UI state
    ApplyBtn->>ApplyBtn: Render StatusIndicator
```

Sources: [src/vs/workbench/contrib/void/browser/react/src/markdown/ApplyBlockHoverButtons.tsx:318-424]()

---

## Summary Tables

### Key Classes and Interfaces

| Class/Interface              | Location                        | Line Range | Description                          |
|-----------------------------|--------------------------------|------------|------------------------------------|
| `EditCodeService`            | editCodeService.ts             | 157-1844   | Core service implementing IEditCodeService |
| `IEditCodeService`           | editCodeServiceInterface.ts     | 40-78      | Service interface definition         |
| `VoidCommandBarService`      | voidCommandBarService.ts         | 34-274     | Command bar for diff navigation and apply status |
| `IConsistentItemService`     | consistentItemService.ts          | 19-150     | UI persistence across editor splits  |
| `AcceptRejectInlineWidget`   | editCodeService.ts               | 2011-2127  | Inline accept/reject button widgets |
| `DiffZone` (type)            | editCodeServiceTypes.ts          | 12-31      | Streaming diff container             |
| `CtrlKZone` (type)           | editCodeServiceTypes.ts          | 33-48      | Quick edit input zone                |
| `TrackingZone` (type)        | editCodeServiceTypes.ts          | 50-54      | User checkpoint diff tracker        |
| `Diff` (type)                | editCodeServiceTypes.ts          | 56-67      | Individual atomic diff               |
| `VoidFileSnapshot` (type)    | editCodeServiceTypes.ts          | 69-74      | Snapshot for full undo/redo          |
| `findDiffs` (function)       | helpers/findDiffs.ts             | 1-183      | Line-diff computation                |

### Key Operations and Methods

| Operation                      | Location (Method / Line)        | Description                         |
|-------------------------------|--------------------------------|-----------------------------------|
| Fast Apply                    | `_startApplyingFast()` (837-1015) | Streaming search/replace blocks apply |
| Slow Apply                    | `_startApplyingSlow()` (1017-1144) | Streaming full file rewrite apply    |
| Instant Apply                | `instantlyApplySearchReplaceBlocks()` (1146-1230) | Immediate tool call application      |
| Instant Rewrite             | `instantlyRewriteFile()` (1232-1254) | Immediate full rewrite tool call      |
| Accept Diff                  | `acceptDiff()` (1256-1320)      | Accepts a single diff change         |
| Reject Diff                  | `rejectDiff()` (1321-1374)      | Rejects/discards a single diff       |
| Accept/Reject All            | `acceptOrRejectAllDiffAreas()` (1375-1388) | Accept or reject all diffs in file   |
| Create Snapshot             | `_createSnapshot()` (1590-1623) | Capture full file diff state         |
| Restore Snapshot            | `_restoreSnapshot()` (1625-1685) | Undo/redo restore of entire state   |

Sources: [src/vs/workbench/contrib/void/browser/editCodeService.ts:1-1844]()

---

This page documents the intricate role of `IEditCodeService` in Void as the pivotal engine managing AI-assisted code editing, diff computation, streaming real-time updates, rendering interactive UI overlays, and integrating with undo/redo and the command bar navigation. It provides both the technical foundation and developer insight needed to understand and extend the core code editing experience in Void.

# End of Section 3.2

Sources:  
- [src/vs/workbench/contrib/void/browser/editCodeService.ts:157-1844]()  
- [src/vs/workbench/contrib/void/browser/editCodeServiceInterface.ts:40-78]()  
- [src/vs/workbench/contrib/void/common/editCodeServiceTypes.ts:1-103]()  
- [src/vs/workbench/contrib/void/common/helpers/extractCodeFromResult.ts:103-207]()  
- [src/vs/workbench/contrib/void/common/prompt/prompts.ts:60-125]()  
- [src/vs/workbench/contrib/void/browser/helpers/findDiffs.ts:1-183]()  
- [src/vs/workbench/contrib/void/browser/voidCommandBarService.ts:34-274]()  
- [src/vs/workbench/contrib/void/browser/react/src/markdown/ApplyBlockHoverButtons.tsx:73-424]()  
- [src/vs/workbench/contrib/void/browser/toolsService.ts:296-360]()  
- [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:906-976]()

---

# Page: LLM Message Service and Provider Abstraction

# LLM Message Service and Provider Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This page documents the LLM Message Service in Void, which abstracts communication with various large language model (LLM) providers such as OpenAI, Anthropic, Ollama, Gemini, and others. It explains how Void implements an inter-process communication (IPC) based service layer (`sendLLMMessageService.ts` and `sendLLMMessageChannel.ts`) to handle LLM message sending, format conversion through the `IConvertToLLMMessageService` interface, and provider-specific dispatching. The goal of this service is to unify provider interactions behind a consistent API, support streaming responses, tool call handling, and enable integration from the renderer process to the main process.

For how chat threads interact with this service, see the [Chat Thread Service and Orchestration](#3.1) page. Model capability details are covered in [Model Capabilities and Configuration](#4.3).

---

## Architecture Overview

Void's LLM Message Service splits responsibilities between renderer and main Electron processes with IPC channels bridging them.

```mermaid
graph TB
    subgraph "Renderer Process"
        ChatThread["ChatThreadService<br/>_runChatAgent()"]
        Convert["IConvertToLLMMessageService<br/>prepareLLMChatMessages()"]
        ServiceProxy["ILLMMessageService Proxy<br/>sendLLMMessage(params)"]
    end

    subgraph "IPC Layer"
        Channel["void-channel-llmMessage<br/>LLMMessageChannel"]
    end

    subgraph "Main Process"
        MainHandler["sendLLMMessage()<br/>electron-main/llmMessage"]
        Dispatch["sendLLMMessageToProviderImplementation<br/>(provider-specific impl)"]
        OpenAI["_sendOpenAICompatibleChat()<br/>_sendOpenAICompatibleFIM()"]
        Anthropic["_sendAnthropicChat()<br/>_sendAnthropicFIM()"]
        Gemini["_sendGeminiChat()"]
    end

    subgraph "External APIs"
        OpenAIAPI["OpenAI SDK<br/>chat.completions.create()"]
        AnthropicAPI["Anthropic SDK<br/>messages.stream()"]
        GeminiAPI["GoogleGenAI SDK<br/>generateContentStream()"]
    end

    ChatThread --> Convert
    Convert --> ServiceProxy
    ServiceProxy -->|MainSendLLMMessageParams| Channel
    Channel --> MainHandler
    MainHandler --> Dispatch
    Dispatch --> OpenAI
    Dispatch --> Anthropic
    Dispatch --> Gemini
    OpenAI --> OpenAIAPI
    Anthropic --> AnthropicAPI
    Gemini --> GeminiAPI

    %% Streaming responses back to ChatThread
    OpenAIAPI -.->|stream deltas| OpenAI
    OpenAI -.->|onText callback| Dispatch
    Dispatch -.->|EventLLMMessageOnTextParams| Channel
    Channel -.->|onText callback| ServiceProxy
    ServiceProxy --> ChatThread
```

- In the renderer, chat threads prepare normalized chat messages via the `IConvertToLLMMessageService`.
- The `ILLMMessageService` interface is implemented by a Proxy which sends requests to the main process over an IPC channel titled `"void-channel-llmMessage"`.
- The main handler calls into provider-specific implementations (OpenAI, Anthropic, Gemini, etc.) that invoke third-party SDKs.
- Streaming and completion events propagate back from main to renderer via IPC events, invoking callbacks registered by the chat service.

**Sources:**  
[src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:1-136](),  
[src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:1-967](),  
[src/vs/workbench/contrib/void/browser/chatThreadService.ts:732-854]()

---

## Service Interface

The core service interface `ILLMMessageService` exposes a single function: `sendLLMMessage()`. This function abstracts over message types and model selection, supporting both chat and fill-in-the-middle (FIM) style completions.

| Method           | Parameters                           | Returns         |
|------------------|------------------------------------|-----------------|
| `sendLLMMessage` | `ServiceSendLLMMessageParams`      | `Promise<void>` |

### Parameter Structure

```mermaid
graph LR
    ServiceParams["ServiceSendLLMMessageParams"]
    ChatType["messagesType: 'chatMessages'<br/>messages: LLMChatMessage[], separateSystemMessage: string"]
    FIMType["messagesType: 'FIMMessage'<br/>messages: LLMFIMMessage"]
    Callbacks["onText: OnText<br/>onFinalMessage: OnFinalMessage<br/>onError: OnError<br/>onAbort: OnAbort"]
    ModelInfo["modelSelection: ModelSelection<br/>modelSelectionOptions: ModelSelectionOptions<br/>overridesOfModel: OverridesOfModel"]

    ServiceParams --> ChatType
    ServiceParams --> FIMType
    ServiceParams --> Callbacks
    ServiceParams --> ModelInfo
```

- The `messagesType` discriminates one of two variants:
  - **Chat messages**: Array of `LLMChatMessage` — provider-specific chat message objects
  - **FIM messages**: A single FIM message with prefix and suffix for code completion context.

- Callbacks include streaming progress (`onText`), completion (`onFinalMessage`), error handling (`onError`), and abort notifications (`onAbort`).

**Sources:** [src/vs/workbench/contrib/void/common/sendLLMMessageTypes.ts:102-122]()

---

## Message Flow and IPC Communication

The IPC flow for an LLM message request and response streaming is:

```mermaid
sequenceDiagram
    participant CT as ChatThreadService
    participant SP as ServiceProxy
    participant CH as IPC Channel
    participant MH as Main Handler
    participant PI as Provider Impl

    CT->>SP: sendLLMMessage(params)
    Note over SP: generate unique requestId
    SP->>CH: sendLLMMessage(requestId, params)
    CH->>MH: forward request
    MH->>PI: dispatch to provider implementation

    loop streaming response
      PI->>MH: stream chunk (delta)
      MH->>CH: emit onText(requestId, chunk)
      CH->>SP: emit onText event
      SP->>CT: call onText callback
    end

    PI->>MH: send final message
    MH->>CH: onFinalMessage(requestId, final)
    CH->>SP: onFinalMessage event
    SP->>CT: call onFinalMessage callback
```

### IPC Messages:

| Direction       | Message Type                   | Purpose                        |
|-----------------|-------------------------------|--------------------------------|
| Renderer → Main | `MainSendLLMMessageParams`    | Initial request with unique `requestId` |
| Main → Renderer | `EventLLMMessageOnTextParams` | Streamed incremental text chunks |
| Main → Renderer | `EventLLMMessageOnFinalMessageParams` | Final full message with metadata |
| Main → Renderer | `EventLLMMessageOnErrorParams` | Error details |
| Renderer → Main | `MainLLMMessageAbortParams`  | Abort request for specific `requestId` |

All streaming, final, and error events reference the requestId to correlate responses with requests.

**Sources:** [src/vs/workbench/contrib/void/common/sendLLMMessageTypes.ts:140-151]()

---

## Message Conversion Pipeline (`IConvertToLLMMessageService`)

Since different LLM providers expect messages in different formats, Void normalizes and converts internal chat messages (`ChatMessage[]`) into provider-specific variants.

```mermaid
graph TB
    ChatMsgs["ChatMessage[] in chatThreadServiceTypes.ts"]
    PrepEntry["prepareLLMChatMessages()<br/>entry point"]
    ToSimple["toSimpleLLMMessages()<br/>flatten structure to SimpleLLMMessage[]"]
    Simple["SimpleLLMMessage[]<br/>{role, content, id?, name?, rawParams?}"]

    RouteFormat["Route by specialToolFormat capability"]
    OpenAIFn["prepareMessages_openai_tools()"]
    AnthropicFn["prepareMessages_anthropic_tools()"]
    XMLFn["prepareMessages_XML_tools()"]

    OpenAIMsg["OpenAILLMChatMessage[]<br/>tool_calls field"]
    AnthropicMsg["AnthropicLLMChatMessage[]<br/>content blocks"]
    XMLMsg["LLMChatMessage[] with XML content"]

    Trim["trimMessagesToFit()<br/>context window enforcement"]

    ChatMsgs --> PrepEntry
    PrepEntry --> ToSimple
    ToSimple --> Simple
    Simple --> RouteFormat

    RouteFormat -->|"'openai-style'"| OpenAIFn
    RouteFormat -->|"'anthropic-style'"| AnthropicFn
    RouteFormat -->|undefined| XMLFn

    OpenAIFn --> OpenAIMsg
    AnthropicFn --> AnthropicMsg
    XMLFn --> XMLMsg

    OpenAIMsg --> Trim
    AnthropicMsg --> Trim
    XMLMsg --> Trim
```

### Conversion by Tool Format

| Provider(s)          | `specialToolFormat` | Conversion Function          | Tool Serialization Format                              |
|---------------------|---------------------|-----------------------------|--------------------------------------------------------|
| OpenAI, Groq, Deepseek | `'openai-style'`    | `prepareMessages_openai_tools()`   | `tool_calls` array, each with function call and args JSON |
| Anthropic            | `'anthropic-style'` | `prepareMessages_anthropic_tools()` | `content` block array with `type: 'tool_use'` objects |
| Gemini               | `'gemini-style'`    | Native Gemini format          | `functionCall` property with name, args                |
| Ollama, vLLM, others | `undefined`         | `prepareMessages_XML_tools()`       | XML embedded in content string                           |

### Conversion Highlights

- **OpenAI tools** use `tool_calls` arrays for function call information, with arguments JSON stringified.
- **Anthropic** encodes tool invocation as specialized content blocks with types like `tool_use` and `tool_result`.
- **XML snippet conversion** serializes tools to XML tags (e.g., `<toolName><param>value</param></toolName>`), allowing providers without native tool support to parse tool calls embedded within generated text.

For instance, `prepareMessages_openai_tools()` converts assistant messages with tool calls to:

```json
{
  "role": "assistant",
  "tool_calls": [
    {
      "type": "function",
      "function": {
        "name": "read_file",
        "arguments": "{\"uri\": \"/path/to/file\"}"
      },
      "id": "toolcall123"
    }
  ]
}
```

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:72-105](),  
[src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:141-196](),  
[src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:199-239](),  
[src/vs/workbench/contrib/void/common/modelCapabilities.ts:169-171]()

---

## Provider Implementation Dispatch

The main process contains a routing map `sendLLMMessageToProviderImplementation` that dispatches LLM message requests to the appropriate function based on the configured provider name.

```mermaid
graph TB
    sendLLMMessage["sendLLMMessage() main entry"]
    DispatchMap["sendLLMMessageToProviderImplementation Map"]
    
    OpenAI["openAI:<br/>_sendOpenAICompatibleChat()<br/>_sendOpenAICompatibleFIM()"]
    Anthropic["anthropic:<br/>_sendAnthropicChat()<br/>_sendAnthropicFIM()"]
    Ollama["ollama:<br/>_sendOpenAICompatibleChat()<br/>_sendOpenAICompatibleFIM()"]
    Gemini["gemini:<br/>_sendGeminiChat()"]
    Groq["groq:<br/>_sendOpenAICompatibleChat()<br/>_sendOpenAICompatibleFIM()"]
    Deepseek["deepseek:<br/>_sendOpenAICompatibleChat()<br/>_sendOpenAICompatibleFIM()"]
    XAI["xAI:<br/>_sendOpenAICompatibleChat()<br/>_sendOpenAICompatibleFIM()"]
    Mistral["mistral:<br/>_sendMistralFIM()<br/>_sendOpenAICompatibleChat()"]

    sendLLMMessage --> DispatchMap
    DispatchMap --> OpenAI
    DispatchMap --> Anthropic
    DispatchMap --> Ollama
    DispatchMap --> Gemini
    DispatchMap --> Groq
    DispatchMap --> Deepseek
    DispatchMap --> XAI
    DispatchMap --> Mistral
```

- Most providers share OpenAI-compatible implementations for chat and FIM messaging via `_sendOpenAICompatibleChat` and `_sendOpenAICompatibleFIM`.
- Anthropic and Gemini have custom tailored code due to SDK differences.
- Mistral supports a special FIM function.

The dispatch implementations take parameters combining common callback registration, model and provider selection, and messages to send.

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:35-172]()

---

## Streaming and Callbacks

The service leverages callback-driven streaming for efficient UX.

### Callback Types

| Callback          | Invoked When         | Parameters                                          |
|-------------------|----------------------|--------------------------------------------------|
| `OnText`          | Each streaming chunk | `{fullText: string, fullReasoning: string, toolCall?: RawToolCallObj}` |
| `OnFinalMessage`  | Completion           | `{fullText: string, fullReasoning: string, toolCall?: RawToolCallObj, anthropicReasoning: AnthropicReasoning[] | null}` |
| `OnError`         | Error encountered    | `{message: string, fullError: Error | null}`      |
| `_setAborter`     | Provider ready with abort handler | `(fn: () => void) => void`                    |

```mermaid
graph TB
    ProviderImpl["_sendOpenAICompatibleChat()"]
    OnTextCB[OnText Callback]
    OnFinalCB[OnFinalMessage Callback]
    OnErrorCB[OnError Callback]
    SetAborterCB[_setAborter Callback]

    ProviderImpl --> OnTextCB
    ProviderImpl --> OnFinalCB
    ProviderImpl --> OnErrorCB
    ProviderImpl --> SetAborterCB
```

### Wrapping Callbacks

The main send function wraps callbacks to:

- Prevent firing after abort
- Capture telemetry metrics such as response length and time
- Log errors consistently

Pseudocode snippet for `onText` and `onFinalMessage` wrapping:

```typescript
let _didAbort = false;
let _fullTextSoFar = '';

const onText: OnText = params => {
  if (_didAbort) return;
  onText_(params);
  _fullTextSoFar = params.fullText;
};

const onFinalMessage: OnFinalMessage = params => {
  if (_didAbort) return;
  captureLLMEvent('LLM Response', {responseLength: params.fullText.length});
  onFinalMessage_(params);
};
```

### Streaming Examples

- **OpenAI-compatible streaming:** Uses SDK streaming iterator, accumulating deltas and tool calls, invoking `onText` with each partial update.

- **Anthropic streaming:** Uses event emitter to handle textual snapshot and specialized content blocks for reasoning, updating callbacks accordingly.

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:55-85](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:273-449](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:643-795]()

---

## Error Handling and Abort Mechanism

### Abort Flow

The service supports cancellation via an abort callback. The flow is:

```mermaid
sequenceDiagram
    participant User
    participant ServiceProxy
    participant IPCChannel
    participant MainHandler
    participant ProviderImpl

    User->>ServiceProxy: invoke onAbort()
    ServiceProxy->>IPCChannel: send abort request (requestId)
    IPCChannel->>MainHandler: receive abort event
    MainHandler->>ProviderImpl: call registered abort function
    ProviderImpl->>ProviderImpl: cancel ongoing network request
    MainHandler->>MainHandler: set _didAbort = true
    Note over MainHandler: future callbacks ignored
```

- The abort function is fire-and-forget, meaning no success confirmation.
- All streaming callbacks check `_didAbort` before invoking.
- Provider implementations expose cancel functions via `_setAborter`.

### Error Types and Handling

- Network failures with error messages enhanced to include endpoint information.
- Invalid provider names or unsupported features (e.g., FIM not supported by some providers) cause error callbacks.
- Parsing errors in tool messages do not fail whole requests but continue with partial data.

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:78-93]()

---

## Tool Calling Support and Streaming Tool Extraction

For LLMs without native tool calling support, Void embeds tool call information via XML in the message stream and extracts it incrementally.

```mermaid
graph TB
    StreamText["Streaming text chunks"]
    Wrapper["extractToolXMLWrapper()<br/>wrap onText/onFinalMessage"]
    Parser["parseXMLPrefixToToolCall()"]

    PartialTool["Partial RawToolCallObj {name, rawParams, doneParams, isDone: false}"]
    CompleteTool["Complete RawToolCallObj {isDone: true, id}"]

    OnTextNew["onText({fullText, toolCall?})"]
    OnFinalNew["onFinalMessage({fullText, toolCall?})"]

    StreamText --> Wrapper
    Wrapper --> Parser
    Parser --> PartialTool
    Parser --> CompleteTool
    PartialTool --> OnTextNew
    CompleteTool --> OnFinalNew
```

### RawToolCallObj Structure

```typescript
type RawToolCallObj = {
  name: ToolName;
  rawParams: Record<string, string>;
  doneParams: string[];
  id: string;           // UUID assigned when complete
  isDone: boolean;
};
```

### Parsing State Transitions

| Current State    | New Text              | Action                         | New State                          |
|------------------|-----------------------|--------------------------------|----------------------------------|
| No tool          | `<tool_name>`         | Create partial tool            | Tool with name, empty params, not done |
| Partial tool     | `<param>value</param>`| Add parameter                 | Update `rawParams`, `doneParams`    |
| Partial tool     | `</tool_name>`        | Mark tool done, assign id     | Tool complete, isDone = true        |

### Native Tool Calls

- **OpenAI**: Streaming deltas include `tool_calls` with function name and JSON-encoded args.
- **Anthropic**: Special content blocks with type `tool_use` in the stream are converted to `RawToolCallObj`.

Helper functions parse these streams into consistent `RawToolCallObj`.

### Key Parsing Functions

| Function                   | Location                      | Purpose                             |
|----------------------------|-------------------------------|-------------------------------------|
| `extractToolXMLWrapper()`  | extractGrammar.ts:145-260      | Wraps callbacks, parses XML tool tags live |
| `parseXMLPrefixToToolCall()` | extractGrammar.ts:70-143       | Parses XML chunk prefix into tool state |
| `rawToolCallObjOfParamsStr()` | sendLLMMessage.impl.ts:246-256 | Converts OpenAI tool call to `RawToolCallObj` |
| `rawToolCallObjOfAnthropicParams()` | sendLLMMessage.impl.ts:259-268 | Converts Anthropic block to `RawToolCallObj` |

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/extractGrammar.ts:62-260](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:246-268](), [src/vs/workbench/contrib/void/common/sendLLMMessageTypes.ts:84-90]()

---

## Context Window Management: Message Trimming

To ensure messages fit in model context windows, Void implements a trimming algorithm in `trimMessagesToFit()`.

```mermaid
graph TB
    InputMsgs["Input: LLMChatMessage[] messages"]
    ModelCaps["getModelCapabilities()"]
    ReservedOutputTokens["reservedOutputTokenSpace"]
    CalculateLen["Estimate total tokens<br/>(sum message content length / 4)"]
    CheckFit{"Total tokens ≤ (contextWindow - reservedOutputTokenSpace)?"}
    TrimLoop["While exceeding, remove oldest non-last user message"]
    OutputMsgs["Output: Trimmed message array"]

    InputMsgs --> ModelCaps
    ModelCaps --> ReservedOutputTokens
    InputMsgs --> CalculateLen
    CalculateLen --> CheckFit
    CheckFit -->|No| TrimLoop
    CheckFit -->|Yes| OutputMsgs
    TrimLoop --> CheckFit
```

### Algorithm Details

- Uses a conservative token estimate: 4 characters per token.
- Preserves:
  - The last user message (most relevant for context)
  - The system message if separate
  - Recent assistant messages as allowed by token budget
- Respects reasoning mode reserved tokens if enabled, via `getReservedOutputTokenSpace()`.

### Constants Used

| Constant       | Value | Description                      |
|----------------|-------|---------------------------------|
| `CHARS_PER_TOKEN` | 4     | Conservative character-to-token ratio |
| `TRIM_TO_LEN`  | 120   | Display length limit for trimmed content |

### Model Capability Context Limits Example

```typescript
{
  contextWindow: 200_000,
  reservedOutputTokenSpace: 8192,
  reasoningCapabilities: {
    reasoningReservedOutputTokenSpace: 8192,
    // ...
  }
}
```

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:23-46](), [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:244-331](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:163-192]()

---

## Service Registration and Proxy Channel

Void registers the `ILLMMessageService` as a singleton service using VS Code’s dependency injection pattern, implemented with an IPC proxy on the renderer side and real implementation on the main side.

```mermaid
graph LR
    Decorator["ILLMMessageService createDecorator()"]
    Interface["Interface Definition"]
    ProxyImpl["ProxyChannel sendLLMMessage()"]
    Registration["registerSingleton(impl)"]

    Decorator --> Interface
    Interface --> ProxyImpl
    ProxyImpl --> Registration
```

- Renderer code calls `ILLMMessageService.sendLLMMessage()` which uses the IPC proxy channel to send requests.
- Main process registers and runs the actual `sendLLMMessage()` implementation taking requests, dispatching to providers.

**Sources:** [src/vs/workbench/contrib/void/common/sendLLMMessageTypes.ts:1-215]()

---

## Key Code Entities Summary

| Entity/Function                   | Location                                             | Purpose                                                   |
|---------------------------------|-----------------------------------------------------|-----------------------------------------------------------|
| `ILLMMessageService`             | Common interfaces                                   | Service interface to send LLM messages                    |
| `sendLLMMessage()`               | electron-main/llmMessage/sendLLMMessage.ts          | Main dispatch function invoking provider implementations   |
| `sendLLMMessageToProviderImplementation` | electron-main/llmMessage/sendLLMMessage.impl.ts           | Map of provider names to implementations                   |
| `prepareLLMChatMessages()`       | browser/convertToLLMMessageService.ts               | Converts internal chat messages to provider-specific format |
| `prepareMessages_openai_tools()` | browser/convertToLLMMessageService.ts               | Converts messages to OpenAI tool call format               |
| `prepareMessages_anthropic_tools()` | browser/convertToLLMMessageService.ts               | Converts to Anthropic tool call format                      |
| `prepareMessages_XML_tools()`    | browser/convertToLLMMessageService.ts               | Converts tool calls to XML embedding                        |
| `extractToolXMLWrapper()`        | electron-main/llmMessage/extractGrammar.ts          | Wraps onText callbacks for XML tool call extraction        |
| `parseXMLPrefixToToolCall()`    | electron-main/llmMessage/extractGrammar.ts          | Parses XML content prefix to partial tool state            |
| `rawToolCallObjOfParamsStr()`   | electron-main/llmMessage/sendLLMMessage.impl.ts     | Converts OpenAI tool call params string to RawToolCallObj  |
| `rawToolCallObjOfAnthropicParams()` | electron-main/llmMessage/sendLLMMessage.impl.ts     | Converts Anthropic content block to RawToolCallObj         |

**Sources:**  
[src/vs/workbench/contrib/void/common/sendLLMMessageTypes.ts:1-215](),  
[src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:1-136](),  
[src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:1-663](),  
[src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:1-967](),  
[src/vs/workbench/contrib/void/electron-main/llmMessage/extractGrammar.ts:62-260]()

---

This page has fully detailed the design, key functions, data flow, and IPC mechanism behind Void’s LLM Message Service and provider abstraction layer, bridging natural language interactions in the UI to LLM provider calls in the main process with streaming, tool handling, and format conversion.

---

# Page: Tools Service and Terminal Integration

# Tools Service and Terminal Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



This document covers the tools system in Void, which enables AI agents to interact with the codebase through built-in tools (file operations, search, terminal commands) and external MCP (Model Context Protocol) servers. The system handles tool validation, execution, approval workflows, and terminal management.

For information about how tools are orchestrated within chat conversations, see [Chat Thread Service and Orchestration](#3.1). For MCP-specific implementation details, see [Model Context Protocol (MCP) Service](#3.6).

---

## Overview

The tools system provides two categories of capabilities:

**Built-in Tools**: Native operations implemented directly in Void:
- **Context gathering**: `read_file`, `ls_dir`, `get_dir_tree`, `search_pathnames_only`, `search_for_files`, `search_in_file`, `read_lint_errors`
- **File editing**: `create_file_or_folder`, `delete_file_or_folder`, `edit_file`, `rewrite_file`
- **Terminal operations**: `run_command`, `open_persistent_terminal`, `run_persistent_command`, `kill_persistent_terminal`

**MCP Tools**: External tools provided by MCP servers that extend Void's capabilities beyond built-in operations.

The system enforces approval policies for destructive operations (edits, terminal commands) and provides structured result formatting for LLM consumption.

Sources: [src/vs/workbench/contrib/void/browser/toolsService.ts:1-500](), [src/vs/workbench/contrib/void/common/prompt/prompts.ts:186-346](), [src/vs/workbench/contrib/void/common/toolsServiceTypes.ts:1-97]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Chat Thread Orchestration"
        ChatThreadService["IChatThreadService<br/>_runToolCall()"]
    end
    
    subgraph "Tools Service Layer"
        IToolsService["IToolsService"]
        ValidateParams["validateParams<br/>{read_file, edit_file, ...}"]
        CallTool["callTool<br/>{read_file, edit_file, ...}"]
        StringOfResult["stringOfResult<br/>{read_file, edit_file, ...}"]
    end
    
    subgraph "Terminal Service"
        ITerminalToolService["ITerminalToolService"]
        PersistentTerminals["persistentTerminalInstanceOfId<br/>Record<string, ITerminalInstance>"]
        TemporaryTerminals["temporaryTerminalInstanceOfId<br/>Record<string, ITerminalInstance>"]
        RunCommand["runCommand()"]
    end
    
    subgraph "MCP Integration"
        IMCPService["IMCPService"]
        MCPTools["getMCPTools()"]
        CallMCPTool["callMCPTool()"]
    end
    
    subgraph "VS Code Platform"
        IFileService["IFileService"]
        ISearchService["ISearchService"]
        ITerminalService["ITerminalService"]
        IMarkerService["IMarkerService"]
    end
    
    ChatThreadService --> IToolsService
    ChatThreadService --> IMCPService
    
    IToolsService --> ValidateParams
    IToolsService --> CallTool
    IToolsService --> StringOfResult
    
    CallTool --> IFileService
    CallTool --> ISearchService
    CallTool --> ITerminalToolService
    CallTool --> IMarkerService
    
    ITerminalToolService --> RunCommand
    ITerminalToolService --> PersistentTerminals
    ITerminalToolService --> TemporaryTerminals
    RunCommand --> ITerminalService
    
    IMCPService --> MCPTools
    IMCPService --> CallMCPTool
```

**Architecture: Tools Service Component Relationships**

The tools system follows a three-phase pattern: validation → execution → stringification. `ChatThreadService` orchestrates tool calls by invoking `IToolsService` for built-in tools or `IMCPService` for MCP tools. Built-in tools are validated through type-safe parameter validators, executed via VS Code platform services, and their results are stringified for LLM consumption.

Sources: [src/vs/workbench/contrib/void/browser/toolsService.ts:127-156](), [src/vs/workbench/contrib/void/browser/chatThreadService.ts:605-727]()

---

## Built-in Tools Implementation

### Tool Service Interface

The `IToolsService` interface defines three core operations for each built-in tool:

| Operation | Type | Purpose |
|-----------|------|---------|
| `validateParams` | `ValidateBuiltinParams` | Validates and transforms raw LLM parameters into typed parameters |
| `callTool` | `CallBuiltinTool` | Executes the tool with validated parameters, returns result and optional interruptor |
| `stringOfResult` | `BuiltinToolResultToString` | Converts typed result into string format for LLM |

These operations are implemented as discriminated unions indexed by tool name, ensuring type safety across the validation → execution → stringification pipeline.

Sources: [src/vs/workbench/contrib/void/browser/toolsService.ts:127-143]()

### Parameter Validation

```mermaid
graph LR
    RawParams["RawToolParamsObj<br/>{uri?: string, ...}"]
    Validators["Validation Functions"]
    ValidatedParams["BuiltinToolCallParams[T]<br/>{uri: URI, ...}"]
    
    ValidateURI["validateURI()<br/>→ URI"]
    ValidateStr["validateStr()<br/>→ string"]
    ValidateNum["validateNumber()<br/>→ number | null"]
    ValidateBool["validateBoolean()<br/>→ boolean"]
    ValidatePageNum["validatePageNum()<br/>→ number"]
    
    RawParams --> Validators
    Validators --> ValidateURI
    Validators --> ValidateStr
    Validators --> ValidateNum
    Validators --> ValidateBool
    Validators --> ValidatePageNum
    
    ValidateURI --> ValidatedParams
    ValidateStr --> ValidatedParams
    ValidateNum --> ValidatedParams
    ValidateBool --> ValidatedParams
    ValidatePageNum --> ValidatedParams
```

**Diagram: Parameter Validation Pipeline**

The validation layer transforms untyped LLM output into strongly-typed parameters. Key validators:

- **`validateURI()`**: Handles both local file paths (`/home/user/file.txt`) and remote URIs (`vscode-remote://ssh-remote+server/path`) by detecting the `://` scheme pattern [src/vs/workbench/contrib/void/browser/toolsService.ts:42-68]()
- **`validateStr()`**: Ensures non-null string values with error messages [src/vs/workbench/contrib/void/browser/toolsService.ts:34-38]()
- **`validateNumber()`**: Parses string or number inputs with fallback defaults [src/vs/workbench/contrib/void/browser/toolsService.ts:89-101]()
- **`validatePageNum()`**: Enforces integer page numbers ≥ 1 [src/vs/workbench/contrib/void/browser/toolsService.ts:81-87]()

Sources: [src/vs/workbench/contrib/void/browser/toolsService.ts:30-119]()

### Tool Execution Flow

```mermaid
sequenceDiagram
    participant CT as ChatThreadService
    participant TS as ToolsService
    participant Validator as validateParams[toolName]
    participant Executor as callTool[toolName]
    participant Platform as VS Code Services
    participant Stringifier as stringOfResult[toolName]
    
    CT->>TS: validateParams[toolName](rawParams)
    TS->>Validator: validate(rawParams)
    Validator-->>TS: validatedParams
    TS-->>CT: validatedParams
    
    CT->>TS: callTool[toolName](validatedParams)
    TS->>Executor: execute(validatedParams)
    Executor->>Platform: IFileService / ISearchService / etc
    Platform-->>Executor: raw result
    Executor-->>TS: {result, interruptTool?}
    TS-->>CT: {result, interruptTool?}
    
    CT->>TS: stringOfResult[toolName](params, result)
    TS->>Stringifier: stringify(params, result)
    Stringifier-->>TS: string
    TS-->>CT: string
```

**Sequence: Tool Execution Phases**

The execution flow separates concerns:
1. **Validation**: Throws on invalid parameters before execution begins
2. **Execution**: Returns Promise of result plus optional interrupt function for cancellation
3. **Stringification**: Formats results for LLM consumption, handling pagination and truncation

Sources: [src/vs/workbench/contrib/void/browser/chatThreadService.ts:622-727](), [src/vs/workbench/contrib/void/browser/toolsService.ts:296-593]()

---

## Terminal Integration

### Terminal Types

Void manages two distinct terminal types:

| Type | Lifetime | Visibility | Use Case | Implementation |
|------|----------|------------|----------|----------------|
| **Persistent** | User-controlled | Visible in panel | Long-running processes (dev servers) | `persistentTerminalInstanceOfId` |
| **Temporary** | Single command | Hidden | One-off commands | `temporaryTerminalInstanceOfId` |

Persistent terminals are named `"Void Agent"` or `"Void Agent (N)"` and remain open until explicitly killed. Temporary terminals auto-dispose after command completion.

Sources: [src/vs/workbench/contrib/void/browser/terminalToolService.ts:55-72](), [src/vs/workbench/contrib/void/browser/terminalToolService.ts:165-263]()

### Terminal Command Execution

```mermaid
graph TB
    subgraph "Command Types"
        RunCommand["run_command<br/>Temporary Terminal"]
        RunPersistent["run_persistent_command<br/>Existing Persistent Terminal"]
        OpenPersistent["open_persistent_terminal<br/>Create Persistent Terminal"]
    end
    
    subgraph "Terminal Management"
        CreateTerminal["_createTerminal()<br/>options: {cwd, config, hidden}"]
        GetTerminal["getTemporaryTerminal() /<br/>getPersistentTerminal()"]
        KillTerminal["killPersistentTerminal()"]
    end
    
    subgraph "Command Execution"
        WriteCommand["terminal.sendText(command)"]
        WaitForOutput["onData + timeout logic"]
        ProcessOutput["removeAnsiEscapeCodes()"]
        CheckComplete["exitCode detection"]
    end
    
    subgraph "Result Types"
        Timeout["TerminalResolveReason<br/>{type: 'timeout'}"]
        Done["TerminalResolveReason<br/>{type: 'done', exitCode}"]
    end
    
    RunCommand --> CreateTerminal
    RunPersistent --> GetTerminal
    OpenPersistent --> CreateTerminal
    
    CreateTerminal --> WriteCommand
    GetTerminal --> WriteCommand
    
    WriteCommand --> WaitForOutput
    WaitForOutput --> ProcessOutput
    ProcessOutput --> CheckComplete
    
    CheckComplete --> Timeout
    CheckComplete --> Done
    
    KillTerminal --> GetTerminal
```

**Diagram: Terminal Command Execution Flow**

Terminal command execution follows these steps:

1. **Terminal Acquisition**: Temporary commands create hidden terminals; persistent commands use existing terminals by ID
2. **Command Transmission**: `terminal.sendText(command, { shouldExecute: true })` sends command [src/vs/workbench/contrib/void/browser/terminalToolService.ts:266-301]()
3. **Output Capture**: Listens to `terminal.onData()` events, accumulating output with ANSI escape code removal [src/vs/workbench/contrib/void/browser/terminalToolService.ts:302-350]()
4. **Completion Detection**: 
   - **Timeout path**: Resolves after `MAX_TERMINAL_INACTIVE_TIME` (8 seconds) of no output [src/vs/workbench/contrib/void/common/prompt/prompts.ts:30]()
   - **Done path**: Detects completion marker from shell integration [src/vs/workbench/contrib/void/browser/terminalToolService.ts:334-339]()
5. **Result Truncation**: Limits output to `MAX_TERMINAL_CHARS` (100,000 characters) [src/vs/workbench/contrib/void/common/prompt/prompts.ts:29]()

Sources: [src/vs/workbench/contrib/void/browser/terminalToolService.ts:265-388]()

### Terminal Tool Definitions

```typescript
// Tool definitions from prompts.ts
run_command: {
  name: 'run_command',
  description: 'Runs a terminal command and waits for result (times out after 8s)',
  params: {
    command: { description: 'The terminal command to run.' },
    cwd: { description: 'Optional. The directory in which to run.' },
  }
}

run_persistent_command: {
  name: 'run_persistent_command',
  description: 'Runs command in persistent terminal (returns after 5s, continues in background)',
  params: {
    command: { description: 'The terminal command to run.' },
    persistent_terminal_id: { description: 'The ID from open_persistent_terminal.' }
  }
}

open_persistent_terminal: {
  name: 'open_persistent_terminal',
  description: 'Opens terminal for indefinite processes like dev servers',
  params: {
    cwd: { description: 'Optional. The directory for the terminal.' }
  }
}
```

Sources: [src/vs/workbench/contrib/void/common/prompt/prompts.ts:306-332]()

---

## Tool Approval System

### Approval Types

The approval system categorizes tools by their potential impact:

| Approval Type | Tools | Default Behavior | Purpose |
|---------------|-------|------------------|---------|
| **None** (auto-execute) | `read_file`, `ls_dir`, `search_*`, `read_lint_errors` | Always executes | Read-only operations |
| **`'edits'`** | `create_file_or_folder`, `delete_file_or_folder`, `edit_file`, `rewrite_file` | Requires approval | Destructive file operations |
| **`'terminal'`** | `run_command`, `run_persistent_command`, `open_persistent_terminal`, `kill_persistent_terminal` | Requires approval | Shell command execution |
| **`'MCP tools'`** | All MCP tools | Requires approval | External tool execution |

Users can configure auto-approval per category in settings: `globalSettings.autoApprove[approvalType]`

Sources: [src/vs/workbench/contrib/void/common/toolsServiceTypes.ts:21-39](), [src/vs/workbench/contrib/void/browser/chatThreadService.ts:640-652]()

### Approval Flow

```mermaid
stateDiagram-v2
    [*] --> ValidateParams
    ValidateParams --> CheckApproval: params validated
    ValidateParams --> InvalidParams: validation error
    
    CheckApproval --> AutoExecute: no approval needed<br/>OR auto-approve enabled
    CheckApproval --> AwaitingUser: approval required
    
    AwaitingUser --> UserApproves: approveLatestToolRequest()
    AwaitingUser --> UserRejects: rejectLatestToolRequest()
    
    UserApproves --> ExecuteTool
    UserRejects --> ToolRejected
    AutoExecute --> ExecuteTool
    
    ExecuteTool --> ToolSuccess: result received
    ExecuteTool --> ToolError: exception thrown
    
    ToolSuccess --> StringifyResult
    ToolError --> StringifyError
    StringifyResult --> [*]
    StringifyError --> [*]
    ToolRejected --> [*]
    InvalidParams --> [*]
```

**State Machine: Tool Approval and Execution**

The approval flow is managed in `ChatThreadService._runToolCall()`:

1. **Validation Phase**: Parameters validated, throws on error [src/vs/workbench/contrib/void/browser/chatThreadService.ts:623-637]()
2. **Checkpoint Phase**: For edit tools, creates checkpoint before execution [src/vs/workbench/contrib/void/browser/chatThreadService.ts:639-640]()
3. **Approval Check**: 
   - Determines `approvalType` from `approvalTypeOfBuiltinToolName` [src/vs/workbench/contrib/void/browser/chatThreadService.ts:644]()
   - Checks `autoApprove[approvalType]` setting [src/vs/workbench/contrib/void/browser/chatThreadService.ts:646]()
   - If not auto-approved, adds `tool_request` message and returns `{awaitingUserApproval: true}` [src/vs/workbench/contrib/void/browser/chatThreadService.ts:648-651]()
4. **Execution Phase**: Validated and approved tools execute with interrupt support [src/vs/workbench/contrib/void/browser/chatThreadService.ts:663-696]()

Sources: [src/vs/workbench/contrib/void/browser/chatThreadService.ts:605-727]()

---

## Tool Result Formatting

### Pagination System

Many tools support pagination to handle large result sets:

```typescript
// Pagination parameters (consistent across tools)
page_number: { description: 'Optional. The page number of the result. Default is 1.' }

// Result format includes pagination metadata
type PaginatedResult = {
  data: T[],
  hasNextPage: boolean,
  hasPrevPage?: boolean,
  itemsRemaining?: number
}
```

**Paginated Tools**:
- **`read_file`**: `MAX_FILE_CHARS_PAGE` = 500,000 chars per page [src/vs/workbench/contrib/void/common/prompt/prompts.ts:25]()
- **`ls_dir`**: `MAX_CHILDREN_URIs_PAGE` = 500 items per page [src/vs/workbench/contrib/void/common/prompt/prompts.ts:26]()
- **`search_pathnames_only`**, **`search_for_files`**: Paginate search results

Sources: [src/vs/workbench/contrib/void/common/prompt/prompts.ts:19-26](), [src/vs/workbench/contrib/void/browser/toolsService.ts:296-450]()

### Result String Formatting

```mermaid
graph TD
    ToolResult["Tool Result<br/>(typed)"]
    
    ReadFile["read_file<br/>{fileContents, totalFileLen,<br/>hasNextPage, totalNumLines}"]
    LsDir["ls_dir<br/>{children: ShallowDirectoryItem[],<br/>hasNextPage, itemsRemaining}"]
    SearchFiles["search_for_files<br/>{uris: URI[], hasNextPage}"]
    EditFile["edit_file<br/>{lintErrors: LintErrorItem[]}"]
    RunCmd["run_command<br/>{result: string,<br/>resolveReason}"]
    
    ToolResult --> ReadFile
    ToolResult --> LsDir
    ToolResult --> SearchFiles
    ToolResult --> EditFile
    ToolResult --> RunCmd
    
    ReadFile --> FormatFileOutput["File output with<br/>line count, page info"]
    LsDir --> FormatDirOutput["Folder tree with<br/>file/folder indicators"]
    SearchFiles --> FormatPathsOutput["URI list with<br/>pagination info"]
    EditFile --> FormatLintOutput["Lint error list<br/>or success message"]
    RunCmd --> FormatTermOutput["Command output with<br/>exit code/timeout info"]
```

**Diagram: Result Stringification by Tool Type**

The `stringOfResult` functions format typed results for LLM consumption:

**File Operations**:
- `read_file`: Includes line numbers, file length, and pagination indicators [src/vs/workbench/contrib/void/browser/toolsService.ts:593]()
- `ls_dir`: Formats as tree with `📁` (folders) and `📄` (files) indicators [src/vs/workbench/contrib/void/browser/toolsService.ts:593]()
- `search_pathnames_only` / `search_for_files`: Lists matching URIs with relative paths [src/vs/workbench/contrib/void/browser/toolsService.ts:593]()

**Edit Operations**:
- `edit_file` / `rewrite_file`: Returns lint errors if present, else success message [src/vs/workbench/contrib/void/browser/toolsService.ts:593]()

**Terminal Operations**:
- `run_command`: Includes output, exit code, and resolve reason (timeout/done) [src/vs/workbench/contrib/void/browser/toolsService.ts:593]()

Sources: [src/vs/workbench/contrib/void/browser/toolsService.ts:593]()

---

## Tool Result UI Display

### Tool Message Components

The UI renders tool results in the chat sidebar using specialized React components:

```mermaid
graph TB
    ToolMessage["ToolMessage<br/>{role: 'tool', type, name, params, result}"]
    
    ToolHeaderWrapper["ToolHeaderWrapper<br/>Expandable header with icon, title, status"]
    
    ReadToolUI["Read Tool Display<br/>- Expandable code preview<br/>- Jump to file button<br/>- Copy button"]
    
    EditToolUI["Edit Tool Display<br/>- DiffEditor preview<br/>- Apply/reject buttons<br/>- Lint error list"]
    
    TerminalToolUI["Terminal Tool Display<br/>- Command output<br/>- Exit code indicator<br/>- Jump to terminal button"]
    
    ToolMessage --> ToolHeaderWrapper
    
    ToolHeaderWrapper --> ReadToolUI
    ToolHeaderWrapper --> EditToolUI
    ToolHeaderWrapper --> TerminalToolUI
```

**Diagram: Tool Result UI Component Hierarchy**

Tool results are displayed in `SidebarChat.tsx` using a discriminated union pattern:

**Read Tools** (`read_file`, `ls_dir`, `search_*`):
- Collapsible code blocks with syntax highlighting [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:1261-1358]()
- "Jump to file" button for opening referenced files
- Copy buttons for code snippets

**Edit Tools** (`edit_file`, `rewrite_file`):
- Inline diff editor showing original → modified changes [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:906-976]()
- Apply/reject buttons with streaming state indicators
- Lint error display if validation fails [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:958-963]()

**Terminal Tools** (`run_command`, etc):
- Command string with shell icon
- Output display with ANSI code handling
- Exit code or timeout indicator [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:1359-1450]()

Sources: [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:906-1450]()

### Tool Status Indicators

```typescript
// Tool message types indicate execution state
type ToolMessage = 
  | {type: 'invalid_params', result: null}       // Validation failed
  | {type: 'tool_request', result: null}         // Awaiting approval
  | {type: 'running_now', result: null}          // Currently executing
  | {type: 'tool_error', result: string}         // Execution failed
  | {type: 'success', result: ToolResult}        // Completed successfully
  | {type: 'rejected', result: null}             // User rejected
```

UI indicators:
- **⚠️ Alert triangle**: Error state
- **🚫 Ban icon**: Rejected by user
- **⏳ Loading spinner**: Running now
- **✅ Success state**: Completed successfully

Sources: [src/vs/workbench/contrib/void/common/chatThreadServiceTypes.ts:11-28](), [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:781-902]()

---

## MCP Tool Integration

### MCP Tool Flow

```mermaid
sequenceDiagram
    participant CT as ChatThreadService
    participant TS as ToolsService
    participant MCP as MCPService
    participant Server as MCP Server<br/>(stdio/HTTP/SSE)
    
    CT->>TS: Determine if builtin tool
    TS-->>CT: Not builtin (isABuiltinToolName = false)
    
    CT->>MCP: validateParams (pass-through)
    MCP-->>CT: RawToolParamsObj
    
    CT->>MCP: callMCPTool({serverName, toolName, params})
    MCP->>Server: Execute via transport
    Server-->>MCP: RawMCPToolCall
    MCP-->>CT: {result: RawMCPToolCall}
    
    CT->>MCP: stringifyResult(result)
    MCP-->>CT: Formatted string
```

**Sequence: MCP Tool Execution vs Built-in Tools**

MCP tools bypass the `ToolsService` validation/execution pipeline:

1. **Tool Detection**: `isABuiltinToolName()` determines routing [src/vs/workbench/contrib/void/common/prompt/prompts.ts:352-355]()
2. **Parameter Handling**: MCP tools receive raw parameters without validation [src/vs/workbench/contrib/void/browser/chatThreadService.ts:629-630]()
3. **Execution**: `IMCPService.callMCPTool()` handles transport-specific communication [src/vs/workbench/contrib/void/browser/chatThreadService.ts:691-695]()
4. **Result Formatting**: `stringifyResult()` handles text, images, and embedded resources [src/vs/workbench/contrib/void/browser/toolsService.ts:593]()

MCP tools automatically require approval (classified as `'MCP tools'` approval type).

Sources: [src/vs/workbench/contrib/void/browser/chatThreadService.ts:619-726](), [src/vs/workbench/contrib/void/browser/toolsService.ts:593]()

### Tool Definition Format

Tools are defined using a unified format for both built-in and MCP tools:

```typescript
type InternalToolInfo = {
  name: string,
  description: string,
  params: {
    [paramName: string]: { description: string }
  },
  mcpServerName?: string  // Only for MCP tools
}

// Built-in tool example
const read_file: InternalToolInfo = {
  name: 'read_file',
  description: 'Returns full contents of a given file.',
  params: {
    uri: { description: 'The FULL path to the file.' },
    start_line: { description: 'Optional. Defaults to beginning of file.' },
    end_line: { description: 'Optional. Defaults to end of file.' },
    page_number: { description: 'Optional. The page number. Default is 1.' }
  }
}
```

The `availableTools()` function merges built-in and MCP tools based on chat mode:
- **`'normal'`**: No tools
- **`'gather'`**: Read-only built-in tools (no edit/terminal)
- **`'agent'`**: All built-in tools + all MCP tools

Sources: [src/vs/workbench/contrib/void/common/prompt/prompts.ts:144-378]()

---

## Summary Table: Natural Language Concepts and Code Entities

| Concept                         | Code Entity / Symbol                          | File / Location                               |
|--------------------------------|----------------------------------------------|-----------------------------------------------|
| Tool validation                | `validateParams[toolName]`, `ValidateBuiltinParams` | `toolsService.ts:127-156`                      |
| Tool execution                 | `callTool[toolName]`, `CallBuiltinTool`       | `toolsService.ts:300-600`                       |
| Result stringification         | `stringOfResult[toolName]`, `BuiltinToolResultToString` | `toolsService.ts:601-900`                      |
| Terminal management            | `ITerminalToolService`, `TerminalToolService`, persistent and temporary terminal maps | `terminalToolService.ts:40-300`              |
| Terminal command execution    | `runCommand()`, `_createTerminal()`, `terminal.sendText` | `terminalToolService.ts:210-350`              |
| Tool approval flow             | `_runToolCall()`, `approvalTypeOfBuiltinToolName`       | `chatThreadService.ts:605-727`                 |
| MCP tool integration           | `IMCPService`, `callMCPTool()`, `getMCPTools()`          | `chatThreadService.ts:619-726`, `prompts.ts`  |
| Tool definitions               | `builtinTools: Record<string, InternalToolInfo>`         | `prompts.ts:140-370`                           |

---

Sources:  
[src/vs/workbench/contrib/void/browser/toolsService.ts:1-593](),  
[src/vs/workbench/contrib/void/browser/terminalToolService.ts:1-388](),  
[src/vs/workbench/contrib/void/common/toolsServiceTypes.ts:1-97](),  
[src/vs/workbench/contrib/void/common/prompt/prompts.ts:1-600](),  
[src/vs/workbench/contrib/void/browser/chatThreadService.ts:605-727](),  
[src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/SidebarChat.tsx:780-1450]()

---

# Page: Autocomplete Service

# Autocomplete Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

The Autocomplete Service provides inline, AI-powered code completions via the editor's native inline completions API. It generates suggestions using Fill-in-the-Middle (FIM) prompts sent to LLM providers, implements an LRU cache per document to reduce redundant requests, and applies extensive preprocessing and postprocessing to improve suggestion quality. The service operates with a 500ms debounce and limits concurrent requests per document to avoid overloading the LLM.

Related pages:
- For user-triggered edits, see page 2.3 (Quick Edit)
- For LLM provider integration, see page 4 (LLM Integration)
- For model selection and configuration, see page 2.2 (Settings and Model Selection)

**Sources:**  
[src/vs/workbench/contrib/void/browser/autocompleteService.ts:1-947]()

## System Architecture

The `AutocompleteService` class implements `IAutocompleteService` and is registered as a workbench contribution at `WorkbenchPhase.BlockRestore` [src/vs/workbench/contrib/void/browser/autocompleteService.ts:947](). It registers an inline completions provider via `ILanguageFeaturesService` for all languages (`'*'` selector) [src/vs/workbench/contrib/void/browser/autocompleteService.ts:635-644]().

**Code Entity Architecture**

```mermaid
graph TB
    subgraph "VS Code Integration Layer"
        ILanguageFeaturesService["ILanguageFeaturesService"]
        inlineCompletionsProvider["inlineCompletionsProvider.register('*', ...)"]
    end

    subgraph "AutocompleteService Class"
        constructor["constructor()"]
        _provideInlineCompletionItems["_provideInlineCompletionItems()"]
        _autocompletionsOfDocument["_autocompletionsOfDocument:<br/>Map<uri, LRUCache>"]
        _autocompletionId["_autocompletionId: number"]
    end

    subgraph "Caching and Matching"
        LRUCache["LRUCache<number, Autocompletion>"]
        getAutocompletionMatchup["getAutocompletionMatchup()"]
        removeLeftTabsAndTrimEnds["removeLeftTabsAndTrimEnds()"]
    end

    subgraph "Prediction Logic"
        getCompletionOptions["getCompletionOptions()"]
        AutocompletionPredictionType["AutocompletionPredictionType"]
    end

    subgraph "Postprocessing"
        postprocessAutocompletion["postprocessAutocompletion()"]
        processStartAndEndSpaces["processStartAndEndSpaces()"]
        getStringUpToUnbalancedClosingParenthesis["getStringUpToUnbalancedClosingParenthesis()"]
    end

    subgraph "Service Dependencies"
        ILLMMessageService["ILLMMessageService"]
        IConvertToLLMMessageService["IConvertToLLMMessageService"]
        IVoidSettingsService["IVoidSettingsService"]
    end

    constructor --> inlineCompletionsProvider
    inlineCompletionsProvider --> _provideInlineCompletionItems
    _provideInlineCompletionItems --> _autocompletionsOfDocument
    _provideInlineCompletionItems --> getAutocompletionMatchup
    _provideInlineCompletionItems --> getCompletionOptions
    _provideInlineCompletionItems --> ILLMMessageService
    _autocompletionsOfDocument --> LRUCache
    LRUCache --> getAutocompletionMatchup
    getAutocompletionMatchup --> removeLeftTabsAndTrimEnds
    getCompletionOptions --> AutocompletionPredictionType
    _provideInlineCompletionItems --> postprocessAutocompletion
    postprocessAutocompletion --> processStartAndEndSpaces
    postprocessAutocompletion --> getStringUpToUnbalancedClosingParenthesis
    ILLMMessageService --> IConvertToLLMMessageService
    _provideInlineCompletionItems --> IVoidSettingsService
```

**Sources:**  
[src/vs/workbench/contrib/void/browser/autocompleteService.ts:618-663](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:902-942](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:947]()

## Completion Types and Prediction Logic

The Autocomplete Service selects the completion strategy based on the cursor position and the surrounding code context. The main types are defined in `AutocompletionPredictionType` [src/vs/workbench/contrib/void/browser/autocompleteService.ts:146-151]().

| Completion Type                | Trigger Condition                                      | Description                        |
|-------------------------------|--------------------------------------------------------|------------------------------------|
| `single-line-fill-middle`      | Cursor in middle of line with prefix                   | Completes between existing code    |
| `single-line-redo-suffix`      | Suffix ≤ 3 chars, has prefix                          | Rewrites line ending               |
| `multi-line-start-on-next-line`| Just accepted completion, empty suffix                 | Continues on next line             |
| `do-not-predict`               | No prefix on line                                     | Skips completion                   |

**Prediction Type Selection Logic**

```mermaid
flowchart TD
    "START"["getCompletionOptions"]
    "ACCEPTED"{"justAcceptedAutocompletion && isLineSuffixEmpty"}
    "EMPTY"{"isLineEmpty"}
    "SHORT_SUFFIX"{"suffixToTheRightOfCursor.length <= 3"}
    "HAS_PREFIX"{"!isLinePrefixEmpty"}

    "MULTILINE"["multi-line-start-on-next-line"]
    "FILL_MIDDLE1"["single-line-fill-middle"]
    "REDO_SUFFIX"["single-line-redo-suffix"]
    "FILL_MIDDLE2"["single-line-fill-middle"]
    "NO_PREDICT"["do-not-predict"]

    "START" --> "ACCEPTED"
    "ACCEPTED" -- Yes --> "MULTILINE"
    "ACCEPTED" -- No --> "EMPTY"
    "EMPTY" -- Yes --> "FILL_MIDDLE1"
    "EMPTY" -- No --> "SHORT_SUFFIX"
    "SHORT_SUFFIX" -- Yes --> "REDO_SUFFIX"
    "SHORT_SUFFIX" -- No --> "HAS_PREFIX"
    "HAS_PREFIX" -- Yes --> "FILL_MIDDLE2"
    "HAS_PREFIX" -- No --> "NO_PREDICT"
```

**Sources:**  
[src/vs/workbench/contrib/void/browser/autocompleteService.ts:536-610](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:146-151]()

## Caching System

The Autocomplete Service uses a per-document `LRUCache` to store and reuse recent completions [src/vs/workbench/contrib/void/browser/autocompleteService.ts:627]().

### Cache Structure

```mermaid
classDiagram
    class "AutocompleteService" {
        -_autocompletionsOfDocument: Map<string, LRUCache<number, Autocompletion>>
        -_autocompletionId: number
        +MAX_CACHE_SIZE: 20
        +MAX_PENDING_REQUESTS: 2
    }
    class "LRUCache" {
        +items: Map<K, V>
        -keyOrder: K[]
        -maxSize: number
        -disposeCallback: function
        +set(key, value)
        +delete(key): boolean
        +clear()
        +has(key): boolean
    }
    class "Autocompletion" {
        +id: number
        +prefix: string
        +suffix: string
        +llmPrefix: string
        +llmSuffix: string
        +startTime: number
        +endTime: number | undefined
        +status: "pending" | "finished" | "error"
        +type: AutocompletionPredictionType
        +llmPromise: Promise<string> | undefined
        +insertText: string
        +requestId: string | null
    }

    "AutocompleteService" --> "LRUCache" : "per document"
    "LRUCache" --> "Autocompletion" : "stores"
```

### Cache Matching Algorithm

The `getAutocompletionMatchup` function determines if a cached completion can be reused for the current prefix [src/vs/workbench/contrib/void/browser/autocompleteService.ts:460-526](). It returns `AutocompletionMatchupBounds` indicating where in the cached `insertText` to begin displaying.

**Cache Matchup Logic**

```mermaid
graph TD
    Start["getAutocompletionMatchup(autocompletion, currentPrefix)"]
    Normalize["llmPrefix = removeLeftTabsAndTrimEnds(currentPrefix)"]
    CheckCache["Is llmPrefix === autocompletion.llmPrefix?"]
    ExactMatch["Return {startIdx: 0, exactMatch: true}"]
    CheckSubseq["Is currentPrefix subsequence of<br/>autocompletion.prefix + autocompletion.insertText?"]
    FindStart["Find startIdx where subsequence match begins<br/>in insertText"]
    PartialMatch["Return {startIdx, exactMatch: false}"]
    NoMatch["Return null"]

    Start --> Normalize
    Normalize --> CheckCache
    CheckCache -- "Yes" --> ExactMatch
    CheckCache -- "No" --> CheckSubseq
    CheckSubseq -- "Yes" --> FindStart
    FindStart --> PartialMatch
    CheckSubseq -- "No" --> NoMatch
```

**Subsequence Matching**

The function `getIsSubsequence` [src/vs/workbench/contrib/void/browser/autocompleteService.ts:213-231]() checks if `currentPrefix` is a subsequence of `storedPrefix + insertText`. This allows cache reuse even when the user has typed additional characters that appear later in the completion.

Example:
- Cached prefix: `"const x = "`
- Cached insertText: `"useState()"`
- Current prefix: `"const x = useS"`
- Result: Match found (subsequence), startIdx points to `"tate()"`

**Sources:**  
[src/vs/workbench/contrib/void/browser/autocompleteService.ts:460-526](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:213-231](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:627]()

## LLM Integration

The Autocomplete Service communicates with the LLM infrastructure to generate completions using Fill-in-the-Middle (FIM) prompting.

### FIM Message Construction and Flow

**Fill-in-the-Middle Request Sequence**

```mermaid
sequenceDiagram
    participant _provideInlineCompletionItems
    participant IVoidSettingsService
    participant getCompletionOptions
    participant IConvertToLLMMessageService
    participant ILLMMessageService
    participant Provider

    _provideInlineCompletionItems->>IVoidSettingsService: getValidatedState()
    IVoidSettingsService-->>_provideInlineCompletionItems: modelSelectionOfFeature['Autocomplete']
    _provideInlineCompletionItems->>getCompletionOptions: Determine prediction type
    getCompletionOptions-->>_provideInlineCompletionItems: {type, llmPrefix, llmSuffix, stopTokens}
    _provideInlineCompletionItems->>IConvertToLLMMessageService: prepareFIMMessage({prefix, suffix, stopTokens})
    IConvertToLLMMessageService-->>_provideInlineCompletionItems: LLMFIMMessage
    _provideInlineCompletionItems->>ILLMMessageService: sendLLMMessage(FIMMessage, callbacks)
    ILLMMessageService->>Provider: API request with FIM format
    Provider-->>ILLMMessageService: Stream response
    ILLMMessageService-->>_provideInlineCompletionItems: onFinalMessage({fullText})
    _provideInlineCompletionItems->>_provideInlineCompletionItems: processStartAndEndSpaces(fullText)
    _provideInlineCompletionItems->>_provideInlineCompletionItems: Store in cache with status='finished'
```

**FIM Message Structure**

The `LLMFIMMessage` contains:

| Field | Source | Processing |
|-------|--------|------------|
| `prefix` | Up to 25 lines before cursor | From `textModel.getValueInRange()` [src/vs/workbench/contrib/void/browser/autocompleteService.ts:800-812]() |
| `suffix` | Up to 25 lines after cursor | From `textModel.getValueInRange()` [src/vs/workbench/contrib/void/browser/autocompleteService.ts:800-812]() |
| `stopTokens` | Depends on prediction type | `['\n']` for single-line, `['\n\n']` for multi-line [src/vs/workbench/contrib/void/browser/autocompleteService.ts:536-610]() |

Stop tokens prevent the LLM from generating beyond the intended scope (e.g., stopping at first newline for single-line completions).

**Sources:**  
[src/vs/workbench/contrib/void/browser/autocompleteService.ts:792-867](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:800-812](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:536-610]()

## Text Processing Pipeline

The Autocomplete Service applies several preprocessing and postprocessing steps to improve completion quality.

### Preprocessing: From Editor State to FIM Message

```mermaid
graph TB
    EditorText["Editor Text Model (ITextModel)"]
    getPrefixAndSuffixInfo["getPrefixAndSuffixInfo(position)"]
    PrefixSuffixInfo["prefix, suffix,<br/>prefixToTheLeftOfCursor,<br/>suffixToTheRightOfCursor"]
    removeLeftTabsAndTrimEnds["removeLeftTabsAndTrimEnds()"]
    TrimmedPrefix["llmPrefix (cached key)"]
    GetLines["Take up to 25 lines<br/>before and after cursor"]
    FIMMessage["LLMFIMMessage<br/>{prefix, suffix, stopTokens}"]

    EditorText --> getPrefixAndSuffixInfo
    getPrefixAndSuffixInfo --> PrefixSuffixInfo
    PrefixSuffixInfo --> removeLeftTabsAndTrimEnds
    removeLeftTabsAndTrimEnds --> TrimmedPrefix
    PrefixSuffixInfo --> GetLines
    GetLines --> FIMMessage
```

The `removeLeftTabsAndTrimEnds` function [src/vs/workbench/contrib/void/browser/autocompleteService.ts:192-205]() serves two purposes:
1. Removes leading tabs from each line to improve cache hit rate.
2. Trims trailing whitespace except for a single trailing newline.

**Sources:**  
[src/vs/workbench/contrib/void/browser/autocompleteService.ts:192-205](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:800-812](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:536-610]()

### Postprocessing: From LLM Response to Insert Text

```mermaid
graph TB
    LLMResponse["onFinalMessage({fullText})"]
    ExtractCode["extractCodeFromRegular()<br/>Remove markdown fences"]
    ProcessSpaces["processStartAndEndSpaces()<br/>Preserve max 1 leading/trailing space"]
    StoreInsertion["Store insertText in<br/>Autocompletion object"]
    GetMatchup["getAutocompletionMatchup()<br/>Find matching prefix chars"]
    Postprocess["postprocessAutocompletion()"]
    
    subgraph "postprocessAutocompletion() Steps"
        RemoveExtraSpaces["Remove leading spaces<br/>if user added space"]
        RemoveNewlines["Remove leading newlines<br/>on blank line"]
        TrimToMatch["Trim to matching char<br/>for single-line-fill-middle"]
        TrimToNewline["Trim to first newline<br/>for single-line completions"]
    end
    
    BalanceParens["getStringUpToUnbalancedClosingParenthesis()<br/>Trim at first unbalanced )]}"]
    FinalText["Final insertText returned<br/>as InlineCompletion"]

    LLMResponse --> ExtractCode
    ExtractCode --> ProcessSpaces
    ProcessSpaces --> StoreInsertion
    StoreInsertion --> GetMatchup
    GetMatchup --> Postprocess
    Postprocess --> RemoveExtraSpaces
    RemoveExtraSpaces --> RemoveNewlines
    RemoveNewlines --> TrimToMatch
    TrimToMatch --> TrimToNewline
    TrimToNewline --> BalanceParens
    BalanceParens --> FinalText
```

Key postprocessing algorithms:

| Function | Purpose | Example |
|----------|---------|---------|
| `extractCodeFromRegular` | Removes markdown code fences from LLM output [src/vs/workbench/contrib/void/browser/autocompleteService.ts:174-189]() | ` ```js\ncode\n``` ` → `code` |
| `processStartAndEndSpaces` | Normalizes whitespace to at most 1 leading/trailing space [src/vs/workbench/contrib/void/browser/autocompleteService.ts:234-267]() | `"  text  "` → `" text "` |
| `getStringUpToUnbalancedClosingParenthesis` | Prevents suggesting unmatched closing brackets [src/vs/workbench/contrib/void/browser/autocompleteService.ts:365-394]() | `"foo())bar"` with prefix `"fn("` → `"foo()"` |
| `postprocessAutocompletion` | Context-aware trimming based on cursor position and prediction type [src/vs/workbench/contrib/void/browser/autocompleteService.ts:270-363]() | Stops at matching chars, removes blank-line newlines |

**Sources:**  
[src/vs/workbench/contrib/void/browser/autocompleteService.ts:174-189](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:234-267](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:270-363](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:365-394]()

## Editor Integration and Lifecycle

The Autocomplete Service is registered as a workbench contribution and integrates with the editor's inline completion system [src/vs/workbench/contrib/void/browser/autocompleteService.ts:947]().

### Registration and Callbacks

```mermaid
graph TB
    "registerWorkbenchContribution2"["registerWorkbenchContribution2(AutocompleteService.ID, AutocompleteService, WorkbenchPhase.BlockRestore)"]
    "AutocompleteServiceConstructor"["AutocompleteService constructor"]
    "inlineCompletionsProvider.register"["inlineCompletionsProvider.register('*', { provideInlineCompletions, freeInlineCompletions })"]
    "provideInlineCompletions"["provideInlineCompletions → _provideInlineCompletionItems"]
    "freeInlineCompletions"["freeInlineCompletions → cache cleanup"]

    "registerWorkbenchContribution2" --> "AutocompleteServiceConstructor"
    "AutocompleteServiceConstructor" --> "inlineCompletionsProvider.register"
    "inlineCompletionsProvider.register" --> "provideInlineCompletions"
    "inlineCompletionsProvider.register" --> "freeInlineCompletions"
```

### Debouncing, Request Limiting, and Abort Handling

**Performance Constants**

| Constant | Value | Purpose |
|----------|-------|---------|
| `DEBOUNCE_TIME` | 500ms | Delay before triggering completion request after user stops typing [src/vs/workbench/contrib/void/browser/autocompleteService.ts:169]() |
| `MAX_PENDING_REQUESTS` | 2 | Maximum concurrent LLM requests per document [src/vs/workbench/contrib/void/browser/autocompleteService.ts:171]() |
| `TIMEOUT_TIME` | 60000ms | Maximum wait time for LLM response before aborting [src/vs/workbench/contrib/void/browser/autocompleteService.ts:170]() |
| `MAX_CACHE_SIZE` | 20 | Maximum cached completions per document [src/vs/workbench/contrib/void/browser/autocompleteService.ts:172]() |

**Request Flow Control**

```mermaid
graph TD
    UserTypes["User types in editor"]
    DebounceCheck["Wait DEBOUNCE_TIME (500ms)"]
    PendingCheck{"Pending requests < MAX_PENDING_REQUESTS?"}
    CacheCheck["Check cache for match"]
    CacheHit{"Cache hit?"}
    SendRequest["Create LLM request,<br/>increment pending count"]
    AbortOld["Abort oldest pending request"]
    ReturnCached["Return cached completion"]
    Response["On response: decrement pending count,<br/>store in cache"]

    UserTypes --> DebounceCheck
    DebounceCheck --> PendingCheck
    PendingCheck -- "Yes" --> CacheCheck
    PendingCheck -- "No" --> AbortOld
    AbortOld --> CacheCheck
    CacheCheck --> CacheHit
    CacheHit -- "Yes" --> ReturnCached
    CacheHit -- "No" --> SendRequest
    SendRequest --> Response
```

**Abort Mechanisms**

1. **User-triggered**: Typing or navigating while completion is pending calls `freeInlineCompletions`, which aborts requests via `requestId` [src/vs/workbench/contrib/void/browser/autocompleteService.ts:902-942]().
2. **Request limit**: When pending requests exceed `MAX_PENDING_REQUESTS`, the oldest request is aborted [src/vs/workbench/contrib/void/browser/autocompleteService.ts:817-832]().
3. **Document close**: Cache disposal calls abort callbacks for all pending completions [src/vs/workbench/contrib/void/browser/autocompleteService.ts:902-942]().

The `_setAborter` callback passed to `sendLLMMessage` enables request cancellation at the provider level [src/vs/workbench/contrib/void/browser/autocompleteService.ts:834-836]().

**Sources:**  
[src/vs/workbench/contrib/void/browser/autocompleteService.ts:169-172](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:721-754](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:817-867](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:902-942]()

## Configuration

The autocomplete service respects user settings through the `IVoidSettingsService`:

- **Global Toggle**: `enableAutocomplete` setting controls service availability [src/vs/workbench/contrib/void/browser/autocompleteService.ts:638-639]().
- **Model Selection**: Uses the 'Autocomplete' feature name for model selection [src/vs/workbench/contrib/void/browser/autocompleteService.ts:792-795]().
- **Provider Options**: Supports model-specific configuration overrides.

**Sources:** [src/vs/workbench/contrib/void/browser/autocompleteService.ts:638-639](), [src/vs/workbench/contrib/void/browser/autocompleteService.ts:792-795]()

---

# Page: Model Context Protocol (MCP) Service

# Model Context Protocol (MCP) Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



The Model Context Protocol (MCP) Service (`IMCPService` and its implementation) is responsible for integrating Void with external MCP servers. These servers expose tools and capabilities that can be invoked by the editor or by AI models, enabling extensible, protocol-driven tool integration.

The MCP Service manages:
- Discovery and configuration of MCP servers via a user-editable `mcp.json` file.
- Lifecycle and state of each MCP server (loading, online, offline, error).
- Tool discovery and invocation, exposing external tools to the rest of the system.
- Communication between the browser process (where the UI and most services run) and the main process (which manages actual MCP server connections).

For built-in tools, see page [3.4](). For LLM integration, see page [4]().

## System Architecture and Code Entity Mapping

The MCP Service is split between the browser and main processes, with clear code entity boundaries.

**Diagram: "MCP Service System and Code Entities"**

```mermaid
flowchart TD
    subgraph "BrowserProcess"
        MCPService["MCPService (class)\n[src/vs/workbench/contrib/void/common/mcpService.ts]"]
        IMCPService["IMCPService (interface)\n[src/vs/workbench/contrib/void/common/mcpService.ts]"]
        MCPConfigFile["mcp.json (user config file)"]
        IVoidSettingsService["IVoidSettingsService"]
    end

    subgraph "MainProcess"
        MCPChannel["MCPChannel (class)\n[src/vs/workbench/contrib/void/electron-main/mcpChannel.ts]"]
        StdioClientTransport["StdioClientTransport"]
        StreamableHTTPClientTransport["StreamableHTTPClientTransport"]
        SSEClientTransport["SSEClientTransport"]
    end

    subgraph "ExternalMCPServers"
        CommandServer["Command-based MCP Server"]
        HTTPServer["HTTP MCP Server"]
        SSEServer["SSE MCP Server"]
    end

    MCPService -- "uses" --> MCPConfigFile
    MCPService -- "uses" --> IVoidSettingsService
    MCPService -- "IPC" --> MCPChannel
    MCPChannel -- "uses" --> StdioClientTransport
    MCPChannel -- "uses" --> StreamableHTTPClientTransport
    MCPChannel -- "uses" --> SSEClientTransport
    StdioClientTransport -- "connects" --> CommandServer
    StreamableHTTPClientTransport -- "connects" --> HTTPServer
    SSEClientTransport -- "connects" --> SSEServer
```

**Sources:** [src/vs/workbench/contrib/void/common/mcpService.ts:1-360](), [src/vs/workbench/contrib/void/electron-main/mcpChannel.ts:1-395]()

## Service Interface and State Management

The `IMCPService` interface defines the contract for all MCP-related operations. The implementation (`MCPService`) maintains a transient state object and exposes events for state changes.

**Diagram: "IMCPService Interface and State"**

```mermaid
flowchart TD
    IMCPService["IMCPService (interface)"]
    MCPService["MCPService (class)"]
    MCPServiceState["MCPServiceState (type)"]
    mcpServerOfName["mcpServerOfName: MCPServerOfName"]
    errorState["error: string | undefined"]
    onDidChangeState["onDidChangeState: Event<void>"]

    IMCPService -- "implemented by" --> MCPService
    MCPService -- "maintains" --> MCPServiceState
    MCPServiceState -- "contains" --> mcpServerOfName
    MCPServiceState -- "contains" --> errorState
    MCPService -- "emits" --> onDidChangeState

    IMCPService -- "exposes" --> revealMCPConfigFile["revealMCPConfigFile()"]
    IMCPService -- "exposes" --> toggleServerIsOn["toggleServerIsOn()"]
    IMCPService -- "exposes" --> getMCPTools["getMCPTools()"]
    IMCPService -- "exposes" --> callMCPTool["callMCPTool()"]
    IMCPService -- "exposes" --> stringifyResult["stringifyResult()"]
```

| Method / Property         | Purpose                                                      |
|--------------------------|--------------------------------------------------------------|
| `revealMCPConfigFile()`  | Opens the MCP config file in the editor                      |
| `toggleServerIsOn()`     | Enables/disables a specific MCP server                       |
| `getMCPTools()`          | Returns all discovered tools from all active MCP servers      |
| `callMCPTool()`          | Invokes a tool on a specific MCP server                      |
| `stringifyResult()`      | Formats a tool call result for display                       |
| `state`                  | Current MCP server state and error info (not persisted)       |
| `onDidChangeState`       | Event fired on any state change                              |

**Sources:** [src/vs/workbench/contrib/void/common/mcpService.ts:29-40](), [src/vs/workbench/contrib/void/common/mcpService.ts:59-98]()

## MCP Server Configuration File (`mcp.json`)

The MCP Service manages a user-editable configuration file, `mcp.json`, which defines all available MCP servers. This file is created automatically if it does not exist.

**Key code entities:**
- `MCP_CONFIG_FILE_NAME` (constant): `'mcp.json'` [src/vs/workbench/contrib/void/common/mcpService.ts:46-46]()
- `_getMCPConfigFilePath()`: Determines the config file path, typically `~/[appName]/mcp.json` [src/vs/workbench/contrib/void/common/mcpService.ts:226-231]()
- `_createMCPConfigFile()`: Creates the file with a default structure if missing [src/vs/workbench/contrib/void/common/mcpService.ts:233-241]()
- `_addMCPConfigFileWatcher()`: Watches for changes and triggers reloads [src/vs/workbench/contrib/void/common/mcpService.ts:243-259]()

**Configuration structure (`MCPConfigFileEntryJSON`):**

| Field      | Type                        | Description                        |
|------------|-----------------------------|------------------------------------|
| `command`  | `string` (optional)         | Command to launch a local server   |
| `args`     | `string[]` (optional)       | Arguments for the command          |
| `env`      | `Record<string, string>`    | Environment variables              |
| `url`      | `URL` (optional)            | URL for HTTP/SSE server            |
| `headers`  | `Record<string, string>`    | HTTP headers for server            |

**Sources:** [src/vs/workbench/contrib/void/common/mcpService.ts:46-48](), [src/vs/workbench/contrib/void/common/mcpServiceTypes.ts:119-128]()

## Server Lifecycle and State Transitions

The MCP Service manages the lifecycle of each MCP server using event-driven updates and state transitions. Server state is tracked in-memory and updated in response to configuration changes, user actions, or server events.

**Diagram: "MCP Server Lifecycle and State Transitions"**

```mermaid
flowchart TD
    FileChange["File Change (mcp.json)"]
    _parseMCPConfigFile["MCPService._parseMCPConfigFile()"]
    _refreshMCPServers["MCPService._refreshMCPServers()"]
    channelCallRefresh["MCPService.channel.call('refreshMCPServers')"]
    MCPChannel_refresh["MCPChannel.refreshMCPServers()"]
    _createClient["MCPChannel._createClient()"]
    _closeClient["MCPChannel._closeClient()"]
    statusLoading["status: 'loading'"]
    statusSuccess["status: 'success'"]
    statusOffline["status: 'offline'"]
    statusError["status: 'error'"]

    FileChange --> _parseMCPConfigFile
    _parseMCPConfigFile --> _refreshMCPServers
    _refreshMCPServers --> channelCallRefresh
    channelCallRefresh --> MCPChannel_refresh
    MCPChannel_refresh --> _createClient
    MCPChannel_refresh --> _closeClient
    _createClient --> statusSuccess
    _createClient --> statusError
    _closeClient --> statusOffline
```

**State values (`MCPServer.status`):**
- `'loading'`: Server is being (re)initialized [src/vs/workbench/contrib/void/common/mcpServiceTypes.ts:145-145]()
- `'success'`: Server is online and tools are available [src/vs/workbench/contrib/void/common/mcpServiceTypes.ts:146-146]()
- `'offline'`: Server is intentionally disabled [src/vs/workbench/contrib/void/common/mcpServiceTypes.ts:147-147]()
- `'error'`: Server failed to connect or initialize [src/vs/workbench/contrib/void/common/mcpServiceTypes.ts:148-148]()

**Sources:** [src/vs/workbench/contrib/void/common/mcpService.ts:262-298](), [src/vs/workbench/contrib/void/electron-main/mcpChannel.ts:115-162]()

## Tool Discovery and Invocation

MCP servers expose tools, which are discovered and made available to the rest of the system. The MCP Service transforms tool schemas and manages tool invocation.

**Diagram: "Tool Discovery and Invocation Code Flow"**

```mermaid
flowchart TD
    clientListTools["client.listTools()"]
    _addUniquePrefix["MCPChannel._addUniquePrefix()"]
    _transformInputSchemaToParams["MCPService._transformInputSchemaToParams()"]
    InternalToolInfo["InternalToolInfo"]
    getMCPTools["MCPService.getMCPTools()"]

    callMCPTool["MCPService.callMCPTool()"]
    channelCallTool["MCPService.channel.call('callTool')"]
    _safeCallTool["MCPChannel._safeCallTool()"]
    RawMCPToolCall["RawMCPToolCall"]
    stringifyResult["MCPService.stringifyResult()"]

    clientListTools --> _addUniquePrefix
    _addUniquePrefix --> _transformInputSchemaToParams
    _transformInputSchemaToParams --> InternalToolInfo
    InternalToolInfo --> getMCPTools

    callMCPTool --> channelCallTool
    channelCallTool --> _safeCallTool
    _safeCallTool --> RawMCPToolCall
    RawMCPToolCall --> stringifyResult
```

**Schema transformation:**

| MCP Tool Schema Field         | Internal Representation (InternalToolInfo) |
|------------------------------|--------------------------------------------|
| `inputSchema.properties`     | `params: { [paramName]: { description } }` |
| `tool.name`                  | `name` (with unique prefix)                |
| `tool.description`           | `description`                              |
| Server context               | `mcpServerName`                            |

**Sources:** [src/vs/workbench/contrib/void/common/mcpService.ts:186-224](), [src/vs/workbench/contrib/void/common/mcpService.ts:325-331](), [src/vs/workbench/contrib/void/electron-main/mcpChannel.ts:297-313]()

## Main Process: MCPChannel and Transport Handling

The `MCPChannel` class in the main process manages all connections to MCP servers. It supports multiple transport types and emits events for server state changes.

**Diagram: "MCPChannel Code Entities and Event Flow"**

```mermaid
flowchart TD
    MCPChannel["MCPChannel (class)"]
    ClientInfo["ClientInfo (type)"]
    MCPConfigFileEntryJSON["MCPConfigFileEntryJSON (type)"]
    MCPServer["MCPServer (type)"]
    StdioClientTransport["StdioClientTransport"]
    StreamableHTTPClientTransport["StreamableHTTPClientTransport"]
    SSEClientTransport["SSEClientTransport"]
    onAdd_server["onAdd_server (event)"]
    onUpdate_server["onUpdate_server (event)"]
    onDelete_server["onDelete_server (event)"]

    MCPChannel -- "manages" --> ClientInfo
    ClientInfo -- "references" --> MCPConfigFileEntryJSON
    ClientInfo -- "references" --> MCPServer
    MCPChannel -- "uses" --> StdioClientTransport
    MCPChannel -- "uses" --> StreamableHTTPClientTransport
    MCPChannel -- "uses" --> SSEClientTransport
    MCPChannel -- "emits" --> onAdd_server
    MCPChannel -- "emits" --> onUpdate_server
    MCPChannel -- "emits" --> onDelete_server
```

**Transport fallback logic:**
- For URL-based servers: try HTTP first, then fall back to SSE if HTTP fails [src/vs/workbench/contrib/void/electron-main/mcpChannel.ts:192-228]().
- For command-based servers: use Stdio transport [src/vs/workbench/contrib/void/electron-main/mcpChannel.ts:175-189]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/mcpChannel.ts:164-230](), [src/vs/workbench/contrib/void/electron-main/mcpChannel.ts:34-46]()

## Error Handling and Recovery

The MCP Service and MCPChannel implement error handling at multiple layers, standardizing error reporting and supporting recovery actions.

**Diagram: "Error Handling and Recovery Code Flow"**

```mermaid
flowchart TD
    ConfigParseError["Config Parse Error"]
    _setHasError["MCPService._setHasError()"]
    _parseMCPConfigFile["MCPService._parseMCPConfigFile()"]
    ConnectionError["Server Connection Error"]
    _createClient["MCPChannel._createClient()"]
    ToolCallError["Tool Call Error"]
    _safeCallTool["MCPChannel._safeCallTool()"]
    MCPToolErrorResponse["MCPToolErrorResponse"]
    FallbackTransport["HTTP -> SSE Fallback"]
    OfflineState["Set Offline Status"]
    RefreshConfig["Refresh Configuration"]

    ConfigParseError --> _setHasError
    _setHasError --> RefreshConfig
    ConnectionError --> _createClient
    _createClient --> OfflineState
    ToolCallError --> _safeCallTool
    _safeCallTool --> MCPToolErrorResponse
    FallbackTransport --> _createClient
```

| Error Scenario         | Response Type           | Recovery Action                |
|-----------------------|------------------------|-------------------------------|
| Config parse error    | `error` in `state`     | Show error, reload config      |
| Server connection     | `status: 'error'`      | Retry, set offline            |
| Tool call failure     | `RawMCPToolCall`       | Surface error to user         |
| HTTP transport fail   | Fallback to SSE        | Try alternative transport      |

All tool call errors are wrapped in the `RawMCPToolCall` type, ensuring consistent error handling [src/vs/workbench/contrib/void/common/mcpServiceTypes.ts:222-231]().

**Sources:** [src/vs/workbench/contrib/void/common/mcpService.ts:141-147](), [src/vs/workbench/contrib/void/electron-main/mcpChannel.ts:351-392](), [src/vs/workbench/contrib/void/common/mcpServiceTypes.ts:182-231]()

## User State Synchronization

The service coordinates with `IVoidSettingsService` to persist user preferences like whether a server is enabled.

```mermaid
graph TD
    subgraph "Settings Integration"  
        VOID_SETTINGS["IVoidSettingsService"]
        MCP_USER_STATE["MCPUserStateOfName"]
        IS_ON_TOGGLE["isOn: boolean"]
    end
    
    subgraph "State Operations"
        ADD_STATE["addMCPUserStateOfNames()"]
        REMOVE_STATE["removeMCPUserStateOfNames()"]
        SET_SERVER_STATE["setMCPServerState()"]
        TOGGLE_SERVER_OP["toggleServerIsOn()"]
    end
    
    VOID_SETTINGS --> MCP_USER_STATE
    MCP_USER_STATE --> IS_ON_TOGGLE
    
    ADD_STATE --> VOID_SETTINGS
    REMOVE_STATE --> VOID_SETTINGS
    SET_SERVER_STATE --> VOID_SETTINGS
    TOGGLE_SERVER_OP --> SET_SERVER_STATE
```

**Sources:** [src/vs/workbench/contrib/void/common/mcpService.ts:278-283](), [src/vs/workbench/contrib/void/common/mcpService.ts:317-322]()

---

# Page: Update Service and Release Management

# Update Service and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



This document describes Void's update checking system, which monitors for new releases and provides users with update notifications. The system integrates with VS Code's native `IUpdateService` for automatic updates on supported platforms (Windows, macOS) and falls back to GitHub API polling when native updates are disabled (Linux, development builds). The service handles both automatic background checks and manual user-initiated checks.

---

## Purpose and Scope

The Update Service is responsible for:

- **Version checking**: Determining if a newer version of Void is available [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:27-89]().
- **Platform-specific handling**: Using VS Code's native update service on Windows/macOS, falling back to GitHub API on Linux [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:32-43]().
- **User notification**: Displaying update availability with appropriate actions [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:23-128]().
- **Automatic scheduling**: Performing background checks on startup and periodic intervals [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:210-221]().
- **Manual checking**: Providing a command for users to explicitly check for updates [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:175-198]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:1-151](), [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:1-228]()

---

## Architecture Overview

The update system follows Void's standard IPC architecture pattern, with a proxy service in the renderer process delegating to a main process implementation.

### Component Structure

Update System Component Map
```mermaid
graph TB
    subgraph "Renderer Process"
        Action["void.voidCheckUpdate<br/>(Action2)"]
        Contrib["VoidUpdateWorkbenchContribution<br/>(Auto-check scheduler)"]
        ProxyService["VoidUpdateService<br/>(IVoidUpdateService)"]
        Notif["notifyUpdate()<br/>notifyErrChecking()"]
    end
    
    subgraph "IPC Layer"
        Channel["ProxyChannel<br/>'void-channel-update'"]
    end
    
    subgraph "Main Process"
        MainService["VoidMainUpdateService<br/>(IVoidUpdateService)"]
        VSCodeUpdate["IUpdateService<br/>(VS Code native)"]
        GitHubAPI["GitHub API<br/>releases/latest"]
    end
    
    subgraph "External"
        GitHub["github.com/voideditor/<br/>binaries/releases"]
        ProductJSON["product.json<br/>voidVersion: 1.4.9"]
    end
    
    Action --> ProxyService
    Contrib --> ProxyService
    ProxyService --> Channel
    Channel --> MainService
    
    MainService --> VSCodeUpdate
    MainService --> GitHubAPI
    
    GitHubAPI --> GitHub
    MainService --> ProductJSON
    ProxyService --> Notif
```

**Sources:** [src/vs/workbench/contrib/void/common/voidUpdateService.ts:1-46](), [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:1-151](), [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:1-228]()

---

## Service Interface

### IVoidUpdateService

The service exposes a single method for checking updates, defined in the common layer [src/vs/workbench/contrib/void/common/voidUpdateService.ts:14-17]().

```typescript
interface IVoidUpdateService {
  readonly _serviceBrand: undefined;
  check: (explicit: boolean) => Promise<VoidCheckUpdateRespose>;
}
```

The `explicit` parameter distinguishes between:
- **Manual checks** (`explicit: true`): User-initiated via command, always shows result [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:175-198]().
- **Automatic checks** (`explicit: false`): Background checks, only shows notifications if update found [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:210-221]().

**Sources:** [src/vs/workbench/contrib/void/common/voidUpdateService.ts:14-17](), [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:175-228]()

---

## Update Check Response Types

The response from the update service determines what the UI displays to the user [src/vs/workbench/contrib/void/common/voidUpdateServiceTypes.ts:1-14]().

Response Type Structure
```mermaid
graph LR
    Response["VoidCheckUpdateRespose"]
    
    WithMessage["{ message: string,<br/>action?: 'reinstall' | 'restart' |<br/>'download' | 'apply' }"]
    NoMessage["{ message: null,<br/>actions?: undefined }"]
    Null["null"]
    
    Response --> WithMessage
    Response --> NoMessage
    Response --> Null
```

| Response Type | When Used | Example Message |
|---------------|-----------|-----------------|
| `{ message: string, action }` | Update available or status info | "A new update is available!" |
| `{ message: null }` | No update, automatic check | (no notification shown) |
| `null` | Error occurred | Falls back to error notification |

**Action Types:**

| Action | Trigger | User Flow |
|--------|---------|-----------|
| `reinstall` | Manual install required (Linux/disabled updates) | Opens download page [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:40-45]() |
| `download` | Update available for download | Calls `updateService.downloadUpdate()` [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:54-58]() |
| `apply` | Update downloaded, ready to apply | Calls `updateService.applyUpdate()` [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:68-72]() |
| `restart` | Update ready, needs restart | Calls `updateService.quitAndInstall()` [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:82-86]() |

**Sources:** [src/vs/workbench/contrib/void/common/voidUpdateServiceTypes.ts:1-14](), [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:28-109]()

---

## Update Check Flow

### Main Process Implementation

The `VoidMainUpdateService.check()` method in the main process implements a decision tree based on the build state and VS Code's native update state [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:27-89]().

Main Process Logic Flow
```mermaid
graph TB
    Start["check(explicit: boolean)"]
    
    DevMode{"isDevMode?<br/>(not isBuilt)"}
    Disabled{"State === Disabled?"}
    ExplicitCheck{"explicit === true?"}
    
    StateUninitialized["Uninitialized"]
    StateIdle["Idle"]
    StateChecking["CheckingForUpdates"]
    StateAvailable["AvailableForDownload"]
    StateDownloading["Downloading"]
    StateDownloaded["Downloaded"]
    StateUpdating["Updating"]
    StateReady["Ready"]
    
    GitHubFallback["_manualCheckGHTagIfDisabled()"]
    
    ReturnNull["Return { message: null }"]
    ReturnChecking["Return 'Checking...'"]
    ReturnNoUpdates["Return 'No updates!'"]
    ReturnDownload["Return action: 'download'"]
    ReturnApply["Return action: 'apply'"]
    ReturnRestart["Return action: 'restart'"]
    
    Start --> DevMode
    DevMode -->|Yes| ReturnNull
    DevMode -->|No| Disabled
    
    Disabled -->|Yes| ExplicitCheck
    ExplicitCheck -->|No| ReturnNull
    ExplicitCheck -->|Yes| GitHubFallback
    
    Disabled -->|No| StateUninitialized
    
    StateUninitialized --> ReturnChecking
    StateIdle --> ReturnNoUpdates
    StateChecking --> ReturnChecking
    StateAvailable --> ReturnDownload
    StateDownloading --> ReturnChecking
    StateDownloaded --> ReturnApply
    StateUpdating --> ReturnChecking
    StateReady --> ReturnRestart
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:27-89]()

---

## VS Code IUpdateService Integration

The update service delegates to VS Code's platform-specific update mechanism by checking `IUpdateService.state` [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:45-83]().

The service calls `updateService.checkForUpdates(false)` to trigger a check [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:42](), then reads the state to determine the appropriate response.

**State Mapping Table:**

| VS Code State | Explicit Check Message | Automatic Check | Action |
|---------------|------------------------|-----------------|--------|
| `Uninitialized` | "Checking for updates soon..." | null | `reinstall` |
| `Idle` | "No updates found!" | null | `reinstall` |
| `CheckingForUpdates` | "Checking for updates..." | null | none |
| `AvailableForDownload` | "A new update is available!" | (shown) | `download` |
| `Downloading` | "Currently downloading update..." | null | none |
| `Downloaded` | "An update is ready to be applied!" | null | `apply` |
| `Updating` | "Applying update..." | null | none |
| `Ready` | "Restart Void to update!" | (shown) | `restart` |
| `Disabled` | (GitHub fallback) | (GitHub fallback) | varies |

**Sources:** [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:45-83]()

---

## GitHub API Fallback

When native updates are disabled (primarily on Linux or specific build configurations), the service falls back to comparing versions via GitHub's releases API [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:96-150]().

### Fallback Implementation

GitHub Version Check Logic
```mermaid
graph TB
    Start["_manualCheckGHTagIfDisabled(explicit)"]
    
    Fetch["fetch('api.github.com/repos/<br/>voideditor/binaries/releases/latest')"]
    
    ParseTag["data.tag_name"]
    GetCurrent["productService.version"]
    Compare["myVersion === latestVersion"]
    
    CheckExplicit{"explicit?"}
    CheckOk{"response.ok?"}
    CheckUpToDate{"isUpToDate?"}
    
    ShowUpdate["message: 'New version available!'<br/>action: 'reinstall'"]
    ShowCurrent["message: 'Void is up-to-date!'"]
    ShowError["message: 'Error fetching...'<br/>action: 'reinstall'"]
    ReturnNull["message: null"]
    
    Start --> Fetch
    Fetch --> ParseTag
    ParseTag --> GetCurrent
    GetCurrent --> Compare
    
    Compare --> CheckExplicit
    
    CheckExplicit -->|Yes| CheckOk
    CheckOk -->|Yes| CheckUpToDate
    CheckUpToDate -->|No| ShowUpdate
    CheckUpToDate -->|Yes| ShowCurrent
    CheckOk -->|No| ShowError
    
    CheckExplicit -->|No| CheckUpToDate
    CheckUpToDate -->|No| ShowUpdate
    CheckUpToDate -->|Yes| ReturnNull
```

**API Endpoint:** `https://api.github.com/repos/voideditor/binaries/releases/latest` [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:102]()

**Version Comparison:**
- Current version: `productService.version` (from [product.json:4]())
- Latest version: `data.tag_name` from GitHub response [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:124]()
- Simple string equality check [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:127]()

**Sources:** [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:96-150]()

---

## Notification System

### Notification Display Logic

The renderer process receives update check results and displays notifications via `INotificationService` [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:23-128]().

Notification Creation Flow
```mermaid
graph TB
    Result["VoidCheckUpdateRespose"]
    
    HasMessage{"response.message?"}
    HasAction{"response.action?"}
    
    CreateActions["Build INotificationActions<br/>primary + secondary buttons"]
    
    Reinstall["'Reinstall' button<br/>→ window.open(download page)"]
    Download["'Download' button<br/>→ updateService.downloadUpdate()"]
    Apply["'Apply' button<br/>→ updateService.applyUpdate()"]
    Restart["'Restart' button<br/>→ updateService.quitAndInstall()"]
    
    VoidSite["'Void Site' button<br/>(always included)"]
    KeepCurrent["'Keep current version'<br/>(secondary action)"]
    
    ShowNotif["notifService.notify()<br/>severity: Info<br/>sticky: true"]
    
    Result --> HasMessage
    HasMessage -->|No| NoNotif["Return null"]
    HasMessage -->|Yes| HasAction
    
    HasAction -->|Yes| CreateActions
    CreateActions --> Reinstall
    CreateActions --> Download
    CreateActions --> Apply
    CreateActions --> Restart
    CreateActions --> VoidSite
    CreateActions --> KeepCurrent
    
    VoidSite --> ShowNotif
    
    HasAction -->|No| ShowNotif
```

**Sources:** [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:23-128]()

---

## Notification Action Handlers

Each notification action button maps to a specific handler in the renderer process [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:28-109]().

| Action Type | Button Label | Handler Code | Behavior |
|-------------|--------------|--------------|----------|
| `reinstall` | "Reinstall" | `window.open('https://voideditor.com/download-beta')` | Opens download page |
| `download` | "Download" | `updateService.downloadUpdate()` | Triggers VS Code's download |
| `apply` | "Apply" | `updateService.applyUpdate()` | Applies downloaded update |
| `restart` | "Restart" | `updateService.quitAndInstall()` | Quits and installs update |
| (always) | "Void Site" | `window.open('https://voideditor.com/')` | Opens main site |
| (secondary) | "Keep current version" | `notifController.close()` | Dismisses notification |

**Sources:** [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:28-109]()

---

## Manual Update Check Command

Users can manually trigger an update check via the command palette using the `void.voidCheckUpdate` command [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:175-198]().

Manual Check Command Flow
```mermaid
graph LR
    User["User triggers<br/>Void: Check for Updates"]
    
    Action["Action2<br/>run(accessor)"]
    
    Services["Get services:<br/>- IVoidUpdateService<br/>- INotificationService<br/>- IMetricsService<br/>- IUpdateService"]
    
    PerformCheck["performVoidCheck(explicit: true)"]
    
    CloseOld["Close previous notification<br/>if exists"]
    
    ShowNew["Show new notification<br/>if update available"]
    
    User --> Action
    Action --> Services
    Services --> PerformCheck
    PerformCheck --> CloseOld
    CloseOld --> ShowNew
```

**Sources:** [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:175-198]()

---

## Automatic Update Checking

The `VoidUpdateWorkbenchContribution` class schedules automatic background checks during the workbench lifecycle [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:201-228]().

Background Scheduling
```mermaid
graph TB
    Mount["VoidUpdateWorkbenchContribution<br/>constructor"]
    
    AutoCheck["autoCheck()<br/>= performVoidCheck(explicit: false)"]
    
    InitialDelay["setTimeout()<br/>5 seconds"]
    
    PeriodicInterval["setInterval()<br/>3 hours (10,800,000 ms)"]
    
    Dispose["Register disposables<br/>clearTimeout/clearInterval"]
    
    Mount --> AutoCheck
    Mount --> InitialDelay
    Mount --> PeriodicInterval
    Mount --> Dispose
    
    InitialDelay -->|After 5s| AutoCheck
    PeriodicInterval -->|Every 3h| AutoCheck
```

**Timing Configuration:**

| Check Type | Timing | Explicit Flag | Purpose |
|------------|--------|---------------|---------|
| Initial | 5 seconds after startup | `false` | Check for updates after app initialization [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:210]() |
| Periodic | Every 3 hours | `false` | Ongoing background monitoring [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:215]() |
| Manual | User-triggered | `true` | On-demand check with guaranteed feedback |

**Sources:** [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:201-228]()

---

## Metrics Collection

The update system emits metrics via `IMetricsService` to monitor update check behavior [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:140-168]().

Update Metrics Logic
```mermaid
graph TB
    Start["Update check begins"]
    
    Checking["Metrics: 'Void Update [Manual/Auto]: Checking...'"]
    
    Result{"Check result"}
    
    Error["Metrics: 'Void Update [Manual/Auto]: Error'<br/>payload: { res }"]
    
    YesUpdate["Metrics: 'Void Update [Manual/Auto]: Yes'<br/>payload: { res }"]
    
    NoUpdate["Metrics: 'Void Update [Manual/Auto]: No'<br/>payload: { res }"]
    
    Start --> Checking
    Checking --> Result
    
    Result -->|null| Error
    Result -->|res.message exists| YesUpdate
    Result -->|res.message null| NoUpdate
```

**Sources:** [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:140-168]()

---

## Version Information

The current version is stored in `product.json` [product.json:1-46]().

| Field | Purpose | Example |
|-------|---------|---------|
| `voidVersion` | Semantic version number | `"1.4.9"` |
| `voidRelease` | Internal release identifier | `"0044"` |

**Sources:** [product.json:1-46]()

---

## Error Handling

When an error occurs during the update check (e.g., network failure or API error), the system displays a fallback notification via `notifyErrChecking` [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:129-137]().

**Error Scenarios:**

| Scenario | Detection | User Experience |
|----------|-----------|-----------------|
| GitHub API timeout | `fetch()` throws [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:144]() | Error notification with reinstall link |
| GitHub API rate limit | `response.ok === false` [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:113]() | Error message, try again in 5 minutes |
| Service unavailable | `res === null` [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:162]() | Generic error notification |

**Sources:** [src/vs/workbench/contrib/void/browser/voidUpdateActions.ts:129-137](), [src/vs/workbench/contrib/void/electron-main/voidUpdateMainService.ts:110-150]()

---

# Page: Settings Service and State Management

# Settings Service and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This document describes `IVoidSettingsService`, the central service responsible for managing all configuration state in Void. It handles provider credentials (API keys, endpoints), model selections per feature, model capability overrides, global settings, and MCP server states. The service provides a reactive state management system with persistence, encryption, validation, and synchronization.

For information about the Settings UI and user interactions, see [Settings and Model Selection](#2.2). For details about how model capabilities are defined and used in LLM communication, see [Model Capabilities and Configuration](#4.3).

---

## Service Architecture

`IVoidSettingsService` is a singleton service that maintains a single source of truth for all Void settings. It exposes an immutable `state` object and emits events when state changes, enabling reactive UI updates.

```mermaid
graph TB
    subgraph "Service Layer"
        VoidSettingsService["VoidSettingsService<br/>(IVoidSettingsService)"]
        State["VoidSettingsState<br/>(Immutable)"]
    end
    
    subgraph "Dependencies"
        StorageService["IStorageService<br/>(Persistence)"]
        EncryptionService["IEncryptionService<br/>(API Keys)"]
        MetricsService["IMetricsService<br/>(Analytics)"]
    end
    
    subgraph "React Components"
        SettingsTsx["Settings.tsx<br/>(Main UI)"]
        ModelDropdown["ModelDropdown.tsx<br/>(Per Feature)"]
        Onboarding["VoidOnboarding.tsx"]
        useSettingsState["useSettingsState()<br/>(Hook)"]
    end
    
    subgraph "Consumers"
        ChatThreadService["IChatThreadService"]
        EditCodeService["IEditCodeService"]
        AutocompleteService["IAutocompleteService"]
        LLMMessageService["ILLMMessageService"]
    end
    
    VoidSettingsService --> State
    VoidSettingsService --> StorageService
    VoidSettingsService --> EncryptionService
    VoidSettingsService --> MetricsService
    
    SettingsTsx --> useSettingsState
    ModelDropdown --> useSettingsState
    Onboarding --> useSettingsState
    useSettingsState --> VoidSettingsService
    
    ChatThreadService --> VoidSettingsService
    EditCodeService --> VoidSettingsService
    AutocompleteService --> VoidSettingsService
    LLMMessageService --> VoidSettingsService
```

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:21-65](), [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:400-480]()

---

## State Structure

`VoidSettingsState` contains several top-level properties that together define all configuration in Void:

```mermaid
graph LR
    subgraph "VoidSettingsState"
        settingsOfProvider["settingsOfProvider<br/>(Provider Configs)"]
        modelSelectionOfFeature["modelSelectionOfFeature<br/>(Feature → Model)"]
        optionsOfModelSelection["optionsOfModelSelection<br/>(Reasoning Options)"]
        overridesOfModel["overridesOfModel<br/>(Capability Overrides)"]
        globalSettings["globalSettings<br/>(AI Instructions, etc)"]
        mcpUserStateOfName["mcpUserStateOfName<br/>(MCP Server State)"]
        modelOptions["_modelOptions<br/>(Computed)"]
    end
    
    settingsOfProvider --> modelOptions
    modelSelectionOfFeature --> modelOptions
```

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:212-230]()

### State Properties

| Property | Type | Purpose |
|----------|------|---------|
| `settingsOfProvider` | `SettingsOfProvider` | API keys, endpoints, model lists per provider |
| `modelSelectionOfFeature` | `ModelSelectionOfFeature` | Which model is selected for each feature (Chat, Ctrl+K, etc) |
| `optionsOfModelSelection` | `OptionsOfModelSelection` | Per-feature reasoning options (budget/effort) |
| `overridesOfModel` | `OverridesOfModel` | User-defined capability overrides per model |
| `globalSettings` | `GlobalSettings` | AI instructions, auto-refresh, enable fast apply, etc |
| `mcpUserStateOfName` | `MCPUserStateOfName` | Which MCP servers are enabled/disabled |
| `_modelOptions` | `ModelOption[]` | Computed list of available models (for dropdowns) |

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:212-230](), [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:400-480]()

---

## Provider Settings Management

Each provider (Anthropic, OpenAI, Ollama, etc.) has its own settings structure defined in `defaultProviderSettings`. The service tracks provider-specific credentials, endpoints, and model lists.

```mermaid
graph TB
    subgraph "SettingsOfProvider"
        anthropic["anthropic<br/>{ apiKey, models[] }"]
        openAI["openAI<br/>{ apiKey, models[] }"]
        ollama["ollama<br/>{ endpoint, models[] }"]
        openAICompatible["openAICompatible<br/>{ endpoint, apiKey, headersJSON }"]
    end
    
    subgraph "Model Types"
        default["default<br/>(Packaged with Void)"]
        autodetected["autodetected<br/>(Local providers)"]
        custom["custom<br/>(User-added)"]
    end
    
    anthropic --> default
    ollama --> autodetected
    openAICompatible --> custom
    
    subgraph "Validation"
        didFillIn["_didFillInProviderSettings<br/>(Computed)"]
    end
    
    anthropic --> didFillIn
    openAI --> didFillIn
    ollama --> didFillIn
```

**Sources:** [src/vs/workbench/contrib/void/common/modelCapabilities.ts:12-69](), [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:200-350]()

### Provider Settings Structure

Each provider has custom settings and common fields:

```typescript
// Custom settings (vary per provider)
type SettingsAtProvider<providerName> = {
  // Custom fields like apiKey, endpoint, region, etc
  apiKey?: string;
  endpoint?: string;
  // ...
  
  // Common fields
  _didFillInProviderSettings: boolean | undefined;
  models: VoidStatefulModelInfo[];
}
```

The `_didFillInProviderSettings` flag is computed by checking if all required fields are non-empty. This determines whether a provider is "enabled" for model selection.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:200-350](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:146-165]()

### Model Lists

Each provider maintains a list of models with three types:

- **default**: Models packaged with Void (from `defaultModelsOfProvider`)
- **autodetected**: Models discovered from local providers (Ollama, vLLM, LM Studio)
- **custom**: Models manually added by the user

Each model has an `isHidden` flag to control visibility in dropdowns.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:32-36](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:74-158]()

---

## Model Selection and Validation

The service maintains a `ModelSelection` (provider + model name) for each feature. Model selection is validated against feature requirements and available models.

```mermaid
graph TB
    subgraph "Features"
        Chat["Chat"]
        CtrlK["Ctrl+K"]
        Autocomplete["Autocomplete<br/>(requires FIM)"]
        Apply["Apply"]
        SCM["SCM"]
    end
    
    subgraph "modelSelectionOfFeature"
        chatSel["{ providerName, modelName }"]
        ctrlkSel["{ providerName, modelName }"]
        autoSel["{ providerName, modelName }"]
        applySel["{ providerName, modelName }"]
        scmSel["{ providerName, modelName }"]
    end
    
    Chat --> chatSel
    CtrlK --> ctrlkSel
    Autocomplete --> autoSel
    Apply --> applySel
    SCM --> scmSel
    
    subgraph "Validation"
        Filter["modelFilterOfFeatureName<br/>(FIM check for Autocomplete)"]
        Options["_modelOptions<br/>(Filtered list)"]
    end
    
    autoSel --> Filter
    Filter --> Options
    
    subgraph "Fallback"
        Null["null<br/>(No model available)"]
        FirstAvailable["First available model<br/>(Auto-selected)"]
    end
    
    Options --> FirstAvailable
    Options --> Null
```

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:107-121](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:180-197]()

### Feature Filters

The `modelFilterOfFeatureName` object defines requirements per feature. For example, `Autocomplete` requires models with FIM (Fill-In-Middle) support.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:107-121]()

### Validation Logic

The `_validatedModelState` function runs after any state change:

1. **Recompute `_didFillInProviderSettings`**: Check if all required provider fields are filled [src/vs/workbench/contrib/void/common/voidSettingsService.ts:146-165]().
2. **Build `_modelOptions`**: Create filtered list of available models (excluding hidden models from disabled providers) [src/vs/workbench/contrib/void/common/voidSettingsService.ts:167-178]().
3. **Validate selections**: For each feature, check if the selected model is still in `_modelOptions`. If not, fallback to the first available model or `null` [src/vs/workbench/contrib/void/common/voidSettingsService.ts:180-197]().

---

## Model Capabilities and Overrides

Model capabilities define properties like context window, tool format, FIM support, and reasoning support. These are defined in `modelCapabilities.ts` with fallback logic for unrecognized models.

```mermaid
graph TB
    subgraph "Capability Definition"
        ModelCap["VoidStaticModelInfo<br/>(Default capabilities)"]
        ProviderCap["VoidStaticProviderInfo<br/>(Provider-level settings)"]
    end
    
    subgraph "Sources"
        DefaultCap["modelOptions<br/>(e.g., openAIModelOptions)"]
        Fallback["modelOptionsFallback<br/>(Pattern matching)"]
    end
    
    subgraph "User Overrides"
        Override["overridesOfModel<br/>{ provider → model → overrides }"]
    end
    
    DefaultCap --> ModelCap
    Fallback --> ModelCap
    Override --> ModelCap
    
    subgraph "getModelCapabilities()"
        Merge["Merge defaults + overrides"]
    end
    
    ModelCap --> Merge
    Override --> Merge
```

**Sources:** [src/vs/workbench/contrib/void/common/modelCapabilities.ts:162-222](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:236-240]()

### Capability Properties

Key properties in `VoidStaticModelInfo` include `contextWindow`, `supportsSystemMessage`, `specialToolFormat`, `supportsFIM`, and `reasoningCapabilities`.

**Sources:** [src/vs/workbench/contrib/void/common/modelCapabilities.ts:162-204]()

### User Overrides

Users can override default capabilities via the Settings UI. The `overridesOfModel` state stores these overrides per provider and model name.

**Sources:** [src/vs/workbench/contrib/void/common/modelCapabilities.ts:208-221](), [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:208-369]()

---

## Persistence and Encryption

Settings are persisted to disk using `IStorageService` with encryption for sensitive data like API keys. The service debounces writes to avoid excessive disk I/O.

```mermaid
graph TB
    subgraph "State Changes"
        StateChange["State mutation<br/>(setSettingOfProvider, etc)"]
    end
    
    subgraph "Persistence Pipeline"
        Debounce["_debouncedSave<br/>(1000ms delay)"]
        Encrypt["encryptSettingOfProvider<br/>(API keys only)"]
        Serialize["JSON.stringify"]
        Storage["IStorageService.store<br/>(VOID_SETTINGS_STORAGE_KEY)"]
    end
    
    StateChange --> Debounce
    Debounce --> Encrypt
    Encrypt --> Serialize
    Serialize --> Storage
    
    subgraph "Hydration"
        Load["IStorageService.get"]
        Decrypt["decryptSettingOfProvider"]
        Merge["_stateWithMergedDefaultModels"]
        Validate["_validatedModelState"]
    end
    
    Storage --> Load
    Load --> Decrypt
    Decrypt --> Merge
    Merge --> Validate
```

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:246-334](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:379-435]()

### Encryption Strategy

Sensitive fields (API keys) are encrypted before saving using `IEncryptionService.encrypt`. During hydration, they are decrypted back to plaintext.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:379-397]()

### Storage Key

All settings are stored under the key `VOID_SETTINGS_STORAGE_KEY` (defined as `'void-settings-3'`) with `StorageScope.APPLICATION` and `StorageTarget.MACHINE`.

**Sources:** [src/vs/workbench/contrib/void/common/storageKeys.ts:7-9](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:246-260]()

---

## React Integration

React components consume settings via the `useSettingsState()` hook, which subscribes to `onDidChangeState` events.

```mermaid
graph LR
    subgraph "React Hooks"
        useSettingsState["useSettingsState()"]
        useAccessor["useAccessor()"]
    end
    
    subgraph "Service"
        VoidSettingsService["VoidSettingsService"]
        onDidChangeState["onDidChangeState<br/>(Event)"]
    end
    
    subgraph "React Components"
        Settings["Settings.tsx"]
        ModelDropdown["ModelDropdown.tsx"]
        Onboarding["VoidOnboarding.tsx"]
    end
    
    useAccessor --> VoidSettingsService
    useSettingsState --> useAccessor
    useSettingsState --> onDidChangeState
    
    Settings --> useSettingsState
    ModelDropdown --> useSettingsState
    Onboarding --> useSettingsState
    
    VoidSettingsService --> onDidChangeState
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/util/services.ts:1-100]()

---

## Service Methods

`IVoidSettingsService` exposes methods for mutating state. All methods trigger validation and a debounced save.

| Method | Description |
|--------|-------------|
| `setSettingOfProvider` | Updates a provider-specific setting (e.g., API key) [src/vs/workbench/contrib/void/common/voidSettingsService.ts:55-57]() |
| `setModelSelectionOfFeature` | Changes the active model for a feature [src/vs/workbench/contrib/void/common/voidSettingsService.ts:60-62]() |
| `setGlobalSetting` | Updates a global configuration value [src/vs/workbench/contrib/void/common/voidSettingsService.ts:74-76]() |
| `setOverridesOfModel` | Persists user-defined capability overrides [src/vs/workbench/contrib/void/common/voidSettingsService.ts:71-73]() |
| `setAutodetectedModels` | Updates models discovered from local providers [src/vs/workbench/contrib/void/common/voidSettingsService.ts:87-104]() |

---

## State Initialization

On service instantiation, the state is hydrated from storage in a multi-step process:

```mermaid
graph TB
    Start["Service constructor"]
    
    subgraph "Load from Storage"
        Load["IStorageService.get<br/>(VOID_SETTINGS_STORAGE_KEY)"]
        Parse["JSON.parse"]
        Decrypt["decryptSettingOfProvider<br/>(API keys)"]
    end
    
    subgraph "Merge Defaults"
        MergeDefaults["_stateWithMergedDefaultModels<br/>(Add new default models)"]
    end
    
    subgraph "Validate"
        Validate["_validatedModelState<br/>(Compute derived state)"]
    end
    
    subgraph "Ready"
        Resolve["waitForInitState.resolve()"]
        Fire["_onDidChangeState.fire()"]
    end
    
    Start --> Load
    Load --> Parse
    Parse --> Decrypt
    Decrypt --> MergeDefaults
    MergeDefaults --> Validate
    Validate --> Resolve
    Validate --> Fire
```

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:246-334]()

### Default Merging

The `_stateWithMergedDefaultModels` step ensures that new default models added to Void are automatically included in the user's state, preventing users from missing new model options after updates.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:123-144]()

### waitForInitState

The service exposes a `waitForInitState` promise that resolves after the initial hydration completes. Consumers that need a valid state immediately should await this promise.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:239](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:323]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Void's LLM integration system, covering how the editor communicates with multiple language model providers to power AI features. The system handles provider abstraction, model capability definitions, message format conversion, and streaming responses.

For implementation details of specific components:
- Message pipeline and dispatch mechanics: see [LLM Message Pipeline and Dispatch](#4.1)
- Individual provider implementations (OpenAI, Anthropic, etc.): see [Provider Implementations](#4.2)
- Model capability definitions and context windows: see [Model Capabilities and Configuration](#4.3)
- Reasoning features and extended thinking: see [Reasoning and Extended Thinking](#4.4)
- Message format translation: see [Message Format Conversion](#4.5)

For related systems:
- Settings and model selection UI: see [Settings and Model Selection](#2.2)
- Service layer coordination: see [LLM Message Service and Provider Abstraction](#3.3)
- Tool execution with LLM calls: see [Tools Service and Terminal Integration](#3.4)

---

## Architecture Overview

Void's LLM integration follows a layered architecture that separates user-facing features from provider-specific implementations. The system runs in Electron's main process to access Node.js APIs and avoid Content Security Policy restrictions in the renderer.

### System Components

```mermaid
graph TB
    subgraph "Renderer Process"
        Features["Features<br/>Chat, Ctrl+K, Autocomplete, Apply"]
        ThreadService["ChatThreadService<br/>Conversation State"]
        LLMService["ILLMMessageService<br/>IPC Proxy"]
    end
    
    subgraph "IPC Layer"
        Channel["LLMMessageChannel<br/>void-channel-llmMessage"]
    end
    
    subgraph "Main Process"
        Dispatcher["sendLLMMessage<br/>Provider Dispatcher"]
        ProviderImpls["Provider Implementations<br/>OpenAI, Anthropic, Gemini, etc."]
        Streaming["Streaming Handlers<br/>onText, onFinalMessage, onError"]
    end
    
    subgraph "Configuration"
        ModelCaps["Model Capabilities<br/>modelCapabilities.ts"]
        Settings["VoidSettingsService<br/>Provider Configs"]
    end
    
    subgraph "External"
        APIs["LLM Provider APIs<br/>HTTP/WebSocket"]
    end
    
    Features --> ThreadService
    ThreadService --> LLMService
    LLMService -.IPC.-> Channel
    Channel --> Dispatcher
    
    ModelCaps --> Dispatcher
    Settings --> Dispatcher
    
    Dispatcher --> ProviderImpls
    ProviderImpls --> Streaming
    Streaming -.callbacks.-> Channel
    Channel -.callbacks.-> LLMService
    
    ProviderImpls --> APIs
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:12-135](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:1-100]()

The architecture separates concerns into distinct layers:

1. **Feature Layer**: User-facing features (Chat, Ctrl+K, Autocomplete, Apply) initiate LLM requests.
2. **Service Layer**: `ChatThreadService` manages conversation state and coordinates calls.
3. **IPC Boundary**: `ILLMMessageService` proxies requests from renderer to main process via `LLMMessageChannel`.
4. **Dispatch Layer**: `sendLLMMessage` routes requests to appropriate provider implementations based on `ProviderName`.
5. **Provider Layer**: Provider-specific implementations in `sendLLMMessage.impl.ts` handle API communication.
6. **Configuration Layer**: `modelCapabilities.ts` and `VoidSettingsService` inform routing and validation.

---

## Provider System

### Provider Types and Registry

Void supports multiple provider types, each with different characteristics:

| Provider Type | Examples | Characteristics |
|--------------|----------|-----------------|
| **Cloud APIs** | Anthropic, OpenAI, Gemini | Require API keys, hosted remotely |
| **Local Servers** | Ollama, vLLM, LM Studio | Auto-detected, run on localhost |
| **Aggregators** | OpenRouter, Groq | Multi-model access via single API |
| **Enterprise** | Google Vertex, Azure, AWS Bedrock | Require complex authentication |
| **Generic** | OpenAI-Compatible | Fallback for custom endpoints |

The complete provider registry is defined in `defaultProviderSettings` [src/vs/workbench/contrib/void/common/modelCapabilities.ts:12-69]():

```typescript
export const defaultProviderSettings = {
	anthropic: { apiKey: '' },
	openAI: { apiKey: '' },
	deepseek: { apiKey: '' },
	ollama: { endpoint: 'http://127.0.0.1:11434' },
	vLLM: { endpoint: 'http://localhost:8000' },
	openRouter: { apiKey: '' },
	openAICompatible: { endpoint: '', apiKey: '', headersJSON: '{}' },
	gemini: { apiKey: '' },
	groq: { apiKey: '' },
	xAI: { apiKey: '' },
	mistral: { apiKey: '' },
	lmStudio: { endpoint: 'http://localhost:1234' },
	liteLLM: { endpoint: '' },
	googleVertex: { region: 'us-west2', project: '' },
	microsoftAzure: { project: '', apiKey: '', azureApiVersion: '2024-05-01-preview' },
	awsBedrock: { apiKey: '', region: 'us-east-1', endpoint: '' },
}
```

**Sources:** [src/vs/workbench/contrib/void/common/modelCapabilities.ts:12-69]()

### Provider Settings Structure

Each provider has a settings structure defined by `SettingsAtProvider<providerName>` in `voidSettingsTypes.ts` [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:40-50]():

- **Custom settings**: Provider-specific fields (API keys, endpoints, regions).
- **`_didFillInProviderSettings`**: Computed boolean indicating if all required fields are filled.
- **`models`**: Array of `VoidStatefulModelInfo` containing available models.

Models have three categories [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:32-36]():
- **`default`**: Pre-configured models from `defaultModelsOfProvider`.
- **`autodetected`**: Discovered from local providers (Ollama, vLLM).
- **`custom`**: User-added models.

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:40-50](), [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:32-36]()

### Auto-Detection for Local Providers

Local providers (Ollama, vLLM, LM Studio) support automatic model detection. The `setAutodetectedModels` method [src/vs/workbench/contrib/void/common/voidSettingsService.ts:502-517]() in `VoidSettingsService` swaps in newly detected models while preserving user preferences (hidden state, custom models).

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:502-517]()

---

## Model Capabilities System

### Capability Definitions

Every model has a `VoidStaticModelInfo` definition [src/vs/workbench/contrib/void/common/modelCapabilities.ts:162-203]() that specifies:

| Capability | Description | Example Values |
|------------|-------------|----------------|
| **`contextWindow`** | Maximum input tokens | `200_000`, `1_048_576` |
| **`reservedOutputTokenSpace`** | Reserved output tokens | `4_096`, `8_192`, `null` (default 4096) |
| **`supportsSystemMessage`** | System message handling | `'system-role'`, `'developer-role'`, `'separated'`, `false` |
| **`specialToolFormat`** | Native tool calling format | `'openai-style'`, `'anthropic-style'`, `'gemini-style'`, `undefined` |
| **`supportsFIM`** | Fill-in-middle (autocomplete) | `true`, `false` |
| **`reasoningCapabilities`** | Extended thinking support | Object or `false` |
| **`additionalOpenAIPayload`** | Custom request fields | `{ [key: string]: string }` |

**Sources:** [src/vs/workbench/contrib/void/common/modelCapabilities.ts:162-203]()

### Reasoning Capabilities Structure

Models that support extended thinking have a `reasoningCapabilities` object [src/vs/workbench/contrib/void/common/modelCapabilities.ts:176-190]():

```typescript
reasoningCapabilities: {
	supportsReasoning: true,
	canTurnOffReasoning: boolean,  // Can disable reasoning mode
	canIOReasoning: boolean,        // Can output reasoning text
	reasoningReservedOutputTokenSpace?: number,  // Override for reasoning
	reasoningSlider?: 
		| { type: 'budget_slider'; min; max; default }  // Anthropic-style
		| { type: 'effort_slider'; values; default },    // OpenAI-style
	openSourceThinkTags?: [string, string],  // e.g. ['']
}
```

For details on reasoning features, see [Reasoning and Extended Thinking](#4.4).

**Sources:** [src/vs/workbench/contrib/void/common/modelCapabilities.ts:176-190]()

### Model Capability Lookup

The `getModelCapabilities` function provides runtime capability lookup with fallback logic [src/vs/workbench/contrib/void/common/modelCapabilities.ts:393-471](). It uses pattern matching on model names (e.g., "claude-3-5" → Claude 3.5 Sonnet capabilities) to handle unknown models.

**Sources:** [src/vs/workbench/contrib/void/common/modelCapabilities.ts:393-471]()

---

## Message Dispatch and Streaming

### The sendLLMMessage Dispatcher

The core dispatch function `sendLLMMessage` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:12-135]() coordinates all LLM requests. It handles metrics capture, callback wrapping, and routing to the correct provider implementation.

```mermaid
graph TB
    Params["SendLLMMessageParams<br/>messages, callbacks, settings"]
    
    Metrics["Capture Metrics Event<br/>'Sending Message'"]
    
    SetupCallbacks["Wrap Callbacks<br/>onText, onFinalMessage, onError"]
    
    SetupAborter["Setup Abort Handler<br/>abortRef.current = onAbort"]
    
    RouteProvider["Route to Provider Implementation<br/>sendLLMMessageToProviderImplementation[provider]"]
    
    ProviderChat["Provider sendChat()"]
    ProviderFIM["Provider sendFIM()"]
    
    StreamHandling["Stream Response<br/>Call onText repeatedly"]
    
    FinalCallback["Call onFinalMessage<br/>Capture 'Received Full Message'"]
    
    ErrorHandling["Catch Errors<br/>Call onError<br/>Capture 'Error' event"]
    
    Params --> Metrics
    Metrics --> SetupCallbacks
    SetupCallbacks --> SetupAborter
    SetupAborter --> RouteProvider
    
    RouteProvider -->|chatMessages| ProviderChat
    RouteProvider -->|FIMMessage| ProviderFIM
    
    ProviderChat --> StreamHandling
    ProviderFIM --> StreamHandling
    
    StreamHandling --> FinalCallback
    StreamHandling --> ErrorHandling
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:12-135]()

### Callback Architecture

The streaming system uses three primary callbacks:

1. **`onText`**: Called repeatedly during streaming with `{ fullText, fullReasoning, toolCall? }`.
2. **`onFinalMessage`**: Called once when complete with `{ fullText, fullReasoning, anthropicReasoning?, toolCall? }`.
3. **`onError`**: Called on any failure with `{ message, fullError }`.

The dispatcher wraps these callbacks to add metrics tracking [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:61-85]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:61-85]()

### Abort Mechanism

Requests can be aborted mid-stream via an `abortRef` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:57-93](). The provider implementation receives a `_setAborter` function to hook into the underlying request's cancellation mechanism (e.g., `stream.controller.abort()`).

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:57-93]()

---

## Provider Implementations

### OpenAI-Compatible Providers

Many providers use OpenAI's API format. The `newOpenAICompatibleSDK` function [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:72-172]() creates SDK instances for providers like OpenAI, DeepSeek, Groq, and local servers like Ollama or vLLM.

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:72-172]()

### Chat Implementation Pattern

All chat implementations follow a standardized pattern for streaming and error handling. Example from `_sendOpenAICompatibleChat` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:273-388]():

```mermaid
graph TB
    Setup["Get Model Capabilities<br/>Setup reasoning/tools config"]
    
    CreateSDK["Create Provider SDK Instance"]
    
    BuildPayload["Build Request Payload<br/>model, messages, tools, reasoning"]
    
    ManualParse{"Needs Manual Parsing?<br/>(reasoning/tools)"}
    
    WrapCallbacks["Wrap onText/onFinalMessage<br/>with extraction logic"]
    
    Stream["Create Streaming Request<br/>openai.chat.completions.create()"]
    
    SetAborter["Set Abort Handler<br/>_setAborter(() => stream.abort())"]
    
    ProcessChunks["Process Stream Chunks<br/>Extract text, reasoning, tool calls"]
    
    CallOnText["Call onText<br/>Update fullText, fullReasoning, toolCall"]
    
    Complete["Stream Complete<br/>Call onFinalMessage"]
    
    Error["Catch Errors<br/>Handle 401, network errors<br/>Call onError"]
    
    Setup --> CreateSDK
    CreateSDK --> BuildPayload
    BuildPayload --> ManualParse
    ManualParse -->|Yes| WrapCallbacks
    ManualParse -->|No| Stream
    WrapCallbacks --> Stream
    Stream --> SetAborter
    SetAborter --> ProcessChunks
    ProcessChunks --> CallOnText
    CallOnText --> ProcessChunks
    ProcessChunks --> Complete
    Stream --> Error
    ProcessChunks --> Error
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:273-388]()

### Native Implementations

Some providers use native SDKs for better compatibility:
- **Anthropic**: Uses `@anthropic-ai/sdk` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:458-579]().
- **Gemini**: Uses `@google/genai` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:717-890]().
- **Ollama/Mistral**: Native FIM implementations [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:585-681]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:458-890]()

---

## Model Selection and Configuration

### Model Selection Per Feature

Each feature can have an independent model selection defined in `ModelSelectionOfFeature` [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:365-367](). For example, **Autocomplete** requires models with `supportsFIM: true`, which is enforced by `modelFilterOfFeatureName` [src/vs/workbench/contrib/void/common/voidSettingsService.ts:107-120]().

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:365-367](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:107-120]()

### Model Overrides

Users can override model capabilities via `OverridesOfModel` [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:505-509](). Overrides are applied by `getModelCapabilities` and persisted via `VoidSettingsService.setOverridesOfModel` [src/vs/workbench/contrib/void/common/voidSettingsService.ts:477-497]().

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsTypes.ts:505-509](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:477-497]()

### Syncing Models Between Features

The settings service supports syncing model selections between features, such as `syncApplyToChat` or `syncSCMToChat` [src/vs/workbench/contrib/void/common/voidSettingsService.ts:403-410]().

**Sources:** [src/vs/workbench/contrib/void/common/voidSettingsService.ts:403-410]()

---

## Error Handling and Metrics

### Error Handling

The system detects and handles several error categories:
- **Authentication**: `401` errors trigger provider-specific instructions [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:205-207]().
- **Network**: Fetch failures suggest endpoint configuration issues.
- **Validation**: Capability checks prevent invalid requests before they are sent.

### Metrics and Logging

All LLM events are captured for analytics in `sendLLMMessage.ts` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:36-100](). Events include "Sending Message", "Received Full Message", "Error", and "Abort", tracking duration and token counts without capturing message content.

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:36-100]()

---

# Page: LLM Message Pipeline and Dispatch

# LLM Message Pipeline and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This document describes the message pipeline that transforms user interactions into provider-specific API calls. It covers how chat messages from `IChatThreadService` are converted into LLM-compatible formats, dispatched across the IPC boundary to the main process, and sent to provider implementations. This includes context window management, tool call formatting, and reasoning extraction.

For information about chat thread management and tool execution, see [Chat Thread Service and Orchestration](3.1). For provider-specific implementations, see [Provider Implementations](4.2).

---

## Message Pipeline Architecture

The LLM message pipeline consists of three main stages: conversion, dispatch, and provider execution. Messages flow from the renderer process (chat UI) through a conversion service, across IPC channels to the main process, and finally to provider-specific implementations.

```mermaid
graph TB
    subgraph "Renderer Process (Browser)"
        ChatThread["IChatThreadService<br/>chatThreadService.ts"]
        ConvertService["IConvertToLLMMessageService<br/>convertToLLMMessageService.ts"]
        SendService["ILLMMessageService<br/>sendLLMMessageService.ts"]
    end
    
    subgraph "IPC Channel"
        ProxyChannel["ProxyChannel<br/>LLMMessageChannel"]
    end
    
    subgraph "Main Process (Node.js)"
        MainHandler["sendLLMMessage()<br/>sendLLMMessage.ts"]
        ProviderImpl["sendLLMMessageToProviderImplementation<br/>sendLLMMessage.impl.ts"]
    end
    
    subgraph "External"
        ProviderAPI["Provider APIs<br/>OpenAI, Anthropic, etc."]
    end
    
    ChatThread -->|"ChatMessage[]"| ConvertService
    ConvertService -->|"LLMChatMessage[]<br/>+ system message"| SendService
    SendService -->|"MainSendLLMMessageParams"| ProxyChannel
    ProxyChannel -->|"Serialized params"| MainHandler
    MainHandler -->|"Provider-specific format"| ProviderImpl
    ProviderImpl -->|"HTTP/fetch"| ProviderAPI
    
    ProviderAPI -->|"Stream events"| ProviderImpl
    ProviderImpl -->|"onText/onFinalMessage"| MainHandler
    MainHandler -->|"Event callbacks"| ProxyChannel
    ProxyChannel -->|"Event firing"| SendService
    SendService -->|"Callbacks"| ChatThread
```

**Sources:** [src/vs/workbench/contrib/void/browser/chatThreadService.ts:730-850](), [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:1-50](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:1-136]()

---

## Message Conversion Service

The `IConvertToLLMMessageService` transforms internal `ChatMessage[]` arrays into provider-compatible `LLMChatMessage[]` formats. This service handles system message preparation, context window trimming, tool call formatting, and reasoning extraction.

### Conversion Flow

```mermaid
graph TB
    subgraph "Input"
        ChatMessages["ChatMessage[]<br/>From thread"]
        ModelSelection["ModelSelection<br/>providerName, modelName"]
        ChatMode["ChatMode<br/>normal, gather, agent"]
    end
    
    subgraph "ConvertToLLMMessageService"
        PrepareChat["prepareLLMChatMessages()"]
        SystemMsg["chat_systemMessage()<br/>Build system prompt"]
        SimplifyMsg["Simplify to SimpleLLMMessage"]
        PrepareFormat["prepareMessages_XXX_tools()<br/>openai, anthropic, XML"]
        TrimContext["trimChatHistory()<br/>Context window management"]
    end
    
    subgraph "Output"
        LLMMessages["LLMChatMessage[]"]
        SeparateSystem["separateSystemMessage: string"]
    end
    
    ChatMessages --> PrepareChat
    ModelSelection --> PrepareChat
    ChatMode --> PrepareChat
    
    PrepareChat --> SystemMsg
    PrepareChat --> SimplifyMsg
    SimplifyMsg --> PrepareFormat
    PrepareFormat --> TrimContext
    
    TrimContext --> LLMMessages
    SystemMsg --> SeparateSystem
```

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:243-348]()

### SimpleLLMMessage Format

The conversion process first simplifies internal `ChatMessage` types to a unified `SimpleLLMMessage` format before converting to provider-specific formats:

| SimpleLLMMessage Type | Fields | Purpose |
|----------------------|--------|---------|
| `role: 'user'` | `content: string` | User input with selections embedded |
| `role: 'assistant'` | `content: string`<br/>`anthropicReasoning: AnthropicReasoning[]` | LLM response with optional reasoning |
| `role: 'tool'` | `content: string`<br/>`id: string`<br/>`name: ToolName`<br/>`rawParams: RawToolParamsObj` | Tool execution results |

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:26-39]()

### Provider-Specific Tool Formatting

Different providers use different formats for tool calls. The service provides three formatting functions:

```mermaid
graph LR
    SimpleLLM["SimpleLLMMessage[]"]
    
    SimpleLLM --> OpenAI["prepareMessages_openai_tools()<br/>OpenAI format"]
    SimpleLLM --> Anthropic["prepareMessages_anthropic_tools()<br/>Anthropic format"]
    SimpleLLM --> XML["prepareMessages_XML_tools()<br/>XML format"]
    
    OpenAI --> OpenAIOutput["assistant.tool_calls[]<br/>tool role with tool_call_id"]
    Anthropic --> AnthropicOutput["assistant.content[].tool_use<br/>user.content[].tool_result"]
    XML --> XMLOutput["Re-parsed XML in content<br/>tool_name_result wrapper"]
```

#### OpenAI Tool Format
For providers using OpenAI's tool calling convention, assistant messages include a `tool_calls` array, and tool results are returned as `role: 'tool'` messages with a `tool_call_id`.

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:72-106]()

#### Anthropic Tool Format
Anthropic uses a content array format where tool calls are embedded in assistant messages as `{ type: 'tool_use' }` blocks, and tool results are returned in user messages as `{ type: 'tool_result' }` blocks.

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:141-196]()

#### XML Tool Format
For providers without native tool support (Gemini, Ollama, etc.), tools are formatted as XML strings. Tool calls are re-parsed from the assistant's output, and results are wrapped in `<tool_name_result>` tags.

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:199-239]()

---

## Context Window Management

The `trimChatHistory` function ensures messages fit within the model's context window by removing older messages first, preserving the most recent context.

### Trimming Algorithm

```mermaid
graph TB
    Start["Input: messages, contextWindow, reservedOutput"]
    EstimateTokens["estimatedTokens = sum(message.length / CHARS_PER_TOKEN)"]
    CheckOverflow{"estimatedTokens ><br/>contextWindow - reservedOutput?"}
    RemoveOldest["Remove oldest non-system message"]
    Recalculate["Recalculate estimatedTokens"]
    Done["Return trimmed messages"]
    
    Start --> EstimateTokens
    EstimateTokens --> CheckOverflow
    CheckOverflow -->|"No"| Done
    CheckOverflow -->|"Yes"| RemoveOldest
    RemoveOldest --> Recalculate
    Recalculate --> CheckOverflow
```

The algorithm uses `CHARS_PER_TOKEN = 4` as a conservative estimate and removes messages from the beginning of the history (excluding system messages) until the total fits within the context window minus reserved output space.

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:43-44](), [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:387-433]()

---

## IPC Dispatch Mechanism

The `ILLMMessageService` in the renderer process communicates with the main process using a proxy channel pattern. This allows the browser context to make privileged API calls without exposing credentials or bypassing CORS restrictions.

### Service Layer Components

```mermaid
graph TB
    subgraph "Renderer: sendLLMMessageService.ts"
        Service["SendLLMMessageService<br/>implements ILLMMessageService"]
        ProxyClient["_llmMessageServiceMainProxy<br/>ProxyChannel client"]
        ListenerMap["_listenerOfRequestId<br/>Map requestId to callbacks"]
    end
    
    subgraph "Main: llmMessageMain.ts"
        MainClass["LLMMessageMain"]
        MainMethod["sendLLMMessage()<br/>method handler"]
        EventEmit["Event emitters<br/>onText, onFinalMessage, onError"]
    end
    
    subgraph "IPC Events"
        SendEvent["llmMessageChannel.sendLLMMessage"]
        AbortEvent["llmMessageChannel.abort"]
        TextEvent["onDidReceiveText"]
        FinalEvent["onDidReceiveFinalMessage"]
        ErrorEvent["onDidReceiveError"]
    end
    
    Service -->|"Generate requestId"| ProxyClient
    ProxyClient -->|"Serialize params"| SendEvent
    SendEvent --> MainMethod
    
    MainMethod -->|"Fire events"| EventEmit
    EventEmit --> TextEvent
    EventEmit --> FinalEvent
    EventEmit --> ErrorEvent
    
    TextEvent --> ListenerMap
    FinalEvent --> ListenerMap
    ErrorEvent --> ListenerMap
    
    ListenerMap -->|"Call original callbacks"| Service
```

**Sources:** [src/vs/workbench/contrib/void/common/sendLLMMessageService.ts:1-199]()

### Request Lifecycle

Each LLM request follows this lifecycle:

1. **Request Initiation**: Service generates a `requestId` using `generateUuid()`
2. **Listener Registration**: Callbacks (`onText`, `onFinalMessage`, `onError`) are stored in `_listenerOfRequestId[requestId]`
3. **Parameter Serialization**: `MainSendLLMMessageParams` includes all data except callbacks
4. **IPC Send**: `sendLLMMessage` method called on proxy, dispatched to main process
5. **Event Callbacks**: Main process fires events with `requestId`, triggering stored listeners
6. **Cleanup**: Listeners removed on final message or error

**Sources:** [src/vs/workbench/contrib/void/common/sendLLMMessageService.ts:45-110]()

---

## Provider Dispatch

The main process `sendLLMMessage` function orchestrates metrics capture, abort handling, and provider selection.

### Main Process Flow

```mermaid
graph TB
    SendLLM["sendLLMMessage()<br/>sendLLMMessage.ts"]
    Metrics["metricsService.capture()<br/>Log event start"]
    AbortSetup["Setup abort ref<br/>_aborter, _didAbort"]
    SelectImpl["sendLLMMessageToProviderImplementation<br/>[providerName]"]
    TypeCheck{"messagesType?"}
    
    SendChat["implementation.sendChat()"]
    SendFIM["implementation.sendFIM()"]
    
    Callbacks["Wrapped callbacks<br/>onText, onFinalMessage, onError"]
    
    SendLLM --> Metrics
    Metrics --> AbortSetup
    AbortSetup --> SelectImpl
    SelectImpl --> TypeCheck
    
    TypeCheck -->|"chatMessages"| SendChat
    TypeCheck -->|"FIMMessage"| SendFIM
    
    SendChat --> Callbacks
    SendFIM --> Callbacks
    
    Callbacks -->|"Fire events"| Metrics
```

### Callback Wrapping

The main process wraps all callbacks to:
- Check `_didAbort` flag before firing
- Capture metrics events on success/error
- Transform error messages (e.g., "fetch failed" → helpful diagnostic)
- Track message length and duration

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:12-135]()

### Abort Mechanism

```mermaid
graph LR
    AbortRef["abortRef in renderer"]
    IPCAbort["IPC abort call"]
    MainAborter["_aborter() in main"]
    ProviderAbort["Provider-specific abort"]
    
    AbortRef -->|"User cancels"| IPCAbort
    IPCAbort -->|"requestId"| MainAborter
    MainAborter -->|"AbortController.abort()"| ProviderAbort
    
    MainAborter -.->|"Set flag"| DidAbort["_didAbort = true"]
    DidAbort -.->|"Block callbacks"| NoMoreEvents["No more events fired"]
```

The abort system uses a `_setAborter` callback that providers call to register their abort function (typically an `AbortController`). When abort is triggered, the `_didAbort` flag prevents any further callbacks from firing.

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:57-94]()

---

## Reasoning Extraction

For models with extended thinking capabilities (o1, Claude with thinking budgets), the pipeline extracts reasoning text from special wrapper tags.

### Reasoning Wrapper Pattern

```mermaid
graph TB
    FullText["Streaming fullText"]
    ThinkTags["thinkTags: [open, close]"]
    
    Wrapper["extractReasoningWrapper()<br/>extractGrammar.ts"]
    
    State["State:<br/>foundTag1: bool<br/>foundTag2: bool<br/>latestAddIdx: number"]
    
    BeforeTag1["Before tag1:<br/>Add to fullText"]
    BetweenTags["Between tags:<br/>Add to fullReasoning"]
    AfterTag2["After tag2:<br/>Add to fullText"]
    
    FullText --> Wrapper
    ThinkTags --> Wrapper
    Wrapper --> State
    
    State --> BeforeTag1
    State --> BetweenTags
    State --> AfterTag2
    
    BeforeTag1 -->|"Fire onText"| NewOnText["newOnText()"]
    BetweenTags -->|"Fire onText"| NewOnText
    AfterTag2 -->|"Fire onText"| NewOnText
```

The wrapper maintains state to track which section of the response is being processed:
1. **Before first tag**: Content goes to `fullTextSoFar`
2. **Between tags**: Content goes to `fullReasoningSoFar`
3. **After second tag**: Content returns to `fullTextSoFar`

On `onFinalMessage`, the wrapper reconstructs the final text by removing the thinking tags and extracting reasoning.

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/extractGrammar.ts:17-139]()

---

## XML Tool Call Extraction

For providers using XML tool formats, the pipeline extracts tool calls from the streamed text in real-time.

### Tool Extraction State Machine

```mermaid
stateDiagram-v2
    [*] --> WaitingForToolTag
    WaitingForToolTag --> PartialToolTag: Ends with prefix
    PartialToolTag --> WaitingForToolTag: More text, not full tag
    PartialToolTag --> FoundToolStart: Full opening tag found
    FoundToolStart --> ParsingParams: Reading <param_name>
    ParsingParams --> ParsingParamValue: Tag complete
    ParsingParamValue --> ParsingParams: Next param
    ParsingParamValue --> FoundToolEnd: Closing tag
    FoundToolEnd --> [*]: Fire onFinalMessage with tool
```

The extraction process:
1. **Detect partial tags**: Use `endsWithAnyPrefixOf()` to detect partially written opening tags
2. **Parse parameters**: Extract `<param_name>content</param_name>` blocks
3. **Track completion**: Mark each parameter as done when closing tag found
4. **Final tool**: When `</tool_name>` is found, mark tool as `isDone: true`

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/extractGrammar.ts:146-350]()

### Tool Call Object

The extracted `RawToolCallObj` structure:

```typescript
{
  name: ToolName,              // e.g., 'edit_file'
  rawParams: RawToolParamsObj, // { uri: '...', search_replace_blocks: '...' }
  doneParams: ToolParamName[], // ['uri', 'search_replace_blocks']
  isDone: boolean,             // true when </tool_name> found
  id: string                   // Generated UUID
}
```

**Sources:** [src/vs/workbench/contrib/void/common/sendLLMMessageTypes.ts:81-90]()

---

## System Message Construction

The `chat_systemMessage` function builds the system prompt by combining workspace context, tool definitions, and mode-specific instructions.

### System Message Components

| Component | Source | Purpose |
|-----------|--------|---------|
| Header | Mode-dependent | Defines agent vs assistant role |
| System Info | Workspace context | OS, folders, active file, open files |
| File System Overview | `directoryStr` | Directory tree structure |
| Tool Definitions | `systemToolsXMLPrompt()` | Available tools and parameters |
| Important Details | Mode-dependent rules | Behavior guidelines |

**Sources:** [src/vs/workbench/contrib/void/common/prompt/prompts.ts:428-518]()

### Tool Definitions Format

Tools are defined in XML format with parameter descriptions:

```
Available tools:

1. read_file
Description: Returns full contents of a given file.
Format:
<read_file>
<uri>The FULL path to the file.</uri>
<start_line>Optional. ...</start_line>
<end_line>Optional. ...</end_line>
<page_number>Optional. ...</page_number>
</read_file>

2. edit_file
...
```

The system includes different tool sets based on `chatMode`:
- **normal**: No tools
- **gather**: Read-only tools (read_file, search_*, ls_dir, etc.)
- **agent**: All tools including edit and terminal

**Sources:** [src/vs/workbench/contrib/void/common/prompt/prompts.ts:361-423]()

---

## Message Type Definitions

### SendLLMMessageParams

The complete parameter set for sending messages:

```typescript
type SendLLMMessageParams = {
  // Message content
  messagesType: 'chatMessages' | 'FIMMessage',
  messages: LLMChatMessage[] | LLMFIMMessage,
  separateSystemMessage: string | undefined,
  chatMode: ChatMode | null,
  
  // Callbacks
  onText: (p: {fullText, fullReasoning, toolCall?}) => void,
  onFinalMessage: (p: {fullText, fullReasoning, toolCall?, anthropicReasoning}) => void,
  onError: (p: {message, fullError}) => void,
  abortRef: {current: (() => void) | null},
  
  // Configuration
  modelSelection: ModelSelection,
  modelSelectionOptions: ModelSelectionOptions,
  overridesOfModel: OverridesOfModel,
  settingsOfProvider: SettingsOfProvider,
  mcpTools: InternalToolInfo[],
  
  // Logging
  logging: {loggingName: string, loggingExtras?: object}
}
```

**Sources:** [src/vs/workbench/contrib/void/common/sendLLMMessageTypes.ts:125-138]()

### Cross-Process Type Transformation

When passing through IPC, function parameters are replaced with event-based alternatives:

```typescript
// Renderer service receives:
ServiceSendLLMMessageParams = {
  onText, onFinalMessage, onError, onAbort  // Functions
}

// Main process receives:
MainSendLLMMessageParams = {
  requestId: string  // Instead of callbacks
}

// Events fired back:
EventLLMMessageOnTextParams = {fullText, fullReasoning, toolCall?, requestId}
EventLLMMessageOnFinalMessageParams = {..., requestId}
EventLLMMessageOnErrorParams = {message, fullError, requestId}
```

**Sources:** [src/vs/workbench/contrib/void/common/sendLLMMessageTypes.ts:143-150]()

---

## Key Classes and Functions

### ConvertToLLMMessageService

| Method | Purpose |
|--------|---------|
| `prepareLLMChatMessages()` | Main entry point for message conversion |
| `prepareMessages_openai_tools()` | Format for OpenAI-compatible providers |
| `prepareMessages_anthropic_tools()` | Format for Anthropic |
| `prepareMessages_XML_tools()` | Format for XML-based tool calling |
| `trimChatHistory()` | Context window management |

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:48-433]()

### SendLLMMessageService

| Method | Purpose |
|--------|---------|
| `sendLLMMessage()` | Service entry point, registers listeners and dispatches |
| `abortLLMMessage()` | Cancel in-flight request |
| `_setupListener()` | Register callbacks for request ID |
| `_cleanupListener()` | Remove callbacks after completion |

**Sources:** [src/vs/workbench/contrib/void/common/sendLLMMessageService.ts:45-165]()

### Main Process Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `sendLLMMessage()` | sendLLMMessage.ts | Main orchestration and metrics |
| `extractReasoningWrapper()` | extractGrammar.ts | Extract reasoning from tags |
| `extractToolCallWrapper()` | extractGrammar.ts | Extract XML tool calls |
| `parseXMLPrefixToToolCall()` | extractGrammar.ts | Parse partial/complete XML tools |

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:12-135](), [src/vs/workbench/contrib/void/electron-main/llmMessage/extractGrammar.ts:1-350]()

---

# Page: Provider Implementations

# Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This document explains how different LLM providers (OpenAI, Anthropic, Gemini, Ollama, etc.) are implemented in Void's codebase. It covers the provider dispatch mechanism, SDK integration patterns, message format handling, and provider-specific streaming implementations. For the overall LLM message pipeline and routing logic, see [LLM Message Pipeline and Dispatch](#4.1). For model capability definitions and configuration, see [Model Capabilities and Configuration](#4.3).

---

## Provider Architecture Overview

Void supports 16+ LLM providers through two implementation patterns: **OpenAI-compatible** (using the OpenAI SDK) and **native** (using provider-specific SDKs). All provider implementations execute in the Electron main process to access Node.js APIs and avoid CSP restrictions.

### Provider Dispatch Structure

```mermaid
graph TB
    Dispatch["sendLLMMessage<br/>(sendLLMMessage.ts)"]
    Impl["sendLLMMessageToProviderImplementation<br/>(sendLLMMessage.impl.ts)"]
    
    OAICompat["OpenAI-Compatible Implementation<br/>_sendOpenAICompatibleChat<br/>_sendOpenAICompatibleFIM"]
    Anthropic["Anthropic Implementation<br/>sendAnthropicChat"]
    Gemini["Gemini Implementation<br/>sendGeminiChat"]
    MistralFIM["Mistral Implementation<br/>sendMistralFIM"]
    
    OAIProviders["OpenAI SDK Clients<br/>newOpenAICompatibleSDK"]
    AnthropicSDK["Anthropic SDK<br/>new Anthropic()"]
    GeminiSDK["Google GenAI SDK<br/>new GoogleGenAI()"]
    MistralSDK["Mistral Core SDK<br/>new MistralCore()"]
    
    Dispatch --> Impl
    Impl --> OAICompat
    Impl --> Anthropic
    Impl --> Gemini
    Impl --> MistralFIM
    
    OAICompat --> OAIProviders
    Anthropic --> AnthropicSDK
    Gemini --> GeminiSDK
    MistralFIM --> MistralSDK
    
    OAIProviders --> OpenAI["OpenAI"]
    OAIProviders --> Ollama["Ollama"]
    OAIProviders --> vLLM["vLLM"]
    OAIProviders --> OpenRouter["OpenRouter"]
    OAIProviders --> DeepSeek["DeepSeek"]
    OAIProviders --> Groq["Groq"]
    OAIProviders --> xAI["xAI"]
    OAIProviders --> Mistral["Mistral Chat"]
    OAIProviders --> LMStudio["LM Studio"]
    OAIProviders --> liteLLM["liteLLM"]
    OAIProviders --> GoogleVertex["Google Vertex"]
    OAIProviders --> Azure["Microsoft Azure"]
    OAIProviders --> Bedrock["AWS Bedrock"]
    OAIProviders --> OAICompatFallback["OpenAI-Compatible"]
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:1-967]()

---

## Provider Implementation Map

The `sendLLMMessageToProviderImplementation` object maps each provider name to its implementation functions:

| Provider | Implementation Type | sendChat Function | sendFIM Function |
|----------|-------------------|-------------------|------------------|
| `openAI` | OpenAI-compatible | `_sendOpenAICompatibleChat` | `_sendOpenAICompatibleFIM` |
| `anthropic` | Native | `sendAnthropicChat` | — |
| `gemini` | Native | `sendGeminiChat` | — |
| `ollama` | OpenAI-compatible (+ FIM) | `_sendOpenAICompatibleChat` | `sendOllamaFIM` |
| `vLLM` | OpenAI-compatible | `_sendOpenAICompatibleChat` | `_sendOpenAICompatibleFIM` |
| `openRouter` | OpenAI-compatible | `_sendOpenAICompatibleChat` | — |
| `deepseek` | OpenAI-compatible | `_sendOpenAICompatibleChat` | `_sendOpenAICompatibleFIM` |
| `groq` | OpenAI-compatible | `_sendOpenAICompatibleChat` | — |
| `xAI` | OpenAI-compatible | `_sendOpenAICompatibleChat` | — |
| `mistral` | Mixed | `_sendOpenAICompatibleChat` | `sendMistralFIM` |
| `lmStudio` | OpenAI-compatible | `_sendOpenAICompatibleChat` | `_sendOpenAICompatibleFIM` |
| `liteLLM` | OpenAI-compatible | `_sendOpenAICompatibleChat` | `_sendOpenAICompatibleFIM` |
| `openAICompatible` | OpenAI-compatible | `_sendOpenAICompatibleChat` | `_sendOpenAICompatibleFIM` |
| `googleVertex` | OpenAI-compatible | `_sendOpenAICompatibleChat` | — |
| `microsoftAzure` | OpenAI-compatible | `_sendOpenAICompatibleChat` | — |
| `awsBedrock` | OpenAI-compatible (via proxy) | `_sendOpenAICompatibleChat` | — |

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:967]()

---

## OpenAI-Compatible Implementation

### SDK Client Creation

The `newOpenAICompatibleSDK` function creates OpenAI SDK instances configured for each provider:

```mermaid
graph TB
    Input["newOpenAICompatibleSDK<br/>providerName + settingsOfProvider"]
    
    Check{Provider Type?}
    
    OpenAI["new OpenAI()<br/>apiKey: settings.apiKey<br/>baseURL: default"]
    Ollama["new OpenAI()<br/>apiKey: 'noop'<br/>baseURL: endpoint/v1"]
    DeepSeek["new OpenAI()<br/>apiKey: settings.apiKey<br/>baseURL: api.deepseek.com/v1"]
    OpenRouter["new OpenAI()<br/>apiKey: settings.apiKey<br/>baseURL: openrouter.ai/api/v1<br/>headers: X-Title, HTTP-Referer"]
    Groq["new OpenAI()<br/>apiKey: settings.apiKey<br/>baseURL: api.groq.com/openai/v1"]
    xAI["new OpenAI()<br/>apiKey: settings.apiKey<br/>baseURL: api.x.ai/v1"]
    Vertex["new OpenAI()<br/>apiKey: await getGoogleApiKey()<br/>baseURL: region-aiplatform.googleapis.com"]
    Azure["new AzureOpenAI()<br/>apiKey, endpoint, apiVersion"]
    Bedrock["new OpenAI()<br/>apiKey: settings.apiKey<br/>baseURL: endpoint or localhost:4000/v1"]
    Custom["new OpenAI()<br/>apiKey, baseURL, headers<br/>from settings"]
    
    Input --> Check
    Check -->|openAI| OpenAI
    Check -->|ollama| Ollama
    Check -->|deepseek| DeepSeek
    Check -->|openRouter| OpenRouter
    Check -->|groq| Groq
    Check -->|xAI| xAI
    Check -->|googleVertex| Vertex
    Check -->|microsoftAzure| Azure
    Check -->|awsBedrock| Bedrock
    Check -->|openAICompatible| Custom
    Check -->|vLLM, lmStudio, liteLLM| Ollama
```

**Key implementation details:**

- **Local providers** (Ollama, vLLM, LM Studio, liteLLM) use `apiKey: 'noop'` since authentication is typically disabled [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:77-90]().
- **Google Vertex** requires OAuth2 token generation via `getGoogleApiKey()` using `GoogleAuth` from `google-auth-library` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:110-123]().
- **AWS Bedrock** connects via proxy (LiteLLM or Bedrock-Access-Gateway) since the native Bedrock endpoint is not OpenAI-compatible [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:125-146]().
- **OpenRouter** includes custom headers for app identification and ranking [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:92-99]().
- **Custom headers** for OpenAI-Compatible are parsed from JSON via `parseHeadersJSON()` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:161-167]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:72-172]()

### Chat Message Streaming

The `_sendOpenAICompatibleChat` function handles streaming chat completions:

```mermaid
sequenceDiagram
    participant Caller
    participant Chat["_sendOpenAICompatibleChat"]
    participant SDK["OpenAI SDK"]
    participant Stream["Async Iterator"]
    
    Caller->>Chat: messages, onText, onFinalMessage
    Chat->>Chat: getModelCapabilities()<br/>check specialToolFormat
    Chat->>Chat: openAITools()<br/>convert tool definitions
    Chat->>Chat: newOpenAICompatibleSDK()
    Chat->>SDK: chat.completions.create()<br/>model, messages, stream: true, tools
    SDK-->>Chat: response (async iterator)
    Chat->>Caller: _setAborter(abort function)
    
    loop For each chunk
        Stream->>Chat: chunk.choices[0].delta
        Chat->>Chat: Accumulate content
        Chat->>Chat: Accumulate tool_calls
        Chat->>Chat: Accumulate reasoning (if present)
        Chat->>Caller: onText({fullText, fullReasoning, toolCall})
    end
    
    Stream->>Chat: Stream complete
    Chat->>Chat: rawToolCallObjOfParamsStr()
    Chat->>Caller: onFinalMessage({fullText, fullReasoning, toolCall})
```

**Tool Call Handling:**
- Tools are converted via `toOpenAICompatibleTool()` which transforms `InternalToolInfo` to OpenAI's function calling format [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:211-231]().
- Tool calls stream incrementally: `function?.name`, `function?.arguments`, and `id` are accumulated [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:333-356]().
- Final tool parameters are parsed from JSON string via `rawToolCallObjOfParamsStr()` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:233-252]().

**Reasoning Extraction:**
- Open-source models using `<think>` tags: manually parsed via `extractReasoningWrapper()` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:254-271]().
- DeepSeek models: reasoning in `delta.reasoning_content` field [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:327-328]().
- OpenAI-style models: reasoning effort passed via `reasoning_effort` parameter [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:303]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:273-388]()

### FIM (Fill-In-Middle) Completions

The `_sendOpenAICompatibleFIM` function handles autocomplete requests:

```mermaid
graph LR
    Input["FIM Request<br/>prefix, suffix, stopTokens"]
    Check{Model supports FIM?}
    Error["onError:<br/>Model does not support FIM"]
    SDK["OpenAI SDK"]
    Create["completions.create()<br/>prompt: prefix<br/>suffix: suffix<br/>stop: stopTokens<br/>max_tokens: 300"]
    Response["response.choices[0].text"]
    Output["onFinalMessage({fullText})"]
    
    Input --> Check
    Check -->|No| Error
    Check -->|Yes| SDK
    SDK --> Create
    Create --> Response
    Response --> Output
```

**Important notes:**
- Uses the **completions** endpoint, not chat completions [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:193-200]().
- `supportsFIM` capability must be `true` in model capabilities [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:177-189]().
- Non-streaming response (simpler than chat) [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:202-205]().
- Fixed `max_tokens: 300` for autocomplete [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:197]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:175-208]()

---

## Native Provider Implementations

### Anthropic Implementation

Anthropic uses a native streaming API via the `@anthropic-ai/sdk` package:

```mermaid
sequenceDiagram
    participant Caller
    participant Impl["sendAnthropicChat"]
    participant SDK["Anthropic SDK"]
    participant Stream["MessageStream"]
    
    Caller->>Impl: messages, separateSystemMessage
    Impl->>Impl: anthropicTools()<br/>convert to Anthropic format
    Impl->>Impl: getSendableReasoningInfo()<br/>thinking budget
    Impl->>SDK: new Anthropic({apiKey})
    Impl->>SDK: messages.stream({<br/>  system: separateSystemMessage,<br/>  messages,<br/>  model,<br/>  max_tokens,<br/>  thinking: {budget_tokens}<br/>})
    SDK-->>Impl: stream
    Impl->>Caller: _setAborter(stream.controller.abort)
    
    loop Stream events
        Stream->>Impl: content_block_start<br/>(text, thinking, tool_use)
        Stream->>Impl: content_block_delta<br/>(text_delta, thinking_delta, input_json_delta)
        Impl->>Caller: onText({fullText, fullReasoning, toolCall})
    end
    
    Stream->>Impl: finalMessage
    Impl->>Impl: Extract anthropicReasoning blocks
    Impl->>Impl: rawToolCallObjOfAnthropicParams()
    Impl->>Caller: onFinalMessage({fullText, fullReasoning, anthropicReasoning, toolCall})
```

**Anthropic-Specific Features:**

1. **Separated System Message:** Uses the `system` parameter instead of a message with role `system` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:503]().
2. **Thinking Budget:** Reasoning capability controlled via `thinking: { type: 'enabled', budget_tokens: N }` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:494-500]().
3. **Tool Format:** Uses `anthropic-style` tools via `toAnthropicTool()` converter [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:429-442]().
4. **Content Blocks:** Supports multiple content blocks (text, thinking, redacted_thinking, tool_use) [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:515-561]().
5. **Reasoning Output:** Returns structured `anthropicReasoning` array with thinking/redacted_thinking blocks [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:566]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:458-579]()

### Gemini Implementation

Gemini uses Google's native `@google/genai` SDK:

```mermaid
sequenceDiagram
    participant Caller
    participant Impl["sendGeminiChat"]
    participant SDK["GoogleGenAI"]
    participant Stream["AsyncGenerator"]
    
    Caller->>Impl: messages, separateSystemMessage
    Impl->>Impl: geminiTools()<br/>convert to Gemini FunctionDeclarations
    Impl->>Impl: getSendableReasoningInfo()<br/>thinking budget
    Impl->>SDK: new GoogleGenAI({apiKey})
    Impl->>SDK: models.generateContentStream({<br/>  model,<br/>  config: {<br/>    systemInstruction,<br/>    thinkingConfig: {thinkingBudget},<br/>    tools<br/>  },<br/>  contents: messages<br/>})
    SDK-->>Impl: stream (async generator)
    Impl->>Caller: _setAborter(stream.return)
    
    loop For await chunk of stream
        Stream->>Impl: chunk.text
        Stream->>Impl: chunk.functionCalls
        Impl->>Impl: Accumulate text and tool calls
        Impl->>Caller: onText({fullText, toolCall})
    end
    
    Impl->>Impl: Tool call parsing
    Impl->>Caller: onFinalMessage({fullText, fullReasoning, toolCall})
```

**Gemini-Specific Features:**

1. **System Instruction:** Uses `config.systemInstruction` for separated system messages [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:776]().
2. **Thinking Config:** Reasoning budget via `thinkingConfig: { thinkingBudget: N }` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:777]().
3. **Tool Format:** Uses `gemini-style` with `FunctionDeclaration` objects via `toGeminiFunctionDecl()` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:685-701]().
4. **Function Calls:** Tools streamed as `chunk.functionCalls` array with `name`, `args`, and `id` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:805-816]().
5. **Async Generator:** Stream is a standard async generator (not event-based like Anthropic) [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:797-832]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:717-850]()

---

## Provider-Specific Details

### Ollama

Ollama has both OpenAI-compatible chat and native FIM implementations:

**Chat:** Uses OpenAI-compatible implementation with special endpoint handling [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:967]().
**FIM:** Native implementation using Ollama SDK's `generate()` method with `raw: true` mode [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:652-681]().

```mermaid
graph TB
    OllamaChat["Ollama Chat<br/>via OpenAI SDK"]
    OllamaFIM["Ollama FIM<br/>via Ollama SDK"]
    
    SDK_OAI["new OpenAI({<br/>  baseURL: endpoint/v1,<br/>  apiKey: 'noop'<br/>})"]
    SDK_Native["new Ollama({<br/>  host: endpoint<br/>})"]
    
    ChatCall["chat.completions.create()"]
    FIMCall["generate({<br/>  model,<br/>  prompt: prefix,<br/>  suffix: suffix,<br/>  options: {stop, num_predict},<br/>  raw: true,<br/>  stream: true<br/>})"]
    
    OllamaChat --> SDK_OAI --> ChatCall
    OllamaFIM --> SDK_Native --> FIMCall
```

**Ollama-specific details:**
- Endpoint validation: throws error if endpoint is empty [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:623-625]().
- Model listing via `ollama.list()` for auto-detection [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:634]().
- FIM uses `raw: true` to bypass prompt templates [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:664]().
- Streaming FIM exposes `abort()` function for cancellation [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:673]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:621-681]()

### Mistral

Mistral has separate implementations for chat (OpenAI-compatible) and FIM (native):

**FIM Implementation:**
```mermaid
graph LR
    Input["FIM Request"]
    Check{supportsFIM?}
    SDK["MistralCore SDK"]
    FIM["fimComplete(mistral, {<br/>  model,<br/>  prompt: prefix,<br/>  suffix,<br/>  stream: false,<br/>  maxTokens: 300,<br/>  stop<br/>})"]
    Parse["Parse content from<br/>response.choices[0].message.content"]
    Output["onFinalMessage"]
    
    Input --> Check
    Check -->|No| Error["onError: Model does not support FIM"]
    Check -->|Yes| SDK
    SDK --> FIM
    FIM --> Parse
    Parse --> Output
```

**Notes:**
- Uses `@mistralai/mistralai/core.js` and `@mistralai/mistralai/funcs/fimComplete.js` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:599-606]().
- Non-streaming FIM (unlike Ollama) [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:602]().
- Content can be string or array of chunks [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:608-612]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:585-617]()

### AWS Bedrock

AWS Bedrock requires a proxy for OpenAI compatibility:

```mermaid
graph TB
    Bedrock["AWS Bedrock Provider"]
    
    Settings["Provider Settings<br/>endpoint (optional)<br/>apiKey<br/>region"]
    
    Check{endpoint specified?}
    
    Custom["Use custom endpoint<br/>(Bedrock-Access-Gateway<br/>or other proxy)"]
    Default["Default to local<br/>LiteLLM proxy<br/>localhost:4000/v1"]
    
    Normalize["Normalize endpoint<br/>ensure ends with /v1"]
    
    SDK["new OpenAI({<br/>  baseURL,<br/>  apiKey<br/>})"]
    
    Bedrock --> Settings
    Settings --> Check
    Check -->|Yes| Custom
    Check -->|No| Default
    Custom --> Normalize
    Default --> Normalize
    Normalize --> SDK
```

**AWS Bedrock Notes:**
- Native Bedrock runtime endpoint is **NOT** OpenAI-compatible.
- Requires proxy setup (LiteLLM or Bedrock-Access-Gateway) [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:125-146]().
- If no endpoint specified, defaults to `http://localhost:4000/v1` (local LiteLLM) [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:133]().
- Endpoint normalization ensures path ends with `/v1` [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:139-142]().

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:125-146]()

---

## Tool Format Conversion

Different providers use different tool calling formats. Void converts from `InternalToolInfo` to provider-specific formats:

### OpenAI-Style Tools

```typescript
// toOpenAICompatibleTool()
{
  type: 'function',
  function: {
    name: string,
    description: string,
    parameters: {
      type: 'object',
      properties: {
        [key: string]: {
          description: string,
          type: 'string'
        }
      }
    }
  }
}
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:211-231]()

### Anthropic-Style Tools

```typescript
// toAnthropicTool()
{
  name: string,
  description: string,
  input_schema: {
    type: 'object',
    properties: {
      [key: string]: {
        description: string,
        type: 'string'
      }
    }
  }
}
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:429-442]()

### Gemini-Style Tools

```typescript
// toGeminiFunctionDecl()
{
  name: string,
  description: string,
  parameters: {
    type: Type.OBJECT,
    properties: {
      [key: string]: {
        type: Type.STRING,
        description: string
      }
    }
  }
}
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:685-701]()

---

## Model Listing and Auto-Detection

Void auto-detects available models for local providers:

### OpenAI-Compatible Listing

```mermaid
sequenceDiagram
    participant Caller
    participant List["_openaiCompatibleList"]
    participant SDK["OpenAI SDK"]
    
    Caller->>List: providerName, settingsOfProvider
    List->>SDK: newOpenAICompatibleSDK()
    List->>SDK: openai.models.list()
    SDK-->>List: response (paginated)
    
    loop While hasNextPage()
        List->>SDK: getNextPage()
        SDK-->>List: more models
    end
    
    List->>List: Collect all models<br/>(OpenAIModel[])
    List->>Caller: onSuccess({models})
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:392-423]()

### Ollama Listing

```mermaid
sequenceDiagram
    participant Caller
    participant List["ollamaList"]
    participant SDK["Ollama SDK"]
    
    Caller->>List: settingsOfProvider
    List->>SDK: newOllamaSDK({endpoint})
    List->>SDK: ollama.list()
    SDK-->>List: response.models
    List->>Caller: onSuccess({models})
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:628-650]()

---

## Error Handling Patterns

### API Key Validation

All implementations check for 401 errors and convert to user-friendly messages:

```typescript
// OpenAI-compatible
.catch(error => {
  if (error instanceof OpenAI.APIError && error.status === 401) {
    onError({ message: invalidApiKeyMessage(providerName), fullError: error });
  }
  else {
    onError({ message: error + '', fullError: error });
  }
})
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:384-387](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:574-577]()

### Model Capability Checks

FIM implementations verify model support before execution:

```typescript
const { supportsFIM } = getModelCapabilities(providerName, modelName, overridesOfModel)

if (!supportsFIM) {
  // ... trigger onError
}
```

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:177-189]()

---

## Provider Settings Structure

Each provider has specific settings defined in `defaultProviderSettings`:

| Provider | Settings Fields |
|----------|----------------|
| `openAI` | `apiKey` |
| `anthropic` | `apiKey` |
| `gemini` | `apiKey` |
| `deepseek` | `apiKey` |
| `ollama` | `endpoint` |
| `vLLM` | `endpoint` |
| `lmStudio` | `endpoint` |
| `liteLLM` | `endpoint` |
| `openRouter` | `apiKey` |
| `groq` | `apiKey` |
| `xAI` | `apiKey` |
| `mistral` | `apiKey` |
| `openAICompatible` | `endpoint`, `apiKey`, `headersJSON` |
| `googleVertex` | `region`, `project` |
| `microsoftAzure` | `project`, `apiKey`, `azureApiVersion` |
| `awsBedrock` | `apiKey`, `region`, `endpoint` |

**Sources:** [src/vs/workbench/contrib/void/common/modelCapabilities.ts:12-68]()

---

# Page: Model Capabilities and Configuration

# Model Capabilities and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This document describes how Void defines and manages model capabilities across different LLM providers. It covers the static capability definitions that determine how models are configured, what features they support, and how they communicate with their respective APIs.

For information about how provider implementations use these capabilities when sending messages, see [4.2 Provider Implementations](). For details on message format conversion using these capabilities, see [4.5 Message Format Conversion](). For reasoning-specific configuration, see [4.4 Reasoning and Extended Thinking]().

---

## Model Capability System Architecture

Void maintains a centralized capability system that defines static properties for each model. These capabilities are immutable at runtime but can be overridden by users through the settings system.

### Core Type Structure

The `VoidStaticModelInfo` type defines all model capabilities:

```typescript
type VoidStaticModelInfo = {
  contextWindow: number;
  reservedOutputTokenSpace: number | null;
  supportsSystemMessage: false | 'system-role' | 'developer-role' | 'separated';
  specialToolFormat?: 'openai-style' | 'anthropic-style' | 'gemini-style';
  supportsFIM: boolean;
  additionalOpenAIPayload?: { [key: string]: string };
  reasoningCapabilities: false | { /* reasoning config */ };
  cost: { input: number; output: number; cache_read?: number; cache_write?: number; };
  downloadable: false | { sizeGb: number | 'not-known' };
}
```

**Diagram: Model Capability Type Hierarchy**

```mermaid
graph TB
    ["VoidStaticModelInfo"]
    
    subgraph "Context Management"
        ["contextWindow: number"]
        ["reservedOutputTokenSpace: number | null"]
    end
    
    subgraph "Message Format"
        ["supportsSystemMessage: false | 'system-role' | 'developer-role' | 'separated'"]
        ["specialToolFormat?: 'openai-style' | 'anthropic-style' | 'gemini-style'"]
    end
    
    subgraph "Feature Support"
        ["supportsFIM: boolean"]
        ["reasoningCapabilities: false | ReasoningConfig"]
    end
    
    subgraph "Provider-Specific"
        ["additionalOpenAIPayload?: { [key: string]: string }"]
    end
    
    subgraph "Informational"
        ["cost: { input, output, cache_read?, cache_write? }"]
        ["downloadable: false | { sizeGb: number | 'not-known' }"]
    end
    
    ["VoidStaticModelInfo"] --> ["contextWindow: number"]
    ["VoidStaticModelInfo"] --> ["reservedOutputTokenSpace: number | null"]
    ["VoidStaticModelInfo"] --> ["supportsSystemMessage: false | 'system-role' | 'developer-role' | 'separated'"]
    ["VoidStaticModelInfo"] --> ["specialToolFormat?: 'openai-style' | 'anthropic-style' | 'gemini-style'"]
    ["VoidStaticModelInfo"] --> ["supportsFIM: boolean"]
    ["VoidStaticModelInfo"] --> ["reasoningCapabilities: false | ReasoningConfig"]
    ["VoidStaticModelInfo"] --> ["additionalOpenAIPayload?: { [key: string]: string }"]
    ["VoidStaticModelInfo"] --> ["cost: { input, output, cache_read?, cache_write? }"]
    ["VoidStaticModelInfo"] --> ["downloadable: false | { sizeGb: number | 'not-known' }"]
```

Sources: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:162-203]()

---

## Provider and Model Configuration Storage

Model capabilities are organized by provider, with each provider maintaining both static capability definitions and model-specific configurations.

**Diagram: Configuration Data Flow**

```mermaid
graph LR
    subgraph "Static Definitions"
        ["defaultProviderSettings"]
        ["defaultModelsOfProvider"]
        ["VoidStaticProviderInfo"]
    end
    
    subgraph "Provider Implementations"
        ["openAISettings"]
        ["anthropicSettings"]
        ["geminiSettings"]
    end
    
    subgraph "Runtime Usage"
        ["getModelCapabilities()"]
        ["getProviderCapabilities()"]
    end
    
    ["defaultProviderSettings"] --> ["openAISettings"]
    ["defaultModelsOfProvider"] --> ["openAISettings"]
    ["VoidStaticProviderInfo"] --> ["openAISettings"]
    
    ["defaultProviderSettings"] --> ["anthropicSettings"]
    ["VoidStaticProviderInfo"] --> ["anthropicSettings"]
    
    ["openAISettings"] --> ["getModelCapabilities()"]
    ["anthropicSettings"] --> ["getModelCapabilities()"]
    ["geminiSettings"] --> ["getModelCapabilities()"]
    
    ["openAISettings"] --> ["getProviderCapabilities()"]
    ["anthropicSettings"] --> ["getProviderCapabilities()"]
```

Sources: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:12-158](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:236-240]()

---

## Context Window Management

Context windows define the maximum number of input tokens a model can process. Void reserves space for output tokens to ensure requests don't exceed limits.

### Configuration Fields

| Field | Type | Purpose |
|-------|------|---------|
| `contextWindow` | `number` | Maximum input tokens the model accepts |
| `reservedOutputTokenSpace` | `number \| null` | Tokens reserved for output (defaults to 4096 if null) |

### Examples Across Providers

| Model | Context Window | Reserved Output | Effective Input Limit |
|-------|----------------|-----------------|----------------------|
| `gpt-4.1` | 1,047,576 | 32,768 | 1,014,808 |
| `claude-3-7-sonnet-20250219` | 200,000 | 8,192 | 191,808 |
| `gemini-2.5-pro-exp-03-25` | 1,048,576 | 8,192 | 1,040,384 |
| `o3` | 1,047,576 | 32,768 | 1,014,808 |
| `deepseek-chat` | 64,000 | 8,000 | 56,000 |

### Reasoning Context Windows

Models with reasoning capabilities may reserve additional output space when reasoning is enabled:

```typescript
reasoningCapabilities: {
  supportsReasoning: true,
  reasoningReservedOutputTokenSpace: 8192,  // Overrides normal reservedOutputTokenSpace
  // ...
}
```

Sources: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:166-167](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:605-703](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:808-918]()

---

## System Message Support

Different providers handle system messages differently. Void abstracts these differences through the `supportsSystemMessage` field.

### System Message Modes

| Mode | Description | Providers |
|------|-------------|-----------|
| `false` | No system message support | o1-mini, some open source models |
| `'system-role'` | System message as first message with role `"system"` | OpenAI (GPT-4), Mistral, Groq, most open source |
| `'developer-role'` | System message with role `"developer"` | OpenAI (o3, o4-mini, o1 series) |
| `'separated'` | System message passed as separate parameter | Anthropic, Gemini |

**Diagram: System Message Handling by Provider**

```mermaid
graph TB
    ["System Message from User"]
    
    subgraph "OpenAI-Compatible"
        ["'system-role'"]
        ["'developer-role'"]
    end
    
    subgraph "Provider-Specific"
        ["'separated' (Anthropic/Gemini)"]
    end
    
    subgraph "No Support"
        ["false"]
    end
    
    ["System Message from User"] --> ["'system-role'"]
    ["System Message from User"] --> ["'developer-role'"]
    ["System Message from User"] --> ["'separated' (Anthropic/Gemini)"]
    ["System Message from User"] --> ["false"]
```

### Implementation Example

```typescript
// OpenAI 'system-role'
messages = [{ role: 'system', content: systemMessage }, ...userMessages]

// OpenAI 'developer-role'
messages = [{ role: 'developer', content: systemMessage }, ...userMessages]

// Anthropic 'separated'
anthropic.messages.stream({
  system: separateSystemMessage,  // Passed separately
  messages: messages,             // No system message in array
  // ...
})

// Gemini 'separated'
genAI.models.generateContentStream({
  config: {
    systemInstruction: separateSystemMessage,  // Passed in config
  },
  contents: messages,  // No system message in array
})
```

Sources: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:169](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:273-310](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:487-495](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:781-789]()

---

## Tool Format Support

Void supports three native tool calling formats, with XML fallback for models without native support.

### Tool Format Types

| Format | Description | Providers | Features |
|--------|-------------|-----------|----------|
| `'openai-style'` | OpenAI function calling API | OpenAI, Groq, xAI, Mistral, local providers | Parallel tool calls, streaming support |
| `'anthropic-style'` | Anthropic tool use API | Anthropic | Rich parameter validation, tool choice control |
| `'gemini-style'` | Gemini function declarations | Gemini | Type-safe parameters, nested objects |
| `undefined` | XML tool calling fallback | Any model without native support | Uses XML tags parsed by `extractXMLToolsWrapper` |

### Tool Format Conversion Flow

**Diagram: Tool Call Format Transformation**

```mermaid
graph TB
    subgraph "Internal Tool Definition"
        ["InternalToolInfo"]
    end
    
    subgraph "Format Conversion Functions"
        ["toOpenAICompatibleTool()"]
        ["toAnthropicTool()"]
        ["toGeminiFunctionDecl()"]
        ["extractXMLToolsWrapper()"]
    end
    
    subgraph "Provider-Specific Formats"
        ["OpenAI Tool"]
        ["Anthropic Tool"]
        ["Gemini Tool"]
        ["XML Format"]
    end
    
    ["InternalToolInfo"] --> ["toOpenAICompatibleTool()"]
    ["InternalToolInfo"] --> ["toAnthropicTool()"]
    ["InternalToolInfo"] --> ["toGeminiFunctionDecl()"]
    ["InternalToolInfo"] --> ["extractXMLToolsWrapper()"]
    
    ["toOpenAICompatibleTool()"] --> ["OpenAI Tool"]
    ["toAnthropicTool()"] --> ["Anthropic Tool"]
    ["toGeminiFunctionDecl()"] --> ["Gemini Tool"]
    ["extractXMLToolsWrapper()"] --> ["XML Format"]
```

Sources: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:170](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:210-242](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:429-453](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:685-712]()

---

## FIM Support for Autocomplete

Fill-In-Middle (FIM) is a specialized capability required for autocomplete features, where the model completes code given prefix and suffix context.

### FIM-Capable Models

Models with `supportsFIM: true` are designed specifically for code completion:

| Provider | FIM Models |
|----------|------------|
| Mistral | `codestral-latest`, `magistral-medium-latest` |
| Ollama/vLLM | `qwen2.5coder`, `starcoder2`, `codegemma:2b` |

### FIM Filtering in Settings

The autocomplete feature automatically filters models to only show FIM-capable options in the UI via `modelFilterOfFeatureName` in `voidSettingsService.ts`.

Sources: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:171](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:348-381](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:107-120]()

---

## Reasoning Capabilities

Models with reasoning capabilities can perform extended thinking before generating responses. Void supports multiple reasoning configuration styles.

### Reasoning Configuration Structure

```typescript
reasoningCapabilities: false | {
  readonly supportsReasoning: true;
  readonly canTurnOffReasoning: boolean;      // User can disable reasoning
  readonly canIOReasoning: boolean;           // Model outputs reasoning text
  readonly reasoningReservedOutputTokenSpace?: number;
  readonly reasoningSlider?:
    | { type: 'budget_slider'; min: number; max: number; default: number }
    | { type: 'effort_slider'; values: string[]; default: string };
  readonly openSourceThinkTags?: [string, string];  // e.g., ['']
}
```

### Reasoning Slider Types

- **Budget Slider** (Anthropic, Gemini): Controls maximum reasoning tokens via `budget_tokens`.
- **Effort Slider** (OpenAI): Controls reasoning effort level (`low`, `medium`, `high`).
- **Open Source Think Tags** (DeepSeek, QwQ): Model outputs reasoning in special tags parsed by `extractReasoningWrapper`.

Sources: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:176-191](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:226-234](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:613-614](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:818-824]()

---

## Model Discovery and Fallback System

Void maintains default model lists per provider and implements intelligent fallback logic for unknown models via `extensiveModelOptionsFallback`.

**Diagram: Model Discovery Flow**

```mermaid
graph TB
    subgraph "Static Definitions"
        ["defaultModelsOfProvider"]
        ["openSourceModelOptions_assumingOAICompat"]
    end
    
    subgraph "Provider-Specific Config"
        ["openAIModelOptions"]
        ["anthropicModelOptions"]
    end
    
    subgraph "Runtime Model Lookup"
        ["getModelCapabilities()"]
        ["1. Check provider modelOptions"]
        ["2. Call modelOptionsFallback()"]
        ["3. extensiveModelOptionsFallback()"]
    end
    
    subgraph "Fallback Logic"
        ["Check model name patterns"]
        ["Check open source patterns"]
        ["Return null"]
    end
    
    ["defaultModelsOfProvider"] --> ["openAIModelOptions"]
    ["defaultModelsOfProvider"] --> ["anthropicModelOptions"]
    ["openSourceModelOptions_assumingOAICompat"] --> ["3. extensiveModelOptionsFallback()"]
    
    ["getModelCapabilities()"] --> ["1. Check provider modelOptions"]
    ["1. Check provider modelOptions"] --> ["2. Call modelOptionsFallback()"]
    ["2. Call modelOptionsFallback()"] --> ["3. extensiveModelOptionsFallback()"]
    ["3. extensiveModelOptionsFallback()"] --> ["Check model name patterns"]
    ["3. extensiveModelOptionsFallback()"] --> ["Check open source patterns"]
    ["Check model name patterns"] --> ["Return null"]
```

Sources: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:74-158](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:393-471](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:586-600]()

---

## Model Overrides System

Users can customize model capabilities through the overrides system, stored in `overridesOfModel` state in the `VoidSettingsService`.

### Overridable Fields

Only specific fields can be overridden by users:
- `contextWindow`
- `reservedOutputTokenSpace`
- `supportsSystemMessage`
- `specialToolFormat`
- `supportsFIM`
- `reasoningCapabilities`
- `additionalOpenAIPayload`

Sources: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:208-221](), [src/vs/workbench/contrib/void/common/voidSettingsService.ts:477-497]()

---

## Summary

Void's model capability system provides a centralized, type-safe way to define and manage LLM model properties across providers. It bridges provider diversity with a unified capability model, enabling features like chat, autocomplete, and code editing to work seamlessly across any supported LLM.

---

# Page: Reasoning and Extended Thinking

# Reasoning and Extended Thinking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



## Purpose and Scope

This document describes the **reasoning and extended thinking capabilities** in the Void editor. It details how Void manages advanced LLM features such as explicit reasoning chains, "thinking budgets," effort sliders, and the parsing of reasoning tokens from model streams.

The reasoning system is designed to be provider-agnostic at the interface level while providing deep integration for specific implementations like Anthropic's `thinking` blocks, OpenAI's `reasoning_effort`, and open-source `']`) for parsing in-band reasoning. [src/vs/workbench/contrib/void/common/modelCapabilities.ts:186-187]() |

**Sources:**
- `VoidStaticModelInfo` definition: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:162-203]()

---

## 2. Implementation Logic and Provider Support

Reasoning logic is split between static configuration in `modelCapabilities.ts` and runtime execution in `sendLLMMessage.impl.ts`.

### Diagram: Reasoning Configuration to Execution Flow
This diagram maps the high-level concept of "Reasoning" to the specific code entities that handle data flow.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User enables 'Thinking'"]
        UI_Slider["Reasoning Slider (UI)"]
    end

    subgraph "Code Entity Space (System Names)"
        VoidSettingsService["VoidSettingsService (Settings Storage)"]
        ModelInfo["VoidStaticModelInfo (modelCapabilities.ts)"]
        LLMMessageService["sendLLMMessage (Dispatcher)"]
        ProviderImpl["sendAnthropicChat / sendOpenAIChat (sendLLMMessage.impl.ts)"]
        ExtractWrapper["extractReasoningWrapper (Parser)"]
    end

    UserIntent --> UI_Slider
    UI_Slider --> VoidSettingsService
    VoidSettingsService -- "reasoningEnabled / reasoningValue" --> LLMMessageService
    ModelInfo -- "defines capability" --> LLMMessageService
    LLMMessageService --> ProviderImpl
    ProviderImpl -- "Raw Stream" --> ExtractWrapper
    ExtractWrapper -- "fullReasoning string" --> UserIntent
```
**Sources:**
- `VoidSettingsService` usage: [src/vs/workbench/contrib/void/browser/voidSettingsService.ts:10-20]()
- `sendLLMMessage` dispatch: [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.ts:50-100]()
- Provider implementations: [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:1-967]()

---

## 3. Provider-Specific Reasoning Mechanisms

### Anthropic (Claude 3.7+)
Anthropic uses a "Thinking Budget." Void implements this by adding a `thinking` object to the request payload if enabled.
- **Payload**: Includes `type: 'enabled'` and `budget_tokens`. [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:469-493]()
- **Response**: Handled via `thinking_delta` and `signature` blocks in the stream. [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:520-572]()

### OpenAI (o1, o3-mini)
OpenAI uses a qualitative "Reasoning Effort."
- **Payload**: The `reasoning_effort` parameter is set to `low`, `medium`, or `high`. [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:284-290]()
- **Note**: As of current implementation, OpenAI does not stream reasoning tokens to the client; reasoning is internal. [src/vs/workbench/contrib/void/common/modelCapabilities.ts:707-714]()

### DeepSeek and Open Source
DeepSeek and models like Llama-3-Thinking often use explicit tags or specific delta fields.
- **DeepSeek**: Uses a `reasoning_content` field in the streaming delta. [src/vs/workbench/contrib/void/common/modelCapabilities.ts:950-953]()
- **Ollama/OpenSource**: Void uses `extractReasoningWrapper` to look for tags like `` within the standard content stream. [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:316-319]()

---

## 4. The Reasoning Output Pipeline

When reasoning is enabled, the `onText` callback in `sendLLMMessage` provides two distinct strings: the standard `text` and the `fullReasoning`.

### Diagram: Streaming Data Flow (Natural Language to Code)
This diagram shows how raw provider data is converted into structured UI updates.

```mermaid
sequenceDiagram
    participant P as Provider API (Anthropic/DeepSeek)
    participant S as sendLLMMessage.impl.ts
    participant W as extractReasoningWrapper
    participant UI as SidebarChat.tsx (React UI)

    P->>S: Chunk (reasoning_content or thinking_delta)
    S->>W: Process Raw Chunk
    W->>W: Update "internalReasoning" buffer
    W-->>S: Return "reasoning" vs "content"
    S->>UI: onText({ reasoning: "...", text: "..." })
    Note over UI: Renders reasoning in "Thinking..." dropdown
```

**Sources:**
- `onText` signature: [src/vs/workbench/contrib/void/common/llmMessageService.ts:35-45]()
- Reasoning wrapper logic: [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:316-340]()
- UI state management: [src/vs/workbench/contrib/void/browser/chatThreadService.ts:200-250]()

---

## 5. UI Controls: getIsReasoningEnabledState

The visibility and state of reasoning controls are managed by `VoidSettingsService`. The UI queries whether a model supports reasoning before rendering the sliders.

- **Settings Integration**: The reasoning toggle and slider values are stored per-provider and per-feature (Chat, Autocomplete, etc.). [src/vs/workbench/contrib/void/browser/voidSettingsService.ts:115-130]()
- **Model Detection**: The `supportsReasoning` flag in `VoidStaticModelInfo` is the source of truth for showing the "Reasoning" button in the chat input bar. [src/vs/workbench/contrib/void/common/modelCapabilities.ts:176-176]()

### Reasoning Slider Types
1. **Budget Slider**: Configures `max_tokens` specifically for the thinking process. Used by Anthropic. [src/vs/workbench/contrib/void/common/modelCapabilities.ts:180-182]()
2. **Effort Slider**: Configures qualitative depth. Used by OpenAI and DeepSeek. [src/vs/workbench/contrib/void/common/modelCapabilities.ts:183-185]()

**Sources:**
- Slider definitions: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:180-185]()
- Anthropic capability setup: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:573-583]()
- OpenAI capability setup: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:707-714]()
- DeepSeek capability setup: [src/vs/workbench/contrib/void/common/modelCapabilities.ts:950-953]()

---

# Page: Message Format Conversion

# Message Format Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



This page documents the message conversion pipeline that transforms Void's internal message format into provider-specific formats required by different LLM APIs (OpenAI, Anthropic, Gemini, etc.). The conversion handles role mapping, tool call formatting, reasoning/thinking support, system message placement, and context window management.

For information about how converted messages are sent to providers, see [LLM Message Pipeline and Dispatch](#4.1). For provider-specific implementations, see [Provider Implementations](#4.2).

---

## Conversion Pipeline Overview

The conversion pipeline transforms internal chat history into provider-specific formats before transmission to LLM APIs.

```mermaid
graph TB
    subgraph "Internal Format"
        ChatMessages["ChatMessage[]<br/>(Internal Format)"]
    end
    
    subgraph "Conversion Service"
        ConvertService["ConvertToLLMMessageService"]
        PrepareMessages["prepareLLMChatMessages()"]
        ContextMgmt["Context Window<br/>Management"]
        SystemMsg["System Message<br/>Construction"]
        ToolConvert["Tool Call<br/>Conversion"]
    end
    
    subgraph "Provider Formats"
        OpenAIFormat["OpenAILLMChatMessage[]"]
        AnthropicFormat["AnthropicLLMChatMessage[]"]
        GeminiFormat["GeminiLLMChatMessage[]"]
    end
    
    subgraph "Provider SDKs"
        OpenAISDK["OpenAI SDK"]
        AnthropicSDK["Anthropic SDK"]
        GeminiSDK["Gemini SDK"]
    end
    
    ChatMessages --> ConvertService
    ConvertService --> PrepareMessages
    PrepareMessages --> ContextMgmt
    PrepareMessages --> SystemMsg
    PrepareMessages --> ToolConvert
    
    ToolConvert --> OpenAIFormat
    ToolConvert --> AnthropicFormat
    ToolConvert --> GeminiFormat
    
    OpenAIFormat --> OpenAISDK
    AnthropicFormat --> AnthropicSDK
    GeminiFormat --> GeminiSDK
```

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:1-768](), [src/vs/workbench/contrib/void/browser/chatThreadService.ts:732-832]()

---

## Internal Message Format

Void uses a unified internal message format (`ChatMessage`) that represents the chat history independently of any specific provider.

### ChatMessage Type Structure

| Role | Purpose | Key Fields |
|------|---------|-----------|
| `user` | User input messages | `content`, `displayContent`, `selections` |
| `assistant` | LLM responses | `displayContent`, `reasoning`, `anthropicReasoning` |
| `tool` | Tool call results | `name`, `params`, `result`, `type`, `rawParams` |
| `checkpoint` | File state snapshots | `voidFileSnapshotOfURI` |
| `interrupted_streaming_tool` | Canceled tool calls | `name`, `mcpServerName` |

```mermaid
graph TB
    subgraph "ChatMessage Types"
        UserMsg["User Message<br/>{role: 'user',<br/>content: string,<br/>selections: StagingSelectionItem[]}"]
        
        AssistantMsg["Assistant Message<br/>{role: 'assistant',<br/>displayContent: string,<br/>reasoning: string,<br/>anthropicReasoning: AnthropicReasoning[]}"]
        
        ToolMsg["Tool Message<br/>{role: 'tool',<br/>name: ToolName,<br/>params: ToolCallParams,<br/>result: ToolResult,<br/>type: 'success' | 'tool_error' | ...}"]
        
        CheckpointMsg["Checkpoint Message<br/>{role: 'checkpoint',<br/>type: 'user_edit' | 'tool_edit',<br/>voidFileSnapshotOfURI: {...}}"]
        
        InterruptedMsg["Interrupted Tool<br/>{role: 'interrupted_streaming_tool',<br/>name: ToolName}"]
    end
    
    ChatMessage["ChatMessage<br/>(Union Type)"]
    
    ChatMessage --> UserMsg
    ChatMessage --> AssistantMsg
    ChatMessage --> ToolMsg
    ChatMessage --> CheckpointMsg
    ChatMessage --> InterruptedMsg
```

**Sources:** [src/vs/workbench/contrib/void/common/chatThreadServiceTypes.ts:50-82]()

---

## Provider-Specific Message Formats

Different providers require different message structures. The conversion service transforms the internal format into one of three provider-specific formats.

### Format Comparison

| Feature | OpenAI Format | Anthropic Format | Gemini Format |
|---------|---------------|------------------|---------------|
| **System Message** | `role: 'system'` or `'developer'` | Separate `system` parameter | In first user message |
| **Assistant Role** | `role: 'assistant'` | `role: 'assistant'` | `role: 'model'` |
| **Tool Calls** | `tool_calls` array | `content` array with `tool_use` | `parts` array with `functionCall` |
| **Tool Results** | `role: 'tool'` | `content` array with `tool_result` | `parts` array with `functionResponse` |
| **Reasoning** | Not supported natively | `thinking` content blocks | Not supported natively |

```mermaid
graph LR
    subgraph "OpenAI Format"
        OAI_System["role: 'system'<br/>content: string"]
        OAI_User["role: 'user'<br/>content: string"]
        OAI_Assistant["role: 'assistant'<br/>content: string<br/>tool_calls?: [...]"]
        OAI_Tool["role: 'tool'<br/>content: string<br/>tool_call_id: string"]
    end
    
    subgraph "Anthropic Format"
        ANT_System["system: string<br/>(separate field)"]
        ANT_User["role: 'user'<br/>content: [{type: 'text'}, ...]"]
        ANT_Assistant["role: 'assistant'<br/>content: [{type: 'thinking'}, {type: 'tool_use'}, ...]"]
    end
    
    subgraph "Gemini Format"
        GEM_User["role: 'user'<br/>parts: [{text: string}, ...]"]
        GEM_Model["role: 'model'<br/>parts: [{functionCall: {...}}, ...]"]
    end
```

**Sources:** [src/vs/workbench/contrib/void/common/sendLLMMessageTypes.ts:32-78](), [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:143-768]()

---

## ConvertToLLMMessageService

The `ConvertToLLMMessageService` is the central conversion engine. It provides two main conversion methods.

### Service Interface

```mermaid
graph TB
    Interface["IConvertToLLMMessageService"]
    
    PrepareChat["prepareLLMChatMessages()<br/>Converts chat history<br/>Returns: {messages, separateSystemMessage}"]
    
    PrepareFIM["prepareLLMFIMMessage()<br/>Converts autocomplete context<br/>Returns: {prefix, suffix, stopTokens}"]
    
    Interface --> PrepareChat
    Interface --> PrepareFIM
    
    PrepareChat --> ContextWindow["applyContextWindowLimit()"]
    PrepareChat --> SystemMsgBuilder["buildSystemMessage()"]
    PrepareChat --> RoleConversion["convertChatMessageRole()"]
    PrepareChat --> ToolConversion["convertToolMessage()"]
    
    PrepareFIM --> PrefixSuffix["extractPrefixSuffix()"]
```

### prepareLLMChatMessages Method

The main conversion method follows this pipeline:

1. **Filter Internal Messages**: Remove checkpoints, keep only user/assistant/tool messages
2. **Build System Message**: Construct system message with workspace context
3. **Convert Message Roles**: Transform internal roles to provider-specific roles
4. **Convert Tool Messages**: Format tool calls and results for the provider
5. **Apply Context Window**: Trim messages to fit within model's context window
6. **Separate System Message**: Extract system message if provider requires it

```mermaid
graph TB
    Input["ChatMessage[]<br/>(Internal)"]
    
    Filter["Filter Messages<br/>Remove checkpoints"]
    BuildSys["Build System Message<br/>chat_systemMessage()"]
    Convert["Convert Roles<br/>convertChatMessageRole()"]
    ConvertTools["Convert Tools<br/>convertToolMessage()"]
    ApplyContext["Apply Context Window<br/>applyContextWindowLimit()"]
    ExtractSys["Extract System Message<br/>if provider requires separation"]
    
    Output["LLMChatMessage[]<br/>+ separateSystemMessage"]
    
    Input --> Filter
    Filter --> BuildSys
    BuildSys --> Convert
    Convert --> ConvertTools
    ConvertTools --> ApplyContext
    ApplyContext --> ExtractSys
    ExtractSys --> Output
```

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:143-330]()

---

## Message Role Conversion

The service converts internal message roles to provider-specific roles based on model capabilities.

### Role Mapping Logic

```mermaid
graph TB
    ChatMsg["ChatMessage<br/>(Internal)"]
    
    CheckRole{"message.role?"}
    
    UserBranch["role: 'user'"]
    AssistantBranch["role: 'assistant'"]
    ToolBranch["role: 'tool'"]
    InterruptedBranch["role: 'interrupted_streaming_tool'"]
    
    UserOutput["LLMMessage<br/>role: 'user'<br/>content: message.content"]
    
    AssistantOutput["LLMMessage<br/>role: 'assistant'<br/>content: message.displayContent"]
    
    ToolOutput["convertToolMessage()<br/>Provider-specific tool format"]
    
    InterruptedOutput["XML tool call marker<br/>(for providers without native tools)"]
    
    ChatMsg --> CheckRole
    CheckRole -->|user| UserBranch
    CheckRole -->|assistant| AssistantBranch
    CheckRole -->|tool| ToolBranch
    CheckRole -->|interrupted| InterruptedBranch
    
    UserBranch --> UserOutput
    AssistantBranch --> AssistantOutput
    ToolBranch --> ToolOutput
    InterruptedBranch --> InterruptedOutput
```

### User Message Conversion

User messages include selections (attached files) in their content:

```
User message content:
{user's actual message}

SELECTIONS
file1.ts
file2.ts
{file contents...}
```

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:445-519](), [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:587-666]()

---

## Tool Call Conversion

Tool calls and results are formatted differently for each provider. The conversion handles three provider tool formats: OpenAI-style, Anthropic-style, and Gemini-style.

### Tool Conversion Pipeline

```mermaid
graph TB
    ToolMsg["ToolMessage<br/>{name, params, result, rawParams}"]
    
    CheckFormat{"specialToolFormat?"}
    
    OpenAIStyle["openai-style"]
    AnthropicStyle["anthropic-style"]
    GeminiStyle["gemini-style"]
    XMLFallback["No native support<br/>(use XML)"]
    
    OpenAIConvert["Assistant: tool_calls array<br/>Tool: role='tool', tool_call_id"]
    AnthropicConvert["Assistant: content[{type: 'tool_use'}]<br/>User: content[{type: 'tool_result'}]"]
    GeminiConvert["Model: parts[{functionCall}]<br/>User: parts[{functionResponse}]"]
    XMLConvert["User: XML format<br/><tool_name>...</tool_name>"]
    
    ToolMsg --> CheckFormat
    CheckFormat -->|openai-style| OpenAIStyle
    CheckFormat -->|anthropic-style| AnthropicStyle
    CheckFormat -->|gemini-style| GeminiStyle
    CheckFormat -->|null/undefined| XMLFallback
    
    OpenAIStyle --> OpenAIConvert
    AnthropicStyle --> AnthropicConvert
    GeminiStyle --> GeminiConvert
    XMLFallback --> XMLConvert
```

### OpenAI Tool Format

For providers using OpenAI-style tools:

**Tool Call (Assistant Message)**:
```typescript
{
  role: 'assistant',
  content: '',
  tool_calls: [{
    type: 'function',
    id: 'call_123',
    function: {
      name: 'read_file',
      arguments: '{"uri":"/path/to/file","page_number":1}'
    }
  }]
}
```

**Tool Result (Tool Message)**:
```typescript
{
  role: 'tool',
  content: '<file contents>',
  tool_call_id: 'call_123'
}
```

### Anthropic Tool Format

For Anthropic:

**Tool Call (Assistant Message)**:
```typescript
{
  role: 'assistant',
  content: [{
    type: 'tool_use',
    id: 'toolu_123',
    name: 'read_file',
    input: {
      uri: '/path/to/file',
      page_number: 1
    }
  }]
}
```

**Tool Result (User Message)**:
```typescript
{
  role: 'user',
  content: [{
    type: 'tool_result',
    tool_use_id: 'toolu_123',
    content: '<file contents>'
  }]
}
```

### Gemini Tool Format

For Gemini:

**Tool Call (Model Message)**:
```typescript
{
  role: 'model',
  parts: [{
    functionCall: {
      id: 'call_123',
      name: 'read_file',
      args: {
        uri: '/path/to/file',
        page_number: 1
      }
    }
  }]
}
```

**Tool Result (User Message)**:
```typescript
{
  role: 'user',
  parts: [{
    functionResponse: {
      id: 'call_123',
      name: 'read_file',
      response: {
        output: '<file contents>'
      }
    }
  }]
}
```

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:333-442](), [src/vs/workbench/contrib/void/electron-main/llmMessage/sendLLMMessage.impl.ts:210-267]()

---

## System Message Construction

The system message provides context about the workspace, available tools, and instructions. Its placement varies by provider.

### System Message Components

```mermaid
graph TB
    Components["System Message Components"]
    
    Header["Header<br/>Role description<br/>(agent vs assistant)"]
    
    Workspace["Workspace Context<br/>- Workspace folders<br/>- Directory structure<br/>- Open files<br/>- Active file<br/>- Persistent terminals"]
    
    Tools["Tool Definitions<br/>- Available tools based on chatMode<br/>- Tool parameters<br/>- Tool calling guidelines"]
    
    Rules["Behavior Rules<br/>- How to interact<br/>- Response format<br/>- Code output guidelines"]
    
    Components --> Header
    Components --> Workspace
    Components --> Tools
    Components --> Rules
```

### System Message Placement by Provider

| Provider | Placement Method | Implementation |
|----------|------------------|----------------|
| **OpenAI** | `role: 'system'` or `role: 'developer'` | First message in array |
| **Anthropic** | Separate `system` parameter | Returned as `separateSystemMessage` |
| **Gemini** | Prepended to first user message | Merged into first user message |
| **Ollama/vLLM** | `role: 'system'` | First message in array |

The `supportsSystemMessage` capability determines placement:
- `'system-role'`: Add as `role: 'system'` message
- `'developer-role'`: Add as `role: 'developer'` message (OpenAI reasoning models)
- `'separated'`: Return as separate parameter (Anthropic)
- `false`: Prepend to first user message (Gemini)

**Sources:** [src/vs/workbench/contrib/void/common/prompt/prompts.ts:428-574](), [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:521-585](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:169-170]()

---

## Context Window Management

The conversion service ensures messages fit within the model's context window by trimming older messages when necessary.

### Context Window Calculation

```mermaid
graph TB
    Start["Calculate Available Space"]
    
    GetWindow["Get contextWindow from model capabilities"]
    GetReserved["Get reservedOutputTokenSpace"]
    
    CalcInput["availableInputTokens =<br/>contextWindow - reservedOutputTokenSpace"]
    
    EstimateSystem["Estimate system message tokens<br/>(chars / 4)"]
    
    CalcRemaining["remainingTokens =<br/>availableInputTokens - systemMessageTokens"]
    
    TrimMessages["Trim Messages<br/>applyContextWindowLimit()"]
    
    Start --> GetWindow
    GetWindow --> GetReserved
    GetReserved --> CalcInput
    CalcInput --> EstimateSystem
    EstimateSystem --> CalcRemaining
    CalcRemaining --> TrimMessages
```

### Message Trimming Algorithm

The `applyContextWindowLimit` function trims messages from the beginning of the conversation when the context window is exceeded:

1. **Estimate Token Usage**: Convert characters to tokens using `CHARS_PER_TOKEN = 4`
2. **Scan from End**: Iterate backwards through messages
3. **Count Tokens**: Accumulate token count for each message
4. **Find Cutoff**: Stop when remaining tokens < message tokens
5. **Trim Messages**: Remove messages before cutoff point
6. **Preserve Structure**: Keep at least the last user message

If after trimming, the system message still exceeds the limit, an error message is displayed to the user.

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:667-755](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:162-203]()

---

## Reasoning/Thinking Conversion

Models with reasoning capabilities output "thinking" or "reasoning" content. The conversion service handles this differently for each provider.

### Reasoning Support by Provider

```mermaid
graph TB
    subgraph "Anthropic (Extended Thinking)"
        ANT_Thinking["thinking content blocks<br/>in assistant message"]
        ANT_Budget["reasoningBudget parameter<br/>controls thinking tokens"]
        ANT_Output["Thinking output included<br/>in response stream"]
    end
    
    subgraph "OpenAI (o1/o3)"
        OAI_Effort["reasoning_effort parameter<br/>'low'/'medium'/'high'"]
        OAI_NoOutput["Thinking NOT output<br/>to user"]
    end
    
    subgraph "Open Source (QwQ, DeepSeek-R1)"
        OS_Tags[" tags<br/>in response text"]
        OS_Parse["Manual parsing required<br/>extractReasoningWrapper()"]
    end
```

### Anthropic Reasoning Format

Anthropic's Extended Thinking uses content blocks:

**Assistant message with thinking**:
```typescript
{
  role: 'assistant',
  content: [
    {
      type: 'thinking',
      thinking: 'Let me analyze this problem...'
    },
    {
      type: 'text',
      text: 'Here is my response...'
    }
  ]
}
```

The reasoning budget is set via:
```typescript
{
  thinking: {
    type: 'enabled',
    budget_tokens: 1024
  }
}
```

### Open Source Reasoning Parsing

For open-source reasoning models (QwQ, DeepSeek-R1, Phi-4), the service manually extracts `` closing tag
4. Strip thinking from display text
5. Store thinking separately in `fullReasoningSoFar`

**Sources:** [src/vs/workbench/contrib/void/electron-main/llmMessage/extractGrammar.ts:17-106](), [src/vs/workbench/contrib/void/common/modelCapabilities.ts:176-190](), [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:757-768]()

---

## FIM Message Conversion

For autocomplete (Fill-In-Middle), the conversion service generates prefix/suffix context from the current editor state.

### FIM Conversion Pipeline

```mermaid
graph TB
    EditorState["Editor State<br/>- Document text<br/>- Cursor position<br/>- Language"]
    
    Extract["Extract Context<br/>prepareLLMFIMMessage()"]
    
    Prefix["prefix<br/>Text before cursor<br/>(truncated to MAX_PREFIX_SUFFIX_CHARS)"]
    
    Suffix["suffix<br/>Text after cursor<br/>(truncated to MAX_PREFIX_SUFFIX_CHARS)"]
    
    StopTokens["stopTokens<br/>Language-specific tokens<br/>+ FIM tags"]
    
    FIMMessage["LLMFIMMessage<br/>{prefix, suffix, stopTokens}"]
    
    EditorState --> Extract
    Extract --> Prefix
    Extract --> Suffix
    Extract --> StopTokens
    
    Prefix --> FIMMessage
    Suffix --> FIMMessage
    StopTokens --> FIMMessage
```

### Stop Tokens Generation

Stop tokens are generated based on:
1. **Language-specific tokens**: Common code delimiters for the current language
2. **FIM tag tokens**: Default tags like `<fim_prefix>`, `<fim_suffix>`, `<fim_middle>`
3. **Custom model tags**: Model-specific FIM tags from `defaultQuickEditFimTags`

The `MAX_PREFIX_SUFFIX_CHARS = 20_000` limit ensures the context fits within the model's window.

**Sources:** [src/vs/workbench/contrib/void/browser/convertToLLMMessageService.ts:768](), [src/vs/workbench/contrib/void/common/prompt/prompts.ts:33-35]()

---

## XML Tool Format (Fallback)

When a provider doesn't support native tool calling (`specialToolFormat` is null), the service falls back to XML-formatted tool calls embedded in text.

### XML Tool Format Structure

```
<tool_name>
<param1>value1</param1>
<param2>value2</param2>
</tool_name>
```

The system message includes XML tool definitions when native tools aren't supported:

```
Available tools:

1. read_file
Description: Returns full contents of a given file.
Format:
<read_file>
<uri>The FULL path to the file.</uri>
<page_number>Optional. The page number of the result. Default is 1.</page_number>
</read_file>

Tool calling details:
- To call a tool, write its name and parameters in XML format
- After writing the tool call, you must STOP and WAIT for the result
- All parameters are REQUIRED unless noted otherwise
```

The `extractXMLToolsWrapper` function parses XML tool calls from the LLM's text output.

**Sources:** [src/vs/workbench/contrib/void/common/prompt/prompts.ts:380-423](), [src/vs/workbench/contrib/void/electron-main/llmMessage/extractGrammar.ts:108-372]()

---

## Integration Points

The conversion service is called at these points in the codebase:

| Caller | Location | Purpose |
|--------|----------|---------|
| **ChatThreadService** | `_runChatAgent()` | Convert chat history before LLM call |
| **AutocompleteService** | `_provideFIMCompletionItems()` | Generate FIM context for autocomplete |
| **EditCodeService** | `startApplying()` | Convert messages for code edit requests |

### Typical Usage Pattern

```typescript
// In ChatThreadService._runChatAgent()
const { messages, separateSystemMessage } = await this._convertToLLMMessagesService.prepareLLMChatMessages({
  chatMessages,
  modelSelection,
  chatMode
})

// Pass to LLM dispatcher
this._llmMessageService.sendLLMMessageChat({
  messages,
  separateSystemMessage,
  // ... other params
})
```

**Sources:** [src/vs/workbench/contrib/void/browser/chatThreadService.ts:780-784](), [src/vs/workbench/contrib/void/browser/editCodeService.ts:1027-1035]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.configurations/configuration.dsc.yaml](.configurations/configuration.dsc.yaml)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)

</details>



This guide provides essential information for developers working on Void or extending it. It covers the build system, development workflow, React integration patterns, and guidelines for adding new features.

For detailed information about specific subsystems:
- **Build System and Pipeline:** Explain the two-stage React build pipeline (scope-tailwind → tsup via build.js), tsup.config.js bundling strategy, external/internal module handling, watch mode, and the broader VS Code build system. For details, see [Build System and Pipeline](#5.1).
- **React Component Architecture:** Document how React components integrate with VS Code services via `useAccessor` and state hooks in `services.tsx`, the `mountFnGenerator` pattern, and the component hierarchy. For details, see [React Component Architecture](#5.2).
- **Development Environment Setup:** Guide for setting up the development environment, prerequisites (Node.js, Python, VS Build Tools), running in dev mode, and using the devcontainer. For details, see [Development Environment Setup](#5.3).
- **VS Code Integration Patterns:** Explain how Void uses VS Code's extension APIs, service injection via `createDecorator`/`registerSingleton`, IPC channels, and contribution points. For details, see [VS Code Integration Patterns](#5.4).
- **Remote Development and Server Setup:** Document remote development capabilities via SSH/WSL and the CLI tunnel system. For details, see [Remote Development and Server Setup](#5.5).
- **Error Handling and UI Patterns:** Explain error display patterns, validation, and common UI input components. For details, see [Error Handling and UI Patterns](#5.6).

---

## Development Workflow Overview

Void's development workflow centers on a specialized build pipeline that integrates React components into VS Code's TypeScript-based architecture. The system uses a two-stage build process that transforms React source files into VS Code-compatible bundles.

### React Build Pipeline

```mermaid
graph TB
    subgraph "Natural Language Space"
        Dev["Developer edits UI"]
        Styles["Developer edits CSS"]
    end

    subgraph "Code Entity Space"
        Src["src/*.tsx"]
        BuildJS["build.js"]
        STW["scope-tailwind"]
        Src2["src2/*.tsx"]
        Tsup["tsup.config.js"]
        Out["out/*/index.js"]
    end

    Dev -->|"Edits"| Src
    Styles -->|"Edits"| Src
    
    Src -->|"Input to"| BuildJS
    BuildJS -->|"Spawns"| STW
    STW -->|"Generates Scoped Code"| Src2
    
    Src2 -->|"Input to"| Tsup
    Tsup -->|"Bundles dependencies"| Out
    
    Out -->|"Imported by"| Contrib["void.contribution.ts"]
```

**Sources:** [package.json:13-14](), [src/vs/workbench/contrib/void/browser/react/build.js:80-154]()

---

## Build System Architecture

The build system implements a two-stage pipeline that solves the challenge of integrating modern React development with VS Code's extension architecture.

### Stage 1: CSS Scoping with scope-tailwind
The first stage uses `scope-tailwind` to prefix all CSS classes and scope styles, preventing conflicts with VS Code's global styles. It transforms `flex` to `void-flex` and wraps everything in a `.void-scope` selector.

### Stage 2: Bundling with tsup
The second stage uses `tsup` (powered by esbuild) to bundle each React component into a standalone ESM module. It handles 7 distinct entry points including the Sidebar, Settings, and Quick Edit.

**Key tsup settings:**
- `format: ['esm']`: Output ES modules for VS Code compatibility.
- `injectStyle: true`: Bundle CSS directly into JS files.
- `noExternal: [/^(?!\.).*$/]`: Bundle all npm dependencies (React, lucide-react, etc.).
- `external: [../../../*.js]`: Keep VS Code service imports external.

**Sources:** [src/vs/workbench/contrib/void/browser/react/tsup.config.js:8-43](), [src/vs/workbench/contrib/void/browser/react/build.js:1-154]()

---

## Development Environment Setup

Void requires specific native dependencies and configurations to build the full VS Code fork.

### Prerequisites
The environment setup is automated via DSC on Windows and Dev Containers for Linux/macOS.

| Requirement | Version / ID | Purpose |
|-------------|--------------|---------|
| Node.js | `20.14.0` | Runtime & Build system |
| Python | `3.10` | Required for `node-gyp` |
| VS Build Tools | `2022` | C++ compilers for native modules |
| Memory | `9GB+` | Required for compilation |

**Sources:** [.configurations/configuration.dsc.yaml:13-56](), [.devcontainer/devcontainer.json:50-52]()

### Dev Container and VNC
The repository includes a Dev Container configuration that provides a full desktop environment via VNC (noVNC on port 6080) to allow running and debugging the Void GUI inside a container.

**Sources:** [.devcontainer/devcontainer.json:6-49](), [.devcontainer/Dockerfile:1-14]()

---

## React-to-VS Code Integration Pattern

React components integrate with VS Code through a service injection pattern. The bundles are imported and mounted by VS Code's contribution system.

### Service Bridging

```mermaid
graph TD
    subgraph "VS Code Services"
        ICodeEditorService["ICodeEditorService"]
        IFileService["IFileService"]
    end

    subgraph "React Bridge"
        useAccessor["useAccessor() hook"]
        ServicesTX["services.tsx"]
    end

    subgraph "React Components"
        Sidebar["Sidebar.tsx"]
        QuickEdit["QuickEdit.tsx"]
    end

    ICodeEditorService --> ServicesTX
    IFileService --> ServicesTX
    ServicesTX --> useAccessor
    useAccessor --> Sidebar
    useAccessor --> QuickEdit
```

**Key Pattern:**
1. VS Code calls a mount function (e.g., `mountVoidSidebar`).
2. The mount function initializes the React root.
3. React components use the `useAccessor` hook to pull VS Code services from the context.

**Sources:** [src/vs/workbench/contrib/void/browser/react/tsup.config.js:31-38](), [package.json:140-257]()

---

## Common Development Tasks

### Rebuilding After Changes
- **React changes:** `npm run buildreact` or `npm run watchreact`.
- **VS Code changes:** `npm run compile` or `npm run watch`.
- **Full Run:** `./scripts/code.sh` (or `scripts/code.bat` on Windows).

### Style Hot-Reloading
The build script includes a 6-second delay hack that force-saves `styles.css` to trigger a CSS refresh in the running VS Code instance without a full window reload.

**Sources:** [src/vs/workbench/contrib/void/browser/react/build.js:60-78](), [package.json:24-36]()

---

# Page: Build System and Pipeline

# Build System and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)

</details>



This page documents Void's React build system, which transforms React components with Tailwind CSS into bundled ESM modules that integrate with VS Code. The system uses a two-stage pipeline: CSS scoping with `scope-tailwind`, followed by bundling with `tsup`.

For information about the overall VS Code build system (gulp-based), see [Development Environment Setup](#5.3). For details on how the built React components integrate with VS Code at runtime, see [React Component Architecture](#5.2).

---

## Overview

Void's React components require special build treatment because they must coexist with VS Code's global styles without conflicts. The build system solves this through CSS scoping and bundling into standalone modules.

### Build Pipeline Architecture

The pipeline consists of a transformation stage that prefixes CSS classes to avoid namespace collisions, followed by an esbuild-powered bundling stage.

Title: React Build Data Flow
```mermaid
graph TB
    subgraph "Source Files"
        Src["src/<br/>- *.tsx files<br/>- styles.css<br/>- Tailwind config"]
    end
    
    subgraph "Stage 1: CSS Scoping"
        ScopeTW["scope-tailwind<br/>CLI Tool"]
        Src2["src2/<br/>- Scoped *.tsx<br/>- Scoped styles.css<br/>- void- prefix added"]
    end
    
    subgraph "Stage 2: Bundling"
        Tsup["tsup<br/>Bundler (esbuild)"]
        Out["out/<br/>7 Component Bundles<br/>- sidebar-tsx/index.js<br/>- void-settings-tsx/index.js<br/>- ctrl-k-tsx/index.js<br/>- quick-edit-tsx/index.js<br/>- void-tooltip/index.js<br/>- void-onboarding/index.js<br/>- diff/index.js"]
    end
    
    subgraph "VS Code Integration"
        Contrib["void.contribution.ts<br/>Import & Mount"]
        Runtime["DOM Elements<br/>React Roots"]
    end
    
    Src --> ScopeTW
    ScopeTW --> Src2
    Src2 --> Tsup
    Tsup --> Out
    Out --> Contrib
    Contrib --> Runtime
```

**Sources:** [package.json:13-14](), [src/vs/workbench/contrib/void/browser/react/build.js:80-154](), [src/vs/workbench/contrib/void/browser/react/tsup.config.js:9-17]()

---

## Stage 1: CSS Scoping with scope-tailwind

The first stage uses `scope-tailwind` to prevent CSS conflicts with VS Code's global styles.

### Scoping Transformation

The `scope-tailwind` tool transforms all CSS classes and Tailwind directives:

| Original File | Transformation | Output File |
|---------------|----------------|-------------|
| `src/Component.tsx` | Add `void-` prefix to all className attributes | `src2/Component.tsx` |
| `src/styles.css` | Wrap all styles in `.void-scope` selector, prefix utilities | `src2/styles.css` |

**Command executed:**
```bash
npx scope-tailwind ./src -o src2/ -s void-scope -c styles.css -p "void-"
```

**Parameters:**
- `./src`: Input directory with React source files.
- `-o src2/`: Output directory for scoped files.
- `-s void-scope`: CSS scope class name wrapper.
- `-c styles.css`: Target CSS file to transform.
- `-p "void-"`: Prefix for CSS classes.

**Sources:** [src/vs/workbench/contrib/void/browser/react/build.js:88-92](), [src/vs/workbench/contrib/void/browser/react/build.js:148]()

---

## Stage 2: Bundling with tsup

The second stage uses `tsup` (a TypeScript bundler built on esbuild) to create standalone ESM modules.

### Bundle Configuration

Title: tsup Entry Points to Bundles
```mermaid
graph LR
    subgraph "Entry Points (src2/)"
        E1["sidebar-tsx/<br/>index.tsx"]
        E2["void-settings-tsx/<br/>index.tsx"]
        E3["quick-edit-tsx/<br/>index.tsx"]
        E4["void-tooltip/<br/>index.tsx"]
        E5["void-onboarding/<br/>index.tsx"]
        E6["diff/<br/>index.tsx"]
        E7["void-editor-widgets-tsx/<br/>index.tsx"]
    end
    
    subgraph "tsup Configuration"
        Config["tsup.config.js<br/>- format: esm<br/>- injectStyle: true<br/>- platform: browser<br/>- treeshake: true"]
    end
    
    subgraph "Output Bundles (out/)"
        O1["sidebar-tsx/<br/>index.js"]
        O2["void-settings-tsx/<br/>index.js"]
        O3["quick-edit-tsx/<br/>index.js"]
        O4["void-tooltip/<br/>index.js"]
        O5["void-onboarding/<br/>index.js"]
        O6["diff/<br/>index.js"]
        O7["void-editor-widgets-tsx/<br/>index.js"]
    end
    
    E1 --> Config
    E2 --> Config
    E3 --> Config
    E4 --> Config
    E5 --> Config
    E6 --> Config
    E7 --> Config
    
    Config --> O1
    Config --> O2
    Config --> O3
    Config --> O4
    Config --> O5
    Config --> O6
    Config --> O7
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/tsup.config.js:9-17]()

### tsup Configuration Details

**Key Configuration Options:**

| Option | Value | Purpose |
|--------|-------|---------|
| `format` | `['esm']` | Output as ECMAScript modules for dynamic import support. |
| `injectStyle` | `true` | Inline CSS into JavaScript bundles to simplify asset loading. |
| `platform` | `'browser'` | Optimize for browser environment. |
| `target` | `'esnext'` | Use latest JavaScript features. |
| `treeshake` | `true` | Remove unused code. |
| `splitting` | `false` | Disable code splitting between bundles to keep them self-contained. |

**Sources:** [src/vs/workbench/contrib/void/browser/react/tsup.config.js:19-29]()

### Dependency Handling

The configuration carefully controls which imports are bundled vs. kept external:

```javascript
// Bundle all npm packages (react, lucide-react, etc.)
noExternal: [
  /^(?!\.).*$/  // Matches anything not starting with "."
]

// Keep VS Code service imports external
external: [
  /\.\.\/\.\.\/\.\.\/.*\.js/  // Matches ../../../*.js
]
```

This ensures React and UI libraries are bundled into the output, while VS Code service imports (e.g., `../../../services/voidEditCodeService`) remain external and resolve at runtime within the workbench.

**Sources:** [src/vs/workbench/contrib/void/browser/react/tsup.config.js:31-38]()

---

## Build Orchestration Script

The `build.js` script orchestrates both stages and provides watch mode for development.

### Build Modes

Title: build.js Execution Logic
```mermaid
graph TB
    BuildJS["build.js<br/>Orchestrator"]
    
    subgraph "Build Mode"
        B1["Run scope-tailwind<br/>Once"]
        B2["Run tsup<br/>Once"]
        B3["Exit"]
    end
    
    subgraph "Watch Mode"
        W1["Initialize src2/<br/>if missing"]
        W2["Start nodemon<br/>Watch src/"]
        W3["Start tsup --watch<br/>Watch src2/"]
        W4["Run in parallel"]
        W5["Force-save styles.css<br/>on changes"]
    end
    
    BuildJS -->|"No --watch flag"| B1
    B1 --> B2
    B2 --> B3
    
    BuildJS -->|"--watch flag"| W1
    W1 --> W2
    W1 --> W3
    W2 --> W4
    W3 --> W4
    W2 --> W5
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/build.js:80-154]()

### Watch Mode Implementation

In watch mode, `build.js` uses `nodemon` to watch the `src` directory for changes and re-run `scope-tailwind`. Simultaneously, `tsup --watch` monitors the generated `src2` directory to re-bundle the modules.

**Sources:** [src/vs/workbench/contrib/void/browser/react/build.js:86-112]()

### Hot Reload Optimization

A specific optimization in `build.js` force-saves `styles.css` after `scope-tailwind` completes. This triggers VS Code's internal file watcher to reload styles without a full workbench restart.

```javascript
function saveStylesFile() {
  setTimeout(() => {
    const pathToCssFile = findDesiredPathFromLocalPath(
      './src/vs/workbench/contrib/void/browser/react/src2/styles.css', 
      __dirname
    );
    const content = fs.readFileSync(pathToCssFile, 'utf8');
    fs.writeFileSync(pathToCssFile, content, 'utf8');
    console.log('[scope-tailwind] Force-saved styles.css');
  }, 6000);
}
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/build.js:60-78](), [src/vs/workbench/contrib/void/browser/react/build.js:116-119]()

---

## Integration with VS Code Build

### Relationship to Main Build System

Void's React build is decoupled from the core VS Code build system (which uses Gulp).

Title: System Build Separation
```mermaid
graph TB
    subgraph "VS Code Core Build (Gulp)"
        WatchClient["watch-client<br/>Gulp task"]
        WatchExt["watch-extensions<br/>Gulp task"]
        Compile["compile<br/>Gulp task"]
    end
    
    subgraph "React Build (Independent)"
        WatchReact["watchreact<br/>npm script"]
        BuildReact["buildreact<br/>npm script"]
    end
    
    subgraph "Outputs"
        VscodeOut["VS Code out/<br/>TypeScript → JS"]
        ReactOut["React out/<br/>Bundles"]
    end
    
    WatchClient --> VscodeOut
    WatchExt --> VscodeOut
    Compile --> VscodeOut
    
    WatchReact --> ReactOut
    BuildReact --> ReactOut
    
    VscodeOut -.imports.-> ReactOut
```

**Key Points:**
- The React build must be run alongside the main VS Code build during development.
- `package.json` defines `buildreact` and `watchreact` for this purpose.
- VS Code's TypeScript code imports the React bundles dynamically at runtime.

**Sources:** [package.json:13-15](), [package.json:23-24](), [package.json:31-36]()

---

## Dev Container and Environment

The build environment is pre-configured in the project's Dev Container, ensuring all dependencies (Node.js, Rust for certain features) are available.

### Post-Creation Setup

The `.devcontainer/post-create.sh` script automates the initial dependency installation and starts the electron build process to verify the environment.

```bash
#!/bin/sh
npm i
npm run electron
```

**Sources:** [.devcontainer/post-create.sh:3-4](), [.devcontainer/devcontainer.json:22]()

---

# Page: React Component Architecture

# React Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



This page documents how React components are integrated into Void's VS Code-based architecture. It covers the service bridge pattern, custom hooks for state management, component lifecycle, and the build pipeline that transforms modern React code into VS Code-compatible bundles.

For information about the build system and bundling process, see [Build System and Pipeline](#5.1). For VS Code integration patterns and extension APIs, see [VS Code Integration Patterns](#5.4).

---

## Architecture Overview

Void uses React 19 for seven distinct UI components that are bundled separately and mounted into VS Code at runtime. These components need access to VS Code's service layer, which is designed for TypeScript dependency injection, not React hooks. The solution is a **service bridge pattern** that exposes VS Code services through custom React hooks.

### System Data Flow: Services to React

This diagram shows how VS Code services are mapped to React entities.

```mermaid
graph TB
    subgraph "VS Code Service Layer (DI)"
        IChatThread["IChatThreadService"]
        ISettings["IVoidSettingsService"]
        IEditCode["IEditCodeService"]
        ITheme["IThemeService"]
        ICommand["ICommandService"]
    end
    
    subgraph "Service Bridge (services.tsx)"
        Register["_registerServices(accessor)"]
        Accessor["ReactAccessor (Proxy)"]
        StateListeners["State Listeners<br/>chatThreadsStateListeners<br/>settingsStateListeners"]
    end
    
    subgraph "React Hooks Layer"
        useAccessor["useAccessor()"]
        useSettings["useSettingsState()"]
        useThreads["useChatThreadsState()"]
        useTheme["useIsDark()"]
    end
    
    subgraph "React Components"
        Sidebar["SidebarChat.tsx"]
        Settings["VoidSettings.tsx"]
        QuickEdit["QuickEditChat.tsx"]
    end
    
    IChatThread --> Register
    ISettings --> Register
    IEditCode --> Register
    ITheme --> Register
    
    Register --> Accessor
    Register --> StateListeners
    
    Accessor --> useAccessor
    StateListeners --> useSettings
    StateListeners --> useThreads
    StateListeners --> useTheme
    
    useAccessor --> Sidebar
    useSettings --> Sidebar
    useThreads --> Sidebar
    useTheme --> Settings
    useAccessor --> QuickEdit
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:1-428]()

---

## Service Bridge Pattern

### Registration: `_registerServices`

The `_registerServices` function is called **exactly once** when a component is mounted. It bridges VS Code's service layer to React's hook-based state management.

```mermaid
sequenceDiagram
    participant Mount as mountVoidSidebar()
    participant Register as _registerServices(accessor)
    participant Services as VS Code Services
    participant Listeners as State Listeners
    participant Hooks as React Hooks
    
    Mount->>Register: invokeFunction(accessor)
    Register->>Services: accessor.get(IChatThreadService)
    Register->>Services: accessor.get(IVoidSettingsService)
    
    Note over Register: Store services in reactAccessor_
    
    Register->>Services: .onDidChangeCurrentThread()
    Services->>Listeners: Thread state changed
    Listeners->>Hooks: Trigger React re-render (setState)
    
    Register->>Services: .onDidChangeState()
    Services->>Listeners: Settings state changed
    Listeners->>Hooks: Trigger React re-render (setState)
```

The function performs two critical tasks:
1. **Service Registration**: Stores a `ReactAccessor` object containing 30+ VS Code services in a module-level variable `reactAccessor_` [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:88-181]().
2. **Listener Registration**: Sets up listeners that synchronize VS Code service events with global state variables and triggers React state updates via `Set<fn>` collections [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:64-84]().

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:64-181]()

---

## Core Hooks

### `useAccessor()` - Service Access

The primary hook for accessing any VS Code service. It returns an object with a `get()` method that retrieves services by their interface name [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:247-253]().

```typescript
const accessor = useAccessor();
const editCodeService = accessor.get('IEditCodeService');
const commandService = accessor.get('ICommandService');
```

### State Management Hooks

These hooks automatically re-render components when VS Code service state changes:

| Hook | Returns | Listens To | File Reference |
|------|---------|------------|----------------|
| `useSettingsState()` | `VoidSettingsState` | `IVoidSettingsService.onDidChangeState()` | [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:259-270]() |
| `useChatThreadsState()` | `ThreadsState` | `IChatThreadService.onDidChangeCurrentThread()` | [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:273-284]() |
| `useChatThreadsStreamState(threadId)` | `ThreadStreamState` | `IChatThreadService.onDidChangeStreamState()` | [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:287-302]() |
| `useIsDark()` | `boolean` | `IThemeService.onDidColorThemeChange()` | [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:346-357]() |
| `useMCPServiceState()` | `MCPState` | `IMCPService.onDidChangeState()` | [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:393-404]() |

---

## Component Mounting and Lifecycle

### The Mount Pattern

Each component entry point implements a `mount` function (e.g., `mountVoidSettings`). This function is the bridge between the VS Code class-based environment and the React root.

```mermaid
graph LR
    subgraph "VS Code Entry Points"
        View["VoidViewPane"]
        Editor["VoidSettingsPane"]
        Widget["QuickEditWidget"]
    end
    
    subgraph "Mount Functions (index.tsx)"
        mountSidebar["mountVoidSidebar()"]
        mountSettings["mountVoidSettings()"]
        mountQuickEdit["mountQuickEdit()"]
    end
    
    subgraph "React Lifecycle"
        Root["createRoot(parentElt)"]
        Render["root.render(<Component />)"]
        Dispose["root.unmount()"]
    end
    
    View --> mountSidebar
    Editor --> mountSettings
    Widget --> mountQuickEdit
    
    mountSidebar --> Root
    Root --> Render
    mountSidebar -.-> Dispose
```

For example, in `VoidSettingsPane`, the `mountVoidSettings` function is called during the `createEditor` lifecycle [src/vs/workbench/contrib/void/browser/voidSettingsPane.ts:92-95]().

**Sources:** [src/vs/workbench/contrib/void/browser/voidSettingsPane.ts:77-100](), [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:88-181]()

---

## The Seven UI Components

Void bundles seven React component packages, defined in `tsup.config.js` [src/vs/workbench/contrib/void/browser/react/tsup.config.js:9-17]():

| Component Name | Entry Path | Usage |
|:---|:---|:---|
| `sidebar-tsx` | `src2/sidebar-tsx/index.tsx` | Main AI Chat sidebar |
| `void-settings-tsx` | `src2/void-settings-tsx/index.tsx` | AI Provider and Model settings |
| `quick-edit-tsx` | `src2/quick-edit-tsx/index.tsx` | Ctrl+K inline editing UI |
| `ctrl-k-tsx` | `src2/ctrl-k-tsx/index.tsx` | Legacy Ctrl+K implementation |
| `void-tooltip` | `src2/void-tooltip/index.tsx` | Custom tooltips |
| `void-onboarding` | `src2/void-onboarding/index.tsx` | First-run setup flow |
| `diff` | `src2/diff/index.tsx` | Inline diff accept/reject controls |

---

## Build Pipeline Integration

### Two-Stage Pipeline

Void uses a unique two-stage build process to handle Tailwind CSS scoping and VS Code compatibility [src/vs/workbench/contrib/void/browser/react/build.js:1-154]().

1.  **Stage 1: Scoping**: `scope-tailwind` reads `src/` and outputs to `src2/`. It prefixes all Tailwind classes (e.g., `flex` becomes `void-flex`) to prevent style leakage into the rest of VS Code.
2.  **Stage 2: Bundling**: `tsup` bundles the code from `src2/` into `out/`. It treats VS Code internal imports as external [src/vs/workbench/contrib/void/browser/react/tsup.config.js:28]().

### Watch Mode Implementation
The `build.js` script implements a custom watch mode using `nodemon` to trigger the scoping stage, followed by `tsup`'s native watch mode for the bundling stage [src/vs/workbench/contrib/void/browser/react/build.js:81-142]().

**Sources:** [src/vs/workbench/contrib/void/browser/react/build.js:1-154](), [src/vs/workbench/contrib/void/browser/react/tsup.config.js:1-43]()

---

## Common Patterns in Components

### Quick Edit Integration
The `QuickEditChat` component demonstrates how React UI interacts with the `IEditCodeService` to apply changes [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:18-138]().

```typescript
// Pattern: Accessing services and submitting AI edits
const accessor = useAccessor();
const editCodeService = accessor.get('IEditCodeService');

const onSubmit = useCallback(async () => {
    // ... logic to prepare instructions ...
    await editCodeService.callBeforeApplyOrEdit({
        from: 'QuickEdit',
        diffareaid,
    });
}, [editCodeService, diffareaid]);
```

### Type Safety in Service Registry
The `ReactAccessor` type in `services.tsx` ensures that calls to `accessor.get(serviceName)` are type-safe, mapping string identifiers to their respective VS Code interface types [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:185-235]().

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/quick-edit-tsx/QuickEditChat.tsx:18-138](), [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:185-235]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.configurations/configuration.dsc.yaml](.configurations/configuration.dsc.yaml)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer-lock.json](.devcontainer/devcontainer-lock.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/install-vscode.sh](.devcontainer/install-vscode.sh)
- [.npmrc](.npmrc)
- [.nvmrc](.nvmrc)

</details>



This document covers the prerequisites, initial setup, and workflow for running Void in development mode. This allows contributors to make changes to Void's source code and test them locally in a live development window.

For information about the build pipeline architecture (scope-tailwind and tsup), see [Build System and Pipeline](#5.1). For general contribution guidelines and distribution, see [Contributing to Void](#1.2).

---

## Purpose and Scope

This page documents how to set up a local development environment for Void, covering:
- Platform-specific prerequisites (compilers, build tools, Python)
- Automated setup using Windows DSC
- Containerized development via DevContainers (with VNC access)
- Initial repository setup and dependency installation
- Running Void in Developer Mode with live reloading
- Available npm scripts for building and watching

---

## Platform-Specific Prerequisites

Void requires native build tools because VS Code and several of its dependencies (like `node-pty`, `native-keymap`, `kerberos`) must be compiled from C/C++ source. The prerequisites vary by platform.

### Mac Prerequisites

Mac users need:
- **Python** (usually pre-installed)
- **XCode** or XCode Command Line Tools (usually pre-installed)

These are typically already available on Mac systems and require no additional setup.

**Sources:** [HOW_TO_CONTRIBUTE.md:27-29]()

---

### Windows Prerequisites

Windows requires Visual Studio with specific workloads for native compilation.

#### Manual Installation
**Required Software:**
- [Visual Studio 2022 Community](https://visualstudio.microsoft.com/thank-you-downloading-visual-studio/?sku=Community) (recommended) or VS Build Tools

**Required Workloads** (in "Workloads" tab):
- `Desktop development with C++`
- `Node.js build tools`

**Required Components** (in "Individual Components" tab):
- `MSVC v143 - VS 2022 C++ x64/x86 Spectre-mitigated libs (Latest)`
- `C++ ATL for latest build tools with Spectre Mitigations`
- `C++ MFC for latest build tools with Spectre Mitigations`

#### Automated Setup (DSC)
Windows users can use the provided Desired State Configuration (DSC) file to automate the installation of prerequisites via `winget`.

The configuration file `configuration.dsc.yaml` automates:
1. **Git** installation [configuration.dsc.yaml:5-11]()
2. **Node.js 20.14.0** (LTS) [configuration.dsc.yaml:12-20]()
3. **Python 3.10** [configuration.dsc.yaml:21-27]()
4. **Visual Studio 2022 Build Tools** [configuration.dsc.yaml:28-35]()
5. **C++ Build Tools** (Microsoft.VisualStudio.Workload.VCTools) [configuration.dsc.yaml:36-47]()
6. **npm install** in the project directory [configuration.dsc.yaml:48-55]()

**Sources:** [.configurations/configuration.dsc.yaml:1-56](), [HOW_TO_CONTRIBUTE.md:31-44]()

---

### Linux Prerequisites

Linux distributions require build tools and development libraries:

**Debian/Ubuntu:**
```bash
sudo apt-get install build-essential g++ libx11-dev libxkbfile-dev libsecret-1-dev libkrb5-dev python-is-python3
```

**Red Hat/Fedora:**
```bash
sudo dnf install @development-tools gcc gcc-c++ make libsecret-devel krb5-devel libX11-devel libxkbfile-devel
```

**All Distributions:**
```bash
npm install -g node-gyp
```

**Sources:** [HOW_TO_CONTRIBUTE.md:46-53]()

---

## Containerized Development (DevContainer)

Void provides a pre-configured DevContainer for a consistent environment regardless of the host OS. This is particularly useful for Linux users who want to avoid manual dependency management or Windows users who prefer a Linux-based build environment.

### DevContainer Architecture

```mermaid
graph TD
    subgraph "Host Machine"
        Docker["Docker Engine"]
        VNC_Client["Browser (noVNC) / VNC Client"]
    end

    subgraph "DevContainer (TypeScript-Node:20-bookworm)"
        subgraph "Features"
            DesktopLite["desktop-lite (VNC/noVNC)"]
            Rust["Rust Toolchain"]
        end
        
        subgraph "Environment"
            NodeJS["Node.js 20.18.2"]
            VSCodeInsiders["VS Code Insiders (Build Host)"]
            Display[":1 (Virtual Display)"]
        end

        SourceCode["/workspaces/void"]
        Volume["/vscode-dev (npm-cache)"]
    end

    VNC_Client -- "Port 6080 (HTTP)" --> DesktopLite
    VNC_Client -- "Port 5901 (TCP)" --> DesktopLite
    DesktopLite -- "Renders" --> Display
    SourceCode -- "Mounts" --> NodeJS
    Volume -- "Symlink" --> NodeJS
```

**Key Features:**
- **Base Image:** `mcr.microsoft.com/devcontainers/typescript-node:20-bookworm` [.devcontainer/Dockerfile:1]()
- **Desktop Access:** Uses `desktop-lite` feature to provide a virtual desktop accessible via VNC (Port 5901) or a web browser (Port 6080) [.devcontainer/devcontainer.json:7,39-49]()
- **Display Configuration:** Automatically sets `DISPLAY` to `:1` in `.bashrc` and `.zshrc` [.devcontainer/Dockerfile:11]()
- **Persistence:** Mounts a volume `vscode-dev` to `/vscode-dev` to cache `npm` dependencies between container rebuilds [.devcontainer/devcontainer.json:15-20](), [.devcontainer/Dockerfile:10,14]()
- **Tooling:** Installs `code-insiders`, `libsecret-1-dev`, `libxkbfile-dev`, and `libkrb5-dev` [.devcontainer/install-vscode.sh:12]()

**Sources:** [.devcontainer/devcontainer.json:1-53](), [.devcontainer/Dockerfile:1-14](), [.devcontainer/install-vscode.sh:1-12]()

---

## Initial Setup

### Cloning and Installing Dependencies

```bash
# Clone the repository
git clone https://github.com/voideditor/void

# Navigate to directory
cd void

# Install dependencies
npm install
```

The `npm install` step will:
1. Install JavaScript dependencies from [package.json:74-138]()
2. Compile native modules (kerberos, node-pty, native-keymap, etc.)
3. Run postinstall scripts defined in [package.json:22]()

**Note:** The `.npmrc` file specifies that native modules should be built from source using Electron headers (version 34.3.2) [.npmrc:1-5]().

**Sources:** [HOW_TO_CONTRIBUTE.md:59-60](), [package.json:1-274](), [.npmrc:1-7]()

---

### Node Version Requirements

Void requires **Node.js version 20.18.2** (specified in `.nvmrc`).

**Using nvm (recommended):**
```bash
# Install the version from .nvmrc
nvm install

# Use the local version
nvm use
```

**Sources:** [.nvmrc:1](), [HOW_TO_CONTRIBUTE.md:79-80]()

---

## Developer Mode Workflow

Developer Mode runs Void with live file watching. The workflow involves starting build watchers, opening the dev window, and reloading changes.

### Development Mode Process

```mermaid
graph TB
    subgraph "Step 1: Start Build Watchers"
        StartWatchers["Press Ctrl+Shift+B<br/>(Cmd+Shift+B on Mac)"]
        StartWatchers --> WatchClient["watch-client<br/>(package.json:31)"]
        StartWatchers --> WatchExtensions["watch-extensions<br/>(package.json:34)"]
        StartWatchers --> WatchReact["watchreact<br/>(package.json:35)"]
    end
    
    subgraph "Step 2: Open Dev Window"
        RunScript["Run ./scripts/code.sh<br/>or ./scripts/code.bat"]
        RunScript --> DevWindow["Void Developer Window opens"]
    end
    
    subgraph "Step 3: Test Changes"
        MakeChanges["Make code changes"]
        MakeChanges --> AutoRecompile["Watchers auto-recompile"]
        AutoRecompile --> Reload["Press Ctrl+R (Cmd+R)<br/>to reload window"]
        Reload --> TestChanges["Test changes"]
    end
    
    WatchClient --> AllReady["All watchers ready"]
    WatchExtensions --> AllReady
    WatchReact --> AllReady
    AllReady --> RunScript
    
    TestChanges --> MakeChanges
```

**Sources:** [HOW_TO_CONTRIBUTE.md:56-73](), [package.json:31-35]()

---

### Available npm Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| **`watch`** | `npm run watch` | Runs `watch-client` and `watch-extensions` [package.json:30]() |
| **`watch-client`** | `npm run watch-client` | Compiles TypeScript in `src/` [package.json:31]() |
| **`watch-extensions`** | `npm run watch-extensions` | Compiles built-in extensions [package.json:34]() |
| **`watchreact`** | `npm run watchreact` | Builds React components with `tsup` [package.json:35]() |
| **`compile`** | `npm run compile` | One-time project compilation [package.json:23]() |

**Sources:** [package.json:23-35]()

---

## React Component Development

React components require a separate build process because they use Tailwind CSS with scoping and must be bundled into standalone modules.

### React Build Architecture

```mermaid
graph LR
    subgraph "Source (src/)"
        SrcFiles["*.tsx / styles.css"]
    end
    
    subgraph "Stage 1: Scoping"
        ScopeTW["build.js: scope-tailwind"]
        ScopeTW --> Scoped["src2/ (void-* prefixed)"]
    end
    
    subgraph "Stage 2: Bundling"
        Tsup["tsup.config.js"]
        Tsup --> Bundles["out/ (ESM Modules)"]
    end
    
    SrcFiles --> ScopeTW
    Scoped --> Tsup
    
    Bundles --> Features["Sidebar / Settings / Ctrl+K"]
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/build.js:1-154](), [src/vs/workbench/contrib/void/browser/react/tsup.config.js:1-43]()

---

## Common Issues and Solutions

### Missing Styles in Dev Window
**Symptom:** UI appears unstyled.
**Solution:** Wait for `watchreact` to finish and reload the window (<kbd>Ctrl+R</kbd>). [HOW_TO_CONTRIBUTE.md:84]()

### Path Contains Spaces
**Symptom:** Build fails with obscure errors.
**Solution:** Ensure the repository path contains no spaces. [HOW_TO_CONTRIBUTE.md:81]()

### Wrong Node Version
**Symptom:** Native module compilation fails.
**Solution:** Ensure you are using Node `20.18.2` as specified in `.nvmrc`. [.nvmrc:1](), [HOW_TO_CONTRIBUTE.md:79-80]()

### SUID Sandbox Error (Linux)
**Symptom:** `The SUID sandbox helper binary was found, but is not configured correctly`.
**Solution:**
```bash
sudo chown root:root .build/electron/chrome-sandbox
sudo chmod 4755 .build/electron/chrome-sandbox
```
**Sources:** [HOW_TO_CONTRIBUTE.md:86-87]()

---

## Next Steps

1. **Read the codebase guide**: See [VOID_CODEBASE_GUIDE](https://github.com/voideditor/void/blob/main/VOID_CODEBASE_GUIDE.md) for an overview of Void's architecture.
2. **Understand the build pipeline**: See [Build System and Pipeline](#5.1) for details on the two-stage build process.
3. **Learn React integration**: See [React Component Architecture](#5.2) for how React components integrate with VS Code services.

**Sources:** [VOID_CODEBASE_GUIDE.md:1-168](), [HOW_TO_CONTRIBUTE.md:13-20]()

---

# Page: VS Code Integration Patterns

# VS Code Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslint-plugin-local/code-amd-node-module.ts](.eslint-plugin-local/code-amd-node-module.ts)
- [.eslint-plugin-local/code-declare-service-brand.ts](.eslint-plugin-local/code-declare-service-brand.ts)
- [.eslint-plugin-local/code-import-patterns.ts](.eslint-plugin-local/code-import-patterns.ts)
- [.eslint-plugin-local/code-layering.ts](.eslint-plugin-local/code-layering.ts)
- [.eslint-plugin-local/index.js](.eslint-plugin-local/index.js)

</details>



## Purpose and Scope

This document explains how Void integrates with VS Code's architecture using extension APIs, service injection patterns, and contribution points. It covers:

- Service registration and dependency injection in both main and renderer processes.
- Command and keybinding registration through `Action2`.
- View contributions (sidebar panes, custom editor panes).
- IPC channel patterns for cross-process communication.
- React-to-VS Code service bridging.
- Enforcement of architectural layering via custom ESLint rules.

For information about the build system and React component setup, see [Build System and Pipeline](5.1). For React component implementation patterns, see [React Component Architecture](5.2).

---

## Service Registration and Dependency Injection

Void uses VS Code's instantiation service pattern for dependency injection. Services are registered differently in the main process (Electron) versus the renderer process (browser/UI).

### Main Process Service Registration

In the main process, services are registered in a `ServiceCollection` and instantiated through the main `IInstantiationService`. Void's custom services are registered alongside VS Code's core services.

```mermaid
graph TB
    subgraph "Main Process Service Registration"
        App["CodeApplication.initServices()"]
        Services["ServiceCollection"]
        InstService["IInstantiationService"]
        
        MetricsMain["MetricsMainService<br/>(IMetricsService)"]
        UpdateMain["VoidMainUpdateService<br/>(IVoidUpdateService)"]
        SCMMain["VoidSCMService<br/>(IVoidSCMService)"]
        
        App --> Services
        Services --> InstService
        
        Services -.registers.-> MetricsMain
        Services -.registers.-> UpdateMain
        Services -.registers.-> SCMMain
    end
    
    subgraph "Channel Registration"
        Channels["mainProcessElectronServer.registerChannel()"]
        MetricsChannel["void-channel-metrics"]
        UpdateChannel["void-channel-update"]
        LLMChannel["void-channel-llmMessage"]
        MCPChannel["void-channel-mcp"]
        SCMChannel["void-channel-scm"]
        
        InstService --> Channels
        Channels --> MetricsChannel
        Channels --> UpdateChannel
        Channels --> LLMChannel
        Channels --> MCPChannel
        Channels --> SCMChannel
    end
```

**Main Process Service Registration Pattern**

Services are registered using `SyncDescriptor` which defers instantiation until needed:

[src/vs/code/electron-main/app.ts:1105-1107]()

```typescript
services.set(IMetricsService, new SyncDescriptor(MetricsMainService, undefined, false));
services.set(IVoidUpdateService, new SyncDescriptor(VoidMainUpdateService, undefined, false));
services.set(IVoidSCMService, new SyncDescriptor(VoidSCMService, undefined, false));
```

The third parameter (`false`) indicates the service is not proxied to other processes automatically - instead, explicit IPC channels are registered.

**Sources:** [src/vs/code/electron-main/app.ts:989-1133]()

---

### Renderer Process Service Registration

In the renderer process, services are registered through VS Code's workbench contribution pattern. Service implementations are instantiated automatically through dependency injection.

```mermaid
graph TB
    subgraph "Renderer Process Registration"
        Contrib["void.contribution.ts<br/>Import Side Effects"]
        
        ChatThread["chatThreadService.ts<br/>Registers IChatThreadService"]
        EditCode["editCodeService.ts<br/>Registers IEditCodeService"]
        Tools["toolsService.ts<br/>Registers IToolsService"]
        Settings["voidSettingsService.ts<br/>Registers IVoidSettingsService"]
        
        Contrib --> ChatThread
        Contrib --> EditCode
        Contrib --> Tools
        Contrib --> Settings
    end
    
    subgraph "Service Access Pattern"
        Component["React Component or<br/>VS Code Extension Point"]
        Accessor["ServicesAccessor"]
        GetService["accessor.get(IServiceId)"]
        ServiceImpl["Service Implementation"]
        
        Component --> Accessor
        Accessor --> GetService
        GetService --> ServiceImpl
    end
```

**Workbench Contribution Pattern**

Void's services are registered through file imports that execute registration code as side effects:

[src/vs/workbench/contrib/void/browser/void.contribution.ts:7-85]()

Key registrations:
- `editCodeService.js` - Registers `IEditCodeService` for diff zone management.
- `chatThreadService.js` - Registers `IChatThreadService` for conversation state.
- `toolsService.js` - Registers `IToolsService` for LLM tool execution.
- `terminalToolService.js` - Registers `ITerminalToolService` for terminal operations.

**Sources:** [src/vs/workbench/contrib/void/browser/void.contribution.ts:1-85](), [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:89-181]()

---

### The ServicesAccessor Pattern

The `ServicesAccessor` is VS Code's standard pattern for accessing dependency-injected services. Void uses it extensively in both traditional VS Code extensions and React components.

```mermaid
graph LR
    subgraph "ServicesAccessor Pattern"
        Action["Action2.run()"]
        Accessor["ServicesAccessor"]
        
        GetService["accessor.get(IServiceId)"]
        
        CodeEditor["ICodeEditorService"]
        ChatThread["IChatThreadService"]
        Metrics["IMetricsService"]
        Settings["IVoidSettingsService"]
        
        Action --> Accessor
        Accessor --> GetService
        
        GetService --> CodeEditor
        GetService --> ChatThread
        GetService --> Metrics
        GetService --> Settings
    end
```

**Usage in Actions**

[src/vs/workbench/contrib/void/browser/sidebarActions.ts:91-142]()

```typescript
async run(accessor: ServicesAccessor): Promise<void> {
    const commandService = accessor.get(ICommandService)
    const viewsService = accessor.get(IViewsService)
    const metricsService = accessor.get(IMetricsService)
    const editorService = accessor.get(ICodeEditorService)
    const chatThreadService = accessor.get(IChatThreadService)
    
    // Use services...
}
```

**Usage in React Components**

React components access services through a custom hook that wraps the accessor pattern:

[src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:247-253]()

```typescript
export const useAccessor = () => {
    if (!reactAccessor_) {
        throw new Error(`⚠️ Void useAccessor was called before _registerServices!`)
    }
    return { get: <S extends keyof ReactAccessor,>(service: S): ReactAccessor[S] => reactAccessor_![service] }
}
```

**Sources:** [src/vs/workbench/contrib/void/browser/sidebarActions.ts:91-143](), [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:185-253]()

---

## Actions: Commands and Keybindings

Void registers commands and keybindings through VS Code's `Action2` pattern, which provides a unified way to declare commands, keybindings, menu items, and context menu entries.

### Registering Actions with Action2

```mermaid
graph TB
    subgraph "Action2 Registration Pattern"
        RegisterFn["registerAction2(class extends Action2)"]
        Constructor["constructor()<br/>Define metadata"]
        RunFn["run(accessor)<br/>Execute command"]
        
        RegisterFn --> Constructor
        RegisterFn --> RunFn
    end
    
    subgraph "Metadata Configuration"
        ID["id: 'void.commandId'"]
        Title["title: 'Display Name'"]
        Keybinding["keybinding: { primary, weight }"]
        Menu["menu: [{ id, group, when }]"]
        Icon["icon: { id: 'codicon-name' }"]
        
        Constructor --> ID
        Constructor --> Title
        Constructor --> Keybinding
        Constructor --> Menu
        Constructor --> Icon
    end
    
    subgraph "Example Actions"
        CtrlL["VOID_CTRL_L_ACTION_ID<br/>Cmd/Ctrl+L<br/>Add Selection to Chat"]
        CtrlShiftL["VOID_CMD_SHIFT_L_ACTION_ID<br/>Cmd/Ctrl+Shift+L<br/>New Chat"]
        OpenSettings["VOID_TOGGLE_SETTINGS_ACTION_ID<br/>Toggle Settings"]
        
        RegisterFn --> CtrlL
        RegisterFn --> CtrlShiftL
        RegisterFn --> OpenSettings
    end
```

**Action2 Registration Example**

[src/vs/workbench/contrib/void/browser/sidebarActions.ts:79-143]()

```typescript
registerAction2(class extends Action2 {
    constructor() {
        super({
            id: VOID_CTRL_L_ACTION_ID,
            f1: true,  // Show in command palette
            title: localize2('voidCmdL', 'Void: Add Selection to Chat'),
            keybinding: {
                primary: KeyMod.CtrlCmd | KeyCode.KeyL,
                weight: KeybindingWeight.VoidExtension
            }
        });
    }
    async run(accessor: ServicesAccessor): Promise<void> {
        const editorService = accessor.get(ICodeEditorService)
        const chatThreadService = accessor.get(IChatThreadService)
        // ... implementation
    }
})
```

**Sources:** [src/vs/workbench/contrib/void/browser/sidebarActions.ts:79-143]()

---

### Menu Contributions

Actions can contribute to various VS Code menus through the `menu` property in the `Action2` constructor.

[src/vs/workbench/contrib/void/browser/sidebarActions.ts:148-160]()

```typescript
registerAction2(class extends Action2 {
    constructor() {
        super({
            id: VOID_CMD_SHIFT_L_ACTION_ID,
            title: 'New Chat',
            keybinding: {
                primary: KeyMod.CtrlCmd | KeyMod.Shift | KeyCode.KeyL,
                weight: KeybindingWeight.VoidExtension,
            },
            icon: { id: 'add' },
            menu: [{
                id: MenuId.ViewTitle,
                group: 'navigation',
                when: ContextKeyExpr.equals('view', VOID_VIEW_ID),
            }],
        });
    }
})
```

**MenuRegistry for Static Contributions**

For programmatic menu additions without commands:

[src/vs/workbench/contrib/void/browser/voidSettingsPane.ts:201-208]()

```typescript
MenuRegistry.appendMenuItem(MenuId.GlobalActivity, {
    group: '0_command',
    command: {
        id: VOID_TOGGLE_SETTINGS_ACTION_ID,
        title: nls.localize('voidSettingsActionGear', "Void's Settings")
    },
    order: 1
});
```

**Sources:** [src/vs/workbench/contrib/void/browser/sidebarActions.ts:148-252](), [src/vs/workbench/contrib/void/browser/voidSettingsPane.ts:201-208]()

---

## View Contributions

Void extends VS Code's UI by contributing custom views: sidebar panes for chat and custom editor panes for settings.

### Custom Editor Panes

Void registers a custom editor pane for its settings UI, demonstrating how to create custom editors that render React content.

**EditorInput Definition**

[src/vs/workbench/contrib/void/browser/voidSettingsPane.ts:33-59]()

```typescript
class VoidSettingsInput extends EditorInput {
    static readonly ID: string = 'workbench.input.void.settings';
    // ...
}
```

**EditorPane Definition**

[src/vs/workbench/contrib/void/browser/voidSettingsPane.ts:62-111]()

```typescript
class VoidSettingsPane extends EditorPane {
    protected createEditor(parent: HTMLElement): void {
        // ...
        this.instantiationService.invokeFunction(accessor => {
            const disposeFn = mountVoidSettings(settingsElt, accessor)?.dispose;
            this._register(toDisposable(() => disposeFn?.()))
        });
    }
}
```

**Sources:** [src/vs/workbench/contrib/void/browser/voidSettingsPane.ts:33-117]()

---

## IPC Channel Registration

Void uses IPC channels to communicate between the renderer process (browser) and main process (Node.js) for operations requiring native Node.js APIs.

**Channel Registration in Main Process**

[src/vs/code/electron-main/app.ts:1239-1255]()

```typescript
private initChannels(accessor: ServicesAccessor, mainProcessElectronServer: ElectronIPCServer, ...): void {
    const disposables = this._register(new DisposableStore());
    
    const metricsChannel = ProxyChannel.fromService(accessor.get(IMetricsService), disposables);
    mainProcessElectronServer.registerChannel('void-channel-metrics', metricsChannel);
    
    const sendLLMMessageChannel = new LLMMessageChannel(accessor.get(IMetricsService));
    mainProcessElectronServer.registerChannel('void-channel-llmMessage', sendLLMMessageChannel);
}
```

**Sources:** [src/vs/code/electron-main/app.ts:1135-1268]()

---

## React-to-VS Code Service Bridge

Void's React components access VS Code services through a bridge that synchronizes service state to React hooks.

**_registerServices Implementation**

[src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:89-181]()

This function sets up listeners that trigger re-renders in React when the underlying VS Code services change state.

```typescript
export const _registerServices = (accessor: ServicesAccessor) => {
    // ...
    disposables.push(
        chatThreadsStateService.onDidChangeCurrentThread(() => {
            chatThreadsState = chatThreadsStateService.state
            chatThreadsStateListeners.forEach(l => l(chatThreadsState))
        })
    )
    // ...
}
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/util/services.tsx:89-181]()

---

## Architectural Enforcement via ESLint

Void employs custom ESLint rules to enforce VS Code's strict architectural layering (e.g., preventing the browser layer from importing Node.js modules).

### Layering Rules

The `code-layering` rule ensures that code in one layer (like `browser`) does not access restricted layers (like `node` or `electron-main`).

[path/to/file:.eslint-plugin-local/code-layering.ts:15-93]()

```typescript
// .eslint-plugin-local/code-layering.ts
// Enforces that 'browser' cannot import from 'node', etc.
create(context: eslint.Rule.RuleContext): eslint.Rule.RuleListener {
    // ... implementation logic for allowed/disallowed layers
}
```

### Service Brand Enforcement

The `code-declare-service-brand` rule ensures that service interfaces are correctly declared for the instantiation service.

[.eslint-plugin-local/code-declare-service-brand.ts:8-28]()

```typescript
// Ensures _serviceBrand is declared as undefined
['PropertyDefinition[key.name="_serviceBrand"][value]']: (node: any) => {
    return context.report({
        node,
        message: `The '_serviceBrand'-property should not have a value`,
        fix: (fixer) => fixer.replaceText(node, 'declare _serviceBrand: undefined;')
    });
}
```

### Import Patterns

The `code-import-patterns` rule restricts imports based on the target environment (Common, Browser, Node, Electron).

[.eslint-plugin-local/code-import-patterns.ts:42-105]()

**Sources:** [.eslint-plugin-local/code-layering.ts:1-93](), [.eslint-plugin-local/code-declare-service-brand.ts:1-28](), [.eslint-plugin-local/code-import-patterns.ts:1-202](), [.eslint-plugin-local/index.js:1-16]()

---

## Summary

Void's integration with VS Code follows several key patterns:

1.  **Service Registration**: Services are registered through `SyncDescriptor` in the main process and through import side-effects in the renderer.
2.  **Dependency Injection**: The `ServicesAccessor` pattern provides type-safe access to services.
3.  **Action2**: Commands, keybindings, and menu items are registered through a unified `Action2` class.
4.  **View Contributions**: Custom sidebar panes and editor panes extend VS Code's UI.
5.  **IPC Channels**: `ProxyChannel` for simple services, custom channels for complex streaming operations.
6.  **React Bridge**: `useAccessor` hook and state synchronization listeners connect React to VS Code services.
7.  **Linting Enforcement**: Custom local ESLint rules enforce strict architectural boundaries between process layers.

---

# Page: Remote Development and Server Setup

# Remote Development and Server Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)

</details>



This document covers Void's remote development capabilities, which allow you to use a remote machine (accessed via SSH or WSL) as your development environment. The remote machine runs a headless Void server (`void-reh`) that handles file operations, terminal sessions, and extension hosting, while the UI runs locally.

For information about the build system and local development setup, see [Development Environment Setup](#5.3). For VS Code integration patterns, see [VS Code Integration Patterns](#5.4).

## Overview

Void includes two built-in remote extensions that enable development on remote machines:

| Extension | Authority | Use Case |
|-----------|-----------|----------|
| `open-remote-ssh` | `ssh-remote` | Connect to remote Linux/macOS/Windows machines via SSH |
| `open-remote-wsl` | `wsl` | Connect to Windows Subsystem for Linux distributions |

Both extensions follow the same pattern: they detect the remote platform/architecture, download the appropriate Void server binary, install and start the server, then establish a connection using a secure token.

**Sources:** [extensions/open-remote-ssh/package.json:1-351](), [extensions/open-remote-wsl/package.json:1-281]()

## Remote Development Architecture

```mermaid
graph TB
    subgraph "Local Machine"
        VoidUI["Void UI<br/>(Electron Renderer)"]
        ExtensionMain["Extension Main Process<br/>(open-remote-ssh/wsl)"]
        Connection["Connection Manager"]
    end
    
    subgraph "Remote Machine (SSH/WSL)"
        InstallScript["Installation Script<br/>Bash/PowerShell"]
        ServerBinary["void-reh Server Binary<br/>~/.void-server/bin"]
        ServerProcess["Server Process<br/>--start-server"]
        Extensions["Remote Extensions"]
        FileSystem["Remote File System"]
        Terminal["Remote Terminal"]
    end
    
    subgraph "Binary Distribution"
        GitHub["GitHub Releases<br/>voideditor/binaries"]
        TarGz["void-reh-${os}-${arch}.tar.gz"]
    end
    
    VoidUI --> ExtensionMain
    ExtensionMain --> Connection
    Connection -->|"1. Execute install script"| InstallScript
    InstallScript -->|"2. Download binary"| GitHub
    GitHub --> TarGz
    TarGz -->|"3. Extract to"| ServerBinary
    InstallScript -->|"4. Start server"| ServerProcess
    ServerProcess --> Extensions
    ServerProcess --> FileSystem
    ServerProcess --> Terminal
    Connection -->|"5. Connect with token"| ServerProcess
    
    ServerProcess -.IPC.-> VoidUI
```

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:1-626](), [extensions/open-remote-wsl/src/serverSetup.ts:1-353]()

## Dev Container Support

Void supports development inside Docker containers via the Dev Containers extension. This is particularly useful for maintaining a consistent build environment for Void itself.

### Configuration
The project includes a `.devcontainer` configuration that sets up a full development environment:
- **Features**: Includes `desktop-lite` for VNC access and `rust` for CLI/tunnel components [ .devcontainer/devcontainer.json:6-9]().
- **Resources**: Requires at least 4 cores and 9GB of RAM [ .devcontainer/devcontainer.json:50-53](), [ .devcontainer/README.md:15-17]().
- **Desktop Access**: Provides a VNC server on port `5901` and a noVNC web client on port `6080` [ .devcontainer/devcontainer.json:39-49](), [ .devcontainer/README.md:7-8]().

### Development Workflow in Container
1. **Build**: Run `npm i` and `bash scripts/code.sh` inside the container terminal [ .devcontainer/README.md:87-90]().
2. **Access**: Connect via VNC viewer to `localhost:5901` (password: `vscode`) to see the Code - OSS / Void UI [ .devcontainer/README.md:92-94]().
3. **Debug**: Use the `VS Code` launch configuration in the local client to attach to the process running in the container [ .devcontainer/README.md:100-104]().

**Sources:** [ .devcontainer/devcontainer.json:1-53](), [ .devcontainer/README.md:1-110]()

## Server Installation Process

### Installation Script Generation

Both extensions generate platform-specific installation scripts at runtime. The core logic resides in `installCodeServer` functions:

- **SSH:** `installCodeServer(conn, serverDownloadUrlTemplate, extensionIds, envVariables, platform, useSocketPath, logger)` [extensions/open-remote-ssh/src/serverSetup.ts:44-177]()
- **WSL:** `installCodeServer(wslManager, distroName, serverDownloadUrlTemplate, extensionIds, envVariables, logger)` [extensions/open-remote-wsl/src/serverSetup.ts:44-109]()

```mermaid
graph LR
    ServerInstallOptions["ServerInstallOptions<br/>interface"]
    
    ServerInstallOptions -->|"Unix/Linux/macOS"| GenerateBash["generateBashInstallScript()"]
    ServerInstallOptions -->|"Windows"| GeneratePowerShell["generatePowerShellInstallScript()"]
    
    GenerateBash --> BashScript["Bash Script<br/>~400 lines"]
    GeneratePowerShell --> PSScript["PowerShell Script<br/>~200 lines"]
    
    BashScript --> Execute1["Execute via SSH/WSL"]
    PSScript --> Execute2["Execute via SSH"]
    
    Execute1 --> Parse["parseServerInstallOutput()"]
    Execute2 --> Parse
    
    Parse --> ServerInstallResult["ServerInstallResult<br/>interface"]
```

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:205-426](), [extensions/open-remote-ssh/src/serverSetup.ts:429-626](), [extensions/open-remote-wsl/src/serverSetup.ts:137-353]()

### ServerInstallOptions Interface

The `ServerInstallOptions` interface defines the parameters passed to script generators:

```typescript
interface ServerInstallOptions {
    id: string;                          // Random script ID for output parsing
    quality: string;                     // 'stable' or 'insiders'
    commit: string;                      // Git commit hash
    version: string;                     // Version string (e.g., '1.0.0')
    release?: string;                    // Void-specific release number
    extensionIds: string[];              // Extensions to auto-install
    envVariables: string[];              // Environment variables to capture
    useSocketPath: boolean;              // Use Unix socket vs TCP port (SSH only)
    serverApplicationName: string;       // Binary name (e.g., 'void-server')
    serverDataFolderName: string;        // Data directory name (e.g., '.void-server')
    serverDownloadUrlTemplate: string;   // URL template with ${} variables
}
```

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:10-22](), [extensions/open-remote-wsl/src/serverSetup.ts:11-22]()

### ServerInstallResult Interface

After installation, `parseServerInstallOutput` extracts structured data from script output:

```typescript
interface ServerInstallResult {
    exitCode: number;
    listeningOn: number | string;      // Port number or socket path
    connectionToken: string;           // UUID for secure connection
    logFile: string;                   // Server log file path
    osReleaseId: string;               // OS identifier (e.g., 'ubuntu', 'alpine')
    arch: string;                      // Machine architecture
    platform: string;                  // OS platform
    tmpDir: string;                    // Temporary directory path
    [key: string]: any;                // Additional environment variables
}
```

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:24-34](), [extensions/open-remote-wsl/src/serverSetup.ts:24-34]()

## Bash Installation Script Flow

The generated bash script follows a multi-stage installation process:

```mermaid
graph TB
    Start["Script Start"] --> DetectPlatform["Detect Platform<br/>uname -s"]
    DetectPlatform --> DetectArch["Detect Architecture<br/>uname -m"]
    DetectArch --> ReadOSRelease["Read OS Release ID<br/>/etc/os-release"]
    
    ReadOSRelease --> CreateDir["Create Server Directory<br/>$SERVER_DIR"]
    CreateDir --> AdjustPlatform["Adjust Platform<br/>Alpine Detection"]
    AdjustPlatform --> BuildURL["Build Download URL<br/>sed substitutions"]
    
    BuildURL --> CheckInstalled{"Server Already<br/>Installed?"}
    CheckInstalled -->|"No"| Download["Download Binary<br/>wget or curl"]
    CheckInstalled -->|"Yes"| CheckRunning
    
    Download --> Extract["Extract Tarball<br/>tar -xf --strip-components 1"]
    Extract --> CheckRunning{"Server Already<br/>Running?"}
    
    CheckRunning -->|"No"| GenerateToken["Generate Connection Token<br/>randomUUID"]
    CheckRunning -->|"Yes"| ReadToken["Read Existing Token"]
    
    GenerateToken --> StartServer["Start Server Process<br/>$SERVER_SCRIPT --start-server"]
    ReadToken --> WaitForListen
    StartServer --> WaitForListen["Wait for Listening<br/>Poll log file"]
    
    WaitForListen --> PrintResults["Print Install Results<br/>Structured Output"]
    PrintResults --> Exit["Exit 0"]
```

**Key Variables:**
- `$SERVER_DATA_DIR`: `$HOME/.void-server` (configurable)
- `$SERVER_DIR`: `$SERVER_DATA_DIR/bin/$DISTRO_COMMIT`
- `$SERVER_SCRIPT`: `$SERVER_DIR/bin/void-server`
- `$SERVER_LOGFILE`: `$SERVER_DATA_DIR/.$DISTRO_COMMIT.log`
- `$SERVER_TOKENFILE`: `$SERVER_DATA_DIR/.$DISTRO_COMMIT.token`

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:205-426](), [extensions/open-remote-wsl/src/serverSetup.ts:137-353]()

## Platform and Architecture Detection

### Supported Platforms

| Platform Value | Detected From | Notes |
|----------------|---------------|-------|
| `linux` | `uname -s` = `Linux` | Standard Linux distributions |
| `alpine` | `/etc/os-release` ID = `alpine` | Uses musl libc instead of glibc |
| `darwin` | `uname -s` = `Darwin` | macOS systems |
| `win32` | `uname -s` contains `windows32` or `MINGW64` | Windows systems (SSH only) |
| `freebsd` | `uname -s` = `FreeBSD` | FreeBSD systems |
| `dragonfly` | `uname -s` = `DragonFly` | DragonFly BSD systems |

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:251-270](), [extensions/open-remote-wsl/src/serverSetup.ts:184-194]()

### Architecture Mapping

```mermaid
graph TB
    UnameM["uname -m"] --> CheckArch{"Architecture?"}
    
    CheckArch -->|"x86_64 or amd64"| X64["SERVER_ARCH=x64"]
    CheckArch -->|"armv7l or armv8l"| ARMHF["SERVER_ARCH=armhf"]
    CheckArch -->|"arm64 or aarch64"| ARM64["SERVER_ARCH=arm64"]
    CheckArch -->|"ppc64le"| PPC64LE["SERVER_ARCH=ppc64le"]
    CheckArch -->|"riscv64"| RISCV64["SERVER_ARCH=riscv64"]
    CheckArch -->|"loongarch64"| LOONG64["SERVER_ARCH=loong64"]
    CheckArch -->|"s390x"| S390X["SERVER_ARCH=s390x"]
    CheckArch -->|"Other"| Error["Error: Unsupported<br/>print_install_results_and_exit 1"]
```

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:273-300]()

### Alpine Linux Special Handling

The bash script includes special logic for Alpine Linux, which uses musl libc instead of glibc:

```bash
# adjust platform for void download, if needed
if [[ $OS_RELEASE_ID = alpine ]]; then
    PLATFORM=$OS_RELEASE_ID
fi
```

This ensures the correct binary is downloaded for Alpine-based systems. [extensions/open-remote-ssh/src/serverSetup.ts:320-323]()

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:320-323]()

## Configuration Options

### SSH Extension Settings

The SSH extension exposes configuration through VS Code settings:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `remote.SSH.configFile` | string | `""` | Path to custom SSH config file |
| `remote.SSH.connectTimeout` | number | `60` | SSH connection timeout in seconds |
| `remote.SSH.defaultExtensions` | array | `[]` | Extensions to auto-install on SSH hosts |
| `remote.SSH.enableDynamicForwarding` | boolean | `true` | Use SSH dynamic forwarding for port tunnels |
| `remote.SSH.enableAgentForwarding` | boolean | `true` | Enable SSH agent forwarding |
| `remote.SSH.serverDownloadUrlTemplate` | string | See below | Server binary download URL template |
| `remote.SSH.remotePlatform` | object | `{}` | Map of hostname to platform override |
| `remote.SSH.remoteServerListenOnSocket` | boolean | `false` | Use Unix socket instead of TCP port |

**Sources:** [extensions/open-remote-ssh/package.json:34-101]()

### WSL Extension Settings

The WSL extension has minimal configuration:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `remote.WSL.serverDownloadUrlTemplate` | string | See below | Server binary download URL template |

**Sources:** [extensions/open-remote-wsl/package.json:34-43]()

### Default Download URL Template

Both extensions use the same default download URL:

```
https://github.com/voideditor/binaries/releases/download/${version}/void-reh-${os}-${arch}-${version}.tar.gz
```

Template variables:
- `${quality}`: Server quality (`stable` or `insiders`)
- `${version}`: Server version (e.g., `1.0.0`)
- `${commit}`: Git commit hash
- `${os}`: Operating system (`linux`, `darwin`, `win32`, `alpine`)
- `${arch}`: Architecture (`x64`, `arm64`, `armhf`, etc.)
- `${release}`: Optional release number (Void-specific)

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:42](), [extensions/open-remote-wsl/src/serverSetup.ts:42]()

## Server Startup and Connection

### Server Command Line Arguments

The server is started with specific flags:

```bash
$SERVER_SCRIPT \
  --start-server \
  --host=127.0.0.1 \
  $SERVER_LISTEN_FLAG \              # --port=0 or --socket-path=...
  $SERVER_INITIAL_EXTENSIONS \       # --install-extension <id> ...
  --connection-token-file $SERVER_TOKENFILE \
  --telemetry-level off \
  --enable-remote-auto-shutdown \
  --accept-server-license-terms \
  &> $SERVER_LOGFILE &
```

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:393](), [extensions/open-remote-wsl/src/serverSetup.ts:296]()

### Connection Flow

```mermaid
sequenceDiagram
    participant Local as "Local Extension"
    participant Remote as "Remote Machine"
    participant Server as "Void Server Process"
    
    Local->>Remote: Execute installation script
    Remote->>Remote: Detect platform/architecture
    Remote->>Remote: Download void-reh binary
    Remote->>Remote: Extract to $SERVER_DIR
    Remote->>Remote: Generate random UUID token
    Remote->>Remote: Write token to $SERVER_TOKENFILE
    Remote->>Server: Start server process
    Server->>Server: Listen on port/socket
    Server->>Server: Write "Extension host agent listening on <addr>"
    Remote->>Remote: Poll log file for listening message
    Remote->>Local: Return connection info (port/socket, token)
    Local->>Server: Connect using token
    Server->>Local: Establish IPC connection
```

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:373-422](), [extensions/open-remote-wsl/src/serverSetup.ts:275-325]()

### Output Parsing

The installation script outputs structured data that is parsed by `parseServerInstallOutput`:

```
${scriptId}: start
exitCode==0==
listeningOn==51234==
connectionToken==550e8400-e29b-41d4-a716-446655440000==
logFile==/home/user/.void-server/.abc123.log==
osReleaseId==ubuntu==
arch==x86_64==
platform==linux==
tmpDir==/tmp==
${scriptId}: end
```

The parser extracts key-value pairs from lines matching the pattern `key==value==`. [extensions/open-remote-ssh/src/serverSetup.ts:179-203]()

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:179-203](), [extensions/open-remote-wsl/src/serverSetup.ts:111-135]()

## Windows Remote Support (SSH Only)

### Shell Detection

For Windows remotes, the SSH extension detects the available shell:

```mermaid
graph TB
    Start["Connect to Windows Remote"] --> RunUname["Execute: uname -s"]
    
    RunUname --> CheckStdout{"stdout?"}
    CheckStdout -->|"Contains 'windows32'"| WindowsPS["Shell: powershell"]
    CheckStdout -->|"Contains 'MINGW64'"| WindowsBash["Shell: bash"]
    
    RunUname --> CheckStderr{"stderr?"}
    CheckStderr -->|"'CommandNotFoundException'"| WindowsPS
    CheckStderr -->|"'not recognized as'"| WindowsCmd["Shell: cmd"]
    
    WindowsPS --> GeneratePS["generatePowerShellInstallScript()"]
    WindowsBash --> GenerateBash["generateBashInstallScript()<br/>(with PowerShell wrapper)"]
    WindowsCmd --> GenerateCmdWrapper["Generate cmd wrapper<br/>(with length check)"]
```

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:47-72]()

### PowerShell Script Generation

The PowerShell installation script [extensions/open-remote-ssh/src/serverSetup.ts:429-626]() handles:

- Architecture detection (`$env:PROCESSOR_ARCHITECTURE`)
- Binary download using `Invoke-RestMethod`
- TAR extraction (requires tar.exe on Windows)
- Server startup with hidden window
- Process monitoring to keep connection alive

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:429-626]()

## Extension Auto-Installation

Both extensions support auto-installing extensions on the remote server through the `extensionIds` parameter:

```typescript
const extensions = extensionIds.map(id => '--install-extension ' + id).join(' ');
```

These are passed as command-line arguments when starting the server:

```bash
SERVER_INITIAL_EXTENSIONS="--install-extension ms-python.python --install-extension dbaeumer.vscode-eslint"
```

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:206](), [extensions/open-remote-wsl/src/serverSetup.ts:138]()

## Server Directory Structure

The remote server installation creates the following directory structure:

```
$HOME/
└── .void-server/                    # serverDataFolderName
    ├── bin/
    │   └── abc123def456.../         # commit hash
    │       ├── bin/
    │       │   └── void-server      # serverApplicationName
    │       ├── node_modules/
    │       └── ...
    ├── .abc123def456.log            # Server log file
    ├── .abc123def456.pid            # Server PID file
    ├── .abc123def456.token          # Connection token
    └── install/                     # Installation scripts (Windows)
        └── abc123def456.ps1
```

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:220-226](), [extensions/open-remote-wsl/src/serverSetup.ts:152-157]()

## Error Handling

### ServerInstallError

Both extensions define a `ServerInstallError` class for installation failures:

```typescript
export class ServerInstallError extends Error {
    constructor(message: string) {
        super(message);
    }
}
```

Common error conditions:
- Platform not supported
- Architecture not supported
- Download tool not available (no wget/curl)
- Download failed
- Extraction failed
- Server binary corrupted
- Server failed to start
- Connection token file not found

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:36-40](), [extensions/open-remote-wsl/src/serverSetup.ts:36-40]()

### Script Exit Function

The bash script uses `print_install_results_and_exit` to handle errors consistently:

```bash
print_install_results_and_exit() {
    echo "${id}: start"
    echo "exitCode==$1=="
    echo "listeningOn==$LISTENING_ON=="
    echo "connectionToken==$SERVER_CONNECTION_TOKEN=="
    # ... other fields
    echo "${id}: end"
    exit 0
}
```

Note: The script always exits with code 0, passing the actual exit code through the structured output. [extensions/open-remote-ssh/src/serverSetup.ts:236-249]()

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:236-249](), [extensions/open-remote-wsl/src/serverSetup.ts:169-182]()

## Socket vs Port Listening (SSH Only)

The SSH extension supports two connection methods:

### TCP Port (Default)

```bash
SERVER_LISTEN_FLAG="--port=0"
```

The server selects a random available port and reports it in the log. [extensions/open-remote-ssh/src/serverSetup.ts:219]()

### Unix Socket (Optional)

```bash
SERVER_LISTEN_FLAG="--socket-path=\"$TMP_DIR/vscode-server-sock-${uuid}\""
```

Enabled via `remote.SSH.remoteServerListenOnSocket` setting. Requires:
- Linux or macOS remote
- `AllowStreamLocalForwarding` enabled on SSH server

Socket mode provides better security and avoids port conflicts. [extensions/open-remote-ssh/src/serverSetup.ts:219]()

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:219](), [extensions/open-remote-ssh/package.json:90-94]()

## Server Process Lifecycle

### Process Detection

Before starting a new server, scripts check if one is already running:

```bash
if [[ -f $SERVER_PIDFILE ]]; then
    SERVER_PID="$(cat $SERVER_PIDFILE)"
    SERVER_RUNNING_PROCESS="$(ps -o pid,args -p $SERVER_PID | grep $SERVER_SCRIPT)"
else
    SERVER_RUNNING_PROCESS="$(ps -o pid,args -A | grep $SERVER_SCRIPT | grep -v grep)"
fi
```

If a server is already running, the script reuses it instead of starting a new one. [extensions/open-remote-ssh/src/serverSetup.ts:373-378]()

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:373-378](), [extensions/open-remote-wsl/src/serverSetup.ts:276-281]()

### Auto-Shutdown

The server includes `--enable-remote-auto-shutdown` flag, which automatically stops the server when no clients are connected for a period. This conserves resources on shared remote machines.

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:393](), [extensions/open-remote-wsl/src/serverSetup.ts:296]()

## Binary Distribution

Void distributes remote server binaries through the `voideditor/binaries` GitHub repository. The build and release process is documented in the [void-builder](https://github.com/voideditor/void-builder) repository.

Expected binary naming pattern:
```
void-reh-${os}-${arch}-${version}.tar.gz
```

Examples:
- `void-reh-linux-x64-1.0.0.tar.gz`
- `void-reh-darwin-arm64-1.0.0.tar.gz`
- `void-reh-alpine-x64-1.0.0.tar.gz`
- `void-reh-win32-x64-1.0.0.tar.gz`

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:42](), [extensions/open-remote-wsl/src/serverSetup.ts:42]()

## Server Configuration Retrieval

Both extensions call `getVSCodeServerConfig()` to retrieve server metadata:

```typescript
const vscodeServerConfig = await getVSCodeServerConfig();
const installOptions: ServerInstallOptions = {
    id: scriptId,
    version: vscodeServerConfig.version,
    commit: vscodeServerConfig.commit,
    quality: vscodeServerConfig.quality,
    release: vscodeServerConfig.release,
    // ...
};
```

This function reads the configuration from a `serverConfig` module (not shown in provided files) that contains the current Void version and commit information.

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:76-89](), [extensions/open-remote-wsl/src/serverSetup.ts:47-59]()

## Environment Variable Capture

Both extensions support capturing remote environment variables through the `envVariables` parameter:

```typescript
const remoteEnvVars = Object.fromEntries(
    Object.entries(resultMap).filter(([key,]) => envVariables.includes(key))
);

return {
    // ... other fields
    ...remoteEnvVars
};
```

The installation script outputs these variables in the structured result, allowing the local extension to access remote environment configuration.

**Sources:** [extensions/open-remote-ssh/src/serverSetup.ts:164-176](), [extensions/open-remote-wsl/src/serverSetup.ts:96-108]()

## View Contributions

Both extensions contribute views to the Remote Explorer:

### SSH Targets View

- **View ID:** `sshHosts`
- **Commands:** Connect to host, configure SSH, refresh, add new host
- **Data Source:** Reads from SSH config files (`~/.ssh/config` or custom path)

**Sources:** [extensions/open-remote-ssh/package.json:103-111]()

### WSL Targets View

- **View ID:** `wslTargets`
- **Commands:** Connect to WSL, add distro, set default distro, delete distro
- **Data Source:** Queries `wsl.exe --list` on Windows
- **Condition:** Only visible on Windows (`isWindows && !isWeb`)

**Sources:** [extensions/open-remote-wsl/package.json:45-55]()

---

# Page: Error Handling and UI Patterns

# Error Handling and UI Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.voidrules](.voidrules)

</details>



This document covers error handling strategies and user interface patterns used throughout Void's React components. It explains how errors are displayed to users, how validation is performed in forms and inputs, how loading and success states are communicated, and the common UI patterns for preventing and handling errors gracefully.

For information about service-level error handling and IPC error propagation, see [LLM Message Pipeline and Dispatch](#4.1). For build-time validation and type safety, see [Build System and Pipeline](#5.1).

---

## Error Display Architecture

Void uses a layered approach to error handling, with different display mechanisms depending on the error context and severity.

### ErrorDisplay Component

The primary user-facing error component is `ErrorDisplay`, which provides an expandable interface for showing error messages with optional details.

```mermaid
graph TB
    Error["Error Occurs"]
    ErrorDisplay["ErrorDisplay Component"]
    Header["Error Header<br/>(AlertCircle + Message)"]
    Actions["Action Buttons"]
    Expand["Expand Button"]
    Dismiss["Dismiss Button"]
    Details["Expandable Details Section"]
    ErrorDetails["errorDetails() Function"]
    
    Error --> ErrorDisplay
    ErrorDisplay --> Header
    ErrorDisplay --> Actions
    Actions --> Expand
    Actions --> Dismiss
    Header --> Details
    Expand --> Details
    ErrorDisplay --> ErrorDetails
    ErrorDetails --> Details
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/ErrorDisplay.tsx:1-81]()

The `ErrorDisplay` component accepts:
- `message`: User-facing error message (string)
- `fullError`: Full Error object for detailed inspection
- `onDismiss`: Optional callback for dismissing the error
- `showDismiss`: Whether to show the dismiss button

The component uses the `errorDetails()` function from `sendLLMMessageTypes` to extract detailed error information [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/ErrorDisplay.tsx:21-21](). If details are available, an expand/collapse button appears.

**Visual States:**
- **Collapsed**: Shows icon, title ("Error"), and message.
- **Expanded**: Additionally shows full error details in a `<pre>` block [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/ErrorDisplay.tsx:64-75]().
- **Dismissible**: Shows X button when `showDismiss` is true [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/ErrorDisplay.tsx:44-48]().

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/sidebar-tsx/ErrorDisplay.tsx:12-81]()

---

## Validation Patterns

Void implements validation at multiple levels: input-level, form-level, and model-level.

### Input Validation Pattern

Input components perform real-time validation and display errors inline.

```mermaid
graph LR
    Input["User Input"]
    Validation["Validation Logic"]
    ErrorState["Error State"]
    ErrorMessage["Error Message Display"]
    Success["Success State"]
    
    Input --> Validation
    Validation -->|Invalid| ErrorState
    Validation -->|Valid| Success
    ErrorState --> ErrorMessage
```

**Example: Model Settings Dialog Validation**
The `SimpleModelSettingsDialog` validates JSON input for model overrides:
1. User enters JSON in textarea [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:241-247]().
2. On save, JSON is parsed [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:254-254]().
3. If parsing fails, error message is set: `"Invalid JSON"` [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:279-279]().
4. Only allowed keys are kept, and empty values are filtered out [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:260-275]().

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:208-284]()

### Form Validation Pattern

Forms validate on submission and display errors below the form.

**Example: Add Model Form**
Validation rules enforced in `Settings.tsx`:
- Provider must be selected [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:567-570]().
- Model name must be non-empty [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:572-575]().
- Model name must not already exist for that provider [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:577-580]().

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:562-587]()

### Model Selection Validation

Model dropdowns validate that selected models meet feature requirements using the `WarningBox` component.

```mermaid
graph TB
    Feature["Feature Selection"]
    ModelOptions["Available Models"]
    Filter["modelFilterOfFeatureName"]
    FilterLogic["Feature Filter Logic"]
    Empty["Empty State"]
    WarningBox["WarningBox Component"]
    ValidOptions["Valid Options"]
    Dropdown["Model Dropdown"]
    
    Feature --> Filter
    ModelOptions --> Filter
    Filter --> FilterLogic
    FilterLogic -->|No Models| Empty
    FilterLogic -->|Has Models| ValidOptions
    Empty --> WarningBox
    ValidOptions --> Dropdown
```

Each feature (Chat, Ctrl+K, Autocomplete) can define a `filter` function and `emptyMessage` in the `modelFilterOfFeatureName` mapping [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/ModelDropdown.tsx:50-73](). For example, Autocomplete requires FIM (Fill-In-Middle) support.

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/ModelDropdown.tsx:75-99](), [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/ModelDropdown.tsx:50-73]()

---

## User Feedback Mechanisms

### Loading, Success, and Error States

Void provides immediate visual feedback for user actions through loading states and success animations.

**Refresh Model Button States:**
The `RefreshModelButton` component demonstrates the complete state cycle:
- `'idle'`: `RefreshCw` icon [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:81-81]().
- `'refreshing'`: `Loader2` (spinning) [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:79-79]().
- `'finished'`: `Check` (green) [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:83-83]().
- `'error'`: `X` (red) [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:85-85]().

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:48-96]()

### AnimatedCheckmarkButton

Provides visual feedback for successful actions with an SVG checkmark animation. It uses `strokeDashoffset` to create a drawing effect over 500ms [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:125-144]().

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:115-158]()

---

## Confirmation Patterns

For destructive or irreversible actions, Void uses confirmation patterns to prevent accidental operations.

### ConfirmButton Component

A two-click confirmation pattern:
1. **First click**: Sets `confirm` state to true, changes button text to "Confirm..." [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:189-192]().
2. **Click outside**: A listener resets `confirm` to false [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:180-184]().
3. **Second click**: Executes the `onConfirm()` callback [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:188-188]().

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:172-199]()

---

## Modal Dialog Patterns

### Modal Click Handling

The `SimpleModelSettingsDialog` uses a `mouseDownInsideModal` ref to track where the mouse down event originated [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:219-219](). If a user starts a drag inside the modal but releases outside, the modal remains open, preventing accidental closure [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:222-233]().

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:208-369]()

---

## Input Component Error Handling

### VoidSimpleInputBox Pattern

This component uses refs to maintain cursor position during validation to prevent the cursor from jumping to the end of the line when state updates [src/vs/workbench/contrib/void/browser/react/src/util/inputs.tsx:908-924]().

```mermaid
graph TB
    Input["User Types"]
    OnChange["onChange Handler"]
    OnChangeValue["onChangeValue(newValue)"]
    ParentValidation["Parent Component<br/>Validates"]
    StateUpdate["Parent State Update"]
    Effect["useEffect on value prop"]
    InputRef["inputRef.current"]
    StoreCursor["Store selectionStart/End"]
    UpdateValue["Update input.value"]
    RestoreCursor["Restore selection"]
    
    Input --> OnChange
    OnChange --> OnChangeValue
    OnChangeValue --> ParentValidation
    ParentValidation --> StateUpdate
    StateUpdate --> Effect
    Effect --> InputRef
    InputRef --> StoreCursor
    StoreCursor --> UpdateValue
    UpdateValue --> RestoreCursor
```

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/util/inputs.tsx:881-934]()

---

## MCP Server Status Display

MCP servers show real-time status with visual indicators in the settings UI.

### Status Indicator System

```mermaid
graph LR
    ServerStatus["server.status"]
    Success["Green Dot<br/>'success'"]
    Error["Red Dot<br/>'error'"]
    Loading["Yellow Dot<br/>'loading'"]
    Offline["Gray Dot<br/>'offline'"]
    
    ServerStatus --> Success
    ServerStatus --> Error
    ServerStatus --> Loading
    ServerStatus --> Offline
```

The status is derived from the `IMCPServiceState` [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:1007-1007](). If a server has an error, the error message is displayed directly below the server entry [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:993-995]().

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:925-1030]()

---

## Styling Conventions

Error-related UI elements follow consistent styling patterns defined in Tailwind config and CSS variables.

| Pattern | Classes / Variables | Usage |
|---------|---------|-------|
| **Error Text** | `text-red-500` | Inline error messages [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:279]() |
| **Warning** | `bg-void-warning` | `WarningBox` background [src/vs/workbench/contrib/void/browser/react/src/styles.css:93]() |
| **Success** | `stroke-green-500` | `AnimatedCheckmarkButton` [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:142]() |
| **Disabled** | `opacity-50 cursor-not-allowed` | Disabled buttons/inputs [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:562]() |

**Sources:** [src/vs/workbench/contrib/void/browser/react/src/styles.css:1-101](), [src/vs/workbench/contrib/void/browser/react/tailwind.config.js:1-199](), [src/vs/workbench/contrib/void/browser/react/src/void-settings-tsx/Settings.tsx:115-158]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.configurations/configuration.dsc.yaml](.configurations/configuration.dsc.yaml)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.eslint-plugin-local/code-declare-service-brand.ts](.eslint-plugin-local/code-declare-service-brand.ts)
- [.eslint-plugin-local/code-layering.ts](.eslint-plugin-local/code-layering.ts)
- [.voidrules](.voidrules)

</details>



This glossary defines codebase-specific terms, jargon, and architectural concepts used within the Void project. As Void is a fork of VS Code, it inherits much of the VS Code terminology while introducing specific abstractions for LLM integration.

## Core Architectural Concepts

### Contrib Layer
In VS Code architecture, "contrib" (short for contribution) refers to the modular parts of the workbench that add specific functionality. Void's primary logic is encapsulated within the `void` contribution.
*   **Location**: `src/vs/workbench/contrib/void` [[.voidrules:3-3]()]
*   **Constraint**: Developers are generally restricted from modifying files outside of this directory to maintain a clean separation from the upstream VS Code core [[.voidrules:12-12]()]

### Layering
A strict architectural pattern enforced by ESLint rules to prevent circular dependencies and ensure that high-level UI components do not directly depend on low-level system services without going through the appropriate channels.
*   **Implementation**: Enforced via `code-layering.ts` [[.eslint-plugin-local/code-layering.ts:8-19]()]
*   **Structure**: Common layers include `common` (platform-agnostic), `browser` (UI/DOM), `node` (OS access), and `electron-main` (main process).

### Service Brand
A TypeScript pattern used for Dependency Injection (DI) in VS Code. It uses a unique property `_serviceBrand` to identify service interfaces at runtime.
*   **Convention**: In Void, these are declared as `undefined` to satisfy the type system without overhead [[.eslint-plugin-local/code-declare-service-brand.ts:17-25]()]

## Data & Naming Conventions

### bOfA Mapping
A project-specific naming convention for maps or lookup tables. If a variable maps from Type A to Type B, it must be named `bOfA`.
*   **Example**: A map from `toolId` to `toolName` would be named `toolNameOfToolId` [[.voidrules:14-14]()]

### Service Decoration
The mechanism by which services are injected into classes. Services are identified by a decorator created via `createDecorator`.
*   **Usage**: Functions or classes request services by using the decorator as a parameter type in the constructor.

## Process Model

Void operates across multiple processes, inheriting the VS Code multi-process architecture.

| Process | Responsibility |
| :--- | :--- |
| **Main Process** | Manages window lifecycle, file system access, and native OS integrations. |
| **Renderer Process** | Handles the UI (React/VS Code Workbench) and user interactions. |
| **Shared Process** | Background tasks like extension hosting and heavy LLM processing. |

### Process Interaction Diagram
The following diagram illustrates how the Void-specific logic bridges the Renderer and Main processes via IPC (Inter-Process Communication).

"Void Process Interaction"
```mermaid
graph TD
    subgraph "Renderer Process (UI)"
        ["SidebarChat.tsx"] -- "calls" --> ["IChatThreadService"]
        ["IChatThreadService"] -- "triggers" --> ["ISendLLMMessageService"]
    end

    subgraph "IPC Bridge"
        ["ISendLLMMessageService"] -- "invoke" --> ["LLMChannel"]
    end

    subgraph "Main Process"
        ["LLMChannel"] -- "routes to" --> ["LLMMainService"]
        ["LLMMainService"] -- "executes" --> ["ProviderImplementation"]
    end

    ["ProviderImplementation"] -- "HTTP Request" --> ["External LLM API"]
```
Sources: [[.voidrules:3-6]()]

## Development Environment Jargon

### DevContainer
A pre-configured Docker environment that includes all necessary dependencies (Node.js, Python, Rust, etc.) to build and run Void.
*   **VNC Access**: The DevContainer forwards ports `6080` (noVNC) and `5901` (TCP) to allow viewing the Void UI inside a headless container [[.devcontainer/devcontainer.json:39-48]()]
*   **Memory Requirement**: Requires a minimum of 9GB of RAM [[.devcontainer/devcontainer.json:50-52]()]

### WinGet DSC
Desired State Configuration files used to automate the setup of Windows development environments.
*   **Dependencies**: Includes Git, Node.js 20, Python 3.10, and Visual Studio 2022 Build Tools [[.configurations/configuration.dsc.yaml:10-35]()]

## System Mapping: Natural Language to Code

This table maps common domain concepts to their implementation identifiers in the codebase.

| Concept | Code Entity / File Path | Description |
| :--- | :--- | :--- |
| **Chat State** | `IChatThreadService` | Manages the lifecycle of conversation threads. |
| **LLM Dispatch** | `sendLLMMessage` | The central entry point for sending prompts to AI providers. |
| **Code Editing** | `IEditCodeService` | Handles the application of LLM-generated diffs to the editor. |
| **Settings** | `VoidSettingsService` | Manages provider keys, model selection, and user preferences. |
| **Layering Rules** | `code-layering.ts` | ESLint rule preventing architectural violations [[.eslint-plugin-local/code-layering.ts:15-19]()] |

### Code Entity Relationship Diagram
This diagram shows how the core Void services relate to the VS Code workbench structure.

"Void Core Service Relationships"
```mermaid
classDiagram
    class "IWorkbenchContribution" {
        <<interface>>
    }
    class "VoidWorkbenchContribution" {
        +registerActions()
        +initServices()
    }
    class "IChatThreadService" {
        +threads: IChatThread[]
        +sendMessage(threadId)
    }
    class "IEditCodeService" {
        +applyDiff(edits)
        +streamChanges()
    }
    class "ISendLLMMessageService" {
        +send(payload)
    }

    "IWorkbenchContribution" <|-- "VoidWorkbenchContribution"
    "VoidWorkbenchContribution" ..> "IChatThreadService" : "initializes"
    "IChatThreadService" --> "ISendLLMMessageService" : "uses"
    "IEditCodeService" --> "ISendLLMMessageService" : "uses"
```
Sources: [[.voidrules:3-6]()]

## Tools and Utilities

*   **TSUP**: Used for bundling the React-based UI components into the VS Code workbench.
*   **Tailwind (Scoped)**: Void uses Tailwind for styling UI components, but it is scoped to prevent CSS leakage into the rest of the VS Code UI.
*   **Local ESLint Plugins**: Custom rules like `code-layering` and `code-declare-service-brand` ensure the fork remains maintainable and consistent with VS Code's internal standards [[.eslint-plugin-local/code-declare-service-brand.ts:8-15](), [.eslint-plugin-local/code-layering.ts:15-20]()].