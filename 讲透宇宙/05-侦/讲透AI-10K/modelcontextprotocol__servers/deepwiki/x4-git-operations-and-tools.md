<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · extra page Git Operations and Tools · fetched 2026-11-19 -->

# Git Operations and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/git/src/mcp_server_git/server.py](src/git/src/mcp_server_git/server.py)
- [src/git/tests/test_server.py](src/git/tests/test_server.py)

</details>



This document provides a comprehensive reference for the Git server's 12 tools that enable Large Language Models to perform Git repository operations through the Model Context Protocol. The Git server is implemented in Python using the `gitpython` library and provides controlled access to Git functionality for repository interaction and automation.

For information about security and path validation, see page 2.3.2. For repository discovery and the MCP Roots protocol, see page 2.3.3.

## Git Tools Architecture

The Git server exposes 12 distinct tools that correspond to common Git operations. Each tool is implemented as a three-layer architecture: Pydantic models for input validation and schema generation, Python implementation functions that execute Git operations via GitPython, and MCP Tool definitions that expose the functionality to LLM clients.

### Git Tools Overview

```mermaid
graph TB
    subgraph "MCP Server Layer"
        SERVER["Server('mcp-git')"]
        LIST_TOOLS["list_tools()"]
        CALL_TOOL["call_tool()"]
    end
    
    subgraph "Tool Definitions Layer"
        STATUS_TOOL["git_status Tool"]
        DIFF_UNSTAGED_TOOL["git_diff_unstaged Tool"]
        DIFF_STAGED_TOOL["git_diff_staged Tool"]
        DIFF_TOOL["git_diff Tool"]
        COMMIT_TOOL["git_commit Tool"]
        ADD_TOOL["git_add Tool"]
        RESET_TOOL["git_reset Tool"]
        LOG_TOOL["git_log Tool"]
        CREATE_BRANCH_TOOL["git_create_branch Tool"]
        CHECKOUT_TOOL["git_checkout Tool"]
        SHOW_TOOL["git_show Tool"]
        BRANCH_TOOL["git_branch Tool"]
    end
    
    subgraph "Pydantic Schema Models"
        GitStatus["GitStatus"]
        GitDiffUnstaged["GitDiffUnstaged"]
        GitDiffStaged["GitDiffStaged"]
        GitDiff["GitDiff"]
        GitCommit["GitCommit"]
        GitAdd["GitAdd"]
        GitReset["GitReset"]
        GitLog["GitLog"]
        GitCreateBranch["GitCreateBranch"]
        GitCheckout["GitCheckout"]
        GitShow["GitShow"]
        GitBranch["GitBranch"]
    end
    
    subgraph "Implementation Functions"
        git_status_func["git_status()"]
        git_diff_unstaged_func["git_diff_unstaged()"]
        git_diff_staged_func["git_diff_staged()"]
        git_diff_func["git_diff()"]
        git_commit_func["git_commit()"]
        git_add_func["git_add()"]
        git_reset_func["git_reset()"]
        git_log_func["git_log()"]
        git_create_branch_func["git_create_branch()"]
        git_checkout_func["git_checkout()"]
        git_show_func["git_show()"]
        git_branch_func["git_branch()"]
    end
    
    LIST_TOOLS --> STATUS_TOOL
    LIST_TOOLS --> DIFF_UNSTAGED_TOOL
    LIST_TOOLS --> DIFF_STAGED_TOOL
    LIST_TOOLS --> DIFF_TOOL
    LIST_TOOLS --> COMMIT_TOOL
    LIST_TOOLS --> ADD_TOOL
    LIST_TOOLS --> RESET_TOOL
    LIST_TOOLS --> LOG_TOOL
    LIST_TOOLS --> CREATE_BRANCH_TOOL
    LIST_TOOLS --> CHECKOUT_TOOL
    LIST_TOOLS --> SHOW_TOOL
    LIST_TOOLS --> BRANCH_TOOL
    
    STATUS_TOOL --> GitStatus
    DIFF_UNSTAGED_TOOL --> GitDiffUnstaged
    DIFF_STAGED_TOOL --> GitDiffStaged
    DIFF_TOOL --> GitDiff
    COMMIT_TOOL --> GitCommit
    ADD_TOOL --> GitAdd
    RESET_TOOL --> GitReset
    LOG_TOOL --> GitLog
    CREATE_BRANCH_TOOL --> GitCreateBranch
    CHECKOUT_TOOL --> GitCheckout
    SHOW_TOOL --> GitShow
    BRANCH_TOOL --> GitBranch
    
    CALL_TOOL --> git_status_func
    CALL_TOOL --> git_diff_unstaged_func
    CALL_TOOL --> git_diff_staged_func
    CALL_TOOL --> git_diff_func
    CALL_TOOL --> git_commit_func
    CALL_TOOL --> git_add_func
    CALL_TOOL --> git_reset_func
    CALL_TOOL --> git_log_func
    CALL_TOOL --> git_create_branch_func
    CALL_TOOL --> git_checkout_func
    CALL_TOOL --> git_show_func
    CALL_TOOL --> git_branch_func
```

