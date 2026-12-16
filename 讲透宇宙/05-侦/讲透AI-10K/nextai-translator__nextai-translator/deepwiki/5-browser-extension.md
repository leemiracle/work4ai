<!-- source: DeepWiki mcp.deepwiki.com · repo nextai-translator/nextai-translator · page 5 Browser Extension · fetched 2026-11-19 -->

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/common.ts](e2e/common.ts)
- [e2e/fixtures.ts](e2e/fixtures.ts)
- [e2e/hotkey.spec.ts](e2e/hotkey.spec.ts)
- [e2e/index.spec.ts](e2e/index.spec.ts)
- [e2e/test.html](e2e/test.html)
- [playwright.config.ts](playwright.config.ts)
- [src/browser-extension/background/index.ts](src/browser-extension/background/index.ts)
- [src/browser-extension/common.ts](src/browser-extension/common.ts)
- [src/browser-extension/content_script/InnerContainer.tsx](src/browser-extension/content_script/InnerContainer.tsx)
- [src/browser-extension/content_script/TitleBar.tsx](src/browser-extension/content_script/TitleBar.tsx)
- [src/browser-extension/content_script/consts.ts](src/browser-extension/content_script/consts.ts)
- [src/browser-extension/content_script/index.tsx](src/browser-extension/content_script/index.tsx)
- [src/browser-extension/manifest.ts](src/browser-extension/manifest.ts)
- [src/browser-extension/options/index.css](src/browser-extension/options/index.css)
- [src/browser-extension/options/index.html](src/browser-extension/options/index.html)
- [src/browser-extension/options/index.tsx](src/browser-extension/options/index.tsx)
- [src/browser-extension/popup/index.html](src/browser-extension/popup/index.html)
- [src/browser-extension/popup/index.tsx](src/browser-extension/popup/index.tsx)
- [src/common/background/eventnames.ts](src/common/background/eventnames.ts)
- [src/common/background/fetch.spec.ts](src/common/background/fetch.spec.ts)
- [src/common/background/fetch.ts](src/common/background/fetch.ts)
- [src/common/background/services/history.ts](src/common/background/services/history.ts)
- [src/common/components/ErrorFallback.tsx](src/common/components/ErrorFallback.tsx)
- [src/common/components/LogoWithText.tsx](src/common/components/LogoWithText.tsx)
- [src/common/components/icons/LiteLLMIcon.tsx](src/common/components/icons/LiteLLMIcon.tsx)
- [src/common/engines/index.ts](src/common/engines/index.ts)
- [src/common/engines/litellm.spec.ts](src/common/engines/litellm.spec.ts)
- [src/common/engines/litellm.ts](src/common/engines/litellm.ts)
- [src/common/hooks/global.ts](src/common/hooks/global.ts)
- [src/common/hooks/usePromotionNeverDisplay.ts](src/common/hooks/usePromotionNeverDisplay.ts)
- [src/common/hooks/usePromotionShowed.ts](src/common/hooks/usePromotionShowed.ts)
- [src/common/internal-services/db.ts](src/common/internal-services/db.ts)
- [src/common/services/promotion.ts](src/common/services/promotion.ts)
- [src/common/user-event.ts](src/common/user-event.ts)

</details>



## Purpose and Scope

This document describes the browser extension architecture for nextai-translator, supporting Chrome, Firefox, and Safari. It covers the manifest configuration, the service worker background process, content script injection for in-page translation, and E2E testing.

