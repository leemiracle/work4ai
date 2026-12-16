<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobilerun · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/pyproject.toml](compat/pyproject.toml)
- [mobilerun/agent/droid/droid_agent.py](mobilerun/agent/droid/droid_agent.py)
- [mobilerun/agent/executor/executor_agent.py](mobilerun/agent/executor/executor_agent.py)
- [mobilerun/agent/fast_agent/fast_agent.py](mobilerun/agent/fast_agent/fast_agent.py)
- [mobilerun/agent/manager/manager_agent.py](mobilerun/agent/manager/manager_agent.py)
- [mobilerun/agent/manager/stateless_manager_agent.py](mobilerun/agent/manager/stateless_manager_agent.py)
- [mobilerun/agent/utils/oauth/anthropic_oauth_llm.py](mobilerun/agent/utils/oauth/anthropic_oauth_llm.py)
- [mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py](mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py)
- [mobilerun/agent/utils/oauth/openai_oauth_llm.py](mobilerun/agent/utils/oauth/openai_oauth_llm.py)
- [mobilerun/cli/doctor.py](mobilerun/cli/doctor.py)
- [mobilerun/config_example.yaml](mobilerun/config_example.yaml)
- [mobilerun/config_manager/config_manager.py](mobilerun/config_manager/config_manager.py)
- [mobilerun/mcp/adapter.py](mobilerun/mcp/adapter.py)
- [mobilerun/portal.py](mobilerun/portal.py)
- [mobilerun/telemetry/tracker.py](mobilerun/telemetry/tracker.py)
- [mobilerun/tools/driver/__init__.py](mobilerun/tools/driver/__init__.py)
- [mobilerun/tools/driver/visual_remote.py](mobilerun/tools/driver/visual_remote.py)
- [mobilerun/tools/helpers/__init__.py](mobilerun/tools/helpers/__init__.py)
- [mobilerun/tools/ui/state.py](mobilerun/tools/ui/state.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_visual_remote_connection.py](tests/test_visual_remote_connection.py)
- [uv.lock](uv.lock)

</details>



This glossary defines the core technical terms, domain concepts, and architectural components used within the `mobilerun` codebase. It serves as a reference for developers to map high-level descriptions to specific code entities.

## Core System Concepts

### MobileAgent (DroidAgent)
The top-level orchestration engine that implements a `llama-index` `Workflow`. It manages the lifecycle of a task, coordinating between reasoning agents or direct execution agents.
*   **Implementation:** `MobileAgent` class in [mobilerun/agent/droid/droid_agent.py:123-164]().
*   **Data Flow:** Receives a `goal` (instruction) and manages the `MobileAgentState` throughout the workflow.
*   **Modes:** Supports `reasoning=True` (Manager/Executor loop) and `reasoning=False` (FastAgent direct execution) [mobilerun/agent/droid/droid_agent.py:127-130]().

### MobileAgentState
The shared, mutable state object passed between workflow steps. It stores the execution history, current plan, errors, and custom variables.
*   **Implementation:** `MobileAgentState` class in [mobilerun/agent/droid/state.py]().
*   **Key Fields:** `instruction`, `action_history`, `summary_history`, `last_ui_state`, and `custom_variables` [mobilerun/agent/droid/droid_agent.py:167-180]().

### Reasoning Mode vs. Fast Mode
*   **Reasoning Mode:** A dual-agent architecture where a `ManagerAgent` creates high-level plans/subgoals and an `ExecutorAgent` translates those subgoals into tool calls [mobilerun/agent/droid/droid_agent.py:7-8]().
*   **Fast Mode:** Uses `FastAgent`, which employs a ReAct-style loop with XML-based tool calling for immediate execution without a separate planning stage [mobilerun/agent/fast_agent/fast_agent.py:1-6]().

---

## Agent Roles

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ManagerAgent** | Responsible for analyzing UI state, creating plans, tracking progress, and deciding task completion. | [mobilerun/agent/manager/manager_agent.py:64-73]() |
| **ExecutorAgent** | Receives subgoals from the Manager and executes specific tools (tap, swipe, etc.) to achieve them. | [mobilerun/agent/executor/executor_agent.py]() |
| **FastAgent** | A high-speed agent that uses an XML protocol (`<function_calls>`) to interact with the device. | [mobilerun/agent/fast_agent/fast_agent.py:59-65]() |
| **StatelessManagerAgent** | A variant of the Manager that does not rely on local workflow context, often used for specific sub-tasks. | [mobilerun/agent/manager/stateless_manager_agent.py]() |

---

## Device & Driver Abstractions

### DeviceDriver
The hardware abstraction layer. Every platform (Android, iOS, Visual Remote) must implement this interface to provide basic actions like `screenshot`, `tap`, and `swipe`.
*   **Base Class:** `DeviceDriver` in [mobilerun/tools/driver/base.py]().
*   **Android:** `AndroidDriver` uses ADB and the Portal APK [mobilerun/tools/driver/android.py]().
*   **iOS:** `IOSDriver` communicates via HTTP to an iOS portal [mobilerun/tools/driver/ios.py]().
*   **Visual Remote:** `VisualRemoteDriver` connects to a remote HTTP server (e.g., a browser-based emulator) [mobilerun/tools/driver/visual_remote.py:83-87]().

