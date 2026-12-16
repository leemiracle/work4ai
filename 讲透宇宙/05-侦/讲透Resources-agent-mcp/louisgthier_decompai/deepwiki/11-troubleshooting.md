<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 11 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.py](src/main.py)

</details>



This document provides diagnostic procedures and solutions for common issues encountered when running DecompAI. It covers problems across three main categories: Docker execution, LLM API integration, and binary analysis tool failures. For installation and configuration guidance, see [Getting Started](#2). For tool-specific documentation, see [Binary Analysis Tools](#4).

---

## Common Issues Overview

The following table categorizes the most frequent issues by symptom, root cause, and location in the codebase:

| Symptom | Root Cause | Affected Component | Diagnostic Section |
|---------|-----------|-------------------|-------------------|
| "Cannot connect to Docker daemon" | Missing socket mount or permissions | `DockerizedBashProcess` | [Docker Socket Issues](#docker-socket-permissions) |
| "Rate limit exceeded" | Too many API requests | `InMemoryRateLimiter`, `call_model` | [Rate Limiting](#rate-limit-errors) |
| "Invalid API key" | Missing or malformed credentials | Model initialization | [API Key Configuration](#api-key-validation) |
| "Context length exceeded" | Input exceeds model token limit | `call_model`, token counting | [Token Limit Errors](#token-limit-exceeded) |
| Tool execution timeout | Runner container fails to start | `run_command_in_docker` | [Container Lifecycle](#runner-container-failures) |
| Empty tool responses | Incorrect architecture detection | `detect_architecture` | [Binary Analysis Failures](#architecture-detection-issues) |
| Session not found | Workspace cleanup or path error | `create_session_for_binary` | [Session Management](#session-persistence-issues) |
| Gradio connection refused | Port already in use or firewall | Gradio server launch | [UI Access Issues](#gradio-interface-problems) |

---

## Diagnostic Workflow: Error Propagation

```mermaid
graph TD
    UserAction["User Action<br/>(Upload Binary, Send Query)"]
    
    GradioLayer["Gradio Interface Layer<br/>run.py"]
    
    SessionInit["start_session()<br/>main.py:275-402"]
    ProcessReq["process_request()<br/>main.py:415-532"]
    
    StateValidation["validate_messages_history()<br/>main.py:432"]
    
    AgentInvoke["graph.astream()<br/>main.py:450"]
    
    CallModel["call_model()<br/>main.py:107-127"]
    
    ModelAPI["LLM Provider<br/>ChatOpenAI / ChatGoogleGenerativeAI<br/>main.py:74-104"]
    
    ToolNode["tool_node.invoke()<br/>main.py:346, 363"]
    
    DockerExec["run_command_in_docker()<br/>src/utils/utils.py"]
    
    BashProcess["DockerizedBashProcess<br/>src/tools/sandboxed_shell.py"]
    
    DockerDaemon["Docker Daemon<br/>/var/run/docker.sock"]
    
    RunnerContainer["Runner Container<br/>kalilinux/kali-rolling"]
    
    ToolBinaries["Binary Analysis Tools<br/>objdump, radare2, Ghidra"]
    
    ErrorHandling["Exception Handling<br/>& User Feedback"]
    
    UserAction -->|"HTTP Request"| GradioLayer
    
    GradioLayer -->|"Binary Upload"| SessionInit
    GradioLayer -->|"User Query"| ProcessReq
    
    SessionInit -->|"Initialize State"| StateValidation
    ProcessReq -->|"Append Message"| StateValidation
    
    StateValidation -->|"Valid State"| AgentInvoke
    StateValidation -->|"Invalid Format"| ErrorHandling
    
    AgentInvoke -->|"LLM Reasoning"| CallModel
    AgentInvoke -->|"Tool Calls"| ToolNode
    
    CallModel -->|"API Request"| ModelAPI
    ModelAPI -->|"RateLimitError"| ErrorHandling
    ModelAPI -->|"AuthError"| ErrorHandling
    ModelAPI -->|"TokenLimitError"| ErrorHandling
    
    ToolNode -->|"Binary Analysis"| DockerExec
    ToolNode -->|"Shell Commands"| BashProcess
    
    DockerExec -->|"docker run"| DockerDaemon
    BashProcess -->|"docker exec"| DockerDaemon
    
    DockerDaemon -->|"PermissionError"| ErrorHandling
    DockerDaemon -->|"ImageNotFound"| ErrorHandling
    DockerDaemon -->|"Spawn"| RunnerContainer
    
    RunnerContainer -->|"Execute"| ToolBinaries
    
    ToolBinaries -->|"Command Failed"| ErrorHandling
    ToolBinaries -->|"Success"| AgentInvoke
    
    ErrorHandling -->|"Display Error"| GradioLayer
```

**Diagram: Error Propagation Through System Layers** - This flowchart shows how errors propagate from user actions through the Gradio interface, agent execution, LLM API calls, and Docker-based tool execution. Each node references the specific function or component responsible for that stage.

**Sources:** [src/main.py:1-588](), [src/utils/utils.py](), [src/tools/sandboxed_shell.py]()

---

## Code Entity Mapping: Failure Points

```mermaid
graph LR
    subgraph "Configuration Failures"
        EnvFile[".env File"]
        Settings["settings<br/>src/config.py"]
        ModelInit["Model Initialization<br/>main.py:55-104"]
    end
    
    subgraph "Session Failures"
        CreateSession["create_session_for_binary()<br/>src/utils/utils.py"]
        HashFile["hash_file()<br/>src/utils/utils.py"]
        LoadState["load_state()<br/>main.py:162-173"]
        SaveState["save_state()<br/>main.py:151-160"]
        SessionPath["session_path<br/>State field"]
    end
    
    subgraph "Docker Failures"
        DockerSocket["/var/run/docker.sock"]
        BuildImage["build_docker_image()<br/>src/utils/utils.py"]
        RunCommand["run_command_in_docker()<br/>src/utils/utils.py"]
        DockerProcess["DockerizedBashProcess<br/>src/tools/sandboxed_shell.py"]
        ContainerName["Container Name Generation<br/>src/tools/sandboxed_shell.py"]
    end
    
    subgraph "LLM Failures"
        RateLimiter["InMemoryRateLimiter<br/>main.py:61-65"]
        CallModelFunc["call_model()<br/>main.py:107-127"]
        TokenCount["count_tokens()<br/>src/utils/llm_utils.py"]
        ContextLength["get_context_length()<br/>src/utils/llm_utils.py"]
        ValidateMsg["validate_messages_history()<br/>src/utils/llm_utils.py"]
    end
    
    subgraph "Tool Failures"
        DisasmBinary["disassemble_binary<br/>src/tools/tools.py"]
        DetectArch["detect_architecture()<br/>src/utils/utils.py"]
        GhidraTool["decompile_function_with_ghidra<br/>src/tools/tools.py"]
        R2Stateful["r2_stateful_shell<br/>src/tools/tools.py"]
        ObjdumpExec["objdump execution"]
    end
    
    EnvFile -->|"Missing Keys"| Settings
    Settings -->|"Invalid Config"| ModelInit
    
    CreateSession -->|"Path Errors"| HashFile
    LoadState -->|"JSON Parse Failure"| SaveState
    SessionPath -->|"Directory Not Found"| CreateSession
    
    DockerSocket -->|"Permission Denied"| RunCommand
    BuildImage -->|"Build Failed"| RunCommand
    RunCommand -->|"Spawn Failure"| DockerProcess
    ContainerName -->|"Name Conflict"| DockerProcess
    
    RateLimiter -->|"Requests Exceeded"| CallModelFunc
    CallModelFunc -->|"API Error"| ValidateMsg
    TokenCount -->|"Exceeds Limit"| ContextLength
    
    DisasmBinary -->|"Wrong objdump"| DetectArch
    GhidraTool -->|"Script Error"| RunCommand
    R2Stateful -->|"State Corruption"| DockerProcess
```

**Diagram: Troubleshooting Code Entity Map** - This diagram maps common failure categories to specific functions, classes, and configuration elements in the codebase. Use these references to locate the relevant code when debugging.

**Sources:** [src/main.py:1-588](), [src/config.py](), [src/utils/utils.py](), [src/utils/llm_utils.py](), [src/tools/tools.py](), [src/tools/sandboxed_shell.py]()

---

## Docker Socket Permissions

### Symptom

Error messages containing:
```
docker.errors.DockerException: Error while fetching server API version
Cannot connect to the Docker daemon at unix:///var/run/docker.sock
```

### Diagnosis

The `DockerizedBashProcess` class and `run_command_in_docker` function require access to the host Docker socket to spawn runner containers. Check socket availability:

```bash
# Verify socket exists and has correct permissions
ls -la /var/run/docker.sock

# Test Docker access from within the container
docker ps
```

### Root Cause

1. **Missing Volume Mount**: The `docker-compose.yaml` must mount `/var/run/docker.sock:/var/run/docker.sock`
2. **Permission Mismatch**: The user running the container lacks read/write permissions on the socket
3. **SELinux Restrictions**: Security policies blocking socket access (Linux-specific)
4. **Docker Not Running**: The Docker daemon is not active on the host

### Solution

**If running via Docker Compose:**

Verify the volume mount in `docker-compose.yaml`:
```yaml
volumes:
  - /var/run/docker.sock:/var/run/docker.sock
```

**Permission fix for Linux:**
```bash
# Add your user to the docker group
sudo usermod -aG docker $USER

# Or run with elevated permissions
sudo docker compose up
```

**Permission fix inside container:**
```bash
# Verify Docker socket is accessible
docker exec -it decompai ls -la /var/run/docker.sock

# Fix permissions if needed
docker exec -it decompai chmod 666 /var/run/docker.sock
```

**If running locally (without Docker):**

Ensure your user has Docker permissions:
```bash
docker info  # Should not return permission errors
```

**Sources:** [docker-compose.yaml](), [src/utils/utils.py](), [src/tools/sandboxed_shell.py]()

---

## Runner Container Failures

### Symptom

Tools fail with messages like:
```
Error: Failed to spawn runner container
Container exited with non-zero status
```

### Diagnosis

Check if runner containers can be spawned manually:

```bash
# Test runner image availability
docker images | grep decompai-runner

# Try spawning a runner manually
docker run --rm louisgauthier/decompai-runner:1.0.0 echo "test"
```

Inspect the `run_command_in_docker` function behavior by checking logs in [src/utils/utils.py]().

### Root Cause

1. **Missing Runner Image**: The `decompai-runner` image was not built or pulled
2. **Wrong Image Tag**: `DECOMPAI_RUNNER_IMAGE` environment variable points to a non-existent image
3. **Resource Exhaustion**: Host system lacks memory/CPU to spawn additional containers
4. **Network Configuration**: Container networking prevents runner spawning

### Solution

**Pull the prebuilt runner image:**
```bash
docker pull louisgauthier/decompai-runner:1.0.0
```

**Build the runner locally:**
```bash
docker buildx build --platform linux/amd64 \
  -f Dockerfile.runner -t decompai-runner:dev .

# Set the environment variable to use your local build
export DECOMPAI_RUNNER_IMAGE=decompai-runner:dev
```

**Verify in docker-compose.yaml:**
```yaml
environment:
  - DECOMPAI_RUNNER_IMAGE=louisgauthier/decompai-runner:1.0.0
```

**Check resource limits:**
```bash
# View Docker resource usage
docker stats

# Increase Docker memory limit if needed (Docker Desktop settings)
```

**Container name conflicts:**

If you see "container name already in use", the `DockerizedBashProcess` class generates random UUIDs but conflicts can occur. Check [src/tools/sandboxed_shell.py:1-200]() for the `container_name` generation logic. Manual cleanup:

```bash
# List all runner containers
docker ps -a | grep decompai-runner

# Remove stale containers
docker rm -f $(docker ps -aq -f name=decompai-runner)
```

**Sources:** [src/utils/utils.py](), [src/tools/sandboxed_shell.py](), [Dockerfile.runner](), [docker-compose.yaml]()

---

## API Key Validation

### Symptom

Errors during model initialization:
```
openai.AuthenticationError: Incorrect API key provided
google.auth.exceptions.DefaultCredentialsError
```

### Diagnosis

The model initialization code in [src/main.py:55-104]() reads API keys from environment variables. Verify configuration:

```python
# Check if keys are loaded
import os
print(os.getenv("OPENAI_API_KEY"))
print(os.getenv("GEMINI_API_KEY"))
print(os.getenv("LLM_MODEL"))
```

### Root Cause

1. **Missing `.env` File**: No `.env` file exists in the project root
2. **Incorrect Key Format**: API key is malformed or incomplete
3. **Wrong Model Selection**: `LLM_MODEL` specifies a provider but the corresponding API key is missing
4. **Environment Not Loaded**: The `.env` file is not being read (e.g., when running in Docker without proper configuration)

### Solution

**Create or update `.env` file:**
```bash
# For OpenAI models
OPENAI_API_KEY=sk-proj-...
LLM_MODEL=gpt-4o-mini

# For Gemini models
GEMINI_API_KEY=AIza...
LLM_MODEL=gemini-2.5-pro
```

**Docker Compose environment:**

Ensure the `.env` file is in the same directory as `docker-compose.yaml`, or explicitly pass environment variables:

```yaml
services:
  decompai:
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - LLM_MODEL=${LLM_MODEL}
```

**Verify model selection logic:**

The code at [src/main.py:69-92]() selects the provider based on the model name:
- If `"gemini"` is in `model_name`, it uses `GEMINI_API_KEY`
- Otherwise, it uses `OPENAI_API_KEY`

Ensure your `LLM_MODEL` matches the available API key.

**Test API key validity:**
```bash
# For OpenAI
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"

# For Gemini (using OpenAI-compatible endpoint)
curl https://generativelanguage.googleapis.com/v1beta/openai/models \
  -H "Authorization: Bearer $GEMINI_API_KEY"
```

**Sources:** [src/main.py:55-104](), [src/config.py](), [.env]()

---

## Rate Limit Errors

### Symptom

The agent pauses or fails with:
```
RateLimitError: Rate limit exceeded
Waiting for 30s before retrying (Attempt 1/3)
```

### Diagnosis

The `InMemoryRateLimiter` at [src/main.py:61-65]() throttles requests to 0.20 per second (one request every 5 seconds). The `call_model` function at [src/main.py:107-127]() implements retry logic with exponential backoff.

Check current rate limiting configuration:
```python
rate_limiter = InMemoryRateLimiter(
    requests_per_second=0.20,
    check_every_n_seconds=0.25,
    max_bucket_size=14,
)
```

### Root Cause

1. **Too Many Sequential Tool Calls**: The agent makes multiple LLM requests in rapid succession
2. **Provider-Side Limits**: The LLM API enforces lower rate limits than the local throttler
3. **Concurrent Sessions**: Multiple users or sessions accessing the same API key

### Solution

**Adjust rate limiter parameters:**

Edit [src/main.py:61-65]() to increase throughput (if your API tier allows):
```python
rate_limiter = InMemoryRateLimiter(
    requests_per_second=1.0,  # Increase to 1 request per second
    check_every_n_seconds=0.25,
    max_bucket_size=20,  # Increase burst capacity
)
```

**Wait for retry logic:**

The `call_model` function already implements 3 automatic retries with 30-second delays. No action needed—just wait.

**Upgrade API tier:**

- **OpenAI**: Increase rate limits by upgrading to a higher usage tier
- **Gemini**: Check quota at [Google AI Studio](https://aistudio.google.com/)

**Use a different model:**

Switch to a model with higher rate limits:
```bash
# In .env file
LLM_MODEL=gemini-2.5-flash  # Often has higher limits than Pro
```

**Monitor request patterns:**

Add logging to track request frequency:
```python
# In src/main.py, modify call_model
import time
logging.info(f"Making LLM request at {time.time()}")
```

**Sources:** [src/main.py:61-65](), [src/main.py:107-127]()

---

## Token Limit Exceeded

### Symptom

Errors during conversation:
```
openai.BadRequestError: This model's maximum context length is X tokens
```

Or early termination of analysis with message truncation.

### Diagnosis

The system calculates token counts using tiktoken in [src/utils/llm_utils.py](). Context length validation occurs in [src/main.py:59]() and during binary upload at [src/main.py:331]().

Check current model context:
```python
from src.utils.llm_utils import get_context_length
print(get_context_length("gpt-4o-mini"))  # Returns 128000
```

### Root Cause

1. **Large Binary Disassembly**: Full disassembly of large binaries exceeds token limits
2. **Long Conversation History**: Multiple tool calls accumulate messages beyond context window
3. **Incorrect Model Selection**: Using a model with small context (e.g., older GPT-3 models)
4. **Token Counting Error**: The tiktoken encoding mismatches the actual API tokenization

### Solution

**Switch to a model with larger context:**

```bash
# In .env file
LLM_MODEL=gemini-2.5-pro  # 2M token context
# or
LLM_MODEL=gpt-4-turbo  # 128k token context
```

**Binary size handling:**

The system automatically handles this at [src/main.py:331-363](). If disassembly exceeds `model_context_length // 2`, it summarizes instead:

- **Small binaries**: Full disassembly via `disassemble_binary` tool
- **Large binaries**: Summary via `summarize_assembly` tool

No user action needed—this is automatic.

**Clear conversation history:**

Use the "Erase Session" button in the Gradio UI, which calls `erase_session` at [src/main.py:175-196](). This removes `state.json` and `agent_workspace` while preserving the binary and disassembly.

**Manually trim state:**

If you need to preserve some history, manually edit the state file:
```bash
# Session path example: /tmp/decompai_analysis_sessions/<hash>/state.json
vim /tmp/decompai_analysis_sessions/abc123.../state.json
# Remove old messages from the "messages" array
```

**Implement context window management:**

For future enhancement, implement sliding window or message pruning. Current code validates message history with `validate_messages_history()` at [src/main.py:432](), but does not prune old messages.

**Monitor token usage:**

Add logging to track token consumption:
```python
# In src/main.py:call_model
from src.utils.llm_utils import count_tokens
total_tokens = sum(count_tokens(m.content) for m in messages if m.content)
logging.info(f"Total message tokens: {total_tokens}/{model_context_length}")
```

**Sources:** [src/main.py:59](), [src/main.py:331-363](), [src/main.py:432](), [src/utils/llm_utils.py]()

---

## Architecture Detection Issues

### Symptom

Disassembly tools return empty output or errors:
```
objdump: file format not recognized
No output from disassemble_binary
```

### Diagnosis

The `detect_architecture` function in [src/utils/utils.py]() analyzes the binary's ELF header to select the correct objdump variant. If detection fails, the wrong disassembler is invoked.

Check detected architecture:
```python
from src.utils.utils import detect_architecture
arch = detect_architecture("/path/to/binary")
print(arch)  # Should return: x86, i386, mips, or arm
```

### Root Cause

1. **Unsupported Binary Format**: Non-ELF binaries (PE, Mach-O) are not supported
2. **Stripped or Corrupted Binary**: The ELF header is malformed
3. **Architecture Not in Detection Logic**: Rare architectures not covered by the `detect_architecture` function
4. **Missing objdump Variant**: The runner container lacks the required cross-architecture objdump

### Solution

**Verify binary format:**
```bash
file /path/to/binary
# Expected: "ELF 64-bit LSB executable, x86-64..."
```

**Supported architectures:**

Check [src/utils/utils.py]() for the detection logic:
- **x86_64**: Uses `objdump`
- **i386**: Uses `objdump` or `i686-linux-gnu-objdump`
- **ARM**: Uses `arm-linux-gnueabi-objdump`
- **MIPS**: Uses `mips-linux-gnu-objdump`

**Install missing objdump variant:**

If the runner container lacks a cross-architecture tool, modify [Dockerfile.runner]():
```dockerfile
RUN apt-get update && apt-get install -y \
    binutils-arm-linux-gnueabi \
    binutils-mips-linux-gnu \
    binutils-aarch64-linux-gnu
```

Rebuild the runner:
```bash
docker buildx build -f Dockerfile.runner -t decompai-runner:custom .
export DECOMPAI_RUNNER_IMAGE=decompai-runner:custom
```

**Manual architecture override:**

Modify `disassemble_binary` in [src/tools/tools.py]() to accept an architecture parameter, or directly call:
```python
from src.utils.utils import disassemble_binary
result = disassemble_binary(
    binary_path="/path/to/binary",
    function_name=None,
    objdump_command="aarch64-linux-gnu-objdump"  # Override detection
)
```

**Unsupported binaries:**

For Windows PE or macOS Mach-O binaries, use platform-specific tools. Current limitation documented in README.md: only x86 Linux ELF binaries are supported.

**Sources:** [src/utils/utils.py](), [src/tools/tools.py](), [Dockerfile.runner]()

---

## Ghidra Execution Failures

### Symptom

The `decompile_function_with_ghidra` tool fails:
```
Error: Ghidra analysis failed
Ghidra script returned non-zero exit code
```

### Diagnosis

Ghidra is invoked via `analyzeHeadless` in the runner container. Check [src/utils/utils.py]() for the Ghidra execution wrapper and [src/tools/tools.py]() for the tool implementation.

Test Ghidra manually:
```bash
docker run --rm -v $PWD:/workspace louisgauthier/decompai-runner:1.0.0 \
  /opt/ghidra_11.2.1_PUBLIC/support/analyzeHeadless \
  /workspace/ghidra_projects temp_project -import /workspace/binary \
  -scriptPath /workspace -postScript decompile_function.py
```

### Root Cause

1. **Missing Ghidra Installation**: Runner image was not built correctly
2. **Script Errors**: The Ghidra Python script has syntax errors or missing dependencies
3. **Insufficient Memory**: Ghidra requires significant RAM for large binaries
4. **Path Issues**: Workspace paths are not mounted correctly into the runner

### Solution

**Verify Ghidra installation in runner:**
```bash
docker run --rm louisgauthier/decompai-runner:1.0.0 \
  ls -la /opt/ghidra_11.2.1_PUBLIC/support/analyzeHeadless
```

**Check Ghidra script location:**

The decompilation script should be in the agent workspace. The `decompile_function_with_ghidra` tool at [src/tools/tools.py]() writes the script to the workspace directory before execution.

**Increase Docker memory:**

Ghidra analysis can consume 2-4 GB of RAM for complex binaries. Adjust Docker resource limits:
```yaml
# In docker-compose.yaml
services:
  decompai:
    deploy:
      resources:
        limits:
          memory: 8G
```

**Enable Ghidra debug output:**

Modify the Ghidra tool to capture stdout/stderr:
```python
# In src/tools/tools.py, modify the run_command_in_docker call
result = utils.run_command_in_docker(
    command=ghidra_command,
    # ...
)
print(f"Ghidra stdout: {result.stdout}")
print(f"Ghidra stderr: {result.stderr}")
```

**Script syntax validation:**

The Ghidra scripts are embedded in [src/tools/tools.py](). Ensure Python syntax is correct:
```python
# Extract and test the script manually
script_content = """
from ghidra.app.decompiler import DecompInterface
# ... rest of script
"""
# Save and test in Ghidra GUI
```

**Workspace mounting:**

Verify the workspace is accessible from the runner. The `run_command_in_docker` function at [src/utils/utils.py]() mounts:
```python
volumes = {
    agent_workspace_path: {"bind": "/workspace", "mode": "rw"}
}
```

Check if files are accessible:
```bash
docker exec -it <runner-container-id> ls /workspace
```

**Sources:** [src/tools/tools.py](), [src/utils/utils.py](), [Dockerfile.runner]()

---

## Radare2 Stateful Shell Corruption

### Symptom

The `r2_stateful_shell` tool fails or produces incorrect output:
```
Error: Radare2 command failed
State history corrupted
```

### Diagnosis

The stateful r2 shell maintains command history in `state["r2_stateful_shell_history"]` and output line counts in `state["r2_stateful_shell_output_line_count"]`. Check [src/tools/tools.py]() for the implementation.

Inspect state:
```python
# In the session directory
import json
with open("state.json") as f:
    state = json.load(f)
print(state.get("r2_stateful_shell_history"))
print(state.get("r2_stateful_shell_output_line_count"))
```

### Root Cause

1. **Command History Desynchronization**: The replay mechanism fails to reconstruct r2 state
2. **Output Buffering Issues**: Line count tracking becomes inaccurate
3. **r2 Binary Crash**: radare2 crashes during command execution
4. **Binary Reanalysis**: The binary was modified but r2 state was not reset

### Solution

**Reset r2 state manually:**

Clear the history fields in the state:
```python
state["r2_stateful_shell_history"] = []
state["r2_stateful_shell_output_line_count"] = 0
```

Or use the "Erase Session" button in Gradio.

**Use stateless r2 instead:**

For one-off commands, use `r2_stateless_shell` which spawns a fresh r2 instance without history:
```python
# Ask the agent to use r2_stateless_shell
"Please use r2_stateless_shell to analyze the entry point"
```

**Increase command timeout:**

If r2 is slow, increase the timeout in [src/tools/sandboxed_shell.py]():
```python
output = bash_process.execute_command(
    command=full_command,
    timeout=300  # Increase from default
)
```

**Validate r2 installation:**

Ensure radare2 and plugins are installed in the runner:
```bash
docker run --rm louisgauthier/decompai-runner:1.0.0 r2 -v
docker run --rm louisgauthier/decompai-runner:1.0.0 r2pm -l
```

**Debugging command replay:**

The stateful shell replays all previous commands. To debug, examine the replay logic in [src/tools/tools.py]():
```python
full_command = "; ".join(state.get("r2_stateful_shell_history", []) + [new_command])
```

Add logging to see the full command:
```python
logging.info(f"Replaying r2 commands: {full_command}")
```

**Sources:** [src/tools/tools.py](), [src/tools/sandboxed_shell.py](), [src/state.py]()

---

## Session Persistence Issues

### Symptom

Previously uploaded binaries do not restore their workspace:
```
Session not found
Starting fresh analysis for binary
```

Or workspace files are missing/corrupted.

### Diagnosis

Sessions are keyed by SHA-256 hash computed in `hash_file` at [src/utils/utils.py](). The `create_session_for_binary` function creates or loads sessions from `ANALYSIS_SESSIONS_ROOT`.

Check session directory:
```bash
# Default location
ls -la /tmp/decompai_analysis_sessions/

# Find session for a binary
sha256sum /path/to/binary
ls -la /tmp/decompai_analysis_sessions/<hash>/
```

Expected session contents:
- `<binary_name>` - Copy of the binary
- `disassembled_code.asm` - Full disassembly
- `state.json` - Conversation history and agent state
- `agent_workspace/` - Decompiled code and files

### Root Cause

1. **Session Directory Cleared**: `/tmp` was cleared on system reboot
2. **Hash Collision**: Extremely rare, but two binaries with the same hash would share a session
3. **Permission Issues**: The session directory is not writable
4. **Path Misconfiguration**: `ANALYSIS_SESSIONS_ROOT` points to a non-existent or inaccessible location

### Solution

**Change session storage location:**

Edit [src/config.py]() or set environment variable:
```python
# In src/config.py
ANALYSIS_SESSIONS_ROOT: str = "/persistent/path/decompai_sessions"
```

Or:
```bash
export ANALYSIS_SESSIONS_ROOT="/persistent/path/decompai_sessions"
```

**Docker volume for persistence:**

Mount a persistent volume in `docker-compose.yaml`:
```yaml
services:
  decompai:
    volumes:
      - ./sessions:/persistent/sessions
    environment:
      - ANALYSIS_SESSIONS_ROOT=/persistent/sessions
```

**Verify hash calculation:**

Test that the hash is deterministic:
```python
from src.utils.utils import hash_file
hash1 = hash_file("/path/to/binary")
hash2 = hash_file("/path/to/binary")
assert hash1 == hash2
```

**Fix permissions:**

Ensure the session directory is writable:
```bash
chmod -R 755 /tmp/decompai_analysis_sessions/
# Or for the container user
docker exec -it decompai chown -R $(id -u):$(id -g) /tmp/decompai_analysis_sessions/
```

**Manual session restoration:**

If `state.json` is corrupted, you can manually reconstruct it or delete it to start fresh while preserving other files:
```bash
cd /tmp/decompai_analysis_sessions/<hash>/
rm state.json  # Will trigger fresh session initialization
# Keep agent_workspace/ and disassembled_code.asm
```

**Backup and restore:**

Export session for backup:
```bash
tar czf session_backup.tar.gz /tmp/decompai_analysis_sessions/<hash>/
```

Restore:
```bash
tar xzf session_backup.tar.gz -C /tmp/decompai_analysis_sessions/
```

**Sources:** [src/utils/utils.py](), [src/config.py](), [src/main.py:162-196]()

---

## Gradio Interface Problems

### Symptom

Cannot access the web interface:
```
Connection refused at http://localhost:7860
ERR_CONNECTION_REFUSED
```

### Diagnosis

The Gradio server launches at [run.py](). Check if the process is running:
```bash
# Check if port 7860 is in use
lsof -i :7860
netstat -tuln | grep 7860

# Check container logs
docker logs decompai
```

### Root Cause

1. **Port Conflict**: Another service is using port 7860
2. **Firewall Rules**: Host firewall blocks the port
3. **Docker Port Mapping**: Port is not properly forwarded in `docker-compose.yaml`
4. **Gradio Server Crash**: The Gradio server failed to start due to an error
5. **Network Mode**: Container is in the wrong network mode

### Solution

**Check port availability:**
```bash
# Find what's using port 7860
sudo lsof -i :7860
# Kill conflicting process if needed
kill -9 <PID>
```

**Use different port:**

Modify `docker-compose.yaml`:
```yaml
services:
  decompai:
    ports:
      - "7861:7860"  # Map to different host port
```

Or set in environment:
```bash
export GRADIO_SERVER_PORT=7861
```

**Verify Docker port mapping:**
```bash
docker ps | grep decompai
# Should show: 0.0.0.0:7860->7860/tcp
```

**Check Gradio logs:**
```bash
docker logs decompai 2>&1 | grep -i gradio
# Look for startup messages or errors
```

**Test from within container:**
```bash
docker exec -it decompai curl http://localhost:7860
# Should return HTML
```

**Firewall configuration (Linux):**
```bash
# Allow port 7860
sudo ufw allow 7860/tcp
# Or iptables
sudo iptables -A INPUT -p tcp --dport 7860 -j ACCEPT
```

**Network troubleshooting:**

If using Docker Desktop on Windows/Mac, ensure port forwarding is enabled in settings.

For Linux, verify container network mode:
```yaml
services:
  decompai:
    network_mode: bridge  # or host
```

**Run in debug mode:**

Launch with verbose logging:
```bash
python run.py --verbose
```

**Sources:** [run.py](), [docker-compose.yaml]()

---

## Emergency Recovery Procedures

If the system is completely unresponsive, follow this recovery checklist:

| Step | Action | Command |
|------|--------|---------|
| 1 | Stop all containers | `docker compose down` |
| 2 | Remove orphaned containers | `docker rm -f $(docker ps -aq -f name=decompai)` |
| 3 | Clear Docker cache | `docker system prune -af` |
| 4 | Rebuild images | `docker compose build --no-cache` |
| 5 | Reset sessions | `rm -rf /tmp/decompai_analysis_sessions/*` |
| 6 | Verify .env file | `cat .env` |
| 7 | Test API keys | `curl -H "Authorization: Bearer $OPENAI_API_KEY" https://api.openai.com/v1/models` |
| 8 | Restart system | `docker compose up -d` |
| 9 | Check logs | `docker logs -f decompai` |
| 10 | Access interface | `curl http://localhost:7860` |

**Sources:** [docker-compose.yaml](), [src/main.py](), [README.md]()

---

## Debugging Checklist

Use this checklist to systematically diagnose issues:

```mermaid
graph TD
    Start["Issue Detected"]
    
    CheckDocker["Can you run<br/>docker ps?"]
    CheckAPI["Can you call<br/>LLM API directly?"]
    CheckSession["Does session<br/>directory exist?"]
    CheckUI["Can you access<br/>localhost:7860?"]
    CheckBinary["Is binary in<br/>correct format?"]
    
    DockerFix["Fix Docker socket<br/>permissions"]
    APIFix["Check API keys<br/>and rate limits"]
    SessionFix["Create session<br/>directory"]
    UIFix["Check port mapping<br/>and firewall"]
    BinaryFix["Verify ELF format<br/>and architecture"]
    
    CheckLogs["Examine logs:<br/>docker logs decompai"]
    CheckState["Inspect state.json<br/>in session directory"]
    CheckWorkspace["List files in<br/>agent_workspace/"]
    
    ToolTest["Test tool manually<br/>in runner container"]
    ModelTest["Test model call<br/>with minimal input"]
    
    Resolved["Issue Resolved"]
    Escalate["Refer to specific<br/>section above"]
    
    Start --> CheckDocker
    CheckDocker -->|No| DockerFix
    CheckDocker -->|Yes| CheckAPI
    
    CheckAPI -->|No| APIFix
    CheckAPI -->|Yes| CheckSession
    
    CheckSession -->|No| SessionFix
    CheckSession -->|Yes| CheckUI
    
    CheckUI -->|No| UIFix
    CheckUI -->|Yes| CheckBinary
    
    CheckBinary -->|No| BinaryFix
    CheckBinary -->|Yes| CheckLogs
    
    DockerFix --> Resolved
    APIFix --> Resolved
    SessionFix --> Resolved
    UIFix --> Resolved
    BinaryFix --> Resolved
    
    CheckLogs --> CheckState
    CheckState --> CheckWorkspace
    CheckWorkspace --> ToolTest
    ToolTest --> ModelTest
    ModelTest --> Escalate
    
    Escalate --> Resolved
```

**Diagram: Systematic Debugging Workflow** - Follow this decision tree to diagnose and resolve issues methodically.

**Sources:** All sections above

---

