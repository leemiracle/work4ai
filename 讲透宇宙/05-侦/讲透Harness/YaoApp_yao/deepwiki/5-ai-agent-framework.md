<!-- source: DeepWiki mcp.deepwiki.com · repo YaoApp/yao · page 5 AI Agent Framework · fetched 2026-11-13 -->

# AI Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/assistant/agent.go](agent/assistant/agent.go)
- [agent/assistant/load.go](agent/assistant/load.go)
- [agent/assistant/search.go](agent/assistant/search.go)
- [agent/assistant/types.go](agent/assistant/types.go)
- [agent/context/chat.go](agent/context/chat.go)
- [agent/context/message.go](agent/context/message.go)
- [agent/context/types.go](agent/context/types.go)
- [agent/i18n/builtin.go](agent/i18n/builtin.go)
- [agent/load.go](agent/load.go)
- [agent/load_test.go](agent/load_test.go)
- [agent/robot/DESIGN.md](agent/robot/DESIGN.md)
- [agent/robot/TECHNICAL.md](agent/robot/TECHNICAL.md)
- [agent/robot/TODO.md](agent/robot/TODO.md)
- [agent/robot/executor/standard/agent.go](agent/robot/executor/standard/agent.go)
- [agent/robot/executor/standard/run.go](agent/robot/executor/standard/run.go)
- [agent/robot/executor/standard/runner.go](agent/robot/executor/standard/runner.go)
- [agent/robot/executor/standard/tasks_test.go](agent/robot/executor/standard/tasks_test.go)
- [agent/robot/executor/standard/validator.go](agent/robot/executor/standard/validator.go)
- [agent/robot/types/config.go](agent/robot/types/config.go)
- [agent/robot/types/enums.go](agent/robot/types/enums.go)
- [agent/robot/types/enums_test.go](agent/robot/types/enums_test.go)
- [agent/robot/types/errors.go](agent/robot/types/errors.go)
- [agent/robot/types/robot.go](agent/robot/types/robot.go)
- [agent/robot/types/robot_test.go](agent/robot/types/robot_test.go)
- [agent/types/types.go](agent/types/types.go)
- [assert/asserter.go](assert/asserter.go)
- [assert/asserter_test.go](assert/asserter_test.go)
- [assert/helpers.go](assert/helpers.go)
- [openai/types.go](openai/types.go)
- [yao/assistants/keyword/prompts.yml](yao/assistants/keyword/prompts.yml)
- [yao/assistants/keyword/src/index.ts](yao/assistants/keyword/src/index.ts)
- [yao/assistants/needsearch/prompts.yml](yao/assistants/needsearch/prompts.yml)
- [yao/assistants/needsearch/src/index.ts](yao/assistants/needsearch/src/index.ts)

</details>



## Purpose and Scope

The AI Agent Framework provides two complementary systems for AI-powered automation in Yao applications:

1. **Assistant System**: General-purpose LLM orchestration with streaming, tool execution, automated search, and extensible hooks for custom logic
2. **Robot Agent System**: Autonomous AI team members that execute scheduled tasks, respond to events, and operate with multi-phase validation and learning

