<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 8 Utility Functions · fetched 2026-11-16 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/utils.py](src/utils/utils.py)

</details>



This page provides reference documentation for core utility functions in DecompAI that support binary analysis, Docker command execution, and session management. These utilities are primarily located in [src/utils/utils.py]() and serve as foundational building blocks for the tool system.

For information about how these utilities integrate with the tool system, see [Tool System Overview](#4.1). For details on the Docker-in-Docker architecture that these utilities enable, see [Docker-in-Docker Pattern](#5.1). For session-specific implementation details, see [Session Management](#3.3).

## Utility Categories

The utility functions are organized into three main categories: Docker command execution, binary analysis operations, and session management. The following diagram shows how these categories relate to each other and the broader system.

**Diagram: Utility Function Categories and Dependencies**

```mermaid
graph TB
    subgraph "src/utils/utils.py"
        DockerUtils["Docker Utilities"]
        BinaryUtils["Binary Analysis Utilities"]
        SessionUtils["Session Utilities"]
        
        subgraph "Docker Execution"
            BuildImage["build_docker_image()"]
            RunCommand["run_command_in_docker()"]
            CommandResult["CommandResult class"]
            GetBinaryPath["get_binary_path_in_workspace()"]
        end
        
        subgraph "Binary Analysis"
            DetectArch["detect_architecture()"]
            Objdump["objdump()"]
            DisasmBinary["disassemble_binary()"]
            DisasmSection["disassemble_section()"]
            DisasmFunction["disassemble_function()"]
            SummarizeAsm["summarize_assembly()"]
            DumpMem["dump_memory()"]
            GetString["get_string_at_address()"]
        end
        
        subgraph "Ghidra Integration"
            RunGhidraScript["run_ghidra_post_script()"]
            DecompFunc["decompile_function_with_ghidra()"]
        end
        
        subgraph "Session Management"
            HashFile["hash_file()"]
            CreateSession["create_session_for_binary()"]
        end
    end
    
    subgraph "Configuration"
        Settings["src/config.py<br/>settings object"]
    end
    
    subgraph "Docker Environment"
        DockerEnv["src/utils/docker_env.py"]
        FormatMounts["format_mount_flags()"]
        GetMounts["get_runner_mounts()"]
        ShouldBuild["should_build_runner_image()"]
    end
    
    BuildImage --> ShouldBuild
    RunCommand --> BuildImage
    RunCommand --> FormatMounts
    RunCommand --> GetMounts
    
    DetectArch --> RunCommand
    Objdump --> DetectArch
    Objdump --> RunCommand
    DisasmBinary --> Objdump
    DisasmSection --> DisasmBinary
    DisasmFunction --> DisasmBinary
    SummarizeAsm --> Objdump
    DumpMem --> RunCommand
    GetString --> RunCommand
    
    RunGhidraScript --> RunCommand
    DecompFunc --> RunGhidraScript
    
    CreateSession --> HashFile
    CreateSession --> Settings
    
    BuildImage --> Settings
    RunCommand --> Settings
    GetBinaryPath --> Settings
```

Sources: [src/utils/utils.py:1-446]()

## CommandResult Class

The `CommandResult` class wraps the output from Docker command execution, providing structured access to stdout, stderr, and combined output.

**Class Definition**

| Field | Type | Description |
|-------|------|-------------|
| `stdout` | `str` | Standard output from the command |
| `stderr` | `str` | Standard error output from the command |
| `combined` | `str` | Combined output with stderr separated by `=== STDERR ===` marker |

The `__str__()` method returns the `combined` field, allowing direct string conversion of result objects. The combined output preserves stdout first, then appends stderr with a clear separator if stderr is non-empty.

Sources: [src/utils/utils.py:38-46]()

## Docker Command Execution Flow

The following diagram shows the detailed execution flow for running commands in Docker containers, including all code entities involved.

**Diagram: Docker Command Execution with Code Entities**

```mermaid
graph TD
    Tool["Tool invokes utility"]
    
    RunCommand["run_command_in_docker(command: str)"]
    CheckBuild{"image_built<br/>global flag?"}
    ShouldBuild["should_build_runner_image()<br/>from docker_env"]
    BuildImage["build_docker_image()"]
    DockerBuild["subprocess.run()<br/>docker buildx build"]
    
    GenUUID["container_name =<br/>'decompai-runner-' + uuid.uuid4()"]
    GetMounts["get_runner_mounts()<br/>from docker_env"]
    FormatMounts["format_mount_flags(mounts)<br/>from docker_env"]
    
    BuildDockerCmd["docker_run_command =<br/>'docker run --rm --name {name}<br/>{mount_flags}<br/>--platform linux/amd64<br/>-w / {DECOMPAI_RUNNER_IMAGE}<br/>/bin/sh -c {command}'"]
    
    SubprocessRun["subprocess.run(<br/>docker_run_command,<br/>shell=True,<br/>capture_output=True)"]
    
    CreateResult["CommandResult(<br/>stdout=result.stdout,<br/>stderr=result.stderr,<br/>combined=combined)"]
    
    ReturnResult["return CommandResult"]
    
    Tool --> RunCommand
    RunCommand --> CheckBuild
    CheckBuild -->|"False"| ShouldBuild
    ShouldBuild -->|"True"| BuildImage
    BuildImage --> DockerBuild
    DockerBuild --> GenUUID
    CheckBuild -->|"True"| GenUUID
    ShouldBuild -->|"False"| GenUUID
    
    GenUUID --> GetMounts
    GetMounts --> FormatMounts
    FormatMounts --> BuildDockerCmd
    BuildDockerCmd --> SubprocessRun
    SubprocessRun --> CreateResult
    CreateResult --> ReturnResult
    
    style RunCommand fill:#f9f9f9
    style CommandResult fill:#f9f9f9
    style SubprocessRun fill:#f9f9f9
```

Sources: [src/utils/utils.py:24-80]()

## Docker Utilities Reference

The following table documents all Docker-related utility functions.

| Function | Parameters | Return Type | Description |
|----------|-----------|-------------|-------------|
| `build_docker_image()` | None | `None` | Builds the `decompai-runner` image using `docker buildx build`. Uses global `image_built` flag to ensure image is only built once. Checks `should_build_runner_image()` before building. |
| `run_command_in_docker()` | `command: str` | `CommandResult` | Executes a shell command in an ephemeral runner container. Generates unique container name with UUID. Mounts workspace volumes using `get_runner_mounts()`. Returns structured output via `CommandResult`. |
| `get_binary_path_in_workspace()` | `binary_path: str` | `str` | Constructs the path to a binary copy within the agent workspace directory. Uses `settings.AGENT_WORKSPACE_NAME`. |

**Implementation Details:**

- **Image Building**: The `build_docker_image()` function [src/utils/utils.py:24-33]() uses `docker buildx build` with `--platform linux/amd64` to ensure consistent architecture. The build command targets `Dockerfile.runner` and tags the image as `settings.DECOMPAI_RUNNER_IMAGE`.

- **Container Lifecycle**: Containers created by `run_command_in_docker()` use the `--rm` flag, ensuring automatic cleanup after execution. Each container gets a unique name like `decompai-runner-7a3f9e2b-4c8d-...`.

- **Command Quoting**: Commands are properly quoted using `shlex.quote()` [src/utils/utils.py:58]() to prevent shell injection and ensure special characters are handled correctly.

- **Working Directory**: All commands execute with `-w /` working directory for consistency.

Sources: [src/utils/utils.py:24-80]()

## Binary Analysis Utilities Reference

Binary analysis utilities provide architecture detection, disassembly, and memory inspection capabilities.

| Function | Parameters | Return Type | Description |
|----------|-----------|-------------|-------------|
| `detect_architecture()` | `binary_path: str` | `str` | Detects binary architecture using `file` command. Returns `"mips:big"`, `"mips:little"`, `"arm"`, `"x86_64"`, `"i386"`, or `"unknown"`. |
| `objdump()` | `args: str` | `str` | Runs objdump with auto-detected architecture. Extracts binary path from args, detects architecture, and selects appropriate objdump variant. |
| `disassemble_binary()` | `binary_path: str`<br/>`function_name: str = None`<br/>`target_platform: str = "linux"` | `str` | Disassembles entire binary or specific function using objdump with `-ds` flags. |
| `disassemble_section()` | `binary_path: str`<br/>`section_name: str` | `str | None` | Extracts disassembly for a specific section (e.g., `.text`, `.init`) using regex pattern matching. |
| `disassemble_function()` | `binary_path: str`<br/>`function_name: str` | `str` | Extracts disassembly for a specific function by searching for `<function_name>:` marker. Raises `ValueError` if function not found. |
| `summarize_assembly()` | `objdump_output: str = None`<br/>`binary_path: str = None` | `dict` | Extracts structured metadata from objdump output including architecture, start address, program headers, dynamic section, and sections. |
| `dump_memory()` | `binary_path: str`<br/>`address: int`<br/>`length: int` | `bytes | str` | Uses radare2's `pxj` command to dump bytes from virtual address. Returns bytes array or error string. |
| `get_string_at_address()` | `binary_path: str`<br/>`address: int` | `str` | Uses radare2's `psz` command to retrieve null-terminated string from virtual address. |

Sources: [src/utils/utils.py:123-379]()

## Architecture Detection and Objdump Selection

The architecture detection system automatically selects the appropriate objdump variant and flags based on the binary's target architecture.

**Diagram: Architecture Detection Flow**

```mermaid
graph TD
    ObjdumpCall["objdump(args)<br/>called"]
    ExtractPath["Extract binary_path<br/>from args.split()[-1]"]
    DetectArch["detect_architecture(binary_path)"]
    RunFile["run_command_in_docker<br/>('file {binary_path}')"]
    ParseOutput["Parse file command output"]
    
    CheckArch{"Architecture?"}
    MipsBig["return 'mips:big'<br/>(MSB detected)"]
    MipsLittle["return 'mips:little'<br/>(no MSB)"]
    Arm["return 'arm'"]
    X86_64["return 'x86_64'"]
    I386["return 'i386'"]
    Unknown["return 'unknown'"]
    
    SetObjdump{"Set objdump_command<br/>and arch_flag"}
    UseMipsObjdump["objdump_command =<br/>'mips-linux-gnu-objdump'<br/>arch_flag = '-m mips -EL'"]
    UseArmFlag["arch_flag = '-m arm'"]
    UseI386Flag["arch_flag = '-m i386'"]
    UseDefault["objdump_command = 'objdump'<br/>arch_flag = ''"]
    
    BuildCmd["full_command =<br/>{objdump_command} {arch_flag} {args}"]
    Execute["run_command_in_docker(full_command)"]
    Return["return result.combined"]
    
    ObjdumpCall --> ExtractPath
    ExtractPath --> DetectArch
    DetectArch --> RunFile
    RunFile --> ParseOutput
    ParseOutput --> CheckArch
    
    CheckArch -->|"'MIPS' in output"| MipsBig
    CheckArch -->|"'MIPS' in output<br/>(no MSB)"| MipsLittle
    CheckArch -->|"'ARM' in output"| Arm
    CheckArch -->|"'x86-64' in output"| X86_64
    CheckArch -->|"'Intel 80386' in output"| I386
    CheckArch -->|"else"| Unknown
    
    MipsBig --> SetObjdump
    MipsLittle --> SetObjdump
    Arm --> SetObjdump
    X86_64 --> SetObjdump
    I386 --> SetObjdump
    Unknown --> SetObjdump
    
    SetObjdump -->|"mips:*"| UseMipsObjdump
    SetObjdump -->|"arm"| UseArmFlag
    SetObjdump -->|"i386"| UseI386Flag
    SetObjdump -->|"x86_64 or unknown"| UseDefault
    
    UseMipsObjdump --> BuildCmd
    UseArmFlag --> BuildCmd
    UseI386Flag --> BuildCmd
    UseDefault --> BuildCmd
    
    BuildCmd --> Execute
    Execute --> Return
    
    style DetectArch fill:#f9f9f9
    style RunFile fill:#f9f9f9
    style Execute fill:#f9f9f9
```

Sources: [src/utils/utils.py:123-172]()

## Assembly Summarization

The `summarize_assembly()` function parses objdump output to extract structured metadata. This is useful for the LLM agent to understand binary structure without processing full disassembly.

**Extracted Information:**

| Category | Fields | Description |
|----------|--------|-------------|
| Basic Info | `architecture`, `start_address` | Detected from objdump file format line |
| Program Headers | `type`, `offset`, `virtual_address`, `physical_address`, `alignment`, `file_size`, `memory_size`, `flags` | ELF program headers with memory layout |
| Dynamic Section | Dictionary of entries | Dynamic linking information (e.g., `NEEDED`, `SONAME`, `INIT`) |
| Sections | `index`, `name`, `size`, `vma`, `lma`, `file_offset`, `alignment`, `flags` | Section table with properties |

The function uses regex patterns to extract this information from objdump's `-dstrx` output. Symbol table and disassembly extraction are commented out [src/utils/utils.py:331-353]() to reduce token usage.

Sources: [src/utils/utils.py:256-356]()

## Session Management Utilities

Session utilities handle binary hashing and workspace creation for isolated analysis sessions.

| Function | Parameters | Return Type | Description |
|----------|-----------|-------------|-------------|
| `hash_file()` | `filepath: str` | `str` | Computes SHA-256 hash of file contents. Reads in 4KB chunks for memory efficiency. Returns hexadecimal digest. |
| `create_session_for_binary()` | `binary_source_path: str` | `str` | Creates session directory based on binary hash. Returns session path. See detailed workflow below. |

**Session Creation Workflow:**

The `create_session_for_binary()` function [src/utils/utils.py:91-113]() performs the following operations:

1. **Hash Computation**: Calls `hash_file()` to compute SHA-256 of binary
2. **Directory Creation**: Creates `{ANALYSIS_SESSIONS_ROOT}/{hash}/` directory
3. **Workspace Setup**: Creates `{session_path}/{AGENT_WORKSPACE_NAME}/` subdirectory
4. **Binary Copying**: Copies binary to both:
   - Session root: `{session_path}/{binary_filename}` (original reference)
   - Agent workspace: `{session_path}/{AGENT_WORKSPACE_NAME}/{binary_filename}` (working copy)
5. **Permission Setting**: Sets `0o770` permissions on both binary copies using `os.chmod()`

This dual-copy approach ensures the agent has a working copy while preserving the original binary unchanged.

Sources: [src/utils/utils.py:83-113]()

## Ghidra Integration Utilities

Ghidra utilities enable headless decompilation and custom script execution.

**Diagram: Ghidra Utility Execution Flow**

```mermaid
graph TD
    Tool["Tool calls utility"]
    
    DecompFunc["decompile_function_with_ghidra(<br/>binary_path, function_name)"]
    GetScriptPath["source_script_path = os.path.join(<br/>__file__ dir, 'ghidra_scripts',<br/>'decompile_function.py')"]
    CopyScript["shutil.copy2(source_script_path,<br/>workspace_script_path)"]
    CallRunScript["run_ghidra_post_script(<br/>binary_path, workspace_script_path,<br/>function_name)"]
    
    RunScript["run_ghidra_post_script(<br/>binary_path, script_path, script_args)"]
    GetProjDir["project_dir = os.path.dirname(binary_path)<br/>project_name = 'ghidra_project'"]
    CheckExists{"Project exists?<br/>os.path.exists({project_name}.gpr)"}
    
    ImportMode["command_parts = [<br/>'analyzeHeadless',<br/>project_dir, project_name,<br/>'-import', binary_path,<br/>'-scriptPath', script_dir,<br/>'-postScript', script_name,<br/>script_args]"]
    
    ProcessMode["command_parts = [<br/>'analyzeHeadless',<br/>project_dir, project_name,<br/>'-process', binary_basename,<br/>'-scriptPath', script_dir,<br/>'-postScript', script_name,<br/>script_args]"]
    
    JoinCmd["command = ' '.join(command_parts)"]
    RunDocker["result = run_command_in_docker(command)"]
    ReturnCombined["return result.combined"]
    
    Tool --> DecompFunc
    DecompFunc --> GetScriptPath
    GetScriptPath --> CopyScript
    CopyScript --> CallRunScript
    CallRunScript --> RunScript
    
    RunScript --> GetProjDir
    GetProjDir --> CheckExists
    CheckExists -->|"False"| ImportMode
    CheckExists -->|"True"| ProcessMode
    
    ImportMode --> JoinCmd
    ProcessMode --> JoinCmd
    JoinCmd --> RunDocker
    RunDocker --> ReturnCombined
    
    style DecompFunc fill:#f9f9f9
    style RunScript fill:#f9f9f9
    style RunDocker fill:#f9f9f9
```

**Function Details:**

| Function | Parameters | Return Type | Description |
|----------|-----------|-------------|-------------|
| `run_ghidra_post_script()` | `binary_path: str`<br/>`script_path: str`<br/>`script_args: str = ""` | `str` | Runs Ghidra analyzeHeadless with a post-script. Creates or reuses Ghidra project. Returns combined stdout/stderr. |
| `decompile_function_with_ghidra()` | `binary_path: str`<br/>`function_name: str` | `str` | Decompiles a specific function using Ghidra. Copies `decompile_function.py` script from `src/utils/ghidra_scripts/` to workspace and invokes it. |

**Project Management:**

The `run_ghidra_post_script()` function [src/utils/utils.py:381-425]() implements intelligent project reuse:

- **First Analysis**: Uses `-import` flag to import binary into new project
- **Subsequent Analyses**: Uses `-process` flag with existing project, avoiding re-import
- **Project Location**: Creates `ghidra_project.gpr` in same directory as binary

This optimization significantly reduces analysis time for repeated function decompilations on the same binary.

Sources: [src/utils/utils.py:381-446]()

## Memory Inspection Utilities

Memory inspection utilities use radare2 to extract data from specific virtual addresses.

**Radare2 Command Patterns:**

| Utility | Radare2 Command | JSON Output | Description |
|---------|----------------|-------------|-------------|
| `dump_memory()` | `r2 -qc 'pxj {length} @ {hex(address)}; quit' {binary_path}` | Yes | Returns JSON array of byte values |
| `get_string_at_address()` | `r2 -qc 'psz @ {hex(address)}; quit' {binary_path}` | No | Returns raw string output |

**Implementation Notes:**

- Both functions use radare2's `-q` (quiet) and `-c` (command) flags for scriptable output
- `dump_memory()` [src/utils/utils.py:358-369]() parses JSON output and converts to `bytes` object, falling back to combined output on error
- `get_string_at_address()` [src/utils/utils.py:372-378]() strips whitespace from output
- Commands execute via `run_command_in_docker()` for isolation

Sources: [src/utils/utils.py:358-379]()

## Global State and Configuration

The utilities module maintains minimal global state and relies heavily on the settings object.

**Global Variables:**

| Variable | Type | Initial Value | Purpose |
|----------|------|---------------|---------|
| `image_built` | `bool` | `False` | Tracks whether `decompai-runner` image has been built in current session |

**Configuration Dependencies:**

The utilities access the following settings via `src.config.settings`:

- `ANALYSIS_SESSIONS_ROOT`: Root directory for all analysis sessions
- `AGENT_WORKSPACE_NAME`: Name of agent workspace subdirectory (typically `agent_workspace`)
- `DECOMPAI_RUNNER_IMAGE`: Docker image tag for runner containers

The settings object is imported at module level [src/utils/utils.py:12]() and used throughout the utilities.

Sources: [src/utils/utils.py:12-21]()

---

