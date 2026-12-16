<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 6 Execution Environments · fetched 2026-11-19 -->

# Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/browser_provider.py](agent/browser_provider.py)
- [tests/agent/test_generated_media_durable.py](tests/agent/test_generated_media_durable.py)
- [tests/plugins/browser/__init__.py](tests/plugins/browser/__init__.py)
- [tests/plugins/browser/test_browser_provider_plugins.py](tests/plugins/browser/test_browser_provider_plugins.py)
- [tests/tools/test_base_environment.py](tests/tools/test_base_environment.py)
- [tests/tools/test_daytona_environment.py](tests/tools/test_daytona_environment.py)
- [tests/tools/test_docker_environment.py](tests/tools/test_docker_environment.py)
- [tests/tools/test_file_sync.py](tests/tools/test_file_sync.py)
- [tests/tools/test_file_sync_back.py](tests/tools/test_file_sync_back.py)
- [tests/tools/test_file_sync_upload_snapshot.py](tests/tools/test_file_sync_upload_snapshot.py)
- [tests/tools/test_file_write_surrogate_roundtrip.py](tests/tools/test_file_write_surrogate_roundtrip.py)
- [tests/tools/test_image_generation_artifacts.py](tests/tools/test_image_generation_artifacts.py)
- [tests/tools/test_managed_browserbase_and_modal.py](tests/tools/test_managed_browserbase_and_modal.py)
- [tests/tools/test_managed_modal_environment.py](tests/tools/test_managed_modal_environment.py)
- [tests/tools/test_modal_bulk_upload.py](tests/tools/test_modal_bulk_upload.py)
- [tests/tools/test_modal_snapshot_isolation.py](tests/tools/test_modal_snapshot_isolation.py)
- [tests/tools/test_protected_instruction_cli_channel.py](tests/tools/test_protected_instruction_cli_channel.py)
- [tests/tools/test_ssh_bulk_upload.py](tests/tools/test_ssh_bulk_upload.py)
- [tests/tools/test_ssh_environment.py](tests/tools/test_ssh_environment.py)
- [tests/tools/test_subagent_sudo_prompt.py](tests/tools/test_subagent_sudo_prompt.py)
- [tests/tools/test_sync_back_backends.py](tests/tools/test_sync_back_backends.py)
- [tests/tools/test_terminal_tool.py](tests/tools/test_terminal_tool.py)
- [tests/tools/test_vercel_sandbox_environment.py](tests/tools/test_vercel_sandbox_environment.py)
- [tests/tui_gateway/test_sudo_command_context.py](tests/tui_gateway/test_sudo_command_context.py)
- [tools/environments/base.py](tools/environments/base.py)
- [tools/environments/daytona.py](tools/environments/daytona.py)
- [tools/environments/docker.py](tools/environments/docker.py)
- [tools/environments/file_sync.py](tools/environments/file_sync.py)
- [tools/environments/managed_modal.py](tools/environments/managed_modal.py)
- [tools/environments/modal.py](tools/environments/modal.py)
- [tools/environments/ssh.py](tools/environments/ssh.py)
- [tools/environments/vercel_sandbox.py](tools/environments/vercel_sandbox.py)
- [tools/terminal_tool_result.py](tools/terminal_tool_result.py)
- [tools/terminal_tool_sudo.py](tools/terminal_tool_sudo.py)

</details>



## Purpose and Scope

Execution Environments provide an abstraction layer that enables Hermes Agent's terminal and file tools to execute commands seamlessly across diverse backends [tools/environments/base.py:1-8](). This architecture allows commands to run locally on the host machine, isolated securely in containers, or remotely in cloud sandboxes. It supports session persistence, resource isolation, and security constraints tailored to each backend type, ensuring consistent shell and filesystem interactions regardless of where Hermes runs.

This system is utilized by the `terminal_tool` subsystem which orchestrates environment selection, session lifecycle, and concurrency control.

Sources: `tools/environments/base.py:1-8`

---

## Environment Selection

The environment backend is selected via configuration parameters or environment variables. Internally, factory functions dispatch execution to the appropriate backend implementation class.

### Architecture and Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTerminal["User Terminal Request"]
        BackendSelection["Environment Backend Selector"]
    end

    subgraph "Code Entity Space"
        TerminalTool["terminal_tool()"]
        BaseEnv["BaseEnvironment [tools/environments/base.py]"]
        Local["LocalEnvironment [tools/environments/local.py]"]
        Docker["DockerEnvironment [tools/environments/docker.py]"]
        SSH["SSHEnvironment [tools/environments/ssh.py]"]
        Modal["ModalEnvironment [tools/environments/modal.py]"]
        Daytona["DaytonaEnvironment [tools/environments/daytona.py]"]
        Singularity["SingularityEnvironment [tools/environments/singularity.py]"]
        VercelSandbox["VercelSandboxEnvironment [tools/environments/vercel_sandbox.py]"]
    end

    UserTerminal --> TerminalTool
    TerminalTool --> BackendSelection
    BackendSelection --> BaseEnv
    BaseEnv --> Local
    BaseEnv --> Docker
    BaseEnv --> SSH
    BaseEnv --> Modal
    BaseEnv --> Daytona
    BaseEnv --> Singularity
    BaseEnv --> VercelSandbox