Sources: [src/git/src/mcp_server_git/server.py:348-456](), [src/git/src/mcp_server_git/server.py:23-93]()

### Tool Execution Flow

```mermaid
graph TD
    LLM_REQUEST["LLM Tool Request"]
    CALL_TOOL_HANDLER["call_tool() handler"]
    REPO_PATH_EXTRACT["Extract repo_path from arguments"]
    REPO_VALIDATION["validate_repo_path(repo_path)"]
    GIT_REPO_INIT["git.Repo(repo_path)"]
    TOOL_MATCH["Pattern match on tool name"]
    FUNCTION_CALL["Execute implementation function"]
    TEXT_CONTENT["Return TextContent"]
    
    subgraph "GitTools Enum Constants"
        STATUS_ENUM["GitTools.STATUS"]
        DIFF_UNSTAGED_ENUM["GitTools.DIFF_UNSTAGED"]
        DIFF_STAGED_ENUM["GitTools.DIFF_STAGED"]
        DIFF_ENUM["GitTools.DIFF"]
        COMMIT_ENUM["GitTools.COMMIT"]
        ADD_ENUM["GitTools.ADD"]
        RESET_ENUM["GitTools.RESET"]
        LOG_ENUM["GitTools.LOG"]
        CREATE_BRANCH_ENUM["GitTools.CREATE_BRANCH"]
        CHECKOUT_ENUM["GitTools.CHECKOUT"]
        SHOW_ENUM["GitTools.SHOW"]
        BRANCH_ENUM["GitTools.BRANCH"]
    end
    
    LLM_REQUEST --> CALL_TOOL_HANDLER
    CALL_TOOL_HANDLER --> REPO_PATH_EXTRACT
    REPO_PATH_EXTRACT --> REPO_VALIDATION
    REPO_VALIDATION --> GIT_REPO_INIT
    GIT_REPO_INIT --> TOOL_MATCH
    TOOL_MATCH --> STATUS_ENUM
    TOOL_MATCH --> DIFF_UNSTAGED_ENUM
    TOOL_MATCH --> DIFF_STAGED_ENUM
    TOOL_MATCH --> DIFF_ENUM
    TOOL_MATCH --> COMMIT_ENUM
    TOOL_MATCH --> ADD_ENUM
    TOOL_MATCH --> RESET_ENUM
    TOOL_MATCH --> LOG_ENUM
    TOOL_MATCH --> CREATE_BRANCH_ENUM
    TOOL_MATCH --> CHECKOUT_ENUM
    TOOL_MATCH --> SHOW_ENUM
    TOOL_MATCH --> BRANCH_ENUM
    STATUS_ENUM --> FUNCTION_CALL
    DIFF_UNSTAGED_ENUM --> FUNCTION_CALL
    DIFF_STAGED_ENUM --> FUNCTION_CALL
    DIFF_ENUM --> FUNCTION_CALL
    COMMIT_ENUM --> FUNCTION_CALL
    ADD_ENUM --> FUNCTION_CALL
    RESET_ENUM --> FUNCTION_CALL
    LOG_ENUM --> FUNCTION_CALL
    CREATE_BRANCH_ENUM --> FUNCTION_CALL
    CHECKOUT_ENUM --> FUNCTION_CALL
    SHOW_ENUM --> FUNCTION_CALL
    BRANCH_ENUM --> FUNCTION_CALL
    FUNCTION_CALL --> TEXT_CONTENT
```

Sources: [src/git/src/mcp_server_git/server.py:421-544](), [src/git/src/mcp_server_git/server.py:96-109]()

