<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · extra page End-to-End Test Framework · fetched 2026-11-19 -->

# End-to-End Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e-integration.yml](.github/workflows/e2e-integration.yml)
- [e2e/config/settings.py](e2e/config/settings.py)
- [e2e/conftest.py](e2e/conftest.py)
- [e2e/mocks/sidebar_sessions.py](e2e/mocks/sidebar_sessions.py)
- [e2e/pages/acp_page.py](e2e/pages/acp_page.py)
- [e2e/pages/agents_page.py](e2e/pages/agents_page.py)
- [e2e/pages/channels_page.py](e2e/pages/channels_page.py)
- [e2e/pages/chat_page.py](e2e/pages/chat_page.py)
- [e2e/pages/coding_page.py](e2e/pages/coding_page.py)
- [e2e/pages/cronjobs_page.py](e2e/pages/cronjobs_page.py)
- [e2e/pages/environments_page.py](e2e/pages/environments_page.py)
- [e2e/pages/files_page.py](e2e/pages/files_page.py)
- [e2e/pages/heartbeat_page.py](e2e/pages/heartbeat_page.py)
- [e2e/pages/inbox_page.py](e2e/pages/inbox_page.py)
- [e2e/pages/memory_page.py](e2e/pages/memory_page.py)
- [e2e/pages/plugin_page.py](e2e/pages/plugin_page.py)
- [e2e/pages/runtime_config_page.py](e2e/pages/runtime_config_page.py)
- [e2e/pages/security_page.py](e2e/pages/security_page.py)
- [e2e/pages/sessions_page.py](e2e/pages/sessions_page.py)
- [e2e/pages/skill_pool_page.py](e2e/pages/skill_pool_page.py)
- [e2e/pages/skills_page.py](e2e/pages/skills_page.py)
- [e2e/pages/voice_page.py](e2e/pages/voice_page.py)
- [e2e/pytest.ini](e2e/pytest.ini)
- [e2e/tests/conftest.py](e2e/tests/conftest.py)
- [e2e/tests/test_acp.py](e2e/tests/test_acp.py)
- [e2e/tests/test_agent_stats.py](e2e/tests/test_agent_stats.py)
- [e2e/tests/test_agents.py](e2e/tests/test_agents.py)
- [e2e/tests/test_backups.py](e2e/tests/test_backups.py)
- [e2e/tests/test_channels.py](e2e/tests/test_channels.py)
- [e2e/tests/test_chat.py](e2e/tests/test_chat.py)
- [e2e/tests/test_chat_sidebar.py](e2e/tests/test_chat_sidebar.py)
- [e2e/tests/test_coding.py](e2e/tests/test_coding.py)
- [e2e/tests/test_context_scroll.py](e2e/tests/test_context_scroll.py)
- [e2e/tests/test_cronjobs.py](e2e/tests/test_cronjobs.py)
- [e2e/tests/test_cross_module.py](e2e/tests/test_cross_module.py)
- [e2e/tests/test_environments.py](e2e/tests/test_environments.py)
- [e2e/tests/test_files.py](e2e/tests/test_files.py)
- [e2e/tests/test_inbox.py](e2e/tests/test_inbox.py)
- [e2e/tests/test_mcp.py](e2e/tests/test_mcp.py)
- [e2e/tests/test_memory.py](e2e/tests/test_memory.py)
- [e2e/tests/test_models.py](e2e/tests/test_models.py)
- [e2e/tests/test_plugins.py](e2e/tests/test_plugins.py)
- [e2e/tests/test_runtime_config.py](e2e/tests/test_runtime_config.py)
- [e2e/tests/test_sessions.py](e2e/tests/test_sessions.py)
- [e2e/tests/test_skill_pool.py](e2e/tests/test_skill_pool.py)
- [e2e/tests/test_skills.py](e2e/tests/test_skills.py)
- [e2e/tests/test_token_usage.py](e2e/tests/test_token_usage.py)
- [e2e/tests/test_tools.py](e2e/tests/test_tools.py)
- [e2e/tests/test_voice.py](e2e/tests/test_voice.py)

