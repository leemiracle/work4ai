# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/chrome-extension/static/manifest.json](apps/chrome-extension/static/manifest.json)
- [apps/report/e2e/detail-panel.yaml](apps/report/e2e/detail-panel.yaml)
- [package.json](package.json)
- [packages/android-playground/package.json](packages/android-playground/package.json)
- [packages/android/package.json](packages/android/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/vitest.config.ts](packages/cli/vitest.config.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/index.ts](packages/core/src/agent/index.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/ai-model/index.ts](packages/core/src/ai-model/index.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/common.ts](packages/core/src/common.ts)
- [packages/core/src/constants.ts](packages/core/src/constants.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/src/utils.ts](packages/core/src/utils.ts)
- [packages/core/tests/unit-test/agent-report-html.test.ts](packages/core/tests/unit-test/agent-report-html.test.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/utils.test.ts](packages/core/tests/unit-test/utils.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)
- [packages/core/vitest.config.ts](packages/core/vitest.config.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/visualizer/package.json](packages/visualizer/package.json)
- [packages/web-integration/package.json](packages/web-integration/package.json)
- [packages/web-integration/vitest.config.ts](packages/web-integration/vitest.config.ts)

</details>



This document describes the high-level architecture of Midscene.js, focusing on the layered design, core components, and how they interact to enable AI-driven UI automation across multiple platforms including Web, Android, iOS, HarmonyOS, and Desktop.

## AI-Driven Automation Pipeline

The system bridges natural language instructions to concrete UI actions through an orchestration pipeline. It uses a multi-model strategy where different AI models are selected based on the "intent" of the task (planning, insight, or default).

### Diagram: End-to-End Request Flow

```mermaid
graph LR
    subgraph UserInput["User Input Space"]
        NL["Natural Language<br/>aiAct, aiTap, aiQuery"]
        YAML["YAML Scripts<br/>ScriptPlayer<br/>[packages/core/src/agent/agent.ts:50-54]()"]
        MCP["MCP Tools<br/>AI assistant calls<br/>[packages/shared/package.json:60-64]()"]
    end
    
    subgraph ModelConfig["Model Configuration"]
        ModelMgr["ModelConfigManager<br/>[packages/core/src/agent/agent.ts:67-71]()"]
        PlanningModel["Planning Intent<br/>MIDSCENE_PLANNING_MODEL_*"]
        InsightModel["Insight Intent<br/>MIDSCENE_INSIGHT_MODEL_*"]
        DefaultModel["Default Intent<br/>MIDSCENE_MODEL_*"]
    end
    
    subgraph AIService["AI Service Layer"]
        ServiceCaller["callAI()<br/>[packages/core/src/agent/agent.ts:2-2]()<br/>OpenAI SDK wrapper"]
        Planning["plan()<br/>[packages/core/src/agent/tasks.ts:91-91]()"]
        Locate["AIElementLocateResponse<br/>[packages/core/src/types.ts:77-81]()"]
        Extract["AIDataExtractionResponse<br/>[packages/core/src/types.ts:83-87]()"]
    end
    
    subgraph AgentOrch["Agent Orchestration"]
        Agent["Agent<br/>[packages/core/src/agent/agent.ts:143-144]()"]
        TaskExecutor["TaskExecutor<br/>[packages/core/src/agent/tasks.ts:91-91]()"]
    end
    
    subgraph PlatformExec["Platform Execution"]
        AbstractInterface["AbstractInterface<br/>[packages/core/src/types.ts:146-183]()"]
        WebPage["Puppeteer/Playwright Page<br/>[packages/web-integration/package.json:43-57]()"]
        AndroidDevice["AndroidDevice<br/>[packages/android/package.json:44-46]()"]
    end
    
    subgraph Output["Output"]
        Actions["UI Actions<br/>Tap, Input, Scroll"]
        Data["Extracted Data<br/>JSON results"]
        Reports["HTML Reports<br/>ExecutionDump<br/>[packages/core/src/types.ts:31-34]()"]
    end
    
    NL --> Agent
    YAML --> Agent
    MCP --> Agent
    
    Agent --> ModelMgr
    ModelMgr --> PlanningModel
    ModelMgr --> InsightModel
    DefaultModel --> ModelMgr
    
    PlanningModel --> Planning
    InsightModel --> Extract
    DefaultModel --> Locate
    
    Planning --> ServiceCaller
    Locate --> ServiceCaller
    Extract --> ServiceCaller
    
    Agent --> TaskExecutor
    TaskExecutor --> Planning
    
    TaskExecutor --> AbstractInterface
    AbstractInterface --> WebPage
    AbstractInterface --> AndroidDevice
    
    AbstractInterface --> Actions
    Extract --> Data
    Agent --> Reports
```

**Sources:** [packages/core/src/agent/agent.ts:2-2](), [packages/core/src/agent/agent.ts:50-54](), [packages/core/src/agent/agent.ts:67-71](), [packages/core/src/agent/agent.ts:143-144](), [packages/core/src/agent/tasks.ts:91-91](), [packages/core/src/types.ts:31-34](), [packages/core/src/types.ts:77-81](), [packages/core/src/types.ts:83-87](), [packages/core/src/types.ts:146-183](), [packages/shared/package.json:60-64](), [packages/web-integration/package.json:43-57](), [packages/android/package.json:44-46]()

---

## Three-Layer Architecture

Midscene.js uses a **layered architecture** to decouple automation logic from platform-specific drivers and AI models. This allows the same high-level `Agent` logic to work across web browsers, mobile devices, and desktop operating systems.

### Diagram: Package Organization by Layer

```mermaid
graph TB
    subgraph FoundationLayer["Foundation Layer"]
        direction TB
        SharedPkg["@midscene/shared<br/>[packages/shared/package.json:2-3]()<br/>• Common utilities<br/>• Env/Model management<br/>• Image processing"]
        CorePkg["@midscene/core<br/>[packages/core/package.json:2-4]()<br/>• Agent & TaskExecutor<br/>• AI Planning & Vision<br/>• Device Interface"]
        
        CorePkg --> SharedPkg
    end
    
    subgraph PlatformLayer["Platform Adapter Layer"]
        direction TB
        WebPkg["@midscene/web<br/>[packages/web-integration/package.json:2-3]()<br/>• Puppeteer/Playwright support<br/>• Bridge Mode for Extension"]
        AndroidPkg["@midscene/android<br/>[packages/android/package.json:2-3]()<br/>• ADB & Scrcpy integration<br/>• YADB for text input"]
        IOSPkg["@midscene/ios<br/>[packages/cli/package.json:26-26]()<br/>• WebDriverAgent integration"]
        ComputerPkg["@midscene/computer<br/>[packages/cli/package.json:23-23]()<br/>• OS-level automation"]
        HarmonyPkg["@midscene/harmony<br/>[packages/cli/package.json:25-25]()<br/>• HarmonyOS support"]
        
        WebPkg --> CorePkg
        AndroidPkg --> CorePkg
        IOSPkg --> CorePkg
        ComputerPkg --> CorePkg
        HarmonyPkg --> CorePkg
    end
    
    subgraph UserLayer["User Interface Layer"]
        direction TB
        CLIPkg["@midscene/cli<br/>[packages/cli/package.json:2-4]()<br/>• YAML script runner<br/>• Platform CLI tools"]
        ChromeExtApp["Chrome Extension<br/>[apps/chrome-extension/static/manifest.json:2-5]()<br/>• Interactive recorder<br/>• Side panel UI"]
        VisualizerPkg["@midscene/visualizer<br/>[packages/visualizer/package.json:2-3]()<br/>• Interactive HTML reports<br/>• Playback UI"]
        StudioApp["Midscene Studio<br/>[package.json:28-28]()<br/>• Unified Electron app"]
        
        CLIPkg --> WebPkg
        CLIPkg --> AndroidPkg
        CLIPkg --> IOSPkg
        CLIPkg --> ComputerPkg
        CLIPkg --> HarmonyPkg
        ChromeExtApp --> WebPkg
        VisualizerPkg --> CorePkg
        StudioApp --> AndroidPkg
        StudioApp --> IOSPkg
        StudioApp --> ComputerPkg
        StudioApp --> HarmonyPkg
    end
```

**Key architectural principles:**

| Principle | Implementation | Code Reference |
|-----------|---------------|----------------|
| **Platform Abstraction** | `AbstractInterface` contracts | [packages/core/src/types.ts:146-183]() |
| **Pure Vision** | Element location relies on screenshots and AI vision models | [packages/core/src/types.ts:150-160]() |
| **Intent-Based Routing** | `ModelConfigManager` and `TIntent` | [packages/core/src/agent/agent.ts:67-71]() |
| **Unified Reporting** | `ExecutionDump` and `ReportActionDump` | [packages/core/src/types.ts:31-34]() |

**Sources:** [apps/chrome-extension/static/manifest.json:2-5](), [packages/android/package.json:2-3](), [packages/cli/package.json:2-4](), [packages/cli/package.json:23-23](), [packages/cli/package.json:25-25](), [packages/cli/package.json:26-26](), [packages/core/package.json:2-4](), [packages/core/src/agent/agent.ts:67-71](), [packages/core/src/types.ts:31-34](), [packages/core/src/types.ts:146-183](), [packages/core/src/types.ts:150-160](), [packages/shared/package.json:2-3](), [packages/visualizer/package.json:2-3](), [packages/web-integration/package.json:2-3](), [package.json:28-28]()

---

## Foundation Layer: Core Abstractions

### Agent Class - Main API Surface

The `Agent` class is the primary entry point for developers. It orchestrates the `TaskExecutor` and interacts with the device interfaces to perform actions.

**Core public methods (defined in @midscene/core):**

| Method Signature | Purpose |
|-----------------|---------|
| `aiAct(prompt, opts?)` | Execute complex instructions with automatic multi-step planning [packages/core/src/agent/agent.ts:343-350]() |
| `aiTap(locate, opts?)` | Locate an element using AI and perform a tap/click [packages/core/src/agent/agent.ts:474-482]() |
| `aiInput(locate, text, opt?)` | Locate a field and input text [packages/core/src/agent/agent.ts:509-522]() |
| `aiQuery(demand, opt?)` | Extract structured data from the current UI state [packages/core/src/agent/agent.ts:577-584]() |
| `aiAssert(assertion, opt?)` | Perform a semantic assertion on the UI state [packages/core/src/agent/agent.ts:555-562]() |

**Sources:** [packages/core/src/agent/agent.ts:343-350](), [packages/core/src/agent/agent.ts:474-482](), [packages/core/src/agent/agent.ts:509-522](), [packages/core/src/agent/agent.ts:555-562](), [packages/core/src/agent/agent.ts:577-584]()

### Task Execution and Planning

The execution system handles the loop of planning actions and executing them on the target device. It supports standard LLM planning and specialized multimodal models via `TaskExecutor`.

### Diagram: Planning Loop with Replanning

```mermaid
graph TB
    Entry["Agent.aiAct(prompt)"] --> InitExecutor["TaskExecutor.execute(prompt)"]
    
    InitExecutor --> PlanCycle["Planning Cycle Loop"]
    
    PlanCycle --> SelectModel["ModelConfigManager.resolveConfig(intent)"]
    
    SelectModel --> CallAI["callAI() with Planning Prompt"]
    
    CallAI --> ParseResp["genericXmlPlan() response<br/>[packages/core/src/agent/tasks.ts:91-91]()"]
    
    ParseResp --> Execute["Execute Actions via AbstractInterface"]
    
    Execute --> CheckReplanning{"shouldContinuePlanning?"}
    
    CheckReplanning -->|"Yes"| PlanCycle
    
    CheckReplanning -->|"No / Error"| ReturnResult["Return Result"]
```

**Sources:** [packages/core/src/agent/agent.ts:343-350](), [packages/core/src/agent/agent.ts:67-71](), [packages/core/src/agent/tasks.ts:91-91]()

---

## Platform Adapter Layer

All platforms implement a common contract to be compatible with the `Agent`. This ensures that the high-level AI logic remains platform-agnostic.

### Diagram: Platform Implementation Architecture

```mermaid
graph TB
    subgraph CommonInterface["Common Interface Contract"]
        AI["AbstractInterface<br/>[packages/core/src/types.ts:146-183]()"]
    end
    
    subgraph WebPlatform["Web Platform"]
        WebPage["Page (Puppeteer/Playwright)<br/>[packages/web-integration/package.json:43-57]()"]
    end
    
    subgraph AndroidPlatform["Android Platform"]
        AndroidDevice["AndroidDevice<br/>[packages/android/package.json:44-46]()"]
        ADB["ADB Connection<br/>@yume-chan/adb<br/>[packages/android/package.json:47-49]()"]
        Scrcpy["Scrcpy Screenshot Flow<br/>@yume-chan/scrcpy<br/>[packages/android/package.json:50-50]()"]
    end
    
    subgraph IOSPlatform["iOS Platform"]
        IOSDevice["IOSDevice<br/>[packages/cli/package.json:26-26]()"]
        WDA["WebDriverAgent (WDA) Integration"]
    end

    subgraph HarmonyOSPlatform["HarmonyOS Platform"]
        HarmonyDevice["HarmonyDevice<br/>[packages/cli/package.json:25-25]()"]
        HDC["HDC Integration"]
    end
    
    AI --> WebPage
    AI --> AndroidDevice
    AI --> IOSDevice
    AI --> HarmonyDevice
    
    AndroidDevice --> ADB
    AndroidDevice --> Scrcpy
```

**Key platform-specific optimizations:**

| Platform | Screenshot Strategy | Implementation Detail |
|----------|---------------------|-----------------------|
| **Web** | CDP/Browser capture | Support for Puppeteer and Playwright via `@midscene/web` ([packages/web-integration/package.json:43-57]()) |
| **Android** | Scrcpy server (H.264/RAW) | Integration with `@yume-chan/adb-scrcpy` ([packages/android/package.json:47-51]()) |
| **iOS** | WDA Screenshot endpoint | WebDriverAgent integration via `@midscene/ios` ([packages/cli/package.json:26-26]()) |
| **HarmonyOS** | HDC-based capture | Integration via `@midscene/harmony` ([packages/cli/package.json:25-25]()) |

**Sources:** [packages/android/package.json:44-46](), [packages/android/package.json:47-49](), [packages/android/package.json:50-50](), [packages/android/package.json:47-51](), [packages/cli/package.json:25-25](), [packages/cli/package.json:26-26](), [packages/core/src/types.ts:146-183](), [packages/web-integration/package.json:43-57]()

---

## Reporting and Visualization

Midscene generates a detailed `ExecutionDump` for every run, which includes the state of the UI, the actions taken, and the AI's reasoning process.

### Diagram: Reporting Data Flow

```mermaid
graph LR
    Agent["Agent<br/>[packages/core/src/agent/agent.ts:143-144]()"] -->|Generates| Dump["ExecutionDump<br/>[packages/core/src/types.ts:31-31]()"]
    Dump -->|Stored in| ReportGenerator["ReportGenerator<br/>[packages/core/src/agent/agent.ts:45-45]()"]
    ReportGenerator -->|Serialized to| HTML["HTML Report"]
    HTML -->|Consumed by| Visualizer["@midscene/visualizer<br/>[packages/visualizer/package.json:10-21]()"]
    Visualizer -->|Renders| UI["Interactive Report UI"]
```

**Sources:** [packages/core/src/agent/agent.ts:45-45](), [packages/core/src/agent/agent.ts:143-144](), [packages/core/src/types.ts:31-31](), [packages/visualizer/package.json:10-21]()

---

# Page: Monorepo Structure and Package Organization

# Monorepo Structure and Package Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/android-playground/package.json](apps/android-playground/package.json)
- [apps/android-playground/rsbuild.config.ts](apps/android-playground/rsbuild.config.ts)
- [apps/chrome-extension/package.json](apps/chrome-extension/package.json)
- [apps/chrome-extension/rsbuild.config.ts](apps/chrome-extension/rsbuild.config.ts)
- [apps/chrome-extension/static/manifest.json](apps/chrome-extension/static/manifest.json)
- [apps/playground/package.json](apps/playground/package.json)
- [apps/playground/rsbuild.config.ts](apps/playground/rsbuild.config.ts)
- [apps/recorder-form/package.json](apps/recorder-form/package.json)
- [apps/recorder-form/rsbuild.config.ts](apps/recorder-form/rsbuild.config.ts)
- [apps/report/package.json](apps/report/package.json)
- [apps/report/rsbuild.config.ts](apps/report/rsbuild.config.ts)
- [apps/site/docs/en/awesome-midscene.md](apps/site/docs/en/awesome-midscene.md)
- [apps/site/docs/en/changelog.mdx](apps/site/docs/en/changelog.mdx)
- [apps/site/docs/en/index.mdx](apps/site/docs/en/index.mdx)
- [apps/site/docs/zh/awesome-midscene.md](apps/site/docs/zh/awesome-midscene.md)
- [apps/site/docs/zh/changelog.mdx](apps/site/docs/zh/changelog.mdx)
- [apps/site/docs/zh/index.mdx](apps/site/docs/zh/index.mdx)
- [apps/site/package.json](apps/site/package.json)
- [apps/site/rspress.config.ts](apps/site/rspress.config.ts)
- [apps/site/rstest.config.ts](apps/site/rstest.config.ts)
- [apps/site/scripts/github-stars.ts](apps/site/scripts/github-stars.ts)
- [apps/site/tests/github-stars.test.ts](apps/site/tests/github-stars.test.ts)
- [biome.json](biome.json)
- [package.json](package.json)
- [packages/android-playground/package.json](packages/android-playground/package.json)
- [packages/android-playground/rstest.config.ts](packages/android-playground/rstest.config.ts)
- [packages/android/package.json](packages/android/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/tests/unit-test/process-cache-config.test.ts](packages/cli/tests/unit-test/process-cache-config.test.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/rslib.config.ts](packages/core/rslib.config.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/shared/src/index.ts](packages/shared/src/index.ts)
- [packages/visualizer/package.json](packages/visualizer/package.json)
- [packages/web-integration/package.json](packages/web-integration/package.json)
- [packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts](packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>





This document describes the physical organization of the Midscene codebase as a pnpm-based monorepo. It covers the workspace structure, package categorization, dependency relationships, and build configurations.

## Purpose and Scope

The Midscene codebase is organized as a monorepo containing all packages, applications, and tools required to deliver AI-driven UI automation across multiple platforms. This document explains:

- Physical package layout in the `packages/` and `apps/` directories.
- Package categorization by architectural layer (foundation, platform SDKs, tools).
- Dependency relationships between packages.
- Build system configuration and module export patterns.
- Workspace management with pnpm and Nx.

## Workspace Structure

The repository uses pnpm workspaces with the following top-level organization:

```mermaid
graph TB
    root["midscene (root)"]
    
    subgraph "packages/"
        shared["@midscene/shared"]
        core["@midscene/core"]
        web["@midscene/web"]
        android["@midscene/android"]
        ios["@midscene/ios"]
        computer["@midscene/computer"]
        harmony["@midscene/harmony"]
        cli["@midscene/cli"]
        visualizer["@midscene/visualizer"]
        playground["@midscene/playground"]
        recorder["@midscene/recorder-ui"]
        webdriver["@midscene/webdriver"]
    end
    
    subgraph "apps/"
        chrome_ext["chrome-extension"]
        android_pg["android-playground"]
        ios_pg["ios-playground"]
        computer_pg["computer-playground"]
        harmony_pg["harmony-playground"]
        site["site"]
        studio["studio (Electron)"]
    end
    
    root --> packages
    root --> apps
    
    style shared stroke-dasharray: 5 5
    style core stroke-width:4px
```

**Sources:** [package.json:1-77](), [packages/web-integration/package.json:109-122](), [packages/cli/package.json:21-33](), [packages/android/package.json:44-46]()

## Package Categories and Architectural Layers

Packages are organized into distinct architectural layers with clear dependency directions. The system flows from low-level shared utilities up to platform-specific implementations and user-facing tools.

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between the natural language concepts used in the documentation and the actual code entities within the monorepo structure.

```mermaid
graph LR
    subgraph "Natural Language Space"
        intent["Automation Intent"]
        plan["Action Planning"]
        execute["Platform Execution"]
    end

    subgraph "Code Entity Space"
        Agent["class Agent (@midscene/core/agent)"]
        TaskExecutor["class TaskExecutor (@midscene/core)"]
        AbstractInterface["abstract class AbstractInterface (@midscene/core/device)"]
        
        WebPage["class Page (@midscene/web)"]
        AndroidDev["class AndroidDevice (@midscene/android)"]
        IOSDev["class IOSDevice (@midscene/ios)"]
        ComputerDev["class ComputerDevice (@midscene/computer)"]
        HarmonyDev["class HarmonyDevice (@midscene/harmony)"]
    end

    intent --> Agent
    plan --> TaskExecutor
    execute --> AbstractInterface
    AbstractInterface -.-> WebPage
    AbstractInterface -.-> AndroidDev
    AbstractInterface -.-> IOSDev
    AbstractInterface -.-> ComputerDev
    AbstractInterface -.-> HarmonyDev
```

**Sources:** [packages/core/package.json:32-36](), [packages/core/package.json:47-51](), [packages/web-integration/package.json:78-82](), [packages/android/package.json:44-46]()

### Dependency Graph

The dependency flow is strictly unidirectional, ensuring the core engine remains platform-agnostic while SDKs provide the necessary implementations for the `AbstractInterface`.

```mermaid
graph TB
    subgraph "Foundation Layer"
        shared["@midscene/shared<br/>constants, types, utils<br/>image processing"]
        core["@midscene/core<br/>Agent, AI models, task execution<br/>device abstractions, YAML system"]
    end
    
    subgraph "Platform SDK Layer"
        web["@midscene/web<br/>Puppeteer, Playwright<br/>Bridge Mode, Chrome Extension"]
        android["@midscene/android<br/>ADB, Scrcpy<br/>AndroidDevice"]
        ios["@midscene/ios<br/>WebDriverAgent integration<br/>IOSDevice"]
        computer["@midscene/computer<br/>Desktop automation"]
        harmony["@midscene/harmony<br/>HDC, HarmonyDevice"]
    end
    
    subgraph "CLI and Orchestration"
        cli["@midscene/cli<br/>YAML runner<br/>cross-platform CLI"]
    end
    
    subgraph "Support Tools"
        visualizer["@midscene/visualizer<br/>report viewer"]
        playground["@midscene/playground<br/>UI components for playgrounds"]
        recorder["@midscene/recorder-ui<br/>Action recording logic"]
    end
    
    subgraph "User Applications"
        chrome["apps/chrome-extension"]
        android_pg["apps/android-playground"]
        ios_pg["apps/ios-playground"]
        computer_pg["apps/computer-playground"]
        harmony_pg["apps/harmony-playground"]
        site["apps/site"]
    end
    
    core --> shared

    web --> core
    web --> shared
    android --> core
    android --> shared
    ios --> core
    ios --> shared
    computer --> core
    computer --> shared
    harmony --> core
    harmony --> shared
    
    cli --> web
    cli --> android
    cli --> ios
    cli --> computer
    cli --> harmony
    cli --> core
    cli --> shared
    
    visualizer --> core
    visualizer --> shared
    visualizer --> web
    visualizer --> playground
    
    playground --> shared
    recorder --> shared
    
    android_pg --> android
    android_pg --> core
    android_pg --> playground
    android_pg --> shared

    chrome --> web
    chrome --> visualizer
    chrome --> recorder
    chrome --> core
    chrome --> shared
    chrome --> playground
```

**Sources:** [packages/web-integration/package.json:109-112](), [packages/core/package.json:92-93](), [packages/cli/package.json:21-28](), [packages/android/package.json:44-46](), [packages/visualizer/package.json:63-72](), [packages/android-playground/package.json:35-40]()

## Foundation Layer Packages

### @midscene/shared

The `@midscene/shared` package provides common utilities and types used across all other packages. It is designed to be environment-agnostic where possible.

| Export Path | Purpose |
|-------------|---------|
| `.` | Main exports: types, utilities, constants [packages/shared/package.json:10-14]() |
| `./constants` | Shared constants (model names, defaults) [packages/shared/package.json:15-19]() |
| `./extractor` | Element extraction utilities [packages/shared/package.json:20-24]() |
| `./img` | Image processing utilities [packages/shared/package.json:25-29]() |
| `./node` | Node.js-specific utilities [packages/shared/package.json:30-34]() |
| `./types` | TypeScript type definitions [packages/shared/package.json:35-39]() |
| `./env` | Environment variable management [packages/shared/package.json:40-44]() |
| `./agent-tools` | Tools for AI agent orchestration [packages/shared/package.json:60-64]() |
| `./cli` | CLI related utilities [packages/shared/package.json:70-74]() |
| `./recorder` | Action recording utilities [packages/shared/package.json:75-79]() |
| `./logger` | Logging infrastructure [packages/shared/package.json:80-84]() |

**Key Dependencies:**
- `@silvia-odwyer/photon`: Image processing [packages/shared/package.json:103]()
- `sharp`: High-performance image operations [packages/shared/package.json:106]()
- `debug`: Debug logging [packages/shared/package.json:104]()
- `zod`: Schema validation [packages/shared/package.json:109]()

**Sources:** [packages/shared/package.json:1-127]()

### @midscene/core

The `@midscene/core` package contains the AI automation engine, agent orchestration, and device abstractions.

| Export Path | Purpose |
|-------------|---------|
| `.` | Main exports: Agent, task execution [packages/core/package.json:12-16]() |
| `./ai-model` | AI model integration layer [packages/core/package.json:22-26]() |
| `./tree` | Element tree structures [packages/core/package.json:27-31]() |
| `./device` | Device abstraction interfaces [packages/core/package.json:32-36]() |
| `./agent` | Agent class and orchestration [packages/core/package.json:47-51]() |
| `./yaml` | YAML script parsing and execution [packages/core/package.json:52-56]() |
| `./report` | Report generation [packages/core/package.json:57-61]() |
| `./skill` | AI Skill definitions and management [packages/core/package.json:62-66]() |

**Key Dependencies:**
- `@midscene/shared` (workspace): Shared utilities [packages/core/package.json:93]()
- `openai`: OpenAI SDK for model calls [packages/core/package.json:102]()
- `@ui-tars/action-parser`: UI-TARS action parsing [packages/core/package.json:94]()
- `js-yaml`: YAML parsing [packages/core/package.json:98]()
- `jsonrepair`: JSON repair for model outputs [packages/core/package.json:99]()

**Sources:** [packages/core/package.json:1-126]()

## Platform SDK Packages

Each platform SDK implements the device contract from `@midscene/core` and provides platform-specific automation capabilities.

### @midscene/web

The web platform package provides browser automation through multiple integration modes (Puppeteer, Playwright, Bridge Mode).

| Export Path | Purpose |
|-------------|---------|
| `.` | Main exports: Web Agent and common utilities [packages/web-integration/package.json:18-22]() |
| `./bridge-mode` | Bridge mode server implementation [packages/web-integration/package.json:23-27]() |
| `./puppeteer` | Puppeteer-specific integration [packages/web-integration/package.json:43-47]() |
| `./playwright` | Playwright-specific integration [packages/web-integration/package.json:53-57]() |
| `./chrome-extension` | Chrome Extension bridge [packages/web-integration/package.json:68-72]() |
| `./yaml` | YAML execution for web [packages/web-integration/package.json:73-77]() |

**Binary Exports:**
- `midscene-web`: Web CLI entry point [packages/web-integration/package.json:106]()

**Sources:** [packages/web-integration/package.json:17-107]()

### @midscene/android

Provides Android device automation through ADB and Scrcpy.

| Component | Purpose |
|-----------|---------|
| `AndroidDevice` | Main device interface implementation |
| ADB integration | Uses `@yume-chan/adb` for device commands [packages/android/package.json:47]() |
| Scrcpy adapter | Fast screenshot capture via `@yume-chan/scrcpy` [packages/android/package.json:50]() |
| Appium ADB | Node.js bridge for ADB via `appium-adb` [packages/android/package.json:52]() |

**Binary Exports:**
- `midscene-android`: Android CLI entry point [packages/android/package.json:21]()

**Sources:** [packages/android/package.json:1-70]()

### @midscene/ios

Provides iOS device automation, primarily through WebDriverAgent.

| Component | Purpose |
|-----------|---------|
| `IOSDevice` | Main device interface implementation |
| WDA Manager | Lifecycle management for WebDriverAgent |

**Binary Exports:**
- `midscene-ios`: iOS CLI entry point (referenced in CLI package dependencies) [packages/cli/package.json:26]()

**Sources:** [packages/cli/package.json:26]()

## Support and Tooling Packages

### @midscene/visualizer

Interactive report viewer with playback capabilities. It provides React components for report rendering.

**Key Dependencies:**
- `antd`: UI components [packages/visualizer/package.json:69]()
- `zustand`: State management [packages/visualizer/package.json:60]()
- `@midscene/core`, `@midscene/shared`, `@midscene/web` [packages/visualizer/package.json:65-68]()

**Sources:** [packages/visualizer/package.json:1-74]()

### @midscene/cli

Cross-platform CLI orchestrator for YAML script execution.

**Key Dependencies:**
- All platform SDKs: `@midscene/android`, `@midscene/computer`, `@midscene/harmony`, `@midscene/ios`, `@midscene/web` [packages/cli/package.json:22-28]()
- `@rstest/core`: Script runner engine [packages/cli/package.json:29]()

**Binary Exports:**
- `midscene`: Main CLI entry point [packages/cli/package.json:10]()

**Sources:** [packages/cli/package.json:1-61]()

### @midscene/recorder-ui

This package encapsulates the UI components for recording user actions, used by tools like the Chrome Extension.

**Key Dependencies:**
- `react`, `react-dom`: UI framework (peer dependencies) [pnpm-lock.yaml:174-179]()
- `@midscene/shared`: Workspace utility dependency [pnpm-lock.yaml:145-147]()

**Sources:** [pnpm-lock.yaml:139-140]()

## Application Packages

### apps/chrome-extension

The Chrome Extension provides a browser-based UI for recording and playing back automation flows. It utilizes `debugger` and `activeTab` permissions to control the browser [apps/chrome-extension/static/manifest.json:6-10]().

**Key Dependencies:**
- `@midscene/core`, `@midscene/shared`, `@midscene/web`, `@midscene/visualizer`, `@midscene/recorder-ui`, `@midscene/playground` [pnpm-lock.yaml:132-152]()
- `antd`: UI components [pnpm-lock.yaml:156-158]()
- `zustand`: State management [pnpm-lock.yaml:183-185]()

**Sources:** [apps/chrome-extension/static/manifest.json:1-45](), [pnpm-lock.yaml:127-238]()

### apps/android-playground

A playground application for Android automation, providing a UI for interacting with Android devices.

**Key Dependencies:**
- `@midscene/android`, `@midscene/core`, `@midscene/playground`, `@midscene/shared` [packages/android-playground/package.json:37-40]()
- `express`, `socket.io`: For server-side communication [packages/android-playground/package.json:47-49]()

**Binary Exports:**
- `midscene-android-playground`: CLI entry point for the Android playground [packages/android-playground/package.json:23-24]()

**Sources:** [packages/android-playground/package.json:1-60]()

## Build System and Package Management

### Workspace Configuration

The monorepo uses **pnpm workspaces** with **Nx** for task orchestration.

- **Package Manager:** pnpm 9.3.0 [package.json:50]()
- **Node.js Version:** >=20.19.0 [package.json:48]()
- **Task Orchestration:** Nx 22.1.3 [package.json:69]()

**Sources:** [package.json:1-77]()

### Build Tool: Rslib

All publishable packages use **rslib** for building multiple formats:

- **CommonJS (`dist/lib/`)**: For Node.js compatibility [packages/web-integration/package.json:20]().
- **ESM (`dist/es/`)**: For modern bundlers [packages/web-integration/package.json:21]().
- **TypeScript declarations (`dist/types/`)**: For type safety [packages/web-integration/package.json:19]().

**Sources:** [packages/core/package.json:84](), [packages/shared/package.json:95](), [packages/web-integration/package.json:92](), [packages/visualizer/package.json:31]()

### Development Scripts

Root-level scripts coordinate workspace operations:

| Script | Purpose |
|--------|---------|
| `dev` | Parallel build:watch for all packages using Nx [package.json:6]() |
| `build` | Build all packages except documentation [package.json:7]() |
| `test` | Run unit tests across the workspace [package.json:11]() |
| `test:ai` | Run AI integration tests [package.json:13]() |
| `clean` | Remove all build artifacts and caches [package.json:28]() |

**Sources:** [package.json:5-29]()

---

# Page: Core Automation Engine

# Core Automation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/report/e2e/detail-panel.yaml](apps/report/e2e/detail-panel.yaml)
- [packages/cli/vitest.config.ts](packages/cli/vitest.config.ts)
- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/index.ts](packages/core/src/agent/index.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/ai-model/index.ts](packages/core/src/ai-model/index.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/common.ts](packages/core/src/common.ts)
- [packages/core/src/constants.ts](packages/core/src/constants.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/src/utils.ts](packages/core/src/utils.ts)
- [packages/core/tests/unit-test/agent-report-html.test.ts](packages/core/tests/unit-test/agent-report-html.test.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/utils.test.ts](packages/core/tests/unit-test/utils.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)
- [packages/core/vitest.config.ts](packages/core/vitest.config.ts)
- [packages/web-integration/vitest.config.ts](packages/web-integration/vitest.config.ts)

</details>



The Core Automation Engine is the central orchestration layer that powers all Midscene platform integrations. It provides a unified abstraction for AI-driven UI automation across web browsers, mobile devices, and desktop applications. This engine handles agent orchestration, AI model coordination, element location, action execution, caching, and reporting.

For platform-specific implementations that use this engine, see [Platform Integrations](#5). For developer-facing APIs built on top of this engine, see [Developer Interfaces and Integration Patterns](#6). For reporting and visualization features, see [Reporting and Visualization](#7).

## Architecture Overview

The core engine consists of several interconnected components that work together to translate natural language instructions into executable UI actions:

```mermaid
graph TB
    subgraph "User Interface Layer"
        UserAPI["User API (Agent methods)"]
    end
    
    subgraph "Core Orchestration"
        Agent["Agent class<br/>packages/core/src/agent/agent.ts"]
        TaskExecutor["TaskExecutor class<br/>packages/core/src/agent/tasks.ts"]
        TaskBuilder["TaskBuilder class<br/>packages/core/src/agent/task-builder.ts"]
    end
    
    subgraph "AI Service Layer"
        Service["Service class<br/>packages/core/src/service/index.ts"]
        AIModels["AI Model Callers<br/>(callAI, createChatClient, etc.)"]
        ModelConfigMgr["ModelConfigManager<br/>(Intent routing)"]
    end
    
    subgraph "Caching & Optimization"
        TaskCache["TaskCache class<br/>packages/core/src/agent/task-cache.ts"]
    end
    
    subgraph "Platform Abstraction"
        AbstractInterface["AbstractInterface<br/>packages/core/src/device/index.ts"]
        ActionSpace["DeviceAction[]<br/>(Action definitions)"]
    end
    
    subgraph "Execution & Reporting"
        ExecutionSession["ExecutionSession class<br/>packages/core/src/agent/execution-session.ts"]
        TaskRunner["TaskRunner class<br/>packages/core/src/task-runner.ts"]
    end
    
    UserAPI --> Agent
    Agent --> TaskExecutor
    Agent --> Service
    Agent --> TaskCache
    
    TaskExecutor --> TaskBuilder
    TaskExecutor --> Service
    TaskExecutor --> ExecutionSession
    ExecutionSession --> TaskRunner
    
    TaskBuilder --> Service
    TaskBuilder --> TaskCache
    TaskBuilder --> AbstractInterface
    
    Service --> AIModels
    AIModels --> ModelConfigMgr
    
    AbstractInterface --> ActionSpace
```

**Key Components:**
- **Agent**: Main entry point providing user-facing API methods such as `aiAct`, `aiTap`, and `aiQuery` [packages/core/src/agent/agent.ts:146-147]().
- **TaskExecutor**: Manages planning/replanning cycles and coordinates with the task runner [packages/core/src/agent/tasks.ts:100-112]().
- **TaskBuilder**: Converts high-level planning actions into concrete executable tasks by resolving parameters and locations [packages/core/src/agent/tasks.ts:148-154]().
- **Service**: Provides AI-powered operations including element location, data extraction, and assertions [packages/core/src/agent/agent.ts:150]().
- **ModelConfigManager**: Routes different task types (planning, insight, default) to appropriate AI models based on intent [packages/core/src/agent/agent.ts:209]().
- **TaskCache**: Manages persistence and matching for planning and location results [packages/core/src/agent/agent.ts:169]().
- **AbstractInterface**: Defines the contract for platform-specific device control and UI context retrieval [packages/core/src/device/index.ts:172-212]().

**Sources:** [packages/core/src/agent/agent.ts:146-209](), [packages/core/src/agent/tasks.ts:100-154](), [packages/core/src/device/index.ts:172-212]()

## Agent Class

The `Agent` class is the primary orchestrator, coordinating all automation activities across the core engine components.

### Constructor and Initialization

```mermaid
graph LR
    Constructor["Agent.constructor()"]
    Interface["AbstractInterface"]
    Options["AgentOpt"]
    
    InitSteps["Initialization Flow"]
    ModelConfig["ModelConfigManager setup"]
    ServiceInit["Service initialization"]
    CacheSetup["TaskCache setup"]
    ExecutorInit["TaskExecutor creation"]
    ReportGen["ReportGenerator setup"]
    
    Constructor --> Interface
    Constructor --> Options
    Constructor --> InitSteps
    
    InitSteps --> ModelConfig
    InitSteps --> ServiceInit
    InitSteps --> CacheSetup
    InitSteps --> ExecutorInit
    InitSteps --> ReportGen
```

The constructor accepts an `AbstractInterface` instance and configuration `AgentOpt` [packages/core/src/agent/agent.ts:146-159](). Key initialization steps:

1.  **Model Configuration**: Creates a `ModelConfigManager` instance from provided config or uses global defaults [packages/core/src/agent/agent.ts:209]().
2.  **Service Layer**: Initializes the AI service with a context retriever derived from the interface [packages/core/src/agent/agent.ts:150]().
3.  **Cache Setup**: Validates cache input and creates `TaskCache` if enabled [packages/core/src/agent/agent.ts:81](), [packages/core/src/agent/agent.ts:169]().
4.  **Task Executor**: Creates the `TaskExecutor` with the agent's service, cache, and provided action space [packages/core/src/agent/agent.ts:158]().
5.  **Reporting**: Sets up `ReportGenerator` to handle execution dumps and HTML report creation [packages/core/src/agent/agent.ts:237]().

For details, see [Agent Architecture and Lifecycle](#4.1).

**Sources:** [packages/core/src/agent/agent.ts:81-237]().

### User-Facing API Methods

The Agent exposes methods for different automation patterns:

| Method | Type | Purpose |
|--------|------|---------|
| `aiAct()` | Auto Planning | Natural language multi-step tasks with automatic planning and execution [packages/core/src/agent/agent.ts:323-370]() |
| `aiTap()` | Instant Action | Locate and tap an element based on a prompt [packages/core/src/agent/agent.ts:475-492]() |
| `aiInput()` | Instant Action | Locate and input text into a UI element [packages/core/src/agent/agent.ts:525-608]() |
| `aiScroll()` | Instant Action | Perform scrolling actions normalized for the target platform [packages/core/src/agent/agent.ts:673-743]() |
| `aiQuery()` | Data Extraction | Extract structured data from the current UI state [packages/core/src/agent/agent.ts:872-884]() |
| `aiAssert()` | Assertion | Verify UI conditions using AI reasoning [packages/core/src/agent/agent.ts:1062-1136]() |
| `aiWaitFor()` | Wait | Wait until a specific UI state or element appears [packages/core/src/agent/agent.ts:1138-1149]() |
| `aiLocate()` | Location | Find specific element coordinates and metadata [packages/core/src/agent/agent.ts:1036-1060]() |

For details, see [Core Agent API Methods](#6.1).

**Sources:** [packages/core/src/agent/agent.ts:323-1149]().

## Task Execution System

### TaskExecutor: Planning and Execution Orchestration

The `TaskExecutor` class manages the core execution loop including planning, replanning, and action execution.

**Key Responsibilities:**
1.  **Replanning Cycles**: Manages the iterative planning loop, respecting `MIDSCENE_REPLANNING_CYCLE_LIMIT` [packages/core/src/agent/tasks.ts:115]().
2.  **Task Conversion**: Coordinates the conversion of high-level plans to executable units via `TaskBuilder` [packages/core/src/agent/tasks.ts:109]().
3.  **Execution Sessions**: Creates `ExecutionSession` to track the state of a specific task sequence [packages/core/src/agent/tasks.ts:157-185]().
4.  **Context Feedback**: Truncates large action outputs (capped at 500 characters) before sending them back to the AI for replanning [packages/core/src/agent/tasks.ts:86-95]().

For details, see [Task Execution and Planning System](#4.4).

**Sources:** [packages/core/src/agent/tasks.ts:86-185]().

### TaskBuilder: Resolving Action Parameters

The `TaskBuilder` class transforms high-level `PlanningAction` objects into executable units. It follows a strategy for element location:

1.  **Plan Hit**: Uses coordinates already identified during the planning phase if available [packages/core/src/agent/tasks.ts:50]().
2.  **AI Locate**: Fallback to vision-based localization via the AI service layer [packages/core/src/agent/agent.ts:1036-1060]().

For details, see [Vision-Based Element Location System](#4.3).

**Sources:** [packages/core/src/agent/tasks.ts:50](), [packages/core/src/agent/agent.ts:1036-1060]().

## AI Model Integration and Service Layer

The AI service layer provides primitives for element location, data extraction, and assertions.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt<br/>'Click the login button'"]
    end

    subgraph "AI Service Layer"
        ServiceLocate["Service.locate()<br/>packages/core/src/service/index.ts"]
        CallAI["callAI()<br/>packages/core/src/ai-model/index.ts"]
    end

    subgraph "Code Entity Space"
        ModelRuntime["ModelRuntime<br/>packages/core/src/ai-model/models.ts"]
        ModelConfig["IModelConfig<br/>@midscene/shared/env"]
    end

    UserPrompt --> ServiceLocate
    ServiceLocate --> CallAI
    CallAI --> ModelRuntime
    ModelRuntime --> ModelConfig
```

-   **Intent Routing**: Routes requests to specific models (e.g., `planning`, `insight`) via `ModelConfigManager` [packages/core/src/agent/agent.ts:209]().
-   **Client Creation**: Uses `createChatClient` to initialize OpenAI-compatible clients with proxy support and timeouts [packages/core/src/ai-model/service-caller/index.ts:154-230]().
-   **Error Handling**: Implements `AIResponseParseError` to preserve usage info and raw responses when AI output fails to parse [packages/core/src/ai-model/index.ts:2]().

For details, see [AI Model Integration and Service Layer](#4.2) and [Intent Routing and Multi-Model Strategy](#4.8).

**Sources:** [packages/core/src/agent/agent.ts:209](), [packages/core/src/ai-model/index.ts:2](), [packages/core/src/ai-model/service-caller/index.ts:154-230]().

## Action Space and Execution

Midscene uses an extensible `ActionSpace` to define what an agent can do on a device.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Action["'Type hello in the search box'"]
    end

    subgraph "Action Routing"
        TaskExecutor["TaskExecutor.getActionSpace()<br/>packages/core/src/agent/tasks.ts"]
    end

    subgraph "Code Entity Space"
        DeviceAction["DeviceAction<br/>packages/core/src/types.ts"]
        DefineAction["defineActionSleep()<br/>packages/core/src/device/index.ts"]
    end

    NL_Action --> TaskExecutor
    TaskExecutor --> DeviceAction
    DeviceAction --> DefineAction
```

-   **Action Definitions**: The `AbstractInterface` defines the available actions via `actionSpace()` [packages/core/src/device/index.ts:177]().
-   **Action Execution**: The `TaskExecutor` coordinates with the interface to execute defined actions [packages/core/src/agent/tasks.ts:101-105]().
-   **Input Primitives**: Devices implement `PointerInputPrimitives`, `KeyboardInputPrimitives`, and `TouchInputPrimitives` to fulfill actions [packages/core/src/device/index.ts:82-136]().

For details, see [Action Space and Device Actions](#4.7).

**Sources:** [packages/core/src/agent/tasks.ts:101-105](), [packages/core/src/device/index.ts:82-177]().

## Caching and Performance

The engine supports caching via `TaskCache` [packages/core/src/agent/agent.ts:169]():
-   **Task Cache**: Caches the sequence of actions for a prompt [packages/core/src/agent/agent.ts:92]().
-   **Coordinate Transformations**: Uses `shrunkShotToLogicalRatio` to map AI-detected coordinates back to logical device coordinates [packages/core/src/types.ts:177]().
-   **Validation**: Validates cache configuration inputs to ensure consistent execution [packages/core/src/agent/agent.ts:81]().

For details, see [Caching System and Performance Optimization](#4.6).

**Sources:** [packages/core/src/agent/agent.ts:81-169](), [packages/core/src/types.ts:177]().

## Reporting and Visualization

The reporting system captures execution metadata and visual state to generate debugging reports.
-   **Execution Dump**: The `Agent` maintains a `ReportActionDump` and tracks execution data via a `MetricsCollector` [packages/core/src/agent/agent.ts:152](), [packages/core/src/agent/agent.ts:171]().
-   **Visualization**: Reports are generated using `ReportGenerator` which serializes execution state into HTML [packages/core/src/agent/agent.ts:237](). The `reportHTMLContent` utility function is used to embed dump data into the HTML report [packages/core/src/utils.ts:172-177]().
-   **Metrics**: Collects token usage, time cost, and model info per intent (planning, insight) [packages/core/src/types.ts:36-58]().

For details, see [Reporting and Visualization](#7).

**Sources:** [packages/core/src/agent/agent.ts:152-237](), [packages/core/src/types.ts:36-58](), [packages/core/src/utils.ts:172-177]().

---

# Page: Agent Architecture and Lifecycle

# Agent Architecture and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/dotenv-loader.ts](packages/cli/src/dotenv-loader.ts)
- [packages/cli/src/model-command.ts](packages/cli/src/model-command.ts)
- [packages/cli/tests/unit-test/model-command.test.ts](packages/cli/tests/unit-test/model-command.test.ts)
- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/ai-model/connectivity/run-connectivity-test.ts](packages/core/src/ai-model/connectivity/run-connectivity-test.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/service/index.ts](packages/core/src/service/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/tests/unit-test/connectivity-service-cycle.test.ts](packages/core/tests/unit-test/connectivity-service-cycle.test.ts)
- [packages/core/tests/unit-test/connectivity.test.ts](packages/core/tests/unit-test/connectivity.test.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/service-locate-deeplocate.test.ts](packages/core/tests/unit-test/service-locate-deeplocate.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)

</details>





This page provides a deep dive into the `Agent` class, which serves as the central orchestration layer in Midscene's automation system. The Agent manages the complete lifecycle of automation tasks, from initialization through execution to cleanup, coordinating between platform-specific interfaces, AI services, and task execution engines.

For information about the public API methods exposed by the Agent (`aiAct`, `aiTap`, `aiQuery`, etc.), see [6.1 Core Agent API Methods](). For details on how tasks are planned and executed, see [4.4 Task Execution and Planning System](). For AI model configuration and service integration, see [4.2 AI Model Integration and Service Layer]().

---

## Agent Class Overview

The `Agent` class is the primary interface for all Midscene automation operations. It is a generic class parameterized by the platform interface type:

```typescript
export class Agent<InterfaceType extends AbstractInterface = AbstractInterface>
  implements InsightAPI
{
```
[packages/core/src/agent/agent.ts:144-146]()

The Agent acts as a coordinator, managing:
- **Platform Interface**: Interaction with the underlying device/browser (web, Android, iOS, desktop) via the `interface` property. [packages/core/src/agent/agent.ts:147]()
- **AI Service**: Vision-based element location, extraction, and assertions via the `Service` class. [packages/core/src/agent/agent.ts:149]()
- **Task Execution**: Planning, action execution, and replanning cycles via `TaskExecutor`. [packages/core/src/agent/agent.ts:157]()
- **State Recording**: Comprehensive execution dumps for reporting and debugging via `ReportActionDump`. [packages/core/src/agent/agent.ts:151]()
- **Model Configuration**: Intent-based routing to different AI models via `ModelConfigManager`. [packages/core/src/agent/agent.ts:207]()

**Sources:** [packages/core/src/agent/agent.ts:144-207]()

---

## Agent Architecture Diagram

The following diagram illustrates the relationship between the `Agent` class and its core internal components.

```mermaid
graph TB
    UserCode["User Code / Test Script"]
    
    subgraph AgentClass["Agent&lt;InterfaceType&gt;<br/>packages/core/src/agent/agent.ts"]
        interface["interface: InterfaceType"]
        service["service: Service"]
        taskExecutor["taskExecutor: TaskExecutor"]
        modelConfigManager["modelConfigManager: ModelConfigManager"]
        dump["dump: ReportActionDump"]
        taskCache["taskCache?: TaskCache"]
        reportGenerator["reportGenerator: IReportGenerator"]
        fullActionSpace["fullActionSpace: DeviceAction[]"]
        frozenUIContext["frozenUIContext?: UIContext"]
        metricsCollector["metricsCollector: MetricsCollector"]
    end
    
    subgraph ExternalDeps["External Entities & Types"]
        AbstractInterface["AbstractInterface<br/>packages/core/src/device/index.ts"]
        DeviceAction["DeviceAction<br/>packages/core/src/types.ts"]
        IModelConfig["IModelConfig<br/>@midscene/shared/env"]
        UIContext["UIContext<br/>packages/core/src/types.ts:146"]
    end
    
    UserCode -->|"aiAct()<br/>aiTap()<br/>aiQuery()"| AgentClass
    interface -.implements.-> AbstractInterface
    interface -->|"actionSpace()"| fullActionSpace
    service -->|"contextRetrieverFn"| AgentClass
    taskExecutor -->|"uses"| interface
    taskExecutor -->|"uses"| service
    taskExecutor -->|"reads/writes"| taskCache
    AgentClass -->|"updates"| dump
    AgentClass -->|"generates"| reportGenerator
    modelConfigManager -->|"provides"| IModelConfig
    frozenUIContext -.refers to.-> UIContext
    AgentClass -->|"tracks usage"| metricsCollector
```

**Sources:** [packages/core/src/agent/agent.ts:144-252](), [packages/core/src/agent/tasks.ts:99-154](), [packages/core/src/types.ts:146-183]()

---

## Lifecycle Phases

### 1. Construction Phase

The Agent is instantiated with a platform interface and optional configuration:

```typescript
constructor(interfaceInstance: InterfaceType, opts: AgentOpt = {}) {
```
[packages/core/src/agent/agent.ts:271]()

During construction, the Agent:

1. **Stores the interface**: The platform-specific implementation (Puppeteer, Playwright, Android, etc.). [packages/core/src/agent/agent.ts:272]()
2. **Processes options**: Merges user options with defaults and environment variables like `MIDSCENE_REPLANNING_CYCLE_LIMIT`. [packages/core/src/agent/agent.ts:274-283]()
3. **Initializes ModelConfigManager**: Sets up model routing based on `opts.modelConfig`. [packages/core/src/agent/agent.ts:318-322]()
4. **Creates the Service**: Instantiates `new Service` with a context retriever calling `this.getUIContext()`. [packages/core/src/agent/agent.ts:326-328]()
5. **Sets up Caching**: Processes `cache` option via `processCacheConfig` and creates a `TaskCache` instance if enabled. [packages/core/src/agent/agent.ts:331-342](), [packages/core/src/utils.ts:47-83]()
6. **Builds Action Space**: Retrieves supported actions from the interface and adds common ones like `sleep`. [packages/core/src/agent/agent.ts:344-345]()
7. **Instantiates TaskExecutor**: Creates the engine that will run the plans, passing the interface, service, and action space. [packages/core/src/agent/agent.ts:347-373]()
8. **Initializes Reporting**: Resets the dump and sets up the `ReportGenerator`. [packages/core/src/agent/agent.ts:374-384]()

**Sources:** [packages/core/src/agent/agent.ts:271-385](), [packages/core/src/utils.ts:47-83](), [packages/core/src/agent/task-cache.ts:1-20]()

### 2. Operation Phase

During operation, the Agent exposes public methods (`aiAct`, `aiTap`, `aiQuery`, etc.). Each invocation follows a pattern of:
1. **Building Task Specification**: Converting high-level prompts into executable tasks via `TaskExecutor`. [packages/core/src/agent/tasks.ts:240-260]()
2. **Delegating to TaskExecutor**: Running the plans through the executor's pipeline using `ExecutionSession`. [packages/core/src/agent/tasks.ts:156-184]()
3. **Recording Execution**: Appending `ExecutionDump` data for the visualizer via `appendExecutionDump`. [packages/core/src/agent/agent.ts:444-460]()

**Sources:** [packages/core/src/agent/agent.ts:478-910](), [packages/core/src/agent/tasks.ts:156-184]()

### 3. Destruction Phase

The Agent can be destroyed to release resources:

```typescript
async destroy(): Promise<void> {
```
[packages/core/src/agent/agent.ts:1229]()

During destruction:
1. **Marks agent as destroyed**: Sets `destroyed = true` to prevent further actions. [packages/core/src/agent/agent.ts:1231]()
2. **Destroys the interface**: Calls `interface.destroy()` for platform-specific cleanup (e.g., closing browser). [packages/core/src/agent/agent.ts:1237]()
3. **Persists Reports**: Ensures all execution data is saved to the report file via `ReportGenerator`. [packages/core/src/agent/agent.ts:1279]()

**Sources:** [packages/core/src/agent/agent.ts:1229-1282]()

---

## Core Agent Components

### 1. Platform Interface (`interface`)

The `interface` property holds the platform-specific implementation. All platforms implement the `AbstractInterface` contract. [packages/core/src/agent/agent.ts:147]()

Key responsibilities:
- Provide screenshot capture via `screenshotBase64()`. [packages/core/src/device/index.ts:175]()
- Provide logical viewport size via `size()`. [packages/core/src/device/index.ts:176]()
- Define available actions via `actionSpace()`. [packages/core/src/device/index.ts:177]()

### 2. Service Layer (`service`)

The `Service` instance handles AI-powered vision operations (locate, extract, assert, describe). It is initialized with a context retriever that calls the agent's `getUIContext()`. [packages/core/src/agent/agent.ts:326-328]()

### 3. Task Executor (`taskExecutor`)

The `TaskExecutor` manages the planning and execution pipeline. It coordinates between the AI service and the device interface to execute complex multi-step actions. [packages/core/src/agent/tasks.ts:99-124]()

### 4. Execution Dump System (`dump`)

The `dump` property maintains a `ReportActionDump`, which is a hierarchical record of all operations, including screenshots, timing, and AI usage info. [packages/core/src/agent/agent.ts:151]()

**Sources:** [packages/core/src/agent/agent.ts:144-207](), [packages/core/src/agent/tasks.ts:99-124]()

---

## Agent Component Interaction Flow

The following diagram maps high-level agent methods to internal code entities.

```mermaid
graph TB
    subgraph AgentPublicAPI["Agent Public API<br/>packages/core/src/agent/agent.ts"]
        aiAct["aiAct(prompt, opt)"]
        aiTap["aiTap(locatePrompt, opt)"]
        aiQuery["aiQuery(demand, opt)"]
    end
    
    subgraph InternalCoord["Internal Coordination"]
        getUIContext["getUIContext()<br/>lines 390-407"]
        callActionInActionSpace["callActionInActionSpace()<br/>lines 500-535"]
        appendExecutionDump["appendExecutionDump()<br/>lines 444-460"]
    end
    
    subgraph TaskExecutorMethods["TaskExecutor<br/>packages/core/src/agent/tasks.ts"]
        action["action()<br/>lines 283-578"]
        runPlans["runPlans()<br/>lines 262-280"]
        createTypeQueryExecution["createTypeQueryExecution()<br/>lines 707-779"]
    end
    
    subgraph PlatformAI["Platform & AI Layer"]
        interfaceScreenshot["interface.screenshotBase64()"]
        servicePlan["service (AI planning)"]
        serviceLocate["service (AI locate)"]
    end
    
    aiAct --> action
    aiTap --> callActionInActionSpace
    aiQuery --> createTypeQueryExecution
    
    action --> getUIContext
    runPlans --> getUIContext
    
    getUIContext --> interfaceScreenshot
    action --> servicePlan
    runPlans --> serviceLocate
    
    action --> appendExecutionDump
    runPlans --> appendExecutionDump
```

**Sources:** [packages/core/src/agent/agent.ts:390-910](), [packages/core/src/agent/tasks.ts:262-779]()

---

## State Management

### Context Freezing
The Agent supports freezing the UI context via `frozenUIContext`. When frozen, `getUIContext()` returns the cached state instead of capturing a new screenshot from the device. This ensures consistency across multiple AI operations (e.g., several `aiAssert` calls on the same page state). [packages/core/src/agent/agent.ts:212, 394-396]()

### Cache System Integration
The Agent integrates with `TaskCache` to match natural language prompts to previously planned action sequences. If a cache hit occurs, the agent can skip the AI planning phase and execute the cached YAML workflow directly. [packages/core/src/agent/agent.ts:331-342, 860-878]()

### Replanning Cycles
The `Agent` and `TaskExecutor` implement a replanning loop. If an action fails or the UI state changes unexpectedly, the system uses `ConversationHistory` to provide context to the AI for generating a corrective next step. The limit for these cycles is dynamically determined:
- It can be explicitly set via `AgentOpt.replanningCycleLimit`. [packages/core/src/agent/agent.ts:247]()
- It falls back to `MIDSCENE_REPLANNING_CYCLE_LIMIT` environment variable. [packages/core/src/agent/agent.ts:248-250]()
- Finally, it uses the model adapter's default (e.g., 20 or 40 for UI-TARS). [packages/core/src/agent/agent.ts:251]()

**Sources:** [packages/core/src/agent/agent.ts:212, 245-253, 331-342, 394-396, 860-878](), [packages/core/src/ai-model/workflows/planning/index.ts:1-2]()

---

## Agent Options Configuration

The `AgentOpt` interface defines the constructor configuration. [packages/core/src/agent/agent.ts:271-283]()

| Option | Type | Description |
|--------|------|-------------|
| `generateReport` | `boolean` | If true, a report file will be generated. |
| `persistExecutionDump` | `boolean` | If true, Midscene also writes per-execution JSON dump files alongside the report. |
| `reportFileName` | `string` | The report output name. |
| `autoPrintReportMsg` | `boolean` | If true, report messages will be printed. |
| `cache` | `false \| { id: string; strategy?: 'read-only' \| 'read-write' \| 'write-only'; dir?: string }` | Cache configuration. |
| `aiActContext` | `string` | Background knowledge sent to the AI model during `aiAct()`. |
| `replanningCycleLimit` | `number` | The maximum number of `aiAct` replanning cycles. |
| `waitAfterAction` | `number` | Wait time in milliseconds after each action execution. |
| `onTaskStartTip` | `(tip: string) => void \| Promise<void>` | Optional hook firing before each execution task. |
| `outputFormat` | `'single-html' \| 'html-and-external-assets'` | Controls report generation format. |
| `screenshotShrinkFactor`| `number` | Controls the scaling ratio of screenshots for token reduction. |
| `modelConfig` | `Record<string, string \| number>` | Allows configuring models directly in code. |
| `createOpenAIClient` | `(openai, options) => Promise<OpenAI \| undefined>` | Hook for wrapping the OpenAI client instance. |

**Sources:** [packages/core/src/agent/agent.ts:271-283](), [packages/core/src/types.ts:1-100]()

---

# Page: AI Model Integration and Service Layer

# AI Model Integration and Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/model-config.mdx](apps/site/docs/en/model-config.mdx)
- [apps/site/docs/en/model-debugging-observability.mdx](apps/site/docs/en/model-debugging-observability.mdx)
- [apps/site/docs/zh/model-config.mdx](apps/site/docs/zh/model-config.mdx)
- [apps/site/docs/zh/model-debugging-observability.mdx](apps/site/docs/zh/model-debugging-observability.mdx)
- [packages/core/src/ai-model/model-adapter/chat-completion.ts](packages/core/src/ai-model/model-adapter/chat-completion.ts)
- [packages/core/src/ai-model/model-adapter/types.ts](packages/core/src/ai-model/model-adapter/types.ts)
- [packages/core/src/ai-model/models/default.ts](packages/core/src/ai-model/models/default.ts)
- [packages/core/src/ai-model/models/kimi.ts](packages/core/src/ai-model/models/kimi.ts)
- [packages/core/src/ai-model/service-caller/codex-app-server.ts](packages/core/src/ai-model/service-caller/codex-app-server.ts)
- [packages/core/src/ai-model/service-caller/index.ts](packages/core/src/ai-model/service-caller/index.ts)
- [packages/core/src/ai-model/service-caller/openai-error.ts](packages/core/src/ai-model/service-caller/openai-error.ts)
- [packages/core/src/ai-model/service-caller/request-timeout.ts](packages/core/src/ai-model/service-caller/request-timeout.ts)
- [packages/core/src/ai-model/service-caller/semantic-retry.ts](packages/core/src/ai-model/service-caller/semantic-retry.ts)
- [packages/core/src/ai-model/workflows/planning/custom-planning.ts](packages/core/src/ai-model/workflows/planning/custom-planning.ts)
- [packages/core/tests/unit-test/agent-custom-model.test.ts](packages/core/tests/unit-test/agent-custom-model.test.ts)
- [packages/core/tests/unit-test/ai-judge-order-sensitive.test.ts](packages/core/tests/unit-test/ai-judge-order-sensitive.test.ts)
- [packages/core/tests/unit-test/codex-app-server-provider.test.ts](packages/core/tests/unit-test/codex-app-server-provider.test.ts)
- [packages/core/tests/unit-test/llm-planning-retry.test.ts](packages/core/tests/unit-test/llm-planning-retry.test.ts)
- [packages/core/tests/unit-test/model-adapter.test.ts](packages/core/tests/unit-test/model-adapter.test.ts)
- [packages/core/tests/unit-test/model-adapter/chat-completion.test.ts](packages/core/tests/unit-test/model-adapter/chat-completion.test.ts)
- [packages/core/tests/unit-test/model-adapter/kimi.test.ts](packages/core/tests/unit-test/model-adapter/kimi.test.ts)
- [packages/core/tests/unit-test/service-caller-empty-content.test.ts](packages/core/tests/unit-test/service-caller-empty-content.test.ts)
- [packages/core/tests/unit-test/service-caller-openai-error.test.ts](packages/core/tests/unit-test/service-caller-openai-error.test.ts)
- [packages/core/tests/unit-test/service-caller-reasoning-fallback.test.ts](packages/core/tests/unit-test/service-caller-reasoning-fallback.test.ts)
- [packages/core/tests/unit-test/service-caller-timeout.test.ts](packages/core/tests/unit-test/service-caller-timeout.test.ts)
- [packages/shared/src/env/constants.ts](packages/shared/src/env/constants.ts)
- [packages/shared/src/env/model-config-manager.ts](packages/shared/src/env/model-config-manager.ts)
- [packages/shared/src/env/parse-model-config.ts](packages/shared/src/env/parse-model-config.ts)
- [packages/shared/src/env/types.ts](packages/shared/src/env/types.ts)
- [packages/shared/tests/unit-test/env/decide-model.test.ts](packages/shared/tests/unit-test/env/decide-model.test.ts)
- [packages/shared/tests/unit-test/env/decide-sdk.test.ts](packages/shared/tests/unit-test/env/decide-sdk.test.ts)
- [packages/shared/tests/unit-test/env/global-config-manager.test.ts](packages/shared/tests/unit-test/env/global-config-manager.test.ts)
- [packages/shared/tests/unit-test/env/modle-config-manager.test.ts](packages/shared/tests/unit-test/env/modle-config-manager.test.ts)
- [packages/shared/tests/unit-test/env/parse.test.ts](packages/shared/tests/unit-test/env/parse.test.ts)

</details>



The AI Model Integration and Service Layer provides a unified abstraction for calling vision language models across multiple providers and model families. This layer handles OpenAI-compatible API communication, proxy configuration, observability integration (LangSmith, Langfuse), intent-based model routing, and response parsing with model-family-specific adaptations.

## Core Service Caller Functions

The service layer exposes primary functions for AI communication within `packages/core/src/ai-model/service-caller/index.ts`. These functions abstract the complexities of streaming, retries, and parsing.

-   **`callAI`**: The foundational function for both streaming and non-streaming requests. It manages retries, timeout logic, and returns raw text content along with usage info. [packages/core/src/ai-model/service-caller/index.ts:348-510]()
-   **`callAIWithObjectResponse`**: Wraps `callAI` to parse responses into typed JavaScript objects. It utilizes `parseModelResponseJson` and `extractJSONFromCodeBlock` to handle malformed LLM outputs. [packages/core/src/ai-model/service-caller/index.ts:512-543]()
-   **`callAIWithStringResponse`**: A simplified wrapper for text-only responses, specifically cleaning markdown code blocks from the result. [packages/core/src/ai-model/service-caller/index.ts:545-556]()

All functions route through the `createChatClient` pipeline, which handles client instantiation and proxy setup.

### Data Flow and Execution
The following diagram illustrates the flow from a high-level AI call to the underlying provider execution.

Title: AI Call Execution Flow
```mermaid
graph TB
    subgraph "EntryPoints"
        callAI["callAI()"]
        callAIWithObject["callAIWithObjectResponse()"]
        callAIWithString["callAIWithStringResponse()"]
    end
    
    subgraph "ClientCreation"
        createChatClient["createChatClient(modelConfig)"]
        baseOpenAI["new OpenAI(openAIOptions)"]
        proxyAgent["ProxyAgent / socksDispatcher"]
    end
    
    subgraph "ObservabilityWrappers"
        langsmith["wrapOpenAI (langsmith)"]
        langfuse["observeOpenAI (langfuse)"]
        customWrapper["createOpenAIClient callback"]
    end
    
    subgraph "Execution"
        completion["completion.create()"]
        streamLoop["Stream processing loop"]
        retryLogic["callAiAndParseWithRetry"]
    end
    
    subgraph "ResponseProcessing"
        parseJSON["parseModelResponseJson"]
        AIResponseParseError["AIResponseParseError"]
    end
    
    callAIWithObject --> callAI
    callAIWithString --> callAI
    callAI --> createChatClient
    
    createChatClient --> baseOpenAI
    baseOpenAI --> proxyAgent
    baseOpenAI --> langsmith
    langsmith --> langfuse
    langfuse --> customWrapper
    
    customWrapper --> completion
    completion --> streamLoop
    completion --> retryLogic
    
    callAIWithObject --> parseJSON
    parseJSON --> AIResponseParseError
```
Sources: [packages/core/src/ai-model/service-caller/index.ts:153-165](), [packages/core/src/ai-model/service-caller/index.ts:348-510](), [packages/core/src/ai-model/service-caller/index.ts:512-543](), [packages/core/src/ai-model/service-caller/index.ts:67-69]()

## OpenAI Client Creation and Configuration

The `createChatClient` function builds an OpenAI-compatible client using the following pipeline:

1.  **Proxy Resolution**: Handles HTTP proxy via `undici`'s `ProxyAgent` and SOCKS proxy via `fetch-socks`'s `socksDispatcher`. [packages/core/src/ai-model/service-caller/index.ts:204-228]()
2.  **Base Client Instantiation**: `new OpenAI(openAIOptions)` with API key, base URL, and effective timeout. [packages/core/src/ai-model/service-caller/index.ts:241-266]()
3.  **Observability Wrappers**: Sequential wrapping with LangSmith and Langfuse if enabled via environment variables. [packages/core/src/ai-model/service-caller/index.ts:272-313]()
4.  **Custom Client Hook**: Optional `createOpenAIClient` callback for user-provided client logic. [packages/core/src/ai-model/service-caller/index.ts:315-321]()

### Proxy Configuration
The system supports both HTTP/HTTPS and SOCKS proxies:
-   **HTTP Proxy**: Configured via `MIDSCENE_MODEL_HTTP_PROXY`. [packages/shared/src/env/types.ts:23]()
-   **SOCKS Proxy**: Configured via `MIDSCENE_MODEL_SOCKS_PROXY`. [packages/shared/src/env/types.ts:22]()
-   **Priority**: HTTP proxy takes precedence over SOCKS in `parseOpenaiSdkConfig`. [packages/shared/src/env/parse-model-config.ts:223-224]()

### Observability Integration
Midscene integrates with observability platforms via environment variable toggles:

| Platform | Environment Variable | Code Symbol |
| :--- | :--- | :--- |
| **LangSmith** | `MIDSCENE_LANGSMITH_DEBUG` | `MIDSCENE_LANGSMITH_DEBUG` |
| **Langfuse** | `MIDSCENE_LANGFUSE_DEBUG` | `MIDSCENE_LANGFUSE_DEBUG` |

Sources: [packages/core/src/ai-model/service-caller/index.ts:272-313](), [packages/shared/src/env/types.ts:19-20](), [apps/site/docs/en/model-config.mdx:142-160]()

## Intent-Based Model Configuration

Midscene uses an **intent-based routing system** to dispatch AI calls to different model configurations based on task type. The system manages three intent categories: `default`, `insight`, and `planning`. [packages/shared/src/env/parse-model-config.ts:53-57]()

Title: Intent to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Intent"
        intent_def["'default' (General/Location)"]
        intent_ins["'insight' (VQA / Data)"]
        intent_pla["'planning' (Task Planning)"]
    end

    subgraph "Code Entity Space"
        DEFAULT_KEYS["DEFAULT_MODEL_CONFIG_KEYS"]
        INSIGHT_KEYS["INSIGHT_MODEL_CONFIG_KEYS"]
        PLANNING_KEYS["PLANNING_MODEL_CONFIG_KEYS"]
        manager["ModelConfigManager.getModelConfig(intent)"]
    end

    intent_def --> manager
    intent_ins --> manager
    intent_pla --> manager
    manager --> DEFAULT_KEYS
    manager --> INSIGHT_KEYS
    manager --> PLANNING_KEYS
```
Sources: [packages/shared/src/env/parse-model-config.ts:53-57](), [packages/shared/src/env/model-config-manager.ts:68-87](), [packages/shared/src/env/constants.ts:94-204]()

### Configuration Fallback
The `ModelConfigManager` checks for specific configurations (e.g., `MIDSCENE_PLANNING_MODEL_NAME`). If an intent-specific configuration is missing, it falls back to the default model configuration. [packages/shared/src/env/model-config-manager.ts:68-91](). It also maintains backward compatibility with legacy `OPENAI_API_KEY` via `useLegacyLogic`. [packages/shared/src/env/parse-model-config.ts:190-214]()

## Reasoning and Native Thinking Configuration

Midscene supports model-native thinking (reasoning) for compatible model families (e.g., Doubao, Qwen, Kimi). Configuration is normalized from environment variables like `MIDSCENE_MODEL_REASONING_ENABLED`. [packages/shared/src/env/types.ts:32-37]()

Title: Reasoning Configuration Logic
```mermaid
graph TB
    subgraph "Input Params"
        reasoningEnabled["MIDSCENE_MODEL_REASONING_ENABLED"]
        reasoningEffort["MIDSCENE_MODEL_REASONING_EFFORT"]
        reasoningBudget["MIDSCENE_MODEL_REASONING_BUDGET"]
    end

    subgraph "Processing Logic"
        resolve["parseOpenaiSdkConfig()"]
        family["TModelFamily Check"]
    end

    subgraph "Model Execution"
        doubao["doubao-seed thinking params"]
        qwen["qwen3 reasoning fallback"]
    end

    reasoningEnabled --> resolve
    reasoningEffort --> resolve
    resolve --> family
    family --> doubao
    family --> qwen
```
Sources: [packages/shared/src/env/parse-model-config.ts:246-261](), [packages/core/src/ai-model/service-caller/index.ts:241-268](), [packages/core/tests/unit-test/service-caller-reasoning-fallback.test.ts:229-257]()

### Reasoning Fallback
For certain models like Qwen3, if the primary `content` is empty but `reasoning_content` is present, Midscene can fallback to using the reasoning content as the response to ensure task continuity. [packages/core/tests/unit-test/service-caller-reasoning-fallback.test.ts:79-107]()

## Response Processing and Parsing

The AI service layer provides robust response processing with model-family-aware adaptations.

### JSON Extraction and Normalization
The `parseModelResponseJson` function handles multiple response formats, including markdown code blocks and repairing broken JSON. [packages/core/src/ai-model/service-caller/index.ts:72-73](), [packages/core/tests/unit-test/service-caller-reasoning-fallback.test.ts:140-180]()
-   **AIResponseParseError**: Thrown when LLM response cannot be parsed into the expected format. It preserves the `rawResponse`, `usage`, and `reasoningContent` for debugging. [packages/core/src/ai-model/service-caller/index.ts:5-29]()
-   **Reasoning Content Extraction**: For Qwen models, the parser can extract object responses from `reasoning_content` if the main `content` field is blank. [packages/core/tests/unit-test/service-caller-reasoning-fallback.test.ts:140-180]()

### Error Handling
The `AIResponseParseError` class is thrown when parsing fails. It preserves the `usage` (token count) and the `rawResponse` string, allowing the framework to record costs and debug info even for failed attempts. [packages/core/src/ai-model/service-caller/index.ts:5-26]()

## Request Timeout and Retries

Midscene implements a custom timeout and retry mechanism to ensure reliability.

-   **Hard Timeout**: Controlled via `MIDSCENE_MODEL_TIMEOUT` (default 180s). The framework uses `AbortSignal` to terminate hung requests, covering the full request lifecycle. [packages/core/src/ai-model/service-caller/request-timeout.ts:37-42](), [apps/site/docs/en/model-config.mdx:23]()
-   **Retries**: Configured via `MIDSCENE_MODEL_RETRY_COUNT` (default 1). Midscene handles retries at the service layer (via `callAiAndParseWithRetry`) rather than the OpenAI SDK layer to provide a unified failure summary. [packages/core/src/ai-model/service-caller/index.ts:118-151](), [apps/site/docs/en/model-config.mdx:25]()

## Codex App Server Integration

Midscene supports calling models via the Codex App Server (using `codex://app-server` as the base URL). This mode uses `stdio` to communicate with the `codex` CLI, leveraging OAuth sessions instead of static API keys. [apps/site/docs/en/model-config.mdx:12-15]()

-   **Implementation**: The `callAIWithCodexAppServer` function handles execution via local CLI processes using JSON-RPC. [packages/core/src/ai-model/service-caller/codex-app-server.ts:150-153]()
-   **Usage**: Triggered when `MIDSCENE_MODEL_BASE_URL` is set to `codex://app-server`. [apps/site/docs/en/model-config.mdx:12]()

Sources: [apps/site/docs/en/model-config.mdx:12-35](), [packages/core/src/ai-model/service-caller/codex-app-server.ts:150-153](), [packages/core/src/ai-model/service-caller/request-timeout.ts:37-60]()

---

# Page: Vision-Based Element Location System

# Vision-Based Element Location System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agent/task-builder.ts](packages/core/src/agent/task-builder.ts)
- [packages/core/src/agent/utils.ts](packages/core/src/agent/utils.ts)
- [packages/core/src/ai-model/shared/model-locate-result/factory.ts](packages/core/src/ai-model/shared/model-locate-result/factory.ts)
- [packages/core/src/ai-model/shared/model-locate-result/index.ts](packages/core/src/ai-model/shared/model-locate-result/index.ts)
- [packages/core/src/ai-model/shared/model-locate-result/parse.ts](packages/core/src/ai-model/shared/model-locate-result/parse.ts)
- [packages/core/src/ai-model/shared/model-locate-result/pixel-bbox-mapper.ts](packages/core/src/ai-model/shared/model-locate-result/pixel-bbox-mapper.ts)
- [packages/core/src/ai-model/shared/model-locate-result/prompt-spec.ts](packages/core/src/ai-model/shared/model-locate-result/prompt-spec.ts)
- [packages/core/src/ai-model/shared/model-locate-result/types.ts](packages/core/src/ai-model/shared/model-locate-result/types.ts)
- [packages/core/src/ai-model/workflows/planning/locate-normalization.ts](packages/core/src/ai-model/workflows/planning/locate-normalization.ts)
- [packages/core/tests/unit-test/bbox-locate-cache.test.ts](packages/core/tests/unit-test/bbox-locate-cache.test.ts)
- [packages/core/tests/unit-test/locate-normalization.test.ts](packages/core/tests/unit-test/locate-normalization.test.ts)
- [packages/core/tests/unit-test/locate-result-adapter.test.ts](packages/core/tests/unit-test/locate-result-adapter.test.ts)
- [packages/core/tests/unit-test/service-describe.test.ts](packages/core/tests/unit-test/service-describe.test.ts)
- [packages/core/tests/unit-test/task-builder.test.ts](packages/core/tests/unit-test/task-builder.test.ts)
- [packages/shared/src/extractor/dom-util.ts](packages/shared/src/extractor/dom-util.ts)
- [packages/shared/src/extractor/index.ts](packages/shared/src/extractor/index.ts)
- [packages/shared/src/extractor/locator.ts](packages/shared/src/extractor/locator.ts)
- [packages/shared/src/extractor/util.ts](packages/shared/src/extractor/util.ts)
- [packages/shared/src/extractor/web-extractor.ts](packages/shared/src/extractor/web-extractor.ts)
- [packages/shared/src/img/box-select.ts](packages/shared/src/img/box-select.ts)
- [packages/shared/src/img/index.ts](packages/shared/src/img/index.ts)
- [packages/shared/src/img/info.ts](packages/shared/src/img/info.ts)
- [packages/shared/src/img/transform.ts](packages/shared/src/img/transform.ts)
- [packages/shared/src/types/index.ts](packages/shared/src/types/index.ts)
- [packages/shared/tests/unit-test/generate-element-by-rect.test.ts](packages/shared/tests/unit-test/generate-element-by-rect.test.ts)
- [packages/shared/tests/unit-test/image/__snapshots__/index.test.ts.snap](packages/shared/tests/unit-test/image/__snapshots__/index.test.ts.snap)
- [packages/shared/tests/unit-test/image/index.test.ts](packages/shared/tests/unit-test/image/index.test.ts)
- [packages/shared/tests/unit-test/locator-svg-multiple.test.ts](packages/shared/tests/unit-test/locator-svg-multiple.test.ts)
- [packages/shared/tests/unit-test/locator-svg-xpath-index-issue.test.ts](packages/shared/tests/unit-test/locator-svg-xpath-index-issue.test.ts)
- [packages/shared/tests/unit-test/locator.test.ts](packages/shared/tests/unit-test/locator.test.ts)
- [packages/shared/tests/unit-test/node-cache.test.ts](packages/shared/tests/unit-test/node-cache.test.ts)
- [packages/shared/tests/unit-test/transform.test.ts](packages/shared/tests/unit-test/transform.test.ts)
- [packages/visualizer/src/utils/highlight-element.ts](packages/visualizer/src/utils/highlight-element.ts)
- [packages/web-integration/tests/ai/fixtures/iframe-child.html](packages/web-integration/tests/ai/fixtures/iframe-child.html)
- [packages/web-integration/tests/ai/fixtures/iframe-test.html](packages/web-integration/tests/ai/fixtures/iframe-test.html)
- [packages/web-integration/tests/ai/web/puppeteer/iframe-xpath.test.ts](packages/web-integration/tests/ai/web/puppeteer/iframe-xpath.test.ts)
- [packages/web-integration/tests/unit-test/__snapshots__/web-extractor.test.ts.snap](packages/web-integration/tests/unit-test/__snapshots__/web-extractor.test.ts.snap)
- [packages/web-integration/tests/unit-test/fixtures/web-extractor/index.html](packages/web-integration/tests/unit-test/fixtures/web-extractor/index.html)
- [packages/web-integration/tests/unit-test/web-extractor.test.ts](packages/web-integration/tests/unit-test/web-extractor.test.ts)

</details>



## Purpose and Scope

This document describes Midscene's vision-based element location system, which enables UI automation by identifying elements in screenshots using AI vision models. The system operates on a pure visual approach (screenshots only) without relying on DOM structures, making it platform-agnostic and capable of working across web, mobile, and desktop environments. [packages/core/src/agent/task-builder.ts:124-147](), [packages/shared/src/extractor/locator.ts:157-182]()

The system features a robust pipeline that handles different model families (GPT-4o, Qwen2.5-VL, UI-TARS), adapts their varied bounding box (bbox) formats, and implements a multi-tier strategy to ensure high precision and reliability. [packages/core/src/ai-model/workflows/planning/locate-normalization.ts:13-25](), [packages/core/src/ai-model/prompt/llm-locator.ts:6-15]()

**Key capabilities:**
- **Pure Vision Localization:** Locate UI elements using natural language descriptions based solely on image input via `AiLocateElement`. [packages/core/src/ai-model/prompt/llm-locator.ts:19-23]()
- **Bbox Adaptation:** Normalize coordinates from various model families (normalized [0,1], [0,1000], pixel-based, or point-based) into a standard pixel-rect format. [packages/core/tests/unit-test/locate-result-adapter.test.ts:20-31](), [packages/core/tests/unit-test/locate-result-adapter.test.ts:46-57]()
- **Four-Tier Fallback Strategy:** Orchestrates location via plan-provided coordinates, XPath matching, local cache, and fresh AI localization calls. [packages/core/src/agent/task-builder.ts:244-275]()
- **Deep Locate Strategy:** A two-phase approach that identifies a broader section and then zooms in for precise element detection. [packages/core/src/ai-model/prompt/llm-section-locator.ts:21-24]()

**Sources:** [packages/core/src/agent/task-builder.ts:124-147](), [packages/core/src/ai-model/workflows/planning/locate-normalization.ts:13-25](), [packages/core/src/ai-model/prompt/llm-locator.ts:6-15](), [packages/shared/src/extractor/locator.ts:157-182]()

## Architecture Overview

The vision-based location system transforms natural language queries into precise screen coordinates. It bridges the "Natural Language Space" (user intent) to the "Code Entity Space" (pixel-based `Rect` and `Point`).

### Vision Pipeline Data Flow

The diagram below illustrates the flow from a user prompt to the final coordinate calculation.

```mermaid
graph TB
    UserQuery["User Query (DetailedLocateParam)<br/>'Submit button'"]
    TaskBuilder["TaskBuilder.createLocateTask()<br/>task-builder.ts:311"]
    
    subgraph "Phase 1: Pre-Execution Checks"
        PlanHit["matchElementFromPlan()<br/>utils.ts:29"]
        CacheHit["matchElementFromCache()<br/>utils.ts:28"]
    end
    
    subgraph "Phase 2: AI Localization"
        LocateCall["Service.locate()<br/>service/index.ts"]
        PromptBuilder["findElementPrompt()<br/>llm-locator.ts:54"]
        ResultAdapter["LocateResultAdapter<br/>model-locate-result/types.ts"]
    end
    
    subgraph "Phase 3: Coordinate Normalization"
        PixelBbox["adaptPlanningParamToPixelBbox()<br/>locate-normalization.ts:63"]
        GenElement["generateElementByRect()<br/>dom-util.ts:196"]
        LogicalMap["transformLogicalElementToScreenshot()<br/>utils.ts:34"]
    end
    
    UserQuery --> TaskBuilder
    TaskBuilder --> PlanHit
    PlanHit -- "Miss" --> CacheHit
    CacheHit -- "Miss" --> LocateCall
    
    LocateCall --> PromptBuilder
    LocateCall --> ResultAdapter
    ResultAdapter --> PixelBbox
    PixelBbox --> GenElement
    GenElement --> LogicalMap
    LogicalMap --> FinalResult["LocateResultElement<br/>{ rect, center, description }"]
```

**Sources:** [packages/core/src/agent/task-builder.ts:244-275](), [packages/core/src/ai-model/workflows/planning/locate-normalization.ts:61-67](), [packages/shared/src/extractor/dom-util.ts:196-231](), [packages/core/src/ai-model/prompt/llm-locator.ts:54-55](), [packages/core/src/agent/utils.ts:28-29](), [packages/core/src/agent/utils.ts:34-35]()

## Bbox Adaptation System

Midscene supports a wide array of model families, each with its own coordinate output format. The `createLocateResultAdapter` factory generates adapters that handle normalization and coordinate order. [packages/core/src/ai-model/shared/model-locate-result/factory.ts:1-10]()

### Supported Model Formats

| Model Family | Format | Range | Implementation |
| :--- | :--- | :--- | :--- |
| **Qwen-VL / GLM-V** | `[x1, y1, x2, y2]` | [0, 1000] | `normalizedBy: 1000` [packages/core/tests/unit-test/locate-result-adapter.test.ts:20-31]() |
| **Normalized 0-1** | `[x, y, w, h]` or `[x1, y1, x2, y2]` | [0, 1] | `normalizedBy: 1` [packages/core/tests/unit-test/locate-result-adapter.test.ts:46-57]() |
| **Point-Based** | `[x, y]` or `[y, x]` | Variable | `shape: 'point'` [packages/core/tests/unit-test/locate-result-adapter.test.ts:59-74]() |
| **Pixel-Based** | `[x1, y1, x2, y2]` | Image Size | `pixelBboxToRect` [packages/core/src/ai-model/workflows/grounding/locate-result-rect.ts:3-10]() |

**Sources:** [packages/core/tests/unit-test/locate-result-adapter.test.ts:20-98](), [packages/core/src/ai-model/prompt/llm-locator.ts:25-31](), [packages/core/src/ai-model/shared/model-locate-result/factory.ts:1-10](), [packages/core/src/ai-model/workflows/grounding/locate-result-rect.ts:3-10]()

## Four-Tier Fallback Strategy

The `TaskBuilder` implements a prioritized fallback strategy to resolve elements efficiently. [packages/core/src/agent/task-builder.ts:244-275]()

| Tier | Strategy | Mechanism |
| :--- | :--- | :--- |
| **1** | **Plan Hit** | If the planning model already provided a `locatedPixelBbox`, `matchElementFromPlan` uses it directly. [packages/core/src/agent/task-builder.ts:333-335](), [packages/core/src/ai-model/workflows/planning/locate-normalization.ts:61-67]() |
| **2** | **XPath** | For web platforms, the system attempts to find the element using stable XPaths generated by `getElementXpath`. [packages/shared/src/extractor/locator.ts:157-182]() |
| **3** | **Cache** | `matchElementFromCache` checks if a similar prompt was recently resolved at the same visual location. [packages/core/src/agent/task-builder.ts:340-345]() |
| **4** | **AI Locate** | If all else fails, the system triggers a fresh AI vision call via `service.locate`. [packages/core/src/agent/task-builder.ts:352-360]()

### Cache Synchronization
When a "Plan Hit" or "AI Locate" succeeds, the system calls `interfaceInstance.cacheFeatureForPoint` to update the local cache with the element's XPath and text features, ensuring subsequent runs can use Tier 2 or 3. [packages/core/tests/unit-test/bbox-locate-cache.test.ts:211-213]()

**Sources:** [packages/core/src/agent/task-builder.ts:330-370](), [packages/core/src/ai-model/workflows/planning/locate-normalization.ts:13-70](), [packages/shared/src/extractor/locator.ts:157-182](), [packages/core/tests/unit-test/bbox-locate-cache.test.ts:168-216]()

## Implementation of Platform Grounding

To bridge vision back to code execution, Midscene translates model bounding boxes into `LocateResultElement` entities containing pixel coordinates and an AI-generated description. [packages/shared/src/extractor/dom-util.ts:226-231]()

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserPrompt["DetailedLocateParam.prompt<br/>'orange button'"]
        SystemRole["systemPromptToLocateElement()<br/>llm-locator.ts:6"]
    end

    subgraph "AI_Decision_Space"
        LocateLogic["TaskBuilder.handleLocatePlan()<br/>task-builder.ts:208"]
        ModelRun["ModelRuntime.adaptPlanningParamToPixelBbox()<br/>pixel-bbox-mapper.ts:10"]
    end

    subgraph "Code_Entity_Space"
        Rect["Rect<br/>{left, top, width, height}"]
        Point["Point<br/>[centerX, centerY]"]
        LocateResult["LocateResultElement<br/>types.ts:16"]
    end

    UserPrompt --> LocateLogic
    SystemRole --> LocateLogic
    LocateLogic --> ModelRun
    ModelRun --> Rect
    Rect --> Point
    Point --> LocateResult
    LocateResult --> DeviceAction["DeviceAction.call()<br/>task-builder.ts:282"]
```

**Sources:** [packages/core/src/agent/task-builder.ts:208-214](), [packages/core/src/agent/task-builder.ts:282-290](), [packages/shared/src/extractor/dom-util.ts:196-231](), [packages/core/src/ai-model/prompt/llm-locator.ts:6-15](), [packages/core/src/ai-model/shared/model-locate-result/pixel-bbox-mapper.ts:10-12]()

## Coordinate Systems and Transformations

The system must handle multiple coordinate spaces:
1.  **Logical Space:** The coordinate system used by the platform (e.g., web logical pixels). [packages/core/src/agent/task-builder.ts:35-36]()
2.  **Screenshot Space:** The actual pixel dimensions of the captured image, which may be scaled by DPR. [packages/core/src/agent/task-builder.ts:34-35]()
3.  **Model Space:** Normalized ranges like [0, 1000] used by specific VLM families. [packages/core/tests/unit-test/locate-result-adapter.test.ts:20-31]()

The `transformLogicalElementToScreenshot` and `transformLogicalRectToScreenshotRect` functions are used to bridge these spaces during the location process. [packages/core/src/agent/task-builder.ts:34-36]()

**Sources:** [packages/core/src/agent/task-builder.ts:30-37](), [packages/core/tests/unit-test/locate-result-adapter.test.ts:20-57](), [packages/shared/src/extractor/util.ts:131-171]()

---

# Page: Task Execution and Planning System

# Task Execution and Planning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/report/src/components/store/index.tsx](apps/report/src/components/store/index.tsx)
- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/agent/ui-utils.ts](packages/core/src/agent/ui-utils.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/ai-model/prompt/planning/index.ts](packages/core/src/ai-model/prompt/planning/index.ts)
- [packages/core/src/ai-model/prompt/planning/multi-turn-example.ts](packages/core/src/ai-model/prompt/planning/multi-turn-example.ts)
- [packages/core/src/ai-model/prompt/planning/planning-response-example.ts](packages/core/src/ai-model/prompt/planning/planning-response-example.ts)
- [packages/core/src/ai-model/prompt/planning/system-prompt.ts](packages/core/src/ai-model/prompt/planning/system-prompt.ts)
- [packages/core/src/ai-model/workflows/grounding/planning-action-locate.ts](packages/core/src/ai-model/workflows/grounding/planning-action-locate.ts)
- [packages/core/src/ai-model/workflows/planning/index.ts](packages/core/src/ai-model/workflows/planning/index.ts)
- [packages/core/src/ai-model/workflows/planning/standard-planning-parser.ts](packages/core/src/ai-model/workflows/planning/standard-planning-parser.ts)
- [packages/core/src/ai-model/workflows/planning/standard-planning.ts](packages/core/src/ai-model/workflows/planning/standard-planning.ts)
- [packages/core/src/ai-model/workflows/planning/types.ts](packages/core/src/ai-model/workflows/planning/types.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/task-runner.ts](packages/core/src/task-runner.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/tests/unit-test/aiaction-cacheable.test.ts](packages/core/tests/unit-test/aiaction-cacheable.test.ts)
- [packages/core/tests/unit-test/conversation-history.test.ts](packages/core/tests/unit-test/conversation-history.test.ts)
- [packages/core/tests/unit-test/custom-planning.test.ts](packages/core/tests/unit-test/custom-planning.test.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/model-adapter/auto-glm/planning-messages.test.ts](packages/core/tests/unit-test/model-adapter/auto-glm/planning-messages.test.ts)
- [packages/core/tests/unit-test/model-adapter/auto-glm/planning.test.ts](packages/core/tests/unit-test/model-adapter/auto-glm/planning.test.ts)
- [packages/core/tests/unit-test/model-adapter/ui-tars/planning-response-parser.test.ts](packages/core/tests/unit-test/model-adapter/ui-tars/planning-response-parser.test.ts)
- [packages/core/tests/unit-test/model-adapter/ui-tars/planning.test.ts](packages/core/tests/unit-test/model-adapter/ui-tars/planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/planning/action-description.test.ts](packages/core/tests/unit-test/prompt/planning/action-description.test.ts)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/standard-planning-parser.test.ts](packages/core/tests/unit-test/standard-planning-parser.test.ts)
- [packages/core/tests/unit-test/task-executor-concurrency.test.ts](packages/core/tests/unit-test/task-executor-concurrency.test.ts)
- [packages/core/tests/unit-test/task-runner/index.test.ts](packages/core/tests/unit-test/task-runner/index.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)
- [packages/visualizer/src/utils/replay-scripts.ts](packages/visualizer/src/utils/replay-scripts.ts)
- [packages/web-integration/tests/ai/web/playwright/report-replay-all.spec.ts](packages/web-integration/tests/ai/web/playwright/report-replay-all.spec.ts)

</details>



The Task Execution and Planning System is the core orchestration layer in Midscene that translates natural language instructions into executable UI actions. This system handles multi-turn AI planning, converts AI-generated plans into concrete device actions, executes those actions, and manages replanning cycles when tasks fail or require iteration.

## System Architecture

The Task Execution and Planning System consists of three primary components: `TaskExecutor`, `TaskBuilder`, and `TaskRunner`, which work together to execute natural language instructions.

Title: Task Execution Architecture
```mermaid
graph TB
    subgraph "Agent Layer"
        Agent["Agent [packages/core/src/agent/agent.ts]"]
    end
    
    subgraph "Task Execution Layer"
        TaskExecutor["TaskExecutor [packages/core/src/agent/tasks.ts]"]
        ExecutionSession["ExecutionSession [packages/core/src/agent/execution-session.ts]"]
        TaskRunner["TaskRunner [packages/core/src/task-runner.ts]"]
    end
    
    subgraph "Task Building Layer"
        TaskBuilder["TaskBuilder [packages/core/src/agent/task-builder.ts]"]
    end
    
    subgraph "Planning Layer"
        PlanningWorkflow["Planning Workflow [packages/core/src/ai-model/workflows/planning]"]
        ConversationHistory["ConversationHistory [packages/core/src/ai-model/index.ts]"]
    end
    
    subgraph "Service Layer"
        Service["Service [packages/core/src/service/index.ts]"]
    end
    
    subgraph "Device Layer"
        AbstractInterface["AbstractInterface [packages/core/src/device/index.ts]"]
        DeviceAction["DeviceAction[] [packages/core/src/types.ts]"]
    end
    
    Agent --> TaskExecutor
    TaskExecutor --> ExecutionSession
    ExecutionSession --> TaskRunner
    
    TaskExecutor --> PlanningWorkflow
    TaskExecutor --> TaskBuilder
    TaskExecutor --> ConversationHistory
    
    TaskBuilder --> Service
    TaskBuilder --> DeviceAction
    
    TaskExecutor --> AbstractInterface
    Service --> AbstractInterface
```

**Key Components:**

| Component | File Location | Responsibility |
|-----------|---------------|----------------|
| `TaskExecutor` | [packages/core/src/agent/tasks.ts:100-155]() | Orchestrates planning cycles, manages replanning limits, and executes task sequences. |
| `TaskBuilder` | [packages/core/src/agent/task-builder.ts:124-147]() | Converts `PlanningAction` to `ExecutionTask` and handles element location fallbacks. |
| `TaskRunner` | [packages/core/src/task-runner.ts:65-102]() | Manages the execution state and lifecycle of a list of `ExecutionTask` objects. |
| `ExecutionSession` | [packages/core/src/agent/execution-session.ts:1-1]() | A specialized runner wrapper that manages the lifecycle of a single user-initiated action (e.g., one `aiAct` call). |

**Sources:** [packages/core/src/agent/tasks.ts:100-155](), [packages/core/src/agent/task-builder.ts:124-147](), [packages/core/src/task-runner.ts:65-102](), [packages/core/src/agent/agent.ts:159-159]()

## Planning System

The planning system generates structured action sequences from natural language instructions using AI models. The logic is primarily housed in the `planning` workflow and supporting prompt utilities.

Title: Planning Implementation Routing
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserInstruction["User Instruction [string]"]
        UIContext["UIContext [packages/core/src/types.ts]"]
        ConvHistory["ConversationHistory [packages/core/src/ai-model/index.ts]"]
    end
    
    subgraph "Model Config Router [packages/core/src/agent/agent.ts]"
        resolveModelRuntime["Agent.aiAct() [packages/core/src/agent/agent.ts:300-300]"]
    end
    
    subgraph "Code Entity Space"
        standardPlan["standardPlan() [packages/core/src/ai-model/workflows/planning/index.ts:6-6]"]
        PlanningAIResponse["PlanningAIResponse [packages/core/src/types.ts:29-31]"]
        parseStandardPlanningResponse["parseStandardPlanningResponse() [packages/core/src/ai-model/workflows/planning/standard-planning-parser.ts:10-10]"]
    end
    
    UserInstruction --> resolveModelRuntime
    UIContext --> resolveModelRuntime
    ConvHistory --> resolveModelRuntime
    
    resolveModelRuntime --> standardPlan
    standardPlan --> parseStandardPlanningResponse
    parseStandardPlanningResponse --> PlanningAIResponse
```

### Planning Lifecycle and Configuration

The system uses specific prompts to guide the AI in generating executable plans. For standard models, the system constructs prompts based on the available `actionSpace` and user context.

**Key features:**
- **Action Schema Integration:** The system identifies locator fields within action schemas using `findAllMidsceneLocatorField` to determine where AI-driven element discovery is required [packages/core/src/agent/task-builder.ts:225-231]().
- **XML Response Parsing:** Planning responses are parsed from XML tags including `<planning>`, `<memory>`, `<log>`, and `<action-type>` via `parseStandardPlanningResponse` [packages/core/src/ai-model/workflows/planning/standard-planning-parser.ts:10-10]().
- **Action Guidelines:** Prompts include specific instructions for complex UI interactions, such as using `Swipe` for sliders or `CursorMove` for precise text editing [packages/core/tests/unit-test/prompt/prompt.test.ts:51-64]().
- **Replanning Limits:** The system enforces limits on replanning cycles, using `MIDSCENE_REPLANNING_CYCLE_LIMIT` from the environment [packages/core/src/agent/agent.ts:69-69]().
- **Execution Feedback:** Large action outputs (e.g., ADB shell stdout) are truncated to a maximum of 500 characters via `truncatePlanningFeedback` to prevent context window overflow [packages/core/src/agent/tasks.ts:88-97]().

**Sources:** [packages/core/src/agent/task-builder.ts:225-231](), [packages/core/src/agent/tasks.ts:88-97](), [packages/core/tests/unit-test/prompt/prompt.test.ts:51-64](), [packages/core/src/agent/agent.ts:69-69](), [packages/core/src/ai-model/workflows/planning/standard-planning-parser.ts:10-10]()

## Task Conversion Pipeline

The `TaskBuilder` converts high-level `PlanningAction` objects into executable `ExecutionTask` objects with concrete element locations.

### Element Location Fallback Strategy

The `TaskBuilder` implements a multi-tier fallback strategy for locating UI elements:

1.  **Tier 1: Plan-provided bbox:** If the planning model provides coordinates (e.g., via `locatedPixelBbox` in `PlanningLocateParam`), `TaskBuilder` uses them directly [packages/core/src/agent/task-builder.ts:31-31](), [packages/core/src/agent/task-builder.ts:334-340]().
2.  **Tier 2: Element cache:** Uses `matchElementFromCache` within the `TaskBuilder` to find elements by cached visual features if the operation is cacheable [packages/core/src/agent/task-builder.ts:32-32]().
3.  **Tier 3: AI locate:** If no cache hit or bbox is available, it initiates a `locate` request via `this.service.locate` [packages/core/src/agent/task-builder.ts:328-333]().

### Action Conversion

Non-locate actions are converted by looking up the action definition in the provided `actionSpace`:

1.  **Action lookup:** Find matching `DeviceAction` by name using `findActionInActionSpaceOrThrow` [packages/core/src/agent/task-builder.ts:222-222]().
2.  **Locate injection:** `TaskBuilder` scans the action's `paramSchema` for locator fields [packages/core/src/agent/task-builder.ts:225-226](). It then creates a `Locate` task for each identified field to ensure coordinates are resolved before the action runs [packages/core/src/agent/task-builder.ts:244-248]().
3.  **Coordinate Transformation:** Logical coordinates from the device are mapped to screenshot coordinates (and vice versa) using `transformLogicalElementToScreenshot` [packages/core/src/agent/task-builder.ts:34-34]().

**Sources:** [packages/core/src/agent/task-builder.ts:31-36](), [packages/core/src/agent/task-builder.ts:222-248](), [packages/core/src/agent/task-builder.ts:328-340]()

## Replanning and Conversation History

Replanning enables the AI to iteratively refine its approach when initial plans fail or require adjustment.

### ConversationHistory

The `ConversationHistory` class (referenced in `tasks.ts`) manages the state across multiple planning turns:
- **Memories:** Stores information extracted during execution using the `<memory>` tag defined in planning prompts [packages/core/src/ai-model/prompt/planning/multi-turn-example.ts:1-1]().
- **Action Feedback:** The `TaskExecutor` captures action results and appends them as feedback for the next planning round [packages/core/src/agent/tasks.ts:220-223]().

### Replanning Loop

The main replanning loop is orchestrated within the `TaskExecutor.aiAct` implementation:
1.  **Context Retrieval:** Get the latest UI context (screenshot, tree) via `this.service.contextRetrieverFn` [packages/core/src/agent/tasks.ts:172-173]().
2.  **Plan Call:** Execute the planning LLM call (e.g., `standardPlan`) [packages/core/src/ai-model/workflows/planning/index.ts:6-6]().
3.  **Task Execution:** Run the generated tasks through an `ExecutionSession` and collect feedback [packages/core/src/agent/tasks.ts:168-183]().
4.  **Loop Termination:** The loop continues until the AI emits a `Finished` plan or the `replanningCycleLimit` is reached [packages/core/src/agent/tasks.ts:116-116]().

**Sources:** [packages/core/src/ai-model/prompt/planning/multi-turn-example.ts:1-1](), [packages/core/src/agent/tasks.ts:168-183](), [packages/core/src/agent/tasks.ts:220-223](), [packages/core/src/ai-model/workflows/planning/index.ts:6-6](), [packages/core/src/agent/tasks.ts:116-116]()

## Task Execution and Context

The `TaskExecutor` and `TaskRunner` manage the flow of execution.

- **Wait After Action:** The system waits for a configurable period (`waitAfterAction`) after each action to allow the UI to stabilize [packages/core/src/agent/tasks.ts:118-118]().
- **Coordinate Integrity:** `TaskBuilder` validates locate results via `invalidLocateElementReason` to ensure coordinates are finite and rect sizes are positive before execution [packages/core/src/agent/task-builder.ts:52-72]().
- **Progress Tracking:** The `TaskRunner` emits events for task lifecycle transitions (`start`, `finish`, `error`, `cancel`) [packages/core/src/task-runner.ts:29-40]().

Title: Action to Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query (e.g. 'Click the login button')"]
    end

    subgraph "Code Entity Space"
        AgentAct["Agent.aiAct() [packages/core/src/agent/agent.ts:300-300]"]
        TaskExec["TaskExecutor.aiAct() [packages/core/src/agent/tasks.ts:260-260]"]
        StandardPlan["standardPlan() [packages/core/src/ai-model/workflows/planning/index.ts:6-6]"]
        TBuilder["TaskBuilder.build() [packages/core/src/agent/task-builder.ts:150-150]"]
        TRunner["TaskRunner.run() [packages/core/src/task-runner.ts:300-300]"]
        DeviceCall["AbstractInterface.actionSpace() [packages/core/src/device/index.ts:176-176]"]
    end

    UserQuery --> AgentAct
    AgentAct --> TaskExec
    TaskExec --> StandardPlan
    StandardPlan --> TBuilder
    TBuilder --> TRunner
    TRunner --> DeviceCall
```

**Sources:** [packages/core/src/agent/task-builder.ts:52-72](), [packages/core/src/agent/tasks.ts:118-118](), [packages/core/src/task-runner.ts:29-40]()

---

# Page: YAML Script System

# YAML Script System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/automate-with-scripts-in-yaml.mdx](apps/site/docs/en/automate-with-scripts-in-yaml.mdx)
- [apps/site/docs/zh/automate-with-scripts-in-yaml.mdx](apps/site/docs/zh/automate-with-scripts-in-yaml.mdx)
- [packages/cli/src/batch-runner.ts](packages/cli/src/batch-runner.ts)
- [packages/cli/src/create-yaml-player.ts](packages/cli/src/create-yaml-player.ts)
- [packages/cli/tests/unit-test/batch-runner.test.ts](packages/cli/tests/unit-test/batch-runner.test.ts)
- [packages/cli/tests/unit-test/create-yaml-player.test.ts](packages/cli/tests/unit-test/create-yaml-player.test.ts)
- [packages/core/src/yaml.ts](packages/core/src/yaml.ts)
- [packages/core/src/yaml/player.ts](packages/core/src/yaml/player.ts)
- [packages/core/src/yaml/utils.ts](packages/core/src/yaml/utils.ts)
- [packages/core/tests/unit-test/agent-scroll-compat.test.ts](packages/core/tests/unit-test/agent-scroll-compat.test.ts)
- [packages/core/tests/unit-test/locate-multimodal-regression.test.ts](packages/core/tests/unit-test/locate-multimodal-regression.test.ts)
- [packages/core/tests/unit-test/player-action-dispatch.test.ts](packages/core/tests/unit-test/player-action-dispatch.test.ts)
- [packages/core/tests/unit-test/yaml-player-output.test.ts](packages/core/tests/unit-test/yaml-player-output.test.ts)
- [packages/harmony/src/agent.ts](packages/harmony/src/agent.ts)
- [packages/harmony/tests/unit-test/agent.test.ts](packages/harmony/tests/unit-test/agent.test.ts)
- [packages/web-integration/src/puppeteer/agent-launcher.ts](packages/web-integration/src/puppeteer/agent-launcher.ts)
- [packages/web-integration/tests/ai/web/puppeteer/utils.ts](packages/web-integration/tests/ai/web/puppeteer/utils.ts)
- [packages/web-integration/tests/ai/web/puppeteer/yaml-player.test.ts](packages/web-integration/tests/ai/web/puppeteer/yaml-player.test.ts)
- [packages/web-integration/tests/unit-test/puppeteer/agent-launcher.test.ts](packages/web-integration/tests/unit-test/puppeteer/agent-launcher.test.ts)
- [packages/web-integration/tests/unit-test/yaml/__snapshots__/player.test.ts.snap](packages/web-integration/tests/unit-test/yaml/__snapshots__/player.test.ts.snap)
- [packages/web-integration/tests/unit-test/yaml/__snapshots__/utils.test.ts.snap](packages/web-integration/tests/unit-test/yaml/__snapshots__/utils.test.ts.snap)
- [packages/web-integration/tests/unit-test/yaml/player.test.ts](packages/web-integration/tests/unit-test/yaml/player.test.ts)
- [packages/web-integration/tests/unit-test/yaml/utils.test.ts](packages/web-integration/tests/unit-test/yaml/utils.test.ts)

</details>



The YAML script system provides a declarative way to define automation tasks in Midscene. It allows developers and non-developers to focus on the automation flow rather than the underlying testing framework. This system enables writing automation scripts for smoke tests or key user path verification without needing to learn complex APIs [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:5-8](). The system is centered around the `ScriptPlayer` class, which orchestrates execution across various platforms including web, mobile, and desktop [packages/core/src/yaml/player.ts:136-159]().

## Script File Structure

A standard `.yaml` script file describes the target environment, AI agent behavior, and a series of tasks. It defines the target to be manipulated (like a webpage or an Android app) and the series of steps to perform [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:43-46]().

| Section | Required | Purpose |
|---|---|---|
| `page` / `browser` / `web` | Yes (one for web) | Configures web environment. `page` is for page-level, `browser` for browser-level [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:61-62](). |
| `android` / `ios` / `harmony` / `computer` | Yes (one for mobile/PC) | Configures the target environment and platform-specific options [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:46-47](). |
| `agent` | No | Configures AI agent behavior, reporting, and caching [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:63-65](). |
| `tasks` | Yes | Defines a list of named task blocks and their execution steps (`flow`) [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:52-59](). |
| `interface` | No | Advanced: Loads a custom device interface from a specified module [packages/core/src/yaml.ts:134-139](). |

Sources: [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:43-62](), [packages/core/src/yaml.ts:65-82]()

## Type Hierarchy and Code Entities

The YAML system maps directly to TypeScript interfaces defined in the core package. The following diagram bridges the natural language YAML structure to the code entities that process them.

**YAML Script to Code Entity Mapping**

```mermaid
classDiagram
    class MidsceneYamlScript["MidsceneYamlScript (packages/core/src/yaml.ts)"] {
        +page? MidsceneYamlScriptWebEnv
        +browser? MidsceneYamlScriptWebEnv
        +web? MidsceneYamlScriptWebEnv
        +android? MidsceneYamlScriptAndroidEnv
        +ios? MidsceneYamlScriptIOSEnv
        +harmony? MidsceneYamlScriptHarmonyEnv
        +computer? MidsceneYamlScriptComputerEnv
        +interface? MidsceneYamlScriptEnvGeneralInterface
        +agent? MidsceneYamlScriptAgentOpt
        +tasks MidsceneYamlTask[]
    }
    class ScriptPlayer["ScriptPlayer (packages/core/src/yaml/player.ts)"] {
        +status ScriptPlayerStatusValue
        +taskStatusList ScriptPlayerTaskStatus[]
        +run() Promise~void~
        -playTask(task, agent) Promise~void~
        -setResult(key, value)
    }
    class MidsceneYamlTask["MidsceneYamlTask (packages/core/src/yaml.ts)"] {
        +name string
        +flow MidsceneYamlFlowItem[]
        +continueOnError? boolean
    }
    class MidsceneYamlScriptAgentOpt["MidsceneYamlScriptAgentOpt (packages/core/src/yaml.ts)"] {
        +testId? string
        +cache? Cache
        +aiActContext? string
        +replanningCycleLimit? number
        +generateReport? boolean
        +reportFileName? string
    }

    MidsceneYamlScript --* MidsceneYamlTask : "contains"
    MidsceneYamlScript --* MidsceneYamlScriptAgentOpt : "configures"
    ScriptPlayer ..> MidsceneYamlScript : "executes"
    ScriptPlayer ..> MidsceneYamlTask : "orchestrates"
```

Sources: [packages/core/src/yaml.ts:65-127](), [packages/core/src/yaml/player.ts:136-159]()

## Platform Configurations

### Agent (`agent`)
The `agent` section configures AI agent behavior and test report options. All fields are optional [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:65]().

| Field | Type | Description |
|---|---|---|
| `testId` | `string` | Test identifier, used for reporting and cache identification. Optional [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:71](). |
| `groupName` | `string` | Report group name. Optional [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:74](). |
| `groupDescription` | `string` | Report group description. Optional [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:77](). |
| `generateReport` | `boolean` | Whether to generate test reports. Optional, defaults to `true` [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:80](). |
| `autoPrintReportMsg` | `boolean` | Whether to automatically print report messages. Optional, defaults to `true` [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:83](). |
| `reportFileName` | `string` | Custom report file name. Optional [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:86](). |
| `replanningCycleLimit` | `number` | Maximum AI replanning cycle limit. Optional, defaults to 20 (40 for UI-TARS) [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:89](). |
| `aiActContext` | `string` | Background knowledge to send to the AI model. Optional [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:92](). |
| `cache` | `object` | Cache configuration, including `strategy` and `id` [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:96-100](). |

Sources: [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:68-101](), [packages/core/src/yaml.ts:113-127]()

### Web (`web`, `page`, `browser`)
Defined by `MidsceneYamlScriptWebEnv`. It supports standard browser automation options and "Bridge Mode" [packages/core/src/yaml.ts:141-234]().

| Field | Type | Description |
|---|---|---|
| `url` | `string` | The URL to visit. Required [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:177](). |
| `mode` | `string` | `page` or `browser`. `browser` allows following new tabs [packages/core/src/yaml.ts:144](). |
| `serve` | `string` | Serve a local path as a static server. Optional [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:180](). |
| `userAgent` | `string` | The browser user agent. Optional [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:183](). |
| `viewportWidth` | `number` | Viewport width. Defaults to 1440 [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:186](). |
| `viewportHeight` | `number` | Viewport height. Defaults to 800 [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:189](). |
| `deviceScaleFactor` | `number` | Device pixel ratio. Optional [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:192](). |
| `waitForNetworkIdle` | `object` | Configures timeout for network settling [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:210-219](). |
| `cdpEndpoint` | `string` | CDP endpoint URL for connecting to existing browser [packages/core/src/yaml.ts:233](). |
| `bridgeMode` | `string` | Bridge mode via Chrome Extension [packages/core/src/yaml.ts:219](). |
| `chromeArgs` | `string[]` | Custom Chrome launch arguments [packages/core/src/yaml.ts:216](). |
| `extraHTTPHeaders` | `Record` | Custom headers sent with every request (Puppeteer only) [packages/core/src/yaml.ts:178](). |

Sources: [packages/core/src/yaml.ts:141-234](), [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:147-255]()

### Android (`android`)
Defined by `MidsceneYamlScriptAndroidEnv`. Inherits all options from `AndroidDeviceOpt` except custom actions [packages/core/src/yaml.ts:236-244]().

| Field | Type | Description |
|---|---|---|
| `deviceId` | `string` | The Android device ID. Optional [packages/core/src/yaml.ts:240](). |
| `launch` | `string` | The URL or app package to launch [packages/core/src/yaml.ts:243](). |

#### Android-Specific Flow Actions
Android tasks support platform-specific actions [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:284-346]():
- `runAdbShell`: Executes an ADB shell command. `timeout` can be specified as a sibling field [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:288-313]().
- `launch`: Starts an application by package name or opens a URL [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:323-339]().
- `terminate`: Force-stops a running application package [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:341-346]().

Sources: [packages/core/src/yaml.ts:236-244](), [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:261-346]()

### iOS (`ios`)
Defined by `MidsceneYamlScriptIOSEnv`. Inherits from `IOSDeviceOpt` [packages/core/src/yaml.ts:246-251]().

| Field | Type | Description |
|---|---|---|
| `launch` | `string` | The URL or app bundle ID to launch [packages/core/src/yaml.ts:250](). |
| `wdaPort` | `number` | WebDriverAgent port (default 8100) [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:132](). |

Sources: [packages/core/src/yaml.ts:246-251](), [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:349-385]()

### Computer (`computer`)
Defined by `MidsceneYamlScriptComputerEnv`. This section configures automation for desktop environments (Mac/Windows/Linux) [packages/core/src/yaml.ts:253-265]().

| Field | Type | Description |
|---|---|---|
| `launch` | `string` | The application path or URL to launch. Optional [packages/core/src/yaml.ts:261](). |
| `output` | `string` | Path to output `aiQuery`/`aiAssert` results. Optional [packages/core/src/yaml.ts:263](). |
| `unstableLogContent` | `boolean` \| `string` | Whether to save log content to a JSON file [packages/core/src/yaml.ts:264](). |

Sources: [packages/core/src/yaml.ts:253-265](), [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:388-410]()

### HarmonyOS (`harmony`)
Defined by `MidsceneYamlScriptHarmonyEnv`. This section configures automation for HarmonyOS devices [packages/core/src/yaml.ts:267-275]().

| Field | Type | Description |
|---|---|---|
| `deviceId` | `string` | The HarmonyOS device ID to connect to [packages/core/src/yaml.ts:271](). |
| `launch` | `string` | The URL or app package to launch [packages/core/src/yaml.ts:274](). |

Sources: [packages/core/src/yaml.ts:267-275](), [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:413-460]()

## Flow Item Types

The `flow` of a task consists of `MidsceneYamlFlowItem` objects. The system dispatches these to specific `Agent` methods [packages/core/src/yaml/player.ts:327-441]().

| YAML Key | Agent Method / Handler | Description |
|---|---|---|
| `ai` / `aiAct` | `agent.aiAct()` | Perform action via natural language prompt. |
| `aiAssert` | `agent.aiAssert()` | Assert condition via natural language. |
| `aiWaitFor` | `agent.aiWaitFor()` | Wait for condition to be met. |
| `aiQuery` | `agent.aiQuery()` | Query data from the screen [packages/core/src/yaml/player.ts:66](). |
| `aiNumber` | `agent.aiNumber()` | Extract a number from the screen [packages/core/src/yaml/player.ts:67](). |
| `aiString` | `agent.aiString()` | Extract a string from the screen [packages/core/src/yaml/player.ts:68](). |
| `aiBoolean` | `agent.aiBoolean()` | Extract a boolean from the screen [packages/core/src/yaml/player.ts:69](). |
| `aiAsk` | `agent.aiAsk()` | Ask a question about the screen [packages/core/src/yaml/player.ts:70](). |
| `aiLocate` | `agent.aiLocate()` | Locate an element on the screen [packages/core/src/yaml/player.ts:71](). |
| `aiTap` | `agent.aiTap()` | Tap element identified by prompt. |
| `aiInput` | `agent.aiInput()` | Input text into element. Supports `value` field [packages/core/src/yaml/player.ts:11-12](). |
| `aiScroll` | `agent.aiScroll()` | Scroll a specific area [packages/core/src/yaml/player.ts:23-28](). |
| `aiKeyboardPress` | `agent.aiKeyboardPress()` | Simulate keyboard key press. Supports `keyName` [packages/core/src/yaml/player.ts:15-21](). |
| `aiRightClick` | `agent.aiRightClick()` | Simulate right-click on an element [packages/web-integration/tests/unit-test/yaml/player.test.ts:146-170](). |
| `aiHover` | `agent.aiHover()` | Simulate hover over an element [packages/web-integration/tests/unit-test/yaml/player.test.ts:39](). |
| `runGherkinScenario` | `agent.runGherkinScenario()` | Run a BDD-style Gherkin scenario (v1.10+) [apps/site/docs/en/changelog.mdx:10-11]() (Note: This is a placeholder, actual implementation details for `runGherkinScenario` are not in the provided files). |
| `logScreenshot` | `agent.logScreenshot()` | Log a screenshot to the report. |
| `javascript` | `agent.evaluateJavaScript()` | Execute JS code (Web only). |
| `sleep` | `setTimeout()` | Pause execution. |
| `runAdbShell` | `agent.runAdbShell()` | Execute ADB command (Android). |
| `runHdcShell` | `agent.runHdcShell()` | Execute HDC command (HarmonyOS). |
| `launch` | `agent.launch()` | Launch app/URL. |
| `terminate` | `agent.terminate()` | Stop application. |

Sources: [packages/core/src/yaml/player.ts:65-72](), [packages/core/src/yaml/player.ts:112-135](), [packages/core/src/yaml.ts:286-400](), [packages/core/src/yaml/player.ts:7-34](), [apps/site/docs/en/changelog.mdx:10-12]()

## Execution Logic: ScriptPlayer

The `ScriptPlayer` is the core engine for YAML execution. It handles the lifecycle from environment setup to task iteration.

**ScriptPlayer Internal Execution Flow**

```mermaid
flowchart TD
    Start["ScriptPlayer.run() (packages/core/src/yaml/player.ts)"] --> Setup["setupAgent(target)"]
    Setup -->|"agent, freeFn"| TaskLoop["Iterate script.tasks"]
    TaskLoop --> TaskStart["setTaskStatus(index, 'running')"]
    TaskStart --> FlowLoop["Iterate task.flow items"]
    FlowLoop --> Dispatch{"Dispatch by Key"}
    
    Dispatch -->|"ai, aiAct"| Act["agent.aiAct()"]
    Dispatch -->|"aiAssert"| Assert["agent.aiAssert()"]
    Dispatch -->|"javascript"| JS["agent.evaluateJavaScript()"]
    Dispatch -->|"aiTap, aiInput, etc."| AS["agent.callActionInActionSpace()"]
    Dispatch -->|"sleep"| Sleep["setTimeout()"]
    Dispatch -->|"runAdbShell, launch, terminate"| PlatformSpecific["agent.runAdbShell(), agent.launch(), agent.terminate()"]
    Dispatch -->|"runGherkinScenario"| BDD["agent.runGherkinScenario()"]
    
    Act --> Result["setResult(name, value)"]
    Assert --> Result
    JS --> Result
    AS --> Result
    Sleep --> FlowLoop
    PlatformSpecific --> Result
    BDD --> Result
    
    Result -->|"flushResult()"| FlowLoop
    FlowLoop -->|"Task Complete"| TaskEnd["setTaskStatus(index, 'done')"]
    TaskEnd --> TaskLoop
    TaskLoop -->|"All Done"| Cleanup["Execute freeFn[]"]
    Cleanup --> Finish["setPlayerStatus('done')"]

    TaskStart -.->|"Error"| ErrHandle{"continueOnError?"}
    ErrHandle -->|"Yes"| TaskLoop
    ErrHandle -->|"No"| Cleanup
```

Sources: [packages/core/src/yaml/player.ts:136-160](), [packages/core/src/yaml/player.ts:261-311](), [packages/core/src/yaml/player.ts:327-441]()

### Key Functions in ScriptPlayer
- `constructor`: Initializes task status and resolves output paths (e.g., `midscene_run/output/`). It handles backward compatibility for `aiActContext` [packages/core/src/yaml/player.ts:152-224]().
- `run()`: The entry point that calls `setupAgent` and manages the high-level loop [packages/core/src/yaml/player.ts:261-311]().
- `playTask()`: Executes the `flow` items of a single task. It maps YAML keys to agent calls and dispatches actions to the action space via `callActionInActionSpace` [packages/core/src/yaml/player.ts:327-441]().
- `setResult()`: Stores execution results and triggers `flushResult()` to save to a JSON file [packages/core/src/yaml/player.ts:226-241]().

Sources: [packages/core/src/yaml/player.ts:152-241](), [packages/core/src/yaml/player.ts:261-311](), [packages/core/src/yaml/player.ts:327-441]()

## Platform Setup Patterns

The `ScriptPlayer` relies on a `setupAgent` callback. In the CLI, this handles platform-specific initialization via `createYamlPlayer` [packages/cli/src/create-yaml-player.ts:88-116]().

- **Web**: `launchPuppeteerPage` initializes the browser, validates `chromeArgs` for security, and sets up viewports [packages/web-integration/src/puppeteer/agent-launcher.ts:190-217]().
  - **CDP Mode**: Connects to an existing browser instance via `puppeteer.connect` [packages/cli/src/create-yaml-player.ts:198-204]().
  - **Bridge Mode**: Uses `AgentOverChromeBridge` for Chrome Extension integration [packages/cli/src/create-yaml-player.ts:200-203]().
- **Android**: Uses `agentFromAdbDevice` for agent creation [packages/cli/src/create-yaml-player.ts:210-213]().
- **iOS**: Uses `agentFromWebDriverAgent` for agent creation [packages/cli/src/create-yaml-player.ts:215-218]().
- **HarmonyOS**: Uses `agentFromHdcDevice` for agent creation [packages/cli/src/create-yaml-player.ts:220-223]().
- **Computer**: Uses `createAgent` with a `ComputerDevice` for agent creation [packages/cli/src/create-yaml-player.ts:225-228]().
- **Action Dispatch**: `buildShortcutActionParam` wraps platform-specific commands (like `runAdbShell`, `launch`) into structured parameters for the device interface [packages/core/src/yaml/player.ts:112-135]().

Sources: [packages/web-integration/src/puppeteer/agent-launcher.ts:190-217](), [packages/cli/src/create-yaml-player.ts:88-116](), [packages/cli/src/create-yaml-player.ts:198-204](), [packages/cli/src/create-yaml-player.ts:200-203](), [packages/core/src/yaml/player.ts:112-135](), [packages/cli/src/create-yaml-player.ts:210-239]()

---

# Page: Caching System and Performance Optimization

# Caching System and Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/caching.mdx](apps/site/docs/en/caching.mdx)
- [apps/site/docs/public/blog/ai-ide-convert-prompt-result.png](apps/site/docs/public/blog/ai-ide-convert-prompt-result.png)
- [apps/site/docs/public/blog/ai-ide-convert-prompt.png](apps/site/docs/public/blog/ai-ide-convert-prompt.png)
- [apps/site/docs/public/cache/no-cache-time.png](apps/site/docs/public/cache/no-cache-time.png)
- [apps/site/docs/public/cache/use-cache-time.png](apps/site/docs/public/cache/use-cache-time.png)
- [apps/site/docs/zh/caching.mdx](apps/site/docs/zh/caching.mdx)
- [commitlint.config.js](commitlint.config.js)
- [packages/android/tests/unit-test/yaml-runAdbShell.test.ts](packages/android/tests/unit-test/yaml-runAdbShell.test.ts)
- [packages/core/src/agent/task-cache.ts](packages/core/src/agent/task-cache.ts)
- [packages/core/tests/unit-test/task-cache-empty-flow.test.ts](packages/core/tests/unit-test/task-cache-empty-flow.test.ts)
- [packages/web-integration/tests/ai/web/puppeteer/cache-functionality.test.ts](packages/web-integration/tests/ai/web/puppeteer/cache-functionality.test.ts)
- [packages/web-integration/tests/unit-test/__snapshots__/task-cache.test.ts.snap](packages/web-integration/tests/unit-test/__snapshots__/task-cache.test.ts.snap)
- [packages/web-integration/tests/unit-test/task-cache.test.ts](packages/web-integration/tests/unit-test/task-cache.test.ts)
- [packages/web-integration/tests/unit-test/util.test.ts](packages/web-integration/tests/unit-test/util.test.ts)

</details>



This page documents Midscene's caching subsystem for AI planning results and element location, including the `TaskCache` class, cache strategies, XPath-based keys, and how caching is integrated into the `Agent` and Playwright fixture. It also covers performance optimization options such as context management and screenshot handling.

---

## Overview

Midscene's caching mechanism is designed to reduce the number of AI model calls by reusing previous results when inputs (prompts and page states) are stable [apps/site/docs/en/caching.mdx:18-21](). This significantly improves execution efficiency, often reducing task duration by 40-50% [apps/site/docs/en/caching.mdx:5-15]().

The system utilizes a two-level caching approach:
1.  **Plan Cache**: Stores the execution plan (YAML workflow) returned by the AI for a specific prompt [apps/site/docs/en/caching.mdx:22-22]().
2.  **Locate Cache**: Stores the element localization information (including XPaths for Web) for a specific location prompt [apps/site/docs/en/caching.mdx:23-23]().

Sources: [apps/site/docs/en/caching.mdx:5-15](), [apps/site/docs/en/caching.mdx:18-21](), [apps/site/docs/en/caching.mdx:22-23]()

---

## Core Architecture and Entity Mapping

The caching system bridges the gap between high-level natural language prompts and low-level execution entities like XPaths and YAML workflows.

**Diagram: Natural Language to Code Entity Mapping (Caching)**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P1["'click the login button' (aiAct Prompt)"]
        P2["'login button' (Locate Prompt)"]
    end

    subgraph "CodeEntitySpace (@midscene/core)"
        TC["TaskCache (Class)"]
        PC["PlanningCache (Interface)"]
        LC["LocateCache (Interface)"]
        YW["yamlWorkflow (String)"]
        XP["xpaths (String[])"]
        ECF["ElementCacheFeature (Object)"]
    end

    P1 -- "matchPlanCache" --> TC
    P2 -- "matchCache('locate')" --> TC
    TC -- "Stores" --> PC
    TC -- "Stores" --> LC
    PC -- "Contains" --> YW
    LC -- "Contains" --> XP
    LC -- "Contains" --> ECF
```

Sources: [packages/core/src/agent/task-cache.ts:25-37](), [packages/core/src/agent/task-cache.ts:54-55](), [packages/core/src/agent/task-cache.ts:148-151]()

**Diagram: TaskCache Internal Data Flow**

```mermaid
sequenceDiagram
    participant A as "Agent / TaskExecutor"
    participant TC as "TaskCache"
    participant FS as "FileSystem (.cache.yaml)"

    A->>TC: "new TaskCache(cacheId, isCacheUsed, path, options)"
    TC->>TC: "loadCacheFromFile()"
    Note over TC, FS: "Reads from ./midscene_run/cache"
    
    Note over A, TC: "During Execution"
    A->>TC: "matchCache(prompt, type)"
    TC-->>A: "MatchCacheResult (hit/miss)"
    
    alt "Cache Miss"
        A->>A: "Call AI Model"
        A->>TC: "updateOrAppendCacheRecord(newRecord)"
        TC->>TC: "flushCacheToFile()"
    end
```

Sources: [packages/core/src/agent/task-cache.ts:82-146](), [packages/core/src/agent/task-cache.ts:148-185](), [packages/core/src/agent/task-cache.ts:245-274]()

---

## Cache Strategies

Midscene supports four primary cache strategies that control how the `TaskCache` interacts with the persistent storage [apps/site/docs/en/caching.mdx:32-34]().

| Strategy | `isCacheResultUsed` | Mode | Description |
| :--- | :--- | :--- | :--- |
| `read-write` | ✅ | Default | Automatically read existing cache and update files during execution [apps/site/docs/en/caching.mdx:55-59](). |
| `read-only` | ✅ | Manual | Only read cache. Requires manual `agent.flushCache()` to write [apps/site/docs/en/caching.mdx:88-92](). |
| `write-only` | ❌ | Write | Always call AI model but write results to the cache file [apps/site/docs/en/caching.mdx:112-116](). |
| `false` | ❌ | Disabled | Completely disable the caching system [apps/site/docs/en/caching.mdx:36-40](). |

Sources: [packages/core/src/agent/task-cache.ts:120-129](), [apps/site/docs/en/caching.mdx:32-131](), [packages/web-integration/tests/ai/web/puppeteer/cache-functionality.test.ts:45-46](), [packages/web-integration/tests/ai/web/puppeteer/cache-functionality.test.ts:66-67](), [packages/web-integration/tests/ai/web/puppeteer/cache-functionality.test.ts:87-88](), [packages/web-integration/tests/ai/web/puppeteer/cache-functionality.test.ts:114-115]()

---

## Implementation Details: `TaskCache`

The `TaskCache` class manages the lifecycle of cache records stored in `./midscene_run/cache` with the `.cache.yaml` extension [apps/site/docs/en/caching.mdx:30-30]().

### Cache Keys and Matching
*   **Prompt Key**: Cache entries are keyed by a stringified version of the `TUserPrompt` [packages/core/src/agent/task-cache.ts:156-156]().
*   **One-time Match**: A single cache record can only be matched once per run to ensure sequence integrity. This is tracked via `matchedCacheIndices` [packages/core/src/agent/task-cache.ts:68-68](), [packages/core/src/agent/task-cache.ts:163-163]().
*   **Sequential Access**: Legitimately repeated prompts (e.g., clicking multiple identical "Delete" buttons) keep one entry per occurrence in the cache file [packages/core/src/agent/task-cache.ts:79-80]().

### Plan Cache Fallback
If a cached `aiAct` plan fails at runtime (e.g., an optional popup described in the cache no longer appears), Midscene triggers a fallback mechanism:
*   **Invalidation**: The system falls back to a normal AI planning cycle for the current run [apps/site/docs/en/caching.mdx:25-25]().
*   **Stale Cache Clearing**: The stale cache record's flow is cleared (set to an empty flow `[]`) to prevent reuse in subsequent runs [apps/site/docs/en/caching.mdx:28-28](). This is handled by marking the cache as unusable if its `yamlWorkflow` is empty or invalid [packages/core/tests/unit-test/task-cache-empty-flow.test.ts:28-61]().
*   **Safety**: Midscene does not write the fallback-generated flow back to the original cache record immediately because the page state may have already diverged [apps/site/docs/en/caching.mdx:28-28]().

### Locate Cache Recovery
Midscene handles locate caches where an element might no longer be valid:
*   **Stale Marking**: The system can track consumed indices and replace them if the backing element is rejected [packages/core/src/agent/task-cache.ts:71-80]().
*   **In-place Replacement**: On re-locate, the corrected result replaces the stale entry in the cache rather than appending a new one [packages/core/src/agent/task-cache.ts:80-80]().

### Cache Flushing and Cleanup
The system supports a `cleanUnused` mechanism. When `agent.flushCache({ cleanUnused: true })` is called:
1.  It retains records matched/used in the current run [apps/site/docs/zh/caching.mdx:241-241]().
2.  It retains newly generated records [apps/site/docs/zh/caching.mdx:242-242]().
3.  It deletes old, unused records to keep the file size lean [apps/site/docs/zh/caching.mdx:243-243]().

Sources: [packages/core/src/agent/task-cache.ts:245-274](), [apps/site/docs/zh/caching.mdx:238-246](), [packages/web-integration/tests/unit-test/task-cache.test.ts:137-152](), [packages/core/tests/unit-test/task-cache-empty-flow.test.ts:28-61]()

---

## XPath-Based Cache (Web Only)

For `aiLocate` and `aiTap` on the web, Midscene stores the XPath of the matched element in the `LocateCache` [apps/site/docs/en/caching.mdx:23-23](). 

1.  **Storage**: The system uses `ElementCacheFeature` to store element metadata, including XPaths [packages/core/src/agent/task-cache.ts:31-37]().
2.  **Verification**: On subsequent runs, it verifies if the XPath still points to a valid element before falling back to the AI model [apps/site/docs/en/caching.mdx:23-23]().
3.  **Backward Compatibility**: The system automatically migrates legacy `xpaths` arrays to the new `ElementCacheFeature` format during the matching process [packages/core/src/agent/task-cache.ts:167-173]().

Sources: [apps/site/docs/en/caching.mdx:23-24](), [packages/core/src/agent/task-cache.ts:31-37](), [packages/core/src/agent/task-cache.ts:165-173]()

---

## Performance Optimization in Task Execution

### Version Pinning
To ensure cache stability, Midscene pins the `midsceneVersion` in cache files, rejecting versions lower than `0.16.10` [packages/core/src/agent/task-cache.ts:46-51]().

### Filename Length
To prevent filesystem errors, cache filenames are hashed if they exceed the length limit (default 200 characters), configurable via `MIDSCENE_CACHE_MAX_FILENAME_LENGTH` [packages/core/src/agent/task-cache.ts:101-109]().

### Large Report Handling
Midscene includes optimizations for handling large execution reports, ensuring memory usage remains stable even when writing reports containing multiple 100MB dumps. It uses high-performance file operations like `fs.truncateSync` and `fs.appendFileSync` to insert script tags into HTML reports without creating temporary files.

Sources: [packages/core/src/agent/task-cache.ts:51-51](), [packages/core/src/agent/task-cache.ts:101-109]()

---

## Troubleshooting

*   **No Cache File**: Ensure `cache.id` is set and the environment is not a browser/worker where file system access is restricted [packages/core/src/agent/task-cache.ts:112-119]().
*   **Cache Miss in CI**: Cache files must be committed to the repository to be available in CI environments [apps/site/docs/zh/caching.mdx:309-311]().
*   **Query Results Not Cached**: By design, `aiQuery`, `aiAssert`, and `aiBoolean` are never cached to ensure data freshness [apps/site/docs/en/caching.mdx:26-26]().
*   **Illegal Characters**: Cache IDs are sanitized to replace illegal path characters and spaces to ensure cross-platform file system compatibility [packages/core/src/agent/task-cache.ts:100-110]().

Sources: [packages/core/src/agent/task-cache.ts:51-51](), [packages/core/src/agent/task-cache.ts:100-110](), [packages/core/src/agent/task-cache.ts:112-119](), [apps/site/docs/en/caching.mdx:26-26](), [apps/site/docs/zh/caching.mdx:309-311]()

---

# Page: Action Space and Device Actions

# Action Space and Device Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/file-chooser.ts](packages/core/src/agent/file-chooser.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/tests/unit-test/agent-context-option.test.ts](packages/core/tests/unit-test/agent-context-option.test.ts)
- [packages/core/tests/unit-test/ai-act-file-upload-tap.test.ts](packages/core/tests/unit-test/ai-act-file-upload-tap.test.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)
- [packages/shared/src/agent-tools/tool-generator.ts](packages/shared/src/agent-tools/tool-generator.ts)
- [packages/shared/src/agent-tools/types.ts](packages/shared/src/agent-tools/types.ts)
- [packages/shared/tests/unit-test/cli-report-session.test.ts](packages/shared/tests/unit-test/cli-report-session.test.ts)
- [packages/shared/tests/unit-test/tool-generator.test.ts](packages/shared/tests/unit-test/tool-generator.test.ts)
- [packages/web-integration/tests/ai/fixtures/ai-act-file-upload.html](packages/web-integration/tests/ai/fixtures/ai-act-file-upload.html)

</details>



Midscene uses an "Action Space" abstraction to bridge the gap between high-level AI planning and platform-specific execution. This system defines a consistent set of operations (taps, inputs, scrolls, etc.) that the AI Agent can use, while allowing each platform to implement the low-level logic required to perform those actions.

## Purpose and Architecture

The action space serves as the contract between the AI planning layer and platform-specific execution. Each platform adapter implements the `AbstractInterface` and its `actionSpace()` method to return an array of `DeviceAction` objects. [packages/core/src/device/index.ts:177]()

**Action Space Architecture**

```mermaid
graph TB
    subgraph "Agent_Layer"
        Agent["Agent"]
        TaskExecutor["TaskExecutor"]
        TaskBuilder["TaskBuilder"]
    end
    
    subgraph "Action_Space_Abstraction"
        AbstractInterface["AbstractInterface"]
        actionSpace_method["actionSpace() method"]
        DeviceAction["DeviceAction"]
    end
    
    subgraph "Action_Definition_System"
        defineAction["defineAction"]
        defineActionTap["defineActionTap"]
        defineActionInput["defineActionInput"]
        defineActionScroll["defineActionScroll"]
    end
    
    Agent -- "retrieves space" --> actionSpace_method
    TaskExecutor -- "uses space" --> TaskBuilder
    AbstractInterface -- "defines" --> actionSpace_method
    actionSpace_method -- "returns" --> DeviceAction
    
    defineActionTap -- "produces" --> DeviceAction
    defineActionInput -- "produces" --> DeviceAction
    defineActionScroll -- "produces" --> DeviceAction
```

Sources: [packages/core/src/device/index.ts:177](), [packages/core/src/agent/agent.ts:231](), [packages/core/src/agent/tasks.ts:147-154]()

## DeviceAction Type Structure

The `DeviceAction<T>` type defines the metadata used for AI planning (via Zod schemas and descriptions) and the actual execution function. [packages/core/src/types.ts:400-407]()

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `string` | Action name used by AI models (e.g., "Tap", "Input"). |
| `description` | `string` | Natural language description for AI planning. |
| `interfaceAlias`| `string?` | The public Agent method name (e.g., `aiTap`). |
| `paramSchema` | `ZodType` | Zod schema for parameter validation and prompt generation. |
| `call` | `Function` | Execution function with platform-specific logic. |

The `buildActionDescription` function [packages/core/src/ai-model/model-adapter/default-planning-protocol.ts:124-129]() converts these definitions into text prompts. It recursively inspects the `paramSchema` to describe required inputs, optional fields, and default values [packages/core/src/ai-model/model-adapter/default-planning-protocol.ts:154-165]().

**From Natural Language to Code Entity**

```mermaid
graph LR
    subgraph "Natural_Language_Space_LLM"
        Thought["Thought"]
        XMLResponse["XML Response"]
    end
    
    subgraph "Code_Entity_Space_Midscene_Core"
        parseStandardPlanningResponse["parseStandardPlanningResponse"]
        createExecutionSession["createExecutionSession"]
        TaskBuilder_Class["TaskBuilder"]
        DeviceAction_Object["DeviceAction Object"]
        Call_Function["call() Function"]
    end
    
    Thought -- "generates" --> XMLResponse
    XMLResponse -- "parsed by" --> parseStandardPlanningResponse
    parseStandardPlanningResponse -- "extracts type/param" --> createExecutionSession
    createExecutionSession -- "uses" --> TaskBuilder_Class
    TaskBuilder_Class -- "matches name" --> DeviceAction_Object
    DeviceAction_Object -- "invokes" --> Call_Function
```

Sources: [packages/core/src/ai-model/workflows/planning/index.ts:5](), [packages/core/src/agent/tasks.ts:156-184](), [packages/core/src/ai-model/model-adapter/default-planning-protocol.ts:124-165]()

## Standard Actions Across Platforms

Midscene provides standard actions consistently implemented across platforms, typically depending on `InputPrimitives` [packages/core/src/device/index.ts:130-136]().

### Pointer Interactions
Basic pointer interactions require a `locate` parameter which the planning system resolves into coordinates or bounding boxes.
- **Tap**: Executes a single click or touch [packages/core/src/device/index.ts:83]().
- **RightClick**: Context menu click (Browser/Computer) [packages/core/src/device/index.ts:85]().
- **DoubleClick**: Rapid clicks at the same location [packages/core/src/device/index.ts:84]().
- **Hover**: Moves the pointer without clicking [packages/core/src/device/index.ts:86]().

### Input Action
The Input action handles text entry with several modes defined in `KeyboardInputPrimitives` [packages/core/src/device/index.ts:103-118]():
1.  **`replace`**: Clears the field and inputs new value [packages/core/src/device/index.ts:113]().
2.  **`typeOnly`**: Types directly without clearing. The LLM is instructed to use this for incremental edits after cursor movement [packages/core/tests/unit-test/prompt/prompt.test.ts:60-61]().
3.  **`clear`**: Removes all text from the target [packages/core/src/device/index.ts:117]().

### Scroll Action
Scroll actions allow navigating long content [packages/core/src/device/index.ts:121](). The system supports specific guidance for continuous controls like sliders, recommending `Swipe` over simple taps [packages/core/tests/unit-test/prompt/prompt.test.ts:77-79]().

Sources: [packages/core/src/device/index.ts:82-136](), [packages/core/tests/unit-test/prompt/prompt.test.ts:60-61](), [packages/core/tests/unit-test/prompt/prompt.test.ts:77-79]()

## Platform-Specific Actions and Primitives

Platforms extend the standard space with native capabilities.

### Android Device Actions
Android implementations support `RunAdbShell`, allowing the LLM to execute shell commands if efficient [packages/core/tests/unit-test/prompt/prompt.test.ts:98-100]().

### iOS Device Actions
`IOSDevice` uses `WebDriverAgent` (WDA). It supports native behaviors like `pinch` [packages/core/src/device/index.ts:97-101]() and `MjpegStream` for real-time preview [packages/core/src/device/index.ts:30-45]().

### Web Browser Actions
The web interface provides browser operations and handles `registerFileChooserListener` for file uploads [packages/core/src/device/index.ts:199-202](). The `Agent` class manages the `activeFileChooserAccepter` state during these actions [packages/core/src/agent/agent.ts:233]().

Sources: [packages/core/src/device/index.ts:172-202](), [packages/core/tests/unit-test/prompt/prompt.test.ts:98-100](), [packages/core/src/device/index.ts:30-45](), [packages/core/src/agent/agent.ts:233]()

## Custom Action Extension

Developers can extend the framework using the `defineAction` utility. This allows for injecting custom automation capabilities into the agent's action space.

**Custom Action Integration Flow**

```mermaid
graph TD
    subgraph "Developer_Definition"
        CustomDef["Custom Action Definition"]
    end
    
    subgraph "Device_Implementation"
        ActionSpace_Method["AbstractInterface.actionSpace()"]
    end
    
    subgraph "Execution_Pipeline"
        Planning_Module["Planning Module"]
        TaskExecutor_Class["TaskExecutor"]
        TaskBuilder_Class["TaskBuilder"]
    end
    
    CustomDef -- "registered in" --> ActionSpace_Method
    ActionSpace_Method -- "described for" --> Planning_Module
    Planning_Module -- "LLM selects custom action" --> TaskExecutor_Class
    TaskExecutor_Class -- "delegates to" --> TaskBuilder_Class
    TaskBuilder_Class -- "invokes call" --> CustomDef
```

The planning system includes the `description` and `paramSchema` of custom actions in the system prompt [packages/core/tests/unit-test/prompt/prompt.test.ts:137-140](), enabling the AI to utilize new capabilities dynamically.

Sources: [packages/core/src/device/index.ts:177](), [packages/core/src/agent/tasks.ts:147-154](), [packages/core/tests/unit-test/prompt/prompt.test.ts:137-140]()

---

# Page: Intent Routing and Multi-Model Strategy

# Intent Routing and Multi-Model Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/model-common-config.mdx](apps/site/docs/en/model-common-config.mdx)
- [apps/site/docs/en/model-config.mdx](apps/site/docs/en/model-config.mdx)
- [apps/site/docs/en/model-strategy.mdx](apps/site/docs/en/model-strategy.mdx)
- [apps/site/docs/zh/model-common-config.mdx](apps/site/docs/zh/model-common-config.mdx)
- [apps/site/docs/zh/model-config.mdx](apps/site/docs/zh/model-config.mdx)
- [apps/site/docs/zh/model-strategy.mdx](apps/site/docs/zh/model-strategy.mdx)
- [packages/core/src/ai-model/models/auto-glm/adapter.ts](packages/core/src/ai-model/models/auto-glm/adapter.ts)
- [packages/core/src/ai-model/models/doubao.ts](packages/core/src/ai-model/models/doubao.ts)
- [packages/core/src/ai-model/models/gemini.ts](packages/core/src/ai-model/models/gemini.ts)
- [packages/core/src/ai-model/models/glm.ts](packages/core/src/ai-model/models/glm.ts)
- [packages/core/src/ai-model/models/qwen.ts](packages/core/src/ai-model/models/qwen.ts)
- [packages/core/src/ai-model/models/ui-tars/adapter.ts](packages/core/src/ai-model/models/ui-tars/adapter.ts)
- [packages/core/src/ai-model/service-caller/index.ts](packages/core/src/ai-model/service-caller/index.ts)
- [packages/core/tests/unit-test/agent-custom-model.test.ts](packages/core/tests/unit-test/agent-custom-model.test.ts)
- [packages/core/tests/unit-test/model-adapter/doubao.test.ts](packages/core/tests/unit-test/model-adapter/doubao.test.ts)
- [packages/core/tests/unit-test/model-adapter/gemini.test.ts](packages/core/tests/unit-test/model-adapter/gemini.test.ts)
- [packages/core/tests/unit-test/model-adapter/glm.test.ts](packages/core/tests/unit-test/model-adapter/glm.test.ts)
- [packages/core/tests/unit-test/model-adapter/qwen.test.ts](packages/core/tests/unit-test/model-adapter/qwen.test.ts)
- [packages/shared/src/env/constants.ts](packages/shared/src/env/constants.ts)
- [packages/shared/src/env/model-config-manager.ts](packages/shared/src/env/model-config-manager.ts)
- [packages/shared/src/env/parse-model-config.ts](packages/shared/src/env/parse-model-config.ts)
- [packages/shared/src/env/types.ts](packages/shared/src/env/types.ts)
- [packages/shared/tests/unit-test/env/decide-model.test.ts](packages/shared/tests/unit-test/env/decide-model.test.ts)
- [packages/shared/tests/unit-test/env/decide-sdk.test.ts](packages/shared/tests/unit-test/env/decide-sdk.test.ts)
- [packages/shared/tests/unit-test/env/global-config-manager.test.ts](packages/shared/tests/unit-test/env/global-config-manager.test.ts)
- [packages/shared/tests/unit-test/env/modle-config-manager.test.ts](packages/shared/tests/unit-test/env/modle-config-manager.test.ts)
- [packages/shared/tests/unit-test/env/parse.test.ts](packages/shared/tests/unit-test/env/parse.test.ts)

</details>



This document describes Midscene's intent-based model routing system and multi-model configuration strategy. It explains how different AI models are selected for different task types, how configuration is resolved from environment variables via `ModelConfigManager`, and how the system adapts to various model families.

## Overview: Intent-Based Model Routing

Midscene classifies all AI operations into three **intents**, each potentially using a different model configuration:

- **`default`**: Responsible for **element localization** (Locate) and any operations not explicitly assigned to planning or insight. [apps/site/docs/en/model-strategy.mdx:31-31]()
- **`planning`**: Responsible for **task planning** (the high-level reasoning in `aiAct` or `ai`). [apps/site/docs/en/model-strategy.mdx:33-33]()
- **`insight`**: Responsible for **data extraction, assertions, and page understanding** (`aiQuery`, `aiAsk`, `aiAssert`). [apps/site/docs/en/model-strategy.mdx:34-34]()

The system supports configuring a dedicated model for each intent by using environment variables prefixed with `MIDSCENE_PLANNING_MODEL_*` or `MIDSCENE_INSIGHT_MODEL_*`. If these are not set, the system falls back to the default model configured via `MIDSCENE_MODEL_*`. [apps/site/docs/en/model-config.mdx:19-19]()

Sources: [packages/shared/src/env/types.ts:98-154](), [apps/site/docs/en/model-strategy.mdx:24-36](), [packages/shared/src/env/parse-model-config.ts:53-57]()

## Intent Routing Architecture

Midscene bridges the gap between natural language instructions and executable code by routing requests through a dedicated manager that selects the appropriate model configuration based on the operation type.

**Intent Routing Flow**
```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace (API)"
        aiAct["Agent.aiAct(instruction)"]
        aiQuery["Agent.aiQuery(dataDemand)"]
        aiAssert["Agent.aiAssert(assertion)"]
    end
    
    subgraph "CodeEntitySpace (Routing)"
        MCM["ModelConfigManager.getModelConfig(intent)"]
        Decide["parseOpenaiSdkConfig"]
        KeysMap["KEYS_MAP"]
    end
    
    subgraph "ModelConfiguration (Env/Config)"
        PlanningConfig["MIDSCENE_PLANNING_MODEL_*"]
        InsightConfig["MIDSCENE_INSIGHT_MODEL_*"]
        DefaultConfig["MIDSCENE_MODEL_*"]
    end
    
    subgraph "ExecutionLayer"
        CallAI["callAI(messages, modelConfig)"]
        CreateClient["createChatClient"]
        OpenAI["OpenAI SDK Client"]
    end
    
    aiAct -->|"intent='planning'"| MCM
    aiQuery -->|"intent='insight'"| MCM
    aiAssert -->|"intent='insight'"| MCM
    
    MCM --> Decide
    Decide --> KeysMap
    KeysMap --> PlanningConfig
    KeysMap --> InsightConfig
    KeysMap --> DefaultConfig
    
    PlanningConfig -.->|"fallback if unset"| DefaultConfig
    InsightConfig -.->|"fallback if unset"| DefaultConfig
    
    MCM --> CallAI
    CallAI --> CreateClient
    CreateClient --> OpenAI
```

Sources: [packages/shared/src/env/parse-model-config.ts:53-57](), [packages/shared/src/env/parse-model-config.ts:187-223](), [apps/site/docs/en/model-strategy.mdx:24-36](), [packages/core/src/ai-model/service-caller/index.ts:154-168]()

## ModelConfigManager Architecture

The `ModelConfigManager` class is the central orchestrator for model configuration. It resolves configuration from multiple sources and provides a unified interface for retrieving model settings by intent.

### Initialization and Isolation Modes
The manager operates in two modes:
1. **Global mode**: Reads configuration from `globalConfigManager`, which typically sources from `process.env`. [packages/core/src/ai-model/service-caller/index.ts:35-36]()
2. **Isolated mode**: Triggered when a `modelConfig` map is passed to the constructor. In this mode, the manager can ignore environment variables for specific instances. [packages/shared/tests/unit-test/env/modle-config-manager.test.ts:53-54]()

**Configuration Resolution Diagram**
```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        UserConfig["User modelConfig Object"]
    end

    subgraph "CodeEntitySpace"
        MCM["ModelConfigManager"]
        GCM["GlobalConfigManager"]
        Parse["parseOpenaiSdkConfig"]
        Legacy["legacyConfigToModelFamily"]
    end

    subgraph "SystemEnvironment"
        Env["process.env"]
    end

    UserConfig -->|"Isolated Mode"| MCM
    Env --> GCM
    GCM -->|"Global Mode"| MCM
    MCM --> Parse
    Parse --> Legacy
    Parse -->|"Result"| FinalConfig["IModelConfig"]
```

Sources: [packages/shared/src/env/parse-model-config.ts:98-140](), [packages/shared/src/env/parse-model-config.ts:187-195](), [packages/core/src/ai-model/service-caller/index.ts:35-36](), [packages/shared/tests/unit-test/env/modle-config-manager.test.ts:53-69]()

## Model Family and Coordinate Adaptation

Midscene uses a **pure-vision** route for element localization. [apps/site/docs/en/model-strategy.mdx:7-7]() Because different model families use different coordinate systems or formats for bounding boxes (bboxes), the system includes an adaptation layer that uses the `MIDSCENE_MODEL_FAMILY` to determine the correct processing logic. [apps/site/docs/en/model-config.mdx:15-15]()

### Bounding Box Adaptation by Model Family

| Model Family | Adaptation Logic | Implementation |
|--------------|------------------|----------------|
| `qwen3` | Support for latest Qwen 3.x series | [apps/site/docs/en/model-common-config.mdx:84-84]() |
| `doubao-seed` | Maps normalized coordinates (0-1000) | [packages/core/src/ai-model/models/doubao.ts:14-23]() |
| `gpt-5` | High performance for visual localization | [apps/site/docs/en/model-common-config.mdx:180-180]() |
| `gemini` | Compatible with Gemini 3.x series | [apps/site/docs/en/model-common-config.mdx:133-133]() |
| `vlm-ui-tars` | Specialized UI-TARS versions | [packages/shared/src/env/parse-model-config.ts:64-80]() |

Sources: [packages/shared/src/env/parse-model-config.ts:87-91](), [apps/site/docs/en/model-common-config.mdx:16-16](), [packages/shared/src/env/parse-model-config.ts:187-223](), [packages/core/src/ai-model/models/doubao.ts:146-159]()

## Advanced Reasoning and Deep Thinking

Midscene supports "Deep Thinking" or "Reasoning" modes for models that support it (e.g., Qwen 3.x, Doubao Seed 2.1, GPT-5, Gemini). [apps/site/docs/zh/model-config.mdx:77-107]()

### Configuration Parameters
- `MIDSCENE_MODEL_REASONING_ENABLED`: Controls if the thinking mode is active. Midscene disables this by default (`false`) to improve speed. [apps/site/docs/en/model-config.mdx:27-27]()
- `MIDSCENE_MODEL_REASONING_BUDGET`: Sets the token budget for reasoning (e.g., `thinking_budget` for Qwen). [apps/site/docs/en/model-config.mdx:29-29]()
- `MIDSCENE_MODEL_REASONING_EFFORT`: Controls the intensity (`low`, `medium`, `high`) for models like GPT-5 or Gemini. [apps/site/docs/en/model-config.mdx:28-28]()

Sources: [apps/site/docs/en/model-config.mdx:27-29](), [apps/site/docs/zh/model-config.mdx:77-107](), [packages/shared/src/env/types.ts:32-37]()

## Configuration Priority and Legacy Support

Midscene prioritizes specific `MIDSCENE_MODEL_*` variables but maintains compatibility with standard OpenAI environment variables and legacy vision flags.

1.  **New Variables**: `MIDSCENE_MODEL_API_KEY`, `MIDSCENE_MODEL_BASE_URL` (Highest priority). [apps/site/docs/en/model-config.mdx:10-15]()
2.  **Legacy OpenAI**: `OPENAI_API_KEY`, `OPENAI_BASE_URL` (Fallback). [packages/shared/src/env/types.ts:46-50]()
3.  **Legacy Vision Flags**: Variables like `MIDSCENE_USE_QWEN3_VL` or `MIDSCENE_USE_DOUBAO_VISION` are mapped to the corresponding `MIDSCENE_MODEL_FAMILY` internally via `legacyConfigToModelFamily`. [packages/shared/src/env/parse-model-config.ts:98-140]()
4.  **Proxy Handling**: Supports `httpProxy` and `socksProxy`. The system sanitizes proxy URLs for logging by masking passwords to prevent sensitive data leakage. [packages/core/src/ai-model/service-caller/index.ts:186-202]()

Sources: [apps/site/docs/en/model-config.mdx:10-15](), [packages/shared/src/env/types.ts:46-63](), [packages/shared/src/env/parse-model-config.ts:187-223](), [packages/core/src/ai-model/service-caller/index.ts:169-218]()

---

# Page: Platform Integrations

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

# Page: Web Browser Automation

# Web Browser Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [packages/web-integration/src/bridge-mode/agent-cli-side.ts](packages/web-integration/src/bridge-mode/agent-cli-side.ts)
- [packages/web-integration/src/bridge-mode/browser.ts](packages/web-integration/src/bridge-mode/browser.ts)
- [packages/web-integration/src/bridge-mode/common.ts](packages/web-integration/src/bridge-mode/common.ts)
- [packages/web-integration/src/bridge-mode/index.ts](packages/web-integration/src/bridge-mode/index.ts)
- [packages/web-integration/src/bridge-mode/io-client.ts](packages/web-integration/src/bridge-mode/io-client.ts)
- [packages/web-integration/src/bridge-mode/io-server.ts](packages/web-integration/src/bridge-mode/io-server.ts)
- [packages/web-integration/src/bridge-mode/page-browser-side.ts](packages/web-integration/src/bridge-mode/page-browser-side.ts)
- [packages/web-integration/src/chrome-extension/page.ts](packages/web-integration/src/chrome-extension/page.ts)
- [packages/web-integration/src/playwright/index.ts](packages/web-integration/src/playwright/index.ts)
- [packages/web-integration/src/playwright/page.ts](packages/web-integration/src/playwright/page.ts)
- [packages/web-integration/src/puppeteer/base-page.ts](packages/web-integration/src/puppeteer/base-page.ts)
- [packages/web-integration/src/puppeteer/index.ts](packages/web-integration/src/puppeteer/index.ts)
- [packages/web-integration/src/puppeteer/page.ts](packages/web-integration/src/puppeteer/page.ts)
- [packages/web-integration/src/web-element.ts](packages/web-integration/src/web-element.ts)
- [packages/web-integration/src/web-page.ts](packages/web-integration/src/web-page.ts)
- [packages/web-integration/tests/unit-test/agent.test.ts](packages/web-integration/tests/unit-test/agent.test.ts)
- [packages/web-integration/tests/unit-test/bridge/io.test.ts](packages/web-integration/tests/unit-test/bridge/io.test.ts)
- [packages/web-integration/tests/unit-test/bridge/security.test.ts](packages/web-integration/tests/unit-test/bridge/security.test.ts)
- [packages/web-integration/tests/unit-test/chrome-extension-debugger-race.test.ts](packages/web-integration/tests/unit-test/chrome-extension-debugger-race.test.ts)
- [packages/web-integration/tests/unit-test/page-task-executor-rightclick.test.ts](packages/web-integration/tests/unit-test/page-task-executor-rightclick.test.ts)
- [packages/web-integration/tests/unit-test/page-task-executor-waitFor.test.ts](packages/web-integration/tests/unit-test/page-task-executor-waitFor.test.ts)

</details>



This document details Midscene's web browser automation capabilities, focusing primarily on the `Page` class abstraction which standardizes interactions across Puppeteer and Playwright browser frameworks. It also covers the mechanisms for element location via XPath, handling page navigation and waiting for network idle, and specialized web integrations.

---

## Page Abstraction Architecture

Midscene encapsulates Puppeteer and Playwright browser page objects inside a unified `Page` class, implementing the common `AbstractInterface` contract from `@midscene/core/device`. This design enables AI-driven UI automation logic to interact with web pages in a platform-agnostic manner.

- The `Page` class accepts generic parameters to distinguish Puppeteer vs Playwright usage:
  - `AgentType` — `'puppeteer'` or `'playwright'` [packages/web-integration/src/puppeteer/base-page.ts:197-197]().
  - `InterfaceType` — the native page object: `PuppeteerPage` or `PlaywrightPage` [packages/web-integration/src/puppeteer/base-page.ts:198-198]().

- The internal `underlyingPage` retains the direct Puppeteer/Playwright instance [packages/web-integration/src/puppeteer/base-page.ts:201-201]().
- Common web-specific device actions are provided through an action space combining default and custom user actions [packages/web-integration/src/puppeteer/base-page.ts:228-235]().

**Class and Interface Relationship Diagram:**

```mermaid
graph TB
    subgraph "Code Entities"
        AbstractInterface["AbstractInterface<br/>(@midscene/core/device)"]
        Page["Page&lt;AgentType, InterfaceType&gt;<br/>(packages/web-integration/src/puppeteer/base-page.ts)"]
        PuppeteerWebPage["PuppeteerWebPage<br/>(packages/web-integration/src/puppeteer/page.ts)"]
        PlaywrightWebPage["PlaywrightWebPage<br/>(packages/web-integration/src/playwright/page.ts)"]
        ChromeExtensionProxyPage["ChromeExtensionProxyPage<br/>(packages/web-integration/src/chrome-extension/page.ts)"]
        
        PuppeteerPage["PuppeteerPage<br/>(puppeteer native)"]
        PlaywrightPage["PlaywrightPage<br/>(playwright native)"]
    end
    
    AbstractInterface -.implements.-> Page
    AbstractInterface -.implements.-> ChromeExtensionProxyPage
    
    Page <|-- PuppeteerWebPage
    Page <|-- PlaywrightWebPage
    
    PuppeteerPage -.wrapped by.-> PuppeteerWebPage
    PlaywrightPage -.wrapped by.-> PlaywrightWebPage
    
    Page -->|"interfaceType: 'puppeteer' | 'playwright'"| UnderlyingPage["underlyingPage: InterfaceType"]
```

Sources: [packages/web-integration/src/puppeteer/base-page.ts:196-201](), [packages/web-integration/src/puppeteer/page.ts:7-7](), [packages/web-integration/src/playwright/page.ts:7-7](), [packages/web-integration/src/chrome-extension/page.ts:157-157]()

---

## Core Interface Methods and Action Space

The `Page` class fully implements the `AbstractInterface` API required by Midscene’s AI agents to control browsers.

- **actionSpace()**: Returns the list of supported device-level actions on web pages. This includes `Tap`, `Input`, `Scroll`, `Navigate`, `Reload`, and `GoBack`, defined in `commonWebActionsForWebPage` [packages/web-integration/src/web-page.ts:38-39]().
- **evaluateJavaScript(script: string)**: Runs arbitrary JavaScript code within the page context using the underlying driver's `evaluate` method [packages/web-integration/src/puppeteer/base-page.ts:276-281]().
- **screenshotBase64()**: Captures the current page view as a base64 string, handling device scale factors (DPR) to ensure coordinate consistency [packages/web-integration/src/puppeteer/base-page.ts:353-375](). It uses `createImgBase64ByFormat` for standardization [packages/web-integration/src/puppeteer/base-page.ts:27-27]().

**Web Actions Relationship Diagram:**

```mermaid
graph LR
    subgraph "AbstractInterface Implementation"
        ActionSpace["actionSpace()<br/>(commonWebActionsForWebPage)"]
        Screenshot["screenshotBase64()<br/>(createImgBase64ByFormat)"]
        ElementTree["getElementsNodeTree()<br/>(getElementInfosScriptContent)"]
        Evaluate["evaluateJavaScript(script)"]
    end
    
    subgraph "Web Actions Mapping"
        ActionSpace --> Mouse["mouse.click/move/wheel"]
        ActionSpace --> Keyboard["keyboard.type/press"]
        ActionSpace --> ScrollMethods["scrollUp/Down/Left/Right"]
    end
    
    subgraph "Web Lifecycle"
        Evaluate --> FileChooser["registerFileChooserListener"]
        ActionSpace --> Hooks["beforeInvokeAction / afterInvokeAction"]
    end
```

Sources: [packages/web-integration/src/puppeteer/base-page.ts:228-235](), [packages/web-integration/src/puppeteer/base-page.ts:276-281](), [packages/web-integration/src/web-page.ts:38-39](), [packages/web-integration/src/puppeteer/base-page.ts:27-27]()

---

## Navigation and Network Idle Waiting Mechanisms

To ensure that the web page is fully loaded and stable before performing AI interactions, the `Page` class implements specialized waiting logic.

- **waitForNavigation(moment, actionName?)**:
  - Monitors the presence of the `<html>` selector via `waitForSelector` to detect completion of page loads [packages/web-integration/src/puppeteer/base-page.ts:303-311]().
  - Uses `waitForNavigationTimeout` (default `DEFAULT_WAIT_FOR_NAVIGATION_TIMEOUT` = 5000ms) [packages/web-integration/src/puppeteer/base-page.ts:20-20](), [packages/web-integration/src/puppeteer/base-page.ts:265-266]().
  - Specifically handles `BROWSER_NAVIGATION_ERROR_PATTERN` to detect destroyed execution contexts during navigation [packages/web-integration/src/puppeteer/base-page.ts:54-55]().

- **waitForNetworkIdle(moment, actionName?)**:
  - For Puppeteer, it utilizes the native `waitForNetworkIdle` with an idle window controlled by `DEFAULT_WAIT_FOR_NETWORK_IDLE_TIMEOUT` [packages/web-integration/src/puppeteer/base-page.ts:321-331]().
  - For Playwright, it uses `waitForLoadState('networkidle')` [packages/web-integration/src/puppeteer/base-page.ts:340-349]().
  - These mechanisms reduce flakiness by ensuring asynchronous resources have finished loading before AI analysis [packages/web-integration/src/puppeteer/base-page.ts:21-22]().

**Navigation and Network Waiting Flow Diagram:**

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Page as "Page.ts"
    participant Browser as "Puppeteer/Playwright"
    
    Agent->>Page: afterInvokeAction(actionName, param)
    
    par Navigation Check
        Page->>Page: waitForNavigation(moment, actionName)
        alt timeout > 0
            Page->>Browser: waitForSelector('html', { timeout })
            Browser-->>Page: Success or Timeout Warning
        end
    and Network Check
        Page->>Page: waitForNetworkIdle(moment, actionName)
        alt interfaceType === 'puppeteer'
            Page->>Browser: waitForNetworkIdle({ idleTime: 200, timeout })
        else interfaceType === 'playwright'
            Page->>Browser: waitForLoadState('networkidle')
        end
        Browser-->>Page: Success or Timeout Warning
    end
    
    Page-->>Agent: Action Finished
```

Sources: [packages/web-integration/src/puppeteer/base-page.ts:302-315](), [packages/web-integration/src/puppeteer/base-page.ts:317-351](), [packages/web-integration/src/puppeteer/base-page.ts:20-22]()

---

## Element Localization and XPath Caching

Midscene uses a sophisticated element extraction and localization system to bridge the gap between AI visual planning and DOM execution.

- **Element Extraction**: The framework uses `getElementInfosScriptContent` to inject extraction logic into the browser [packages/web-integration/src/puppeteer/base-page.ts:32-33](). This script extracts `ElementInfo` objects, which include content, bounding rectangles, and attributes [packages/web-integration/src/puppeteer/base-page.ts:24-24]().
- **XPath Caching**: The `WebElementCacheFeature` allows caching of element locations based on XPaths [packages/web-integration/src/puppeteer/base-page.ts:40-40](). This feature is configured with `CacheFeatureOptions` [packages/web-integration/src/puppeteer/base-page.ts:39-39]() and uses `sanitizeXpaths` to normalize XPath expressions [packages/web-integration/src/puppeteer/base-page.ts:43-43](). The `judgeOrderSensitive` function helps determine if the order of elements is critical for caching [packages/web-integration/src/puppeteer/base-page.ts:42-42]().
- **Coordinate Handling**: Midscene calculates `shrunkShotToLogicalRatio` to map physical screenshot pixels to logical browser coordinates [packages/web-integration/src/puppeteer/base-page.ts:360-360](). This ensures that AI-predicted bounding boxes (bbox) are accurately translated to executable click points [packages/web-integration/src/puppeteer/base-page.ts:41-41]().

Sources: [packages/web-integration/src/puppeteer/base-page.ts:32-33](), [packages/web-integration/src/puppeteer/base-page.ts:40-40](), [packages/web-integration/src/puppeteer/base-page.ts:24-24](), [packages/web-integration/src/puppeteer/base-page.ts:360-360](), [packages/web-integration/src/puppeteer/base-page.ts:41-41]()

---

## Chrome Extension and Bridge Mode

Midscene provides a specialized `ChromeExtensionProxyPage` and a "Bridge Mode" for scenarios where direct Puppeteer/Playwright control is not feasible.

- **ChromeExtensionProxyPage**: This class implements `AbstractInterface` [packages/web-integration/src/chrome-extension/page.ts:157-157]() and interacts with page tabs via the Chrome Extension. It handles tab management, including setting the active tab [packages/web-integration/src/chrome-extension/page.ts:192-199]() and retrieving browser tabs [packages/web-integration/src/chrome-extension/page.ts:210-227]().
- **Debugger Attachment**: It uses a lazy attach pattern for the `chrome.debugger` to send CDP commands [packages/web-integration/src/chrome-extension/page.ts:243-260]().
- **Visual Feedback**: Injects scripts for "water flow" animations to show AI actions in real-time [packages/web-integration/src/chrome-extension/page.ts:41-45]().
- **Navigation Waiting**: Implements `waitForTabNavigationComplete` to ensure `tabs.update()` has settled before sending subsequent commands [packages/web-integration/src/chrome-extension/page.ts:67-132]().
- **Bridge Mode**: The `AgentOverChromeBridge` class [packages/web-integration/src/bridge-mode/agent-cli-side.ts:228-228]() allows the CLI-side agent to communicate with the browser-side `ExtensionBridgePageBrowserSide` [packages/web-integration/src/bridge-mode/page-browser-side.ts:79-79]() via a Socket.IO server (`BridgeServer`) [packages/web-integration/src/bridge-mode/io-server.ts:57-57]() and client (`BridgeClient`) [packages/web-integration/src/bridge-mode/io-client.ts:16-16](). This enables automation of browser tabs from a separate process, often used for the Midscene Studio Electron app.

**Bridge Mode Architecture Diagram:**

```mermaid
graph LR
    subgraph "CLI Side"
        AgentCliSide["AgentOverChromeBridge<br/>(packages/web-integration/src/bridge-mode/agent-cli-side.ts)"]
        BridgeServer["BridgeServer<br/>(packages/web-integration/src/bridge-mode/io-server.ts)"]
    end

    subgraph "Browser Side (Chrome Extension)"
        ExtensionBridgePage["ExtensionBridgePageBrowserSide<br/>(packages/web-integration/src/bridge-mode/page-browser-side.ts)"]
        BridgeClient["BridgeClient<br/>(packages/web-integration/src/bridge-mode/io-client.ts)"]
        ChromeExtensionProxyPage["ChromeExtensionProxyPage<br/>(packages/web-integration/src/chrome-extension/page.ts)"]
    end

    AgentCliSide -- "Calls methods on proxy" --> BridgeServer
    BridgeServer -- "Socket.IO connection" --> BridgeClient
    BridgeClient -- "Invokes methods on" --> ExtensionBridgePage
    ExtensionBridgePage -- "Extends" --> ChromeExtensionProxyPage
    ChromeExtensionProxyPage -- "Interacts with" --> ChromeTabsAPI["chrome.tabs API"]
    ChromeExtensionProxyPage -- "Interacts with" --> ChromeDebuggerAPI["chrome.debugger API"]
```

Sources: [packages/web-integration/src/chrome-extension/page.ts:157-157](), [packages/web-integration/src/chrome-extension/page.ts:192-199](), [packages/web-integration/src/chrome-extension/page.ts:41-45](), [packages/web-integration/src/chrome-extension/page.ts:67-132](), [packages/web-integration/src/bridge-mode/agent-cli-side.ts:228-228](), [packages/web-integration/src/bridge-mode/page-browser-side.ts:79-79](), [packages/web-integration/src/bridge-mode/io-server.ts:57-57](), [packages/web-integration/src/bridge-mode/io-client.ts:16-16]()

---

## Playwright AI Fixture

For seamless integration into existing Playwright test suites, Midscene provides `PlaywrightAiFixture`.

- **Fixture Extension**: Extends the standard Playwright `test` instance to provide `ai`, `aiQuery`, and `aiAssert` directly in test arguments [packages/web-integration/src/playwright/ai-fixture.ts:172-177]().
- **Agent Lifecycle**: Manages the creation and destruction of `PlaywrightAgent` or `PlaywrightBrowserAgent` instances per test case [packages/web-integration/src/playwright/ai-fixture.ts:136-187]().
- **Report Integration**: Automatically building report tags using `buildPlaywrightReportTag` and appending them to Playwright's annotations via `midsceneDumpAnnotationId` [packages/web-integration/src/playwright/ai-fixture.ts:151-151](), [packages/web-integration/src/playwright/ai-fixture.ts:50-50]().
- **Cache Configuration**: Automatically generates cache IDs based on the test file and title via `groupAndCaseForTest` [packages/web-integration/src/playwright/ai-fixture.ts:24-47](), [packages/web-integration/src/playwright/ai-fixture.ts:88-94]().

Sources: [packages/web-integration/src/playwright/ai-fixture.ts:172-177](), [packages/web-integration/src/playwright/ai-fixture.ts:136-187](), [packages/web-integration/src/playwright/ai-fixture.ts:24-47](), [packages/web-integration/src/playwright/ai-fixture.ts:88-94]()

---

## Specialized Web Features

- **New Tab Interception**: `limitOpenNewTabScript` intercepts `window.open` and `target="_blank"` links to keep navigation in the same tab, simplifying AI state management [packages/web-integration/src/web-element.ts:8-8]().
- **File Chooser Handling**: Support for registering file chooser listeners across Puppeteer and Bridge mode [packages/web-integration/src/puppeteer/base-page.ts:210-213]().
- **Chrome Select Rendering**: Midscene often defaults to forcing Chrome to render `select` elements as standard HTML to ensure they are visible in screenshots captured by drivers [packages/web-integration/src/puppeteer/base-page.ts:400-400]().
- **Visual Updates**: `flushPendingVisualUpdate` is used to wait for browser repaints after input actions, ensuring screenshots reflect the latest UI state [packages/web-integration/src/puppeteer/base-page.ts:65-68]().

Sources: [packages/web-integration/src/web-element.ts:8-8](), [packages/web-integration/src/puppeteer/base-page.ts:210-213](), [packages/web-integration/src/puppeteer/base-page.ts:400-400](), [packages/web-integration/src/puppeteer/base-page.ts:65-68]()

---

# Page: Android Device Automation

# Android Device Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/reference/index.mdx](apps/site/docs/en/reference/index.mdx)
- [apps/site/docs/zh/reference/index.mdx](apps/site/docs/zh/reference/index.mdx)
- [packages/android-playground/.gitignore](packages/android-playground/.gitignore)
- [packages/android/.gitignore](packages/android/.gitignore)
- [packages/android/scripts/download-retry.mjs](packages/android/scripts/download-retry.mjs)
- [packages/android/scripts/download-scrcpy-server.mjs](packages/android/scripts/download-scrcpy-server.mjs)
- [packages/android/scripts/download-yadb.mjs](packages/android/scripts/download-yadb.mjs)
- [packages/android/scripts/github-release-asset.mjs](packages/android/scripts/github-release-asset.mjs)
- [packages/android/src/device.ts](packages/android/src/device.ts)
- [packages/android/src/scrcpy-device-adapter.ts](packages/android/src/scrcpy-device-adapter.ts)
- [packages/android/src/scrcpy-manager.ts](packages/android/src/scrcpy-manager.ts)
- [packages/android/src/visual-action-registry.ts](packages/android/src/visual-action-registry.ts)
- [packages/android/tests/ai/android-emulator-smoke.test.ts](packages/android/tests/ai/android-emulator-smoke.test.ts)
- [packages/android/tests/ai/todo.test.ts](packages/android/tests/ai/todo.test.ts)
- [packages/android/tests/android-emulator-ui-dump.ts](packages/android/tests/android-emulator-ui-dump.ts)
- [packages/android/tests/unit-test/android-emulator-ui-dump.test.ts](packages/android/tests/unit-test/android-emulator-ui-dump.test.ts)
- [packages/android/tests/unit-test/download-retry.test.ts](packages/android/tests/unit-test/download-retry.test.ts)
- [packages/android/tests/unit-test/open-frame-source.test.ts](packages/android/tests/unit-test/open-frame-source.test.ts)
- [packages/android/tests/unit-test/page.test.ts](packages/android/tests/unit-test/page.test.ts)
- [packages/android/tests/unit-test/scrcpy-adapter.test.ts](packages/android/tests/unit-test/scrcpy-adapter.test.ts)
- [packages/android/tests/unit-test/scrcpy-manager.test.ts](packages/android/tests/unit-test/scrcpy-manager.test.ts)
- [packages/android/tests/unit-test/scrcpy-server-version.test.ts](packages/android/tests/unit-test/scrcpy-server-version.test.ts)
- [packages/android/tests/unit-test/visual-action-registry.test.ts](packages/android/tests/unit-test/visual-action-registry.test.ts)
- [packages/android/tests/unit-test/yadb-download.test.ts](packages/android/tests/unit-test/yadb-download.test.ts)
- [packages/core/src/device/device-options.ts](packages/core/src/device/device-options.ts)
- [packages/core/tests/unit-test/device-options.test.ts](packages/core/tests/unit-test/device-options.test.ts)

</details>



This document provides a technical deep dive into Midscene's Android device automation implementation. It covers the `AndroidDevice` class architecture, ADB integration, screenshot capture strategies (standard ADB vs. scrcpy optimization), input method handling (native ADB vs. YADB for Unicode), and the Android-specific action space.

## AndroidDevice Class Architecture

The `AndroidDevice` class implements the `AbstractInterface` contract to provide Android-specific automation capabilities through ADB (Android Debug Bridge). The class manages device connection state, screenshot capture, input handling, and action execution with sophisticated caching and optimization strategies.

Title: AndroidDevice Code Entity Space
```mermaid
graph TB
    subgraph "AndroidDevice_Class [packages/android/src/device.ts]"
        Constructor["AndroidDevice(deviceId, options)"]
        State["Internal_State<br/>- adb: ADB instance<br/>- devicePixelRatio<br/>- cachedScreenSize<br/>- scrcpyAdapter<br/>- appNameMapping"]
        Connection["Connection_Management<br/>connect()<br/>getAdb()<br/>createAdbProxy()"]
        Screenshot["Screenshot_Methods<br/>screenshotBase64()<br/>getScrcpyAdapter()"]
        Input["Input_Methods<br/>typeText()<br/>clearInput()<br/>execYadb()"]
        Actions["Action_Space<br/>actionSpace()<br/>tapPoint()<br/>performActionScroll()"]
    end
    
    subgraph "External_Dependencies"
        ADB_Lib["appium-adb<br/>ADB Command Execution"]
        Scrcpy_Manager["ScrcpyDeviceAdapter<br/>Fast H.264 Screenshot"]
        YADB_Bin["YADB Binary<br/>Unicode Input Support"]
        DeviceOS["Android Device<br/>via ADB Protocol"]
    end
    
    Constructor --> State
    State --> Connection
    State --> Screenshot
    State --> Input
    State --> Actions
    
    Connection --> ADB_Lib
    Screenshot --> ADB_Lib
    Screenshot --> Scrcpy_Manager
    Input --> ADB_Lib
    Input --> YADB_Bin
    
    ADB_Lib --> DeviceOS
    Scrcpy_Manager --> DeviceOS
    YADB_Bin --> DeviceOS
```
**Sources:** [packages/android/src/device.ts:1-147](), [packages/android/src/device.ts:505-610](), [packages/android/src/scrcpy-device-adapter.ts:57-82]()

The `AndroidDevice` maintains several key pieces of state:
- `adb`: The ADB instance for device communication, lazy-initialized via the `appium-adb` library. [packages/android/src/device.ts:43]()
- `devicePixelRatio`: Computed from display density for coordinate scaling. [packages/android/src/device.ts:615-620]()
- `scrcpyAdapter`: Optional high-performance screenshot adapter using `ScrcpyDeviceAdapter`. [packages/android/src/device.ts:50-52]()
- `appNameMapping`: Mapping from friendly app names to package names. [packages/android/src/device.ts:188]()

## ADB Connection and Proxy Management

The ADB connection lifecycle uses lazy initialization with a proxy pattern to ensure proper error handling and connection reuse.

Title: ADB Interaction Flow
```mermaid
sequenceDiagram
    participant User
    participant AndroidDevice
    participant getAdb
    participant ADB_Proxy
    participant Device
    
    User->>AndroidDevice: connect()
    AndroidDevice->>getAdb: Initialize connection
    
    alt First Connection
        getAdb->>getAdb: Create connectingAdb Promise
        getAdb->>Device: Test connection via ADB
        getAdb->>getAdb: Store in this.adb
        getAdb-->>AndroidDevice: ADB instance
    else Already Connected
        getAdb-->>AndroidDevice: Return cached this.adb
    end
    
    AndroidDevice->>ADB_Proxy: createAdbProxy(adb)
    ADB_Proxy-->>AndroidDevice: Proxied ADB
    
    User->>ADB_Proxy: shell("input tap 100 200")
    ADB_Proxy->>Device: Execute shell command
    
    alt Error Occurs
        ADB_Proxy-->>User: Enhanced error with ADB path
    end
```
**Sources:** [packages/android/src/device.ts:505-570](), [packages/android/src/device.ts:572-610]()

The `createAdbProxy` wrapper intercepts all ADB method calls to check the `destroyed` flag and enhance error messages with contextual information (like the ADB executable path). [packages/android/src/device.ts:572-610]()

## Screenshot Capture and Scrcpy Optimization

`AndroidDevice` supports two screenshot capture strategies: high-performance scrcpy streaming and standard ADB capture.

### Scrcpy Screenshot Optimization
The `ScrcpyScreenshotManager` provides significantly faster screenshot capture (16-50ms) by maintaining a persistent H.264 video stream. It uses `ffmpeg` to decode frames and detects keyframes to ensure image validity. [packages/android/src/scrcpy-manager.ts:66-76](), [packages/android/src/scrcpy-manager.ts:149-178]()

- **Keyframe Detection**: Scans for H.264 start codes (`0x00 0x00 0x00 0x01` or `0x00 0x00 0x01`) to identify valid frames (NAL types 5, 7, or 8). [packages/android/src/scrcpy-manager.ts:135-143](), [packages/android/src/scrcpy-manager.ts:149-178]()
- **Hardware Encoder Constraints**: The manager clamps `videoBitRate` to a safe limit (100Mbps) to avoid crashing Android hardware encoders. [packages/android/src/scrcpy-manager.ts:18-19](), [packages/android/src/scrcpy-manager.ts:110-116]()
- **Configuration**: Managed via `scrcpyConfig`, supporting `maxSize` (scaling), `idleTimeoutMs` (auto-disconnect), and `videoBitRate`. [packages/core/src/device/device-options.ts:110-141]()
- **Fallback**: If scrcpy fails or produces stale frames, the system throws a `ScrcpyFreshFrameUnavailableError` and falls back to standard capture. [packages/android/src/scrcpy-manager.ts:81-88](), [packages/android/src/scrcpy-device-adapter.ts:226-250]()

### Standard ADB Strategy
1. **Primary**: `adb.takeScreenshot()` via the ADB protocol. [packages/android/tests/unit-test/page.test.ts:39]()
2. **Fallback**: Shell-based `screencap` for specific requirements or protocol failures. [packages/android/src/device.ts:684-690]()

**Sources:** [packages/android/src/scrcpy-device-adapter.ts:153-171](), [packages/android/src/scrcpy-manager.ts:18-20](), [packages/android/src/scrcpy-manager.ts:149-178](), [packages/core/src/device/device-options.ts:110-141]()

## Text Input and YADB Integration

Midscene uses a two-path input strategy to balance performance and Unicode compatibility, controlled by `imeStrategy`. [packages/core/src/device/device-options.ts:35-36]()

Title: Android Input Routing Logic
```mermaid
graph TD
    Input["typeText(text)"]
    CheckYadb["shouldUseYadbForText(text)"]
    
    subgraph "Native_Path"
        Native["adb.inputText(line)"]
    end
    
    subgraph "YADB_Path"
        PushYadb["ensureYadb()"]
        Escape["escapeForShell(text)"]
        ExecYadb["execYadb(escapedText)"]
    end
    
    Input --> CheckYadb
    CheckYadb -- "ASCII Only" --> Native
    CheckYadb -- "Unicode / Special Chars" --> PushYadb
    PushYadb --> Escape --> ExecYadb
```
**Sources:** [packages/android/src/device.ts:203-248](), [packages/android/src/device.ts:762-768](), [packages/core/src/device/device-options.ts:35-36]()

- **YADB (Yet Another Debug Bridge)**: A Java utility pushed to the device to handle Unicode characters and format specifiers that native `adb input text` cannot process. [packages/android/src/device.ts:762-768]()
- **Shell Escaping**: The `escapeForShell` function ensures text is safe for shell execution by escaping single quotes and converting newlines to literal `\n`. [packages/android/src/device.ts:210-214]()
- **Keyboard Delay**: For non-YADB input, `keyboardTypeDelay` can be used to slow down typing for devices that drop characters. [packages/core/src/device/device-options.ts:11-22]()

## Android-Specific Actions

The `AndroidDevice` defines its action space by mapping core automation intents to ADB commands. It includes standard mobile gestures and Android-specific system keys.

| Action | Description | Implementation Detail |
|--------|-------------|-----------------------|
| `Tap` | Taps a specific element | Executes `tapPoint` [packages/android/src/device.ts:717-724]() |
| `Input` | Inputs text into a field | Supports `replace`, `clear`, and `focusOnly` modes [packages/android/src/device.ts:742-760]() |
| `Scroll` | Scrolls the view | Supports `scrollUntilTop/Bottom` using `input swipe` [packages/android/src/device.ts:901-925]() |
| `Launch` | Opens a URI or App | Uses `adb.startUri` or `adb.startApp` [packages/android/src/device.ts:1016-1041]() |
| `RunAdbShell` | Executes raw shell command | Forwards command directly to the ADB instance [packages/android/src/device.ts:108-111]() |
| `AndroidBackButton` | System back button | Keyevent 4 [packages/android/src/device.ts:102]() |
| `AndroidHomeButton` | System home button | Keyevent 3 [packages/android/src/device.ts:103]() |
| `AndroidRecentAppsButton` | Recent apps view | Keyevent 187 [packages/android/src/device.ts:104]() |

**Sources:** [packages/android/src/device.ts:90-147](), [packages/android/src/device.ts:717-1041]()

### Coordinate Transformation
Coordinates provided by AI in logical space are adjusted to physical device pixels using a calculated scale ratio. This ratio is derived by comparing the logical size with the physical display dimensions obtained via `wm size`. [packages/android/src/device.ts:615-620]()

## Android Agent Integration
The `AndroidAgent` class (defined in `@midscene/android`) wraps `AndroidDevice` and provides a higher-level interface. It manages `appNameMapping` to allow AI to refer to apps by their common names and provides convenience methods for system-level navigation.

Title: Android Agent and Device Relationship
```mermaid
graph LR
    subgraph "AndroidAgent_Entity [packages/android/src/agent.ts]"
        Agent_Launch["launch(uri)"]
        Agent_Back["back()"]
        Agent_Home["home()"]
        Agent_Shell["runAdbShell(cmd, opt)"]
    end
    
    subgraph "AndroidDevice_Entity [packages/android/src/device.ts]"
        Dev_Launch["launch(uri)"]
        Dev_Adb["getAdb()"]
        Dev_Actions["actionSpace()"]
    end
    
    Agent_Launch --> Dev_Launch
    Agent_Back --> Dev_Actions
    Agent_Home --> Dev_Actions
    Agent_Shell --> Dev_Adb
```
**Sources:** [apps/site/docs/en/reference/index.mdx:30](), [packages/android/src/device.ts:1-147]()

The `runAdbShell` method in `AndroidAgent` provides an optional `timeout` parameter that bypasses the standard action space to call the ADB shell directly for fine-grained control. [packages/android/src/device.ts:108-111]()

---

# Page: iOS Device Automation

# iOS Device Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/android/scripts/run-emulator-ci-smokes.sh](packages/android/scripts/run-emulator-ci-smokes.sh)
- [packages/android/src/adb.ts](packages/android/src/adb.ts)
- [packages/android/src/agent.ts](packages/android/src/agent.ts)
- [packages/android/src/utils.ts](packages/android/src/utils.ts)
- [packages/android/tests/unit-test/adb.test.ts](packages/android/tests/unit-test/adb.test.ts)
- [packages/android/tests/unit-test/agent.test.ts](packages/android/tests/unit-test/agent.test.ts)
- [packages/android/tests/unit-test/utils.test.ts](packages/android/tests/unit-test/utils.test.ts)
- [packages/ios-playground/package.json](packages/ios-playground/package.json)
- [packages/ios/package.json](packages/ios/package.json)
- [packages/ios/src/agent.ts](packages/ios/src/agent.ts)
- [packages/ios/src/device.ts](packages/ios/src/device.ts)
- [packages/ios/src/ios-webdriver-client.ts](packages/ios/src/ios-webdriver-client.ts)
- [packages/ios/tests/ai/todo.test.ts](packages/ios/tests/ai/todo.test.ts)
- [packages/ios/tests/ios-simulator-input-retry.ts](packages/ios/tests/ios-simulator-input-retry.ts)
- [packages/ios/tests/unit-test/agent.test.ts](packages/ios/tests/unit-test/agent.test.ts)
- [packages/ios/tests/unit-test/device.test.ts](packages/ios/tests/unit-test/device.test.ts)
- [packages/ios/tests/unit-test/ios-simulator-input-retry.test.ts](packages/ios/tests/unit-test/ios-simulator-input-retry.test.ts)
- [packages/ios/tests/unit-test/ios-webdriver-client-compatibility.test.ts](packages/ios/tests/unit-test/ios-webdriver-client-compatibility.test.ts)
- [packages/webdriver/package.json](packages/webdriver/package.json)
- [packages/webdriver/src/managers/WDAManager.ts](packages/webdriver/src/managers/WDAManager.ts)

</details>



This document describes the iOS device automation subsystem in Midscene, which provides AI-driven automation capabilities for iOS devices (both physical and simulated) through WebDriverAgent integration. The `IOSDevice` class implements the `AbstractInterface` contract to enable unified automation across platforms.

## Overview and Architecture

The iOS automation system is built on top of WebDriverAgent (WDA), an Apple-developed server that implements the WebDriver protocol for iOS. Midscene communicates with the device through HTTP requests to a WDA server.

The architecture bridges high-level AI planning to low-level WDA commands:

Title: iOS Automation Architecture
```mermaid
graph TB
    subgraph "User & Agent Layer"
        IOSAgent["IOSAgent<br/>(packages/ios/src/agent.ts)"]
        YAML["YAML Scripts"]
    end
    
    subgraph "Core Automation Engine"
        ActionSpace["Action Space<br/>(Dynamic Actions)"]
        AbstractInterface["AbstractInterface<br/>(packages/core/src/device/index.ts)"]
    end
    
    subgraph "iOS Device Integration"
        IOSDevice["IOSDevice<br/>(packages/ios/src/device.ts)"]
        IOSWebDriverClient["IOSWebDriverClient<br/>(packages/ios/src/ios-webdriver-client.ts)"]
        WDAManager["WDAManager<br/>(packages/webdriver/src/managers/WDAManager.ts)"]
    end
    
    subgraph "External Services"
        WDAServer["WebDriverAgent Server<br/>(Port 8100)"]
        MJPEGServer["MJPEG Stream Server<br/>(Port 9100)"]
    end
    
    IOSAgent --> ActionSpace
    IOSAgent --> IOSDevice
    ActionSpace --> IOSDevice
    IOSDevice -- "Implements" --> AbstractInterface
    
    IOSDevice --> IOSWebDriverClient
    IOSDevice --> WDAManager
    
    IOSWebDriverClient -- "HTTP/JSON" --> WDAServer
    WDAManager -- "Lifecycle" --> WDAServer
    IOSDevice -- "Real-time stream" --> MJPEGServer
```

Sources: [packages/ios/src/device.ts:43-51](), [packages/ios/src/ios-webdriver-client.ts:11-12](), [packages/ios/src/agent.ts:39-40]()

## IOSDevice Class

The `IOSDevice` class is the primary implementation of `AbstractInterface` for iOS. It manages the connection to WebDriverAgent and provides the primitive operations required by the AI agent.

### Core Properties and Lifecycle

| Property | Type | Description |
|----------|------|-------------|
| `wdaBackend` | `IOSWebDriverClient` | Handles low-level WebDriver protocol communication [packages/ios/src/device.ts:50]() |
| `wdaManager` | `WDAManager` | Manages the WDA server process lifecycle [packages/ios/src/device.ts:51]() |
| `mjpegStreamUrl` | `string` | URL for the WDA native MJPEG server for real-time streaming [packages/ios/src/device.ts:53]() |
| `devicePixelRatio`| `number` | The scale factor (DPR) of the device [packages/ios/src/device.ts:45]() |
| `mjpegFrameSource`| `MjpegFrameSource` | Lazily-started consumer of the MJPEG stream [packages/ios/src/device.ts:55]() |

The lifecycle is managed through `connect()` and `destroy()` methods. The class supports attaching to existing sessions or creating new ones. Coordinate transformation is handled by detecting the `devicePixelRatio` during initialization [packages/ios/src/device.ts:45-46](). 

`IOSDevice` can also be extended via the `MIDSCENE_IOS_DEVICE_CLASS_OVERRIDE` environment variable, allowing users to provide a custom implementation of the device class [packages/ios/src/agent.ts:115-130]().

Sources: [packages/ios/src/device.ts:43-65](), [packages/ios/src/ios-webdriver-client.ts:11-12](), [packages/ios/src/agent.ts:115-144]()

## WebDriverAgent Integration

Midscene uses a specialized client, `IOSWebDriverClient`, to interact with WDA-specific endpoints that go beyond standard WebDriver specs.

### Command Mapping

Title: Code Entity Mapping - WDA Backend
```mermaid
graph LR
    subgraph "Midscene IOSDevice"
        Tap["tapPoint()<br/>(packages/ios/src/device.ts:122)"]
        Type["typeText()<br/>(packages/ios/src/device.ts:76)"]
        Home["pressHomeButton()<br/>(packages/ios/src/ios-webdriver-client.ts:75)"]
    end

    subgraph "IOSWebDriverClient (Backend)"
        WDA_Standard_Tap["tap()<br/>(packages/webdriver/src/clients/WebDriverClient.ts)"]
        WDA_Keys["pressKey()<br/>(packages/ios/src/ios-webdriver-client.ts:127)"]
        WDA_Launch["launchApp()<br/>(packages/ios/src/ios-webdriver-client.ts:12)"]
        WDA_Home_Backend["pressHomeButton()<br/>(packages/ios/src/ios-webdriver-client.ts:75)"]
    end

    subgraph "WDA API Endpoints"
        End_Tap["POST /session/{id}/wda/tap"]
        End_Keys["POST /session/{id}/wda/keys"]
        End_Launch["POST /session/{id}/wda/apps/launch"]
        End_Home["POST /session/{id}/wda/pressButton {name:home}"]
    end

    Tap --> WDA_Standard_Tap
    Type --> WDA_Keys
    Home --> WDA_Home_Backend
    
    WDA_Standard_Tap --> End_Tap
    WDA_Keys --> End_Keys
    WDA_Launch --> End_Launch
    WDA_Home_Backend --> End_Home
```

Sources: [packages/ios/src/device.ts:122-125](), [packages/ios/src/ios-webdriver-client.ts:12-29](), [packages/ios/src/ios-webdriver-client.ts:75-90](), [packages/ios/src/ios-webdriver-client.ts:127-220]()

## Action Space Implementation

The `actionSpace()` method defines the capabilities exposed to the AI model. It includes standard interactions and iOS-specific system actions.

### iOS-Specific Actions

Beyond standard `Tap` and `Input`, the iOS implementation provides:
- **IOSHomeButton**: Triggers the system home operation via hardware key simulation [packages/ios/src/ios-webdriver-client.ts:75-85]().
- **IOSAppSwitcher**: Opens the multitasking view using a native WDA drag gesture (`/wda/dragfromtoforduration`) starting from the bottom home indicator [packages/ios/src/ios-webdriver-client.ts:92-125]().
- **RunWdaRequest**: Allows direct execution of raw WDA REST calls using `WDA_HTTP_METHODS` (GET, POST, DELETE, PUT) [packages/ios/src/device.ts:38-39]().
- **Launch/Terminate**: Control application lifecycle via Bundle IDs or app name mapping using `/wda/apps/launch` and `/wda/apps/terminate` endpoints [packages/ios/src/ios-webdriver-client.ts:12-53]().

### Input Strategy
The `Input` action supports `replace`, `clear`, and `focusOnly` modes [packages/ios/src/device.ts:76-89]().
- **Clear**: Uses `clearActiveElement` which attempts to clear the currently focused element via the WebDriver `/element/active` endpoint and the subsequent WDA clear APIs [packages/ios/src/ios-webdriver-client.ts:226-249]().
- **Type**: `IOSWebDriverClient.pressKey` handles iOS-specific key mapping. This includes special handling for `Enter` (mapped to newline `\n`), `Backspace` (mapped to `\b`), and `Space` (` `) [packages/ios/src/ios-webdriver-client.ts:138-176](). It also supports standard WebDriver key codes for `ArrowUp`, `ArrowDown`, `ArrowLeft`, `ArrowRight`, `Home`, and `End` [packages/ios/src/ios-webdriver-client.ts:181-189]().
- **Cursor Movement**: Implemented by repeating `ArrowLeft` or `ArrowRight` key presses [packages/ios/src/device.ts:92-97]().

Sources: [packages/ios/src/device.ts:173-188](), [packages/ios/src/ios-webdriver-client.ts:75-125](), [packages/ios/src/ios-webdriver-client.ts:127-220](), [packages/ios/src/device.ts:76-97]()

## Real-time UI Observation

For high-performance UI observation, Midscene integrates with the WDA native MJPEG server.

1.  **MjpegFrameSource**: Midscene opens a frame source that consumes the MJPEG stream from the device [packages/ios/src/device.ts:55]().
2.  **WDA Settings**: During session setup, WDA is configured with specific MJPEG parameters: quality (50), framerate (30), and scaling factor (50) to balance performance and visual fidelity [packages/ios/src/ios-webdriver-client.ts:7-9]().

Sources: [packages/ios/src/device.ts:51-61](), [packages/ios/src/ios-webdriver-client.ts:7-9]()

## Screenshot-Based Scroll Detection

iOS scrolling is often non-deterministic due to inertia. Midscene uses a screenshot comparison strategy to detect when a scroll has reached the boundary.

1.  **Capture**: Screenshots are taken during the scroll operation to monitor state changes.
2.  **Comparison**: The system compares visual frames to determine if the view has stopped moving using `normalizeForComparison` to ignore minor noise [packages/ios/src/device.ts:25]().
3.  **Boundary Detection**: If consecutive screenshots are visually identical, the scroll loop terminates, indicating a boundary (top/bottom/left/right) has been reached [packages/ios/src/device.ts:199-206]().

Sources: [packages/ios/src/device.ts:190-208](), [packages/shared/src/utils.ts:41]()

## Session and Request Management

The `WebDriverClient` provides a robust base for session handling:
- **Session Scoping**: The client automatically manages the `sessionId` for all WDA requests [packages/ios/src/ios-webdriver-client.ts:13-19]().
- **App Name Mapping**: `IOSAgent` allows mapping friendly names (e.g., "Settings") to Bundle IDs (e.g., "com.apple.Preferences"). User-provided mappings take precedence over default mappings [packages/ios/src/agent.ts:61-72]().
- **Pinch Gesture**: Native support for pinch gestures is provided via the `wdaBackend.pinch` method, which takes center coordinates, distances, and duration [packages/ios/src/device.ts:107-115]().

Sources: [packages/ios/src/agent.ts:61-72](), [packages/ios/src/device.ts:107-115](), [packages/ios/src/ios-webdriver-client.ts:11-220]()

---

# Page: Chrome Extension and Bridge Mode

# Chrome Extension and Bridge Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [apps/chrome-extension/src/extension/bridge/index.less](apps/chrome-extension/src/extension/bridge/index.less)
- [apps/chrome-extension/src/extension/bridge/index.tsx](apps/chrome-extension/src/extension/bridge/index.tsx)
- [apps/chrome-extension/src/extension/confirm/index.tsx](apps/chrome-extension/src/extension/confirm/index.tsx)
- [apps/chrome-extension/src/icons/auto-connect.svg](apps/chrome-extension/src/icons/auto-connect.svg)
- [apps/chrome-extension/src/scripts/worker.ts](apps/chrome-extension/src/scripts/worker.ts)
- [apps/chrome-extension/src/utils/bridgeConnector.ts](apps/chrome-extension/src/utils/bridgeConnector.ts)
- [apps/chrome-extension/tests/bridge-start-stop.test.ts](apps/chrome-extension/tests/bridge-start-stop.test.ts)
- [apps/site/docs/en/bridge-mode.mdx](apps/site/docs/en/bridge-mode.mdx)
- [apps/site/docs/public/bridge_remote_config.png](apps/site/docs/public/bridge_remote_config.png)
- [apps/site/docs/zh/bridge-mode.mdx](apps/site/docs/zh/bridge-mode.mdx)
- [packages/web-integration/src/bridge-mode/agent-cli-side.ts](packages/web-integration/src/bridge-mode/agent-cli-side.ts)
- [packages/web-integration/src/bridge-mode/browser.ts](packages/web-integration/src/bridge-mode/browser.ts)
- [packages/web-integration/src/bridge-mode/common.ts](packages/web-integration/src/bridge-mode/common.ts)
- [packages/web-integration/src/bridge-mode/index.ts](packages/web-integration/src/bridge-mode/index.ts)
- [packages/web-integration/src/bridge-mode/io-client.ts](packages/web-integration/src/bridge-mode/io-client.ts)
- [packages/web-integration/src/bridge-mode/io-server.ts](packages/web-integration/src/bridge-mode/io-server.ts)
- [packages/web-integration/src/bridge-mode/page-browser-side.ts](packages/web-integration/src/bridge-mode/page-browser-side.ts)
- [packages/web-integration/src/chrome-extension/page.ts](packages/web-integration/src/chrome-extension/page.ts)
- [packages/web-integration/src/puppeteer/base-page.ts](packages/web-integration/src/puppeteer/base-page.ts)
- [packages/web-integration/src/web-page.ts](packages/web-integration/src/web-page.ts)
- [packages/web-integration/tests/ai/bridge/remote-access.test.ts](packages/web-integration/tests/ai/bridge/remote-access.test.ts)
- [packages/web-integration/tests/bridge-test-server.mjs](packages/web-integration/tests/bridge-test-server.mjs)
- [packages/web-integration/tests/unit-test/bridge/io.test.ts](packages/web-integration/tests/unit-test/bridge/io.test.ts)
- [packages/web-integration/tests/unit-test/bridge/security.test.ts](packages/web-integration/tests/unit-test/bridge/security.test.ts)
- [packages/web-integration/tests/unit-test/chrome-extension-debugger-race.test.ts](packages/web-integration/tests/unit-test/chrome-extension-debugger-race.test.ts)

</details>



This page documents the Chrome Extension integration and Bridge Mode architecture within Midscene. These components allow Midscene to operate directly within a browser environment and enable remote control of browser sessions via a Socket.IO-based bridge.

---

## Overview

The Chrome Extension and Bridge Mode implementation provides two primary capabilities:

1.  **Chrome Extension Mode**: Direct browser automation through Chrome DevTools Protocol (CDP), enabling recording and execution of tasks within the browser using the `ChromeExtensionProxyPage` class [packages/web-integration/src/chrome-extension/page.ts:157-158]().
2.  **Bridge Mode**: A remote control architecture using Socket.IO that allows a CLI-side agent (`AgentOverChromeBridge`) to control a browser-side extension instance (`ExtensionBridgePageBrowserSide`) [packages/web-integration/src/bridge-mode/agent-cli-side.ts:228-228]().

---

## ChromeExtensionProxyPage Architecture

`ChromeExtensionProxyPage` is the core class implementing the `AbstractInterface` for the Chrome Extension environment. It manages CDP sessions, handles user input via CDP, and provides visual feedback [packages/web-integration/src/chrome-extension/page.ts:157-158]().

### Core Components and Data Flow

Title: Chrome Extension Automation Flow
```mermaid
graph TD
    subgraph "CLI / Script Space"
        AgentBridge["AgentOverChromeBridge"]
        BridgeServer["BridgeServer"]
    end

    subgraph "Chrome Extension Space"
        BridgeClient["BridgeClient"]
        ProxyPage["ChromeExtensionProxyPage"]
        CdpKeyboard["CdpKeyboard"]
    end

    subgraph "Browser Tab Space"
        CDP["Chrome DevTools Protocol"]
        WaterFlow["midsceneWaterFlowAnimation"]
    end

    AgentBridge -- "RPC Calls" --> BridgeServer
    BridgeServer <== "Socket.IO" ==> BridgeClient
    BridgeClient -- "Invoke Methods" --> ProxyPage
    ProxyPage -- "chrome.debugger.sendCommand" --> CDP
    ProxyPage -- "Inject" --> WaterFlow
    CDP -- "Input Events" --> BrowserTab["Active Browser Tab"]

    style ProxyPage stroke-width:2px
    style AgentBridge stroke-width:2px
```
Sources: [packages/web-integration/src/bridge-mode/agent-cli-side.ts:228-230](), [packages/web-integration/src/chrome-extension/page.ts:157-158](), [packages/web-integration/src/bridge-mode/io-server.ts:139-145](), [packages/web-integration/src/chrome-extension/page.ts:247-296]()

### CDP Session Management

The class uses a lazy attachment pattern for the debugger. It only attaches to a tab when an action is required [packages/web-integration/src/chrome-extension/page.ts:242-245]().

*   **ensureDebuggerAttached**: Checks if the debugger is active; if not, calls `chrome.debugger.attach` [packages/web-integration/src/chrome-extension/page.ts:247-260]().
*   **sendCommandToDebugger**: A wrapper around `chrome.debugger.sendCommand` that handles automatic re-attachment if the debugger is detached during execution [packages/web-integration/src/chrome-extension/page.ts:262-296]().
*   **Water Flow Animation**: Upon attachment, it injects a script to provide visual feedback of AI actions (mouse movements and clicks) [packages/web-integration/src/chrome-extension/page.ts:44-45]().

Sources: [packages/web-integration/src/chrome-extension/page.ts:242-260](), [packages/web-integration/src/chrome-extension/page.ts:262-296](), [packages/web-integration/src/chrome-extension/page.ts:44-45]()

---

## Bridge Mode Architecture

Bridge Mode allows Midscene to operate in a "Client-Server" model. The CLI (Client) sends high-level AI commands, which are forwarded to the Chrome Extension (Server/Browser) for execution.

### System Entity Mapping

| System Name | Code Entity | Role |
| :--- | :--- | :--- |
| **CLI Agent** | `AgentOverChromeBridge` | Orchestrates AI planning and sends tasks to the bridge [packages/web-integration/src/bridge-mode/agent-cli-side.ts:228](). |
| **Bridge Server** | `BridgeServer` | Node.js Socket.IO server (default port 3766) that coordinates communication [packages/web-integration/src/bridge-mode/io-server.ts:57](). |
| **Bridge Client** | `BridgeClient` | Runs in the extension; receives RPC calls and executes them via the ProxyPage [packages/web-integration/src/bridge-mode/io-client.ts:15](). |
| **Proxy Interface** | `ChromeExtensionProxyPage` | Implements `AbstractInterface` to provide CDP-based automation [packages/web-integration/src/chrome-extension/page.ts:157](). |

Sources: [packages/web-integration/src/bridge-mode/agent-cli-side.ts:228](), [packages/web-integration/src/bridge-mode/io-server.ts:57](), [packages/web-integration/src/bridge-mode/io-client.ts:15](), [packages/web-integration/src/chrome-extension/page.ts:157]()

### Communication Flow

The bridge uses a custom RPC protocol over Socket.IO where the CLI side acts as the server (initiator) and the browser side acts as the client (executor) [packages/web-integration/src/bridge-mode/io-server.ts:139-145]().

Title: Bridge Mode Sequence
```mermaid
sequenceDiagram
    participant CLI as "AgentOverChromeBridge (CLI)"
    participant Server as "BridgeServer (Node.js)"
    participant Browser as "ExtensionBridgePageBrowserSide"
    
    CLI->>Server: "call('screenshotBase64', args)"
    Server->>Browser: "BridgeEvent.Call (via Socket.IO)"
    Browser->>Browser: "chrome.debugger.sendCommand('Page.captureScreenshot')"
    Browser-->>Server: "BridgeEvent.CallResponse (base64 data)"
    Server-->>CLI: "return base64"
```
Sources: [packages/web-integration/src/bridge-mode/io-server.ts:223-231](), [packages/web-integration/src/bridge-mode/page-browser-side.ts:117-194](), [packages/web-integration/src/bridge-mode/agent-cli-side.ts:87-102]()

---

## Key Implementation Details

### Visual Feedback: Water Flow Animation
Midscene injects a "water flow" animation to visualize AI interactions.
*   **Injection**: `injectWaterFlowAnimation` script is defined in dynamic scripts [packages/web-integration/src/chrome-extension/dynamic-scripts.ts:44]() and called during debugger setup.
*   **Mouse Tracking**: The `showMousePointer(x, y)` method updates the visual cursor position in the browser UI via `Runtime.evaluate` [packages/web-integration/src/chrome-extension/page.ts:44-45]().
*   **Screenshot Handling**: The animation logic is typically hidden before taking a screenshot to ensure the AI model sees a clean page.

Sources: [packages/web-integration/src/chrome-extension/page.ts:44-45](), [packages/web-integration/src/chrome-extension/dynamic-scripts.ts:44]()

### CDP Input Simulation
Since the extension doesn't have direct OS-level mouse control, it uses the CDP `Input` domain:
*   **Keyboard**: `CdpKeyboard` simulates typing by sending `keyDown` and `keyUp` events [packages/web-integration/src/chrome-extension/cdpInput.ts:40]().
*   **Bridge Routing**: Key events are routed from CLI to Browser via `KeyboardEvent.Type` and `KeyboardEvent.Press` constants [packages/web-integration/src/bridge-mode/common.ts:69-73]().

Sources: [packages/web-integration/src/chrome-extension/cdpInput.ts:40](), [packages/web-integration/src/bridge-mode/common.ts:69-73]()

### Bridge Security and Permissions
To prevent unauthorized remote control, the extension includes a security layer:
*   **Origin Validation**: `isTrustedOrigin` rejects connections from untrusted browser origins to prevent Cross-Site WebSocket Hijacking (CSWSH) [packages/web-integration/src/bridge-mode/io-server.ts:36-40]().
*   **Confirmation Gate**: `ExtensionBridgePageBrowserSide` uses a `confirmationPromise` to block commands until the user explicitly allows the connection via `onConnectionRequest` [packages/web-integration/src/bridge-mode/page-browser-side.ts:111-115]().

Sources: [packages/web-integration/src/bridge-mode/io-server.ts:36-40](), [packages/web-integration/src/bridge-mode/page-browser-side.ts:111-115]()

### Bridge Mode Session Management
The `BridgeServer` handles the lifecycle of the Socket.IO connection on the CLI side. It includes logic to:
*   **Kill Conflict Servers**: Optionally kill existing processes on the same port before starting via `killRunningServer` [packages/web-integration/src/bridge-mode/io-server.ts:42-54]().
*   **Version Checking**: Logs both CLI-side and browser-side versions upon connection [packages/web-integration/src/bridge-mode/io-server.ts:207-213]().
*   **Pending Call Management**: Maintains a map of `calls` and triggers callbacks when responses arrive [packages/web-integration/src/bridge-mode/io-server.ts:223-231]().
*   **Socket Management**: Configures `pingTimeout` (60s) to tolerate Chrome MV3 Service Worker suspension cycles [packages/web-integration/src/bridge-mode/io-server.ts:144-145]().
*   **Tab Management**: `ExtensionBridgePageBrowserSide` provides `waitForTabNavigationComplete` to ensure new tabs are ready before automation begins [packages/web-integration/src/bridge-mode/page-browser-side.ts:29-77]().

Sources: [packages/web-integration/src/bridge-mode/io-server.ts:42-54](), [packages/web-integration/src/bridge-mode/io-server.ts:207-231](), [packages/web-integration/src/bridge-mode/io-server.ts:144-145](), [packages/web-integration/src/bridge-mode/page-browser-side.ts:29-77]()

---

## Summary of Classes

| Class | File Path | Responsibility |
| :--- | :--- | :--- |
| `ChromeExtensionProxyPage` | `packages/web-integration/src/chrome-extension/page.ts` | Main CDP implementation of `AbstractInterface` [packages/web-integration/src/chrome-extension/page.ts:157](). |
| `AgentOverChromeBridge` | `packages/web-integration/src/bridge-mode/agent-cli-side.ts` | CLI-side Agent that communicates via Bridge [packages/web-integration/src/bridge-mode/agent-cli-side.ts:228](). |
| `BridgeServer` | `packages/web-integration/src/bridge-mode/io-server.ts` | Socket.IO server for Bridge Mode [packages/web-integration/src/bridge-mode/io-server.ts:57](). |
| `ExtensionBridgePageBrowserSide` | `packages/web-integration/src/bridge-mode/page-browser-side.ts` | Browser-side coordinator for Bridge Mode [packages/web-integration/src/bridge-mode/page-browser-side.ts:79](). |
| `BridgeClient` | `packages/web-integration/src/bridge-mode/io-client.ts` | Socket.IO client handling RPC in the browser [packages/web-integration/src/bridge-mode/io-client.ts:15](). |

Sources: [packages/web-integration/src/chrome-extension/page.ts:157](), [packages/web-integration/src/bridge-mode/agent-cli-side.ts:228](), [packages/web-integration/src/bridge-mode/io-server.ts:57](), [packages/web-integration/src/bridge-mode/page-browser-side.ts:79](), [packages/web-integration/src/bridge-mode/io-client.ts:15]()

---

# Page: Desktop Computer Automation

# Desktop Computer Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/computer-linux/package.json](packages/computer-linux/package.json)
- [packages/computer-mac/package.json](packages/computer-mac/package.json)
- [packages/computer-playground/package.json](packages/computer-playground/package.json)
- [packages/computer-win/package.json](packages/computer-win/package.json)
- [packages/computer/bin/darwin/rdp-helper](packages/computer/bin/darwin/rdp-helper)
- [packages/computer/native/rdp/CMakeLists.txt](packages/computer/native/rdp/CMakeLists.txt)
- [packages/computer/native/rdp/include/rdp_helper_connection_policy.hpp](packages/computer/native/rdp/include/rdp_helper_connection_policy.hpp)
- [packages/computer/native/rdp/include/rdp_helper_session.hpp](packages/computer/native/rdp/include/rdp_helper_session.hpp)
- [packages/computer/native/rdp/include/rdp_helper_session_policy.hpp](packages/computer/native/rdp/include/rdp_helper_session_policy.hpp)
- [packages/computer/native/rdp/src/json.cpp](packages/computer/native/rdp/src/json.cpp)
- [packages/computer/native/rdp/src/main.cpp](packages/computer/native/rdp/src/main.cpp)
- [packages/computer/native/rdp/src/session.cpp](packages/computer/native/rdp/src/session.cpp)
- [packages/computer/native/rdp/tests/connection_policy_test.cpp](packages/computer/native/rdp/tests/connection_policy_test.cpp)
- [packages/computer/native/rdp/tests/session_policy_test.cpp](packages/computer/native/rdp/tests/session_policy_test.cpp)
- [packages/computer/package.json](packages/computer/package.json)
- [packages/computer/scripts/prepublish-native.mjs](packages/computer/scripts/prepublish-native.mjs)
- [packages/computer/src/agent-tools.ts](packages/computer/src/agent-tools.ts)
- [packages/computer/src/agent.ts](packages/computer/src/agent.ts)
- [packages/computer/src/device.ts](packages/computer/src/device.ts)
- [packages/computer/src/index.ts](packages/computer/src/index.ts)
- [packages/computer/src/input-driver.ts](packages/computer/src/input-driver.ts)
- [packages/computer/src/rdp/device.ts](packages/computer/src/rdp/device.ts)
- [packages/computer/tests/ai/chinese-input.test.ts](packages/computer/tests/ai/chinese-input.test.ts)
- [packages/computer/tests/ai/fixtures/macos-desktop-smoke-app.swift](packages/computer/tests/ai/fixtures/macos-desktop-smoke-app.swift)
- [packages/computer/tests/ai/macos-desktop-smoke.test.ts](packages/computer/tests/ai/macos-desktop-smoke.test.ts)
- [packages/computer/tests/unit-test/agent-tools.test.ts](packages/computer/tests/unit-test/agent-tools.test.ts)
- [packages/computer/tests/unit-test/agent.test.ts](packages/computer/tests/unit-test/agent.test.ts)
- [packages/computer/tests/unit-test/device-security.test.ts](packages/computer/tests/unit-test/device-security.test.ts)
- [packages/computer/tests/unit-test/input-strategy.test.ts](packages/computer/tests/unit-test/input-strategy.test.ts)
- [packages/computer/tests/unit-test/rdp/agent.test.ts](packages/computer/tests/unit-test/rdp/agent.test.ts)
- [packages/computer/tests/unit-test/rdp/helper-process.test.ts](packages/computer/tests/unit-test/rdp/helper-process.test.ts)
- [packages/computer/tests/unit-test/windows-screenshot.test.ts](packages/computer/tests/unit-test/windows-screenshot.test.ts)
- [packages/web-integration/tests/ai/web/playwright/image-prompt.spec.ts](packages/web-integration/tests/ai/web/playwright/image-prompt.spec.ts)

</details>



This document describes the desktop computer automation platform in Midscene, which enables AI-driven control of desktop applications on macOS, Windows, and Linux through native keyboard and mouse operations.

## Purpose and Scope

The `@midscene/computer` package provides a platform implementation that:
- Controls desktop applications using native OS keyboard and mouse APIs via `libnut`. [packages/computer/package.json:36-36](), [packages/computer/src/device.ts:24-26]()
- Captures screen content for AI vision analysis using `screenshot-desktop`. [packages/computer/src/device.ts:21-23]()
- Implements the `AbstractInterface` contract for unified cross-platform automation. [packages/computer/src/device.ts:13-17]()
- Supports macOS, Windows, and Linux through OS-specific adapter logic and external protocols like RDP. [packages/computer/src/device.ts:45-47](), [packages/computer/src/agent.ts:1-5]()

**Sources:** [packages/computer/src/device.ts:1-26](), [packages/computer/src/agent.ts:1-5](), [packages/computer/package.json:35-44]()

## Architecture Overview

The computer platform uses native libraries to interact with the operating system. The `ComputerDevice` class translates high-level Agent actions into OS-native events. Additionally, it supports remote control via `RDPDevice`.

Title: "Desktop Automation Architecture"
```mermaid
graph TB
    subgraph "Core Abstraction"
        AbstractInterface["AbstractInterface<br/>(from @midscene/core/device)"]
    end
    
    subgraph "Computer Platform Package"
        "ComputerDevice"["ComputerDevice<br/>(implements AbstractInterface)"]
        "RDPDevice"["RDPDevice<br/>(Remote Desktop implementation)"]
        "ComputerAgent"["ComputerAgent<br/>(extends PageAgent)"]
    end
    
    subgraph "Native & External Dependencies"
        "LibNut"["@computer-use/libnut<br/>Cross-platform control"]
        "ScreenshotDesktop"["screenshot-desktop<br/>Screen capture"]
        "FreeRDP"["FreeRDP<br/>(External RDP client via rdp-helper)"]
    end
    
    subgraph "OS-Specific & Environment Logic"
        "AppleScript"["AppleScript<br/>(macOS special handling)"]
        "Xvfb"["Xvfb<br/>(Linux headless support)"]
        "PhasedScroll"["phased-scroll<br/>(Native macOS scroll binary)"]
    end
    
    AbstractInterface --> "ComputerDevice"
    AbstractInterface --> "RDPDevice"
    "ComputerDevice" --> "LibNut"
    "ComputerDevice" --> "ScreenshotDesktop"
    "ComputerDevice" --> "AppleScript"
    "ComputerDevice" --> "Xvfb"
    "ComputerDevice" --> "PhasedScroll"
    "RDPDevice" --> "FreeRDP"
```

**Sources:** [packages/computer/src/device.ts:21-28](), [packages/computer/src/agent.ts:1-5](), [packages/computer/package.json:35-44](), [packages/computer/native/rdp/CMakeLists.txt:38-45]()

## ComputerDevice Implementation

The `ComputerDevice` class provides the bridge between the AI Agent and the physical desktop environment. It handles screen geometry, input primitive mapping, and lifecycle management.

Title: "Computer Automation Data Flow"
```mermaid
graph LR
    subgraph "Agent Layer"
        ComputerAgent["ComputerAgent"]
        agentFromComputer["agentFromComputer()"]
        agentFromRDPComputer["agentFromRDPComputer()"]
    end
    
    subgraph "Device Implementations"
        ComputerDevice["ComputerDevice"]
        RDPDevice["RDPDevice"]
    end
    
    subgraph "Native Execution"
        LibNutExec["libnut native calls"]
        AppleScriptExec["osascript (macOS)"]
        XvfbExec["Xvfb Virtual Display"]
        RDPHelper["rdp-helper (C++ binary)"]
    end
    
    agentFromComputer --> ComputerAgent
    agentFromRDPComputer --> ComputerAgent
    ComputerAgent --> ComputerDevice
    ComputerAgent --> RDPDevice
    ComputerDevice -- "Input Primitives" --> LibNutExec
    ComputerDevice -- "KeyboardPress" --> AppleScriptExec
    ComputerDevice -- "Headless Display" --> XvfbExec
    RDPDevice -- "JSON Protocol" --> RDPHelper
```

**Key Functions:**
- `agentFromComputer`: Factory function to initialize a `ComputerAgent` for local desktop automation. [packages/computer/src/agent.ts:59-68]()
- `agentFromRDPComputer`: Factory function for remote Windows automation over RDP. [packages/computer/src/agent.ts:78-84]()
- `ComputerInputDriver`: A wrapper around `libnut` that provides higher-level input primitives like `moveMouse`, `mouseClick`, and `keyTap`. [packages/computer/src/input-driver.ts:1-28]()
- `ComputerDevice.listDisplays`: Lists all available displays for selection, using OS-specific commands (e.g., PowerShell on Windows). [packages/computer/src/device.ts:44-60](), [packages/computer/tests/unit-test/device-security.test.ts:28-30]()

**Sources:** [packages/computer/src/device.ts:23-45](), [packages/computer/src/agent.ts:59-84](), [packages/computer/src/input-driver.ts:1-28](), [packages/computer/tests/unit-test/device-security.test.ts:28-30]()

## OS-Specific Implementations

### macOS Reliability
Midscene provides enhanced reliability for macOS using AppleScript via `osascript` for key presses, which is more reliable than standard synthetic events for certain TUI applications. [packages/computer/src/device.ts:209-224]() (Note: Reference from `device-security.test.ts` confirms security escaping for this mechanism [packages/computer/tests/unit-test/device-security.test.ts:162-184]()).

- **Key Mapping**: `APPLESCRIPT_KEY_CODE_MAP` translates keys like `return` (36), `tab` (48), and `escape` (53) to native codes. [packages/computer/src/device.ts:180-216]()
- **Fixture Smoke Test**: The `macos-desktop-smoke-app.swift` provides a native AppKit fixture to verify pointer, keyboard, and scroll event delivery. [packages/computer/tests/ai/fixtures/macos-desktop-smoke-app.swift:1-208]()

### Linux Headless (Xvfb)
To support CI environments like GitHub Actions, the Linux implementation supports Xvfb (X Virtual FrameBuffer). [packages/computer/src/device.ts:29-35]()

- **Check/Start**: `checkXvfbInstalled`, `needsXvfb`, and `startXvfb` manage the virtual display lifecycle. [packages/computer/src/device.ts:31-35]()
- **Activation**: Enabled via `headless: true` in agent options or `MIDSCENE_COMPUTER_HEADLESS_LINUX=true` environment variable. [packages/computer/src/agent.ts:35-36]()

### Windows Execution
On Windows, Midscene uses PowerShell for certain system tasks like listing displays or capturing screenshots in specific configurations to avoid buffer issues. [packages/computer/tests/unit-test/device-security.test.ts:9-31]()

- **Display ID**: Windows displays are identified by their system names (e.g., `\\.\DISPLAY1`). [packages/computer/tests/unit-test/device-security.test.ts:28-30]()

**Sources:** [packages/computer/src/device.ts:180-216](), [packages/computer/src/agent.ts:35-36](), [packages/computer/tests/unit-test/device-security.test.ts:9-31](), [packages/computer/tests/ai/fixtures/macos-desktop-smoke-app.swift:1-208]()

## Remote Desktop (RDP) Support

Midscene can drive a remote Windows desktop directly over the RDP protocol. This is implemented via a C++ helper process (`rdp-helper`) that utilizes FreeRDP. [packages/computer/native/rdp/CMakeLists.txt:3-33]()

- **RDPDevice**: Implements the automation contract for remote sessions. It manages its own input primitives and state. [packages/computer/src/rdp/device.ts:54-189]()
- **Native Session**: The `midscene::rdp::FreeRdpSessionTransport` in C++ manages the FreeRDP context, GDI rendering, and input injection. [packages/computer/native/rdp/src/session.cpp:46-49]()
- **First Frame Detection**: The RDP helper waits for an informative first frame (based on color count) to ensure the session is not locked or blank. [packages/computer/native/rdp/src/session.cpp:66-74]()
- **Protocol**: Communication between the Node.js `RDPDevice` and the `rdp-helper` binary occurs via a JSON-based protocol over stdin/stdout. [packages/computer/native/rdp/src/session.cpp:42-44]()

**Sources:** [packages/computer/src/rdp/device.ts:54-189](), [packages/computer/native/rdp/src/session.cpp:1-74](), [packages/computer/native/rdp/CMakeLists.txt:1-45]()

## Action Space and libnut Integration

Midscene uses `@computer-use/libnut` for native operations, with specific timing constants to ensure OS event queues process them correctly.

| Action | Implementation Logic | Constants / Details |
|--------|----------------------|--------------------------|
| **Tap** | Smooth movement + Toggle | `SMOOTH_MOVE_STEPS_TAP` (8), `CLICK_HOLD_DURATION` (100ms) [packages/computer/src/device.ts:95-101]() |
| **Mouse Move** | Phased smooth move | `SMOOTH_MOVE_STEPS_MOUSE_MOVE` (10) [packages/computer/src/device.ts:96-96]() |
| **Input** | Focus + Type + Clear | `INPUT_FOCUS_DELAY` (300ms), `INPUT_CLEAR_DELAY` (150ms) [packages/computer/src/device.ts:103-104]() |
| **Scroll** | Phased or Detent-based | `LIBNUT_FALLBACK_PIXELS_PER_DETENT` (100px) [packages/computer/src/device.ts:130-130]() |
| **Edge Scroll** | Home/End or large delta | `EDGE_SCROLL_TOTAL_PX` (50,000) [packages/computer/src/device.ts:112-112]() |

**Sources:** [packages/computer/src/device.ts:95-130]()

## Environment Verification

The `checkComputerEnvironment` utility validates if the current system is ready for automation. [packages/computer/src/agent-tools.ts:1-1]()

- **Accessibility**: On macOS, accessibility permissions are required. The framework uses `node-mac-permissions` (optional) to check status. [packages/computer/package.json:42-44]()
- **Security**: The `ComputerDevice` includes a "destroy input gate" to ensure all in-flight pointer actions are interrupted and later inputs are blocked when the device is destroyed. [packages/computer/tests/unit-test/device-security.test.ts:186-210]()
- **Display Detection**: Uses `screenshot.listDisplays()` to identify available monitors. [packages/computer/tests/unit-test/device-security.test.ts:41-43]()

**Sources:** [packages/computer/src/agent-tools.ts:1-1](), [packages/computer/package.json:42-44](), [packages/computer/tests/unit-test/device-security.test.ts:41-43](), [packages/computer/tests/unit-test/device-security.test.ts:186-210]()

---

# Page: HarmonyOS Device Automation

# HarmonyOS Device Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/harmony-playground/package.json](packages/harmony-playground/package.json)
- [packages/harmony/package.json](packages/harmony/package.json)
- [packages/harmony/src/device.ts](packages/harmony/src/device.ts)
- [packages/harmony/src/hdc.ts](packages/harmony/src/hdc.ts)
- [packages/harmony/tests/unit-test/device.test.ts](packages/harmony/tests/unit-test/device.test.ts)
- [packages/harmony/tests/unit-test/fixtures/bm-dump-camera.txt](packages/harmony/tests/unit-test/fixtures/bm-dump-camera.txt)
- [packages/harmony/tests/unit-test/fixtures/bm-dump-huawei-video.txt](packages/harmony/tests/unit-test/fixtures/bm-dump-huawei-video.txt)
- [packages/harmony/tests/unit-test/hdc.test.ts](packages/harmony/tests/unit-test/hdc.test.ts)
- [packages/harmony/tsconfig.json](packages/harmony/tsconfig.json)

</details>



Midscene provides native support for HarmonyOS (NEXT) automation through the `@midscene/harmony` package. This integration allows the AI-driven automation engine to control HarmonyOS devices via the HarmonyOS Device Connector (HDC), providing a unified interface for vision-based interaction, element querying, and task planning.

## Overview and Integration Layer

HarmonyOS support is implemented by adhering to the `AbstractInterface` contract defined in `@midscene/core`. This ensures that the `HarmonyAgent` can utilize the same high-level AI capabilities (`aiAct`, `aiQuery`, `aiAssert`) as other platforms while executing actions through Harmony-specific protocols.

### System Mapping: Natural Language to HarmonyOS Entities

The following diagram illustrates how natural language intents are routed through the system to HarmonyOS-specific code entities.

**Intent Routing to HarmonyOS Implementation**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        "UserIntent"["'Open Settings and scroll down'"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space - @midscene/harmony"]
        "HarmonyAgent"["HarmonyAgent"]
        "HarmonyDevice"["HarmonyDevice"]
        "HdcClient"["HdcClient"]
        
        subgraph "ActionSpace" ["Action Space"]
            "LaunchAct"["Launch Action"]
            "ScrollAct"["Scroll Action"]
            "RunHdcShell"["RunHdcShell Action"]
        end
    end

    "UserIntent" --> "HarmonyAgent"
    "HarmonyAgent" -->|orchestrates| "HarmonyDevice"
    "HarmonyDevice" -->|registers| "ActionSpace"
    "ActionSpace" --> "LaunchAct"
    "ActionSpace" --> "ScrollAct"
    "ActionSpace" --> "RunHdcShell"
    
    "LaunchAct" -->|calls| "HDC_Launch"["HdcClient.shell('aa start...')"]
    "ScrollAct" -->|calls| "HDC_Shell"["HdcClient.shell('uitest...')"]
    "RunHdcShell" -->|calls| "HDC_Exec"["HdcClient.exec(...)"]
    "HDC_Launch" --> "HdcClient"
    "HDC_Shell" --> "HdcClient"
    "HDC_Exec" --> "HdcClient"
```
Sources: [packages/harmony/src/device.ts:180-194](), [packages/harmony/src/device.ts:196-213](), [packages/harmony/src/hdc.ts:116-125](), [packages/harmony/src/hdc.ts:218-242]()

## HarmonyDevice Implementation

The `HarmonyDevice` class is the core implementation of the `AbstractInterface` for HarmonyOS. It manages the lifecycle of the HDC connection and translates abstract UI actions into device-level commands.

### Key Class: `HarmonyDevice`
Defined in [packages/harmony/src/device.ts:53](), this class handles:
- **Connection Management**: Manages an `HdcClient` instance and establishes communication via a `connecting` promise [packages/harmony/src/device.ts:56-57]().
- **Input Primitives**: Implements `MobileInputPrimitives` including pointer (tap, doubleClick, longPress, dragAndDrop), keyboard (pressKey, typeText, clearInput), and touch (swipe) [packages/harmony/src/device.ts:67-124]().
- **Interface Type**: Explicitly identifies as `harmony` [packages/harmony/src/device.ts:64]().

### Configuration Options (`HarmonyDeviceOpt`)
The device accepts configuration parameters to control HDC behavior and automation settings via the `HarmonyDeviceOpt` type [packages/harmony/src/device.ts:39]().
- `deviceId`: The target device ID [packages/harmony/src/device.ts:54]().
- `hdcPath`: Optional custom path to the HDC binary, resolved from environment variables or common SDK paths [packages/harmony/src/hdc.ts:173-196]().
- `autoDismissKeyboard`: Boolean indicating whether to automatically hide keyboard after input [packages/harmony/src/device.ts:90]().
- `keyboardDismissStrategy`: Strategy for dismissing the keyboard, either `'esc-first'` or `'back-first'` [packages/harmony/src/device.ts:35]().
- `keyboardTypeDelay`: Per-character delay (ms) when typing text [packages/harmony/src/device.ts:92]().
- `customActions`: An array of `DeviceAction` objects to extend the action space [packages/harmony/src/device.ts:60]().
- `screenshotResizeScale`: **Deprecated.** This option triggers a warning in the constructor [packages/harmony/src/device.ts:187-194]().

Sources: [packages/harmony/src/device.ts:35-40](), [packages/harmony/src/device.ts:53-124](), [packages/harmony/tests/unit-test/device.test.ts:85-95](), [packages/harmony/src/hdc.ts:198-209]()

## Action Space and Automation Commands

The HarmonyOS action space defines the set of operations the AI model can perform on the device.

### Built-in Actions
`HarmonyDevice` implements a comprehensive `actionSpace()` [packages/harmony/src/device.ts:126-140]() including:
- **Standard UI Interactions**: Pointer actions mapped to `tapPoint`, `doubleTapPoint`, and `longPressPoint` [packages/harmony/src/device.ts:69-71]().
- **Text Input**: The `typeText` method supports standard typing and can be configured to replace existing text or handle keyboard dismissal strategies [packages/harmony/src/device.ts:80-94]().
- **Complex Scrolling**: Handles directional scrolls (`up`, `down`, `left`, `right`) through `performActionScroll` [packages/harmony/src/device.ts:142-177]().
- **Key Events**: Native key simulation using numeric keycodes resolved via `resolveHarmonyKeyCodes` [packages/harmony/src/device.ts:31]().

### Input Field Handling
To improve reliability, `HarmonyDevice` includes logic to identify and clear text fields precisely:
- **Component Detection**: `collectInputFields` parses UI layouts to identify `TextInput`, `TextArea`, and `SearchField` components [packages/harmony/src/device.ts:300-349]().
- **Field Selection**: `pickFieldByPoint` matches coordinates to specific editable fields [packages/harmony/src/device.ts:351-359]().
- **Bounds Parsing**: Harmony layout bounds (e.g., `[x1,y1][x2,y2]`) are parsed into coordinate objects [packages/harmony/src/device.ts:307-318]().

Sources: [packages/harmony/src/device.ts:300-359](), [packages/harmony/src/device.ts:67-124](), [packages/harmony/src/device.ts:126-177]()

## Data Flow: Screenshot and Interaction

The following diagram describes the data flow when a `HarmonyAgent` performs a vision-based action (e.g., `aiTap`).

**HarmonyOS Vision-Action Data Flow**
```mermaid
sequenceDiagram
    participant Agent as "HarmonyAgent"
    participant Core as "MidsceneCore"
    participant Device as "HarmonyDevice"
    participant HDC as "HdcClient"
    participant HW as "HarmonyOS Hardware"

    Agent->>Device: screenshot()
    Device->>HDC: screenshot()
    HDC->>HW: shell snapshot_display -f /data/local/tmp/...
    HW-->>HDC: image file on device
    HDC->>Device: fileRecv() to local temp
    Device-->>Agent: Base64 Image
    
    Agent->>Core: AI Locate Element
    Core-->>Agent: Coordinates {x, y}
    
    Agent->>Device: inputPrimitives.pointer.tap(point)
    Device->>HDC: click(x, y)
    HDC->>HW: uitest uiInput click x y
```
Sources: [packages/harmony/src/device.ts:69](), [packages/harmony/tests/unit-test/device.test.ts:17-21](), [packages/harmony/src/hdc.ts:218-242]()

## Integration and Tooling

### HarmonyOS Playground
Midscene includes a specialized playground for HarmonyOS development:
- **Package**: `@midscene/harmony-playground` [packages/harmony-playground/package.json:2]()
- **Binary**: `midscene-harmony-playground` [packages/harmony-playground/package.json:15]()
- **Purpose**: Provides a real-time environment for interacting with HarmonyOS devices and testing AI prompts [packages/harmony-playground/package.json:9]().

### Reliability and Constraints
- **Coordinate Margins**: To ensure reliability, gestures use a `screenEdgeMargin` (50px) because HarmonyOS `uitest` ignores gestures ending exactly at screen boundaries [packages/harmony/src/device.ts:47]().
- **HDC Serialization**: `HdcClient` uses an `execMutex` to serialize all commands, preventing concurrent processes from competing for the device connection, which is critical for stability on Windows [packages/harmony/src/hdc.ts:202-226]().
- **Speed Constraints**: HDC pointer movements (swipe, drag) are validated against a range of `200` to `40000` speed units [packages/harmony/src/hdc.ts:12-13]().
- **Ability Resolution**: `HdcClient` implements complex logic to resolve the correct `abilityName` and `moduleName` for launching apps by parsing `bm dump` output [packages/harmony/src/hdc.ts:87-171]().

Sources: [packages/harmony/src/device.ts:47](), [packages/harmony-playground/package.json:1-17](), [packages/harmony/src/hdc.ts:12-13](), [packages/harmony/src/hdc.ts:87-171](), [packages/harmony/src/hdc.ts:202-226]()

---

# Page: Developer Interfaces and Integration Patterns

# Developer Interfaces and Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [apps/site/docs/en/faq.md](apps/site/docs/en/faq.md)
- [apps/site/docs/en/integrate-with-any-interface.mdx](apps/site/docs/en/integrate-with-any-interface.mdx)
- [apps/site/docs/en/integrate-with-playwright.mdx](apps/site/docs/en/integrate-with-playwright.mdx)
- [apps/site/docs/en/integrate-with-puppeteer.mdx](apps/site/docs/en/integrate-with-puppeteer.mdx)
- [apps/site/docs/en/yaml-script-runner.mdx](apps/site/docs/en/yaml-script-runner.mdx)
- [apps/site/docs/zh/faq.md](apps/site/docs/zh/faq.md)
- [apps/site/docs/zh/integrate-with-any-interface.mdx](apps/site/docs/zh/integrate-with-any-interface.mdx)
- [apps/site/docs/zh/integrate-with-playwright.mdx](apps/site/docs/zh/integrate-with-playwright.mdx)
- [apps/site/docs/zh/integrate-with-puppeteer.mdx](apps/site/docs/zh/integrate-with-puppeteer.mdx)
- [apps/site/docs/zh/yaml-script-runner.mdx](apps/site/docs/zh/yaml-script-runner.mdx)
- [packages/cli/src/cli-utils.ts](packages/cli/src/cli-utils.ts)
- [packages/cli/src/config-factory.ts](packages/cli/src/config-factory.ts)
- [packages/cli/src/execution-summary.ts](packages/cli/src/execution-summary.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/yaml-batch-executor.ts](packages/cli/src/yaml-batch-executor.ts)
- [packages/cli/tests/unit-test/cli-utils.test.ts](packages/cli/tests/unit-test/cli-utils.test.ts)
- [packages/cli/tests/unit-test/config-factory.test.ts](packages/cli/tests/unit-test/config-factory.test.ts)
- [packages/cli/tests/unit-test/execution-summary.test.ts](packages/cli/tests/unit-test/execution-summary.test.ts)
- [packages/web-integration/src/playwright/ai-fixture.ts](packages/web-integration/src/playwright/ai-fixture.ts)

</details>



This page documents the various ways developers can integrate Midscene into their applications and workflows. It covers the package structure, entry points, and architectural patterns that enable different integration styles—from direct SDK usage to test framework fixtures, CLI tools, and AI assistant integrations via MCP servers.

For detailed API method signatures and parameters, see [Core Agent API Methods](#6.1). For platform-specific implementations, see [Platform Integrations](#5).

## Integration Patterns Overview

Midscene supports five primary integration patterns, each designed for different use cases and developer workflows:

1.  **Direct SDK Integration**: Import agent classes like `PlaywrightAgent` [packages/web-integration/src/playwright/index.ts:3-3]() or `PuppeteerAgent` [packages/web-integration/src/puppeteer/index.ts:12]() directly into your code and call automation methods programmatically. This approach gives full control over lifecycle and interactions, suitable for custom automation scripts and applications.
2.  **Test Framework Integration**: Use framework-specific fixtures, such as `PlaywrightAiFixture` [packages/web-integration/src/playwright/ai-fixture.ts:77-77](), that manage agent lifecycle, network synchronization, and report annotation within test suites. This enables AI-driven UI assertions and actions integrated into existing end-to-end tests.
3.  **YAML Script Execution**: Define automation workflows declaratively in YAML files, then execute them via CLI tools or the `ScriptPlayer`. This supports easy-to-write cross-platform automation without deep programming.
4.  **CLI Orchestration**: Command-line tools (`@midscene/cli`) manage running scripts and workflows on various platforms (web, Android, iOS), offering features like concurrency control [packages/cli/src/cli-utils.ts:64-67]() and environment-aware script interpolation.
5.  **MCP Server Integration**: Expose Midscene capabilities via Model Context Protocol (MCP) servers, enabling AI assistants (like Claude) to interact with real device interfaces using Midscene Skills [apps/site/docs/en/integrate-with-any-interface.mdx:194-197]().

### Natural Language Intent to Code Entity Mapping

This diagram bridges high-level developer intentions to specific codebase entities and packages that implement them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Developer Intent]"
        IntentSDK["\"Write custom Node.js automation script using SDK\""]
        IntentTest["\"Add AI assertions to Playwright tests\""]
        IntentYAML["\"Define and run cross-platform YAML UI flows\""]
        IntentMCP["\"Enable Claude to control Android phone interface\""]
    end

    subgraph "CodeEntitySpace [Code Entities]"
        AgentClass["PuppeteerAgent / PlaywrightAgent<br/> (packages/web-integration/src/puppeteer/index.ts)"]
        Fixture["PlaywrightAiFixture<br/> (packages/web-integration/src/playwright/ai-fixture.ts)"]
        YAMLPlayer["runFrameworkTestConfig<br/> (packages/cli/src/framework.ts)"]
        MCPServer["runSkillCLI / runToolsCLI<br/> (packages/cli/src/index.ts)"]
    end

    IntentSDK --> AgentClass
    IntentTest --> Fixture
    IntentYAML --> YAMLPlayer
    IntentMCP --> MCPServer
```

**Sources:** [packages/web-integration/src/playwright/ai-fixture.ts:77-85](), [packages/cli/src/index.ts:15-29](), [apps/site/docs/en/integrate-with-playwright.mdx:33-53]()

## Package Structure and Exports

Midscene organizes platform-specific entry points in dedicated packages that wrap the core automation engine.

| Export Symbol / Package | Source File | Purpose |
| :--- | :--- | :--- |
| `PlaywrightAgent` | [packages/web-integration/src/playwright/index.ts:3-3]() | Agent implementation for Playwright |
| `PuppeteerAgent` | [packages/web-integration/src/puppeteer/index.ts:12]() | Agent implementation for Puppeteer |
| `PlaywrightAiFixture` | [packages/web-integration/src/playwright/ai-fixture.ts:77-77]() | Playwright testing integration fixture |
| `runSkillCLI` | [apps/site/docs/zh/integrate-with-any-interface.mdx:202-202]() | CLI entry for MCP/Skill integration |
| `parseProcessArgs` | [packages/cli/src/cli-utils.ts:25-25]() | CLI argument parser for YAML execution |

**Sources:** [apps/site/docs/en/integrate-with-playwright.mdx:33-53](), [packages/web-integration/src/playwright/ai-fixture.ts:77-85](), [packages/cli/src/cli-utils.ts:25-146]()

## Direct SDK Integration

Direct SDK integration involves importing Midscene agent classes and interfacing directly with the automation API.

### Agent Constructor and Options

Platform agents share a consistent constructor API pattern. For example, `PlaywrightAiFixture` accepts options like `forceSameTabNavigation` [packages/web-integration/src/playwright/ai-fixture.ts:79-85](). Developers can also provide `customActions` via `defineAction` to extend the agent's action space with domain-specific logic [apps/site/docs/zh/integrate-with-puppeteer.mdx:189-206]().

Common options include:
*   `cache`: Strategy (read-only, read-write, write-only) and ID for AI response caching [packages/web-integration/src/playwright/ai-fixture.ts:58-62]().
*   `autoFollowNewPage`: Whether the agent should automatically switch focus to new tabs [packages/web-integration/src/playwright/ai-fixture.ts:73-73]().
*   `replanningCycleLimit`: Upper bound for AI planning retries [apps/site/docs/en/integrate-with-playwright.mdx:175-175]().

For the full API-level details, refer to [Core Agent API Methods](#6.1).

**Sources:** [apps/site/docs/en/integrate-with-playwright.mdx:33-53](), [apps/site/docs/zh/integrate-with-puppeteer.mdx:189-213](), [packages/web-integration/src/playwright/ai-fixture.ts:77-85]()

## Test Framework Integration

Midscene provides deep integration with test runners, managing agent lifecycles and attaching visual evidence to test reports.

### Playwright AiFixture

The `PlaywrightAiFixture` [packages/web-integration/src/playwright/ai-fixture.ts:77-77]():
*   **Lifecycle Management**: Automatically creates or reuses agents per `page` instance using `createOrReuseAgentForPage` [packages/web-integration/src/playwright/ai-fixture.ts:136-140]().
*   **Reporting**: Annotates Playwright tests with `MIDSCENE_DUMP_ANNOTATION`, linking to the generated HTML reports [packages/web-integration/src/playwright/ai-fixture.ts:50-50](), [packages/web-integration/src/playwright/ai-fixture.ts:108-119]().
*   **Context Isolation**: Uses `pageAgentMap` to ensure agents are correctly scoped and destroyed when a page closes [packages/web-integration/src/playwright/ai-fixture.ts:96-96](), [packages/web-integration/src/playwright/ai-fixture.ts:193-200]().

For more details, see [Playwright Integration](#6.2) and [Puppeteer Integration](#6.3).

**Sources:** [packages/web-integration/src/playwright/ai-fixture.ts:77-204](), [apps/site/docs/en/integrate-with-playwright.mdx:163-180]()

## CLI and YAML Execution

The CLI enables declarative automation where workflows are defined in `.yaml` files, allowing cross-platform automation via a unified interface.

### CLI Configuration and Orchestration

The `@midscene/cli` package provides the main entry point for YAML execution [packages/cli/src/index.ts:11-13](). It handles:
*   **Argument Parsing**: `parseProcessArgs` handles complex flags like `--concurrent`, `--retry`, and platform-specific nested options (e.g., `--web.userAgent`) [packages/cli/src/cli-utils.ts:44-108]().
*   **File Matching**: `matchYamlFiles` resolves glob patterns to locate script files [packages/cli/src/cli-utils.ts:149-157]().
*   **Execution**: `runFrameworkTestConfig` orchestrates the batch execution of YAML scripts [packages/cli/src/index.ts:104-104]().

```mermaid
graph TD
  YAML[".yaml Script File"]
  CLI["@midscene/cli (packages/cli/src/index.ts)"]
  Parser["parseProcessArgs (packages/cli/src/cli-utils.ts)"]
  Framework["runFrameworkTestConfig (packages/cli/src/framework.ts)"]
  Agent["Platform Agent (Playwright/Android/iOS)"]

  YAML --> CLI
  CLI --> Parser
  Parser --> Framework
  Framework --> Agent
```

For details, see [CLI Tool and YAML Execution](#6.4).

**Sources:** [packages/cli/src/index.ts:38-104](), [packages/cli/src/cli-utils.ts:25-172](), [apps/site/docs/en/integrate-with-any-interface.mdx:253-262]()

## Model Context Protocol (MCP) Integration

Midscene supports the Model Context Protocol, allowing AI assistants to use Midscene as a toolset.

### Midscene Skills

Integration is handled through `runSkillCLI` [apps/site/docs/zh/integrate-with-any-interface.mdx:202-202](), which allows developers to wrap a custom `AbstractInterface` implementation and expose it as a CLI tool. This enables AI coding assistants like Claude to drive custom interfaces (IoT, internal apps) using natural language commands [apps/site/docs/en/integrate-with-any-interface.mdx:196-197]().

For more details, see [Model Context Protocol (MCP) Integration](#6.5).

**Sources:** [apps/site/docs/zh/integrate-with-any-interface.mdx:194-209](), [packages/cli/src/index.ts:15-29]()

## Workflow Engine and @midscene/test

The `@midscene/test` package introduces a more advanced workflow engine for defining complex test cases. Unlike the simpler YAML script runner, this engine provides a structured approach to test automation with lifecycle hooks and custom node definitions.

### Workflow Engine Architecture

The workflow engine uses a YAML-based format for test cases, allowing developers to define `beforeAll`, `afterAll`, `beforeEach`, and `afterEach` hooks, similar to traditional testing frameworks. It also supports a `defineNode` API for creating custom, reusable workflow steps. The `midscene-test` CLI binary is used to execute these workflows.

```mermaid
graph TD
    TestYAML["Test Case YAML<br/>(with lifecycle hooks)"]
    DefineNodeAPI["defineNode API<br/>(Custom Workflow Steps)"]
    WorkflowEngine["@midscene/test Workflow Engine"]
    MidsceneTestCLI["midscene-test CLI Binary"]
    Agent["Midscene Agent"]

    TestYAML --> WorkflowEngine
    DefineNodeAPI --> WorkflowEngine
    WorkflowEngine --> MidsceneTestCLI
    MidsceneTestCLI --> Agent
```

This approach offers greater flexibility and control for managing complex test scenarios compared to the basic YAML script runner.

For more details, see [Workflow Engine and @midscene/test](#6.6).

**Sources:** [apps/site/docs/zh/yaml-script-runner.mdx:3-8]()

## Integration Patterns Summary

| Pattern | Best For | Primary Entry Point |
| :--- | :--- | :--- |
| **SDK** | Custom automation apps, data scraping | `PlaywrightAgent` / `PuppeteerAgent` |
| **Test Framework** | E2E testing, UI regression | `PlaywrightAiFixture` |
| **YAML Scripts** | Declarative, no-code automation | `@midscene/cli` / `runFrameworkTestConfig` |
| **MCP Server** | AI assistants (Claude, Cline) | `runSkillCLI` / `runToolsCLI` |
| **Workflow Engine** | Complex test cases, structured automation | `@midscene/test` / `midscene-test` CLI |

---

**Sources:**
[packages/web-integration/src/playwright/ai-fixture.ts:1-204](),
[packages/cli/src/index.ts:1-118](),
[packages/cli/src/cli-utils.ts:1-172](),
[apps/site/docs/en/integrate-with-playwright.mdx:5-25](),
[apps/site/docs/zh/integrate-with-any-interface.mdx:1-209](),
[apps/site/docs/zh/yaml-script-runner.mdx:3-8]()

---

# Page: Core Agent API Methods

# Core Agent API Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/site/docs/en/awesome-midscene.md](apps/site/docs/en/awesome-midscene.md)
- [apps/site/docs/en/changelog.mdx](apps/site/docs/en/changelog.mdx)
- [apps/site/docs/en/index.mdx](apps/site/docs/en/index.mdx)
- [apps/site/docs/zh/awesome-midscene.md](apps/site/docs/zh/awesome-midscene.md)
- [apps/site/docs/zh/changelog.mdx](apps/site/docs/zh/changelog.mdx)
- [apps/site/docs/zh/index.mdx](apps/site/docs/zh/index.mdx)
- [apps/site/package.json](apps/site/package.json)
- [apps/site/rspress.config.ts](apps/site/rspress.config.ts)
- [packages/cli/tests/unit-test/process-cache-config.test.ts](packages/cli/tests/unit-test/process-cache-config.test.ts)
- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)
- [packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts](packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents the public API methods exposed by the `Agent` class, which is the central interface for all AI-driven automation in Midscene. These methods enable developers to interact with UI elements using natural language instructions, perform assertions, extract data, and control execution flow across web, mobile, and desktop platforms.

For platform-specific agent constructors and initialization options, see:
- Web platforms: [Web Browser Automation](./web-api-reference)
- Android: [Android Device Automation](./android-api-reference)
- iOS: [iOS Device Automation](./ios-api-reference)

## Agent Class Architecture

The `Agent` class serves as the orchestration layer that coordinates AI model calls, device interactions, task execution, and reporting. All public API methods delegate to internal subsystems while presenting a consistent, natural-language-first interface to users.

Title: Agent Internal Architecture
```mermaid
graph TB
    subgraph "Public API Surface"
        aiAct["aiAct(prompt, options)"]
        aiTap["aiTap(locate, options)"]
        aiInput["aiInput(locate, opt)"]
        aiQuery["aiQuery(demand, opt)"]
        aiAssert["aiAssert(assertion, msg, opt)"]
        aiWaitFor["aiWaitFor(assertion, opt)"]
        aiLocate["aiLocate(prompt, opt)"]
        aiScroll["aiScroll(locate, opt)"]
    end
    
    subgraph "Agent Internals"
        Agent["Agent[InterfaceType]"]
        taskExecutor["TaskExecutor"]
        service["Service"]
        interface["AbstractInterface"]
        taskCache["TaskCache"]
        dump["ReportActionDump"]
        modelConfigMgr["ModelConfigManager"]
    end
    
    subgraph "Execution Pipeline"
        planning["Planning Tasks"]
        insight["Insight Tasks"]
        actionSpace["Action Space Tasks"]
    end
    
    aiAct --> Agent
    aiTap --> Agent
    aiInput --> Agent
    aiQuery --> Agent
    aiAssert --> Agent
    aiWaitFor --> Agent
    aiLocate --> Agent
    aiScroll --> Agent
    
    Agent --> taskExecutor
    Agent --> service
    Agent --> interface
    Agent --> taskCache
    Agent --> dump
    Agent --> modelConfigMgr
    
    taskExecutor --> planning
    taskExecutor --> insight
    taskExecutor --> actionSpace
```

Sources: [packages/core/src/agent/agent.ts:143-235](), [packages/core/src/agent/tasks.ts:99-154]()

## Method Categories

Midscene organizes its API methods into distinct categories based on their execution model and purpose:

| Category | Methods | Execution Model | Use Case |
|----------|---------|-----------------|----------|
| **Auto Planning** | `aiAct()`, `ai()`, `runGherkinScenario()` | AI plans multi-step workflows | Complex task automation |
| **Instant Actions** | `aiTap()`, `aiInput()`, `aiHover()`, `aiScroll()`, `aiKeyboardPress()`, `aiDoubleClick()`, `aiRightClick()`, `aiPinch()`, `aiLongPress()`, `aiClearInput()` | Direct action with AI element location | Single-step UI interactions |
| **Data Extraction** | `aiQuery()`, `aiBoolean()`, `aiNumber()`, `aiString()`, `aiAsk()` | Vision Question Answering (VQA) | Extract structured data from UI |
| **Assertions** | `aiAssert()`, `aiWaitFor()` | VQA with pass/fail validation | Test assertions and synchronization |
| **Element Location** | `aiLocate()`, `describeElementAtPoint()`, `verifyLocator()` | Pure vision element grounding | Advanced element identification |
| **Context Control** | `freezePageContext()`, `unfreezePageContext()` | State snapshot management | Multi-operation consistency |

Sources: [packages/core/src/agent/agent.ts:513-1188](), [packages/core/src/types.ts:187-254](), [packages/core/src/agent/agent.ts:1228-1250]()

## Auto Planning: aiAct() Method

The `aiAct()` method (aliased as `ai()`) enables autonomous multi-step task execution where the AI model plans and executes a sequence of actions based on a natural language instruction.

Title: aiAct Execution Flow
```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant TaskExecutor
    participant PlanningModel as "Planning Model"
    participant TaskBuilder
    participant ActionSpace as "Device Actions"
    participant Cache as "TaskCache"
    
    User->>Agent: aiAct("fill form and submit", options)
    
    alt Plan Cache Hit
        Agent->>Cache: matchPlanCache(prompt)
        Cache-->>Agent: cached YAML workflow
        Agent->>Agent: runYaml(yamlWorkflow)
    else No Cache or Cache Miss
        loop Planning Cycle (max replanningCycleLimit)
            Agent->>TaskExecutor: action(userPrompt, modelConfigs, ...)
            TaskExecutor->>PlanningModel: callAndParsePlanningResponse
            PlanningModel-->>TaskExecutor: PlanningAIResponse
            
            TaskExecutor->>TaskBuilder: convertPlanToExecutable(plans)
            TaskBuilder-->>TaskExecutor: ExecutionTaskApply[]
            
            loop For Each Task
                TaskExecutor->>ActionSpace: execute action
                ActionSpace-->>TaskExecutor: result
            end
            
            alt Task Complete
                TaskExecutor-->>Agent: output, yamlFlow
            else Need Replanning
                Note over TaskExecutor: Update conversation history
            end
        end
        
        alt cacheable=true
            Agent->>Cache: updateOrAppendCacheRecord(yamlFlow)
        end
    end
    
    Agent-->>User: completion
```

**Method Signature:**
```typescript
async aiAct(
  prompt: string,
  options?: {
    cacheable?: boolean;
    fileChooserAccept?: string | string[];
    fileChooserAllowedDir?: string;
    effort?: AiActEffort;
    deepThink?: DeepThinkOption;
    deepLocate?: boolean;
    abortSignal?: AbortSignal;
    context?: string;
  },
): Promise<string | undefined>;
```

**Key Parameters:**

- `prompt`: Natural language instruction describing the task sequence.
- `cacheable`: Whether to use/update plan cache (default: `true`) [packages/core/src/agent/agent.ts:118]().
- `effort`: Specifies the AI effort level for `aiAct` (e.g., 'fast', 'balance', 'deepThink') [packages/core/src/agent/agent.ts:120]().
- `deepThink`: Controls model reasoning mode for planning tasks. Determines if reasoning content is processed [packages/core/src/agent/agent.ts:121]().
- `deepLocate`: Enables high-precision element grounding using a secondary AI check [packages/core/src/agent/agent.ts:122]().
- `fileChooserAccept`: File paths to accept when file chooser dialogs appear [packages/core/src/agent/agent.ts:119]().
- `abortSignal`: `AbortSignal` to cancel execution mid-flow [packages/core/src/agent/agent.ts:123]().
- `context`: Additional background knowledge provided specifically for this call [packages/core/src/agent/agent.ts:124]().

**Replanning Cycle Limits:**

The method respects different replanning limits based on model family, with a default defined by `MIDSCENE_REPLANNING_CYCLE_LIMIT` [packages/core/src/agent/agent.ts:67](). The agent resolves this limit via `resolveReplanningCycleLimit` [packages/core/src/agent/agent.ts:406-414]().

Sources: [packages/core/src/agent/agent.ts:783-898](), [packages/core/src/agent/tasks.ts:235-545](), [packages/core/src/ai-model/prompt/llm-planning.ts:124-182]()

## Auto Planning: runGherkinScenario() Method

The `runGherkinScenario()` method allows executing BDD-style Gherkin scenarios directly from JavaScript/TypeScript. It maps `Given`/`When` steps to `aiAct` and `Then`/`And`/`But` steps to `aiAssert`.

**Method Signature:**
```typescript
async runGherkinScenario(
  scenario: RunGherkinScenarioOptions,
  options?: AiActOptions,
): Promise<void>
```

**Key Parameters:**

- `scenario`: An object defining the Gherkin scenario with `Given`, `When`, and `Then` steps.
- `options`: Optional `AiActOptions` to configure the underlying `aiAct` calls.

Sources: [packages/core/src/agent/agent.ts:890-898](), [packages/core/src/agent/run-gherkin-scenario.ts:8-11]()

## Instant Action Methods

Instant action methods perform single, targeted UI interactions. Unlike `aiAct()`, these methods execute immediately without multi-step planning.

Title: Instant Action Internal Routing
```mermaid
graph LR
    subgraph "Instant Action Flow"
        aiTap["aiTap/aiInput/aiHover/..."] --> buildDetailedLocateParam["buildDetailedLocateParam"]
        buildDetailedLocateParam --> callActionInActionSpace["callActionInActionSpace"]
        callActionInActionSpace --> TaskExecutorRunPlans["TaskExecutor.runPlans"]
        TaskExecutorRunPlans --> TaskBuilderBuild["TaskBuilder.build"]
        TaskBuilderBuild --> LocateTask["Locate Task (if needed)"]
        TaskBuilderBuild --> ActionTask["Action Task"]
        LocateTask --> FourTierLocateStrategy["Four-Tier Locate Strategy"]
        ActionTask --> DeviceActionExecution["Device Action Execution"]
        
        FourTierLocateStrategy --> PlanHit["1. Plan Hit (bbox)"]
        FourTierLocateStrategy --> XPathCache["2. XPath Cache"]
        FourTierLocateStrategy --> CachedFeatures["3. Cached Features"]
        FourTierLocateStrategy --> AILocateCall["4. AI Locate Call"]
    end
```

### aiTap(locatePrompt, options)

Taps/clicks an element described by natural language or image prompt.

**Implementation:**
[packages/core/src/agent/agent.ts:513-530]()

The method builds a detailed locate parameter using `buildDetailedLocateParam` [packages/core/src/agent/agent.ts:51-54]() and calls `callActionInActionSpace('Tap', { locate })` [packages/core/src/agent/agent.ts:527]().

### aiInput(locatePrompt, opt)

Types text into an input element. Supports multiple input modes like `replace` (default), `clear`, `typeOnly`, and `append` [packages/core/src/agent/agent.ts:141]().

**Implementation:**
[packages/core/src/agent/agent.ts:563-646]()

The method handles dual signatures for backward compatibility by checking if the second parameter contains a `value` field [packages/core/src/agent/agent.ts:602-624]().

### aiPinch(locatePrompt, opt)

Supports pinch/zoom gestures on mobile platforms (Android, iOS, HarmonyOS).

**Method Signature:**
```typescript
async aiPinch(
  locate: TUserPrompt,
  opt: {
    scale: number;
    speed?: number;
    deepLocate?: boolean;
    xpath?: string;
    cacheable?: boolean;
  }
): Promise<void>
```
Sources: [packages/core/src/agent/agent.ts:762-781](), [packages/core/src/types.ts:187-254]()

### aiClearInput(locatePrompt, opt)

Clears the content of an input element.

**Method Signature:**
```typescript
async aiClearInput(
  locate: TUserPrompt,
  opt?: LocateOption & {
    cacheable?: boolean;
  },
): Promise<void>
```
Sources: [packages/core/src/agent/agent.ts:648-665]()

### aiKeyboardPress(key, opt)

Simulates a keyboard key press.

**Method Signature:**
```typescript
async aiKeyboardPress(
  key: string,
  opt?: LocateOption & {
    cacheable?: boolean;
    locate?: TUserPrompt;
  },
): Promise<void>
```
Sources: [packages/core/src/agent/agent.ts:667-690]()

### aiScroll(locatePrompt, opt)

Scrolls an element or the entire screen.

**Method Signature:**
```typescript
async aiScroll(
  locate: TUserPrompt,
  opt?: LocateOption & {
    scrollType?: ScrollParam['scrollType'] | LegacyScrollType;
    direction?: ScrollParam['direction'];
    distance?: ScrollParam['distance'];
    deepLocate?: boolean;
    cacheable?: boolean;
  },
): Promise<void>
```
Sources: [packages/core/src/agent/agent.ts:692-759]()

### aiRightClick(locatePrompt, opt)

Performs a right-click action on an element.

**Method Signature:**
```typescript
async aiRightClick(
  locate: TUserPrompt,
  opt?: LocateOption & {
    deepLocate?: boolean;
    cacheable?: boolean;
  },
): Promise<void>
```
Sources: [packages/core/src/agent/agent.ts:532-549]()

### aiDoubleClick(locatePrompt, opt)

Performs a double-click action on an element.

**Method Signature:**
```typescript
async aiDoubleClick(
  locate: TUserPrompt,
  opt?: LocateOption & {
    deepLocate?: boolean;
    cacheable?: boolean;
  },
): Promise<void>
```
Sources: [packages/core/src/agent/agent.ts:551-561]()

## Data Extraction Methods

Data extraction methods use Vision Question Answering (VQA) to extract structured information.

Title: Data Extraction Pipeline
```mermaid
graph TB
    subgraph "Query Methods"
        aiQuery["aiQuery[T](demand, opt)"]
        aiBoolean["aiBoolean(prompt, opt)"]
        aiNumber["aiNumber(prompt, opt)"]
        aiString["aiString(prompt, opt)"]
        aiAsk["aiAsk(prompt, opt)"]
    end
    
    subgraph "Internal Flow"
        createTypeQuery["createTypeQueryTask"]
        serviceExtract["service.extract"]
        insightModel["Insight Intent Model"]
    end
    
    subgraph "Options"
        domIncluded["domIncluded: boolean"]
        screenshotIncluded["screenshotIncluded: boolean"]
        multimodal["multimodalPrompt: images[]"]
    end
    
    aiQuery --> createTypeQuery
    aiBoolean --> createTypeQuery
    aiNumber --> createTypeQuery
    aiString --> createTypeQuery
    aiAsk --> aiString
    
    createTypeQuery --> serviceExtract
    serviceExtract --> insightModel
    
    domIncluded --> serviceExtract
    screenshotIncluded --> serviceExtract
    multimodal --> serviceExtract
```

### aiQuery<ReturnType>(demand, opt)

Extracts structured data matching a schema. It routes the request to the `insight` intent model [packages/core/src/agent/agent.ts:911]().

**Method Signature:**
```typescript
async aiQuery<ReturnType>(
  demand: ServiceExtractParam,
  opt?: ServiceExtractOption & {
    cacheable?: boolean;
    deepLocate?: boolean;
  },
): Promise<ReturnType>
```
Sources: [packages/core/src/agent/agent.ts:907-927]()

### aiBoolean(prompt, opt), aiNumber(prompt, opt), aiString(prompt, opt)

Type-specific query methods that enforce return type constraints. Internally, they transform the prompt into a structured query with a specific return field named `result` [packages/core/src/agent/tasks.ts:589-592]().

**Method Signatures:**
```typescript
async aiBoolean(
  prompt: TUserPrompt,
  opt?: ServiceExtractOption & {
    cacheable?: boolean;
    deepLocate?: boolean;
  },
): Promise<boolean>

async aiNumber(
  prompt: TUserPrompt,
  opt?: ServiceExtractOption & {
    cacheable?: boolean;
    deepLocate?: boolean;
  },
): Promise<number>

async aiString(
  prompt: TUserPrompt,
  opt?: ServiceExtractOption & {
    cacheable?: boolean;
    deepLocate?: boolean;
  },
): Promise<string>
```
Sources: [packages/core/src/agent/agent.ts:929-977](), [packages/core/src/agent/tasks.ts:547-671]()

### aiAsk(prompt, opt)

A convenience method for `aiString()` to ask a question and get a string response.

**Method Signature:**
```typescript
async aiAsk(
  prompt: TUserPrompt,
  opt?: ServiceExtractOption & {
    cacheable?: boolean;
    deepLocate?: boolean;
  },
): Promise<string>
```
Sources: [packages/core/src/agent/agent.ts:979-990]()

## Assertion and Synchronization Methods

### aiAssert(assertion, msg, opt)

Validates a condition and throws an error if it fails. It transforms the assertion into a boolean query [packages/core/src/agent/tasks.ts:589-592]().

**Method Signature:**
```typescript
async aiAssert(
  assertion: TUserPrompt,
  msg?: string,
  opt?: AgentAssertOpt & {
    cacheable?: boolean;
    deepLocate?: boolean;
  },
): Promise<void>
```
Sources: [packages/core/src/agent/agent.ts:1097-1120]()

### aiWaitFor(assertion, opt)

Polls a condition until it becomes true or times out. It checks the condition every `checkIntervalMs` [packages/core/src/agent/tasks.ts:687-711]().

**Method Signature:**
```typescript
async aiWaitFor(
  assertion: TUserPrompt,
  opt?: AgentWaitForOpt & {
    cacheable?: boolean;
    deepLocate?: boolean;
  },
): Promise<void>
```
Sources: [packages/core/src/agent/agent.ts:1122-1184](), [packages/core/src/agent/tasks.ts:685-711]()

## Element Location Methods

### aiLocate(prompt, opt)

Locates a UI element based on a natural language prompt.

**Method Signature:**
```typescript
async aiLocate(
  prompt: TUserPrompt,
  opt?: LocateOption & {
    cacheable?: boolean;
    deepLocate?: boolean;
  },
): Promise<LocateResultElement | null>
```
Sources: [packages/core/src/agent/agent.ts:992-1012]()

### describeElementAtPoint(point, opt)

Describes the UI element at a specific coordinate.

**Method Signature:**
```typescript
async describeElementAtPoint(
  point: [number, number],
  opt?: {
    deepLocate?: boolean;
  },
): Promise<AgentDescribeElementAtPointResult>
```
Sources: [packages/core/src/agent/agent.ts:1014-1040]()

### verifyLocator(prompt, rect, opt)

Verifies if a given `rect` accurately represents the element described by the `prompt`.

**Method Signature:**
```typescript
async verifyLocator(
  prompt: TUserPrompt,
  rect: Rect,
  opt?: LocatorValidatorOption,
): Promise<LocateValidatorResult>
```
Sources: [packages/core/src/agent/agent.ts:1042-1095]()

## Context Freezing and State Management

### freezePageContext() / unfreezePageContext()

Captures a `UIContext` snapshot and reuses it for all subsequent AI operations until unfrozen. This ensures multi-operation consistency [packages/core/src/agent/agent.ts:1228-1250]().

**Method Signatures:**
```typescript
async freezePageContext(): Promise<void>
async unfreezePageContext(): Promise<void>
```
Sources: [packages/core/src/agent/agent.ts:1228-1250]()

### setAIActContext(prompt)

Sets background knowledge injected into all `aiAct()` planning calls [packages/core/src/agent/agent.ts:396-404]().

**Method Signature:**
```typescript
setAIActContext(prompt: string): void
```
Sources: [packages/core/src/agent/agent.ts:396-404]()

## Utility and Reporting Methods

- **destroy()**: Cleanup method that shuts down the platform interface and flushes the final report [packages/core/src/agent/agent.ts:1252-1260]().
- **onDumpUpdate**: A listener that fires whenever the execution dump is updated [packages/core/src/agent/agent.ts:179-194]().

Sources: [packages/core/src/agent/agent.ts:1252-1260](), [packages/core/src/agent/agent.ts:179-194]()

---

# Page: Playwright Integration

# Playwright Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/faq.md](apps/site/docs/en/faq.md)
- [apps/site/docs/en/integrate-with-any-interface.mdx](apps/site/docs/en/integrate-with-any-interface.mdx)
- [apps/site/docs/en/integrate-with-playwright.mdx](apps/site/docs/en/integrate-with-playwright.mdx)
- [apps/site/docs/en/integrate-with-puppeteer.mdx](apps/site/docs/en/integrate-with-puppeteer.mdx)
- [apps/site/docs/zh/faq.md](apps/site/docs/zh/faq.md)
- [apps/site/docs/zh/integrate-with-any-interface.mdx](apps/site/docs/zh/integrate-with-any-interface.mdx)
- [apps/site/docs/zh/integrate-with-playwright.mdx](apps/site/docs/zh/integrate-with-playwright.mdx)
- [apps/site/docs/zh/integrate-with-puppeteer.mdx](apps/site/docs/zh/integrate-with-puppeteer.mdx)
- [packages/core/src/dump/html-utils.ts](packages/core/src/dump/html-utils.ts)
- [packages/core/src/report-generator.ts](packages/core/src/report-generator.ts)
- [packages/core/src/report.ts](packages/core/src/report.ts)
- [packages/core/tests/unit-test/merge-browser-parse.test.ts](packages/core/tests/unit-test/merge-browser-parse.test.ts)
- [packages/core/tests/unit-test/report-generator.test.ts](packages/core/tests/unit-test/report-generator.test.ts)
- [packages/core/tests/unit-test/report-issues.test.ts](packages/core/tests/unit-test/report-issues.test.ts)
- [packages/core/tests/unit-test/report-merge-count.test.ts](packages/core/tests/unit-test/report-merge-count.test.ts)
- [packages/core/tests/unit-test/report.test.ts](packages/core/tests/unit-test/report.test.ts)
- [packages/web-integration/src/playwright/ai-fixture.ts](packages/web-integration/src/playwright/ai-fixture.ts)
- [packages/web-integration/src/playwright/report-filename.ts](packages/web-integration/src/playwright/report-filename.ts)
- [packages/web-integration/src/playwright/reporter/index.ts](packages/web-integration/src/playwright/reporter/index.ts)
- [packages/web-integration/tests/playwright.config.ts](packages/web-integration/tests/playwright.config.ts)
- [packages/web-integration/tests/unit-test/playwright-ai-fixture-report-filename.test.ts](packages/web-integration/tests/unit-test/playwright-ai-fixture-report-filename.test.ts)
- [packages/web-integration/tests/unit-test/playwright-report-filename.test.ts](packages/web-integration/tests/unit-test/playwright-report-filename.test.ts)
- [packages/web-integration/tests/unit-test/playwright-reporter.test.ts](packages/web-integration/tests/unit-test/playwright-reporter.test.ts)

</details>



Midscene provides deep integration with [Playwright](https://playwright.com/) through two primary patterns: the `PlaywrightAgent` class for direct automation scripts and the `PlaywrightAiFixture` for test-suite integration. This integration includes a specialized reporting pipeline that connects test execution to the Midscene visualizer via a custom Playwright reporter and an automated caching system.

---

## Package Location

All Playwright-specific code resides in `packages/web-integration/src/playwright/`. The public exports are bundled under the `@midscene/web/playwright` entry point [packages/web-integration/src/playwright/index.ts:1-14]().

| File | Role |
|---|---|
| `src/playwright/index.ts` | Exports `PlaywrightAgent`, `PlaywrightAiFixture`, and `PlaywrightBrowserAgent` [packages/web-integration/src/playwright/index.ts:1-14]() |
| `src/playwright/ai-fixture.ts` | `PlaywrightAiFixture` factory, fixture logic, and dump annotation system [packages/web-integration/src/playwright/ai-fixture.ts:77-215]() |
| `src/playwright/reporter/index.ts` | `MidsceneReporter` — Collects and merges execution dumps into the final visual report [packages/web-integration/src/playwright/reporter/index.ts:26-44]() |
| `src/playwright/report-filename.ts` | Utility for building stable report tags and IDs [packages/web-integration/src/playwright/report-filename.ts:1-20]() |

Sources: [packages/web-integration/src/playwright/index.ts:1-14](), [packages/web-integration/src/playwright/ai-fixture.ts:1-215]()

---

## Class Hierarchy

**Diagram: Playwright integration class relationships**

```mermaid
classDiagram
    class "PageAgent<PlaywrightWebPage>" ["PageAgent&lt;PlaywrightWebPage&gt;"] {
        +aiAct()
        +aiQuery()
        +aiAssert()
        +dump: GroupedActionDump
        +destroy()
    }
    class "PlaywrightAgent" ["PlaywrightAgent"] {
        +constructor(page, opts)
    }
    class "PlaywrightBrowserAgent" ["PlaywrightBrowserAgent"] {
        +constructor(context, page, opts)
        +autoFollowNewPage: boolean
    }
    class "PlaywrightWebPage" ["PlaywrightWebPage"] {
        +interfaceType: "playwright"
        +underlyingPage: Page
    }
    class "AbstractInterface" ["AbstractInterface"] {
        <<interface>>
        +screenshotBase64()
        +getElementsNodeTree()
        +actionSpace()
    }

    "PlaywrightAgent" --|> "PageAgent<PlaywrightWebPage>"
    "PlaywrightBrowserAgent" --|> "PageAgent<PlaywrightWebPage>"
    "PlaywrightAgent" --> "PlaywrightWebPage" : "wraps page"
    "PlaywrightWebPage" ..|> "AbstractInterface"
```

Sources: [packages/web-integration/src/playwright/index.ts:7-14](), [packages/web-integration/src/playwright/ai-fixture.ts:3-10](), [packages/web-integration/src/web-element.ts:12-39]()

---

## `PlaywrightAgent` and `PlaywrightBrowserAgent`

Midscene offers two types of agents for Playwright:

1.  **`PlaywrightAgent`**: A page-level agent bound to a single Playwright `Page`. By default, it intercepts new tabs (e.g., links with `target="_blank"`) to keep navigation in the current tab for stability [apps/site/docs/en/integrate-with-puppeteer.mdx:107-112](), [packages/web-integration/src/playwright/ai-fixture.ts:79-79]().
2.  **`PlaywrightBrowserAgent`**: A context-level agent that can manage multiple pages within a Playwright `BrowserContext`. It supports `autoFollowNewPage` to automatically switch the active control to newly opened tabs [apps/site/docs/en/integrate-with-puppeteer.mdx:113-118](), [packages/web-integration/src/playwright/ai-fixture.ts:179-183]().

### Browser-Specific Options (`WebPageAgentOpt`)
Both agents support specialized configuration for web environments:
*   `forceSameTabNavigation`: Limits navigation to the current tab by intercepting `window.open` and link clicks [packages/web-integration/src/playwright/ai-fixture.ts:79-79]().
*   `waitForNetworkIdleTimeout`: Wait duration for network silence after actions (default 2000ms) [packages/web-integration/src/playwright/ai-fixture.ts:81-81]().
*   `forceChromeSelectRendering`: Forces `<select>` elements to use `base-select` appearance so they are visible in screenshots [packages/web-integration/src/web-element.ts:25-35]().
*   `replanningCycleLimit`: Limits the number of planning/execution loops for complex tasks [apps/site/docs/en/integrate-with-playwright.mdx:175-175]().

Sources: [packages/web-integration/src/web-element.ts:13-39](), [apps/site/docs/en/integrate-with-playwright.mdx:174-177](), [packages/web-integration/src/playwright/ai-fixture.ts:79-81]()

---

## `PlaywrightAiFixture` — Test Suite Integration

The `PlaywrightAiFixture` factory produces a set of fixtures (e.g., `ai`, `aiQuery`, `aiAssert`) that can be injected into Playwright tests via `test.extend<PlayWrightAiFixtureType>()` [packages/web-integration/src/playwright/ai-fixture.ts:172-177]().

### Fixture Implementation Flow

When an AI fixture is called, it executes within a Playwright `test.step` to ensure visibility in the test report [packages/web-integration/src/playwright/ai-fixture.ts:20-20]().

**Diagram: Fixture execution flow per AI call**

```mermaid
sequenceDiagram
    participant "Playwright Test" as "Playwright Test"
    participant "PlaywrightAiFixture" as "PlaywrightAiFixture"
    participant "PlaywrightAgent" as "PlaywrightAgent"
    participant "Playwright Page" as "Playwright Page"

    "Playwright Test"->>"PlaywrightAiFixture": "await aiInput('Headphones')"
    "PlaywrightAiFixture"->>"PlaywrightAiFixture": "createOrReuseAgentForPage(page, testInfo)"
    "PlaywrightAiFixture"->>"PlaywrightAgent": "agent.aiInput('Headphones')"
    "PlaywrightAgent"->>"Playwright Page": "DOM analysis & Interaction"
    "PlaywrightAgent"-->>"PlaywrightAiFixture": "Action Result"
    "PlaywrightAiFixture"-->>"Playwright Test": "Result"
```

Sources: [packages/web-integration/src/playwright/ai-fixture.ts:206-220](), [apps/site/docs/en/integrate-with-playwright.mdx:208-251]()

---

## Agent Lifecycle and Cache Management

The fixture manages agent instances using `createOrReuseAgentForPage` [packages/web-integration/src/playwright/ai-fixture.ts:136-140]().

1.  **Identification**: It attaches a unique ID to the Playwright page using `_midsceneAgentId` [packages/web-integration/src/playwright/ai-fixture.ts:141-144]().
2.  **Automatic Cache ID**: It generates a stable cache ID using `groupAndCaseForTest` based on the test's file path and title [packages/web-integration/src/playwright/ai-fixture.ts:24-47](). This ID is used by `processTestCacheConfig` to enable zero-config caching [packages/web-integration/src/playwright/ai-fixture.ts:88-94]().
3.  **Cleanup**: It listens for the page `close` event to trigger `finalizeAgentRecord`, which destroys the agent and saves the report path [packages/web-integration/src/playwright/ai-fixture.ts:121-134](), [packages/web-integration/src/playwright/ai-fixture.ts:193-200]().

### Cache Configuration
The `PlaywrightAiFixture` accepts a `cache` option of type `PlaywrightCache` [packages/web-integration/src/playwright/ai-fixture.ts:62-62](). This can be `false` (no cache), `true` (default read-write cache), or an object `PlaywrightCacheConfig` [packages/web-integration/src/playwright/ai-fixture.ts:58-61]() to specify `strategy` (`read-only`, `write-only`, `read-write`) and an optional `id` [packages/web-integration/src/playwright/ai-fixture.ts:59-60](). The `processTestCacheConfig` function [packages/web-integration/src/playwright/ai-fixture.ts:88-94]() handles generating a unique cache ID from the test info if not explicitly provided.

### Report Annotation System
Midscene uses Playwright's `testInfo.annotations` to pass the execution dump path to the reporter [packages/web-integration/src/playwright/ai-fixture.ts:108-119](). The annotation type is defined by `midsceneDumpAnnotationId` (`MIDSCENE_DUMP_ANNOTATION`) [packages/web-integration/src/playwright/ai-fixture.ts:50-50]().

Sources: [packages/web-integration/src/playwright/ai-fixture.ts:19-204](), [packages/web-integration/src/playwright/ai-fixture.ts:58-62](), [packages/web-integration/src/playwright/ai-fixture.ts:88-94]()

---

## Reporting Pipeline

The integration relies on `MidsceneReporter` to collect and process execution results from multiple tests [packages/web-integration/src/playwright/reporter/index.ts:28-36]().

**Diagram: Reporting Data Flow**

```mermaid
graph TD
    subgraph "Execution Phase"
        "PlaywrightAiFixture" -- "Writes Dump" --> "Execution Dump (.html)"
        "PlaywrightAiFixture" -- "Adds Annotation" --> "testInfo.annotations"
    end
    subgraph "Reporting Phase"
        "MidsceneReporter" -- "collectReportInfo" --> "reportsByTestId Map"
        "reportsByTestId Map" -- "Merges" --> "ReportMergingTool"
        "ReportMergingTool" -- "Final Output" --> "Midscene HTML Report"
    end
```

### Reporter Configuration
The reporter is configured in `playwright.config.ts` [apps/site/docs/en/integrate-with-playwright.mdx:145-152]().
*   **`type`**: `merged` (default) combines all tests into one report; `separate` creates one report per test [packages/web-integration/src/playwright/reporter/index.ts:22-22](), [packages/web-integration/src/playwright/reporter/index.ts:45-55]().
*   **`outputFormat`**: `single-html` (default) embeds assets as base64; `html-and-external-assets` saves screenshots as external PNG files [packages/web-integration/src/playwright/reporter/index.ts:23-23](), [packages/web-integration/src/playwright/reporter/index.ts:83-87]().

### Merge Logic
The `ReportMergingTool` [packages/web-integration/src/playwright/reporter/index.ts:6-9]() is used by `MidsceneReporter` to aggregate individual reports. It collects `ReportFileWithAttributes` [packages/web-integration/src/playwright/reporter/index.ts:3-3]() for each test, including `testDuration`, `testStatus`, `testTitle`, `testId`, and `testDescription` [packages/web-integration/src/playwright/reporter/index.ts:162-168](). The `mergeReports` method [packages/web-integration/src/playwright/reporter/index.ts:121-124]() then combines these into a single report, deduplicating executions by stable ID and generating a unified summary for the visualizer [packages/web-integration/src/playwright/reporter/index.ts:182-222]().

Sources: [packages/web-integration/src/playwright/reporter/index.ts:22-223](), [apps/site/docs/en/integrate-with-playwright.mdx:153-161](), [packages/core/src/report-generator.ts:171-180](), [packages/web-integration/src/playwright/reporter/index.ts:3-3](), [packages/web-integration/src/playwright/reporter/index.ts:162-168](), [packages/web-integration/src/playwright/reporter/index.ts:121-124]()

---

# Page: Puppeteer Integration

# Puppeteer Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/automate-with-scripts-in-yaml.mdx](apps/site/docs/en/automate-with-scripts-in-yaml.mdx)
- [apps/site/docs/zh/automate-with-scripts-in-yaml.mdx](apps/site/docs/zh/automate-with-scripts-in-yaml.mdx)
- [packages/cli/src/batch-runner.ts](packages/cli/src/batch-runner.ts)
- [packages/cli/src/create-yaml-player.ts](packages/cli/src/create-yaml-player.ts)
- [packages/cli/tests/unit-test/batch-runner.test.ts](packages/cli/tests/unit-test/batch-runner.test.ts)
- [packages/cli/tests/unit-test/create-yaml-player.test.ts](packages/cli/tests/unit-test/create-yaml-player.test.ts)
- [packages/core/src/yaml.ts](packages/core/src/yaml.ts)
- [packages/core/src/yaml/player.ts](packages/core/src/yaml/player.ts)
- [packages/core/tests/unit-test/agent-scroll-compat.test.ts](packages/core/tests/unit-test/agent-scroll-compat.test.ts)
- [packages/core/tests/unit-test/player-action-dispatch.test.ts](packages/core/tests/unit-test/player-action-dispatch.test.ts)
- [packages/web-integration/src/playwright/index.ts](packages/web-integration/src/playwright/index.ts)
- [packages/web-integration/src/playwright/page.ts](packages/web-integration/src/playwright/page.ts)
- [packages/web-integration/src/puppeteer/agent-launcher.ts](packages/web-integration/src/puppeteer/agent-launcher.ts)
- [packages/web-integration/src/puppeteer/index.ts](packages/web-integration/src/puppeteer/index.ts)
- [packages/web-integration/src/puppeteer/page.ts](packages/web-integration/src/puppeteer/page.ts)
- [packages/web-integration/src/web-element.ts](packages/web-integration/src/web-element.ts)
- [packages/web-integration/tests/ai/web/puppeteer/utils.ts](packages/web-integration/tests/ai/web/puppeteer/utils.ts)
- [packages/web-integration/tests/unit-test/puppeteer/agent-launcher.test.ts](packages/web-integration/tests/unit-test/puppeteer/agent-launcher.test.ts)
- [packages/web-integration/tests/unit-test/yaml/player.test.ts](packages/web-integration/tests/unit-test/yaml/player.test.ts)

</details>



This document describes how to integrate Midscene with Puppeteer for AI-driven web automation. It covers direct SDK usage, the `agent-launcher` utility, and key differences from the Playwright integration.

## Overview

Midscene provides Puppeteer integration through the `PuppeteerAgent` class. This allows developers to use natural language commands (`aiAct`, `aiQuery`, `aiAssert`) to control a Puppeteer-managed browser. Integration typically follows two patterns:

1.  **Direct SDK Usage**: Manually instantiating `PuppeteerAgent` with an existing Puppeteer `Page` instance. [packages/web-integration/src/puppeteer/index.ts:1-1]()
2.  **Agent Launcher**: Using the `launchPuppeteerPage` utility to handle browser lifecycle, viewport setup, and initial navigation automatically. [packages/web-integration/src/puppeteer/agent-launcher.ts:190-199]()

Sources: [packages/web-integration/src/puppeteer/index.ts:1-1](), [packages/web-integration/src/puppeteer/agent-launcher.ts:190-199]()

## Architecture and Data Flow

The Puppeteer integration bridges high-level Midscene `Agent` logic with the low-level Puppeteer API via the `Page` class (aliased as `PuppeteerWebPage` in some contexts).

### Entity Relationship Diagram
"Natural Language Space" and "Code Entity Space" mapping:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'type Headphones in search box'"]
    end

    subgraph "Code Entity Space"
        PA["PuppeteerAgent<br/>(packages/web-integration/src/puppeteer/index.ts)"]
        PWP["PuppeteerWebPage<br/>(packages/web-integration/src/puppeteer/page.ts)"]
        AL["launchPuppeteerPage<br/>(packages/web-integration/src/puppeteer/agent-launcher.ts)"]
        PAT["puppeteerAgentForTarget<br/>(packages/web-integration/src/puppeteer/agent-launcher.ts)"]
    end

    subgraph "External Dependencies"
        PP["puppeteer.Page"]
        PB["puppeteer.Browser"]
    end

    UserPrompt --> PA
    PA --> PWP
    PWP --> PP
    AL --> |"launches"| PB
    PB --> |"creates"| PP
    PAT --> |"orchestrates"| AL
    PAT --> |"instantiates"| PA
```
Sources: [packages/web-integration/src/puppeteer/index.ts:1-1](), [packages/web-integration/src/puppeteer/page.ts:1-1](), [packages/web-integration/src/puppeteer/agent-launcher.ts:190-199](), [packages/web-integration/src/puppeteer/agent-launcher.ts:300-303]()

### Implementation Flow
```mermaid
sequenceDiagram
    participant U as User Script
    participant AL as launchPuppeteerPage
    participant PA as PuppeteerAgent
    participant PWP as PuppeteerWebPage (page.ts)
    participant PP as Puppeteer Page (External)

    U->>AL: launchPuppeteerPage(target, preference)
    AL->>PP: puppeteer.launch()
    AL->>PP: page.setViewport(viewportConfig)
    AL->>PP: page.goto(url)
    AL->>PWP: new PuppeteerWebPage(page)
    AL-->>U: return { page, agent }
    
    U->>PA: aiAct("click search")
    PA->>PWP: screenshot() / getElementTree()
    PWP->>PP: page.screenshot()
    PA->>PA: call AI for planning
    PA->>PWP: tap(coordinate)
    PWP->>PP: page.mouse.click()
```
Sources: [packages/web-integration/src/puppeteer/agent-launcher.ts:190-199](), [packages/web-integration/src/puppeteer/page.ts:1-1](), [packages/web-integration/src/puppeteer/index.ts:1-1]()

## Direct SDK Integration

To use Midscene with an existing Puppeteer setup, import `PuppeteerAgent` and pass it your `page` instance.

```typescript
import puppeteer from "puppeteer";
import { PuppeteerAgent } from "@midscene/web/puppeteer";

const browser = await puppeteer.launch({ headless: false });
const page = await browser.newPage();
await page.goto("https://www.ebay.com");

// Initialize Midscene agent
const agent = new PuppeteerAgent(page, {
  generateReport: true,
  cache: {
    id: 'ebay-search',
    strategy: 'read-write'
  }
});

// Perform AI actions
await agent.aiAct('type "Headphones" in search box, hit Enter');
```
Sources: [packages/web-integration/src/puppeteer/index.ts:1-1](), [packages/core/src/yaml.ts:91-112]()

### Configuration Options
When instantiating the agent, you can customize its behavior via `WebPageAgentOpt`:

| Option | Type | Description |
| :--- | :--- | :--- |
| `forceSameTabNavigation` | `boolean` | If true, intercepts `window.open` to stay in the same tab. [packages/web-integration/src/web-element.ts:16-16]() |
| `forceChromeSelectRendering`| `boolean` | Forces standard rendering for `<select>` to make them visible in screenshots. [packages/web-integration/src/web-element.ts:35-35]() |
| `waitForNetworkIdleTimeout` | `number` | Timeout in ms for network idle synchronization. [packages/web-integration/src/web-element.ts:15-15]() |
| `replanningCycleLimit` | `number` | Maximum AI replanning cycles. Defaults to 20 (40 for UI-TARS). [packages/core/src/yaml.ts:88-89]() |
| `keyboardTypeDelay` | `number` | Per-character delay (ms) for typing. [packages/web-integration/src/web-element.ts:23-23]() |

Sources: [packages/web-integration/src/web-element.ts:12-39](), [packages/core/src/yaml.ts:88-89]()

## Agent Launcher Utility

The `launchPuppeteerPage` function bootstraps a browser environment with Midscene-optimized defaults. [packages/web-integration/src/puppeteer/agent-launcher.ts:190-199]()

**Core Responsibilities:**
1.  **Chrome Argument Construction**: `buildChromeArgs` applies security flags and sandbox settings. On non-Windows systems, it automatically adds `--no-sandbox` and `--disable-setuid-sandbox`. [packages/web-integration/src/puppeteer/agent-launcher.ts:157-188]()
2.  **Viewport & Device Scale**: Sets `deviceScaleFactor`. Setting this to `0` resets it to system default. [packages/web-integration/src/puppeteer/agent-launcher.ts:25-26]()
3.  **Navigation & Idle Sync**: Navigates to the URL and waits for network idle using a custom strategy. [packages/web-integration/src/puppeteer/agent-launcher.ts:27-28]()
4.  **Security Validation**: `validateChromeArgs` emits warnings if "dangerous" arguments like `--disable-web-security` are detected if they were not part of the base configuration. [packages/web-integration/src/puppeteer/agent-launcher.ts:85-106]()
5.  **Download Behavior**: Configures Chrome download directories via `buildDownloadBehavior`. [packages/web-integration/src/puppeteer/agent-launcher.ts:115-126]()

Sources: [packages/web-integration/src/puppeteer/agent-launcher.ts:157-255](), [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:210-218]()

## YAML Player Integration

The YAML `ScriptPlayer` uses configuration in the `web`, `page`, or `browser` section of a `.yaml` file to configure Puppeteer via the `setupAgent` callback. [packages/cli/src/create-yaml-player.ts:120-152]()

### YAML Configuration Mapping
```yaml
web:
  url: https://www.bing.com
  userAgent: "Custom UA"
  viewportWidth: 1280
  viewportHeight: 960
  deviceScaleFactor: 2
  waitForNetworkIdle:
    timeout: 3000
    continueOnNetworkIdleError: true
  chromeArgs:
    - '--disable-features=ThirdPartyCookiePhaseout'
  downloadPath: ./downloads
  extraHTTPHeaders:
    X-Custom-Token: my-token
```
Sources: [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:176-255](), [packages/core/src/yaml.ts:141-234]()

### Execution Architecture
Association of YAML execution entities with code names:

```mermaid
graph LR
    subgraph "Configuration Space"
        YAML[".yaml script"]
        Target["MidsceneYamlScriptWebEnv<br/>(packages/core/src/yaml.ts)"]
    end

    subgraph "Execution Space"
        Player["ScriptPlayer<br/>(packages/core/src/yaml/player.ts)"]
        Launcher["createYamlPlayer<br/>(packages/cli/src/create-yaml-player.ts)"]
        PAT["puppeteerAgentForTarget<br/>(packages/web-integration/src/puppeteer/agent-launcher.ts)"]
        Agent["PuppeteerAgent<br/>(packages/web-integration/src/puppeteer/index.ts)"]
    end

    YAML --> Player
    Player --> Launcher
    Launcher --> PAT
    PAT --> Agent
```
Sources: [packages/core/src/yaml/player.ts:136-152](), [packages/cli/src/create-yaml-player.ts:88-116](), [packages/web-integration/src/puppeteer/index.ts:1-1]()

## Differences from Playwright Integration

Midscene's Puppeteer integration is designed for direct script control and CLI-driven YAML execution, whereas Playwright integration offers deeper test runner hooks.

| Feature | Puppeteer Implementation | Playwright Implementation |
| :--- | :--- | :--- |
| **Agent Class** | `PuppeteerAgent` [packages/web-integration/src/puppeteer/index.ts:1]() | `PlaywrightAgent` [packages/web-integration/src/playwright/index.ts:9]() |
| **Network Idle** | Custom `waitForNetworkIdle` strategy with `continueOnNetworkIdleError` flag. [packages/core/src/yaml.ts:156-159]() | Relies on Playwright's native `networkidle` state. |
| **Chrome Args** | Supports direct `chromeArgs` in YAML and launcher. [packages/core/src/yaml.ts:216-216]() | Handled via Playwright `launch` options. |
| **Select Rendering**| Handled via `forceChromeSelectRendering` in `WebPageAgentOpt`. [packages/web-integration/src/web-element.ts:35-35]() | Same capability via fixture options. |
| **Test Fixtures** | Primarily manual agent creation or `agent-launcher`. | Built-in `PlaywrightAiFixture` with automatic reporting hooks. [packages/web-integration/src/playwright/index.ts:5]() |
| **Cache Auto-ID** | Requires manual ID in YAML or code. [packages/cli/src/create-yaml-player.ts:83-83]() | Can automatically generate cache IDs from test titles. |

Sources: [packages/web-integration/src/puppeteer/agent-launcher.ts:157-188](), [packages/web-integration/src/puppeteer/index.ts:1-1](), [packages/cli/src/create-yaml-player.ts:76-86](), [packages/web-integration/src/playwright/index.ts:1-14]()

---

# Page: CLI Tool and YAML Execution

# CLI Tool and YAML Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [apps/site/docs/en/automate-with-scripts-in-yaml.mdx](apps/site/docs/en/automate-with-scripts-in-yaml.mdx)
- [apps/site/docs/en/yaml-script-runner.mdx](apps/site/docs/en/yaml-script-runner.mdx)
- [apps/site/docs/zh/automate-with-scripts-in-yaml.mdx](apps/site/docs/zh/automate-with-scripts-in-yaml.mdx)
- [apps/site/docs/zh/yaml-script-runner.mdx](apps/site/docs/zh/yaml-script-runner.mdx)
- [packages/android/rslib.config.ts](packages/android/rslib.config.ts)
- [packages/android/src/cli.ts](packages/android/src/cli.ts)
- [packages/cli/src/batch-runner.ts](packages/cli/src/batch-runner.ts)
- [packages/cli/src/cli-utils.ts](packages/cli/src/cli-utils.ts)
- [packages/cli/src/config-factory.ts](packages/cli/src/config-factory.ts)
- [packages/cli/src/create-yaml-player.ts](packages/cli/src/create-yaml-player.ts)
- [packages/cli/src/execution-summary.ts](packages/cli/src/execution-summary.ts)
- [packages/cli/src/framework/command.ts](packages/cli/src/framework/command.ts)
- [packages/cli/src/framework/rstest-dependencies.ts](packages/cli/src/framework/rstest-dependencies.ts)
- [packages/cli/src/framework/rstest-entry.ts](packages/cli/src/framework/rstest-entry.ts)
- [packages/cli/src/framework/rstest-project.ts](packages/cli/src/framework/rstest-project.ts)
- [packages/cli/src/framework/rstest-runner.ts](packages/cli/src/framework/rstest-runner.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/yaml-batch-executor.ts](packages/cli/src/yaml-batch-executor.ts)
- [packages/cli/tests/share_context_test_scripts/index.yaml](packages/cli/tests/share_context_test_scripts/index.yaml)
- [packages/cli/tests/unit-test/batch-runner.test.ts](packages/cli/tests/unit-test/batch-runner.test.ts)
- [packages/cli/tests/unit-test/cli-utils.test.ts](packages/cli/tests/unit-test/cli-utils.test.ts)
- [packages/cli/tests/unit-test/config-factory.test.ts](packages/cli/tests/unit-test/config-factory.test.ts)
- [packages/cli/tests/unit-test/create-yaml-player.test.ts](packages/cli/tests/unit-test/create-yaml-player.test.ts)
- [packages/cli/tests/unit-test/execution-summary.test.ts](packages/cli/tests/unit-test/execution-summary.test.ts)
- [packages/cli/tests/unit-test/framework/command.test.ts](packages/cli/tests/unit-test/framework/command.test.ts)
- [packages/cli/tests/unit-test/framework/rstest-entry.test.ts](packages/cli/tests/unit-test/framework/rstest-entry.test.ts)
- [packages/cli/tests/unit-test/framework/rstest-project.test.ts](packages/cli/tests/unit-test/framework/rstest-project.test.ts)
- [packages/cli/tests/unit-test/framework/rstest-runner.test.ts](packages/cli/tests/unit-test/framework/rstest-runner.test.ts)
- [packages/cli/tests/unit-test/share-browser-context.test.ts](packages/cli/tests/unit-test/share-browser-context.test.ts)
- [packages/computer/rslib.config.ts](packages/computer/rslib.config.ts)
- [packages/computer/src/cli.ts](packages/computer/src/cli.ts)
- [packages/core/src/yaml.ts](packages/core/src/yaml.ts)
- [packages/core/src/yaml/player.ts](packages/core/src/yaml/player.ts)
- [packages/core/tests/unit-test/agent-scroll-compat.test.ts](packages/core/tests/unit-test/agent-scroll-compat.test.ts)
- [packages/core/tests/unit-test/player-action-dispatch.test.ts](packages/core/tests/unit-test/player-action-dispatch.test.ts)
- [packages/harmony/rslib.config.ts](packages/harmony/rslib.config.ts)
- [packages/harmony/src/cli.ts](packages/harmony/src/cli.ts)
- [packages/ios/src/cli.ts](packages/ios/src/cli.ts)
- [packages/shared/src/cli/cli-runner.ts](packages/shared/src/cli/cli-runner.ts)
- [packages/shared/src/cli/index.ts](packages/shared/src/cli/index.ts)
- [packages/shared/src/cli/verbose.ts](packages/shared/src/cli/verbose.ts)
- [packages/shared/tests/unit-test/__snapshots__/cli-runner.test.ts.snap](packages/shared/tests/unit-test/__snapshots__/cli-runner.test.ts.snap)
- [packages/shared/tests/unit-test/cli-runner.test.ts](packages/shared/tests/unit-test/cli-runner.test.ts)
- [packages/web-integration/src/cli.ts](packages/web-integration/src/cli.ts)
- [packages/web-integration/src/puppeteer/agent-launcher.ts](packages/web-integration/src/puppeteer/agent-launcher.ts)
- [packages/web-integration/tests/ai/web/puppeteer/utils.ts](packages/web-integration/tests/ai/web/puppeteer/utils.ts)
- [packages/web-integration/tests/unit-test/puppeteer/agent-launcher.test.ts](packages/web-integration/tests/unit-test/puppeteer/agent-launcher.test.ts)
- [packages/web-integration/tests/unit-test/yaml/player.test.ts](packages/web-integration/tests/unit-test/yaml/player.test.ts)

</details>



The `@midscene/cli` package provides a standalone runner that executes declarative automation scripts written in YAML format. This tool enables zero-code automation by orchestrating the Midscene Agent across web, mobile, and desktop platforms without requiring a full test framework setup.

## Purpose and Scope

The CLI tool serves as the primary entry point for users who prefer a configuration-driven approach to UI automation. It handles:
- **Batch Execution**: Running multiple YAML files concurrently or sequentially using a task-based runner [packages/cli/src/index.ts:52-67]().
- **Environment Abstraction**: Automatically launching browsers (Puppeteer) or connecting to mobile devices (ADB/WDA/HDC) based on YAML definitions [packages/cli/src/create-yaml-player.ts:118-145]().
- **Platform Specifics**: Providing dedicated support for Android (via `agentFromAdbDevice`), iOS (via `agentFromWebDriverAgent`), HarmonyOS (via `agentFromHdcDevice`), and Computer automation [packages/cli/src/create-yaml-player.ts:219-250]().
- **Reporting**: Aggregating results into execution summaries and HTML reports using the `ScriptPlayer` lifecycle [packages/cli/src/create-yaml-player.ts:114-116]().
- **Rstest-based Runner**: Utilizing the Rstest/Rspack toolchain for high-performance execution of YAML virtual modules [packages/cli/src/framework/rstest-runner.ts:184-212]().

Sources: [packages/cli/src/create-yaml-player.ts:118-250](), [packages/cli/src/framework/rstest-runner.ts:184-212](), [packages/cli/src/index.ts:52-67]()

---

## System Architecture and Data Flow

The CLI architecture centers around the `runFrameworkTestConfig` entry point, which orchestrates the transformation of YAML scripts into executable tests using `rstest`.

### Execution Management Architecture
"Code Entity Space" mapping for CLI execution flow:

```mermaid
graph TB
    subgraph "CLI Entry"
        Index["index.ts<br/>parseProcessArgs()"]
        Config["config-factory.ts<br/>createConfig()"]
    end
    
    subgraph "Test Orchestration"
        Framework["framework/index.ts<br/>runFrameworkTestConfig()"]
        RstestRunner["rstest-runner.ts<br/>runRstestYamlProject()"]
        RstestProject["rstest-project.ts<br/>createRstestYamlProject()"]
    end
    
    subgraph "Script Execution"
        CreatePlayer["create-yaml-player.ts<br/>createYamlPlayer()"]
        ScriptPlayer["@midscene/core/yaml<br/>ScriptPlayer"]
    end
    
    subgraph "Platform Adapters"
        Puppeteer["@midscene/web/puppeteer-agent-launcher<br/>puppeteerAgentForTarget"]
        Android["@midscene/android<br/>agentFromAdbDevice"]
        IOS["@midscene/ios<br/>agentFromWebDriverAgent"]
        Bridge["@midscene/web/bridge-mode<br/>AgentOverChromeBridge"]
        Harmony["@midscene/harmony<br/>agentFromHdcDevice"]
    end

    Index --> Config
    Config --> Framework
    Framework --> RstestProject
    Framework --> RstestRunner
    RstestRunner --> CreatePlayer
    CreatePlayer --> ScriptPlayer
    
    ScriptPlayer -.-> Puppeteer
    ScriptPlayer -.-> Android
    ScriptPlayer -.-> IOS
    ScriptPlayer -.-> Bridge
    ScriptPlayer -.-> Harmony
```
Sources: [packages/cli/src/index.ts:33-102](), [packages/cli/src/framework/rstest-runner.ts:184-212](), [packages/cli/src/framework/rstest-project.ts:179-215](), [packages/cli/src/create-yaml-player.ts:114-116](), [packages/cli/src/create-yaml-player.ts:219-250]()

---

## Configuration and Argument Parsing

The CLI supports configuration via command-line arguments, environment variables, and a dedicated configuration YAML file.

### Argument Resolution
The `parseProcessArgs` function handles inputs, ensuring that configuration options are correctly mapped from CLI flags (supporting both kebab-case and camelCase) to the internal configuration [packages/cli/src/cli-utils.ts:113-139]().

**Priority Logic for Reporting**:
The system resolves the `reportFileName` using the following hierarchy [packages/cli/src/create-yaml-player.ts:55-66]():
1. YAML script `agent.reportFileName` field.
2. CLI argument `testId` (legacy).
3. YAML script `agent.testId` field (legacy).
4. File name (base name without extension).

### Config Factory
The `createConfig` and `createFilesConfig` functions merge default settings with user-provided overrides and expand file patterns using `glob` [packages/cli/src/config-factory.ts:139-215]().

| Option | Default | Description |
|--------|---------|-------------|
| `concurrent` | 1 | Number of files to run in parallel [packages/cli/src/index.ts:54](). |
| `continueOnError` | false | Whether to proceed to the next file if one fails [packages/cli/src/index.ts:55](). |
| `shareBrowserContext`| false | If true, uses a single browser/page for all web scripts [packages/cli/src/index.ts:58](). |
| `headed` | false | Runs browser in headed mode [packages/cli/src/index.ts:59](). |
| `keepWindow` | false | Keeps browser open after finish; forces `headed: true` [packages/cli/src/index.ts:60](). |
| `retry` | 0 | Number of times to retry failed scripts [packages/cli/src/index.ts:56](). |

Sources: [packages/cli/src/index.ts:52-67](), [packages/cli/src/create-yaml-player.ts:49-66](), [packages/cli/src/config-factory.ts:139-215](), [packages/cli/src/cli-utils.ts:113-139]()

---

## Rstest-based Script Runner

Midscene CLI utilizes `rstest` to execute YAML scripts as virtual test modules. This provides robust isolation, concurrency, and timeout management.

### Project Generation
The `createRstestYamlProject` function transforms a list of YAML files into a virtual test project [packages/cli/src/framework/rstest-project.ts:179-181]().
- **Virtual Modules**: Each YAML file is mapped to a virtual TypeScript module containing a call to `defineYamlCaseTest` [packages/cli/src/framework/rstest-project.ts:203-211]().
- **Concurrency**: Concurrency is managed via the `rstest` worker pool [packages/cli/src/framework/rstest-runner.ts:192-204]().
- **Retry Logic**: Failed scripts are retried according to the `retry` configuration [packages/cli/src/framework/rstest-runner.ts:210]().

### Error Collection and Mapping
The runner includes logic to attribute `rstest` failures back to the original YAML files [packages/cli/src/framework/rstest-runner.ts:64-67]().
- **mapRunErrorsToCases**: Maps test-level and file-level errors (like module load failures) to specific YAML file paths [packages/cli/src/framework/rstest-runner.ts:64-153]().
- **recordUnreportedCaseFailures**: Ensures that even if a worker crashes before writing a result file, the failure is captured in the summary JSON [packages/cli/src/framework/rstest-runner.ts:159-182]().

Sources: [packages/cli/src/framework/rstest-project.ts:179-215](), [packages/cli/src/framework/rstest-runner.ts:64-182]()

---

## YAML Script Execution (`createYamlPlayer`)

The `createYamlPlayer` function is the factory responsible for initializing the correct platform agent based on the YAML content.

### Platform Selection Logic
A YAML script can specify exactly one target platform (web, android, ios, harmony, computer, or interface). Specifying multiple targets results in an error [packages/cli/src/create-yaml-player.ts:130-145]().

### Platform Agent Initialization
"Code Entity Space" mapping for platform-specific setup:

```mermaid
sequenceDiagram
    participant CYP as "create-yaml-player.ts<br/>createYamlPlayer()"
    participant SP as "@midscene/core/yaml<br/>ScriptPlayer"
    participant Web as "@midscene/web/puppeteer-agent-launcher<br/>puppeteerAgentForTarget"
    participant Android as "@midscene/android<br/>agentFromAdbDevice"
    participant IOS as "@midscene/ios<br/>agentFromWebDriverAgent"
    participant Harmony as "@midscene/harmony<br/>agentFromHdcDevice"
    
    CYP->>SP: Initialize with cloned script
    Note over CYP, SP: setupAgent callback defined
    
    SP->>CYP: Trigger setupAgent()
    
    alt is Web Target
        alt bridgeMode enabled
            CYP->>CYP: new AgentOverChromeBridge()
        else standard mode
            CYP->>Web: puppeteerAgentForTarget()
        end
    else is Android Target
        CYP->>Android: agentFromAdbDevice()
    else is iOS Target
        CYP->>IOS: agentFromWebDriverAgent()
    else is Harmony Target
        CYP->>Harmony: agentFromHdcDevice()
    end
    
    CYP-->>SP: Return Agent instance
```
Sources: [packages/cli/src/create-yaml-player.ts:148-250](), [packages/cli/src/create-yaml-player.ts:114-116]()

---

## YAML Script Structure and Flow Items

YAML scripts define the target environment and a series of tasks, each containing a `flow` of actions [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:46-57]().

**Top-level Structure**:
The script is represented by the `MidsceneYamlScript` interface, which contains configuration for the environment and an array of `MidsceneYamlTask` [packages/core/src/yaml.ts:65-82]().

```yaml
web:
  url: https://www.bing.com
# OR
android:
  deviceId: s4ey59
# OR
ios:
  launch: com.apple.Preferences
# OR
computer:
  # Desktop automation settings

agent:
  aiActContext: "Handle popups automatically"
  cache:
    id: "my-cache"
    strategy: "read-write"

tasks:
  - name: "Search for weather"
    flow:
      - ai: "Search for 'today's weather'"
      - sleep: 3000
      - aiAssert: "The results show weather information"
```
Sources: [packages/core/src/yaml.ts:65-82](), [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:46-57](), [apps/site/docs/en/yaml-script-runner.mdx:102-114]()

**Flow Item Types**:
The `flow` array consists of individual actions defined in `MidsceneYamlFlowItem` [packages/core/src/yaml.ts:86]().

| Flow Item Type | Description |
|---|---|
| `ai` | AI-driven action planning and execution [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:18]() |
| `aiAssert` | AI-driven assertion on the current UI state [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:23]() |
| `sleep` | Pause execution for a specified duration (ms) [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:19]() |
| `runAdbShell` | Android-specific action to execute shell commands [apps/site/docs/zh/automate-with-scripts-in-yaml.mdx:286-299]() |
| `runGherkinScenario` | Execute BDD-style Gherkin scenarios within the flow [apps/site/docs/en/changelog.mdx:10]() |
| `launch` | Launch a specific application or URL [apps/site/docs/en/yaml-script-runner.mdx:117-121]() |
| `aiInput` | Input value into an AI-located element [packages/core/src/yaml/player.ts:11-12]() |
| `aiScroll` | Scroll within an AI-located area [packages/core/src/yaml/player.ts:27-28]() |
| `aiKeyboardPress` | Press a key on an AI-located element [packages/core/src/yaml/player.ts:19-20]() |
| `evaluateJavaScript` | Execute custom JS code in the browser context [packages/core/src/yaml/player.ts:46]() |

Sources: [packages/core/src/yaml.ts:84-88](), [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:12-24](), [apps/site/docs/zh/automate-with-scripts-in-yaml.mdx:286-299](), [packages/core/src/yaml/player.ts:7-49](), [apps/site/docs/en/changelog.mdx:9-12]()

---

## Execution Summaries and Environment

The CLI provides real-time feedback and detailed post-execution reporting.

- **Dotenv Support**: The CLI uses `dotenv` to load environment variables from the running directory, which are used for model configuration [packages/cli/src/index.ts:98-102]().
- **Variable Interpolation**: Reference environment variables in scripts using `${variable-name}` syntax. This is applied before task execution [apps/site/docs/en/yaml-script-runner.mdx:127-139]().
- **Headed Mode**: Web scenarios support `--headed` and `--keep-window` for debugging [packages/cli/src/index.ts:106-110]().
- **CDP Mode**: Web scripts can connect to existing browsers via `cdpEndpoint` [packages/cli/src/create-yaml-player.ts:198-222]().
- **Bridge Mode**: Web scripts can drive existing desktop browsers via the Chrome Extension [apps/site/docs/en/yaml-script-runner.mdx:199-208]().
- **BDD Integration**: YAML flows support `runGherkinScenario`, where `Given`/`When` map to `aiAct` and `Then` maps to `aiAssert` [apps/site/docs/en/changelog.mdx:10-11]().

Sources: [packages/cli/src/index.ts:98-113](), [packages/cli/src/create-yaml-player.ts:198-222](), [apps/site/docs/en/yaml-script-runner.mdx:127-139](), [apps/site/docs/en/yaml-script-runner.mdx:199-208](), [apps/site/docs/en/changelog.mdx:9-12]()

---

# Page: Model Context Protocol (MCP) Integration

# Model Context Protocol (MCP) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/mcp.mdx](apps/site/docs/en/mcp.mdx)
- [apps/site/docs/en/skills.mdx](apps/site/docs/en/skills.mdx)
- [apps/site/docs/zh/mcp.mdx](apps/site/docs/zh/mcp.mdx)
- [apps/site/docs/zh/skills.mdx](apps/site/docs/zh/skills.mdx)
- [packages/web-integration/src/agent-init-args.ts](packages/web-integration/src/agent-init-args.ts)
- [packages/web-integration/src/agent-tools-cdp.ts](packages/web-integration/src/agent-tools-cdp.ts)
- [packages/web-integration/src/agent-tools-puppeteer.ts](packages/web-integration/src/agent-tools-puppeteer.ts)
- [packages/web-integration/tests/unit-test/agent-init-args.test.ts](packages/web-integration/tests/unit-test/agent-init-args.test.ts)
- [packages/web-integration/tests/unit-test/agent-tools-puppeteer.test.ts](packages/web-integration/tests/unit-test/agent-tools-puppeteer.test.ts)
- [packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts](packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts)

</details>



Midscene's integration with the Model Context Protocol (MCP) has undergone a significant architectural shift. While Midscene previously published dedicated MCP server packages, it has transitioned toward a **Skills**-based model that leverages platform-specific CLIs to drive UI automation.

---

## Overview

As of version 1.9.8, Midscene has retired its standalone MCP server packages in favor of **Agent Skills** [apps/site/docs/en/mcp.mdx:1-6](). This approach allows AI coding agents (such as Claude Code, Cline, or OpenClaw) to drive Midscene through standard terminal interfaces using the `runToolsCLI` infrastructure [packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts:13-13]().

### Transition to Skills
The following MCP packages are no longer actively published, and users are encouraged to migrate to the corresponding CLI tools:
*   `@midscene/web-bridge-mcp` → `npx @midscene/web`
*   `@midscene/android-mcp` → `npx @midscene/android`
*   `@midscene/ios-mcp` → `npx @midscene/ios`
*   `@midscene/computer-mcp` → `npx @midscene/computer`
*   `@midscene/harmony-mcp` → `npx @midscene/harmony`

Sources: [apps/site/docs/en/mcp.mdx:1-15](), [apps/site/docs/en/skills.mdx:9-15]()

---

## System Architecture

The integration relies on a unified CLI runner that maps Midscene's action space to terminal commands. This architecture bridges the gap between the LLM's natural language intent and the platform-specific execution logic.

### Natural Language to Code Entity Space: CLI/Skill Mapping
```mermaid
graph TD
  subgraph "NaturalLanguageSpace (AI Assistant)"
    PROMPT["'Open the photo app'"]
    SKILL_DESC["Skill Metadata (npx @midscene/android)"]
  end

  subgraph "CodeEntitySpace (Midscene CLI/Skills)"
    CR["runToolsCLI (@midscene/shared/cli)"]
    BMT["BaseMidsceneTools (@midscene/shared/agent-tools/base-tools)"]
    BA["PuppeteerAgent (@midscene/web-integration/src/puppeteer.ts)"]
    TG["tool-generator (Internal Logic)"]
    ASI["ActionSpaceItem (Tap/Input/etc)"]
    
    CR -->|"initializes"| BMT
    BMT -->|"manages"| BA
    BMT -.->|"generates tools"| ASI
  end

  PROMPT -->|"Executes Command"| CR
  SKILL_DESC -.->|"Informs LLM"| PROMPT
```
Sources: [packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts:13-13](), [packages/web-integration/src/agent-tools-puppeteer.ts:12-15](), [packages/web-integration/src/agent-tools-cdp.ts:7-10]()

---

## Tool Management Infrastructure

Midscene uses a shared infrastructure to expose automation capabilities via CLI. The `BaseMidsceneTools` class serves as the foundation for platform-specific implementations [packages/web-integration/src/agent-tools-cdp.ts:55-58]().

### Tool Generation and Lifecycle
Midscene tools are dynamically initialized based on the execution mode (Bridge, Puppeteer, or CDP).
*   **Init Argument Schema**: Tool schemas include initialization arguments. For example, `webAgentInitArgShape` defines parameters like `url`, `waitAfterAction`, and `replanningCycleLimit` [packages/web-integration/src/agent-init-args.ts:31-38]().
*   **CDP Specifics**: `WebCdpMidsceneTools` extends the schema to include `extraHttpHeader` for setting custom headers in CDP sessions [packages/web-integration/src/agent-init-args.ts:40-48]().
*   **Agent Rebuilding**: The system detects if the agent needs to be rebuilt based on changes in initialization arguments (e.g., navigating to a new URL) [packages/web-integration/src/agent-tools-cdp.ts:91-109]().

### Persistent Browser Management
To support multiple CLI calls (common in AI Agent loops), Midscene maintains browser state:
*   **Puppeteer Persistence**: `PuppeteerBrowserManager` tracks the `endpointFile`, `userDataDir`, and `targetIdFile` to reconnect to the same browser instance across different terminal commands [packages/web-integration/src/agent-tools-puppeteer.ts:201-217]().
*   **CDP Target Reuse**: `WebCdpMidsceneTools` uses a `saveTargetId` and `readSavedTargetId` mechanism to ensure the AI assistant stays in the same tab during a multi-step task [packages/web-integration/src/agent-tools-cdp.ts:154-170]().
*   **Detached Chrome**: For default Puppeteer mode, Midscene launches a detached Chrome process and polls its stderr for the DevTools WebSocket endpoint using `waitForDetachedChromeEndpoint` [packages/web-integration/src/agent-tools-puppeteer.ts:98-192]().

Sources: [packages/web-integration/src/agent-tools-puppeteer.ts:195-235](), [packages/web-integration/src/agent-tools-cdp.ts:47-78](), [packages/web-integration/src/agent-init-args.ts:31-48]()

---

## Platform Support via Skills

Midscene provides specialized CLI commands for different automation targets. Each package exposes tools through the `runToolsCLI` interface.

| Platform | CLI Command | Key Capabilities |
|---|---|---|
| **Web** | `npx @midscene/web` | Browser automation with three modes: default Puppeteer headless, `--bridge` to use your own Chrome, `--cdp <ws-endpoint>` to connect via CDP [apps/site/docs/en/skills.mdx:11](). |
| **Computer** | `npx @midscene/computer` | macOS, Windows, Linux desktop control [apps/site/docs/en/skills.mdx:12](). |
| **Android** | `npx @midscene/android` | Android device control via ADB [apps/site/docs/en/skills.mdx:13](). |
| **iOS** | `npx @midscene/ios` | iOS device control via WebDriverAgent [apps/site/docs/en/skills.mdx:14](). |
| **HarmonyOS** | `npx @midscene/harmony` | HarmonyOS device control via HDC [apps/site/docs/en/skills.mdx:15](). |

### Web-Specific Options
The web CLI supports advanced configuration for browser sessions:
*   **Viewport Control**: `--viewport-width` and `--viewport-height` are supported in Puppeteer mode to override the default `1440x800` viewport [packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts:98-108](). These flags are only supported in default Puppeteer mode, not in `--bridge` or `--cdp` mode [apps/site/docs/en/skills.mdx:17-18]().
*   **HTTP Headers**: In CDP mode, `extraHttpHeader` (e.g., `--extra-http-header 'x-tt-env:ppe'`) allows agents to interact with environments requiring specific headers [packages/web-integration/src/agent-init-args.ts:73-88](). These headers are applied before navigation, ensuring initial document requests include them [apps/site/docs/en/skills.mdx:34-35]().
*   **Agent Initialization**: `adaptWebAgentInitArgs` and `adaptWebCdpAgentInitArgs` transform raw CLI inputs into typed configuration objects for the agents [packages/web-integration/src/agent-init-args.ts:50-95]().

Sources: [apps/site/docs/en/skills.mdx:9-18](), [packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts:97-116](), [packages/web-integration/src/agent-init-args.ts:50-95]()

---

## Execution and Reporting

The integration maintains state across multiple CLI calls, enabling complex workflows where an AI Agent writes code and then verifies it.

### Entity Association: CLI Session to Agents
```mermaid
graph LR
  subgraph "CodeEntitySpace"
    CR["runToolsCLI (@midscene/shared/cli)"]
    PA["PuppeteerAgent (@midscene/web-integration/src/puppeteer.ts)"]
    BM["PuppeteerBrowserManager (@midscene/web-integration/src/agent-tools-puppeteer.ts)"]
    EP["endpointFile (File System)"]
  end

  CR -- "initializes" --> BM
  BM -- "reads/writes" --> EP
  BM -- "connects" --> PA
  PA -- "executes tool" --> UI["Browser UI"]
```
Sources: [apps/site/docs/en/skills.mdx:41-88](), [packages/web-integration/src/agent-tools-puppeteer.ts:198-235](), [packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts:113-122]()

### Skill Usage Workflow
1.  **Installation**: Skills are added to agents like Claude Code using `npx skills add web-infra-dev/midscene-skills` [apps/site/docs/en/skills.mdx:41-52]().
2.  **Model Configuration**: Requires multimodal models configured via `MIDSCENE_MODEL_NAME`, `MIDSCENE_MODEL_API_KEY`, etc. [apps/site/docs/en/skills.mdx:56-65]().
3.  **Autonomous Verification**: A coding agent can develop a feature, launch the application using a Skill (e.g., `desktop-computer-automation`), and take screenshots to verify the final state without manual intervention [apps/site/docs/en/skills.mdx:75-88]().

Sources: [apps/site/docs/en/skills.mdx:41-88](), [packages/web-integration/src/agent-tools-puppeteer.ts:198-235](), [packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts:113-122]()

---

# Page: Workflow Engine and @midscene/test

# Workflow Engine and @midscene/test

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/chrome-extension/static/manifest.json](apps/chrome-extension/static/manifest.json)
- [apps/site/docs/en/automate-with-scripts-in-yaml.mdx](apps/site/docs/en/automate-with-scripts-in-yaml.mdx)
- [apps/site/docs/zh/automate-with-scripts-in-yaml.mdx](apps/site/docs/zh/automate-with-scripts-in-yaml.mdx)
- [package.json](package.json)
- [packages/android-playground/package.json](packages/android-playground/package.json)
- [packages/android/package.json](packages/android/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/batch-runner.ts](packages/cli/src/batch-runner.ts)
- [packages/cli/src/create-yaml-player.ts](packages/cli/src/create-yaml-player.ts)
- [packages/cli/src/framework/command.ts](packages/cli/src/framework/command.ts)
- [packages/cli/src/framework/rstest-dependencies.ts](packages/cli/src/framework/rstest-dependencies.ts)
- [packages/cli/src/framework/rstest-entry.ts](packages/cli/src/framework/rstest-entry.ts)
- [packages/cli/src/framework/rstest-project.ts](packages/cli/src/framework/rstest-project.ts)
- [packages/cli/src/framework/rstest-runner.ts](packages/cli/src/framework/rstest-runner.ts)
- [packages/cli/tests/share_context_test_scripts/index.yaml](packages/cli/tests/share_context_test_scripts/index.yaml)
- [packages/cli/tests/unit-test/batch-runner.test.ts](packages/cli/tests/unit-test/batch-runner.test.ts)
- [packages/cli/tests/unit-test/create-yaml-player.test.ts](packages/cli/tests/unit-test/create-yaml-player.test.ts)
- [packages/cli/tests/unit-test/framework/command.test.ts](packages/cli/tests/unit-test/framework/command.test.ts)
- [packages/cli/tests/unit-test/framework/rstest-entry.test.ts](packages/cli/tests/unit-test/framework/rstest-entry.test.ts)
- [packages/cli/tests/unit-test/framework/rstest-project.test.ts](packages/cli/tests/unit-test/framework/rstest-project.test.ts)
- [packages/cli/tests/unit-test/framework/rstest-runner.test.ts](packages/cli/tests/unit-test/framework/rstest-runner.test.ts)
- [packages/cli/tests/unit-test/share-browser-context.test.ts](packages/cli/tests/unit-test/share-browser-context.test.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/yaml.ts](packages/core/src/yaml.ts)
- [packages/core/src/yaml/player.ts](packages/core/src/yaml/player.ts)
- [packages/core/tests/unit-test/agent-scroll-compat.test.ts](packages/core/tests/unit-test/agent-scroll-compat.test.ts)
- [packages/core/tests/unit-test/player-action-dispatch.test.ts](packages/core/tests/unit-test/player-action-dispatch.test.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/visualizer/package.json](packages/visualizer/package.json)
- [packages/web-integration/package.json](packages/web-integration/package.json)
- [packages/web-integration/src/puppeteer/agent-launcher.ts](packages/web-integration/src/puppeteer/agent-launcher.ts)
- [packages/web-integration/tests/ai/web/puppeteer/utils.ts](packages/web-integration/tests/ai/web/puppeteer/utils.ts)
- [packages/web-integration/tests/unit-test/puppeteer/agent-launcher.test.ts](packages/web-integration/tests/unit-test/puppeteer/agent-launcher.test.ts)
- [packages/web-integration/tests/unit-test/yaml/player.test.ts](packages/web-integration/tests/unit-test/yaml/player.test.ts)

</details>



This page documents the `@midscene/test` workflow engine package, which provides a more advanced YAML-based test case format compared to the simpler YAML script runner. It introduces lifecycle hooks (`beforeAll`, `afterAll`, `beforeEach`, `afterEach`), the `defineNode` API for creating custom nodes, and the `midscene-test` CLI binary.

## Workflow Engine Overview

The `@midscene/test` package offers a robust workflow engine designed for structured testing and automation. Unlike the basic YAML script runner (documented in [Automate with scripts in YAML](apps/site/docs/en/automate-with-scripts-in-yaml.mdx)()), which executes a linear sequence of tasks, the workflow engine provides a more comprehensive framework for defining test suites with setup and teardown phases, and customizable execution logic.

The core idea is to define a series of "nodes" that represent individual steps or logical blocks within a test. These nodes can be standard Midscene actions (like `aiAct`, `aiTap`, `aiAssert`) or custom-defined logic. The workflow engine orchestrates the execution of these nodes, managing the state and reporting the results.

Sources:
- [apps/site/docs/en/automate-with-scripts-in-yaml.mdx]()
- [apps/site/docs/zh/automate-with-scripts-in-yaml.mdx]()

### Comparison with Simple YAML Script Runner

The simple YAML script runner, as described in `automate-with-scripts-in-yaml.mdx`, focuses on executing a linear `flow` of `tasks` [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:44-47](). It's suitable for straightforward automation sequences.

The `@midscene/test` workflow engine, on the other hand, provides a richer structure for test cases, including:
*   **Lifecycle Hooks**: `beforeAll`, `afterAll`, `beforeEach`, `afterEach` for setup and teardown operations.
*   **Custom Nodes**: The `defineNode` API allows developers to extend the workflow with custom logic.
*   **Test Case Grouping**: Enables organizing tests into logical groups.
*   **CLI Integration**: A dedicated `midscene-test` CLI for running these advanced test cases.

This distinction makes `@midscene/test` more suitable for complex test suites, end-to-end testing, and scenarios requiring shared setup/teardown across multiple tests.

## YAML-based Test Case Format

The `@midscene/test` workflow engine uses a YAML format to define test cases. This format extends the basic YAML script structure by introducing lifecycle hooks and a more structured way to define test steps.

A typical test case YAML file includes:
*   **`config`**: Global configuration for the test run.
*   **`beforeAll`**: Actions to run once before all tests in the file.
*   **`afterAll`**: Actions to run once after all tests in the file.
*   **`beforeEach`**: Actions to run before each individual test.
*   **`afterEach`**: Actions to run after each individual test.
*   **`tests`**: A list of individual test cases, each with a `name` and a `flow` of actions.

Here's a conceptual example of the YAML structure:

```yaml
config:
  # Global configuration for the test run
  output: ./test-results
  unstableLogContent: true

beforeAll:
  - ai: "Navigate to the login page"
  - aiInput:
      text: "user@example.com"
      ai: "Email input field"
  - aiInput:
      text: "password123"
      ai: "Password input field"
  - aiTap: "Login button"

afterAll:
  - ai: "Log out from the application"

beforeEach:
  - ai: "Ensure we are on the dashboard"

afterEach:
  - ai: "Clean up any temporary data"

tests:
  - name: "Verify user profile"
    flow:
      - aiTap: "Profile icon"
      - aiAssert: "User name 'John Doe' is visible"

  - name: "Check settings page"
    flow:
      - aiTap: "Settings link"
      - aiAssert: "Settings page title is displayed"
      - aiTap: "Back button"
```

The `flow` within each test and lifecycle hook consists of a sequence of actions, which can be standard Midscene AI actions (`ai`, `aiTap`, `aiInput`, `aiAssert`, `aiQuery`, `aiWaitFor`) or custom nodes.

Sources:
- [packages/core/src/yaml.ts:65-88]()
- [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:11-21]()

### Lifecycle Hooks

The workflow engine supports the following lifecycle hooks, which are executed at different stages of the test run:

*   **`beforeAll`**: Executed once before any tests in the current test file begin. This is ideal for global setup, such as logging in or navigating to a base URL.
*   **`afterAll`**: Executed once after all tests in the current test file have completed, regardless of their outcome. This is suitable for global teardown, like logging out or cleaning up resources.
*   **`beforeEach`**: Executed before each individual test case within the file. Useful for setting up a consistent state for each test, e.g., navigating to a specific page.
*   **`afterEach`**: Executed after each individual test case. Useful for cleaning up after each test, such as clearing cookies or resetting UI elements.

These hooks allow for structured and repeatable test environments, reducing redundancy and improving test reliability.

## `defineNode` API for Custom Nodes

The `defineNode` API allows developers to extend the workflow engine with custom logic, encapsulating complex operations or integrating with external systems. A custom node is essentially a JavaScript function that can be invoked within the YAML `flow`.

While the exact implementation of `defineNode` is not directly visible in the provided snippets, its purpose is to register a JavaScript function as a callable action within the YAML workflow. This function would typically receive the `Agent` instance and any parameters defined in the YAML, allowing it to perform arbitrary operations.

For example, a custom node could:
*   Interact with a database.
*   Call external APIs.
*   Perform complex calculations.
*   Implement custom assertions not covered by `aiAssert`.

This extensibility is crucial for scenarios where the built-in AI actions are not sufficient, providing a powerful escape hatch for developers.

## `midscene-test` CLI Binary

The `midscene-test` CLI binary is the command-line interface for running test cases defined using the `@midscene/test` workflow engine. It is distinct from the `midscene` CLI, which is used for the simpler YAML script runner.

The `midscene-test` CLI would typically:
1.  Parse the YAML test file.
2.  Initialize the appropriate `Agent` (e.g., `PageAgent`, `AndroidAgent`) based on the environment configuration in the YAML.
3.  Execute the `beforeAll` hooks.
4.  Iterate through each test case:
    a.  Execute `beforeEach` hooks.
    b.  Execute the test `flow`.
    c.  Execute `afterEach` hooks.
5.  Execute `afterAll` hooks.
6.  Generate a test report.

The `midscene` CLI, on the other hand, uses `createYamlPlayer` [packages/cli/src/create-yaml-player.ts:1-1]() to create a `ScriptPlayer` [packages/core/src/yaml/player.ts:1-1]() which directly executes the `tasks` defined in the YAML [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:47-58](). The `midscene-test` CLI would likely leverage a similar underlying player mechanism but with added support for the lifecycle hooks and custom nodes.

### CLI Usage Example

```bash
midscene-test my-test-suite.yaml
```

This command would execute all tests defined in `my-test-suite.yaml`, respecting the lifecycle hooks and custom nodes.

Sources:
- [packages/cli/src/create-yaml-player.ts:1-1]()
- [packages/core/src/yaml/player.ts:1-1]()
- [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:47-58]()

## Workflow Engine Data Flow

The following diagram illustrates the high-level data flow within the `@midscene/test` workflow engine when executing a YAML test file.

```mermaid
graph TD
    A[YAML Test File] --> B{midscene-test CLI};
    B --> C[Parse YAML];
    C --> D{Test Runner / Workflow Engine};
    D -- "Initialize Agent (e.g., PageAgent, AndroidAgent)" --> E[Midscene Agent];
    D -- "Execute beforeAll" --> E;
    D -- "Loop through Tests" --> F{Test Case 1};
    F -- "Execute beforeEach" --> E;
    F -- "Execute Flow (AI Actions, Custom Nodes)" --> E;
    F -- "Execute afterEach" --> E;
    D -- "Loop through Tests" --> G{Test Case N};
    G -- "Execute beforeEach" --> E;
    G -- "Execute Flow (AI Actions, Custom Nodes)" --> E;
    G -- "Execute afterEach" --> E;
    D -- "Execute afterAll" --> E;
    E -- "Actions & Assertions" --> H[Target Application/Device];
    H -- "UI State / Screenshots" --> E;
    D -- "Generate Report" --> I[Test Report (HTML/JSON)];
```

Title: "Workflow Engine Data Flow"
Sources:
- [packages/core/src/yaml.ts:65-88]()
- [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:44-47]()

## Key Components and Their Roles

This section details the main components involved in the `@midscene/test` workflow engine.

```mermaid
classDiagram
    direction LR
    class MidsceneTestCLI {
        +run(yamlFile: string)
    }
    class YamlParser {
        +parse(yamlContent: string): TestSuiteConfig
    }
    class TestSuiteConfig {
        +config: AgentConfig
        +beforeAll: FlowItem[]
        +afterAll: FlowItem[]
        +beforeEach: FlowItem[]
        +afterEach: FlowItem[]
        +tests: TestCase[]
    }
    class TestCase {
        +name: string
        +flow: FlowItem[]
    }
    class FlowItem {
        +ai?: string
        +aiTap?: string | object
        +aiInput?: object
        +aiAssert?: string
        +aiQuery?: string
        +customNode?: object
        +sleep?: number
        +...
    }
    class WorkflowEngine {
        +execute(suite: TestSuiteConfig)
        -runHooks(hooks: FlowItem[], agent: Agent)
        -runTest(test: TestCase, agent: Agent)
    }
    class Agent {
        +aiAct(prompt: string)
        +aiTap(target: string | object)
        +aiInput(options: object)
        +aiAssert(assertion: string)
        +aiQuery(query: string)
        +aiWaitFor(condition: string)
        +executeCustomNode(nodeName: string, params: object)
    }
    class CustomNodeRegistry {
        +register(name: string, handler: Function)
        +get(name: string): Function
    }

    MidsceneTestCLI --> YamlParser : "Uses"
    YamlParser --> TestSuiteConfig : "Produces"
    MidsceneTestCLI --> WorkflowEngine : "Invokes"
    WorkflowEngine --> TestSuiteConfig : "Reads"
    WorkflowEngine --> Agent : "Controls"
    WorkflowEngine --> CustomNodeRegistry : "Resolves custom nodes"
    Agent --> FlowItem : "Executes"
    CustomNodeRegistry --> FlowItem : "Provides handlers for"
```

Title: "Key Components of @midscene/test Workflow Engine"
Sources:
- [packages/core/src/yaml.ts:65-88]()
- [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:44-47]()

*   **`MidsceneTestCLI`**: The entry point for running tests. It orchestrates the parsing of YAML files and the execution of the workflow.
*   **`YamlParser`**: Responsible for reading the YAML test file and converting its content into a structured `TestSuiteConfig` object.
*   **`TestSuiteConfig`**: An in-memory representation of the entire test suite, including global configurations, lifecycle hooks, and individual test cases.
*   **`TestCase`**: Represents a single test, containing a `name` and a `flow` of actions.
*   **`FlowItem`**: An individual step within a `flow`, which can be a standard Midscene AI action (e.g., `ai`, `aiTap`) or a reference to a `customNode`.
*   **`WorkflowEngine`**: The core orchestrator that manages the execution order of `beforeAll`, `beforeEach`, test `flow`, `afterEach`, and `afterAll` hooks. It interacts with the `Agent` to perform actions.
*   **`Agent`**: The central automation engine (`@midscene/core`'s `Agent` class) that interacts with the target application or device. It provides methods like `aiAct`, `aiTap`, `aiInput`, etc.
*   **`CustomNodeRegistry`**: A mechanism (likely internal to the workflow engine) to register and retrieve custom node implementations defined via `defineNode`. When a `customNode` is encountered in the YAML `flow`, the `WorkflowEngine` uses this registry to find and execute the corresponding JavaScript function.

This architecture allows for a clear separation of concerns, making the test framework both powerful and extensible.

---

# Page: Reporting and Visualization

# Reporting and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/report/e2e/report-single.yaml](apps/report/e2e/report-single.yaml)
- [apps/report/src/App.tsx](apps/report/src/App.tsx)
- [apps/report/src/components/sidebar/index.less](apps/report/src/components/sidebar/index.less)
- [apps/report/src/components/sidebar/index.tsx](apps/report/src/components/sidebar/index.tsx)
- [apps/report/src/components/sidebar/sidebar-layout.test.ts](apps/report/src/components/sidebar/sidebar-layout.test.ts)
- [packages/core/src/dump/html-utils.ts](packages/core/src/dump/html-utils.ts)
- [packages/core/src/report-generator.ts](packages/core/src/report-generator.ts)
- [packages/core/src/report-markdown.ts](packages/core/src/report-markdown.ts)
- [packages/core/src/report-stats.ts](packages/core/src/report-stats.ts)
- [packages/core/src/report.ts](packages/core/src/report.ts)
- [packages/core/tests/unit-test/__snapshots__/report-markdown.output.md](packages/core/tests/unit-test/__snapshots__/report-markdown.output.md)
- [packages/core/tests/unit-test/merge-browser-parse.test.ts](packages/core/tests/unit-test/merge-browser-parse.test.ts)
- [packages/core/tests/unit-test/report-generator.test.ts](packages/core/tests/unit-test/report-generator.test.ts)
- [packages/core/tests/unit-test/report-issues.test.ts](packages/core/tests/unit-test/report-issues.test.ts)
- [packages/core/tests/unit-test/report-markdown.test.ts](packages/core/tests/unit-test/report-markdown.test.ts)
- [packages/core/tests/unit-test/report-merge-count.test.ts](packages/core/tests/unit-test/report-merge-count.test.ts)
- [packages/core/tests/unit-test/report.test.ts](packages/core/tests/unit-test/report.test.ts)
- [packages/web-integration/src/playwright/report-filename.ts](packages/web-integration/src/playwright/report-filename.ts)
- [packages/web-integration/src/playwright/reporter/index.ts](packages/web-integration/src/playwright/reporter/index.ts)
- [packages/web-integration/tests/playwright.config.ts](packages/web-integration/tests/playwright.config.ts)
- [packages/web-integration/tests/unit-test/playwright-ai-fixture-report-filename.test.ts](packages/web-integration/tests/unit-test/playwright-ai-fixture-report-filename.test.ts)
- [packages/web-integration/tests/unit-test/playwright-report-filename.test.ts](packages/web-integration/tests/unit-test/playwright-report-filename.test.ts)
- [packages/web-integration/tests/unit-test/playwright-reporter.test.ts](packages/web-integration/tests/unit-test/playwright-reporter.test.ts)

</details>



This document describes Midscene's reporting and visualization infrastructure. The reporting system captures execution traces, AI model interactions, and UI snapshots during automation runs. The visualization layer provides interactive HTML reports for debugging and analysis.

For information about the core agent execution model, see [Agent Architecture and Lifecycle](#4.1). For details on observability integrations (LangSmith, Langfuse), see [Observability and Debugging](#9.4).

## Purpose and Scope

The reporting system serves three primary functions:

1.  **Execution Tracing** - Captures detailed logs of agent actions, AI model calls, and timing information via `ExecutionDump` [packages/core/src/types.ts:31-31]().
2.  **Visual Documentation** - Records screenshots at each step for visual debugging via `ScreenshotItem` [packages/core/src/types.ts:33-33]().
3.  **Interactive Playback** - Generates browsable HTML reports with timeline navigation and parameter inspection via the `Player` component [apps/report/src/App.tsx:23-23]().

The system is structured in three layers:
*   **Data Model Layer** - `ExecutionDump`, `ReportActionDump`, and `GroupedActionDump` classes that serialize execution state [packages/core/src/types.ts:31-33](), [packages/core/src/report.ts:184-191]().
*   **Generation Layer** - `ReportGenerator` and `ReportMergingTool` that convert and combine dumps into HTML format [packages/core/src/report-generator.ts:94-150](), [packages/core/src/report.ts:195-223]().
*   **Visualization Layer** - React-based components providing interactive UI for reports and playback [apps/report/src/App.tsx:89-145]().

## Execution Dump Data Model

### Core Data Structures

The reporting system centers on three primary types defined in `@midscene/core`:

| Class / Interface | Purpose | Key Members |
| :--- | :--- | :--- |
| `ExecutionDump` | Represents a single automation execution (e.g., one `aiAct()` call). | `id`, `name`, `tasks`, `logTime` [packages/core/src/types.ts:31-31]() |
| `ReportActionDump` | The serializable container for reporting. | `executions`, `sdkVersion`, `modelBriefs` [packages/core/src/report.ts:184-191]() |
| `GroupedActionDump` | Format used by the frontend to group executions. | `executions`, `sdkVersion` [apps/report/src/App.tsx:15-15]() |

**Sources:** [packages/core/src/types.ts:31-36](), [packages/core/src/report.ts:184-191](), [packages/core/src/report-generator.ts:33-35]()

### AI Model Metadata

The system tracks model consumption metrics via `modelBriefs`. The visualization layer uses these metrics to summarize which models were used for specific intents (planning vs. insight) and displays reasoning content if available via `formatModelBriefText` [apps/report/src/utils/model-brief.ts:1-19]().

**Sources:** [apps/report/src/App.tsx:110-114](), [apps/report/src/utils/model-brief.ts:1-19]()

## Report Generation System

### ReportGenerator Architecture

The `ReportGenerator` class manages the lifecycle of report creation. It handles screenshot persistence and manages the collection of deduped executions [packages/core/src/report-generator.ts:94-150](). For multi-report scenarios, such as Playwright test suites, `ReportMergingTool` aggregates several source reports into a single consolidated view [packages/core/src/report.ts:195-223]().

Title: Report Generation Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        RG["ReportGenerator"]
        RAD["ReportActionDump"]
        SS["ScreenshotStore"]
        RMT["ReportMergingTool"]
        HTML_UTILS["html-utils.ts"]
    end

    subgraph "Natural Language Space"
        Report["HTML Report File"]
        Asset["External Assets (PNG)"]
        JSON_TAG["Dump JSON Script Tag"]
    end

    RG -- "uses" --> SS
    RG -- "calls" --> HTML_UTILS
    HTML_UTILS -- "generateDumpScriptTag" --> JSON_TAG
    RG -- "generates" --> RAD
    RAD -- "serialize" --> JSON_TAG
    SS -- "mode: directory" --> Asset
    JSON_TAG -- "injected into" --> Report
    RMT -- "mergeReports" --> Report
```
**Sources:** [packages/core/src/report-generator.ts:94-181](), [packages/core/src/report.ts:195-223](), [packages/core/src/dump/html-utils.ts:25-26]()

### Output Format Configuration

The system supports two primary serialization formats defined by `outputFormat` [packages/web-integration/src/playwright/reporter/index.ts:22-22]():

1.  **Single HTML**: Screenshots are embedded as script tags with `data-id` and Base64 content via `generateImageScriptTag` [packages/core/src/dump/html-utils.ts:27-27]().
2.  **External Assets**: Reports can operate in directory mode (`index.html` + `screenshots/` folder) where screenshots are saved as individual PNG files [packages/core/src/report.ts:79-90]().

**Sources:** [packages/core/src/report.ts:79-90](), [packages/core/src/report-generator.ts:153-181](), [packages/web-integration/src/playwright/reporter/index.ts:22-22]()

## Visualization Layer

The visualization layer is a React application (`apps/report`) that consumes the serialized dumps.

### Visualizer Architecture

Title: Visualization Component Relationship
```mermaid
graph LR
    subgraph "UI Components (apps/report)"
        Sidebar["Sidebar"]
        DetailPanel["DetailPanel"]
        DetailSide["DetailSide"]
        Timeline["Timeline"]
    end

    subgraph "Shared Components (@midscene/visualizer)"
        Player["Player"]
    end

    subgraph "State Management"
        Store["useExecutionDump (Zustand)"]
    end

    Store -- "provides dump" --> Sidebar
    Store -- "provides activeTask" --> DetailPanel
    Store -- "provides context" --> DetailSide
    Sidebar -- "setActiveTask" --> Store
    DetailPanel -- "renders" --> Player
    Timeline -- "seeks time" --> Player
```
**Sources:** [apps/report/src/App.tsx:89-144](), [apps/report/src/components/sidebar/index.tsx:68-124](), [apps/report/src/components/store/index.ts:1-100]()

### Key Components

*   **App (Visualizer)**: The main entry point that manages global state, theme, and layout switching between "human" and "markdown" views [apps/report/src/App.tsx:89-144]().
*   **Sidebar**: Displays the list of executions and tasks, showing status icons via `getStatusIcon` [apps/report/src/components/sidebar/index.tsx:158-165](), cache tags [apps/report/src/components/sidebar/index.tsx:181-196](), and token usage summaries [apps/report/src/components/sidebar/index.less:263-292]().
*   **Player**: An interactive component from `@midscene/visualizer` that handles frame-by-frame animation of automation steps [apps/report/src/App.tsx:23-23]().
*   **Store**: Centralized state management using `zustand` to coordinate active tasks, hover states, and loaded dump data [apps/report/src/components/store/index.ts:1-100]().

**Sources:** [apps/report/src/App.tsx:156-164](), [apps/report/src/components/sidebar/index.tsx:93-115](), [apps/report/src/components/sidebar/index.less:3-160]()

## Interactive Playback and Replay

Midscene supports playback of automation sequences using a timeline view and an interactive player.

### Animation and Navigation
*   **Timeline Navigation**: The `Timeline` component provides a visual history of screenshots and allows seeking to specific points in the execution [apps/report/src/App.tsx:35-35]().
*   **Deduplication**: The `dedupeExecutionsKeepLatest` function ensures that if the same execution is updated multiple times, only the latest version is kept in the final report [packages/core/src/report.ts:131-141]().
*   **Image Resolution**: Images are resolved from the DOM using `resolveImageFromDom`, which handles both inline Base64 script tags and external file paths [apps/report/src/App.tsx:61-83]().

**Sources:** [packages/core/src/report.ts:131-141](), [apps/report/src/App.tsx:61-83](), [packages/core/src/report-generator.ts:44-56]()

## Detailed Child Pages

For more technical depth, see the following sub-pages:

*   **[Report Generation and Execution Dumps](#7.1)** — Deep dive into `ExecutionDump` structures, serialization formats (single-html vs external-assets), and the `ReportMergingTool` [packages/core/src/report-generator.ts:94-181]().
*   **[Visualizer and Interactive Reports](#7.2)** — Details on the `@midscene/visualizer` package, interactive playback features, and timeline view [apps/report/src/App.tsx:23-26]().
*   **[Recorder and Action History](#7.3)** — Documentation on the recorder component, the `_unstableLogContent` API for retrieving raw dump data [packages/web-integration/tests/unit-test/agent.test.ts:136-148](), and custom report generation capabilities.

---

# Page: Report Generation and Execution Dumps

# Report Generation and Execution Dumps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/report/e2e/detail-panel.yaml](apps/report/e2e/detail-panel.yaml)
- [apps/site/docs/en/consume-report-file.md](apps/site/docs/en/consume-report-file.md)
- [apps/site/docs/zh/consume-report-file.md](apps/site/docs/zh/consume-report-file.md)
- [packages/cli/vitest.config.ts](packages/cli/vitest.config.ts)
- [packages/core/src/agent/index.ts](packages/core/src/agent/index.ts)
- [packages/core/src/ai-model/index.ts](packages/core/src/ai-model/index.ts)
- [packages/core/src/common.ts](packages/core/src/common.ts)
- [packages/core/src/constants.ts](packages/core/src/constants.ts)
- [packages/core/src/dump/html-utils.ts](packages/core/src/dump/html-utils.ts)
- [packages/core/src/dump/index.ts](packages/core/src/dump/index.ts)
- [packages/core/src/dump/task-status.ts](packages/core/src/dump/task-status.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/report-cli.ts](packages/core/src/report-cli.ts)
- [packages/core/src/report-generator.ts](packages/core/src/report-generator.ts)
- [packages/core/src/report.ts](packages/core/src/report.ts)
- [packages/core/src/utils.ts](packages/core/src/utils.ts)
- [packages/core/tests/unit-test/agent-report-html.test.ts](packages/core/tests/unit-test/agent-report-html.test.ts)
- [packages/core/tests/unit-test/merge-browser-parse.test.ts](packages/core/tests/unit-test/merge-browser-parse.test.ts)
- [packages/core/tests/unit-test/report-cli.test.ts](packages/core/tests/unit-test/report-cli.test.ts)
- [packages/core/tests/unit-test/report-generator.test.ts](packages/core/tests/unit-test/report-generator.test.ts)
- [packages/core/tests/unit-test/report-issues.test.ts](packages/core/tests/unit-test/report-issues.test.ts)
- [packages/core/tests/unit-test/report-merge-count.test.ts](packages/core/tests/unit-test/report-merge-count.test.ts)
- [packages/core/tests/unit-test/report-merge-status.test.ts](packages/core/tests/unit-test/report-merge-status.test.ts)
- [packages/core/tests/unit-test/report.test.ts](packages/core/tests/unit-test/report.test.ts)
- [packages/core/tests/unit-test/task-status.test.ts](packages/core/tests/unit-test/task-status.test.ts)
- [packages/core/tests/unit-test/utils.test.ts](packages/core/tests/unit-test/utils.test.ts)
- [packages/core/vitest.config.ts](packages/core/vitest.config.ts)
- [packages/web-integration/src/playwright/report-filename.ts](packages/web-integration/src/playwright/report-filename.ts)
- [packages/web-integration/src/playwright/reporter/index.ts](packages/web-integration/src/playwright/reporter/index.ts)
- [packages/web-integration/tests/ai/web/puppeteer/skipped.test.ts](packages/web-integration/tests/ai/web/puppeteer/skipped.test.ts)
- [packages/web-integration/tests/playwright.config.ts](packages/web-integration/tests/playwright.config.ts)
- [packages/web-integration/tests/unit-test/playwright-ai-fixture-report-filename.test.ts](packages/web-integration/tests/unit-test/playwright-ai-fixture-report-filename.test.ts)
- [packages/web-integration/tests/unit-test/playwright-report-filename.test.ts](packages/web-integration/tests/unit-test/playwright-report-filename.test.ts)
- [packages/web-integration/tests/unit-test/playwright-reporter.test.ts](packages/web-integration/tests/unit-test/playwright-reporter.test.ts)
- [packages/web-integration/vitest.config.ts](packages/web-integration/vitest.config.ts)

</details>



This page documents the report generation system and execution dump structures in Midscene. It covers how automation tasks are recorded, serialized, and transformed into interactive HTML reports. For information about the visualizer that renders these reports, see [7.2. Visualizer and Interactive Reports](). For custom report generation using the recorder API, see [7.3. Recorder and Action History]().

## Purpose and Scope

Midscene's reporting system captures every AI automation step—from planning cycles to element localization to action execution—and packages them into structured dump objects. These dumps can be serialized in multiple formats (inline base64, external assets, or separate files) and rendered as interactive HTML reports with screenshots, timings, and AI usage metrics.

The system serves three primary use cases:
1. **Debugging automation scripts**: Visual playback of what the AI saw and did.
2. **CI/CD integration**: Persistent artifacts for test result analysis via `MidsceneReporter` [packages/web-integration/src/playwright/reporter/index.ts:26-45]().
3. **Custom tooling**: Programmatic access to execution data via JSON or Markdown for downstream consumption [apps/site/docs/en/consume-report-file.md:3-6]().

## Execution Dump Structure

Midscene uses two primary data structures for recording automation executions: `ExecutionDump` and `ReportActionDump` (the serialized form of grouped executions).

### ExecutionDump Class

`ExecutionDump` represents a single automation execution (one test case or script run). It contains metadata and a collection of tasks [packages/core/src/types.ts:30-35]().

**Execution Entities and Data Flow**

```mermaid
classDiagram
    class "ExecutionDump" as ExecutionDumpNode {
        +id: string
        +logTime: number
        +name: string
        +tasks: ExecutionTask[]
        +collectScreenshots() ScreenshotItem[]
        +serialize() string
    }
    
    class "ExecutionTask" as ExecutionTaskNode {
        +taskId: string
        +type: "Planning" | "Insight" | "ActionSpace" | "Log"
        +status: "success" | "failed" | "running" | "finished"
        +param?: any
        +output?: any
        +thought?: string
        +timing?: TaskTiming
        +recorder?: ExecutionRecorderItem[]
        +uiContext?: UIContext
    }
    
    class "ExecutionRecorderItem" as ExecutionRecorderItemNode {
        +type: "screenshot" | "text"
        +ts: number
        +screenshot?: ScreenshotItem | ScreenshotRef
        +description?: string
    }
    
    class "UIContext" as UIContextNode {
        +screenshot: ScreenshotItem | ScreenshotRef
        +shotSize: Size
        +shrunkShotToLogicalRatio: number
    }
    
    ExecutionDumpNode "1" --> "*" ExecutionTaskNode : "contains"
    ExecutionTaskNode "1" --> "*" ExecutionRecorderItemNode : "contains"
    ExecutionTaskNode "1" --> "0..1" UIContextNode : "has"
```
**Diagram: ExecutionDump and its Components**

**Task Types** include:
- `Planning`: AI planning cycles (plan, replan).
- `Insight`: Data extraction and assertions (`aiQuery`, `aiAssert`, `aiWaitFor`).
- `ActionSpace`: UI interactions (Tap, Input, Scroll).
- `Log`: Custom manual snapshots or comparison records [packages/core/tests/unit-test/report-generator.test.ts:56-69]().

Sources: [packages/core/src/types.ts:30-35](), [packages/core/tests/unit-test/report-generator.test.ts:51-77]()

### ReportActionDump Class

`ReportActionDump` aggregates multiple `ExecutionDump` instances for a single test suite or automation session. It includes environment metadata like `sdkVersion` and `modelBriefs` [packages/core/src/report.ts:160-171]().

```mermaid
classDiagram
    class "ReportActionDump" as ReportActionDumpNode {
        +sdkVersion: string
        +groupName: string
        +groupDescription?: string
        +modelBriefs: ModelBrief[]
        +executions: ExecutionDump[]
        +deviceType?: string
        +serialize() string
        +static fromSerializedString(str) ReportActionDump
    }
    
    class "ExecutionDump" as ExecutionDumpNode {
        +id: string
        +logTime: number
        +name: string
        +tasks: ExecutionTask[]
        +collectScreenshots() ScreenshotItem[]
        +serialize() string
    }

    ReportActionDumpNode "1" --> "*" ExecutionDumpNode : "contains"
```
**Diagram: ReportActionDump and its relationship with ExecutionDump**

Sources: [packages/core/src/types.ts:30-33](), [packages/core/src/report.ts:184-192](), [packages/core/src/report-generator.ts:33-38]()

## Report Generation Lifecycle

The `ReportGenerator` class manages the lifecycle of writing these dumps to the file system. It handles queuing to ensure serial execution of write operations and supports both inline and directory-based asset storage [packages/core/src/report-generator.ts:124-151]().

### Report Update Mechanism

```mermaid
sequenceDiagram
    participant "Agent" as AgentNode
    participant "ReportGenerator" as ReportGeneratorNode
    participant "FS" as FileSystemNode
    
    AgentNode->>ReportGeneratorNode: onExecutionUpdate(execution, reportMeta, attributes)
    Note over ReportGeneratorNode: Add to writeQueue (Promise)
    
    ReportGeneratorNode->>ReportGeneratorNode: doWriteExecution()
    
    alt screenshotMode == "inline"
        ReportGeneratorNode->>FileSystemNode: appendFileAsync (Image Tag)
        Note over FileSystemNode: Append <script type="midscene-image">
    else screenshotMode == "directory"
        ReportGeneratorNode->>FileSystemNode: writeFileAsync (PNG)
        Note over FileSystemNode: Save to /screenshots folder
    end
    
    ReportGeneratorNode->>FileSystemNode: appendFileAsync (Dump Tag)
    Note over FileSystemNode: Append <script type="midscene_web_dump">
    
    AgentNode->>ReportGeneratorNode: finalize()
    ReportGeneratorNode->>ReportGeneratorNode: flush()
    Note over ReportGeneratorNode: Wait for all writeQueue tasks
    ReportGeneratorNode-->>AgentNode: return reportPath
```
**Diagram: Report Generation Flow**

**Key Implementation Details:**
- **Async Invariant**: `ReportGenerator` must use `fs/promises` (e.g., `appendFileAsync`, `writeFileAsync`) to avoid blocking the event loop during large dump writes. Sync I/O in this path has historically blocked the Electron main loop for 20+ seconds [packages/core/src/report-generator.ts:1-9]().
- **Write Queue**: `ReportGenerator` uses a `writeQueue: Promise<void>` to ensure that concurrent updates are written to disk sequentially [packages/core/src/report-generator.ts:121]().
- **Deduplication**: The `ScreenshotStore` tracks screenshots by ID to avoid duplicate image tags or files in the report [packages/core/src/report-generator.ts:107-108]().
- **Incremental Updates**: Each `onExecutionUpdate` call appends a new dump script tag. The frontend visualizer deduplicates executions by ID using `dedupeExecutionsKeepLatest`, keeping only the latest one [packages/core/src/report.ts:131-141]().

Sources: [packages/core/src/report-generator.ts:95-151](), [packages/core/src/report-generator.ts:188-201](), [packages/core/src/report.ts:131-141](), [packages/core/src/report-generator.ts:1-9]()

## Serialization Formats

Midscene supports two primary output formats configured via `outputFormat` in the reporter options [packages/core/src/report-generator.ts:153-162]().

### 1. Single HTML (single-html)
This format creates a self-contained `.html` file. 
- **Mechanism**: Screenshots are converted to base64 and wrapped in `<script type="midscene-image" data-id="...">` tags [packages/core/src/report-generator.ts:140-145]().
- **Data Insertion**: The `ExecutionDump` is serialized and appended as a `<script type="midscene_web_dump">` tag [packages/core/src/report-generator.ts:26]().

### 2. HTML and External Assets (html-and-external-assets)
This format creates a directory containing an `index.html` and a `screenshots/` folder [packages/core/src/report-generator.ts:170-175]().
- **Mechanism**: Each screenshot is saved as a physical file (e.g., `./screenshots/{id}.png`) [packages/core/src/report-generator.ts:136-139]().
- **Directory Mode Detection**: `isDirectoryModeReport` checks for this structure by looking for an `index.html` file and checking the `data-screenshot-mode` attribute [packages/core/src/report.ts:79-90]().

Sources: [packages/core/src/report-generator.ts:153-186](), [packages/core/src/report.ts:79-90](), [packages/core/src/report-generator.ts:135-146]()

## Report Merging and Transformation

Midscene provides tools to merge multiple reports (especially useful for parallel tests) and transform them into other formats like Markdown [packages/core/src/report-cli.ts:45-60]().

### Merging Logic
The `ReportMergingTool` allows combining individual reports into a single master report [packages/core/src/report.ts:195-196]().
1. **Execution Deduplication**: It uses `dedupeExecutionsKeepLatest` to ensure that if multiple reports contain the same execution ID, only the final state is preserved [packages/core/src/report.ts:131-141]().
2. **Version Check**: `peekReportSdkVersion` checks for version mismatches between source reports and the merger to prevent data loss [packages/core/src/report.ts:147-156]().
3. **Screenshot Consolidation**: When merging directory-mode reports, screenshots are copied to the new destination [packages/core/tests/unit-test/report.test.ts:201-228]().
4. **Agent Comments**: `mergedAgentReportComment` creates a human/AI-readable summary comment at the top of the merged HTML file, detailing SDK version, task counts, and models used [packages/core/src/report.ts:173-193]().

### Transformation to Markdown and JSON
Reports can be converted to Markdown or split into individual JSON files using the CLI or SDK [apps/site/docs/en/consume-report-file.md:48-62]().
- **Command Line**: `npx @midscene/web report-tool --action to-markdown` or `--action split` [apps/site/docs/en/consume-report-file.md:52-62]().
- **SDK**: `import { reportFileToMarkdown, splitReportFile, mergeReportFiles } from '@midscene/core'` [apps/site/docs/en/consume-report-file.md:76-84]().
- **Implementation**: `splitReportFile` generates `*.execution.json` files for programmatic raw data processing, while `reportFileToMarkdown` creates human-readable summaries [apps/site/docs/en/consume-report-file.md:109-113]().

Sources: [packages/core/src/report.ts:131-141](), [packages/core/src/report.ts:195-200](), [apps/site/docs/en/consume-report-file.md:52-113](), [packages/core/src/report-cli.ts:192-206](), [packages/core/src/report.ts:173-193]()

## Utilities for Dump Processing

The system includes several low-level utilities for handling the serialized report data:
- **Streaming Scanners**: `streamDumpScriptsSync` allows processing large report files without loading the entire content into memory by iterating over script tags [packages/core/src/report.ts:57-63]().
- **Content Escaping**: `unescapeContent` handles safe retrieval of JSON data inside HTML script tags [packages/core/tests/unit-test/report-generator.test.ts:14-15]().
- **Playwright Filename Derivation**: `buildPlaywrightReportTag` generates human-readable filenames by sanitizing test titles and embedding retry markers [packages/web-integration/src/playwright/report-filename.ts:49-50](), [packages/web-integration/tests/unit-test/playwright-ai-fixture-report-filename.test.ts:75-94]().
- **Agent Analysis Comments**: `generateAgentReportComment` generates an HTML comment block designed for AI analysis, containing a summary of executions, tasks, and model metadata [packages/core/src/report.ts:178]().

Sources: [packages/core/src/report.ts:57-63](), [packages/web-integration/src/playwright/report-filename.ts:49-50](), [packages/web-integration/tests/unit-test/playwright-ai-fixture-report-filename.test.ts:75-94](), [packages/core/src/report.ts:173-193]()

---

# Page: Visualizer and Interactive Reports

# Visualizer and Interactive Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android-playground/src/App.tsx](apps/android-playground/src/App.tsx)
- [apps/playground/src/App.tsx](apps/playground/src/App.tsx)
- [apps/report/e2e/report-single.yaml](apps/report/e2e/report-single.yaml)
- [apps/report/src/App.tsx](apps/report/src/App.tsx)
- [apps/report/src/components/detail-panel/index.less](apps/report/src/components/detail-panel/index.less)
- [apps/report/src/components/detail-panel/index.tsx](apps/report/src/components/detail-panel/index.tsx)
- [apps/report/src/components/detail-side/index.less](apps/report/src/components/detail-side/index.less)
- [apps/report/src/components/detail-side/index.tsx](apps/report/src/components/detail-side/index.tsx)
- [apps/report/src/components/global-hover-preview/index.less](apps/report/src/components/global-hover-preview/index.less)
- [apps/report/src/components/global-hover-preview/index.tsx](apps/report/src/components/global-hover-preview/index.tsx)
- [apps/report/src/components/open-in-playground/index.less](apps/report/src/components/open-in-playground/index.less)
- [apps/report/src/components/panel-title/index.less](apps/report/src/components/panel-title/index.less)
- [apps/report/src/components/playwright-case-selector/case-description.ts](apps/report/src/components/playwright-case-selector/case-description.ts)
- [apps/report/src/components/playwright-case-selector/index.less](apps/report/src/components/playwright-case-selector/index.less)
- [apps/report/src/components/playwright-case-selector/index.tsx](apps/report/src/components/playwright-case-selector/index.tsx)
- [apps/report/src/components/report-overview/index.less](apps/report/src/components/report-overview/index.less)
- [apps/report/src/components/report-overview/index.tsx](apps/report/src/components/report-overview/index.tsx)
- [apps/report/src/components/sidebar/index.less](apps/report/src/components/sidebar/index.less)
- [apps/report/src/components/sidebar/index.tsx](apps/report/src/components/sidebar/index.tsx)
- [apps/report/src/components/sidebar/sidebar-layout.test.ts](apps/report/src/components/sidebar/sidebar-layout.test.ts)
- [apps/report/src/components/timeline/index.tsx](apps/report/src/components/timeline/index.tsx)
- [apps/report/src/components/timeline/timeline-scale.test.ts](apps/report/src/components/timeline/timeline-scale.test.ts)
- [apps/report/src/components/timeline/timeline-scale.ts](apps/report/src/components/timeline/timeline-scale.ts)
- [apps/report/src/icons/theme-dark.svg](apps/report/src/icons/theme-dark.svg)
- [apps/report/src/icons/theme-light.svg](apps/report/src/icons/theme-light.svg)
- [apps/report/src/types.ts](apps/report/src/types.ts)
- [apps/report/tests/case-description.test.ts](apps/report/tests/case-description.test.ts)
- [packages/android-playground/src/bin.ts](packages/android-playground/src/bin.ts)
- [packages/android-playground/src/scrcpy-server.ts](packages/android-playground/src/scrcpy-server.ts)
- [packages/core/src/report-markdown.ts](packages/core/src/report-markdown.ts)
- [packages/core/src/report-stats.ts](packages/core/src/report-stats.ts)
- [packages/core/src/screenshot-item.ts](packages/core/src/screenshot-item.ts)
- [packages/core/tests/unit-test/__snapshots__/report-markdown.output.md](packages/core/tests/unit-test/__snapshots__/report-markdown.output.md)
- [packages/core/tests/unit-test/dump-utils.test.ts](packages/core/tests/unit-test/dump-utils.test.ts)
- [packages/core/tests/unit-test/report-markdown.test.ts](packages/core/tests/unit-test/report-markdown.test.ts)
- [packages/core/tests/unit-test/screenshot-item.test.ts](packages/core/tests/unit-test/screenshot-item.test.ts)
- [packages/ios/src/bin.ts](packages/ios/src/bin.ts)
- [packages/playground/src/index.ts](packages/playground/src/index.ts)
- [packages/playground/src/launcher.ts](packages/playground/src/launcher.ts)
- [packages/playground/tests/unit/launcher.test.ts](packages/playground/tests/unit/launcher.test.ts)
- [packages/visualizer/src/component/blackboard/index.tsx](packages/visualizer/src/component/blackboard/index.tsx)
- [packages/visualizer/src/component/history-selector/index.less](packages/visualizer/src/component/history-selector/index.less)
- [packages/visualizer/src/component/player/index.less](packages/visualizer/src/component/player/index.less)
- [packages/visualizer/src/component/player/index.tsx](packages/visualizer/src/component/player/index.tsx)
- [packages/visualizer/src/component/player/playback-controls.ts](packages/visualizer/src/component/player/playback-controls.ts)
- [packages/visualizer/src/component/player/scenes/StepScene.tsx](packages/visualizer/src/component/player/scenes/StepScene.tsx)
- [packages/visualizer/src/component/player/scenes/derive-frame-state.ts](packages/visualizer/src/component/player/scenes/derive-frame-state.ts)
- [packages/visualizer/src/component/player/scenes/export-branded-video.ts](packages/visualizer/src/component/player/scenes/export-branded-video.ts)
- [packages/visualizer/src/component/player/scenes/frame-calculator.ts](packages/visualizer/src/component/player/scenes/frame-calculator.ts)
- [packages/visualizer/src/component/player/scenes/playback-frame.ts](packages/visualizer/src/component/player/scenes/playback-frame.ts)
- [packages/visualizer/src/component/player/scenes/playback-layout.ts](packages/visualizer/src/component/player/scenes/playback-layout.ts)
- [packages/visualizer/src/component/player/scenes/pointer-layout.ts](packages/visualizer/src/component/player/scenes/pointer-layout.ts)
- [packages/visualizer/src/component/playground-result/index.less](packages/visualizer/src/component/playground-result/index.less)
- [packages/visualizer/src/index.tsx](packages/visualizer/src/index.tsx)
- [packages/visualizer/tests/playback-composition.test.ts](packages/visualizer/tests/playback-composition.test.ts)
- [packages/web-integration/src/bin.ts](packages/web-integration/src/bin.ts)
- [packages/web-integration/src/static/static-page.ts](packages/web-integration/src/static/static-page.ts)
- [packages/web-integration/tests/ai/web/static/static-page.test.ts](packages/web-integration/tests/ai/web/static/static-page.test.ts)
- [packages/web-integration/tests/unit-test/playground-server.test.ts](packages/web-integration/tests/unit-test/playground-server.test.ts)
- [packages/web-integration/tests/unit-test/static-page.test.ts](packages/web-integration/tests/unit-test/static-page.test.ts)

</details>



This page documents the `@midscene/visualizer` package and the interactive reporting features in the Midscene framework. The visualizer transforms static execution dumps into rich, interactive web applications with features including step-by-step playback, timeline navigation, token usage summaries, and video export.

## Package Overview

The visualizer is a React-based package providing components that render execution reports. It is used in standalone HTML reports, the Chrome Extension, and the Midscene Playground.

Title: Visualizer Component Architecture
```mermaid
graph TB
    subgraph "@midscene/visualizer Package"
        Player["Player Component<br/>packages/visualizer/src/component/player/index.tsx"]
        StepScene["StepsTimeline (Scene View)<br/>packages/visualizer/src/component/player/scenes/StepScene.tsx"]
        FramePlayer["useFramePlayer Hook<br/>packages/visualizer/src/component/player/use-frame-player.ts"]
        Blackboard["Blackboard Component<br/>packages/visualizer/src/component/blackboard/index.tsx"]
    end
    
    subgraph "Data Structures"
        AnimationScript["AnimationScript (Input Data)<br/>packages/visualizer/src/utils/replay-scripts.ts"]
        FrameMap["FrameMap (Calculated Timeline)<br/>packages/visualizer/src/component/player/scenes/frame-calculator.ts"]
        FrameState["FrameState (Current Render State)<br/>packages/visualizer/src/component/player/scenes/playback-frame.ts"]
    end
    
    subgraph "Logic Flow"
        CalcMap["calculateFrameMap()"]
        DeriveState["getPlaybackFrameState()"]
    end
    
    AnimationScript -- "Input to" --> CalcMap
    CalcMap -- "Produces" --> FrameMap
    FrameMap -- "Consumed by" --> FramePlayer
    FramePlayer -- "Current Frame Index" --> DeriveState
    DeriveState -- "Outputs" --> FrameState
    FrameState -- "Renders" --> StepScene
```

Sources: [packages/visualizer/src/component/player/index.tsx:64-84](), [packages/visualizer/src/component/player/scenes/frame-calculator.ts:1-20](), [packages/visualizer/src/component/player/scenes/playback-frame.ts:1-10]()

## Interactive Playback System

The playback engine, centered around the `Player` component, animates transitions between execution steps by interpolating screenshots and highlighting active elements.

### Animation Scripting
The visualizer processes a sequence of `AnimationScript` objects. These are converted into a `FrameMap` using a constant `FPS` (30) via the `calculateFrameMap` function [packages/visualizer/src/component/player/index.tsx:102-108]().

| Script Type | Purpose | Key Properties |
|:---|:---|:---|
| `img` | Displays a base screenshot | `img`, `camera` |
| `insight` | Highlights an AI discovery | `highlightElement`, `searchArea`, `duration` |
| `clear-insight` | Removes current highlights | `duration` |
| `pointer` | Standard cursor update | `camera` (pointer coordinates) |
| `spinning-pointer` | Indicates AI "thinking" state | `duration` |
| `sleep` | Adds a pause for readability | `duration` |

Sources: [packages/visualizer/src/utils/replay-scripts.ts:49-69](), [packages/visualizer/src/component/player/scenes/frame-calculator.ts:32-40]()

### Camera and Viewport Logic
To handle high-resolution screenshots on small screens, the system uses a camera-based viewport. The rendering layer observes size changes via `ResizeObserver` to compute scale factors [packages/visualizer/src/component/player/index.tsx:116-131]().

Title: From AI Intent to Visual Transformation
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserAction["'AI identifies and taps login button'"]
    end

    subgraph "CodeEntitySpace"
        LocateResult["LocateResultElement"]
        AnimationScript["AnimationScript type:insight"]
        FrameState["ScriptFrame (Calculated Offset)"]
        Transform["CSS Transform: scale/translate"]
    end

    UserAction --> LocateResult
    LocateResult -- "Converted to" --> AnimationScript
    AnimationScript -- "calculateFrameMap()" --> FrameState
    FrameState -- "getPlaybackFrameState()" --> Transform
    Transform -- "Applied to" --> RenderLayer["HTMLDivElement renderLayerRef"]
```

Sources: [packages/visualizer/src/component/player/index.tsx:116-131](), [packages/visualizer/src/component/blackboard/index.tsx:85-93](), [packages/visualizer/src/utils/replay-scripts.ts:49-69]()

## Report Interface and Components

### Sidebar and Task Navigation
The `Sidebar` component [apps/report/src/components/sidebar/index.tsx:68]() provides a structured list of all executions and tasks from the `groupedDump` [apps/report/src/components/sidebar/index.tsx:84]().

- **Task Status**: Uses `getStatusIcon` [apps/report/src/components/sidebar/index.tsx:158]() which calls `deriveTaskStatus` [apps/report/src/components/sidebar/index.tsx:161]() to distinguish between passed, failed, and warning states.
- **Token Usage**: Displays summaries including `cached_input` savings derived from `task.usage` and `searchAreaUsage` [apps/report/src/components/sidebar/index.tsx:143-155]().
- **Task Tags**: Identifies special tasks like `DeepLocate`, `DeepThink`, or `ObserverAssertion` using utility flags [apps/report/src/components/sidebar/index.tsx:29-32]().

Sources: [apps/report/src/components/sidebar/index.tsx:62-322]()

### Blackboard and Element Highlighting
The `Blackboard` component [packages/visualizer/src/component/blackboard/index.tsx:8]() provides a static view of a screenshot with overlaid rectangles.

- **Search Area**: Renders a rectangle with the `blackboard-rect-search` class based on `highlightRect` [packages/visualizer/src/component/blackboard/index.tsx:95-107]().
- **Highlights**: Renders identified elements using `blackboard-rect-highlight` by normalizing highlights via `normalizeBlackboardHighlights` [packages/visualizer/src/component/blackboard/index.tsx:110-125]().

Sources: [packages/visualizer/src/component/blackboard/index.tsx:8-139]()

### Video Export
Midscene supports exporting execution flows as branded videos via `exportBrandedVideo` [packages/visualizer/src/component/player/scenes/export-branded-video.ts:31](). The visualizer `Player` component includes an option to trigger this export [packages/visualizer/src/component/player/index.tsx:31]().

Sources: [packages/visualizer/src/component/player/index.tsx:31](), [packages/visualizer/src/component/player/scenes/export-branded-video.ts:31]()

## Execution Recording and Timeline

The `TimelineWidget` [apps/report/src/components/timeline/index.tsx:48]() provides a canvas-based overview of the execution.

- **Lazy Loading**: Uses an `imgCache` [apps/report/src/components/timeline/index.tsx:59]() and downsampling [apps/report/src/components/timeline/index.tsx:201-210]() to manage performance when loading large numbers of screenshots.
- **Masking**: Supports `highlightMask` and `hoverMask` [apps/report/src/components/timeline/index.tsx:112-121]() to indicate the range of the selected task.

Sources: [apps/report/src/components/timeline/index.tsx:48-230]()

## Detail Panel and Multi-View Support

The `DetailPanel` [apps/report/src/components/detail-panel/index.tsx:116]() provides multiple inspection modes:

- **Replay View**: Renders the `Player` for active animation scripts [apps/report/src/components/detail-panel/index.tsx:178-187]().
- **JSON View**: Displays sanitized `ExecutionTask` data using `JsonView` [apps/report/src/components/detail-panel/index.tsx:204-214]().
- **Screenshot View**: Shows the `Blackboard` with overlays for context and captured timestamps [apps/report/src/components/detail-panel/index.tsx:215-230]().
- **Markdown Export**: Facilitates report sharing via `downloadMarkdownZip` [apps/report/src/components/detail-panel/index.tsx:29]().

### Image Resolution
The application resolves images from the DOM script tags [apps/report/src/App.tsx:61-83]() using `antiEscapeScriptTag` [apps/report/src/App.tsx:72](). This allows single-HTML reports to embed screenshots as data blocks.

Sources: [apps/report/src/App.tsx:58-83](), [apps/report/src/components/detail-panel/index.tsx:150-230]()

---

# Page: Recorder and Action History

# Recorder and Action History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx](apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx)
- [apps/chrome-extension/src/extension/recorder/components/RecordDetail.tsx](apps/chrome-extension/src/extension/recorder/components/RecordDetail.tsx)
- [apps/chrome-extension/src/extension/recorder/components/RecordList.tsx](apps/chrome-extension/src/extension/recorder/components/RecordList.tsx)
- [apps/chrome-extension/src/extension/recorder/generators/playwrightGenerator.ts](apps/chrome-extension/src/extension/recorder/generators/playwrightGenerator.ts)
- [apps/chrome-extension/src/extension/recorder/generators/shared/testGenerationUtils.ts](apps/chrome-extension/src/extension/recorder/generators/shared/testGenerationUtils.ts)
- [apps/chrome-extension/src/extension/recorder/generators/shared/types.ts](apps/chrome-extension/src/extension/recorder/generators/shared/types.ts)
- [apps/chrome-extension/src/extension/recorder/generators/yamlGenerator.ts](apps/chrome-extension/src/extension/recorder/generators/yamlGenerator.ts)
- [apps/chrome-extension/src/extension/recorder/hooks/useRecordingControl.ts](apps/chrome-extension/src/extension/recorder/hooks/useRecordingControl.ts)
- [apps/chrome-extension/src/extension/recorder/hooks/useRecordingSession.ts](apps/chrome-extension/src/extension/recorder/hooks/useRecordingSession.ts)
- [apps/chrome-extension/src/extension/recorder/index.tsx](apps/chrome-extension/src/extension/recorder/index.tsx)
- [apps/chrome-extension/src/extension/recorder/shared/exportControlsUtils.ts](apps/chrome-extension/src/extension/recorder/shared/exportControlsUtils.ts)
- [apps/chrome-extension/src/extension/recorder/utils.ts](apps/chrome-extension/src/extension/recorder/utils.ts)
- [apps/chrome-extension/src/scripts/event-recorder-bridge.ts](apps/chrome-extension/src/scripts/event-recorder-bridge.ts)
- [apps/chrome-extension/src/scripts/recorder-event-serialization.ts](apps/chrome-extension/src/scripts/recorder-event-serialization.ts)
- [apps/chrome-extension/src/store.tsx](apps/chrome-extension/src/store.tsx)
- [apps/chrome-extension/src/utils/eventOptimizer.ts](apps/chrome-extension/src/utils/eventOptimizer.ts)
- [apps/recorder-form/src/App.tsx](apps/recorder-form/src/App.tsx)
- [packages/recorder/package.json](packages/recorder/package.json)
- [packages/recorder/src/recorder-iife-index.ts](packages/recorder/src/recorder-iife-index.ts)
- [packages/recorder/src/recorder.ts](packages/recorder/src/recorder.ts)
- [packages/shared/src/constants/example-code.ts](packages/shared/src/constants/example-code.ts)

</details>



The recorder system in Midscene provides a multi-layered approach to capturing user interactions, AI-driven automation steps, and manual checkpoints. It consists of the `@midscene/recorder-ui` package for low-level event capturing and timeline visualization, the Chrome Extension's recording UI, and automated script generation capabilities that bridge the gap between user actions and executable code.

## Event Recording Architecture

The core of the recording capability resides in the `EventRecorder` class [packages/recorder/src/recorder.ts:93-107](). This class is designed to be injected into web pages to monitor user interactions (clicks, inputs, scrolls) and translate them into a structured format compatible with Midscene's execution dumps.

### Data Flow: From Browser to Extension

When recording in the Chrome Extension, a bridge mechanism ensures that high-frequency browser events are captured, optimized, and sent to the extension's background process. The recording lifecycle starts with script injection, where `injectScript` executes `recorder-iife.js` and `event-recorder-bridge.js` into the target tab [apps/chrome-extension/src/extension/recorder/utils.ts:141-174]().

**Diagram: Event Capture and Optimization Flow**

```mermaid
graph TD
    subgraph "Browser_Tab_Content_Script" ["Browser Tab (Content Script)"]
        EventRecorderClass["EventRecorder Class<br/>(packages/recorder/src/recorder.ts)"]
        BridgeScript["event-recorder-bridge.js<br/>(apps/chrome-extension/src/scripts/event-recorder-bridge.js)"]
        CaptureFunc["captureScreenshot()"]
    end

    subgraph "Chrome_Extension_Process" ["Chrome Extension (Popup/Background)"]
        OptimizerModule["eventOptimizer.ts<br/>(apps/chrome-extension/src/utils/eventOptimizer.ts)"]
        AIDescGen["generateAIDescription()"]
        StoreHooks["useRecordStore / useRecordingSessionStore<br/>(apps/chrome-extension/src/store.tsx)"]
    end

    EventRecorderClass -- "RecordedEvent" --> BridgeScript
    BridgeScript -- "chrome.runtime.sendMessage" --> OptimizerModule
    OptimizerModule -- "Service.describe()" --> AIDescGen
    AIDescGen -- "Update Event" --> StoreHooks
```

Sources: [packages/recorder/src/recorder.ts:125-151](), [apps/chrome-extension/src/utils/eventOptimizer.ts:103-113](), [apps/chrome-extension/src/store.tsx:104-118](), [apps/chrome-extension/src/extension/recorder/utils.ts:141-174]()

### Event Optimization and Memory Management

To maintain performance during long recording sessions, Midscene uses a combination of throttling and incremental updates. The system employs a sophisticated caching mechanism to avoid redundant AI calls and prevent Service Worker crashes.

| Component | Responsibility | Implementation |
|-----------|----------------|----------------|
| **Throttling** | Prevents event floods for scroll/input | `scrollThrottleDelay` and `inputThrottleDelay` [packages/recorder/src/recorder.ts:96-99]() |
| **Deduplication** | Merges redundant events | Logic in `EventRecorder` to check `isSameInputTarget` or `isSameScrollTarget` [packages/recorder/src/recorder.ts:64-77]() |
| **Caching** | Reduces redundant AI calls | `descriptionCache` and `boxedScreenshotCache` with `MAX_CACHE_SIZE = 100` [apps/chrome-extension/src/utils/eventOptimizer.ts:9-13]() |
| **Incremental Updates** | Prevents O(n²) memory blowup | Sending optimized events via `sendEventsToExtension` [apps/chrome-extension/src/scripts/event-recorder-bridge.ts:206-213]() |
| **Cleanup** | Manages memory and ongoing tasks | `clearDescriptionCache` clears maps and aborts timeouts [apps/chrome-extension/src/utils/eventOptimizer.ts:46-55]() |

Sources: [packages/recorder/src/recorder.ts:64-77](), [packages/recorder/src/recorder.ts:96-99](), [apps/chrome-extension/src/utils/eventOptimizer.ts:9-55](), [apps/chrome-extension/src/scripts/event-recorder-bridge.ts:206-213]()

## AI-Enhanced Action History

The recorder doesn't just store raw coordinates; it uses Midscene's AI capabilities to provide semantic meaning to recorded actions. This is crucial for generating readable Playwright or YAML scripts from a recording.

### Automated Description Generation

When an event is captured, the `eventOptimizer` triggers an asynchronous AI call to describe the element being interacted with.

1.  **Rect Extraction**: The `extractRect` function prioritizes `elementRect` (width/height) over raw `x/y` coordinates [apps/chrome-extension/src/utils/eventOptimizer.ts:74-100]().
2.  **Visual Context**: It creates a `UIContext` containing the screenshot and logical size [apps/chrome-extension/src/utils/eventOptimizer.ts:139-149]().
3.  **AI Describe**: Calls `service.describe(rect)` with a retry mechanism `describeWithRetry` (up to 3 times) using the `default` model runtime [apps/chrome-extension/src/utils/eventOptimizer.ts:116-135]().
4.  **Prompting Strategy**: Uses `elementDescriberInstruction` to ensure the AI generates locator-style descriptions instead of visual captions, following a strict observation order (Target -> Primitive -> Owner -> Similar candidates) [packages/core/src/ai-model/prompt/describe.ts:32-46]().
5.  **Fallback Mechanism**: If AI fails, `generateFallbackDescription` provides a placeholder [apps/chrome-extension/src/utils/eventOptimizer.ts:58-60]().
6.  **Boxed Visualization**: The `generateBoxedImage` function uses `compositeElementInfoImg` to highlight the target element in the screenshot [apps/chrome-extension/src/utils/eventOptimizer.ts:177-210]().

Sources: [apps/chrome-extension/src/utils/eventOptimizer.ts:74-100](), [apps/chrome-extension/src/utils/eventOptimizer.ts:116-135](), [apps/chrome-extension/src/utils/eventOptimizer.ts:139-149](), [apps/chrome-extension/src/utils/eventOptimizer.ts:177-210](), [packages/core/src/ai-model/prompt/describe.ts:32-46]()

## Implementation Details: Chrome Extension Recorder

The Chrome Extension orchestrates the recording lifecycle, including script injection, session persistence, and automated code generation.

**Diagram: Recorder UI and Session Lifecycle**

```mermaid
graph LR
    subgraph "UI_Layer" ["UI Layer"]
        RecordDetail["RecordDetail.tsx<br/>(apps/chrome-extension/src/extension/recorder/components/RecordDetail.tsx)"]
        RecorderMain["Recorder.tsx<br/>(apps/chrome-extension/src/extension/recorder/index.tsx)"]
        ProgressModal["ProgressModal.tsx<br/>(apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx)"]
    end

    subgraph "Logic_Hooks" ["Logic Hooks"]
        UseRecordingControlHook["useRecordingControl.ts<br/>(apps/chrome-extension/src/extension/recorder/hooks/useRecordingControl.ts)"]
        UseRecordingSessionHook["useRecordingSession.ts<br/>(apps/chrome-extension/src/extension/recorder/hooks/useRecordingSession.ts)"]
    end

    subgraph "Persistence_Layer" ["Persistence Layer"]
        SessionStoreZustand["useRecordingSessionStore<br/>(apps/chrome-extension/src/store.tsx)"]
        DBManager["dbManager<br/>(apps/chrome-extension/src/utils/indexedDB.ts)"]
    end

    RecorderMain -- "Uses" --> RecordDetail
    RecordDetail -- "Triggers Generation" --> ProgressModal
    RecorderMain -- "Manages" --> UseRecordingControlHook
    RecorderMain -- "Orchestrates" --> UseRecordingSessionHook
    UseRecordingSessionHook -- "Persist Metadata" --> SessionStoreZustand
    SessionStoreZustand -- "IndexedDB" --> DBManager
```

Sources: [apps/chrome-extension/src/extension/recorder/index.tsx:20-107](), [apps/chrome-extension/src/extension/recorder/hooks/useRecordingControl.ts:29-38](), [apps/chrome-extension/src/store.tsx:104-118](), [apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx:73-81]()

### Session Management and Persistence

The extension manages recording sessions using a store-based approach with IndexedDB for heavy assets like screenshots.

*   **Store Initialization**: The `initializeStore` function concurrently loads session metadata and the current session ID from IndexedDB [apps/chrome-extension/src/store.tsx:122-141]().
*   **Lightweight Metadata**: `RecordingSession` objects in the store keep `events` empty for list rendering, using `eventCount` to avoid deserializing screenshots until a session is specifically loaded [apps/chrome-extension/src/store.tsx:40-46]().
*   **Code Generation**: The `ProgressModal` handles the conversion of recorded events into Playwright or YAML scripts. It supports streaming responses and allows users to set a default code type (YAML, Playwright, or None) [apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx:81-126]().
*   **Cleanup**: `useLifecycleCleanup` ensures that recordings are stopped and events are saved during component unmount [apps/chrome-extension/src/extension/recorder/index.tsx:123-132]().
*   **Exporting**: Users can export sessions via `exportEventsToFile`, which serializes the `ChromeRecordedEvent` array to a JSON file [apps/chrome-extension/src/extension/recorder/utils.ts:200-220]().

Sources: [apps/chrome-extension/src/store.tsx:40-46](), [apps/chrome-extension/src/store.tsx:122-141](), [apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx:81-126](), [apps/chrome-extension/src/extension/recorder/index.tsx:123-132](), [apps/chrome-extension/src/extension/recorder/utils.ts:200-220]()

### Custom Report Generation

The Chrome Extension recorder provides capabilities to generate custom reports in two primary formats: Playwright and YAML. This is handled by the `ProgressModal` component [apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx:73-81]().

**Diagram: Code Generation Flow**

```mermaid
graph TD
    A[Recorded Events<br/>(ChromeRecordedEvent[])] --> B{Code Generation Type<br/>(yaml | playwright)};
    B -- "yaml" --> C[generateYamlTestStream<br/>(apps/chrome-extension/src/extension/recorder/generators/yamlGenerator.ts)];
    B -- "playwright" --> D[generatePlaywrightTestStream<br/>(apps/chrome-extension/src/extension/recorder/generators/playwrightGenerator.ts)];
    C --> E[YAML Code Output];
    D --> F[Playwright Code Output];
    E -- "Displayed in CodeBlock" --> G[User Interface];
    F -- "Displayed in CodeBlock" --> G;
```

Sources: [apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx:30-32](), [apps/chrome-extension/src/extension/recorder/generators/yamlGenerator.ts](), [apps/chrome-extension/src/extension/recorder/generators/playwrightGenerator.ts]()

The `ProgressModal` manages the state for code generation, including the selected type (`selectedType`), generated code (`generatedTest`, `generatedYaml`), and streaming content (`streamingContent`, `thinkingProcess`, `actualCode`) [apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx:81-116]().

The generation process involves:
1.  **Event Preparation**: The `getLatestEvents` utility retrieves the recorded events, potentially including AI-generated descriptions [apps/chrome-extension/src/extension/recorder/shared/exportControlsUtils.ts:10-12]().
2.  **Streaming Generation**: Both `generateYamlTestStream` and `generatePlaywrightTestStream` are designed to provide a streaming output, allowing the UI to update in real-time as the code is being generated by the AI model [apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx:30-32]().
3.  **Language Preference**: For YAML generation, users can specify a language preference (`YamlLanguagePreference`) which is persisted in local storage [apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx:98-99]().
4.  **Code Block Display**: The generated code is displayed in a `CodeBlock` component, which can handle syntax highlighting and copying [apps/chrome-extension/src/extension/recorder/components/ProgressModal/CodeBlock.tsx]().

The `PLAYWRIGHT_EXAMPLE_CODE` and `YAML_EXAMPLE_CODE` constants provide templates and type signatures for the AI functions, guiding the generation process [packages/shared/src/constants/example-code.ts:1-132](). These examples illustrate the expected structure and available actions (`aiAct`, `aiInput`, `aiTap`, `aiScroll`, `aiAssert`, `aiWaitFor`, `aiQuery`).

### `_unstableLogContent` API

The `_unstableLogContent` API is an internal mechanism used during the code generation process, particularly for providing context to the AI model. It allows the system to log the current state of the recorded events and other relevant information that the AI can use to generate accurate and coherent test scripts. This API is primarily used within the `testGenerationUtils` to construct the prompt for the AI model [apps/chrome-extension/src/extension/recorder/generators/shared/testGenerationUtils.ts]().

The content logged via `_unstableLogContent` typically includes:
*   A list of `ChromeRecordedEvent` objects, detailing user interactions.
*   Page information, such as URL, title, and viewport dimensions.
*   AI-generated descriptions for elements.
*   Any other contextual data that helps the AI understand the user's intent and the state of the application.

This API is considered "unstable" because its structure and usage might evolve as the AI models and generation strategies improve. It serves as a flexible way to feed rich, structured data to the AI without being constrained by a rigid public interface.

Sources: [apps/chrome-extension/src/extension/recorder/components/ProgressModal.tsx:81-126](), [apps/chrome-extension/src/extension/recorder/generators/yamlGenerator.ts](), [apps/chrome-extension/src/extension/recorder/generators/playwrightGenerator.ts](), [packages/shared/src/constants/example-code.ts:1-132](), [apps/chrome-extension/src/extension/recorder/generators/shared/testGenerationUtils.ts]()

---

# Page: Interactive Development Tools

# Interactive Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/playground/package.json](packages/playground/package.json)
- [packages/playground/src/adapters/local-execution.ts](packages/playground/src/adapters/local-execution.ts)
- [packages/playground/src/adapters/remote-execution.ts](packages/playground/src/adapters/remote-execution.ts)
- [packages/playground/src/sdk/index.ts](packages/playground/src/sdk/index.ts)
- [packages/playground/src/server.ts](packages/playground/src/server.ts)
- [packages/playground/tests/setup.ts](packages/playground/tests/setup.ts)
- [packages/playground/tests/unit/local-execution-adapter.test.ts](packages/playground/tests/unit/local-execution-adapter.test.ts)
- [packages/playground/tests/unit/playground-sdk.test.ts](packages/playground/tests/unit/playground-sdk.test.ts)
- [packages/playground/tests/unit/playground.test.ts](packages/playground/tests/unit/playground.test.ts)
- [packages/playground/tests/unit/remote-execution-adapter.test.ts](packages/playground/tests/unit/remote-execution-adapter.test.ts)

</details>



## Purpose and Scope

This document provides an overview of Midscene's interactive development tools, which enable zero-code automation experiences through visual interfaces. These tools allow developers and testers to interact with applications, test automation flows, and debug scripts without writing code directly.

Interactive development tools in Midscene include:
- **Chrome Extension**: Browser-based recording and playback interface.
- **Web Playground**: Interactive web automation testing environment.
- **Platform-Specific Playgrounds**: Visual interfaces for Android, iOS, HarmonyOS, and Computer automation.
- **Midscene Studio**: An Electron-based desktop application that unifies cross-platform testing.

For detailed documentation on specific tools, see the following child pages:
- [Web Playground and Chrome Extension UI](#8.1) — Document the web playground, Chrome Extension UI for recording/playback, and bridge mode connection for desktop integration.
- [Platform-Specific Playgrounds](#8.2) — Document Android, iOS, Computer, and HarmonyOS playground applications, their features (device mirroring, real-time preview), and usage patterns.
- [Midscene Studio Electron Application](#8.3) — Document the apps/studio Electron desktop application, its multi-platform device discovery, playground integration, IPC architecture, and how it unifies all platform playgrounds into a single native app.

## Overview

Interactive development tools provide visual, point-and-click interfaces for working with Midscene's AI-driven automation capabilities. They bridge the gap between natural language intent and platform-specific execution.

- **Quick Experimentation**: Test automation flows without setting up a development environment.
- **Visual Debugging**: See real-time feedback of AI actions and element localization via the `PlaygroundResultView` [packages/visualizer/src/component/playground-result/index.tsx:35-52]().
- **Recording Workflows**: Capture user interactions for later conversion to scripts using the `buildMidsceneRecorderActionSummary` and `buildMidsceneRecorderReplayInstruction` functions [packages/playground/src/server.ts:47-50]().
- **Device Mirroring**: Control remote devices through a web interface, including specialized support for Android via `MjpegStreamHandler` [packages/playground/src/server.ts:54-54]().
- **Manual Interaction**: Directly control the target device via `dispatchPointer` which handles pointer and keyboard events [packages/playground/src/server.ts:71-71]().
- **Report Visualization**: View `ExecutionDump` traces with screenshots and timing information directly in the playground UI via `wrapExecutionDumpForReplay` [packages/visualizer/src/hooks/usePlaygroundExecution.ts:76-89]().

All interactive tools connect to the same core `Agent` system, ensuring consistent behavior between playground experimentation and production automation scripts [packages/playground/src/adapters/local-execution.ts:171-193]().

Sources: [packages/playground/src/server.ts:47-71](), [packages/playground/src/adapters/local-execution.ts:171-193](), [packages/visualizer/src/component/playground-result/index.tsx:35-52](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:76-89]()

## Architecture Overview

The playground architecture relies on a "Provider-Adapter" pattern to support both local and remote execution environments. The `PlaygroundSDK` acts as the central coordinator, delegating to either `LocalExecutionAdapter` or `RemoteExecutionAdapter` [packages/playground/src/sdk/index.ts:46-57]().

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt / Natural Language"]
        VisualFeedback["Visual Progress / Screenshots"]
    end

    subgraph "InteractiveToolLayer"
        PG_SDK["PlaygroundSDK<br/>packages/playground/src/sdk/index.ts"]
        LocalAdapter["LocalExecutionAdapter<br/>packages/playground/src/adapters/local-execution.ts"]
        RemoteAdapter["RemoteExecutionAdapter<br/>packages/playground/src/adapters/remote-execution.ts"]
        UsePGExec["usePlaygroundExecution<br/>packages/visualizer/src/hooks/usePlaygroundExecution.ts"]
    end

    subgraph "ExecutionLayer"
        PG_Server["PlaygroundServer<br/>packages/playground/src/server.ts"]
        CoreAgent["Agent<br/>@midscene/core/agent"]
        Interface["AbstractInterface Implementation<br/>(Web/Android/iOS/Computer)"]
    end

    UserPrompt --> UsePGExec
    UsePGExec --> PG_SDK
    PG_SDK -- "LocalExecutionAdapter" --> LocalAdapter
    PG_SDK -- "RemoteExecutionAdapter" --> RemoteAdapter
    
    LocalAdapter --> CoreAgent
    RemoteAdapter -- "POST /execute" --> PG_Server
    PG_Server --> CoreAgent
    CoreAgent --> Interface
    Interface -- "ExecutionDump / Screenshots" --> VisualFeedback
```

Sources: [packages/playground/src/adapters/local-execution.ts:26-42](), [packages/playground/src/adapters/remote-execution.ts:28-52](), [packages/playground/src/sdk/index.ts:46-87](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-228]()

## Tool Categories

### Web Playground and Chrome Extension
The Web Playground and Chrome Extension provide immediate browser automation. They can run in "In-Browser" mode or connect to a local server via "Bridge Mode".

- **Web Playground**: A React-based application that uses `PlaygroundSDK` to execute actions. It supports a `LocalExecutionAdapter` for direct browser control and a `RemoteExecutionAdapter` for server-side execution [packages/playground/src/sdk/index.ts:65-87]().
- **PlaygroundServer**: An Express-based server that hosts the playground web assets and provides API endpoints like `/execute` for server-side runs [packages/playground/src/server.ts:52-52]().

For details, see [Web Playground and Chrome Extension UI](#8.1).

### Platform-Specific Playgrounds
Midscene extends its interactive capabilities to mobile and desktop platforms through specialized drivers and mirroring protocols.

- **Android Playground**: Utilizes ADB and UIAutomator for control. The `RemoteExecutionAdapter` handles platform-specific errors related to `adb` and `UIAutomator` [packages/playground/src/adapters/remote-execution.ts:130-150]().
- **iOS and HarmonyOS Playgrounds**: Control mobile devices using native input libraries. The `PlaygroundSDK` manages the lifecycle of agents created via `AgentFactory` for these platforms [packages/playground/src/sdk/index.ts:61-71]().
- **Computer Playground**: Automates the desktop environment. In Midscene Studio, this includes display enumeration and control via the `computer` platform.

For details, see [Platform-Specific Playgrounds](#8.2).

### Midscene Studio
The Electron application unifies all platform playgrounds into a single native desktop experience. It manages the lifecycle of the `PlaygroundSDK` and uses hooks like `usePlaygroundExecution` to manage state and execution [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-213](). It unifies multiple platform runtimes, including Android, Computer, Harmony, iOS, and Web into a single interface.

For details, see [Midscene Studio Electron Application](#8.3).

## Common Playground Features

All playgrounds share a consistent feature set built on shared packages:

| Feature | Code Entity / Package | Description |
|---------|-----------------------|-------------|
| **Execution SDK** | `PlaygroundSDK` | Unified entry point for executing actions across adapters [packages/playground/src/sdk/index.ts:46](). |
| **Execution Hook** | `usePlaygroundExecution` | React hook for handling form submission, progress tracking, and error formatting [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199](). |
| **Adapter System** | `BasePlaygroundAdapter` | Abstract base for `LocalExecutionAdapter` and `RemoteExecutionAdapter` [packages/playground/src/adapters/local-execution.ts:26](), [packages/playground/src/adapters/remote-execution.ts:28](). |
| **Manual Interaction** | `dispatchPointer` | Shared logic for routing manual Tap, Swipe, and Input events [packages/playground/src/server.ts:71](). |
| **Config Management** | `useEnvConfig` | Zustand store for managing environment variables like `deepLocate`, `deepThink`, and platform strategies [packages/visualizer/src/store/store.tsx:189](). |

Sources: [packages/playground/src/sdk/index.ts:46-56](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-213](), [packages/playground/src/adapters/local-execution.ts:26-42](), [packages/playground/src/server.ts:71](), [packages/visualizer/src/store/store.tsx:189-200]()

## Execution Lifecycle

The following diagram illustrates how a natural language command flows through the playground components to the core engine.

```mermaid
sequenceDiagram
    participant U as User
    participant Hook as usePlaygroundExecution
    participant SDK as PlaygroundSDK
    participant Adapter as Local/Remote Adapter
    participant Agent as Agent (@midscene/core)

    U->>Hook: handleRun(FormValue)
    Hook->>SDK: executeAction(actionType, value, options)
    SDK->>Adapter: executeAction(...)
    Note over Adapter: Adapter prepares context<br/>and validates params
    Adapter->>Agent: aiAct / aiQuery / aiAssert
    Agent-->>Adapter: Stream ExecutionDump updates via addDumpUpdateListener
    Adapter-->>Hook: onDumpUpdate(dump, executionDump)
    Hook->>U: Update Progress via buildProgressContent
    Agent-->>Adapter: Final Result
    Adapter-->>SDK: Result
    SDK-->>Hook: Result
    Hook->>U: Show Final Report via PlaygroundResultView
```

Sources: [packages/playground/src/sdk/index.ts:103-111](), [packages/playground/src/adapters/local-execution.ts:165-215](), [packages/playground/src/adapters/remote-execution.ts:155-168](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-228]()

## Configuration and Environment

The playgrounds allow real-time configuration of the AI engine. Key settings include:
- **Model Overrides**: Users can override AI configurations which are then propagated via `overrideConfig` [packages/playground/src/sdk/index.ts:165-167](), [packages/playground/src/adapters/local-execution.ts:131-135]().
- **Action Space Discovery**: The UI derives interaction capabilities from the connected device's `getActionSpace` to decide which actions are available in the prompt interface [packages/playground/src/sdk/index.ts:117-121]().
- **Connectivity Testing**: Tools include a `runConnectivityTest` method to verify model availability and API key configuration [packages/playground/src/sdk/index.ts:169-173](), [packages/playground/src/adapters/local-execution.ts:137-146]().
- **Progress Tracking**: `usePlaygroundExecution` handles transforming `ExecutionDump` tasks into progress indicators via `buildProgressContent` [packages/visualizer/src/hooks/usePlaygroundExecution.ts:65-69]().
- **Platform Specifics**: The `ConfigSelector` component allows toggling platform-specific strategies like `imeStrategy` for Android or `forceSameTabNavigation` for web tracking [packages/visualizer/src/component/config-selector/index.tsx:62-86]().

Sources: [packages/playground/src/adapters/local-execution.ts:131-146](), [packages/playground/src/sdk/index.ts:117-173](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:65-69](), [packages/visualizer/src/component/config-selector/index.tsx:62-86]()

---

# Page: Web Playground and Chrome Extension UI

# Web Playground and Chrome Extension UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/chrome-extension/src/components/playground/index.less](apps/chrome-extension/src/components/playground/index.less)
- [apps/chrome-extension/src/components/playground/index.tsx](apps/chrome-extension/src/components/playground/index.tsx)
- [apps/chrome-extension/src/extension/bridge/index.less](apps/chrome-extension/src/extension/bridge/index.less)
- [apps/chrome-extension/src/extension/bridge/index.tsx](apps/chrome-extension/src/extension/bridge/index.tsx)
- [apps/chrome-extension/src/extension/confirm/index.tsx](apps/chrome-extension/src/extension/confirm/index.tsx)
- [apps/chrome-extension/src/extension/popup/index.less](apps/chrome-extension/src/extension/popup/index.less)
- [apps/chrome-extension/src/extension/popup/index.tsx](apps/chrome-extension/src/extension/popup/index.tsx)
- [apps/chrome-extension/src/icons/auto-connect.svg](apps/chrome-extension/src/icons/auto-connect.svg)
- [apps/chrome-extension/src/scripts/worker.ts](apps/chrome-extension/src/scripts/worker.ts)
- [apps/chrome-extension/src/utils/bridgeConnector.ts](apps/chrome-extension/src/utils/bridgeConnector.ts)
- [apps/chrome-extension/tests/bridge-start-stop.test.ts](apps/chrome-extension/tests/bridge-start-stop.test.ts)
- [apps/chrome-extension/tests/browser-extension-playground.test.tsx](apps/chrome-extension/tests/browser-extension-playground.test.tsx)
- [apps/chrome-extension/tests/playground-popup.test.tsx](apps/chrome-extension/tests/playground-popup.test.tsx)
- [apps/site/docs/public/bridge_remote_config.png](apps/site/docs/public/bridge_remote_config.png)
- [apps/studio/tests/model-env-config-modal.test.tsx](apps/studio/tests/model-env-config-modal.test.tsx)
- [packages/playground/src/adapters/local-execution.ts](packages/playground/src/adapters/local-execution.ts)
- [packages/playground/src/adapters/remote-execution.ts](packages/playground/src/adapters/remote-execution.ts)
- [packages/playground/src/sdk/index.ts](packages/playground/src/sdk/index.ts)
- [packages/playground/src/server.ts](packages/playground/src/server.ts)
- [packages/playground/tests/setup.ts](packages/playground/tests/setup.ts)
- [packages/playground/tests/unit/local-execution-adapter.test.ts](packages/playground/tests/unit/local-execution-adapter.test.ts)
- [packages/playground/tests/unit/playground-sdk.test.ts](packages/playground/tests/unit/playground-sdk.test.ts)
- [packages/playground/tests/unit/playground.test.ts](packages/playground/tests/unit/playground.test.ts)
- [packages/playground/tests/unit/remote-execution-adapter.test.ts](packages/playground/tests/unit/remote-execution-adapter.test.ts)
- [packages/visualizer/src/component/config-modal/index.less](packages/visualizer/src/component/config-modal/index.less)
- [packages/visualizer/src/component/config-modal/index.tsx](packages/visualizer/src/component/config-modal/index.tsx)
- [packages/visualizer/src/component/env-config-reminder/index.tsx](packages/visualizer/src/component/env-config-reminder/index.tsx)
- [packages/visualizer/src/component/env-config/index.tsx](packages/visualizer/src/component/env-config/index.tsx)
- [packages/visualizer/src/component/nav-actions/index.tsx](packages/visualizer/src/component/nav-actions/index.tsx)
- [packages/visualizer/src/component/prompt-input/index.less](packages/visualizer/src/component/prompt-input/index.less)
- [packages/visualizer/src/component/prompt-input/index.tsx](packages/visualizer/src/component/prompt-input/index.tsx)
- [packages/visualizer/src/component/universal-playground/index.less](packages/visualizer/src/component/universal-playground/index.less)
- [packages/visualizer/src/component/universal-playground/index.tsx](packages/visualizer/src/component/universal-playground/index.tsx)
- [packages/web-integration/tests/ai/bridge/remote-access.test.ts](packages/web-integration/tests/ai/bridge/remote-access.test.ts)
- [packages/web-integration/tests/bridge-test-server.mjs](packages/web-integration/tests/bridge-test-server.mjs)

</details>



## Purpose and Scope

This document describes the interactive development tools that enable browser and device automation through visual interfaces: the `@midscene/playground` package and the Midscene Chrome Extension. The playground provides an interactive web UI for testing automation scripts, while the Chrome Extension enables direct browser control through Chrome's debugger protocol, provides a recording interface, and offers a "Bridge Mode" for desktop-to-extension communication.

The extension and playground share the same core logic as the platform packages, acting as a visual debugger and playground for the framework across Web, Android, iOS, Desktop, and HarmonyOS platforms.

---

## Architecture Overview

The system architecture bridges natural language prompts to executable actions through a series of adapters and communication layers.

### UI to Code Mapping

The following diagram illustrates how user interface components map to the underlying execution logic and data structures.

Title: Playground Execution Flow
```mermaid
graph TB
    subgraph "User Interfaces (Code Entity Space)"
        PlaygroundUI["UniversalPlayground<br/>(packages/visualizer/src/component/universal-playground/index.tsx)"]
        PromptInput["PromptInput<br/>(packages/visualizer/src/component/prompt-input/index.tsx)"]
    end
    
    subgraph "Execution Adapters"
        PlaygroundSDK["PlaygroundSDK<br/>(packages/playground/src/sdk/index.ts)"]
        LocalAdapter["LocalExecutionAdapter<br/>(packages/playground/src/adapters/local-execution.ts)"]
        RemoteAdapter["RemoteExecutionAdapter<br/>(packages/playground/src/adapters/remote-execution.ts)"]
    end
    
    subgraph "Server Side"
        PlaygroundServer["PlaygroundServer<br/>(packages/playground/src/server.ts)"]
    end
    
    subgraph "Core Integration"
        PageAgent["PlaygroundAgent<br/>(packages/playground/src/types.ts)"]
        ExecutionDump["ExecutionDump<br/>(@midscene/core)"]
    end

    PlaygroundUI --> PromptInput
    PlaygroundUI --> PlaygroundSDK
    
    PlaygroundSDK -- "delegates to" --> LocalAdapter
    PlaygroundSDK -- "delegates to" --> RemoteAdapter
    
    LocalAdapter -- "wraps" --> PageAgent
    RemoteAdapter -- "calls via fetch" --> PlaygroundServer
    PlaygroundServer -- "manages" --> PageAgent
    
    PageAgent -- "produces" --> ExecutionDump
    ExecutionDump -- "onDumpUpdate" --> PlaygroundUI
```

**Sources:** [packages/visualizer/src/component/universal-playground/index.tsx:113-123](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-213](), [packages/playground/src/sdk/index.ts:46-57](), [packages/playground/src/server.ts:16-23]()

---

## Playground Package Architecture

The `@midscene/playground` package provides the infrastructure for interactive automation testing. It supports both local execution (within the extension/browser) and remote execution via a Node.js server.

### Playground Server (`PlaygroundServer`)

The server manages the lifecycle of an automation session, providing an API for task execution and state management.

| Feature | Implementation |
|---------|----------------|
| **Execution Endpoint** | `POST /execute` handles prompt processing and task triggering [packages/playground/src/server.ts:52-53]() |
| **Agent Management** | Uses `AgentFactory` to create platform-specific `PageAgent` instances [packages/playground/src/server.ts:76-76]() |
| **Recorder Integration** | `shouldPersistStudioPreviewRecorderScreenshot` filters visual context for playback analysis [packages/playground/src/server.ts:185-194]() |
| **Connectivity Testing** | `runConnectivityTest` verifies AI model configuration and accessibility [packages/playground/src/server.ts:27-28]() |
| **Element Description** | `createElementDescriberRuntime` provides the model configuration for describing elements at coordinates [packages/playground/src/server.ts:196-211]() |

### Execution Adapters

Midscene uses an adapter pattern to abstract where the automation code actually runs:

1.  **`LocalExecutionAdapter`**: Runs the `PlaygroundAgent` directly in the current process. It handles parameter parsing and connectivity tests [packages/playground/src/adapters/local-execution.ts:26-34](). It uses `recreateAgent` to ensure the latest configuration is applied before execution [packages/playground/src/adapters/local-execution.ts:170-184]().
2.  **`RemoteExecutionAdapter`**: Communicates with a remote server via `executeViaServer`. It handles polling for progress updates if a `requestId` is provided [packages/playground/src/adapters/remote-execution.ts:171-190](). It implements basic parameter validation since remote schemas lack native Zod methods [packages/playground/src/adapters/remote-execution.ts:69-116]().
3.  **`parseStructuredParams`**: A shared utility used by adapters to merge `ExecutionOptions` (like `deepLocate`) with action parameters into the format required by the core engine [packages/playground/src/adapters/local-execution.ts:64-71]().

**Sources:** [packages/playground/src/adapters/local-execution.ts:26-42](), [packages/playground/src/adapters/local-execution.ts:170-184](), [packages/playground/src/adapters/remote-execution.ts:28-35](), [packages/playground/src/adapters/remote-execution.ts:69-116](), [packages/playground/src/server.ts:52-53](), [packages/playground/src/sdk/index.ts:59-87]()

---

## Interactive Playground UI Components

The playground UI (located in `@midscene/visualizer`) is a shared React component system used across web, mobile, and extension platforms.

### `UniversalPlayground` and Execution Logic
The `UniversalPlayground` component is the main entry point for the interactive interface.

- **Storage Management**: Detects and uses the best available storage (e.g., `IndexedDBStorageProvider`, `LocalStorageProvider`) via `createStorageProvider` to persist messages and history [packages/visualizer/src/component/universal-playground/index.tsx:161-191]().
- **Execution Hook**: `usePlaygroundExecution` manages the execution lifecycle, including updating the UI with progress items from `ExecutionDump.tasks` [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-213]().
- **Progress Formatting**: `buildProgressContent` formats task information into human-readable strings by extracting the action type and description [packages/visualizer/src/hooks/usePlaygroundExecution.ts:65-69]().
- **Replay Loading**: `loadReportReplay` fetches and restores image references from external reports for visual playback [packages/visualizer/src/hooks/usePlaygroundExecution.ts:145-166]().

### Prompt Input Component
The `PromptInput` component handles user commands and dynamic parameter forms.

- **Visual Styles**: Implements a "loading" state with a gradient border and a `hue-shift` animation for active processing [packages/visualizer/src/component/prompt-input/index.less:241-271]().
- **Textarea Management**: Uses `main-side-console-input-textarea` with custom scrollbars and `pre-wrap` white-space handling [packages/visualizer/src/component/prompt-input/index.less:203-239]().

Title: UI State to Progress Flow
```mermaid
graph LR
    subgraph "UI State (Code Entity Space)"
        InfoList["InfoListItem[]<br/>(packages/visualizer/src/types.ts)"]
        Loading["loading (boolean)"]
    end
    
    subgraph "Logic (Code Entity Space)"
        ExecuteAction["handleRun<br/>(packages/visualizer/src/hooks/usePlaygroundExecution.ts)"]
        OnDumpUpdate["onDumpUpdate callback<br/>(packages/playground/src/adapters/local-execution.ts)"]
        BuildProgress["buildProgressContent<br/>(packages/visualizer/src/hooks/usePlaygroundExecution.ts)"]
    end

    ExecuteAction --> Loading
    OnDumpUpdate -- "executionDump.tasks" --> BuildProgress
    BuildProgress -- "setInfoList" --> InfoList
```

**Sources:** [packages/visualizer/src/component/universal-playground/index.tsx:113-123](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-213](), [packages/visualizer/src/component/prompt-input/index.less:169-201](), [packages/visualizer/src/component/prompt-input/index.less:241-271]()

---

## Chrome Extension UI and Bridge Mode

The Chrome Extension provides three primary modes: Playground, Recorder, and Bridge Mode [apps/chrome-extension/src/extension/popup/index.tsx:116-121]().

### Browser Extension Playground
The `BrowserExtensionPlayground` uses a `local-execution` adapter to run Midscene directly against the active browser tab [apps/chrome-extension/src/components/playground/index.tsx:97-100]().

- **Tab Tracking**: Recreates the SDK whenever the active tab changes to ensure commands are sent to the correct page [apps/chrome-extension/src/components/playground/index.tsx:79-88]().
- **Context Provider**: Captures screenshots of the active page to provide visual context for the AI and the playground preview [apps/chrome-extension/src/components/playground/index.tsx:122-134]().
- **Agent Initialization**: Uses `ChromeExtensionProxyPage` and `ChromeExtensionProxyPageAgent` to interface with the Chrome Debugging Protocol (CDP) [apps/chrome-extension/src/extension/popup/index.tsx:30-36]().

### Bridge Mode
Bridge Mode allows external automation scripts (running on a desktop) to control the browser through the extension's background service worker.

- **Status Indication**: `updateExtensionBadge` updates the extension icon with a colored dot (`#F59E0B` for listening, `#22C55E` for connected) [apps/chrome-extension/src/scripts/worker.ts:77-96]().
- **Permission Management**: `showConnectionConfirmDialog` prompts the user to allow or decline external connections, with support for "always allow" settings [apps/chrome-extension/src/scripts/worker.ts:195-217]().
- **Visual Feedback**: The Bridge UI provides an animated status bar and a message body to log incoming control signals [apps/chrome-extension/src/extension/bridge/index.less:229-268]().

### Environment Configuration UI
The `EnvConfig` component allows users to configure AI model parameters directly in the UI [packages/visualizer/src/component/env-config/index.tsx:29-42]().

- **Connectivity Test**: Users can verify their API keys and model access via `runChromeConnectivityTest` [apps/chrome-extension/src/extension/popup/index.tsx:56-63]().
- **Persistence**: Configuration is synced from and saved to storage via `useEnvConfig` store [packages/visualizer/src/component/env-config/index.tsx:43-44]().

**Sources:** [apps/chrome-extension/src/extension/popup/index.tsx:116-121](), [apps/chrome-extension/src/components/playground/index.tsx:97-105](), [apps/chrome-extension/src/scripts/worker.ts:77-96](), [packages/visualizer/src/component/env-config/index.tsx:102-154](), [apps/chrome-extension/src/extension/popup/index.tsx:56-63]()

---

## State Management and Configuration

### Global Preferences
The `useGlobalPreference` store (Zustand) manages UI-level settings that persist in `localStorage` [packages/visualizer/src/store/store.tsx:42-57]().

- **Visual Settings**: `backgroundVisible`, `elementsVisible`, and `autoZoom` for the report/playback view [packages/visualizer/src/store/store.tsx:58-62]().
- **Playback**: `playbackSpeed` (0.5x to 2x) and `subtitleEnabled` [packages/visualizer/src/store/store.tsx:66-74]().

### Environment Configuration
The `useEnvConfig` store manages AI-specific settings and service modes [packages/visualizer/src/store/store.tsx:187-200]().

- **Service Modes**: Supports `Server`, `In-Browser`, and `In-Browser-Extension` [packages/visualizer/src/store/store.tsx:183-183]().
- **Execution Options**: Toggles for `deepLocate`, `deepThink`, `screenshotIncluded`, and `domIncluded` [packages/visualizer/src/store/store.tsx:201-210]().

### Zod Schema Runtime Processing
The playground handles Zod schemas for dynamic form generation. Since native Zod functions are often lost during serialization, the visualizer performs manual reconstruction.

- **Type Detection**: `isZodObjectSchema` and `isLocateField` identify if a field requires a specialized UI (like an element picker) [packages/visualizer/src/types.ts:95-103](), [packages/visualizer/src/types.ts:105-130]().
- **Unwrapping**: `unwrapZodType` strips `ZodOptional`, `ZodDefault`, or `ZodNullable` to find the core type [packages/visualizer/src/types.ts:195-219]().

**Sources:** [packages/visualizer/src/store/store.tsx:42-127](), [packages/visualizer/src/store/store.tsx:187-215](), [packages/visualizer/src/types.ts:95-130](), [packages/visualizer/src/types.ts:195-240]()

---

# Page: Platform-Specific Playgrounds

# Platform-Specific Playgrounds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android-playground/src/App.tsx](apps/android-playground/src/App.tsx)
- [apps/computer-playground/package.json](apps/computer-playground/package.json)
- [apps/computer-playground/rsbuild.config.ts](apps/computer-playground/rsbuild.config.ts)
- [apps/computer-playground/src/App.less](apps/computer-playground/src/App.less)
- [apps/computer-playground/src/App.tsx](apps/computer-playground/src/App.tsx)
- [apps/computer-playground/src/env.d.ts](apps/computer-playground/src/env.d.ts)
- [apps/computer-playground/src/favicon.ico](apps/computer-playground/src/favicon.ico)
- [apps/computer-playground/src/index.tsx](apps/computer-playground/src/index.tsx)
- [apps/computer-playground/tsconfig.json](apps/computer-playground/tsconfig.json)
- [apps/playground/src/App.tsx](apps/playground/src/App.tsx)
- [packages/android-playground/src/bin.ts](packages/android-playground/src/bin.ts)
- [packages/android-playground/src/platform.ts](packages/android-playground/src/platform.ts)
- [packages/android-playground/src/scrcpy-server.ts](packages/android-playground/src/scrcpy-server.ts)
- [packages/android-playground/tests/unit/platform-session-manager.test.ts](packages/android-playground/tests/unit/platform-session-manager.test.ts)
- [packages/android-playground/tests/unit/scrcpy-server.test.ts](packages/android-playground/tests/unit/scrcpy-server.test.ts)
- [packages/computer-playground/bin/computer-playground](packages/computer-playground/bin/computer-playground)
- [packages/computer-playground/rslib.config.ts](packages/computer-playground/rslib.config.ts)
- [packages/computer-playground/src/bin.ts](packages/computer-playground/src/bin.ts)
- [packages/computer-playground/tsconfig.json](packages/computer-playground/tsconfig.json)
- [packages/ios/src/bin.ts](packages/ios/src/bin.ts)
- [packages/playground-app/package.json](packages/playground-app/package.json)
- [packages/playground-app/src/PlaygroundApp.tsx](packages/playground-app/src/PlaygroundApp.tsx)
- [packages/playground-app/src/ScrcpyPanel.tsx](packages/playground-app/src/ScrcpyPanel.tsx)
- [packages/playground-app/src/scrcpy-stream.ts](packages/playground-app/src/scrcpy-stream.ts)
- [packages/playground-app/src/session-setup.ts](packages/playground-app/src/session-setup.ts)
- [packages/playground-app/src/useServerStatus.ts](packages/playground-app/src/useServerStatus.ts)
- [packages/playground-app/tests/scrcpy-stream.test.ts](packages/playground-app/tests/scrcpy-stream.test.ts)
- [packages/playground-app/tests/session-state.test.ts](packages/playground-app/tests/session-state.test.ts)
- [packages/playground/src/index.ts](packages/playground/src/index.ts)
- [packages/playground/src/launcher.ts](packages/playground/src/launcher.ts)
- [packages/playground/src/platform.ts](packages/playground/src/platform.ts)
- [packages/playground/tests/unit/launcher.test.ts](packages/playground/tests/unit/launcher.test.ts)
- [packages/visualizer/src/index.tsx](packages/visualizer/src/index.tsx)
- [packages/web-integration/src/bin.ts](packages/web-integration/src/bin.ts)
- [packages/web-integration/src/static/static-page.ts](packages/web-integration/src/static/static-page.ts)
- [packages/web-integration/tests/ai/web/static/static-page.test.ts](packages/web-integration/tests/ai/web/static/static-page.test.ts)
- [packages/web-integration/tests/unit-test/playground-server.test.ts](packages/web-integration/tests/unit-test/playground-server.test.ts)
- [packages/web-integration/tests/unit-test/static-page.test.ts](packages/web-integration/tests/unit-test/static-page.test.ts)
- [scripts/rsbuild-utils.ts](scripts/rsbuild-utils.ts)

</details>



This document covers the interactive playground applications for Android, iOS, HarmonyOS, and Computer platforms that enable zero-code testing and debugging of Midscene automation. These playgrounds provide device mirroring, real-time preview, and visual interaction capabilities for their respective platforms.

For web browser playground and Chrome Extension UI, see [Web Playground and Chrome Extension UI](). For platform-specific automation SDKs without the playground UI, see [Android Device Automation](), [iOS Device Automation](), [HarmonyOS Device Automation](), and [Desktop Computer Automation]().

## Overview and Architecture

Platform-specific playgrounds are standalone applications that combine three layers:

1.  **Frontend Application**: React-based UI built using the `@midscene/playground-app` package [packages/playground-app/src/PlaygroundApp.tsx:1-20]().
2.  **Backend Server**: Node.js server (`PlaygroundServer`) that manages device connections and provides execution APIs via `@midscene/playground` [packages/playground/src/launcher.ts:191-201]().
3.  **Platform Implementation**: Specific logic defined via `definePlaygroundPlatform` that bridges the UI to the underlying device [packages/android-playground/src/platform.ts:10-15]().

### System Component Map
The following diagram bridges the high-level playground concepts to specific code entities and packages.

```mermaid
graph TD
    subgraph "Frontend Apps (@midscene/playground-app)"
        PlaygroundApp["PlaygroundApp (packages/playground-app/src/PlaygroundApp.tsx)"]
        PreviewRenderer["PreviewRenderer (packages/playground-app/src/PreviewRenderer.tsx)"]
        ScrcpyPanel["ScrcpyPanel (packages/playground-app/src/ScrcpyPanel.tsx)"]
        DeviceInteractionLayer["DeviceInteractionLayer (packages/playground-app/src/DeviceInteractionLayer.tsx)"]
    end

    subgraph "Visualizer Components (@midscene/visualizer)"
        UniversalPlayground["UniversalPlayground (packages/visualizer/src/index.tsx:75)"]
        ScreenshotViewer["ScreenshotViewer (packages/visualizer/src/index.tsx:54)"]
        PlaygroundResultView["PlaygroundResultView (packages/visualizer/src/index.tsx:47)"]
        usePlaygroundExecution["usePlaygroundExecution (packages/visualizer/src/hooks/usePlaygroundExecution.ts)"]
    end

    subgraph "Backend Launchers"
        AndroidBin["main (packages/android-playground/src/bin.ts:8)"]
        ComputerBin["main (packages/computer-playground/src/bin.ts:11)"]
        ScrcpyServer["ScrcpyServer (packages/android-playground/src/scrcpy-server.ts:108)"]
        PlaygroundServer["PlaygroundServer (packages/playground/src/server.ts:9)"]
    end

    subgraph "Platform Bridge (@midscene/playground)"
        launchPrepared["launchPreparedPlaygroundPlatform (packages/playground/src/platform-launcher.ts:7)"]
        playgroundForAgent["playgroundForAgent (packages/playground/src/launcher.ts:244)"]
        playgroundForPlatforms["playgroundForPlatforms (packages/playground/src/multi-platform.ts:30)"]
    end

    AndroidBin -- "initializes" --> ScrcpyServer
    AndroidBin -- "launches" --> launchPrepared
    ComputerBin -- "launches" --> launchPrepared
    launchPrepared -- "starts" --> PlaygroundServer

    PlaygroundApp -- "renders" --> PreviewRenderer
    PreviewRenderer -- "uses" --> DeviceInteractionLayer
    PreviewRenderer -- "uses" --> ScreenshotViewer
    PlaygroundApp -- "uses" --> UniversalPlayground
    UniversalPlayground -- "logic" --> usePlaygroundExecution
```
Sources: [packages/android-playground/src/bin.ts:8-35](), [packages/computer-playground/src/bin.ts:11-38](), [packages/playground/src/launcher.ts:191-245](), [packages/playground/src/platform-launcher.ts:7-20](), [packages/playground-app/src/PreviewRenderer.tsx:62-100](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-230](), [packages/visualizer/src/index.tsx:47](), [packages/visualizer/src/index.tsx:54](), [packages/visualizer/src/index.tsx:75]()

## Android Playground

The Android Playground integrates ADB and Scrcpy for high-performance mirroring.

*   **Scrcpy Server**: It initializes a `ScrcpyServer` class that manages the `AdbServerClient` and Socket.IO server [packages/android-playground/src/scrcpy-server.ts:108-149](). It handles ADB server lifecycle and device polling [packages/android-playground/src/scrcpy-server.ts:114-116]().
*   **Device Discovery**: Uses `getDevicesList` to fetch connected serials and models from the ADB client [packages/android-playground/src/scrcpy-server.ts:171-214](). It can also consume updates from an external `deviceListSource` [packages/android-playground/src/scrcpy-server.ts:117-118]().
*   **Video Streaming**: Uses Socket.IO to emit `devices-list` and stream raw video packets to the frontend [packages/android-playground/src/scrcpy-server.ts:216-247](). It enables frame metadata for the scrcpy web preview stream by setting `sendFrameMeta: true` [packages/android-playground/src/scrcpy-server.ts:94-104]().
*   **Connection Security**: Validates origins via `isAllowedOrigin` and `isPrivateIP` to ensure only local or private network connections can access the mirroring server [packages/android-playground/src/scrcpy-server.ts:32-76]().

Sources: [packages/android-playground/src/scrcpy-server.ts:32-247](), [packages/android-playground/src/bin.ts:12-16]()

## iOS Playground

The iOS Playground relies on WebDriverAgent (WDA) for interaction and MJPEG/Screenshot for preview.

*   **Automation Bridge**: Integrated via the `@midscene/ios` package [packages/ios-playground/package.json:25](). It uses the `WebDriverAgent` protocol to send commands to the device.
*   **Launcher**: The `midscene-ios-playground` binary launches the server using `launchPreparedPlaygroundPlatform` [packages/ios-playground/package.json:15-20]().
*   **Protocol Support**: Relies on `@midscene/webdriver` for low-level communication with WDA [packages/webdriver/package.json:9]().

Sources: [packages/ios-playground/package.json:1-33](), [packages/ios/package.json:1-66](), [packages/webdriver/package.json:1-40]()

## HarmonyOS Playground

The HarmonyOS Playground provides automation for HarmonyOS NEXT devices.

*   **Platform Bridge**: Integrated via the `@midscene/harmony` package [packages/harmony-playground/package.json:24]().
*   **Binary Entry**: The `midscene-harmony-playground` binary starts the playground server [packages/harmony-playground/package.json:15-20]().
*   **Automation Logic**: Uses the core Midscene agent to execute tasks on HarmonyOS devices via HDC (HarmonyOS Device Connector) [packages/harmony/package.json:9-16]().

Sources: [packages/harmony-playground/package.json:1-33](), [packages/harmony/package.json:1-62]()

## Computer Playground

The Computer Playground automates the host machine's desktop and provides a dedicated window for interaction.

*   **Display Management**: Upon startup, it lists available displays and identifies the primary monitor using `ComputerDevice.listDisplays()` [packages/computer-playground/src/bin.ts:14-22]().
*   **Standalone Window Mode**: Uses Puppeteer to launch a browser in "app mode" (`--app=url`), creating a focused, borderless experience for the playground [packages/computer-playground/src/bin.ts:41-77]().
*   **Window Control**: Initializes a `BrowserWindowController` using a CDP session (`Browser.getWindowForTarget`) to manage the playground's own window state [packages/computer-playground/src/bin.ts:81-94]().
*   **Coordinate Calibration**: Calculates window dimensions based on the host's screen size using `ComputerDevice.size()` to ensure the UI fits comfortably [packages/computer-playground/src/bin.ts:46-57]().

Sources: [packages/computer-playground/src/bin.ts:11-108]()

## UI Components and Features

### Playground Execution Hook
The `usePlaygroundExecution` hook manages the state and lifecycle of running AI actions from the UI [packages/visualizer/src/hooks/usePlaygroundExecution.ts:199-213]().

*   **Environment Configuration**: It consumes global preferences like `deepLocate`, `deepThink`, and `screenshotIncluded` to pass to the execution engine [packages/visualizer/src/hooks/usePlaygroundExecution.ts:215-226]().
*   **Action Space**: Dynamically renders available actions (e.g., `aiAct`, `aiTap`) based on the `actionSpace` provided by the connected platform [packages/visualizer/src/hooks/usePlaygroundExecution.ts:203]().
*   **Replay Loading**: Automatically fetches and restores execution dumps for visual playback after a task completes [packages/visualizer/src/hooks/usePlaygroundExecution.ts:145-166]().

### Interaction Mapping Lifecycle
The interaction flow bridges user input on the frontend to the backend agent execution.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Front as "PreviewRenderer (packages/playground-app/src/PreviewRenderer.tsx)"
    participant InterLayer as "DeviceInteractionLayer (packages/playground-app/src/DeviceInteractionLayer.tsx)"
    participant SDK as "PlaygroundSDK (packages/playground/src/sdk/index.ts)"
    participant Agent as "Agent (@midscene/core)"

    User->>Front: Click/Type in Mirror
    Front->>InterLayer: Project Coords [packages/playground-app/src/PreviewRenderer.tsx:97-100]
    InterLayer->>SDK: interact() [packages/playground-app/src/DeviceInteractionLayer.tsx:40]
    SDK->>Agent: executeAction() [packages/playground/src/types.ts:125-131]
    Agent-->>SDK: Task Result + ExecutionDump
    SDK-->>Front: Update Preview & ResultView
```
Sources: [packages/playground-app/src/PreviewRenderer.tsx:126-133](), [packages/playground-app/src/DeviceInteractionLayer.tsx:21-45](), [packages/visualizer/src/hooks/usePlaygroundExecution.ts:229-235]()

### Visual Update Mechanisms

| Mechanism | Description | Platform Primary |
| :--- | :--- | :--- |
| **Scrcpy Stream** | H.264 video via Socket.IO + WebCodecs | Android [packages/android-playground/src/scrcpy-server.ts:125-137]() |
| **MJPEG / Screenshot** | Multipart HTTP live stream or rapid screenshots | iOS, Computer [packages/playground/src/platform.ts:22-23]() |
| **Device Interaction** | Manual Tap/Swipe/Input mapped to device pixels | All Mobile/PC [packages/playground-app/src/PreviewRenderer.tsx:108-124]() |
| **Config Selector** | Toggle deepThink, deepLocate, and device-specific strategies | All [packages/visualizer/src/component/config-selector/index.tsx:35-86]() |

Sources: [packages/visualizer/src/utils/device-capabilities.ts:11-25](), [packages/playground-app/src/PreviewRenderer.tsx:135-182](), [packages/visualizer/src/store/store.tsx:189-210]()

## Package Summary

| Package | Purpose | Binary |
| :--- | :--- | :--- |
| `@midscene/android-playground` | Android mirroring and interaction | `midscene-android-playground` [packages/android-playground/src/bin.ts:25]() |
| `@midscene/ios-playground` | iOS playground server | `midscene-ios-playground` [packages/ios-playground/package.json:15]() |
| `@midscene/harmony-playground` | HarmonyOS playground server | `midscene-harmony-playground` [packages/harmony-playground/package.json:15]() |
| `@midscene/computer-playground` | Desktop automation playground | `midscene-computer-playground` [packages/computer-playground/src/bin.ts:36]() |
| `@midscene/playground` | Shared backend server and platform launcher | N/A [packages/playground/src/launcher.ts:5]() |
| `@midscene/playground-app` | Shared React components for device mirroring | N/A [packages/playground-app/src/index.ts:1]() |

Sources: [packages/android-playground/src/bin.ts:1-37](), [packages/ios-playground/package.json:1-33](), [packages/harmony-playground/package.json:1-33](), [packages/computer-playground/src/bin.ts:1-108](), [packages/playground/src/launcher.ts:1-254](), [packages/playground-app/src/PreviewRenderer.tsx:1-20]()

---

# Page: Midscene Studio Electron Application

# Midscene Studio Electron Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/studio/scripts/startup-smoke-ai.mjs](apps/studio/scripts/startup-smoke-ai.mjs)
- [apps/studio/src/main/index.ts](apps/studio/src/main/index.ts)
- [apps/studio/src/main/playground/bootstrap-request.ts](apps/studio/src/main/playground/bootstrap-request.ts)
- [apps/studio/src/main/playground/multi-platform-runtime.ts](apps/studio/src/main/playground/multi-platform-runtime.ts)
- [apps/studio/src/main/shell-env.ts](apps/studio/src/main/shell-env.ts)
- [apps/studio/src/main/single-instance.ts](apps/studio/src/main/single-instance.ts)
- [apps/studio/src/main/window-reveal.ts](apps/studio/src/main/window-reveal.ts)
- [apps/studio/src/preload/index.ts](apps/studio/src/preload/index.ts)
- [apps/studio/src/renderer/components/MainContent/index.tsx](apps/studio/src/renderer/components/MainContent/index.tsx)
- [apps/studio/src/shared/electron-contract.ts](apps/studio/src/shared/electron-contract.ts)
- [apps/studio/tests/android-runtime.test.ts](apps/studio/tests/android-runtime.test.ts)
- [apps/studio/tests/device-discovery-service.test.ts](apps/studio/tests/device-discovery-service.test.ts)
- [apps/studio/tests/electron-contract.test.ts](apps/studio/tests/electron-contract.test.ts)
- [apps/studio/tests/playground-bootstrap-request.test.ts](apps/studio/tests/playground-bootstrap-request.test.ts)
- [apps/studio/tests/preload-bridge.test.ts](apps/studio/tests/preload-bridge.test.ts)
- [apps/studio/tests/single-instance.test.ts](apps/studio/tests/single-instance.test.ts)
- [apps/studio/tests/window-reveal.test.ts](apps/studio/tests/window-reveal.test.ts)
- [packages/harmony/src/platform.ts](packages/harmony/src/platform.ts)
- [packages/harmony/tests/unit-test/platform.test.ts](packages/harmony/tests/unit-test/platform.test.ts)
- [packages/playground-app/src/DeviceInteractionLayer.tsx](packages/playground-app/src/DeviceInteractionLayer.tsx)
- [packages/playground-app/src/PlaygroundPreview.tsx](packages/playground-app/src/PlaygroundPreview.tsx)
- [packages/playground-app/src/PreviewRenderer.tsx](packages/playground-app/src/PreviewRenderer.tsx)
- [packages/playground-app/src/index.ts](packages/playground-app/src/index.ts)
- [packages/playground-app/tests/device-interaction-layer.test.ts](packages/playground-app/tests/device-interaction-layer.test.ts)
- [packages/playground-app/tests/preview-renderer-manual-input.test.ts](packages/playground-app/tests/preview-renderer-manual-input.test.ts)
- [packages/playground/tests/unit/server-interact.test.ts](packages/playground/tests/unit/server-interact.test.ts)
- [packages/visualizer/src/component/screenshot-viewer/index.tsx](packages/visualizer/src/component/screenshot-viewer/index.tsx)

</details>



Midscene Studio is a multi-platform desktop application built with Electron that unifies the playground experience for all supported environments (Web, Android, iOS, HarmonyOS, and Desktop Computer) into a single native interface. It serves as a developer tool for interactive testing, debugging, and AI-driven UI automation discovery.

## Overview and Purpose

The Studio application acts as an orchestration layer that integrates various Midscene packages to provide:
*   **Multi-Platform Device Discovery**: Automatic detection of connected Android, iOS, and HarmonyOS devices using native toolchains (ADB, HDC, WDA) [apps/studio/src/main/playground/device-discovery.ts:62-63]().
*   **Unified Playground**: A single interface to execute natural language commands across different platforms, managed via the `PlaygroundSDK` [packages/playground-app/src/PreviewRenderer.tsx:43-44]().
*   **Integrated Runtime**: A bundled environment that manages the lifecycle of platform-specific agents and playground servers [apps/studio/package.json:18-31]().
*   **AI Recording & Code Gen**: Integrated tools to record user interactions and generate executable YAML, Playwright, or Markdown scripts using AI [apps/studio/src/main/recorder/codegen.ts:49-52]().

Sources: [apps/studio/src/main/playground/device-discovery.ts:62-63](), [packages/playground-app/src/PreviewRenderer.tsx:43-44](), [apps/studio/package.json:18-31](), [apps/studio/src/main/recorder/codegen.ts:49-52]()

## Architecture and IPC

Midscene Studio follows the standard Electron architecture, separating the Main process (Node.js environment), the Renderer process (React UI), and a Preload script for secure Inter-Process Communication (IPC).

### System Component Relationship

The following diagram illustrates how the Studio application bridges natural language intent to specific code entities across the monorepo.

**Studio Code Entity Mapping**
```mermaid
graph TD
    subgraph "Renderer Process (React UI)"
        A["MainContent (apps/studio/src/renderer/components/MainContent/index.tsx)"] -- "uses" --> B["useStudioPlayground"]
        B -- "wraps" --> C["PlaygroundPreview (packages/playground-app/src/PlaygroundPreview.tsx)"]
        C -- "PlaygroundSDK" --> D["PreviewRenderer (packages/playground-app/src/PreviewRenderer.tsx)"]
        L["StudioModePanel"] -- "IPC_CHANNELS" --> M["generateRecorderCode"]
    end

    subgraph "Preload Layer (apps/studio/src/preload/index.ts)"
        E["studioRuntimeApi"]
        F["electronShellApi"]
    end

    subgraph "Main Process (apps/studio/src/main/index.ts)"
        G["index.ts"] -- "orchestrates" --> H["PlaygroundRuntimeService (multi-platform-runtime.ts)"]
        G -- "discovery" --> I["DeviceDiscoveryService (device-discovery.ts)"]
        N["recorder/codegen.ts"] -- "AI Logic" --> O["generateRecorderCodeInMain"]
    end

    D -- "IPC_CHANNELS.getPlaygroundBootstrap" --> E[studioRuntimeApi]
    M -- "IPC_CHANNELS.generateRecorderCode" --> E[studioRuntimeApi]
    E -- "ipcRenderer.invoke" --> G[index.ts]
    I -- "scans" --> K["ADB / HDC / Displays / WDA"]
```
Sources: [apps/studio/src/main/index.ts:31-65](), [apps/studio/src/main/playground/device-discovery.ts:43-45](), [apps/studio/src/main/index.ts:74-78](), [apps/studio/src/main/recorder/codegen.ts:49-52](), [apps/studio/src/renderer/components/MainContent/index.tsx:1-4](), [packages/playground-app/src/PlaygroundPreview.tsx:1-2](), [packages/playground-app/src/PreviewRenderer.tsx:1-4]()

## Multi-Platform Runtime & Device Discovery

The Studio application implements a unified discovery mechanism and a specialized interaction layer for real-time device control.

### Device Discovery Service
The `DeviceDiscoveryService` polls for devices across all supported platforms. It uses a multi-platform runtime service to load platform-specific modules dynamically [apps/studio/src/main/playground/multi-platform-runtime.ts:181-196](). The `IPC_CHANNELS.discoverDevices` channel facilitates this communication between processes [apps/studio/src/shared/electron-contract.ts:36-36]().

| Platform | Discovery Tool / Protocol | Discovery Implementation |
| :--- | :--- | :--- |
| **Android** | ADB (Android Debug Bridge) | `loadAndroidPlaygroundModule` [apps/studio/src/main/playground/multi-platform-runtime.ts:134-142]() |
| **iOS** | WebDriverAgent (WDA) | `loadIosPlaygroundModule` [apps/studio/src/main/playground/multi-platform-runtime.ts:157-162]() |
| **HarmonyOS** | HDC (Harmony Device Connector) | `loadHarmonyPlaygroundModule` [apps/studio/src/main/playground/multi-platform-runtime.ts:150-155]() |
| **Computer** | Display Enumeration | `loadComputerPlaygroundModule` [apps/studio/src/main/playground/multi-platform-runtime.ts:144-148]() |
| **Web** | Puppeteer | `loadWebPlaygroundModule` [apps/studio/src/main/playground/multi-platform-runtime.ts:164-179]() |

Sources: [apps/studio/src/main/playground/multi-platform-runtime.ts:134-196](), [apps/studio/src/shared/electron-contract.ts:30-40]()

### Interactive Preview Layer
The Studio leverages `PreviewRenderer` [packages/playground-app/src/PreviewRenderer.tsx:62-74]() to provide a real-time view of the controlled device. It dynamically switches between high-performance video streaming (e.g., Scrcpy for Android) and screenshot polling based on platform capabilities. The `DeviceInteractionLayer` [packages/playground-app/src/DeviceInteractionLayer.tsx:1-3]() handles user input (tap, drag, keyboard) and translates it into `PlaygroundSDK` interactions [packages/playground-app/src/PreviewRenderer.tsx:126-133]().

**Preview and Interaction Flow**
```mermaid
graph TD
    subgraph "Renderer Process (React UI)"
        A[("PreviewRenderer (packages/playground-app/src/PreviewRenderer.tsx)")] --> B{{"runtimeInfo (PlaygroundRuntimeInfo)"}}
        B -- "resolves connection info" --> C[("resolvePreviewConnectionInfo")]
        C --> D{"Has Scrcpy (Android)?"}
        D -- "Yes" --> E[("ScrcpyPanel (packages/playground-app/src/ScrcpyPanel.tsx)")]
        D -- "No" --> F[("ScreenshotViewer (packages/visualizer/src/component/screenshot-viewer/index.tsx)")]

        E -- "WebCodecsVideoDecoder" --> G[("Canvas Display")]
        F -- "Polling getScreenshot()" --> H[("Image Display")]

        I[("DeviceInteractionLayer (packages/playground-app/src/DeviceInteractionLayer.tsx)")] -- "User Input (Tap, Drag, Keyboard)" --> J[("enqueueManualControl")]
        J -- "Calls playgroundSDK.interact()" --> K[("/interact API endpoint")]
    end

    subgraph "Main Process / Playground Server"
        K --> L[("PlaygroundServer (packages/playground/src/server.ts)")]
        L -- "Executes device actions" --> M[("Platform-specific Device (e.g., AndroidDevice, Page)")]
    end
```
Sources: [packages/playground-app/src/PreviewRenderer.tsx:76-89](), [packages/playground-app/src/PreviewRenderer.tsx:126-133](), [packages/playground-app/src/PreviewRenderer.tsx:62-74](), [packages/playground-app/src/DeviceInteractionLayer.tsx:1-3](), [packages/visualizer/src/component/screenshot-viewer/index.tsx:1-4](), [packages/playground/src/server.ts:1-13]()

## Shell Environment & Model Configuration

### Shell Hydration
Because macOS GUI launches (Finder, Dock) skip the user's login shell, Midscene Studio includes a hydration mechanism. `configureStudioShellEnvHydration` [apps/studio/src/main/index.ts:74-79]() sets up the hydrator to pull environment variables like `ANDROID_HOME` and `PATH` from the user's login shell into the Electron process. This ensures that platform modules can find their required binaries [apps/studio/src/main/playground/multi-platform-runtime.ts:140-140]().

### Main Process Management
The main process handles application lifecycle events, including single-instance locking [apps/studio/src/main/index.ts:67-67](), performance monitoring [apps/studio/src/main/index.ts:40-40](), and automated updates via `studioUpdater` [apps/studio/src/main/index.ts:60-60](). It also manages window reveal logic to ensure the window is shown only after the renderer is ready or a timeout occurs [apps/studio/src/main/window-reveal.ts:21-69](). The `registerWindowRevealHandlers` function [apps/studio/src/main/window-reveal.ts:21-69]() ensures the main window is shown reliably, even if `ready-to-show` events are missed, by falling back to `did-finish-load`, `did-fail-load`, or a timeout [apps/studio/tests/window-reveal.test.ts:36-94]().

Sources: [apps/studio/src/main/index.ts:67-79](), [apps/studio/src/main/window-reveal.ts:21-69](), [apps/studio/src/main/playground/multi-platform-runtime.ts:140-140](), [apps/studio/tests/window-reveal.test.ts:36-94]()

## Build and Packaging

Midscene Studio uses a specialized packaging script `package-electron.mjs` to handle multi-platform builds, ASAR optimization, and notarization.

**Packaging and Release Flow**
```mermaid
graph TD
    A["package-electron.mjs"] -- "orchestrates" --> B["buildPackagerOptions"]
    B -- "configures" --> C["@electron/packager"]
    A -- "post-build" --> D["notarize (macOS)"]
    A -- "post-build" --> E["writeAppUpdateYmlIntoResources"]
    A -- "cleanup" --> F["pruneSourceMapFiles / slimStageNodeModules"]
```
Sources: [apps/studio/scripts/package-electron.mjs:1-12](), [apps/studio/scripts/package-electron.mjs:71-74](), [apps/studio/tests/package-electron.test.mjs:5-51]()

*   **ASAR Unpacking**: Native modules like `sharp`, `libnut`, and platform-specific binaries (e.g., Android/Computer bin folders) are explicitly unpacked from the ASAR archive to ensure they can be executed by the OS [apps/studio/scripts/package-electron.mjs:62-74]().
*   **Static Asset Sync**: The build process includes a `sync-static-assets.mjs` step to ensure icons and fonts are available to the packaged application [apps/studio/package.json:7-12]().
*   **CI Validation**: A dedicated GitHub Action validates the packaging process across Linux, Windows, and macOS, including Apple code signing and notarization [ .github/workflows/studio-package-validation.yml:13-41]().

Sources: [apps/studio/scripts/package-electron.mjs:62-74](), [apps/studio/package.json:7-12](), [.github/workflows/studio-package-validation.yml:13-112]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)

</details>





This section documents advanced features, extension points, and specialized capabilities in Midscene designed for power users and contributors. These topics go beyond basic automation workflows and cover customization, debugging, performance optimization, and low-level control mechanisms.

**Scope**: This page focuses on advanced runtime features, extension APIs, and internal mechanisms. For information about:
- Basic Agent methods and interaction patterns, see [Core Agent API Methods](#6.1)
- Platform-specific implementation details, see [Platform Integrations](#5)
- Testing infrastructure and evaluation, see [Testing Infrastructure and Quality Assurance](#10.2)
- Build and development setup, see [Development Infrastructure](#10)

---

## Custom Actions and Extensibility

Midscene's action space is fully extensible. You can define custom actions that integrate seamlessly with AI planning and task execution, allowing platform-specific or domain-specific automation capabilities.

### The `defineAction` Pattern

Custom actions are defined using the `defineAction` utility, which produces a `DeviceAction` object. Each action specifies its name, a description for the AI, a parameter schema (using Zod), and the execution logic in the `call` function. [packages/core/src/types.ts:281-286]()

The `Agent` class aggregates these actions into a `fullActionSpace`. [packages/core/src/agent/agent.ts:232]() During execution, the `TaskBuilder` identifies required actions by matching the AI's `PlanningAction` type against the registered `DeviceAction` names. [packages/core/src/agent/tasks.ts:148-154](), [packages/core/src/agent/task-builder.ts:222]()

### Custom Action Integration Flow

Title: Action Space and Planning Integration
```mermaid
graph TB
    subgraph "Code Entity Space"
        Interface["AbstractInterface<br/>actionSpace()"]
        DefineAction["defineAction()<br/>(packages/core/src/device/index.ts)"]
        CustomAction["DeviceAction<br/>name, paramSchema, call"]
        FullSpace["fullActionSpace[]<br/>(packages/core/src/agent/agent.ts)"]
        TaskExecutor["TaskExecutor<br/>(packages/core/src/agent/tasks.ts)"]
        TaskBuilder["TaskBuilder<br/>(packages/core/src/agent/task-builder.ts)"]
    end

    subgraph "Natural Language Space"
        AIModel["AI Model<br/>Selects action by name"]
        PlanningAction["PlanningAction<br/>(packages/core/src/types.ts)"]
    end

    Interface --> CustomAction
    DefineAction --> CustomAction

    CustomAction --> FullSpace
    FullSpace --> TaskExecutor

    TaskExecutor -.-> AIModel
    AIModel --> PlanningAction

    PlanningAction --> TaskBuilder
    TaskBuilder --> CustomAction
```

Sources: [packages/core/src/agent/agent.ts:232](), [packages/core/src/agent/tasks.ts:148-154](), [packages/core/src/agent/task-builder.ts:222](), [packages/core/src/types.ts:281-286]()

For details, see [Custom Actions and Extensibility](#9.1).

---

## Conversation History and Error Recovery

Midscene manages complex, multi-step tasks through a persistent `ConversationHistory` and automated replanning loops.

### ConversationHistory and Replanning

The `ConversationHistory` class maintains the state of the interaction, including previous messages, memories, and pending feedback for the next planning round. [packages/core/src/ai-model/conversation-history.ts:8-15]() It also tracks `subGoals` and `historicalLogs` to maintain context across turns. [packages/core/src/ai-model/conversation-history.ts:10-12]() The `TaskExecutor` uses feedback mechanisms to aggregate execution results into a format the model can use for the next step, often truncated via `truncatePlanningFeedback` to fit context windows. [packages/core/src/agent/tasks.ts:87-94]()

When the `TaskExecutor` runs an AI-driven action, it monitors for failures. If a task fails or the goal isn't met, the replanning cycle allows the model to adjust its strategy. The `replanningCycleLimit` determines how many times the agent will attempt to re-plan. [packages/core/src/agent/agent.ts:251-257](), [packages/core/src/agent/tasks.ts:114]()

**Replanning Cycle Limits**:
- The `replanningCycleLimit` can be configured via the `AgentOpt` constructor option. [packages/core/src/agent/agent.ts:251-252]()
- The default value is resolved from environment variables (`MIDSCENE_REPLANNING_CYCLE_LIMIT`) or model-specific defaults. [packages/core/src/agent/agent.ts:251-257](), [packages/core/src/agent/tasks.ts:79]()

Sources: [packages/core/src/agent/tasks.ts:87-94](), [packages/core/src/agent/agent.ts:251-257](), [packages/core/src/ai-model/conversation-history.ts:8-21]()

For details, see [Conversation History and Error Recovery](#9.2).

---

## Context Freezing and Page State Management

Context freezing ensures that multiple AI operations are performed against a consistent snapshot of the UI, preventing issues caused by dynamic page changes during a sequence of commands.

### freeze/unfreeze API

The `Agent` class allows developers to manually control context capture via `frozenUIContext`. [packages/core/src/agent/agent.ts:212]() When context is frozen (indicated by `_isFrozen` in `UIContext`), the agent bypasses new screenshot/metadata retrieval and uses the stored `UIContext` for all subsequent operations until unfrozen. [packages/core/src/types.ts:146-179]()

Sources: [packages/core/src/agent/agent.ts:212](), [packages/core/src/types.ts:146-179]()

For details, see [Context Freezing and Page State Management](#9.3).

---

## Observability and Debugging

Midscene provides detailed telemetry for AI interactions and execution performance.

### AI Call Profiling and Observability

The system tracks token usage and timing for every AI request via the `AIUsageInfo` structure. [packages/core/src/types.ts:36-58]()
- `prompt_tokens`, `completion_tokens`: Token consumption breakdown. [packages/core/src/types.ts:37-38]()
- `intent`: Semantic intent of the model call, such as `default`, `planning`, or `insight`. [packages/core/src/types.ts:49-51]()
- `reasoning_content`: Captured for models supporting internal thought processes. [packages/core/src/types.ts:220]()

The `MetricsCollector` aggregates these snapshots to provide instance-level metrics like `totalTokens` and `byIntent` breakdowns. [packages/core/src/agent/metrics.ts:59-95]()

### Logging and Wrappers

Midscene supports `createOpenAIClient` within the model configuration to wrap the OpenAI client instance for integrating tools like LangSmith or Langfuse. [packages/core/src/ai-model/service-caller/index.ts:178]() Debugging can be enabled via environment variables such as `MIDSCENE_LANGSMITH_DEBUG` or `MIDSCENE_LANGFUSE_DEBUG`. [packages/shared/src/env/types.ts:19-20]() The internal `debug` and `warn` loggers are initialized using `getDebug`. [packages/core/src/agent/agent.ts:114-115]()

Sources: [packages/core/src/types.ts:36-58](), [packages/core/src/agent/metrics.ts:59-95](), [packages/core/src/agent/agent.ts:114-115](), [packages/core/src/ai-model/service-caller/index.ts:178](), [packages/shared/src/env/types.ts:19-20]()

For details, see [Observability and Debugging](#9.4).

---

## Browser-Specific Features

For web environments, Midscene provides specialized handling for browser-native events and interactions.

### File Chooser Management

The `withFileChooser` utility allows the agent to handle file upload dialogs by intercepting file chooser events on the `AbstractInterface`. [packages/core/src/agent/tasks.ts:98]() Users can specify files via the `fileChooserAccept` option in `AiActOptions`. [packages/core/src/agent/agent.ts:119]()

### Interface Capabilities
The `AbstractInterface` provides methods specifically for browser-based agents, such as `registerFileChooserListener` and `evaluateJavaScript`. [packages/core/src/device/index.ts:199-210]() Implementation checks like `assertModelFamilyForNonWebContext` ensure models are correctly configured for different platform types. [packages/core/src/agent/agent.ts:243-249]()

Sources: [packages/core/src/agent/tasks.ts:98](), [packages/core/src/agent/agent.ts:119](), [packages/core/src/device/index.ts:199-210](), [packages/core/src/agent/agent.ts:243-249]()

For details, see [Browser-Specific Features](#9.5).

---

## Coordinate Systems and Transformations

Midscene operates across multiple coordinate spaces: the physical screen, logical pixels (CSS), and the shrunk screenshot space used for AI processing to optimize token usage.

### Transformation Pipeline

The `UIContext` stores the `shrunkShotToLogicalRatio`, which is calculated based on the device pixel ratio (DPR) and the `screenshotShrinkFactor`. [packages/core/src/types.ts:162-178]() This ratio is critical for mapping coordinates from a processed screenshot back to logical coordinates for device interaction. [packages/core/src/types.ts:175-177]()

Title: Coordinate Transformation Pipeline
```mermaid
graph LR
    subgraph "Model Space"
        Bbox["bbox: [x1, y1, x2, y2]<br/>(packages/core/src/types.ts)"]
    end

    subgraph "Core Transformation"
        Shrunk["Shrunk Screenshot Space"]
        Ratio["shrunkShotToLogicalRatio<br/>(packages/core/src/types.ts)"]
    end

    subgraph "Execution Space"
        Logical["Logical Coordinates"]
        Action["DeviceAction.call<br/>(packages/core/src/agent/tasks.ts)"]
    end

    Bbox --> Shrunk
    Shrunk -->|"divide by Ratio"| Logical
    Logical --> Action
```

Sources: [packages/core/src/types.ts:162-178](), [packages/core/src/agent/tasks.ts:148-154]()

For details, see [Coordinate Systems and Transformations](#9.6).

---

# Page: Custom Actions and Extensibility

# Custom Actions and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/skills.mdx](apps/site/docs/en/skills.mdx)
- [apps/site/docs/zh/skills.mdx](apps/site/docs/zh/skills.mdx)
- [packages/core/src/agent/file-chooser.ts](packages/core/src/agent/file-chooser.ts)
- [packages/core/tests/unit-test/agent-context-option.test.ts](packages/core/tests/unit-test/agent-context-option.test.ts)
- [packages/core/tests/unit-test/ai-act-file-upload-tap.test.ts](packages/core/tests/unit-test/ai-act-file-upload-tap.test.ts)
- [packages/shared/src/agent-tools/tool-generator.ts](packages/shared/src/agent-tools/tool-generator.ts)
- [packages/shared/src/agent-tools/types.ts](packages/shared/src/agent-tools/types.ts)
- [packages/shared/tests/unit-test/cli-report-session.test.ts](packages/shared/tests/unit-test/cli-report-session.test.ts)
- [packages/shared/tests/unit-test/tool-generator.test.ts](packages/shared/tests/unit-test/tool-generator.test.ts)
- [packages/web-integration/src/agent-init-args.ts](packages/web-integration/src/agent-init-args.ts)
- [packages/web-integration/src/agent-tools-cdp.ts](packages/web-integration/src/agent-tools-cdp.ts)
- [packages/web-integration/src/agent-tools-puppeteer.ts](packages/web-integration/src/agent-tools-puppeteer.ts)
- [packages/web-integration/tests/ai/fixtures/ai-act-file-upload.html](packages/web-integration/tests/ai/fixtures/ai-act-file-upload.html)
- [packages/web-integration/tests/unit-test/agent-init-args.test.ts](packages/web-integration/tests/unit-test/agent-init-args.test.ts)
- [packages/web-integration/tests/unit-test/agent-tools-puppeteer.test.ts](packages/web-integration/tests/unit-test/agent-tools-puppeteer.test.ts)
- [packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts](packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts)

</details>



This document explains how to extend Midscene's automation capabilities by defining custom actions and implementing new device interfaces. Custom actions allow you to add platform-specific operations or domain-specific automation primitives beyond the built-in action set, enabling Midscene to control any interface from web applications to specialized hardware devices.

---

## Action Space Architecture

Every Midscene device interface (web, Android, iOS, HarmonyOS, computer) implements an **action space** — a collection of executable actions that the AI planning system can invoke. The action space is composed of three layers:

1.  **Default cross-platform actions**: Common operations like `Tap`, `Input`, `Scroll`, `KeyboardPress`.
2.  **Platform-specific actions**: Platform-unique capabilities like `RunAdbShell` (Android) or native WDA requests (iOS) [apps/site/docs/zh/integrate-with-any-interface.mdx:20-23]().
3.  **Custom actions**: User-defined extensions passed through device constructor options or interface implementations [apps/site/docs/zh/integrate-with-any-interface.mdx:129-141]().

### Action Space Data Flow

The `AbstractInterface` defines the contract for all platform implementations [apps/site/docs/zh/integrate-with-any-interface.mdx:281-285](). The `actionSpace()` method aggregates built-in and custom actions into a single array of `DeviceAction` objects [apps/site/docs/zh/integrate-with-any-interface.mdx:115-142](). This allows the AI model to understand the capabilities of the specific interface it is controlling.

Title: Action Space Composition and Execution
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserIntent["User Intent: 'Click the login button'"]
        AIPlanner["TaskBuilder / AI Planning"]
    end

    subgraph "CodeEntitySpace"
        AbstractInterface["AbstractInterface [apps/site/docs/zh/integrate-with-any-interface.mdx:80]"]
        DeviceAction["DeviceAction [apps/site/docs/zh/integrate-with-any-interface.mdx:61]"]
        
        subgraph "ActionImplementation"
            defineAction["defineAction [apps/site/docs/zh/integrate-with-any-interface.mdx:65]"]
            defineActionTap["defineActionTap [apps/site/docs/zh/integrate-with-any-interface.mdx:66]"]
            defineActionInput["defineActionInput [apps/site/docs/zh/integrate-with-any-interface.mdx:67]"]
        end

        Agent["Agent [apps/site/docs/zh/integrate-with-any-interface.mdx:183]"]
    end

    UserIntent --> AIPlanner
    AIPlanner -- "resolves to" --> DeviceAction
    
    Agent -- "delegates to" --> AbstractInterface
    
    AbstractInterface -- "actionSpace() [apps/site/docs/zh/integrate-with-any-interface.mdx:115]" --> DeviceAction
    defineActionTap -- "populates" --> DeviceAction
    defineActionInput -- "populates" --> DeviceAction
    defineAction -- "extends" --> DeviceAction
```

Sources:
- `AbstractInterface` usage: [apps/site/docs/zh/integrate-with-any-interface.mdx:80-82]()
- `actionSpace` method: [apps/site/docs/zh/integrate-with-any-interface.mdx:115-115]()
- `DeviceAction` type: [apps/site/docs/zh/integrate-with-any-interface.mdx:61-61]()
- `defineAction` import: [apps/site/docs/zh/integrate-with-any-interface.mdx:65-65]()

---

## The defineAction Pattern

The `defineAction` function is the core abstraction for creating actions. It provides type-safe action definitions with automatic schema validation and type inference.

**Key Configuration Fields**

| Field | Required | Description |
| :--- | :--- | :--- |
| `name` | Yes | Action name exposed to AI (e.g., "Tap", "Input") [apps/site/docs/zh/integrate-with-any-interface.mdx:131-131]() |
| `description` | Yes | Natural language description for AI prompt generation [apps/site/docs/zh/integrate-with-any-interface.mdx:132-132]() |
| `paramSchema` | Yes | Zod schema for parameter validation and prompt generation [apps/site/docs/zh/integrate-with-any-interface.mdx:133-136]() |
| `call` | Yes | Implementation function invoked when action executes [apps/site/docs/zh/integrate-with-any-interface.mdx:137-139]() |

Sources:
- `defineAction` example: [apps/site/docs/zh/integrate-with-any-interface.mdx:130-141]()
- Puppeteer custom action example: [apps/site/docs/en/integrate-with-puppeteer.mdx:181-213]()

---

## Parameter Schema and Type Inference

Midscene uses **Zod schemas** to define action parameters. The schema serves dual purposes: AI Prompt Generation and Runtime Validation.

### Schema vs Runtime Type Divergence

The schema typically uses `getMidsceneLocationSchema()` to indicate that the AI should provide a target element or coordinate [apps/site/docs/zh/integrate-with-any-interface.mdx:134-134](). The `tool-generator` logic transforms these schemas for CLI and Skill consumption, specifically making `locate.prompt` optional to allow for direct coordinate or cache-based execution [packages/shared/src/agent-tools/tool-generator.ts:135-151]().

Title: Schema to Runtime Transformation
```mermaid
graph LR
    subgraph "PlanningPhase"
        ZodSchema["Zod Schema (e.g., z.object)"]
        LocationSchema["getMidsceneLocationSchema() [apps/site/docs/zh/integrate-with-any-interface.mdx:62]"]
        extractActionSchema["extractActionSchema [packages/shared/src/agent-tools/tool-generator.ts:183]"]
    end

    subgraph "ExecutionPhase"
        AIOutput["AI Output JSON"]
        RuntimeParam["param.locate.center"]
        callActionInActionSpace["callActionInActionSpace [packages/shared/tests/unit-test/tool-generator.test.ts:73]"]
        Call["Action.call() [apps/site/docs/zh/integrate-with-any-interface.mdx:137]"]
    end

    ZodSchema --> LocationSchema
    LocationSchema --> extractActionSchema
    extractActionSchema --> AIOutput
    AIOutput -- "resolved coordinates" --> RuntimeParam
    RuntimeParam --> callActionInActionSpace
    callActionInActionSpace --> Call
```

**Example: Custom Action with Location**

```typescript
import { defineAction, getMidsceneLocationSchema, z } from '@midscene/core';

defineAction({
  name: 'CustomAction',
  description: 'Your custom device-specific action',
  paramSchema: z.object({
    locate: getMidsceneLocationSchema(),
    // ... custom parameters
  }),
  call: async (param) => {
    // access param.locate.center for coordinates [x, y]
    // Example: this.performCustomLogic(param.locate.center[0], param.locate.center[1]);
  },
})
```

Sources:
- `getMidsceneLocationSchema` import: [apps/site/docs/zh/integrate-with-any-interface.mdx:62-62]()
- `defineAction` pattern: [apps/site/docs/zh/integrate-with-any-interface.mdx:130-141]()
- Schema transformation: [packages/shared/src/agent-tools/tool-generator.ts:135-151]()
- CLI action extraction: [packages/shared/src/agent-tools/tool-generator.ts:183-206]()

---

## Implementing a Custom Interface

To support a new hardware type or interface, implement the `AbstractInterface` class. This requires providing basic environmental context (`screenshotBase64`, `size`) and an `actionSpace` [apps/site/docs/zh/integrate-with-any-interface.mdx:80-111]().

**Key implementation requirements:**
- **`screenshotBase64()`**: Must return a base64 string of the current UI [apps/site/docs/zh/integrate-with-any-interface.mdx:95-99]().
- **`size()`**: Returns the logical dimensions of the interface (width/height). Coordinates from actions like `defineActionTap` are based on this logical coordinate system [apps/site/docs/zh/integrate-with-any-interface.mdx:103-110]().
- **`actionSpace()`**: Returns the list of supported `DeviceAction` objects [apps/site/docs/zh/integrate-with-any-interface.mdx:115-142]().

Sources:
- `AbstractInterface` implementation: [apps/site/docs/zh/integrate-with-any-interface.mdx:80-157]()
- `screenshotBase64` method: [apps/site/docs/zh/integrate-with-any-interface.mdx:95-99]()
- `size` method: [apps/site/docs/zh/integrate-with-any-interface.mdx:105-110]()

---

## Skills and runSkillCLI

Midscene provides a pattern to allow AI coding assistants (like Claude Code or Cline) to drive custom interfaces via CLI commands through the "Skills" format [apps/site/docs/zh/skills.mdx:3-5]().

### Implementing a Skill CLI

To expose your custom interface as a Skill, use the `runSkillCLI` utility. This allows external AI agents to invoke your automation through terminal commands [apps/site/docs/zh/integrate-with-any-interface.mdx:202-208]().

```typescript
#!/usr/bin/env node
import { runSkillCLI } from '@midscene/core/skill';
// Assuming SampleDevice is your custom AbstractInterface implementation
import { SampleDevice } from './sample-device'; 

runSkillCLI({
  DeviceClass: SampleDevice,
  scriptName: 'my-device',
});
```

**Supported Platform Skills:**

| Platform | Package | CLI command |
| :--- | :--- | :--- |
| Browser | `@midscene/web` | `npx @midscene/web` |
| Android | `@midscene/android` | `npx @midscene/android` |
| iOS | `@midscene/ios` | `npx @midscene/ios` |
| Computer | `@midscene/computer` | `npx @midscene/computer` |
| HarmonyOS | `@midscene/harmony` | `npx @midscene/harmony` |

Sources:
- Skill CLI implementation: [apps/site/docs/zh/integrate-with-any-interface.mdx:201-209]()
- Supported platforms table: [apps/site/docs/zh/skills.mdx:9-15]()
- Viewport overrides in Skills: [apps/site/docs/zh/skills.mdx:17-17]()

---

## Integration and Usage

Once a custom interface is implemented, it can be used across the Midscene ecosystem:

*   **SDK**: Instantiate your device and pass it to the `Agent` [apps/site/docs/zh/integrate-with-any-interface.mdx:181-183]().
*   **Playground**: Use `playgroundForAgent(agent).launch()` to debug your custom interface in a browser [apps/site/docs/zh/integrate-with-any-interface.mdx:186-186]().
*   **YAML Scripts**: Specify the platform in the YAML script using the `interface` field to automate the device via `ScriptPlayer` [apps/site/docs/zh/integrate-with-any-interface.mdx:253-262]().
*   **CLI Viewport Control**: For web-based custom agents, CLI flags like `--viewport-width` and `--viewport-height` are applied during initialization [packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts:100-116]().

Sources:
- Agent and Playground setup: [apps/site/docs/zh/integrate-with-any-interface.mdx:174-193]()
- YAML interface configuration: [apps/site/docs/zh/integrate-with-any-interface.mdx:253-262]()
- Tool generation logic: [packages/shared/src/agent-tools/tool-generator.ts:31-70]()
- CLI Viewport testing: [packages/web-integration/tests/unit-test/cli-viewport-e2e.test.ts:97-116]()

---

# Page: Conversation History and Error Recovery

# Conversation History and Error Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/tests/unit-test/conversation-history.test.ts](packages/core/tests/unit-test/conversation-history.test.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)

</details>



## Purpose and Scope

This document describes Midscene's conversation history management and error recovery mechanisms. These systems enable the AI planning engine to maintain context across multiple turns, manage sub-goals, and recover from execution failures. This is critical for complex automation tasks where the AI must react to page changes or errors by replanning its strategy.

For information about the overall task planning system, see [Task Execution and Planning System](4.4). For model configuration, see [Intent Routing and Multi-Model Strategy](4.8).

## Architecture Overview

The conversation history and error recovery system consists of three main components that work together during the planning loop:

- **Planning Loop Controller**: Managed by `TaskExecutor`, which orchestrates turns between the AI and the interface environment [packages/core/src/agent/tasks.ts:100-515]().
- **Conversation Management**: Handled by the `ConversationHistory` class, which stores messages, memories, and sub-goals [packages/core/src/ai-model/conversation-history.ts:8-12]().
- **Error Recovery**: Implemented via bounded retry logic and feedback loops that inject error messages into the next AI prompt [packages/core/src/agent/tasks.ts:478-494]().

### System Component Diagram

Title: Planning and History Data Flow
```mermaid
graph TB
    subgraph "Planning_Loop_Controller"
        TaskExecutor["TaskExecutor<br/>(packages/core/src/agent/tasks.ts)"]
        PlanningLoop["runPlans()<br/>Multi-turn Planning Loop"]
    end
    
    subgraph "Conversation_Management"
        ConvHistory["ConversationHistory<br/>(packages/core/src/ai-model/conversation-history.ts)"]
        MessageStore["messages: ChatCompletionMessageParam[]"]
        MemoryStore["memories: string[]"]
        SubGoalStore["subGoals: SubGoal[]"]
        PendingFeedback["pendingFeedbackMessage: string"]
    end
    
    subgraph "Error_Recovery"
        ErrorCounter["maxErrorCountAllowedInOnePlanningLoop"]
        ReplanLimit["replanningCycleLimit"]
        FeedbackLoop["pendingFeedbackMessage"]
        ParseRetry["XML Parse Retry Logic"]
    end
    
    TaskExecutor --> PlanningLoop
    PlanningLoop --> ConvHistory
    
    ConvHistory --> MessageStore
    ConvHistory --> MemoryStore
    ConvHistory --> SubGoalStore
    ConvHistory --> PendingFeedback
    
    PlanningLoop --> ErrorCounter
    PlanningLoop --> ReplanLimit
    PlanningLoop --> FeedbackLoop
    PlanningLoop --> ParseRetry
    
    FeedbackLoop -.->|"Informs next cycle"| ConvHistory
```
**Sources**: [packages/core/src/agent/tasks.ts:100-155](), [packages/core/src/ai-model/conversation-history.ts:8-21](), [packages/core/src/agent/tasks.ts:230-515](), [packages/core/src/agent/tasks.ts:80-86]()

## ConversationHistory Class

The `ConversationHistory` class is the central repository for context within a single planning execution. It is instantiated per planning session, and its state is cleared at the start of each major action via `reset()` [packages/core/src/ai-model/conversation-history.ts:40-46]().

### Core Capabilities

| Responsibility | Method | Description |
|---|---|---|
| **Message Management** | `append(message)` | Adds an OpenAI-compatible message to the history [packages/core/src/ai-model/conversation-history.ts:29](). |
| **History Reset** | `reset()` | Clears messages, memories, sub-goals, and logs [packages/core/src/ai-model/conversation-history.ts:40-46](). |
| **Memory Storage** | `appendMemory(text)` | Stores long-term insights (e.g., "Login button is hidden") [packages/core/src/ai-model/conversation-history.ts:219](). |
| **Sub-Goal Tracking** | `setSubGoals(goals)` | Manages a list of high-level objectives for the AI [packages/core/src/ai-model/conversation-history.ts:108](). |
| **Feedback Handling** | `pendingFeedbackMessage` | A buffer for execution results/errors to be sent in the next turn [packages/core/src/ai-model/conversation-history.ts:14](). |
| **Sub-Goal Updates** | `mergeSubGoals(goals)` | Merges new sub-goals from updates while preserving descriptions [packages/core/src/ai-model/conversation-history.ts:120-153](). |
| **Snapshotting** | `snapshot(maxImages)` | Returns a clone of the history with a specific image limit [packages/core/src/ai-model/conversation-history.ts:53-88](). |

**Sources**: [packages/core/src/ai-model/conversation-history.ts:8-270]()

### Multi-turn Conversation Flow

Title: Multi-turn Planning Sequence
```mermaid
sequenceDiagram
    participant TaskExec as "TaskExecutor"
    participant Plan as "plan() / uiTarsPlanning()"
    participant ConvHist as "ConversationHistory"
    participant AI as "AI Model"
    
    Note over TaskExec,AI: Turn 1: Initial Instruction
    TaskExec->>ConvHist: reset()
    TaskExec->>ConvHist: pendingFeedbackMessage = "Current time: ..."
    Plan->>ConvHist: append(user: instruction + screenshot)
    Plan->>ConvHist: snapshot(maxImages)
    ConvHist-->>Plan: messages[]
    Plan->>AI: Chat Completion Request
    AI-->>Plan: Response (action + thought + memory)
    Plan->>ConvHist: appendMemory(memory)
    Plan->>ConvHist: append(assistant: response)
    
    Note over TaskExec,AI: Turn 2: Feedback Loop
    TaskExec->>TaskExec: Execute Action (Success/Error)
    TaskExec->>ConvHist: pendingFeedbackMessage = "Action finished" OR "Error: ..."
    Plan->>ConvHist: append(user: feedback + new screenshot)
    Plan->>ConvHist: resetPendingFeedbackMessageIfExists()
    Plan->>AI: Replan based on result
```
**Sources**: [packages/core/src/agent/tasks.ts:474-512](), [packages/core/src/ai-model/conversation-history.ts:23-27](), [packages/core/src/ai-model/conversation-history.ts:40-46](), [packages/core/src/agent/tasks.ts:230-515]()

## Planning Loop and Error Recovery

The `TaskExecutor` manages the lifecycle of a task through a bounded loop that handles replanning and execution errors.

### Replanning Cycle Logic

The loop continues as long as the AI indicates planning should continue via the `shouldContinuePlanning` flag in the `PlanningAIResponse` [packages/core/src/types.ts:281-300]().

- **Error Bound**: If an action fails, an internal error counter increments. If it exceeds 5, the task fails [packages/core/src/agent/tasks.ts:80](), [packages/core/src/agent/tasks.ts:492]().
- **Replan Bound**: `replanCount` tracks total turns. It is capped by `replanningCycleLimit`. Default is 20 (40 for UI-TARS models) [packages/core/src/agent/agent.ts:222-230](), [packages/core/src/agent/tasks.ts:115]().
- **Feedback Injection**: Success or failure is stored in `pendingFeedbackMessage` and included in the next AI prompt [packages/core/src/ai-model/conversation-history.ts:14-27]().
- **XML Parse Retry**: If the AI returns malformed XML that cannot be parsed, the system handles it via `AIResponseParseError` [packages/core/src/ai-model/index.ts:1](). This retry mechanism is implemented by `callAiAndParseWithRetry` [packages/core/src/ai-model/service-caller/semantic-retry.ts:25-66](), which retries parsing failures a configurable number of times (`parseRetryTimes`) with an optional delay (`parseRetryInterval`) [packages/core/src/ai-model/service-caller/semantic-retry.ts:8-11](). This ensures that transient parsing issues do not immediately fail the planning process [packages/core/src/ai-model/workflows/planning/standard-planning-parser.ts:147-195]().
- **Null Data Recovery**: The `TaskExecutor` includes logic to handle `null` or `undefined` data returns from AI operations like `WaitFor` or `Assert`, preventing runtime crashes and treating them as logical failures (e.g., `output: false`) to allow the loop to continue or fail gracefully [packages/core/tests/unit-test/tasks-null-data.test.ts:83-129]().

### Planning State Machine

Title: Planning Loop State Machine
```mermaid
stateDiagram-v2
    [*] --> InitHistory: Create ConversationHistory
    InitHistory --> CallAI: plan() / uiTarsPlanning()
    CallAI --> ParseResponse: parseXMLPlanningResponse()
    
    ParseResponse --> XMLRetry: Parse Error?
    XMLRetry --> CallAI: Retry Logic (callAiAndParseWithRetry)
    
    ParseResponse --> CheckFinal: shouldContinuePlanning == false?
    CheckFinal --> TaskComplete: Yes
    CheckFinal --> ConvertToTasks: No
    
    ConvertToTasks --> ExecuteTasks: TaskBuilder.build() & Session.appendAndRun()
    ExecuteTasks --> SuccessFeedback: No Errors
    ExecuteTasks --> ErrorFeedback: Exception Thrown
    
    ErrorFeedback --> CheckErrorLimit: errorCount++
    CheckErrorLimit --> LoopFail: count > 5
    CheckErrorLimit --> NextTurn: count <= 5
    
    SuccessFeedback --> NextTurn: Set feedback msg
    NextTurn --> CheckReplanLimit: replanCount++
    CheckReplanLimit --> LoopFail: count > limit
    CheckReplanLimit --> CallAI: count <= limit
    
    TaskComplete --> [*]
    LoopFail --> [*]
```
**Sources**: [packages/core/src/agent/tasks.ts:230-515](), [packages/core/src/agent/agent.ts:222-230](), [packages/core/src/agent/tasks.ts:80-86](), [packages/core/src/ai-model/service-caller/semantic-retry.ts:25-66]()

## Memory and Sub-Goals

Midscene supports advanced context management features that are injected into the planning prompt to help the AI maintain focus.

### Sub-Goal Management

The AI can manage high-level objectives through the `SubGoal` interface [packages/core/src/types.ts:400-405]():
1. **Define/Merge Sub-Goals**: `ConversationHistory.mergeSubGoals` handles updates from the AI, ensuring that descriptions are preserved even if the AI only sends a status update (compact XML updates like `<sub-goal index="1" status="finished" />`) [packages/core/src/ai-model/conversation-history.ts:118-153]().
2. **Mark Completion**: `markSubGoalFinished(index)` marks a goal as finished and automatically sets the next pending goal to "running" [packages/core/src/ai-model/conversation-history.ts:207-213]().
3. **Log Progress**: `appendSubGoalLog(log)` appends execution logs to the currently "running" sub-goal [packages/core/src/ai-model/conversation-history.ts:232-243]().

The `subGoalsToText()` method serializes this into the prompt [packages/core/src/ai-model/conversation-history.ts:249-270]().

**Sources**: [packages/core/src/ai-model/conversation-history.ts:249-270](), [packages/core/src/types.ts:400-405]()

### Memory Mechanism

The AI can store long-term facts in a memory buffer via `appendMemory(text)`. These are stored in `ConversationHistory.memories` and converted to text via `memoriesToText()` for injection into subsequent planning turns [packages/core/src/ai-model/conversation-history.ts:219-230](). This is supported by explicit guidelines in the system prompt [packages/core/tests/unit-test/prompt/prompt.test.ts:53-66]().

## Context Optimization and Model Adaptation

To stay within model token limits and optimize performance, Midscene implements snapshot strategies and model-specific image detail policies.

### Snapshot Optimization (`snapshot`)

When preparing a payload for the AI, `ConversationHistory` limits the number of images to `maxImages`. It traverses messages from newest to oldest, keeping the images in the most recent messages and replacing older ones with a text placeholder: `(image ignored due to size optimization)` [packages/core/src/ai-model/conversation-history.ts:53-88](). The original history remains unchanged; only the snapshot returned for the AI call is modified [packages/core/src/ai-model/conversation-history.ts:49-88]().

### Image Detail Policies and Reasoning

Different models and intents require different levels of image detail. 

- **Feedback Truncation**: To prevent large action outputs (like long ADB shell logs) from exhausting context windows, feedback is truncated to 500 characters before being added to history via `truncatePlanningFeedback` [packages/core/src/agent/tasks.ts:87-94]().
- **Context Handling**: `ConversationHistory` manages `historicalLogs` to track the sequence of steps taken within the session [packages/core/src/ai-model/conversation-history.ts:12]().
- **Wait Time**: `waitAfterAction` allows the UI to stabilize between actions to ensure the next turn's screenshot is accurate [packages/core/src/agent/tasks.ts:116]().

**Sources**: [packages/core/src/ai-model/conversation-history.ts:49-88](), [packages/core/src/agent/tasks.ts:87-94](), [packages/core/src/agent/agent.ts:222-230]()

## Configuration Summary

Replanning limits are resolved based on agent options, environment variables, or model defaults:

| Source | Priority | Description |
|---|---|---|
| `AgentOpt.replanningCycleLimit` | 1 | Explicit user configuration in code [packages/core/src/agent/agent.ts:224]() |
| `MIDSCENE_REPLANNING_CYCLE_LIMIT` | 2 | Environment variable override [packages/core/src/agent/agent.ts:68-68]() |
| `defaultReplanningCycleLimit` | 3 | Model-specific adapter default (e.g., 40 for UI-TARS) [packages/core/src/agent/agent.ts:228]() |

**Sources**: [packages/core/src/agent/agent.ts:222-230](), [packages/core/src/agent/tasks.ts:80-86](), [packages/core/src/agent/agent.ts:68-68]()

---

# Page: Context Freezing and Page State Management

# Context Freezing and Page State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/screenshot-preparation.ts](packages/core/src/agent/screenshot-preparation.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/agent/ui-observer.ts](packages/core/src/agent/ui-observer.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/ai-model/workflows/recorder-generation/markdown.ts](packages/core/src/ai-model/workflows/recorder-generation/markdown.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/tests/unit-test/agent-ui-observer.test.ts](packages/core/tests/unit-test/agent-ui-observer.test.ts)
- [packages/core/tests/unit-test/common-context-parser-orientation.test.ts](packages/core/tests/unit-test/common-context-parser-orientation.test.ts)
- [packages/core/tests/unit-test/common-context-parser-shrink-factor.test.ts](packages/core/tests/unit-test/common-context-parser-shrink-factor.test.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/screenshot-persistence-preparation.test.ts](packages/core/tests/unit-test/screenshot-persistence-preparation.test.ts)
- [packages/core/tests/unit-test/screenshot-preparation.test.ts](packages/core/tests/unit-test/screenshot-preparation.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/ui-observer.test.ts](packages/core/tests/unit-test/ui-observer.test.ts)
- [packages/core/tests/unit-test/workflows/recorder-generation/markdown.test.ts](packages/core/tests/unit-test/workflows/recorder-generation/markdown.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)

</details>



This page documents the mechanisms Midscene uses to maintain consistent UI snapshots across multiple operations and optimize performance by reducing redundant screenshot captures and AI token consumption.

---

## Page Context Freezing

### Overview
Every AI operation (e.g., `aiTap`, `aiQuery`, `aiAssert`) normally triggers a fresh UI state capture via the `AbstractInterface`. In scenarios where the page is static, capturing and uploading the same screenshot repeatedly is inefficient. 

`freezePageContext()` captures a single `UIContext` snapshot and stores it in the `Agent` instance. Subsequent operations reuse this snapshot until `unfreezePageContext()` is called.

### Implementation and Data Flow
The `Agent` class maintains a private `frozenUIContext` field. When active, the context retrieval logic skips the device's real-time capture and returns the cached object instead.

| Entity | Role | Location |
| :--- | :--- | :--- |
| `Agent.frozenUIContext` | Private storage for the frozen snapshot. | [packages/core/src/agent/agent.ts:212-212]() |
| `Agent.freezePageContext()` | Captures current context and sets the `_isFrozen` flag. | [packages/core/src/agent/agent.ts:850-860]() |
| `Agent.unfreezePageContext()` | Clears the stored context to resume real-time capture. | [packages/core/src/agent/agent.ts:862-864]() |
| `UIContext._isFrozen` | Metadata flag indicating the snapshot is static. | [packages/core/src/types.ts:179-179]() |

**Context Retrieval Logic:**

Title: "Agent UI Context Retrieval Flow"
```mermaid
flowchart TD
    subgraph "Agent.getUIContext() Logic"
        A["Call getUIContext()"] --> B{"this.frozenUIContext\nexists?"}
        B -- "Yes" --> C["Return frozenUIContext\n(No device IO)"]
        B -- "No" --> D["Call commonContextParser()"]
        D --> E["Capture fresh Screenshot\nvia AbstractInterface"]
        E --> F["Return new UIContext"]
    end
```

Sources: [packages/core/src/agent/agent.ts:808-831](), [packages/core/src/types.ts:146-183]()

### Use Cases and Lifecycle
Freezing is ideal for batch assertions or data extraction on a stable page. The visualizer identifies frozen contexts with a `_isFrozen` flag in the `UIContext`.

Title: "Page Context Lifecycle"
```mermaid
sequenceDiagram
    participant App as "User Script"
    participant Ag as "Agent Instance"
    participant Dev as "AbstractInterface"

    App->>Ag: "agent.freezePageContext()"
    Ag->>Dev: "Capture Screenshot + Metadata"
    Dev-->>Ag: "UIContext Data"
    Ag->>Ag: "Store in frozenUIContext"

    App->>Ag: "agent.aiQuery('get price')"
    Ag->>Ag: "Use frozenUIContext"
    Note right of Ag: No screenshot taken

    App->>Ag: "agent.aiAssert('check stock')"
    Ag->>Ag: "Use frozenUIContext"

    App->>Ag: "agent.unfreezePageContext()"
    App->>Ag: "agent.aiTap('Buy')"
    Ag->>Dev: "Capture fresh context (post-click)"
```

Sources: [packages/core/src/agent/agent.ts:850-864](), [packages/core/src/agent/agent.ts:808-831](), [packages/core/src/types.ts:146-183]()

---

## Screenshot Management and Serialization

### UIContext and Screenshot Metadata
The `UIContext` abstract class defines the contract for page state snapshots, including scaling ratios necessary for coordinate mapping.

| Component | Logic | Location |
| :--- | :--- | :--- |
| `shrunkShotToLogicalRatio` | `DPR / screenshotShrinkFactor` | [packages/core/src/types.ts:177-177]() |
| `shotSize` | Dimensions of the image sent to the AI after scaling. | [packages/core/src/types.ts:164-164]() |
| `screenshot` | The `ScreenshotItem` containing the actual image data. | [packages/core/src/types.ts:150-150]() |
| `screenshotSequence` | Optional sequence for observing transient UI (toasts, etc.). | [packages/core/src/types.ts:153-159]() |

Sources: [packages/core/src/types.ts:146-183]()

### Screenshot Shrinking and Orientation
To reduce AI token consumption, Midscene shrinks screenshots via `screenshotShrinkFactor`. The `commonContextParser` orchestrates the extraction of screenshots and metadata from the platform interface.

| Function | Logic | Location |
| :--- | :--- | :--- |
| `commonContextParser` | Orchestrates size detection, coordinate mapping, and context building. | [packages/core/src/agent/utils.ts:85-224]() |
| `ScreenshotItem` | Wraps raw image data and provides metadata. | [packages/core/src/screenshot-item.ts:1-50]() |
| `transformLogicalRectToScreenshotRect` | Converts logical UI coordinates to physical screenshot coordinates. | [packages/core/src/agent/utils.ts:14-25]() |

**Natural Language to Code Entity Mapping:**

Title: "Configuration to Execution Mapping"
```mermaid
flowchart LR
    subgraph "User Configuration Space"
        UserOpt["AgentOpt.screenshotShrinkFactor"]
    end

    subgraph "Code Entity Space"
        Parser["commonContextParser"]
        Ctx["UIContext Class"]
        Ratio["UIContext.shrunkShotToLogicalRatio"]
        SItem["ScreenshotItem Class"]
    end

    UserOpt --> Parser
    Parser --> Ctx
    Ctx --> Ratio
    Ctx --> SItem
```

Sources: [packages/core/src/types.ts:177-177](), [packages/core/src/agent/agent.ts:819-824](), [packages/core/src/agent/utils.ts:85-224]()

---

## Page State Caching

Midscene implements a multi-level caching strategy managed by the `TaskCache` class to avoid redundant AI planning and element localization.

### Plan Cache vs. Locate Cache
1.  **Plan Cache:** Caches the sequence of actions generated by the AI for a specific prompt.
2.  **Locate Cache:** Caches the exact coordinates or features of elements to avoid re-running visual models.

### Cache Implementation
The `Agent` class integrates `TaskCache` to validate and store task results. The `TaskBuilder` uses these caches to skip AI calls when a stable UI element is matched.

| Function | Role | Location |
| :--- | :--- | :--- |
| `validateAgentCacheInput` | Validates cache configuration options. | [packages/core/src/agent/cache-config.ts:1-1]() |
| `TaskCache` | Class responsible for managing persisted cache files. | [packages/core/src/agent/task-cache.ts:1-100]() |
| `TaskBuilder` | Responsible for orchestrating cache checks during task creation. | [packages/core/src/agent/tasks.ts:108-108]() |
| `TaskExecutor` | Coordinates the execution session and interacts with `TaskCache`. | [packages/core/src/agent/tasks.ts:99-154]() |

**Task Execution Cache Flow:**

Title: "Task Execution Cache Flow"
```mermaid
flowchart TD
    subgraph "TaskExecutor Logic"
        P["AI Plan Request"] --> T["TaskBuilder.build()"]
        T --> B{"Cache Hit?"}
        B -- "Yes" --> H["Return Cached Task"]
        B -- "No" --> W["Execute AI Call & Save Cache"]
    end
```

Sources: [packages/core/src/agent/tasks.ts:99-154](), [packages/core/src/agent/agent.ts:91-91](), [packages/core/src/agent/task-cache.ts:1-100]()

---

## Execution Options and Performance

### Default Extraction Context
By default, Midscene allows passing additional context for AI operations via `AiActOptions`.

| Option | Default | Description | Location |
| :--- | :--- | :--- | :--- |
| `cacheable` | `undefined` | Whether the result can be cached. | [packages/core/src/agent/agent.ts:118-118]() |
| `context` | `undefined` | Additional string context for the AI prompt. | [packages/core/src/agent/agent.ts:124-124]() |

Sources: [packages/core/src/agent/agent.ts:117-125]()

### Action Settle Time
To ensure the page state is stable before the next capture, the `waitAfterAction` parameter introduces a delay after execution. This is critical for Single Page Applications (SPAs) where UI transitions may take time.

| Entity | Role | Location |
| :--- | :--- | :--- |
| `TaskExecutor.waitAfterAction` | Configurable delay (ms) after each action. | [packages/core/src/agent/tasks.ts:116-116]() |
| `TaskExecutor.constructor` | Initializes the wait time from options. | [packages/core/src/agent/tasks.ts:143-143]() |

Sources: [packages/core/src/agent/tasks.ts:141-143](), [packages/core/src/agent/agent.ts:157-157]()

---

# Page: Observability and Debugging

# Observability and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/model-config.mdx](apps/site/docs/en/model-config.mdx)
- [apps/site/docs/en/model-debugging-observability.mdx](apps/site/docs/en/model-debugging-observability.mdx)
- [apps/site/docs/zh/model-config.mdx](apps/site/docs/zh/model-config.mdx)
- [apps/site/docs/zh/model-debugging-observability.mdx](apps/site/docs/zh/model-debugging-observability.mdx)
- [apps/studio/src/main/playground/device-discovery.ts](apps/studio/src/main/playground/device-discovery.ts)
- [apps/studio/tests/device-discovery.test.ts](apps/studio/tests/device-discovery.test.ts)
- [packages/core/src/ai-model/service-caller/index.ts](packages/core/src/ai-model/service-caller/index.ts)
- [packages/core/src/ai-model/service-caller/request-timeout.ts](packages/core/src/ai-model/service-caller/request-timeout.ts)
- [packages/core/tests/unit-test/agent-custom-model.test.ts](packages/core/tests/unit-test/agent-custom-model.test.ts)
- [packages/core/tests/unit-test/service-caller-timeout.test.ts](packages/core/tests/unit-test/service-caller-timeout.test.ts)
- [packages/playground-app/src/controller/create-agent-error.tsx](packages/playground-app/src/controller/create-agent-error.tsx)
- [packages/playground-app/src/controller/usePlaygroundController.ts](packages/playground-app/src/controller/usePlaygroundController.ts)
- [packages/playground-app/tests/create-agent-error.test.ts](packages/playground-app/tests/create-agent-error.test.ts)
- [packages/shared/src/common.ts](packages/shared/src/common.ts)
- [packages/shared/src/env/constants.ts](packages/shared/src/env/constants.ts)
- [packages/shared/src/env/model-config-manager.ts](packages/shared/src/env/model-config-manager.ts)
- [packages/shared/src/env/parse-model-config.ts](packages/shared/src/env/parse-model-config.ts)
- [packages/shared/src/env/types.ts](packages/shared/src/env/types.ts)
- [packages/shared/src/logger.ts](packages/shared/src/logger.ts)
- [packages/shared/tests/unit-test/env/decide-model.test.ts](packages/shared/tests/unit-test/env/decide-model.test.ts)
- [packages/shared/tests/unit-test/env/decide-sdk.test.ts](packages/shared/tests/unit-test/env/decide-sdk.test.ts)
- [packages/shared/tests/unit-test/env/global-config-manager.test.ts](packages/shared/tests/unit-test/env/global-config-manager.test.ts)
- [packages/shared/tests/unit-test/env/modle-config-manager.test.ts](packages/shared/tests/unit-test/env/modle-config-manager.test.ts)
- [packages/shared/tests/unit-test/env/parse.test.ts](packages/shared/tests/unit-test/env/parse.test.ts)
- [packages/shared/tests/unit-test/logger.test.ts](packages/shared/tests/unit-test/logger.test.ts)
- [packages/visualizer/src/utils/notify.ts](packages/visualizer/src/utils/notify.ts)

</details>



This document covers Midscene's observability and debugging capabilities, including debug logging, AI call profiling, third-party observability platform integration, and custom monitoring hooks.

For model configuration options, see **10.4 Environment Configuration and Model Setup**. For the overall AI integration architecture, see **4.2 AI Model Integration and Service Layer**.

## Overview

Midscene provides multiple layers of observability to help developers troubleshoot automation failures, optimize AI model performance, and monitor system behavior:

- **Debug Logging**: Granular debug output controlled via `DEBUG` environment variables.
- **AI Call Profiling**: Token usage, latency metrics, and request tracking.
- **Third-Party Integration**: Native support for LangSmith and Langfuse observability platforms.
- **Custom Hooks**: `createOpenAIClient` hook for custom monitoring logic.
- **Network Debugging**: Proxy configuration with sanitized logging for connectivity troubleshooting.

## Debug Logging System

Midscene uses a namespace-based debug logging system that allows selective activation of different logging channels.

### Debug Namespace Structure

The system uses the `debug` library to categorize logs. The `getDebug` function in `packages/shared/src/logger.ts` handles both terminal output and file persistence [packages/shared/src/logger.ts:123-158]().

| Namespace | Description | File Path (under `midscene_run/log`) |
|-----------|-------------|--------------------------------------|
| `midscene:ai:call` | AI request and response details | `ai-call.log` |
| `midscene:ai:call:proxy` | Proxy connection attempts and status | `ai-call-proxy.log` |
| `midscene:ai:profile:stats` | CSV-formatted metrics (latency, tokens) | `ai-profile-stats.log` |
| `midscene:ai:profile:detail` | Detailed JSON token usage objects | `ai-profile-detail.log` |
| `midscene:ai:config` | Model configuration parsing logs | `ai-config.log` |
| `midscene:ai:call:codex` | Logs for Codex App Server interactions | `ai-call-codex.log` |

Sources: [packages/shared/src/logger.ts:123-158](), [packages/core/src/ai-model/service-caller/index.ts:183-185](), [apps/site/docs/en/model-config.mdx:140-141](), [packages/shared/src/env/types.ts:6-10]()

### Activating Debug Logs

Debug logs are activated by setting the `DEBUG` environment variable:

```bash
# Enable AI call logging and stats
export DEBUG=midscene:ai:call,midscene:ai:profile:stats

# Enable all debug logs
export DEBUG=midscene:*
```

Sources: [apps/site/docs/en/model-config.mdx:140-141]()

### Console vs File Logging

The `getDebug` function supports dual output. In Node.js environments, logs are automatically written to files in the `midscene_run/log` directory with high-precision timestamps [packages/shared/src/logger.ts:81-119](). If `{ console: true }` is passed, they also appear in `stderr` via `console.warn` [packages/shared/src/logger.ts:132-143]().

```typescript
// packages/core/src/ai-model/service-caller/index.ts
const warnClient = getDebug('ai:call', { console: true }); // Console + File
const debugProxy = getDebug('ai:call:proxy');             // File only
```

Sources: [packages/shared/src/logger.ts:123-161](), [packages/core/src/ai-model/service-caller/index.ts:183-185]()

## AI Call Profiling and Monitoring

### Token Usage Tracking

Every AI call captures detailed usage metrics in the `AIUsageInfo` structure. This data is extracted from the OpenAI response object. If parsing fails, an `AIResponseParseError` is thrown which preserves the usage and raw response [packages/core/src/ai-model/service-caller/index.ts:5-29]().

| Field | Description |
|-------|-------------|
| `usage` | Token consumption details (prompt, completion, total) |
| `rawResponse` | The string content extracted for parsing |
| `rawChoiceMessage` | The original message object from the provider |
| `reasoningContent` | Model-native reasoning content if available |

Sources: [packages/core/src/ai-model/service-caller/index.ts:5-29]()

### Profile Stats Output

With `DEBUG=midscene:ai:profile:stats`, each AI call logs metrics for transparency on token consumption and costs. The `MIDSCENE_DEBUG_MODEL_PROFILE` environment variable can also be used to trigger profiling behavior [packages/shared/src/env/types.ts:6-7]().

Sources: [packages/shared/src/env/types.ts:6-7](), [apps/site/docs/en/model-config.mdx:140-141]()

### AI Execution and Observability Flow
This diagram maps the natural language intent to the code entities that handle AI execution and observability wrapping.

```mermaid
sequenceDiagram
    participant App as "Application Code / Agent"
    participant Caller as "callAI (service-caller/index.ts)"
    participant ClientFactory as "createChatClient"
    participant Config as "ModelConfigManager"
    participant OpenAI as "OpenAI API"

    App->>Config: "getModelConfig(intent)"
    Config-->>App: "IModelConfig (incl. createOpenAIClient hook)"
    App->>Caller: "Request AI Task (callAI)"
    Caller->>ClientFactory: "Initialize Client"
    
    Note over ClientFactory: "Check LangSmith/Langfuse env"
    ClientFactory->>App: "createOpenAIClient hook execution"
    
    Caller->>OpenAI: "chat.completions.create()"
    OpenAI-->>Caller: "Response + Usage + reasoning_content"
    
    Note over Caller: "Check reasoning_content fallback"
    Caller->>Caller: "Log to midscene:ai:profile:stats"
    Caller-->>App: "Return Result + Usage Info"
```

Sources: [packages/core/src/ai-model/service-caller/index.ts:154-168](), [packages/shared/src/env/model-config-manager.ts:123-134](), [packages/core/src/ai-model/service-caller/index.ts:5-29]()

## Third-Party Observability Integration

### LangSmith and Langfuse

Midscene provides native support for tracking OpenAI calls via LangSmith or Langfuse. These are enabled via environment variables `MIDSCENE_LANGSMITH_DEBUG` and `MIDSCENE_LANGFUSE_DEBUG` [packages/shared/src/env/types.ts:19-20]().

| Platform | Variable |
|----------|----------|
| LangSmith | `MIDSCENE_LANGSMITH_DEBUG` |
| Langfuse | `MIDSCENE_LANGFUSE_DEBUG` |

Sources: [packages/shared/src/env/types.ts:19-20](), [packages/core/src/ai-model/service-caller/index.ts:32-33]()

## Custom OpenAI Client Hook

The `createOpenAIClient` hook allows developers to provide a fully customized OpenAI client or wrap the existing one with custom logic. This is useful for enterprise-specific logging, custom headers, or specialized monitoring tools.

### Hook Configuration
The hook is passed into the `ModelConfigManager` constructor as `createOpenAIClientFn` [packages/shared/src/env/model-config-manager.ts:23-31](). When `getModelConfig` is called, this function is attached to the returned `IModelConfig` for the specific intent [packages/shared/src/env/model-config-manager.ts:68-87]().

### Usage in Service Caller
The `createChatClient` function executes the hook if provided in the `modelConfig`, allowing the final layer of customization [packages/core/src/ai-model/service-caller/index.ts:178-180]().

Sources: [packages/core/src/ai-model/service-caller/index.ts:178-180](), [packages/shared/src/env/model-config-manager.ts:23-31](), [packages/shared/tests/unit-test/env/modle-config-manager.test.ts:156-162]()

## Network Debugging and Proxy Configuration

Midscene supports both HTTP and SOCKS proxies for AI calls. Logging for these proxies is sanitized to protect credentials [packages/core/src/ai-model/service-caller/index.ts:189-202]().

### Proxy Sanitization Logic
The `sanitizeProxyUrl` function uses the `URL` API to mask passwords before logging to `midscene:ai:call:proxy` [packages/core/src/ai-model/service-caller/index.ts:189-202]().

```typescript
// packages/core/src/ai-model/service-caller/index.ts
const sanitizeProxyUrl = (url: string): string => {
  try {
    const parsed = new URL(url);
    if (parsed.username) {
      // Keep username for debugging, hide password for security
      parsed.password = '****';
      return parsed.href;
    }
    return url;
  } catch {
    // If URL parsing fails, return original URL (will be caught later)
    return url;
  }
};
```

Sources: [packages/core/src/ai-model/service-caller/index.ts:189-202]()

### Proxy Configuration and Execution Path
This diagram associates environment variables with the code entities responsible for network routing.

```mermaid
graph TD
    subgraph "Environment Configuration"
        HTTP_ENV["MIDSCENE_MODEL_HTTP_PROXY"]
        SOCKS_ENV["MIDSCENE_MODEL_SOCKS_PROXY"]
    end

    subgraph "Core Logic"
        P_PARSE["parseOpenaiSdkConfig (parse-model-config.ts)"]
        C_CLIENT["createChatClient (service-caller/index.ts)"]
        S_LOG["sanitizeProxyUrl (service-caller/index.ts)"]
    end

    subgraph "Network Dependencies"
        UNDICI["undici (ProxyAgent)"]
        FSOCKS["fetch-socks (socksDispatcher)"]
    end

    HTTP_ENV --> P_PARSE
    SOCKS_ENV --> P_PARSE
    P_PARSE --> C_CLIENT
    C_CLIENT --> S_LOG
    C_CLIENT -- "If HTTP Proxy" --> UNDICI
    C_CLIENT -- "If SOCKS Proxy" --> FSOCKS
```

Sources: [packages/core/src/ai-model/service-caller/index.ts:204-231](), [packages/shared/src/env/parse-model-config.ts:221-224](), [apps/site/docs/en/model-config.mdx:31-32]()

## Error Tracking and Response Preservation

### AIResponseParseError
When the AI returns content that cannot be parsed into the expected format, Midscene throws an `AIResponseParseError`. This class preserves the `rawResponse`, `usage`, and `reasoningContent` data so that developers can debug the model's output without losing token tracking [packages/core/src/ai-model/service-caller/index.ts:5-29]().

Sources: [packages/core/src/ai-model/service-caller/index.ts:5-29]()

### Retry Logic and Timeouts
The `callAI` logic incorporates retry mechanisms based on `MIDSCENE_MODEL_RETRY_COUNT` and `MIDSCENE_MODEL_RETRY_INTERVAL` [apps/site/docs/en/model-config.mdx:25-26](). It also manages a hard timeout (default 180s) [apps/site/docs/en/model-config.mdx:23](). If all attempts fail, `appendAIRequestFailureSummary` aggregates errors from all attempts into the final exception [packages/core/src/ai-model/service-caller/index.ts:127-152]().

Sources: [apps/site/docs/en/model-config.mdx:23-26](), [packages/shared/src/env/types.ts:30-31](), [packages/core/src/ai-model/service-caller/index.ts:127-152]()

---

# Page: Browser-Specific Features

# Browser-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [packages/shared/tests/unit-test/error-formatter.test.ts](packages/shared/tests/unit-test/error-formatter.test.ts)
- [packages/web-integration/src/bridge-mode/agent-cli-side.ts](packages/web-integration/src/bridge-mode/agent-cli-side.ts)
- [packages/web-integration/src/bridge-mode/browser.ts](packages/web-integration/src/bridge-mode/browser.ts)
- [packages/web-integration/src/bridge-mode/common.ts](packages/web-integration/src/bridge-mode/common.ts)
- [packages/web-integration/src/bridge-mode/index.ts](packages/web-integration/src/bridge-mode/index.ts)
- [packages/web-integration/src/bridge-mode/io-client.ts](packages/web-integration/src/bridge-mode/io-client.ts)
- [packages/web-integration/src/bridge-mode/io-server.ts](packages/web-integration/src/bridge-mode/io-server.ts)
- [packages/web-integration/src/bridge-mode/page-browser-side.ts](packages/web-integration/src/bridge-mode/page-browser-side.ts)
- [packages/web-integration/src/cdp-proxy-constants.ts](packages/web-integration/src/cdp-proxy-constants.ts)
- [packages/web-integration/src/cdp-proxy-manager.ts](packages/web-integration/src/cdp-proxy-manager.ts)
- [packages/web-integration/src/cdp-proxy.ts](packages/web-integration/src/cdp-proxy.ts)
- [packages/web-integration/src/cdp-target-store.ts](packages/web-integration/src/cdp-target-store.ts)
- [packages/web-integration/src/chrome-extension/page.ts](packages/web-integration/src/chrome-extension/page.ts)
- [packages/web-integration/src/puppeteer/base-page.ts](packages/web-integration/src/puppeteer/base-page.ts)
- [packages/web-integration/src/web-page.ts](packages/web-integration/src/web-page.ts)
- [packages/web-integration/tests/unit-test/bridge/io.test.ts](packages/web-integration/tests/unit-test/bridge/io.test.ts)
- [packages/web-integration/tests/unit-test/bridge/security.test.ts](packages/web-integration/tests/unit-test/bridge/security.test.ts)
- [packages/web-integration/tests/unit-test/cdp-proxy.test.ts](packages/web-integration/tests/unit-test/cdp-proxy.test.ts)
- [packages/web-integration/tests/unit-test/chrome-extension-debugger-race.test.ts](packages/web-integration/tests/unit-test/chrome-extension-debugger-race.test.ts)

</details>



This page documents browser-specific capabilities and configurations available in Midscene's web automation implementations (Puppeteer, Playwright, and Chrome Extension). These features handle common web scenarios like network loading, file uploads, navigation lifecycle, and specialized "Bridge Mode" for remote browser control.

---

## Network Idle Waiting

Midscene provides mechanisms to wait for network requests to settle after actions, ensuring that dynamic content has finished loading before proceeding.

### Puppeteer Implementation

The `waitForNetworkIdle()` method waits for network activity to become idle after actions are executed. This is currently implemented for Puppeteer using the native `page.waitForNetworkIdle` API [packages/web-integration/src/puppeteer/base-page.ts:607-629]().

**Configuration Options:**
- `waitForNetworkIdleTimeout`: Maximum time to wait (default: 2000ms, configurable via `DEFAULT_WAIT_FOR_NETWORK_IDLE_TIMEOUT`) [packages/web-integration/src/puppeteer/base-page.ts:203-203]().
- `DEFAULT_WAIT_FOR_NETWORK_IDLE_CONCURRENCY`: Maximum concurrent connections allowed (default: 2) [packages/web-integration/src/puppeteer/base-page.ts:22-23]().

**Timeout Handling:**
If the network idle timeout is exceeded, Midscene logs a warning but continues execution rather than failing, maintaining automation robustness [packages/web-integration/src/puppeteer/base-page.ts:622-625]().

### Playwright Implementation

In Playwright, network idle waiting is currently skipped with a warning because Playwright does not provide an equivalent underlying capability for the intended post-action network idle behavior used in Midscene's abstraction [packages/web-integration/src/puppeteer/base-page.ts:630-637]().

Sources: [packages/web-integration/src/puppeteer/base-page.ts:22-23](), [packages/web-integration/src/puppeteer/base-page.ts:203-203](), [packages/web-integration/src/puppeteer/base-page.ts:607-637]()

---

## Navigation Handling

Navigation handling ensures that page navigation events complete before Midscene attempts to interact with or capture the page state.

### waitForNavigation Lifecycle

The `waitForNavigation()` method is called at specific lifecycle moments to ensure the DOM is stable [packages/web-integration/src/puppeteer/base-page.ts:572-579]():
- `'screenshot'` - Before capturing screenshots.
- `'getElementsInfo'` - Before extracting element information.
- `'getElementsNodeTree'` - Before extracting the DOM tree.
- `'afterInvokeAction'` - After executing actions.

Midscene uses a shared `BROWSER_NAVIGATION_ERROR_PATTERN` regex to identify errors like "execution context was destroyed" or "net::ERR_ABORTED" which typically occur during page transitions [packages/web-integration/src/puppeteer/base-page.ts:54-55]().

**Implementation Details:**
The method waits for an `html` selector to appear, addressing a known issue where the execution context might be destroyed during navigation [packages/web-integration/src/puppeteer/base-page.ts:594-596]().

Sources: [packages/web-integration/src/puppeteer/base-page.ts:54-55](), [packages/web-integration/src/puppeteer/base-page.ts:572-605]()

---

## JavaScript-Based Optimization Patterns

Midscene applies several JavaScript-based optimizations to ensure consistent behavior and visibility across different browser drivers.

### Force Chrome Select Rendering
By default, Midscene forces `select` elements to render using the `base-select` appearance instead of OS-native rendering [packages/web-integration/src/web-element.ts:25-35](). This ensures that the dropdown content is visible in screenshots captured by Puppeteer/Playwright.
- Enabled via `forceChromeSelectRendering: true` in `WebPageAgentOpt` [packages/web-integration/src/web-element.ts:35]().

### Tab Interception
To maintain a stable automation flow, Midscene can intercept `window.open` and `target="_blank"` clicks to force navigation within the same tab [packages/web-integration/src/web-element.ts:95-117]().
- Controlled by `forceSameTabNavigation` (default `true`) [packages/web-integration/src/web-element.ts:16]().
- The `limitOpenNewTabScript` replaces `window.open` and adds a global click listener to prevent new tab creation [packages/web-integration/src/web-element.ts:100-115]().

Sources: [packages/web-integration/src/web-element.ts:12-39](), [packages/web-integration/src/web-element.ts:95-117]()

---

## Bridge Mode and Remote Control

Bridge Mode allows a CLI-side Agent to control a browser tab running inside a Chrome Extension via Socket.IO. This is useful for remote automation and interactive debugging.

### Architecture: Bridge Mode Data Flow

"Bridge Mode Communication"
```mermaid
graph LR
    subgraph "CLI_Side_NodeJS"
        Agent["AgentOverChromeBridge"]
        Server["BridgeServer"]
    end
    
    subgraph "Browser_Extension_Side"
        Client["BridgeClient"]
        ProxyPage["ExtensionBridgePageBrowserSide"]
        Debugger["chrome.debugger"]
    end
    
    Agent -- "Method Call" --> Server
    Server -- "Socket.IO Event" --> Client
    Client -- "Invoke" --> ProxyPage
    ProxyPage -- "CDP Command" --> Debugger
    Debugger -- "Control" --> WebPage["Target Web Page"]
```
Sources: [packages/web-integration/src/bridge-mode/agent-cli-side.ts:228-233](), [packages/web-integration/src/bridge-mode/io-server.ts:139-145](), [packages/web-integration/src/bridge-mode/io-client.ts:20-26](), [packages/web-integration/src/bridge-mode/page-browser-side.ts:117-120](), [packages/web-integration/src/chrome-extension/page.ts:242-260]()

### Key Components
- `ChromeExtensionProxyPage`: The base class for interacting with page tabs from the extension, managing tab IDs and debugger attachments [packages/web-integration/src/chrome-extension/page.ts:157-164]().
- `ExtensionBridgePageBrowserSide`: Extends `ChromeExtensionProxyPage` to handle communication with the `BridgeClient` [packages/web-integration/src/bridge-mode/page-browser-side.ts:79-80](). It processes incoming method calls from the CLI side and executes them against the browser [packages/web-integration/src/bridge-mode/page-browser-side.ts:120-196]().
- `AgentOverChromeBridge`: The CLI-side agent that uses `getBridgePageInCliSide` to create a proxy `AbstractInterface` for the browser-side page [packages/web-integration/src/bridge-mode/agent-cli-side.ts:228-233]().
- **CDP Attachment**: Uses a lazy attach pattern, only attaching the `chrome.debugger` when needed [packages/web-integration/src/chrome-extension/page.ts:242-260]().
- **Water Flow Animation**: Visual overlay enabled in the extension to indicate automation activity, injected via `injectWaterFlowAnimation` [packages/web-integration/src/chrome-extension/page.ts:43-45]().

Sources: [packages/web-integration/src/chrome-extension/page.ts:43-45](), [packages/web-integration/src/chrome-extension/page.ts:157-260](), [packages/web-integration/src/bridge-mode/agent-cli-side.ts:228-233](), [packages/web-integration/src/bridge-mode/page-browser-side.ts:79-80](), [packages/web-integration/src/bridge-mode/page-browser-side.ts:120-196]()

---

## File Upload Handling

Midscene provides cross-framework support for handling file upload dialogs by intercepting the system file chooser.

### Architecture: File Chooser Data Flow

"File Chooser Data Flow"
```mermaid
graph TB
    subgraph "UserInterface"
        Agent["PlaywrightAgent / PuppeteerAgent"]
    end
    
    subgraph "LogicLayer"
        BasePage["Page (base-page.ts)"]
        ChromeProxy["ChromeExtensionProxyPage"]
        BridgeCliSide["getBridgePageInCliSide"]
    end
    
    subgraph "DriverLayer"
        PW_Page["underlyingPage (Playwright)"]
        Puppeteer_CDP["CDPSession (Puppeteer)"]
        Extension_Debugger["chrome.debugger"]
    end
    
    Agent -- "registerFileChooserListener" --> BasePage
    BasePage -- "Protocol.Page.FileChooserOpened" --> Puppeteer_CDP
    Agent -- "registerFileChooserListener" --> ChromeProxy
    ChromeProxy -- "Debugger Event" --> Extension_Debugger
    Agent -- "registerFileChooserListener" --> BridgeCliSide
    BridgeCliSide -- "BridgeEvent.RegisterFileChooserAccept" --> ChromeProxy
```
Sources: [packages/web-integration/src/puppeteer/base-page.ts:210-213](), [packages/web-integration/src/chrome-extension/page.ts:167-172](), [packages/web-integration/src/bridge-mode/agent-cli-side.ts:133-170](), [packages/web-integration/src/bridge-mode/common.ts:35-37]()

### Implementation Details
- **Playwright**: Uses native `filechooser` events [packages/web-integration/src/puppeteer/base-page.ts:466-470]().
- **Puppeteer**: Uses CDP to intercept `Page.fileChooserOpened` events via `CDPSession` [packages/web-integration/src/puppeteer/base-page.ts:472-475]().
- **Chrome Extension**: Intercepts `Page.fileChooserOpened` via the `chrome.debugger` API [packages/web-integration/src/chrome-extension/page.ts:167-172](). It manages event listeners and cleanup via `bridgeFileChooserDispose` [packages/web-integration/src/chrome-extension/page.ts:172-176]().
- **Bridge Mode**: The `getBridgePageInCliSide` function provides a `registerFileChooserListener` method that communicates with the browser-side extension via `BridgeEvent.RegisterFileChooserAccept` [packages/web-integration/src/bridge-mode/agent-cli-side.ts:133-170]().

Sources: [packages/web-integration/src/puppeteer/base-page.ts:466-475](), [packages/web-integration/src/chrome-extension/page.ts:167-176](), [packages/web-integration/src/bridge-mode/agent-cli-side.ts:133-170](), [packages/web-integration/src/bridge-mode/common.ts:35-37]()

---

## Static Page and Playground Integration

For debugging and testing without a live browser, Midscene supports a `StaticPage` implementation that operates on pre-captured UI contexts.

### StaticPage Features
- **UIContext Replay**: Operates on a `StaticPageUIContext` containing a screenshot and element tree [packages/web-integration/src/static/static-page.ts:26-31]().
- **Mock Actions**: Action space primitives (tap, type, scroll) are defined but throw `ERROR_CODE_NOT_IMPLEMENTED_AS_DESIGNED` if executed, as the UI is non-interactive [packages/web-integration/src/static/static-page.ts:57-75]().
- **Playground Server**: A `PlaygroundServer` can wrap a `StaticPageAgent` to provide a REST API for executing AI queries against the static state [packages/web-integration/tests/ai/web/static/static-page.test.ts:40-50]().

Sources: [packages/web-integration/src/static/static-page.ts:26-75](), [packages/web-integration/tests/ai/web/static/static-page.test.ts:40-50]()

---

## Feature Comparison Matrix

| Feature | Puppeteer (`Page`) | Playwright (`Page`) | Chrome Extension Proxy | Bridge Mode (CLI-side) |
| :--- | :--- | :--- | :--- | :--- |
| **evaluateJavaScript** | `page.evaluate` [packages/web-integration/src/puppeteer/base-page.ts:534-537]() | `page.evaluate` [packages/web-integration/src/puppeteer/base-page.ts:540-543]() | `Runtime.evaluate` via CDP [packages/web-integration/src/chrome-extension/page.ts:316-324]() | Proxied via `bridgeCaller` [packages/web-integration/src/bridge-mode/agent-cli-side.ts:88-101]() |
| **FileChooser** | CDP-based interception [packages/web-integration/src/puppeteer/base-page.ts:472-475]() | Native listener [packages/web-integration/src/puppeteer/base-page.ts:466-470]() | `chrome.debugger` events [packages/web-integration/src/chrome-extension/page.ts:167-172]() | Proxied via `BridgeEvent.RegisterFileChooserAccept` [packages/web-integration/src/bridge-mode/agent-cli-side.ts:133-170]() |
| **Network Idle** | `page.waitForNetworkIdle` [packages/web-integration/src/puppeteer/base-page.ts:607-629]() | Skipped (Warning) [packages/web-integration/src/puppeteer/base-page.ts:630-637]() | N/A | N/A |
| **Navigation Wait** | `waitForSelector('html')` [packages/web-integration/src/puppeteer/base-page.ts:594-596]() | `waitForSelector('html')` [packages/web-integration/src/puppeteer/base-page.ts:594-596]() | `tabs.onUpdated` lifecycle [packages/web-integration/src/chrome-extension/page.ts:67-132]() | Proxied via `connectNewTabWithUrl` or `connectCurrentTab` [packages/web-integration/src/bridge-mode/agent-cli-side.ts:205-219]() |
| **Action Space** | `commonWebActionsForWebPage` [packages/web-integration/src/puppeteer/base-page.ts:519-523]() | `commonWebActionsForWebPage` [packages/web-integration/src/puppeteer/base-page.ts:519-523]() | `commonWebActionsForWebPage` [packages/web-integration/src/chrome-extension/page.ts:186-188]() | `commonWebActionsForWebPage` [packages/web-integration/src/bridge-mode/agent-cli-side.ts:125-127]() |

Sources: [packages/web-integration/src/puppeteer/base-page.ts:466-637](), [packages/web-integration/src/chrome-extension/page.ts:67-324](), [packages/web-integration/src/bridge-mode/agent-cli-side.ts:88-219](), [packages/web-integration/src/bridge-mode/agent-cli-side.ts:125-127]()

---

# Page: Coordinate Systems and Transformations

# Coordinate Systems and Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agent/screenshot-preparation.ts](packages/core/src/agent/screenshot-preparation.ts)
- [packages/core/src/agent/ui-observer.ts](packages/core/src/agent/ui-observer.ts)
- [packages/core/src/agent/utils.ts](packages/core/src/agent/utils.ts)
- [packages/core/src/ai-model/workflows/recorder-generation/markdown.ts](packages/core/src/ai-model/workflows/recorder-generation/markdown.ts)
- [packages/core/tests/unit-test/agent-ui-observer.test.ts](packages/core/tests/unit-test/agent-ui-observer.test.ts)
- [packages/core/tests/unit-test/common-context-parser-orientation.test.ts](packages/core/tests/unit-test/common-context-parser-orientation.test.ts)
- [packages/core/tests/unit-test/common-context-parser-shrink-factor.test.ts](packages/core/tests/unit-test/common-context-parser-shrink-factor.test.ts)
- [packages/core/tests/unit-test/screenshot-persistence-preparation.test.ts](packages/core/tests/unit-test/screenshot-persistence-preparation.test.ts)
- [packages/core/tests/unit-test/screenshot-preparation.test.ts](packages/core/tests/unit-test/screenshot-preparation.test.ts)
- [packages/core/tests/unit-test/service-describe.test.ts](packages/core/tests/unit-test/service-describe.test.ts)
- [packages/core/tests/unit-test/ui-observer.test.ts](packages/core/tests/unit-test/ui-observer.test.ts)
- [packages/core/tests/unit-test/workflows/recorder-generation/markdown.test.ts](packages/core/tests/unit-test/workflows/recorder-generation/markdown.test.ts)
- [packages/shared/src/img/box-select.ts](packages/shared/src/img/box-select.ts)
- [packages/shared/src/img/index.ts](packages/shared/src/img/index.ts)
- [packages/shared/src/img/info.ts](packages/shared/src/img/info.ts)
- [packages/shared/src/img/transform.ts](packages/shared/src/img/transform.ts)
- [packages/shared/tests/unit-test/image/__snapshots__/index.test.ts.snap](packages/shared/tests/unit-test/image/__snapshots__/index.test.ts.snap)
- [packages/shared/tests/unit-test/image/index.test.ts](packages/shared/tests/unit-test/image/index.test.ts)
- [packages/shared/tests/unit-test/transform.test.ts](packages/shared/tests/unit-test/transform.test.ts)

</details>



Midscene handles complex coordinate transformations to bridge the gap between various AI model families, high-DPI physical screens, and logical automation grids. This page details how Midscene manages these spaces, handles screenshot optimizations, and adapts to different model-specific bounding box (bbox) formats.

---

## Coordinate Space Overview

Midscene operates across four primary coordinate spaces to ensure that AI-generated insights translate accurately into device actions.

Title: Coordinate Space Relationships and Code Entities
```mermaid
graph TB
    Physical["Physical Screen Space<br/>(Native device resolution)"]
    Logical["Logical Screen Space<br/>(Framework Reported / Device Actions)"]
    Screenshot["Screenshot Space<br/>(After screenshotShrinkFactor / Preprocessing)"]
    Normalized["Normalized Space<br/>[0, 1000] range<br/>(Model Input/Output)"]
    
    Physical -->|"÷ devicePixelRatio"| Logical
    Physical -->|"÷ screenshotShrinkFactor"| Screenshot
    Screenshot -->|"normalize to [0,1000]"| Normalized
    Normalized -->|"scale to Screenshot"| Screenshot
    Screenshot -->|"÷ shrunkShotToLogicalRatio"| Logical
    
    subgraph "Code Entity Space"
    Logical --- Action["AbstractInterface.size()"]
    Screenshot --- UIContext["shotSize"]
    Normalized --- Bbox["LocateResultPromptSpec.resultKey"]
    end
```
Sources: [packages/core/src/agent/utils.ts:108-110](), [packages/core/src/ai-model/shared/model-locate-result/types.ts:11-30]()

---

## Physical, Logical, and Screenshot Coordinates

### Logical Screen Space
Coordinates used for device actions. Midscene retrieves this via `interfaceInstance.size()` [packages/core/src/agent/utils.ts:108-110](). A critical step in `commonContextParser` is orientation mismatch detection. Some devices (e.g., OPPO) report wrong orientation via ADB, causing `size()` to return portrait dimensions while the screenshot is landscape. Midscene detects this by comparing aspect ratios and swaps dimensions if they disagree [packages/core/src/agent/utils.ts:146-157]().

### Screenshot Space
The dimensions of the image actually sent to the VLM. This space is influenced by `screenshotShrinkFactor`.
- **Shrink Factor**: If a physical screenshot is too large, it is resized using `prepareRawScreenshot` to a more manageable size for the model [packages/core/src/agent/utils.ts:135-137](). Resizing is handled by `resizeBase64ImageToJpeg` [packages/shared/src/img/transform.ts:29-31](), which uses `Sharp` in Node.js environments [packages/shared/src/img/transform.ts:65-95]() or `Photon` (WebAssembly) in browsers [packages/shared/src/img/transform.ts:108-165]().
- **Format Conversion**: To reduce payload size, Midscene converts PNG screenshots to JPEG (quality 90) before sending them to the model. This conversion happens within `prepareRawScreenshot` which calls `resizeBase64ImageToJpeg` [packages/core/src/agent/screenshot-preparation.ts:11-20]().

### Normalized Space
Many vision models return coordinates normalized to a specific scale (usually 0-1000).
- **Coordinate Resolving**: The `resolveLocateResultCoordinates` function ensures that the normalization factor (e.g., `normalizedBy: 1000`) is positive and validates the `shape` (bbox or point) [packages/core/src/ai-model/shared/model-locate-result/factory.ts:30-44]().
- **Mapping Logic**: `mapLocateResultToPixelBboxByCoordinates` performs the math to scale these values back to the pixel dimensions of the `preparedSize` image [packages/core/src/ai-model/shared/model-locate-result/pixel-bbox-mapper.ts:11-40]().

Sources: [packages/core/src/agent/utils.ts:135-137](), [packages/core/src/agent/utils.ts:146-157](), [packages/core/src/agent/screenshot-preparation.ts:11-20](), [packages/shared/src/img/transform.ts:29-31](), [packages/shared/src/img/transform.ts:65-95](), [packages/shared/src/img/transform.ts:108-165](), [packages/core/src/ai-model/shared/model-locate-result/factory.ts:30-44](), [packages/core/src/ai-model/shared/model-locate-result/pixel-bbox-mapper.ts:11-40]()

---

## The `shrunkShotToLogicalRatio` Transformation

The `shrunkShotToLogicalRatio` is a metadata field used to convert coordinates from the processed (shrunk) screenshot back to the logical grid for execution. It is calculated as `dpr / userShrinkFactor` [packages/core/src/agent/utils.ts:162-163]().

### Coordinate Adaptation Factory
Midscene uses a factory pattern to create adapters that handle these transformations:
1. **Extraction**: `extractPrimaryRawLocateValue` picks fields like `bbox`, `bbox_2d`, or `point` from the model's response [packages/core/src/ai-model/shared/model-locate-result/factory.ts:115-136]().
2. **Parsing**: `parseNumericLocateResult` converts raw strings or arrays into a standardized `LocateResultValue` [packages/core/src/ai-model/shared/model-locate-result/parse.ts:11-45]().
3. **Finalization**: `finalizePixelBbox` ensures the resulting bounding box is within image boundaries and rounds values to integers [packages/core/src/ai-model/shared/model-locate-result/bbox.ts:1-45]().

### Specialized Adapters: UI-TARS
Some model families require bespoke parsing. For instance, the `vlm-ui-tars` adapter includes `parseUiTarsRawLocateValue`, which handles diverse formats like space-separated strings (`"100 200 300 400"`) or variable-length arrays (2, 4, 5, or 8 elements) [packages/core/src/ai-model/models/ui-tars/adapter.ts:27-95]().

Sources: [packages/core/src/agent/utils.ts:162-163](), [packages/core/src/ai-model/shared/model-locate-result/factory.ts:115-136](), [packages/core/src/ai-model/shared/model-locate-result/bbox.ts:1-45](), [packages/core/src/ai-model/models/ui-tars/adapter.ts:27-95]()

---

## Image Transformation Utilities

Midscene includes a robust image processing layer in `@midscene/shared` to handle coordinate-sensitive operations.

| Function | Description | Source |
| :--- | :--- | :--- |
| `resizeAndConvertImgBuffer` | Resizes an image buffer using Sharp (Node) or Photon (Browser). | [packages/shared/src/img/transform.ts:40-147]() |
| `imageInfoOfBase64` | Retrieves `width` and `height` from a base64 string. | [packages/shared/src/img/info.ts:82-130]() |
| `cropByRect` | Crops an image to a specific `Rect` for focused AI analysis. | [packages/shared/src/img/transform.ts:30]() |
| `normalizeScreenshotBase64` | Ensures screenshot strings are valid PNG/JPEG data URIs. | [packages/shared/src/img/transform.ts:27-28]() |
| `compositePointMarkerImg` | Draws visual markers (red circles/blue callouts) on an image for debugging. | [packages/shared/src/img/box-select.ts:31-31]() |

Sources: [packages/shared/src/img/transform.ts:27-31](), [packages/shared/src/img/transform.ts:40-147](), [packages/shared/src/img/info.ts:82-130](), [packages/shared/src/img/box-select.ts:31-31]()

---

## Bbox Format and Planning Normalization

### Model Family Differences
The prompt system dynamically adjusts the expected bbox format based on the `LocateResultPromptSpec`.

- **XY vs YX Order**: Standard models use `xy` order, but the system supports `yx` for specific model families (e.g., some specialized vision models) [packages/core/src/ai-model/shared/model-locate-result/types.ts:13-17]().
- **Planning Normalization**: During the planning phase, `normalizePlanningActionLocateFields` iterates through actions in the `actionSpace` and converts raw model outputs into standardized `locatedPixelBbox` values using the appropriate `LocateResultAdapter` [packages/core/src/ai-model/workflows/planning/locate-normalization.ts:13-70]().

Title: Natural Language to Code Entity Space (Coordinates)
```mermaid
graph LR
    User["'Tap the Login button'"] --> Agent["Agent.aiTap()"]
    Agent --> Planner["normalizePlanningActionLocateFields"]
    Planner --> Adapter["LocateResultAdapter"]
    Adapter --> Mapper["mapLocateResultToPixelBboxByCoordinates"]
    Mapper --> PixelBbox["PixelBbox (Actual Pixels)"]
    PixelBbox --> Device["AbstractInterface.tap(point)"]
    
    subgraph "Coordinate Transformation Layer"
    Adapter --- Parse["parseNumericLocateResult"]
    Mapper --- Finalize["finalizePixelBbox"]
    end
```
Sources: [packages/core/src/ai-model/workflows/planning/locate-normalization.ts:13-70](), [packages/core/src/ai-model/shared/model-locate-result/factory.ts:208-216](), [packages/core/src/ai-model/shared/model-locate-result/pixel-bbox-mapper.ts:11-40](), [packages/core/src/ai-model/shared/model-locate-result/parse.ts:11-45]()

---

## Rect and Point Generation

Midscene provides utilities to generate `LocateResultElement` structures from raw geometric primitives, ensuring consistent center-point calculation.

- **`generateElementByRect`**: Calculates the center point of a bounding box. For even dimensions, it selects the top-left of the four center pixels. For odd dimensions, it selects the exact middle [packages/shared/src/extractor/dom-util.ts:196-231]().
- **`generateElementByPoint`**: Creates an expanded rectangle (default 8x8) around a specific center point [packages/shared/src/extractor/dom-util.ts:161-180]().

Sources: [packages/shared/src/extractor/dom-util.ts:161-231]()

---

## Summary of Coordinate Metadata

Midscene uses several internal types to track these transformations across the pipeline.

| Type | Definition | Source |
| :--- | :--- | :--- |
| `PixelBbox` | A 4-tuple `[x_min, y_min, x_max, y_max]` in pixel units. | [packages/core/src/ai-model/shared/model-locate-result/types.ts:11-11]() |
| `LocateResultCoordinates` | Configuration for how a model returns data (`shape`, `order`, `normalizedBy`). | [packages/core/src/ai-model/shared/model-locate-result/types.ts:13-17]() |
| `Rect` | Standard rectangle structure `{left, top, width, height}`. | [packages/shared/src/types/index.ts:8-8]() |
| `shrunkShotToLogicalRatio` | Factor to map screenshot pixels to logical automation units. | [packages/core/src/agent/utils.ts:162-163]() |

Sources: [packages/core/src/ai-model/shared/model-locate-result/types.ts:11-17](), [packages/shared/src/types/index.ts:8-8](), [packages/core/src/agent/utils.ts:162-163]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ai-unit-test.yml](.github/workflows/ai-unit-test.yml)
- [.github/workflows/ai.yml](.github/workflows/ai.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/site/rstest.config.ts](apps/site/rstest.config.ts)
- [apps/site/scripts/github-stars.ts](apps/site/scripts/github-stars.ts)
- [apps/site/tests/github-stars.test.ts](apps/site/tests/github-stars.test.ts)
- [packages/android-playground/rstest.config.ts](packages/android-playground/rstest.config.ts)
- [packages/core/rslib.config.ts](packages/core/rslib.config.ts)

</details>



This document describes the development tools, build processes, testing infrastructure, and documentation systems that support Midscene development. It covers the monorepo build configuration, package management, quality assurance systems, the documentation site architecture, and environment variable conventions.

For information about the package structure and dependencies, see [Monorepo Structure and Package Organization](#3). For details about testing approaches in specific packages, see [Testing Infrastructure and Quality Assurance](#10.2).

---

## Overview

Midscene uses a monorepo architecture managed by `pnpm` workspaces with Nx for task orchestration. All packages are built using `rslib`, generating multiple output formats (CommonJS, ESM, TypeScript declarations). The development infrastructure includes:

- **Build System**: pnpm workspaces + Nx + rslib with multi-format output.
- **Testing**: Vitest for unit tests, Playwright for e2e tests, and specialized evaluation for AI benchmarks.
- **Documentation**: Rspress-based multilingual site with a plugin architecture for i18n and SEO.
- **CI/CD**: GitHub Actions workflows for automated linting, unit testing, AI evaluation, and automated releases.
- **Studio Infrastructure**: Specialized packaging for the Electron-based Midscene Studio app.

---

## Build System and Monorepo Management

### Workspace Configuration

The monorepo uses pnpm workspaces with packages organized under `packages/` and `apps/` directories. Midscene requires specific Node and pnpm versions for consistency across development environments, currently targeting Node.js 24.13.0 and pnpm 9.3.0 [[.github/workflows/ci.yml:41-46]]().

### Nx Task Orchestration

Nx manages parallel task execution, dependency ordering, and caching. Common tasks are defined at the root level and executed across multiple packages.

| Task Command | Description | Target Packages |
|---|---|---|
| `pnpm run build` | Build all packages in dependency order [[.github/workflows/ci.yml:76]]() | All packages |
| `pnpm run test` | Run unit tests via Vitest [[CONTRIBUTING.md:191]]() | Package-specific |
| `pnpm run test:ai` | Run AI-powered integration tests [[.github/workflows/ai-unit-test.yml:79]]() | core, web, cli, etc. |
| `pnpm run e2e` | Execute Playwright e2e tests [[.github/workflows/ai.yml:94]]() | @midscene/web |
| `pnpm run lint` | Format and lint codebase via Biome [[.github/workflows/lint.yml:42]]() | All files |

**Sources**: [[.github/workflows/ci.yml:76]](), [[.github/workflows/ai.yml:94]](), [[.github/workflows/ai-unit-test.yml:79]](), [[CONTRIBUTING.md:191-193]]()

### Build and CI Coordination

The build system ensures that shared dependencies like `@midscene/shared` and `@midscene/core` are linked correctly via pnpm workspaces [[CONTRIBUTING.md:54]](). CI workflows often build specific project subsets to optimize execution time, such as `@midscene/report`, `@midscene/web`, and `@midscene/cli` for web E2E tests [[.github/workflows/ai.yml:89]](). The `rslib` build tool is used for packages like `@midscene/core` to produce CommonJS and ESM outputs, along with TypeScript declaration files [[packages/core/rslib.config.ts:25-50]](). It also includes plugins for type checking and synchronizing report templates [[packages/core/rslib.config.ts:66]]().

Title: Build and CI Coordination
```mermaid
graph LR
    subgraph "Build_Phase"
        ["pnpm_install"]
        ["nx_build_core"]
        ["nx_build_web"]
        ["nx_build_cli"]
    end
    
    subgraph "Validation_Phase"
        ["biome_lint"]
        ["vitest_unit"]
        ["playwright_e2e"]
    end
    
    subgraph "CI_Workflows"
        ["ci_yml"]
        ["ai_unit_test_yml"]
        ["ai_yml"]
        ["lint_yml"]
    end
    
    ["lint_yml"] --> ["biome_lint"]
    ["ci_yml"] --> ["pnpm_install"]
    ["ci_yml"] --> ["vitest_unit"]
    ["ai_unit_test_yml"] --> ["nx_build_core"]
    ["ai_unit_test_yml"] --> ["vitest_unit"]
    ["ai_yml"] --> ["nx_build_web"]
    ["ai_yml"] --> ["playwright_e2e"]
```

**Sources**: [[.github/workflows/ai.yml:89-94]](), [[.github/workflows/ci.yml:76-124]](), [[.github/workflows/lint.yml:42]](), [[packages/core/rslib.config.ts:25-50]](), [[packages/core/rslib.config.ts:66]](), [[CONTRIBUTING.md:54]]()

For details, see [Build System and Monorepo Management](#10.1).

---

## Testing Infrastructure and Quality Assurance

### Test Execution Architecture

Midscene employs a multi-layered testing strategy including unit tests, AI-specific unit tests, and E2E browser automation. Vitest is the primary runner for unit tests [[CONTRIBUTING.md:191]](), while Playwright handles browser-integrated end-to-end flows [[.github/workflows/ai.yml:79-94]](). Specialized infrastructure exists for testing Midscene Studio in headless Linux environments using `xvfb-run` [[.github/workflows/studio-headless-linux.yml:117]](). Unit tests are organized within a `tests` folder in each package [[CONTRIBUTING.md:230]]().

### AI Evaluation and Benchmarking

Midscene includes a dedicated evaluation infrastructure to measure model performance. CI workflows specifically handle these evaluations separately to manage token costs and execution time [[.github/workflows/ai-unit-test.yml:1-35]](). Coverage reports for AI tests are generated and summarized for GitHub Actions using `scripts/github-coverage-summary.js` [[.github/workflows/ai-unit-test.yml:107]](). The `@midscene/evaluation` package is used for benchmark integration, though specific details are not provided in the current context. Visual regression testing is also part of the quality assurance process, as indicated by the `playwright-report` and `blob-report` entries in `.gitignore` [[.gitignore:98-99]]().

**Sources**: [[.github/workflows/ai.yml:79-94]](), [[.github/workflows/ai-unit-test.yml:1-35]](), [[.github/workflows/ai-unit-test.yml:107]](), [[.github/workflows/studio-headless-linux.yml:117]](), [[CONTRIBUTING.md:191]](), [[CONTRIBUTING.md:230]](), [[.gitignore:98-99]]()

For details, see [Testing Infrastructure and Quality Assurance](#10.2).

---

## Documentation System

### Rspress Site Architecture

The documentation site in `apps/site` is built with **Rspress** [[apps/site/package.json:24]]().

- **I18n Support**: Midscene maintains bilingual documentation in English and Chinese.
- **Plugin Architecture**: The site uses plugins for client-side redirects, sitemaps, and LLM-friendly exports [[apps/site/package.json:25-27]]().
- **Theme Customization**: Custom components like `ModelConfigTabs` and `BenchmarkReportPreview` are integrated into the Rspress theme [[apps/site/theme/index.tsx:1-12]]().
- **Production Build**: Production builds fetch GitHub star counts and perform search metadata checks [[apps/site/package.json:8]](), [[apps/site/tests/github-stars.test.ts:15-27]](). The `getGitHubStars` function handles fetching and formatting star counts, with retry logic and strict mode for production builds [[apps/site/scripts/github-stars.ts:63-90]]().

**Sources**: [[apps/site/package.json:8]](), [[apps/site/package.json:24-27]](), [[apps/site/theme/index.tsx:1-12]](), [[apps/site/tests/github-stars.test.ts:15-27]](), [[apps/site/scripts/github-stars.ts:63-90]]()

For details, see [Documentation System](#10.3).

---

## Environment Configuration and Model Setup

Midscene relies on environment variables for AI model configuration and CI behavior.

### Model Configuration Variables
To run AI-related tests or development, environment variables are required to point to the desired LLM provider.

- `MIDSCENE_MODEL_API_KEY`: The API key for the LLM provider [[.github/workflows/ai.yml:33]]().
- `MIDSCENE_MODEL_BASE_URL`: The base URL for the model service [[.github/workflows/ai.yml:34]]().
- `MIDSCENE_MODEL_NAME`: The specific model to use [[.github/workflows/ai.yml:35]]().
- `MIDSCENE_MODEL_FAMILY`: Specifies the model family (e.g., `doubao`, `openai`) [[.github/workflows/ai.yml:36]]().

### Reasoning Settings
The `MIDSCENE_MODEL_RETRY_COUNT` and `MIDSCENE_MODEL_RETRY_INTERVAL` variables control the retry behavior for AI model calls, typically set to "2" retries with a "60000" ms interval in CI environments [[.github/workflows/ai.yml:37-38]]().

### Proxy Configuration
While not explicitly detailed in the provided files, proxy configuration for AI model calls would typically be handled through the `MIDSCENE_MODEL_BASE_URL` or other environment variables that direct network traffic.

### CI and Runtime Variables
- `CI`: Set to `1` in GitHub Actions to adjust behavior [[.github/workflows/ai.yml:42]]().
- `MIDSCENE_REPORT_QUIET`: Set to `true` in CI to suppress verbose report logging [[.github/workflows/ai.yml:39]]().
- `NX_ISOLATE_PLUGINS`: Set to `false` to avoid intermittent Nx plugin worker IPC startup failures on self-hosted runners [[.github/workflows/ai.yml:41]]().

Title: Environment Configuration Mapping
```mermaid
graph TD
    subgraph "Env_Vars"
        ["MIDSCENE_MODEL_API_KEY"]
        ["MIDSCENE_MODEL_NAME"]
        ["MIDSCENE_MODEL_FAMILY"]
        ["MIDSCENE_MODEL_RETRY_COUNT"]
        ["MIDSCENE_MODEL_RETRY_INTERVAL"]
        ["MIDSCENE_REPORT_QUIET"]
        ["NX_ISOLATE_PLUGINS"]
        ["CI"]
    end

    subgraph "System_Components"
        ["ModelConfigManager"]
        ["AI_Service_Layer"]
        ["Agent_Planning"]
        ["CI_Workflows"]
        ["Nx_Task_Runner"]
    end

    ["MIDSCENE_MODEL_API_KEY"] --> ["AI_Service_Layer"]
    ["MIDSCENE_MODEL_NAME"] --> ["ModelConfigManager"]
    ["MIDSCENE_MODEL_FAMILY"] --> ["ModelConfigManager"]
    ["MIDSCENE_MODEL_RETRY_COUNT"] --> ["AI_Service_Layer"]
    ["MIDSCENE_MODEL_RETRY_INTERVAL"] --> ["AI_Service_Layer"]
    ["MIDSCENE_REPORT_QUIET"] --> ["CI_Workflows"]
    ["NX_ISOLATE_PLUGINS"] --> ["Nx_Task_Runner"]
    ["CI"] --> ["CI_Workflows"]
    ["ModelConfigManager"] --> ["Agent_Planning"]
```

**Sources**: [[.github/workflows/ai.yml:33-42]](), [[.github/workflows/ai-unit-test.yml:40-48]]()

For details, see [Environment Configuration and Model Setup](#10.4).

---

# Page: Build System and Monorepo Management

# Build System and Monorepo Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ai-unit-test.yml](.github/workflows/ai-unit-test.yml)
- [.github/workflows/ai.yml](.github/workflows/ai.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/studio-package-validation.yml](.github/workflows/studio-package-validation.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/android-playground/package.json](apps/android-playground/package.json)
- [apps/android-playground/rsbuild.config.ts](apps/android-playground/rsbuild.config.ts)
- [apps/chrome-extension/package.json](apps/chrome-extension/package.json)
- [apps/chrome-extension/rsbuild.config.ts](apps/chrome-extension/rsbuild.config.ts)
- [apps/playground/package.json](apps/playground/package.json)
- [apps/playground/rsbuild.config.ts](apps/playground/rsbuild.config.ts)
- [apps/recorder-form/package.json](apps/recorder-form/package.json)
- [apps/recorder-form/rsbuild.config.ts](apps/recorder-form/rsbuild.config.ts)
- [apps/report/package.json](apps/report/package.json)
- [apps/report/rsbuild.config.ts](apps/report/rsbuild.config.ts)
- [apps/site/rstest.config.ts](apps/site/rstest.config.ts)
- [apps/site/scripts/github-stars.ts](apps/site/scripts/github-stars.ts)
- [apps/site/tests/github-stars.test.ts](apps/site/tests/github-stars.test.ts)
- [apps/studio/assets/midscene-icon.icns](apps/studio/assets/midscene-icon.icns)
- [apps/studio/assets/midscene-icon.png](apps/studio/assets/midscene-icon.png)
- [apps/studio/package.json](apps/studio/package.json)
- [apps/studio/rsbuild.config.ts](apps/studio/rsbuild.config.ts)
- [apps/studio/scripts/package-electron.mjs](apps/studio/scripts/package-electron.mjs)
- [apps/studio/src/main/updater-handlers.ts](apps/studio/src/main/updater-handlers.ts)
- [apps/studio/src/main/updater.ts](apps/studio/src/main/updater.ts)
- [apps/studio/src/shared/external-links.ts](apps/studio/src/shared/external-links.ts)
- [apps/studio/src/shared/updater-contract.ts](apps/studio/src/shared/updater-contract.ts)
- [apps/studio/tests/package-electron.test.mjs](apps/studio/tests/package-electron.test.mjs)
- [apps/studio/tests/release-notification.test.mjs](apps/studio/tests/release-notification.test.mjs)
- [apps/studio/tests/rsbuild-config.test.ts](apps/studio/tests/rsbuild-config.test.ts)
- [apps/studio/tests/updater-handlers.test.ts](apps/studio/tests/updater-handlers.test.ts)
- [biome.json](biome.json)
- [packages/android-playground/rstest.config.ts](packages/android-playground/rstest.config.ts)
- [packages/core/rslib.config.ts](packages/core/rslib.config.ts)
- [packages/shared/src/index.ts](packages/shared/src/index.ts)
- [scripts/format-release-notes.mjs](scripts/format-release-notes.mjs)
- [scripts/release.js](scripts/release.js)

</details>



Midscene.js utilizes a modern, high-performance build infrastructure designed to handle a complex monorepo containing core logic, platform-specific SDKs, and multiple user-facing applications (Chrome Extension, Playgrounds, and Midscene Studio). The system prioritizes task orchestration, multi-format library output, and robust CI/CD pipelines.

---

## Monorepo Architecture Overview

Midscene.js uses a **pnpm workspace** monorepo structure with **Nx** for task orchestration and build caching. The repository contains library packages (in `packages/`) and application packages (in `apps/`).

### System Entity Mapping: Build & Workspace

The following diagram maps high-level build concepts to specific configuration files and tools used in the repository.

```mermaid
graph TD
    subgraph "Workspace_Configuration"
        PnpmWS["pnpm-lock.yaml"]
        RootPkg["package.json"]
        NXConfig["nx.json"]
    end
    
    subgraph "Build_Orchestration_(Code_Entities)"
        NXTarget["Nx Task Runner"]
        ReleaseScript["scripts/release.js"]
        StudioPack["apps/studio/scripts/package-electron.mjs"]
    end

    subgraph "Build_Tools"
        RSLib["rslib.config.ts"]
        Rsbuild["rsbuild.config.ts"]
        RslibCore["packages/core/package.json"]
    end

    RootPkg --> NXTarget
    NXTarget --> RSLib
    NXTarget --> Rsbuild
    NXTarget --> RslibCore
    ReleaseScript --> NXTarget
    StudioPack --> NXTarget
```
Sources: [pnpm-lock.yaml:1-83](), [scripts/release.js:141-148](), [apps/studio/scripts/package-electron.mjs:7-12](), [CONTRIBUTING.md:51-56]()

---

## Workspace Configuration

### pnpm Workspace Structure

The monorepo uses **pnpm workspaces** with workspace protocol (`workspace:*`) for internal package dependencies. 

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Package Manager | `pnpm@9.3.0` | Defined in workspace for consistency [CONTRIBUTING.md:41]() |
| Release pnpm Version | `9.15.9` | Enforced via GitHub Action setup for releases [.github/workflows/release.yml:61]() |
| Node Version | `24.13.0` | Standardized runtime for build and CI [.github/workflows/release.yml:66](), [.github/workflows/ai.yml:32]() |
| Workspace Protocol | `workspace:*` | Internal package dependency linking in `package.json` files [apps/report/package.json:35-40]() |
| Task Runner | `Nx` | Orchestrates dependencies and caches builds [CONTRIBUTING.md:55]() |

Sources: [.github/workflows/release.yml:61-66](), [apps/report/package.json:35-40](), [CONTRIBUTING.md:41](), [CONTRIBUTING.md:51-56]()

### Release and Versioning Lifecycle

The release process is managed by `scripts/release.js`, which handles version bumping, building, and publishing. It uses `execa` to run shell commands and `@jsdevtools/version-bump-prompt` for versioning.

```mermaid
sequenceDiagram
    participant Dev as "Developer/CI"
    participant Rel as "scripts/release.js"
    participant Bump as "@jsdevtools/version-bump-prompt"
    participant NX as "pnpm run build"
    participant NPM as "NPM Registry"

    Dev->>Rel: node scripts/release.js --version=patch
    Rel->>Bump: bumpVersion()
    Note over Bump: Updates package.json & packages/*/package.json
    Rel->>Rel: bumpExtensionVersion()
    Note over Rel: Updates manifest.json in chrome-extension
    Rel->>NX: build()
    Rel->>Rel: test()
    Rel->>NPM: pnpm publish (via scripts/release.js)
```
Sources: [scripts/release.js:39-139](), [scripts/release.js:168-181](), [scripts/release.js:183-201](), [scripts/release.js:214-248]()

---

## Build Toolchain

### Rslib and Rsbuild

Midscene uses **Rsbuild** for applications and **Rslib** for library packages to ensure high-performance builds using Rspack.

- **Library Builds:** Core packages like `@midscene/core` use `rslib` (e.g., [packages/core/rslib.config.ts]()) to generate multi-format outputs.
- **Application Builds:** Apps like `apps/chrome-extension` ([apps/chrome-extension/rsbuild.config.ts]()), `apps/android-playground` ([apps/android-playground/rsbuild.config.ts]()), and `apps/report` ([apps/report/rsbuild.config.ts]()) use `rsbuild` for their build configuration.
- **Electron Packaging:** `apps/studio` uses a custom script `package-electron.mjs` to orchestrate Electron packaging, including notarization and artifact generation [apps/studio/scripts/package-electron.mjs:7-12]().
- **Site Generation:** The documentation site (`apps/site`) is built using **Rspress**, which integrates with the monorepo build flow [apps/site/package.json:7-10]().

### Package Output and Formats

Midscene produces several formats to ensure compatibility across environments:
- **CommonJS (CJS):** Target for Node.js legacy and CLI tools. A specific check in CI verifies the CLI CJS bundle on minimum supported Node versions [.github/workflows/ci.yml:78-119]().
- **ES Modules (ESM):** Primary target for modern web and Node.js environments [apps/site/package.json:5]().
- **TypeScript Definitions:** Bundled to provide type safety for consumers. The CI checks `tsconfig` references to maintain monorepo integrity [.github/workflows/ci.yml:72-73]().

Sources: [apps/studio/scripts/package-electron.mjs:7-12](), [.github/workflows/ci.yml:78-119](), [apps/site/package.json:5-10](), [.github/workflows/ci.yml:72-73](), [packages/core/rslib.config.ts](), [apps/chrome-extension/rsbuild.config.ts](), [apps/android-playground/rsbuild.config.ts](), [apps/report/rsbuild.config.ts]()

---

## CI/CD Workflows

### GitHub Actions Pipelines

The repository defines several workflows in `.github/workflows/`:

1.  **AI Playwright e2e (`ai.yml`):** Executes complex end-to-end tests across web platforms. It manages Playwright and Puppeteer browser installations [.github/workflows/ai.yml:59-87]() and runs standard tests (`pnpm run e2e`) and report-enabled tests (`pnpm run e2e:report`) [.github/workflows/ai.yml:93-107]().
2.  **Release (`release.yml`):** Manual workflow that triggers `scripts/release.js`. It handles native build dependencies for `@midscene/computer` such as `freerdp3-dev` [.github/workflows/release.yml:99-110]() and uses npm Trusted Publishers for OIDC-based publishing [.github/workflows/release.yml:111-126]().
3.  **AI Unit Test (`ai-unit-test.yml`):** Specifically runs tests requiring AI models, utilizing Nx to build necessary packages like `@midscene/core` and `@midscene/web` before execution [.github/workflows/ai-unit-test.yml:72-79]().
4.  **CI (`ci.yml`):** Runs general checks including `tsconfig` references, builds all projects, and executes tests with coverage [.github/workflows/ci.yml:72-128]().
5.  **Lint (`lint.yml`):** Performs linting using Biome and checks dependency versions [.github/workflows/lint.yml:38-42]().

### Build Artifacts

- **Chrome Extension:** The release workflow builds and uploads the `extension_output` as a GitHub artifact [.github/workflows/release.yml:152-158]().
- **Reports:** E2E reports from `midscene_run/report` are captured and uploaded after test runs to assist in debugging failed CI steps [.github/workflows/ai.yml:98-104]().
- **Studio Artifacts:** Midscene Studio (Electron) artifacts are staged in a `.release/studio` directory outside the app source to prevent recursive build loops [apps/studio/scripts/package-electron.mjs:38-45]().

Sources: [.github/workflows/ai.yml:59-107](), [.github/workflows/release.yml:99-158](), [.github/workflows/ai-unit-test.yml:72-79](), [apps/studio/scripts/package-electron.mjs:38-45](), [.github/workflows/ci.yml:72-128](), [.github/workflows/lint.yml:38-42]()

---

## Code Quality and Linting

Midscene uses **Biome** for fast linting and formatting, alongside custom consistency checks.

- **Biome:** Configured for project-wide linting and formatting via `npx biome check .` [.github/workflows/lint.yml:41-42](). The configuration is defined in `biome.json`().
- **Dependency Checks:** `check-dependency-version-consistency` ensures version consistency across all packages in the monorepo, triggered in CI via `pnpm run check-dependency-version` [.github/workflows/lint.yml:38-40]().
- **Release Verification:** The release script automatically runs linting and tests unless a `prepatch` or `beta` version is detected, in which case they are skipped to speed up the process [scripts/release.js:56-76]().
- **Test Infrastructure:** Uses `@rstest/core` and `vitest` for unit testing with custom coverage configurations (e.g., [apps/site/rstest.config.ts](), [apps/android-playground/rstest.config.ts]()) and is integrated into CI workflows [.github/workflows/ci.yml:123-125]().

Sources: [.github/workflows/lint.yml:38-42](), [scripts/release.js:56-76](), [.github/workflows/ci.yml:123-125](), [biome.json](), [apps/site/rstest.config.ts](), [apps/android-playground/rstest.config.ts]()

---

# Page: Testing Infrastructure and Quality Assurance

# Testing Infrastructure and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android-emulator.yml](.github/workflows/android-emulator.yml)
- [.github/workflows/headless-linux.yml](.github/workflows/headless-linux.yml)
- [.github/workflows/ios-simulator.yml](.github/workflows/ios-simulator.yml)
- [.github/workflows/macos-desktop.yml](.github/workflows/macos-desktop.yml)
- [.github/workflows/studio-headless-linux.yml](.github/workflows/studio-headless-linux.yml)
- [.github/workflows/windows-desktop.yml](.github/workflows/windows-desktop.yml)
- [apps/report/e2e/report-merged.yaml](apps/report/e2e/report-merged.yaml)
- [apps/report/e2e/sidebar-navigation.yaml](apps/report/e2e/sidebar-navigation.yaml)
- [apps/report/e2e/theme-toggle.yaml](apps/report/e2e/theme-toggle.yaml)
- [apps/report/e2e/timeline-interaction.yaml](apps/report/e2e/timeline-interaction.yaml)
- [apps/report/scripts/generate-demo-report.mjs](apps/report/scripts/generate-demo-report.mjs)
- [apps/report/src/components/store/use-task-hash-anchor.ts](apps/report/src/components/store/use-task-hash-anchor.ts)
- [apps/report/src/utils/task-anchor.test.ts](apps/report/src/utils/task-anchor.test.ts)
- [apps/report/src/utils/task-anchor.ts](apps/report/src/utils/task-anchor.ts)
- [packages/computer/tests/ai/chrome-extension-bridge.test.ts](packages/computer/tests/ai/chrome-extension-bridge.test.ts)
- [packages/computer/tests/ai/chrome-extension-helpers.ts](packages/computer/tests/ai/chrome-extension-helpers.ts)
- [packages/computer/tests/ai/chrome-extension-playground.test.ts](packages/computer/tests/ai/chrome-extension-playground.test.ts)
- [packages/computer/tests/ai/chrome-extension-recorder.test.ts](packages/computer/tests/ai/chrome-extension-recorder.test.ts)
- [packages/computer/tests/ai/chrome-extension-settings.test.ts](packages/computer/tests/ai/chrome-extension-settings.test.ts)
- [packages/computer/tests/ai/chrome-extension.test.ts](packages/computer/tests/ai/chrome-extension.test.ts)
- [packages/computer/tests/ai/fixtures/windows-desktop-smoke-app.ps1](packages/computer/tests/ai/fixtures/windows-desktop-smoke-app.ps1)
- [packages/computer/tests/ai/windows-desktop-smoke.test.ts](packages/computer/tests/ai/windows-desktop-smoke.test.ts)
- [packages/core/tests/ai/connectivity.test.ts](packages/core/tests/ai/connectivity.test.ts)
- [packages/core/tests/ai/extract/extract.test.ts](packages/core/tests/ai/extract/extract.test.ts)
- [packages/core/tests/ai/llm-inspect.test.ts](packages/core/tests/ai/llm-inspect.test.ts)
- [packages/core/tests/ai/llm-planning/basic.test.ts](packages/core/tests/ai/llm-planning/basic.test.ts)
- [packages/core/tests/ai/llm-planning/input.test.ts](packages/core/tests/ai/llm-planning/input.test.ts)
- [packages/core/tests/ai/streaming.test.ts](packages/core/tests/ai/streaming.test.ts)
- [packages/core/tests/evaluation.ts](packages/core/tests/evaluation.ts)
- [packages/core/tests/utils.ts](packages/core/tests/utils.ts)
- [packages/ios/scripts/run-simulator-ci-smokes.sh](packages/ios/scripts/run-simulator-ci-smokes.sh)
- [packages/ios/tests/ai/ios-simulator-smoke.test.ts](packages/ios/tests/ai/ios-simulator-smoke.test.ts)

</details>



This document describes the testing infrastructure used to ensure quality across the Midscene AI automation framework. It covers the evaluation utilities, multi-platform regression testing, benchmarking with visual ground truth, and the CI/CD workflows that maintain system integrity.

---

## Overview of Testing Strategy

Midscene employs a multi-layered testing strategy to validate both the deterministic code (automation engine, platform drivers) and the non-deterministic AI components (planning, localization, and extraction).

### Test Execution Tiers
The testing suite is categorized by the nature of the components being verified:

*   **Unit Tests**: Validates core logic and utilities using Vitest. This includes verification of bounding box transformations, VLM action parsing [packages/core/tests/ai/llm-planning/input.test.ts:15-34](), and report generation logic [packages/core/tests/utils.ts:39]().
*   **AI-Powered Integration Tests**: Verifies end-to-end flows that interact with live AI models, such as planning [packages/core/tests/ai/llm-planning/basic.test.ts:62-109](), data extraction [packages/core/tests/ai/extract/extract.test.ts:14-26](), and element localization [packages/core/tests/ai/llm-inspect.test.ts:22-29]().
*   **Visual Regression Testing**: Specifically for the reporting UI, Midscene uses YAML-based scripts to verify the layout and functionality of the interactive report. This includes checking detail panel tab switching [apps/report/e2e/sidebar-navigation.yaml:34-49](), player control visibility [apps/report/e2e/timeline-interaction.yaml:12-14](), and inspection of metadata sections [apps/report/e2e/sidebar-navigation.yaml:34-49]().
*   **Cross-Platform Automation**: Midscene runs specific suites for different operating environments, including **Android Emulator** [`.github/workflows/android-emulator.yml:142-159`](), **iOS Simulator** [`.github/workflows/ios-simulator.yml:143-160`](), **macOS Desktop** [`.github/workflows/macos-desktop.yml:151-175`](), and **Windows Desktop** [`.github/workflows/windows-desktop.yml:32-48`]().
*   **Headless Linux & Extension**: Validates the Chrome extension and computer automation in headless Linux environments using Xvfb [`.github/workflows/headless-linux.yml:87-92`](). This includes testing the extension's side panel launch [packages/computer/tests/ai/chrome-extension.test.ts:40-61]() and bridge mode connectivity [`.github/workflows/headless-linux.yml:203-208`]().

**Sources:** [packages/core/tests/ai/llm-planning/input.test.ts:15-34](), [packages/core/tests/utils.ts:39](), [`.github/workflows/macos-desktop.yml:151-175`](), [apps/report/e2e/timeline-interaction.yaml:12-14](), [packages/computer/tests/ai/chrome-extension.test.ts:40-61](), [`.github/workflows/headless-linux.yml:87-92`](), [apps/report/e2e/sidebar-navigation.yaml:34-49]()

---

## CI/CD Infrastructure

Midscene utilizes GitHub Actions to automate quality assurance across different environments, ensuring that both core logic and platform-specific drivers remain stable.

### Workflow Categories
| Workflow | Purpose | Trigger |
| :--- | :--- | :--- |
| **Headless Linux** | Runs `ComputerAgent` and Chrome Extension tests in a virtual X11 display (Xvfb) [`.github/workflows/headless-linux.yml:1-17`]() | PR/Push |
| **Android Emulator** | Validates `AndroidDevice` and `AndroidAgent` using a live emulator with KVM [`.github/workflows/android-emulator.yml:142-159`]() | PR/Push |
| **macOS Desktop** | Tests native macOS automation on Intel runners, including TodoMVC smokes [`.github/workflows/macos-desktop.yml:151-175`]() | PR/Push |
| **Windows Desktop** | Validates Windows native automation, ensuring 96 DPI scaling and interactive session [`.github/workflows/windows-desktop.yml:56-161`]() | PR/Push |

### Environment Configuration
The CI workflows inject critical environment variables to configure AI model behavior and diagnostics:
*   `MIDSCENE_MODEL_RETRY_COUNT`: Typically set to "2" for CI stability [`.github/workflows/headless-linux.yml:43`]().
*   `MIDSCENE_MODEL_RETRY_INTERVAL`: Set to "60000" (1 minute) to handle rate limits [`.github/workflows/headless-linux.yml:44`]().
*   `MIDSCENE_COMPUTER_HEADLESS_LINUX`: Enables headless mode specific optimizations for Linux [`.github/workflows/headless-linux.yml:46`]().
*   `MIDSCENE_REPORT_QUIET`: Suppresses verbose logging during report generation in CI [`.github/workflows/headless-linux.yml:45`]().

**Sources:** [`.github/workflows/headless-linux.yml:1-46`](), [`.github/workflows/android-emulator.yml:47-159`](), [`.github/workflows/windows-desktop.yml:56-161`]()

---

## Evaluation Infrastructure

The evaluation infrastructure provides utilities to quantify the accuracy of AI models when performing UI tasks. It uses static fixtures to ensure reproducible results.

### Fixture Management
The `getContextFromFixture` utility in `@midscene/core` allows testing AI logic against saved page states [packages/core/tests/evaluation.ts:23-31](). 
1.  **Context Construction**: `buildContext` reads local images (`input.png`) and metadata to create a `UIContext` [packages/core/tests/evaluation.ts:7-21]().
2.  **Mock Action Space**: Tests use a `mockActionSpace` to simulate platform capabilities (tap, input, etc.) without a real device [packages/core/tests/ai/llm-planning/input.test.ts:5-6]().

### Report Generation Testing
Midscene includes robust tests for its reporting system, ensuring that large execution dumps (up to 100MB) are handled correctly without memory leaks [packages/core/tests/utils.ts:39](). The `reportHTMLContent` function is responsible for embedding these dumps into HTML templates using `<script type="midscene_web_dump">` tags [packages/core/src/utils.ts:148-203]().

### Evaluation Lifecycle and Data Flow

**Evaluation Data Flow Diagram**
```mermaid
graph TD
    subgraph "Data_Sources"
        ["page-data/ (Static Assets)"]
        ["fixtures/page-data/"]
    end

    subgraph "Execution_Logic"
        ["Vitest Runner"]
        ["buildContext() in evaluation.ts:7"]
        ["standardPlan() in llm-planning/input.test.ts:24"]
        ["reportHTMLContent() in utils.ts:148"]
    end

    subgraph "Verification"
        ["toMatchSnapshot()"]
        ["expect(actions).toBeDefined()"]
        ["expect(reportContent).contains(content) in utils.test.ts:58"]
    end

    ["page-data/ (Static Assets)"] --> ["buildContext() in evaluation.ts:7"]
    ["fixtures/page-data/"] --> ["buildContext() in evaluation.ts:7"]
    ["buildContext() in evaluation.ts:7"] --> ["standardPlan() in llm-planning/input.test.ts:24"]
    ["standardPlan() in llm-planning/input.test.ts:24"] --> ["expect(actions).toBeDefined()"]
    ["standardPlan() in llm-planning/input.test.ts:24"] --> ["reportHTMLContent() in utils.ts:148"]
    ["reportHTMLContent() in utils.ts:148"] --> ["expect(reportContent).contains(content) in utils.test.ts:58"]
```
**Sources:** [packages/core/tests/evaluation.ts:7-31](), [packages/core/tests/ai/llm-planning/input.test.ts:24-33](), [packages/core/src/utils.ts:148-203](), [packages/core/tests/utils.ts:39]()

---

## System Entity Association

This diagram associates high-level Natural Language (NL) testing requirements with the specific code entities and infrastructure components that execute them.

**NL-to-Code Association Diagram**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["'Type learning english'"]
        ["'Generate HTML report'"]
        ["'Verify element overlap'"]
    end

    subgraph "Code_Entity_Space"
        ["standardPlan() in llm-planning/input.test.ts:24"]
        ["reportHTMLContent() in core/src/utils.ts:148"]
        ["overlapped() in core/src/utils.ts"]
        ["writeDumpReport() in core/src/utils.ts"]
    end

    subgraph "Infrastructure"
        ["Vitest Runner"]
        ["rsbuild.config.ts in apps/report"]
        ["copyReportTemplate() in apps/report/rsbuild.config.ts:45"]
    end

    ["'Type learning english'"] --> ["standardPlan() in llm-planning/input.test.ts:24"]
    ["'Generate HTML report'"] --> ["reportHTMLContent() in core/src/utils.ts:148"]
    ["'Verify element overlap'"] --> ["overlapped() in core/src/utils.ts"]
    
    ["reportHTMLContent() in core/src/utils.ts:148"] --> ["writeDumpReport() in core/src/utils.ts"]
    ["writeDumpReport() in core/src/utils.ts"] --> ["copyReportTemplate() in apps/report/rsbuild.config.ts:45"]
    ["standardPlan() in llm-planning/input.test.ts:24"] --> ["Vitest Runner"]
```
**Sources:** [packages/core/tests/ai/llm-planning/input.test.ts:24](), [packages/core/src/utils.ts:148-203](), [apps/report/rsbuild.config.ts:45-124](), [packages/core/tests/utils.ts:39]()

---

## Testing Principles for Contributors

*   **Test Isolation**: Use `getTmpFile` and `getTmpDir` to ensure tests do not pollute the global environment or interfere with each other [packages/core/tests/utils.ts:39]().
*   **Performance Awareness**: When testing reporting logic, verify that large payloads are handled efficiently using `process.memoryUsage()` monitoring [packages/core/tests/utils.ts:39]().
*   **Platform-Specific CI**: Ensure changes to core logic are validated across all platform workflows (Linux, macOS, Windows, Android, iOS) as defined in the `.github/workflows` directory.
*   **Visual Validation**: Report E2E tests must use `aiAssert` to validate visual state, ensuring the AI can interpret the rendered report correctly [apps/report/e2e/sidebar-navigation.yaml:34-49]().

**Sources:** [packages/core/tests/utils.ts:39](), [apps/report/e2e/sidebar-navigation.yaml:34-49](), [`.github/workflows/headless-linux.yml:1-17`]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/site/agents.md](apps/site/agents.md)
- [apps/site/docs/en/awesome-midscene.md](apps/site/docs/en/awesome-midscene.md)
- [apps/site/docs/en/changelog.mdx](apps/site/docs/en/changelog.mdx)
- [apps/site/docs/en/index.mdx](apps/site/docs/en/index.mdx)
- [apps/site/docs/en/introduction.mdx](apps/site/docs/en/introduction.mdx)
- [apps/site/docs/en/quick-start.mdx](apps/site/docs/en/quick-start.mdx)
- [apps/site/docs/public/images/chrome-web-store-badge.png](apps/site/docs/public/images/chrome-web-store-badge.png)
- [apps/site/docs/zh/awesome-midscene.md](apps/site/docs/zh/awesome-midscene.md)
- [apps/site/docs/zh/changelog.mdx](apps/site/docs/zh/changelog.mdx)
- [apps/site/docs/zh/index.mdx](apps/site/docs/zh/index.mdx)
- [apps/site/docs/zh/introduction.mdx](apps/site/docs/zh/introduction.mdx)
- [apps/site/docs/zh/quick-start.mdx](apps/site/docs/zh/quick-start.mdx)
- [apps/site/package.json](apps/site/package.json)
- [apps/site/rspress.config.ts](apps/site/rspress.config.ts)
- [apps/site/styles/index.css](apps/site/styles/index.css)
- [apps/site/theme/components/Banner.tsx](apps/site/theme/components/Banner.tsx)
- [apps/site/theme/components/ChromeExtensionButton.tsx](apps/site/theme/components/ChromeExtensionButton.tsx)
- [apps/site/theme/components/FeatureSections.tsx](apps/site/theme/components/FeatureSections.tsx)
- [apps/site/theme/i18n/enUS.ts](apps/site/theme/i18n/enUS.ts)
- [apps/site/theme/i18n/zhCN.ts](apps/site/theme/i18n/zhCN.ts)
- [apps/site/theme/index.tsx](apps/site/theme/index.tsx)
- [apps/site/theme/pages/index.tsx](apps/site/theme/pages/index.tsx)
- [apps/site/theme/tailwind.css](apps/site/theme/tailwind.css)
- [packages/cli/tests/unit-test/process-cache-config.test.ts](packages/cli/tests/unit-test/process-cache-config.test.ts)
- [packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts](packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents the structure, tooling, and conventions of the Midscene.js public documentation site. The site is a standalone application within the monorepo at `apps/site/` and covers all user-facing content published at `https://midscenejs.com/`.

This page covers the documentation website itself — its build system, page hierarchy, internationalization, and plugin architecture. For information about how the codebase is built and tested, see [10.1 Build System and Monorepo Management]() and [10.2 Testing Infrastructure and Quality Assurance]().

---

## Technology Stack

The documentation site is built with [Rspress](https://rspress.dev/), an MDX-based static site generator from the same web-infra-dev ecosystem as Rslib.

**Package location:** `apps/site/` [apps/site/package.json:2-2]()
**Entry point config:** `apps/site/rspress.config.ts` [apps/site/rspress.config.ts:43-43]()
**Package manifest:** `apps/site/package.json` [apps/site/package.json:1-35]()

| Concern | Tool / Version |
|---|---|
| SSG framework | `@rspress/core` 2.0.18 [apps/site/package.json:24-24]() |
| Content format | MDX (`.md` and `.mdx` files) |
| Styling | Tailwind CSS v4 [apps/site/package.json:32-33](), custom CSS at `apps/site/styles/index.css` [apps/site/styles/index.css:1-1]() |
| UI Framework | React 18.3.1 [apps/site/package.json:20-21]() |
| Build tools | `rspress dev`, `rspress build` [apps/site/package.json:7-8]() |

Sources: [apps/site/package.json:1-35](), [apps/site/rspress.config.ts:1-9]()

---

## Repository Layout

The documentation system separates content from theme logic, using standard Rspress directory conventions.

**Documentation site directory structure**

```mermaid
graph TD
    "root"["apps/site/"]
    "config"["rspress.config.ts"]
    "pkg"["package.json"]
    "docs"["docs/"]
    "en"["docs/en/"]
    "zh"["docs/zh/"]
    "theme"["theme/"]
    "pages"["theme/pages/index.tsx"]
    "components"["theme/components/"]
    "i18n"["theme/i18n/"]
    "styles"["apps/site/styles/index.css"]
    "tailwind"["theme/tailwind.css"]

    "root" --> "config"
    "root" --> "pkg"
    "root" --> "docs"
    "root" --> "theme"
    "root" --> "styles"
    "docs" --> "en"
    "docs" --> "zh"
    "theme" --> "pages"
    "theme" --> "components"
    "theme" --> "i18n"
    "theme" --> "tailwind"
```

Sources: [apps/site/rspress.config.ts:49-49](), [apps/site/package.json:1-35]()

---

## Rspress Configuration

The main configuration file is `apps/site/rspress.config.ts`, exported using `defineConfig` from `@rspress/core`.

### Core Settings

| Option | Value |
|---|---|
| `root` | `path.join(__dirname, 'docs')` [apps/site/rspress.config.ts:49-49]() |
| `title` | `Midscene - Vision-Driven UI Automation` [apps/site/rspress.config.ts:50-50]() |
| `description` | `AI-powered, vision-driven UI automation for every platform.` [apps/site/rspress.config.ts:51-51]() |
| `icon` | `/favicon.png` [apps/site/rspress.config.ts:52-52]() |
| `logo` | Light/Dark variants in `/midscene_with_text_*.png` [apps/site/rspress.config.ts:53-56]() |

Sources: [apps/site/rspress.config.ts:49-56]()

### Dynamic Data: GitHub Stars
The site dynamically fetches GitHub stars during the build process via `getGitHubStars` [apps/site/rspress.config.ts:44-47](). This data is displayed in the site banner using the `__MIDSCENE_GITHUB_STARS__` global variable [apps/site/theme/components/Banner.tsx:47-47]().

### Plugins
The architecture leverages several Rspress plugins to enhance SEO and AI discoverability.

**Plugin configuration table**

| Plugin | Package | Purpose |
|---|---|---|
| `pluginLlms` | `@rspress/plugin-llms` [apps/site/package.json:26-26]() | Generates LLM-friendly content formats [apps/site/rspress.config.ts:7-7]() |
| `pluginSitemap` | `@rspress/plugin-sitemap` [apps/site/package.json:27-27]() | Generates `sitemap.xml` for SEO [apps/site/rspress.config.ts:8-8]() |
| `pluginClientRedirects` | `@rspress/plugin-client-redirects` [apps/site/package.json:25-25]() | Handles legacy URL mapping [apps/site/rspress.config.ts:6-6]() |

Sources: [apps/site/rspress.config.ts:6-8](), [apps/site/package.json:25-27]()

---

## Internationalization (i18n)

The site provides comprehensive support for English (`en`) and Chinese (`zh`).

### Content and String Management
Documentation content is split between `docs/en/` and `docs/zh/`. UI strings for the theme are maintained in `theme/i18n/enUS.ts` [apps/site/theme/i18n/enUS.ts:1-125]() and `theme/i18n/zhCN.ts` [apps/site/theme/i18n/zhCN.ts:1-117](). The `ZH_CN` object uses TypeScript to ensure key parity with `EN_US` [apps/site/theme/i18n/zhCN.ts:3-3]().

**Sample i18n mapping**

| Key | English (`enUS.ts`) | Chinese (`zhCN.ts`) |
|---|---|---|
| `heroTitle` | `Midscene.js` [apps/site/theme/i18n/enUS.ts:7-7]() | `Midscene.js` [apps/site/theme/i18n/zhCN.ts:9-9]() |
| `platformWeb` | `Web` [apps/site/theme/i18n/enUS.ts:32-32]() | `Web` [apps/site/theme/i18n/zhCN.ts:32-32]() |
| `changelogLink` | `Details` [apps/site/theme/i18n/enUS.ts:4-4]() | `了解更多` [apps/site/theme/i18n/zhCN.ts:6-6]() |

Sources: [apps/site/theme/i18n/enUS.ts:1-125](), [apps/site/theme/i18n/zhCN.ts:1-117]()

---

## Custom Theme and UI Components

The documentation uses a custom theme to provide interactive elements and platform-specific showcases.

**Theme component hierarchy and data flow**

```mermaid
graph TD
    "theme/pages/index.tsx"["theme/pages/index.tsx"]
    "Banner"["Banner.tsx"]
    "FeatureSections"["FeatureSections.tsx"]
    "CTAButtons"["CTAButtons.tsx"]
    "TiltCard"["TiltCard.tsx"]
    "useI18n"["useI18n() Hook"]
    "enUS"["theme/i18n/enUS.ts"]
    "zhCN"["theme/i18n/zhCN.ts"]
    
    "theme/pages/index.tsx" --> "Banner"
    "theme/pages/index.tsx" --> "FeatureSections"
    "Banner" --> "CTAButtons"
    "Banner" --> "useI18n"
    "FeatureSections" --> "TiltCard"
    "FeatureSections" --> "useI18n"
    "useI18n" -.-> "enUS" & "zhCN"
```

### Key Components
- **Banner**: Displays hero text and real-time GitHub stats [apps/site/theme/components/Banner.tsx:35-62]().
- **FeatureSections**: Uses `TiltCard` to showcase platform support for Web, PC, and Mobile [apps/site/theme/components/FeatureSections.tsx:145-174]().
- **BenchmarkLinkCard**: Displays benchmark scores (like AndroidWorld) with custom styling for light and dark modes [apps/site/theme/components/FeatureSections.tsx:32-93]().

Sources: [apps/site/theme/components/FeatureSections.tsx:1-174](), [apps/site/theme/components/Banner.tsx:1-148]()

---

## Sidebar and Navigation Structure

The sidebar is configured in `rspress.config.ts` under `themeConfig.sidebar` [apps/site/rspress.config.ts:155-255]().

**Sidebar page-to-route mapping**

```mermaid
graph LR
    "root"["/"]
    "intro"["/introduction"]
    "quick-start"["/quick-start"]
    "skills"["/skills"]
    "model-strategy"["/model-strategy"]
    "playwright"["/integrate-with-playwright"]
    "android"["/platforms/android"]
    "ios"["/platforms/ios"]
    "desktop"["/platforms/desktop"]
    "yaml"["/yaml-script-runner"]

    "root" --> "intro" & "quick-start" & "skills"
    "root" --> "model-strategy"
    "root" --> "playwright"
    "root" --> "android"
    "root" --> "ios"
    "root" --> "desktop"
    "root" --> "yaml"
```

Sources: [apps/site/rspress.config.ts:156-255]()

---

## Content Organization

- **Introduction**: Describes Midscene as a vision-driven UI testing SDK that works from screenshots alone [apps/site/docs/en/introduction.mdx:3-15]().
- **Benchmarks**: Lists performance on AndroidWorld and MobileWorld benchmarks [apps/site/docs/en/introduction.mdx:41-48]().
- **Platform Docs**: Specific sections for Android, iOS, HarmonyOS, and Desktop automation [apps/site/rspress.config.ts:211-232]().
- **Awesome Midscene**: Curated list of community projects extending Midscene capabilities [apps/site/docs/en/awesome-midscene.md:1-10]().

Sources: [apps/site/docs/en/introduction.mdx:1-63](), [apps/site/docs/en/awesome-midscene.md:1-20]()

---

## Build and Dev Workflow

The documentation site is a workspace package named `doc` [apps/site/package.json:2-2]().

| Script | Command | Purpose |
|---|---|---|
| `dev` | `rspress dev` [apps/site/package.json:7-7]() | Local development with HMR |
| `build` | `rspress build && ./config_deploy.sh && node ./scripts/check-search-metadata.mjs` [apps/site/package.json:8-8]() | Production build and deployment prep, including search metadata check |
| `preview` | `rspress preview` [apps/site/package.json:9-9]() | Local preview of production build |

The build script sets `MIDSCENE_SITE_BUILD=true` to trigger strict GitHub star fetching [apps/site/package.json:8-8](). It also executes a metadata check for search consistency [apps/site/package.json:8-8]().

Sources: [apps/site/package.json:1-35](), [apps/site/rspress.config.ts:44-47]()

---

# Page: Environment Configuration and Model Setup

# Environment Configuration and Model Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/site/docs/en/common/setup-env.mdx](apps/site/docs/en/common/setup-env.mdx)
- [apps/site/docs/en/model-common-config.mdx](apps/site/docs/en/model-common-config.mdx)
- [apps/site/docs/en/model-config.mdx](apps/site/docs/en/model-config.mdx)
- [apps/site/docs/en/model-strategy.mdx](apps/site/docs/en/model-strategy.mdx)
- [apps/site/docs/zh/common/setup-env.mdx](apps/site/docs/zh/common/setup-env.mdx)
- [apps/site/docs/zh/model-common-config.mdx](apps/site/docs/zh/model-common-config.mdx)
- [apps/site/docs/zh/model-config.mdx](apps/site/docs/zh/model-config.mdx)
- [apps/site/docs/zh/model-strategy.mdx](apps/site/docs/zh/model-strategy.mdx)
- [packages/core/src/ai-model/service-caller/index.ts](packages/core/src/ai-model/service-caller/index.ts)
- [packages/core/tests/unit-test/agent-custom-model.test.ts](packages/core/tests/unit-test/agent-custom-model.test.ts)
- [packages/shared/src/env/constants.ts](packages/shared/src/env/constants.ts)
- [packages/shared/src/env/model-config-manager.ts](packages/shared/src/env/model-config-manager.ts)
- [packages/shared/src/env/parse-model-config.ts](packages/shared/src/env/parse-model-config.ts)
- [packages/shared/src/env/types.ts](packages/shared/src/env/types.ts)
- [packages/shared/tests/unit-test/env/decide-model.test.ts](packages/shared/tests/unit-test/env/decide-model.test.ts)
- [packages/shared/tests/unit-test/env/decide-sdk.test.ts](packages/shared/tests/unit-test/env/decide-sdk.test.ts)
- [packages/shared/tests/unit-test/env/global-config-manager.test.ts](packages/shared/tests/unit-test/env/global-config-manager.test.ts)
- [packages/shared/tests/unit-test/env/modle-config-manager.test.ts](packages/shared/tests/unit-test/env/modle-config-manager.test.ts)
- [packages/shared/tests/unit-test/env/parse.test.ts](packages/shared/tests/unit-test/env/parse.test.ts)

</details>



This document provides a comprehensive guide to configuring AI models in Midscene. It covers environment variables, programmatic configuration options, intent-based model routing, proxy setup, observability integration, and model-family-specific settings.

## Configuration Methods Overview

Midscene supports three ways to configure AI models, listed in order of precedence (highest to lowest):

1.  **Programmatic `modelConfig`**: Pass a configuration object to the `Agent` constructor [packages/shared/src/env/model-config-manager.ts:25-31]().
2.  **Environment Variables**: Set OS-level environment variables (e.g., `MIDSCENE_MODEL_API_KEY`) [packages/shared/src/env/types.ts:25-38]().
3.  **Legacy Environment Variables**: Backward-compatible variables (e.g., `OPENAI_API_KEY`) [packages/shared/src/env/types.ts:43-63]().

When `modelConfig` is provided at agent initialization, the `ModelConfigManager` handles these inputs by normalizing the object and prioritizing it over environment variables, entering an `isolatedMode` [packages/shared/src/env/model-config-manager.ts:39-41]().

Sources: [packages/core/src/ai-model/service-caller/index.ts:153-177](), [packages/shared/src/env/types.ts:1-155](), [packages/shared/src/env/model-config-manager.ts:11-31]()

## Environment Variable Structure

### Naming Convention and Intent Mapping

Midscene uses a three-tier naming system for environment variables to support multi-model strategies.

**Title: Variable Naming and Intent Mapping**
```mermaid
graph TB
    subgraph "Variable_Naming_Structure"
        ["Prefix"] --> ["Intent_Prefix<br/>(optional)"]
        ["Intent_Prefix<br/>(optional)"] --> ["Parameter_Name"]
    end
    
    subgraph "Intent_Prefixes"
        ["(none)"] -- "Default_Intent" --> ["Default_Group"]
        ["PLANNING_"] -- "Planning_Intent" --> ["Planning_Group"]
        ["INSIGHT_"] -- "Insight_Intent" --> ["Insight_Group"]
    end
    
    subgraph "Example_Variables"
        ["MIDSCENE_MODEL_API_KEY"]
        ["MIDSCENE_PLANNING_MODEL_API_KEY"]
        ["MIDSCENE_INSIGHT_MODEL_API_KEY"]
    end
```

The intent-based system allows different models to be used for different task types:
*   **Default Intent**: Used for general vision tasks (element location). Configured via `DEFAULT_MODEL_CONFIG_KEYS` [packages/shared/src/env/constants.ts:169-204]().
*   **Planning Intent**: Used for action planning in `aiAct()` method. Configured via `PLANNING_MODEL_CONFIG_KEYS` [packages/shared/src/env/constants.ts:131-166]().
*   **Insight Intent**: Used for unified VQA (Visual Question Answering), assertions, and data extraction. Configured via `INSIGHT_MODEL_CONFIG_KEYS` [packages/shared/src/env/constants.ts:94-129]().

Sources: [packages/shared/src/env/types.ts:98-155](), [packages/shared/src/env/constants.ts:94-242](), [apps/site/docs/en/model-config.mdx:43-110]()

### Environment Variable Categories

**Title: Environment Variable Categories and Scope**
```mermaid
graph LR
    subgraph "Basic_Runtime_Keys"
        ["MIDSCENE_DEBUG_MODE"]
        ["MIDSCENE_RUN_DIR"]
    end
    
    subgraph "Global_Configuration_Keys"
        ["MIDSCENE_CACHE"]
        ["MIDSCENE_LANGSMITH_DEBUG"]
        ["MIDSCENE_LANGFUSE_DEBUG"]
    end
    
    subgraph "Model_Configuration_Keys"
        ["MIDSCENE_MODEL_NAME"]
        ["MIDSCENE_MODEL_API_KEY"]
        ["MIDSCENE_MODEL_BASE_URL"]
        ["MIDSCENE_MODEL_FAMILY"]
        ["MIDSCENE_MODEL_TIMEOUT"]
        ["MIDSCENE_MODEL_HTTP_PROXY"]
    end
    
    ["MIDSCENE_MODEL_NAME"] -.->|Override_via<br/>modelConfig| ["Agent_Constructor"]
```

Sources: [packages/shared/src/env/types.ts:1-155](), [packages/shared/src/env/constants.ts:1-242]()

## Required Model Configuration

### Core Settings for Default Intent

The following variables must be set to configure a default AI model:

| Variable | Description | Example |
|----------|-------------|---------|
| `MIDSCENE_MODEL_API_KEY` | API authentication key | `"sk-abc123..."` |
| `MIDSCENE_MODEL_BASE_URL` | API endpoint URL | `"https://api.openai.com/v1"` |
| `MIDSCENE_MODEL_NAME` | Model identifier | `"gpt-4o"` or `"qwen3.7-plus"` |
| `MIDSCENE_MODEL_FAMILY` | Model family for coordinate handling | `"qwen3"`, `"doubao-seed"`, `"gpt-5"` |

The `MIDSCENE_MODEL_FAMILY` is critical because it determines how Midscene interprets bounding box coordinates returned by the model [packages/shared/src/env/parse-model-config.ts:87-91](). If missing or invalid, the system will throw an error [packages/shared/src/env/parse-model-config.ts:88-90]().

Sources: [apps/site/docs/en/model-config.mdx:10-21](), [packages/shared/src/env/types.ts:25-38](), [packages/shared/src/env/parse-model-config.ts:187-230]()

### Supported Model Families

Midscene supports a wide range of model families, each with specific coordinate system conventions.

**Title: Model Family Integration and Logic Dispatch**
```mermaid
graph TB
    subgraph "TModelFamily_Type_Values"
        ["qwen3"]
        ["doubao-seed"]
        ["gpt-5"]
        ["gemini"]
        ["vlm-ui-tars"]
    end
    
    subgraph "Logic_Entities"
        ["qwen3"] --> ["Legacy_detection_MIDSCENE_USE_QWEN3_VL"]
        ["vlm-ui-tars"] --> ["getUITarsModelVersion"]
        ["doubao-seed"] --> ["Legacy_detection_MIDSCENE_USE_DOUBAO_VISION"]
    end
    
    subgraph "Reasoning_Mapping"
        ["qwen3"] --> ["MIDSCENE_MODEL_REASONING_BUDGET"]
        ["doubao-seed"] --> ["MIDSCENE_MODEL_REASONING_EFFORT"]
        ["gpt-5"] --> ["MIDSCENE_MODEL_REASONING_EFFORT"]
    end
```

*   **Legacy Flag Mapping**: `legacyConfigToModelFamily` [packages/shared/src/env/parse-model-config.ts:98-140]() converts older flags like `MIDSCENE_USE_QWEN3_VL` to modern family strings.
*   **UI-TARS Versioning**: `getUITarsModelVersion` [packages/shared/src/env/parse-model-config.ts:64-80]() maps specific family strings to `UITarsModelVersion` enums.
*   **Newer Integrations**: Support for `qwen3` includes `qwen3.7-plus`, `qwen3.5-plus`, and `qwen3.6-plus` [apps/site/docs/en/model-common-config.mdx:98-100](). Doubao Seed 2.x models use the `doubao-seed` family [apps/site/docs/en/model-common-config.mdx:34-35]().

Sources: [packages/shared/src/env/parse-model-config.ts:1-140](), [packages/shared/src/env/types.ts:150-155](), [apps/site/docs/en/model-common-config.mdx:32-100]()

## Advanced Configuration Options

### Network and Proxy Configuration

Midscene supports both HTTP/HTTPS and SOCKS5 proxies for AI calls.

*   **HTTP Proxy**: Configured via `MIDSCENE_MODEL_HTTP_PROXY`. It uses `undici.ProxyAgent` in Node.js [packages/core/src/ai-model/service-caller/index.ts:201-215]().
*   **SOCKS Proxy**: Configured via `MIDSCENE_MODEL_SOCKS_PROXY`. It uses `fetch-socks.socksDispatcher` and supports SOCKS4/5 protocols with authentication [packages/core/src/ai-model/service-caller/index.ts:216-230]().
*   **URL Sanitization**: The `sanitizeProxyUrl` function [packages/core/src/ai-model/service-caller/index.ts:186-199] ensures passwords are masked (`****`) in debug logs.

Sources: [packages/core/src/ai-model/service-caller/index.ts:153-230](), [packages/shared/src/env/types.ts:22-23](), [apps/site/docs/en/model-config.mdx:57-58]()

### Reasoning and Thinking Configuration

For models supporting "thinking" or "reasoning" modes, Midscene provides a unified interface:

| Parameter | Environment Variable | Internal Mapping |
|-----------|----------------------|---------------------|
| **Enabled** | `MIDSCENE_MODEL_REASONING_ENABLED` | Native reasoning mode (true/false/default) [packages/shared/src/env/types.ts:34-35]() |
| **Effort** | `MIDSCENE_MODEL_REASONING_EFFORT` | `reasoning_effort` (Doubao/Gemini/GPT-5) [packages/shared/src/env/types.ts:32-33]() |
| **Budget** | `MIDSCENE_MODEL_REASONING_BUDGET` | `thinking_budget` (Qwen) [packages/shared/src/env/types.ts:36-37]() |

Midscene disables model-native thinking by default to improve stability [apps/site/docs/zh/model-config.mdx:79-80](). To enable it, explicitly set `MIDSCENE_MODEL_REASONING_ENABLED="true"` [apps/site/docs/en/model-config.mdx:86](). Specific models like `Qwen`, `Doubao`, and `GPT-5` map to their respective native parameters (e.g., `enable_thinking`, `thinking.type`, or `reasoning_effort`) [apps/site/docs/zh/model-config.mdx:89-97]().

Sources: [packages/shared/src/env/types.ts:32-37](), [packages/shared/src/env/parse-model-config.ts:233-241](), [apps/site/docs/en/model-config.mdx:78-109](), [apps/site/docs/zh/model-config.mdx:77-109]()

### Codex App Server Integration

Midscene supports an OAuth-based mode that reuses sessions from the Codex CLI, removing the need for an API Key [apps/site/docs/en/model-common-config.mdx:221-229]().

*   **Configuration**: Set `MIDSCENE_MODEL_BASE_URL="codex://app-server"`.
*   **Implementation**: Midscene communicates via `codex app-server` using `stdio` [apps/site/docs/en/model-common-config.mdx:234]().
*   **Functionality**: Handled via `callAIWithCodexAppServer` in the core service layer [packages/core/src/ai-model/service-caller/index.ts:47-49]().

Sources: [apps/site/docs/en/model-common-config.mdx:221-241](), [packages/core/src/ai-model/service-caller/index.ts:47-50]()

## Programmatic Configuration

### Using `modelConfig` Parameter

Developers can pass configuration directly to the `Agent` constructor. This is prioritized over environment variables.

```typescript
const agent = new Agent(page, {
  modelConfig: {
    MIDSCENE_MODEL_NAME: 'qwen3.7-plus',
    MIDSCENE_MODEL_API_KEY: 'test-key',
    MIDSCENE_MODEL_BASE_URL: 'https://api.sample.com/v1',
    MIDSCENE_MODEL_FAMILY: 'qwen3'
  }
});
```

The `ModelConfigManager` handles these inputs by normalizing the object into a string-based map [packages/shared/src/env/model-config-manager.ts:92-105]() and entering `isolatedMode` where environment variables are ignored [packages/shared/src/env/model-config-manager.ts:39-41]().

Sources: [packages/shared/src/env/model-config-manager.ts:11-105](), [apps/site/docs/en/model-common-config.mdx:7-11]()

### Custom OpenAI Client Hook

The `createOpenAIClient` hook allows developers to intercept and modify the OpenAI client initialization [packages/core/src/ai-model/service-caller/index.ts:178](). This is useful for adding custom headers via `openaiExtraConfig` or integrating with proprietary logging systems.

Sources: [packages/core/src/ai-model/service-caller/index.ts:153-178](), [packages/shared/src/env/model-config-manager.ts:23-31]()

## Observability Integration

Midscene provides built-in support for LLM observability platforms:

*   **LangSmith**: Enabled via `MIDSCENE_LANGSMITH_DEBUG=1`. It uses environment detection to wrap the client [packages/shared/src/env/types.ts:19]().
*   **Langfuse**: Enabled via `MIDSCENE_LANGFUSE_DEBUG=1`. It integrates with the service layer to observe AI calls [packages/shared/src/env/types.ts:20]().

Sources: [packages/core/src/ai-model/service-caller/index.ts:32-33](), [packages/shared/src/env/types.ts:19-20](), [apps/site/docs/en/model-config.mdx:142-149]()

## Debugging and Troubleshooting

### Debug Logging Switches

Use the `DEBUG` environment variable to expose internal processing details:

| Switch | Description |
|--------|-------------|
| `midscene:ai:config` | Logs details about model configuration parsing [packages/shared/src/env/parse-model-config.ts:197](). |
| `midscene:ai:call` | Prints full AI request and response details [packages/core/src/ai-model/service-caller/index.ts:183](). |
| `midscene:ai:call:proxy` | Prints proxy initialization details [packages/core/src/ai-model/service-caller/index.ts:184](). |

### Error Handling and JSON Parsing

When AI calls fail, Midscene throws an `AIResponseParseError` which preserves the `usage` info and the `rawResponse` [packages/core/src/ai-model/service-caller/index.ts:5-29](). 

The `parseModelResponseJson` utility is used to handle model responses, extracting JSON from code blocks and repairing malformed structures where possible [packages/core/src/ai-model/service-caller/index.ts:72-73]().

Sources: [packages/core/src/ai-model/service-caller/index.ts:5-29](), [packages/core/src/ai-model/service-caller/index.ts:72-73](), [packages/shared/src/env/parse-model-config.ts:197-200]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [apps/chrome-extension/static/manifest.json](apps/chrome-extension/static/manifest.json)
- [apps/site/docs/en/awesome-midscene.md](apps/site/docs/en/awesome-midscene.md)
- [apps/site/docs/en/changelog.mdx](apps/site/docs/en/changelog.mdx)
- [apps/site/docs/en/index.mdx](apps/site/docs/en/index.mdx)
- [apps/site/docs/en/model-config.mdx](apps/site/docs/en/model-config.mdx)
- [apps/site/docs/en/reference/index.mdx](apps/site/docs/en/reference/index.mdx)
- [apps/site/docs/zh/awesome-midscene.md](apps/site/docs/zh/awesome-midscene.md)
- [apps/site/docs/zh/changelog.mdx](apps/site/docs/zh/changelog.mdx)
- [apps/site/docs/zh/index.mdx](apps/site/docs/zh/index.mdx)
- [apps/site/docs/zh/model-config.mdx](apps/site/docs/zh/model-config.mdx)
- [apps/site/docs/zh/reference/index.mdx](apps/site/docs/zh/reference/index.mdx)
- [apps/site/package.json](apps/site/package.json)
- [apps/site/rspress.config.ts](apps/site/rspress.config.ts)
- [package.json](package.json)
- [packages/android-playground/package.json](packages/android-playground/package.json)
- [packages/android/package.json](packages/android/package.json)
- [packages/android/src/device.ts](packages/android/src/device.ts)
- [packages/android/src/scrcpy-device-adapter.ts](packages/android/src/scrcpy-device-adapter.ts)
- [packages/android/src/scrcpy-manager.ts](packages/android/src/scrcpy-manager.ts)
- [packages/android/src/visual-action-registry.ts](packages/android/src/visual-action-registry.ts)
- [packages/android/tests/unit-test/open-frame-source.test.ts](packages/android/tests/unit-test/open-frame-source.test.ts)
- [packages/android/tests/unit-test/page.test.ts](packages/android/tests/unit-test/page.test.ts)
- [packages/android/tests/unit-test/scrcpy-adapter.test.ts](packages/android/tests/unit-test/scrcpy-adapter.test.ts)
- [packages/android/tests/unit-test/scrcpy-manager.test.ts](packages/android/tests/unit-test/scrcpy-manager.test.ts)
- [packages/android/tests/unit-test/visual-action-registry.test.ts](packages/android/tests/unit-test/visual-action-registry.test.ts)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/tests/unit-test/process-cache-config.test.ts](packages/cli/tests/unit-test/process-cache-config.test.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/agent/agent.ts](packages/core/src/agent/agent.ts)
- [packages/core/src/agent/tasks.ts](packages/core/src/agent/tasks.ts)
- [packages/core/src/ai-model/prompt/extraction.ts](packages/core/src/ai-model/prompt/extraction.ts)
- [packages/core/src/ai-model/prompt/llm-locator.ts](packages/core/src/ai-model/prompt/llm-locator.ts)
- [packages/core/src/ai-model/prompt/llm-section-locator.ts](packages/core/src/ai-model/prompt/llm-section-locator.ts)
- [packages/core/src/ai-model/service-caller/index.ts](packages/core/src/ai-model/service-caller/index.ts)
- [packages/core/src/device/device-options.ts](packages/core/src/device/device-options.ts)
- [packages/core/src/device/index.ts](packages/core/src/device/index.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/tests/unit-test/agent-custom-model.test.ts](packages/core/tests/unit-test/agent-custom-model.test.ts)
- [packages/core/tests/unit-test/device-options.test.ts](packages/core/tests/unit-test/device-options.test.ts)
- [packages/core/tests/unit-test/extraction.test.ts](packages/core/tests/unit-test/extraction.test.ts)
- [packages/core/tests/unit-test/llm-planning.test.ts](packages/core/tests/unit-test/llm-planning.test.ts)
- [packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap](packages/core/tests/unit-test/prompt/__snapshots__/prompt.test.ts.snap)
- [packages/core/tests/unit-test/prompt/prompt.test.ts](packages/core/tests/unit-test/prompt/prompt.test.ts)
- [packages/core/tests/unit-test/tasks-null-data.test.ts](packages/core/tests/unit-test/tasks-null-data.test.ts)
- [packages/core/tests/unit-test/xml-parser.test.ts](packages/core/tests/unit-test/xml-parser.test.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/shared/src/env/constants.ts](packages/shared/src/env/constants.ts)
- [packages/shared/src/env/model-config-manager.ts](packages/shared/src/env/model-config-manager.ts)
- [packages/shared/src/env/parse-model-config.ts](packages/shared/src/env/parse-model-config.ts)
- [packages/shared/src/env/types.ts](packages/shared/src/env/types.ts)
- [packages/shared/tests/unit-test/env/decide-model.test.ts](packages/shared/tests/unit-test/env/decide-model.test.ts)
- [packages/shared/tests/unit-test/env/decide-sdk.test.ts](packages/shared/tests/unit-test/env/decide-sdk.test.ts)
- [packages/shared/tests/unit-test/env/global-config-manager.test.ts](packages/shared/tests/unit-test/env/global-config-manager.test.ts)
- [packages/shared/tests/unit-test/env/modle-config-manager.test.ts](packages/shared/tests/unit-test/env/modle-config-manager.test.ts)
- [packages/shared/tests/unit-test/env/parse.test.ts](packages/shared/tests/unit-test/env/parse.test.ts)
- [packages/visualizer/package.json](packages/visualizer/package.json)
- [packages/web-integration/package.json](packages/web-integration/package.json)
- [packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts](packages/web-integration/tests/unit-test/playwright-ai-fixture-cache.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page provides definitions for codebase-specific terms, jargon, and abbreviations used throughout the Midscene repository. It serves as a technical reference for onboarding engineers to understand the underlying implementation details and the relationship between high-level concepts and code entities.

## Core Concepts

### Agent
The central orchestrator in Midscene. It maintains the state of an automation session, including the device interface, task execution history, and reporting logic.
*   **Implementation**: `Agent` class in [packages/core/src/agent/agent.ts:146-148]().
*   **Key Role**: Coordinates between the `Service` (AI caller), `TaskExecutor`, and the `AbstractInterface` (Device). It also manages the `ModelConfigManager` for routing prompts to the correct AI models [packages/core/src/agent/agent.ts:209-209]().

### AbstractInterface
A contract that defines the required methods for any platform (Web, Android, iOS, Computer, etc.) to be compatible with the Midscene engine.
*   **Implementation**: `AbstractInterface` class in [packages/core/src/device/index.ts:172-220]().
*   **Usage**: Used by the Agent to perform actions like `screenshotBase64`, `actionSpace`, and `getUITree` without knowing the underlying platform implementation [packages/core/src/agent/agent.ts:149-149]().

### UIContext
A snapshot of the current state of the UI, typically containing a screenshot and, optionally, DOM/metadata information.
*   **Implementation**: `UIContext` abstract class in [packages/core/src/types.ts:146-183]().
*   **Data Flow**: Generated by the device interface and passed to the AI model to inform planning and localization. The Agent can "freeze" this context for consistent operations via `frozenUIContext` [packages/core/src/agent/agent.ts:214-214]().

Sources: [packages/core/src/agent/agent.ts:146-214](), [packages/core/src/types.ts:146-183](), [packages/core/src/device/index.ts:172-220]()

---

## AI & Planning Terms

### Planning Action
A high-level instruction generated by the AI model (e.g., "Click the login button") that needs to be decomposed into one or more atomic device actions.
*   **Implementation**: `PlanningAction` type in [packages/core/src/types.ts:30-30]() and imported in [packages/core/src/agent/agent.ts:30-30]().

### Replanning Cycle
The iterative process where the Agent sends the current state and goal to the AI, receives a plan, executes it, and then checks if the goal is met. If not, it "replans" based on the new state.
*   **Logic**: Managed within `TaskExecutor` [packages/core/src/agent/tasks.ts:99-114]() and governed by limits like `MIDSCENE_REPLANNING_CYCLE_LIMIT` [packages/core/src/agent/agent.ts:67-67]().

### Model Family
A categorization of AI models (e.g., `openai`, `gemini`, `doubao-seed`, `ui-tars`) used to determine prompt formatting and coordinate handling.
*   **Usage**: Checked to adjust agent behavior and coordinate transformations. For non-web contexts, Midscene enforces model family checks to ensure visual localization (VL) capabilities [packages/core/src/agent/agent.ts:243-247]().
*   **Definition**: `TModelFamily` type in [packages/shared/src/env/types.ts:11-11]().

### Intent
A semantic categorization of a model call (e.g., `planning`, `insight`, `default`) used to route the request to the most appropriate model configuration.
*   **Logic**: Routed via the `ModelConfigManager` using the `TIntent` type [packages/core/src/agent/agent.ts:68-69]().

### AIResponseParseError
A specialized error class used when the AI response cannot be parsed into the expected JSON format. It preserves usage metrics and the raw response for debugging.
*   **Implementation**: `AIResponseParseError` in [packages/core/src/ai-model/service-caller/index.ts:5-29]().

Sources: [packages/core/src/agent/agent.ts:30-247](), [packages/core/src/types.ts:30-30](), [packages/core/src/agent/tasks.ts:99-114](), [packages/core/src/ai-model/service-caller/index.ts:5-29]()

---

## Technical Mapping: Natural Language to Code

The following diagram bridges the gap between natural language commands and the internal code entities that handle them.

**Intent Processing Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["'Click the search bar'"]
    end

    subgraph "CodeEntitySpace"
        Agent_aiAct["Agent.aiAct()"]
        TaskBuilder["TaskBuilder"]
        TaskExecutor["TaskExecutor"]
        Service["Service"]
        DeviceAction_Tap["DeviceAction (Tap)"]
    end

    UserPrompt --> Agent_aiAct
    Agent_aiAct --> TaskBuilder
    TaskBuilder --> TaskExecutor
    TaskExecutor --> Service
    Service -- "AI Response (PlanningAction)" --> TaskExecutor
    TaskExecutor --> DeviceAction_Tap
```
Sources: [packages/core/src/agent/agent.ts:146-157](), [packages/core/src/agent/tasks.ts:99-154]()

---

## Infrastructure & Tooling

### Execution Dump
A serialized record of an automation run, including screenshots, AI prompts, responses, and action results. It is the data source for the Visualizer.
*   **Implementation**: `ExecutionDump` and `ReportActionDump` classes in [packages/core/src/types.ts:31-33]().
*   **Generation**: Produced by the `IReportGenerator` within the `Agent` [packages/core/src/agent/agent.ts:237-237]().

### Bridge Mode
A communication architecture that allows Midscene (running in Node.js) to control a browser via a Chrome Extension using Socket.IO.
*   **Implementation**: The `@midscene/web` package exports a `bridge-mode` entry point [packages/web-integration/package.json:22-26]() and a `bridge-mode-browser` entry point [packages/web-integration/package.json:28-32]().
*   **Documentation**: Detailed in the YAML configuration for web targets [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:238-239]().

### Observation Artifact
A standardized way to extract information from the UI context for AI processing.
*   **Implementation**: `ObservationArtifactAdapter` interface in [packages/core/src/agent/agent.ts:62-64]().

### Scrcpy
A tool used by Midscene to stream and control Android devices with low latency.
*   **Implementation**: Integrated via `ScrcpyDeviceAdapter` [packages/android/src/device.ts:50-52]() which manages the interaction with the scrcpy video stream to provide frame source capabilities [packages/android/src/device.ts:187-202](). The `scrcpy-server` binary is downloaded during the `prebuild` step for the `@midscene/android` package [packages/android/package.json:34-34]().

Sources: [packages/core/src/agent/agent.ts:237-237](), [packages/core/src/types.ts:31-33](), [packages/android/src/device.ts:50-202](), [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:238-239](), [packages/web-integration/package.json:22-32](), [packages/android/package.json:34-34]()

---

## Internal Data Flow

**Execution and Reporting Lifecycle**
```mermaid
sequenceDiagram
    participant U as "User/Script"
    participant A as "Agent"
    participant TE as "TaskExecutor"
    participant D as "Device (AbstractInterface)"
    participant RG as "ReportGenerator"

    U->>A: "aiAct('Search for Midscene')"
    A->>TE: "execute(tasks)"
    TE->>D: "screenshotBase64()"
    D-->>TE: "Base64Image"
    TE->>RG: "recordStep(context)"
    TE->>A: "callAI(prompt, context)"
    A-->>TE: "ActionPlan"
    TE->>D: "tap(x, y)"
    TE->>RG: "recordAction(result)"
    RG->>A: "updateDump()"
    A->>U: "Final Result"
```
Sources: [packages/core/src/agent/agent.ts:146-203](), [packages/core/src/agent/tasks.ts:99-214](), [packages/core/src/types.ts:31-33]()

---

## Abbreviations Table

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **VLM / VL** | Visual Language Model | AI models that can process both text and images. | [packages/core/src/agent/agent.ts:247-247]() |
| **CDP** | Chrome DevTools Protocol | Protocol used to communicate with Chromium-based browsers. | [apps/site/docs/en/automate-with-scripts-in-yaml.mdx:236-236]() |
| **ADB** | Android Debug Bridge | Command-line tool used to communicate with Android devices. | [packages/android/src/device.ts:42-43]() |
| **BBox** | Bounding Box | Coordinates (left, top, width, height) defining an element's area. | [packages/core/src/types.ts:73-75]() |
| **YADB** | Yet Another ADB | A high-performance ADB implementation used for text input. | [packages/android/src/device.ts:71-73]() |
| **IME** | Input Method Editor | Software component that enables users to enter text in different languages. | [packages/android/src/device.ts:30-30]() |

Sources: [packages/core/src/agent/agent.ts](), [packages/android/src/device.ts](), [packages/core/src/types.ts](), [apps/site/docs/en/automate-with-scripts-in-yaml.mdx]()