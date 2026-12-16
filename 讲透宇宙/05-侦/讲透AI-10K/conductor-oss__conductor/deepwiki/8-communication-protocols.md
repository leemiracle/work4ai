<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 8 Communication Protocols · fetched 2026-11-19 -->

# Communication Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java)
- [common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java](common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java)
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java](common/src/main/java/com/netflix/conductor/common/run/Workflow.java)
- [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java](common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java)
- [common/src/main/java/org/conductoross/conductor/model/SignalResponse.java](common/src/main/java/org/conductoross/conductor/model/SignalResponse.java)
- [common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java](common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java)
- [core/src/main/java/com/netflix/conductor/core/execution/NotificationResult.java](core/src/main/java/com/netflix/conductor/core/execution/NotificationResult.java)
- [core/src/main/java/com/netflix/conductor/service/TaskServiceImpl.java](core/src/main/java/com/netflix/conductor/service/TaskServiceImpl.java)
- [core/src/test/java/com/netflix/conductor/core/execution/NotificationResultTest.java](core/src/test/java/com/netflix/conductor/core/execution/NotificationResultTest.java)
- [docs/devguide/how-tos/Workflows/handling-errors.md](docs/devguide/how-tos/Workflows/handling-errors.md)
- [docs/documentation/configuration/workflowdef/index.md](docs/documentation/configuration/workflowdef/index.md)
- [e2e/src/test/java/io/conductor/e2e/task/SignalTaskTest.java](e2e/src/test/java/io/conductor/e2e/task/SignalTaskTest.java)
- [es7-persistence/src/main/resources/mappings_docType_workflow.json](es7-persistence/src/main/resources/mappings_docType_workflow.json)
- [es8-persistence/src/main/resources/template_workflow.json](es8-persistence/src/main/resources/template_workflow.json)
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java](grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java)
- [grpc/src/main/proto/model/startworkflowrequest.proto](grpc/src/main/proto/model/startworkflowrequest.proto)
- [grpc/src/main/proto/model/tasksummary.proto](grpc/src/main/proto/model/tasksummary.proto)
- [grpc/src/main/proto/model/workflow.proto](grpc/src/main/proto/model/workflow.proto)
- [grpc/src/main/proto/model/workflowdef.proto](grpc/src/main/proto/model/workflowdef.proto)
- [grpc/src/main/proto/model/workflowsummary.proto](grpc/src/main/proto/model/workflowsummary.proto)
- [grpc/src/main/proto/model/workflowtask.proto](grpc/src/main/proto/model/workflowtask.proto)
- [os-persistence-v3/src/main/resources/mappings_docType_workflow.json](os-persistence-v3/src/main/resources/mappings_docType_workflow.json)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowSignalResponder.java](rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowSignalResponder.java)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SignalTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SignalTaskSpec.groovy)
- [test-harness/src/test/resources/signal_sub_wf_child_integration_test.json](test-harness/src/test/resources/signal_sub_wf_child_integration_test.json)

</details>



Conductor provides two communication protocols for programmatic interaction with the server: REST and gRPC. Both protocols expose the same core functionality for managing workflows, tasks, and metadata, but differ in their serialization formats, performance characteristics, and client integration approaches.

## Protocol Overview

Conductor supports two primary communication protocols:

| Protocol | Serialization | Port | Primary Use Case |
|----------|--------------|------|------------------|
| **REST** | JSON over HTTP | 8080 | Web UIs, general clients, cross-language compatibility |
| **gRPC** | Protocol Buffers | Configured separately | High-performance Java clients, binary serialization benefits |

Both protocols are enabled by default in the Conductor server. The REST API is implemented using Spring MVC controllers, while gRPC services are implemented in the `grpc-server` module.

**Sources:** [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:54-56](), [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:66-67]()

### Protocol Architecture

The following diagram illustrates how external clients interact with the internal service layer through the two protocol adapters.

```mermaid
graph TB
    subgraph "External Clients"
        WebUI["Web UI<br/>(React)"]
        JavaSDK["conductor-client<br/>(Java SDK)"]
        PythonSDK["conductor-python<br/>(Python SDK)"]
    end
    
    subgraph "API Layer - conductor-server"
        RestAPI["TaskResource<br/>WorkflowResource<br/>(REST Controllers)"]
        GrpcAPI["WorkflowServiceImpl<br/>TaskServiceImpl<br/>(gRPC Services)"]
    end
    
    subgraph "Serialization Logic"
        JsonSer["Jackson<br/>(JSON)"]
        ProtoBuf["AbstractProtoMapper<br/>(ProtoBuf)"]
    end
    
    subgraph "Core Service Layer"
        WorkflowService["WorkflowService"]
        TaskService["TaskService"]
        MetadataService["MetadataService"]
    end
    
    WebUI --> RestAPI
    PythonSDK --> RestAPI
    JavaSDK --> RestAPI
    JavaSDK -.gRPC.-> GrpcAPI
    
    RestAPI --> JsonSer
    GrpcAPI --> ProtoBuf
    
    JsonSer --> WorkflowService
    ProtoBuf --> WorkflowService
    JsonSer --> TaskService
    ProtoBuf --> TaskService
```