## Repository Status and Information Tools

### git_status

Shows the working tree status of a Git repository, including modified files, staged changes, and untracked files.

**Parameters:**
- `repo_path` (string): Path to Git repository

**Implementation:** [src/git/src/mcp_server_git/server.py:111-112]()
**Model:** [src/git/src/mcp_server_git/server.py:23-24]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:350-354]()

**Returns:** Current status of working directory as formatted text output.

Sources: [src/git/README.md:15-21](), [src/git/tests/test_server.py:138-142]()

### git_log

Shows the commit history with configurable number of entries and optional timestamp filtering.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `max_count` (number, optional): Maximum number of commits to show (default: 10)
- `start_timestamp` (string, optional): Start timestamp for filtering commits. Accepts ISO 8601 format, relative dates (e.g., '2 weeks ago'), or absolute dates.
- `end_timestamp` (string, optional): End timestamp for filtering commits.

**Implementation:** [src/git/src/mcp_server_git/server.py:159-181]()
**Model:** [src/git/src/mcp_server_git/server.py:50-60]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:386-389]()

**Returns:** Array of commit entries with hash, author, date, and message.

**Timestamp Filtering Behavior:** When timestamp parameters are provided, the implementation uses `since` and `until` arguments for `repo.iter_commits` [src/git/src/mcp_server_git/server.py:167-170](). The output is formatted to include commit hash, author, date, and message [src/git/src/mcp_server_git/server.py:173-180]().

Sources: [src/git/README.md:65-72](), [src/git/src/mcp_server_git/server.py:159-181]()

### git_show

Shows the complete contents of a specific commit including metadata and changes.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `revision` (string): The revision (commit hash, branch name, tag) to show

**Implementation:** [src/git/src/mcp_server_git/server.py:238-259]()
**Model:** [src/git/src/mcp_server_git/server.py:71-73]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:400-404]()

**Returns:** Contents of the specified commit with diff information.

**Implementation Details:** For commits with parents, generates diff against the first parent [src/git/src/mcp_server_git/server.py:246-247](). For initial commits, diffs against `git.NULL_TREE` [src/git/src/mcp_server_git/server.py:249-250]().

Sources: [src/git/README.md:87-92](), [src/git/tests/test_server.py:17-17]()

## Diff and Change Inspection Tools

### git_diff_unstaged

Shows changes in the working directory that are not yet staged for commit.

**Parameters:**
- `repo_path` (string): Path to Git repository  
- `context_lines` (number, optional): Number of context lines to show (default: 3)

**Implementation:** [src/git/src/mcp_server_git/server.py:114-115]()
**Model:** [src/git/src/mcp_server_git/server.py:26-28]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:355-359]()

Sources: [src/git/README.md:23-28](), [src/git/tests/test_server.py:144-152]()

### git_diff_staged

Shows changes that are staged for commit but not yet committed.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `context_lines` (number, optional): Number of context lines to show (default: 3)

**Implementation:** [src/git/src/mcp_server_git/server.py:117-118]()
**Model:** [src/git/src/mcp_server_git/server.py:30-32]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:360-364]()

Sources: [src/git/README.md:30-35](), [src/git/tests/test_server.py:158-167]()

### git_diff

Shows differences between branches or commits.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `target` (string): Target branch or commit to compare with
- `context_lines` (number, optional): Number of context lines to show (default: 3)

**Implementation:** [src/git/src/mcp_server_git/server.py:120-126]()
**Model:** [src/git/src/mcp_server_git/server.py:34-37]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:365-369]()

Sources: [src/git/README.md:37-43](), [src/git/tests/test_server.py:173-186]()

## Staging and Commit Tools

### git_add

Adds file contents to the staging area for the next commit.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `files` (string[]): Array of file paths to stage

**Implementation:** [src/git/src/mcp_server_git/server.py:132-153]()
**Model:** [src/git/src/mcp_server_git/server.py:43-45]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:375-379]()

**Security Invariants:** The implementation performs path validation to ensure resolved paths are within the repository root to prevent path traversal [src/git/src/mcp_server_git/server.py:139-150](). It also uses `--` to prevent files starting with `-` from being interpreted as options [src/git/src/mcp_server_git/server.py:152]().

