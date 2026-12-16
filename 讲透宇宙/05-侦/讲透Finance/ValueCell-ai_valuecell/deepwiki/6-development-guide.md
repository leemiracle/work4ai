<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · page 6 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [README.zh_Hant.md](README.zh_Hant.md)
- [assets/product/AutoTradingAgent.png](assets/product/AutoTradingAgent.png)
- [assets/product/Model_Configuration.png](assets/product/Model_Configuration.png)
- [assets/product/agent_market.png](assets/product/agent_market.png)
- [assets/product/homepage.png](assets/product/homepage.png)
- [assets/product/superagent.png](assets/product/superagent.png)
- [assets/valuecell.png](assets/valuecell.png)
- [docs/CONFIGURATION_GUIDE.md](docs/CONFIGURATION_GUIDE.md)
- [python/valuecell/core/agent/decorator.py](python/valuecell/core/agent/decorator.py)
- [python/valuecell/core/agent/responses.py](python/valuecell/core/agent/responses.py)
- [python/valuecell/core/coordinate/orchestrator.py](python/valuecell/core/coordinate/orchestrator.py)
- [python/valuecell/core/coordinate/tests/test_orchestrator.py](python/valuecell/core/coordinate/tests/test_orchestrator.py)
- [python/valuecell/core/task/executor.py](python/valuecell/core/task/executor.py)
- [python/valuecell/core/types.py](python/valuecell/core/types.py)

</details>



This document provides comprehensive guidelines for contributing to ValueCell, including development environment setup, code standards, agent development workflows, testing practices, and the contribution process.

