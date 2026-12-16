<!-- source: DeepWiki mcp.deepwiki.com · repo web-infra-dev/midscene · page 5 Platform Integrations · fetched 2026-11-13 -->

# Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/platforms/android.mdx](apps/site/docs/en/platforms/android.mdx)
- [apps/site/docs/en/platforms/desktop.mdx](apps/site/docs/en/platforms/desktop.mdx)
- [apps/site/docs/en/platforms/harmonyos.mdx](apps/site/docs/en/platforms/harmonyos.mdx)
- [apps/site/docs/en/platforms/ios.mdx](apps/site/docs/en/platforms/ios.mdx)
- [apps/site/docs/zh/platforms/android.mdx](apps/site/docs/zh/platforms/android.mdx)
- [apps/site/docs/zh/platforms/desktop.mdx](apps/site/docs/zh/platforms/desktop.mdx)
- [apps/site/docs/zh/platforms/harmonyos.mdx](apps/site/docs/zh/platforms/harmonyos.mdx)
- [apps/site/docs/zh/platforms/ios.mdx](apps/site/docs/zh/platforms/ios.mdx)
- [packages/web-integration/src/playwright/index.ts](packages/web-integration/src/playwright/index.ts)
- [packages/web-integration/src/playwright/page.ts](packages/web-integration/src/playwright/page.ts)
- [packages/web-integration/src/puppeteer/index.ts](packages/web-integration/src/puppeteer/index.ts)
- [packages/web-integration/src/puppeteer/page.ts](packages/web-integration/src/puppeteer/page.ts)
- [packages/web-integration/src/web-element.ts](packages/web-integration/src/web-element.ts)

</details>



## Purpose and Scope

This document explains how Midscene provides a unified automation interface across multiple platforms through the `AbstractInterface` abstraction. This abstraction is defined in `@midscene/core/device` and enables AI-driven UI automation to work consistently across web browsers, mobile devices, and desktop computers.

Midscene uses a vision-first approach, meaning the AI interprets the UI primarily through screenshots, but platform-specific drivers are required to execute the actions (like clicking or typing) and retrieve the visual state.

