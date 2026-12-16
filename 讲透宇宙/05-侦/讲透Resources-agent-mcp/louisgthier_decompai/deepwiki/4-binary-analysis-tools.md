<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 4 Binary Analysis Tools · fetched 2026-11-16 -->

# Binary Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/tools.py](src/tools/tools.py)
- [src/utils/utils.py](src/utils/utils.py)

</details>



## Purpose and Scope

This page provides comprehensive documentation of the binary analysis tools available to the DecompAI agent. These tools enable the LLM agent to perform reverse engineering tasks including disassembly, decompilation, memory inspection, and interactive analysis using industry-standard tools like objdump, radare2, and Ghidra.

The tools execute in isolated Docker containers for security and reproducibility. For information about the Docker-in-Docker execution architecture, see [Sandboxed Execution](#5). For details on how tools are bound to the LLM and invoked by the agent, see [Tool System Overview](#4.1).

---

## Tool Categories Overview

DecompAI provides tools organized into six functional categories:

| Category | Tools | Primary Implementation |
|----------|-------|----------------------|
| **Disassembly** | `disassemble_binary`, `disassemble_section`, `disassemble_function`, `summarize_assembly` | objdump with architecture detection |
| **Radare2 Analysis** | `r2_stateless_shell`, `r2_stateful_shell` | radare2 with r2dec and r2ghidra plugins |
| **Memory Inspection** | `dump_memory`, `get_string_at_address` | radare2 JSON output parsing |
| **Ghidra Decompilation** | `decompile_function_with_ghidra`, `run_ghidra_post_script` | Ghidra analyzeHeadless mode |
| **Script Execution** | `run_python_script`, `kali_stateful_shell` | Sandboxed Bash shell in Kali container |
| **File Management** | `ReadFileTool`, `WriteFileTool`, `ListDirectoryTool` | LangChain file tools on agent workspace |

```mermaid
graph TB
    subgraph "Tool Categories"
        DisasmTools["Disassembly Tools"]
        R2Tools["Radare2 Tools"]
        MemTools["Memory Tools"]
        GhidraTools["Ghidra Tools"]
        ExecTools["Execution Tools"]
        FileTools["File Management Tools"]
    end
    
    subgraph "Disassembly Implementations"
        DisasmBinary["disassemble_binary<br/>Full binary disassembly"]
        DisasmSection["disassemble_section<br/>Section-level disassembly"]
        DisasmFunction["disassemble_function<br/>Function-level disassembly"]
        SummarizeAsm["summarize_assembly<br/>Extract metadata"]
    end
    
    subgraph "Radare2 Implementations"
        R2Stateless["r2_stateless_shell<br/>Fresh r2 instance"]
        R2Stateful["r2_stateful_shell<br/>Command history replay"]
    end
    
    subgraph "Memory Implementations"
        DumpMem["dump_memory<br/>pxj command"]
        GetString["get_string_at_address<br/>psz command"]
    end
    
    subgraph "Ghidra Implementations"
        DecompFunc["decompile_function_with_ghidra<br/>analyzeHeadless + Python script"]
        RunGhidraScript["run_ghidra_post_script<br/>Custom script execution"]
    end
    
    subgraph "Execution Implementations"
        KaliShell["kali_stateful_shell<br/>CustomSandboxedShellTool"]
        RunPython["run_python_script<br/>Write + execute Python"]
    end
    
    subgraph "Underlying Utilities"
        UtilsObjdump["utils.objdump<br/>Architecture-aware wrapper"]
        UtilsR2["utils.dump_memory<br/>utils.get_string_at_address"]
        UtilsGhidra["utils.run_ghidra_post_script<br/>utils.decompile_function_with_ghidra"]
        UtilsDocker["utils.run_command_in_docker"]
        SandboxedShell["SandboxedShellTool<br/>DockerizedBashProcess"]
    end
    
    DisasmTools --> DisasmBinary
    DisasmTools --> DisasmSection
    DisasmTools --> DisasmFunction
    DisasmTools --> SummarizeAsm
    
    R2Tools --> R2Stateless
    R2Tools --> R2Stateful
    
    MemTools --> DumpMem
    MemTools --> GetString
    
    GhidraTools --> DecompFunc
    GhidraTools --> RunGhidraScript
    
    ExecTools --> KaliShell
    ExecTools --> RunPython
    
    DisasmBinary --> UtilsObjdump
    DisasmSection --> UtilsObjdump
    DisasmFunction --> UtilsObjdump
    SummarizeAsm --> UtilsObjdump
    
    DumpMem --> UtilsR2
    GetString --> UtilsR2
    
    DecompFunc --> UtilsGhidra
    RunGhidraScript --> UtilsGhidra
    
    UtilsObjdump --> UtilsDocker
    UtilsR2 --> UtilsDocker
    UtilsGhidra --> UtilsDocker
    
    R2Stateless --> KaliShell
    R2Stateful --> KaliShell
    RunPython --> KaliShell
    
    KaliShell --> SandboxedShell
```

**Sources:** [src/tools/tools.py:1-351](), [src/utils/utils.py:1-456]()

---

## Disassembly Tools

The disassembly tools provide access to objdump-based disassembly with automatic architecture detection. All disassembly operations execute through the `utils.objdump()` function, which wraps various objdump variants (standard objdump, mips-linux-gnu-objdump) based on detected binary architecture.

### Architecture Detection

The `detect_architecture()` function uses the `file` command to identify binary architecture and selects the appropriate objdump variant:

| Detected String | Architecture | objdump Variant | Flags |
|----------------|--------------|-----------------|-------|
| "MIPS" + "MSB" | `mips:big` | mips-linux-gnu-objdump | `-m mips -EL` |
| "MIPS" | `mips:little` | mips-linux-gnu-objdump | `-m mips -EL` |
| "ARM" | `arm` | objdump | `-m arm` |
| "x86-64" | `x86_64` | objdump | (none) |
| "Intel 80386" | `i386` | objdump | `-m i386` |

```mermaid
graph LR
    BinaryPath["Binary Path"] --> DetectArch["detect_architecture<br/>file command"]
    DetectArch --> ObjdumpWrapper["objdump wrapper<br/>utils.objdump"]
    
    ObjdumpWrapper --> MIPSObjdump["mips-linux-gnu-objdump<br/>For MIPS binaries"]
    ObjdumpWrapper --> StandardObjdump["objdump<br/>For x86, ARM, i386"]
    
    MIPSObjdump --> RunInDocker["run_command_in_docker"]
    StandardObjdump --> RunInDocker
    
    RunInDocker --> DockerRunner["decompai-runner container<br/>Pre-installed objdump variants"]
    
    DockerRunner --> DisasmOutput["Disassembly Output<br/>Assembly code text"]
```

**Sources:** [src/utils/utils.py:123-172]()

### disassemble_binary

Disassembles the entire binary using `objdump -ds`. Returns the complete disassembly output including all sections.

**Implementation:** [src/tools/tools.py:99-110]()
**Utility function:** [src/utils/utils.py:174-181]()

**Tool signature:**
```python
@tool
def disassemble_binary(
    state: Annotated[State, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> str
```

**Behavior:**
- Calls `utils.disassemble_binary(binary_path)` which executes `objdump -ds` with architecture detection
- Validates output length against model context window (must be ≤ 50% of context length)
- Returns `ToolMessage` with formatted disassembly

**Usage by agent:** When the agent needs to see the full binary structure, all functions, and all sections in one view.

### disassemble_section

Disassembles a specific section of the binary (e.g., `.text`, `.init`, `.plt`). Uses regex pattern matching to extract the section from full disassembly output.

**Implementation:** [src/tools/tools.py:113-126]()
**Utility function:** [src/utils/utils.py:183-195]()

**Tool signature:**
```python
@tool
def disassemble_section(
    section_name: str,
    state: Annotated[State, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> str
```

**Extraction logic:** [src/utils/utils.py:186-189]()
```python
pattern = rf"Disassembly of section {re.escape(section_name)}:\n(.*?)(?=\nDisassembly of|$)"
match = re.search(pattern, input_asm, re.DOTALL)
```

**Usage by agent:** When analyzing specific sections like `.init` for initialization code or `.plt` for library calls.

### disassemble_function

Disassembles a single function by name. Parses objdump output to find the block corresponding to the function marker `<function_name>:`.

**Implementation:** [src/tools/tools.py:129-142]()
**Utility function:** [src/utils/utils.py:198-213]()

**Tool signature:**
```python
@tool
def disassemble_function(
    function_name: str,
    state: Annotated[State, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> str
```

**Parsing logic:** [src/utils/utils.py:201-212]()
- Splits disassembly output into blocks separated by double newlines
- Searches for block whose first line ends with `<function_name>:`
- Returns the entire block for that function

**Usage by agent:** Primary method for analyzing specific functions in detail.

### summarize_assembly

Extracts structured metadata from objdump output including architecture, program headers, sections, and dynamic section information. Returns a Python dictionary with parsed data.

**Implementation:** [src/tools/tools.py:89-96]()
**Utility function:** [src/utils/utils.py:256-355]()

**Tool signature:**
```python
@tool
def summarize_assembly(
    state: Annotated[State, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> str
```

**Extracted information:**

| Field | Regex Pattern | Description |
|-------|---------------|-------------|
| `architecture` | `r"architecture:\s+([^\n,]+)"` | CPU architecture |
| `start_address` | `r"start address\s+(0x[0-9a-fA-F]+)"` | Entry point |
| `program_headers` | Complex multi-line pattern | LOAD segments with addresses, sizes, flags |
| `sections` | `r"(\d+)\s+([\.\w]+)\s+([0-9a-f]+)..."` | Section table with VMA, LMA, size, flags |
| `dynamic_section` | Between "Dynamic Section:" and "Version References:" | Dynamic linking information |

**Implementation details:** [src/utils/utils.py:273-355]()

**Usage by agent:** First tool typically invoked after binary upload to understand binary structure without reading full disassembly.

**Sources:** [src/tools/tools.py:89-142](), [src/utils/utils.py:123-355]()

---

## Radare2 Integration

DecompAI provides two modes of radare2 interaction: stateless (fresh r2 instance per tool call) and stateful (command history replay). Both tools have access to r2dec and r2ghidra plugins for decompilation.

### Tool Execution Flow

```mermaid
graph TB
    AgentCall["Agent invokes r2 tool"] --> CheckMode{"Stateless or<br/>Stateful?"}
    
    CheckMode -->|Stateless| BuildStateless["Build command:<br/>r2 -e bin.relocs.apply=true<br/>-qc 'commands' binary"]
    CheckMode -->|Stateful| RetrieveHistory["Retrieve command history<br/>from state['r2_stateful_shell_history']"]
    
    RetrieveHistory --> AppendCommands["Append new commands<br/>to history"]
    AppendCommands --> BuildStateful["Build command with<br/>ALL commands from history"]
    
    BuildStateless --> InvokeKali["Invoke kali_stateful_shell<br/>with r2 command"]
    BuildStateful --> InvokeKali
    
    InvokeKali --> DockerExec["Execute in decompai-runner<br/>container with r2 pre-installed"]
    
    DockerExec --> R2Execution["r2 binary execution<br/>+ r2dec plugin<br/>+ r2ghidra plugin"]
    
    R2Execution --> CheckStateful{"Stateful mode?"}
    CheckStateful -->|No| ReturnFull["Return full output"]
    CheckStateful -->|Yes| FilterNew["Filter to only new lines<br/>based on output_line_count"]
    
    FilterNew --> UpdateState["Update state:<br/>output_line_count += new_lines"]
    UpdateState --> ReturnNew["Return only new output"]
    
    ReturnFull --> ToolMessage["ToolMessage to agent"]
    ReturnNew --> ToolMessage
```

**Sources:** [src/tools/tools.py:252-306]()

### r2_stateless_shell

Executes radare2 commands in quiet mode with the `-c` option. Each invocation starts a fresh r2 instance with no memory of previous commands.

**Implementation:** [src/tools/tools.py:252-267]()

**Tool signature:**
```python
@tool
def r2_stateless_shell(
    commands: Union[str, List[str]],
    state: Annotated[State, InjectedState],
) -> str
```

**Command construction:** [src/tools/tools.py:264-265]()
```python
full_command = f"r2 -e bin.relocs.apply=true -qc \"{'; '.join(commands)}\" {utils.get_binary_path_in_workspace(state['binary_path'])}"
```

**Flags:**
- `-e bin.relocs.apply=true`: Apply relocations for proper address resolution
- `-q`: Quiet mode, minimal output
- `-c`: Execute commands and quit

**Common r2 commands used:**
- `pdf @ function_name`: Disassemble function
- `pdc @ function_name`: Decompile function (r2dec)
- `pdg @ function_name`: Decompile function (r2ghidra)
- `iz`: List strings in data sections
- `afl`: List all functions
- `s address`: Seek to address
- `px 100 @ address`: Hexdump 100 bytes at address

**Usage by agent:** When one-off analysis is needed and command history is not relevant.

### r2_stateful_shell

Maintains command history across tool invocations by replaying all previous commands. Returns only new output lines to avoid redundancy.

**Implementation:** [src/tools/tools.py:269-306]()

**Tool signature:**
```python
@tool
def r2_stateful_shell(
    commands: Union[str, List[str]],
    state: Annotated[State, InjectedState],
) -> str
```

**State management:**

| State Key | Type | Purpose |
|-----------|------|---------|
| `r2_stateful_shell_history` | `List[str]` | Accumulated commands across all invocations |
| `r2_stateful_shell_output_line_count` | `int` | Number of output lines from previous invocation |

**History replay logic:** [src/tools/tools.py:281-289]()
```python
# Retrieve or initialize the command history
history_key = 'r2_stateful_shell_history'
if history_key not in state:
    state[history_key] = []
# Append new commands to the history
state[history_key].extend(commands)
# Build the full command string
all_commands = '; '.join(state[history_key])
full_command = f"r2 -e bin.relocs.apply=true -qc \"{all_commands}\" {utils.get_binary_path_in_workspace(state['binary_path'])}"
```

**Output filtering:** [src/tools/tools.py:291-306]()
```python
# Retrieve previous line count
prev_line_count = state.get(output_line_count_key, 0)

# Invoke the shell tool
output = kali_stateful_shell.invoke({"commands": full_command, "state": state})

# Split output into lines
output_lines = output.splitlines()
new_lines = output_lines[prev_line_count:] if prev_line_count < len(output_lines) else []

# Update the state with the new line count
state[output_line_count_key] = len(output_lines)

# Return only the new lines
return '\n'.join(new_lines)
```

**Usage by agent:** When performing multi-step analysis that builds on previous state (e.g., seeking to addresses, setting analysis options, then examining functions).

**Important note:** State is not automatically persisted to disk. State updates are held in memory during the agent execution cycle. For state field documentation, see [State Schema Reference](#12.1).

**Sources:** [src/tools/tools.py:252-306]()

---

## Memory and String Tools

Memory inspection tools use radare2's JSON output mode to read raw bytes and strings from binary virtual addresses.

### dump_memory

Dumps a specified number of bytes from a virtual address using radare2's `pxj` command (print hexdump as JSON).

**Implementation:** [src/tools/tools.py:145-161]()
**Utility function:** [src/utils/utils.py:358-369]()

**Tool signature:**
```python
@tool
def dump_memory(
    address: str,
    length: int,
    state: Annotated[State, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> str
```

**radare2 command:** [src/utils/utils.py:363]()
```python
cmd = f"r2 -qc 'pxj {length} @ {hex(address)}; quit' {binary_path}"
```

**Output format:** Returns byte array as JSON, which is then converted to bytes and returned as hex string [src/tools/tools.py:160-161]():
```python
data = utils.dump_memory(state["binary_path"], address, length)
return ToolMessage(content=data.hex(), tool_call_id=tool_call_id)
```

**Usage by agent:** Examining raw binary content at specific addresses (e.g., data sections, global variables, string tables).

### get_string_at_address

Reads a null-terminated string from a virtual address using radare2's `psz` command (print string zero-terminated).

**Implementation:** [src/tools/tools.py:164-176]()
**Utility function:** [src/utils/utils.py:372-378]()

**Tool signature:**
```python
@tool
def get_string_at_address(
    address: str,
    state: Annotated[State, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> str
```

**radare2 command:** [src/utils/utils.py:376]()
```python
cmd = f"r2 -qc 'psz @ {hex(address)}; quit' {binary_path}"
```

**Usage by agent:** Extracting string constants referenced by instruction operands or found in string tables.

```mermaid
graph LR
    MemTool["Memory Tool Call"] --> ParseAddr["Parse address<br/>Handle 0x prefix"]
    ParseAddr --> BuildR2Cmd["Build r2 command<br/>pxj or psz"]
    BuildR2Cmd --> RunInDocker["run_command_in_docker<br/>r2 -qc command"]
    RunInDocker --> R2Execute["r2 execution in<br/>decompai-runner"]
    R2Execute --> JSONOutput["JSON output<br/>or string output"]
    JSONOutput --> ParseResult["Parse result:<br/>bytes or string"]
    ParseResult --> FormatReturn["Format as hex<br/>or plain text"]
    FormatReturn --> ToolMessage["ToolMessage<br/>to agent"]
```

**Sources:** [src/tools/tools.py:145-176](), [src/utils/utils.py:358-378]()

---

## Ghidra Integration

Ghidra tools execute using the `analyzeHeadless` command-line interface with custom Python scripts. A persistent Ghidra project is created in the session directory to avoid re-importing the binary on each invocation.

### Ghidra Project Management

```mermaid
graph TB
    FirstCall["First Ghidra tool call"] --> CheckProject{"Project exists?<br/>ghidra_project.gpr"}
    
    CheckProject -->|No| CreateProject["analyzeHeadless<br/>-import binary_path"]
    CheckProject -->|Yes| UseExisting["analyzeHeadless<br/>-process binary_name"]
    
    CreateProject --> ImportBinary["Import and analyze binary<br/>Create .gpr project file"]
    ImportBinary --> RunScript["Execute Python script<br/>-postScript script_name.py args"]
    
    UseExisting --> RunScript
    
    RunScript --> GhidraAnalysis["Ghidra analyzes binary:<br/>- Disassembly<br/>- Function detection<br/>- Data flow analysis"]
    
    GhidraAnalysis --> ScriptExecution["Python script execution:<br/>Access program API<br/>Query functions/data<br/>Generate output"]
    
    ScriptExecution --> OutputCapture["Capture stdout/stderr<br/>Combined output"]
    
    OutputCapture --> ReturnResult["Return to agent"]
```

**Project persistence logic:** [src/utils/utils.py:394-413]()

**Sources:** [src/utils/utils.py:381-446]()

### decompile_function_with_ghidra

Decompiles a function using Ghidra's decompiler. Uses a bundled Python script that queries the Ghidra program database for the function and prints its decompiled C code.

**Implementation:** [src/tools/tools.py:233-250]()
**Utility function:** [src/utils/utils.py:428-445]()

**Tool signature:**
```python
@tool
def decompile_function_with_ghidra(
    function_name: str,
    state: Annotated[State, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> str
```

**Script location:** The Python script is located at [src/utils/ghidra_scripts/decompile_function.py]() and is copied to the workspace before execution [src/utils/utils.py:437-442]():
```python
# Get the source script path
source_script_path = os.path.join(os.path.dirname(__file__), "ghidra_scripts", "decompile_function.py")

# Copy the script to the workspace
workspace_script_path = os.path.join(os.path.dirname(binary_path), "decompile_function.py")
shutil.copy2(source_script_path, workspace_script_path)
```

**analyzeHeadless command structure:** [src/utils/utils.py:400-423]()
```
analyzeHeadless <project_dir> <project_name> \
  [-import <binary_path> | -process <binary_name>] \
  -scriptPath <script_dir> \
  -postScript decompile_function.py <function_name>
```

**Usage by agent:** Primary decompilation tool. Provides high-quality C-like pseudocode that is easier for the LLM to reason about than assembly.

**Stream writer notification:** [src/tools/tools.py:245-246]()
```python
writer = get_stream_writer()
writer(f"Decompiling function {function_name}...\n")
```
This provides real-time feedback to the user that decompilation is in progress.

### run_ghidra_post_script

Executes a custom Ghidra Python script written by the agent. The script must be located in the agent workspace.

**Implementation:** [src/tools/tools.py:205-228]()
**Utility function:** [src/utils/utils.py:381-425]()

**Tool signature:**
```python
@tool
def run_ghidra_post_script(
    script_path: str,
    state: Annotated[State, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId],
    script_args: str = ""
) -> str
```

**Workflow:**
1. Agent uses file management tools to write a Python script to workspace
2. Agent calls `run_ghidra_post_script` with relative script path
3. Tool resolves full path and verifies script exists [src/tools/tools.py:218-222]()
4. Calls `utils.run_ghidra_post_script()` which executes via analyzeHeadless
5. Returns combined stdout/stderr to agent

**Script path resolution:** [src/tools/tools.py:218-219]()
```python
agent_workspace_path = get_agent_workspace_path(state)
full_script_path = os.path.join(agent_workspace_path, script_path)
```

**Usage by agent:** For custom analysis tasks not covered by built-in tools (e.g., finding all calls to a specific function, extracting custom data structures, analyzing control flow).

**Sources:** [src/tools/tools.py:205-250](), [src/utils/utils.py:381-446]()

---

## Execution Tools

Execution tools provide sandboxed shell access and Python script execution capabilities.

### kali_stateful_shell

Provides a persistent Bash shell in the Kali Linux runner container. The shell maintains state across commands through the `DockerizedBashProcess` class.

**Implementation:** [src/tools/tools.py:186-231]()

The tool is created through the `CustomSandboxedShellTool` class which extends `SandboxedShellTool`:

```mermaid
graph TB
    ToolDef["CustomSandboxedShellTool<br/>Class definition"] --> InjectState["Extends args_schema with<br/>InjectedState"]
    InjectState --> OverrideRun["Override _run method<br/>Extract workspace from state"]
    
    OverrideRun --> ExtractParams["Extract parameters:<br/>- agent_workspace_path<br/>- process_id = session_path<br/>- mounted_dirs<br/>- workdir"]
    
    ExtractParams --> CallSuper["Call super()._run with<br/>extracted parameters"]
    
    CallSuper --> SandboxedShellTool["SandboxedShellTool._run"]
    
    SandboxedShellTool --> CheckProcess{"Process exists<br/>for session_path?"}
    
    CheckProcess -->|No| CreateProcess["Create DockerizedBashProcess<br/>- docker run container<br/>- Mount directories<br/>- Start bash shell"]
    
    CheckProcess -->|Yes| ReuseProcess["Reuse existing process"]
    
    CreateProcess --> StoreProcess["Store in class-level<br/>_processes dict"]
    StoreProcess --> ExecuteCmd["Execute command(s)<br/>via docker exec"]
    ReuseProcess --> ExecuteCmd
    
    ExecuteCmd --> CaptureOutput["Capture stdout/stderr"]
    CaptureOutput --> ReturnResult["Return combined output"]
```

**Custom implementation details:** [src/tools/tools.py:186-203]()
```python
class CustomSandboxedShellTool(SandboxedShellTool):
    args_schema: Type[BaseModel] = extend_args_schema(src_tools_sandboxed_shell_tool.SandboxedShellInput)
    runner_image: str = settings.DECOMPAI_RUNNER_IMAGE

    def _run(
        self,
        commands: Union[str, List[str]],
        state: Annotated[State, InjectedState],
        run_manager: Optional[CallbackManagerForToolRun] = None,
    ) -> Optional[str]:
        # Extract required values from state.
        agent_workspace_path = get_agent_workspace_path(state)
        process_id = state.get("session_path")
        mounted_dirs = get_runner_mounts()
        mounted_dirs[agent_workspace_path] = agent_workspace_path
        workdir = agent_workspace_path
        return super()._run(commands, process_id, mounted_dirs, workdir, run_manager)
```

**Tool instantiation:** [src/tools/tools.py:231]()
```python
kali_stateful_shell = CustomSandboxedShellTool().as_tool()
```

**Process management:**
- One `DockerizedBashProcess` per session (keyed by `session_path`)
- Process persists across multiple tool calls
- Working directory is agent workspace
- Container has access to all pre-installed Kali tools

**Usage by agent:** General-purpose shell access for running system commands, binary tools, scripting, and orchestrating multi-step analysis.

For detailed documentation of `SandboxedShellTool` and `DockerizedBashProcess`, see [SandboxedShellTool](#5.3).

### run_python_script

Writes Python code to the workspace and executes it using the sandboxed shell. Provides automatic script naming with incremental numbering.

**Implementation:** [src/tools/tools.py:308-350]()

**Tool signature:**
```python
@tool
def run_python_script(
    script_content: str,
    state: Annotated[State, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId],
    script_name: Optional[str] = None
) -> str
```

**Script naming logic:** [src/tools/tools.py:326-334]()
```python
# Generate script name if not provided
if script_name is None:
    # Find the next available script number
    script_number = 1
    while os.path.exists(os.path.join(workspace_path, f"script_{script_number}.py")):
        script_number += 1
    script_name = f"script_{script_number}.py"
elif not script_name.endswith('.py'):
    script_name += '.py'
```

**Execution flow:**
1. Write `script_content` to file in workspace [src/tools/tools.py:337-343]()
2. Execute via `kali_stateful_shell.invoke({"commands": f"python {script_path}", "state": state})` [src/tools/tools.py:346-347]()
3. Return combined script info and output [src/tools/tools.py:348]()

**Usage by agent:** For custom analysis logic that's easier to express in Python than shell commands. Examples:
- Parsing binary formats
- Statistical analysis of code patterns  
- Implementing custom algorithms
- Batch processing of analysis results

**Sources:** [src/tools/tools.py:186-350]()

---

## File Management Tools

File management tools enable the agent to interact with the workspace filesystem. These tools are imported from LangChain and wrapped with state injection.

### Available File Tools

The following LangChain file management tools are available (via the `create_tool_function` factory):

| Tool | Purpose | LangChain Class |
|------|---------|----------------|
| `ReadFileTool` | Read file contents | `langchain_community.tools.file_management.read.ReadFileTool` |
| `WriteFileTool` | Write or create files | `langchain_community.tools.file_management.write.WriteFileTool` |
| `ListDirectoryTool` | List directory contents | `langchain_community.tools.file_management.list_dir.ListDirectoryTool` |

### Tool Factory Pattern

File tools are created using the `create_tool_function` factory which wraps LangChain tools with state injection:

```mermaid
graph TB
    LangChainClass["LangChain Tool Class<br/>e.g., WriteFileTool"] --> Factory["create_tool_function factory"]
    
    Factory --> Extract["Extract from class:<br/>- args_schema<br/>- name<br/>- description"]
    
    Extract --> DefineFunc["Define dynamic_tool function<br/>with InjectedState"]
    
    DefineFunc --> ExtendSchema["Extend args_schema<br/>Add state: InjectedState"]
    
    ExtendSchema --> ApplyDecorator["Apply @tool decorator"]
    
    ApplyDecorator --> GeneratedTool["Generated tool function<br/>with state parameter"]
    
    GeneratedTool --> Instantiate["Instantiate class with<br/>root_dir from state"]
    
    Instantiate --> CallRun["Call instance._run<br/>with tool parameters"]
    
    CallRun --> ReturnResult["Return result"]
```

**Factory implementation:** [src/tools/tools.py:38-72]()

**Key aspects:**
- Tools automatically receive `root_dir` pointing to agent workspace [src/tools/tools.py:58-59]()
- All file paths are relative to the workspace for security
- State is injected via LangGraph's `InjectedState` mechanism
- Original tool schemas are extended to include state parameter [src/tools/tools.py:66-67]()

### Workspace Isolation

All file operations are confined to the agent workspace directory:

**Workspace path construction:** [src/tools/tools.py:27-35]()
```python
def get_agent_workspace_path(state: State) -> str:
    """Ensure the workspace folder exists and return its path."""
    session_path = state.get("session_path")
    if not session_path:
        raise ValueError("Workspace path not set in state.")
    agent_workspace_path = os.path.join(
        session_path, settings.AGENT_WORKSPACE_NAME)
    os.makedirs(agent_workspace_path, exist_ok=True)
    return agent_workspace_path
```

**Directory structure:**
```
/tmp/decompai_analysis_sessions/<SHA256_HASH>/
├── binary_file                    # Original binary
├── agent_workspace/               # Workspace root (file tools operate here)
│   ├── binary_file               # Copy of binary for agent use
│   ├── script_1.py               # Scripts written by agent
│   ├── decompile_function.py     # Ghidra scripts
│   └── analysis_results.txt      # Output files
└── ghidra_project.gpr            # Ghidra project (outside workspace)
```

### Usage Patterns

**Writing analysis scripts:**
```python
# Agent workflow:
1. WriteFileTool(file_path="analyze_strings.py", text=script_content)
2. run_python_script(script_content=script_content, script_name="analyze_strings.py")
```

**Reading binary sections:**
```python
# Agent workflow:
1. disassemble_section(section_name=".text")
2. WriteFileTool(file_path="text_section.asm", text=disassembly_output)
3. ReadFileTool(file_path="text_section.asm")  # Read back for further analysis
```

**Ghidra script workflow:**
```python
# Agent workflow:
1. WriteFileTool(file_path="find_xrefs.py", text=ghidra_script)
2. run_ghidra_post_script(script_path="find_xrefs.py", script_args="target_function")
3. ReadFileTool(file_path="xrefs_output.txt")  # If script wrote output
```

**Sources:** [src/tools/tools.py:27-72](), [src/tools/tools.py:1-5]()

---

## Tool Implementation Architecture

### Tool Definition Pattern

DecompAI tools use LangChain's `@tool` decorator with LangGraph's state injection mechanism. This pattern enables tools to access session state while maintaining clean separation of concerns.

```mermaid
graph TB
    subgraph "Tool Definition"
        Decorator["@tool decorator"] --> Function["Tool function definition"]
        Function --> Signature["Function signature with:<br/>- Parameters for tool logic<br/>- state: InjectedState<br/>- tool_call_id: InjectedToolCallId"]
    end
    
    subgraph "Tool Invocation by Agent"
        LLM["LLM generates tool call"] --> StructuredOutput["Structured output with:<br/>- tool name<br/>- arguments"]
        StructuredOutput --> LangGraph["LangGraph ToolNode"]
    end
    
    subgraph "State Injection"
        LangGraph --> InjectState["Inject current state<br/>into state parameter"]
        InjectState --> InjectCallID["Inject tool_call_id<br/>for ToolMessage"]
    end
    
    subgraph "Tool Execution"
        InjectCallID --> ExecuteFunc["Execute tool function"]
        ExecuteFunc --> AccessState["Access state fields:<br/>- binary_path<br/>- session_path<br/>- model_context_length"]
        AccessState --> Logic["Execute tool logic"]
        Logic --> CreateMsg["Create ToolMessage<br/>with tool_call_id"]
    end
    
    subgraph "Return to Agent"
        CreateMsg --> AddToState["Add ToolMessage to<br/>state['messages']"]
        AddToState --> NextAgentTurn["Agent processes<br/>tool results"]
    end
```

**Sources:** [src/tools/tools.py:1-351]()

### Type Annotations for State Injection

Tools use `Annotated` types to specify which parameters are injected by LangGraph:

**State injection:** [src/tools/tools.py:54]()
```python
state: Annotated[Any, InjectedState]
```

**Tool call ID injection:** [src/tools/tools.py:78]()
```python
tool_call_id: Annotated[str, InjectedToolCallId]
```

These annotations signal to LangGraph that it should provide these values from the execution context rather than requiring them from the LLM's tool call arguments.

### ToolMessage Return Pattern

All tools return `ToolMessage` objects that link tool outputs back to the originating tool call:

**Standard return pattern:** [src/tools/tools.py:86]()
```python
return ToolMessage(content=json.dumps(tree, indent=2), tool_call_id=tool_call_id)
```

**ToolMessage structure:**
- `content`: String containing tool output
- `tool_call_id`: Links this message to the AIMessage that requested the tool call

This linking enables the LLM to understand which tool results correspond to which tool requests, especially important when multiple tools are called in parallel.

### Context Length Validation

Disassembly tools validate output size against model context limits to prevent token overflow:

**Validation logic:** [src/tools/tools.py:107-108]()
```python
if utils.count_tokens(assembly_code, state["model_name"]) > state["model_context_length"] // 2:
    raise ValueError("Disassembly too long for model context length.")
```

This uses `utils.count_tokens()` from [src/utils/llm_utils.py]() which leverages tiktoken for accurate token counting. The 50% threshold ensures room for conversation history, system prompts, and the agent's response.

For token management utilities, see [Token Management](#6.2).

### Tool Binding to LLM

Tools are bound to the LLM model in the agent initialization:

**Tool list construction:** The tools are imported and bound in [src/main.py]() (not shown in provided files, but referenced in architecture).

When tools are bound to an LLM:
1. Tool schemas are extracted (function name, parameters, descriptions)
2. Schemas are converted to format the LLM understands (OpenAI function calling format or equivalent)
3. LLM receives tool definitions in system context
4. LLM can generate structured tool calls in its responses
5. LangGraph's `ToolNode` intercepts AIMessages with tool calls and executes corresponding tools

**Sources:** [src/tools/tools.py:75-143](), [src/utils/llm_utils.py]()

---

## Tool Execution Flow

This diagram bridges natural language concepts to specific code entities involved in tool execution:

```mermaid
graph TB
    subgraph "User Interface - run.py"
        UserQuery["User query in Gradio"] --> ProcessRequest["process_request<br/>async generator"]
    end
    
    subgraph "Agent Execution - src/main.py"
        ProcessRequest --> AgentInvoke["agent.invoke<br/>LangGraph workflow"]
        AgentInvoke --> CallModel["call_model node<br/>Invokes LLM with tool schemas"]
    end
    
    subgraph "LLM Response"
        CallModel --> LLMReturns["LLM returns AIMessage<br/>with tool_calls list"]
    end
    
    subgraph "Tool Routing - LangGraph"
        LLMReturns --> ShouldContinue["should_continue_or_feedback<br/>Conditional edge"]
        ShouldContinue --> ToolNode["ToolNode<br/>tools=tool_list"]
    end
    
    subgraph "Tool Execution - src/tools/tools.py"
        ToolNode --> FindTool["Match tool_call.name<br/>to tool function"]
        FindTool --> InjectState["Inject current state<br/>from graph memory"]
        InjectState --> ExecuteTool["Execute tool function<br/>e.g., disassemble_function"]
    end
    
    subgraph "Docker Execution - src/utils/utils.py"
        ExecuteTool --> UtilsCall["Call utils function<br/>e.g., utils.disassemble_function"]
        UtilsCall --> RunCommand["run_command_in_docker<br/>Build docker run command"]
        RunCommand --> DockerRun["docker run --rm<br/>--name decompai-runner-UUID"]
    end
    
    subgraph "Runner Container"
        DockerRun --> ContainerStart["Start container:<br/>kalilinux/kali-rolling"]
        ContainerStart --> MountWorkspace["Mount workspace:<br/>agent_workspace/"]
        MountWorkspace --> ExecuteBinary["Execute tool binary:<br/>objdump, r2, analyzeHeadless"]
        ExecuteBinary --> CaptureOutput["Capture stdout/stderr"]
    end
    
    subgraph "Result Flow"
        CaptureOutput --> CommandResult["CommandResult object<br/>stdout, stderr, combined"]
        CommandResult --> ToolMessage["ToolMessage<br/>content + tool_call_id"]
        ToolMessage --> UpdateState["Append to state['messages']"]
        UpdateState --> NextIteration["Agent next iteration<br/>Processes tool results"]
    end
```

**Key code entities in the flow:**

| Component | File Location | Key Classes/Functions |
|-----------|---------------|----------------------|
| Request Processing | run.py | `process_request()` async generator |
| Agent Workflow | src/main.py | `call_model()`, `should_continue_or_feedback()` |
| Tool Definitions | src/tools/tools.py | `@tool` decorated functions |
| Docker Execution | src/utils/utils.py | `run_command_in_docker()`, `CommandResult` |
| Sandboxed Shell | src/tools/sandboxed_shell/ | `SandboxedShellTool`, `DockerizedBashProcess` |
| State Management | src/state.py | `State` TypedDict |

**Sources:** [src/tools/tools.py:1-351](), [src/utils/utils.py:48-80]()

---

## Summary

DecompAI provides a comprehensive toolkit for binary analysis through LLM-accessible tools organized into six categories:

1. **Disassembly Tools** - objdump-based disassembly with architecture detection
2. **Radare2 Tools** - Interactive and stateful r2 shell access with decompilation plugins
3. **Memory Tools** - Raw memory and string extraction via r2
4. **Ghidra Tools** - High-quality decompilation and custom script execution
5. **Execution Tools** - Sandboxed shell and Python script execution
6. **File Management Tools** - Workspace file operations

All tools execute in isolated Docker containers for security and use state injection for session context. Tool outputs are linked to tool calls via `ToolMessage` objects, enabling the LLM to maintain coherent multi-turn analysis conversations.

For information about how tools are invoked by the agent, see [LangGraph Agent System](#3.1). For details on the Docker execution environment, see [Sandboxed Execution](#5).

---