For platform-specific details, see the following child pages:
- [Chrome and Firefox Extensions](#5.1) — Details on the `webextension-polyfill` abstraction, manifest V3 configuration, and the fetch proxy.
- [Safari Extension](#5.2) — Details on the Swift/WKWebView bridge for macOS and iOS.
- [Clip Extensions (PopClip and SnipDo)](#5.3) — Integrations for desktop clipboard managers.

---

## Architecture Overview

The extension utilizes a shared React/TypeScript frontend that is bundled into different targets. The core logic is split between a **Background Service Worker** (handling network requests and storage) and **Content Scripts** (handling UI injection and DOM interactions).

### Component Interaction

```mermaid
graph TD
    subgraph "Browser Extension Components"
        ContentScript["Content Script<br/>(index.tsx)"]
        Background["Background Service Worker<br/>(background/index.ts)"]
        Popup["Popup UI<br/>(popup/index.tsx)"]
        Options["Options Page<br/>(options/index.tsx)"]
    end

    subgraph "Core Logic"
        Translator["Translator Component"]
        Settings["Settings System"]
        FetchProxy["backgroundFetch Proxy"]
    end

    ContentScript -->|"Message Passing"| Background
    Popup -->|"Message Passing"| Background
    Options -->|"Storage API"| Background
    
    ContentScript --> Translator
    Popup --> Translator
    Options --> Settings
    
    Translator --> FetchProxy
    FetchProxy -->|"Runtime.connect"| Background
```

**Sources:** [src/browser-extension/manifest.ts:29-40](), [src/browser-extension/background/index.ts:104-122](), [src/common/background/fetch.ts:49-54]()

---

## Background Service Worker

The background script acts as a central hub for the extension. It manages context menus, listens for global commands (hotkeys), and provides a proxy for streaming network requests to bypass CORS limitations in content scripts.

### Fetch Proxy System

Because content scripts are restricted by the Same-Origin Policy, the extension uses a `backgroundFetch` utility [src/common/background/fetch.ts:32-119]() that communicates with the service worker via `browser.runtime.connect` [src/browser-extension/background/index.ts:104-122](). This allows streaming responses from AI providers to be piped back to the UI.

### Event Handling

The service worker listens for specific `BackgroundEventNames` [src/common/background/eventnames.ts:1-10]() to perform internal service calls:
- **Vocabulary/History**: Calls `vocabularyInternalService` or `historyInternalService` [src/browser-extension/background/index.ts:139-144]().
- **Storage**: Proxies `getItem` and `setItem` calls to `browser.storage.local` [src/browser-extension/background/index.ts:145-155]().
- **Commands**: Handles the `open-popup` command to create a new extension window [src/browser-extension/background/index.ts:166-175]().

**Sources:** [src/browser-extension/background/index.ts:35-102](), [src/common/background/fetch.ts:32-119](), [src/browser-extension/background/index.ts:137-164]()

---

## Content Script Injection

The content script is injected into every page [src/browser-extension/manifest.ts:29-36](). It is responsible for detecting text selection and rendering the translation interface within a Shadow DOM to prevent style leakage from the host website.

### UI Components

- **Popup Thumb**: A small icon that appears near the text selection [src/browser-extension/content_script/index.tsx:145-186]().
- **Popup Card**: The main translation interface, wrapped in an `InnerContainer` [src/browser-extension/content_script/InnerContainer.tsx:41-124]() which handles positioning and draggability using `@floating-ui/dom`.
- **TitleBar**: Provides controls for pinning the window and closing it [src/browser-extension/content_script/TitleBar.tsx:1-50]().

### DOM Isolation

The script uses `getContainer()` to create a host element and attaches a `shadowRoot` [src/browser-extension/content_script/index.tsx:69-83](). Styles are injected via `Styletron` and `JssProvider` to ensure the UI remains consistent regardless of the parent page's CSS [src/browser-extension/content_script/index.tsx:102-120]().

**Sources:** [src/browser-extension/content_script/index.tsx:64-85](), [src/browser-extension/content_script/InnerContainer.tsx:52-73](), [src/browser-extension/content_script/index.tsx:114-139]()

---

## Manifest Configuration

The extension manifest defines the permissions and entry points for the browser.

| Field | Purpose |
|-------|---------|
| `manifest_version` | Set to `3` for modern browser standards [src/browser-extension/manifest.ts:6](). |
| `permissions` | Includes `storage`, `contextMenus`, and `webRequest` [src/browser-extension/manifest.ts:42](). |
| `host_permissions` | Grants access to AI provider domains (e.g., `openai.com`, `deepseek.com`) and analytics [src/browser-extension/manifest.ts:54-74](). |
| `commands` | Defines the `open-popup` shortcut (default: `Ctrl+Shift+Y`) [src/browser-extension/manifest.ts:44-52](). |

**Sources:** [src/browser-extension/manifest.ts:1-90]()

---

## E2E Testing with Playwright

The extension is tested using Playwright to ensure hotkeys and UI components function correctly across different web environments.

- **Hotkey Testing**: `e2e/hotkey.spec.ts` verifies that recording a shortcut in the options page [e2e/hotkey.spec.ts:7-18]() correctly triggers the popup card on a test page [e2e/hotkey.spec.ts:20-35]().
- **Fixtures**: Custom fixtures handle the loading of the extension into the browser instance for automated testing [e2e/fixtures.ts:1-32]().

**Sources:** [e2e/hotkey.spec.ts:1-35](), [playwright.config.ts:1-9]()

---