Sources: [src/git/README.md:52-57](), [src/git/tests/test_server.py:89-111]()

### git_reset

Unstages all staged changes, removing them from the staging area without affecting the working directory.

**Parameters:**
- `repo_path` (string): Path to Git repository

**Implementation:** [src/git/src/mcp_server_git/server.py:155-157]()
**Model:** [src/git/src/mcp_server_git/server.py:47-48]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:380-384]()

Sources: [src/git/README.md:59-63](), [src/git/src/mcp_server_git/server.py:155-157]()

### git_commit

Records changes to the repository with a commit message.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `message` (string): Commit message

**Implementation:** [src/git/src/mcp_server_git/server.py:128-130]()
**Model:** [src/git/src/mcp_server_git/server.py:39-41]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:370-374]()

Sources: [src/git/README.md:45-50](), [src/git/tests/test_server.py:187-195]()

## Branch Management Tools

### git_branch

Lists Git branches with various filtering options.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `branch_type` (string): Whether to list local branches ('local'), remote branches ('remote') or all branches ('all')
- `contains` (string, optional): The commit SHA that branch should contain
- `not_contains` (string, optional): The commit SHA that branch should NOT contain

**Implementation:** [src/git/src/mcp_server_git/server.py:261-287]()
**Model:** [src/git/src/mcp_server_git/server.py:77-93]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:406-411]()

**Implementation Details:** Uses pattern matching to construct git branch command arguments. Maps 'local' to no flag, 'remote' to `-r`, and 'all' to `-a` [src/git/src/mcp_server_git/server.py:265-271]().

Sources: [src/git/README.md:94-101](), [src/git/tests/test_server.py:47-88]()

### git_create_branch

Creates a new branch from an optional base branch or the current active branch.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `branch_name` (string): Name of the new branch
- `base_branch` (string, optional): Base branch to create from (defaults to current branch)

**Implementation:** [src/git/src/mcp_server_git/server.py:183-190]()
**Model:** [src/git/src/mcp_server_git/server.py:62-65]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:391-394]()

Sources: [src/git/README.md:74-80](), [src/git/src/mcp_server_git/server.py:183-190]()

### git_checkout

Switches to a different branch in the repository.

**Parameters:**
- `repo_path` (string): Path to Git repository
- `branch_name` (string): Name of branch to checkout

**Implementation:** [src/git/src/mcp_server_git/server.py:214-219]()
**Model:** [src/git/src/mcp_server_git/server.py:67-69]()
**Tool Definition:** [src/git/src/mcp_server_git/server.py:395-399]()

Sources: [src/git/README.md:81-86](), [src/git/tests/test_server.py:35-46]()

## Tool Reference Table

| Tool Name | Purpose | Required Parameters | Optional Parameters |
|-----------|---------|-------------------|-------------------|
| `git_status` | Show working tree status | `repo_path` | None |
| `git_diff_unstaged` | Show unstaged changes | `repo_path` | `context_lines` |
| `git_diff_staged` | Show staged changes | `repo_path` | `context_lines` |
| `git_diff` | Compare branches/commits | `repo_path`, `target` | `context_lines` |
| `git_commit` | Record changes | `repo_path`, `message` | None |
| `git_add` | Stage files | `repo_path`, `files` | None |
| `git_reset` | Unstage changes | `repo_path` | None |
| `git_log` | Show commit history | `repo_path` | `max_count`, `start_timestamp`, `end_timestamp` |
| `git_create_branch` | Create new branch | `repo_path`, `branch_name` | `base_branch` |
| `git_checkout` | Switch branches | `repo_path`, `branch_name` | None |
| `git_show` | Show commit contents | `repo_path`, `revision` | None |
| `git_branch` | List branches | `repo_path`, `branch_type` | `contains`, `not_contains` |

Sources: [src/git/README.md:15-101](), [src/git/src/mcp_server_git/server.py:348-456]()

## Constants and Configuration

The Git server uses several important constants:

- `DEFAULT_CONTEXT_LINES = 3`: Default number of context lines for diff operations [src/git/src/mcp_server_git/server.py:21]()
- `GitTools` enum: Defines all tool names as string constants [src/git/src/mcp_server_git/server.py:96-109]()

Sources: [src/git/src/mcp_server_git/server.py:21](), [src/git/src/mcp_server_git/server.py:96-109]()

---