</details>



Purpose and Scope: This leaf page describes the Playwright-based end-to-end (E2E) testing suite housed under the `e2e/` directory. It covers configuration (`pytest.ini`), the Page Object pattern (`BasePage` derivatives in `e2e/pages/`), fixture and mock lifecycles, and a detailed catalog of module test suites spanning chat, coding mode, environments, backups, and cross-subsystem integration.

## Pytest Configuration

The test runner behavior is governed by `e2e/pytest.ini` [e2e/pytest.ini:1-169](). It configures test discovery (`test_*.py`), strict marker enforcement, and standard command-line options (`addopts`). Custom markers categorize tests by run mode (`ui_smoke`, `integration`, `requires_llm`), priority tiers (`p0`, `p1`, `p2`), and module domains (`chat`, `coding`, `memory`, `plugins`, `environments`, `backups`, etc.).

The test harness in `e2e/conftest.py` registers `pytest_collection_modifyitems` to automatically skip tests marked with `requires_llm` if `QWENPAW_DASHSCOPE_API_KEY` is absent from the execution environment.

Title: Pytest Configuration and Marker Architecture
```mermaid
graph TD
    pytestIni["e2e/pytest.ini"] --> discovery["TestDiscoveryAndAddopts"]
    pytestIni --> markers["CustomMarkers"]
    markers --> runMode["RunModes:ui_smoke,integration,requires_llm"]
    markers --> priority["Priorities:p0,p1,p2"]
    markers --> modules["ModuleMarkers:chat,coding,memory,environments,backups"]
    conftestPy["e2e/conftest.py"] --> skipHook["pytest_collection_modifyitems"]
    skipHook -- "MissingAPIKey" --> skipLLM["AutoSkipRequiresLLMTests"]
```

Sources:
* `e2e/pytest.ini:1-169`
* `e2e/conftest.py`

## Page Object Pattern

Interactions with the QwenPaw React single-page application are encapsulated using the Page Object Model (POM). Classes located in `e2e/pages/` inherit from `BasePage` and abstract raw DOM locators into domain-specific business actions.

* `ChatPage` [e2e/pages/chat_page.py:22-159]() manages conversation creation, message submission, session drawing, and menu interactions.
* `CodingPage` [e2e/pages/coding_page.py]() handles coding mode toggles, project creation dialogs, and IDE file tree navigation.
* `AgentsPage` [e2e/pages/agents_page.py:22-166]() handles agent CRUD operations, status indicators, and table cell locators.
* `InboxPage` [e2e/pages/inbox_page.py]() wraps event stores, push message tabs, and batch operations.
* Additional page objects cover `MemoryPage` [e2e/pages/memory_page.py:1-193](), `BackupsPage` [e2e/tests/test_backups.py:1-160](), `EnvironmentsPage` [e2e/tests/test_cross_module.py:1-171](), and `FilesPage` [e2e/pages/files_page.py]().

Title: Page Object Architecture
```mermaid
graph TD
    BasePage["BasePage"] --> ChatPage["ChatPage"]
    BasePage --> CodingPage["CodingPage"]
    BasePage --> AgentsPage["AgentsPage"]
    BasePage --> InboxPage["InboxPage"]
    BasePage --> MemoryPage["MemoryPage"]
    BasePage --> BackupsPage["BackupsPage"]
    BasePage --> EnvironmentsPage["EnvironmentsPage"]
    BasePage --> FilesPage["FilesPage"]
    BasePage --> ChannelsPage["ChannelsPage"]
    BasePage --> CronJobsPage["CronJobsPage"]
    BasePage --> PluginPage["PluginPage"]
    BasePage --> RuntimeConfigPage["RuntimeConfigPage"]
    BasePage --> SecurityPage["SecurityPage"]
    BasePage --> SessionsPage["SessionsPage"]
    BasePage --> SkillPoolPage["SkillPoolPage"]
    BasePage --> SkillsPage["SkillsPage"]
    BasePage --> VoicePage["VoicePage"]
    BasePage --> AcpPage["AcpPage"]
```

