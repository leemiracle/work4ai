<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 12 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/documentation/advanced/postgresql.md](docs/documentation/advanced/postgresql.md)
- [kafka/build.gradle](kafka/build.gradle)
- [kafka/src/test/groovy/com/netflix/conductor/test/integration/KafkaPublishTaskSpec.groovy](kafka/src/test/groovy/com/netflix/conductor/test/integration/KafkaPublishTaskSpec.groovy)
- [kafka/src/test/resources/application-integrationtest.properties](kafka/src/test/resources/application-integrationtest.properties)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAO.java)
- [postgres-persistence/src/main/resources/db/migration_postgres/V10__poll_data_check.sql](postgres-persistence/src/main/resources/db/migration_postgres/V10__poll_data_check.sql)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAOCacheTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAOCacheTest.java)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAONoCacheTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAONoCacheTest.java)
- [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractResiliencySpecification.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractResiliencySpecification.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DecisionTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/DecisionTaskSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/ExternalPayloadStorageSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/ExternalPayloadStorageSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/FailureWorkflowSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/FailureWorkflowSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/ForkJoinSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/ForkJoinSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRerunSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRerunSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRestartSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRestartSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRetrySpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRetrySpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/LambdaAndTerminateTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/LambdaAndTerminateTaskSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/NestedForkJoinSubWorkflowSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/NestedForkJoinSubWorkflowSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SimpleWorkflowSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SimpleWorkflowSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowRestartSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowRestartSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowRetrySpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowRetrySpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SwitchTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SwitchTaskSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SystemTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SystemTaskSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/TaskLimitsWorkflowSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/TaskLimitsWorkflowSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/WorkflowAndTaskConfigurationSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/WorkflowAndTaskConfigurationSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/QueueResiliencySpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/QueueResiliencySpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/TaskResiliencySpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/TaskResiliencySpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/util/WorkflowTestUtil.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/util/WorkflowTestUtil.groovy)
- [test-harness/src/test/java/com/netflix/conductor/ConductorTestApp.java](test-harness/src/test/java/com/netflix/conductor/ConductorTestApp.java)
- [test-harness/src/test/java/com/netflix/conductor/test/integration/TestHarnessAbstractEndToEndTest.java](test-harness/src/test/java/com/netflix/conductor/test/integration/TestHarnessAbstractEndToEndTest.java)
- [test-harness/src/test/java/com/netflix/conductor/test/integration/http/ForkJoinSyncModeIntegrationTest.java](test-harness/src/test/java/com/netflix/conductor/test/integration/http/ForkJoinSyncModeIntegrationTest.java)
- [test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorage.java](test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorage.java)
- [test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorageTest.java](test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorageTest.java)
- [test-harness/src/test/resources/application-integrationtest.properties](test-harness/src/test/resources/application-integrationtest.properties)
- [test-harness/src/test/resources/dynamic_fork_join_integration_test.json](test-harness/src/test/resources/dynamic_fork_join_integration_test.json)
- [test-harness/src/test/resources/fork_join_sync_mode_integration_test.json](test-harness/src/test/resources/fork_join_sync_mode_integration_test.json)
- [test-harness/src/test/resources/fork_join_sync_nested_integration_test.json](test-harness/src/test/resources/fork_join_sync_nested_integration_test.json)
- [test-harness/src/test/resources/fork_join_sync_optional_fail_integration_test.json](test-harness/src/test/resources/fork_join_sync_optional_fail_integration_test.json)
- [test-util/build.gradle](test-util/build.gradle)
- [test-util/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy](test-util/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy)
- [test-util/src/test/java/com/netflix/conductor/ConductorTestApp.java](test-util/src/test/java/com/netflix/conductor/ConductorTestApp.java)
- [test-util/src/test/java/com/netflix/conductor/test/integration/AbstractEndToEndTest.java](test-util/src/test/java/com/netflix/conductor/test/integration/AbstractEndToEndTest.java)
- [test-util/src/test/java/com/netflix/conductor/test/integration/grpc/AbstractGrpcEndToEndTest.java](test-util/src/test/java/com/netflix/conductor/test/integration/grpc/AbstractGrpcEndToEndTest.java)

