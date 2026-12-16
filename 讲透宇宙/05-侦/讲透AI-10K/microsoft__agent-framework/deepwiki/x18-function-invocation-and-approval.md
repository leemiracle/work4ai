<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Function Invocation and Approval · fetched 2026-11-19 -->

# Function Invocation and Approval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/samples/02-agents/AgentProviders/foundry/Agent_Step12_Middleware/README.md](dotnet/samples/02-agents/AgentProviders/foundry/Agent_Step12_Middleware/README.md)
- [dotnet/samples/02-agents/Agents/Agent_Step11_Middleware/README.md](dotnet/samples/02-agents/Agents/Agent_Step11_Middleware/README.md)
- [dotnet/src/Microsoft.Agents.AI/FunctionInvocationContextExtensions.cs](dotnet/src/Microsoft.Agents.AI/FunctionInvocationContextExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI/FunctionInvocationDelegatingAgent.cs](dotnet/src/Microsoft.Agents.AI/FunctionInvocationDelegatingAgent.cs)
- [dotnet/src/Microsoft.Agents.AI/FunctionInvocationDelegatingAgentBuilderExtensions.cs](dotnet/src/Microsoft.Agents.AI/FunctionInvocationDelegatingAgentBuilderExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/AlwaysApproveToolApprovalResponseContent.cs](dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/AlwaysApproveToolApprovalResponseContent.cs)
- [dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgent.cs](dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgent.cs)
- [dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgentBuilderExtensions.cs](dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgentBuilderExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgentOptions.cs](dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgentOptions.cs)
- [dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalRequestContentExtensions.cs](dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalRequestContentExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalRule.cs](dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalRule.cs)
- [dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalState.cs](dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalState.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/FunctionInvocationDelegatingAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/FunctionInvocationDelegatingAgentTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/Harness/ToolApproval/ToolApprovalAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/Harness/ToolApproval/ToolApprovalAgentTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/Harness/ToolApproval/ToolApprovalRuleTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/Harness/ToolApproval/ToolApprovalRuleTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/TestAIAgent.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/TestAIAgent.cs)

</details>



This page explains the function invocation lifecycle, tool approval modes, human-in-the-loop patterns, and invocation limits across both .NET and Python implementations of the Microsoft Agent Framework.

## Purpose and Scope

Function invocation is the mechanism by which the framework coordinates tool calling between Large Language Models and executable code (such as `@tool` decorated functions in Python or `AIFunction` instances in .NET). This lifecycle covers detection of function calls, execution loops, error handling, invocation limits, and human-in-the-loop approval mechanisms.

Sources:
- `python/packages/core/agent_framework/_tools.py:109-116`
- `docs/specs/004-python-function-calling-loop.md:10-23`

---

## Function Invocation Lifecycle and Middleware

The framework manages tool invocation through middleware layers that wrap underlying chat clients or agents.

- **Python**: `FunctionInvocationLayer` intercepts calls to handle streaming and non-streaming responses, executing tool calls iteratively using dedicated loop handlers like `_get_response_with_function_invocation` and `_stream_response_with_function_invocation` [docs/specs/004-python-function-calling-loop.md:66-135]().
- **.NET**: `ChatClientAgent` orchestrates runs using `FunctionInvokingChatClient` from Microsoft.Extensions.AI, complemented by `FunctionInvocationDelegatingAgent` for custom callback interception [dotnet/src/Microsoft.Agents.AI/FunctionInvocationDelegatingAgent.cs:16-30]().

### Execution Flow: Natural Language to Code Entities

Title: Natural Language to Code Entity Execution Mapping

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserQuery["User Input Message"]
        ModelToolCall["LLM Requests Tool Execution (FunctionCallContent)"]
        ToolOutput["Tool Execution Output (FunctionResultContent)"]
    end

    subgraph "Code Entity Space"
        PythonFIL["FunctionInvocationLayer.get_response()"]
        DotNetFICC["FunctionInvokingChatClient"]
        DelegateAgent["FunctionInvocationDelegatingAgent.RunCoreAsync()"]
        ExecuteTool["AIFunction.InvokeAsync()"]
    end

    UserQuery --> PythonFIL
    UserQuery --> DotNetFICC
    PythonFIL --> ModelToolCall
    DotNetFICC --> ModelToolCall
    ModelToolCall --> DelegateAgent
    DelegateAgent --> ExecuteTool
    ExecuteTool --> ToolOutput
