<!-- source: DeepWiki mcp.deepwiki.com · repo Skyvern-AI/skyvern · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alembic/versions/2026_08_22_2203-fd23c7ac01d0_add_run_id_to_uploaded_files.py](alembic/versions/2026_08_22_2203-fd23c7ac01d0_add_run_id_to_uploaded_files.py)
- [fern/getting-started/quickstart.mdx](fern/getting-started/quickstart.mdx)
- [fern/images/quickstart/quickstart_prompt.png](fern/images/quickstart/quickstart_prompt.png)
- [fern/images/quickstart/quickstart_task_live.png](fern/images/quickstart/quickstart_task_live.png)
- [fern/introduction.mdx](fern/introduction.mdx)
- [fern/running-tasks/proxy-location.mdx](fern/running-tasks/proxy-location.mdx)
- [fern/running-tasks/run-tasks.mdx](fern/running-tasks/run-tasks.mdx)
- [fern/workflows/run-workflows.mdx](fern/workflows/run-workflows.mdx)
- [skyvern-frontend/src/util/geoData.ts](skyvern-frontend/src/util/geoData.ts)
- [skyvern/__init__.py](skyvern/__init__.py)
- [skyvern/client/types/proxy_location.py](skyvern/client/types/proxy_location.py)
- [skyvern/config.py](skyvern/config.py)
- [skyvern/constants.py](skyvern/constants.py)
- [skyvern/core/script_generations/generate_script.py](skyvern/core/script_generations/generate_script.py)
- [skyvern/core/script_generations/script_skyvern_page.py](skyvern/core/script_generations/script_skyvern_page.py)
- [skyvern/core/script_generations/skyvern_page.py](skyvern/core/script_generations/skyvern_page.py)
- [skyvern/core/script_generations/transform_workflow_run.py](skyvern/core/script_generations/transform_workflow_run.py)
- [skyvern/exceptions.py](skyvern/exceptions.py)
- [skyvern/forge/agent.py](skyvern/forge/agent.py)
- [skyvern/forge/agent_functions.py](skyvern/forge/agent_functions.py)
- [skyvern/forge/sdk/api/llm/api_handler_factory.py](skyvern/forge/sdk/api/llm/api_handler_factory.py)
- [skyvern/forge/sdk/api/llm/config_registry.py](skyvern/forge/sdk/api/llm/config_registry.py)
- [skyvern/forge/sdk/api/llm/models.py](skyvern/forge/sdk/api/llm/models.py)
- [skyvern/forge/sdk/copilot/agent.py](skyvern/forge/sdk/copilot/agent.py)
- [skyvern/forge/sdk/copilot/build_test_outcome.py](skyvern/forge/sdk/copilot/build_test_outcome.py)
- [skyvern/forge/sdk/copilot/code_block_preflight.py](skyvern/forge/sdk/copilot/code_block_preflight.py)
- [skyvern/forge/sdk/copilot/code_block_synthesis.py](skyvern/forge/sdk/copilot/code_block_synthesis.py)
- [skyvern/forge/sdk/copilot/completion_criteria_store.py](skyvern/forge/sdk/copilot/completion_criteria_store.py)
- [skyvern/forge/sdk/copilot/completion_verification.py](skyvern/forge/sdk/copilot/completion_verification.py)
- [skyvern/forge/sdk/copilot/context.py](skyvern/forge/sdk/copilot/context.py)
- [skyvern/forge/sdk/copilot/enforcement.py](skyvern/forge/sdk/copilot/enforcement.py)
- [skyvern/forge/sdk/copilot/mcp_adapter.py](skyvern/forge/sdk/copilot/mcp_adapter.py)
- [skyvern/forge/sdk/copilot/request_policy.py](skyvern/forge/sdk/copilot/request_policy.py)
- [skyvern/forge/sdk/copilot/runtime.py](skyvern/forge/sdk/copilot/runtime.py)
- [skyvern/forge/sdk/copilot/tools/__init__.py](skyvern/forge/sdk/copilot/tools/__init__.py)
- [skyvern/forge/sdk/copilot/tools/completion.py](skyvern/forge/sdk/copilot/tools/completion.py)
- [skyvern/forge/sdk/copilot/tools/mcp_hooks.py](skyvern/forge/sdk/copilot/tools/mcp_hooks.py)
- [skyvern/forge/sdk/copilot/tools/run_execution.py](skyvern/forge/sdk/copilot/tools/run_execution.py)
- [skyvern/forge/sdk/copilot/tools/scouting.py](skyvern/forge/sdk/copilot/tools/scouting.py)
- [skyvern/forge/sdk/copilot/tools/workflow_update.py](skyvern/forge/sdk/copilot/tools/workflow_update.py)
- [skyvern/forge/sdk/core/rate_limiter.py](skyvern/forge/sdk/core/rate_limiter.py)
- [skyvern/forge/sdk/core/skyvern_context.py](skyvern/forge/sdk/core/skyvern_context.py)
- [skyvern/forge/sdk/db/CLAUDE.md](skyvern/forge/sdk/db/CLAUDE.md)
- [skyvern/forge/sdk/db/id.py](skyvern/forge/sdk/db/id.py)
- [skyvern/forge/sdk/db/models.py](skyvern/forge/sdk/db/models.py)
- [skyvern/forge/sdk/db/repositories/uploaded_files.py](skyvern/forge/sdk/db/repositories/uploaded_files.py)
- [skyvern/forge/sdk/db/utils.py](skyvern/forge/sdk/db/utils.py)
- [skyvern/forge/sdk/executor/async_executor.py](skyvern/forge/sdk/executor/async_executor.py)
- [skyvern/forge/sdk/routes/agent_protocol.py](skyvern/forge/sdk/routes/agent_protocol.py)
- [skyvern/forge/sdk/routes/sdk.py](skyvern/forge/sdk/routes/sdk.py)
- [skyvern/forge/sdk/schemas/files.py](skyvern/forge/sdk/schemas/files.py)
- [skyvern/forge/sdk/schemas/task_v2.py](skyvern/forge/sdk/schemas/task_v2.py)
- [skyvern/forge/sdk/schemas/tasks.py](skyvern/forge/sdk/schemas/tasks.py)
- [skyvern/forge/sdk/services/oauth_consent.py](skyvern/forge/sdk/services/oauth_consent.py)
- [skyvern/forge/sdk/workflow/context_manager.py](skyvern/forge/sdk/workflow/context_manager.py)
- [skyvern/forge/sdk/workflow/models/block.py](skyvern/forge/sdk/workflow/models/block.py)
- [skyvern/forge/sdk/workflow/models/parameter.py](skyvern/forge/sdk/workflow/models/parameter.py)
- [skyvern/forge/sdk/workflow/models/workflow.py](skyvern/forge/sdk/workflow/models/workflow.py)
- [skyvern/forge/sdk/workflow/service.py](skyvern/forge/sdk/workflow/service.py)
- [skyvern/library/__init__.py](skyvern/library/__init__.py)
- [skyvern/schemas/docs/doc_strings.py](skyvern/schemas/docs/doc_strings.py)
- [skyvern/schemas/llm.py](skyvern/schemas/llm.py)
- [skyvern/schemas/runs.py](skyvern/schemas/runs.py)
- [skyvern/services/block_service.py](skyvern/services/block_service.py)
- [skyvern/services/run_service.py](skyvern/services/run_service.py)
- [skyvern/services/script_service.py](skyvern/services/script_service.py)
- [skyvern/services/task_v1_service.py](skyvern/services/task_v1_service.py)
- [skyvern/services/task_v2_service.py](skyvern/services/task_v2_service.py)
- [skyvern/services/workflow_service.py](skyvern/services/workflow_service.py)
- [skyvern/webeye/actions/handler.py](skyvern/webeye/actions/handler.py)
- [skyvern/webeye/browser_artifacts.py](skyvern/webeye/browser_artifacts.py)
- [skyvern/webeye/browser_factory.py](skyvern/webeye/browser_factory.py)
- [skyvern/webeye/browser_manager.py](skyvern/webeye/browser_manager.py)
- [skyvern/webeye/browser_state.py](skyvern/webeye/browser_state.py)
- [skyvern/webeye/cdp_download_interceptor.py](skyvern/webeye/cdp_download_interceptor.py)
- [skyvern/webeye/real_browser_manager.py](skyvern/webeye/real_browser_manager.py)
- [skyvern/webeye/real_browser_state.py](skyvern/webeye/real_browser_state.py)
- [skyvern/webeye/scraper/domUtils.js](skyvern/webeye/scraper/domUtils.js)
- [skyvern/webeye/scraper/scraper.py](skyvern/webeye/scraper/scraper.py)
- [skyvern/webeye/skycdp/facade/page.py](skyvern/webeye/skycdp/facade/page.py)
- [skyvern/webeye/utils/dom.py](skyvern/webeye/utils/dom.py)
- [skyvern/webeye/utils/page.py](skyvern/webeye/utils/page.py)
- [tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py](tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py)
- [tests/unit/forge/sdk/routes/test_routes_package.py](tests/unit/forge/sdk/routes/test_routes_package.py)
- [tests/unit/helpers.py](tests/unit/helpers.py)
- [tests/unit/test_adopted_session_blob_iframe_recovery_e2e.py](tests/unit/test_adopted_session_blob_iframe_recovery_e2e.py)
- [tests/unit/test_adopted_session_download_save.py](tests/unit/test_adopted_session_download_save.py)
- [tests/unit/test_api_handler_factory.py](tests/unit/test_api_handler_factory.py)
- [tests/unit/test_browser_effect_sink_enumeration.py](tests/unit/test_browser_effect_sink_enumeration.py)
- [tests/unit/test_cdp_download_interceptor.py](tests/unit/test_cdp_download_interceptor.py)
- [tests/unit/test_copilot_agent_helpers.py](tests/unit/test_copilot_agent_helpers.py)
- [tests/unit/test_copilot_build_test_outcome.py](tests/unit/test_copilot_build_test_outcome.py)
- [tests/unit/test_copilot_code_block_persist_seam.py](tests/unit/test_copilot_code_block_persist_seam.py)
- [tests/unit/test_copilot_code_block_synthesis.py](tests/unit/test_copilot_code_block_synthesis.py)
- [tests/unit/test_copilot_completion_criteria_lifecycle.py](tests/unit/test_copilot_completion_criteria_lifecycle.py)
- [tests/unit/test_copilot_completion_verification.py](tests/unit/test_copilot_completion_verification.py)
- [tests/unit/test_copilot_enforcement_pruning.py](tests/unit/test_copilot_enforcement_pruning.py)
- [tests/unit/test_copilot_hooks.py](tests/unit/test_copilot_hooks.py)
- [tests/unit/test_copilot_scout_act_observe.py](tests/unit/test_copilot_scout_act_observe.py)
- [tests/unit/test_copilot_watchdog.py](tests/unit/test_copilot_watchdog.py)
- [tests/unit/test_download_dir_rebind.py](tests/unit/test_download_dir_rebind.py)
- [tests/unit/test_download_file_action_handler.py](tests/unit/test_download_file_action_handler.py)
- [tests/unit/test_hydrate_action_resilience.py](tests/unit/test_hydrate_action_resilience.py)
- [tests/unit/test_read_blob_url_bytes.py](tests/unit/test_read_blob_url_bytes.py)
- [tests/unit/test_real_browser_manager.py](tests/unit/test_real_browser_manager.py)
- [tests/unit/test_real_browser_state_reload.py](tests/unit/test_real_browser_state_reload.py)
- [tests/unit/test_remote_cdp_driver_release.py](tests/unit/test_remote_cdp_driver_release.py)
- [tests/unit/test_run_sdk_action_failures.py](tests/unit/test_run_sdk_action_failures.py)
- [tests/unit/test_script_skyvern_page.py](tests/unit/test_script_skyvern_page.py)
- [tests/unit/test_workflow_run_context_eviction.py](tests/unit/test_workflow_run_context_eviction.py)

