<!-- source: DeepWiki mcp.deepwiki.com · repo google/ax · page 2 API & Data Model (ax.io/v1alpha1) · fetched 2026-11-19 -->

# API & Data Model (ax.io/v1alpha1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buf.gen.yaml](buf.gen.yaml)
- [buf.yaml](buf.yaml)
- [hack/tools/buf/go.mod](hack/tools/buf/go.mod)
- [hack/tools/buf/go.sum](hack/tools/buf/go.sum)
- [pkg/apis/v1alpha1/ax.pb.go](pkg/apis/v1alpha1/ax.pb.go)
- [pkg/apis/v1alpha1/ax.proto](pkg/apis/v1alpha1/ax.proto)
- [pkg/apis/v1alpha1/ax_grpc.pb.go](pkg/apis/v1alpha1/ax_grpc.pb.go)
- [pkg/apis/v1alpha1/common.pb.go](pkg/apis/v1alpha1/common.pb.go)
- [pkg/apis/v1alpha1/common.proto](pkg/apis/v1alpha1/common.proto)
- [pkg/apis/v1alpha1/model.pb.go](pkg/apis/v1alpha1/model.pb.go)
- [pkg/apis/v1alpha1/workspace.pb.go](pkg/apis/v1alpha1/workspace.pb.go)
- [pkg/apis/v1alpha1/workspace.proto](pkg/apis/v1alpha1/workspace.proto)

</details>



The `pkg/apis/v1alpha1` package defines the core declarative API schema and data model for AX under the `ax.io/v1alpha1` API group [pkg/apis/v1alpha1/ax.proto:17](). It establishes Kubernetes-style custom resource definitions and gRPC service contracts that govern agent workloads, execution environments, network boundaries, and model providers through Protocol Buffers (`ax.proto`), generated Go bindings (`ax.pb.go`, `ax_grpc.pb.go`), and translation/validation helpers.

Sources: [pkg/apis/v1alpha1/ax.proto:1-57](), [pkg/apis/v1alpha1/ax.pb.go:1-38]()

Title: "Natural Language Space to Code Entity Space (API & Data Model)"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentTaskExecution"]
        B["PreWiredWorkspaces"]
        C["EgressGateways"]
        D["ModelProviders"]
    end

    subgraph "CodeEntitySpace"
        A --> E["Task / pkg/apis/v1alpha1/ax.proto"]
        B --> F["Workspace / pkg/apis/v1alpha1/workspace.proto"]
        C --> G["Gateway / pkg/apis/v1alpha1/gateway.proto"]
        D --> H["Model / pkg/apis/v1alpha1/model.proto"]
    end
```
Sources: [pkg/apis/v1alpha1/ax.proto:19-22]()

---

## Child Page Overview & References

This page acts as a parent overview for the AX API and data model. Detailed field specifications, service methods, and parsing logic are maintained in the following child pages:

### 2.1 Resource Schemas: Task, Workspace, Gateway, Model
Field-by-field reference for the four custom resources in the protos and types: `ObjectMeta`, `TaskSpec`/`TaskStatus` (image, command, env, resources, debug, config, workspace/gateway refs), `WorkspaceSpec`, `GatewaySpec`, `ModelSpec`, YAML manifest shapes, legacy normalizers, and digest pinning rules.
- For details, see [Resource Schemas: Task, Workspace, Gateway, Model](#2.1).

### 2.2 AX gRPC Service
Reference for the AX gRPC service in `ax_grpc.pb.go`/`ax.proto`: `Get`, `List`, `Create`, `Update`, and `Delete` for Tasks, Workspaces, Gateways, and Models, plus `SuspendTask`, `ResumeTask`, error codes, pagination, and the atespace defaulting contract.
- For details, see [AX gRPC Service](#2.2).

### 2.3 Admission Validation & Resource Limits
Server-side admission rules in `internal/apivalidation` (`common.go`, `task.go`, `workspace.go`, `gateway.go`, `model.go`) covering RFC 1123 names/atespaces, workspace path collisions, gateway rule validation, and image digest pinning; plus `internal/resources/quantity.go` CPU millicore and memory parsing into Substrate `ResourceRequirements` and surfaced error reasons.
- For details, see [Admission Validation & Resource Limits](#2.3).

Title: "Control Plane and RPC Interfaces"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        I["ControlPlaneRPCs"]
        J["ResourceLimitsAndValidation"]
    end

    subgraph "CodeEntitySpace"
        I --> K["service AX / pkg/apis/v1alpha1/ax.proto"]
        I --> L["GetTask / CreateTask / SuspendTask / ax_grpc.pb.go"]
        J --> M["ParseResources / internal/resources/quantity.go"]
        J --> N["ResourceList / ResourcesSpec / pkg/apis/v1alpha1/common.proto"]
    end
```
Sources: [pkg/apis/v1alpha1/ax.proto:27-57](), [pkg/apis/v1alpha1/common.proto:30-37]()

---

