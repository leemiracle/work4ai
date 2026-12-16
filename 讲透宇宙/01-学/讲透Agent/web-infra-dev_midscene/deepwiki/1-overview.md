<!-- source: DeepWiki mcp.deepwiki.com · repo web-infra-dev/midscene · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/chrome-extension/static/manifest.json](apps/chrome-extension/static/manifest.json)
- [apps/site/agents.md](apps/site/agents.md)
- [apps/site/docs/en/awesome-midscene.md](apps/site/docs/en/awesome-midscene.md)
- [apps/site/docs/en/changelog.mdx](apps/site/docs/en/changelog.mdx)
- [apps/site/docs/en/index.mdx](apps/site/docs/en/index.mdx)
- [apps/site/docs/en/introduction.mdx](apps/site/docs/en/introduction.mdx)
- [apps/site/docs/zh/awesome-midscene.md](apps/site/docs/zh/awesome-midscene.md)
- [apps/site/docs/zh/changelog.mdx](apps/site/docs/zh/changelog.mdx)
- [apps/site/docs/zh/index.mdx](apps/site/docs/zh/index.mdx)
- [apps/site/docs/zh/introduction.mdx](apps/site/docs/zh/introduction.mdx)
- [apps/site/package.json](apps/site/package.json)
- [apps/site/rspress.config.ts](apps/site/rspress.config.ts)
- [apps/site/styles/index.css](apps/site/styles/index.css)
- [apps/site/theme/components/Banner.tsx](apps/site/theme/components/Banner.tsx)
- [apps/site/theme/components/FeatureSections.tsx](apps/site/theme/components/FeatureSections.tsx)
- [apps/site/theme/i18n/enUS.ts](apps/site/theme/i18n/enUS.ts)
- [apps/site/theme/i18n/zhCN.ts](apps/site/theme/i18n/zhCN.ts)
- [apps/site/theme/pages/index.tsx](apps/site/theme/pages/index.tsx)
- [apps/site/theme/tailwind.css](apps/site/theme/tailwind.css)
- [package.json](package.json)
- [packages/android-playground/package.json](packages/android-playground/package.json)
- [packages/android/package.json](packages/android/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/tests/unit-test/process-cache-config.test.ts](packages/cli/tests/unit-test/process-cache-config.test.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/visualizer/package.json](packages/visualizer/package.json)
- [packages/web-integration/package.json](packages/web-integration/package.json)
- [packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts](packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Midscene is an AI-driven UI automation framework that enables developers to control user interfaces across web browsers, mobile devices (Android, iOS, HarmonyOS), and desktop applications using natural language descriptions. The framework employs a vision-first approach for element localization and task planning, reducing the reliance on DOM inspection or platform-specific selectors.

This page provides a high-level introduction to Midscene's architecture, core concepts, and design philosophy.

## Design Philosophy

Midscene's architecture is built on three foundational principles:

1.  **Vision-First Automation**: Element localization and interaction rely primarily on screenshot analysis rather than DOM inspection, enabling the framework to work across any platform that can provide visual feedback [packages/web-integration/package.json:4-10]().
2.  **Multi-Model Orchestration**: Different AI models handle specialized tasks (planning, element location, data extraction) based on intent-based routing managed by `ModelConfigManager` [packages/core/package.json:22-26]().
3.  **Developer Experience**: Comprehensive tooling including visual reports, playgrounds, caching systems, and multiple integration patterns like SDK, YAML, CLI, and MCP [packages/web-integration/package.json:2-10]().

Sources: [packages/web-integration/package.json:2-10](), [packages/core/package.json:3-4](), [README.md:46-55]()

## Monorepo Package Structure

The framework is organized as a monorepo using `pnpm` workspaces and `nx` for task orchestration [package.json:45-59](), [package.json:67-67](). Foundation packages provide platform-agnostic functionality, while platform SDKs implement device-specific automation.

Title: Midscene Monorepo Organization
```mermaid
graph TB
    subgraph "Foundation"
        shared["@midscene/shared<br/>Common utilities, types,<br/>model config, image processing"]
        core["@midscene/core<br/>Agent, AI models,<br/>task execution, reporting"]
    end
    
    subgraph "Platform SDKs"
        web["@midscene/web<br/>Puppeteer, Playwright,<br/>Bridge Mode"]
        android["@midscene/android<br/>ADB, Scrcpy"]
        ios["@midscene/ios<br/>WebDriverAgent"]
        computer["@midscene/computer<br/>libnut, screenshot-desktop"]
        harmony["@midscene/harmony<br/>HDC"]
    end
    
    subgraph "Developer Tools"
        cli["@midscene/cli<br/>Cross-platform orchestrator"]
        visualizer["@midscene/visualizer<br/>Report visualization"]
    end
    
    subgraph "User Interfaces"
        chromeExt["Chrome Extension<br/>Recording & playback"]
        playgrounds["Playgrounds<br/>Interactive testing"]
        studio["Midscene Studio<br/>Electron native app"]
    end
    
    subgraph "MCP Servers"
        mcpWeb["@midscene/web-bridge-mcp"]
        mcpAndroid["@midscene/android-mcp"]
        mcpIOS["@midscene/ios-mcp"]
    end
    
    core --> shared
    web --> core
    android --> core
    ios --> core
    cli --> web
    cli --> android
    cli --> core
    visualizer --> core
```

Sources: [package.json:1-65](), [packages/web-integration/package.json:110-122](), [packages/core/package.json:86-100](), [packages/shared/package.json:92-103](), [packages/android/package.json:44-54](), [packages/cli/package.json:21-33]()

## Core Execution Model

The execution flow begins with natural language input or YAML scripts, which are processed by the `Agent` class [packages/core/package.json:42-46](). The `Agent` coordinates with internal services for planning and execution. All platform-specific operations flow through an interface contract defined by `AbstractInterface` [packages/core/package.json:32-36]().

Title: Core Automation Execution Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        nl["Natural Language Input<br/>aiAct, aiTap, aiQuery"]
        yaml["YAML Scripts<br/>ScriptPlayer"]
    end
    
    subgraph "Code Entity Space: Agent Orchestration"
        agent["Agent<br/>packages/core/src/agent/index.ts"]
        taskExecutor["TaskExecutor<br/>packages/core/src/agent/task-executor.ts<br/>Planning & replanning"]
    end
    
    subgraph "Code Entity Space: AI Service Layer"
        modelMgr["ModelConfigManager<br/>packages/core/src/ai-model/model-config-manager.ts<br/>Intent routing"]
        callAI["callAI<br/>packages/core/src/ai-model/index.ts<br/>OpenAI SDK wrapper"]
        planning["Planning Service<br/>packages/core/src/agent/planning.ts"]
        locate["AiLocateElement<br/>packages/core/src/agent/ai-locate-element.ts<br/>Visual grounding"]
    end
    
    subgraph "Code Entity Space: Device Abstraction"
        abstractInterface["AbstractInterface<br/>packages/core/src/device/abstract-interface.ts"]
        webPage["Page (Puppeteer/Playwright)<br/>packages/web-integration/src/page.ts"]
        androidDevice["AndroidDevice (ADB)<br/>packages/android/src/device.ts"]
    end
    
    subgraph "Output"
        actions["UI Actions<br/>Tap, Input, Scroll"]
        reports["HTML Reports<br/>ExecutionDump"]
    end
    
    nl --> agent
    yaml --> agent
    agent --> modelMgr
    agent --> taskExecutor
    taskExecutor --> planning
    planning --> callAI
    taskExecutor --> locate
    locate --> callAI
    taskExecutor --> abstractInterface
    abstractInterface --> webPage
    abstractInterface --> androidDevice
    abstractInterface --> actions
    agent --> reports
```

Sources: [packages/core/package.json:42-46](), [packages/core/package.json:22-26](), [packages/core/package.json:32-36](), [packages/web-integration/package.json:78-82]()

## Vision-Based Element Localization

Midscene uses a pure vision approach for element localization, meaning that UI actions rely primarily on screenshot analysis. This design enables:

-   **Platform Independence**: Works on any system providing screenshots (web, mobile, desktop, canvas) [README.md:57-60]().
-   **Lower Token Usage**: Vision-only prompts bypass large DOM trees, cutting costs and speeding up runs [README.md:67-71]().
-   **Model Compatibility**: Supports multimodal models with strong UI localization such as `Qwen3.x`, `Doubao-Seed-2.1`, `GLM-4.6V`, `gemini-3.5-flash`, and `UI-TARS` [README.md:67-71]().
-   **Precise Action Parsing**: Integrates `@ui-tars/action-parser` to translate visual grounding results into executable actions [packages/core/package.json:94-94]().

Sources: [packages/web-integration/package.json:4-10](), [packages/core/package.json:94-94](), [README.md:67-71]()

## Multi-Model Strategy

Midscene routes different task types to specialized models through intent-based configuration managed by `ModelConfigManager` [packages/core/package.json:22-26](). This allows users to optimize for cost or performance by selecting different providers for planning vs. simple element localization.

Title: Intent-Based Model Routing
```mermaid
graph TB
    subgraph "Natural Language Space"
        userGoal["'Click the login button'"]
    end

    subgraph "Code Entity Space: Intent Routing"
        router["ModelConfigManager<br/>packages/core/src/ai-model/model-config-manager.ts"]
        act["Planning Intent<br/>(Complex Workflows)"]
        insight["Insight Intent<br/>(Query/Assert)"]
        default["Default Intent<br/>(Localization)"]
    end
    
    subgraph "Configured Models"
        planModel["MIDSCENE_PLANNING_MODEL_*<br/>e.g. UI-TARS, GPT-4o"]
        insightModel["MIDSCENE_INSIGHT_MODEL_*<br/>e.g. GPT-4o Vision"]
        defModel["MIDSCENE_MODEL_*<br/>e.g. Qwen-VL"]
    end
    
    userGoal --> router
    router --> act
    router --> insight
    router --> default
    
    act --> planModel
    insight --> insightModel
    default --> defModel
```

Sources: [packages/core/package.json:22-26](), [packages/shared/package.json:40-44](), [README.md:67-71]()

## Developer Integration Patterns

Midscene supports multiple integration levels, all converging on the same automation core:

1.  **Zero-code**: Chrome Extension and Playgrounds for point-and-click automation [apps/chrome-extension/static/manifest.json:3-10]().
2.  **Declarative**: YAML scripts for readable, version-controlled workflows [packages/web-integration/package.json:73-77](), [packages/core/package.json:52-56]().
3.  **Programmatic**: JavaScript/TypeScript SDKs for Puppeteer and Playwright [packages/web-integration/package.json:43-57]().
4.  **CLI**: Command-line tools like `midscene-web` and `midscene-android` for CI/CD and mobile execution [packages/web-integration/package.json:105-107](), [packages/android/package.json:20-22](), [packages/cli/package.json:9-11]().
5.  **AI-assisted**: [Midscene Skills](https://github.com/web-infra-dev/midscene-skills) enables integration with AI assistants like Claude via the Model Context Protocol (MCP) [README.md:32-34]().

Sources: [packages/web-integration/package.json:17-92](), [packages/cli/package.json:1-12](), [apps/chrome-extension/static/manifest.json:1-45](), [README.md:32-34]()

## Caching and Performance

Midscene implements caching to improve performance and reduce AI costs. Replaying scripts with cache enabled allows for faster results by skipping redundant AI calls. Caching can be controlled via environment variables like `MIDSCENE_CACHE` [packages/web-integration/package.json:98-103]().

Sources: [packages/web-integration/package.json:98-103]()

## Reporting and Observability

Every automation run generates visualized reports. These include:
-   **Execution Dumps**: Data containing step-by-step logs and AI interactions [packages/core/package.json:37-41]().
-   **Visualizer**: A tool to replay and inspect the execution history, timeline, and element localization [packages/visualizer/package.json:1-8]().
-   **Skills Integration**: Use of `midscene-skills` to control any platform with [OpenClaw](https://github.com/OpenClaw/OpenClaw) [README.md:32-34]().

Sources: [packages/visualizer/package.json:10-21](), [packages/core/package.json:37-41](), [README.md:32-34]()

---