Sources:
* `e2e/pages/chat_page.py:22-159`
* `e2e/pages/agents_page.py:22-166`
* `e2e/pages/coding_page.py`
* `e2e/pages/memory_page.py:1-193`
* `e2e/tests/test_backups.py:1-160`
* `e2e/tests/test_cross_module.py:1-171`
* `e2e/pages/files_page.py`
* `e2e/pages/channels_page.py`
* `e2e/pages/cronjobs_page.py`
* `e2e/pages/plugin_page.py`
* `e2e/pages/runtime_config_page.py`
* `e2e/pages/security_page.py`
* `e2e/pages/sessions_page.py`
* `e2e/pages/skill_pool_page.py`
* `e2e/pages/skills_page.py`
* `e2e/pages/voice_page.py`
* `e2e/pages/acp_page.py`

## Mocks and Fixtures

The E2E suite avoids direct dependency on external state via modular fixtures defined in `e2e/conftest.py`. It disables pytest-playwright's auto-injected fixtures to retain synchronous control over the Playwright browser context.

*   **API Context (`api_context`)**: Provides an authenticated HTTP client for direct backend seeding and cleanup.
*   **Page Fixture Factory (`_make_page_fixture`)**: Dynamically instantiates page object fixtures on demand.
*   **UI Smoke Mocking (`mock_api`)**: Registers route interceptors using `mocks.register_all(page)` for offline UI smoke testing.
*   **Server Warmup (`warmup_server`)**: Session-scoped fixture guaranteeing the backend API is responsive before test execution.

Title: Fixture and Mock Lifecycle
```mermaid
graph TD
    conftest["conftest.py"] --> apiContext["api_context"]
    conftest --> pageFactory["make_page_fixture"]
    conftest --> mockApi["mock_api"]
    conftest --> warmup["warmup_server"]
    mockApi -- "Intercepts/api/" --> mockRegistry["mocks.register_all"]
    pageFactory --> pageObjects["PageObjectInstances"]
```

Sources:
* `e2e/conftest.py`
* `e2e/mocks/sidebar_sessions.py`

## Natural Language Space to Code Entity Space Mappings

To bridge natural language requirements and business workflows to concrete implementation artifacts, the following mapping diagrams link user scenarios to Python test modules, page objects, and backend API endpoints.

### Chat & Coding Workflow Mapping

Title: Chat and Coding NL to Code Mapping
```mermaid
graph TD
    NL1["UserScenario:NewChatAndBasicQA"] --> Test1["TestScript:TestNewChatAndBasicQA"]
    Test1 --> Page1["PageObject:ChatPage"]
    Page1 --> Locator1["Selectors:CHAT_INPUT,SEND_BTN,AI_MESSAGE"]

    NL2["UserScenario:CodingModeIDE"] --> Test2["TestScript:TestEnterAndExitCodingMode"]
    Test2 --> Page2["PageObject:CodingPage"]
    Page2 --> API2["Endpoints:/api/coding-mode,/api/workspace/project-directory"]
```

Sources:
* `e2e/tests/test_chat.py:1-192`
* `e2e/tests/test_coding.py`
* `e2e/pages/chat_page.py:22-159`
* `e2e/pages/coding_page.py`

### Cross-Module, Environments & Backups Workflow Mapping

Title: Cross-Module and Environments NL to Code Mapping
```mermaid
graph TD
    NL3["UserScenario:SkillAgentChatFlow"] --> Test3["TestScript:TestSkillAgentChatFlow"]
    Test3 --> Pages3["PageObjects:SkillsPage,AgentsPage,ChatPage"]
    Pages3 --> API3["Endpoints:/api/skills,/api/agents,/api/chat"]

    NL4["UserScenario:EnvironmentsCatalogue"] --> Test4["TestScript:TestEnvironmentsPageDisplay"]
    Test4 --> Page4["EnvironmentsPage"]
    Page4 --> API4["Endpoint:/environments"]
```