```

Sources: `tools/environments/base.py:18-20`, `tools/environments/docker.py:1-6`, `tools/environments/ssh.py:45-51`, `tools/environments/modal.py:130-133`, `tools/environments/daytona.py:24-29`, `tools/environments/vercel_sandbox.py:1-6`

---

## Environment Abstraction

The `BaseEnvironment` abstract base class defines the unified lifecycle interface for all terminal backends [tools/environments/base.py:18-20](). Every command execution follows a spawn-per-call model where a fresh shell process is initialized [tools/environments/base.py:3-4](). A session snapshot (environment variables, functions, aliases) is captured once at initialization and re-sourced before each command [tools/environments/base.py:4-5](). Current working directory (CWD) persistence is managed via in-band stdout markers for remote environments or a temporary file for local execution [tools/environments/base.py:5-6]().

The base environment also handles activity callbacks for long-running processes [tools/environments/base.py:52-55](), manages a sandbox directory for persistent storage, and provides utilities for JSON store management [tests/tools/test_base_environment.py:16-24](). It also defines `EnvironmentConnectionError` for infrastructure-level failures [tools/environments/base.py:140-154](). The `kill_live_foreground_processes` function ensures that any in-flight foreground commands are terminated during process exit [tools/environments/base.py:95-129]().

For details, see [Environment Abstraction](#6.1).

Sources: `tools/environments/base.py:3-6`, `tools/environments/base.py:18-20`, `tools/environments/base.py:52-55`, `tools/environments/base.py:95-129`, `tools/environments/base.py:140-154`, `tests/tools/test_base_environment.py:16-24`

---

## Backend Implementations

Hermes provides multiple concrete backend implementations extending `BaseEnvironment` to support local execution, containerized environments, and cloud sandboxes. Each backend implements specialized configuration options, resource limits (CPU, memory, disk), and synchronization strategies.

### Backend Execution Flow

```mermaid
graph TD
    subgraph "Execution Flow [tools/environments/base.py]"
        Exec["BaseEnvironment.execute()"]
        PrepareCmd["_prepare_command()"]
        WrapCmd["_wrap_command()"]
        RunBash["_run_bash()"]
    end

    subgraph "Backend Implementations"
        LocalRun["LocalEnvironment._run_bash()"]
        DockerRun["DockerEnvironment._run_bash() [tools/environments/docker.py]"]
        SSHRun["SSHEnvironment._run_ssh() [tools/environments/ssh.py]"]
        ModalRun["ModalEnvironment._run_bash() [tools/environments/modal.py]"]
        DaytonaRun["DaytonaEnvironment._run_bash() [tools/environments/daytona.py]"]
        SingularityRun["SingularityEnvironment._run_bash()"]
        VercelSandboxRun["VercelSandboxEnvironment._run_bash() [tools/environments/vercel_sandbox.py]"]
    end

    Exec --> PrepareCmd
    PrepareCmd --> WrapCmd
    WrapCmd --> RunBash
    RunBash --> LocalRun
    RunBash --> DockerRun
    RunBash --> SSHRun
    RunBash --> ModalRun
    RunBash --> DaytonaRun
    RunBash --> SingularityRun
    RunBash --> VercelSandboxRun
```

Sources: `tools/environments/docker.py:1-6`, `tools/environments/ssh.py:128-130`, `tools/environments/modal.py:130-133`, `tools/environments/daytona.py:140-142`, `tools/environments/vercel_sandbox.py:1-6`, `tests/tools/test_base_environment.py:43-54`, `tests/tools/test_base_environment.py:116-130`, `tools/environments/file_sync.py:1-6`, `tools/environments/file_sync.py:45-49`

The `_prepare_command` method handles pre-execution tasks such as `sudo` password management and command transformation [tests/tools/test_base_environment.py:43-54](). The `_wrap_command` method constructs the final shell script, incorporating session snapshot sourcing, CWD tracking, and error handling [tests/tools/test_base_environment.py:116-130](). The `_run_bash` method (or its backend-specific equivalent like `_run_ssh` for SSH [tools/environments/ssh.py:128-130]()) then executes this script in the target environment. File synchronization for remote backends like SSH, Modal, and Daytona is managed by `FileSyncManager` [tools/environments/file_sync.py:45-49](), which tracks local file changes and syncs them to the remote environment [tools/environments/file_sync.py:1-6]().

For details, see [Backend Implementations](#6.2).

Sources: `tools/environments/docker.py:1-6`, `tools/environments/ssh.py:128-130`, `tools/environments/modal.py:130-133`, `tools/environments/daytona.py:140-142`, `tools/environments/vercel_sandbox.py:1-6`, `tests/tools/test_base_environment.py:43-54`, `tests/tools/test_base_environment.py:116-130`, `tools/environments/file_sync.py:1-6`, `tools/environments/file_sync.py:45-49`

---

## Related Child Pages

- [Environment Abstraction](#6.1) — Covers the environment interface, lifecycle management, session reuse, credential file handling, and cleanup.
- [Backend Implementations](#6.2) — Documents local, Docker, SSH, Singularity, Modal, Vercel Sandbox, and Daytona backends, including configuration and resource limits.

---