</details>




This page provides a comprehensive glossary of technical terms, domain-specific jargon, and internal concepts used throughout the Skyvern codebase. It is intended to help onboarding engineers navigate the system and understand the relationships between high-level concepts and their implementation in code.

## Core Concepts

### ForgeAgent
The central execution engine responsible for running the main autonomous agent loop. It takes a `Task` input representing a browser automation task and drives the lifecycle from page scraping, LLM action generation, to action execution on the browser until the completion condition is met.

- **Implementation**: `ForgeAgent` class in [skyvern/forge/agent.py:144-221]()  
- **Data flow**: The `start()` method initiates the agent loop, calling `_run_loop()` which:
  - Scrapes the current page DOM into a `ScrapedPage`.
  - Calls the LLM with the current context and page state.
  - Parses and executes LLM-suggested actions through various handlers.
  - Continues until the task completes, fails, or exceeds retry/time limits.
- Manages transient failures, speculative task planning, and step state transitions.

### Workflow Run
Encapsulates a full execution instance of a structured automation workflow. A workflow run consists of multiple blocks and orchestrates control flow across them, including loops, conditionals, and tasks.

- **Implementation**: `WorkflowRun` model in [skyvern/forge/sdk/workflow/models/workflow.py:176-176]()
- **Management**: The `WorkflowService` manages workflow runs, loading and executing blocks via an asynchronous executor ([skyvern/forge/sdk/workflow/service.py:242-361]()).
- Supports parameter substitution, context propagation, tagging, and artifact collection.