Sources:
* `e2e/tests/test_cross_module.py:1-171`
* `e2e/tests/test_environments.py`
* `e2e/pages/agents_page.py:22-166`
* `e2e/pages/skills_page.py`
* `e2e/pages/chat_page.py:22-159`
* `e2e/pages/environments_page.py`

## Test Suites Coverage

The `e2e/tests/` directory contains comprehensive suites organized by module. Each test case follows a structured four-phase pattern: setup (often via `api_context`), user action (via page objects), assertion (via Playwright `expect`), and teardown.

*   **Chat & Sessions**: `test_chat.py` [e2e/tests/test_chat.py:1-192]() and `test_chat_sidebar.py` [e2e/tests/test_chat_sidebar.py:1-166]() cover core chat functionalities, sidebar interactions, and multi-tab scenarios.
*   **Coding Mode**: `test_coding.py` [e2e/tests/test_coding.py]() covers entering/exiting coding mode, project creation, and file operations.
*   **Environments**: `test_environments.py` [e2e/tests/test_environments.py]() validates the unified environment management page, including variable display, addition, and modification.
*   **CronJobs**: `test_cronjobs.py` [e2e/tests/test_cronjobs.py:1-163]() verifies the full lifecycle of cron jobs (create, list, edit, delete) and schedule expressions.
*   **Cross-Module Linkage**: `test_cross_module.py` [e2e/tests/test_cross_module.py:1-171]() ensures business linkages between skills, agents, and chat, as well as model switching and security interception.
*   **Skills**: `test_skills.py` [e2e/tests/test_skills.py]() covers skill listing, filtering, creation, editing, and deletion.
*   **Tools**: `test_tools.py` [e2e/tests/test_tools.py:1-173]() validates the tools page display, global toggles, and individual tool card interactions.
*   **Channels**: `test_channels.py` [e2e/tests/test_channels.py:1-147]() tests channel list display, filtering, and configuration editing.
*   **Runtime Configuration**: `test_runtime_config.py` [e2e/tests/test_runtime_config.py]() verifies agent configuration tabs, language dropdowns, and timezone settings.
*   **Memory**: `test_memory.py` [e2e/tests/test_memory.py]() covers memory management features (`MemoryPage` [e2e/pages/memory_page.py:1-193]()).
*   **Plugins**: `test_plugins.py` [e2e/tests/test_plugins.py]() tests plugin installation and management.
*   **Backups**: `test_backups.py` [e2e/tests/test_backups.py:1-160]() validates backup and restore functionalities.
*   **Inbox**: `test_inbox.py` [e2e/tests/test_inbox.py]() covers inbox event display, filtering, and batch operations.
*   **Agent Stats**: `test_agent_stats.py` [e2e/tests/test_agent_stats.py:1-168]() covers summary metrics and date picker filters.
*   **ACP**: `test_acp.py` [e2e/tests/test_acp.py]() tests Agent Control Protocol configurations.
*   **Context Scroll**: `test_context_scroll.py` [e2e/tests/test_context_scroll.py]() covers context compression and truncation.
*   **Models**: `test_models.py` [e2e/tests/test_models.py]() tests local model management.
*   **Sessions**: `test_sessions.py` [e2e/tests/test_sessions.py]() covers session management.
*   **Token Usage**: `test_token_usage.py` [e2e/tests/test_token_usage.py]() tests token usage tracking.
*   **Voice**: `test_voice.py` [e2e/tests/test_voice.py]() covers voice interaction features.
*   **Files**: `test_files.py` [e2e/tests/test_files.py]() covers file management.
*   **MCP**: `test_mcp.py` [e2e/tests/test_mcp.py]() tests MCP client interactions.

