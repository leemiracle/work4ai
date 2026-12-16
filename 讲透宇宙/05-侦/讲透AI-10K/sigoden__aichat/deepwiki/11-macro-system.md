<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 11 Macro System · fetched 2026-11-19 -->

# Macro System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/config/mod.rs](src/config/mod.rs)

</details>



The Macro System automates repetitive REPL command sequences through YAML-defined scripts with variable substitution. Macros execute in isolated `Config` contexts, preventing side effects on active session, role, RAG, or agent state.

Macros execute REPL commands documented in [Interactive REPL Mode](#5.2). For automation with tool access and document integration, see [AI Agents](#8).

---

## Overview and Storage

Macros are YAML files containing a sequence of REPL commands (`steps`) and optional variable definitions. Each macro executes in a cloned `Config` instance with cleared role/session/RAG/agent state.

**Macro Storage and Execution Pipeline**

```mermaid
graph TB
    subgraph Storage["File System Storage"]
        MacrosDir["Config::macros_dir()<br/>~/.config/aichat/macros/<br/>MACROS_DIR_NAME='macros'"]
        File1["translate.yaml"]
        File2["review.yaml"]
        MacrosDir --> File1
        MacrosDir --> File2
    end
    
    subgraph InMemory["In-Memory Representation"]
        MacroStruct["Macro struct"]
        Variables["variables: Vec&lt;MacroVariable&gt;"]
        Steps["steps: Vec&lt;String&gt;"]
        MacroStruct --> Variables
        MacroStruct --> Steps
    end
    
    subgraph Loading["Load & Parse"]
        LoadFunc["Config::load_macro(name)"]
        ReadYAML["read_to_string()"]
        Deserialize["serde_yaml::from_str()"]
        LoadFunc --> ReadYAML
        ReadYAML --> Deserialize
    end
    
    subgraph Execution["Execution"]
        Execute["macro_execute(config, name, args)"]
        Resolve["Macro::resolve_variables()"]
        Interpolate["Macro::interpolate_command()"]
        RunCmd["run_repl_command()"]
        Execute --> Resolve
        Resolve --> Interpolate
        Interpolate --> RunCmd
    end
    
    File1 --> LoadFunc
    Deserialize --> MacroStruct
    MacroStruct --> Execute
```

**Directory Location**

The macro directory path is determined by `Config::macros_dir()` at [src/config/mod.rs:322-327]():

- **Default**: `~/.config/aichat/macros/`
- **Environment Override**: `AICHAT_MACROS_DIR` environment variable
- **File Naming**: Each macro is stored as `<name>.yaml`

The directory name constant `MACROS_DIR_NAME` is defined at [src/config/mod.rs:54]().

Sources: [src/config/mod.rs:54](), [src/config/mod.rs:322-331](), [src/config/mod.rs:1581-1587](), [src/config/mod.rs:2460-2495]()

---

## Macro Structure

A macro consists of two main components defined in the `Macro` struct: variables (optional) and steps (required).

### Macro Struct Definition

```mermaid
classDiagram
    class Macro {
        +Vec~MacroVariable~ variables
        +Vec~String~ steps
        +resolve_variables(args) Result~IndexMap~
        +usage(name) String
        +interpolate_command(cmd, vars) String
    }
    
    class MacroVariable {
        +String name
        +bool rest
        +Option~String~ default
    }
    
    Macro "1" --> "*" MacroVariable : contains
```

The `Macro` struct is defined at [src/config/mod.rs:2497-2502]():

```rust
pub struct Macro {
    pub variables: Vec<MacroVariable>,  // default: []
    pub steps: Vec<String>,             // required
}
```

The `MacroVariable` struct at [src/config/mod.rs:2552-2558]():

```rust
pub struct MacroVariable {
    pub name: String,           // required
    pub rest: bool,             // default: false
    pub default: Option<String>, // optional
}
```

### YAML Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `variables` | Array | No | List of variable definitions with names, defaults, and rest flags |
| `steps` | Array | Yes | List of REPL commands to execute sequentially |

**Example Macro File:**

```yaml
variables:
  - name: target_lang
    default: "English"
  - name: text
    rest: true

steps:
  - ".prompt Translate the following text to {{target_lang}}"
  - "{{text}}"
```

Sources: [src/config/mod.rs:2497-2550]()

---

## Variable System

Variables enable macro parameterization through positional argument substitution. The `MacroVariable` struct at [src/config/mod.rs:2552-2558]() defines three fields: `name`, `default`, and `rest`.

### Variable Types: Required, Optional, and Rest Parameters

```mermaid
graph TD
    subgraph "MacroVariable Definition"
        VarName["name: String<br/>(identifier)"]
        VarDefault["default: Option&lt;String&gt;<br/>(makes variable optional)"]
        VarRest["rest: bool<br/>(last var consumes remaining)"]
    end
    
    subgraph "Variable Types"
        Required["Required Variable<br/>default = None"]
        Optional["Optional Variable<br/>default = Some(value)"]
        RestVar["Rest Variable<br/>rest = true<br/>(last position only)"]
    end
    
    subgraph "Argument Resolution"
        Args["User Args: ['French', 'Hello world']"]
        ResolveVars["Macro::resolve_variables()<br/>(line 2505)"]
        IndexMap["IndexMap&lt;String, String&gt;<br/>Resolved values"]
    end
    
    subgraph "Command Interpolation"
        Template["'Translate to {{target_lang}}: {{text}}'"]
        Interpolate["Macro::interpolate_command()<br/>(line 2543)"]
        Final["'Translate to French: Hello world'"]
    end
    
    VarName --> Required
    VarName --> Optional
    VarName --> RestVar
    VarDefault --> Optional
    VarRest --> RestVar
    
    Required --> ResolveVars
    Optional --> ResolveVars
    RestVar --> ResolveVars
    Args --> ResolveVars
    ResolveVars --> IndexMap
    
    IndexMap --> Interpolate
    Template --> Interpolate
    Interpolate --> Final
```

### Variable Resolution Algorithm

The `Macro::resolve_variables()` method at [src/config/mod.rs:2505-2524]() implements this algorithm:

```mermaid
flowchart TD
    Start["resolve_variables(args: &[String])"]
    Init["output = IndexMap::new()"]
    Loop["for (i, variable) in variables.iter().enumerate()"]
    
    CheckRest{"variable.rest &&<br/>i == last index?"}
    GetRest["value = args[i..].join(' ')"]
    GetPos["value = args[i]"]
    
    CheckDefault{"value found?"}
    UseDefault["value = variable.default"]
    
    CheckNone{"value is None?"}
    Error["bail!('Missing value for variable')"]
    Insert["output.insert(name, value)"]
    
    Return["Ok(output)"]
    
    Start --> Init
    Init --> Loop
    Loop --> CheckRest
    CheckRest -->|Yes| GetRest
    CheckRest -->|No| GetPos
    GetRest --> CheckDefault
    GetPos --> CheckDefault
    CheckDefault -->|No| UseDefault
    CheckDefault -->|Yes| CheckNone
    UseDefault --> CheckNone
    CheckNone -->|Yes| Error
    CheckNone -->|No| Insert
    Insert --> Loop
    Loop --> Return
```

**Resolution Precedence:**

1. **Positional Matching**: Argument at index `i` matches variable at index `i`
2. **Rest Collection**: Last variable with `rest = true` consumes `args[i..]` joined by `" "`
3. **Default Fallback**: Uses `variable.default` if no argument at position
4. **Error on Missing**: Variables with no default and no argument return `Err`

**Variable Type Determination:**

| `default` | `rest` | Type | Behavior |
|-----------|--------|------|----------|
| `None` | `false` | Required | Must receive argument or error |
| `Some(v)` | `false` | Optional | Uses `v` if no argument provided |
| `None` | `true` | Required Rest | Must receive at least one argument, consumes all remaining |
| `Some(v)` | `true` | Optional Rest | Uses `v` if no arguments, otherwise consumes all remaining |

### Command Interpolation

The `Macro::interpolate_command()` method at [src/config/mod.rs:2543-2549]() performs string replacement:

```rust
pub fn interpolate_command(command: &str, variables: &IndexMap<String, String>) -> String {
    let mut output = command.to_string();
    for (key, value) in variables {
        output = output.replace(&format!("{{{{{key}}}}}"), value);
    }
    output
}
```

- **Pattern**: `{{variable_name}}` in step strings
- **Replacement**: Resolved variable value from `resolve_variables()` output
- **Multiple Occurrences**: All instances of `{{key}}` in a step are replaced

Sources: [src/config/mod.rs:2505-2549]()

---

## Macro Execution Flow

The `macro_execute()` function at [src/config/mod.rs:2460-2495]() executes macros in an isolated configuration context to prevent state pollution.

**Macro Execution Sequence**

```mermaid
sequenceDiagram
    participant REPL as "REPL<br/>handle_command()"
    participant Split as "split_args_text()"
    participant Load as "Config::load_macro()"
    participant Exec as "macro_execute()"
    participant Clone as "config.read().clone()"
    participant Resolve as "macro.resolve_variables()"
    participant Interp as "Macro::interpolate_command()"
    participant Run as "run_repl_command()"
    
    REPL->>Split: ".macro translate French Hello"
    Split-->>REPL: name="translate"<br/>args=["French", "Hello"]
    
    REPL->>Load: load_macro("translate")
    Load-->>REPL: Macro { variables, steps }
    
    REPL->>Exec: macro_execute(config, name, args)
    
    Exec->>Clone: Clone GlobalConfig
    Clone-->>Exec: config: Config
    
    Exec->>Exec: role = config.extract_role()<br/>config.temperature = role.temperature()<br/>config.model = role.model()
    Exec->>Exec: config.role = None<br/>config.session = None<br/>config.rag = None<br/>config.agent = None
    Exec->>Exec: config.macro_flag = true
    Exec->>Exec: config = Arc::new(RwLock::new(config))
    
    Exec->>Resolve: resolve_variables(args)
    Resolve-->>Exec: variables: IndexMap<String, String>
    
    loop For each step in macro.steps
        Exec->>Interp: interpolate_command(step, variables)
        Interp-->>Exec: command: String
        Exec->>Exec: println!(">> {command}")
        Exec->>Run: run_repl_command(config, abort_signal, command)
        alt Err(e)
            Run-->>Exec: Error
            Exec-->>REPL: Propagate error
        else Ok(())
            Run-->>Exec: Continue
        end
    end
    
    Exec-->>REPL: Ok(())
```

### Isolated Execution Context

The `macro_execute()` function at [src/config/mod.rs:2460-2495]() creates isolation through these steps:

**Context Isolation Steps:**

```mermaid
flowchart LR
    Original["GlobalConfig<br/>(active state)"]
    Clone["config.read().clone()<br/>(line 2476)"]
    Extract["role = extract_role()<br/>(line 2475)"]
    Preserve["Preserve LLM params:<br/>temperature, top_p,<br/>use_tools, model<br/>(lines 2477-2481)"]
    Clear["Clear contexts:<br/>role = None<br/>session = None<br/>rag = None<br/>agent = None<br/>(lines 2482-2485)"]
    Flag["macro_flag = true<br/>(line 2488)"]
    Wrap["Arc::new(RwLock::new())<br/>(line 2487)"]
    Isolated["Isolated Config<br/>(macro execution)"]
    
    Original --> Clone
    Clone --> Extract
    Extract --> Preserve
    Preserve --> Clear
    Clear --> Flag
    Flag --> Wrap
    Wrap --> Isolated
```

**Implementation Details:**

1. **Config Cloning** [src/config/mod.rs:2476](): 
   - `config.read().clone()` creates independent `Config` instance
   - Original `GlobalConfig` remains unmodified

2. **Parameter Extraction** [src/config/mod.rs:2475-2481]():
   - Extracts current role via `extract_role()` 
   - Preserves: `temperature`, `top_p`, `use_tools`, `model`
   - Ensures LLM settings persist in macro context

3. **State Clearing** [src/config/mod.rs:2482-2485]():
   - Sets `role`, `session`, `rag`, `agent` to `None`
   - Prevents macro steps from accessing parent contexts
   - Ensures clean execution environment

4. **Macro Flag** [src/config/mod.rs:2488]():
   - Sets `config.macro_flag = true`
   - Disables interactive prompts during execution
   - Prevents nested macro creation

5. **Context Wrapping** [src/config/mod.rs:2487]():
   - Wraps in `Arc<RwLock<Config>>`
   - Creates new `GlobalConfig` for macro scope

### Macro Flag Effects

The `macro_flag` field at [src/config/mod.rs:152]() affects behavior in multiple locations:

| Location | Effect |
|----------|--------|
| [src/config/mod.rs:950-951]() | Prevents `.role` creation prompts |
| [src/config/mod.rs:1596]() | Prevents `.macro` creation prompts |
| [src/config/mod.rs:1502-1506]() | Disables automatic agent session initialization |
| [src/config/mod.rs:1613-1614]() | Skips prelude application |

This ensures macros execute non-interactively without side effects on the parent configuration.

Sources: [src/config/mod.rs:152](), [src/config/mod.rs:950-951](), [src/config/mod.rs:1502-1506](), [src/config/mod.rs:1596](), [src/config/mod.rs:1613-1614](), [src/config/mod.rs:2460-2495]()

---

## REPL Integration

Macros are invoked through the `.macro` command in REPL mode.

### Command Syntax

```
.macro <name> [arguments...]
```

**Examples:**

```
.macro translate                    # Execute with defaults
.macro translate French             # Override first variable
.macro translate Spanish Hello world  # Multiple arguments
```

### Command Handler Implementation

The `.macro` command handler at [src/repl/mod.rs:582-591]():

```rust
"macro" => {
    let Some((name, args)) = split_first_arg(args) else {
        // Print usage message
        ...
    };
    if Config::has_macro(name) {
        macro_execute(config, name, Some(args), abort_signal).await?
    } else if args.is_empty() {
        config.write().new_macro(name)?
    } else {
        macro_execute(config, name, Some(args), abort_signal).await?
    }
}
```

**Command Flow:**

```mermaid
flowchart TD
    Input["'.macro <name> [args...]'"]
    Parse["split_first_arg(args)"]
    ParseFail{"Parse result?"}
    Usage["Print usage and return"]
    
    CheckExists["Config::has_macro(name)"]
    Exists{"Macro exists?"}
    
    CheckArgs{"args.is_empty()?"}
    NewMacro["config.write().new_macro(name)"]
    Execute["macro_execute(config, name, args)"]
    
    Input --> Parse
    Parse --> ParseFail
    ParseFail -->|None| Usage
    ParseFail -->|Some| CheckExists
    CheckExists --> Exists
    Exists -->|Yes| Execute
    Exists -->|No| CheckArgs
    CheckArgs -->|Yes| NewMacro
    CheckArgs -->|No| Execute
```

**Creation Flow**: When a macro doesn't exist and no arguments provided, `new_macro()` at [src/config/mod.rs:1594-1610]() prompts for confirmation (if `macro_flag` is false) and opens the editor.

Sources: [src/repl/mod.rs:163](), [src/repl/mod.rs:582-591]()

---

## Macro Management Commands

### Listing Macros

Function: `Config::list_macros()` at [src/config/mod.rs:1577-1579]()

```rust
pub fn list_macros() -> Vec<String> {
    list_file_names(Self::macros_dir(), ".yaml")
}
```

Returns all `*.yaml` file names (without extension) from `macros_dir()`.

**Tab Completion**: At [src/config/mod.rs:1768](), the REPL completer uses `list_macros()` for `.macro` command:

```rust
".macro" => map_completion_values(Self::list_macros()),
```

### Loading Macros

Function: `Config::load_macro()` at [src/config/mod.rs:1581-1587]()

```rust
pub fn load_macro(name: &str) -> Result<Macro> {
    let path = Self::macro_file(name);  // macros_dir()/<name>.yaml
    let err = || format!("Failed to load macro '{name}' at '{}'", path.display());
    let content = read_to_string(&path).with_context(err)?;
    let value: Macro = serde_yaml::from_str(&content).with_context(err)?;
    Ok(value)
}
```

**Error Handling**: Returns `Result` with context about file path on failure.

### Checking Existence

Function: `Config::has_macro()` at [src/config/mod.rs:1589-1592]()

```rust
pub fn has_macro(name: &str) -> bool {
    let names = Self::list_macros();
    names.contains(&name.to_string())
}
```

Used by REPL handler at [src/repl/mod.rs:586]() to determine whether to execute or create a macro.

### Creating Macros

Function: `Config::new_macro()` at [src/config/mod.rs:1594-1610]()

```rust
pub fn new_macro(&mut self, name: &str) -> Result<()> {
    if self.macro_flag {
        bail!("No macro");  // Prevent nested creation
    }
    let ans = Confirm::new("Create a new macro?")
        .with_default(true)
        .prompt()?;
    if ans {
        let macro_path = Self::macro_file(name);
        ensure_parent_exists(&macro_path)?;
        let editor = self.editor()?;
        edit_file(&editor, &macro_path)?;
    } else {
        bail!("No macro");
    }
    Ok(())
}
```

**Behavior:**
- **Guard Check**: Bails if `macro_flag` is true (prevents creation during macro execution)
- **Confirmation**: Prompts user for confirmation
- **Editor Launch**: Opens macro file in configured editor
- **Error Handling**: Returns `Err` if user declines

### Deleting Macros

Command: `.delete macro`

Invokes `Config::delete()` at [src/config/mod.rs:697-764]() with `kind = "macro"`:

```rust
let (dir, file_ext) = match kind {
    ...
    "macro" => (Self::macros_dir(), Some(".yaml")),
    ...
};
```

**Deletion Flow:**
1. Lists all `*.yaml` files in `macros_dir()`
2. Presents multi-select interface (via `MultiSelect::new()`)
3. Validates at least one selection
4. Removes selected files with `remove_file()`
5. Prints confirmation message

Sources: [src/config/mod.rs:697-764](), [src/config/mod.rs:1577-1610](), [src/repl/mod.rs:582-591]()

---

## Usage Patterns and Examples

### Basic Translation Macro

**File: `~/.config/aichat/macros/translate.yaml`**

```yaml
variables:
  - name: target_lang
    default: "English"
  - name: text
    rest: true

steps:
  - ".prompt You are a translator. Translate to {{target_lang}}."
  - "{{text}}"
```

**Usage:**

```
.macro translate Spanish Hello, how are you?
.macro translate          # Uses default English
```

### Code Review Macro

**File: `~/.config/aichat/macros/review.yaml`**

```yaml
variables:
  - name: file
  - name: focus
    default: "general code quality"

steps:
  - ".role code-reviewer"
  - ".file {{file}} -- Review this code focusing on {{focus}}"
  - ".exit role"
```

**Usage:**

```
.macro review src/main.rs
.macro review src/main.rs security issues
```

### Session-Based Workflow

**File: `~/.config/aichat/macros/debug-session.yaml`**

```yaml
variables:
  - name: session_name
    default: "debug"
  - name: initial_question
    rest: true

steps:
  - ".session {{session_name}}"
  - ".role debugger"
  - "{{initial_question}}"
```

**Usage:**

```
.macro debug-session temp Why is my code crashing?
```

Sources: Inferred from [src/config/mod.rs:2497-2550]() and [src/repl/mod.rs:582-591]()

---

## Limitations and Design Constraints

### Execution Context Isolation

| Constraint | Implementation | Impact |
|------------|----------------|--------|
| **Isolated Environment** | Config cloning at [src/config/mod.rs:2476]() | Macro steps cannot affect parent `GlobalConfig` |
| **No State Persistence** | Context clearing at [src/config/mod.rs:2482-2485]() | Role/session/RAG/agent changes don't persist after macro |
| **No Nested Macros** | `macro_flag` guard at [src/config/mod.rs:1595-1597]() | Cannot create macros during execution |
| **Sequential Execution** | Loop at [src/config/mod.rs:2489-2493]() | No conditional logic, branching, or loops |
| **Error Propagation** | Early return on error | First error stops execution |

### Variable System Limitations

| Constraint | Location | Rationale |
|------------|----------|-----------|
| **Position-Based Only** | [src/config/mod.rs:2505-2524]() | No named argument parsing implemented |
| **String-Only Type** | `MacroVariable` struct [src/config/mod.rs:2552-2558]() | No type system or validation |
| **Single Rest Variable** | Resolution logic [src/config/mod.rs:2508-2512]() | Rest consumes all remaining arguments |
| **Simple Interpolation** | [src/config/mod.rs:2543-2549]() | No expressions, functions, or escaping |
| **Global Scope** | Variable map [src/config/mod.rs:2506]() | No nested scopes or shadowing |

### Interactive Feature Blocking

When `macro_flag` is `true`, these operations are disabled:

| Feature | Guard Location | Error Message |
|---------|----------------|---------------|
| Macro creation | [src/config/mod.rs:1595-1597]() | `"No macro"` |
| Role creation | [src/config/mod.rs:950-951]() | `"No role"` |
| Agent session auto-init | [src/config/mod.rs:1502-1506]() | Skipped silently |
| Prelude application | [src/config/mod.rs:1613-1614]() | Skipped silently |

**Rationale**: Prevents interactive prompts during non-interactive macro execution.

Sources: [src/config/mod.rs:950-951](), [src/config/mod.rs:1502-1506](), [src/config/mod.rs:1594-1610](), [src/config/mod.rs:2460-2495]()

---

## Code Entity Reference

### Key Functions and Types

| Entity | Location | Signature | Purpose |
|--------|----------|-----------|---------|
| `Macro` | [src/config/mod.rs:2497-2502]() | `struct { variables, steps }` | Macro definition with variables and REPL command steps |
| `MacroVariable` | [src/config/mod.rs:2552-2558]() | `struct { name, rest, default }` | Variable definition with name, default value, and rest flag |
| `macro_execute()` | [src/config/mod.rs:2460-2495]() | `async fn(config, name, args) -> Result<()>` | Executes macro in isolated context with variable resolution |
| `Config::load_macro()` | [src/config/mod.rs:1581-1587]() | `fn(name) -> Result<Macro>` | Loads and deserializes macro from YAML file |
| `Config::list_macros()` | [src/config/mod.rs:1577-1579]() | `fn() -> Vec<String>` | Returns names of all macros in `macros_dir()` |
| `Config::has_macro()` | [src/config/mod.rs:1589-1592]() | `fn(name) -> bool` | Checks if macro file exists |
| `Config::new_macro()` | [src/config/mod.rs:1594-1610]() | `fn(&mut self, name) -> Result<()>` | Creates new macro file with editor |
| `Config::macro_file()` | [src/config/mod.rs:329-331]() | `fn(name) -> PathBuf` | Returns path: `macros_dir()/<name>.yaml` |
| `Config::macros_dir()` | [src/config/mod.rs:322-327]() | `fn() -> PathBuf` | Returns macros directory path |
| `Macro::resolve_variables()` | [src/config/mod.rs:2505-2524]() | `fn(&self, args) -> Result<IndexMap>` | Maps positional arguments to variable names |
| `Macro::usage()` | [src/config/mod.rs:2526-2541]() | `fn(&self, name) -> String` | Generates usage string: `<name> [args]` |
| `Macro::interpolate_command()` | [src/config/mod.rs:2543-2549]() | `fn(cmd, vars) -> String` | Replaces `{{key}}` with variable values |
| `split_args_text()` | [src/repl/mod.rs:799-869]() | `fn(text, is_windows) -> (Vec, &str)` | Parses shell-style arguments and remaining text |

### Constants

| Constant | Location | Value |
|----------|----------|-------|
| `MACROS_DIR_NAME` | [src/config/mod.rs:54]() | `"macros"` |

Sources: [src/config/mod.rs:54](), [src/config/mod.rs:322-331](), [src/config/mod.rs:1577-1610](), [src/config/mod.rs:2460-2550](), [src/repl/mod.rs:582-591](), [src/repl/mod.rs:799-869]()

---