```

Sources:
- `dotnet/src/Microsoft.Agents.AI/FunctionInvocationDelegatingAgent.cs:16-71`
- `dotnet/src/Microsoft.Agents.AI/FunctionInvocationDelegatingAgentBuilderExtensions.cs:14-77`
- `python/packages/core/agent_framework/_tools.py:109-144`

### Python Function Calling Loop Sequence

Title: Python Function Calling Loop Sequence

```mermaid
flowchart TD
    Entry["FunctionInvocationLayer.get_response()"]
    Setup["Prepare middleware, options, session, budget state"]
    Mode{"stream?"}
    NonStream["_get_response_with_function_invocation(...)"]
    Stream["_stream_response_with_function_invocation(...)"]
    Resolve["_resolve_approval_responses(...)"]
    Model["Call model response"]
    Process["_process_model_function_calls(...)"]
    Execute["_execute_function_calls(...)"]
    More{"iteration budget remains?"}
    Output["Return ChatResponse or complete ResponseStream"]

    Entry --> Setup --> Mode
    Mode -- no --> NonStream
    Mode -- yes --> Stream
    NonStream --> Resolve
    Stream --> Resolve
    Resolve --> Model --> Process --> Execute
    Execute --> More
    More -- yes --> Model
    More -- no --> Output
```

Sources:
- `docs/specs/004-python-function-calling-loop.md:76-123`

---

## Approval Workflow and Human-in-the-Loop Patterns

When tools require human consent or validation before running, the framework uses approval request and response content types stored within session state bags.

### .NET and Python Approval Architecture

- **Python**: Utilizes `_bind_approval_responses_to_pending_requests` and session-backed approval state keys (`_tool_approval`, `_pending_approval_requests`) to securely bind user decisions back to original occurrence-aware function call IDs [python/packages/core/tests/core/test_function_invocation_logic.py:122-193]().
- **.NET**: Specialized chat client decorators and harness agents manage approval flows:
  - `ApprovalResponseBindingChatClient`: Intercepts outbound `ToolApprovalRequestContent` items and records them in session state. On inbound requests, validates `ToolApprovalResponseContent` to prevent forged approvals.
  - `ToolApprovalAgent`: A delegating agent middleware (`ToolApprovalAgent`) that implements standing rules (`ToolApprovalRule`), auto-approvals, and queues multiple approval requests [dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgent.cs:61-120]().
  - `AlwaysApproveToolApprovalResponseContent`: Wraps responses to record standing rules via `ToolApprovalRequestContentExtensions` [dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/AlwaysApproveToolApprovalResponseContent.cs:31-69]().

### Approval Architecture: Natural Language to Code Entities

Title: Tool Approval Natural Language to Code Entity Flow

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        ApprovalPrompt["User Prompt for Sensitive Tool Execution"]
        UserConsent["User Approval or Rejection Decision"]
    end

    subgraph "Code Entity Space"
        AgentMiddleware["ToolApprovalAgent.RunCoreAsync()"]
        AlwaysApprove["AlwaysApproveToolApprovalResponseContent"]
        RuleStore["ToolApprovalRule Stored in AgentSessionStateBag"]
        AutoApproveEngine["ToolAutoApprovalRuleContext Evaluation"]
    end

    ApprovalPrompt --> AgentMiddleware
    AgentMiddleware --> AutoApproveEngine
    AutoApproveEngine -- "No Rule" --> UserConsent
    UserConsent --> AlwaysApprove
    AlwaysApprove --> RuleStore
    RuleStore --> AgentMiddleware
```

Sources:
- `dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgent.cs:61-120`
- `dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/AlwaysApproveToolApprovalResponseContent.cs:31-69`
- `dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalRule.cs:30-50`

### Approval Binding Sequence

Title: Approval Binding Sequence

