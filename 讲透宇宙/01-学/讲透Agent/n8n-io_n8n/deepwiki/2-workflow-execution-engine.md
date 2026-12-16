<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · page 2 Workflow Execution Engine · fetched 2026-11-13 -->

# Workflow Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/images/runners/README.md](docker/images/runners/README.md)
- [packages/@n8n/ai-workflow-builder.ee/evaluations/__tests__/evaluators/response-matches-workflow-changes.test.ts](packages/@n8n/ai-workflow-builder.ee/evaluations/__tests__/evaluators/response-matches-workflow-changes.test.ts)
- [packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/binary-checks/index.ts](packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/binary-checks/index.ts)
- [packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/binary-checks/llm-checks/create-llm-check.ts](packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/binary-checks/llm-checks/create-llm-check.ts)
- [packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/binary-checks/llm-checks/index.ts](packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/binary-checks/llm-checks/index.ts)
- [packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/binary-checks/llm-checks/response-matches-workflow-changes.ts](packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/binary-checks/llm-checks/response-matches-workflow-changes.ts)
- [packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/binary-checks/types.ts](packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/binary-checks/types.ts)
- [packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/llm-judge/evaluation.ts](packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/llm-judge/evaluation.ts)
- [packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/llm-judge/evaluators/base.ts](packages/@n8n/ai-workflow-builder.ee/evaluations/evaluators/llm-judge/evaluators/base.ts)
- [packages/@n8n/crdt/src/transports/integration.test.ts](packages/@n8n/crdt/src/transports/integration.test.ts)
- [packages/@n8n/node-cli/src/commands/dev/index.test.ts](packages/@n8n/node-cli/src/commands/dev/index.test.ts)
- [packages/@n8n/node-cli/src/commands/dev/index.ts](packages/@n8n/node-cli/src/commands/dev/index.ts)
- [packages/cli/src/controllers/debug.controller.ts](packages/cli/src/controllers/debug.controller.ts)
- [packages/core/src/execution-engine/__tests__/requests-response.test.ts](packages/core/src/execution-engine/__tests__/requests-response.test.ts)
- [packages/core/src/execution-engine/__tests__/triggers-and-pollers.test.ts](packages/core/src/execution-engine/__tests__/triggers-and-pollers.test.ts)
- [packages/core/src/execution-engine/__tests__/workflow-execute-node-error-reporting.test.ts](packages/core/src/execution-engine/__tests__/workflow-execute-node-error-reporting.test.ts)
- [packages/core/src/execution-engine/__tests__/workflow-execute-process-process-run-execution-data.test.ts](packages/core/src/execution-engine/__tests__/workflow-execute-process-process-run-execution-data.test.ts)
- [packages/core/src/execution-engine/__tests__/workflow-execute-run-node.test.ts](packages/core/src/execution-engine/__tests__/workflow-execute-run-node.test.ts)
- [packages/core/src/execution-engine/__tests__/workflow-execute.test.ts](packages/core/src/execution-engine/__tests__/workflow-execute.test.ts)
- [packages/core/src/execution-engine/node-execution-context/utils/__tests__/resolve-source-overwrite.test.ts](packages/core/src/execution-engine/node-execution-context/utils/__tests__/resolve-source-overwrite.test.ts)
- [packages/core/src/execution-engine/node-execution-context/utils/resolve-source-overwrite.ts](packages/core/src/execution-engine/node-execution-context/utils/resolve-source-overwrite.ts)
- [packages/core/src/execution-engine/requests-response.ts](packages/core/src/execution-engine/requests-response.ts)
- [packages/core/src/execution-engine/triggers-and-pollers.ts](packages/core/src/execution-engine/triggers-and-pollers.ts)
- [packages/core/src/execution-engine/workflow-execute.ts](packages/core/src/execution-engine/workflow-execute.ts)
- [packages/core/test/helpers/constants.ts](packages/core/test/helpers/constants.ts)
- [packages/nodes-base/nodes/Amqp/Amqp.node.test.ts](packages/nodes-base/nodes/Amqp/Amqp.node.test.ts)
- [packages/nodes-base/nodes/Amqp/Amqp.node.ts](packages/nodes-base/nodes/Amqp/Amqp.node.ts)
- [packages/nodes-base/nodes/Amqp/AmqpTrigger.node.test.ts](packages/nodes-base/nodes/Amqp/AmqpTrigger.node.test.ts)
- [packages/nodes-base/nodes/Amqp/AmqpTrigger.node.ts](packages/nodes-base/nodes/Amqp/AmqpTrigger.node.ts)
- [packages/nodes-base/nodes/Amqp/helpers/handleMessage.test.ts](packages/nodes-base/nodes/Amqp/helpers/handleMessage.test.ts)
- [packages/nodes-base/nodes/Amqp/helpers/handleMessage.ts](packages/nodes-base/nodes/Amqp/helpers/handleMessage.ts)

</details>