### Block
The smallest unit of execution within a workflow, representing distinct operations such as navigation steps, AI tasks, condition evaluation, and looping.

- **Base Class**: `Block` in [skyvern/forge/sdk/workflow/models/block.py:112-113]()  
- **Types**:
  - `TaskBlock`: Standard AI-driven task block ([skyvern/forge/sdk/workflow/models/block.py:180-180]())
  - `ForLoopBlock`: Controls repeated execution over collections ([skyvern/forge/sdk/workflow/models/block.py:209-209]())
  - `ConditionalBlock`: Supports conditional branching ([skyvern/forge/sdk/workflow/models/block.py:201-201]())
  - Other specialized blocks: `FileParserBlock`, `NavigationBlock`, `CodeBlock`, `ValidationBlock`, etc.
- Implements execution via `execute()` method integrating with the execution context and capturing outputs/results.

### SKYVERN_ID
A custom unique identifier attribute injected into the target webpage DOM elements to enable stable tracking and interaction across scrapes and UI automation steps.

- **Definition**: The constant `SKYVERN_ID_ATTR` ([skyvern/webeye/actions/handler.py:35-35]())
- **Injection and Use**: This attribute helps disambiguate elements via the scraping and element identification system, used by the `ActionHandler` to reliably target elements ([skyvern/webeye/actions/handler.py:135-170]()).
- Facilitates AI-enhanced element selection and error recovery in scripts to improve robustness against DOM changes.

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CDP** | Chrome DevTools Protocol. Interface used for low-level browser control and event interception by Playwright or remote browsers. | [skyvern/config.py:94-94]() |
| **TOTP** | Time-based One-Time Password. Used for handling two-factor authentication within automation flows (e.g., email or SMS verification codes). | [skyvern/forge/agent.py:121-140]() |
| **WPID** | Workflow Permanent ID. A stable version-independent identifier for workflows enabling long-term referencing and version management. | [skyvern/forge/sdk/db/models.py:67-67]() |
| **VNC** | Virtual Network Computing. A protocol used for streaming the browser view remotely to the frontend UI. | [skyvern/config.py:146-146]() |
| **HAR** | HTTP Archive. A format for logging network traffic; Skyvern collects HAR files as debugging artifacts during runs. | [skyvern/config.py:98-98]() |
| **LLM** | Large Language Model. The AI used for natural language planning, action decoding, and reasoning, from providers like OpenAI, Anthropic, Gemini, or custom models. | [skyvern/forge/sdk/api/llm/api_handler_factory.py:31-31]() |
| **AI Suggestions** | Intermediate outputs generated by AI urging next steps/actions in workflows or tasks. | [skyvern/forge/sdk/schemas/ai_suggestions.py:15-15]() |
| **Copilot** | AI assistant subsystem that helps compose, test, and fix workflows interactively with the assistance of generative AI. | [skyvern/forge/sdk/copilot/agent.py:1-50]() |