</details>



## Purpose and Scope

This document describes Conductor's testing infrastructure, covering the `test-harness` module for integration testing, unit testing strategies for core components, test infrastructure using Testcontainers, and the Spock/Groovy test suite. For information about building the project from source, see [Build System and Dependencies](). For details on the core workflow execution logic being tested, see [Workflow Execution Engine]().

---

## Test Architecture Overview

Conductor employs a multi-layered testing strategy that separates unit tests (located within each module) from integration tests (consolidated in the `test-harness` module). Unit tests typically use JUnit and Spring Test, while integration tests leverage Spock/Groovy and Testcontainers to validate end-to-end behavior against real infrastructure.

### Testing Layers

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Unit["Unit Testing"]
        Integ["Integration Testing"]
        Resil["Resilience Testing"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        JUnit["JUnit / Mockito"]
        Spock["Spock / Groovy Specs"]
        TContainers["Testcontainers (Redis/Postgres)"]
        Harness["test-harness module"]
        SpecBase["AbstractSpecification"]
        WUtil["WorkflowTestUtil"]
    end

    Unit --> JUnit
    Integ --> Spock
    Integ --> Harness
    Integ --> TContainers
    Resil --> SpecBase
    
    Harness --> SpecBase
    SpecBase --> WUtil
```

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:13-43](), [test-harness/src/test/util/WorkflowTestUtil.groovy:55-56]()

---

## Test Harness Module

The `test-harness` module is the primary location for integration tests that require a running Conductor instance. It uses the `ConductorTestApp` [test-harness/src/test/java/com/netflix/conductor/ConductorTestApp.java:24]() to bootstrap a Spring Boot environment.

### Integration Test Stack

Integration tests are written in **Groovy** using the **Spock Framework**. This allows for expressive, BDD-style testing of complex workflow scenarios.

| Component | Technology | Role |
|-----------|------------|------|
| **Base Class** | `AbstractSpecification` | Provides common setup, Testcontainers lifecycle, and autowired services [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:44](). |
| **Assertions** | `PollingConditions` | Handles asynchronous assertions with timeouts (default 10s) [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:72](). |
| **Infrastructure** | `Testcontainers` | Spins up Redis and other dependencies for the duration of the test [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:46-52](). |
| **Utility** | `WorkflowTestUtil` | Helper for registering definitions, polling, and completing tasks [test-harness/src/test/groovy/com/netflix/conductor/test/util/WorkflowTestUtil.groovy:56](). |

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:36-43](), [test-harness/src/test/util/WorkflowTestUtil.groovy:37-54]()

---

## Integration Testing Strategies

### Workflow Initialization and Cleanup
Tests typically inherit from `AbstractSpecification`. The `setup()` method in specific specs (e.g., `DoWhileSpec`) registers required workflow definitions [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:37-49](). The `cleanup()` method in the base class ensures a clean state by clearing workflows after each test [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:88-90]().

### Workflow Simulation Lifecycle
A standard integration test follows this flow:
1. **Start Workflow**: Uses `workflowExecutor.startWorkflow()` via helper methods [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:96-100]().
2. **Poll and Complete**: Uses `workflowTestUtil.pollAndCompleteTask()` to simulate worker behavior [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:77]().
3. **Verify State**: Inspects `workflowExecutionService.getExecutionStatus()` to assert on task status, iterations, and variables [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:60-74]().

### Resilience Testing
The `AbstractResiliencySpecification` and its implementations (like `QueueResiliencySpec`) test system behavior when underlying infrastructure (e.g., `QueueDAO`) fails. These tests often use Mockito Spies to inject `TransientException` and verify that the API layer handles them correctly [test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/QueueResiliencySpec.groovy:66-82]().

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:51-150](), [test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/QueueResiliencySpec.groovy:47-109]()

---

## Testcontainers Usage

Conductor uses Testcontainers to ensure tests run against real instances of Redis, Postgres, and other backends.

### Redis Configuration
In `AbstractSpecification`, a static Redis container is started and its port is dynamically mapped to Spring properties:
```groovy
static {
    redis = new GenericContainer<>(DockerImageName.parse("redis:6.2-alpine"))
            .withExposedPorts(6379)
    redis.start()
}

@DynamicPropertySource
static void dynamicProperties(DynamicPropertyRegistry registry) {
    registry.add("conductor.redis.hosts", () -> "localhost:${redis.getFirstMappedPort()}:us-east-1c")
}
```
**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:46-86]()

### Persistence Testing
Module-specific tests like `PostgresPollDataDAONoCacheTest` use Flyway to manage schema migrations before running tests against a Postgres container [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAONoCacheTest.java:51-69]().

---

## Spock/Groovy Integration Tests

Spock specs provide a structured way to test complex orchestration features.

### Do-While Loop Testing
The `DoWhileSpec` validates the `DO_WHILE` system task, checking iteration counts and task statuses within the loop [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:29]().

```mermaid
sequenceDiagram
    participant Spec as "DoWhileSpec"
    participant Engine as "WorkflowExecutor"
    participant Util as "WorkflowTestUtil"
    participant DB as "Redis (Testcontainer)"

    Spec->>Util: "startWorkflow('do_while_five_loop_over')"
    Util->>Engine: "startWorkflow()"
    Engine->>DB: "Persist WorkflowModel/Task"
    Spec->>Util: "pollAndCompleteTask('integration_task_1')"
    Util->>DB: "Update Task Status"
    Spec->>Engine: "getExecutionStatus()"
    Engine->>Spec: "status: RUNNING, iteration: 1"
```

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:51-130](), [test-harness/src/test/util/WorkflowTestUtil.groovy:77-100]()

### External Payload Storage Testing
`ExternalPayloadStorageSpec` validates the system's ability to handle large payloads by offloading them to external storage (mocked via `MockExternalPayloadStorage`).

**Key Code Entities:**
- `MockExternalPayloadStorage`: Implements `ExternalPayloadStorage` using local file system for tests [test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorage.java:45]().
- `pollAndCompleteLargePayloadTask`: Utility method to simulate workers handling large outputs [test-harness/src/test/groovy/com/netflix/conductor/test/integration/ExternalPayloadStorageSpec.groovy:102]().

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/integration/ExternalPayloadStorageSpec.groovy:80-138](), [test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorage.java:60-98]()

---

## Hierarchical and Complex Workflows

Conductor's test suite includes comprehensive scenarios for nested and complex structures.

### Hierarchical Fork/Join
Specs like `HierarchicalForkJoinSubworkflowRestartSpec` and `HierarchicalForkJoinSubworkflowRetrySpec` test deep nesting of workflows. They verify that failing a task in a leaf sub-workflow correctly propagates the failure up the hierarchy and that restarts or retries work at the correct level.

- **Restart**: Tests the ability to restart a failed root workflow and ensure child sub-workflows are handled correctly [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRestartSpec.groovy:78-151]().
- **Retry**: Validates that retrying a failed task within a sub-workflow allows the entire hierarchy to eventually complete [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRetrySpec.groovy:82-148]().
- **Rerun**: Specifically tests the `RerunWorkflowRequest` logic in hierarchical structures [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRerunSpec.groovy:79-150]().

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRestartSpec.groovy:35-151](), [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRetrySpec.groovy:36-148]()

---

## Utility Classes for Testing

### WorkflowTestUtil
This component is autowired into Specs and provides high-level abstractions for common test operations:
- `registerTaskDef`: Registers `TaskDef` objects required for integration tasks [test-harness/src/test/util/WorkflowTestUtil.groovy:87]().
- `pollAndCompleteTask`: Polls the queue via `workflowExecutionService.poll`, acknowledges the task, and updates it to `COMPLETED` [test-harness/src/test/util/WorkflowTestUtil.groovy:45]().
- `verifyPolledAndAcknowledgedTask`: Asserts that a task was correctly retrieved from the queue and acknowledged [test-harness/src/test/util/WorkflowTestUtil.groovy:46]().
- `getPersistedTaskDefinition`: Retrieves a `TaskDef` from `MetadataService` to verify persistence [test-harness/src/test/util/WorkflowTestUtil.groovy:43]().

**Sources:** [test-harness/src/test/util/WorkflowTestUtil.groovy:56-158]()

---