Title: Test Suite Distribution and Coverage
```mermaid
graph TD
    TestSuites["TestSuitesDirectory"] --> Chat["test_chat.py"]
    TestSuites --> ChatSidebar["test_chat_sidebar.py"]
    TestSuites --> Coding["test_coding.py"]
    TestSuites --> Env["test_environments.py"]
    TestSuites --> Cron["test_cronjobs.py"]
    TestSuites --> Cross["test_cross_module.py"]
    TestSuites --> Skills["test_skills.py"]
    TestSuites --> Tools["test_tools.py"]
    TestSuites --> Channels["test_channels.py"]
    TestSuites --> RuntimeConfig["test_runtime_config.py"]
    TestSuites --> Memory["test_memory.py"]
    TestSuites --> Plugins["test_plugins.py"]
    TestSuites --> Backups["test_backups.py"]
    TestSuites --> Inbox["test_inbox.py"]
    TestSuites --> AgentStats["test_agent_stats.py"]
    TestSuites --> ACP["test_acp.py"]
    TestSuites --> ContextScroll["test_context_scroll.py"]
    TestSuites --> Models["test_models.py"]
    TestSuites --> Sessions["test_sessions.py"]
    TestSuites --> TokenUsage["test_token_usage.py"]
    TestSuites --> Voice["test_voice.py"]
    TestSuites --> Files["test_files.py"]
    TestSuites --> MCP["test_mcp.py"]

    Chat --> ChatP["ChatPage"]
    ChatSidebar --> ChatP
    Coding --> CodingP["CodingPage"]
    Env --> EnvP["EnvironmentsPage"]
    Cron --> CronP["CronJobsPage"]
    Cross --> CrossP["MultiPageCoordination"]
    Skills --> SkillsP["SkillsPage"]
    Tools --> ToolsP["ToolsPage"]
    Channels --> ChannelsP["ChannelsPage"]
    RuntimeConfig --> RuntimeConfigP["RuntimeConfigPage"]
    Memory --> MemoryP["MemoryPage"]
    Plugins --> PluginP["PluginPage"]
    Backups --> BackupsP["BackupsPage"]
    Inbox --> InboxP["InboxPage"]
    AgentStats --> AgentStatsP["AgentStatsPage"]
    ACP --> AcpP["AcpPage"]
    ContextScroll --> ContextScrollP["ContextScrollPage"]
    Models --> ModelsP["ModelsPage"]
    Sessions --> SessionsP["SessionsPage"]
    TokenUsage --> TokenUsageP["TokenUsagePage"]
    Voice --> VoiceP["VoicePage"]
    Files --> FilesP["FilesPage"]
    MCP --> McpP["McpPage"]
```

Sources:
* `e2e/tests/test_chat.py:1-192`
* `e2e/tests/test_coding.py`
* `e2e/tests/test_cross_module.py:1-171`
* `e2e/tests/test_agent_stats.py:1-168`
* `e2e/tests/test_chat_sidebar.py:1-166`
* `e2e/tests/test_environments.py`
* `e2e/tests/test_cronjobs.py:1-163`
* `e2e/tests/test_skills.py`
* `e2e/tests/test_tools.py:1-173`
* `e2e/tests/test_channels.py:1-147`
* `e2e/tests/test_runtime_config.py`
* `e2e/tests/test_memory.py`
* `e2e/tests/test_plugins.py`
* `e2e/tests/test_backups.py:1-160`
* `e2e/tests/test_inbox.py`
* `e2e/tests/test_acp.py`
* `e2e/tests/test_context_scroll.py`
* `e2e/tests/test_models.py`
* `e2e/tests/test_sessions.py`
* `e2e/tests/test_token_usage.py`
* `e2e/tests/test_voice.py`
* `e2e/tests/test_files.py`
* `e2e/tests/test_mcp.py`
* `e2e/pages/memory_page.py:1-193`

---

