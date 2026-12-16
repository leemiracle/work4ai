<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 13 License and Contributing · fetched 2026-11-16 -->

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)

</details>



This document covers the legal terms under which DecompAI is distributed and provides guidelines for contributors. It explains the MIT License with custom attribution requirements, coding conventions, testing practices, commit message formats, and security considerations for safe development.

For project structure and module organization details, see [Project Structure](#9.1). For deployment and building container images, see [Deployment](#10).

---

## License

DecompAI is distributed under the **MIT License** with an additional attribution requirement. The project is Copyright (c) 2024 Louis Gauthier.

### License Terms

The software is provided under standard MIT License terms, granting users the rights to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software without restriction. The software is provided "AS IS" without warranty of any kind.

**Sources:** [LICENSE:1-23]()

### Attribution Requirement

In addition to the standard MIT License terms, DecompAI includes a custom attribution clause:

> Any use, modification, or distribution of the Software must prominently display the following attribution:
> "Based on DecompAI (https://github.com/louisgthier/decompai) by Louis Gauthier and Clément Florval"

This means all derivatives, forks, or integrations of DecompAI must include visible credit to the original authors. The attribution should be placed where users can reasonably see it, such as in documentation, about pages, or startup messages.

**Sources:** [LICENSE:13-15]()

### License Inclusion

The copyright notice and permission notice (including the attribution requirement) must be included in all copies or substantial portions of the Software.

**Sources:** [LICENSE:10-11]()

---

## Contributing Guidelines

DecompAI is built around a LangGraph-powered agent system with a Gradio UI and Docker-based sandboxing. Contributions should reinforce deterministic tooling and safe binary handling to ensure agent behaviors remain reproducible across local and containerized environments.

**Sources:** [AGENTS.md:1-3]()

---

## Development Setup

### Project Structure

Core application logic resides in the `src/` directory:

| Directory/File | Purpose |
|----------------|---------|
| `src/main.py` | LangGraph graph wiring and agent orchestration |
| `src/state.py` | Conversation payload definitions (State TypedDict) |
| `src/tools/` | Tool runners (radare2 shells, Ghidra hooks, etc.) |
| `src/utils/` | Binary analysis utilities and Docker execution |
| `run.py` | Gradio UI wiring and interface definition |
| `assets/` | Static assets and resources |
| `binaries/` | Reference binaries for testing |
| `decompai_analysis_sessions/` | Session storage for analysis workspaces |
| `tests/` | Pytest test suite |
| `Dockerfile` | Main application container definition |
| `Dockerfile.runner` | Runner container with Kali tools |
| `requirements.txt` | Python dependencies |

Add new modules following existing patterns rather than creating parallel directory trees.

**Sources:** [AGENTS.md:6]()

### Development Commands

```bash
# Install Python dependencies for local development
pip install -r requirements.txt

# Launch with Docker Compose (uses published images)
DECOMPAI_HOST_ROOT=$PWD docker compose up -d

# Run Gradio interface locally
python run.py

# Enable hot reload for UI development
gradio run.py

# Rebuild runner image for testing new tools
docker buildx build --platform linux/amd64 -f Dockerfile.runner -t decompai-runner:dev .
# Use with: DECOMPAI_RUNNER_IMAGE=decompai-runner:dev

# Run test suite
pytest

# Run specific tests
pytest tests/test_disassemble.py -k <test_name>
```

**Sources:** [AGENTS.md:8-14]()

### Contribution Workflow Diagram

```mermaid
graph TD
    ForkRepo["Fork louisgthier/decompai"]
    CloneLocal["Clone locally"]
    CreateBranch["Create feature branch"]
    
    subgraph "Development"
        InstallDeps["pip install -r requirements.txt"]
        MakeChanges["Make code changes"]
        RunTests["pytest"]
        BuildRunner["docker buildx build -f Dockerfile.runner"]
        LocalTest["Test with docker compose up"]
    end
    
    subgraph "Code Quality"
        FormatCode["Run formatter/linter"]
        TypeHints["Add type hints where needed"]
        WriteTests["Write Pytest coverage"]
        CheckStyle["Verify PEP 8, snake_case"]
    end
    
    CommitConventional["Commit with Conventional Commits format"]
    PushBranch["Push to fork"]
    
    subgraph "Pull Request"
        CreatePR["Create PR with description"]
        LinkIssue["Link tracking issue"]
        AddScreenshots["Include UI/demo screenshots"]
        DocumentResults["Note test/build results"]
        CodeReview["Await code review"]
    end
    
    Merge["Merge to main"]
    
    ForkRepo --> CloneLocal
    CloneLocal --> CreateBranch
    CreateBranch --> InstallDeps
    InstallDeps --> MakeChanges
    MakeChanges --> RunTests
    RunTests --> BuildRunner
    BuildRunner --> LocalTest
    LocalTest --> FormatCode
    FormatCode --> TypeHints
    TypeHints --> WriteTests
    WriteTests --> CheckStyle
    CheckStyle --> CommitConventional
    CommitConventional --> PushBranch
    PushBranch --> CreatePR
    CreatePR --> LinkIssue
    LinkIssue --> AddScreenshots
    AddScreenshots --> DocumentResults
    DocumentResults --> CodeReview
    CodeReview --> Merge
```

**Sources:** [AGENTS.md:6-24]()

---

## Coding Style and Conventions

### Style Requirements

DecompAI follows **PEP 8** conventions with specific naming patterns:

| Element Type | Convention | Example |
|--------------|------------|---------|
| Modules | `snake_case` | `src/utils/utils.py` |
| Functions | `snake_case` | `disassemble_binary()`, `run_command_in_docker()` |
| Files | `snake_case` | `state.py`, `sandboxed_shell.py` |
| Classes | `PascalCase` | `DockerizedBashProcess`, `SandboxedShellTool` |
| Environment Variables | `UPPER_SNAKE_CASE` | `DECOMPAI_HOST_ROOT`, `OPENAI_API_KEY` |
| Indentation | 4 spaces | Consistent across all files |

**Sources:** [AGENTS.md:16-17]()

### Type Hints

Add type hints where state crosses process boundaries. The primary example is the `State` TypedDict defined in [src/state.py:14-32](), which includes type annotations for all fields:

```python
# Example from State definition
binary_path: str
session_path: str
messages: Annotated[List[BaseMessage], operator.add]
model_name: str
model_context_length: int
```

**Sources:** [AGENTS.md:17]()

### Code Quality Practices

- Keep tool adapters small and focused
- Comment only when behavior is non-obvious
- Run formatter/linter before submitting
- Avoid complex nested logic where simpler alternatives exist

**Sources:** [AGENTS.md:17]()

### Coding Conventions Mapping

```mermaid
graph LR
    subgraph "File Naming"
        FileConv["snake_case"]
        FileConv --> main_py["src/main.py"]
        FileConv --> state_py["src/state.py"]
        FileConv --> sandboxed_shell_py["src/tools/sandboxed_shell.py"]
    end
    
    subgraph "Function Naming"
        FuncConv["snake_case"]
        FuncConv --> disassemble_binary["disassemble_binary()"]
        FuncConv --> run_command_in_docker["run_command_in_docker()"]
        FuncConv --> process_request["process_request()"]
    end
    
    subgraph "Class Naming"
        ClassConv["PascalCase"]
        ClassConv --> DockerizedBashProcess["DockerizedBashProcess"]
        ClassConv --> SandboxedShellTool["SandboxedShellTool"]
        ClassConv --> CommandResult["CommandResult"]
    end
    
    subgraph "Environment Variables"
        EnvConv["UPPER_SNAKE_CASE"]
        EnvConv --> DECOMPAI_HOST_ROOT["DECOMPAI_HOST_ROOT"]
        EnvConv --> OPENAI_API_KEY["OPENAI_API_KEY"]
        EnvConv --> ANALYSIS_SESSIONS_ROOT["ANALYSIS_SESSIONS_ROOT"]
    end
    
    subgraph "Type Hints"
        TypeHintConv["Cross-boundary typing"]
        TypeHintConv --> State["State TypedDict"]
        TypeHintConv --> CommandResult_typed["CommandResult dataclass"]
    end
```

**Sources:** [AGENTS.md:16-17]()

---

## Testing Guidelines

### Test Requirements

All new tooling or agent behaviors require **Pytest coverage** with the following characteristics:

| Requirement | Description |
|-------------|-------------|
| Coverage | All new features need test cases |
| Regression Tests | Include failure path tests (malformed binaries, missing tools) |
| Naming | Descriptive names like `test_disassemble_reports_unknown_sections` |
| Performance | Tests should complete in <1 minute |
| Isolation | Avoid mutating real session directories |
| Fixtures | Use fixtures or temporary paths under `tests/` when filesystem access needed |

**Sources:** [AGENTS.md:19-20]()

### Test Naming Convention

Test names should mirror user-facing outcomes. Examples:
- `test_disassemble_reports_unknown_sections` - describes what the test verifies
- Clear indication of expected behavior in the test name

**Sources:** [AGENTS.md:20]()

### Running Tests

```bash
# Run full test suite
pytest

# Run specific test file
pytest tests/test_disassemble.py

# Run tests matching a pattern
pytest tests/test_disassemble.py -k test_name_pattern
```

**Sources:** [AGENTS.md:14]()

---

## Commit and Pull Request Guidelines

### Commit Message Format

DecompAI follows **Conventional Commits** format:

| Prefix | Usage | Example |
|--------|-------|---------|
| `feat:` | New features | `feat: add Ghidra post-script execution` |
| `fix:` | Bug fixes | `fix: handle missing Docker socket gracefully` |
| `refactor:` | Code restructuring | `refactor: extract session hash computation` |
| `chore:` | Maintenance tasks | `chore: update dependencies` |
| `docs:` | Documentation | `docs: add tool usage examples` |
| `test:` | Test additions | `test: add radare2 shell state tests` |

Write commit messages imperatively and keep scope narrow. Example commit structure:

```
feat: add support for ARM64 binary disassembly

- Detect ARM64 architecture using file command
- Add objdump-aarch64 to runner container
- Update architecture detection in utils.py
```

**Sources:** [AGENTS.md:22-23]()

### Pull Request Requirements

Every PR must include:

1. **Problem Description**: User-facing issue being addressed
2. **Solution Summary**: How the fix/feature works
3. **Issue Link**: Reference to tracking issue
4. **Evidence**: 
   - UI/demo screenshots for interface changes
   - New CLI arguments documentation
   - Test results from `pytest`
   - Docker build confirmation (when applicable)

**Sources:** [AGENTS.md:23]()

### Pre-Submission Checklist

```mermaid
graph TD
    StartDev["Start Development"]
    
    subgraph "Pre-Commit"
        RunLinter["Run formatter/linter"]
        CheckTypes["Verify type hints"]
        RunTests["pytest"]
    end
    
    subgraph "Docker Testing"
        BuildRunner["docker buildx build -f Dockerfile.runner"]
        TestCompose["docker compose up -d"]
        VerifyFunc["Verify functionality"]
    end
    
    subgraph "PR Preparation"
        WriteDesc["Write problem description"]
        SummarizeFix["Summarize solution"]
        LinkIssue["Link tracking issue"]
        AddScreenshots["Add screenshots/evidence"]
        DocumentResults["Document test results"]
    end
    
    SubmitPR["Submit Pull Request"]
    Review["Code Review"]
    
    StartDev --> RunLinter
    RunLinter --> CheckTypes
    CheckTypes --> RunTests
    RunTests --> BuildRunner
    BuildRunner --> TestCompose
    TestCompose --> VerifyFunc
    VerifyFunc --> WriteDesc
    WriteDesc --> SummarizeFix
    SummarizeFix --> LinkIssue
    LinkIssue --> AddScreenshots
    AddScreenshots --> DocumentResults
    DocumentResults --> SubmitPR
    SubmitPR --> Review
```

**Sources:** [AGENTS.md:22-23]()

---

## Security and Configuration

### Secret Management

| Rule | Implementation |
|------|----------------|
| Store secrets in `.env` only | Never commit secrets to version control |
| No secrets in code | Use environment variables loaded via `config.py` |
| No secrets in binaries | Sample binaries must not contain sensitive data |

The configuration system uses `pydantic-settings` to load secrets from `.env` files as defined in [src/config.py]().

**Sources:** [AGENTS.md:25-26]()

### Privileged Tool Auditing

The Docker runner image executes privileged tools that can inspect and manipulate binaries:

- `gdb` - GNU debugger
- `objdump` - Object file analyzer  
- `ghidra` - Reverse engineering platform
- `radare2` - Binary analysis framework

**Any new package installs must be audited** for security implications. Keep package versions pinned in [requirements.txt]() and [Dockerfile.runner]() to prevent supply chain attacks.

**Sources:** [AGENTS.md:26]()

### Session Storage Cleanup

When modifying `ANALYSIS_SESSIONS_ROOT` or related settings defined in [src/config.py](), document cleanup steps to prevent stale artifacts from leaking between user uploads. Session directories are keyed by binary SHA-256 hash and stored in [decompai_analysis_sessions/]().

**Sources:** [AGENTS.md:26]()

### Security Considerations Diagram

```mermaid
graph TB
    subgraph "Secret Management"
        env_file[".env file"]
        config_py["src/config.py"]
        Settings["pydantic Settings"]
        
        env_file --> config_py
        config_py --> Settings
        Settings --> OPENAI_API_KEY["OPENAI_API_KEY"]
        Settings --> GEMINI_API_KEY["GEMINI_API_KEY"]
    end
    
    subgraph "Privileged Tools"
        runner["Dockerfile.runner"]
        runner --> gdb["gdb"]
        runner --> objdump["objdump variants"]
        runner --> ghidra["Ghidra 11.3"]
        runner --> r2["radare2 + plugins"]
        
        AuditRequired["Audit Required"]
        PinVersions["Pin versions in requirements.txt"]
        
        AuditRequired -.->|"Review before adding"| runner
        PinVersions -.->|"Supply chain protection"| runner
    end
    
    subgraph "Session Isolation"
        ANALYSIS_SESSIONS_ROOT["ANALYSIS_SESSIONS_ROOT"]
        SessionHash["SHA-256 keyed directories"]
        CleanupDocs["Document cleanup steps"]
        
        ANALYSIS_SESSIONS_ROOT --> SessionHash
        SessionHash --> CleanupDocs
    end
    
    subgraph "Container Security"
        DockerSocket["/var/run/docker.sock"]
        HostMount["Host directory mount"]
        Isolation["Process isolation"]
        
        DockerSocket -.->|"Privileged access"| runner
        HostMount -.->|"Read-only when possible"| SessionHash
        Isolation -.->|"Ephemeral containers"| runner
    end
```

**Sources:** [AGENTS.md:25-26]()

---

## Summary

DecompAI is licensed under MIT with attribution requirements to Louis Gauthier and Clément Florval. Contributors should follow PEP 8 conventions with snake_case for functions/files and PascalCase for classes, write descriptive Pytest tests that complete quickly, use Conventional Commits format, and submit PRs with problem descriptions and test evidence. Security requires storing secrets in `.env`, auditing privileged Docker tools, and documenting session cleanup procedures.

**Sources:** [LICENSE:1-23](), [AGENTS.md:1-27]()