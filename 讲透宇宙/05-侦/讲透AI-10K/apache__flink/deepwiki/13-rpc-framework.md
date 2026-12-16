<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 13 RPC Framework · fetched 2026-11-19 -->

# RPC Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flink-clients/src/main/java/org/apache/flink/client/deployment/ClusterClientJobClientAdapter.java](flink-clients/src/main/java/org/apache/flink/client/deployment/ClusterClientJobClientAdapter.java)
- [flink-clients/src/main/java/org/apache/flink/client/deployment/application/ApplicationDispatcherLeaderProcessFactoryFactory.java](flink-clients/src/main/java/org/apache/flink/client/deployment/application/ApplicationDispatcherLeaderProcessFactoryFactory.java)
- [flink-clients/src/main/java/org/apache/flink/client/deployment/application/EmbeddedJobClient.java](flink-clients/src/main/java/org/apache/flink/client/deployment/application/EmbeddedJobClient.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherGateway.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherGateway.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherServices.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherServices.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/SessionDispatcherFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/SessionDispatcherFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/StandaloneDispatcher.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/StandaloneDispatcher.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/TriggerSavepointMode.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/TriggerSavepointMode.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/AbstractDispatcherLeaderProcess.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/AbstractDispatcherLeaderProcess.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherGatewayServiceFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherGatewayServiceFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherRunnerFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherRunnerFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DispatcherLeaderProcessFactoryFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DispatcherLeaderProcessFactoryFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DispatcherRunnerFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DispatcherRunnerFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/SessionDispatcherLeaderProcessFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/SessionDispatcherLeaderProcessFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/SessionDispatcherLeaderProcessFactoryFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/SessionDispatcherLeaderProcessFactoryFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/entrypoint/component/DefaultDispatcherResourceManagerComponentFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/entrypoint/component/DefaultDispatcherResourceManagerComponentFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/minicluster/MiniClusterJobClient.java](flink-runtime/src/main/java/org/apache/flink/runtime/minicluster/MiniClusterJobClient.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/ResourceManager.java](flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/ResourceManager.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/ResourceManagerGateway.java](flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/ResourceManagerGateway.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/StandaloneResourceManager.java](flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/StandaloneResourceManager.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/StandaloneResourceManagerFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/StandaloneResourceManagerFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/active/ActiveResourceManager.java](flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/active/ActiveResourceManager.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/active/ActiveResourceManagerFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/active/ActiveResourceManagerFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/slotmanager/NonSupportedResourceAllocatorImpl.java](flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/slotmanager/NonSupportedResourceAllocatorImpl.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/slotmanager/ResourceAllocator.java](flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/slotmanager/ResourceAllocator.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/LeaderRetrievalHandler.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/LeaderRetrievalHandler.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/taskmanager/TaskManagerCustomLogHandler.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/taskmanager/TaskManagerCustomLogHandler.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskExecutor.java](flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskExecutor.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskExecutorGateway.java](flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskExecutorGateway.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskExecutorGatewayDecoratorBase.java](flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskExecutorGatewayDecoratorBase.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/webmonitor/RestfulGateway.java](flink-runtime/src/main/java/org/apache/flink/runtime/webmonitor/RestfulGateway.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/AbstractDispatcherTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/AbstractDispatcherTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherCleanupITCase.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherCleanupITCase.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherResourceCleanupTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherResourceCleanupTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/TestingDispatcher.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/TestingDispatcher.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/TestingPartialDispatcherServices.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/TestingPartialDispatcherServices.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherRunnerITCase.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherRunnerITCase.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/runner/ZooKeeperDefaultDispatcherRunnerTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/runner/ZooKeeperDefaultDispatcherRunnerTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/entrypoint/ClusterEntrypointTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/entrypoint/ClusterEntrypointTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/ResourceManagerTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/ResourceManagerTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/StandaloneResourceManagerTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/StandaloneResourceManagerTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/TestingResourceManager.java](flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/TestingResourceManager.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/TestingResourceManagerFactory.java](flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/TestingResourceManagerFactory.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/active/ActiveResourceManagerTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/active/ActiveResourceManagerTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/slotmanager/FineGrainedSlotManagerBuilder.java](flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/slotmanager/FineGrainedSlotManagerBuilder.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/slotmanager/TestingResourceAllocator.java](flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/slotmanager/TestingResourceAllocator.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/slotmanager/TestingResourceAllocatorBuilder.java](flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/slotmanager/TestingResourceAllocatorBuilder.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/utils/MockResourceManagerRuntimeServices.java](flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/utils/MockResourceManagerRuntimeServices.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/utils/TestingResourceManagerGateway.java](flink-runtime/src/test/java/org/apache/flink/runtime/resourcemanager/utils/TestingResourceManagerGateway.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/taskexecutor/TestingTaskExecutorGateway.java](flink-runtime/src/test/java/org/apache/flink/runtime/taskexecutor/TestingTaskExecutorGateway.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/taskexecutor/TestingTaskExecutorGatewayBuilder.java](flink-runtime/src/test/java/org/apache/flink/runtime/taskexecutor/TestingTaskExecutorGatewayBuilder.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/webmonitor/TestingDispatcherGateway.java](flink-runtime/src/test/java/org/apache/flink/runtime/webmonitor/TestingDispatcherGateway.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/webmonitor/TestingRestfulGateway.java](flink-runtime/src/test/java/org/apache/flink/runtime/webmonitor/TestingRestfulGateway.java)
- [flink-tests/src/test/java/org/apache/flink/test/recovery/AbstractTaskManagerProcessFailureRecoveryTest.java](flink-tests/src/test/java/org/apache/flink/test/recovery/AbstractTaskManagerProcessFailureRecoveryTest.java)
- [flink-tests/src/test/java/org/apache/flink/test/recovery/TaskManagerDisconnectOnShutdownITCase.java](flink-tests/src/test/java/org/apache/flink/test/recovery/TaskManagerDisconnectOnShutdownITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/recovery/TaskManagerProcessFailureBatchRecoveryITCase.java](flink-tests/src/test/java/org/apache/flink/test/recovery/TaskManagerProcessFailureBatchRecoveryITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/recovery/TaskManagerProcessFailureStreamingRecoveryITCase.java](flink-tests/src/test/java/org/apache/flink/test/recovery/TaskManagerProcessFailureStreamingRecoveryITCase.java)

