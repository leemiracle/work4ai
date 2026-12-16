<!-- source: DeepWiki mcp.deepwiki.com · repo Skyvern-AI/skyvern · page 9 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/forge/sdk/artifact/manager.py](skyvern/forge/sdk/artifact/manager.py)
- [skyvern/forge/sdk/artifact/models.py](skyvern/forge/sdk/artifact/models.py)
- [skyvern/forge/sdk/artifact/storage/azure.py](skyvern/forge/sdk/artifact/storage/azure.py)
- [skyvern/forge/sdk/artifact/storage/base.py](skyvern/forge/sdk/artifact/storage/base.py)
- [skyvern/forge/sdk/artifact/storage/gcs.py](skyvern/forge/sdk/artifact/storage/gcs.py)
- [skyvern/forge/sdk/artifact/storage/local.py](skyvern/forge/sdk/artifact/storage/local.py)
- [skyvern/forge/sdk/artifact/storage/s3.py](skyvern/forge/sdk/artifact/storage/s3.py)
- [skyvern/forge/sdk/routes/browser_sessions.py](skyvern/forge/sdk/routes/browser_sessions.py)
- [skyvern/forge/sdk/schemas/persistent_browser_sessions.py](skyvern/forge/sdk/schemas/persistent_browser_sessions.py)
- [skyvern/schemas/browser_sessions.py](skyvern/schemas/browser_sessions.py)
- [skyvern/webeye/default_persistent_sessions_manager.py](skyvern/webeye/default_persistent_sessions_manager.py)
- [skyvern/webeye/persistent_sessions_manager.py](skyvern/webeye/persistent_sessions_manager.py)
- [skyvern/webeye/schemas.py](skyvern/webeye/schemas.py)
- [skyvern/webeye/video_utils.py](skyvern/webeye/video_utils.py)
- [tests/unit/forge/sdk/routes/test_browser_sessions.py](tests/unit/forge/sdk/routes/test_browser_sessions.py)
- [tests/unit/test_browser_session_download_artifacts.py](tests/unit/test_browser_session_download_artifacts.py)
- [tests/unit/test_browser_session_recording_artifacts.py](tests/unit/test_browser_session_recording_artifacts.py)
- [tests/unit/test_downloaded_files_artifact_urls.py](tests/unit/test_downloaded_files_artifact_urls.py)
- [tests/unit/test_persistent_session_reaper.py](tests/unit/test_persistent_session_reaper.py)
- [tests/unit/test_self_host_artifact_url_fallback.py](tests/unit/test_self_host_artifact_url_fallback.py)
- [tests/unit/test_step_archive_accumulator.py](tests/unit/test_step_archive_accumulator.py)
- [tests/unit/test_video_utils.py](tests/unit/test_video_utils.py)
- [tests/unit/webeye/test_browser_session_response.py](tests/unit/webeye/test_browser_session_response.py)

</details>



This page provides a high-level overview of Skyvern's advanced capabilities that extend the core automation engine. These features enable intelligent multi-turn interactions, state persistence, and complex artifact management.