---

## Domain Concepts

### Scraping Hierarchy
Skyvern produces multiple DOM tree representations to provide the LLM with contextual webpage information:

1. **Interactable Tree:** Includes only elements the user can interact with (buttons, inputs, links). This reduces noise and focuses AI attention.  
2. **Lean HTML:** A minimal, compressed HTML representation removing non-essential tags like scripts and styles.  
3. **Enriched Tree:** A semantic augmentation that adds attributes describing element roles and relationships.  

- **Implementation:** Core logic resides in `domUtils.js` for scraping and rect calculations ([skyvern/webeye/scraper/domUtils.js:94-224]()).
- The trees are constructed and transformed in `ScrapedPage` ([skyvern/webeye/scraper/scraped_page.py:165-220]()).

### Action Parsing
The process of converting raw LLM natural language outputs into typed, executable `Action` objects for UI interaction or navigation.

- **Function:** `parse_actions()` in [skyvern/webeye/actions/parse_actions.py:158-206]() is the entry point for decoding LLM responses.
- Multiple parsers handle model-specific response formats (Anthropic, OpenAI, UI-Tars).
- Converts extracted instructions to `Action` subclasses like `ClickAction`, `InputTextAction`, `DownloadFileAction`, etc.

### Credential Management
Mechanism to securely inject and manage secrets during a workflow run, enabling interactions that require authentication, 2FA, or accessing external services.