For information about the SUI web interface framework, see [SUI Framework](#4). For user authentication and team management integration, see [User and Team Management](#6).

---

## System Architecture

The AI Agent Framework consists of three major components that work together to provide comprehensive AI capabilities:

```mermaid
graph TB
    subgraph "Assistant System"
        Assistant["Assistant<br/>(agent/assistant/agent.go)"]
        Stream["Stream()<br/>Main Entry Point"]
        Hooks["Hook System<br/>Create/Next"]
        LLMCall["LLM Execution<br/>executeLLMStream()"]
        Tools["Tool Execution<br/>executeToolCalls()"]
        Search["Auto Search<br/>executeAutoSearch()"]
    end
    
    subgraph "Robot Agent System"
        Manager["Manager<br/>(manager/manager.go)"]
        Pool["Worker Pool<br/>(pool/pool.go)"]
        Executor["Executor<br/>(executor/standard/)"]
        Phases["6 Phases<br/>P0-P5"]
        Cache["Robot Cache<br/>(cache/cache.go)"]
    end
    
    subgraph "Agent Testing"
        TestFramework["Agent Test Framework<br/>(agent/test/)"]
        Assertions["yao/assert<br/>Universal Assertions"]
        Simulator["Dynamic Simulator<br/>State-driven Tests"]
    end
    
    subgraph "Shared Infrastructure"
        Context["Context<br/>(agent/context/)"]
        Memory["Memory<br/>(agent/memory/)"]
        KB["Knowledge Base<br/>Qdrant/Neo4j"]
        Job["Job System<br/>yao/job"]
    end
    
    Assistant --> Stream
    Stream --> Hooks
    Stream --> LLMCall
    Stream --> Tools
    Stream --> Search
    
    Manager --> Cache
    Manager --> Pool
    Pool --> Executor
    Executor --> Phases
    
    Assistant --> Context
    Manager --> Context
    TestFramework --> Assertions
    
    Executor --> Job
    Executor --> KB
    Search --> KB
    
    style Assistant fill:#fff4e1
    style Manager fill:#ffe1f5
    style TestFramework fill:#e8f5e9
```

**Sources:** [agent/assistant/agent.go:1-515](), [agent/robot/manager/manager.go](), [agent/context/types.go:222-268](), [agent/robot/TECHNICAL.md:1-155]()

---

## Core Types and Context

The framework uses a unified context system that supports both assistant and robot operations:

### Context Structure

```mermaid
graph TB
    Context["Context<br/>(context/types.go:222)"]
    
    subgraph "Identity"
        ID["ID: string"]
        ChatID["ChatID: string"]
        AssistantID["AssistantID: string"]
        Auth["Authorized: *AuthorizedInfo"]
    end
    
    subgraph "Execution State"
        Stack["Stack: *Stack"]
        Stacks["Stacks: map[string]*Stack"]
        Buffer["Buffer: *ChatBuffer"]
        Interrupt["Interrupt: *InterruptController"]
    end
    
    subgraph "Infrastructure"
        Memory["Memory: *Memory"]
        Cache["Cache: Store"]
        Writer["Writer: Writer"]
        Logger["Logger: *RequestLogger"]
        Trace["trace: Manager"]
    end
    
    subgraph "Configuration"
        Locale["Locale: string"]
        Accept["Accept: Accept"]
        Referer["Referer: string"]
        Metadata["Metadata: map[string]any"]
    end
    
    Context --> Identity
    Context --> ExecutionState
    Context --> Infrastructure
    Context --> Configuration
    
    Stack --> StackNode["Stack Node<br/>ID, AssistantID, ParentID<br/>Status, Duration"]
```

| Field | Type | Purpose |
|-------|------|---------|
| `ID` | string | Context ID for external interrupt identification |
| `Stack` | `*Stack` | Current active stack (agent-to-agent call tracking) |
| `Memory` | `*Memory` | Four-space memory: User, Team, Chat, Context |
| `Cache` | `Store` | Message cache store (`__yao.agent.cache`) |
| `Writer` | `Writer` | Output writer for streaming responses |
| `Buffer` | `*ChatBuffer` | Batch saving for messages and resume steps |
| `Interrupt` | `*InterruptController` | Handles user interrupts during streaming |
| `Logger` | `*RequestLogger` | Request-scoped async logger |

**Sources:** [agent/context/types.go:222-268](), [agent/context/types.go:313-343]()

---

## Assistant System

The Assistant System provides general-purpose LLM orchestration with streaming, tool execution, and automated search capabilities.

### Stream Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant Stream as "Stream()<br/>agent.go:18"
    participant Hook as "HookScript<br/>Create/Next"
    participant LLM as "executeLLMStream()<br/>llm.go"
    participant Tools as "executeToolCalls()<br/>tools.go"
    participant Search as "executeAutoSearch()<br/>search.go"
    
    Client->>Stream: Stream(ctx, messages, opts)
    
    Stream->>Stream: InitBuffer(ctx)
    Stream->>Stream: WithHistory(ctx, messages)
    
    opt Create Hook Exists
        Stream->>Hook: Create(ctx, fullMessages)
        Hook-->>Stream: HookCreateResponse
        
        alt Delegation Requested
            Stream->>Stream: handleDelegation()
            Stream-->>Client: Delegated Response
        end
    end
    
    opt Auto Search
        Stream->>Search: shouldAutoSearch()
        alt Search Needed
            Search->>Search: checkSearchIntent()
            Search->>Search: executeAutoSearch()
            Search-->>Stream: Search Results
        end
    end
    
    Stream->>LLM: executeLLMStream()
    LLM-->>Stream: CompletionResponse
    
    opt Tool Calls
        loop Max 3 Retries
            Stream->>Tools: executeToolCalls()
            Tools-->>Stream: ToolResults
            
            alt Has Retryable Errors
                Stream->>LLM: executeLLMForToolRetry()
                LLM-->>Stream: Retry Response
            end
        end
    end
    
    opt Next Hook Exists
        Stream->>Hook: Next(ctx, payload)
        Hook-->>Stream: NextHookResponse
    end
    
    Stream->>Stream: FlushBuffer(ctx)
    Stream-->>Client: Final Response
```

**Sources:** [agent/assistant/agent.go:18-515](), [agent/assistant/hooks.go](), [agent/assistant/search.go:19-79]()

### Key Components

#### Stream() Method

The main entry point for assistant execution with streaming support:

```
func (ast *Assistant) Stream(
    ctx *context.Context, 
    inputMessages []context.Message, 
    options ...*context.Options
) (*context.Response, error)
```

**Execution phases:**
1. **Initialize**: Set up context, stack tracking, buffer
2. **History**: Load chat history and merge with input
3. **Create Hook**: Pre-LLM processing, delegation, search control
4. **LLM Call**: Stream LLM response with tool calls
5. **Tool Execution**: Execute tools with retry logic (max 3 attempts)
6. **Next Hook**: Post-processing, custom responses, agent delegation
7. **Buffer Flush**: Persist messages and resume steps to database

**Sources:** [agent/assistant/agent.go:18-515]()

#### Hook System

Extensible hooks for custom logic at two critical points:

| Hook | Timing | Purpose |
|------|--------|---------|
| `Create` | Before LLM | Modify messages, delegate to another agent, control search |
| `Next` | After LLM | Process completion, return custom data, delegate to another agent |

**Create Hook Response:**
```go
type HookCreateResponse struct {
    Messages             []Message         // Modified messages for LLM
    Audio                *AudioConfig      // Audio output config
    Temperature          *float64          // Override temperature
    MaxTokens            *int              // Override max tokens
    MCPServers           []MCPServerConfig // Add/override MCP servers
    DisableGlobalPrompts *bool             // Disable global prompts
    Connector            string            // Override connector
    Delegate             *AgentDelegate    // Delegate to another agent
}
```

**Sources:** [agent/context/types.go:359-414](), [agent/assistant/hooks.go]()

#### Tool Execution with Retry

The framework provides intelligent retry logic for tool execution:

1. **Execute all tool calls** in parallel
2. **Check for retryable errors** (parameter/validation issues)
3. **Build retry messages** with error feedback
4. **Call LLM again** to fix parameters
5. **Repeat** up to 3 times

```mermaid
graph TB
    Execute["executeToolCalls()"]
    Check{"Has Errors?"}
    Retryable{"Retryable?"}
    BuildRetry["buildToolRetryMessages()"]
    LLMRetry["executeLLMForToolRetry()"]
    Success["Complete"]
    Fail["Fail"]
    
    Execute --> Check
    Check -->|No| Success
    Check -->|Yes| Retryable
    Retryable -->|No| Fail
    Retryable -->|Yes| BuildRetry
    BuildRetry --> LLMRetry
    LLMRetry --> Execute
    
    style Success fill:#e8f5e9
    style Fail fill:#ffebee
```

**Sources:** [agent/assistant/agent.go:272-404]()

#### Auto Search

Automated search with intent detection and multi-source support:

```mermaid
graph TB
    Check["shouldAutoSearch()"]
    Intent["checkSearchIntent()<br/>__yao.needsearch agent"]
    Skip["Skip Search"]
    Extract["extractSearchKeywords()<br/>__yao.keyword agent"]
    Search["Parallel Search"]
    Web["Web Search"]
    KB["KB Search"]
    DB["DB Search"]
    Inject["injectSearchContext()"]
    
    Check --> Intent
    Intent -->|No Search| Skip
    Intent -->|Need Search| Extract
    Extract --> Search
    Search --> Web
    Search --> KB
    Search --> DB
    Web --> Inject
    KB --> Inject
    DB --> Inject
```

**Search Types:**
- `web`: Web search using configured search engine
- `kb`: Knowledge base search (Qdrant vector search)
- `db`: Database search (SQL query generation)

**Sources:** [agent/assistant/search.go:19-233](), [agent/assistant/search.go:234-426]()

---

## Robot Agent System

The Robot Agent System provides autonomous AI team members that execute scheduled tasks, respond to events, and operate with multi-phase execution and validation.

### Architecture Overview

```mermaid
graph TB
    subgraph "Entry Points"
        Clock["Clock Trigger<br/>Manager.Tick()"]
        Human["Human Trigger<br/>Manager.Intervene()"]
        Event["Event Trigger<br/>Manager.HandleEvent()"]
    end
    
    subgraph "Orchestration"
        Manager["Manager<br/>(manager/manager.go)"]
        Cache["Cache<br/>Load robots from __yao.member"]
        Dedup["Deduplication<br/>Fast + Semantic"]
        Pool["Worker Pool<br/>Priority Queue"]
    end
    
    subgraph "Execution"
        Worker["Worker Goroutine"]
        Executor["Executor<br/>(executor/standard/)"]
        Job["Job Integration<br/>job.Execution"]
    end
    
    subgraph "6-Phase Pipeline"
        P0["P0: Inspiration<br/>Clock context"]
        P1["P1: Goals<br/>Markdown"]
        P2["P2: Tasks<br/>Structured"]
        P3["P3: Run<br/>Multi-turn + Validation"]
        P4["P4: Delivery<br/>Multi-channel"]
        P5["P5: Learning<br/>KB updates"]
    end
    
    Clock --> Manager
    Human --> Manager
    Event --> Manager
    
    Manager --> Cache
    Manager --> Dedup
    Manager --> Pool
    
    Pool --> Worker
    Worker --> Executor
    Executor --> Job
    
    Executor --> P0
    P0 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    
    style Manager fill:#ffe1f5
    style Executor fill:#e1f5ff
    style P3 fill:#fff4e1
```

**Sources:** [agent/robot/TECHNICAL.md:1-155](), [agent/robot/DESIGN.md:1-900]()

### Robot Type Structure

```go
type Robot struct {
    // From __yao.member table
    MemberID       string      `json:"member_id"`
    TeamID         string      `json:"team_id"`
    DisplayName    string      `json:"display_name"`
    SystemPrompt   string      `json:"system_prompt"`
    Status         RobotStatus `json:"robot_status"`
    AutonomousMode bool        `json:"autonomous_mode"`
    RobotEmail     string      `json:"robot_email"`
    
    // Parsed config
    Config *Config `json:"-"`
    
    // Runtime state
    LastRun    time.Time
    NextRun    time.Time
    executions map[string]*Execution // Concurrent execution tracking
    execMu     sync.RWMutex
}
```

**Sources:** [agent/robot/types/robot.go:12-36]()

### Execution Type Structure

```go
type Execution struct {
    ID          string
    MemberID    string
    TeamID      string
    TriggerType TriggerType // clock | human | event
    StartTime   time.Time
    Status      ExecStatus
    Phase       Phase
    JobID       string // Mapped to job.Job
    
    // Trigger input
    Input *TriggerInput
    
    // Phase outputs
    Inspiration *InspirationReport // P0: markdown
    Goals       *Goals             // P1: markdown + delivery target
    Tasks       []Task             // P2: structured tasks
    Current     *CurrentState      // Current executing state
    Results     []TaskResult       // P3: task results
    Delivery    *DeliveryResult    // P4: delivery result
    Learning    []LearningEntry    // P5: KB entries
    
    // Runtime
    ctx    context.Context
    cancel context.CancelFunc
    robot  *Robot
}
```

**Sources:** [agent/robot/types/robot.go:118-151]()

### Trigger System

All trigger types flow through the Manager:

| Trigger Type | Handler | When | Input |
|--------------|---------|------|-------|
| `clock` | `Manager.Tick()` | Timer (times/interval/daemon) | `ClockContext` with time markers |
| `human` | `Manager.Intervene()` | Manual action | `InterveneRequest` with action and messages |
| `event` | `Manager.HandleEvent()` | Webhook/DB change | `EventRequest` with source and data |

**Clock Modes:**

```go
type ClockMode string

const (
    ClockTimes    ClockMode = "times"    // Specific times: ["09:00", "17:00"]
    ClockInterval ClockMode = "interval" // Every X: "30m", "1h"
    ClockDaemon   ClockMode = "daemon"   // Continuous restart
)
```

**ClockContext Structure:**

```go
type ClockContext struct {
    Now          time.Time
    Hour         int    // 0-23
    DayOfWeek    string // Monday, Tuesday...
    DayOfMonth   int    // 1-31
    IsWeekend    bool
    IsMonthStart bool   // 1st-3rd day
    IsMonthEnd   bool   // Last 3 days
    IsQuarterEnd bool
    Timezone     string
}
```

**Sources:** [agent/robot/types/enums.go:22-30](), [agent/robot/types/inspiration.go](), [agent/robot/DESIGN.md:189-204]()

---

## Six-Phase Execution Pipeline

The robot execution follows a structured 6-phase pipeline where each phase feeds into the next:

```mermaid
graph LR
    P0["P0: Inspiration<br/>(Clock Only)<br/>inspiratiion.go"]
    P1["P1: Goals<br/>(Always)<br/>goals.go"]
    P2["P2: Tasks<br/>(Always)<br/>tasks.go"]
    P3["P3: Run<br/>(Always)<br/>run.go"]
    P4["P4: Delivery<br/>(Always)<br/>delivery.go"]
    P5["P5: Learning<br/>(Always)<br/>learning.go"]
    
    Trigger{{"Trigger Type"}}
    
    Trigger -->|Clock| P0
    Trigger -->|Human/Event| P1
    
    P0 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
```

**Sources:** [agent/robot/DESIGN.md:250-268](), [agent/robot/executor/standard/]()

### P0: Inspiration (Clock Only)

Analyzes clock context and generates an inspiration report for goal generation.

**Purpose:** Help the robot understand "what time it is" and decide what to do (e.g., 5pm Friday → weekly report).

**Input:**
- `ClockContext`: Time markers (hour, day, weekend, month-end, etc.)
- Robot identity and past context

**Output:**
```go
type InspirationReport struct {
    Clock   *ClockContext `json:"clock"`
    Content string        `json:"content"` // Markdown report
}
```

**Markdown sections:**
- Summary
- Highlights (with priority markers)
- Opportunities
- Risks
- Pending items

**Sources:** [agent/robot/executor/standard/inspiration.go](), [agent/robot/types/inspiration.go](), [agent/robot/DESIGN.md:269-306]()

### P1: Goals

Generates prioritized goals based on inspiration report (clock) or trigger input (human/event).

**Input:**
- **Clock trigger**: `InspirationReport` with clock context
- **Human/Event trigger**: `TriggerInput` with messages or event data

**Output:**
```go
type Goals struct {
    Content  string          `json:"content"`  // Markdown with priorities
    Delivery *DeliveryTarget `json:"delivery"` // Where to send results
}

type DeliveryTarget struct {
    Type       DeliveryType // email | webhook | process
    Recipients []string
    Format     string // markdown | html | json
    Template   string
    Options    map[string]interface{}
}
```

**Example Goals Markdown:**
```markdown
## Goals
1. [High] Analyze sales data and identify trends
   - Reason: Sales up 50%, need to understand why

2. [Normal] Prepare weekly report for manager
   - Reason: Friday 5pm, weekly report due

3. [Low] Update CRM with new leads
   - Reason: 3 pending leads from yesterday
```

**Sources:** [agent/robot/executor/standard/goals.go](), [agent/robot/types/robot.go:198-212](), [agent/robot/DESIGN.md:307-346]()

### P2: Tasks

Breaks goals into structured, executable tasks with validation criteria.

**Input:**
- `Goals` markdown
- Available resources (agents, MCP tools, processes)
- Delivery target from P1

**Output:**
```go
type Task struct {
    ID              string
    Messages        []context.Message // Original input (multimodal)
    GoalRef         string            // "Goal 1", "Goal 2"
    Source          TaskSource        // auto | human | event
    ExecutorType    ExecutorType      // assistant | mcp | process
    ExecutorID      string            // Agent ID or tool name
    Args            []any
    Order           int               // Execution sequence
    
    // Validation (used in P3)
    ExpectedOutput  string   // Semantic description
    ValidationRules []string // Specific checks
}
```

**Executor Types:**

| Type | ExecutorID Format | Example |
|------|-------------------|---------|
| `assistant` | Agent ID | `experts.text-writer` |
| `mcp` | `clientID.toolName` | `filesystem.read_file` |
| `process` | Process name | `models.user.Find` |

**Sources:** [agent/robot/executor/standard/tasks.go](), [agent/robot/types/robot.go:214-237](), [agent/robot/DESIGN.md:347-367]()

### P3: Run (Core Execution)

Executes tasks with multi-turn conversation and two-layer validation.

#### Architecture

```mermaid
graph TB
    subgraph "run.go - Main Loop"
        RunExecution["RunExecution()<br/>Sequential Task Execution"]
        Config["RunConfig<br/>ContinueOnFailure<br/>ValidationThreshold<br/>MaxTurnsPerTask"]
    end
    
    subgraph "runner.go - Task Executor"
        Runner["Runner<br/>Multi-turn Conversation"]
        ExecuteWithRetry["ExecuteWithRetry()<br/>Retry Loop"]
        BuildContext["BuildTaskContext()<br/>Include Previous Results"]
        ExecuteTask["Execute Task<br/>Assistant/MCP/Process"]
    end
    
    subgraph "validator.go - Two-Layer Validation"
        Validator["Validator"]
        Layer1["Layer 1: Rule-based<br/>yao/assert"]
        Layer2["Layer 2: Semantic<br/>Validation Agent"]
        Determine["Determine State<br/>Complete/NeedReply/ReplyContent"]
    end
    
    subgraph "yao/assert - Universal Assertions"
        Asserter["Asserter<br/>8 Assertion Types"]
        RuleTypes["equals, contains, regex,<br/>json_path, type, script, agent"]
    end
    
    RunExecution --> Runner
    Runner --> ExecuteWithRetry
    ExecuteWithRetry --> BuildContext
    ExecuteWithRetry --> ExecuteTask
    ExecuteWithRetry --> Validator
    
    Validator --> Layer1
    Validator --> Layer2
    Layer1 --> Asserter
    Layer2 --> Determine
    Determine --> ExecuteWithRetry
    
    style RunExecution fill:#e1f5ff
    style Validator fill:#fff4e1
    style Asserter fill:#e8f5e9
```

**Sources:** [agent/robot/executor/standard/run.go:1-125](), [agent/robot/executor/standard/runner.go](), [agent/robot/executor/standard/validator.go]()

#### Run Configuration

```go
type RunConfig struct {
    ContinueOnFailure   bool    // Continue even if task fails (default: false)
    ValidationThreshold float64 // Min score to pass (default: 0.6)
    MaxTurnsPerTask     int     // Max conversation turns (default: 10)
}
```

**Sources:** [agent/robot/executor/standard/run.go:11-32]()

#### Multi-Turn Conversation Flow

For assistant tasks, P3 uses intelligent conversation continuation:

1. **Call** assistant and get result
2. **Validate** result (two-layer validation)
3. **Check** if expected result is obtained (`Complete`)
4. **Reply** if validation indicates need for clarification (`NeedReply`)
5. **Repeat** until complete or max turns exceeded

```mermaid
sequenceDiagram
    participant Runner
    participant Assistant
    participant Validator
    participant Agent as "Validation Agent"
    
    loop Until Complete or MaxTurns
        Runner->>Assistant: ExecuteAssistantWithMultiTurn()
        Assistant-->>Runner: Result
        
        Runner->>Validator: ValidateWithContext()
        Validator->>Validator: Layer 1 (Rule-based)
        Validator->>Agent: Layer 2 (Semantic)
        Agent-->>Validator: ValidationResult
        Validator-->>Runner: Complete, NeedReply, ReplyContent
        
        alt Complete
            Runner->>Runner: Task Success
        else NeedReply
            Runner->>Assistant: Continue with ReplyContent
        end
    end
```

**Sources:** [agent/robot/executor/standard/runner.go](), [agent/robot/DESIGN.md:408-473]()

#### Two-Layer Validation

```go
type ValidationResult struct {
    // Basic validation
    Passed      bool     // Overall validation passed
    Score       float64  // 0-1 confidence score
    Issues      []string // What failed
    Suggestions []string // How to improve
    Details     string   // Detailed report (markdown)
    
    // Multi-turn conversation control
    Complete     bool   // Expected result obtained
    NeedReply    bool   // Continue conversation
    ReplyContent string // Content for next turn
}
```

**Layer 1: Rule-based (yao/assert)**

Uses deterministic assertions for fast validation:

| Type | Description | Example |
|------|-------------|---------|
| `equals` | Exact match | `{"type": "equals", "value": "success"}` |
| `contains` | Substring check | `{"type": "contains", "value": "total"}` |
| `not_contains` | Negative check | `{"type": "not_contains", "value": "error"}` |
| `json_path` | JSON path extraction | `{"type": "json_path", "path": "data.count", "value": 10}` |
| `regex` | Pattern match | `{"type": "regex", "value": "^[A-Z].*"}` |
| `type` | Type checking | `{"type": "type", "value": "array"}` |
| `script` | Custom script | `{"type": "script", "script": "scripts.validate"}` |
| `agent` | AI validation | `{"type": "agent", "use": "validator"}` |

**Layer 2: Semantic (Validation Agent)**

Uses `robot.validation` agent to understand semantic meaning and determine if expected output is obtained.

**Sources:** [agent/robot/executor/standard/validator.go](), [assert/asserter.go:1-300](), [agent/robot/types/robot.go:252-264]()

#### Task Dependency

Previous task results are automatically passed as context to subsequent tasks:

```go
func (r *Runner) BuildTaskContext(exec *Execution, taskIndex int) string {
    if taskIndex == 0 {
        return "" // First task has no context
    }
    
    // Format previous results as context
    return r.FormatPreviousResultsAsContext(exec.Results[:taskIndex])
}
```

**Sources:** [agent/robot/executor/standard/runner.go](), [agent/robot/DESIGN.md:420]()

### P4: Delivery

Generates delivery content and pushes to Delivery Center for multi-channel distribution.

**Architecture:** Agent generates content only; Delivery Center decides channels based on robot/user preferences.

```mermaid
graph TB
    DeliveryAgent["P4 Delivery Agent<br/>delivery.go"]
    DeliveryRequest["DeliveryRequest<br/>Content + Context"]
    DeliveryCenter["Delivery Center<br/>(internal)"]
    
    Preferences["Robot Delivery Preferences<br/>Config.Delivery"]
    
    Email["Email Delivery<br/>yao/messenger"]
    Webhook["Webhook Delivery<br/>HTTP POST"]
    Process["Process Delivery<br/>Yao Process"]
    
    DeliveryAgent --> DeliveryRequest
    DeliveryRequest --> DeliveryCenter
    
    DeliveryCenter --> Preferences
    Preferences --> Email
    Preferences --> Webhook
    Preferences --> Process
```

**Content Structure:**

```go
type DeliveryContent struct {
    Summary     string               `json:"summary"`     // 1-2 sentence summary
    Body        string               `json:"body"`        // Full markdown report
    Attachments []DeliveryAttachment `json:"attachments"` // Task outputs
}

type DeliveryAttachment struct {
    Title       string `json:"title"`       // Human-readable title
    Description string `json:"description"` // What this artifact is
    TaskID      string `json:"task_id"`     // Which task produced this
    File        string `json:"file"`        // Wrapper: __<uploader>://<fileID>
}
```

**Delivery Preferences (from Config):**

```go
type DeliveryPreferences struct {
    Email   *EmailPreference   // Email targets and templates
    Webhook *WebhookPreference // Webhook URLs and auth
    Process *ProcessPreference // Yao processes to call
}
```

**Sources:** [agent/robot/executor/standard/delivery.go](), [agent/robot/types/robot.go:266-360](), [agent/robot/DESIGN.md:492-589]()

### P5: Learning

Summarizes execution and saves insights to knowledge base.

**Purpose:** Extract learnings from execution for future reference and continuous improvement.

**Input:**
- Full execution context (P0-P4 results)
- Task results and validation
- Delivery outcomes

**Output:**
```go
type LearningEntry struct {
    Type     LearningType `json:"type"`     // execution | feedback | insight
    Content  string       `json:"content"`  // Markdown summary
    Tags     []string     `json:"tags"`     // For retrieval
    Metadata map[string]interface{} `json:"metadata"`
}
```

**Learning Types:**

| Type | Description | Use Case |
|------|-------------|----------|
| `execution` | Execution summary | What was done, results |
| `feedback` | User feedback | Corrections, improvements |
| `insight` | Extracted patterns | Trends, best practices |

**Storage:** Saved to robot's private KB collection (`kb.robot.<member_id>`)

**Sources:** [agent/robot/executor/standard/learning.go](), [agent/robot/types/robot.go:362-375](), [agent/robot/DESIGN.md:590-632]()

---

## Executor Modes

The executor supports multiple execution modes for different use cases:

```mermaid
graph TB
    Factory["Executor Factory<br/>executor.go"]
    
    Standard["Standard Executor<br/>(executor/standard/)<br/>Real Agent Calls"]
    DryRun["DryRun Executor<br/>(executor/dryrun/)<br/>Simulated Execution"]
    Sandbox["Sandbox Executor<br/>(executor/sandbox/)<br/>NOT IMPLEMENTED"]
    
    Factory -->|"New()"| Standard
    Factory -->|"NewDryRun()"| DryRun
    Factory -->|"NewWithMode()"| Sandbox
    
    Standard --> RealLLM["Real LLM Calls<br/>Job Integration<br/>Full Validation"]
    DryRun --> Simulated["Simulated Phases<br/>No LLM Calls<br/>Callback-driven"]
    Sandbox --> NotImpl["Requires Container<br/>Docker/gVisor/Firecracker"]
    
    style Standard fill:#e8f5e9
    style DryRun fill:#fff4e1
    style Sandbox fill:#ffebee
```

| Mode | Use Case | Status |
|------|----------|--------|
| **Standard** | Production with real Agent calls | ✅ Implemented |
| **DryRun** | Tests, demos, scheduling tests | ✅ Implemented |
| **Sandbox** | Container-isolated execution | ⬜ Not Implemented |

**Standard Mode:**
- Real LLM API calls to configured agents
- Full Job system integration for monitoring
- Complete phase execution with validation
- Production use

**DryRun Mode:**
- No LLM API calls (cost-free)
- Callback-driven simulation
- Used for unit tests and integration tests
- Fast execution for scheduling/concurrency tests

**Sandbox Mode (Future):**
- Container-level isolation required
- For untrusted robot configurations
- Resource-limited execution
- Multi-tenant security

**Sources:** [agent/robot/executor/executor.go](), [agent/robot/executor/standard/executor.go](), [agent/robot/executor/dryrun/executor.go](), [agent/robot/DESIGN.md:82-106]()

---

## Concurrency and Quota Management

The robot system implements two-level quota management to prevent resource exhaustion:

```mermaid
graph TB
    subgraph "Global Pool Limit"
        Pool["Worker Pool<br/>Default: 10 workers<br/>Max Queue: 100"]
    end
    
    subgraph "Per-Robot Limits"
        Robot1["Robot 1<br/>Max: 3<br/>Running: 2 ✓"]
        Robot2["Robot 2<br/>Max: 2<br/>Running: 2 (full)"]
        Robot3["Robot 3<br/>Max: 3<br/>Running: 1 ✓"]
    end
    
    Pool --> Robot1
    Pool --> Robot2
    Pool --> Robot3
    
    Robot1 --> Exec1["Execution 1"]
    Robot1 --> Exec2["Execution 2"]
    Robot2 --> Exec3["Execution 3"]
    Robot2 --> Exec4["Execution 4"]
    Robot3 --> Exec5["Execution 5"]
```

**Global Pool:**
- Fixed number of worker goroutines (default: 10)
- Priority queue for pending executions
- Configurable via `pool.NewWithConfig()`

**Per-Robot Quota:**
- Each robot has max concurrent executions (default: 2)
- Atomic check-and-acquire via `TryAcquireSlot()`
- Prevents single robot monopolizing resources

**Priority Calculation:**
```
Priority = Robot.Priority × 1000 + Trigger.Priority × 100 + WaitTime
```

**Sources:** [agent/robot/pool/pool.go](), [agent/robot/types/robot.go:38-116](), [agent/robot/DESIGN.md:206-221]()

### TryAcquireSlot() - Atomic Quota Check

```go
func (r *Robot) TryAcquireSlot(exec *Execution) bool {
    r.execMu.Lock()
    defer r.execMu.Unlock()
    
    maxQuota := 2 // default
    if r.Config != nil {
        maxQuota = r.Config.Quota.GetMax()
    }
    
    if len(r.executions) >= maxQuota {
        return false // quota full
    }
    
    // Reserve slot by adding execution
    if r.executions == nil {
        r.executions = make(map[string]*Execution)
    }
    r.executions[exec.ID] = exec
    return true
}
```

**Sources:** [agent/robot/types/robot.go:49-73]()

---

## Job System Integration

Each robot execution is mapped to a `job.Job` for unified monitoring:

```mermaid
graph LR
    Execution["Execution<br/>(types/robot.go)"]
    Job["job.Execution<br/>(yao/job)"]
    
    Execution -->|"1:1 mapping"| Job
    
    Job --> JobID["job_id:<br/>robot_exec_{execID}"]
    Job --> Category["category:<br/>Autonomous Robot"]
    Job --> Progress["Progress:<br/>10% → 25% → 40% → 60% → 80% → 95%"]
    Job --> Logs["Logs:<br/>Phase-specific messages"]
```

**Job Creation:**

```go
func CreateExecution(exec *Execution, opts *CreateOptions) error {
    jobID := fmt.Sprintf("robot_exec_%s", exec.ID)
    
    job.Create(jobID, job.CreateParams{
        Category:  "Autonomous Robot", // Localized
        TeamID:    exec.TeamID,
        Metadata: map[string]interface{}{
            "member_id":    exec.MemberID,
            "trigger_type": exec.TriggerType,
            "display_name": robot.DisplayName,
        },
    })
}
```

**Progress Tracking:**

| Phase | Progress |
|-------|----------|
| Started | 10% |
| P0 Complete | 25% |
| P1 Complete | 40% |
| P2 Complete | 60% |
| P3 Complete | 80% |
| P4 Complete | 95% |
| P5 Complete | 100% |

**Log Messages:**

```go
job.LogPhaseStart(jobID, "P0: Inspiration", metadata)
job.LogPhaseEnd(jobID, "P0: Inspiration", duration)
job.LogTaskStart(jobID, taskID, taskName)
job.LogTaskEnd(jobID, taskID, result)
job.LogDelivery(jobID, deliveryType, recipients)
```

**Sources:** [agent/robot/job/execution.go](), [agent/robot/job/log.go](), [agent/robot/TODO.md:872-916]()

---

## Agent Testing Framework

The framework provides comprehensive testing capabilities for both assistants and robots.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Framework (agent/test/)"
        Framework["Test Framework V2<br/>DESIGN_V2.md"]
        Standard["Standard Mode<br/>Direct Assertions"]
        Dynamic["Dynamic Mode<br/>Simulator-driven"]
        Script["Script Mode<br/>Custom Tests"]
    end
    
    subgraph "Assertion System (yao/assert)"
        Asserter["Universal Asserter<br/>8 Types"]
        Rules["equals, contains, regex<br/>json_path, type<br/>script, agent"]
    end
    
    subgraph "Test Execution"
        Runner["Test Runner"]
        State["State Machine<br/>Simulator"]
        Analysis["Stability Analysis<br/>N-run validation"]
    end
    
    Framework --> Standard
    Framework --> Dynamic
    Framework --> Script
    
    Standard --> Asserter
    Dynamic --> State
    Script --> Runner
    
    State --> Analysis
    
    style Framework fill:#e8f5e9
    style Asserter fill:#fff4e1
    style State fill:#e1f5ff
```

**Sources:** [agent/test/DESIGN_V2.md:1-800](), [assert/asserter.go:1-300]()

### Test Modes

**Standard Mode:**
- Direct function calls with assertions
- Fast, deterministic
- Used for unit tests

**Dynamic Mode:**
- Simulator drives execution through states
- Tests complex scenarios (interrupts, errors, concurrent)
- Stability analysis with N-run validation

**Script Mode:**
- Custom test scripts in TypeScript
- Full control over test flow
- Access to all test utilities

**Sources:** [agent/test/DESIGN_V2.md]()

### Universal Assertion System

The `yao/assert` package provides 8 assertion types usable across the codebase:

```go
type Assertion struct {
    Type  string                 `json:"type"`  // Assertion type
    Value interface{}            `json:"value"` // Expected value
    Path  string                 `json:"path"`  // Optional: JSON path
    Use   string                 `json:"use"`   // Optional: agent/script ID
    // ... other fields
}
```

**Example Assertions:**

```json
// Type check
{"type": "type", "path": "data.count", "value": "number"}

// Contains check
{"type": "contains", "value": "success"}

// JSON path check
{"type": "json_path", "path": "data.items[0].id", "value": 123}

// Agent-based validation
{"type": "agent", "use": "validator", "instruction": "Check if output is valid"}
```

**Sources:** [assert/types.go](), [assert/asserter.go:1-300](), [agent/robot/executor/standard/validator.go]()

---

## API Integration

The framework provides three API forms for integration:

### Go API

```go
package api

// Assistant API
func Get(id string) (*Assistant, error)
func Stream(ctx *context.Context, assistantID string, messages []context.Message) (*context.Response, error)

// Robot API
func GetRobot(ctx *types.Context, memberID string) (*types.Robot, error)
func Trigger(ctx *types.Context, memberID string, req *TriggerRequest) (*TriggerResult, error)
func GetExecutions(ctx *types.Context, memberID string, query *ExecutionQuery) (*ExecutionResult, error)
```

**Sources:** [agent/assistant/load.go](), [agent/robot/api/api.go]()

### Process API

```go
// Yao Process registration
process.Register("assistant.Stream", processStream)
process.Register("robot.Trigger", processTrigger)
process.Register("robot.Executions", processExecutions)
process.Register("robot.Status", processStatus)
```

**Usage:**
```javascript
// In Yao scripts
const result = Process("assistant.Stream", "mohe", messages);
const trigger = Process("robot.Trigger", "mem_abc123", {
    type: "human",
    action: "task.add",
    messages: [{ role: "user", content: "Analyze sales data" }]
});
```

**Sources:** [agent/robot/api/process.go](), [agent/robot/TECHNICAL.md:330-423]()

### JSAPI (V8 Runtime)

```typescript
// Global object: assistant
const result = assistant.Stream("mohe", messages);

// Constructor: Robot (for specific robot instance)
const bot = new Robot("mem_abc123");
const state = bot.Status();
bot.Trigger({
    type: "human",
    action: "task.add",
    messages: [{ role: "user", content: "Prepare report" }]
});
const execs = bot.Executions({ status: "completed" });
```

**Sources:** [agent/robot/api/jsapi.go](), [agent/robot/TECHNICAL.md:425-743]()

---

## System Integration Points

The AI Agent Framework integrates with multiple Yao subsystems:

| Subsystem | Integration Point | Purpose |
|-----------|-------------------|---------|
| **User/Team** | `__yao.member` table | Robot members with `member_type='robot'` |
| **Job System** | `job.Execution` | Monitoring and progress tracking |
| **KB** | Qdrant/Neo4j | Knowledge base for search and learning |
| **MCP** | `mcp.Client` | Tool execution via Model Context Protocol |
| **Messenger** | `yao/messenger` | Email delivery for robot outputs |
| **Attachment** | `yao/attachment` | File handling in multimodal inputs |

**Sources:** [agent/robot/DESIGN.md:110-144](), [agent/assistant/agent.go](), [openapi/user/member.go]()

---

