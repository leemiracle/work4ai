<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · page 4 Workflows and Orchestration · fetched 2026-11-19 -->

# Workflows and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/samples/03-workflows/Observability/ApplicationInsights/Program.cs](dotnet/samples/03-workflows/Observability/ApplicationInsights/Program.cs)
- [dotnet/samples/03-workflows/Observability/AspireDashboard/Program.cs](dotnet/samples/03-workflows/Observability/AspireDashboard/Program.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/Execution/ISuperStepRunner.cs](dotnet/src/Microsoft.Agents.AI.Workflows/Execution/ISuperStepRunner.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/Execution/LockstepRunEventStream.cs](dotnet/src/Microsoft.Agents.AI.Workflows/Execution/LockstepRunEventStream.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/Execution/StreamingRunEventStream.cs](dotnet/src/Microsoft.Agents.AI.Workflows/Execution/StreamingRunEventStream.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/Executor.cs](dotnet/src/Microsoft.Agents.AI.Workflows/Executor.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/InProc/InProcessRunner.cs](dotnet/src/Microsoft.Agents.AI.Workflows/InProc/InProcessRunner.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/InProc/InProcessRunnerContext.cs](dotnet/src/Microsoft.Agents.AI.Workflows/InProc/InProcessRunnerContext.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/Observability/ActivityNames.cs](dotnet/src/Microsoft.Agents.AI.Workflows/Observability/ActivityNames.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/Observability/Tags.cs](dotnet/src/Microsoft.Agents.AI.Workflows/Observability/Tags.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/Observability/WorkflowTelemetryContext.cs](dotnet/src/Microsoft.Agents.AI.Workflows/Observability/WorkflowTelemetryContext.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/Observability/WorkflowTelemetryOptions.cs](dotnet/src/Microsoft.Agents.AI.Workflows/Observability/WorkflowTelemetryOptions.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/OpenTelemetryWorkflowBuilderExtensions.cs](dotnet/src/Microsoft.Agents.AI.Workflows/OpenTelemetryWorkflowBuilderExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Workflows/WorkflowBuilder.cs](dotnet/src/Microsoft.Agents.AI.Workflows/WorkflowBuilder.cs)
- [dotnet/tests/Microsoft.Agents.AI.Workflows.Declarative.UnitTests/DeclarativeWorkflowOptionsTest.cs](dotnet/tests/Microsoft.Agents.AI.Workflows.Declarative.UnitTests/DeclarativeWorkflowOptionsTest.cs)
- [dotnet/tests/Microsoft.Agents.AI.Workflows.UnitTests/ObservabilityTests.cs](dotnet/tests/Microsoft.Agents.AI.Workflows.UnitTests/ObservabilityTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Workflows.UnitTests/WorkflowRunActivityStopTests.cs](dotnet/tests/Microsoft.Agents.AI.Workflows.UnitTests/WorkflowRunActivityStopTests.cs)
- [python/packages/core/agent_framework/_workflows/__init__.py](python/packages/core/agent_framework/_workflows/__init__.py)
- [python/packages/core/agent_framework/_workflows/_agent.py](python/packages/core/agent_framework/_workflows/_agent.py)
- [python/packages/core/agent_framework/_workflows/_agent_executor.py](python/packages/core/agent_framework/_workflows/_agent_executor.py)
- [python/packages/core/agent_framework/_workflows/_const.py](python/packages/core/agent_framework/_workflows/_const.py)
- [python/packages/core/agent_framework/_workflows/_edge.py](python/packages/core/agent_framework/_workflows/_edge.py)
- [python/packages/core/agent_framework/_workflows/_edge_runner.py](python/packages/core/agent_framework/_workflows/_edge_runner.py)
- [python/packages/core/agent_framework/_workflows/_executor.py](python/packages/core/agent_framework/_workflows/_executor.py)
- [python/packages/core/agent_framework/_workflows/_function_executor.py](python/packages/core/agent_framework/_workflows/_function_executor.py)
- [python/packages/core/agent_framework/_workflows/_request_info_mixin.py](python/packages/core/agent_framework/_workflows/_request_info_mixin.py)
- [python/packages/core/agent_framework/_workflows/_runner.py](python/packages/core/agent_framework/_workflows/_runner.py)
- [python/packages/core/agent_framework/_workflows/_runner_context.py](python/packages/core/agent_framework/_workflows/_runner_context.py)
- [python/packages/core/agent_framework/_workflows/_typing_utils.py](python/packages/core/agent_framework/_workflows/_typing_utils.py)
- [python/packages/core/agent_framework/_workflows/_validation.py](python/packages/core/agent_framework/_workflows/_validation.py)
- [python/packages/core/agent_framework/_workflows/_workflow.py](python/packages/core/agent_framework/_workflows/_workflow.py)
- [python/packages/core/agent_framework/_workflows/_workflow_builder.py](python/packages/core/agent_framework/_workflows/_workflow_builder.py)
- [python/packages/core/agent_framework/_workflows/_workflow_context.py](python/packages/core/agent_framework/_workflows/_workflow_context.py)
- [python/packages/core/agent_framework/_workflows/_workflow_executor.py](python/packages/core/agent_framework/_workflows/_workflow_executor.py)
- [python/packages/core/tests/workflow/test_agent_executor.py](python/packages/core/tests/workflow/test_agent_executor.py)
- [python/packages/core/tests/workflow/test_agent_executor_tool_calls.py](python/packages/core/tests/workflow/test_agent_executor_tool_calls.py)
- [python/packages/core/tests/workflow/test_checkpoint_validation.py](python/packages/core/tests/workflow/test_checkpoint_validation.py)
- [python/packages/core/tests/workflow/test_edge.py](python/packages/core/tests/workflow/test_edge.py)
- [python/packages/core/tests/workflow/test_executor.py](python/packages/core/tests/workflow/test_executor.py)
- [python/packages/core/tests/workflow/test_full_conversation.py](python/packages/core/tests/workflow/test_full_conversation.py)
- [python/packages/core/tests/workflow/test_function_executor.py](python/packages/core/tests/workflow/test_function_executor.py)
- [python/packages/core/tests/workflow/test_function_executor_future.py](python/packages/core/tests/workflow/test_function_executor_future.py)
- [python/packages/core/tests/workflow/test_request_info_event_rehydrate.py](python/packages/core/tests/workflow/test_request_info_event_rehydrate.py)
- [python/packages/core/tests/workflow/test_request_info_mixin.py](python/packages/core/tests/workflow/test_request_info_mixin.py)
- [python/packages/core/tests/workflow/test_runner.py](python/packages/core/tests/workflow/test_runner.py)
- [python/packages/core/tests/workflow/test_sub_workflow.py](python/packages/core/tests/workflow/test_sub_workflow.py)
- [python/packages/core/tests/workflow/test_typing_utils.py](python/packages/core/tests/workflow/test_typing_utils.py)
- [python/packages/core/tests/workflow/test_validation.py](python/packages/core/tests/workflow/test_validation.py)
- [python/packages/core/tests/workflow/test_workflow.py](python/packages/core/tests/workflow/test_workflow.py)
- [python/packages/core/tests/workflow/test_workflow_agent.py](python/packages/core/tests/workflow/test_workflow_agent.py)
- [python/packages/core/tests/workflow/test_workflow_builder.py](python/packages/core/tests/workflow/test_workflow_builder.py)
- [python/packages/core/tests/workflow/test_workflow_context.py](python/packages/core/tests/workflow/test_workflow_context.py)
- [python/packages/core/tests/workflow/test_workflow_kwargs.py](python/packages/core/tests/workflow/test_workflow_kwargs.py)
- [python/packages/core/tests/workflow/test_workflow_observability.py](python/packages/core/tests/workflow/test_workflow_observability.py)
- [skills/agent-framework-builder-dotnet/references/observability.md](skills/agent-framework-builder-dotnet/references/observability.md)
- [skills/agent-framework-builder-python/references/observability.md](skills/agent-framework-builder-python/references/observability.md)