- **Vault Providers Supported:**
  - Bitwarden ([skyvern/forge/sdk/services/bitwarden.py:84-120]())
  - 1Password and Azure Vault ([skyvern/forge/sdk/services/credentials.py:80-130]())
- **Parameters:** Credentials are represented using `CredentialParameter` models, which abstract vault-specific data ([skyvern/forge/sdk/workflow/models/parameter.py:100-120]()).
- **Fallback and selection strategies** facilitate automated retries and optimal credential assignment ([skyvern/forge/sdk/workflow/credential_selection.py:10-60]()).

### Artifact Collection
Skyvern collects various artifacts during task and workflow runs to enable debugging, auditing, and results analysis.

- **Artifact Types:** Include screenshots, video recordings, network HAR logs, LLM prompt data, and more.  
- **Model:** `Artifact` in [skyvern/forge/sdk/artifact/models.py:55-80]() describes artifact metadata including type and storage info.  
- **Storage:** Artifact storage is abstracted and supports local files, AWS S3, and Azure Blob Storage ([skyvern/forge/sdk/artifact/storage/base.py:30-90]()).
- Signed URL generation secures artifact access and sharing ([skyvern/forge/sdk/artifact/signing.py:20-70]()).

---

## Database Entities

Skyvern uses SQLAlchemy models to store persistent state and coordinate between workflows, tasks, and runs.

| Model | Purpose | Code Pointer |
| :--- | :--- | :--- |
| `TaskModel` | Represents a single autonomous agent task. Tracks status, URLs, extracted data, retries, and run association. | [skyvern/forge/sdk/db/models.py:90-155]() |
| `StepModel` | Represents an individual execution step within a task, storing outputs, token usage, and status. | [skyvern/forge/sdk/db/models.py:156-182]() |
| `WorkflowRunModel` | Stores a complete workflow execution instance, along with status and execution parameters. | [skyvern/forge/sdk/db/models.py:68-90]() |
| `ArtifactModel` | Manages records of generated files (screenshots, videos, HARs) linked to runs or steps. | [skyvern/forge/sdk/db/models.py:29-55]() |
| `OrganizationModel` | Represents an organization owning workflows, tasks, and credentials in the system. | [skyvern/forge/sdk/db/models.py:188-265]() |

