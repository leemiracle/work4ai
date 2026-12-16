<!-- source: DeepWiki mcp.deepwiki.com · repo chatboxai/chatbox · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/renderer/analytics/jk-events.ts](src/renderer/analytics/jk-events.ts)
- [src/renderer/analytics/jk.ts](src/renderer/analytics/jk.ts)
- [src/renderer/components/Disclaimer.tsx](src/renderer/components/Disclaimer.tsx)
- [src/renderer/components/session/TaskSessionList.tsx](src/renderer/components/session/TaskSessionList.tsx)
- [src/renderer/hooks/useBlob.ts](src/renderer/hooks/useBlob.ts)
- [src/renderer/hooks/useOAuthProviders.ts](src/renderer/hooks/useOAuthProviders.ts)
- [src/renderer/hooks/useSaveBlob.ts](src/renderer/hooks/useSaveBlob.ts)
- [src/renderer/routes/guide/index.tsx](src/renderer/routes/guide/index.tsx)
- [src/renderer/routes/task/$taskId.tsx](src/renderer/routes/task/$taskId.tsx)
- [src/renderer/stores/onboardingStore.ts](src/renderer/stores/onboardingStore.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This guide walks you through installing Chatbox, configuring your first AI provider, and creating your first conversation. Chatbox is a cross-platform desktop and mobile application that provides a unified interface for multiple AI model providers including OpenAI, Claude, Gemini, and local models.

By the end of this guide, you will have Chatbox installed and configured to start chatting with AI models. For detailed architecture information, see [Application Architecture](#3). For advanced provider configuration, see [AI Model Integration](#4).

## Installation

Chatbox is available for Windows, macOS, Linux, iOS, Android, and as a web application. Choose the installation method that matches your platform.

### Desktop Installation

**Download Locations**

| Platform | Download URL | Package Format |
|----------|--------------|----------------|
| Windows | https://chatboxai.app/?c=download-windows | `Setup.exe` installer |
| macOS (Intel) | https://chatboxai.app/?c=download-mac-intel | `.dmg` disk image |
| macOS (Apple Silicon) | https://chatboxai.app/?c=download-mac-aarch | `.dmg` disk image |
| Linux | https://chatboxai.app/?c=download-linux | `AppImage` executable |

**Minimum System Requirements**

| Platform | Minimum Version | Architecture |
|----------|----------------|--------------|
| Windows | Windows 10 | x64 |
| macOS | macOS 11 (Big Sur) | Intel/Apple Silicon |
| Linux | Ubuntu 20.04+ | x64 |

Sources: [README.md:12-56](), [README.md:81-88]()

### Mobile Installation

**iOS:**
- Install from the App Store: https://apps.apple.com/app/chatbox-ai/id6471368056
- Requires iOS 13.0 or later

**Android:**
- Install from Google Play: https://play.google.com/store/apps/details?id=xyz.chatboxapp.chatbox
- Or download APK directly: https://chatboxai.app/install?download=android_apk

Sources: [README.md:58-70]()

For detailed installation steps and platform-specific troubleshooting, see [Installation](#2.1).

## First Launch Experience

When you first launch Chatbox, the application initializes its local storage and presents you with an empty session list. The application follows a "Local First" principle, ensuring your data remains on your device [README.md:169-170]().

### Startup Process

**Application Bootstrap Sequence**

```mermaid
graph TD
    AppStart["Application Start"]
    MainProcess["Main Process Initialization<br/>package.json:main"]
    StorageInit["Storage Initialization<br/>libsql SQLite Database"]
    SettingsLoad["Load Settings<br/>platform.getStoreValue"]
    WindowCreate["Create Browser Window<br/>electron-vite build"]
    RendererInit["Renderer Process<br/>React Application Mount"]
    StateInit["Onboarding State<br/>onboardingStore.ts"]
    RouterInit["TanStack Router<br/>src/renderer/routes"]
    UIRender["UI Render<br/>Sidebar + Message List"]
    
    AppStart --> MainProcess
    MainProcess --> StorageInit
    MainProcess --> SettingsLoad
    SettingsLoad --> WindowCreate
    WindowCreate --> RendererInit
    RendererInit --> StateInit
    StateInit --> RouterInit
    RouterInit --> UIRender
```

Sources: [package.json:11-14](), [src/renderer/stores/onboardingStore.ts:11-28](), [README.md:169-170]()

## Configuring Your First AI Provider

Before you can start chatting, you need to configure at least one AI provider. Chatbox supports a wide range of providers including OpenAI, Claude, Gemini, and local providers like Ollama [README.md:152-160]().

### Provider Configuration

```mermaid
graph TB
    SettingsUI["Settings Dialog"]
    ProviderSelect["Select Provider<br/>ModelProvider Architecture"]
    
    subgraph "Cloud Providers"
        OpenAI["OpenAI<br/>@ai-sdk/openai"]
        Claude["Claude<br/>@ai-sdk/anthropic"]
        Gemini["Gemini<br/>@ai-sdk/google"]
    end
    
    subgraph "Local Providers"
        Ollama["Ollama<br/>Local API Integration"]
        LMStudio["LM Studio<br/>Local API Integration"]
    end
    
    subgraph "Required Configuration"
        APIKey["API Key<br/>(Cloud only)"]
        APIHost["API Host Override<br/>team-sharing/README.md"]
        ModelSelection["Model Selection"]
    end
    
    SettingsUI --> ProviderSelect
    ProviderSelect --> OpenAI
    ProviderSelect --> Claude
    ProviderSelect --> Gemini
    ProviderSelect --> Ollama
    ProviderSelect --> LMStudio
    
    OpenAI --> APIKey
    Claude --> APIKey
    Gemini --> APIKey
    
    Ollama --> APIHost
    LMStudio --> APIHost
    
    APIKey --> ModelSelection
    APIHost --> ModelSelection
```

**Configuration Storage:**
Settings are persisted to a local database using `libsql` [pnpm-lock.yaml:25-27](). For team environments, Chatbox supports **Team Sharing**, allowing members to share an OpenAI API account via a Docker-based proxy without exposing the API KEY [team-sharing/README.md:5-7]().

Sources: [README.md:153-160](), [team-sharing/README.md:5-7](), [package.json:72-82](), [pnpm-lock.yaml:25-27]()

For a full guide on setting up different providers, see [Basic Configuration](#2.2).

## Creating Your First Conversation

Once you have configured an AI provider, you can create your first conversation session.

### Session Creation Flow

```mermaid
graph LR
    NewSession["Click New Chat Button"]
    SessionCreated["New Session Created<br/>UUID generated"]
    DefaultSettings["Session Settings Applied"]
    MessageInput["Input Box Ready<br/>src/renderer/hooks/useSaveBlob.ts"]
    SendMessage["Press Enter or<br/>Click Send Button"]
    AIResponse["AI Response Streams<br/>Streaming Reply Feature"]
    
    NewSession --> SessionCreated
    SessionCreated --> DefaultSettings
    DefaultSettings --> MessageInput
    MessageInput --> SendMessage
    SendMessage --> AIResponse
```

**Interaction Tips:**
- **Sending**: Press `[Enter]` to send a message [README.md:79]().
- **Streaming**: Responses are provided progressively via the Streaming Reply feature [README.md:181-182]().
- **Privacy**: Your data is stored locally using `storage.setBlob` [src/renderer/hooks/useSaveBlob.ts:7-9]().

Sources: [README.md:181-182](), [src/renderer/hooks/useSaveBlob.ts:4-16]()

For a detailed walkthrough of the interface and message features, see [First Steps Tutorial](#2.3).

## Understanding the Interface

Chatbox provides an ergonomic UI built with Mantine and Material UI [package.json:117-123]():
- **Markdown & LaTeX**: Rich text and mathematical formula rendering [README.md:185]().
- **Code Highlighting**: Syntax highlighting for various programming languages [README.md:185]().
- **Dark Theme**: Night mode for reduced eye strain [README.md:175-176]().
- **Image Generation**: Native support for DALL-E-3 [README.md:162-163]().
- **Disclaimer**: AI-generated content may be inaccurate; verification is advised [src/renderer/components/Disclaimer.tsx:8-10]().

Sources: [README.md:162-186](), [package.json:117-123](), [src/renderer/components/Disclaimer.tsx:8-10]()

## Next Steps

- **[Installation](#2.1)** — Detailed setup for all platforms.
- **[Basic Configuration](#2.2)** — How to manage API keys and model settings.
- **[First Steps Tutorial](#2.3)** — Learn about attachments, context management, and branching threads.
- **[FAQ](#2.4)** — Common questions and troubleshooting for new users.

---

