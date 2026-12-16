<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 8 AI Agents · fetched 2026-11-19 -->

# AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.agent.example.yaml](config.agent.example.yaml)
- [src/config/agent.rs](src/config/agent.rs)
- [src/function.rs](src/function.rs)

</details>



AI Agents represent the highest-level abstraction in aichat for creating specialized AI assistants. An agent combines three core components: **Instructions** (prompt/behavior), **Tools** (function calling), and **Documents** (RAG). This makes agents the CLI equivalent of OpenAI's GPTs, providing a self-contained, configurable AI assistant with access to external capabilities and knowledge.

Agents differ from [Roles](#3.3) by including tool access and document integration, and from [Sessions](#3.4) by defining behavior rather than managing conversation history. For details on function calling mechanics, see [Function Calling and Tool Execution](#8.4). For RAG integration details, see [RAG System](#9).

**Sources:** [README.md:102-107](), [src/config/agent.rs:1-30]()

## Agent Composition and Architecture

### Core Components

The `Agent` struct in [src/config/agent.rs:18-30]() is composed of multiple subsystems:

```mermaid
graph TB
    Agent["Agent Struct<br/>(src/config/agent.rs)"]
    
    subgraph "Configuration Layer"
        AgentConfig["AgentConfig<br/>model, temperature, top_p,<br/>use_tools, agent_prelude,<br/>instructions, variables"]
        AgentDefinition["AgentDefinition<br/>name, description, version,<br/>instructions, dynamic_instructions,<br/>variables, conversation_starters,<br/>documents"]
    end
    
    subgraph "Runtime State"
        SharedVars["shared_variables:<br/>AgentVariables"]
        SessionVars["session_variables:<br/>Option&lt;AgentVariables&gt;"]
        SharedDynInst["shared_dynamic_instructions:<br/>Option&lt;String&gt;"]
        SessionDynInst["session_dynamic_instructions:<br/>Option&lt;String&gt;"]
    end
    
    subgraph "External Systems"
        Functions["functions: Functions<br/>Tool declarations"]
        RAG["rag: Option&lt;Arc&lt;Rag&gt;&gt;<br/>Document corpus"]
        Model["model: Model<br/>LLM instance"]
    end
    
    Agent --> AgentConfig
    Agent --> AgentDefinition
    Agent --> SharedVars
    Agent --> SessionVars
    Agent --> SharedDynInst
    Agent --> SessionDynInst
    Agent --> Functions
    Agent --> RAG
    Agent --> Model
    
    AgentConfig -.->|"loaded from"| ConfigFile["config.yaml"]
    AgentDefinition -.->|"loaded from"| IndexFile["index.yaml"]
    Functions -.->|"loaded from"| FunctionsFile["functions.json"]
    RAG -.->|"loaded from"| RagFile["rag.bin"]
```

**Sources:** [src/config/agent.rs:18-30](), [src/config/agent.rs:369-385](), [src/config/agent.rs:433-450]()

### Agent vs AgentConfig vs AgentDefinition

The agent system separates concerns across three data structures:

| Structure | Purpose | Location | Mutability |
|-----------|---------|----------|------------|
| `Agent` | Runtime container with active state | Memory | Mutable during execution |
| `AgentConfig` | User-configurable parameters | `config.yaml` | User-editable |
| `AgentDefinition` | Agent metadata and schema | `index.yaml` | Agent author-defined |

**AgentConfig** [src/config/agent.rs:369-385]() contains operational parameters that users can override:
- `model_id`: LLM to use (falls back to global config if unset)
- `temperature` / `top_p`: Generation parameters
- `use_tools`: Comma-separated list of additional tools to enable
- `agent_prelude`: Session name to auto-start when agent activates
- `instructions`: Static override for agent instructions
- `variables`: Default values for agent variables

**AgentDefinition** [src/config/agent.rs:433-450]() contains immutable agent metadata:
- `name`, `description`, `version`: Agent identity
- `instructions`: Base prompt template with variable placeholders
- `dynamic_instructions`: Boolean flag for runtime instruction generation
- `variables`: Variable schema (name, description, default)
- `conversation_starters`: Suggested prompts for users
- `documents`: Paths to files for RAG initialization

**Sources:** [src/config/agent.rs:369-431](), [src/config/agent.rs:433-509]()

## File System Layout and Initialization

### Directory Structure

Each agent occupies a directory under the functions directory with this structure:

```
<config-dir>/functions/<agent-name>/
├── index.yaml           # AgentDefinition (required)
├── config.yaml          # AgentConfig (optional)
├── functions.json       # FunctionDeclarations (optional)
├── bin/                 # Executable tools (optional)
│   └── <tool-scripts>
├── <documents>          # RAG source files
└── data/
    └── rag.bin         # Embedded document index
```

The agent name is also registered in `<config-dir>/functions/agents.txt` for discovery [src/config/agent.rs:521-538]().

**Sources:** [src/config/agent.rs:38-45]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant Caller
    participant Agent_init["Agent::init()"]
    participant FS["File System"]
    participant AgentDefinition
    participant AgentConfig
    participant Functions
    participant Rag
    
    Caller->>Agent_init: init(config, name, abort_signal)
    
    Agent_init->>FS: Check index.yaml exists
    FS-->>Agent_init: definition_file_path
    
    alt index.yaml missing
        Agent_init-->>Caller: bail "Unknown agent"
    end
    
    Agent_init->>AgentDefinition: load(definition_file_path)
    AgentDefinition-->>Agent_init: definition
    
    Agent_init->>FS: Check config.yaml exists
    alt config.yaml exists
        Agent_init->>AgentConfig: load(config_path)
        AgentConfig-->>Agent_init: agent_config
    else no config.yaml
        Agent_init->>AgentConfig: new(global_config)
        AgentConfig-->>Agent_init: agent_config
    end
    
    Agent_init->>AgentConfig: load_envs(agent_name)
    Note over AgentConfig: Override from env vars
    
    Agent_init->>FS: Check functions.json exists
    alt functions.json exists
        Agent_init->>Functions: init(functions_file_path)
        Functions-->>Agent_init: functions
    else no functions.json
        Agent_init-->>Agent_init: Functions::default()
    end
    
    Agent_init->>AgentDefinition: replace_tools_placeholder(functions)
    Note over AgentDefinition: Inject tool list into instructions
    
    Agent_init->>Agent_init: Determine model
    Note over Agent_init: From agent_config or global_config
    
    Agent_init->>FS: Check rag.bin exists
    alt rag.bin exists
        Agent_init->>Rag: load(config, name, rag_path)
        Rag-->>Agent_init: rag
    else documents defined
        Agent_init->>Caller: Prompt: "init RAG?"
        alt User confirms
            Agent_init->>Rag: init(config, name, rag_path, documents)
            Rag-->>Agent_init: rag
        end
    end
    
    Agent_init-->>Caller: Agent instance
```

Key initialization steps from [src/config/agent.rs:33-119]():

1. **Definition Loading** (line 39): Load `index.yaml` or fail if missing
2. **Config Loading** (line 46-50): Load `config.yaml` if present, otherwise create default from global config
3. **Environment Override** (line 59): Apply environment variable overrides (e.g., `OPENAI_AGENT_RESEARCHER_MODEL`)
4. **Functions Loading** (line 52-56): Load `functions.json` if present
5. **Tools Placeholder** (line 57): Replace `{{__tools__}}` in instructions with numbered tool list
6. **Model Resolution** (line 61-75): Use agent-specific model or inherit from global config
7. **RAG Initialization** (line 77-105): Load existing RAG or prompt to create from documents

**Sources:** [src/config/agent.rs:33-119](), [src/config/agent.rs:387-431]()

## Variable System

### Variable Scopes and Lifecycle

Agents support two variable scopes with different lifecycles:

```mermaid
stateDiagram-v2
    [*] --> AgentCreated: Agent::init()
    
    AgentCreated --> SharedScope: Set shared_variables
    SharedScope --> SharedScope: Variables persist across<br/>all sessions
    
    SharedScope --> SessionScope: Start session<br/>(set session_variables)
    SessionScope --> SessionScope: Variables isolated<br/>to session
    
    SessionScope --> SharedScope: exit_session()
    SharedScope --> [*]: Agent dropped
    
    note right of SharedScope
        Variables active when<br/>no session is running
    end note
    
    note right of SessionScope
        Variables scoped to<br/>active session only
    end note
```

The `Agent` struct maintains both scopes [src/config/agent.rs:23-24]():
- `shared_variables`: Active when no session is running
- `session_variables`: Active during session, overrides shared scope

The `variables()` method [src/config/agent.rs:248-253]() returns the appropriate scope:

```rust
pub fn variables(&self) -> &AgentVariables {
    match &self.session_variables {
        Some(variables) => variables,
        None => &self.shared_variables,
    }
}
```

**Sources:** [src/config/agent.rs:23-24](), [src/config/agent.rs:248-253](), [src/config/agent.rs:275-290]()

### Variable Definition and Initialization

Variables are defined in `AgentDefinition` as `AgentVariable` structs [src/config/agent.rs:511-519]():

```yaml
# In index.yaml
variables:
  - name: api_key
    description: "API key for service X"
    default: null
  - name: threshold
    description: "Score threshold for filtering"
    default: "0.8"
```

The `init_agent_variables()` function [src/config/agent.rs:121-181]() initializes variables with this precedence:

1. **Provided values**: Variables passed explicitly by caller
2. **Default values**: From `AgentVariable.default` field
3. **Interactive prompt**: For missing required variables (terminal only)
4. **Error**: If required variables unset in non-interactive mode

Variable initialization flow:

```mermaid
graph TD
    Start["init_agent_variables(agent_variables,<br/>provided_variables, no_interaction)"]
    
    Start --> CheckEmpty{agent_variables<br/>empty?}
    CheckEmpty -->|Yes| ReturnEmpty["return {}"]
    CheckEmpty -->|No| IterateVars["Iterate defined variables"]
    
    IterateVars --> CheckProvided{Variable in<br/>provided_variables?}
    CheckProvided -->|Yes| UseProvided["Use provided value"]
    CheckProvided -->|No| CheckDefault{Has default<br/>value?}
    
    CheckDefault -->|Yes| UseDefault["Use default value"]
    CheckDefault -->|No| CheckInteractive{no_interaction<br/>flag?}
    
    CheckInteractive -->|Yes| Skip["Skip variable"]
    CheckInteractive -->|No| CheckTerminal{IS_STDOUT_TERMINAL?}
    
    CheckTerminal -->|No| AddToUnset["Add to unset_variables"]
    CheckTerminal -->|Yes| Prompt["Prompt user for value"]
    
    UseProvided --> AddToOutput["Add to output map"]
    UseDefault --> AddToOutput
    Prompt --> AddToOutput
    Skip --> Next["Next variable"]
    AddToUnset --> Next
    AddToOutput --> Next
    
    Next --> MoreVars{More variables?}
    MoreVars -->|Yes| IterateVars
    MoreVars -->|No| CheckUnset{unset_variables<br/>empty?}
    
    CheckUnset -->|No| Error["bail! with list of<br/>required variables"]
    CheckUnset -->|Yes| Return["return output map"]
```

**Sources:** [src/config/agent.rs:121-181](), [src/config/agent.rs:511-519]()

### Variable Interpolation and Environment Export

Variables are interpolated into instructions using `{{variable_name}}` syntax [src/config/agent.rs:230-242]():

```rust
pub fn interpolated_instructions(&self) -> String {
    let mut output = /* ... get base instructions ... */;
    for (k, v) in self.variables() {
        output = output.replace(&format!("{{{{{k}}}}}"), v)
    }
    interpolate_variables(&mut output);
    output
}
```

Variables are also exported as environment variables for tool execution [src/config/agent.rs:255-265]():

```rust
pub fn variable_envs(&self) -> HashMap<String, String> {
    self.variables()
        .iter()
        .map(|(k, v)| {
            (
                format!("LLM_AGENT_VAR_{}", normalize_env_name(k)),
                v.clone(),
            )
        })
        .collect()
}
```

For example, a variable `api_key=sk-123` becomes environment variable `LLM_AGENT_VAR_API_KEY=sk-123` when tools execute.

**Sources:** [src/config/agent.rs:230-242](), [src/config/agent.rs:255-265]()

## Dynamic Instructions System

### Static vs Dynamic Instructions

Agents support two instruction modes:

| Mode | Determination | When Used |
|------|---------------|-----------|
| **Static** | `dynamic_instructions: false` | Instructions are fixed strings from definition/config |
| **Dynamic** | `dynamic_instructions: true` | Instructions generated at runtime by `_instructions` function |

Dynamic instructions enable agents to adapt behavior based on runtime context (e.g., current date, external API state, variable values).

**Sources:** [src/config/agent.rs:292-294](), [src/config/agent.rs:442-443]()

### Dynamic Instruction Lifecycle

```mermaid
sequenceDiagram
    participant Caller
    participant Agent
    participant InstructionsFn["_instructions function<br/>(external command)"]
    
    Note over Agent: Shared scope (no session)
    Caller->>Agent: update_shared_dynamic_instructions(force)
    
    alt is_dynamic_instructions() == true
        alt force || shared_instructions == None
            Agent->>Agent: run_instructions_fn()
            Agent->>InstructionsFn: Execute with variable envs
            InstructionsFn-->>Agent: Generated instructions
            Agent->>Agent: Set shared_dynamic_instructions
        end
    end
    
    Note over Agent: Session scope
    Caller->>Agent: update_session_dynamic_instructions(value)
    
    alt is_dynamic_instructions() == true
        alt value is None
            Agent->>Agent: run_instructions_fn()
            Agent->>InstructionsFn: Execute with variable envs
            InstructionsFn-->>Agent: Generated instructions
        else value is Some(v)
            Agent->>Agent: Use provided value
        end
        Agent->>Agent: Set session_dynamic_instructions
    end
    
    Note over Agent: Instruction retrieval
    Caller->>Agent: interpolated_instructions()
    Agent->>Agent: Resolve instruction source
    Note over Agent: Priority:<br/>1. session_dynamic_instructions<br/>2. shared_dynamic_instructions<br/>3. config.instructions<br/>4. definition.instructions
    Agent->>Agent: Interpolate variables
    Agent-->>Caller: Final instructions
```

The `run_instructions_fn()` method [src/config/agent.rs:314-324]() executes the `_instructions` function:

```rust
fn run_instructions_fn(&self) -> Result<String> {
    let value = run_llm_function(
        self.name().to_string(),
        vec!["_instructions".into(), "{}".into()],
        self.variable_envs(),
    )?;
    match value {
        Some(v) => Ok(v),
        _ => bail!("No return value from '_instructions' function"),
    }
}
```

The function receives agent variables as environment variables and must write instructions to `$LLM_OUTPUT`.

**Sources:** [src/config/agent.rs:292-324](), [src/config/agent.rs:230-242]()

### Instruction Resolution Priority

The `interpolated_instructions()` method [src/config/agent.rs:230-242]() resolves instructions with this priority order:

1. **Session dynamic instructions**: Generated for current session
2. **Shared dynamic instructions**: Generated once, reused across sessions
3. **Config instructions**: Static override from `config.yaml`
4. **Definition instructions**: Base instructions from `index.yaml`

This priority allows session-specific behavior (priority 1) while supporting shared dynamic instructions (priority 2) and user customization (priority 3).

**Sources:** [src/config/agent.rs:230-242]()

## Function Calling Integration

### Agent Functions vs Global Functions

Agents can expose two types of functions:

```mermaid
graph TB
    subgraph "Agent Functions Directory"
        AgentDir["<agent-name>/"]
        FunctionsJSON["functions.json<br/>FunctionDeclaration[]"]
        BinDir["bin/<br/>Executable scripts"]
        
        AgentDir --> FunctionsJSON
        AgentDir --> BinDir
    end
    
    subgraph "Global Functions"
        GlobalBin["<config-dir>/functions/bin/<br/>Global executables"]
    end
    
    subgraph "Function Declaration"
        FuncDecl["FunctionDeclaration"]
        AgentFlag["agent: bool"]
        
        FuncDecl --> AgentFlag
    end
    
    FunctionsJSON --> FuncDecl
    
    AgentFlag -->|"true"| Routed1["Routed to:<br/><agent-name> <fn-name> <args>"]
    AgentFlag -->|"false"| Routed2["Routed to:<br/><fn-name> <args>"]
    
    Routed1 -.-> BinDir
    Routed2 -.-> GlobalBin
    
    style AgentFlag fill:#f9f9f9
```

The `agent` flag in `FunctionDeclaration` [src/function.rs:98-105]() determines routing:
- `agent: true`: Function name becomes first argument to agent command
- `agent: false`: Function executed directly as global command

**Sources:** [src/function.rs:98-105](), [src/config/agent.rs:217-220]()

### Tool Call Evaluation Flow

When a tool call is evaluated, the system resolves the execution path differently for agent vs non-agent contexts:

```mermaid
graph TD
    ToolCall["ToolCall.eval(config)"]
    
    ToolCall --> CheckAgent{Agent active?}
    
    CheckAgent -->|"Yes"| AgentPath["extract_call_config_from_agent()"]
    CheckAgent -->|"No"| GlobalPath["extract_call_config_from_config()"]
    
    AgentPath --> FindInAgent{Function in<br/>agent.functions()?}
    
    FindInAgent -->|"Yes"| CheckAgentFlag{function.agent<br/>== true?}
    FindInAgent -->|"No"| GlobalPath
    
    CheckAgentFlag -->|"Yes"| AgentRouting["CallConfig:<br/>cmd_name = agent_name<br/>cmd_args = [fn_name]<br/>envs = agent.variable_envs()"]
    CheckAgentFlag -->|"No"| DirectRouting["CallConfig:<br/>cmd_name = fn_name<br/>cmd_args = []<br/>envs = {}"]
    
    GlobalPath --> CheckGlobal{Function in<br/>config.functions?}
    CheckGlobal -->|"Yes"| DirectRouting
    CheckGlobal -->|"No"| Error["bail! 'Unexpected call'"]
    
    AgentRouting --> Execute["run_llm_function(cmd_name,<br/>cmd_args + [json_data], envs)"]
    DirectRouting --> Execute
    
    Execute --> Result["Return Value"]
```

The extraction methods [src/function.rs:205-246]() build a `CallConfig` tuple:

```rust
type CallConfig = (String, String, Vec<String>, HashMap<String, String>);
// (call_name, cmd_name, cmd_args, envs)
```

For agent functions with `agent: true`, the config becomes:
- `call_name`: `"{agent_name}-{function_name}"`
- `cmd_name`: `agent_name`
- `cmd_args`: `[function_name]`
- `envs`: Agent variable environment map

**Sources:** [src/function.rs:173-246](), [src/function.rs:142-143]()

### Tool Execution Path Resolution

The `run_llm_function()` [src/function.rs:248-293]() constructs the execution environment:

1. **PATH construction** [src/function.rs:255-269]():
   - If agent function: prepend `<agent-name>/bin/` to PATH
   - Always prepend `<config-dir>/functions/bin/` to PATH

2. **Environment setup** [src/function.rs:250-273]():
   - Merge provided `envs` (agent variables)
   - Set `LLM_OUTPUT` to temporary file path
   - Set `PATH` with agent/global bin directories

3. **Command execution** [src/function.rs:279-283]():
   - Execute `cmd_name` with `cmd_args` and environment
   - Check exit code

4. **Output retrieval** [src/function.rs:284-292]():
   - Read `$LLM_OUTPUT` temporary file
   - Return contents or `None`

**Sources:** [src/function.rs:248-293]()

## RAG Integration

### Agent Document Configuration

Agents declare documents in `AgentDefinition` [src/config/agent.rs:448-449]():

```yaml
# In index.yaml
documents:
  - "docs/"                    # Relative to agent directory
  - "manual.pdf"               # Relative to agent directory
  - "https://example.com/api"  # Remote URL
```

During initialization, the agent converts relative paths to absolute paths relative to the agent's functions directory [src/config/agent.rs:87-96]():

```rust
for path in &definition.documents {
    if is_url(path) {
        document_paths.push(path.to_string());
    } else {
        let new_path = safe_join_path(&functions_dir, path)
            .ok_or_else(|| anyhow!("Invalid document path: '{path}'"))?;
        document_paths.push(new_path.display().to_string())
    }
}
```

**Sources:** [src/config/agent.rs:77-105](), [src/config/agent.rs:448-449]()

### RAG Lifecycle and Storage

```mermaid
stateDiagram-v2
    [*] --> CheckRagBin: Agent::init()
    
    CheckRagBin --> LoadExisting: rag.bin exists
    CheckRagBin --> CheckDocuments: rag.bin missing
    
    LoadExisting --> AgentReady: Rag::load()
    
    CheckDocuments --> NoRAG: documents empty
    CheckDocuments --> PromptUser: documents defined
    
    PromptUser --> InitRAG: User confirms
    PromptUser --> NoRAG: User declines
    
    InitRAG --> BuildRAG: Rag::init()
    BuildRAG --> AgentReady: Save to rag.bin
    
    NoRAG --> AgentReady: rag = None
    
    AgentReady --> [*]
    
    note right of LoadExisting
        File: <agent-name>/data/rag.bin
    end note
    
    note right of BuildRAG
        Process documents,
        generate embeddings,
        build HNSW + BM25 indices
    end note
```

The RAG initialization [src/config/agent.rs:77-105]() follows this logic:

1. **Check for existing RAG** (line 77): Look for `rag.bin` in agent data directory
2. **Load if present** (line 78): Load pre-built RAG from binary file
3. **Check documents** (line 79): If no RAG but documents defined, prompt to initialize
4. **Initialize RAG** (line 97-99): Call `Rag::init()` with document paths and save to `rag.bin`

The RAG is stored as `Option<Arc<Rag>>` [src/config/agent.rs:28](), allowing multiple references without copying the large index structures.

**Sources:** [src/config/agent.rs:77-105](), [src/config/agent.rs:222-224]()

### Agent RAG Usage Pattern

When an agent has RAG enabled, the Input processing pipeline [Diagram 6 from context] automatically uses it if `use_embeddings` is configured. The agent exposes its RAG through the `rag()` method [src/config/agent.rs:222-224]():

```rust
pub fn rag(&self) -> Option<Arc<Rag>> {
    self.rag.clone()
}
```

The Input system calls `config.rag()` which returns the agent's RAG if an agent is active, enabling automatic context enhancement without explicit agent involvement.

**Sources:** [src/config/agent.rs:222-224]()

## RoleLike Trait Implementation

### Role Conversion and Inheritance

Agents implement the `RoleLike` trait [src/config/agent.rs:327-367](), allowing them to function as roles within the system:

```mermaid
classDiagram
    class RoleLike {
        <<trait>>
        +to_role() Role
        +model() Model
        +temperature() Option~f64~
        +top_p() Option~f64~
        +use_tools() Option~String~
        +set_model(Model)
        +set_temperature(Option~f64~)
        +set_top_p(Option~f64~)
        +set_use_tools(Option~String~)
    }
    
    class Agent {
        -name: String
        -config: AgentConfig
        -definition: AgentDefinition
        -model: Model
        +to_role() Role
        +model() &Model
        +temperature() Option~f64~
    }
    
    class Role {
        -name: String
        -prompt: String
        -model: Model
        +new(name, prompt) Role
        +sync(RoleLike)
    }
    
    RoleLike <|.. Agent: implements
    Agent ..> Role: converts to
```

The `to_role()` method [src/config/agent.rs:328-333]() creates a `Role` from the agent:

```rust
fn to_role(&self) -> Role {
    let prompt = self.interpolated_instructions();
    let mut role = Role::new("", &prompt);
    role.sync(self);
    role
}
```

This conversion allows agents to participate in the message building pipeline that expects `RoleLike` objects.

**Sources:** [src/config/agent.rs:327-367]()

### Parameter Inheritance

Agent parameters follow this inheritance chain:

```
AgentConfig → AgentDefinition → GlobalConfig → Model defaults
```

| Parameter | Resolution Logic |
|-----------|------------------|
| `model` | `agent_config.model_id` → `config.current_model()` |
| `temperature` | `agent_config.temperature` → `config.temperature` → `None` |
| `top_p` | `agent_config.top_p` → `config.top_p` → `None` |
| `use_tools` | `agent_config.use_tools` → `config.use_tools` → `None` |

The model resolution occurs during initialization [src/config/agent.rs:61-75]():

```rust
let model = {
    let config = config.read();
    match agent_config.model_id.as_ref() {
        Some(model_id) => Model::retrieve_model(&config, model_id, ModelType::Chat)?,
        None => {
            if agent_config.temperature.is_none() {
                agent_config.temperature = config.temperature;
            }
            if agent_config.top_p.is_none() {
                agent_config.top_p = config.top_p;
            }
            config.current_model().clone()
        }
    }
};
```

**Sources:** [src/config/agent.rs:61-75](), [src/config/agent.rs:335-366]()

## Agent Discovery and Metadata

### Agent Listing

Agents are discovered via `agents.txt` [src/config/agent.rs:521-538]():

```
# <config-dir>/functions/agents.txt
researcher    # Discoverable agents
writer
# disabled   # Commented out agents are ignored
```

The `list_agents()` function parses this file, filtering empty lines and comments.

### Agent Export and Introspection

The `export()` method [src/config/agent.rs:183-208]() serializes the complete agent state as YAML:

```rust
pub fn export(&self) -> Result<String> {
    let mut value = json!({});
    value["name"] = json!(self.name());
    let variables = self.variables();
    if !variables.is_empty() {
        value["variables"] = serde_json::to_value(variables)?;
    }
    value["config"] = json!(self.config);
    let mut definition = self.definition.clone();
    definition.instructions = self.interpolated_instructions();
    value["definition"] = json!(definition);
    value["functions_dir"] = Config::agent_functions_dir(&self.name)
        .display().to_string().into();
    value["data_dir"] = Config::agent_data_dir(&self.name)
        .display().to_string().into();
    value["config_file"] = Config::agent_config_file(&self.name)
        .display().to_string().into();
    let data = serde_yaml::to_string(&value)?;
    Ok(data)
}
```

This export includes:
- Agent name and current variables
- Full configuration (including defaults)
- Definition with interpolated instructions
- File system paths for debugging

The `banner()` method [src/config/agent.rs:210-212]() generates a formatted display showing agent metadata and conversation starters [src/config/agent.rs:461-488]().

**Sources:** [src/config/agent.rs:183-212](), [src/config/agent.rs:461-488](), [src/config/agent.rs:521-538]()

---