---

## System Architecture Diagrams

### Natural Language to Code: Task Execution
Mapping from a user's natural language task goal to the main code entities handling the request and execution.

```mermaid
graph TD
    User["User Goal (Natural Language)"] -->|API Call| API["/v1/run/tasks (routes/agent_protocol.py)"]
    API --> TM["TaskModel (db/models.py)"]
    TM --> Agent["ForgeAgent (forge/agent.py)"]
    Agent --> Scraper["ScrapedPage (webeye/scraper/scraped_page.py)"]
    Scraper --> DOM["domUtils.js (webeye/scraper/domUtils.js)"]
    Agent --> LLM["LLMAPIHandler (forge/sdk/api/llm/api_handler.py)"]
    LLM --> ActionObj["Action Objects (webeye/actions/actions.py)"]
    ActionObj --> Handler["ActionHandler (webeye/actions/handler.py)"]
    Handler --> Playwright["Playwright (browser interaction)"]
```
**Sources**: [skyvern/forge/sdk/routes/agent_protocol.py:102-118](), [skyvern/forge/agent.py:140-220](), [skyvern/webeye/actions/handler.py:150-170](), [skyvern/webeye/scraper/domUtils.js:10-227]().

### Natural Language to Code: Workflow Orchestration
The flow from a high-level workflow definition to its execution of internal blocks via orchestrated async execution and context management.

```mermaid
graph LR
    YAML["Workflow YAML Definition"] -->|Parsing| Converter["convert_workflow_definition (workflow_definition_converter.py)"]
    Converter --> Service["WorkflowService (forge/sdk/workflow/service.py)"]
    Service --> WR["WorkflowRun (workflow/models/workflow.py)"]
    WR --> Executor["AsyncExecutor (executor/async_executor.py)"]
    Executor --> Block["Block.execute() (workflow/models/block.py)"]
    Block --> Context["WorkflowRunContext (workflow/context_manager.py)"]
```
**Sources**: [skyvern/forge/sdk/workflow/service.py:240-360](), [skyvern/forge/sdk/workflow/models/block.py:110-150](), [skyvern/forge/sdk/workflow/context_manager.py:90-110]().

---

## Further Reading

- **ForgeAgent**: Deep dive into task steps, speculative planning, and action routing in [skyvern/forge/agent.py]()  
- **Workflow System**: Workflow model schemas, block type system, execution orchestration in [skyvern/forge/sdk/workflow/service.py]() and [skyvern/forge/sdk/workflow/models/block.py]()  
- **Browser Interaction**: Webeye action types, handlers, and scraping in [skyvern/webeye/actions/](), [skyvern/webeye/scraper/]()  
- **LLM Integration**: Multi-provider LLM registry, API handlers, custom models, and routing in [skyvern/forge/sdk/api/llm/api_handler_factory.py]() and [skyvern/forge/sdk/api/llm/config_registry.py]()  
- **Credential and Secret Management**: Vault integrations and parameter usage in [skyvern/forge/sdk/services/bitwarden.py](), [skyvern/forge/sdk/services/credentials.py]()  
- **Artifacts**: Artifact models, storage, and signing in [skyvern/forge/sdk/artifact/models.py](), [skyvern/forge/sdk/artifact/storage/base.py]()  

---

**Sources:**  
[skyvern/forge/agent.py:140-221](), [skyvern/forge/sdk/workflow/models/workflow.py:170-180](), [skyvern/forge/sdk/workflow/service.py:240-360](), [skyvern/forge/sdk/workflow/models/block.py:100-150](), [skyvern/webeye/actions/handler.py:30-170](), [skyvern/webeye/scraper/domUtils.js:8-228](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:1-180](), [skyvern/forge/sdk/api/llm/config_registry.py:70-180](), [skyvern/forge/sdk/db/models.py:1-182](), [skyvern/forge/sdk/artifact/models.py:35-80]()