```mermaid
sequenceDiagram
    participant Caller as "Caller / User"
    participant BindingClient as "ApprovalResponseBindingChatClient / _bind_approval_responses_to_pending_requests"
    participant StateBag as "AgentSession / StateBag"
    participant FICC as "FunctionInvokingChatClient / FunctionInvocationLayer"

    BindingClient->>StateBag: "Record pending ToolApprovalRequestContent"
    Caller->>BindingClient: "Send ToolApprovalResponseContent / AlwaysApproveToolApprovalResponseContent"
    BindingClient->>StateBag: "Lookup and validate pending request ID"
    StateBag-->>BindingClient: "Match original FunctionCallContent"
    BindingClient->>FICC: "Forward bound ToolApprovalResponseContent"
    Note over FICC: "Execute tool if approved, or skip if rejected"
```

Sources:
- `python/packages/core/agent_framework/_tools.py:112-140`
- `python/packages/core/tests/core/test_function_invocation_logic.py:122-193`
- `dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgent.cs:61-120`

---

## Content Types in Invocation and Approval

The framework relies on a robust content type model to represent tool operations across language boundaries:

| Content Type | Purpose | Key Attributes |
|---|---|---|
| `FunctionCallContent` / `AIFunctionCall` | Represents a request from the LLM to invoke a tool. | `call_id`, `name`, `arguments` |
| `FunctionResultContent` / `AIFunctionResult` | Encapsulates the output or error resulting from tool execution. | `call_id`, `result`, `error` |
| `ToolApprovalRequestContent` | Signals that a tool call requires explicit human approval. | `id`, `function_call` |
| `ToolApprovalResponseContent` / `AlwaysApproveToolApprovalResponseContent` | Carries the user's approval or rejection decision and standing rules. | `id`, `approved`, `function_call`, `AlwaysApproveTool`, `AlwaysApproveToolWithArguments` [dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/AlwaysApproveToolApprovalResponseContent.cs:31-69]() |

Sources:
- `python/packages/core/tests/core/test_function_invocation_logic.py:68-78`
- `python/packages/core/agent_framework/_tools.py:122-140`
- `dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/AlwaysApproveToolApprovalResponseContent.cs:31-69`

---

## Configuration and Invocation Limits

To prevent infinite loops and runaway costs, the framework enforces strict iteration and error limits:
- **Max Iterations**: Bounds the number of consecutive function invocation turns per run (`DEFAULT_MAX_ITERATIONS = 40`) [python/packages/core/agent_framework/_tools.py:109-109]().
- **Max Auto-Approval Iterations**: Bounded by `ToolApprovalAgentOptions.MaxAutoApprovalIterations` (defaulting to `ToolApprovalAgent.DefaultMaxAutoApprovalIterations = 40`) to control re-invocations when auto-approving tools [dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgent.cs:61-91]().
- **Max Consecutive Errors**: Limits consecutive tool execution errors (`DEFAULT_MAX_CONSECUTIVE_ERRORS_PER_REQUEST = 3`) [python/packages/core/agent_framework/_tools.py:110-110]().
- **Invocation Fallback**: Returns a deterministic fallback text when limits are reached (`_FUNCTION_INVOCATION_LIMIT_FALLBACK_TEXT`) [python/packages/core/agent_framework/_tools.py:141-143]().

Sources:
- `python/packages/core/agent_framework/_tools.py:109-110`
- `python/packages/core/agent_framework/_tools.py:141-143`
- `dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgent.cs:61-91`
- `dotnet/src/Microsoft.Agents.AI/Harness/ToolApproval/ToolApprovalAgentOptions.cs:13-68`

---

## Observability

The function invocation lifecycle is fully instrumented with OpenTelemetry tracing and metrics:
- Tool execution durations are recorded via metric histograms and spans.
- Tracing helpers (`get_function_span`) capture operation attributes like `gen_ai.operation.name`, `gen_ai.tool.name`, `gen_ai.tool.call.id`, and `gen_ai.tool.description` [python/packages/core/tests/core/test_observability.py:116-141]().

Sources:
- `python/packages/core/agent_framework/observability.py:116-141`
- `python/packages/core/tests/core/test_observability.py:116-168`

---

