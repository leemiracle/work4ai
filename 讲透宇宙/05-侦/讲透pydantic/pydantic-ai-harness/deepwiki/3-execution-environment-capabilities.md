<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 3 Execution Environment Capabilities · fetched 2026-11-25 -->

# Execution Environment Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/filesystem.md](docs/filesystem.md)
- [docs/mutation-testing.md](docs/mutation-testing.md)
- [docs/shell.md](docs/shell.md)
- [pydantic_ai_harness/filesystem/README.md](pydantic_ai_harness/filesystem/README.md)
- [pydantic_ai_harness/filesystem/__init__.py](pydantic_ai_harness/filesystem/__init__.py)
- [pydantic_ai_harness/filesystem/_changes.py](pydantic_ai_harness/filesystem/_changes.py)
- [pydantic_ai_harness/filesystem/_events.py](pydantic_ai_harness/filesystem/_events.py)
- [pydantic_ai_harness/filesystem/_toolset.py](pydantic_ai_harness/filesystem/_toolset.py)
- [pydantic_ai_harness/shell/README.md](pydantic_ai_harness/shell/README.md)
- [pydantic_ai_harness/shell/__init__.py](pydantic_ai_harness/shell/__init__.py)
- [pydantic_ai_harness/shell/_capability.py](pydantic_ai_harness/shell/_capability.py)
- [pydantic_ai_harness/shell/_toolset.py](pydantic_ai_harness/shell/_toolset.py)
- [tests/filesystem/test_events.py](tests/filesystem/test_events.py)
- [tests/filesystem/test_filesystem.py](tests/filesystem/test_filesystem.py)
- [tests/shell/test_shell.py](tests/shell/test_shell.py)

</details>



This page provides a high-level overview of the capabilities that allow the agent to interact with its execution environment. These capabilities encompass filesystem operations, shell command execution, and interactions with isolated cloud sandboxes or emulated cloud environments. Each capability is designed with security and control in mind, providing mechanisms for sandboxing, access control, and event reporting.

For detailed information on each topic, please refer to the linked child pages.

## FileSystem Capability

The `FileSystem` capability provides agents with sandboxed and pattern-filtered access to a specified directory tree. It offers a fixed set of tools for common file operations, ensuring that all interactions are confined to a designated `root_dir` and adhere to defined access policies. This capability is crucial for agents that need to read, write, or manage files within a controlled environment without risking path traversal vulnerabilities or unauthorized access to sensitive areas.

The `FileSystem` capability includes tools such as `read_file`, `write_file`, `edit_file`, `list_directory`, `search_files`, `find_files`, `create_directory`, and `file_info` [pydantic_ai_harness/filesystem/README.md:36-46](). It implements robust path resolution and containment checks, including handling of symlinks, to prevent agents from escaping the `root_dir` [pydantic_ai_harness/filesystem/README.md:16-19](). Access is further controlled through `allowed_patterns`, `denied_patterns`, and `protected_patterns` [pydantic_ai_harness/filesystem/_toolset.py:120-122](). For write operations, optimistic concurrency is supported via `expected_hash` to prevent stale writes [pydantic_ai_harness/filesystem/README.md:39](). The capability also emits various events, such as `FileChangeRequestEvent`, `FileReadEvent`, and `FileWrittenEvent`, allowing external systems to monitor and even veto proposed changes [pydantic_ai_harness/filesystem/README.md:48-62]().

