<!-- source: DeepWiki mcp.deepwiki.com · repo web-infra-dev/midscene · page 2 System Architecture · fetched 2026-11-13 -->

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

