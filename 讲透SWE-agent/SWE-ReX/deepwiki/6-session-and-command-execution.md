<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-agent/SWE-ReX · page 6 Session and Command Execution · fetched 2026-12-02 -->

# Session and Command Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/exceptions.py](src/swerex/exceptions.py)
- [src/swerex/runtime/local.py](src/swerex/runtime/local.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_runtime.py](tests/test_runtime.py)

</details>



This document describes how SWE-ReX executes commands and manages shell sessions. It covers the session lifecycle, command execution flow, parsing and validation, and the different execution modes available. For details on specific aspects, see [Bash Session Management](#6.1), [Command Parsing and Validation](#6.2), [Interactive Command Handling](#6.3), and [Exit Code Handling](#6.4).

## Purpose and Scope

This page explains the core execution mechanisms in SWE-ReX, focusing on how `LocalRuntime` manages `BashSession` instances and executes commands. The execution system handles both persistent shell sessions (via `BashSession` and `pexpect`) and one-off commands (via `subprocess`). This document provides an overview of the architecture and execution flow, while child pages cover implementation details.

Sources: [src/swerex/runtime/local.py:1-477]()

## Session Architecture

SWE-ReX provides two execution mechanisms through `LocalRuntime`:

| Mechanism | Implementation | Use Case | Persistence |
|-----------|---------------|----------|-------------|
| **Shell Sessions** | `BashSession` + `pexpect.spawn` | Interactive workflows, stateful commands | Persistent until explicitly closed |
| **Direct Execution** | `subprocess.run` | One-off commands, scripts | No state preservation |

The `LocalRuntime` class maintains a dictionary of active sessions and delegates to the appropriate execution mechanism:

```python
class LocalRuntime(AbstractRuntime):
    def __init__(self, *, logger: logging.Logger | None = None, **kwargs: Any):
        self._sessions: dict[str, Session] = {}
```

Sources: [src/swerex/runtime/local.py:364-376]()

### Session Management

```mermaid
graph TB
    subgraph LocalRuntime["LocalRuntime"]
        Sessions["_sessions: dict[str, Session]"]
        CreateSession["create_session()"]
        RunInSession["run_in_session()"]
        CloseSession["close_session()"]
    end
    
    subgraph SessionInstances["Session Instances"]
        Session1["BashSession('default')"]
        Session2["BashSession('ipython')"]
        Session3["BashSession('gdb')"]
    end
    
    subgraph Shells["pexpect Shells"]
        Shell1["pexpect.spawn('/usr/bin/env bash')"]
        Shell2["pexpect.spawn('/usr/bin/env bash')"]
        Shell3["pexpect.spawn('/usr/bin/env bash')"]
    end
    
    Sessions --> Session1
    Sessions --> Session2
    Sessions --> Session3
    
    Session1 --> Shell1
    Session2 --> Shell2
    Session3 --> Shell3
    
    CreateSession --> Sessions
    RunInSession --> Sessions
    CloseSession --> Sessions
```

**Session Isolation**: Each `BashSession` instance spawns an independent bash shell with its own environment, variables, and working directory. Sessions are identified by unique names (default: `"default"`).

Sources: [src/swerex/runtime/local.py:364-416](), [tests/test_execution.py:196-219]()

## Command Execution Flow

The following sequence diagram illustrates the complete flow from command submission to observation return:

```mermaid
sequenceDiagram
    participant Client as "AI Agent/Client"
    participant Runtime as "LocalRuntime"
    participant Session as "BashSession"
    participant Validator as "_check_bash_command()"
    participant Parser as "_split_bash_command()"
    participant Shell as "pexpect.spawn"
    
    Note over Client,Shell: Session Creation Phase
    Client->>Runtime: create_session(CreateBashSessionRequest)
    Runtime->>Session: Create BashSession instance
    Runtime->>Session: start()
    Session->>Shell: spawn("/usr/bin/env bash")
    Session->>Shell: Set PS1='SHELLPS1PREFIX'
    Session->>Shell: Source startup files (optional)
    Shell-->>Session: CreateBashSessionResponse
    Session-->>Runtime: Output from startup
    Runtime-->>Client: Session created
    
    Note over Client,Shell: Command Execution Phase
    Client->>Runtime: run_in_session(BashAction)
    Runtime->>Session: run(action)
    Session->>Validator: Check syntax
    Validator-->>Session: Valid / BashIncorrectSyntaxError
    Session->>Parser: Split into individual commands
    Parser-->>Session: List of commands
    Session->>Shell: sendline(joined_commands)
    Session->>Shell: expect(PS1 or expect_string)
    Shell-->>Session: Output (shell.before)
    Session->>Session: _strip_control_chars()
    Session->>Shell: Echo $? for exit code
    Shell-->>Session: Exit code
    Session-->>Runtime: BashObservation
    Runtime-->>Client: Observation(output, exit_code)
    
    Note over Client,Shell: Session Cleanup Phase
    Client->>Runtime: close_session(CloseSessionRequest)
    Runtime->>Session: close()
    Session->>Shell: close()
    Shell-->>Session: Shell terminated
    Session-->>Runtime: CloseBashSessionResponse
    Runtime->>Runtime: Delete from _sessions dict
    Runtime-->>Client: Session closed
```

Sources: [src/swerex/runtime/local.py:217-350](), [src/swerex/runtime/local.py:389-416]()

## Execution Modes

`BashSession` supports three distinct execution modes, determined by the `BashAction` properties:

### Normal Command Mode

Default mode for standard bash commands. Commands are validated, parsed, executed, and exit codes are retrieved.

```python
action = BashAction(command="ls -la", check="raise")
observation = await runtime.run_in_session(action)
# observation.exit_code is populated
```

**Flow**: `run()` → `_run_normal()` → syntax check → split commands → execute → retrieve exit code

Sources: [src/swerex/runtime/local.py:273-350]()

### Interactive Command Mode

For commands that don't return to the bash prompt immediately (e.g., `python`, `gdb`, `ipython`). Set `is_interactive_command=True` and provide expected prompts.

```python
action = BashAction(
    command="python",
    is_interactive_command=True,
    expect=[">>> "]
)
observation = await runtime.run_in_session(action)
# Shell is now in Python REPL
```

**Flow**: `run()` → `_run_interactive()` → execute → expect custom prompt (no exit code retrieval)

Sources: [src/swerex/runtime/local.py:244-271](), [tests/test_execution.py:146-152]()

### Interactive Quit Mode

For exiting interactive sessions. Set `is_interactive_quit=True` to restore normal bash operation.

```python
action = BashAction(
    command="quit()",
    is_interactive_quit=True
)
observation = await runtime.run_in_session(action)
# Back to normal bash prompt
```

**Flow**: Executes command → disables echo → resets terminal state → returns to PS1

Sources: [src/swerex/runtime/local.py:258-271]()

### Interrupt Mode

For interrupting long-running or hung commands. Uses `BashInterruptAction` instead of `BashAction`.

```python
action = BashInterruptAction(n_retry=3, timeout=2.0)
observation = await runtime.run_in_session(action)
# Command interrupted via Ctrl+C
```

**Flow**: Sends SIGINT → expects prompt or custom string → falls back to Ctrl+Z + kill if needed

Sources: [src/swerex/runtime/local.py:185-216](), [tests/test_execution.py:358-376]()

## Command Lifecycle

The following diagram maps the command lifecycle to specific code functions:

```mermaid
graph TB
    Start["BashAction received"]
    
    Start --> CheckInit{"Shell initialized?"}
    CheckInit -->|No| Error1["Raise SessionNotInitializedError"]
    CheckInit -->|Yes| CheckMode{"Execution mode?"}
    
    CheckMode -->|Interrupt| Interrupt["interrupt()"]
    CheckMode -->|Interactive| Interactive["_run_interactive()"]
    CheckMode -->|Normal| Normal["_run_normal()"]
    
    subgraph NormalFlow["Normal Execution Flow"]
        Normal --> Validate["_check_bash_command()"]
        Validate -->|Invalid| Error2["Raise BashIncorrectSyntaxError"]
        Validate -->|Valid| Split["_split_bash_command()"]
        Split --> Join["Join with ';'"]
        Join --> Send1["shell.sendline()"]
        Send1 --> Expect1["shell.expect(PS1)"]
        Expect1 -->|Timeout| Error3["Raise CommandTimeoutError"]
        Expect1 -->|Success| GetExitCode{"action.check?"}
        GetExitCode -->|ignore| Return1["Return BashObservation"]
        GetExitCode -->|raise/silent| ExitCode["Echo $? and parse"]
        ExitCode --> CheckCode{"exit_code != 0?"}
        CheckCode -->|Yes + raise| Error4["Raise NonZeroExitCodeError"]
        CheckCode -->|No or silent| Return2["Return BashObservation"]
    end
    
    subgraph InteractiveFlow["Interactive Execution Flow"]
        Interactive --> Send2["shell.sendline()"]
        Send2 --> Expect2["shell.expect(custom_prompt)"]
        Expect2 -->|Timeout| Error5["Raise CommandTimeoutError"]
        Expect2 -->|Success| CheckQuit{"is_interactive_quit?"}
        CheckQuit -->|Yes| ResetState["Reset terminal echo"]
        CheckQuit -->|No| Return3["Return BashObservation"]
        ResetState --> Return3
    end
    
    subgraph InterruptFlow["Interrupt Execution Flow"]
        Interrupt --> SendIntr["shell.sendintr()"]
        SendIntr --> ExpectIntr["shell.expect()"]
        ExpectIntr -->|Success| Return4["Return BashObservation"]
        ExpectIntr -->|Retry exhausted| Fallback["Ctrl+Z + kill -9"]
        Fallback --> Return4
    end
    
    style Start fill:#e1f5ff
    style Error1 fill:#ffcccc
    style Error2 fill:#ffcccc
    style Error3 fill:#ffcccc
    style Error4 fill:#ffcccc
    style Error5 fill:#ffcccc
```

Sources: [src/swerex/runtime/local.py:217-350]()

## Command Parsing and Validation

Before execution, commands undergo two processing steps:

### Syntax Validation

The `_check_bash_command()` function validates bash syntax using bash's `-n` flag:

```python
def _check_bash_command(command: str) -> None:
    """Check if a bash command is valid. Raises BashIncorrectSyntaxError if it's not."""
    _unique_string = "SOUNIQUEEOF"
    cmd = f"/usr/bin/env bash -n << '{_unique_string}'\n{command}\n{_unique_string}"
    result = subprocess.run(cmd, shell=True, capture_output=True)
    if result.returncode == 0:
        return
    # Raise BashIncorrectSyntaxError with stdout/stderr
```

This prevents execution of syntactically invalid commands and provides clear error messages.

Sources: [src/swerex/runtime/local.py:100-114](), [tests/test_runtime.py:67-79]()

### Command Splitting

The `_split_bash_command()` function uses `bashlex` to parse commands and split them correctly:

```python
def _split_bash_command(inpt: str) -> list[str]:
    """Split a bash command with linebreaks, escaped newlines, and heredocs."""
    parsed = bashlex.parse(inpt)
    cmd_strings = []
    for cmd in parsed:
        start, end = find_range(cmd)
        cmd_strings.append(inpt[start:end])
    return cmd_strings
```

This handles:
- Line breaks: `"cmd1\ncmd2"` → `["cmd1", "cmd2"]`
- Escaped newlines: `"cmd1\\\n asdf"` → `["cmd1\\\n asdf"]` (single command)
- Heredocs: `"cmd1<<EOF\na\nEOF"` → `["cmd1<<EOF\na\nEOF"]` (single command)

The split commands are joined with `; ` before execution to avoid multiple PS1 prompts.

Sources: [src/swerex/runtime/local.py:58-92](), [tests/test_runtime.py:7-65]()

### Fallback Handling

When `bashlex` fails (due to bugs or edge cases), a fallback mechanism adds a unique terminator string:

```python
try:
    individual_commands = _split_bash_command(action.command)
except Exception as e:
    self.logger.error("Bashlex fail: %s", e)
    action.command += f"\n TMPEXITCODE=$? ; sleep 0.1; echo -n '{self._UNIQUE_STRING}' ; (exit $TMPEXITCODE)"
    fallback_terminator = True
```

The shell then expects `_UNIQUE_STRING` instead of PS1 to determine command completion.

Sources: [src/swerex/runtime/local.py:295-309]()

## Direct Command Execution

For commands that don't require persistent state, `LocalRuntime.execute()` provides direct execution via `subprocess.run`:

```python
async def execute(self, command: Command) -> CommandResponse:
    """Executes a command (independent of any shell session)."""
    result = subprocess.run(
        command.command,
        shell=command.shell,
        timeout=command.timeout,
        env=command.env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT if command.merge_output_streams else subprocess.PIPE,
        cwd=command.cwd,
    )
    return CommandResponse(
        stdout=result.stdout.decode(errors="backslashreplace"),
        stderr=result.stderr.decode(errors="backslashreplace") if result.stderr is not None else "",
        exit_code=result.returncode,
    )
```

**Key Differences from Sessions**:
- No state preservation between commands
- No PS1 handling or interactive support
- Simpler exit code retrieval
- Suitable for standalone scripts and utilities

Sources: [src/swerex/runtime/local.py:418-451](), [tests/test_execution.py:47-73]()

## Session Isolation and Concurrency

Multiple sessions operate independently within the same `LocalRuntime`:

```mermaid
graph LR
    subgraph Runtime["LocalRuntime Instance"]
        Sessions["_sessions dict"]
    end
    
    subgraph Session1["BashSession 'shell1'"]
        Var1["Environment: x=42"]
        Shell1["pexpect.spawn"]
    end
    
    subgraph Session2["BashSession 'shell2'"]
        Var2["Environment: y=24"]
        Shell2["pexpect.spawn"]
    end
    
    Sessions --> Session1
    Sessions --> Session2
    
    Session1 -.Independent.-> Session2
```

Each session has:
- **Isolated environment**: Variables set in one session don't affect others
- **Independent working directory**: `cd` in one session doesn't change others
- **Separate process tree**: Background jobs are session-specific

Sources: [src/swerex/runtime/local.py:374-383](), [tests/test_execution.py:196-219]()

## Output Processing

All command output undergoes control character stripping via `_strip_control_chars()`:

```python
def _strip_control_chars(s: str) -> str:
    """Remove ANSI escape codes and normalize line endings."""
    ansi_escape = re.compile(r"\x1B[@-_][0-?]*[ -/]*[@-~]")
    return ansi_escape.sub("", s).replace("\r\n", "\n")
```

This removes:
- ANSI color codes and escape sequences
- Carriage returns (converts `\r\n` to `\n`)
- Cursor movement commands

The cleaned output ensures consistent parsing regardless of terminal capabilities.

Sources: [src/swerex/runtime/local.py:95-97]()

## Exception Handling

The execution system raises specific exceptions for different error conditions:

| Exception | Trigger | Location |
|-----------|---------|----------|
| `SessionNotInitializedError` | Running command before `start()` | [src/swerex/runtime/local.py:229-231]() |
| `BashIncorrectSyntaxError` | Invalid bash syntax | [src/swerex/runtime/local.py:100-114]() |
| `CommandTimeoutError` | Command exceeds timeout | [src/swerex/runtime/local.py:254-256]() |
| `NonZeroExitCodeError` | Non-zero exit with `check="raise"` | [src/swerex/runtime/local.py:237-241]() |
| `NoExitCodeError` | Cannot retrieve exit code | [src/swerex/runtime/local.py:329-335]() |
| `SessionExistsError` | Creating duplicate session | [src/swerex/runtime/local.py:391-393]() |
| `SessionDoesNotExistError` | Operating on non-existent session | [src/swerex/runtime/local.py:404-406]() |

For details on exception propagation in distributed setups, see [Remote Exception Transfer](#7.2).

Sources: [src/swerex/exceptions.py:1-53](), [src/swerex/runtime/local.py:217-350]()

## PS1 Prompt Management

`BashSession` uses a custom PS1 prompt (`"SHELLPS1PREFIX"`) to reliably detect command completion:

```python
async def start(self) -> CreateBashSessionResponse:
    """Spawn the session, source any startupfiles and set the PS1."""
    self._shell = pexpect.spawn(
        "/usr/bin/env bash",
        encoding="utf-8",
        codec_errors="backslashreplace",
        echo=False,
        env=dict(os.environ.copy(), **{"PS1": self._ps1, "PS2": "", "PS0": ""}),
    )
    # Source startup files and reset PS1
    cmds += self._get_reset_commands()
```

The custom PS1 enables:
- **Reliable command completion detection**: `shell.expect(self._ps1)` waits for the prompt
- **Clean output parsing**: The predictable prompt is easily stripped from output
- **Multi-line command support**: PS2 is set to empty string to avoid confusion

Sources: [src/swerex/runtime/local.py:137-174](), [src/swerex/runtime/local.py:148-154]()

---

