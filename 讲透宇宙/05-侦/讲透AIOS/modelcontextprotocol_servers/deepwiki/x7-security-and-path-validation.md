<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · extra page Security and Path Validation · fetched 2026-11-16 -->

# Security and Path Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/git/src/mcp_server_git/server.py](src/git/src/mcp_server_git/server.py)
- [src/git/tests/test_server.py](src/git/tests/test_server.py)

</details>



This document covers the security architecture of the Git server, specifically focusing on repository path validation, command injection protection, and path traversal prevention. The Git server implements defense-in-depth security to prevent unauthorized repository access and Git command injection attacks.

For information about repository discovery and the Roots protocol, see [Repository Discovery and Roots](#2.3.3). For details about Git operations and tools, see [Git Operations and Tools](#2.3.1).

## Overview of Security Model

The Git server implements three primary security mechanisms:

1.  **Repository Path Validation**: Ensures all Git operations occur only within an allowed repository path, preventing directory traversal and unauthorized repository access.
2.  **Command Injection Protection**: Prevents malicious Git references (branches, tags, commits) or parameters from being interpreted as command-line flags by validating prefixes (hyphen-check) and using command delimiters (`--`).
3.  **Path Traversal Prevention (CVE-2026-27735)**: Specifically for the `git_add` tool, ensuring that file paths provided for staging do not resolve outside the repository working tree.

These mechanisms work together to provide defense-in-depth security even when the server is exposed to untrusted inputs from LLMs or when used in conjunction with other MCP servers (such as the Filesystem server) that could potentially manipulate Git repository metadata.

Sources: [src/git/src/mcp_server_git/server.py:120-165](), [src/git/src/mcp_server_git/server.py:222-240](), [src/git/README.md:1-13]()

## Security Validation Flow

```mermaid
graph TB
    subgraph "Tool Invocation"
        ToolCall["call_tool()<br/>[server.py:381-492]"]
        ExtractPath["Extract repo_path<br/>from arguments<br/>[server.py:383]"]
    end
    
    subgraph "Path Validation"
        ValidatePath["validate_repo_path()<br/>[server.py:222-240]"]
        ResolveRepo["resolved_repo =<br/>repo_path.resolve()"]
        ResolveAllowed["resolved_allowed =<br/>allowed_repository.resolve()"]
        CheckRelative["resolved_repo.relative_to()<br/>resolved_allowed"]
        PathError["ValueError:<br/>'outside allowed repository'"]
    end
    
    subgraph "Command Injection Protection"
        CreateRepo["repo = git.Repo(repo_path)<br/>[server.py:389]"]
        ToolMatch["match tool name<br/>[server.py:391-492]"]
        GitOp["Git Operation Function<br/>(git_diff, git_checkout, etc.)"]
        CheckDash["Check if ref/timestamp<br/>startswith('-')"]
        RevParse["repo.rev_parse(ref)<br/>Validates ref exists"]
        InjectionError["BadName / ValueError:<br/>'cannot start with -'"]
    end
    
    subgraph "Execution"
        GitCmd["Execute Git Command"]
        ReturnResult["Return TextContent"]
    end
    
    ToolCall --> ExtractPath
    ExtractPath --> ValidatePath
    ValidatePath --> ResolveRepo
    ResolveRepo --> ResolveAllowed
    ResolveAllowed --> CheckRelative
    CheckRelative -->|Outside| PathError
    CheckRelative -->|Inside| CreateRepo
    CreateRepo --> ToolMatch
    ToolMatch --> GitOp
    GitOp --> CheckDash
    CheckDash -->|Starts with '-'| InjectionError
    CheckDash -->|Valid| RevParse
    RevParse -->|Invalid ref| InjectionError
    RevParse -->|Valid ref| GitCmd
    GitCmd --> ReturnResult
```

**Diagram: Security validation flow from tool invocation to execution**

Sources: [src/git/src/mcp_server_git/server.py:381-492](), [src/git/src/mcp_server_git/server.py:222-240](), [src/git/src/mcp_server_git/server.py:123-126]()

## Repository Path Validation

### validate_repo_path Function

The `validate_repo_path` function [src/git/src/mcp_server_git/server.py:222-240]() ensures that all repository operations are constrained to an allowed repository path. This prevents LLMs or malicious actors from accessing arbitrary repositories on the filesystem.

**Key Implementation Details:**

| Aspect | Implementation | Location |
| :--- | :--- | :--- |
| Function Signature | `validate_repo_path(repo_path: Path, allowed_repository: Path \| None)` | [src/git/src/mcp_server_git/server.py:222]() |
| No Restriction Mode | If `allowed_repository is None`, validation is skipped | [src/git/src/mcp_server_git/server.py:224-225]() |
| Path Resolution | Both paths resolved with `.resolve()` to handle symlinks | [src/git/src/mcp_server_git/server.py:228-232]() |
| Validation Method | Uses `relative_to()` to check containment | [src/git/src/mcp_server_git/server.py:235-240]() |
| Error Type | Raises `ValueError` with descriptive message | [src/git/src/mcp_server_git/server.py:238-240]()

Sources: [src/git/src/mcp_server_git/server.py:222-240]()

### Integration with Tool Handler

Path validation occurs at the beginning of every tool invocation in the `call_tool` handler [src/git/src/mcp_server_git/server.py:381-492]():

```python
@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    repo_path = Path(arguments["repo_path"])
    
    # Validate repo_path is within allowed repository
    validate_repo_path(repo_path, repository)
    
    # For all commands, we need an existing repo
    repo = git.Repo(repo_path)
    # ... tool execution continues
```

The `repository` parameter is set during server initialization from the command-line argument `--repository` or may be `None` if no restriction is configured [src/git/src/mcp_server_git/server.py:272-282]().

Sources: [src/git/src/mcp_server_git/server.py:381-389](), [src/git/src/mcp_server_git/server.py:272-282]()

## Command Injection Protection

### Hyphen-Check Mechanism

Git commands that accept references (branches, tags, commits) or time filters are vulnerable to command injection if the input starts with `-` and is interpreted as a command-line flag. The Git server implements defense-in-depth protection by rejecting these prefixes.

#### Protected Functions

*   **`git_diff`**: Rejects `target` starting with `-` [src/git/src/mcp_server_git/server.py:123-124]().
*   **`git_create_branch`**: Rejects `branch_name` or `base_branch` starting with `-` [src/git/src/mcp_server_git/server.py:185-188]().
*   **`git_checkout`**: Rejects `branch_name` starting with `-` [src/git/src/mcp_server_git/server.py:202-203]().
*   **`git_log`**: Rejects `start_timestamp` or `end_timestamp` starting with `-` [src/git/src/mcp_server_git/server.py:161-165]().

Sources: [src/git/src/mcp_server_git/server.py:123-124](), [src/git/src/mcp_server_git/server.py:185-188](), [src/git/src/mcp_server_git/server.py:202-203](), [src/git/src/mcp_server_git/server.py:161-165]()

### Path Traversal Prevention (CVE-2026-27735)

The `git_add` function [src/git/src/mcp_server_git/server.py:132-153]() implements a specific fix for path traversal. It validates that each file path provided for staging resolves within the repository's working tree [src/git/src/mcp_server_git/server.py:136-150]().

```python
def git_add(repo: git.Repo, files: list[str]) -> str:
    # ...
    repo_root = Path(repo.working_dir).resolve()
    for f in files:
        try:
            resolved = (repo_root / f).resolve()
        except (OSError, RuntimeError):
            raise ValueError(f"Invalid path: '{f}'")
        try:
            resolved.relative_to(repo_root)
        except ValueError:
            raise ValueError(f"Path '{f}' is outside the repository '{repo_root}'")
    # Use '--' to prevent files starting with '-' from being interpreted as options
    repo.git.add("--", *files)
```

Additionally, it uses the `--` delimiter to prevent file names starting with `-` from being interpreted as flags [src/git/src/mcp_server_git/server.py:152]().

Sources: [src/git/src/mcp_server_git/server.py:132-153](), [src/git/tests/test_server.py:112-126]()

## Defense in Depth Strategy

### Protection Against Filesystem Manipulation

The command injection protection is designed to work even if an attacker can manipulate Git repository metadata through other means (e.g., writing malicious refs directly to `.git/refs/heads/`).

```mermaid
graph TB
    subgraph "Attack Scenario"
        Attacker["Attacker via<br/>Filesystem Access"]
        WriteRef["Write .git/refs/heads/<br/>--output=evil.txt"]
        RefExists["Malicious ref<br/>now exists"]
    end
    
    subgraph "Git Server Protection"
        CallTool["git_diff called<br/>with target='--output=evil.txt'"]
        CheckPrefix["if target.startswith('-'):<br/>[server.py:123]"]
        RaiseBadName["raise BadName()<br/>Attack blocked"]
        NoRevParse["repo.rev_parse()<br/>never called"]
    end
    
    subgraph "Result"
        NoExecution["Git command<br/>never executed"]
        NoFileCreated["evil.txt not created"]
    end
    
    Attacker --> WriteRef
    WriteRef --> RefExists
    RefExists -.->|"Malicious ref exists<br/>but validation prevents use"| CallTool
    CallTool --> CheckPrefix
    CheckPrefix --> RaiseBadName
    RaiseBadName --> NoRevParse
    NoRevParse --> NoExecution
    NoExecution --> NoFileCreated
```

**Diagram: Defense-in-depth protection against filesystem-based ref manipulation**

Sources: [src/git/src/mcp_server_git/server.py:120-126](), [src/git/tests/test_server.py:386-425]()

### Two-Layer Validation

| Layer | Function | Purpose | Location |
| :--- | :--- | :--- | :--- |
| **Layer 1** | Prefix Check | Reject inputs starting with `-` immediately | [src/git/src/mcp_server_git/server.py:123]() |
| **Layer 2** | `repo.rev_parse()` | Verify ref exists in repository (for refs) | [src/git/src/mcp_server_git/server.py:125]() |

Sources: [src/git/src/mcp_server_git/server.py:120-126](), [src/git/src/mcp_server_git/server.py:199-206]()

## Security Testing

The Git server includes comprehensive security tests in [src/git/tests/test_server.py]().

### Path Validation and Traversal Tests

| Test | Purpose | Location |
| :--- | :--- | :--- |
| `test_validate_repo_path_exact_match` | Verify exact match passes validation | [src/git/tests/test_server.py:262-266]() |
| `test_validate_repo_path_outside_allowed` | Verify rejection of paths outside allowed repo | [src/git/tests/test_server.py:278-287]() |
| `test_git_add_rejects_path_traversal` | Verify `../` traversal in `git add` is blocked (CVE-2026-27735) | [src/git/tests/test_server.py:112-126]() |
| `test_git_add_rejects_absolute_path_outside` | Verify absolute paths outside repo are blocked in `git add` | [src/git/tests/test_server.py:127-137]() |

### Command Injection Tests

| Test | Purpose | Location |
| :--- | :--- | :--- |
| `test_git_diff_rejects_flag_injection` | Verify rejection of malicious flags in diff | [src/git/tests/test_server.py:318-328]() |
| `test_git_checkout_rejects_flag_injection` | Verify rejection of malicious flags in checkout | [src/git/tests/test_server.py:330-340]() |
| `test_git_create_branch_rejects_flag_injection` | Verify rejection of malicious flags in branch creation | [src/git/tests/test_server.py:342-352]() |
| `test_git_log_rejects_flag_injection` | Verify rejection of malicious flags in log timestamps | [src/git/tests/test_server.py:354-384]() |
| `test_git_diff_rejects_malicious_refs` | Verify defense-in-depth against filesystem attacks | [src/git/tests/test_server.py:386-409]() |

Sources: [src/git/tests/test_server.py:112-425]()

---

