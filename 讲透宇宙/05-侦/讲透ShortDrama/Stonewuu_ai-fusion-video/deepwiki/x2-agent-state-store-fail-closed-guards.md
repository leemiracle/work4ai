<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · extra page Agent State Store & Fail-Closed Guards · fetched 2026-11-12 -->

# Agent State Store & Fail-Closed Guards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeConfiguration.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeProperties.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiAssistantController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentScopeHarnessInvoker.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/HarnessLease.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/message/AgentScopeMessageMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeShutdownRecoveryBridge.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactory.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/InMemoryStateStoreFailureGuard.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreFailure.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreFailureGuard.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreGuardedChatModel.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreSlot.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRuntimeShutdownPort.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentScopeKernelLifecycle.java
- ai-fusion-video/src/main/resources/application-docker.yaml
- ai-fusion-video/src/main/resources/application-local.yaml
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/AgentConversationServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/kernel/HarnessLeaseCacheTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/message/AgentScopeMessageMapperTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulersTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeShutdownRecoveryBridgeTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactoryTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflightTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStoreTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreFailureGuardTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreGuardedChatModelTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentRuntimeShutdownPortTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentScopeKernelLifecycleTests.java

</details>



## Purpose and Scope
This section covers the persistence architecture of the AgentScope v2 multi-agent runtime within 融光 (AI Fusion Video). It details how agent state is stored, isolated, and protected against cascading storage failures using a fail-closed pattern. Key components include `AgentScopeStateStoreFactory` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactory.java:1-40] (supporting MySQL and in-memory modes), `FailClosedAgentStateStore` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java:1-134], `StateStoreFailureGuard`, `AgentStatePreflight` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:1-60], and bounded execution scheduling via `AgentRuntimeSchedulers` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java:1-146].

---

## 1. State Store Architecture & Factory

The state store layer abstracts AgentScope's key-value and session persistence operations. Depending on the active configuration profile (`application-local.yaml` [ai-fusion-video/src/main/resources/application-local.yaml:1-65] or `application-docker.yaml` [ai-fusion-video/src/main/resources/application-docker.yaml:1-35]), `AgentScopeRuntimeConfiguration` [ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeConfiguration.java:1-75] instantiates either an in-memory store or a MySQL-backed persistent store via `AgentScopeStateStoreFactory` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactory.java:1-40].

```mermaid
graph TD
    sub5["Config Layer"]
    sub5 --> A["AgentScopeRuntimeConfiguration"]
    A -->|"fusion.agentscope.v2.state.mode=mysql"| B["AgentScopeStateStoreFactory.createMysql"]
    A -->|"fusion.agentscope.v2.state.mode=in-memory"| C["AgentScopeStateStoreFactory.createInMemory"]
    B --> D["MysqlAgentStateStore"]
    C --> E["InMemoryAgentStateStore"]
    D --> F["FailClosedAgentStateStore"]
    E --> F
    F --> G["Primary AgentStateStore Bean"]
```
*Figure 1: State Store Factory instantiation and configuration mapping.*

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeConfiguration.java:19-75`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactory.java:11-40` [ai-fusion-video/src/main/config/AgentScopeRuntimeConfiguration.java:19-75]()

---

## 2. Fail-Closed Persistence & Guard Mechanics

To prevent partial state corruption or silent persistence failures during multi-agent workflows, `FailClosedAgentStateStore` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java:1-134] wraps any concrete `AgentStateStore` implementation. 

When an operation (such as `save`, `get`, `delete`, or `listSessionIds`) encounters a runtime exception from the underlying storage driver, the guard records the failure against a specific `StateStoreSlot` (`userId` and `sessionId`). Subsequent operations on the same slot immediately fail-closed with a cached `StateStoreFailure` without re-hitting the degraded storage provider.

```mermaid
sequenceDiagram
    participant Agent as "AgentScope Runtime"
    participant Store as "FailClosedAgentStateStore"
    participant Guard as "StateStoreFailureGuard"
    participant Delegate as "MysqlAgentStateStore"

    Agent->>Store: save(userId, sessionId, key, state)
    Store->>Guard: checkSlot(slot)
    Store->>Delegate: save(...)
    alt Storage Failure
        Delegate-->>Store: RuntimeException (e.g. Connection Error)
        Store->>Guard: record(slot, operation, failure)
        Guard-->>Store: StateStoreFailure
        Store-->>Agent: throw StateStoreFailure
    else Success
        Delegate-->>Store: void
        Store-->>Agent: success
    end
```
*Figure 2: Fail-closed interception and exception containment flow.*

Framework-level anonymous bootstrap reads (such as loading `agent_state`, `toolkit_activeGroups`, or `memory_messages` during initial harness setup where `userId` is null) are intercepted and short-circuited to return empty structures without triggering storage lookups [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java:121-134].

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java:14-134`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreFailureGuard.java:1-50` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java:14-134]()

---

## 3. Preflight Checks & Session Deletion

Before executing agent pipelines or handling conversation deletion requests, `AgentStatePreflight` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:1-60] validates store health and clears any stale slot failure states.

- `check(RuntimeContext context)`: Validates that the backing store is reachable for the given user/session slot by invoking `store.exists(...)` on the dedicated state thread scheduler [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:24-36].
- `deleteSession(String runtimeUserId, String sessionId)`: Clears recorded failures for the slot and purges all state records associated with the target session [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:38-51].

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:10-60` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:10-59]()

---

## 4. Runtime Schedulers & Bulkhead Isolation

AgentScope runtime operations are segregated across four dedicated, bounded thread pools owned by `AgentRuntimeSchedulers` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java:1-146]. This prevents blocking input/output operations (such as database queries or external model HTTP calls) from starving the reactive event loop.

| Scheduler Name | Default Threads | Queue Capacity | Overload Error Code | Purpose |
| -------------- | --------------- | -------------- | ------------------- | ------- |
| `agent-state` | `4` to `32` | `512` | `AGENT_STATE_SCHEDULER_OVERLOADED` | State store read/write operations |
| `agent-journal` | `4` to `32` | `2048` | `AGENT_JOURNAL_SCHEDULER_OVERLOADED` | Event journal persistence |
| `agent-model-blocking` | `8` to `64` | `256` | `AGENT_MODEL_BLOCKING_SCHEDULER_OVERLOADED` | Synchronous AI model calls |
| `agent-tool-blocking` | `8` to `64` | `256` | `AGENT_TOOL_BLOCKING_SCHEDULER_OVERLOADED` | Tool execution handlers |

Thread counts scale dynamically based on available processor cores defined in `AgentScopeRuntimeProperties` [ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeProperties.java:1-78]. When a queue reaches capacity, a `SchedulerOverloadedException` is raised, triggering bulkhead rejection metrics [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java:98-106].

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java:20-146`, `ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeProperties.java:8-78` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java:20-146]()

---

