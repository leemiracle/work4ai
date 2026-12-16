<!-- source: DeepWiki mcp.deepwiki.com · repo buzzer-re/Rikugan · page 10 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.python-version](.python-version)
- [AGENTS.md](AGENTS.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [assets/clean_ctf.png](assets/clean_ctf.png)
- [ci-local.sh](ci-local.sh)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of contributing to Rikugan, including development environment setup, code organization, quality standards, and extension points. It serves as an entry point for developers who want to modify, extend, or contribute to the codebase.

For detailed information about specific development topics:
- **Initial setup and dependencies**: See [Development Setup](#10.1)
- **Code patterns and conventions**: See [Architecture Patterns](#10.2)
- **Testing and continuous integration**: See [Testing and CI](#10.3)
- **Adding new LLM providers**: See [Adding New Providers](#10.4)
- **Creating custom UI components**: See [Extending the UI](#10.5)
- **Adding new tools**: See [Creating Custom Tools](#6.5)

---

## Development Environment Setup

Rikugan supports development against both **IDA Pro 9.0+** and **Binary Ninja** with a shared core. The development setup uses symbolic links to install the plugin in development mode, allowing changes to take effect immediately on host restart.

### Quick Setup

Clone the repository and symlink it into the host plugin directory:

```bash
# Binary Ninja (macOS example)
git clone https://github.com/buzzer-re/Rikugan
ln -s "$(pwd)/rikugan" ~/Library/Application\ Support/Binary\ Ninja/plugins/rikugan

# IDA Pro (Linux example)
ln -s "$(pwd)/rikugan" ~/.idapro/plugins/rikugan
```

Install development dependencies:

```bash
pip install ruff mypy pytest desloppify
pip install anthropic openai google-genai tomli
```

The local CI script validates your changes before pushing:

```bash
./ci-local.sh          # Check only
./ci-local.sh --fix    # Auto-fix formatting issues
```

For complete setup instructions across all platforms, see [Development Setup](#10.1).

**Sources:** [DEVELOPMENT.md:20-63](), [install.sh:1-220](), [ci-local.sh:1-151]()

---

## Code Organization

The codebase is organized into host-specific and host-agnostic packages. The directory structure follows a layered architecture where shared components live in top-level packages, and host-specific code lives in dedicated subdirectories.

### Directory Structure

```mermaid
graph TB
    subgraph "Entry Points"
        IDAEntry["rikugan_plugin.py<br/>IDA Pro entry"]
        BNEntry["rikugan_binaryninja.py<br/>Binary Ninja entry"]
    end
    
    subgraph "Host-Specific Packages"
        IDAPackage["rikugan/ida/<br/>IDA Pro integration"]
        IDATools["rikugan/ida/tools/registry.py<br/>create_default_registry()"]
        IDAUI["rikugan/ida/ui/panel.py<br/>RikuganPlugmod"]
        
        BNPackage["rikugan/binja/<br/>Binary Ninja integration"]
        BNTools["rikugan/binja/tools/registry.py<br/>create_default_registry()"]
        BNUI["rikugan/binja/ui/panel.py<br/>RikuganSidebarWidget"]
    end
    
    subgraph "Shared Core Packages"
        Agent["rikugan/agent/<br/>AgentLoop, system prompts"]
        Core["rikugan/core/<br/>Config, errors, types"]
        Tools["rikugan/tools/<br/>IDA tool implementations"]
        Providers["rikugan/providers/<br/>LLM provider adapters"]
        UI["rikugan/ui/<br/>Qt widgets, PanelCore"]
        State["rikugan/state/<br/>SessionState, SessionHistory"]
        Skills["rikugan/skills/<br/>SkillRegistry, built-ins"]
        MCP["rikugan/mcp/<br/>MCPManager, MCPClient"]
    end
    
    IDAEntry --> IDAPackage
    BNEntry --> BNPackage
    
    IDAPackage --> IDATools
    IDAPackage --> IDAUI
    BNPackage --> BNTools
    BNPackage --> BNUI
    
    IDATools --> Tools
    BNTools -.-> Agent
    IDATools --> Agent
    
    IDAUI --> UI
    BNUI --> UI
    
    UI --> State
    Agent --> Providers
    Agent --> Core
    Agent --> Skills
    Agent --> MCP
```

### Key Package Responsibilities

| Package | Purpose | Key Files |
|---------|---------|-----------|
| `rikugan/agent/` | Agent orchestration, turn cycle | [loop.py](), [system_prompt.py](), [exploration_mode.py]() |
| `rikugan/core/` | Shared infrastructure | [config.py](), [types.py](), [errors.py](), [sanitize.py]() |
| `rikugan/providers/` | LLM provider adapters | [base.py](), [registry.py](), [anthropic_provider.py]() |
| `rikugan/tools/` | IDA tool implementations | [base.py](), [registry.py](), [decompiler.py](), [microcode.py]() |
| `rikugan/binja/tools/` | Binary Ninja tools | [common.py](), [il.py](), [il_transform.py]() |
| `rikugan/ui/` | Shared Qt widgets | [panel_core.py](), [chat_view.py](), [message_widgets.py]() |
| `rikugan/state/` | Session persistence | [session.py](), [history.py]() |
| `rikugan/skills/` | Skill system | [registry.py](), [loader.py](), [builtins/]() |
| `rikugan/mcp/` | MCP client integration | [manager.py](), [client.py](), [bridge.py]() |

**Sources:** [AGENTS.md:8-134](), [README.md:1-105]()

---

## Quality Standards and CI Pipeline

All contributions must pass four required quality gates before merging. The CI pipeline runs on every pull request to `main` and enforces code style, type safety, test coverage, and objective code quality.

### CI Pipeline Architecture

```mermaid
graph LR
    PR["Pull Request<br/>to main"]
    
    subgraph "CI Jobs (.github/workflows/ci.yml)"
        Ruff["Ruff Job<br/>python -m ruff"]
        Mypy["Mypy Job<br/>python -m mypy"]
        Pytest["Pytest Job<br/>python -m pytest"]
        Desloppify["Desloppify Job<br/>desloppify scan"]
    end
    
    Gate["CI Gate Job<br/>needs: all"]
    Merge["Merge to main"]
    
    PR --> Ruff
    PR --> Mypy
    PR --> Pytest
    PR --> Desloppify
    
    Ruff --> Gate
    Mypy --> Gate
    Pytest --> Gate
    Desloppify --> Gate
    
    Gate -->|All pass| Merge
    Gate -->|Any fail| Blocked["Merge blocked"]
```

### Quality Gates

| Gate | Tool | Enforces | Configuration |
|------|------|----------|---------------|
| **Ruff Format** | `python -m ruff format` | Code formatting (line length, quotes, whitespace) | [pyproject.toml:1-4]() |
| **Ruff Lint** | `python -m ruff check` | Style rules, unused imports, modernization | [pyproject.toml:5-14]() |
| **Mypy** | `python -m mypy` | Type correctness on `core/` and `providers/` | [pyproject.toml:16-23]() |
| **Pytest** | `python -m pytest` | All tests under `tests/` must pass | [.github/workflows/ci.yml:48-63]() |
| **Desloppify** | `desloppify scan` | Objective code quality ≥ 89.0/100 | [.github/workflows/ci.yml:66-151]() |

### Local Validation

Run the local CI script before pushing to catch issues early:

```bash
./ci-local.sh          # Validate all checks
./ci-local.sh --fix    # Auto-fix ruff formatting
```

The script mirrors the GitHub Actions pipeline and installs missing tools automatically. It uses `uv` if available to ensure Python 3.11 for reproducible desloppify scores matching CI.

**Python Version Note:** GitHub Actions uses Python 3.11. The `.python-version` file pins to 3.11 for consistent scoring. Different Python versions produce different AST structures, affecting desloppify's objective score by ~0.5 points.

**Sources:** [.github/workflows/ci.yml:1-173](), [ci-local.sh:1-151](), [pyproject.toml:1-29](), [.python-version:1-2]()

---

## Extension Points

Rikugan provides multiple extension points for adding custom functionality without modifying core code. Extensions can be implemented as:

### Extension Architecture

```mermaid
graph TB
    subgraph "Provider Extensions"
        ProviderReg["ProviderRegistry<br/>providers/registry.py"]
        ProviderBase["LLMProvider ABC<br/>providers/base.py"]
        CustomProv["Custom Provider<br/>Implement interface"]
        
        ProviderReg --> ProviderBase
        CustomProv -.->|"implements"| ProviderBase
    end
    
    subgraph "Tool Extensions"
        ToolReg["ToolRegistry<br/>tools/registry.py"]
        ToolDec["@tool decorator<br/>tools/base.py"]
        CustomTool["Custom Tool<br/>@tool(category='...')"]
        
        ToolReg --> ToolDec
        CustomTool -.->|"uses"| ToolDec
    end
    
    subgraph "UI Extensions"
        PanelCore["PanelCore<br/>ui/panel_core.py"]
        ChatView["ChatView<br/>ui/chat_view.py"]
        CustomWidget["Custom Widget<br/>Handle TurnEvent"]
        
        PanelCore --> ChatView
        CustomWidget -.->|"integrates"| PanelCore
    end
    
    subgraph "Skill Extensions"
        SkillReg["SkillRegistry<br/>skills/registry.py"]
        SkillLoader["Skill Loader<br/>skills/loader.py"]
        CustomSkill["Custom SKILL.md<br/>YAML + prompt"]
        
        SkillReg --> SkillLoader
        CustomSkill -.->|"discovered by"| SkillLoader
    end
    
    subgraph "MCP Extensions"
        MCPMgr["MCPManager<br/>mcp/manager.py"]
        MCPBridge["MCP Bridge<br/>mcp/bridge.py"]
        MCPServer["External MCP Server<br/>stdio protocol"]
        
        MCPMgr --> MCPBridge
        MCPServer -.->|"tools via"| MCPBridge
    end
```

### Extension Types

| Extension Type | Implementation | Entry Point | Documentation |
|----------------|----------------|-------------|---------------|
| **LLM Providers** | Implement `LLMProvider` interface | [providers/base.py:15-100]() | See [Adding New Providers](#10.4) |
| **Tools** | Use `@tool` decorator | [tools/base.py:50-150]() | See [Creating Custom Tools](#6.5) |
| **UI Widgets** | Subclass Qt widgets, handle `TurnEvent` | [ui/panel_core.py:1-800]() | See [Extending the UI](#10.5) |
| **Skills** | Create `SKILL.md` with YAML frontmatter | [skills/loader.py:1-150]() | See [Skills System](#7.4) |
| **MCP Servers** | External stdio servers | [mcp/manager.py:1-200]() | See [MCP Integration](#6.4) |
| **Hosts** | New platform integration | [AGENTS.md:275-283]() | See Architecture Patterns |

**Sources:** [AGENTS.md:229-307](), [README.md:40-84]()

---

## Development Workflow

Rikugan follows a structured branch workflow with automated quality gates and clear release process.

### Branch Model

```mermaid
graph LR
    Dev["dev branch<br/>Integration"]
    Main["main branch<br/>Production"]
    
    subgraph "Feature Branches"
        Feat["feat/feature-name"]
        Fix["fix/bug-name"]
        Refactor["refactor/cleanup"]
        Chore["chore/deps"]
    end
    
    Release["Release Tag<br/>v0.x.x"]
    BNPlugin["Binary Ninja<br/>Plugin Manager"]
    GHRelease["GitHub Release"]
    
    Feat --> Dev
    Fix --> Dev
    Refactor --> Dev
    Chore --> Dev
    
    Dev -->|PR + CI| Main
    Main --> Release
    Release --> GHRelease
    Release --> BNPlugin
```

### Workflow Steps

1. **Create feature branch** from `dev`:
   ```bash
   git checkout dev
   git pull
   git checkout -b feat/my-feature
   ```

2. **Develop with local validation**:
   ```bash
   # Make changes
   ./ci-local.sh          # Validate before commit
   git commit -m "feat(scope): description"
   ```

3. **Push and create PR** targeting `dev`:
   ```bash
   git push -u origin feat/my-feature
   # Open PR on GitHub
   ```

4. **CI validates** all four quality gates automatically

5. **Merge to dev** after review and CI pass

6. **Release process** (maintainers only):
   - Merge `dev` → `main` via PR
   - Bump `version` in `plugin.json`
   - Tag and push: `git tag v0.x.x && git push origin v0.x.x`
   - GitHub Actions creates release
   - Binary Ninja plugin manager auto-updates

### Commit Conventions

| Prefix | Scope | Example |
|--------|-------|---------|
| `feat(scope)` | New feature | `feat(agent): add streaming cancellation` |
| `fix(scope)` | Bug fix | `fix(binja): handle missing function gracefully` |
| `refactor(scope)` | Code restructure | `refactor(providers): extract retry logic` |
| `security` | Security fix | `security: strip homoglyph sequences in sanitize.py` |
| `chore(scope)` | Dependencies, tooling | `chore(deps): update anthropic to 0.40.0` |
| `docs` | Documentation | `docs: update tool registration guide` |

**Scope** should be the subsystem: `agent`, `binja`, `ida`, `ui`, `providers`, `mcp`, `skills`, `core`, `installer`.

**Sources:** [DEVELOPMENT.md:66-87](), [AGENTS.md:359-411](), [.github/workflows/ci.yml:1-173]()

---

## Development Standards

### Python Style Rules

The codebase enforces strict Python style rules for consistency and maintainability:

- **Type hints everywhere**: All function signatures, dataclass fields, and return types must have type annotations
- **`from __future__ import annotations`**: Required at the top of every module
- **Dataclasses over dicts**: Structured data uses `@dataclass`, not loose dictionaries
- **No bare `except:`**: Always catch specific exceptions from the hierarchy in `core/errors.py`
- **f-strings only**: Never use `%` or `.format()` for string formatting
- **No mutable default arguments**: Use `field(default_factory=...)` in dataclasses

### Import Discipline

Special rules apply to host API imports to prevent crashes:

```python
# ❌ WRONG — crashes when loaded in wrong host
import ida_funcs

# ✅ CORRECT — safe host API import
try:
    ida_funcs = importlib.import_module("ida_funcs")
except ImportError:
    ida_funcs = None
```

Host API modules (`ida_*`, `binaryninja`) must always be imported via `importlib.import_module()` inside `try/except ImportError` blocks. This prevents Shiboken UAF crashes in IDA Pro and allows the codebase to load gracefully when the wrong host is active.

### Thread Safety Requirements

**IDA Pro**: All IDA API calls must run on the main thread. The `@idasync` decorator in [core/thread_safety.py]() handles this automatically when applied by the `@tool` decorator.

**Binary Ninja**: API is thread-safe, no special handling needed.

**Qt**: Never emit signals from background threads. Use `queue.Queue` and poll with `QTimer` instead. See [ui/panel_core.py:400-500]() for the event queue pattern.

### Error Handling

Use the exception hierarchy in [core/errors.py]():

- `ToolError` — Tool-level failures (bad input, API call failed)
- `ProviderError` / `RateLimitError` — LLM API issues (automatic retry)
- `CancellationError` — User cancellation (propagates to top level)
- `AgentError` — Agent orchestration failures

Never catch and swallow `CancellationError`. The `_check_cancelled()` pattern must appear:
- At the top of retry loops
- Inside backoff sleep loops (every 0.5s)
- Before each tool execution
- In streaming chunk loops

**Sources:** [AGENTS.md:414-489](), [DEVELOPMENT.md:1-187]()

---

## Security Considerations

Rikugan processes **adversarial binaries** whose content flows directly into LLM prompts. All data paths from the binary to the model or UI are attack surfaces.

### Sanitization Pipeline

```mermaid
graph TB
    Binary["Binary Data<br/>strings, names, code"]
    MCP["MCP Server<br/>External results"]
    Memory["RIKUGAN.md<br/>Persistent memory"]
    
    subgraph "Sanitization Layer (core/sanitize.py)"
        StripMarkers["strip_injection_markers()<br/>Remove role markers"]
        SanitizeTool["sanitize_tool_result()<br/>Wrap in delimiters"]
        SanitizeMCP["sanitize_mcp_result()<br/>Untrusted preamble"]
        SanitizeMem["sanitize_memory()<br/>Truncate + strip"]
    end
    
    Prompt["System Prompt<br/>with DATA_INTEGRITY_SECTION"]
    LLM["LLM Provider"]
    
    Binary --> StripMarkers
    StripMarkers --> SanitizeTool
    SanitizeTool --> Prompt
    
    MCP --> SanitizeMCP
    SanitizeMCP --> Prompt
    
    Memory --> SanitizeMem
    SanitizeMem --> Prompt
    
    Prompt --> LLM
```

### Required Sanitization Points

| Data Source | Sanitization | Applied Where |
|-------------|--------------|---------------|
| **Binary strings/names** | `strip_injection_markers()` | At point of entry in tool results |
| **Tool results** | `sanitize_tool_result()` | Before appending to conversation |
| **MCP server output** | `sanitize_mcp_result()` | In [mcp/client.py]() |
| **RIKUGAN.md** | `sanitize_memory()` | When loading into system prompt |
| **Context compaction** | `strip_injection_markers()` | On summary snippets |
| **Save memory** | `strip_injection_markers()` | Before writing to disk |

### Script Execution Safety

The `execute_python` tool is the highest-risk surface:

1. **Blocklist check** — Rejects code containing `subprocess`, `os.system`, `os.exec*`, `os.spawn*`, `Popen` before user sees it
2. **Mandatory approval** — Every script shows syntax-highlighted preview, requires Allow/Deny
3. **Sandboxed execution** — Runs in controlled namespace with redirected stdout/stderr
4. **No binary execution** — Agent cannot run the target binary

Blocklist patterns are defined in [tools/script_guard.py]() and compiled at module load time.

**Sources:** [AGENTS.md:492-546](), [README.md:94-103]()

---

## Next Steps

For detailed information on specific development topics:

- **Setting up your environment**: [Development Setup](#10.1)
- **Code organization patterns**: [Architecture Patterns](#10.2)
- **Running tests and CI**: [Testing and CI](#10.3)
- **Adding LLM providers**: [Adding New Providers](#10.4)
- **Creating UI components**: [Extending the UI](#10.5)
- **Adding tools**: [Creating Custom Tools](#6.5)
- **Creating skills**: [Skills System](#7.4)
- **MCP integration**: [MCP Integration](#6.4)

For comprehensive technical documentation, see [AGENTS.md]() in the repository root.

---