### Portal
A companion application installed on the mobile device that provides deep accessibility access and high-performance screen capture.
*   **Android Package:** `com.mobilerun.portal` [mobilerun/portal.py:32]().
*   **Communication:** Uses a dual-channel approach: TCP for commands and a Content Provider for large data transfers [mobilerun/portal.py:4-7]().

### UIState
A structured representation of the device screen, including the accessibility tree, element coordinates, and metadata.
*   **Implementation:** `UIState` in [mobilerun/tools/ui/state.py]().
*   **Resolution:** Used to map textual element descriptions to precise `(x, y)` pixel coordinates [mobilerun/tools/ui/state.py]().

---

## System Architecture Diagrams

### Workflow Execution Flow
This diagram shows how `MobileAgent` routes events based on the reasoning configuration.

**Logic to Code Entity Mapping**
```mermaid
graph TD
    Start["StartEvent (User Goal)"] --> Init["MobileAgent.__init__"]
    Init --> Resolve["MobileAgent.start_handler"]
    
    subgraph "Reasoning Mode (reasoning=True)"
        Resolve --> Manager["ManagerAgent.run"]
        Manager --> Plan["ManagerPlanEvent"]
        Plan --> Executor["ExecutorAgent.run"]
        Executor --> Result["ExecutorResultEvent"]
        Result --> Manager
    end
    
    subgraph "Fast Mode (reasoning=False)"
        Resolve --> Fast["FastAgent.run"]
        Fast --> FastResult["FastAgentResultEvent"]
    end
    
    Manager -- "Stop Signal" --> Stop["StopEvent"]
    FastResult --> Stop
    
    Sources["Sources: [mobilerun/agent/droid/droid_agent.py:123-164](), [mobilerun/agent/fast_agent/fast_agent.py:59-65]()"]
```

### Driver and State Provider Hierarchy
Maps the relationship between the hardware drivers and the UI state extraction logic.

**Natural Language to Code Entity Space**
```mermaid
graph LR
    subgraph "Driver Layer"
        AD["AndroidDriver"]
        ID["IOSDriver"]
        VRD["VisualRemoteDriver"]
    end

    subgraph "State Providers (UI Extraction)"
        ASP["AndroidStateProvider"]
        ISP["IOSStateProvider"]
        SOSP["ScreenshotOnlyStateProvider"]
    end

    subgraph "Data Entities"
        UIS["UIState (Coordinates/Tree)"]
    end

    AD --> ASP
    ID --> ISP
    VRD --> SOSP
    
    ASP --> UIS
    ISP --> UIS
    SOSP --> UIS

    Sources["Sources: [mobilerun/agent/droid/droid_agent.py:78-92](), [mobilerun/tools/ui/screenshot_provider.py](), [mobilerun/tools/ui/state.py]()"]
```

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ADB** | Android Debug Bridge. The underlying protocol used by `AndroidDriver`. | [mobilerun/tools/driver/android.py]() |
| **App Card** | Metadata/context about a specific app (deep links, common UI paths) injected into prompts. | [mobilerun/app_cards/app_card_provider.py:110-115]() |
| **MCP** | Model Context Protocol. Integration that allows the agent to use external tools via an MCP server. | [mobilerun/mcp/adapter.py:68-70]() |
| **PKCE** | Proof Key for Code Exchange. Used in OAuth flows for Gemini, OpenAI, and Anthropic. | [mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py:55-59]() |
| **ReAct** | Reasoning and Acting. The loop used by `FastAgent` (Thought -> Action -> Observation). | [mobilerun/agent/fast_agent/fast_agent.py:62]() |
| **ToolRegistry** | A central repository of all functions available to the agent (tap, swipe, open_app). | [mobilerun/agent/utils/signatures.py:49]() |
| **Trajectory** | A recorded sequence of actions and states, often saved as a JSON file for replay or training. | [mobilerun/agent/trajectory.py:43]() |
| **Vision Only** | A mode where the agent relies strictly on screenshots and coordinate grids, ignoring the accessibility tree. | [mobilerun/agent/droid/droid_agent.py:110-115]() |

---

## Configuration & Credentials

### MobileConfig
The root configuration object, typically loaded from `config.yaml`. It contains sub-configs for agents, devices, tools, and tracing.
*   **Implementation:** `MobileConfig` in [mobilerun/config_manager/config_manager.py:61]().

### CredentialManager
An interface for managing secrets (API keys, OAuth tokens). The `FileCredentialManager` implementation reads from `credentials.yaml`.
*   **Implementation:** `CredentialManager` and `FileCredentialManager` in [mobilerun/credential_manager.py:66]().
*   **OAuth Paths:** Specific paths for Gemini, OpenAI, and Anthropic tokens are managed in `credential_paths.py` [mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py:30]().

### PromptResolver
Dynamically resolves Jinja2 templates for system and user prompts, allowing for runtime overrides and variable injection.
*   **Implementation:** `PromptResolver` in [mobilerun/agent/utils/prompt_resolver.py:48]().
*   **Loading:** Uses `PromptLoader` to fetch templates from the filesystem [mobilerun/config_manager/prompt_loader.py:49]().

Sources: [mobilerun/agent/droid/droid_agent.py](), [mobilerun/agent/fast_agent/fast_agent.py](), [mobilerun/agent/manager/manager_agent.py](), [mobilerun/portal.py](), [mobilerun/tools/ui/state.py](), [mobilerun/agent/utils/oauth/gemini_oauth_code_assist_llm.py]().