The **Workflow Execution Engine** is the core subsystem responsible for executing workflows from trigger to completion. It orchestrates node execution within a workflow, manages state, supports distributed execution through job queues, and integrates lifecycle hooks for extensibility and monitoring.

This page presents a high-level overview of the execution process, highlighting components such as `WorkflowRunner`, the `WorkflowExecute` class, execution lifecycle hooks, data flow through nodes, and integration with scaling and error handling. Detailed operational and technical aspects are covered in the linked child pages.

---

## 2.1. Workflow Execution Lifecycle

At the core of the engine is the `WorkflowExecute` class (in the `n8n-core` package), which manages the lifecycle of a workflow execution. It handles initialization, node execution ordering, processing execution data, and assembling the final execution result [packages/core/src/execution-engine/workflow-execute.ts:120-155]().

### High-Level Execution Flow

Title: "Workflow Execution Lifecycle Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Workflow Starts"]
        NodeExec["Node Executes"]
        Finish["Workflow Completes"]
    end

    subgraph "Code Entity Space"
        WE_run["WorkflowExecute.run()"]
        WE_process["WorkflowExecute.processRunExecutionData()"]
        WE_runNode["WorkflowExecute.runNode()"]
        Hooks["ExecutionLifecycleHooks"]
        Result["IRun (Execution Result)"]

        Start --> WE_run
        WE_run --> WE_process
        WE_process --> Hooks
        WE_process --> WE_runNode
        WE_runNode --> WE_process
        WE_process --> Finish
        Finish --> Result
    end
```

**Flow description:**

1. **Initialization**: A `WorkflowExecute` instance is initialized with additional data, the execution mode (e.g., manual, trigger, queue), execution data, and storage location [packages/core/src/execution-engine/workflow-execute.ts:150-155]().
2. **Start Execution**: The `run()` method selects start nodes and sets up the execution graph [packages/core/src/execution-engine/workflow-execute.ts:168-203]().
3. **Execution Processing**: `processRunExecutionData()` manages execution loops, emits lifecycle hooks (`nodeExecuteBefore`, `nodeExecuteAfter`), and updates active execution tracking [packages/core/src/execution-engine/__tests__/workflow-execute-process-process-run-execution-data.test.ts:131-161]().
4. **Completion**: Assembles the final execution result conforming to the `IRun` interface [packages/core/src/execution-engine/__tests__/workflow-execute-node-error-reporting.test.ts:33-40]().

For a detailed walkthrough of workflow execution, see the child page: [Workflow Execution Lifecycle](#2.1).

Sources:  
[packages/core/src/execution-engine/workflow-execute.ts:120-203]()  
[packages/core/src/execution-engine/__tests__/workflow-execute-process-process-run-execution-data.test.ts:131-161]()  
[packages/core/src/execution-engine/__tests__/workflow-execute-node-error-reporting.test.ts:33-40]()

---

## 2.2. Distributed Execution and Scaling

To handle large workloads and scale horizontally, n8n supports queue mode execution relying on Bull and Redis. This allows workflows to be dispatched as jobs into queues for asynchronous execution by worker processes.

### Scaling Architecture Overview

Title: "Queue Mode Scaling Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        EnqueueReq["User or Trigger Enqueues Work"]
        JobDispatch["Background Workers Process Jobs"]
        WorkerComplete["Execution State Persisted"]
    end

    subgraph "Code Entity Space"
        WR["WorkflowRunner"]
        SS["ScalingService"]
        BQ["BullQueue (Redis)"]
        JP["JobProcessor"]
        WE_Worker["WorkflowExecute"]

        EnqueueReq --> WR
        WR --> SS
        SS --> BQ
        BQ --> JP
        JP --> WE_Worker
        WE_Worker --> WorkerComplete
    end
```

| Component           | Responsibility                                  | Code Entity                                                 |
|---------------------|------------------------------------------------|-------------------------------------------------------------|
| **WorkflowRunner**   | Coordinates execution lifecycle, queues jobs, and handles errors | `WorkflowRunner` [packages/cli/src/workflow-runner.ts:104-129]()    |
| **ScalingService**   | Manages Bull queue setup, worker lifecycle, job dispatch and recovery | `ScalingService` [packages/cli/src/scaling/scaling.service.ts:51-170]() |
| **BullQueue (Redis)**| The queue backend that persists and distributes jobs                  | Initialized inside `ScalingService` [packages/cli/src/scaling/scaling.service.ts:102-170]() |
| **JobProcessor**     | Worker process component that executes dequeued jobs                  | `JobProcessor` [packages/cli/src/scaling/job-processor.ts:93-197]()   |
| **WorkflowExecute**  | Executes the workflow in the worker context                            | `WorkflowExecute` (core execution class reused)                 |