</details>



The RPC (Remote Procedure Call) framework is the backbone of Apache Flink's distributed communication. It provides a typed, asynchronous interface for interaction between major system components such as the `JobMaster`, `ResourceManager`, and `TaskExecutor`. Built on top of **Apache Pekko** (a fork of Akka), the framework abstracts away the complexities of actor-based messaging, providing a Java-interface-driven programming model.

### Core Architecture

Flink's RPC system translates method calls on a Java interface into messages sent to a remote or local actor. The system is designed around three primary pillars:
1.  **RpcEndpoint**: The base class for any component that wants to receive RPC calls [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskExecutor.java:99]().
2.  **RpcGateway**: The interface that defines the available RPC methods for a specific endpoint [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/ResourceManagerGateway.java:124]().
3.  **RpcService**: The factory and container for creating endpoints and connecting to gateways [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:112]().

The following diagram illustrates how these entities bridge the gap between high-level Java code and the underlying actor-based communication.

**Entity Mapping: Java Interface to Actor Model**
```mermaid
graph TD
    subgraph "Natural Language / Code Concepts"
        A["Remote Component"] 
        B["Asynchronous Method Call"]
        C["Response Future"]
    end

    subgraph "Code Entity Space"
        direction TB
        RE["RpcEndpoint"] -- "implements" --> RG["RpcGateway"]
        RS["RpcService"] -- "connects to" --> RG
        PA["PekkoRpcActor"] -- "handles messages for" --> RE
        PIH["PekkoInvocationHandler"] -- "proxies" --> RG
    end

    A <==> RE
    B <==> RG
    C <==> "CompletableFuture"

    style RE stroke-width:2px
    style RG stroke-width:2px
```
**Sources:** [flink-runtime/src/main/java/org/apache/flink/runtime/rpc/FencedRpcEndpoint.java:111](), [flink-runtime/src/main/java/org/apache/flink/runtime/rpc/RpcService.java:112](), [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskExecutor.java:99-101]()