</details>



This page serves as the parent overview of the workflow and orchestration system in the Microsoft Agent Framework. The workflow system enables graph-based execution of connected executors—including agents, functions, and nested sub-workflows—coordinating complex multi-agent interactions using a Pregel-like superstep execution model.

For deep technical dives, refer to the child sections linked throughout this page.

---

## Architecture at a Glance

Workflows orchestrate processing units called executors along directed edges. The execution engine manages message passing, state persistence, and event streaming across synchronized iterations. The following diagrams bridge high-level architectural concepts (Natural Language Space) to their concrete implementations in the codebase (Code Entity Space).

### Workflow Engine Core Architecture

```mermaid
graph TB
    subgraph "Natural Language: Definition Space"
        NL_Workflow["Workflow Definition Graph"]
        NL_Runner["Execution Superstep Runner"]
    end
    
    subgraph "Code Entity Space"
        WorkflowBuilder["WorkflowBuilder"] --> Workflow["Workflow"]
        Workflow --> Runner["RunnerImpl"]
        Runner --> RunnerContext["RunnerContext"]
        Runner --> State["State"]
    end
    
    NL_Workflow -.-> WorkflowBuilder
    NL_Runner -.-> Runner
```

Sources: [python/packages/core/agent_framework/_workflows/_workflow.py:131-185](), [python/packages/core/agent_framework/_workflows/_runner.py:44-85]()

---

### Orchestration and Agent Wrapping Patterns

```mermaid
graph TB
    subgraph "Natural Language: Multi-Agent Patterns"
        NL_Seq["Sequential & Concurrent Pipelines"]
        NL_Agent["Workflow-as-Agent Wrapper"]
    end
    
    subgraph "Code Entity Space"
        SeqBuilder["WorkflowBuilder / Sub-workflow"] --> WorkflowExecutor["WorkflowExecutor"]
        WorkflowAgent["WorkflowAgent"] --> Workflow["Workflow"]
    end
    
    NL_Seq -.-> SeqBuilder
    NL_Agent -.-> WorkflowAgent
```