For details, see [FileSystem Capability](#3.1).

### FileSystem Capability Overview

```mermaid
graph TD
    subgraph "Agent"
        A[Agent Model]
    end

    subgraph "FileSystem Capability"
        direction LR
        FS_CAP["FileSystem (pydantic_ai_harness.filesystem._capability.FileSystem)"]
        FS_TOOLSET["FileSystemToolset (pydantic_ai_harness.filesystem._toolset.FileSystemToolset)"]
        FS_CAP -- "Provides" --> FS_TOOLSET
    end

    subgraph "Tools"
        direction TB
        read_file["read_file"]
        write_file["write_file"]
        edit_file["edit_file"]
        list_directory["list_directory"]
        search_files["search_files"]
        find_files["find_files"]
        create_directory["create_directory"]
        file_info["file_info"]
    end

    subgraph "Security & Control"
        root_dir["root_dir (Path)"]
        allowed_patterns["allowed_patterns (Sequence[str])"]
        denied_patterns["denied_patterns (Sequence[str])"]
        protected_patterns["protected_patterns (Sequence[str])"]
        path_resolution["Path Resolution & Containment Checks"]
        symlink_defense["Symlink Defense"]
        optimistic_concurrency["Optimistic Concurrency (expected_hash)"]
    end

    subgraph "Events"
        FileChangeRequestEvent["FileChangeRequestEvent (pydantic_ai_harness.filesystem._events.FileChangeRequestEvent)"]
        FileReadEvent["FileReadEvent (pydantic_ai_harness.filesystem._events.FileReadEvent)"]
        FileWrittenEvent["FileWrittenEvent (pydantic_ai_harness.filesystem._events.FileWrittenEvent)"]
        FileEditedEvent["FileEditedEvent (pydantic_ai_harness.filesystem._events.FileEditedEvent)"]
        DirectoryCreatedEvent["DirectoryCreatedEvent (pydantic_ai_harness.filesystem._events.DirectoryCreatedEvent)"]
        DirectoryListedEvent["DirectoryListedEvent (pydantic_ai_harness.filesystem._events.DirectoryListedEvent)"]
        FilesSearchedEvent["FilesSearchedEvent (pydantic_ai_harness.filesystem._events.FilesSearchedEvent)"]
    end

    A -- "Calls Tools" --> FS_TOOLSET
    FS_TOOLSET -- "Uses" --> root_dir
    FS_TOOLSET -- "Enforces" --> allowed_patterns
    FS_TOOLSET -- "Enforces" --> denied_patterns
    FS_TOOLSET -- "Enforces" --> protected_patterns
    FS_TOOLSET -- "Performs" --> path_resolution
    FS_TOOLSET -- "Includes" --> symlink_defense
    FS_TOOLSET -- "Supports" --> optimistic_concurrency

    FS_TOOLSET -- "Emits" --> FileChangeRequestEvent
    FS_TOOLSET -- "Emits" --> FileReadEvent
    FS_TOOLSET -- "Emits" --> FileWrittenEvent
    FS_TOOLSET -- "Emits" --> FileEditedEvent
    FS_TOOLSET -- "Emits" --> DirectoryCreatedEvent
    FS_TOOLSET -- "Emits" --> DirectoryListedEvent
    FS_TOOLSET -- "Emits" --> FilesSearchedEvent

    FS_TOOLSET -- "Implements" --> read_file
    FS_TOOLSET -- "Implements" --> write_file
    FS_TOOLSET -- "Implements" --> edit_file
    FS_TOOLSET -- "Implements" --> list_directory
    FS_TOOLSET -- "Implements" --> search_files
    FS_TOOLSET -- "Implements" --> find_files
    FS_TOOLSET -- "Implements" --> create_directory
    FS_TOOLSET -- "Implements" --> file_info
```
Sources:
- [pydantic_ai_harness/filesystem/_capability.py:50-58]()
- [pydantic_ai_harness/filesystem/_toolset.py:110-148]()
- [pydantic_ai_harness/filesystem/README.md:36-46]()
- [pydantic_ai_harness/filesystem/README.md:48-62]()
- [pydantic_ai_harness/filesystem/_events.py:37-120]()

## Shell Capability

The `Shell` capability empowers agents to execute shell commands within a controlled environment. It abstracts away the complexities of subprocess handling, including streaming output, managing timeouts, truncating excessive output, and cleaning up background processes. This capability is essential for agents that need to run build commands, test suites, linters, or other command-line utilities.

The `Shell` capability provides tools like `run_command` for synchronous execution, and `start_command`, `check_command`, and `stop_command` for managing long-running background processes [pydantic_ai_harness/shell/README.md:36-41](). It offers robust command validation through `allowed_commands` and `denied_commands` lists, as well as `denied_operators` to restrict shell features [pydantic_ai_harness/shell/README.md:53-56](). Interactive commands (e.g., `vi`, `sudo`) can be blocked by default for safety [pydantic_ai_harness/shell/_toolset.py:80-89](). The capability also includes environment scrubbing features, allowing users to define `denied_env_patterns` (such as `LLM_API_KEY_ENV_PATTERNS` [pydantic_ai_harness/shell/_capability.py:28-36]()) or provide an explicit `env` to prevent sensitive information from leaking into subprocesses [pydantic_ai_harness/shell/README.md:90-95](). All command failures that the model can potentially correct are surfaced as `ModelRetry` exceptions, allowing the agent to adapt and continue its task [pydantic_ai_harness/shell/_toolset.py:55-75]().

For details, see [Shell Capability](#3.2).

### Shell Capability Overview

```mermaid
graph TD
    subgraph "Agent"
        A[Agent Model]
    end

    subgraph "Shell Capability"
        direction LR
        SHELL_CAP["Shell (pydantic_ai_harness.shell._capability.Shell)"]
        SHELL_TOOLSET["ShellToolset (pydantic_ai_harness.shell._toolset.ShellToolset)"]
        SHELL_CAP -- "Provides" --> SHELL_TOOLSET
    end

    subgraph "Tools"
        direction TB
        run_command["run_command"]
        start_command["start_command"]
        check_command["check_command"]
        stop_command["stop_command"]
    end

    subgraph "Security & Control"
        cwd["cwd (Path)"]
        allowed_commands["allowed_commands (Sequence[str])"]
        denied_commands["denied_commands (Sequence[str])"]
        denied_operators["denied_operators (Sequence[str])"]
        allow_interactive["allow_interactive (bool)"]
        env_control["Environment Control (env, denied_env_patterns)"]
        timeout_management["Timeout Management"]
        output_truncation["Output Truncation (max_output_chars)"]
        persist_cwd["persist_cwd (bool)"]
    end

    A -- "Calls Tools" --> SHELL_TOOLSET
    SHELL_TOOLSET -- "Uses" --> cwd
    SHELL_TOOLSET -- "Enforces" --> allowed_commands
    SHELL_TOOLSET -- "Enforces" --> denied_commands
    SHELL_TOOLSET -- "Enforces" --> denied_operators
    SHELL_TOOLSET -- "Configures" --> allow_interactive
    SHELL_TOOLSET -- "Manages" --> env_control
    SHELL_TOOLSET -- "Handles" --> timeout_management
    SHELL_TOOLSET -- "Processes" --> output_truncation
    SHELL_TOOLSET -- "Tracks" --> persist_cwd

    SHELL_TOOLSET -- "Implements" --> run_command
    SHELL_TOOLSET -- "Implements" --> start_command
    SHELL_TOOLSET -- "Implements" --> check_command
    SHELL_TOOLSET -- "Implements" --> stop_command
```
Sources:
- [pydantic_ai_harness/shell/_capability.py:50-105]()
- [pydantic_ai_harness/shell/_toolset.py:110-148]()
- [pydantic_ai_harness/shell/README.md:36-41]()
- [pydantic_ai_harness/shell/README.md:53-56]()
- [pydantic_ai_harness/shell/README.md:90-95]()

## Remote and Emulated Environments

Beyond local filesystem and shell access, the agent can interact with more sophisticated execution environments. These include isolated cloud sandboxes for secure execution of untrusted code and emulated cloud environments for local development and testing.

This category covers capabilities such as `Modal Sandbox`, which provides isolated cloud environments for running commands and managing files, complete with session management and tool output capture. It also includes `LocalStack`, which offers a local emulation of AWS services, allowing agents to interact with AWS CLI tools and manage container lifecycles without deploying to a live cloud environment. Finally, `Macroscope` represents a mechanism for feeding local code review findings directly to the agent, enabling it to incorporate static analysis results into its workflow.

For details, see [Remote and Emulated Environments](#3.3).

---