---

### Component Interaction

Most major runtime components extend `RpcEndpoint` or its specialized version, `FencedRpcEndpoint`. For example, the `ResourceManager` extends `FencedRpcEndpoint<ResourceManagerId>` [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/ResourceManager.java:122-124](), which ensures that only the current leader can process incoming RPCs by validating the leader session ID.

When a component like the `TaskExecutor` needs to communicate with the `ResourceManager`, it uses a `ResourceManagerGateway` [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskExecutor.java:92]().

| Component | Gateway Interface | Role |
| :--- | :--- | :--- |
| **ResourceManager** | `ResourceManagerGateway` | Handles TaskExecutor registrations and slot allocations [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/ResourceManager.java:124](). |
| **TaskExecutor** | `TaskExecutorGateway` | Manages task lifecycle and slot management on workers [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskExecutor.java:19-121](). |
| **Dispatcher** | `DispatcherGateway` | Handles job submissions and cluster-wide status queries [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:123](). |

**Interaction Flow: TaskExecutor to ResourceManager**
```mermaid
sequenceDiagram
    participant TE as "TaskExecutor (RpcEndpoint)"
    participant RS as "RpcService"
    participant RMG as "ResourceManagerGateway (Proxy)"
    participant RM as "ResourceManager (RpcEndpoint)"

    TE->>RS: connect(address, ResourceManagerGateway.class)
    RS-->>TE: return ResourceManagerGatewayProxy
    TE->>RMG: registerTaskExecutor(RegistrationDetails)
    Note over RMG: PekkoInvocationHandler<br/>wraps call into RPC message
    RMG-->>RM: Sends Message to PekkoRpcActor
    RM->>RM: mainThreadExecutor.execute(...)
    RM-->>RMG: return RegistrationSuccess
    RMG-->>TE: CompletableFuture<RegistrationResponse>
```
**Sources:** [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskExecutor.java:91-101](), [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/ResourceManager.java:112-124]()

---

### Sub-topics

#### [RPC Core Abstractions](#13.1)
This section covers the fundamental building blocks of the RPC system. It explains the lifecycle of an `RpcEndpoint`, the threading model (ensuring all RPC calls for an endpoint are executed in a single-threaded "main thread" via `getMainThreadExecutor()`), and the fencing mechanism used for High Availability.
*   **Key Classes**: `RpcEndpoint`, `RpcGateway`, `FencedRpcEndpoint`, `RpcService`.
*   For details, see [RPC Core Abstractions](#13.1).

#### [Pekko RPC Implementation](#13.2)
This section details the concrete implementation of the RPC system using Apache Pekko. It covers how the `PekkoRpcService` bootstraps the `ActorSystem`, how `PekkoInvocationHandler` uses dynamic proxies to intercept interface calls, and how `PekkoRpcActor` dispatches these calls to the actual endpoint methods.
*   **Key Classes**: `PekkoRpcService`, `PekkoRpcActor`, `PekkoInvocationHandler`.
*   **Dependencies**: Apache Pekko (formerly Akka), Netty.
*   For details, see [Pekko RPC Implementation](#13.2).

### Configuration
The RPC framework behavior is governed by several configuration options, primarily under the `RpcOptions` namespace [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/active/ActiveResourceManager.java:23](). These control timeouts, message sizes, and network parameters.

| Config Key | Code Reference | Description |
| :--- | :--- | :--- |
| `rpc.ask.timeout` | `RpcOptions.ASK_TIMEOUT` | Timeout for RPC "ask" calls. |
| `rpc.tcp.framesize` | `RpcOptions.FRAMESIZE` | Maximum size of an RPC message. |

**Sources:** [flink-runtime/src/main/java/org/apache/flink/runtime/resourcemanager/active/ActiveResourceManager.java:23](), [flink-runtime/src/main/java/org/apache/flink/runtime/rpc/RpcServiceUtils.java:101-113]()

---