For deep technical details on queue mode execution, worker pools, job distribution, and concurrency controls, see the child page: [Distributed Execution and Scaling](#2.2).

Sources:  
[packages/cli/src/workflow-runner.ts:104-129]()  
[packages/cli/src/scaling/scaling.service.ts:51-170]()  
[packages/cli/src/scaling/job-processor.ts:93-197]()

---

## 2.3. Workflow Data Access and Expression System

Workflow execution requires rich contextual data access and flexible expression evaluation to manage parameters, credentials, and external data.

- The `IWorkflowExecuteAdditionalData` interface bundles runtime services such as credential accessors, event services, external secret proxies, and active execution tracking available to nodes during execution [packages/core/src/execution-engine/__tests__/workflow-execute-process-process-run-execution-data.test.ts:45-51]().
- Execution contexts created with `establishExecutionContext` define the environment and scope for running nodes, including mode, input/output data, and expression evaluation contexts.
- Expression evaluation is sandboxed using isolated JavaScript VMs for secure, deterministic resolution of dynamic parameters referencing node outputs, environment variables, or sub-workflows.
- Sub-workflows execute through loading either draft or published workflow versions, managed by dedicated runtime services.

For implementation details and API references, consult the child page: [Workflow Data Access and Expression System](#2.3).

Sources:  
[packages/core/src/execution-engine/__tests__/workflow-execute-process-process-run-execution-data.test.ts:45-51]()

---

## 2.4. Execution Recovery and Error Handling

Reliable execution requires sophisticated error handling and recovery:

- Nodes can declare retry policies (`retryOnFail`) to automatically retry failed operations per configured attempts and delays [packages/core/src/execution-engine/__tests__/workflow-execute.test.ts:89-116]().
- The `WorkflowRunner` supervises execution errors, engaging error workflows, updating execution status as failed, and cleaning up active execution records [packages/cli/src/workflow-runner.ts:130-167]().
- Execution lifecycle hooks are invoked on failures for integration with monitoring or notifications [packages/core/src/execution-engine/__tests__/workflow-execute-node-error-reporting.test.ts:33-40]().
- Execution statuses (`success`, `error`, `waiting`, `crashed`) and error details propagate through the system, enabling UI and logs to assist debugging [packages/core/src/execution-engine/workflow-execute.ts:121]().
- The system incorporates a max-stalled-count recheck mechanism to detect and handle stalled executions in queue mode, enhancing resilience [packages/cli/src/workflow-runner.ts:151-183]().

For a comprehensive look at recovery mechanisms, error workflows, execution persistence, and propagation, see the child page: [Execution Recovery and Error Handling](#2.4).

Sources:  
[packages/core/src/execution-engine/__tests__/workflow-execute.test.ts:89-116]()  
[packages/core/src/execution-engine/workflow-execute.ts:121]()  
[packages/core/src/execution-engine/__tests__/workflow-execute-node-error-reporting.test.ts:33-40]()  
[packages/cli/src/workflow-runner.ts:130-183]()

---

## 2.5. Triggers, Webhooks and Workflow Publication

Triggers initiate workflows based on external inputs, schedules, or polls. 

- The `TriggersAndPollers` service handles running trigger functions and periodic polls, managing concurrency and error classification [packages/core/src/execution-engine/triggers-and-pollers.ts:60-86]().
- Trigger responses include manual trigger handlers and isolated close functions [packages/core/src/execution-engine/triggers-and-pollers.ts:98-160]().
- Webhooks and schedules are registered dynamically during workflow publication, ensuring incoming requests map correctly to active workflow instances.

See the child page for details: [Triggers, Webhooks and Workflow Publication](#2.5).

Sources:  
[packages/core/src/execution-engine/triggers-and-pollers.ts:60-160]()

---

## 2.6. Engine v2 and the Data Plane

The next-generation engine architecture separates control flow and state management into dedicated primitives:
- The `@n8n/engine` package introduces execution/step stores, step handlers, and TypeORM execution stores.
- Engine v2 includes modular CLI capabilities, webhook response registries, streaming response handling, and data-plane client/proxy communication layers.

See the child page for details: [Engine v2 and the Data Plane](#2.6).

---

## Links to Child Pages

- [Workflow Execution Lifecycle](#2.1) — Deep dive into execution flow, `WorkflowRunner.run()`, node execution, lifecycle hooks, progress tracking, and result handling.
- [Distributed Execution and Scaling](#2.2) — Queue mode execution architecture, Bull/Redis queues, worker processes, job processing, concurrency, and multi-main setups.
- [Workflow Data Access and Expression System](#2.3) — Handling dynamic data in workflows, expression evaluation, sub-workflow loading, and sandboxed runtime.
- [Execution Recovery and Error Handling](#2.4) — Execution recovery, error workflows, auto-deactivation, error propagation, persistence, and pruning.
- [Triggers, Webhooks and Workflow Publication](#2.5) — Trigger registration, the webhook service, webhook state management, and workflow publication lifecycle.
- [Engine v2 and the Data Plane](#2.6) — Description of the next-generation engine including step stores, streaming responses, CLI integration, and data-plane communication.

---