The advanced features of Skyvern include:
- **Persistent Browser Sessions and Profiles** ([Persistent Browser Sessions and Profiles](#9.1)): Managing long-lived browser contexts and authenticated states.
- **Artifact Collection and Storage** ([Artifact Collection and Storage](#9.2)): Handling screenshots, video recordings, and network logs across various storage backends.
- **TaskV2 and Dynamic Workflow Generation** ([TaskV2 and Dynamic Workflow Generation](#9.3)): The "Cruise" system for autonomous, LLM-driven planning and execution.
- **Multi-Field TOTP and Credential Management** ([Multi-Field TOTP and Credential Management](#9.4)): Secure vault integration and complex auth sequences.
- **Workflow Copilot** ([Workflow Copilot](#9.5)): An AI-powered assistant for building and debugging workflows.

## Feature Architecture

Advanced features integrate with the core engine by wrapping the agent loop with additional context, persistence layers, and enforcement logic.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserGoal["User Goal / Chat Input"]
        Copilot["Workflow Copilot Agent"]
    end
    
    subgraph "Code Entity Space"
        Agent["agent.py: run_copilot_agent"]
        Context["context.py: CopilotContext"]
        Enforcement["enforcement.py: _check_enforcement"]
        Tools["tools.py: function_tool definitions"]
    end
    
    subgraph "Persistence & Infrastructure"
        PBS["persistent_sessions_manager.py: PersistentSessionsManager"]
        Vault["CredentialVaultService"]
        Storage["manager.py: ArtifactManager"]
    end
    
    UserGoal --> Copilot
    Copilot --> Agent
    Agent --> Context
    Agent --> Enforcement
    Agent --> Tools
    
    Tools --> PBS
    Tools --> Vault
    Tools --> Storage
```

**Diagram: Advanced Features Bridge**  
Sources: [skyvern/forge/sdk/copilot/agent.py:1-100](), [skyvern/forge/sdk/copilot/tools.py:1-100](), [skyvern/webeye/persistent_sessions_manager.py:22-50](), [skyvern/forge/sdk/artifact/manager.py:40-100]()

## Persistent Browser Sessions and Profiles
Skyvern supports persistent browser environments that survive beyond a single workflow execution. This is managed by the `PersistentSessionsManager` protocol [skyvern/webeye/persistent_sessions_manager.py:22-192]().

- **Session Lifecycle**: Sessions can be created, occupied, and released via the API [skyvern/forge/sdk/routes/browser_sessions.py:172-200]().
- **Profiles**: Authenticated states (cookies, local storage) are preserved. A session persists its profile at teardown if `generate_browser_profile` is set or a `browser_profile_id` is reused [skyvern/forge/sdk/schemas/persistent_browser_sessions.py:137-144]().
- **Persistence**: Managed via the `PersistentBrowserSession` model [skyvern/forge/sdk/schemas/persistent_browser_sessions.py:67-113]().

For details, see [Persistent Browser Sessions and Profiles](#9.1).

## Artifact Collection and Storage
The system automatically captures evidence of every action taken by the agent. This is orchestrated by the `ArtifactManager` [skyvern/forge/sdk/artifact/manager.py:40-70]() and stored via pluggable backends like S3, Azure, or Local storage.

| Artifact Type | Code Entity | Purpose |
| :--- | :--- | :--- |
| Screenshots | `ArtifactType.SCREENSHOT_LLM` | Visual state for LLM reasoning [skyvern/forge/sdk/artifact/models.py:27-27]() |
| Recordings | `ArtifactType.RECORDING` | Video playback of the automation [skyvern/forge/sdk/artifact/models.py:11-11]() |
| HAR Logs | `ArtifactType.HAR` | Network request/response inspection [skyvern/forge/sdk/artifact/models.py:60-60]() |
| Step Archives | `ArtifactType.STEP_ARCHIVE` | Bundled artifacts per execution step [skyvern/forge/sdk/artifact/models.py:68-69]() |

Sources: [skyvern/forge/sdk/artifact/models.py:10-80](), [skyvern/forge/sdk/artifact/storage/s3.py:66-100](), [skyvern/forge/sdk/artifact/storage/azure.py:63-90](), [skyvern/forge/sdk/artifact/storage/local.py:50-80]()

For details, see [Artifact Collection and Storage](#9.2).

## TaskV2 and Dynamic Workflow Generation
TaskV2 (internally referred to as "Cruise") is an iterative planning system where the LLM dynamically builds the plan based on live page evidence.

- **Iterative Planning**: Uses `Thought` and `TaskV2` schemas to track autonomous progress [skyvern/forge/sdk/schemas/task_v2.py:1-50]().
- **Shadow Workflows**: Dynamically generates workflow blocks based on observed DOM structures.
- **Deep Thinking**: Leverages reasoning budgets to handle complex navigation and error recovery.

For details, see [TaskV2 and Dynamic Workflow Generation](#9.3).

## Multi-Field TOTP and Credential Management
Skyvern provides a secure vault for managing sensitive information and handling complex authentication flows.

- **Credential Vault**: Integrates with external providers and internal secret management.
- **TOTP Handling**: Supports multi-field sequences where credentials and codes must be entered across multiple pages.
- **Redaction**: The `ArtifactManager` automatically redacts secrets from text-based artifacts (HTML, Logs, HAR) before storage [skyvern/forge/sdk/artifact/manager.py:101-125]().

Sources: [skyvern/forge/sdk/artifact/manager.py:101-125](), [skyvern/forge/sdk/artifact/models.py:127-133]()

For details, see [Multi-Field TOTP and Credential Management](#9.4).

## Workflow Copilot
The Workflow Copilot is a specialized agent designed to help developers build and fix workflows through a chat interface.

```mermaid
sequenceDiagram
    participant User
    participant Agent as agent.py:run_copilot_agent
    participant Policy as request_policy.py
    participant Tool as tools.py:update_and_run_blocks
    participant Browser as BrowserState

    User->>Agent: "Add a login step to this site"
    Agent->>Policy: Validate request (check for raw secrets)
    Policy-->>Agent: Request Valid
    Agent->>Tool: Execute "Build-Test-Fix" loop
    Tool->>Browser: Navigate & Inspect
    Browser-->>Tool: Page Evidence (DOM/Screenshot)
    Tool-->>Agent: Test Results
    Agent->>User: "I've added the login block. Here is the draft."
```

**Diagram: Copilot Multi-turn Loop**  
Sources: [skyvern/forge/sdk/copilot/agent.py:1-200](), [skyvern/forge/sdk/copilot/tools.py:1-200](), [skyvern/webeye/browser_state.py:1-50]()

- **Build-Test-Fix**: The copilot automatically attempts to run the blocks it writes to verify they work [skyvern/forge/sdk/copilot/agent.py:141-156]().
- **Enforcement Nudges**: System-level prompts that ensure the agent follows safety and reliability policies [skyvern/forge/sdk/copilot/enforcement.py:19-41]().
- **Grounding**: Ensures the agent only authors blocks based on what it actually "sees" on the page via composition evidence [skyvern/forge/sdk/copilot/composition_evidence.py:1-50]().

For details, see [Workflow Copilot](#9.5).

---

