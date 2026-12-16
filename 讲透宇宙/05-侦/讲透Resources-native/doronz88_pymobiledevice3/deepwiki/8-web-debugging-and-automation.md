<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/pymobiledevice3 · page 8 Web Debugging and Automation · fetched 2026-11-16 -->

# Web Debugging and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/webinspector.py](pymobiledevice3/cli/webinspector.py)
- [pymobiledevice3/services/webinspector.py](pymobiledevice3/services/webinspector.py)
- [tests/services/test_webinspector.py](tests/services/test_webinspector.py)

</details>



This document provides a high-level overview of `pymobiledevice3`'s web debugging and automation capabilities, enabling interaction with Safari and WebViews running on iOS devices. These features allow developers to inspect web pages, execute JavaScript remotely, automate browser actions, and bridge to Chrome DevTools.

**Scope**: This is a parent page covering the overarching architecture of Safari and WebView inspection. For deep technical details, refer to the respective child pages:
- [WebInspector Service Architecture](#8.1)
- [Inspector Session and Protocol](#8.2)
- [JavaScript Shells and Evaluation](#8.3)
- [WebDriver and Automation API](#8.4)
- [Chrome DevTools Protocol (CDP) Server](#8.5)

---

## Prerequisites and Device Configuration

Web debugging and automation features require specific device settings to be enabled depending on the iOS version. Without these flags enabled on the device, connections will raise exceptions such as `WebInspectorNotEnabledError` or `RemoteAutomationNotEnabledError` [pymobiledevice3/cli/webinspector.py:31-38]().

| Feature | iOS Version | Settings Path |
|---------|-------------|---------------|
| Web Inspector | iOS < 18 | Settings → Safari → Advanced → Web Inspector |
| Web Inspector | iOS ≥ 18 | Settings → Apps → Safari → Advanced → Web Inspector |
| Remote Automation | iOS < 18 | Settings → Safari → Advanced → Remote Automation |
| Remote Automation | iOS ≥ 18 | Settings → Apps → Safari → Advanced → Remote Automation |

Sources: [pymobiledevice3/cli/webinspector.py:31-38](), [pymobiledevice3/cli/webinspector.py:162-169]()

---

## High-Level Architecture

The web debugging subsystem bridges client-side tooling (`WebDriver`, interactive REPL shells, CDP servers) with the device daemon `webinspectord` via the `com.apple.webinspector` lockdown service [pymobiledevice3/services/webinspector.py:18-25]().

Title: Web Debugging High-Level Architecture
```mermaid
graph TB
    subgraph "Client Entity Space"
        CLI["InjectingTyper cli<br/>[pymobiledevice3/cli/webinspector.py]"]
        WDriver["WebDriver<br/>[pymobiledevice3/services/web_protocol/driver.py]"]
        CDP["CDP Server<br/>[pymobiledevice3/services/web_protocol/cdp_server.py]"]
    end

    subgraph "Session Entity Space"
        AutoSession["AutomationSession<br/>[automation_session.py]"]
        InspSession["InspectorSession<br/>[inspector_session.py]"]
    end

    subgraph "Service Entity Space"
        Service["WebinspectorService<br/>[pymobiledevice3/services/webinspector.py]"]
    end

    subgraph "Device Daemon"
        Daemon["webinspectord"]
    end

    CLI --> Service
    CLI --> WDriver
    CLI --> CDP
    WDriver --> AutoSession
    CDP --> InspSession
    AutoSession --> Service
    InspSession --> Service
    Service --> Daemon
```

Sources: [pymobiledevice3/cli/webinspector.py:162-169](), [pymobiledevice3/services/webinspector.py:18-25](), [pymobiledevice3/services/web_protocol/driver.py:43-45](), [pymobiledevice3/services/web_protocol/inspector_session.py:44-44]()

---

## Target Resolution and Data Flow

Applications and inspectable web pages or JavaScript contexts are discovered dynamically by querying `webinspectord`. The service parses raw dictionaries into strongly typed `Application` and `Page` data structures [pymobiledevice3/services/webinspector.py:71-118]().

Title: WebInspector Target Resolution Flow
```mermaid
sequenceDiagram
    participant CLI as "InjectingTyper cli<br/>[pymobiledevice3/cli/webinspector.py]"
    participant Service as "WebinspectorService<br/>[pymobiledevice3/services/webinspector.py]"
    participant Page as "Page<br/>[pymobiledevice3/services/webinspector.py]"
    participant Daemon as "webinspectord"

    CLI->>Service: "get_open_pages()"
    Service->>Daemon: "_rpc_reportCurrentState"
    Daemon-->>Service: "Application and Page Dictionaries"
    Service->>Page: "Page.from_page_dictionary()"
    Page-->>Service: "Parsed Page Objects"
    Service-->>CLI: "Open Applications and Pages"
```

Sources: [pymobiledevice3/cli/webinspector.py:162-169](), [pymobiledevice3/services/webinspector.py:71-118]()

---

## 8.1. WebInspector Service Architecture

The core communication layer relies on `WebinspectorService`, which manages connection initialization, the background receiving-task multiplexer, WIR (Web Inspector Remote) selectors and arguments, session management, and application/page discovery [pymobiledevice3/services/webinspector.py:18-25](). 

For details, see [WebInspector Service Architecture](#8.1).

Sources: [pymobiledevice3/services/webinspector.py:18-25]()

---

## 8.2. Inspector Session and Protocol

The `InspectorSession` class provides a direct interface to target domains, handling message ID correlation, asynchronous event loops, and expression execution via runtime evaluation [pymobiledevice3/services/web_protocol/inspector_session.py:44-44]().

For details, see [Inspector Session and Protocol](#8.2).

Sources: [pymobiledevice3/services/web_protocol/inspector_session.py:44-44]()

---

## 8.3. JavaScript Shells and Evaluation

Interactive evaluation is supported through dedicated shells (`InspectorJsShell` and `AutomationJsShell`), which utilize object property descriptors, handle `InspectorEvaluateError`, and provide prompt completion for REPL workflows [pymobiledevice3/cli/webinspector.py:31-46]().

For details, see [JavaScript Shells and Evaluation](#8.3).

Sources: [pymobiledevice3/cli/webinspector.py:31-46]()

---

## 8.4. WebDriver and Automation API

For full browser automation, `pymobiledevice3` provides a Selenium-compatible WebDriver API (`WebDriver`, `By`, `Cookie`) backed by `AutomationSession` and WebDriverAgent integration [pymobiledevice3/services/web_protocol/driver.py:43-45]().

For details, see [WebDriver and Automation API](#8.4).

Sources: [pymobiledevice3/services/web_protocol/driver.py:43-45]()

---

## 8.5. Chrome DevTools Protocol (CDP) Server

The CDP server (`cdp_server`, `ProtocolTrace`) bridges iOS web inspection directly to standard Chromium debugging tools (such as `chrome://inspect`), exposing a local websocket interface [pymobiledevice3/services/web_protocol/cdp_server.py:41-45]().

For details, see [Chrome DevTools Protocol (CDP) Server](#8.5).

Sources: [pymobiledevice3/services/web_protocol/cdp_server.py:41-45]()

---