**Sources:** [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:58-64](), [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:63-71](), [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:67-157]()

## REST API

The REST API provides HTTP-based access to Conductor functionality using JSON serialization. It is the primary interface used by the Web UI and most client SDKs. For details, see [REST API](#8.1).

### Endpoint Structure

The REST API is organized into resource-based endpoints using Spring MVC `@RestController` classes.

| Resource | Base Path | Key Operations | Example Controller |
|----------|-----------|----------------|--------------------|
| Workflow Execution | `/workflow` | Start, pause, resume, terminate workflows | `WorkflowResource` [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:59]() |
| Task Management | `/tasks` | Poll tasks, update task status, get details | `TaskResource` [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:55]() |

### Example: Polling and Updating Tasks
The `TaskResource` provides endpoints for workers to fetch and update work.

```java
@GetMapping("/poll/{tasktype}")
public ResponseEntity<Task> poll(
        @PathVariable("tasktype") String taskType,
        @RequestParam(value = "workerid", required = false) String workerId,
        @RequestParam(value = "domain", required = false) String domain) {
    return Optional.ofNullable(taskService.poll(taskType, workerId, domain))
            .map(ResponseEntity::ok)
            .orElse(ResponseEntity.noContent().build());
}
```
[rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:66-76]()

**Sources:** [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:54-154](), [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:58-160]()

## gRPC Protocol

The gRPC protocol provides high-performance communication using Protocol Buffers. It is used for low-latency communication and benefits from binary serialization. For details, see [gRPC Protocol](#8.2).

### Protocol Buffer Message Mapping

The `AbstractProtoMapper` handles the bidirectional conversion between Java domain objects (from `conductor-common`) and Protocol Buffer messages.

```mermaid
graph LR
    subgraph "Java Domain (conductor-common)"
        WorkflowDef_J["WorkflowDef"]
        WorkflowTask_J["WorkflowTask"]
        Workflow_J["Workflow"]
        Task_J["Task"]
    end
    
    subgraph "Mapper (conductor-grpc)"
        Mapper["AbstractProtoMapper"]
    end
    
    subgraph "Proto Messages (conductor-proto)"
        WorkflowDef_P["WorkflowDefPb.WorkflowDef"]
        WorkflowTask_P["WorkflowTaskPb.WorkflowTask"]
        Workflow_P["WorkflowPb.Workflow"]
        Task_P["TaskPb.Task"]
    end
    
    WorkflowDef_J -- "toProto()" --> Mapper --> WorkflowDef_P
    WorkflowDef_P -- "fromProto()" --> Mapper --> WorkflowDef_J
    
    WorkflowTask_J -- "toProto()" --> Mapper --> WorkflowTask_P
    WorkflowTask_P -- "fromProto()" --> Mapper --> WorkflowTask_J

    Workflow_J -- "toProto()" --> Mapper --> Workflow_P
    Workflow_P -- "fromProto()" --> Mapper --> Workflow_J
```

**Sources:** [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:1|67-157](), [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36](), [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40]()

### Key Conversion Logic
The mapper provides methods to convert complex structures, including nested tasks and maps of parameters.

| Entity | Java Class | Proto Message |
|--------|------------|---------------|
| Workflow Definition | `WorkflowDef` | `WorkflowDefPb.WorkflowDef` |
| Workflow Task | `WorkflowTask` | `WorkflowTaskPb.WorkflowTask` |
| Workflow Execution | `Workflow` | `WorkflowPb.Workflow` |
| Task Execution | `Task` | `TaskPb.Task` |
| Workflow Summary | `WorkflowSummary` | `WorkflowSummaryPb.WorkflowSummary` |

**Sources:** [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:24-54](), [grpc/src/main/proto/model/workflowdef.proto:14](), [grpc/src/main/proto/model/workflowtask.proto:13]()

## Data Models and Serialization

Both protocols rely on the same underlying data models defined in `conductor-common`.

### Workflow and Task Definitions
`WorkflowDef` defines the structure of a workflow, including its version and a list of `WorkflowTask` objects.
[common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-55]()

### Runtime State
`Workflow` and `Task` represent the active state of an execution. These models include fields for status, input/output data, and execution timing.
[common/src/main/java/com/netflix/conductor/common/run/Workflow.java:31-82](), [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java:35-70]()

### Complex Types
Input and output parameters are stored as `Map<String, Object>` in Java, which are mapped to `google.protobuf.Value` in the gRPC protocol to support arbitrary JSON-like structures.
[common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:54](), [grpc/src/main/proto/model/workflowtask.proto:24]()

**Sources:** [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-70](), [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:31-61](), [grpc/src/main/proto/model/workflowdef.proto:14-43]()

---