Sources: [python/packages/core/agent_framework/_workflows/_agent.py:113-181](), [python/packages/core/agent_framework/_workflows/_workflow_executor.py:152-173]()

---

## 4.1 Workflow Fundamentals

Workflows are modeled as directed graphs where nodes represent `Executor` instances and edges define message routing pathways [python/packages/core/agent_framework/_workflows/_executor.py:36-42](). The `WorkflowBuilder` class provides a fluent API to construct these graphs, specify entry points, configure timeout limits, and bind state storage.

For detailed information on graph topologies, builder methods, and the run lifecycle, see [Workflow Fundamentals](#4.1).

Sources: [python/packages/core/agent_framework/_workflows/_executor.py:36-42]()

---

## 4.2 Executors and Handlers

Executors are the fundamental processing units within a workflow graph [python/packages/core/agent_framework/_workflows/_executor.py:36-43](). Using the `@handler` and `@response_handler` decorators, developers define how messages are processed. Built-in executors like `AgentExecutor` and `WorkflowExecutor` bridge agents and sub-workflows into the graph [python/packages/core/agent_framework/_workflows/_workflow_executor.py:152-173]().

For details on custom executors, handler methods, functional workflows, and the `ExecutionContext` pattern, see [Executors and Handlers](#4.2).

Sources: [python/packages/core/agent_framework/_workflows/_executor.py:36-43](), [python/packages/core/agent_framework/_workflows/_workflow_executor.py:152-173]()

---

## 4.3 Multi-Agent Orchestration Patterns

Complex multi-agent applications require structured collaboration patterns. The framework provides high-level orchestration builders for common patterns including sequential pipelines, concurrent execution, agent handoffs, and group chat discussions.

For comprehensive coverage of pattern builders and execution topologies, see [Multi-Agent Orchestration Patterns](#4.3).

Sources: [python/packages/core/agent_framework/_workflows/_workflow.py:131-185]()

---

## 4.4 Workflow Execution and Checkpointing

Workflows execute in discrete supersteps managed by the `RunnerImpl` engine [python/packages/core/agent_framework/_workflows/_runner.py:44-85](). At the end of each superstep, state changes are committed and checkpoints can be persisted via `CheckpointStorage` to enable durable execution and fault recovery.

For details on supersteps, runner loops, and state persistence, see [Workflow Execution and Checkpointing](#4.4).

Sources: [python/packages/core/agent_framework/_workflows/_runner.py:44-165]()

---

## 4.5 Human-in-the-Loop Workflows

Workflows frequently need to pause execution to request human approval or external input. Executors invoke `ctx.request_info()`, emitting `request_info` events and placing the workflow into a pending state until resumed with external responses [python/packages/core/agent_framework/_workflows/_workflow.py:68-77]().

For information on request events, approval workflows, and resumption patterns, see [Human-in-the-Loop Workflows](#4.5).

Sources: [python/packages/core/agent_framework/_workflows/_workflow.py:68-77]()

---

## 4.6 Workflow as Agent Pattern

To facilitate hierarchical composition, workflows can be wrapped as standard agents using `WorkflowAgent` [python/packages/core/agent_framework/_workflows/_agent.py:113-124](). This allows a complex multi-agent workflow to be exposed through the standard agent interface and consumed anywhere an agent is expected.

For details on exposing workflows as agents, see [Workflow as Agent Pattern](#4.6).

Sources: [python/packages/core/agent_framework/_workflows/_agent.py:113-124]()

---

## 4.7 Workflow Visualization and Debugging

Debugging distributed multi-agent workflows requires tracking events across data and control planes [python/packages/core/agent_framework/_workflows/_workflow.py:139-143](). The workflow engine emits `WorkflowEvent` objects representing status transitions, superstep boundaries, and executor outputs.

For debugging techniques, status timelines, and event inspection, see [Workflow Visualization and Debugging](#4.7).

Sources: [python/packages/core/agent_framework/_workflows/_workflow.py:139-143]()

---

## 4.8 Declarative Workflows (.NET)

In .NET, workflows can be defined declaratively using YAML or JSON configurations, leveraging PowerFx expressions and source generators to construct execution graphs without manual code wiring.

For .NET declarative workflow specifications and samples, see [Declarative Workflows (.NET)](#4.8).

Sources: [dotnet/src/Microsoft.Agents.AI.Workflows/WorkflowBuilder.cs:1-50]()

---

## 4.9 Declarative Agents (Python)

Python developers can define agents and workflows declaratively using YAML configuration files and PowerFx expressions, streamlining the creation of reusable agent definitions.

For Python declarative schemas and sample definitions, see [Declarative Agents (Python)](#4.9).

Sources: [python/packages/core/agent_framework/_workflows/_workflow.py:131-185]()

---