**Scope:** This guide covers local development setup, code quality standards, and the contribution workflow. For production deployment, see [Deployment and Operations](#4). For detailed agent implementation patterns, see [Contributing Custom Agents](#5.1).

---

## Development Environment Setup

### Prerequisites and Tool Installation

ValueCell requires two primary tools for development:

- **Python 3.12+** managed by `uv` (fast Python package manager)
- **JavaScript/TypeScript** managed by `bun` (JavaScript toolkit)

The `start.sh` (Unix-like systems) and `start.ps1` (Windows) scripts automatically detect and install missing tools:

| Platform | Tool Installation Method |
|----------|-------------------------|
| macOS | Homebrew (`brew install`) |
| Linux | Official install scripts (curl-based) |
| Windows | PowerShell install scripts |

**Automatic Tool Installation Flow:**

```mermaid
flowchart TD
    Start["start.sh / start.ps1 execution"]
    CheckBun{"bun command exists?"}
    CheckUv{"uv command exists?"}
    InstallBun["Install bun via script"]
    InstallUv["Install uv via script"]
    AddPath["Add to PATH environment"]
    Compile["Run compile() function"]
    BackendSync["uv sync --extra dev"]
    InitDB["uv run valuecell/server/db/init_db.py"]
    FrontendInstall["bun install"]
    StartServices["Start backend + frontend"]
    
    Start --> CheckBun
    CheckBun -->|No| InstallBun
    CheckBun -->|Yes| CheckUv
    InstallBun --> AddPath
    AddPath --> CheckUv
    CheckUv -->|No| InstallUv
    CheckUv -->|Yes| Compile
    InstallUv --> AddPath
    Compile --> BackendSync
    BackendSync --> InitDB
    InitDB --> FrontendInstall
    FrontendInstall --> StartServices
```

**Sources:** [start.sh:32-77](), [start.ps1:42-112]()

### System Configuration Directory

ValueCell uses OS-specific directories for configuration storage, managed by the `get_system_env_dir()` function:

| Operating System | Configuration Path |
|-----------------|-------------------|
| macOS | `~/Library/Application Support/ValueCell/` |
| Linux | `~/.config/valuecell/` |
| Windows | `%APPDATA%\ValueCell\` |

The `.env` file is automatically created from `.env.example` on first run if it doesn't exist, handled by `load_env_file_early()`.

**Sources:** [python/valuecell/utils/env.py:12-31](), [python/valuecell/__init__.py:24-76]()

### Project Directory Structure

```
valuecell/
├── python/
│   ├── valuecell/
│   │   ├── agents/              # Agent implementations
│   │   │   ├── research_agent/
│   │   │   ├── strategy_agent/
│   │   │   └── news_agent/
│   │   ├── core/                # Core framework (BaseAgent, types)
│   │   ├── server/              # FastAPI backend
│   │   └── utils/               # Shared utilities
│   ├── configs/
│   │   ├── agent_cards/         # Agent discovery (JSON)
│   │   ├── agents/              # Agent configs (YAML)
│   │   └── prompts/             # Strategy prompts
│   ├── pyproject.toml           # Python dependencies
│   └── uv.lock                  # Locked dependencies
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── hooks/               # Custom hooks
│   │   └── lib/                 # Utilities
│   ├── package.json
│   └── bun.lockb
└── .github/
    └── workflows/               # CI/CD pipelines
```

**Sources:** [.github/CONTRIBUTING.md:49-96]()

---

## Code Standards and Quality Tools

### Python Code Quality Pipeline

ValueCell uses **Ruff** for both linting and formatting, with **isort** for import organization. The tools are configured in `pyproject.toml` and enforced through CI/CD.

**Quality Tool Chain:**

```mermaid
flowchart LR
    Code["Python Source Code"]
    IsortCheck["isort --check"]
    RuffFormat["ruff format --check"]
    RuffLint["ruff check"]
    Pass["✓ Quality Gates Pass"]
    Fail["✗ CI Fails"]
    
    Code --> IsortCheck
    IsortCheck -->|Imports sorted| RuffFormat
    IsortCheck -->|Unsorted imports| Fail
    RuffFormat -->|Formatted| RuffLint
    RuffFormat -->|Unformatted| Fail
    RuffLint -->|No violations| Pass
    RuffLint -->|Violations| Fail
```

**Sources:** [.github/CONTRIBUTING.md:278-293]()

**Common Commands:**

```bash
# Format code automatically
make format

# Check linting
make lint

# Run both
make format && make lint
```

### Frontend Code Quality

The frontend uses **Biome** for unified linting and formatting of TypeScript/React code:

```bash
cd frontend
bun run check:fix    # Auto-fix all issues
bun run format:fix   # Auto-format code
```

**Key Style Requirements:**
- TypeScript with strict type safety
- Functional components with hooks
- Component modularity and reusability
- Consistent naming conventions

**Sources:** [.github/CONTRIBUTING.md:296-312]()

### GitHub Actions CI Pipeline

Three parallel quality checks run on every pull request:

| Job | Tool | Purpose |
|-----|------|---------|
| `lint` | `ruff check` | Code style violations |
| `style` | `ruff format --check` + `isort` | Formatting consistency |
| `test` | `pytest` | Unit tests (≥90% coverage) |

All three must pass before merging is allowed.

**Sources:** [.github/CONTRIBUTING.md:414-422]()

---

## Agent Development Workflow

### Agent Architecture Components

**Agent File Structure Mapping**

An agent implementation consists of code files and configuration files that work together:

```mermaid
graph TB
    AgentPkg["python/valuecell/agents/your_agent/"]
    CorePy["core.py"]
    MainPy["__main__.py"]
    InitPy["__init__.py"]
    CardJSON["python/configs/agent_cards/your_agent.json"]
    ConfigYAML["python/configs/agents/your_agent.yaml"]
    
    AgentPkg --> CorePy
    AgentPkg --> MainPy
    AgentPkg --> InitPy
    
    CorePy -->|"class YourAgent(BaseAgent)"| BaseAgent["valuecell.core.types.BaseAgent"]
    CorePy -->|"async def stream()"| StreamMethod["Returns AsyncGenerator[StreamResponse]"]
    
    MainPy -->|"calls"| CreateWrapped["create_wrapped_agent(YourAgent)"]
    CreateWrapped -->|"from"| Decorator["valuecell.core.agent.decorator"]
    MainPy -->|"asyncio.run"| Serve["agent.serve()"]
    
    CardJSON -->|"loaded by"| RemoteConn["RemoteConnections.load_agent_cards()"]
    ConfigYAML -->|"loaded by"| ModelGetter["get_model_for_agent()"]
    
    RemoteConn -->|"from"| ConnectModule["valuecell.core.agent.connect"]
    ModelGetter -->|"from"| UtilsModel["valuecell.utils.model"]
```

**Key Code Entities:**

| Entity | Location | Purpose |
|--------|----------|---------|
| `BaseAgent` | [python/valuecell/core/types.py:449-496]() | Abstract base class for all agents |
| `create_wrapped_agent()` | [python/valuecell/core/agent/decorator.py:262-284]() | Wraps agent class with A2A server |
| `GenericAgentExecutor` | [python/valuecell/core/agent/decorator.py:125-248]() | Executes agent with A2A protocol |
| `RemoteConnections` | [python/valuecell/core/agent/connect.py]() | Manages agent discovery and clients |
| `get_model_for_agent()` | [python/valuecell/utils/model.py]() | Loads model config for agent |

**Sources:** [python/valuecell/core/types.py:449-496](), [python/valuecell/core/agent/decorator.py:125-284](), [docs/CONTRIBUTE_AN_AGENT.md:47-66]()

### BaseAgent Interface Contract

**Core Method Signature**

All agents must implement the `stream()` method from [python/valuecell/core/types.py:454-474]():

```python
# From valuecell.core.types.BaseAgent
async def stream(
    self,
    query: str,                           # User query content
    conversation_id: str,                 # Context ID from A2A protocol
    task_id: str,                         # Task ID from A2A protocol
    dependencies: Optional[Dict] = None,  # {USER_PROFILE, LANGUAGE, TIMEZONE, CURRENT_CONTEXT}
) -> AsyncGenerator[StreamResponse, None]:
    """Process user queries and return streaming responses."""
```

**Response Event Flow**

The `GenericAgentExecutor` processes responses in [python/valuecell/core/agent/decorator.py:182-224]():

```mermaid
sequenceDiagram
    participant Agent as "YourAgent.stream()"
    participant Executor as "GenericAgentExecutor.execute()"
    participant EventQueue as "A2A EventQueue"
    participant Frontend as "Frontend SSE Client"
    
    Note over Agent,Executor: Agent yields responses
    
    Agent->>Executor: "yield StreamResponse(event=MESSAGE_CHUNK)"
    Executor->>EventQueue: "TaskUpdater.update_status(TaskState.working)"
    EventQueue->>Frontend: "SSE: message_chunk event"
    
    Agent->>Executor: "yield StreamResponse(event=TOOL_CALL_STARTED)"
    Executor->>EventQueue: "update_status with tool metadata"
    EventQueue->>Frontend: "SSE: tool_call_started event"
    
    Agent->>Executor: "yield StreamResponse(event=TASK_COMPLETED)"
    Executor->>EventQueue: "TaskUpdater.complete()"
    EventQueue->>Frontend: "SSE: task_completed event"
```

**Required Event Sequence:**

1. **Message chunks** (zero or more): `streaming.message_chunk(content)`
2. **Tool calls** (optional): `streaming.tool_call_started()` → `streaming.tool_call_completed()`
3. **Completion** (required): `streaming.done()` or exception raised

**Event Predicates** in [python/valuecell/core/agent/responses.py:220-300]() classify events:
- `EventPredicates.is_message()` - Checks for `MESSAGE_CHUNK` or `MESSAGE`
- `EventPredicates.is_tool_call()` - Checks for `TOOL_CALL_STARTED/COMPLETED`
- `EventPredicates.is_task_completed()` - Checks for `TASK_COMPLETED`
- `EventPredicates.is_reasoning()` - Checks for `REASONING*` events

**Sources:** [python/valuecell/core/types.py:454-474](), [python/valuecell/core/agent/decorator.py:140-234](), [python/valuecell/core/agent/responses.py:220-300]()

### Agent Configuration System

**Agent Card (Discovery):**

Agent cards in `configs/agent_cards/*.json` enable runtime discovery:

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Agent class name (exact match) | `"ResearchAgent"` |
| `url` | HTTP endpoint for A2A protocol | `"http://localhost:10001"` |
| `description` | Human-readable purpose | `"Document analysis agent"` |
| `capabilities.streaming` | Supports SSE streaming | `true` |
| `skills` | Array of skill definitions | `[{id, name, description, tags}]` |

**Agent Config (Model Settings):**

YAML files in `configs/agents/*.yaml` define model configurations:

```yaml
name: "Research Agent"
enabled: true

models:
  primary:
    model_id: "anthropic/claude-haiku-4.5"
    provider: "openrouter"

env_overrides:
  RESEARCH_AGENT_MODEL_ID: "models.primary.model_id"
```

**Loading Configuration:**

```python
from valuecell.utils.model import get_model_for_agent

class ResearchAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Loads configs/agents/research_agent.yaml
        self.model = get_model_for_agent("research_agent")
```

**Sources:** [docs/CONTRIBUTE_AN_AGENT.md:145-208](), [docs/CONTRIBUTE_AN_AGENT.md:210-245]()

### Creating a New Agent: Step-by-Step

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant FS as File System
    participant Wrapper as create_wrapped_agent
    participant Backend as AgentOrchestrator
    
    Dev->>FS: mkdir valuecell/agents/my_agent
    Dev->>FS: Create core.py (BaseAgent subclass)
    Dev->>FS: Create __main__.py (wrapper + serve)
    Dev->>FS: Create configs/agent_cards/my_agent.json
    Dev->>FS: Create configs/agents/my_agent.yaml
    
    Note over Dev,FS: Development Phase
    
    Dev->>Wrapper: python -m valuecell.agents.my_agent
    Wrapper->>FS: Load agent card for port/host
    Wrapper->>Backend: Register agent at URL
    Backend->>Wrapper: Send user queries via A2A
    Wrapper->>Dev: Stream responses to UI
```

**Sources:** [docs/CONTRIBUTE_AN_AGENT.md:47-142]()

### Response Factory Helper Functions

**Streaming Response Helpers**

The `_StreamResponseNamespace` class in [python/valuecell/core/agent/responses.py:16-138]() provides factory methods:

```mermaid
graph LR
    Agent["Agent Implementation"]
    
    Agent -->|"import"| StreamingNS["valuecell.core.agent.responses.streaming"]
    
    StreamingNS -->|"message_chunk()"| MC["StreamResponse(event=MESSAGE_CHUNK)"]
    StreamingNS -->|"tool_call_started()"| TCS["StreamResponse(event=TOOL_CALL_STARTED)"]
    StreamingNS -->|"tool_call_completed()"| TCC["StreamResponse(event=TOOL_CALL_COMPLETED)"]
    StreamingNS -->|"component_generator()"| CG["StreamResponse(event=COMPONENT_GENERATOR)"]
    StreamingNS -->|"done()"| DONE["StreamResponse(event=TASK_COMPLETED)"]
    StreamingNS -->|"failed()"| FAIL["StreamResponse(event=TASK_FAILED)"]
    
    MC -->|"yields to"| Executor["GenericAgentExecutor"]
    TCS -->|"yields to"| Executor
    TCC -->|"yields to"| Executor
    CG -->|"yields to"| Executor
    DONE -->|"yields to"| Executor
    FAIL -->|"yields to"| Executor
```

**Available Factory Methods:**

| Method | Returns | Usage |
|--------|---------|-------|
| `streaming.message_chunk(content)` | `StreamResponse(event=MESSAGE_CHUNK)` | Text output |
| `streaming.tool_call_started(id, name)` | `StreamResponse(event=TOOL_CALL_STARTED)` | Begin tool execution |
| `streaming.tool_call_completed(result, id, name)` | `StreamResponse(event=TOOL_CALL_COMPLETED)` | End tool execution |
| `streaming.component_generator(content, type, id?)` | `StreamResponse(event=COMPONENT_GENERATOR)` | UI components |
| `streaming.done(content?)` | `StreamResponse(event=TASK_COMPLETED)` | Success completion |
| `streaming.failed(content?)` | `StreamResponse(event=TASK_FAILED)` | Error completion |

**Complete Implementation Example:**

```python
from valuecell.core.types import BaseAgent, StreamResponse
from valuecell.core.agent.responses import streaming
from typing import AsyncGenerator, Optional, Dict

class MyAgent(BaseAgent):
    async def stream(
        self, 
        query: str, 
        conversation_id: str, 
        task_id: str,
        dependencies: Optional[Dict] = None
    ) -> AsyncGenerator[StreamResponse, None]:
        # Emit progress message
        yield streaming.message_chunk("Starting analysis...")
        
        # Tool execution with started/completed events
        yield streaming.tool_call_started("tool_1", "fetch_data")
        try:
            data = await self.fetch_data(query)
            yield streaming.tool_call_completed(
                f"Retrieved {len(data)} records", "tool_1", "fetch_data"
            )
        except Exception as e:
            yield streaming.failed(f"Tool execution failed: {e}")
            return
        
        # Stream result
        yield streaming.message_chunk(f"Analysis complete: {data}")
        
        # Signal completion
        yield streaming.done()
```

**Sources:** [python/valuecell/core/agent/responses.py:16-138](), [docs/CONTRIBUTE_AN_AGENT.md:346-461]()

---

## Testing and Quality Assurance

### Test Infrastructure and File Organization

**Test File Structure:**

```mermaid
graph TB
    TestRoot["python/valuecell/"]
    
    TestRoot --> CoreTests["core/coordinate/tests/"]
    TestRoot --> AgentTests["agents/*/tests/"]
    TestRoot --> ServerTests["server/tests/"]
    
    CoreTests --> OrchTest["test_orchestrator.py"]
    OrchTest -->|"tests"| OrchClass["AgentOrchestrator"]
    OrchTest -->|"fixtures"| MockServices["Mock services"]
    OrchTest -->|"uses"| PyTest["pytest + AsyncMock"]
    
    AgentTests --> CustomTest["test_agent_logic.py"]
    CustomTest -->|"tests"| AgentCore["Agent.stream()"]
    CustomTest -->|"mocks"| ModelFactory["ModelFactory"]
    
    ServerTests --> APITest["test_api_routes.py"]
    APITest -->|"tests"| FastAPIApp["FastAPI routes"]
    APITest -->|"uses"| TestClient["TestClient"]
```

**Key Test Files:**

| Test File | Tests | Key Assertions |
|-----------|-------|----------------|
| [python/valuecell/core/coordinate/tests/test_orchestrator.py:1-569]() | `AgentOrchestrator` | Streaming flow, planning, context management |
| `python/valuecell/agents/research_agent/tests/` | `ResearchAgent.stream()` | Response formatting, tool calls |
| `python/valuecell/server/tests/` | FastAPI routes | SSE endpoints, authentication |

**Running Tests:**

```bash
# All tests with coverage
make test

# Specific test file (relative to project root)
uv run pytest python/valuecell/core/coordinate/tests/test_orchestrator.py

# With verbose output and coverage
uv run pytest -vv --cov=valuecell --cov-report=html

# Run only tests matching pattern
uv run pytest -k "test_happy_path"
```

**Test Execution Flow:**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant PyTest as "pytest runner"
    participant Fixtures as "Fixtures/Mocks"
    participant TestCase as "Test Function"
    participant Assert as "Assertions"
    
    Dev->>PyTest: "uv run pytest"
    PyTest->>Fixtures: "Setup fixtures (@pytest.fixture)"
    Note over Fixtures: Mock AgentOrchestrator services<br/>Mock model factories<br/>Mock agent clients
    
    Fixtures->>TestCase: "Pass fixtures as arguments"
    TestCase->>TestCase: "Execute test logic"
    TestCase->>Assert: "assert conditions"
    
    alt Test Passes
        Assert-->>PyTest: "✓ Pass"
    else Test Fails
        Assert-->>PyTest: "✗ Fail with diff"
    end
    
    PyTest->>Dev: "Coverage report (≥90%)"
```

**Example Test Pattern from [python/valuecell/core/coordinate/tests/test_orchestrator.py:309-338]():**

The orchestrator tests use fixture composition to create isolated test environments:

- `@pytest.fixture` decorators create reusable mock objects
- `mock_conversation_manager`, `mock_task_manager` provide database mocks
- `orchestrator` fixture composes all mocks into testable instance
- Tests use `async for` to consume generator responses
- Assertions verify mock method calls: `mock_task_manager.update_task.assert_called_once()`

**Coverage Requirements:**
- **Minimum:** 90% line coverage
- **Enforced by:** GitHub Actions CI [.github/workflows/]()
- **Report format:** `--cov-report=term-missing` shows uncovered lines
- **HTML reports:** Generated in `htmlcov/` directory

**Sources:** [python/valuecell/core/coordinate/tests/test_orchestrator.py:1-569](), [.github/CONTRIBUTING.md:313-333]()

### Debugging and Development Tools

**Debug Mode Environment Variable**

The `AGENT_DEBUG_MODE` flag in [python/valuecell/utils/env.py:55-61]() controls verbose logging:

```mermaid
graph TB
    EnvFile[".env file<br/>AGENT_DEBUG_MODE=true"]
    StartScript["start.sh / start.ps1<br/>Line 104-105"]
    
    EnvFile -->|"loaded by"| LoadEnvEarly["load_env_file_early()<br/>python/valuecell/__init__.py:24-76"]
    StartScript -->|"sets"| LoadEnvEarly
    
    LoadEnvEarly -->|"calls"| CheckFunc["agent_debug_mode_enabled()<br/>python/valuecell/utils/env.py:55-61"]
    
    CheckFunc -->|"if True"| LoggingEnhanced["Enhanced Logging Active"]
    
    LoggingEnhanced --> ModelLogs["Model prompts/completions<br/>in ModelFactory"]
    LoggingEnhanced --> ToolLogs["Tool call arguments/results<br/>in GenericAgentExecutor"]
    LoggingEnhanced --> PlanLogs["Planning decisions<br/>in ExecutionPlanner"]
    LoggingEnhanced --> OrchLogs["Orchestration flow<br/>in AgentOrchestrator"]
```

**What Gets Logged When Enabled:**

| Component | Log Location | Information Logged |
|-----------|--------------|-------------------|
| `ModelFactory` | `python/valuecell/adapters/models/factory.py` | LLM prompts, completions, token counts |
| `GenericAgentExecutor` | [python/valuecell/core/agent/decorator.py:140-234]() | Tool execution traces, event queue updates |
| `ExecutionPlanner` | `python/valuecell/core/plan/planner.py` | Task decomposition, agent selection |
| `AgentOrchestrator` | [python/valuecell/core/coordinate/orchestrator.py:124-225]() | Session lifecycle, context management |

**Enabling Debug Mode:**

```bash
# Method 1: In system .env file
echo "AGENT_DEBUG_MODE=true" >> ~/.config/valuecell/.env  # Linux
echo "AGENT_DEBUG_MODE=true" >> ~/Library/Application\ Support/ValueCell/.env  # macOS

# Method 2: Inline when starting
AGENT_DEBUG_MODE=true ./start.sh

# Method 3: Inline for single agent
AGENT_DEBUG_MODE=true python -m valuecell.agents.research_agent
```

**Log Output Example:**

When debug mode is enabled, you'll see detailed traces like:
```
[AgentOrchestrator] process_user_input: starting background session for conversation conv-123
[AgentOrchestrator] _handle_new_request: starting planner for conversation conv-123, thread thread-456
[ExecutionPlanner] Analyzing request with planning LLM...
[ModelFactory] Sending prompt to openrouter/anthropic/claude-haiku-4.5 (temperature=0.5)
[TaskExecutor] _execute_single_task_run: acquiring client for agent ResearchAgent (task=task-789)
[GenericAgentExecutor] execute: Task received by ResearchAgent
```

**⚠️ Security Warning:** Debug mode logs may contain:
- User queries and responses
- API keys in request headers (if improperly configured)
- Internal system prompts
- Model completions with potentially sensitive data

**Never enable in production environments.**

**Sources:** [python/valuecell/utils/env.py:55-61](), [python/valuecell/__init__.py:24-76](), [python/valuecell/core/coordinate/orchestrator.py:124-225](), [python/valuecell/core/agent/decorator.py:140-234]()

### Local Development Server

The `start.sh` and `start.ps1` scripts automatically enable debug mode for local development:

```bash
# Start full stack with debug mode
./start.sh

# Backend only with debug mode
./start.sh --no-frontend

# Frontend only
./start.sh --no-backend
```

**Sources:** [start.sh:99-106](), [start.ps1:158-175]()

---

## Contributing Code

### Git Workflow and PR Lifecycle

**Contribution Process Flow:**

```mermaid
flowchart TB
    Fork["1. Fork valuecell repository<br/>github.com/ValueCell-ai/valuecell"]
    Clone["2. Clone: git clone <your-fork>"]
    Branch["3. Create branch:<br/>git checkout -b feat/agent-name"]
    
    Code["4. Implement changes"]
    Format["5. make format<br/>(ruff format + isort)"]
    Lint["6. make lint<br/>(ruff check)"]
    Test["7. make test<br/>(pytest --cov)"]
    
    Commit["8. git commit -m 'feat(agents): add feature'"]
    Push["9. git push origin feat/agent-name"]
    PR["10. Create Pull Request on GitHub"]
    
    CILint["CI: Lint Job<br/>.github/workflows/lint.yml"]
    CIStyle["CI: Style Job<br/>.github/workflows/style.yml"]
    CITest["CI: Test Job<br/>.github/workflows/test.yml"]
    
    Review["11. Code Review by maintainers"]
    RequestChanges["Request changes"]
    Approve["Approve PR"]
    Merge["12. Merge to main"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Code
    
    Code --> Format
    Format -->|"Formatted"| Lint
    Format -->|"Format errors"| Code
    
    Lint -->|"No violations"| Test
    Lint -->|"Lint errors"| Code
    
    Test -->|"Tests pass (≥90% coverage)"| Commit
    Test -->|"Test failures"| Code
    
    Commit --> Push
    Push --> PR
    
    PR --> CILint
    PR --> CIStyle
    PR --> CITest
    
    CILint -->|"✓ Pass"| Review
    CIStyle -->|"✓ Pass"| Review
    CITest -->|"✓ Pass"| Review
    
    CILint -->|"✗ Fail"| RequestChanges
    CIStyle -->|"✗ Fail"| RequestChanges
    CITest -->|"✗ Fail"| RequestChanges
    
    Review --> RequestChanges
    Review --> Approve
    
    RequestChanges --> Code
    Approve --> Merge
```

**CI/CD Pipeline Details:**

The GitHub Actions workflows in `.github/workflows/` run three parallel jobs:

| Job | Workflow File | Commands Executed | Failure Condition |
|-----|---------------|-------------------|-------------------|
| Lint | `.github/workflows/lint.yml` | `ruff check python/valuecell` | Any style violations |
| Style | `.github/workflows/style.yml` | `isort --check` + `ruff format --check` | Unformatted code |
| Test | `.github/workflows/test.yml` | `pytest --cov=valuecell --cov-fail-under=90` | Coverage < 90% or test failure |

**All three jobs must pass** before the PR can be merged.

**Sources:** [.github/CONTRIBUTING.md:371-428](), [.github/workflows/]()

### Commit Convention

ValueCell follows conventional commit format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Commit Types:**

| Type | Purpose | Example |
|------|---------|---------|
| `feat` | New feature | `feat(agents): add sentiment analysis agent` |
| `fix` | Bug fix | `fix(strategy): correct position calculation` |
| `docs` | Documentation | `docs: update agent development guide` |
| `style` | Code style | `style: format with ruff` |
| `refactor` | Code refactoring | `refactor(api): simplify route handlers` |
| `test` | Test changes | `test: add integration tests for orchestrator` |
| `chore` | Maintenance | `chore: update dependencies` |

**Sources:** [.github/CONTRIBUTING.md:339-367]()

### Pull Request Requirements

**Pre-submission Checklist:**

- ✅ All CI checks pass (lint, style, test)
- ✅ Code follows style guidelines
- ✅ Tests included and passing
- ✅ Documentation updated (if applicable)
- ✅ Commits follow conventional format
- ✅ PR description clearly explains changes

**PR Template Fields:**
1. **What:** Brief description of changes
2. **Why:** Motivation and context
3. **How:** Implementation approach
4. **Testing:** How changes were tested
5. **Screenshots:** For UI changes

**Sources:** [.github/CONTRIBUTING.md:414-428]()

### Local Development Commands

**Quality Assurance Commands:**

The `Makefile` in the project root provides unified commands for code quality:

```mermaid
graph LR
    Dev["Developer"]
    
    Dev -->|"make format"| FormatCmd["Makefile target: format"]
    Dev -->|"make lint"| LintCmd["Makefile target: lint"]
    Dev -->|"make test"| TestCmd["Makefile target: test"]
    
    FormatCmd -->|"executes"| Isort["isort python/valuecell"]
    FormatCmd -->|"executes"| RuffFmt["ruff format python/valuecell"]
    
    LintCmd -->|"executes"| RuffCheck["ruff check python/valuecell"]
    
    TestCmd -->|"executes"| Pytest["pytest --cov=valuecell<br/>--cov-report=term-missing<br/>--cov-fail-under=90"]
```

**Command Reference:**

| Command | Tools Used | Purpose | Exit Code on Failure |
|---------|-----------|---------|---------------------|
| `make format` | `isort`, `ruff format` | Auto-fix imports and formatting | N/A (auto-fixes) |
| `make lint` | `ruff check` | Detect style violations | Non-zero |
| `make test` | `pytest` | Run test suite with coverage | Non-zero if coverage < 90% |

**Configuration Files:**

- **Python Quality:** [python/pyproject.toml]() - Ruff, isort, pytest settings
- **Frontend Quality:** [frontend/biome.json]() - Biome (TypeScript linter/formatter)

**Pre-commit Workflow:**

Before committing code, run this sequence locally to match CI checks:

```bash
# Step 1: Auto-fix formatting issues
make format

# Step 2: Check for remaining violations
make lint

# Step 3: Verify tests pass with coverage
make test

# Step 4: Stage and commit if all pass
git add .
git commit -m "feat(component): description"
```

This ensures your PR will pass CI checks on the first attempt.

**Sources:** [.github/CONTRIBUTING.md:278-333](), [python/pyproject.toml]()

---

## Development Tooling Reference

### Quick Command Reference

**Makefile Commands:**

| Command | Underlying Tools | Files Affected | Purpose |
|---------|-----------------|----------------|---------|
| `make format` | `isort`, `ruff format` | `python/valuecell/**/*.py` | Auto-fix imports and code style |
| `make lint` | `ruff check` | `python/valuecell/**/*.py` | Report style violations |
| `make test` | `pytest` | `python/valuecell/**/test_*.py` | Run tests with coverage |

**Direct Tool Invocation:**

```bash
# Python formatting (via uv)
uv run isort python/valuecell
uv run ruff format python/valuecell
uv run ruff check python/valuecell --fix

# Frontend formatting (via bun)
cd frontend
bun run check:fix
bun run format:fix

# Test execution
uv run pytest python/valuecell/core/coordinate/tests/
uv run pytest -k "test_orchestrator" -vv
```

### Environment Variables for Developers

**System Configuration:**

Variables loaded from [python/valuecell/__init__.py:24-76]() via `load_env_file_early()`:

| Variable | Purpose | Function Reference | Default |
|----------|---------|-------------------|---------|
| `AGENT_DEBUG_MODE` | Enable verbose logging | [python/valuecell/utils/env.py:55-61]() `agent_debug_mode_enabled()` | `false` |
| `LANG` | UI language | [python/valuecell/utils/i18n_utils.py]() `get_current_language()` | OS locale |
| `TIMEZONE` | System timezone | [python/valuecell/utils/i18n_utils.py]() `get_current_timezone()` | OS timezone |

**Agent Model Configuration Pattern:**

Agents use the `env_overrides` mapping in their YAML configs to read environment variables. Pattern defined in `python/configs/agents/*.yaml`:

```yaml
# Example from configs/agents/research_agent.yaml
env_overrides:
  RESEARCH_AGENT_MODEL_ID: "models.primary.model_id"
  RESEARCH_AGENT_PROVIDER: "models.primary.provider"
  RESEARCH_AGENT_TEMPERATURE: "models.primary.parameters.temperature"
```

**Loading Flow:**

```mermaid
graph LR
    EnvVar["Environment Variable<br/>RESEARCH_AGENT_MODEL_ID"]
    YAML["configs/agents/research_agent.yaml<br/>env_overrides mapping"]
    ConfigMgr["ConfigManager<br/>python/valuecell/config/manager.py"]
    GetModel["get_model_for_agent('research_agent')<br/>python/valuecell/utils/model.py"]
    AgentInit["ResearchAgent.__init__()<br/>python/valuecell/agents/research_agent/core.py"]
    
    EnvVar -->|"read by"| ConfigMgr
    YAML -->|"loaded by"| ConfigMgr
    ConfigMgr -->|"provides config to"| GetModel
    GetModel -->|"returns model instance"| AgentInit
```

**Example Override:**

```bash
# Override research agent's model at runtime
export RESEARCH_AGENT_MODEL_ID="anthropic/claude-3.5-sonnet"
export RESEARCH_AGENT_PROVIDER="openrouter"
export RESEARCH_AGENT_TEMPERATURE="0.9"

# Start agent with overrides
python -m valuecell.agents.research_agent
```

**Sources:** [python/valuecell/__init__.py:24-76](), [python/valuecell/utils/env.py:55-61](), [python/valuecell/config/manager.py](), [python/configs/agents/]()

### Code Navigation Map

**Core Framework Modules:**

```mermaid
graph TB
    CoreRoot["python/valuecell/core/"]
    
    CoreRoot --> Types["types.py<br/>BaseAgent abstract class<br/>StreamResponse/NotifyResponse<br/>Event type enums"]
    
    CoreRoot --> AgentDir["agent/"]
    AgentDir --> Decorator["decorator.py<br/>create_wrapped_agent()<br/>GenericAgentExecutor<br/>A2A server setup"]
    AgentDir --> Responses["responses.py<br/>streaming namespace<br/>notification namespace<br/>EventPredicates"]
    AgentDir --> Connect["connect.py<br/>RemoteConnections<br/>Agent discovery"]
    
    CoreRoot --> CoordDir["coordinate/"]
    CoordDir --> Orchestrator["orchestrator.py<br/>AgentOrchestrator<br/>ExecutionContext<br/>process_user_input()"]
    CoordDir --> Services["services.py<br/>AgentServiceBundle"]
    
    CoreRoot --> PlanDir["plan/"]
    PlanDir --> Planner["planner.py<br/>ExecutionPlanner<br/>create_plan()"]
    PlanDir --> Models["models.py<br/>ExecutionPlan<br/>Task definitions"]
    
    CoreRoot --> TaskDir["task/"]
    TaskDir --> Executor["executor.py<br/>TaskExecutor<br/>execute_plan()"]
    TaskDir --> TaskSvc["service.py<br/>TaskService<br/>Task lifecycle"]
```

**Key File Paths and Responsibilities:**

| File | Key Classes/Functions | Purpose |
|------|----------------------|---------|
| [python/valuecell/core/types.py:449-496]() | `BaseAgent` | Abstract base for all agents |
| [python/valuecell/core/agent/decorator.py:262-284]() | `create_wrapped_agent()` | Wraps agent with A2A server |
| [python/valuecell/core/agent/decorator.py:125-248]() | `GenericAgentExecutor` | Executes agent via A2A protocol |
| [python/valuecell/core/agent/responses.py:16-138]() | `streaming` namespace | Response factory methods |
| [python/valuecell/core/coordinate/orchestrator.py:68-644]() | `AgentOrchestrator` | Coordinates planning and execution |
| [python/valuecell/core/task/executor.py:95-516]() | `TaskExecutor` | Manages task execution and streaming |

**Configuration File Structure:**

```
python/configs/
├── agent_cards/                          # Agent discovery (JSON)
│   ├── research_agent.json               # name, url, skills, capabilities
│   ├── strategy_agent.json
│   └── news_agent.json
├── agents/                               # Agent configuration (YAML)
│   ├── research_agent.yaml               # models, env_overrides
│   ├── strategy_agent.yaml
│   └── news_agent.yaml
├── providers/                            # LLM provider configs (YAML)
│   ├── openrouter.yaml                   # connection, models, defaults
│   ├── siliconflow.yaml
│   └── google.yaml
└── prompts/                              # Strategy prompts (TXT)
    ├── long_short_strategy.txt
    └── grid_strategy.txt
```

**Server and API Modules:**

| File | Key Components | Purpose |
|------|----------------|---------|
| `python/valuecell/server/main.py` | `app: FastAPI`, `lifespan()` | Application entry point |
| `python/valuecell/server/routes/agent.py` | `/agent/stream` endpoint | SSE streaming API |
| `python/valuecell/server/db/init_db.py` | `init_database()` | Database schema creation |
| `python/valuecell/utils/env.py` | `get_system_env_dir()`, `load_env_file_early()` | Environment management |
| `python/valuecell/utils/model.py` | `get_model_for_agent()` | Model loading utilities |

**Sources:** [python/valuecell/core/types.py](), [python/valuecell/core/agent/decorator.py](), [python/valuecell/core/coordinate/orchestrator.py](), [.github/CONTRIBUTING.md:115-124]()

---

## Getting Help

**Resources:**
- 💬 **Discord:** [https://discord.com/invite/84Kex3GGAh](https://discord.com/invite/84Kex3GGAh)
- 📧 **Email:** public@valuecell.ai
- 🐛 **Issues:** GitHub issue tracker

**Related Documentation:**
- For detailed agent implementation patterns, see [Contributing Custom Agents](#5.1)
- For testing strategies and coverage requirements, see [Testing and Quality Assurance](#5.2)
- For PR process and contribution standards, see [Contributing Guidelines](#5.3)

**Sources:** [.github/CONTRIBUTING.md:440-450](), [docs/CONTRIBUTE_AN_AGENT.md:504-513]()

---

