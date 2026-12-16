<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · extra page Safety, Limits and Retry Middleware · fetched 2026-11-13 -->

# Safety, Limits and Retry Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain_v1/langchain/agents/middleware/_execution.py](libs/langchain_v1/langchain/agents/middleware/_execution.py)
- [libs/langchain_v1/langchain/agents/middleware/_redaction.py](libs/langchain_v1/langchain/agents/middleware/_redaction.py)
- [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py](libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py)
- [libs/langchain_v1/langchain/agents/middleware/model_call_limit.py](libs/langchain_v1/langchain/agents/middleware/model_call_limit.py)
- [libs/langchain_v1/langchain/agents/middleware/pii.py](libs/langchain_v1/langchain/agents/middleware/pii.py)
- [libs/langchain_v1/langchain/agents/middleware/shell_tool.py](libs/langchain_v1/langchain/agents/middleware/shell_tool.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py](libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py)
- [libs/langchain_v1/tests/integration_tests/agents/middleware/__init__.py](libs/langchain_v1/tests/integration_tests/agents/middleware/__init__.py)
- [libs/langchain_v1/tests/integration_tests/agents/middleware/test_human_in_the_loop_integration.py](libs/langchain_v1/tests/integration_tests/agents/middleware/test_human_in_the_loop_integration.py)
- [libs/langchain_v1/tests/integration_tests/agents/middleware/test_shell_tool_integration.py](libs/langchain_v1/tests/integration_tests/agents/middleware/test_shell_tool_integration.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_internal_call_transformer.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_internal_call_transformer.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_transformers.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_transformers.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_human_in_the_loop.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_human_in_the_loop.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_pii.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_pii.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_execution_policies.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_execution_policies.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_tool.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_tool.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware_typing/test_middleware_backwards_compat.py](libs/langchain_v1/tests/unit_tests/agents/middleware_typing/test_middleware_backwards_compat.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware_typing/test_middleware_typing.py](libs/langchain_v1/tests/unit_tests/agents/middleware_typing/test_middleware_typing.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_agent_streaming.py](libs/langchain_v1/tests/unit_tests/agents/test_agent_streaming.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_subagent_transformer.py](libs/langchain_v1/tests/unit_tests/agents/test_subagent_transformer.py)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details of safety, execution governance, call limiting, and retry middlewares within the LangGraph-based LangChain v1 agent framework (`libs/langchain_v1/langchain/agents/middleware/`) [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:1](). These components ensure controlled execution, human verification, secure environment isolation, resource quota enforcement, and fault-tolerant retry handling for both model and tool interactions.

---

## 1. Human-in-the-Loop Middleware (`HumanInTheLoopMiddleware`)

The `HumanInTheLoopMiddleware` inspects model-generated tool calls and pauses execution using LangGraph's `interrupt()` primitive when actions match pre-configured review rules [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:1](). It enables a human overseer to approve, edit, reject, or respond on behalf of a tool call before its execution, providing an essential safety control to avoid undesired or unsafe operations.

### Architecture and Decision Flow
When an agent generates tool calls (via `AIMessage.tool_calls`), this middleware checks each call against review configurations. If a call matches conditions for human review, execution is suspended and request structures are sent externally using the `interrupt()` system call. This allows external human interventions to be received asynchronously.

The mechanism supports four decision types:
- **approve**: Proceed with the original tool call [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:115-120]().
- **edit**: Replace the tool call's name or arguments with reviewer-specified edits [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:122-133]().
- **reject**: Stop execution of the tool call with optional rejection messages [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:135-148]().
- **respond**: Return a synthetic successful tool message representing a direct human answer, skipping actual execution [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:150-163]().

Title: Human-in-the-Loop Decision Flow
```mermaid
graph TD
    A["AIMessage with ToolCalls"] --> B["HumanInTheLoopMiddleware.after_model"]
    B --> C{"Does ToolCall require HITL?"}
    C -- "Yes" --> D["langgraph.types.interrupt(HITLRequest)"]
    D --> E["Human Reviewer provides HITLResponse"]
    E --> F{"Decision Type?"}
    F -- "approve" --> G["Execute Original Tool Call"]
    F -- "edit" --> H["Replace ToolCall with edited Action"]
    F -- "reject" --> I["Inject rejection ToolMessage into message stream"]
    F -- "respond" --> J["Return synthetic ToolMessage (success with message)"]
    C -- "No" --> G
```
Sources: [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:1-213]()