**Detailed Platform Implementations:**
- **[Web Browser Automation](#5.1)**: Support for Puppeteer and Playwright via the `Page` class. It includes specific optimizations for network idle detection and element caching.
- **[Android Device Automation](#5.2)**: Integration with ADB and `scrcpy` for optimized screenshot capture and `yadb` for reliable text input.
- **[iOS Device Automation](#5.3)**: Integration with `WebDriverAgent` and `WDAManager` to control physical and simulated iOS devices.
- **[Chrome Extension and Bridge Mode](#5.4)**: Proxy-based interaction using CDP (Chrome DevTools Protocol) and Socket.IO for remote automation and interactive debugging.
- **[Desktop Computer Automation](#5.5)**: OS-level control using `libnut` for input and native screenshot utilities for macOS, Windows, and Linux.
- **[HarmonyOS Device Automation](#5.6)**: Support for HarmonyOS devices via HDC (HarmonyOS Device Connector).

## Unified Interface Architecture

All platform implementations implement the `AbstractInterface` contract [packages/web-integration/src/puppeteer/base-page.ts:199-200](). This abstraction enables the AI Agent layer to interact with any platform using a standardized set of primitives.

### AbstractInterface Contract

The `AbstractInterface` defines the mandatory capabilities a platform must provide to support Midscene's AI Agent:

| Method | Description |
| :--- | :--- |
| `screenshotBase64()` | Captures the current UI state as a base64 image [packages/web-integration/src/puppeteer/base-page.ts:257-257]() |
| `size()` | Returns the logical dimensions (width/height) of the UI [packages/web-integration/src/puppeteer/base-page.ts:251-251]() |
| `actionSpace()` | Returns an array of `DeviceAction` objects supported by the platform [packages/web-integration/src/web-element.ts:6-9]() |
| `describe()` | (Optional) Provides context about the current page/device for the AI [packages/core/src/agent/utils.ts:97-97]() |

**Diagram: Platform Implementation Class Hierarchy**

```mermaid
classDiagram
    class "AbstractInterface" {
        <<interface>>
        +interfaceType string
        +screenshotBase64() Promise~string~
        +size() Promise~Size~
        +actionSpace() DeviceAction[]
        +destroy?() Promise~void~
        +describe?() string
    }

    class "WebPage" {
        +interfaceType "puppeteer" | "playwright"
        +underlyingPage InterfaceType
        +actionSpace() DeviceAction[]
    }

    class "ChromeExtensionProxyPage" {
        +interfaceType "chrome-extension-proxy"
        +activeTabId number
        +actionSpace() DeviceAction[]
    }

    class "AndroidDevice" {
        +interfaceType "android"
        +connect() Promise~void~
    }

    class "IOSDevice" {
        +interfaceType "ios"
        +wdaHost string
    }

    class "HarmonyDevice" {
        +interfaceType "harmony"
        +deviceId string
    }

    class "ComputerDevice" {
        +interfaceType "computer"
        +platform string
    }

    "AbstractInterface" <|.. "WebPage"
    "AbstractInterface" <|.. "ChromeExtensionProxyPage"
    "AbstractInterface" <|.. "AndroidDevice"
    "AbstractInterface" <|.. "IOSDevice"
    "AbstractInterface" <|.. "HarmonyDevice"
    "AbstractInterface" <|.. "ComputerDevice"
```

**Sources:**
[packages/web-integration/src/puppeteer/base-page.ts:196-200](), [packages/web-integration/src/chrome-extension/page.ts:157-158](), [packages/core/src/agent/utils.ts:85-87](), [packages/web-integration/src/web-element.ts:6-9]()

## Device Action System

Actions are defined using a schema-based system via `defineAction`. Each platform implements the `actionSpace()` method to return its supported actions, which are then used by the AI Agent to perform UI operations [packages/web-integration/src/web-element.ts:6-9]().

### Action Execution Flow

The following diagram bridges the "Natural Language Space" (user intent) to the "Code Entity Space" (platform execution).

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        UserIntent["'Search for Headphones'"]
    end

    subgraph "AI Agent Space"
        Agent["Agent.aiAct()"]
        Planner["TaskBuilder.plan()"]
    end

    subgraph "Code Entity Space"
        ActionDef["defineAction({ name: 'type', ... })"]
        WebPageAction["commonWebActionsForWebPage()"]
        PlatformExec["Page.keyboard.type()"]
        AndroidExec["AndroidDevice.type()"]
        IOSEexec["IOSDevice.type()"]
        ComputerExec["ComputerDevice.type()"]
        HarmonyExec["HarmonyDevice.type()"]
    end

    UserIntent --> Agent
    Agent --> Planner
    Planner -- "Selects Action" --> ActionDef
    WebPageAction -- "Registers" --> ActionDef
    ActionDef -- "Calls Implementation" --> PlatformExec
    ActionDef -- "Calls Implementation" --> AndroidExec
    ActionDef -- "Calls Implementation" --> IOSEexec
    ActionDef -- "Calls Implementation" --> ComputerExec
    ActionDef -- "Calls Implementation" --> HarmonyExec
```

**Sources:**
[packages/web-integration/src/web-element.ts:6-9](), [packages/web-integration/src/puppeteer/base-page.ts:48-49](), [packages/web-integration/src/web-element.ts:117]()

### Common Actions Across Platforms

Midscene provides several "primitive" action categories that platforms implement:

- **Pointer Actions**: `click`, `move`, `drag`, `wheel` [packages/web-integration/src/web-element.ts:117]().
- **Keyboard Actions**: `type`, `press` [packages/web-integration/src/web-element.ts:117]().
- **Web Specific**: `navigate`, `scroll` [packages/web-integration/src/web-element.ts:15-21]().

## Coordinate and Image Handling

A critical role of the platform integration is ensuring that AI-generated coordinates (usually based on a shrunk screenshot) are correctly mapped back to the physical device or logical browser coordinates.

The `commonContextParser` utility handles this transformation:
1. It retrieves the logical size via `interfaceInstance.size()` [packages/core/src/agent/utils.ts:108-109]().
2. It captures a screenshot and calculates the **Device Pixel Ratio (DPR)** by comparing physical image width to logical width [packages/core/src/agent/utils.ts:176-176]().
3. It calculates a `shrunkShotToLogicalRatio` to allow the AI to work on smaller, token-efficient images while maintaining click accuracy [packages/core/src/agent/utils.ts:180-182]().

### Coordinate Transformation Mapping

```mermaid
graph LR
    subgraph "Vision Space (AI)"
        BBox["BBox {x, y, w, h}"]
    end
    
    subgraph "Logic Space (Midscene Core)"
        Ratio["shrunkShotToLogicalRatio"]
        Point["Point {x, y}"]
    end
    
    subgraph "Platform Space (Device)"
        Puppeteer["page.mouse.click(x, y)"]
        Playwright["page.mouse.click(x, y)"]
        ADB["adb shell input tap x y"]
        WDA["WDA.tap(x, y)"]
        Libnut["libnut.mouseClick(x, y)"]
        HDC["hdc shell input tap x y"]
    end
    
    BBox --> Ratio
    Ratio --> Point
    Point --> Puppeteer
    Point --> Playwright
    Point --> ADB
    Point --> WDA
    Point --> Libnut
    Point --> HDC
```

**Sources:**
[packages/core/src/agent/utils.ts:180-204](), [packages/web-integration/src/web-element.ts:117]()

## Platform Specifics Overview

### Web Browser Automation
The web integration supports both Puppeteer and Playwright through a shared `BasePage` class [packages/web-integration/src/puppeteer/base-page.ts:196-199](). It includes sophisticated handling for `CDP.screencastFrame` to support live MJPEG streams [packages/web-integration/src/puppeteer/base-page.ts:85-98]().
For details, see [Web Browser Automation](#5.1).

**Sources:**
[packages/web-integration/src/puppeteer/base-page.ts:196-199](), [packages/web-integration/src/puppeteer/base-page.ts:85-98]()

### Android Device Automation
Android automation relies on `AndroidDevice` and ADB for shell-level control [apps/site/docs/en/platforms/android.mdx:7-9](). It uses `scrcpy` for optimized screenshot capture and `yadb` for reliable text input, addressing common issues like text clearing or input method rewriting [apps/site/docs/en/platforms/android.mdx:208-217]().
For details, see [Android Device Automation](#5.2).

**Sources:**
[apps/site/docs/en/platforms/android.mdx:7-9](), [apps/site/docs/en/platforms/android.mdx:208-217]()

### iOS Device Automation
iOS automation uses `IOSDevice` and integrates with `WebDriverAgent` (WDA) to expose a W3C-compatible automation API [apps/site/docs/en/platforms/ios.mdx:8-10](). This allows control over physical and simulated iOS devices.
For details, see [iOS Device Automation](#5.3).

**Sources:**
[apps/site/docs/en/platforms/ios.mdx:8-10]()

### Chrome Extension and Bridge Mode
The `ChromeExtensionProxyPage` allows Midscene to control a browser tab from within an extension context [packages/web-integration/src/chrome-extension/page.ts:157-158](). It leverages CDP commands for low-level input (e.g., `CdpKeyboard`) and supports a "Water Flow" animation to visually indicate AI actions [packages/web-integration/src/chrome-extension/page.ts:40-45]().
For details, see [Chrome Extension and Bridge Mode](#5.4).

**Sources:**
[packages/web-integration/src/chrome-extension/page.ts:157-158](), [packages/web-integration/src/chrome-extension/page.ts:40-45]()

### Desktop Computer Automation
Desktop automation is handled by `ComputerDevice` and uses `libnut` for native keyboard and mouse control across Windows, macOS, and Linux [apps/site/docs/en/platforms/desktop.mdx:7-9](). It supports multi-display setups and can also control remote Windows desktops via RDP [apps/site/docs/en/platforms/desktop.mdx:146-147]().
For details, see [Desktop Computer Automation](#5.5).

**Sources:**
[apps/site/docs/en/platforms/desktop.mdx:7-9](), [apps/site/docs/en/platforms/desktop.mdx:146-147]()

### HarmonyOS Device Automation
HarmonyOS automation is supported through `HarmonyDevice` and integrates with the HarmonyOS Device Connector (HDC) to automate apps and system interfaces on HarmonyOS NEXT devices [apps/site/docs/en/platforms/harmonyos.mdx:7-9]().
For details, see [HarmonyOS Device Automation](#5.6).

**Sources:**
[apps/site/docs/en/platforms/harmonyos.mdx:7-9]()

---