---

## 2. Persistent Shell Tool and Execution Policies

The `ShellToolMiddleware` exposes a persistent POSIX shell session as a stateful tool to agents, allowing sequences of shell commands executed within a controlled isolated environment with resource constraints and output redaction [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:1-212](). This facilitates flexible system interactions while preserving agent safety and environment reproducibility.

### Component Architecture: Natural Language to Code Entities

Title: Shell Tool and Policy Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NC1["PersistentTerminalSession"]
        NC2["ExecutionAndResourceIsolationPolicy"]
        NC3["PIIRedactionAndOutputFiltering"]
    end

    subgraph CodeEntitySpace
        CE1["ShellSession"]
        CE2["HostExecutionPolicy_DockerExecutionPolicy_CodexSandboxExecutionPolicy"]
        CE3["RedactionRule_ResolvedRedactionRule"]
        CE4["ShellToolMiddleware"]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
    NC1 --> CE4
    NC2 --> CE4
    NC3 --> CE4
```
Sources: [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:28-125](), [libs/langchain_v1/langchain/agents/middleware/_redaction.py:35-40]()

### ShellSession and Execution Flow
- The `ShellSession` object maintains a shell subprocess launched inside the configured workspace directory [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:125-146]().
- It manages standard input/output streams via threads that asynchronously enqueue text output [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:147-185]().
- Commands are sent sequentially, preserving shell state (e.g., environment variables and current directory).
- The session supports stop, restart, and cleanup lifecycle methods to maintain robust control [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:186-212]().

### Execution Policies
Shell execution dispatch delegates to selected `BaseExecutionPolicy` subclasses implementing environment sandboxing and resource limits:
- **HostExecutionPolicy**: Enforces CPU time and memory limits on the shell subprocess via system calls, ensuring resource capping at OS level [libs/langchain_v1/langchain/agents/middleware/_execution.py:92-110]().
- **DockerExecutionPolicy**: Runs commands inside Docker containers to isolate runtime environments [libs/langchain_v1/langchain/agents/middleware/_execution.py:1-385]().
- **CodexSandboxExecutionPolicy**: Spawns commands inside Codex CLI sandbox, if available [libs/langchain_v1/langchain/agents/middleware/_execution.py:1-385]().

### Redaction Rules
The middleware applies a chain of `RedactionRule` filters that detect sensitive PII patterns in shell outputs (e.g., emails), replacing matches with tagged placeholders prior to returning stdout to agents [libs/langchain_v1/langchain/agents/middleware/_redaction.py:35-40]().

Sources: [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:1-212](), [libs/langchain_v1/langchain/agents/middleware/_execution.py:92-110](), [libs/langchain_v1/langchain/agents/middleware/_redaction.py:35-40]()

---

## 3. Call Limit Middlewares

To limit runaway or excessive agent calls, two complementary call limiting middlewares enforce quotas on both tool and model invocations, tracking usage carefully per thread and per agent run.

### 3.1 Tool Call Limit Middleware (`ToolCallLimitMiddleware`)
- Tracks the count of tool calls by tool name and globally, with separate counts persisted for the current thread (`thread_tool_call_count`) and current run (`run_tool_call_count`) [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:36-50]().
- Supports configurable `exit_behavior` on limit breaches:
  - `'continue'`: Block further calls to exceeded tools by returning an error `ToolMessage` but continue running other tools [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:23-33]().
  - `'error'`: Raise a `ToolCallLimitExceededError` exception, halting execution [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:23-33]().
  - `'end'`: Immediately stop the agent, injecting error and AI messages describing limit violation [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:23-33]().

### 3.2 Model Call Limit Middleware (`ModelCallLimitMiddleware`)
- Limits the number of LLM invocation calls during agent execution, tracking `thread_model_call_count` and `run_model_call_count` state keys [libs/langchain_v1/langchain/agents/middleware/model_call_limit.py:24-34]().
- Configurable maximum counts and exit behavior (`'end'` or `'error'`) determine if execution gracefully stops with an AI message or throws an exception on breaches [libs/langchain_v1/langchain/agents/middleware/model_call_limit.py:94-167]().

Sources: [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:1-178](), [libs/langchain_v1/langchain/agents/middleware/model_call_limit.py:1-190]()

---

## 4. Retry Middlewares and Error Resilience

Retries provide robustness for transient errors during tool or model calls.

### Component Architecture: Limits and Retries Natural Language to Code Entities

Title: Limits and Retries Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        LNC1["RunQuotaAndThreadCallLimiting"]
        LNC2["TransientFailureRecoveryAndExponentialBackoff"]
    end

    subgraph CodeEntitySpace
        LCE1["ToolCallLimitMiddleware_ModelCallLimitMiddleware"]
        LCE2["ToolRetryMiddleware_ModelRetryMiddleware"]
        LCE3["_retry.calculate_delay_validate_retry_params"]
    end

    LNC1 --> LCE1
    LNC2 --> LCE2
    LNC2 --> LCE3
```
Sources: [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:1-50](), [libs/langchain_v1/langchain/agents/middleware/tool_retry.py:1-421](), [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-201]()

### General Retry Control Flow

Title: Retry Control Flow
```mermaid
graph TD
    A["CallableRequest"] --> B{"ExceptionRaised?"}
    B -- "No" --> C["ReturnSuccessfulResult"]
    B -- "Yes" --> D["_retry.should_retry_exception"]
    D -- "MatchesRetryOn" --> E{"RetryAttempts < max_retries?"}
    E -- "Yes" --> F["_retry.calculate_delay"]
    F --> G["WaitAsyncSleep"]
    G --> A
    E -- "No" --> H["_retry.on_failure"]
    H -- "continue" --> I["ReturnErrorMessage"]
    H -- "error" --> J["RaiseException"]
    D -- "NoMatch" --> J
```
Sources: [libs/langchain_v1/langchain/agents/middleware/tool_retry.py:1-421](), [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-201]()

### Implementations
- `ToolRetryMiddleware` applies retry logic around tool execution [libs/langchain_v1/langchain/agents/middleware/tool_retry.py:32-131]()
- `ModelRetryMiddleware` applies retry logic around language model invocation [libs/langchain_v1/langchain/agents/middleware/model_retry.py:33-114]()

Sources: [libs/langchain_v1/langchain/agents/middleware/tool_retry.py:1-421](), [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-201]()

---

## Summary Table of Middleware Roles

| Middleware Name | Role | Enforced Limits | Key Classes / Functions |
|---|---|---|---|
| `HumanInTheLoopMiddleware` | Human feedback gate before tool calls | None (conditional interrupt) | `HumanInTheLoopMiddleware`, `interrupt()` |
| `ShellToolMiddleware` | Persistent shell tool with execution policies | Resource/time limits by policy | `ShellSession`, `HostExecutionPolicy`, `DockerExecutionPolicy` |
| `ToolCallLimitMiddleware` | Limits execution count of tool calls | Thread and run call counts | `ToolCallLimitMiddleware`, `ToolCallLimitState` |
| `ModelCallLimitMiddleware` | Limits LLM round-trip calls | Thread and run call counts | `ModelCallLimitMiddleware`, `ModelCallLimitState` |
| `ToolRetryMiddleware` | Retries tool calls on failure | Max retries and backoff | `ToolRetryMiddleware` |
| `ModelRetryMiddleware` | Retries model calls on failure | Max retries and backoff | `ModelRetryMiddleware` |

Sources: [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:1-212](), [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:1-178](), [libs/langchain_v1/langchain/agents/middleware/model_call_limit.py:1-190](), [libs/langchain_v1/langchain/agents/middleware/_redaction.py:35-40](), [libs/langchain_v1/langchain/agents/middleware/tool_retry.py:1-421](), [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-201]()

---

## Sources

- libs/langchain_v1/langchain/agents/middleware/shell_tool.py:1-212
- libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:1-213
- libs/langchain_v1/langchain/agents/middleware/_execution.py:1-386
- libs/langchain_v1/langchain/agents/middleware/_redaction.py:35-40
- libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:1-178
- libs/langchain_v1/langchain/agents/middleware/model_call_limit.py:1-190
- libs/langchain_v1/langchain/agents/middleware/tool_retry.py:1-422
- libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-201
- libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_tool.py:1-188
- libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_execution_policies.py:1-192

---

