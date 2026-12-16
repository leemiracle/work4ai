# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/_static/banner.png](docs/_static/banner.png)
- [docs/_versions.json](docs/_versions.json)
- [docs/concepts/preliminaries/coding-in-python-yaml.md](docs/concepts/preliminaries/coding-in-python-yaml.md)
- [docs/concepts/preliminaries/index.md](docs/concepts/preliminaries/index.md)
- [docs/correct_some_requirements.sh](docs/correct_some_requirements.sh)
- [docs/envs/index.md](docs/envs/index.md)
- [docs/get-started/create-app.md](docs/get-started/create-app.md)
- [docs/get-started/install.md](docs/get-started/install.md)
- [docs/get-started/install/apple-silicon-m1-m2.md](docs/get-started/install/apple-silicon-m1-m2.md)
- [docs/get-started/install/docker.md](docs/get-started/install/docker.md)
- [docs/get-started/install/index.md](docs/get-started/install/index.md)
- [docs/get-started/install/troubleshooting.md](docs/get-started/install/troubleshooting.md)
- [docs/get-started/install/windows.md](docs/get-started/install/windows.md)
- [docs/index.md](docs/index.md)
- [docs/pin_requirements.py](docs/pin_requirements.py)
- [docs/telemetry.md](docs/telemetry.md)
- [extra-requirements.txt](extra-requirements.txt)
- [fastentrypoints.py](fastentrypoints.py)
- [jina/__init__.py](jina/__init__.py)
- [jina/excepts.py](jina/excepts.py)
- [jina/proto/jina_pb2.py](jina/proto/jina_pb2.py)
- [jina/proto/jina_pb2_grpc.py](jina/proto/jina_pb2_grpc.py)
- [jina/resources/extra-requirements.txt](jina/resources/extra-requirements.txt)

</details>



Jina-serve is a framework for building and deploying AI services that communicate via gRPC, HTTP, and WebSockets. It enables developers to scale their services from local development to production while focusing on core logic rather than infrastructure concerns. This page provides a high-level understanding of Jina-serve's architecture, components, and how they work together.

For information about specific components like Deployment, see [Deployment](#2.4), Flow, see [Flow](#2.3), or for client interfaces, see [Client Interface](#3).

## Architecture Overview

Jina-serve is structured in a layered architecture that separates concerns and provides clear interfaces between components:

```mermaid
graph TD
    subgraph "Data Layer"
        BaseDoc["BaseDoc"] --> DocList["DocList"]
    end
    
    subgraph "Serving Layer"
        Executor["Executor"] --> RequestHandler["Request Handler"]
        RequestHandler --> BatchQueue["BatchQueue"]
        RequestHandler --> StreamingHandler["StreamingHandler"]
    end
    
    subgraph "Orchestration Layer"
        Flow["Flow"] --> Deployment["Deployment"]
        Deployment --> Executor
        Flow --> Gateway["Gateway"]
        Gateway --> Deployment
    end
    
    subgraph "Client Layer"
        Client["Client"] --> Gateway
    end
    
    DocList --> Executor
```

Sources: [jina/__init__.py:140-160](), [README.md:38-42]()

The architecture consists of four main layers:

1. **Data Layer**: Provides fundamental data structures (BaseDoc and DocList) for representing and managing data
2. **Serving Layer**: Contains Executors that process data with request handling and batching capabilities
3. **Orchestration Layer**: Manages Flows and Deployments to coordinate Executors and their scaling
4. **Client Layer**: Provides interfaces for communicating with services via various protocols

## Request Processing Flow

This diagram shows how requests flow through the Jina-serve system:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Gateway as "Gateway"
    participant Flow as "Flow"
    participant Head as "HeadRuntime"
    participant Workers as "WorkerRuntime"
    
    Client->>Gateway: "post(on='/', inputs=DocList)"
    Gateway->>Flow: "route_requests()"
    Flow->>Head: "forward_request()"
    
    alt Sharding Enabled
        Head->>Workers: "distribute_to_shards()"
        Workers-->>Head: "aggregate_results()"
    else Replicas for Scaling
        Head->>Workers: "load_balance_to_replicas()"
        Workers-->>Head: "return_results()"
    end
    
    Head-->>Flow: "return_processed_results()"
    Flow-->>Gateway: "combine_results()"
    Gateway-->>Client: "return DocList"
    
    note over Workers: "dynamic_batching may be<br/>applied for better throughput"
```

Sources: [README.md:78-101]()

1. The Client sends a request to the Gateway
2. The Gateway routes the request through the Flow
3. The Flow forwards the request to the appropriate HeadRuntime
4. The HeadRuntime distributes the request to WorkerRuntimes (using sharding or load balancing)
5. The WorkerRuntimes process the request and return results
6. Results flow back through the same path to the Client

## Core Components

### Document and DocArray

Document (BaseDoc) and DocList are the fundamental data structures in Jina-serve, provided by the DocArray package. They represent multimodal data with standardized formats for transmission between components.

```mermaid
classDiagram
    class BaseDoc {
        "+text: str"
        "+tensor: ndarray"
        "+tags: dict"
    }
    
    class DocList {
        "+append(doc)"
        "+extend(docs)"
        "+__getitem__(idx)"
        "+__len__()"
    }
    
    DocList --> BaseDoc
```

Sources: [jina/_docarray.py](), [jina/__init__.py:143]()

### Executor

Executors are the processing units in Jina-serve that contain application logic. They process Documents using methods decorated with `@requests`.

```mermaid
classDiagram
    class Executor {
        "+__init__(**kwargs)"
        "+@requests(on='/', **kwargs)"
        "+handle(docs, **kwargs)"
    }
    
    class "dynamic_batching" {
        "+preferred_batch_size: int"
        "+timeout: int"
    }
    
    class "requests" {
        "+on: str"
    }
    
    "requests" --> Executor
    "dynamic_batching" --> Executor
```

Sources: [jina/__init__.py:156-157](), [README.md:62-77]()

Example Executor:
```python
from jina import Executor, requests
from docarray import DocList
from docarray.documents import TextDoc

class MyExecutor(Executor):
    @requests
    def process(self, docs: DocList[TextDoc], **kwargs) -> DocList[TextDoc]:
        for doc in docs:
            doc.text += ' processed'
        return docs
```

### Deployment

Deployments serve Executors and manage their lifecycle, including scaling through replicas and shards.

```mermaid
classDiagram
    class Deployment {
        "+__init__(uses=Executor, **kwargs)"
        "+start()"
        "+close()"
        "+block()"
    }
    
    class HeadRuntime {
        "+__init__(**kwargs)"
        "+start()"
        "+close()"
    }
    
    class WorkerRuntime {
        "+__init__(**kwargs)"
        "+start()"
        "+close()"
    }
    
    Deployment --> HeadRuntime
    Deployment --> WorkerRuntime
    WorkerRuntime --> Executor
```

Sources: [jina/__init__.py:148-149](), [README.md:86-90]()

A Deployment can be created and run with:
```python
from jina import Deployment
from my_executor import MyExecutor

dep = Deployment(uses=MyExecutor, replicas=3)

with dep:
    dep.block()
```

### Flow

Flows orchestrate multiple Deployments into a processing pipeline, enabling complex data processing workflows.

```mermaid
classDiagram
    class Flow {
        "+__init__(**kwargs)"
        "+add(uses=Executor, **kwargs)"
        "+start()"
        "+close()"
        "+post(on='/', inputs=DocList, **kwargs)"
        "+block()"
    }
    
    Flow --> Deployment
    Flow --> Gateway
```

Sources: [jina/__init__.py:150-153](), [README.md:117-125]()

A Flow can be created and run with:
```python
from jina import Flow
from my_executor import MyExecutor, AnotherExecutor

flow = Flow(port=12345).add(uses=MyExecutor, replicas=3).add(uses=AnotherExecutor)

with flow:
    flow.block()
```

### Gateway

Gateways serve as the entry point for clients and route requests to the appropriate Executors. They support multiple protocols (gRPC, HTTP, WebSocket).

```mermaid
classDiagram
    class Gateway {
        "+__init__(**kwargs)"
        "+start()"
        "+close()"
    }
    
    Gateway --> GRPCGatewayRuntime
    Gateway --> HTTPGatewayRuntime
    Gateway --> WebSocketGatewayRuntime
```

Sources: [jina/__init__.py:160](), [docs/concepts/preliminaries/index.md:132-135]()

### Client

Clients connect to Gateways or Deployments to send and receive data using various protocols.

```mermaid
classDiagram
    class Client {
        "+__init__(host=str, port=int, protocol=str, **kwargs)"
        "+post(on='/', inputs=DocList, **kwargs)"
        "+stream(on='/', inputs=DocList, **kwargs)"
    }
```

Sources: [jina/__init__.py:146](), [README.md:102-112](), [docs/concepts/preliminaries/index.md:153-154]()

Example Client usage:
```python
from jina import Client
from docarray import DocList
from docarray.documents import TextDoc

client = Client(port=12345)
docs = DocList[TextDoc]([TextDoc(text='hello')])
response = client.post('/', inputs=docs, return_type=DocList[TextDoc])
```

## Deployment Options

Jina-serve supports multiple deployment options to fit different environments and scales:

```mermaid
graph TD
    subgraph "Deployment Options"
        Local["Local Deployment"]
        Docker["Docker Container"]
        K8s["Kubernetes Deployment"]
        DockerCompose["Docker Compose Deployment"]
        JCloud["Jina AI Cloud"]
    end
    
    Flow --> Local
    Flow --> Docker
    Flow --> K8s
    Flow --> DockerCompose
    Flow --> JCloud
    
    Deployment --> Local
    Deployment --> Docker
    Deployment --> K8s
    Deployment --> DockerCompose
```

Sources: [README.md:127-192](), [docs/concepts/preliminaries/index.md:139-151]()

1. **Local Deployment**: Run Jina-serve directly on your local machine
2. **Docker Container**: Package Executors and Flows in Docker containers
3. **Kubernetes**: Deploy Jina-serve on Kubernetes clusters with built-in export tools
4. **Docker Compose**: Use Docker Compose for multi-container deployment
5. **Jina AI Cloud**: One-click deployment to Jina's managed cloud service

## Advanced Features

### Dynamic Batching

Dynamic batching improves throughput by processing multiple requests in a single batch:

```mermaid
graph TD
    Request1["Request 1"] --> BatchQueue["BatchQueue"]
    Request2["Request 2"] --> BatchQueue
    Request3["Request 3"] --> BatchQueue
    
    BatchQueue --> Batch["Batch (preferred_batch_size)"]
    Batch --> Executor["Executor.handle()"]
    Executor --> Results["Processed Results"]
    Results --> Response1["Response 1"]
    Results --> Response2["Response 2"]
    Results --> Response3["Response 3"]
```

Sources: [jina/__init__.py:157](), [README.md:127-152]()

Configuration example:
```yaml
jtype: Deployment
with:
  uses: TextToImage
  uses_dynamic_batching:
    /default:
      preferred_batch_size: 10
      timeout: 200
```

### Streaming

Streaming enables real-time data processing, such as token-by-token output for LLMs:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant Executor
    
    Client->>Gateway: "stream_request()"
    Gateway->>Executor: "stream_request()"
    loop Token Generation
        Executor-->>Gateway: "yield token"
        Gateway-->>Client: "yield token"
    end
```

Sources: [README.md:201-269](), [docs/concepts/preliminaries/index.md:143-152]()

Example streaming implementation:
```python
@requests(on='/stream')
async def stream_tokens(self, doc: PromptDocument, **kwargs) -> ModelOutputDocument:
    # Process input
    for token in generate_tokens(doc.prompt, doc.max_tokens):
        yield ModelOutputDocument(
            token_id=token.id,
            generated_text=token.text,
        )
```

### Scaling Features

Jina-serve provides multiple scaling options:

```mermaid
graph TD
    subgraph "Scaling"
        Replicas["Replicas (Parallel Processing)"]
        Shards["Shards (Data Partitioning)"]
    end
    
    Deployment --> Replicas
    Deployment --> Shards
    
    Replicas --> Replica1["Replica 1"]
    Replicas --> Replica2["Replica 2"]
    Replicas --> Replica3["Replica 3"]
    
    Shards --> Shard1["Shard 1"]
    Shards --> Shard2["Shard 2"]
```

Sources: [README.md:127-152](), [docs/concepts/preliminaries/index.md:146-147]()

- **Replicas**: Multiple instances of an Executor running in parallel for increased throughput
- **Shards**: Partitioning data across multiple Executors for distributed processing

Example configuration:
```yaml
jtype: Deployment
with:
  uses: TextToImage
  replicas: 2
  shards: 3
```

## Summary

Jina-serve provides a comprehensive framework for building AI services with powerful features:

- **Document-based data handling** with DocArray integration
- **Executor-based processing** for implementing business logic
- **Orchestration with Deployment and Flow** for scalable service management
- **Multi-protocol support** (gRPC, HTTP, WebSocket) for versatile client communication
- **Advanced features** including dynamic batching, streaming, and multiple scaling options
- **Multiple deployment options** from local development to cloud production

This foundation enables developers to build complex AI services while focusing on their core application logic rather than infrastructure concerns.

Sources: [README.md:7-16]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/proto/docs.md](docs/proto/docs.md)
- [jina/orchestrate/deployments/__init__.py](jina/orchestrate/deployments/__init__.py)
- [jina/orchestrate/flow/base.py](jina/orchestrate/flow/base.py)
- [jina/orchestrate/pods/__init__.py](jina/orchestrate/pods/__init__.py)
- [jina/orchestrate/pods/container.py](jina/orchestrate/pods/container.py)
- [jina/orchestrate/pods/helper.py](jina/orchestrate/pods/helper.py)
- [jina/parsers/__init__.py](jina/parsers/__init__.py)
- [jina/parsers/flow.py](jina/parsers/flow.py)
- [jina/parsers/orchestrate/base.py](jina/parsers/orchestrate/base.py)
- [jina/parsers/orchestrate/pod.py](jina/parsers/orchestrate/pod.py)
- [jina/parsers/orchestrate/runtimes/container.py](jina/parsers/orchestrate/runtimes/container.py)
- [jina/parsers/orchestrate/runtimes/remote.py](jina/parsers/orchestrate/runtimes/remote.py)
- [jina/parsers/orchestrate/runtimes/worker.py](jina/parsers/orchestrate/runtimes/worker.py)
- [jina/serve/executors/__init__.py](jina/serve/executors/__init__.py)
- [jina_cli/autocomplete.py](jina_cli/autocomplete.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/instrumentation/conftest.py](tests/integration/instrumentation/conftest.py)
- [tests/integration/monitoring/test_manual_flow.py](tests/integration/monitoring/test_manual_flow.py)
- [tests/integration/monitoring/test_monitoring.py](tests/integration/monitoring/test_monitoring.py)
- [tests/unit/orchestrate/pods/container/test_container_pod.py](tests/unit/orchestrate/pods/container/test_container_pod.py)

</details>



This document provides an overview of the Jina-serve system architecture, explaining the key components and their interactions. Jina-serve is a framework for building and deploying AI services that communicate via gRPC, HTTP, and WebSockets, allowing users to scale services from local development to production.

## Layered Architecture Overview

Jina-serve implements a layered architecture that separates different concerns within the system, enabling modularity and flexibility.

```mermaid
graph TD
    subgraph "Data Layer"
        BaseDoc["BaseDoc"] --> DocList["DocList"]
    end
    
    subgraph "Serving Layer"
        Executor["Executor"] --> |"decorators"| RequestHandler["Request Handler"]
        RequestHandler --> |"dynamic batching"| BatchQueue["BatchQueue"]
        RequestHandler --> |"streaming"| StreamingHandler["Streaming Handler"]
    end
    
    subgraph "Orchestration Layer"
        Flow["Flow"] --> |"contains"| Deployment["Deployment"]
        Deployment --> |"runs"| Executor
        Flow --> |"entrypoint"| Gateway["Gateway"]
        Gateway --> |"routes to"| Deployment
    end
    
    subgraph "Client Layer"
        Client["Client"] --> |"communicates with"| Gateway
        Client --> |"protocols"| GRPC["gRPC"]
        Client --> |"protocols"| HTTP["HTTP"]
        Client --> |"protocols"| WebSocket["WebSocket"]
    end
    
    DocList --> Executor
```

Sources: [README.md:7-43](). [jina/orchestrate/flow/base.py:105-115]().

### Data Layer

The Data Layer represents the fundamental data structures used throughout the system:

- **BaseDoc**: The atomic data unit, representing a document or piece of data to be processed
- **DocList**: A collection of BaseDoc objects, used for batch processing

These structures allow for consistent data representation across all components in the system.

Sources: [README.md:38-42]().

### Serving Layer

The Serving Layer contains the core processing components:

- **Executor**: Implements the business logic for processing documents
- **Request Handler**: Manages the flow of requests to executors, including concurrency control
- **BatchQueue**: Implements dynamic batching for optimizing throughput
- **StreamingHandler**: Manages streaming capabilities for real-time data processing

Sources: [jina/serve/executors/__init__.py:344-561]().

### Orchestration Layer

The Orchestration Layer manages the system components and their interactions:

- **Flow**: The top-level orchestrator that chains multiple deployments into a pipeline
- **Deployment**: Manages one or more executors and handles scaling (replicas and shards)
- **Gateway**: Serves as the entry point for all client requests, routes requests to the appropriate deployments

Sources: [jina/orchestrate/flow/base.py:105-145](), [jina/orchestrate/deployments/__init__.py:142-153]().

### Client Layer

The Client Layer provides interfaces for external systems to interact with Jina-serve:

- **Client**: Provides API for sending requests to the Gateway
- **Protocol Support**: Includes gRPC, HTTP, and WebSocket interfaces

## Key Components in Detail

### Flow Component

The Flow is the main orchestration component in Jina-serve. It manages deployments and defines the processing pipeline.

```mermaid
classDiagram
    class Flow {
        +_deployment_nodes: OrderedDict
        +_inspect_deployments: Dict
        +_build_level: FlowBuildLevel
        +add(uses, name, etc): Flow
        +start(): Flow
        +block(): Flow
        +close()
        +to_kubernetes_yaml()
        +to_docker_compose_yaml()
    }
    
    Flow --> Deployment: contains
    Flow --> Client: creates
```

Flows can be defined in Python code or YAML configuration, and can be visualized or exported to deployment platforms.

Sources: [jina/orchestrate/flow/base.py:105-145](), [jina/orchestrate/flow/base.py:366-532]().

### Deployment Component

A Deployment is responsible for managing executors, handling their lifecycle and scaling options.

```mermaid
classDiagram
    class Deployment {
        +name: str
        +args: Namespace
        +_replica_set: ReplicaSet
        +start(): Deployment
        +close()
    }
    
    class ReplicaSet {
        +deployment_args: Namespace
        +args: List[Namespace]
        +shard_id: int
        +_pods: List[Pod]
        +head_pod: Pod
    }
    
    Deployment --> ReplicaSet: contains
    ReplicaSet --> Pod: contains
```

Deployments provide several scaling features:
- **Replicas**: Multiple identical instances for parallel processing
- **Shards**: Data partitioning across multiple executors
- **Dynamic Batching**: Efficient processing of incoming requests

Sources: [jina/orchestrate/deployments/__init__.py:142-153](), [jina/orchestrate/deployments/__init__.py:149-232]().

### Executor Component

Executors contain the business logic for processing documents. They are implemented as Python classes with decorated methods.

```mermaid
classDiagram
    class BaseExecutor {
        +metas: Dict
        +requests: Dict
        +dynamic_batching: Dict
        +_lock: AsyncExitStack
        +_write_lock: threading.Lock
    }
    
    class FunctionWithSchema {
        +fn: Callable
        +is_generator: bool
        +is_batch_docs: bool
        +is_singleton_doc: bool
        +request_schema: Type
        +response_schema: Type
    }
    
    BaseExecutor --> FunctionWithSchema: contains in requests
```

Executors include features like:
- **Request handling**: Methods decorated with `@requests` to define endpoints
- **Dynamic batching**: Optimizing throughput by batching requests
- **Streaming support**: Handling token-by-token processing for LLMs

Sources: [jina/serve/executors/__init__.py:344-440](), [README.md:63-77]().

### Gateway Component

The Gateway is the entry point for all client requests, handling protocol conversion and routing.

```mermaid
classDiagram
    class Gateway {
        +protocol: List[ProtocolType]
        +port: int
        +graph_description: Dict
        +deployments_addresses: Dict
        +deployments_metadata: Dict
    }
    
    Gateway --> "gRPC Server": exposes
    Gateway --> "HTTP Server": exposes
    Gateway --> "WebSocket Server": exposes
    Gateway --> "TopologyGraph": uses for routing
```

The Gateway handles:
- Multiple protocol support (gRPC, HTTP, WebSocket)
- Request routing based on graph description
- Load balancing across deployments

Sources: [jina/parsers/orchestrate/runtimes/remote.py:114-174](), [jina/parsers/__init__.py:64-100]().

## Request Processing Flow

The diagram below illustrates how requests flow through the system:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant Flow
    participant Head as "Deployment Head"
    participant Workers as "Executor Workers"
    
    Client->>Gateway: Send request (gRPC/HTTP/WebSocket)
    Gateway->>Flow: Route request according to graph
    Flow->>Head: Forward to appropriate Deployment
    
    alt Sharding Enabled
        Head->>Workers: Distribute to shards
        Workers-->>Head: Aggregate results
    else Replicas for Scaling
        Head->>Workers: Load balance to replicas
        Workers-->>Head: Return results
    end
    
    Head-->>Flow: Return processed results
    Flow-->>Gateway: Send response
    Gateway-->>Client: Return final response
    
    note over Head,Workers: Dynamic batching may be applied for better throughput
```

Sources: [jina/orchestrate/pods/__init__.py:264-350](), [jina/orchestrate/deployments/__init__.py:305-462]().

## Deployment and Runtime Options

Jina-serve provides multiple deployment options to suit different environments:

```mermaid
graph TD
    subgraph "Runtime Types"
        WorkerRuntime["WorkerRuntime"]
        HeadRuntime["HeadRuntime"]
        GatewayRuntime["GatewayRuntime"]
    end
    
    subgraph "Deployment Options"
        Local["Local Deployment"]
        Docker["Docker Container"]
        K8s["Kubernetes"]
        DockerCompose["Docker Compose"]
        JCloud["Jina AI Cloud"]
    end
    
    Flow --> K8sYAML["K8s YAML Export"]
    Flow --> DockerComposeYAML["Docker Compose YAML"]
    Flow --> JCloud
    
    Deployment --> WorkerRuntime: uses
    Deployment --> HeadRuntime: uses for multi-shards
    Flow --> GatewayRuntime: creates
    
    WorkerRuntime --> Local: can run in
    WorkerRuntime --> Docker: can run in
    WorkerRuntime --> K8s: can run in
    WorkerRuntime --> DockerCompose: can run in
```

Sources: [jina/orchestrate/pods/container.py:310-357](), [README.md:175-201]().

### Local Deployment

For development and testing, components run as local processes on the host machine.

### Container-Based Deployment

Executors and gateways can be run inside Docker containers for better isolation and dependency management.

### Kubernetes Deployment

Export flows to Kubernetes YAML for production deployment, leveraging Kubernetes for orchestration and scaling.

### Jina AI Cloud

One-click deployment to Jina's managed cloud platform for easy production hosting.

## Scaling Features

Jina-serve provides multiple mechanisms for scaling:

1. **Replicas**: Multiple identical instances of an executor for parallel processing
2. **Shards**: Partitioning data across multiple executors
3. **Dynamic Batching**: Optimizing throughput by batching requests together

```mermaid
graph TD
    subgraph "Scaling Strategies"
        Replicas["Replicas (Horizontal Scaling)"]
        Shards["Shards (Data Partitioning)"]
        DynamicBatching["Dynamic Batching (Throughput)"]
    end
    
    Deployment --> Replicas: supports
    Deployment --> Shards: supports
    Executor --> DynamicBatching: supports
    
    Replicas --> LoadBalancing["Load Balancing"]
    Shards --> DataPartitioning["Data Partitioning"]
    DynamicBatching --> ModelEfficiency["Model Efficiency"]
```

Sources: [jina/orchestrate/deployments/__init__.py:142-153](), [README.md:129-152]().

## Advanced Features

### Streaming Support

Streaming capabilities for real-time token-by-token processing, particularly useful for LLM applications:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant LLMExecutor
    
    Client->>Gateway: Stream request
    Gateway->>LLMExecutor: Stream request
    
    loop Token Generation
        LLMExecutor->>LLMExecutor: Generate token
        LLMExecutor-->>Gateway: Yield token
        Gateway-->>Client: Stream token
    end
```

Sources: [README.md:201-269]().

### Monitoring and Instrumentation

Built-in monitoring capabilities with Prometheus metrics and OpenTelemetry integration:

```mermaid
graph TD
    Flow --> |"enables"| Monitoring["Monitoring"]
    Deployment --> |"enables"| Monitoring
    Executor --> |"enables"| Monitoring
    
    Monitoring --> PrometheusMetrics["Prometheus Metrics"]
    Monitoring --> OTelTracing["OpenTelemetry Tracing"]
    Monitoring --> OTelMetrics["OpenTelemetry Metrics"]
```

Sources: [tests/integration/monitoring/test_monitoring.py:42-290]().

### Stateful Deployments

Support for stateful operations with consensus-based replication:

```mermaid
graph TD
    Deployment --> |"enables with stateful=True"| StatefulDeployment["Stateful Deployment"]
    
    StatefulDeployment --> RaftConsensus["Raft Consensus"]
    StatefulDeployment --> ReplicaVoting["Replica Voting"]
    
    RaftConsensus --> LeaderElection["Leader Election"]
    RaftConsensus --> LogReplication["Log Replication"]
```

Sources: [jina/orchestrate/deployments/__init__.py:71-104](), [jina/parsers/orchestrate/pod.py:297-319]().

## System Component Relationships

The following diagram illustrates the relationship between key system components and how they interact:

```mermaid
graph TD
    Client["Client"] --> |"sends requests to"| Gateway["Gateway"]
    Gateway --> |"routes to"| Flow["Flow"]
    
    Flow --> |"manages"| Deployment1["Deployment-1"]
    Flow --> |"manages"| Deployment2["Deployment-2"]
    Flow --> |"manages"| Deployment3["Deployment-3"]
    
    Deployment1 --> |"contains"| Head1["Head"]
    Head1 --> |"manages"| Shard1_1["Shard-1"]
    Head1 --> |"manages"| Shard1_2["Shard-2"]
    
    Shard1_1 --> |"runs"| Replica1_1_1["Replica-1"]
    Shard1_1 --> |"runs"| Replica1_1_2["Replica-2"]
    
    Shard1_2 --> |"runs"| Replica1_2_1["Replica-1"]
    
    Deployment2 --> |"contains"| Executor2["Executor"]
    
    Deployment3 --> |"contains"| Head3["Head"]
    Head3 --> |"manages"| Shard3_1["Shard-1"]
    
    Shard3_1 --> |"runs"| Replica3_1_1["Replica-1"]
```

Sources: [jina/orchestrate/flow/base.py:105-145](), [jina/orchestrate/deployments/__init__.py:142-153]().

## Conclusion

Jina-serve provides a comprehensive framework for building and deploying AI services with a layered architecture that separates concerns between data representation, processing logic, orchestration, and client interfaces. This architecture enables flexibility, scalability, and maintainability, allowing users to build complex AI pipelines that can scale from local development to production environments.

The system's key strengths include:
- Modular design with clear separation of concerns
- Multiple scaling options (replicas, shards, dynamic batching)
- Support for different communication protocols
- Various deployment options (local, Docker, Kubernetes, cloud)
- Advanced features like streaming, monitoring, and stateful operations

Sources: [README.md:7-43](), [jina/orchestrate/flow/base.py:105-145](), [jina/orchestrate/deployments/__init__.py:142-153](), [jina/serve/executors/__init__.py:344-561]().

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/_versions.json](docs/_versions.json)
- [docs/correct_some_requirements.sh](docs/correct_some_requirements.sh)
- [docs/pin_requirements.py](docs/pin_requirements.py)
- [extra-requirements.txt](extra-requirements.txt)
- [fastentrypoints.py](fastentrypoints.py)
- [jina/__init__.py](jina/__init__.py)
- [jina/enums.py](jina/enums.py)
- [jina/excepts.py](jina/excepts.py)
- [jina/helper.py](jina/helper.py)
- [jina/proto/__init__.py](jina/proto/__init__.py)
- [jina/proto/jina_pb2.py](jina/proto/jina_pb2.py)
- [jina/proto/jina_pb2_grpc.py](jina/proto/jina_pb2_grpc.py)
- [jina/resources/extra-requirements.txt](jina/resources/extra-requirements.txt)
- [tests/unit/test_helper.py](tests/unit/test_helper.py)

</details>



This page explains the core concepts and terminology used throughout Jina Serve, providing a foundation for understanding how the system works and how its components interact. For information about specific architecture details, see [Architecture](#1.1).

## Layered Architecture Overview

Jina Serve follows a layered architecture that separates concerns and provides clear boundaries between different aspects of the system:

```mermaid
graph TD
    subgraph "Data Layer"
        BaseDoc["BaseDoc"] --> DocList["DocList"]
    end
    
    subgraph "Serving Layer"
        Executor["Executor"] --> |decorators| RequestHandler["Request Handler"]
        RequestHandler --> |optimization| BatchQueue["Dynamic Batching"]
        RequestHandler --> |real-time| StreamingHandler["Streaming Handler"]
    end
    
    subgraph "Orchestration Layer"
        Flow["Flow"] --> |contains| Deployment["Deployment"]
        Deployment --> |runs| Executor
        Flow --> |entrypoint| Gateway["Gateway"]
        Gateway --> |routes to| Deployment
    end
    
    subgraph "Client Layer"
        Client["Client"] --> |communicates with| Gateway
        Client --> |protocols| GRPC["gRPC"]
        Client --> |protocols| HTTP["HTTP"]
        Client --> |protocols| WebSocket["WebSocket"]
    end
    
    DocList --> Executor
```

Sources: [README.md:37-42](). [jina/__init__.py:139-160]().

## Core Data Structures

### Document

`Document` is the fundamental data unit in Jina Serve. It serves as a universal container for data of any type (text, images, audio, etc.) with built-in support for embeddings, properties, and relationships.

Key characteristics:
- Self-contained unit with content, metadata, and embeddings
- Supports nested structure with parent-child relationships
- Uniquely identified with an ID
- Passed between Executors for processing

### DocList/DocumentArray

`DocList` is a specialized container that holds multiple `Document` objects. It enables:

- Batch processing of documents
- Type-checking for contained documents
- Efficient serialization for network transmission

```mermaid
graph TD
    subgraph "Data Structures"
        BaseDoc["BaseDoc (Schema Definition)"] --> |extends| Document["Document (Data Container)"]
        Document --> |stored in| DocList["DocList (Typed Collection)"]
    end
    
    subgraph "Usage Example"
        InputDoc["TextDocument"] --> |processing| Executor["Executor"]
        Executor --> OutputDoc["ProcessedDocument"]
        
        InputDoc -.- |inherits from| BaseDoc
        OutputDoc -.- |inherits from| BaseDoc
    end
```

Sources: [jina/_docarray/__init__.py](), [README.md:53-76]()

## Executor

The `Executor` is the core processing unit in Jina Serve. It encapsulates AI/ML logic and performs operations on Documents.

Key characteristics:
- Implements business logic for processing documents
- Decorates methods with `@requests` to handle specific endpoints
- Supports stateful processing with lifecycle management
- Can be easily containerized and shared

Example of an Executor implementation:

```python
from jina import Executor, requests
from docarray import DocList, BaseDoc

class Prompt(BaseDoc):
    text: str

class Generation(BaseDoc):
    prompt: str
    text: str

class StableLM(Executor):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.generator = pipeline('text-generation', model='stabilityai/stablelm-base-alpha-3b')

    @requests
    def generate(self, docs: DocList[Prompt], **kwargs) -> DocList[Generation]:
        generations = DocList[Generation]()
        prompts = docs.text
        llm_outputs = self.generator(prompts)
        for prompt, output in zip(prompts, llm_outputs):
            generations.append(Generation(prompt=prompt, text=output))
        return generations
```

Sources: [README.md:48-78](), [jina/serve/executors/__init__.py]()

## Flow

A `Flow` is a high-level orchestration mechanism that connects multiple components (like Executors and Gateways) into a processing pipeline. Flows represent the application topology and handle communication between components.

Key characteristics:
- Defines the execution pipeline
- Manages communication between components
- Handles scaling (replicas, shards)
- Provides various deployment options

```mermaid
graph LR
    Client["Client"] --> |sends requests| Gateway["Gateway"]
    
    subgraph "Flow"
        Gateway --> |routes| Exec1["Executor A"]
        Exec1 --> |forwards| Exec2["Executor B"]
        Exec2 --> |forwards| Exec3["Executor C"]
        Exec3 --> |returns to| Gateway
    end
    
    Gateway --> |responds| Client
```

Sources: [README.md:115-125](), [jina/orchestrate/flow/base.py]()

## Deployment

A `Deployment` is responsible for running one or more instances of an Executor. It manages the runtime, scaling, and communication aspects of Executors.

Key characteristics:
- Manages Executor lifecycle
- Provides scaling options (replicas, shards)
- Supports different runtime environments
- Can be deployed as standalone service

```mermaid
graph TD
    subgraph "Deployment Options"
        Local["Local Deployment"]
        Docker["Docker Container"]
        K8s["Kubernetes Pod"]
        JCloud["Jina AI Cloud"]
    end
    
    subgraph "Deployment Architecture"
        Head["Head Runtime"] --> |load balances| Worker1["Worker Runtime 1"]
        Head --> |load balances| Worker2["Worker Runtime 2"]
        Head --> |load balances| Worker3["Worker Runtime 3"]
        
        Worker1 --> |runs| Exec1["Executor Instance 1"]
        Worker2 --> |runs| Exec2["Executor Instance 2"]
        Worker3 --> |runs| Exec3["Executor Instance 3"]
    end
    
    Local --> Head
    Docker --> Head
    K8s --> Head
    JCloud --> Head
```

Sources: [README.md:137-152](), [jina/orchestrate/deployments/__init__.py]()

## Gateway

The `Gateway` serves as the entry point for all external requests to a Jina Serve application. It exposes endpoints via different protocols and routes requests to the appropriate components.

Key characteristics:
- Handles protocol conversion (gRPC, HTTP, WebSocket)
- Routes requests to Executors
- Manages request/response lifecycle
- Implements streaming capabilities

Sources: [jina/serve/runtimes/gateway/gateway.py](), [README.md]()

## Client Interface

The `Client` provides a programmatic way to interact with Jina Serve applications. It handles communication protocols, request formatting, and response handling.

```mermaid
graph LR
    subgraph "Client Side"
        App["Application"] --> |uses| Client["Jina Client"]
        Client --> |serializes to| Proto["Protocol (gRPC/HTTP/WebSocket)"]
    end
    
    subgraph "Server Side"
        Proto --> |deserializes to| Gateway["Gateway"]
        Gateway --> |routes to| Flow["Flow/Deployment"]
    end
```

Example of client usage:

```python
from jina import Client
from docarray import DocList
from executor import Prompt, Generation

client = Client(port=12345)
prompt = Prompt(text='suggest an interesting image generation prompt')
response = client.post('/', inputs=[prompt], return_type=DocList[Generation])
```

Sources: [README.md:102-112](), [jina/clients/__init__.py]()

## Scaling Mechanisms

Jina Serve provides several mechanisms for scaling applications to handle increased load:

### Replicas

Multiple identical instances of an Executor that can process requests in parallel, improving throughput.

### Shards

Partitioning of data across multiple Executors, each handling a subset of the data. Useful for distributing large datasets or workloads.

### Dynamic Batching

Optimization technique that collects individual requests into optimal batch sizes for efficient model inference.

```mermaid
graph TD
    subgraph "Scaling Options"
        Replicas["Replicas (Same Data, Parallel Processing)"]
        Shards["Shards (Data Partitioning)"]
        DynamicBatching["Dynamic Batching (Request Optimization)"]
    end
    
    subgraph "Example Configuration"
        Config["Deployment Configuration"]
        Config --> |specifies| RepConfig["replicas: 2"]
        Config --> |specifies| EnvConfig["env: CUDA_VISIBLE_DEVICES: RR"]
        Config --> |specifies| BatchConfig["uses_dynamic_batching: preferred_batch_size: 10"]
    end
```

Sources: [README.md:132-152](), [jina/serve/executors/decorators.py]()

## Protocol Support

Jina Serve supports multiple communication protocols:

- **gRPC**: Default protocol offering high performance for most applications
- **HTTP**: RESTful API access, useful for web integration
- **WebSocket**: Real-time bidirectional communication for streaming applications

```mermaid
graph TD
    Client["Client"] --> |Protocol Selection| Proto["Protocol"]
    Proto --> GRPC["gRPC (Default)"]
    Proto --> HTTP["HTTP REST"]
    Proto --> WS["WebSocket"]
    
    GRPC --> Gateway["Gateway"]
    HTTP --> Gateway
    WS --> Gateway
```

Sources: [jina/enums.py:187-196](), [README.md]()

## Streaming Capabilities

Jina Serve provides native support for streaming responses, particularly useful for LLM applications that generate token-by-token output.

Key characteristics:
- Asynchronous processing
- Token-by-token generation
- Real-time transmission to clients

Example of streaming implementation:

```python
@requests(on='/stream')
async def task(self, doc: PromptDocument, **kwargs) -> ModelOutputDocument:
    # Initialize LLM
    for token in generate_tokens():
        # Yield each token as it's generated
        yield ModelOutputDocument(
            token_id=token_id,
            generated_text=current_text,
        )
```

Sources: [README.md:202-268]()

## Deployment Options

Jina Serve provides multiple deployment options:

### Local Development

Run Flows and Deployments directly on a local machine for development.

### Containerization

Package Executors as Docker containers with Jina Hub for sharing and reuse.

### Kubernetes and Docker Compose

Deploy complex Flows to production environments using K8s or Docker Compose.

### JCloud

One-click deployment to Jina AI Cloud for managed services.

Sources: [README.md:158-199]()

## Life Cycle of a Request

Understanding how a request flows through the system is essential:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant Flow
    participant Deployment
    participant Executor
    
    Client->>Gateway: Send request (gRPC/HTTP/WebSocket)
    Gateway->>Flow: Route request
    Flow->>Deployment: Forward to appropriate deployment
    Deployment->>Executor: Process with executor
    Executor-->>Deployment: Return processed results
    Deployment-->>Flow: Return results
    Flow-->>Gateway: Combine results
    Gateway-->>Client: Return response
```

Sources: [README.md](), [jina/serve/runtimes/__init__.py]()

## Environment Configuration

Jina Serve uses environment variables and configuration files to customize behavior:

- **JINA_MP_START_METHOD**: Controls multiprocessing start method
- **JINA_LOG_NO_COLOR**: Disables colored logging
- **JINA_RANDOM_PORT_MIN/MAX**: Controls range for random port assignment

Sources: [jina/__init__.py:50-74](), [jina/helper.py:450-501]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/_versions.json](docs/_versions.json)
- [docs/correct_some_requirements.sh](docs/correct_some_requirements.sh)
- [docs/pin_requirements.py](docs/pin_requirements.py)
- [extra-requirements.txt](extra-requirements.txt)
- [fastentrypoints.py](fastentrypoints.py)
- [jina/__init__.py](jina/__init__.py)
- [jina/excepts.py](jina/excepts.py)
- [jina/orchestrate/deployments/__init__.py](jina/orchestrate/deployments/__init__.py)
- [jina/orchestrate/flow/base.py](jina/orchestrate/flow/base.py)
- [jina/orchestrate/pods/__init__.py](jina/orchestrate/pods/__init__.py)
- [jina/orchestrate/pods/container.py](jina/orchestrate/pods/container.py)
- [jina/orchestrate/pods/helper.py](jina/orchestrate/pods/helper.py)
- [jina/parsers/__init__.py](jina/parsers/__init__.py)
- [jina/parsers/flow.py](jina/parsers/flow.py)
- [jina/parsers/orchestrate/base.py](jina/parsers/orchestrate/base.py)
- [jina/parsers/orchestrate/pod.py](jina/parsers/orchestrate/pod.py)
- [jina/parsers/orchestrate/runtimes/container.py](jina/parsers/orchestrate/runtimes/container.py)
- [jina/parsers/orchestrate/runtimes/remote.py](jina/parsers/orchestrate/runtimes/remote.py)
- [jina/parsers/orchestrate/runtimes/worker.py](jina/parsers/orchestrate/runtimes/worker.py)
- [jina/proto/jina_pb2.py](jina/proto/jina_pb2.py)
- [jina/proto/jina_pb2_grpc.py](jina/proto/jina_pb2_grpc.py)
- [jina/resources/extra-requirements.txt](jina/resources/extra-requirements.txt)
- [jina/serve/executors/__init__.py](jina/serve/executors/__init__.py)
- [jina_cli/autocomplete.py](jina_cli/autocomplete.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/instrumentation/conftest.py](tests/integration/instrumentation/conftest.py)
- [tests/unit/orchestrate/pods/container/test_container_pod.py](tests/unit/orchestrate/pods/container/test_container_pod.py)

</details>



This page provides an overview of the fundamental building blocks of Jina-serve. These core components form the backbone of the system architecture and enable the creation, deployment, and scaling of AI services. For a higher-level introduction to Jina, see [Overview](#1). For more detailed information about specific components, refer to their dedicated pages ([Document & DocArray](#2.1), [Executor](#2.2), [Flow](#2.3), [Deployment](#2.4), and [Gateway](#2.5)).

## Jina's Layered Architecture

Jina is architected in a layered design with clear separation of concerns. The system is divided into four main layers, each with specific responsibilities:

```mermaid
graph TD
    subgraph "Data Layer"
        BaseDoc["BaseDoc"] --> DocList["DocList"]
    end
    
    subgraph "Serving Layer"
        Executor["Executor"] --> RequestHandler["RequestHandler"]
        RequestHandler --> BatchQueue["BatchQueue"]
        RequestHandler --> StreamingHandler["StreamingHandler"]
    end
    
    subgraph "Orchestration Layer"
        Flow["Flow"] --> Deployment["Deployment"]
        Deployment --> |runs| Executor
        Flow --> |entrypoint| Gateway["Gateway"]
        Gateway --> |routes to| Deployment
    end
    
    subgraph "Client Layer"
        Client["Client"] --> |communicates with| Gateway
        Client --> |protocols| GRPC["gRPC"]
        Client --> |protocols| HTTP["HTTP"]
        Client --> |protocols| WebSocket["WebSocket"]
    end
    
    DocList --> Executor
```

*Jina Core Architecture Components Diagram*

Sources: [README.md:38-43](jina/README.md:38-43), [jina/__init__.py:140-160](jina/__init__.py:140-160)

### Data Layer

The Data Layer is the foundation of Jina, providing the fundamental data structures for document representation and manipulation.

- **BaseDoc**: The base class for document representation, providing properties for storing and accessing data.
- **DocList**: A container for multiple BaseDoc objects, allowing efficient batch processing.

The Data Layer components encapsulate the data model that flows through the Jina system, with strong typing support through type annotation.

Sources: [jina/__init__.py:143](jina/__init__.py:143)

### Serving Layer

The Serving Layer handles the actual data processing and business logic of AI services.

- **Executor**: The workhorse of Jina that implements AI/ML specific logic, transforming and processing documents.
- **RequestHandler**: Manages incoming requests to Executors, including routing to appropriate methods.
- **BatchQueue**: Implements dynamic batching for efficient model inference.
- **StreamingHandler**: Manages streaming responses for real-time applications.

The Serving Layer is extensible through custom Executors, which can be implemented to handle specific application needs.

Sources: [jina/__init__.py:155-157](jina/__init__.py:155-157), [jina/serve/executors/__init__.py:344-406](jina/serve/executors/__init__.py:344-406)

### Orchestration Layer

The Orchestration Layer manages the deployment, coordination, and scaling of Executors.

- **Flow**: The orchestrator that manages the execution pipeline, connecting Executors and the Gateway.
- **Deployment**: Manages the runtime of Executors, handling scaling through replicas and shards.
- **Gateway**: The entry point for client requests, routing them to the appropriate Executors.

This layer abstracts the complexities of distributed systems and provides higher-level constructs for managing services.

Sources: [jina/__init__.py:148-153](jina/__init__.py:148-153), [jina/orchestrate/flow/base.py:105-116](jina/orchestrate/flow/base.py:105-116), [jina/orchestrate/deployments/__init__.py:142-146](jina/orchestrate/deployments/__init__.py:142-146)

### Client Layer

The Client Layer provides interfaces for communicating with Jina services.

- **Client**: The client interface for sending requests to a Jina service.
- **Protocol Implementations**: Support for various protocols (gRPC, HTTP, WebSocket) for communication.

The Client Layer allows easy integration with Jina services from external systems or applications.

Sources: [jina/__init__.py:146](jina/__init__.py:146)

## Core Components in Code

This diagram shows how the core conceptual components map to specific code implementations in the Jina codebase:

```mermaid
graph LR
    subgraph "Conceptual Components"
        Flow["Flow"]
        Deployment["Deployment"]
        Executor["Executor"]
        Gateway["Gateway"]
        Client["Client"]
    end
    
    subgraph "Code Implementation"
        FlowImpl["jina.Flow (orchestrate.flow.base.Flow)"]
        DeploymentImpl["jina.Deployment (orchestrate.deployments.Deployment)"]
        ExecutorImpl["jina.Executor (serve.executors.BaseExecutor)"]
        GatewayImpl["jina.Gateway (serve.runtimes.gateway.Gateway)"]
        ClientImpl["jina.Client (clients.Client)"]
    end
    
    Flow --> FlowImpl
    Deployment --> DeploymentImpl
    Executor --> ExecutorImpl
    Gateway --> GatewayImpl
    Client --> ClientImpl
```

*Core Components Code Implementation*

Sources: [jina/__init__.py:140-160](jina/__init__.py:140-160)

## Request Flow & Processing

The following sequence diagram illustrates how requests flow through the system, showing how the core components interact:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant Flow
    participant Deployment
    participant Executor
    
    Client->>Gateway: Send request (gRPC/HTTP/WebSocket)
    Gateway->>Flow: Route request through graph
    Flow->>Deployment: Forward to appropriate Deployment
    
    alt Sharding Enabled
        Deployment->>Executor: Distribute to shards
    else Replicas for Scaling
        Deployment->>Executor: Load balance to replicas
    end
    
    Executor-->>Deployment: Process documents & return results
    Deployment-->>Flow: Return processed results
    Flow-->>Gateway: Combine results if needed
    Gateway-->>Client: Return response
```

*Request Processing Flow*

Sources: [README.md:114-125](README.md:114-125)

## Component Relationships and Dependencies

The following diagram shows the relationships and dependencies between the core components:

```mermaid
classDiagram
    class BaseDoc {
        +id: str
        +text: str
        +tensor: np.ndarray
        +embedding: np.ndarray
        +etc...
    }
    
    class DocList {
        +docs: List[BaseDoc]
        +append()
        +extend()
        +etc...
    }
    
    class Executor {
        +metas: dict
        +runtime_args: dict
        +@requests
        +process()
    }
    
    class Flow {
        +deployments: Dict
        +add()
        +start()
        +block()
        +post()
    }
    
    class Deployment {
        +args: Namespace
        +_pods: List
        +start()
        +join()
        +scale_replica()
        +scale_shards()
    }
    
    class Gateway {
        +graph_representation
        +runtime_args
        +handle_request()
        +route_request()
    }
    
    class Client {
        +post()
        +stream()
        +health_check()
    }
    
    DocList --* BaseDoc: contains
    Flow --* Deployment: manages
    Flow --* Gateway: manages
    Deployment --* Executor: runs
    Client --> Gateway: connects to
    Executor --> DocList: processes
```

*Component Relationships*

Sources: [jina/__init__.py:140-160](jina/__init__.py:140-160), [jina/orchestrate/flow/base.py:105-365](jina/orchestrate/flow/base.py:105-365), [jina/orchestrate/deployments/__init__.py:142-326](jina/orchestrate/deployments/__init__.py:142-326)

## Executor: Processing Unit

The Executor is the fundamental processing unit in Jina. It implements the business logic for document processing and supports various operations through the `@requests` decorator.

### Key Features:

1. **Request Handling**: Process requests through methods decorated with `@requests`
2. **Dynamic Batching**: Optimized batch processing for ML models
3. **Streaming Support**: Asynchronous processing through generators
4. **Monitoring**: Performance metrics and instrumentation

### Basic Executor Example:

```python
from jina import Executor, requests
from docarray import DocList, BaseDoc

class TextProcessor(Executor):
    @requests
    def process(self, docs: DocList[BaseDoc], **kwargs) -> DocList[BaseDoc]:
        for doc in docs:
            doc.text = doc.text.upper()
        return docs
```

Sources: [README.md:48-78](README.md:48-78), [jina/serve/executors/__init__.py:344-406](jina/serve/executors/__init__.py:344-406)

## Flow: Orchestrator

Flow is the orchestrator that connects and manages Executors and Gateways. It provides a high-level API for building processing pipelines and handles the lifecycle of Deployments.

### Key Features:

1. **Pipeline Building**: Chain Executors together to create processing pipelines
2. **Deployment Management**: Start, stop, and coordinate Deployments
3. **Request Routing**: Direct requests through the pipeline
4. **Protocol Support**: Expose services via gRPC, HTTP, and WebSocket

### Basic Flow Example:

```python
from jina import Flow

flow = Flow().add(uses=TextProcessor).add(uses=ImageProcessor)

with flow:
    flow.block()  # Blocks and serves the Flow
```

Sources: [README.md:114-125](README.md:114-125), [jina/orchestrate/flow/base.py:105-365](jina/orchestrate/flow/base.py:105-365)

## Deployment: Executor Runtime

Deployment manages the runtime of Executors, handling scaling through replicas and shards, and provides fault tolerance.

### Key Features:

1. **Replicas**: Scale horizontally with identical copies for throughput
2. **Shards**: Partition data across multiple Executors
3. **Runtime Options**: Local, Docker, Kubernetes, etc.
4. **Stateful Option**: Maintain state across restarts

### Basic Deployment Example:

```python
from jina import Deployment
from executor import MyExecutor

dep = Deployment(uses=MyExecutor, replicas=3, shards=2)

with dep:
    dep.block()  # Blocks and serves the Deployment
```

Sources: [README.md:80-100](README.md:80-100), [jina/orchestrate/deployments/__init__.py:142-326](jina/orchestrate/deployments/__init__.py:142-326)

## Gateway: Entry Point

Gateway is the entry point for client requests, handling protocol conversion and request routing to Deployments.

### Key Features:

1. **Protocol Support**: gRPC, HTTP, WebSocket
2. **Request Routing**: Based on graph description
3. **Response Merging**: Combine results from multiple Executors
4. **Monitoring**: Metrics collection and reporting

Sources: [jina/serve/runtimes/gateway/gateway.py](jina/serve/runtimes/gateway/gateway.py)

## Runtime Types and Scaling

Jina uses different runtime types to handle different aspects of request processing and scaling:

```mermaid
graph TD
    subgraph "Runtime Types"
        WorkerRuntime["WorkerRuntime (Executes Tasks)"]
        HeadRuntime["HeadRuntime (Manages Workers)"]
        GatewayRuntime["GatewayRuntime (Handles Client Requests)"]
    end
    
    subgraph "Scaling Features"
        Replicas["Replicas (Horizontal Scaling)"]
        Shards["Shards (Data Partitioning)"]
        DynamicBatching["Dynamic Batching (Throughput Optimization)"]
    end
    
    Flow --> |configures| GatewayRuntime
    Deployment --> |configures| HeadRuntime
    HeadRuntime --> |coordinates| WorkerRuntime
    
    Deployment --> |uses| Replicas
    Deployment --> |uses| Shards
    WorkerRuntime --> |implements| DynamicBatching
```

*Runtime Types and Scaling Features*

Sources: [README.md:130-152](README.md:130-152), [jina/parsers/orchestrate/pod.py:26-32](jina/parsers/orchestrate/pod.py:26-32)

### Runtime Configuration

The runtime behavior of components can be configured through various command-line options or programmatic parameters:

| Component | Runtime Options | Scaling Options |
|-----------|----------------|-----------------|
| Flow | Protocol, port, monitoring | N/A |
| Deployment | Runtime class, port, protocol | Replicas, shards |
| Executor | Container, environment, resources | Dynamic batching |
| Gateway | Protocol, CORS, authentication | Replicas (on K8s) |

Sources: [jina/parsers/orchestrate/pod.py:35-168](jina/parsers/orchestrate/pod.py:35-168), [jina/parsers/flow.py:9-68](jina/parsers/flow.py:9-68), [jina/parsers/orchestrate/runtimes/worker.py:13-119](jina/parsers/orchestrate/runtimes/worker.py:13-119)

## Deployment Options

Jina provides multiple deployment options for running services:

1. **Local**: Running directly on the local machine
2. **Docker Container**: Running in containerized environments
3. **Kubernetes**: Deploying as Kubernetes resources
4. **Docker Compose**: Multi-container deployment
5. **Jina AI Cloud**: One-click cloud deployment

The deployment options can be configured through command-line arguments or the Python API, providing flexibility in how services are deployed and managed.

Sources: [README.md:158-182](README.md:158-182), [jina/orchestrate/pods/container.py:30-278](jina/orchestrate/pods/container.py:30-278)

## Summary

Jina's core components work together to provide a comprehensive framework for building and deploying AI services:

- **BaseDoc & DocList**: Fundamental data structures
- **Executor**: Processing unit with custom logic
- **Flow**: Orchestration and pipeline management
- **Deployment**: Runtime and scaling management
- **Gateway**: Entry point for client requests
- **Client**: Interface for communicating with services

These components form the foundation of the Jina framework, providing a modular and scalable architecture for AI service development and deployment.

Sources: [README.md:38-43](README.md:38-43), [jina/__init__.py:140-160](jina/__init__.py:140-160)

---

# Page: Document & DocArray

# Document & DocArray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release-template.ejs](.github/release-template.ejs)
- [tests/integration/v2_api/test_docs_matrix_tail_pea.py](tests/integration/v2_api/test_docs_matrix_tail_pea.py)

</details>



This page explains the Document and DocArray data structures that form the foundation of data processing in Jina-serve. These components represent the primary data units and their containers in the system, providing a standardized way to represent and manipulate structured data.

For information about how Documents are processed, see [Executor](#2.2). For details on how data flows through the system, see [Flow](#2.3).

## 1. Document: The Fundamental Data Unit

The `Document` class is the atomic data unit in Jina-serve, designed to represent structured data of any kind. It serves as a versatile container that can hold various types of content, metadata, and relationships.

### 1.1 Core Structure of Document

```mermaid
classDiagram
    class Document {
        +id: str
        +content: Any
        +chunks: List[Document]
        +matches: List[Document]
        +tags: Dict[str, Any]
        +modality: str
        +Embed(embedding)
        +Convert()
        +Match()
    }
    Document --> Document : contains
```

Documents are the fundamental data units in Jina-serve with the following key characteristics:

- **Unique Identification**: Each Document has a unique `id` that can be assigned or auto-generated
- **Content Storage**: Documents can store content of various types (text, images, vectors, etc.)
- **Hierarchical Structure**: Documents can contain other Documents as `chunks` or `matches`
- **Metadata**: Additional information can be stored in the `tags` dictionary
- **Modality**: Documents can have a specified `modality` (e.g., 'text', 'image')

Sources: [tests/integration/v2_api/test_docs_matrix_tail_pea.py:18-26](), [tests/integration/v2_api/test_docs_matrix_tail_pea.py:76-80]()

### 1.2 Document Relationships

The Document structure supports two primary relationships:

```mermaid
graph TD
    subgraph "Document Relationships"
        ParentDoc["Parent Document"] --> |"chunks (compositional)"| Chunk1["Chunk 1"]
        ParentDoc --> |"chunks (compositional)"| Chunk2["Chunk 2"]
        ParentDoc --> |"matches (associational)"| Match1["Match 1"]
        ParentDoc --> |"matches (associational)"| Match2["Match 2"]
    end
```

- **Chunks**: Represent the compositional relationship (document decomposition)
  - A document can be broken down into smaller chunks (e.g., a text document into paragraphs)
  - Chunks are themselves Documents and can have their own properties
  - Chunks maintain a reference to their parent Document

- **Matches**: Represent the associational relationship (document similarity)
  - Documents can be linked to other similar or related Documents as matches
  - Matches can have relevance scores to indicate the strength of relationship
  - Matches are used extensively in search and retrieval operations

Sources: [tests/integration/v2_api/test_docs_matrix_tail_pea.py:31-37](), [tests/integration/v2_api/test_docs_matrix_tail_pea.py:44-50]()

## 2. DocArray: The Document Container

`DocArray` (or `DocumentArray`) is a specialized container that holds a collection of Documents. It provides efficient batch operations and traversal capabilities.

### 2.1 DocArray Structure

```mermaid
classDiagram
    class DocumentArray {
        +docs: List[Document]
        +Append(doc)
        +Extend(docs)
        +Get(id)
        +Filter(conditions)
        +Apply(func)
        +ToDict()
        +FromDict(data)
    }
    DocumentArray --> Document : contains
```

Key features of DocumentArray:

- **Collection Operations**: DocumentArray supports list-like operations (append, extend, indexing)
- **Batch Processing**: Efficiently process multiple Documents at once
- **Filtering & Searching**: Find Documents based on various conditions
- **Serialization**: Convert to/from standard formats for storage or transmission
- **Traversal**: Ways to traverse the Document structure, including chunks and matches

Sources: [tests/integration/v2_api/test_docs_matrix_tail_pea.py:28-38](), [tests/integration/v2_api/test_docs_matrix_tail_pea.py:41-51]()

### 2.2 ChunkArray: Specialized Document Collection

The ChunkArray is a specialized form of Document collection focused on chunk relationships:

```mermaid
classDiagram
    class ChunkArray {
        +parent: Document
        +chunks: List[Document]
        +Filter(conditions)
    }
    ChunkArray --> Document : contains chunks
    Document --> ChunkArray : has chunks as
```

ChunkArray enables specialized operations on chunk collections:

- Provides a view of chunks that belong to a specific parent Document
- Allows filtering chunks based on conditions (e.g., by modality)
- Maintains parent references for proper hierarchical context

Sources: [tests/integration/v2_api/test_docs_matrix_tail_pea.py:18-25]()

## 3. Data Flow with Documents and DocArrays

Documents and DocArrays play a central role in the data flow through the Jina-serve system:

```mermaid
flowchart LR
    subgraph "Client Layer"
        Client["Client"]
    end
    
    subgraph "Orchestration Layer"
        Gateway["Gateway"]
        Flow["Flow"]
    end
    
    subgraph "Serving Layer"
        Executor1["Executor 1"]
        Executor2["Executor 2"]
        Executor3["Executor 3"]
    end
    
    Client -->|"send Documents"| Gateway
    Gateway -->|"route Documents"| Flow
    Flow -->|"DocArray"| Executor1
    Flow -->|"DocArray"| Executor2
    Executor1 -->|"processed DocArray"| Executor3
    Executor2 -->|"processed DocArray"| Executor3
    Executor3 -->|"results DocArray"| Flow
    Flow -->|"results Documents"| Gateway
    Gateway -->|"response Documents"| Client
```

The flow of Documents through the system:

1. **Client** sends Documents (individually or as a DocArray) to the Gateway
2. **Gateway** routes these Documents through the Flow
3. **Flow** distributes the DocArrays to appropriate Executors
4. **Executors** process the DocArrays and transform the Documents
5. **Results** are collected and returned through the Flow and Gateway
6. **Client** receives the processed Documents

Sources: [tests/integration/v2_api/test_docs_matrix_tail_pea.py:72-98]()

## 4. Document Processing Patterns

The Document and DocArray model enables several key processing patterns in Jina-serve:

### 4.1 Document Transformation

Executors can transform Documents by modifying their content, embeddings, or metadata:

```mermaid
graph LR
    D1["Document<br/>(original)"] --> Executor
    Executor --> D2["Document<br/>(transformed)"]
```

### 4.2 Chunk Processing

Documents can be broken down into chunks, processed, and then reassembled:

```mermaid
graph LR
    D["Document"] --> |"extract chunks"| C1["Chunk 1"]
    D --> |"extract chunks"| C2["Chunk 2"]
    C1 --> |"process"| PC1["Processed Chunk 1"]
    C2 --> |"process"| PC2["Processed Chunk 2"]
    PC1 --> |"merge"| PD["Processed Document"]
    PC2 --> |"merge"| PD
```

This pattern is commonly used for:
- Processing different modalities separately
- Parallelizing the processing of document components
- Implementing divide-and-conquer strategies

Sources: [tests/integration/v2_api/test_docs_matrix_tail_pea.py:72-98]()

### 4.3 Match Aggregation

Results from different processing paths can be merged by extending document matches:

```mermaid
graph TD
    D["Document"] --> |"path 1"| D1["Doc with Matches 1"]
    D --> |"path 2"| D2["Doc with Matches 2"]
    D1 --> |"merge matches"| DR["Document with<br/>Combined Matches"]
    D2 --> |"merge matches"| DR
```

This pattern enables:
- Multi-modal search where matches come from different sources
- Ensemble approaches where multiple models contribute to the final results
- Distributed processing where results need to be aggregated

Sources: [tests/integration/v2_api/test_docs_matrix_tail_pea.py:28-39]()

## 5. Common Operations on Documents and DocArrays

### 5.1 Creating and Manipulating Documents

Documents can be created and modified in various ways:

```python
# Create a simple document
doc = Document(content='Hello world')

# Create a document with chunks
parent_doc = Document()
parent_doc.chunks.append(Document(modality='text', content='text chunk'))
parent_doc.chunks.append(Document(modality='image', content='image data'))

# Create a document with matches
doc_with_matches = Document()
doc_with_matches.matches.extend([Document(), Document()])
```

### 5.2 Working with DocumentArrays

DocumentArrays provide efficient ways to work with collections:

```python
# Create a DocumentArray
docs = DocumentArray([Document(), Document()])

# Extend with more documents
docs.extend([Document(), Document()])

# Process results with OrderedDict
results = OrderedDict()
for doc in docs:
    if doc.id in results:
        results[doc.id].matches.extend(doc.matches)
    else:
        results[doc.id] = doc

# Create a new DocumentArray from results
combined_docs = DocumentArray(list(results.values()))
```

Sources: [tests/integration/v2_api/test_docs_matrix_tail_pea.py:31-38](), [tests/integration/v2_api/test_docs_matrix_tail_pea.py:76-80]()

## 6. Integration with Executors

Documents and DocArrays integrate closely with Executors, which are the processing units in Jina:

```mermaid
sequenceDiagram
    participant Client
    participant Flow
    participant Executor
    
    Client->>Flow: Send DocArray
    Flow->>Executor: Forward DocArray to @requests handler
    Note over Executor: Process Documents
    Executor->>Flow: Return processed DocArray
    Flow->>Client: Return results
```

Executors typically:
1. Receive DocArrays in their request handlers
2. Process each Document or the entire DocArray
3. Return transformed DocArrays as results

Example of Executor processing Documents:

```python
class MyExecutor(Executor):
    @requests
    def process(self, docs, **kwargs):
        for doc in docs:
            # Modify document content
            doc.text = doc.text.upper()
            
            # Process chunks if present
            if len(doc.chunks) > 0:
                for chunk in doc.chunks:
                    # Process each chunk
                    chunk.embedding = compute_embedding(chunk.text)
```

Sources: [tests/integration/v2_api/test_docs_matrix_tail_pea.py:10-26]()

## 7. Summary

Document and DocArray form the fundamental data layer of Jina-serve:

- **Document** is the atomic data unit, capable of storing content, metadata, and relationships
- **DocArray** is a specialized container for efficient batch operations on Document collections
- Documents form hierarchical structures through chunk relationships
- Documents form associational networks through match relationships
- The Document-DocArray model enables flexible processing patterns like transformation, chunking, and match aggregation
- Executors operate on DocArrays to implement application logic

Together, these components provide a versatile foundation for building complex data processing pipelines in Jina-serve.

Sources: [tests/integration/v2_api/test_docs_matrix_tail_pea.py:1-100]()

---

# Page: Executor

# Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/_versions.json](docs/_versions.json)
- [docs/correct_some_requirements.sh](docs/correct_some_requirements.sh)
- [docs/pin_requirements.py](docs/pin_requirements.py)
- [extra-requirements.txt](extra-requirements.txt)
- [fastentrypoints.py](fastentrypoints.py)
- [jina/__init__.py](jina/__init__.py)
- [jina/excepts.py](jina/excepts.py)
- [jina/proto/jina_pb2.py](jina/proto/jina_pb2.py)
- [jina/proto/jina_pb2_grpc.py](jina/proto/jina_pb2_grpc.py)
- [jina/resources/extra-requirements.txt](jina/resources/extra-requirements.txt)
- [jina/schemas/meta.py](jina/schemas/meta.py)

</details>



An Executor is a fundamental processing unit in Jina-serve that performs operations on Documents. Executors define the business logic of your AI services, handling tasks such as text generation, image processing, and data transformation. This page explains the structure, functionality, and implementation of Executors in the Jina-serve framework.

## What is an Executor?

An Executor is a Python class that inherits from `jina.Executor` and implements methods to process data. Executors serve as the building blocks for AI services in Jina-serve, allowing you to encapsulate model inference, data processing, and other operations in reusable components.

```mermaid
graph TD
    subgraph "Executor Component"
        BaseExec["Executor\n(BaseExecutor)"] --> |"decorated with"| ReqDecorator["@requests\ndecorator"]
        BaseExec --> |"optionally uses"| DynamicBatch["@dynamic_batching\ndecorator"]
        BaseExec --> |"optionally uses"| Monitor["@monitor\ndecorator"]
        BaseExec --> |"defines"| Methods["Processing Methods"]
        Methods --> Init["__init__\n(initialization)"]
        Methods --> Process["request methods\n(data processing)"]
        Methods --> Close["close\n(cleanup)"]
    end
```

Sources: [jina/__init__.py:156-157](). [README.md:42-43]()

## Executor Structure and Lifecycle

### Basic Structure

An Executor typically follows this structure:

1. Import the base `Executor` class and decorators
2. Define a class that inherits from `Executor`
3. Implement an `__init__` method to set up resources (e.g., loading models)
4. Define methods decorated with `@requests` to handle different request types
5. Optionally implement a `close` method for cleanup

Here's an example of a basic Executor structure:

```python
from jina import Executor, requests
from docarray import DocList, BaseDoc

class MyDoc(BaseDoc):
    text: str

class MyExecutor(Executor):
    def __init__(self, parameter1=default_value, **kwargs):
        super().__init__(**kwargs)
        # Initialize resources, load models, etc.
        self.model = load_my_model(parameter1)
    
    @requests
    def process(self, docs: DocList[MyDoc], **kwargs) -> DocList[MyDoc]:
        # Process the incoming documents
        for doc in docs:
            doc.text = self.model(doc.text)
        return docs
    
    def close(self):
        # Clean up resources when executor is closed
        self.model = None
```

Sources: [README.md:48-77]()

### Lifecycle Methods

| Method | Description | When Called |
|--------|-------------|-------------|
| `__init__` | Initialize the Executor, load models, resources | When Executor is created |
| `@requests` methods | Process incoming Documents | When requests are received |
| `close` | Clean up resources | When Executor is shut down |

## Request Handling with @requests Decorator

The `@requests` decorator is used to define methods that handle incoming requests. It exposes the method as an endpoint that can be called by clients.

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant Deployment
    participant "Executor"
    
    Client->>Gateway: Send request
    Gateway->>Deployment: Forward request
    Deployment->>Executor: Call "@requests" method
    Note over Executor: Process documents
    Executor-->>Deployment: Return results
    Deployment-->>Gateway: Return results
    Gateway-->>Client: Return response
```

Sources: [jina/__init__.py:157](), [README.md:70-77]()

### @requests Decorator Options

The `@requests` decorator can be configured in several ways:

1. **Default endpoint**: `@requests` (handles all requests)
2. **Specific endpoint**: `@requests(on='/endpoint_name')` (handles specific endpoint)
3. **Multiple endpoints**: `@requests(on=['/endpoint1', '/endpoint2'])` (handles multiple endpoints)

Example:

```python
class MyExecutor(Executor):
    @requests  # Default endpoint '/'
    def default_endpoint(self, docs, **kwargs):
        # Process documents
        return docs
    
    @requests(on='/search')  # Only handles '/search' endpoint
    def search(self, docs, **kwargs):
        # Perform search
        return docs
```

## Dynamic Batching for Performance Optimization

Dynamic batching can significantly improve throughput for model inference by grouping requests into optimal batch sizes.

```mermaid
graph TD
    subgraph "Dynamic Batching Process"
        Req1["Request 1"] --> BatchQ["BatchQueue"]
        Req2["Request 2"] --> BatchQ
        Req3["Request 3"] --> BatchQ
        BatchQ --> |"optimal batch size"| Process["Processing"]
        Process --> Resp1["Response 1"]
        Process --> Resp2["Response 2"]
        Process --> Resp3["Response 3"]
    end
```

Sources: [jina/__init__.py:157](), [README.md:136-152]()

To enable dynamic batching, use the `@dynamic_batching` decorator:

```python
from jina import Executor, requests, dynamic_batching

class BatchedExecutor(Executor):
    @requests
    @dynamic_batching(preferred_batch_size=10, timeout=100)
    def process(self, docs, **kwargs):
        # Process documents in batches
        return docs
```

You can also configure dynamic batching in YAML configuration:

```yaml
jtype: Deployment
with:
  uses: MyExecutor
  uses_dynamic_batching:
    /default:
      preferred_batch_size: 10
      timeout: 200
```

## Streaming Support

Executors can implement streaming for real-time data processing, which is particularly useful for LLM token-by-token generation.

```mermaid
sequenceDiagram
    participant Client
    participant Executor
    
    Client->>Executor: Request with streaming=True
    activate Executor
    Note over Executor: Begin processing
    loop For each token/chunk
        Executor-->>Client: Yield partial result
    end
    deactivate Executor
```

Sources: [README.md:201-268]()

To implement streaming in an Executor:

```python
class StreamingExecutor(Executor):
    @requests(on='/stream')
    async def stream_process(self, docs, **kwargs):
        for doc in docs:
            # Process input
            result = initial_process(doc)
            
            # Stream output in chunks
            for chunk in generate_chunks(result):
                yield chunk
```

## Integration with Jina-serve Architecture

Executors are a key component in the Jina-serve architecture, situated between the Data Layer and Orchestration Layer.

```mermaid
graph TD
    subgraph "Jina-serve Architecture"
        subgraph "Data Layer"
            BaseDoc["BaseDoc"] --> DocList["DocList"]
        end
        
        subgraph "Serving Layer"
            Executor --> |"uses"| ReqHandler["Request Handler"]
            ReqHandler --> |"optional"| DynamicBatching["Dynamic Batching"]
            ReqHandler --> |"optional"| StreamHandler["Streaming Handler"]
        end
        
        subgraph "Orchestration Layer"
            Deployment --> |"runs"| Executor
            Flow --> |"contains"| Deployment
        end
        
        DocList --> |"input/output"| Executor
    end
```

Sources: [README.md:38-43]()

### Deployment of Executors

Executors can be deployed in several ways:

1. **Standalone Deployment**: Deploy a single Executor
   ```python
   from jina import Deployment
   
   with Deployment(uses=MyExecutor) as dep:
       dep.block()
   ```

2. **As part of a Flow**: Add Executors to a processing pipeline
   ```python
   from jina import Flow
   
   with Flow() as f:
       f.add(uses=FirstExecutor)
       f.add(uses=SecondExecutor)
       f.block()
   ```

3. **Containerized**: Deploy as a Docker container
   ```yaml
   jtype: Deployment
   with:
     uses: MyExecutor
     py_modules:
       - executor.py
   ```

Sources: [README.md:80-90](), [README.md:116-125]()

## Scaling Executors

Jina-serve provides several options for scaling Executors to handle increased load:

### Replicas

Multiple instances of the same Executor run in parallel for higher throughput:

```yaml
jtype: Deployment
with:
  uses: MyExecutor
  replicas: 2
```

### Shards

Data is partitioned across multiple Executor instances:

```yaml
jtype: Deployment
with:
  uses: MyExecutor
  shards: 3
```

### Environment Variables

Control resource allocation for scaled Executors:

```yaml
jtype: Deployment
with:
  uses: MyExecutor
  env:
    CUDA_VISIBLE_DEVICES: RR  # Round-robin GPU assignment
```

Sources: [README.md:132-152]()

## Example: LLM Text Generation Executor

Below is an example of an Executor for text generation using a pre-trained language model:

```python
from jina import Executor, requests
from docarray import DocList, BaseDoc
from transformers import pipeline

class Prompt(BaseDoc):
    text: str

class Generation(BaseDoc):
    prompt: str
    text: str

class StableLM(Executor):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.generator = pipeline(
            'text-generation', model='stabilityai/stablelm-base-alpha-3b'
        )

    @requests
    def generate(self, docs: DocList[Prompt], **kwargs) -> DocList[Generation]:
        generations = DocList[Generation]()
        prompts = docs.text
        llm_outputs = self.generator(prompts)
        for prompt, output in zip(prompts, llm_outputs):
            generations.append(Generation(prompt=prompt, text=output))
        return generations
```

Sources: [README.md:48-77]()

## Monitoring and Instrumentation

You can use the `@monitor` decorator to track performance metrics for Executor methods:

```python
from jina import Executor, requests, monitor

class MonitoredExecutor(Executor):
    @requests
    @monitor()
    def process(self, docs, **kwargs):
        # This method's performance will be monitored
        return docs
```

Sources: [jina/__init__.py:157]()

## Conclusion

Executors are the core processing units in Jina-serve that encapsulate your business logic and AI models. They receive Documents, process them according to your defined methods, and return results. By combining Executors with Deployments and Flows, you can build complex AI service pipelines that can be scaled and deployed to various environments.

For more information about how Executors fit into the larger Jina-serve ecosystem, see:
- [Document & DocArray](#2.1) for details on the data model
- [Flow](#2.3) for information on building pipelines
- [Deployment](#2.4) for deployment options

---

# Page: Flow

# Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jina/orchestrate/deployments/__init__.py](jina/orchestrate/deployments/__init__.py)
- [jina/orchestrate/flow/base.py](jina/orchestrate/flow/base.py)
- [jina/orchestrate/pods/__init__.py](jina/orchestrate/pods/__init__.py)
- [jina/orchestrate/pods/container.py](jina/orchestrate/pods/container.py)
- [jina/orchestrate/pods/helper.py](jina/orchestrate/pods/helper.py)
- [jina/parsers/__init__.py](jina/parsers/__init__.py)
- [jina/parsers/flow.py](jina/parsers/flow.py)
- [jina/parsers/orchestrate/base.py](jina/parsers/orchestrate/base.py)
- [jina/parsers/orchestrate/pod.py](jina/parsers/orchestrate/pod.py)
- [jina/parsers/orchestrate/runtimes/container.py](jina/parsers/orchestrate/runtimes/container.py)
- [jina/parsers/orchestrate/runtimes/remote.py](jina/parsers/orchestrate/runtimes/remote.py)
- [jina/parsers/orchestrate/runtimes/worker.py](jina/parsers/orchestrate/runtimes/worker.py)
- [jina/serve/executors/__init__.py](jina/serve/executors/__init__.py)
- [jina_cli/autocomplete.py](jina_cli/autocomplete.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/instrumentation/conftest.py](tests/integration/instrumentation/conftest.py)
- [tests/unit/clients/python/test_on_err.py](tests/unit/clients/python/test_on_err.py)
- [tests/unit/orchestrate/pods/container/test_container_pod.py](tests/unit/orchestrate/pods/container/test_container_pod.py)
- [tests/unit/yaml/dummy_ext_exec_success.yml](tests/unit/yaml/dummy_ext_exec_success.yml)

</details>



Flow is the core orchestration component in Jina that streamlines and distributes Executors. It represents a high-level abstraction to configure, connect, and manage multiple Deployments and their Executors in a coordinated manner, forming a processing pipeline for your data.

For information about individual Executors, see [Executor](#2.2).
For information about Deployments that manage Executors, see [Deployment](#2.4).

## Flow Architecture and Components

Flow represents a directed graph where Deployments are nodes connected by edges. Each Deployment can contain one or more Executors that process data. The Flow includes a Gateway that serves as the entry point for external requests.

```mermaid
graph TD
    subgraph "Flow Components"
        Gateway["Gateway"] --> |"routes requests"| DeploymentA["Deployment A"]
        Gateway --> |"routes requests"| DeploymentB["Deployment B"]
        DeploymentA --> |"passes data"| DeploymentC["Deployment C"]
        DeploymentB --> |"passes data"| DeploymentC
        DeploymentC --> |"returns results"| Gateway
    end

    Client["Client"] <--> |"requests/responses"| Gateway
```

A Flow consists of several core components:

1. **Gateway**: Entry point for external requests, routing requests to appropriate Deployments
2. **Deployments**: Containers for Executors, responsible for their lifecycle management
3. **Topology**: The directed graph defining how Deployments are connected

The Flow class inherits from multiple mixins to provide extended functionality:

```mermaid
classDiagram
    class Flow {
        -OrderedDict _deployment_nodes
        -Dict _inspect_deployments
        -Dict _endpoints_mapping
        -FlowBuildLevel _build_level
        -List _last_changed_deployment
        +add(uses, name, needs, etc) Flow
        +build() Flow
        +start() Flow
        +close() None
        +post(on, inputs, etc) DocumentArray
    }
    
    class PostMixin {
        +post()
    }
    
    class ProfileMixin {
        +profile()
    }
    
    class HealthCheckMixin {
        +healthcheck()
    }
    
    class JAMLCompatible {
        +save_config()
        +load_config()
    }
    
    class BaseOrchestrator {
        +orchestrate()
    }
    
    JAMLCompatible <|-- Flow
    PostMixin <|-- Flow
    ProfileMixin <|-- Flow
    HealthCheckMixin <|-- Flow
    BaseOrchestrator <|-- Flow
```

Sources:
- [jina/orchestrate/flow/base.py:105-112]()
- [jina/orchestrate/deployments/__init__.py:142-147]()

## Flow Lifecycle

A Flow goes through several stages during its lifecycle:

```mermaid
stateDiagram-v2
    [*] --> "Created": "Initialize"
    "Created" --> "Built": "build()"
    "Built" --> "Running": "start() / with context"
    "Running" --> "Closed": "close() / exit context"
    "Closed" --> [*]
```

1. **Creation**: Initialize the Flow object with configuration parameters
2. **Building**: Configure all components and establish connections
3. **Running**: Start all components and handle requests
4. **Closing**: Shut down all components and release resources

Flow is designed to be used as a context manager with Python's `with` statement, which automatically manages the lifecycle:

```python
from jina import Flow

with Flow().add(uses='jinahub+docker://SimpleIndexer') as f:
    f.block()  # blocks until the Flow is terminated
```

Sources:
- [jina/orchestrate/flow/base.py:113-531]()

## Creating and Configuring Flows

### Basic Creation

Creating a Flow in Jina is straightforward:

```python
from jina import Flow

f = Flow()
```

### Flow Configuration

When creating a Flow, you can configure various aspects:

```python
from jina import Flow

f = Flow(
    port=8080,                  # Gateway port
    protocol='http',            # Communication protocol
    host='0.0.0.0',             # Host address
    tracing=True,               # Enable tracing
    metrics=True,               # Enable metrics
    timeout_ready=5000          # Timeout for components to be ready (ms)
)
```

Common configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `port` | Gateway port | Random port |
| `protocol` | Communication protocol (grpc, http, websocket) | 'grpc' |
| `host` | Host address | '0.0.0.0' |
| `tracing` | Enable tracing | False |
| `metrics` | Enable metrics | False |
| `timeout_ready` | Timeout for components to be ready (ms) | 600000 |
| `log_config` | Logging configuration | 'default' |
| `quiet` | Suppress logs | False |
| `workspace` | Working directory | None |

Sources:
- [jina/orchestrate/flow/base.py:115-242]()
- [jina/parsers/flow.py:9-54]()

## Adding and Connecting Deployments

### Adding Deployments

The `.add()` method is used to add Deployments to a Flow:

```python
from jina import Flow

f = Flow()
f.add(name='encoder', uses='EncoderExecutor')
f.add(name='indexer', uses='IndexerExecutor')
```

### Connecting Deployments

By default, Deployments are connected sequentially in the order they are added. You can customize the connections using the `needs` parameter:

```python
from jina import Flow

f = Flow()
f.add(name='encoder1', uses='EncoderExecutor1')
f.add(name='encoder2', uses='EncoderExecutor2')
f.add(name='merger', uses='MergerExecutor', needs=['encoder1', 'encoder2'])
```

This creates a topology where both `encoder1` and `encoder2` feed into `merger`.

```mermaid
graph TD
    Gateway["gateway"] --> Encoder1["encoder1"]
    Gateway --> Encoder2["encoder2"]
    Encoder1 --> Merger["merger"]
    Encoder2 --> Merger
    Merger --> Gateway
```

Sources:
- [jina/orchestrate/flow/base.py:585-609]()

## Flow Communication

Flows handle communication between Deployments based on the topology defined by `.add()` calls. The communication flow follows these steps:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant DeploymentA
    participant DeploymentB
    
    Client->>Gateway: Send request
    Gateway->>DeploymentA: Forward request
    DeploymentA->>DeploymentB: Process and forward
    DeploymentB->>Gateway: Return results
    Gateway->>Client: Return response
```

The Gateway serves as the entry and exit point for all requests. It routes requests to the appropriate Deployments based on the Flow's topology and endpoints.

Sources:
- [jina/orchestrate/flow/base.py:644-672]()

## Advanced Flow Features

### Sharding

Sharding allows you to partition data processing across multiple instances of the same Deployment:

```python
from jina import Flow

f = Flow()
f.add(name='indexer', uses='IndexerExecutor', shards=3)
```

This creates a deployment with three shards, each processing a portion of the data.

```mermaid
graph TD
    Gateway["gateway"] --> Head["indexer (head)"]
    Head --> Shard1["indexer (shard-0)"]
    Head --> Shard2["indexer (shard-1)"]
    Head --> Shard3["indexer (shard-2)"]
    Shard1 --> Head
    Shard2 --> Head
    Shard3 --> Head
    Head --> Gateway
```

Sources:
- [jina/orchestrate/deployments/__init__.py:253-320]()

### Replication

Replication creates multiple identical instances of a Deployment for scalability:

```python
from jina import Flow

f = Flow()
f.add(name='encoder', uses='EncoderExecutor', replicas=3)
```

This creates three identical replicas of the encoder Deployment, allowing for load balancing of requests.

```mermaid
graph TD
    Gateway["gateway"] --> Replica1["encoder (replica-0)"]
    Gateway --> Replica2["encoder (replica-1)"]
    Gateway --> Replica3["encoder (replica-2)"]
    Replica1 --> Gateway
    Replica2 --> Gateway
    Replica3 --> Gateway
```

Sources:
- [jina/orchestrate/deployments/__init__.py:253-320]()

### Multiple Protocols

A Flow can support multiple communication protocols simultaneously:

```python
from jina import Flow

f = Flow(protocol=['grpc', 'http', 'websocket'])
```

This enables clients to connect to the Flow using any of the supported protocols.

Sources:
- [jina/orchestrate/flow/base.py:169-180]()

## Deployment Options

Flows can be deployed in various environments:

### Local Deployment

The simplest deployment option is local deployment:

```python
from jina import Flow

with Flow().add() as f:
    f.block()
```

### Docker Deployment

Flows can use containerized Executors:

```python
from jina import Flow

f = Flow()
f.add(uses='docker://jinaai/executor:latest')
```

### Kubernetes Deployment

Flows can be exported to Kubernetes:

```python
from jina import Flow

f = Flow()
f.add(uses='jinaai/executor:latest')
f.to_kubernetes_yaml('flow-k8s')
```

Sources:
- [jina/orchestrate/flow/base.py]()
- [jina/orchestrate/pods/container.py:139-255]()

## Flow as a Client

A Flow can also be used as a client to send requests to Executors:

```python
from jina import Flow, DocumentArray

with Flow().add() as f:
    response = f.post('/endpoint', DocumentArray.empty(5))
```

The Flow exposes several client methods through its mixins:

| Method | Description |
|--------|-------------|
| `post` | Send a POST request to an endpoint |
| `search` | Send a search request |
| `index` | Send an index request |
| `update` | Send an update request |
| `delete` | Send a delete request |

Sources:
- [jina/orchestrate/flow/base.py:106-107]()
- [jina/clients/mixin.py]()

## Flow Configuration and Export

### Saving and Loading Flows

Flows can be saved to and loaded from YAML configurations:

```python
from jina import Flow

f = Flow().add(uses='jinahub+docker://SimpleIndexer')
f.save_config('flow.yml')  # Save as YAML configuration

# Later...
f = Flow.load_config('flow.yml')  # Load from YAML
```

### Export to Different Platforms

Flows support exporting to different deployment platforms:

```python
from jina import Flow

f = Flow().add()
f.to_kubernetes_yaml('k8s-config')  # Export to Kubernetes YAML
f.to_docker_compose_yaml('docker-compose.yml')  # Export to Docker Compose
```

Sources:
- [jina/orchestrate/flow/base.py]()

## Flow Inspection and Monitoring

### Inspection

Flows provide an inspection mechanism to examine and monitor their behavior:

```python
from jina import Flow
from jina.enums import FlowInspectType

f = Flow(inspect=FlowInspectType.COLLECT)
```

The available inspection types are:
- `COLLECT`: Collect all inspection data
- `REMOVE`: Remove all inspection data

### Metrics and Tracing

Flows support metrics collection and distributed tracing:

```python
from jina import Flow

f = Flow(metrics=True, tracing=True)
```

This enables monitoring of performance metrics and tracing of request flows through the system.

Sources:
- [jina/orchestrate/flow/base.py:321-365]()
- [jina/parsers/flow.py:32-51]()
- [tests/integration/instrumentation/conftest.py:61-108]()

## Internal Implementation Details

The Flow implementation maintains several important internal data structures:

- `_deployment_nodes`: An ordered dictionary of Deployment objects
- `_inspect_deployments`: A dictionary for inspection-related data
- `_endpoints_mapping`: A dictionary mapping endpoints to Deployments
- `_build_level`: The current build level of the Flow
- `_last_changed_deployment`: Tracks the last modified Deployment

These internal structures are used to manage the Flow's topology and coordinate communication between Deployments.

Sources:
- [jina/orchestrate/flow/base.py:533-543]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [jina/orchestrate/deployments/__init__.py](jina/orchestrate/deployments/__init__.py)
- [jina/orchestrate/deployments/config/docker_compose.py](jina/orchestrate/deployments/config/docker_compose.py)
- [jina/orchestrate/deployments/config/helper.py](jina/orchestrate/deployments/config/helper.py)
- [jina/orchestrate/deployments/config/k8s.py](jina/orchestrate/deployments/config/k8s.py)
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py](jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py)
- [jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py](jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py)
- [jina/orchestrate/flow/base.py](jina/orchestrate/flow/base.py)
- [jina/orchestrate/pods/__init__.py](jina/orchestrate/pods/__init__.py)
- [jina/orchestrate/pods/container.py](jina/orchestrate/pods/container.py)
- [jina/orchestrate/pods/helper.py](jina/orchestrate/pods/helper.py)
- [jina/parsers/__init__.py](jina/parsers/__init__.py)
- [jina/parsers/flow.py](jina/parsers/flow.py)
- [jina/parsers/orchestrate/base.py](jina/parsers/orchestrate/base.py)
- [jina/parsers/orchestrate/pod.py](jina/parsers/orchestrate/pod.py)
- [jina/parsers/orchestrate/runtimes/container.py](jina/parsers/orchestrate/runtimes/container.py)
- [jina/parsers/orchestrate/runtimes/remote.py](jina/parsers/orchestrate/runtimes/remote.py)
- [jina/parsers/orchestrate/runtimes/worker.py](jina/parsers/orchestrate/runtimes/worker.py)
- [jina/resources/base-gateway/config.yml](jina/resources/base-gateway/config.yml)
- [jina/serve/executors/__init__.py](jina/serve/executors/__init__.py)
- [jina_cli/__init__.py](jina_cli/__init__.py)
- [jina_cli/autocomplete.py](jina_cli/autocomplete.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/hub_usage/test_hub_usage.py](tests/integration/hub_usage/test_hub_usage.py)
- [tests/integration/instrumentation/conftest.py](tests/integration/instrumentation/conftest.py)
- [tests/k8s/conftest.py](tests/k8s/conftest.py)
- [tests/k8s/test_k8s_deployment.py](tests/k8s/test_k8s_deployment.py)
- [tests/k8s/test_k8s_failures.py](tests/k8s/test_k8s_failures.py)
- [tests/k8s/test_k8s_flow.py](tests/k8s/test_k8s_flow.py)
- [tests/unit/orchestrate/deployments/config/test_docker_compose_pod_config.py](tests/unit/orchestrate/deployments/config/test_docker_compose_pod_config.py)
- [tests/unit/orchestrate/deployments/config/test_helper.py](tests/unit/orchestrate/deployments/config/test_helper.py)
- [tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py](tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py](tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py](tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py)
- [tests/unit/orchestrate/pods/container/test_container_pod.py](tests/unit/orchestrate/pods/container/test_container_pod.py)
- [tests/unit/orchestrate/pods/test_pod_factory.py](tests/unit/orchestrate/pods/test_pod_factory.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



A Deployment in Jina is an orchestration unit that manages the lifecycle and runtime environment of one or more Executors. It provides capabilities for scaling, fault tolerance, and distributed processing across various infrastructure environments.

For information about Flow, which orchestrates multiple Deployments, see [Flow](#2.3).

## Architecture

Deployments are a core component in Jina's architecture, positioned between Flows and Executors in the orchestration hierarchy.

```mermaid
flowchart TD
    subgraph "Jina Architecture"
        Flow["Flow"] -->|contains| Deployment
        Deployment -->|runs| Executor
        Deployment -->|manages lifecycle of| Executor
        
        subgraph "Deployment Components"
            HeadRuntime["Head Runtime"] -->|distributes to| WorkerRuntime["Worker Runtime"]
            WorkerRuntime -->|processes| Doc["Documents"]
        end
    end
```

Sources: [jina/orchestrate/flow/base.py](), [jina/orchestrate/deployments/__init__.py]()

A Deployment can operate in standalone mode or as part of a Flow. When used within a Flow, the Flow manages the connections between Deployments, creating a pipeline of processing steps.

### Deployment Architecture

```mermaid
flowchart TD
    subgraph "Deployment Structure"
        direction TB
        
        subgraph "ShardedDeployment"
            Head["Head (Load balancer)"] -->|distributes to| Shard1["Shard 1"]
            Head -->|distributes to| Shard2["Shard 2"]
            
            subgraph "Shard1"
                Replica1_1["Replica 1.1"]
                Replica1_2["Replica 1.2"]
            end
            
            subgraph "Shard2"
                Replica2_1["Replica 2.1"]
                Replica2_2["Replica 2.2"]
            end
        end
        
        subgraph "SimpleDeployment"
            Replica1["Replica 1"]
            Replica2["Replica 2"]
        end
    end
```

Sources: [jina/orchestrate/deployments/__init__.py](), [jina/orchestrate/pods/__init__.py]()

A Deployment can be configured with:

- **Shards**: Partitions data across multiple Executors
- **Replicas**: Creates multiple instances of the same Executor for parallel processing
- **Head**: When shards > 1, a Head component manages request distribution and result aggregation

## Creating a Deployment

You can create a Deployment programmatically using Python or declaratively using YAML.

### Python API

```python
from jina import Deployment
from executor import MyExecutor

# Create a simple deployment
dep = Deployment(uses=MyExecutor, port=12345)

# Start the deployment
with dep:
    dep.block()  # Block until interrupted
```

### YAML Configuration

```yaml
jtype: Deployment
with:
  uses: MyExecutor
  py_modules:
    - executor.py
  port: 12345
```

To start the Deployment from YAML:

```bash
jina deployment --uses config.yml
```

Sources: [README.md:81-100](), [jina/orchestrate/deployments/__init__.py:252-453]()

## Scaling Options

Jina provides several scaling options for Deployments to optimize performance and resource utilization.

### Replicas

Replicas create multiple identical instances of an Executor to process requests in parallel. This is useful for increasing throughput for CPU-bound workloads.

```python
dep = Deployment(uses=MyExecutor, replicas=3)
```

### Shards

Shards partition data across multiple Executors, each processing a subset of the data. This is useful for scaling large datasets and memory-intensive workloads.

```python
dep = Deployment(uses=MyExecutor, shards=3)
```

When using shards, a Head component is automatically created to distribute requests and aggregate results.

### Dynamic Batching

Dynamic batching optimizes throughput by grouping individual requests into batches for more efficient processing, especially for GPU-accelerated models.

```python
dep = Deployment(
    uses=MyExecutor,
    uses_dynamic_batching={
        '/default': {
            'preferred_batch_size': 10,
            'timeout': 200  # milliseconds
        }
    }
)
```

Sources: [README.md:132-152](), [jina/orchestrate/deployments/__init__.py:252-453]()

## Communication Protocols

Deployments support multiple communication protocols, allowing flexibility in how clients interact with the service.

```mermaid
flowchart LR
    Client["Client"] -->|"HTTP/REST"| Deployment
    Client -->|"gRPC"| Deployment
    Client -->|"WebSocket"| Deployment
```

Specify the protocol when creating a Deployment:

```python
# Single protocol
dep = Deployment(uses=MyExecutor, protocol='http')

# Multiple protocols
dep = Deployment(uses=MyExecutor, protocol=['grpc', 'http'])
```

Sources: [jina/parsers/orchestrate/pod.py:197-210](), [jina/orchestrate/deployments/__init__.py:252-453]()

## Deployment Options

Jina supports deploying Executors in various environments, from local development to production infrastructure.

### Local Deployment

Local deployments run Executors in local processes, ideal for development and testing.

```python
dep = Deployment(uses=MyExecutor)
```

### Containerized Deployment

Run Executors in Docker containers for isolation and portability.

```python
dep = Deployment(uses='docker://myimage:latest')
```

Or use a local Executor with Docker:

```python
from jina import Deployment
from executor import MyExecutor

dep = Deployment(uses=MyExecutor, uses_with={'param': 42})
```

### Kubernetes Deployment

To deploy to a Kubernetes cluster:

1. Export the Deployment to Kubernetes YAML:
   ```bash
   jina export kubernetes deployment.yml ./k8s-config
   ```

2. Apply the configuration:
   ```bash
   kubectl apply -R -f k8s-config
   ```

### Docker Compose Deployment

To deploy using Docker Compose:

1. Export the Deployment to Docker Compose YAML:
   ```bash
   jina export docker-compose deployment.yml docker-compose.yml
   ```

2. Start the services:
   ```bash
   docker-compose up -d
   ```

### Jina AI Cloud Deployment

Deploy to Jina AI Cloud with a single command:

```bash
jina cloud deploy deployment.yml
```

Sources: [README.md:155-192](), [jina/orchestrate/deployments/config/k8s.py](), [jina/orchestrate/deployments/config/docker_compose.py]()

## Configuration Options

Deployments support a wide range of configuration options to customize behavior and resource allocation.

### Networking Options

```python
dep = Deployment(
    uses=MyExecutor,
    host='0.0.0.0',  # Bind to all interfaces
    port=8080,       # Port to listen on
    protocol='http'  # Communication protocol
)
```

### Resource Allocation

```python
dep = Deployment(
    uses=MyExecutor,
    gpus='all',  # Use all available GPUs
    volumes=['/data:/data']  # Mount volumes
)
```

### Environment Variables

```python
dep = Deployment(
    uses=MyExecutor,
    env={'MODEL_PATH': '/models/mymodel'}
)
```

### Monitoring and Observability

```python
dep = Deployment(
    uses=MyExecutor,
    monitoring=True,  # Enable Prometheus monitoring
    port_monitoring=9090,
    tracing=True,     # Enable OpenTelemetry tracing
    metrics=True      # Enable metrics collection
)
```

Sources: [jina/orchestrate/deployments/__init__.py:252-453](), [jina/parsers/orchestrate/pod.py]()

## Advanced Features

### External Deployments

External deployments allow connecting to existing Executor services that are running independently.

```python
dep = Deployment(
    uses=MyExecutor,
    external=True,
    host=['executor1.example.com', 'executor2.example.com'],
    port=[8080, 8080]
)
```

### Stateful Deployments

Stateful deployments ensure write operations are properly replicated between replicas.

```python
dep = Deployment(
    uses=MyExecutor,
    replicas=3,
    stateful=True  # Enable consensus module for state replication
)
```

### Auto-reloading

Auto-reloading enables hot reloading of the Executor code during development.

```python
dep = Deployment(
    uses=MyExecutor,
    reload=True  # Reload when source code changes
)
```

### Fault Tolerance

Configure retries for handling transient failures:

```python
dep = Deployment(
    uses=MyExecutor,
    retries=3,  # Number of retry attempts
    timeout_ready=60000  # Milliseconds to wait for Executor to be ready
)
```

Sources: [jina/orchestrate/deployments/__init__.py:252-453](), [jina/parsers/orchestrate/pod.py:298-319]()

## Integration with Flow

While Deployments can be used standalone, they are often used as part of a Flow to create a processing pipeline.

```python
from jina import Flow

flow = (
    Flow()
    .add(name='encoder', uses=EncoderExecutor)
    .add(name='indexer', uses=IndexerExecutor, needs='encoder')
)

with flow:
    flow.block()
```

Sources: [jina/orchestrate/flow/base.py](), [README.md:114-125]()

## Deployment Architecture Deep Dive

When a Deployment is created with shards > 1, Jina creates a special head-worker architecture:

```mermaid
flowchart TD
    Client["Client"] -->|"Requests"| HeadRuntime["Head Runtime"]
    HeadRuntime -->|"Shard 0"| Worker1["Worker Runtime 0"]
    HeadRuntime -->|"Shard 1"| Worker2["Worker Runtime 1"]
    HeadRuntime -->|"Shard 2"| Worker3["Worker Runtime 2"]
    Worker1 -->|"Results"| HeadRuntime
    Worker2 -->|"Results"| HeadRuntime
    Worker3 -->|"Results"| HeadRuntime
    HeadRuntime -->|"Aggregated Results"| Client
    
    subgraph "Optional Components"
        HeadRuntime -->|"Pre-processing"| UsesBefore["Uses Before"]
        HeadRuntime -->|"Post-processing"| UsesAfter["Uses After"]
    end
```

The Head Runtime manages:
- Load balancing across shards
- Request distribution according to the polling strategy
- Result aggregation from all shards
- Optional pre-processing (uses_before) and post-processing (uses_after)

Sources: [jina/orchestrate/deployments/__init__.py:142-232](), [jina/orchestrate/deployments/config/k8s.py:249-316]()

## Command Line Interface

Jina provides a CLI for managing Deployments:

```bash
# Start a Deployment
jina deployment --uses config.yml

# Use shards and replicas
jina deployment --uses config.yml --shards 3 --replicas 2

# Configure protocols
jina deployment --uses config.yml --protocol http

# Enable monitoring
jina deployment --uses config.yml --monitoring
```

Sources: [jina_cli/autocomplete.py:464-545](), [jina/parsers/__init__.py:44-61]()

## Conclusion

Deployments are a core component of Jina that manage the lifecycle and runtime environment of Executors. They provide powerful capabilities for scaling, fault tolerance, and deployment flexibility across various infrastructure environments.

By leveraging the configuration options and scaling mechanisms offered by Deployments, you can build robust, scalable, and high-performance AI services that meet your specific requirements.

---

# Page: Gateway

# Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jina/clients/base/__init__.py](jina/clients/base/__init__.py)
- [jina/clients/base/grpc.py](jina/clients/base/grpc.py)
- [jina/clients/base/helper.py](jina/clients/base/helper.py)
- [jina/clients/base/http.py](jina/clients/base/http.py)
- [jina/clients/base/websocket.py](jina/clients/base/websocket.py)
- [jina/clients/mixin.py](jina/clients/mixin.py)
- [jina/serve/instrumentation/__init__.py](jina/serve/instrumentation/__init__.py)
- [jina/serve/runtimes/gateway/graph/topology_graph.py](jina/serve/runtimes/gateway/graph/topology_graph.py)
- [jina/serve/runtimes/gateway/grpc/__init__.py](jina/serve/runtimes/gateway/grpc/__init__.py)
- [jina/serve/runtimes/gateway/http/__init__.py](jina/serve/runtimes/gateway/http/__init__.py)
- [jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py](jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py)
- [jina/serve/runtimes/gateway/request_handling.py](jina/serve/runtimes/gateway/request_handling.py)
- [jina/serve/runtimes/gateway/websocket/__init__.py](jina/serve/runtimes/gateway/websocket/__init__.py)
- [jina/serve/runtimes/head/__init__.py](jina/serve/runtimes/head/__init__.py)
- [jina/serve/runtimes/worker/__init__.py](jina/serve/runtimes/worker/__init__.py)
- [jina/serve/runtimes/worker/http_fastapi_app.py](jina/serve/runtimes/worker/http_fastapi_app.py)
- [jina/serve/stream/__init__.py](jina/serve/stream/__init__.py)
- [jina/serve/stream/helper.py](jina/serve/stream/helper.py)
- [jina/types/request/data.py](jina/types/request/data.py)
- [tests/integration/clients_extra_kwargs/test_clients_post_extra_kwargs.py](tests/integration/clients_extra_kwargs/test_clients_post_extra_kwargs.py)
- [tests/integration/docarray_v2/test_singleton.py](tests/integration/docarray_v2/test_singleton.py)
- [tests/integration/docarray_v2/test_streaming.py](tests/integration/docarray_v2/test_streaming.py)
- [tests/integration/external_deployment/test_external_deployment.py](tests/integration/external_deployment/test_external_deployment.py)
- [tests/integration/gateway_clients/test_clients_gateways.py](tests/integration/gateway_clients/test_clients_gateways.py)
- [tests/integration/gateway_clients/test_streaming.py](tests/integration/gateway_clients/test_streaming.py)
- [tests/integration/monitoring/test_executor.py](tests/integration/monitoring/test_executor.py)
- [tests/integration/runtimes/test_runtimes.py](tests/integration/runtimes/test_runtimes.py)
- [tests/integration/streaming/test_streaming.py](tests/integration/streaming/test_streaming.py)
- [tests/integration/test_prefetch/__init__.py](tests/integration/test_prefetch/__init__.py)
- [tests/integration/test_prefetch/test_prefetch.py](tests/integration/test_prefetch/test_prefetch.py)
- [tests/unit/clients/test_helper.py](tests/unit/clients/test_helper.py)
- [tests/unit/serve/runtimes/gateway/grpc/test_grpc_gateway_runtime.py](tests/unit/serve/runtimes/gateway/grpc/test_grpc_gateway_runtime.py)
- [tests/unit/serve/runtimes/gateway/http/test_app.py](tests/unit/serve/runtimes/gateway/http/test_app.py)
- [tests/unit/serve/runtimes/head/test_head_runtime.py](tests/unit/serve/runtimes/head/test_head_runtime.py)
- [tests/unit/serve/runtimes/worker/test_worker_runtime.py](tests/unit/serve/runtimes/worker/test_worker_runtime.py)
- [tests/unit/serve/stream/test_helper.py](tests/unit/serve/stream/test_helper.py)
- [tests/unit/serve/stream/test_stream.py](tests/unit/serve/stream/test_stream.py)

</details>



The Gateway serves as the entry point for client requests in Jina's serving architecture. It handles incoming requests across different protocols (gRPC, HTTP, WebSocket), routes them through a topology of deployments, and returns responses back to clients. This document explains the Gateway's architecture, request flow, and integration with clients.

## Architecture Overview

The Gateway sits at the boundary between external clients and internal deployments, managing all communication flows between them.

```mermaid
flowchart TD
    subgraph "Client Layer"
        client["Client"]
    end

    subgraph "Gateway Layer"
        gateway["Gateway"]
        topology["Topology Graph"]
        requestHandler["Gateway Request Handler"]
        streamer["Gateway Streamer"]
        protocols["Protocol Servers (gRPC/HTTP/WebSocket)"]
    end

    subgraph "Deployment Layer"
        head1["Deployment Head"]
        head2["Deployment Head"]
        workers["Worker Executors"]
    end

    client -->|"HTTP/gRPC/WebSocket"| gateway
    gateway --> requestHandler
    requestHandler --> streamer
    streamer --> topology
    topology -->|"routes requests"| head1
    topology -->|"routes requests"| head2
    head1 --> workers
    head2 --> workers
    workers -->|"responses"| head1
    workers -->|"responses"| head2
    head1 -->|"responses"| topology
    head2 -->|"responses"| topology
    topology -->|"responses"| streamer
    streamer --> requestHandler
    requestHandler --> gateway
    gateway -->|"response"| client
    protocols -.->|"implements"| gateway
```

Sources:
- [jina/serve/runtimes/gateway/request_handling.py:20-296](https://github.com/jina-ai/serve)
- [jina/serve/runtimes/gateway/graph/topology_graph.py:32-716](https://github.com/jina-ai/serve)
- [jina/serve/stream/__init__.py:29-387](https://github.com/jina-ai/serve)

## Gateway Variants by Protocol

Jina supports multiple protocols through specialized Gateway implementations:

```mermaid
classDiagram
    BaseGateway <|-- GRPCGateway
    BaseGateway <|-- HTTPGateway
    BaseGateway <|-- WebSocketGateway
    GRPCServer <|-- GRPCGateway
    HTTPServer <|-- HTTPGateway
    WebSocketServer <|-- WebSocketGateway

    class BaseGateway {
        +runtime_args
        +streamer
        +setup()
        +handle_request()
    }
    
    class GRPCGateway {
        +stream()
        +process_single_data()
        +endpoint_discovery()
        +_status()
    }
    
    class HTTPGateway {
        +_http_fastapi_default_app()
        +_load_balance()
        +dry_run()
    }
    
    class WebSocketGateway {
        +_websocket_fastapi_default_app()
        +stream()
    }
```

Sources:
- [jina/serve/runtimes/gateway/grpc/__init__.py:1-13](https://github.com/jina-ai/serve)
- [jina/serve/runtimes/gateway/http/__init__.py:1-16](https://github.com/jina-ai/serve)
- [jina/serve/runtimes/gateway/websocket/__init__.py:1-13](https://github.com/jina-ai/serve)
- [jina/serve/runtimes/gateway/request_handling.py:20-328](https://github.com/jina-ai/serve)

## Request Flow Through the Gateway

The Gateway processes requests through several key components:

### GatewayRequestHandler

The `GatewayRequestHandler` class is central to the Gateway's operation. It initializes with information about the deployments and their addresses, manages the request flow, and provides protocol-specific handling.

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant RequestHandler as GatewayRequestHandler
    participant Streamer as GatewayStreamer
    participant TopologyGraph
    participant Deployments

    Client->>Gateway: Send request (HTTP/gRPC/WebSocket)
    Gateway->>RequestHandler: Forward request
    RequestHandler->>Streamer: stream() or process_single_data()
    
    alt Streaming Request
        Streamer->>TopologyGraph: stream_docs()
        TopologyGraph->>Deployments: stream requests to deployments
        Deployments-->>TopologyGraph: stream responses back
        TopologyGraph-->>Streamer: Collect responses
        Streamer-->>RequestHandler: Return streaming responses
    else Single Request
        Streamer->>TopologyGraph: process_single_data()
        TopologyGraph->>Deployments: Send request to deployments
        Deployments-->>TopologyGraph: Return responses
        TopologyGraph-->>Streamer: Compile response
        Streamer-->>RequestHandler: Return compiled response
    end
    
    RequestHandler-->>Gateway: Return response
    Gateway-->>Client: Return response to client
```

Sources:
- [jina/serve/runtimes/gateway/request_handling.py:20-328](https://github.com/jina-ai/serve)
- [jina/serve/stream/__init__.py:29-387](https://github.com/jina-ai/serve)

### Topology Graph

The `TopologyGraph` is a critical component that represents the flow architecture and manages request routing between deployments.

```mermaid
flowchart LR
    subgraph TopologyGraph
        origin["Origin Nodes"]
        reqNode1["ReqReply Node 1"]
        reqNode2["ReqReply Node 2"]
        reqNode3["ReqReply Node 3"]
        leaf["Leaf Nodes"]
    end
    
    Client --> origin
    origin --> reqNode1 & reqNode2
    reqNode1 --> reqNode3
    reqNode2 --> reqNode3
    reqNode3 --> leaf
    leaf --> Client
    
    style origin stroke-dasharray: 5 5
    style leaf stroke-dasharray: 5 5
```

The topology graph:
- Defines how requests flow through deployments
- Builds execution paths based on a graph description
- Manages special conditions like filtering and parameter passing
- Handles sharding and load balancing

Sources:
- [jina/serve/runtimes/gateway/graph/topology_graph.py:32-716](https://github.com/jina-ai/serve)

## Gateway Request Handling

### Endpoint Discovery

The Gateway provides an endpoint discovery mechanism that allows clients to query available endpoints:

```python
async def endpoint_discovery(self, empty, context) -> jina_pb2.EndpointsProto:
    """
    Uses the connection pool to send a discover endpoint call to the Executors
    """
    response = jina_pb2.EndpointsProto()
    await self.streamer._get_endpoints_input_output_models(is_cancel=None)
    # Collects all available endpoints from executors
    # ...
    return response
```

This enables clients to discover what operations are available in a Flow.

Sources:
- [jina/serve/runtimes/gateway/request_handling.py:297-326](https://github.com/jina-ai/serve)

### Request Streaming

The Gateway supports streaming requests and responses with the `stream` and `stream_doc` methods:

```mermaid
flowchart LR
    subgraph "Gateway Streaming"
        streamDoc["stream_doc()"]
        stream["stream()"]
        reqStreamer["RequestStreamer"]
    end
    
    streamDoc -->|"Single document\nstreaming"| reqStreamer
    stream -->|"Batch document\nstreaming"| reqStreamer
    reqStreamer -->|"Async iterator"| Response
```

- `stream`: Handles batches of requests with potential prefetching
- `stream_doc`: Streams a single document to support streaming endpoints

Sources:
- [jina/serve/runtimes/gateway/request_handling.py:252-285](https://github.com/jina-ai/serve)
- [jina/serve/stream/__init__.py:116-160](https://github.com/jina-ai/serve)
- [jina/serve/stream/__init__.py:161-224](https://github.com/jina-ai/serve)

## Client-Gateway Interaction

Clients communicate with the Gateway using different protocol implementations:

### HTTP Client

The HTTP client communicates with the Gateway via RESTful API endpoints:

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant HTTPClientlet
    participant Gateway as HTTP Gateway
    participant Executor

    Client->>HTTPClientlet: post(inputs, on='endpoint')
    HTTPClientlet->>Gateway: HTTP POST to /endpoint
    Gateway->>Executor: Forward request to executor
    Executor-->>Gateway: Return response
    Gateway-->>HTTPClientlet: HTTP response (JSON)
    HTTPClientlet-->>Client: Converted response
```

The HTTP client:
- Supports RESTful API endpoints
- Uses JSON for request/response serialization
- Provides dry-run health check capability
- Can stream documents using Server-Sent Events (SSE)

Sources:
- [jina/clients/base/http.py:24-317](https://github.com/jina-ai/serve)
- [jina/clients/base/helper.py:148-244](https://github.com/jina-ai/serve)

### gRPC Client

The gRPC client provides high-performance streaming communication:

```mermaid
sequenceDiagram
    participant Client as gRPC Client
    participant Gateway as gRPC Gateway
    participant Executor

    Client->>Gateway: stream() or process_single_data()
    Gateway->>Executor: Forward request
    Executor-->>Gateway: Return response
    Gateway-->>Client: gRPC response
```

The gRPC client:
- Supports both unary and streaming calls
- Offers bidirectional streaming capabilities
- Handles retry logic with exponential backoff
- Provides connection pooling

Sources:
- [jina/clients/base/grpc.py:25-323](https://github.com/jina-ai/serve)

### WebSocket Client

The WebSocket client enables real-time bidirectional communication:

```mermaid
sequenceDiagram
    participant Client as WebSocket Client
    participant WebSocketClientlet
    participant Gateway as WebSocket Gateway
    participant Executor

    Client->>WebSocketClientlet: connect()
    WebSocketClientlet->>Gateway: WebSocket handshake
    Client->>WebSocketClientlet: send request
    WebSocketClientlet->>Gateway: WebSocket message
    Gateway->>Executor: Forward request
    Executor-->>Gateway: Return response
    Gateway-->>WebSocketClientlet: WebSocket message
    WebSocketClientlet-->>Client: Response
```

The WebSocket client:
- Maintains a persistent connection
- Supports asynchronous request handling
- Provides real-time bidirectional communication

Sources:
- [jina/clients/base/websocket.py:24-235](https://github.com/jina-ai/serve)
- [jina/clients/base/helper.py:246-372](https://github.com/jina-ai/serve)

## Gateway API Surface

The Gateway exposes a consistent API across protocols:

| Endpoint | Purpose | Available Protocols |
|----------|---------|---------------------|
| `/` | Default request handler | HTTP, gRPC, WebSocket |
| `/dry_run` | Health check endpoint | HTTP, gRPC, WebSocket |
| `/status` | Service status information | HTTP, gRPC |
| `/endpoint_discovery` | Lists available endpoints | gRPC |
| `/stream_doc` | Streaming single document | gRPC, HTTP |
| `/{custom_endpoint}` | User-defined endpoints | HTTP, gRPC, WebSocket |

Sources:
- [jina/serve/runtimes/gateway/request_handling.py:209-328](https://github.com/jina-ai/serve)
- [jina/serve/runtimes/gateway/http/test_app.py:1-410](https://github.com/jina-ai/serve)
- [jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py:17-331](https://github.com/jina-ai/serve)

## Request and Response Types

The Gateway processes several types of requests:

```mermaid
classDiagram
    Request <|-- DataRequest
    DataRequest <|-- Response
    Request <|-- SingleDocumentRequest

    class Request {
        +header
        +SerializeToString()
        +from_proto()
    }
    
    class DataRequest {
        +data
        +docs
        +parameters
        +response
        +status
        +to_dict()
    }
    
    class Response {
        +Same as DataRequest
    }
    
    class SingleDocumentRequest {
        +document_cls
        +data.doc
    }
```

- `DataRequest`: Contains a collection of documents (`DocumentArray` or `DocList`)
- `Response`: A subclass of `DataRequest` representing a response
- `SingleDocumentRequest`: Contains a single document for streaming endpoints

Sources:
- [jina/types/request/data.py:17-405](https://github.com/jina-ai/serve)

## Advanced Gateway Features

### Dynamic Batching

The Gateway supports dynamic batching through the `RequestStreamer`:

- Collects multiple requests into batches
- Optimizes throughput by processing batches
- Controls concurrency with prefetch parameters

Sources:
- [jina/serve/stream/__init__.py:161-224](https://github.com/jina-ai/serve)

### Results Ordering

The Gateway can maintain request ordering or process them as they arrive:

```python
async def stream(
    self,
    request_iterator,
    context=None,
    results_in_order: bool = False,
    prefetch: Optional[int] = None,
    return_type: Type[DocumentArray] = DocumentArray,
    *args,
) -> AsyncIterator['Request']:
    # ...
```

- `results_in_order=True`: Ensures responses are returned in the same order as requests
- `results_in_order=False`: Returns responses as soon as they're available

Sources:
- [jina/serve/stream/__init__.py:161-224](https://github.com/jina-ai/serve)

### Instrumentation and Tracing

The Gateway supports OpenTelemetry instrumentation for monitoring:

```python
def _setup_instrumentation(
    self,
    name: str,
    tracing: Optional[bool] = False,
    traces_exporter_host: Optional[str] = '0.0.0.0',
    traces_exporter_port: Optional[int] = 6831,
    metrics: Optional[bool] = False,
    metrics_exporter_host: Optional[str] = '0.0.0.0',
    metrics_exporter_port: Optional[int] = 6831,
) -> None:
    # ...
```

Enables:
- Distributed tracing
- Performance metrics
- Request flow visualization

Sources:
- [jina/serve/instrumentation/__init__.py:35-233](https://github.com/jina-ai/serve)

## Client Interaction Examples

### Using Client Post Method

Clients interact with the Gateway primarily through the `post` method:

```python
def post(
    self,
    on: str,
    inputs: Optional['InputType'] = None,
    on_done: Optional['CallbackFnType'] = None,
    on_error: Optional['CallbackFnType'] = None,
    on_always: Optional['CallbackFnType'] = None,
    parameters: Union[Dict, 'BaseModel', None] = None,
    target_executor: Optional[str] = None,
    request_size: int = 100,
    # ...
) -> Optional[Union['DocumentArray', List['Response']]]:
    # ...
```

The post method allows:
- Specifying target endpoints (`on`)
- Sending input data (`inputs`)
- Defining callback functions (`on_done`, `on_error`, `on_always`)
- Passing parameters to executors (`parameters`)
- Targeting specific executors (`target_executor`)
- Controlling batch size (`request_size`)

Sources:
- [jina/clients/mixin.py:344-455](https://github.com/jina-ai/serve)

### Streaming Document API

For streaming scenarios, clients can use the `stream_doc` method:

```python
async def stream_doc(
    self,
    on: str,
    inputs: Document,
    parameters: Optional[Dict] = None,
    return_type: Type[Document] = Document,
    timeout: Optional[int] = None,
    **kwargs,
) -> AsyncGenerator[None, 'Document']:
    # ...
```

This allows:
- Real-time streaming from generators
- Processing single documents incrementally
- Supporting AI models that generate content token by token

Sources:
- [jina/clients/mixin.py:553-584](https://github.com/jina-ai/serve)

## Gateway Configuration

Common configuration options for the Gateway include:

| Option | Purpose | Default |
|--------|---------|---------|
| `protocol` | Sets the communication protocol (http, grpc, websocket) | `grpc` |
| `host` | Host address to bind the Gateway | `0.0.0.0` |
| `port` | Port to expose the Gateway | `random` |
| `cors` | Enable Cross-Origin Resource Sharing | `False` |
| `prefetch` | Number of requests to prefetch | `0` |
| `timeout_send` | Timeout for sending requests | `None` |
| `retries` | Number of retries for failed requests | `0` |
| `compression` | Enable gRPC compression | `None` |
| `tracing` | Enable OpenTelemetry tracing | `False` |
| `metrics` | Enable metrics collection | `False` |

Sources:
- [jina/serve/runtimes/gateway/request_handling.py:20-67](https://github.com/jina-ai/serve)
- [jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py:17-67](https://github.com/jina-ai/serve)

## Integration with Flow

The Gateway is typically instantiated as part of a Flow:

```python
from jina import Flow

# Create a Flow with HTTP Gateway
flow = Flow(protocol='http', port=8080, cors=True)

# Add executors to the Flow
flow.add(name='executor1', uses='Executor1')
flow.add(name='executor2', uses='Executor2')

# Start the Flow, which creates the Gateway
with flow:
    # The Gateway is now running and accepting requests
    client = Client(host='localhost', port=8080, protocol='http')
    client.post('/endpoint', inputs=inputs)
```

Sources:
- [tests/integration/gateway_clients/test_clients_gateways.py:17-131](https://github.com/jina-ai/serve)

## Conclusion

The Gateway is the heart of Jina's serving architecture, providing a unified interface for clients to interact with Jina Flows. It manages protocol-specific communication, request routing, response collection, and supports advanced features like streaming and dynamic batching. By understanding the Gateway's architecture and capabilities, you can effectively design and deploy Jina applications that leverage its full potential.

---

# Page: Client Interface

# Client Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-rst.rst](docs/api-rst.rst)
- [jina/clients/__init__.py](jina/clients/__init__.py)
- [jina/clients/base/__init__.py](jina/clients/base/__init__.py)
- [jina/clients/base/grpc.py](jina/clients/base/grpc.py)
- [jina/clients/base/helper.py](jina/clients/base/helper.py)
- [jina/clients/base/http.py](jina/clients/base/http.py)
- [jina/clients/base/websocket.py](jina/clients/base/websocket.py)
- [jina/clients/grpc.py](jina/clients/grpc.py)
- [jina/clients/http.py](jina/clients/http.py)
- [jina/clients/mixin.py](jina/clients/mixin.py)
- [jina/clients/request/__init__.py](jina/clients/request/__init__.py)
- [jina/clients/request/asyncio.py](jina/clients/request/asyncio.py)
- [jina/clients/request/helper.py](jina/clients/request/helper.py)
- [jina/clients/websocket.py](jina/clients/websocket.py)
- [jina/logging/__init__.py](jina/logging/__init__.py)
- [jina/orchestrate/flow/asyncio.py](jina/orchestrate/flow/asyncio.py)
- [jina/parsers/client.py](jina/parsers/client.py)
- [jina/serve/runtimes/gateway/graph/topology_graph.py](jina/serve/runtimes/gateway/graph/topology_graph.py)
- [jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py](jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py)
- [jina/serve/runtimes/gateway/request_handling.py](jina/serve/runtimes/gateway/request_handling.py)
- [jina/serve/runtimes/worker/http_fastapi_app.py](jina/serve/runtimes/worker/http_fastapi_app.py)
- [jina/serve/stream/__init__.py](jina/serve/stream/__init__.py)
- [jina/serve/stream/helper.py](jina/serve/stream/helper.py)
- [jina/types/request/data.py](jina/types/request/data.py)
- [tests/integration/concurrent_clients/test_concurrent_clients.py](tests/integration/concurrent_clients/test_concurrent_clients.py)
- [tests/integration/docarray_v2/test_singleton.py](tests/integration/docarray_v2/test_singleton.py)
- [tests/integration/docarray_v2/test_streaming.py](tests/integration/docarray_v2/test_streaming.py)
- [tests/integration/streaming/test_streaming.py](tests/integration/streaming/test_streaming.py)
- [tests/integration/test_prefetch/__init__.py](tests/integration/test_prefetch/__init__.py)
- [tests/integration/test_prefetch/test_prefetch.py](tests/integration/test_prefetch/test_prefetch.py)
- [tests/unit/clients/python/test_client.py](tests/unit/clients/python/test_client.py)
- [tests/unit/clients/test_helper.py](tests/unit/clients/test_helper.py)
- [tests/unit/orchestrate/flow/flow-async/test_asyncflow.py](tests/unit/orchestrate/flow/flow-async/test_asyncflow.py)
- [tests/unit/serve/stream/test_helper.py](tests/unit/serve/stream/test_helper.py)
- [tests/unit/serve/stream/test_stream.py](tests/unit/serve/stream/test_stream.py)

</details>



The Client Interface in Jina-serve provides a standardized way for users to interact with Jina services, including Flows and Deployments. It offers communication capabilities through multiple protocols, comprehensive request handling, and support for streaming operations.

For information about Flow components, see [Flow](#2.3), and for Executor details, see [Executor](#2.2).

## Client Types

Jina-serve supports three main client types, each using a different communication protocol:

```mermaid
graph TD
    subgraph "Client Types"
        gRPC["GRPCClient"]
        HTTP["HTTPClient"]
        WebSocket["WebSocketClient"]
    end
    subgraph "Communication Patterns"
        SyncBlocking["Synchronous Blocking"]
        AsyncStreaming["Asynchronous Streaming"]
        DocLevelStreaming["Document-level Streaming"]
    end
    
    gRPC --> SyncBlocking
    gRPC --> AsyncStreaming
    gRPC --> DocLevelStreaming
    
    HTTP --> SyncBlocking
    HTTP --> AsyncStreaming
    HTTP --> DocLevelStreaming
    
    WebSocket --> SyncBlocking
    WebSocket --> AsyncStreaming
    WebSocket --> DocLevelStreaming
    
    subgraph "Client Creation"
        ClientFactory["Client Factory Function"]
    end
    
    ClientFactory -->|"protocol='grpc'"| gRPC
    ClientFactory -->|"protocol='http'"| HTTP
    ClientFactory -->|"protocol='websocket'"| WebSocket
```

1. **gRPC Client**: Uses Google's Remote Procedure Call framework for high-performance binary communication.
2. **HTTP Client**: Uses standard HTTP requests for web compatibility.
3. **WebSocket Client**: Uses WebSocket protocol for bi-directional communication.

Each client type offers both synchronous and asynchronous variants:
- **Synchronous**: Blocks until response is received, simpler to use
- **Asynchronous**: Uses Python's `async/await` pattern for non-blocking operation

Sources: [jina/clients/__init__.py:29-126](jina/clients/__init__.py:29-126), [jina/clients/grpc.py:11-31](jina/clients/grpc.py:11-31), [jina/clients/http.py:15-36](jina/clients/http.py:15-36), [jina/clients/websocket.py:12-33](jina/clients/websocket.py:12-33)

## Client Creation and Configuration

Clients are created using the `Client` factory function, which instantiates the appropriate client based on the specified protocol:

```python
from jina import Client

# Default gRPC client
client = Client(host='localhost', port=12345)

# HTTP client
client = Client(host='localhost', port=12345, protocol='http')

# Asynchronous WebSocket client
client = Client(host='localhost', port=12345, protocol='websocket', asyncio=True)
```

The `Client` function accepts various configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `host` | Gateway host address | '0.0.0.0' |
| `port` | Gateway port | None (required) |
| `protocol` | Protocol ('grpc', 'http', 'websocket') | 'grpc' |
| `asyncio` | Use asynchronous mode | False |
| `prefetch` | Number of requests to prefetch | 1000 |
| `tracing` | Enable OpenTelemetry tracing | False |
| `metrics` | Enable OpenTelemetry metrics | False |
| `tls` | Use TLS encryption | False |
| `reuse_session` | Reuse HTTP client session | False |

Sources: [jina/clients/__init__.py:18-75](jina/clients/__init__.py:18-75), [jina/parsers/client.py:3-89](jina/parsers/client.py:3-89)

## Client Architecture

The client architecture follows a modular design with base classes, specific implementations, and mixins:

```mermaid
graph TD
    Client["Client Factory"] --> |creates| SpecificClients
    
    subgraph "SpecificClients"
        GRPCClient["GRPCClient"]
        AsyncGRPCClient["AsyncGRPCClient"]
        HTTPClient["HTTPClient"]
        AsyncHTTPClient["AsyncHTTPClient"]
        WebSocketClient["WebSocketClient"]
        AsyncWebSocketClient["AsyncWebSocketClient"]
    end
    
    subgraph "Base Classes"
        BaseClient["BaseClient"] --> GRPCBaseClient["GRPCBaseClient"]
        BaseClient --> HTTPBaseClient["HTTPBaseClient"]
        BaseClient --> WebSocketBaseClient["WebSocketBaseClient"]
    end
    
    subgraph "Protocol Implementations"
        GRPCBaseClient --> GRPCClient
        GRPCBaseClient --> AsyncGRPCClient
        HTTPBaseClient --> HTTPClient
        HTTPBaseClient --> AsyncHTTPClient
        WebSocketBaseClient --> WebSocketClient
        WebSocketBaseClient --> AsyncWebSocketClient
    end
    
    subgraph "Functionality Mixins"
        PostMixin["PostMixin"]
        AsyncPostMixin["AsyncPostMixin"]
        HealthCheckMixin["HealthCheckMixin"]
        AsyncHealthCheckMixin["AsyncHealthCheckMixin"]
        ProfileMixin["ProfileMixin"]
        AsyncProfileMixin["AsyncProfileMixin"]
    end
    
    PostMixin --> GRPCClient
    HealthCheckMixin --> GRPCClient
    ProfileMixin --> GRPCClient
    
    AsyncPostMixin --> AsyncGRPCClient
    AsyncHealthCheckMixin --> AsyncGRPCClient
    AsyncProfileMixin --> AsyncGRPCClient
    
    PostMixin --> HTTPClient
    HealthCheckMixin --> HTTPClient
    ProfileMixin --> HTTPClient
    
    AsyncPostMixin --> AsyncHTTPClient
    AsyncHealthCheckMixin --> AsyncHTTPClient
    AsyncProfileMixin --> AsyncHTTPClient
```

This architecture provides a flexible approach to supporting different protocols and operation modes while maintaining consistent behavior.

Sources: [jina/clients/base/__init__.py:24-198](jina/clients/base/__init__.py:24-198), [jina/clients/base/grpc.py:25-323](jina/clients/base/grpc.py:25-323), [jina/clients/base/http.py:24-317](jina/clients/base/http.py:24-317), [jina/clients/base/websocket.py:23-235](jina/clients/base/websocket.py:23-235)

## Request Handling

### Basic Request Methods

The client provides several methods for sending requests:

```python
# General request method
client.post(on='/endpoint', inputs=docs, parameters={'param': 'value'})

# Convenience methods for common operations
client.index(inputs=docs)    # Equivalent to post('/index', inputs=docs)
client.search(inputs=docs)   # Equivalent to post('/search', inputs=docs)
client.update(inputs=docs)   # Equivalent to post('/update', inputs=docs)
client.delete(inputs=docs)   # Equivalent to post('/delete', inputs=docs)
```

These methods accept various parameters to control request behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `on` | Endpoint to call | '/' |
| `inputs` | Input data (Documents, DocumentArrays) | None |
| `parameters` | Additional parameters | None |
| `target_executor` | Regex pattern for executor selection | None |
| `request_size` | Documents per request | 100 |
| `show_progress` | Show progress bar | False |
| `continue_on_error` | Continue after errors | False |
| `return_responses` | Return Response objects not Documents | False |
| `max_attempts` | Number of retry attempts | 1 |
| `results_in_order` | Return results in input order | False |
| `stream` | Use streaming interface | True |
| `prefetch` | Override prefetch value | None |
| `return_type` | DocList or BaseDoc type to return | DocumentArray |

Sources: [jina/clients/mixin.py:216-454](jina/clients/mixin.py:216-454), [jina/clients/mixin.py:457-590](jina/clients/mixin.py:457-590)

### Request Flow

The request flow through the client interface follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant RequestGenerator
    participant Gateway
    participant TopologyGraph
    participant Executor
    
    User->>Client: post(on='/endpoint', inputs=docs)
    Client->>RequestGenerator: _get_requests(inputs)
    RequestGenerator-->>Client: request_iterator, inputs_length
    
    loop For each request
        Client->>Gateway: send request
        Gateway->>TopologyGraph: route_request
        TopologyGraph->>Executor: process_request
        Executor-->>TopologyGraph: response
        TopologyGraph-->>Gateway: response
        Gateway-->>Client: response
        
        alt Callback provided
            Client->>Client: callback_exec(response)
        else Return value needed
            Client->>Client: collect_response
        end
    end
    
    Client-->>User: return results
```

1. User calls a client method (`post`, `index`, etc.)
2. Client converts inputs to a request iterator
3. Client sends requests to the Gateway
4. Gateway routes requests to the appropriate Executors
5. Executors process requests and return responses
6. Gateway sends responses back to the client
7. Client processes responses (via callbacks or return values)

Sources: [jina/clients/base/grpc.py:70-182](jina/clients/base/grpc.py:70-182), [jina/clients/base/http.py:125-274](jina/clients/base/http.py:125-274), [jina/serve/runtimes/gateway/request_handling.py:20-328](jina/serve/runtimes/gateway/request_handling.py:20-328)

## Response Handling

Clients provide multiple ways to handle responses:

1. **Return values**: By default, methods return processed results
   ```python
   results = client.post('/endpoint', inputs=docs)
   ```

2. **Callbacks**: Functions called on specific events
   ```python
   client.post(
       '/endpoint', 
       inputs=docs, 
       on_done=lambda resp: process_success(resp),
       on_error=lambda err: handle_error(err),
       on_always=lambda resp: cleanup()
   )
   ```

3. **Iterative processing**: Process responses as they arrive
   ```python
   for response in client.post('/endpoint', inputs=docs):
       process_response(response)
   ```

Sources: [jina/clients/mixin.py:344-426](jina/clients/mixin.py:344-426), [jina/clients/helper.py:131-155](jina/clients/helper.py:131-155)

## Streaming

Jina-serve supports several streaming options for processing large datasets or real-time data:

### 1. Batch Streaming

Process requests in batches for better throughput:

```python
# Synchronous batch streaming
for response in client.post('/endpoint', inputs=docs, stream=True):
    process_response(response)

# Asynchronous batch streaming
async for response in async_client.post('/endpoint', inputs=docs):
    await process_response(response)
```

### 2. Document Streaming

The `stream_doc` method enables single-document streaming, where you send one document and receive a stream of documents in response:

```python
# Document streaming (send one, receive many)
async for doc in async_client.stream_doc(
    on='/generate', 
    inputs=Document(text='Generate 10 variations of this sentence'),
    return_type=Document
):
    print(doc.text)
```

This is particularly useful for generative AI applications, chatbots, or any scenario where a single input triggers multiple outputs over time.

Sources: [jina/clients/mixin.py:553-584](jina/clients/mixin.py:553-584), [jina/clients/base/grpc.py:248-262](jina/clients/base/grpc.py:248-262), [jina/clients/base/http.py:197-217](jina/clients/base/http.py:197-217), [jina/serve/stream/__init__.py:116-225](jina/serve/stream/__init__.py:116-225)

## Health Checking

Clients provide methods to check if a Flow or Deployment is ready to receive requests:

```python
# Synchronous check
is_ready = client.is_flow_ready()

# Asynchronous check
is_ready = await async_client.is_flow_ready()
```

This is useful for ensuring services are fully initialized before sending requests.

Sources: [jina/clients/mixin.py:102-113](jina/clients/mixin.py:102-113), [jina/clients/mixin.py:116-127](jina/clients/mixin.py:116-127)

## Example Usage

Here's a complete example demonstrating key client features:

```python
from jina import Client, Document, DocumentArray

# Create a client (assuming a Flow running on port 12345)
client = Client(host='localhost', port=12345)

# Basic request
results = client.post('/search', DocumentArray([
    Document(text='query text')
]))

# Batch processing with callbacks
def on_done(response):
    print(f'Processed {len(response.docs)} documents')

client.index(
    inputs=[Document(text=f'doc {i}') for i in range(100)],
    on_done=on_done,
    request_size=10  # Process in batches of 10
)

# Asynchronous streaming
async_client = Client(host='localhost', port=12345, asyncio=True)

async def process():
    async for doc in async_client.stream_doc(
        on='/generate',
        inputs=Document(text='Generate a story'),
        return_type=Document
    ):
        print(doc.text)
        # Each chunk of the story comes as a separate document
```

Sources: [tests/unit/clients/python/test_client.py:82-123](tests/unit/clients/python/test_client.py:82-123), [tests/integration/streaming/test_streaming.py:21-91](tests/integration/streaming/test_streaming.py:21-91), [tests/integration/docarray_v2/test_streaming.py:52-91](tests/integration/docarray_v2/test_streaming.py:52-91)

## Conclusion

The client interface in Jina-serve provides a flexible and powerful way to interact with Jina services. It supports multiple protocols, synchronous and asynchronous operation modes, and various streaming options to fit different application requirements. The unified API makes it easy to switch between protocols or operation modes without changing the core interaction pattern.

---

# Page: Client Types

# Client Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-rst.rst](docs/api-rst.rst)
- [jina/clients/__init__.py](jina/clients/__init__.py)
- [jina/clients/base/__init__.py](jina/clients/base/__init__.py)
- [jina/clients/base/grpc.py](jina/clients/base/grpc.py)
- [jina/clients/base/helper.py](jina/clients/base/helper.py)
- [jina/clients/base/http.py](jina/clients/base/http.py)
- [jina/clients/base/websocket.py](jina/clients/base/websocket.py)
- [jina/clients/grpc.py](jina/clients/grpc.py)
- [jina/clients/http.py](jina/clients/http.py)
- [jina/clients/mixin.py](jina/clients/mixin.py)
- [jina/clients/request/__init__.py](jina/clients/request/__init__.py)
- [jina/clients/request/asyncio.py](jina/clients/request/asyncio.py)
- [jina/clients/request/helper.py](jina/clients/request/helper.py)
- [jina/clients/websocket.py](jina/clients/websocket.py)
- [jina/enums.py](jina/enums.py)
- [jina/helper.py](jina/helper.py)
- [jina/orchestrate/flow/asyncio.py](jina/orchestrate/flow/asyncio.py)
- [jina/parsers/client.py](jina/parsers/client.py)
- [jina/proto/__init__.py](jina/proto/__init__.py)
- [jina/serve/runtimes/gateway/graph/topology_graph.py](jina/serve/runtimes/gateway/graph/topology_graph.py)
- [jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py](jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py)
- [jina/serve/runtimes/gateway/request_handling.py](jina/serve/runtimes/gateway/request_handling.py)
- [jina/serve/runtimes/worker/http_fastapi_app.py](jina/serve/runtimes/worker/http_fastapi_app.py)
- [jina/serve/stream/__init__.py](jina/serve/stream/__init__.py)
- [jina/serve/stream/helper.py](jina/serve/stream/helper.py)
- [jina/types/request/data.py](jina/types/request/data.py)
- [tests/integration/concurrent_clients/test_concurrent_clients.py](tests/integration/concurrent_clients/test_concurrent_clients.py)
- [tests/integration/docarray_v2/test_singleton.py](tests/integration/docarray_v2/test_singleton.py)
- [tests/integration/docarray_v2/test_streaming.py](tests/integration/docarray_v2/test_streaming.py)
- [tests/integration/streaming/test_streaming.py](tests/integration/streaming/test_streaming.py)
- [tests/integration/test_prefetch/__init__.py](tests/integration/test_prefetch/__init__.py)
- [tests/integration/test_prefetch/test_prefetch.py](tests/integration/test_prefetch/test_prefetch.py)
- [tests/unit/clients/python/test_client.py](tests/unit/clients/python/test_client.py)
- [tests/unit/clients/test_helper.py](tests/unit/clients/test_helper.py)
- [tests/unit/orchestrate/flow/flow-async/test_asyncflow.py](tests/unit/orchestrate/flow/flow-async/test_asyncflow.py)
- [tests/unit/serve/stream/test_helper.py](tests/unit/serve/stream/test_helper.py)
- [tests/unit/serve/stream/test_stream.py](tests/unit/serve/stream/test_stream.py)
- [tests/unit/test_helper.py](tests/unit/test_helper.py)

</details>



This page describes the different client types available in Jina for communicating with Flows and Deployments. Jina supports three main communication protocols: gRPC, HTTP, and WebSocket, each with synchronous and asynchronous variants.

## Introduction to Jina Clients

Clients in Jina serve as the interface for users to communicate with Flows and Deployments. They handle the serialization and deserialization of data, manage connection pools, implement retry logic, and provide consistent APIs across different protocols.

The main entry point for creating clients is the `Client` factory function, which creates the appropriate client type based on the specified protocol.

```mermaid
graph TD
    subgraph "Client Creation Factory"
        Client["Client()"]
        Protocol["protocol parameter"]
        Async["asyncio parameter"]

        Client --> Protocol
        Client --> Async
    end

    subgraph "Client Types"
        GRPCClient["GRPCClient"]
        HTTPClient["HTTPClient"]
        WebSocketClient["WebSocketClient"]
        AsyncGRPCClient["AsyncGRPCClient"]
        AsyncHTTPClient["AsyncHTTPClient"]
        AsyncWebSocketClient["AsyncWebSocketClient"]

        Protocol -->|"GRPC"| GRPCClient
        Protocol -->|"HTTP"| HTTPClient
        Protocol -->|"WEBSOCKET"| WebSocketClient

        Protocol -->|"GRPC + asyncio=True"| AsyncGRPCClient
        Protocol -->|"HTTP + asyncio=True"| AsyncHTTPClient
        Protocol -->|"WEBSOCKET + asyncio=True"| AsyncWebSocketClient
    end
```

Sources: [jina/clients/__init__.py:76-169](). [jina/enums.py:187-195]()

## Client Hierarchy and Inheritance

All client types inherit from a base client class and mix in additional functionality. The inheritance hierarchy is designed to share common functionality while allowing protocol-specific implementations.

```mermaid
graph TD
    subgraph "Base Classes"
        BaseClient["BaseClient (Abstract Base Class)"]
        GRPCBaseClient["GRPCBaseClient"]
        HTTPBaseClient["HTTPBaseClient"]
        WebSocketBaseClient["WebSocketBaseClient"]
    end

    subgraph "Mixins"
        PostMixin["PostMixin"]
        AsyncPostMixin["AsyncPostMixin"]
        HealthCheckMixin["HealthCheckMixin"]
        AsyncHealthCheckMixin["AsyncHealthCheckMixin"]
        ProfileMixin["ProfileMixin"]
        AsyncProfileMixin["AsyncProfileMixin"]
        MutateMixin["MutateMixin (HTTP/WebSocket only)"]
        AsyncMutateMixin["AsyncMutateMixin (HTTP/WebSocket only)"]
    end

    subgraph "Concrete Client Classes"
        GRPCClient["GRPCClient"]
        AsyncGRPCClient["AsyncGRPCClient"]
        HTTPClient["HTTPClient"]
        AsyncHTTPClient["AsyncHTTPClient"]
        WebSocketClient["WebSocketClient"]
        AsyncWebSocketClient["AsyncWebSocketClient"]
    end

    BaseClient --> GRPCBaseClient
    BaseClient --> HTTPBaseClient
    BaseClient --> WebSocketBaseClient

    GRPCBaseClient --> GRPCClient
    GRPCBaseClient --> AsyncGRPCClient
    HTTPBaseClient --> HTTPClient
    HTTPBaseClient --> AsyncHTTPClient
    WebSocketBaseClient --> WebSocketClient
    WebSocketBaseClient --> AsyncWebSocketClient

    PostMixin --> GRPCClient
    PostMixin --> HTTPClient
    PostMixin --> WebSocketClient

    AsyncPostMixin --> AsyncGRPCClient
    AsyncPostMixin --> AsyncHTTPClient
    AsyncPostMixin --> AsyncWebSocketClient

    ProfileMixin --> GRPCClient
    ProfileMixin --> HTTPClient
    ProfileMixin --> WebSocketClient

    AsyncProfileMixin --> AsyncGRPCClient
    AsyncProfileMixin --> AsyncHTTPClient
    AsyncProfileMixin --> AsyncWebSocketClient

    HealthCheckMixin --> GRPCClient
    HealthCheckMixin --> HTTPClient
    HealthCheckMixin --> WebSocketClient

    AsyncHealthCheckMixin --> AsyncGRPCClient
    AsyncHealthCheckMixin --> AsyncHTTPClient
    AsyncHealthCheckMixin --> AsyncWebSocketClient

    MutateMixin --> HTTPClient
    MutateMixin --> WebSocketClient

    AsyncMutateMixin --> AsyncHTTPClient
    AsyncMutateMixin --> AsyncWebSocketClient
```

Sources: [jina/clients/grpc.py:1-4](). [jina/clients/http.py:1-11](). [jina/clients/websocket.py:1-9](). [jina/clients/base/__init__.py:24-35]()

## Protocol Comparison

Each protocol has different characteristics, making them suitable for different use cases:

| Feature | gRPC | HTTP | WebSocket |
|---------|------|------|-----------|
| Protocol format | Binary (Protobuf) | JSON | Binary (Protobuf) |
| Performance | High | Medium | Medium-High |
| Browser compatibility | Limited (requires gRPC-Web) | Yes | Yes |
| Streaming support | Bidirectional | Server-Sent Events | Bidirectional |
| Use cases | High-performance backends, microservices | Web apps, RESTful APIs | Real-time apps, interactive UIs |
| Header size | Small | Larger | Small |
| Connection type | Long-lived | New connection per request | Long-lived |

Sources: [jina/clients/base/grpc.py:24-27](). [jina/clients/base/http.py:24-27](). [jina/clients/base/websocket.py:23-26]()

## Common Client Interface

All client types share a common interface with the following primary methods:

### post()

The main method for sending data to a Flow or Deployment.

```python
post(
    on: str,                          # Endpoint to target
    inputs: Optional[InputType],      # Data to send (Documents, DocLists, etc.)
    parameters: Optional[dict],       # Parameters to send with the request
    target_executor: Optional[str],   # Target specific Executors with regex
    request_size: int = 100,          # Number of Documents per request
    return_responses: bool = False,   # Return Response objects instead of Documents
    stream: bool = True,              # Use streaming interface (gRPC only)
    return_type: Type = DocumentArray, # Type of return data
    # ... and more parameters
)
```

Sources: [jina/clients/mixin.py:344-395]()

### is_flow_ready()

Check if a Flow is ready to receive requests (formerly `dry_run()`).

```python
is_flow_ready(**kwargs) -> bool
```

Sources: [jina/clients/mixin.py:102-113](). [jina/clients/base/http.py:76-123](). [jina/clients/base/grpc.py:33-68](). [jina/clients/base/websocket.py:26-78]()

### profiling()

Profile the performance of a Flow, measuring roundtrip time and individual component latencies.

```python
profiling(show_table: bool = True) -> Dict[str, float]
```

Sources: [jina/clients/mixin.py:183-194]()

### stream_doc() (Async Only)

Stream documents from an Executor that yields documents.

```python
stream_doc(
    on: str,                        # Endpoint to target
    inputs: Document,               # Single document to send
    parameters: Optional[Dict],     # Parameters to send with the request
    return_type: Type[Document],    # Type of documents to return
    **kwargs
) -> AsyncGenerator[Document, None]
```

Sources: [jina/clients/mixin.py:463-491]()

## Client Creation

Clients can be created using the `Client` factory function:

```python
from jina import Client

# gRPC client (default)
client = Client(protocol='grpc', host='localhost', port=8080)

# HTTP client
client = Client(protocol='http', host='localhost', port=8080)

# WebSocket client
client = Client(protocol='websocket', host='localhost', port=8080)

# Async gRPC client
client = Client(protocol='grpc', host='localhost', port=8080, asyncio=True)
```

The `Client` factory examines the protocol parameter and returns the appropriate client type:

Sources: [jina/clients/__init__.py:76-169]()

## Client Request Flow

When a client sends a request to a Flow or Deployment, it goes through the following steps:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant Executor

    Client->>+Gateway: Request (gRPC/HTTP/WebSocket)
    Gateway->>+Executor: Process Documents
    Executor-->>-Gateway: Return Results
    Gateway-->>-Client: Response (gRPC/HTTP/WebSocket)

    note over Client, Gateway: Protocol conversion happens at Gateway
```

Sources: [jina/serve/runtimes/gateway/request_handling.py:251-296](). [jina/serve/stream/__init__.py:161-225]()

## Protocol-Specific Features

### gRPC Client

The gRPC client provides the highest performance and is recommended for production deployments:

- Uses Protocol Buffers for efficient binary serialization
- Supports both streaming and unary (request-response) communication
- Provides detailed error information from the server
- Handles connection pooling and retries
- Less browser-friendly due to Protocol Buffers

Sources: [jina/clients/base/grpc.py:24-27](). [jina/clients/grpc.py:1-4]()

### HTTP Client

The HTTP client is the most universally compatible client:

- Uses standard HTTP requests with JSON payloads
- Compatible with browsers, web applications, and most programming languages
- Provides RESTful API interface to Jina Flows
- Supports GraphQL mutations via the `mutate()` method
- Slightly lower performance compared to gRPC due to JSON serialization overhead

Sources: [jina/clients/base/http.py:24-27](). [jina/clients/http.py:1-11](). [jina/serve/runtimes/gateway/http_fastapi_app.py:18-30]()

### WebSocket Client

The WebSocket client is ideal for real-time applications:

- Maintains a persistent connection for quick repeated requests
- Provides bidirectional communication
- Good for streaming and long-running tasks
- Supports GraphQL mutations via the `mutate()` method
- Browser-friendly, ideal for web applications needing real-time updates

Sources: [jina/clients/base/websocket.py:23-26](). [jina/clients/websocket.py:1-9](). [jina/clients/base/helper.py:246-372]()

## Synchronous vs Asynchronous Clients

Jina provides both synchronous and asynchronous versions of each client type. The behavior difference is illustrated below:

```mermaid
sequenceDiagram
    participant App as Application
    participant SC as Synchronous Client
    participant AC as Asynchronous Client
    participant Flow

    note over App, SC: Synchronous Usage
    App->>+SC: client.post(inputs)
    SC->>+Flow: Request
    Flow-->>-SC: Response
    SC-->>-App: Return (blocks until complete)
    App->>App: Continue execution

    note over App, AC: Asynchronous Usage
    App->>+App: async def my_function():
    App->>+AC: await client.post(inputs)
    AC->>+Flow: Request
    App->>App: Can do other async work
    Flow-->>-AC: Response
    AC-->>-App: Return
    App-->>-App: End function
```

| Feature | Synchronous Client | Asynchronous Client |
|---------|-------------------|---------------------|
| Import syntax | `Client(protocol='grpc')` | `Client(protocol='grpc', asyncio=True)` |
| Method calls | Blocking | Non-blocking (`await` required) |
| Main method | `client.post()` | `await client.post()` |
| Use with | Regular Python code | Async functions, event loops |
| Best for | Simple scripts, notebooks | Web servers, concurrent processing |

Sources: [jina/clients/__init__.py:76-169](). [jina/clients/mixin.py:216-310]()

## Client Lifecycle and Resource Handling

Clients can be used as context managers to ensure proper resource cleanup:

```python
# Synchronous
with Client(protocol='grpc') as client:
    client.post(on='/', inputs=docs)

# Asynchronous 
async with Client(protocol='grpc', asyncio=True) as client:
    await client.post(on='/', inputs=docs)
```

This ensures that all connections are properly closed and resources are released when the client is no longer needed.

Sources: [jina/clients/base/__init__.py:65-69]()

## Error Handling and Retries

Clients implement retry logic to handle transient errors:

```python
# Configure retries
client = Client(protocol='grpc')
results = client.post(
    on='/',
    inputs=docs,
    max_attempts=3,          # Total attempts including first try
    initial_backoff=0.5,     # Initial backoff time in seconds
    max_backoff=2.0,         # Maximum backoff time
    backoff_multiplier=1.5   # How quickly backoff increases
)
```

Errors that can be retried include:
- Network connectivity issues
- Temporary server unavailability
- Deadline exceeded (timeout)

Sources: [jina/clients/base/grpc.py:70-182](). [jina/clients/base/helper.py:374-396]()

## Performance Considerations

When choosing a client type, consider these performance factors:

1. **gRPC**: Highest throughput and lowest latency due to binary protocol and persistent connections. Best for high-volume, performance-critical applications.

2. **HTTP**: Moderate performance with higher latency than gRPC but universal compatibility. Good for web applications and when ease of integration is important.

3. **WebSocket**: Good performance with persistent connections. Excellent for applications requiring real-time updates and bidirectional communication.

The `prefetch` parameter can significantly impact performance by controlling how many requests are processed concurrently:

```python
# Process up to 500 requests concurrently
client.post(on='/', inputs=docs, prefetch=500)
```

Sources: [jina/serve/stream/__init__.py:36-65]()

## Request and Response Handling

All clients use the same underlying data structure for requests and responses:

1. **Request**: A `DataRequest` object containing Documents and parameters
2. **Response**: Documents returned from the Flow with execution metadata

```mermaid
graph TD
    subgraph "Request Components"
        DR["DataRequest"]
        Doc["Document"]
        Header["Header (metadata)"]
        Data["Data (Documents)"]
        Params["Parameters (dict)"]
    end

    subgraph "Response Components"
        RR["Response"]
        RDocs["Result Documents"]
        RMetadata["Execution Metadata"]
        Routes["Routes (execution path)"]
    end

    DR --> Header
    DR --> Data
    DR --> Params
    Data --> Doc

    RR --> RDocs
    RR --> RMetadata
    RR --> Routes
```

Sources: [jina/types/request/data.py:17-32](). [jina/clients/request/__init__.py:41-81]()

## Selecting the Right Client Type

| Use Case | Recommended Client Type |
|----------|------------------------|
| Production backend services | gRPC |
| Web applications | HTTP |
| Real-time dashboards and UIs | WebSocket |
| Browser-based applications | HTTP or WebSocket |
| Maximum performance | gRPC |
| Universal compatibility | HTTP |
| Complex streaming | WebSocket or gRPC |
| Event-driven applications | WebSocket |

Sources: [jina/clients/__init__.py:86-126]()

## Summary

Jina provides three client types (gRPC, HTTP, and WebSocket) in both synchronous and asynchronous variants. All clients share a common interface, making it easy to switch between protocols as needed. The choice of client type depends on the specific requirements of your application, with gRPC offering the best performance, HTTP providing the widest compatibility, and WebSocket supporting real-time bidirectional communication.

---

# Page: Request Handling

# Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfiles/pip-perf.Dockerfile](Dockerfiles/pip-perf.Dockerfile)
- [Dockerfiles/pip.Dockerfile](Dockerfiles/pip.Dockerfile)
- [Dockerfiles/test-pip.Dockerfile](Dockerfiles/test-pip.Dockerfile)
- [jina/clients/base/__init__.py](jina/clients/base/__init__.py)
- [jina/clients/base/grpc.py](jina/clients/base/grpc.py)
- [jina/clients/base/helper.py](jina/clients/base/helper.py)
- [jina/clients/base/http.py](jina/clients/base/http.py)
- [jina/clients/base/websocket.py](jina/clients/base/websocket.py)
- [jina/clients/mixin.py](jina/clients/mixin.py)
- [jina/serve/executors/decorators.py](jina/serve/executors/decorators.py)
- [jina/serve/instrumentation/__init__.py](jina/serve/instrumentation/__init__.py)
- [jina/serve/runtimes/gateway/graph/topology_graph.py](jina/serve/runtimes/gateway/graph/topology_graph.py)
- [jina/serve/runtimes/gateway/grpc/__init__.py](jina/serve/runtimes/gateway/grpc/__init__.py)
- [jina/serve/runtimes/gateway/http/__init__.py](jina/serve/runtimes/gateway/http/__init__.py)
- [jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py](jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py)
- [jina/serve/runtimes/gateway/request_handling.py](jina/serve/runtimes/gateway/request_handling.py)
- [jina/serve/runtimes/gateway/websocket/__init__.py](jina/serve/runtimes/gateway/websocket/__init__.py)
- [jina/serve/runtimes/head/__init__.py](jina/serve/runtimes/head/__init__.py)
- [jina/serve/runtimes/worker/__init__.py](jina/serve/runtimes/worker/__init__.py)
- [jina/serve/runtimes/worker/batch_queue.py](jina/serve/runtimes/worker/batch_queue.py)
- [jina/serve/runtimes/worker/http_fastapi_app.py](jina/serve/runtimes/worker/http_fastapi_app.py)
- [jina/serve/runtimes/worker/request_handling.py](jina/serve/runtimes/worker/request_handling.py)
- [jina/serve/stream/__init__.py](jina/serve/stream/__init__.py)
- [jina/serve/stream/helper.py](jina/serve/stream/helper.py)
- [jina/types/request/data.py](jina/types/request/data.py)
- [tests/integration/clients_extra_kwargs/test_clients_post_extra_kwargs.py](tests/integration/clients_extra_kwargs/test_clients_post_extra_kwargs.py)
- [tests/integration/deployments/test_deployment.py](tests/integration/deployments/test_deployment.py)
- [tests/integration/docarray_v2/test_singleton.py](tests/integration/docarray_v2/test_singleton.py)
- [tests/integration/docarray_v2/test_streaming.py](tests/integration/docarray_v2/test_streaming.py)
- [tests/integration/docarray_v2/test_v2.py](tests/integration/docarray_v2/test_v2.py)
- [tests/integration/dynamic_batching/test_dynamic_batching.py](tests/integration/dynamic_batching/test_dynamic_batching.py)
- [tests/integration/external_deployment/test_external_deployment.py](tests/integration/external_deployment/test_external_deployment.py)
- [tests/integration/gateway_clients/test_clients_gateways.py](tests/integration/gateway_clients/test_clients_gateways.py)
- [tests/integration/gateway_clients/test_streaming.py](tests/integration/gateway_clients/test_streaming.py)
- [tests/integration/monitoring/test_executor.py](tests/integration/monitoring/test_executor.py)
- [tests/integration/network_failures/test_network_failures.py](tests/integration/network_failures/test_network_failures.py)
- [tests/integration/runtimes/test_runtimes.py](tests/integration/runtimes/test_runtimes.py)
- [tests/integration/streaming/test_streaming.py](tests/integration/streaming/test_streaming.py)
- [tests/integration/test_prefetch/__init__.py](tests/integration/test_prefetch/__init__.py)
- [tests/integration/test_prefetch/test_prefetch.py](tests/integration/test_prefetch/test_prefetch.py)
- [tests/unit/clients/test_helper.py](tests/unit/clients/test_helper.py)
- [tests/unit/orchestrate/deployments/test_deployments.py](tests/unit/orchestrate/deployments/test_deployments.py)
- [tests/unit/serve/dynamic_batching/test_batch_queue.py](tests/unit/serve/dynamic_batching/test_batch_queue.py)
- [tests/unit/serve/executors/test_executor.py](tests/unit/serve/executors/test_executor.py)
- [tests/unit/serve/runtimes/gateway/grpc/test_grpc_gateway_runtime.py](tests/unit/serve/runtimes/gateway/grpc/test_grpc_gateway_runtime.py)
- [tests/unit/serve/runtimes/gateway/http/test_app.py](tests/unit/serve/runtimes/gateway/http/test_app.py)
- [tests/unit/serve/runtimes/head/test_head_runtime.py](tests/unit/serve/runtimes/head/test_head_runtime.py)
- [tests/unit/serve/runtimes/worker/test_worker_runtime.py](tests/unit/serve/runtimes/worker/test_worker_runtime.py)
- [tests/unit/serve/stream/test_helper.py](tests/unit/serve/stream/test_helper.py)
- [tests/unit/serve/stream/test_stream.py](tests/unit/serve/stream/test_stream.py)

</details>



This document explains how requests flow through the Jina-serve system, from initial client submissions to executor processing and back. It covers the complete lifecycle of requests, including client-side handling, gateway routing, worker processing, and response handling. For information on client types, see [Client Interface](#3.1), and for streaming capabilities, see [Streaming](#3.3).

## Request Flow Overview

Request handling in Jina-serve involves multiple components working together to process documents through a distributed system. The following diagram illustrates the high-level flow of requests through the system:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant TopologyGraph
    participant Executor
    
    Client->>Gateway: Send request (gRPC/HTTP/WebSocket)
    Gateway->>TopologyGraph: Route request
    
    loop For each node in execution path
        TopologyGraph->>Executor: Forward request
        Executor-->>TopologyGraph: Return results
    end
    
    TopologyGraph-->>Gateway: Aggregate responses
    Gateway-->>Client: Return final response
```

Sources: [jina/serve/runtimes/gateway/request_handling.py:19-101](jina/serve/runtimes/gateway/request_handling.py:19-101), [jina/serve/stream/__init__.py:28-72](jina/serve/stream/__init__.py:28-72)

## Request Types and Structure

Jina-serve uses two primary request types:

1. **DataRequest**: The standard request type containing documents, parameters, and metadata
2. **SingleDocumentRequest**: Used specifically for streaming scenarios with a single document

The structure of a `DataRequest` includes:
- **Header**: Contains metadata such as request ID, endpoint, and status
- **Parameters**: Optional key-value pairs for controlling execution
- **Documents**: Contains the actual data to be processed, typically as a `DocumentArray` or `DocList` (in DocArray v2)

```mermaid
classDiagram
    class DataRequest {
        Header header
        Parameters parameters
        DocumentArray docs
        handle()
        stream_doc()
    }
    
    class SingleDocumentRequest {
        Header header
        Parameters parameters
        Document doc
    }
    
    DataRequest --|> Request
    SingleDocumentRequest --|> Request
```

Sources: [jina/types/request/data.py:17-207](jina/types/request/data.py:17-207)

## Client-Side Request Handling

Clients in Jina-serve generate and send requests using one of three protocols:

```mermaid
graph TD
    subgraph "Client Protocols"
        Client[Client] -- "HTTP" --> HTTPClient["HTTPBaseClient"]
        Client -- "gRPC" --> GRPCClient["GRPCBaseClient"]
        Client -- "WebSocket" --> WSClient["WebSocketBaseClient"]
    end
    
    subgraph "Request Processing"
        HTTPClient --> HTTPClientlet["HTTPClientlet"]
        GRPCClient --> StreamRPC["StreamRpc"]
        GRPCClient --> UnaryRPC["UnaryRpc"]
        WSClient --> WSClientlet["WebsocketClientlet"]
    end
    
    subgraph "Gateway Interface"
        HTTPClientlet -- "POST/GET" --> Gateway
        StreamRPC -- "stream_rpc_with_retry" --> Gateway
        UnaryRPC -- "send_requests" --> Gateway
        WSClientlet -- "send_message" --> Gateway
    end
```

The client creation process includes:
1. Establishing a connection to the gateway using the selected protocol
2. Creating requests from input data
3. Sending requests and receiving responses
4. Handling errors and retries

Sources: [jina/clients/base/http.py:24-117](jina/clients/base/http.py:24-117), [jina/clients/base/grpc.py:25-70](jina/clients/base/grpc.py:25-70), [jina/clients/base/websocket.py:23-75](jina/clients/base/websocket.py:23-75), [jina/clients/base/helper.py:46-191](jina/clients/base/helper.py:46-191)

## Gateway Request Handling

The gateway serves as the entry point for all requests and is responsible for:
1. Receiving requests from clients
2. Routing requests through the topology graph
3. Collecting responses from executors
4. Sending aggregated responses back to clients

```mermaid
graph TD
    subgraph "Gateway Components"
        GatewayHandler["GatewayRequestHandler"] --> GStreamer["GatewayStreamer"]
        GStreamer --> TopGraph["TopologyGraph"]
    end
    
    subgraph "Request Routing"
        TopGraph --> Node1["_ReqReplyNode (Executor1)"]
        TopGraph --> Node2["_ReqReplyNode (Executor2)"]
        TopGraph --> Node3["_ReqReplyNode (Executor3)"]
        
        Node1 --> Node2
        Node2 --> Node3
    end
    
    subgraph "Execution"
        Node1 --> ConnPool["GrpcConnectionPool"]
        Node2 --> ConnPool
        Node3 --> ConnPool
        
        ConnPool --> Executors["Worker Executors"]
    end
```

The `TopologyGraph` represents the execution flow defined by the user, with each node corresponding to a deployment that needs to process the request.

For each request, the gateway:
1. Determines the execution path in the topology graph
2. Forwards the request to each executor in the path
3. Handles conditions and filters based on document content
4. Aggregates results from all executors
5. Returns the final response to the client

Sources: [jina/serve/runtimes/gateway/request_handling.py:20-327](jina/serve/runtimes/gateway/request_handling.py:20-327), [jina/serve/runtimes/gateway/graph/topology_graph.py:32-110](jina/serve/runtimes/gateway/graph/topology_graph.py:32-110)

## Worker Request Handling

Within each worker, the `WorkerRequestHandler` processes requests and communicates with the executor:

```mermaid
graph TD
    WorkerRuntime["WorkerRuntime"] --> WorkerHandler["WorkerRequestHandler"]
    
    subgraph "Request Processing"
        WorkerHandler --> Handle["handle()"]
        WorkerHandler --> HandleGen["handle_generator()"]
        
        Handle --> CheckEndpoint["Check endpoint"]
        CheckEndpoint --> DynamicBatching{"Dynamic batching?"}
        
        DynamicBatching -- "Yes" --> BatchQueue["BatchQueue"]
        DynamicBatching -- "No" --> DirectExec["Direct execution"]
        
        BatchQueue --> CallExec1["Executor.__acall__()"]
        DirectExec --> CallExec2["Executor.__acall__()"]
        
        HandleGen --> SingleDoc["Process single document"]
        SingleDoc --> GenExec["Executor generator function"]
    end
    
    subgraph "Response Handling"
        CallExec1 --> SetResult1["Set results"]
        CallExec2 --> SetResult2["Set results"]
        GenExec --> YieldDoc["Yield documents"]
        
        SetResult1 --> MonitorDocs["Monitor processed docs"]
        SetResult2 --> MonitorDocs
        YieldDoc --> MonitorDocs
        
        MonitorDocs --> ReturnResp["Return response"]
    end
```

The request handler performs several key functions:
1. Validates that the requested endpoint exists in the executor
2. Applies parameter parsing and customization
3. Manages dynamic batching through the `BatchQueue` if configured
4. Calls the appropriate executor method with extracted documents
5. Processes the results and prepares the response

Sources: [jina/serve/runtimes/worker/request_handling.py:51-869](jina/serve/runtimes/worker/request_handling.py:51-869)

## Dynamic Batching

Dynamic batching is a performance optimization technique that groups multiple incoming requests together for more efficient processing. This is managed by the `BatchQueue`:

```mermaid
graph TD
    subgraph "BatchQueue Workflow"
        Push["push() request"] --> StartTimer["Start timer"]
        Push --> AddToBigDoc["Add to big_doc"]
        
        AddToBigDoc --> CheckSize{"Batch size\nreached?"}
        StartTimer --> SetTimeout["Set timeout"]
        
        CheckSize -- "Yes" --> TriggerFlush1["Trigger flush"]
        SetTimeout -- "Timeout expired" --> TriggerFlush2["Trigger flush"]
        
        TriggerFlush1 --> ProcessBatch["Process batch"]
        TriggerFlush2 --> ProcessBatch
        
        ProcessBatch --> CallExec["Call executor function"]
        CallExec --> AssignResults["Assign results to requests"]
        AssignResults --> ReturnResponses["Return responses"]
    end
```

Benefits of dynamic batching include:
- Improved throughput by reducing overhead
- Better resource utilization, especially for GPU-based processing
- Automatic handling of varying load conditions

Batching configuration is defined in the executor using the `dynamic_batching` decorator or via the `uses_dynamic_batching` parameter:

```python
@requests(on='/endpoint')
@dynamic_batching(preferred_batch_size=32, timeout=1000)
def my_endpoint(self, docs, **kwargs):
    # Process documents in batch
    pass
```

Sources: [jina/serve/runtimes/worker/batch_queue.py:17-202](jina/serve/runtimes/worker/batch_queue.py:17-202), [jina/serve/executors/decorators.py:219-344](jina/serve/executors/decorators.py:219-344), [tests/integration/dynamic_batching/test_dynamic_batching.py:35-54](tests/integration/dynamic_batching/test_dynamic_batching.py:35-54)

## Request Streaming

Jina-serve supports streaming of requests and responses for real-time processing, which is handled by the `RequestStreamer`:

```mermaid
graph TD
    subgraph "Streaming Process"
        ClientStream["Client.stream()"] --> ReqStreamer["RequestStreamer"]
        
        ReqStreamer --> IterateReqs["iterate_requests()"]
        ReqStreamer --> ReceiveResps["receive_responses()"]
        
        IterateReqs --> ReqHandler["request_handler()"]
        ReqHandler --> ProcReq["Process request"]
        
        ProcReq --> ResQueue["Result queue"]
        ResQueue --> ReceiveResps
        ReceiveResps --> ResHandler["result_handler()"]
        ResHandler --> ClientCallback["Client callback"]
    end
```

Streaming is particularly useful for:
- Real-time processing applications
- Processing large documents incrementally
- Working with infinite data streams

Sources: [jina/serve/stream/__init__.py:28-387](jina/serve/stream/__init__.py:28-387), [tests/integration/streaming/test_streaming.py:12-29](tests/integration/streaming/test_streaming.py:12-29)

## Protocol Support

Jina-serve supports three communication protocols, each with different request handling characteristics:

| Protocol | Best For | Request Format | Response Format | Key Features |
|----------|----------|----------------|-----------------|--------------|
| gRPC | High-performance, server-to-server | Protobuf | Protobuf | Bidirectional streaming, efficient binary encoding |
| HTTP | Web applications, REST APIs | JSON | JSON | Widespread compatibility, easy debugging |
| WebSocket | Real-time applications | Binary/JSON | Binary/JSON | Full-duplex communication, persistent connection |

### HTTP Request Handling

HTTP requests in Jina-serve are handled by a FastAPI application that converts between HTTP JSON requests and internal data structures:

```mermaid
graph LR
    subgraph "HTTP Request Flow"
        HTTPReq["HTTP Request"] --> FastAPI["FastAPI App"]
        FastAPI --> Endpoint["/{endpoint} route"]
        Endpoint --> Convert["Convert to DataRequest"]
        Convert --> GatewayHandler["GatewayRequestHandler"]
        GatewayHandler --> Process["Process request"]
        Process --> ConvertBack["Convert to JSON"]
        ConvertBack --> HTTPResp["HTTP Response"]
    end
```

Sources: [jina/serve/runtimes/worker/http_fastapi_app.py:18-114](jina/serve/runtimes/worker/http_fastapi_app.py:18-114), [jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py:17-75](jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py:17-75)

## Error Handling and Retries

Jina-serve includes sophisticated error handling and retry mechanisms across the request lifecycle:

- Clients support configurable retries with exponential backoff
- Connection errors trigger retry logic to handle network instability
- Streaming requests incorporate error propagation to the client
- Gateway transforms low-level errors into more meaningful messages

Sources: [jina/clients/base/helper.py:374-400](jina/clients/base/helper.py:374-400), [jina/clients/mixin.py:219-342](jina/clients/mixin.py:219-342)

## Monitoring and Instrumentation

Request handling includes built-in monitoring and instrumentation capabilities:

- Prometheus metrics for tracking request counts, latency, and error rates
- OpenTelemetry integration for distributed tracing
- Custom metrics for specific request handling stages

This provides insights into system performance and helps identify bottlenecks in the request handling pipeline.

Sources: [jina/serve/instrumentation/__init__.py:1-7](jina/serve/instrumentation/__init__.py:1-7), [jina/serve/runtimes/worker/request_handling.py:84-121](jina/serve/runtimes/worker/request_handling.py:84-121)

## Request Flow Through Real-World Example

Let's follow a request through a complete flow with multiple executors:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant Encoder as "EncoderExecutor"
    participant Indexer as "IndexerExecutor"
    participant Ranker as "RankerExecutor"
    
    Client->>Gateway: POST /search (documents)
    Gateway->>Encoder: Forward request
    Encoder->>Encoder: process_docs(docs)
    note over Encoder: Extract embeddings
    Encoder-->>Gateway: Return docs with embeddings
    
    Gateway->>Indexer: Forward docs with embeddings
    Indexer->>Indexer: search(docs)
    note over Indexer: Find similar documents
    Indexer-->>Gateway: Return docs with matches
    
    Gateway->>Ranker: Forward docs with matches
    Ranker->>Ranker: rank(docs)
    note over Ranker: Re-rank matches
    Ranker-->>Gateway: Return docs with ranked matches
    
    Gateway-->>Client: Return final results
```

This example shows how a search request flows through encoders, indexers, and rankers, with each executor adding value to the documents before the final response is returned to the client.

Sources: [tests/integration/docarray_v2/test_v2.py:450-533](tests/integration/docarray_v2/test_v2.py:450-533)

## Summary

Request handling in Jina-serve is a comprehensive system that manages the entire lifecycle of requests:

1. Clients generate and send requests to the gateway
2. The gateway routes requests through the topology graph
3. Worker runtimes process requests using executors
4. Dynamic batching optimizes throughput for high-volume scenarios
5. Streaming supports real-time processing
6. Responses flow back through the system to the client

This architecture provides flexibility, performance, and reliability across various deployment scenarios, from simple single-executor deployments to complex distributed systems.

---

# Page: Streaming

# Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfiles/pip-perf.Dockerfile](Dockerfiles/pip-perf.Dockerfile)
- [Dockerfiles/pip.Dockerfile](Dockerfiles/pip.Dockerfile)
- [Dockerfiles/test-pip.Dockerfile](Dockerfiles/test-pip.Dockerfile)
- [jina/clients/base/__init__.py](jina/clients/base/__init__.py)
- [jina/clients/base/grpc.py](jina/clients/base/grpc.py)
- [jina/clients/base/helper.py](jina/clients/base/helper.py)
- [jina/clients/base/http.py](jina/clients/base/http.py)
- [jina/clients/base/websocket.py](jina/clients/base/websocket.py)
- [jina/clients/mixin.py](jina/clients/mixin.py)
- [jina/serve/executors/decorators.py](jina/serve/executors/decorators.py)
- [jina/serve/runtimes/gateway/graph/topology_graph.py](jina/serve/runtimes/gateway/graph/topology_graph.py)
- [jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py](jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py)
- [jina/serve/runtimes/gateway/request_handling.py](jina/serve/runtimes/gateway/request_handling.py)
- [jina/serve/runtimes/worker/batch_queue.py](jina/serve/runtimes/worker/batch_queue.py)
- [jina/serve/runtimes/worker/http_fastapi_app.py](jina/serve/runtimes/worker/http_fastapi_app.py)
- [jina/serve/runtimes/worker/request_handling.py](jina/serve/runtimes/worker/request_handling.py)
- [jina/serve/stream/__init__.py](jina/serve/stream/__init__.py)
- [jina/serve/stream/helper.py](jina/serve/stream/helper.py)
- [jina/types/request/data.py](jina/types/request/data.py)
- [tests/integration/deployments/test_deployment.py](tests/integration/deployments/test_deployment.py)
- [tests/integration/docarray_v2/test_singleton.py](tests/integration/docarray_v2/test_singleton.py)
- [tests/integration/docarray_v2/test_streaming.py](tests/integration/docarray_v2/test_streaming.py)
- [tests/integration/docarray_v2/test_v2.py](tests/integration/docarray_v2/test_v2.py)
- [tests/integration/dynamic_batching/test_dynamic_batching.py](tests/integration/dynamic_batching/test_dynamic_batching.py)
- [tests/integration/network_failures/test_network_failures.py](tests/integration/network_failures/test_network_failures.py)
- [tests/integration/streaming/test_streaming.py](tests/integration/streaming/test_streaming.py)
- [tests/integration/test_prefetch/__init__.py](tests/integration/test_prefetch/__init__.py)
- [tests/integration/test_prefetch/test_prefetch.py](tests/integration/test_prefetch/test_prefetch.py)
- [tests/unit/clients/test_helper.py](tests/unit/clients/test_helper.py)
- [tests/unit/orchestrate/deployments/test_deployments.py](tests/unit/orchestrate/deployments/test_deployments.py)
- [tests/unit/serve/dynamic_batching/test_batch_queue.py](tests/unit/serve/dynamic_batching/test_batch_queue.py)
- [tests/unit/serve/executors/test_executor.py](tests/unit/serve/executors/test_executor.py)
- [tests/unit/serve/stream/test_helper.py](tests/unit/serve/stream/test_helper.py)
- [tests/unit/serve/stream/test_stream.py](tests/unit/serve/stream/test_stream.py)

</details>



Streaming in Jina-serve enables real-time, incremental data processing where responses are sent back to clients progressively as they're generated, rather than waiting for all results to be computed. This approach allows for more responsive applications, reduced memory footprint for large result sets, and real-time data processing pipelines.

For related topics on client communication, see [Request Handling](#3.2).

## Architecture Overview

```mermaid
graph TD
    Client["Client"] -->|"Request for streaming"| Gateway["Gateway"]
    Gateway["Gateway"] -->|"Forward request"| Executor["Executor with Generator Endpoint"]
    
    Executor["Executor"] -->|"Generate Documents incrementally"| Gateway["Gateway"]
    Gateway["Gateway"] -->|"Stream Documents back"| Client["Client"]
    
    subgraph "Client Protocols"
        Client["Client"]
        HTTPClient["HTTPBaseClient"]
        WSClient["WebSocketBaseClient"]
        GRPCClient["GRPCBaseClient"]
        
        Client--- HTTPClient
        Client--- WSClient
        Client--- GRPCClient
        
        HTTPClient -->|"_get_streaming_results"| SSE["Server-Sent Events"]
        WSClient -->|"send_streaming_message"| WSStream["WebSocket Stream"]
        GRPCClient -->|"stream_doc"| GRPCStream["gRPC Stream"]
    end
    
    subgraph "Gateway Components"
        Gateway["Gateway"]
        GatewayRequestHandler["GatewayRequestHandler"]
        TopologyGraph["TopologyGraph"]
        
        Gateway --- GatewayRequestHandler
        GatewayRequestHandler --- TopologyGraph
        TopologyGraph ---|"stream_single_doc"| SingleDocStream["SingleDocumentRequest"]
    end
    
    subgraph "Executor Processing"
        Executor["Executor"]
        WorkerRequestHandler["WorkerRequestHandler"]
        HandleGenerator["handle_generator"]
        
        Executor --- WorkerRequestHandler
        WorkerRequestHandler --- HandleGenerator
    end
```

Sources:
- [jina/clients/base/http.py:275-317]()
- [jina/serve/runtimes/gateway/request_handling.py:270-284]() 
- [jina/serve/runtimes/worker/request_handling.py:647-680]()
- [jina/serve/runtimes/gateway/graph/topology_graph.py:351-392]()

## Data Flow in Streaming Requests

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Gateway as "Gateway"
    participant TopologyGraph as "TopologyGraph"
    participant Executor as "Executor"

    Client->>Gateway: POST /endpoint (Document)
    Gateway->>TopologyGraph: stream_doc request
    TopologyGraph->>Executor: Call generator endpoint
    
    Note over Executor: Start generating results

    loop For each generated document
        Executor-->>TopologyGraph: Yield Document
        TopologyGraph-->>Gateway: Forward Document
        Gateway-->>Client: Stream Document
        Note over Client: Process Document immediately
    end
```

Sources:
- [jina/serve/stream/__init__.py:116-159]()
- [jina/serve/runtimes/gateway/request_handling.py:270-284]()
- [jina/serve/runtimes/worker/request_handling.py:647-680]()

## Implementing Streaming Endpoints

To create a streaming endpoint in an Executor, you implement an asynchronous method decorated with `@requests` that yields Documents:

```python
class MyExecutor(Executor):
    @requests(on='/hello')
    async def task(self, doc: Document, **kwargs):
        for i in range(100):
            yield Document(text=f'{doc.text} {i}')
```

The `@requests` decorator automatically detects if a function is a generator (returns values using `yield`) and handles it appropriately for streaming. In this example, each yielded Document will be streamed back to the client as soon as it's produced.

When implementing streaming endpoints, you can use different return type annotations:

```python
# Simple async generator
async def task1(self, doc: InputDocument, **kwargs):
    yield OutputDocument(text='hello world')

# With explicit return type
async def task2(self, doc: InputDocument, **kwargs) -> Generator[OutputDocument, None, None]:
    yield OutputDocument(text='hello world')
    
# Using AsyncGenerator
async def task3(self, doc: InputDocument, **kwargs) -> AsyncGenerator[OutputDocument, None]:
    yield OutputDocument(text='hello world')
```

Sources:
- [jina/serve/executors/decorators.py:219-268]()
- [tests/integration/docarray_v2/test_streaming.py:25-32]()
- [tests/integration/docarray_v2/test_streaming.py:31-49]()

## Protocol-Specific Implementations

### HTTP Streaming

HTTP streaming in Jina uses Server-Sent Events (SSE) to push data from the server to the client continuously:

```mermaid
graph TD
    Client["Client"] -->|"POST with stream=True"| HTTPBaseClient["HTTPBaseClient"]
    HTTPBaseClient -->|"_get_streaming_results"| SSE["Server-Sent Events"]
    SSE -->|"EventSourceResponse"| GatewayStreamer["GatewayStreamer"]
    GatewayStreamer -->|"yield documents"| Client
```

The implementation uses:
- `_get_streaming_results` method in `HTTPBaseClient` to handle stream responses
- EventSourceResponse to format the response as SSE events
- For each yielded document, an `update` event is sent back to the client

Sources:
- [jina/clients/base/http.py:275-317]()
- [jina/serve/runtimes/gateway/http_fastapi_app_docarrayv2.py:124-193]()
- [jina/clients/base/helper.py:197-219]()

### WebSocket Streaming

WebSocket provides a bidirectional communication channel for streaming:

```mermaid
graph TD
    Client["Client"] -->|"POST with stream=True"| WSBaseClient["WebSocketBaseClient"]
    WSBaseClient -->|"WebsocketClientlet"| WSConnection["WebSocket Connection"]
    WSConnection -->|"Stream bytes"| GatewayStreamer["GatewayStreamer"]
    GatewayStreamer -->|"yield documents"| Client
```

Sources:
- [jina/clients/base/websocket.py:140-172]()
- [jina/clients/base/helper.py:246-374]()

### gRPC Streaming

gRPC uses its native streaming capabilities:

```mermaid
graph TD
    Client["Client"] -->|"POST with stream=True"| GRPCBaseClient["GRPCBaseClient"]
    GRPCBaseClient -->|"stream_doc"| gRPCStream["gRPC Stream"]
    gRPCStream -->|"SingleDocumentRequest"| GatewayStreamer["GatewayStreamer"]
    GatewayStreamer -->|"yield documents"| Client
```

Sources:
- [jina/clients/base/grpc.py:382-407]()
- [jina/serve/runtimes/gateway/request_handling.py:270-284]()

## Client-Side Usage

To consume a streaming endpoint, you use the client's `post` method with `stream=True` and then iterate over the results:

```python
# Asynchronous approach
async for doc in client.post(on='/hello', inputs=Document(text='hello'), stream=True):
    print(doc.text)
```

For DocArray v2 users, you need to specify the return type:

```python
# With return_type specified for DocArray v2
async for doc in client.post(
    on='/hello', 
    inputs=MyDocument(text='hello', number=42),
    stream=True,
    return_type=OutputDocument  # Specify the expected document type
):
    print(doc.text)
```

Sources:
- [jina/clients/mixin.py:458-544]()
- [tests/integration/docarray_v2/test_streaming.py:54-110]()
- [tests/integration/streaming/test_streaming.py:12-38]()

## Internal Processing Flow

When a streaming request is processed, Jina follows these steps:

1. Client sends request with `stream=True` parameter
2. Gateway processes request and identifies it as a streaming request
3. Executor's `handle_generator` method is called for generator endpoints
4. Each yielded document is processed and streamed back through the gateway
5. Client receives and processes documents as they arrive

A key component is the `WorkerRequestHandler.handle_generator` method which handles executor generator endpoints:

```mermaid
graph TD
    Request["SingleDocumentRequest"] --> HandleGenerator["WorkerRequestHandler.handle_generator"]
    HandleGenerator --> ValidateEndpoint["Validate endpoint exists"]
    ValidateEndpoint --> SetupRequest["Setup request and params"]
    SetupRequest --> CheckBatching["Check if batching enabled (not supported)"]
    CheckBatching --> ExtractDoc["Extract document from request"]
    ExtractDoc --> CallGenerator["Call executor async generator"]
    CallGenerator --> YieldResults["Yield results back to gateway"]
    YieldResults --> Client["Client"]
```

Sources:
- [jina/serve/runtimes/worker/request_handling.py:647-680]()
- [jina/serve/stream/__init__.py:116-159]()
- [jina/serve/runtimes/gateway/graph/topology_graph.py:351-392]()

## Error Handling and Limitations

Streaming in Jina has several important considerations:

1. **Error handling**: Errors are handled differently based on protocol:
   - gRPC: Errors are propagated through the gRPC context with proper status codes
   - HTTP/WebSocket: Errors are raised and need to be handled in the client

2. **Dynamic batching incompatibility**: 
   - Dynamic batching is not supported for generator endpoints
   - If an endpoint is configured with dynamic batching and is a generator, a warning is issued and batching is ignored

3. **Potential memory concerns**:
   - Streaming is designed for generators that yield documents one at a time
   - When yielding a large number of documents, memory must be managed carefully
   - Client must process streamed documents efficiently to avoid memory buildup

Sources:
- [jina/serve/runtimes/worker/request_handling.py:667-671]()
- [jina/serve/stream/__init__.py:130-158]()
- [jina/serve/runtimes/worker/batch_queue.py:17-127]()

## Practical Examples

### Basic Streaming Executor

```python
from jina import Executor, requests
from docarray import Document

class StreamingExecutor(Executor):
    @requests(on='/stream')
    async def stream(self, doc, **kwargs):
        # Process incoming document
        base_text = doc.text
        
        # Generate results incrementally
        for i in range(10):
            # Create a new document for each result
            result_doc = Document(text=f'{base_text} - result {i}')
            
            # Do some processing that might take time
            await asyncio.sleep(0.1)  # Simulate work
            
            # Yield the result - it will be sent to the client immediately
            yield result_doc
```

### DocArray v2 Streaming Example

```python
from jina import Executor, requests
from docarray import BaseDoc, DocList
from typing import AsyncGenerator

class InputDoc(BaseDoc):
    text: str
    query_id: int

class OutputDoc(BaseDoc):
    result: str

class StreamingExecutor(Executor):
    @requests(on='/stream')
    async def stream(self, doc: InputDoc, **kwargs) -> AsyncGenerator[OutputDoc, None]:
        # Process each request and stream results
        for i in range(10):
            # Create a result document
            await asyncio.sleep(0.1)  # Simulate work
            yield OutputDoc(result=f'Result {i} for query {doc.query_id}: {doc.text}')
```

Sources:
- [tests/integration/docarray_v2/test_streaming.py:12-49]()
- [tests/integration/streaming/test_streaming.py:12-19]()

## Summary

Streaming in Jina enables real-time, incremental data processing that provides immediate feedback to users while processing continues in the background. By implementing generator endpoints in executors and using clients with streaming enabled, developers can build responsive applications that efficiently process data in a progressive manner.

The streaming architecture leverages protocol-specific implementations for HTTP, WebSocket, and gRPC to provide a seamless experience across different communication channels. While streaming offers significant benefits for real-time applications, it's important to be aware of its limitations, particularly the incompatibility with dynamic batching and the need for careful error handling across different protocols.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfiles/pip-perf.Dockerfile](Dockerfiles/pip-perf.Dockerfile)
- [Dockerfiles/pip.Dockerfile](Dockerfiles/pip.Dockerfile)
- [Dockerfiles/test-pip.Dockerfile](Dockerfiles/test-pip.Dockerfile)
- [docs/_versions.json](docs/_versions.json)
- [docs/correct_some_requirements.sh](docs/correct_some_requirements.sh)
- [docs/pin_requirements.py](docs/pin_requirements.py)
- [docs/proto/docs.md](docs/proto/docs.md)
- [extra-requirements.txt](extra-requirements.txt)
- [fastentrypoints.py](fastentrypoints.py)
- [jina/__init__.py](jina/__init__.py)
- [jina/excepts.py](jina/excepts.py)
- [jina/proto/jina_pb2.py](jina/proto/jina_pb2.py)
- [jina/proto/jina_pb2_grpc.py](jina/proto/jina_pb2_grpc.py)
- [jina/resources/extra-requirements.txt](jina/resources/extra-requirements.txt)
- [jina/serve/executors/decorators.py](jina/serve/executors/decorators.py)
- [jina/serve/runtimes/worker/batch_queue.py](jina/serve/runtimes/worker/batch_queue.py)
- [jina/serve/runtimes/worker/request_handling.py](jina/serve/runtimes/worker/request_handling.py)
- [tests/integration/deployments/test_deployment.py](tests/integration/deployments/test_deployment.py)
- [tests/integration/docarray_v2/test_v2.py](tests/integration/docarray_v2/test_v2.py)
- [tests/integration/dynamic_batching/test_dynamic_batching.py](tests/integration/dynamic_batching/test_dynamic_batching.py)
- [tests/integration/monitoring/test_manual_flow.py](tests/integration/monitoring/test_manual_flow.py)
- [tests/integration/monitoring/test_monitoring.py](tests/integration/monitoring/test_monitoring.py)
- [tests/integration/network_failures/test_network_failures.py](tests/integration/network_failures/test_network_failures.py)
- [tests/unit/orchestrate/deployments/test_deployments.py](tests/unit/orchestrate/deployments/test_deployments.py)
- [tests/unit/serve/dynamic_batching/test_batch_queue.py](tests/unit/serve/dynamic_batching/test_batch_queue.py)
- [tests/unit/serve/executors/test_executor.py](tests/unit/serve/executors/test_executor.py)

</details>



This document provides an in-depth overview of Jina-serve's advanced capabilities that enable sophisticated use cases beyond basic document processing. These features optimize performance, enhance reliability, and provide monitoring and observability for production deployments.

For basic concepts and core components information, please refer to [Core Components](#2).

## Dynamic Batching

Dynamic batching improves throughput and resource utilization by intelligently grouping individual requests into batches for more efficient processing. Rather than processing each request as it arrives, the system can accumulate requests until reaching an optimal batch size or timeout period.

```mermaid
flowchart TD
    subgraph "Dynamic Batching Process"
        Request1["Client Request 1"] --> BatchQueue
        Request2["Client Request 2"] --> BatchQueue
        Request3["Client Request 3"] --> BatchQueue
        
        subgraph "BatchQueue"
            PrefBatchSize["Preferred Batch Size"]
            Timeout["Timeout"]
            CustomMetric["Custom Metrics (Optional)"]
        end
        
        BatchQueue -->|"batch ready"| Executor["Executor.endpoint()"]
        BatchQueue -->|"timeout triggered"| Executor
        
        Executor --> ResponseAllocation["Response Allocation"]
        ResponseAllocation --> Response1["Response 1"]
        ResponseAllocation --> Response2["Response 2"]
        ResponseAllocation --> Response3["Response 3"]
    end
```

Sources: [jina/serve/runtimes/worker/batch_queue.py](jina/serve/runtimes/worker/batch_queue.py), [jina/serve/executors/decorators.py:219-537](jina/serve/executors/decorators.py:219-537)

### Using Dynamic Batching

Dynamic batching can be enabled in two ways: by applying a decorator to individual endpoint methods, or by configuring it at the Flow or Deployment level.

#### Method 1: Using the Decorator

```python
from jina import Executor, requests, dynamic_batching

class MyExecutor(Executor):
    @requests(on='/search')
    @dynamic_batching(preferred_batch_size=4, timeout=1000)
    async def search(self, docs, **kwargs):
        # Process docs as a batch
        # This method will receive batches of ~4 documents or
        # will trigger after 1000ms, whichever comes first
        return docs
```

#### Method 2: Using Configuration

```python
from jina import Flow, Executor, requests

class MyExecutor(Executor):
    @requests(on='/search')
    async def search(self, docs, **kwargs):
        # Process docs
        return docs

# Configure dynamic batching at the Flow level
flow = Flow().add(
    uses=MyExecutor,
    uses_dynamic_batching={
        '/search': {
            'preferred_batch_size': 4,
            'timeout': 1000,
            'use_dynamic_batching': True  # can be set to False to disable
        }
    }
)
```

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `preferred_batch_size` | Target number of documents to batch before processing | Required |
| `timeout` | Maximum time to wait for batch completion (in milliseconds) | Required |
| `use_dynamic_batching` | Enable/disable batching for the endpoint | True |
| `custom_metric` | Function to determine batch weight based on docs | None |

### Custom Metrics for Batching

For more control over batch composition, you can provide a custom metric function that determines batch size based on document properties rather than just document count:

```python
def document_complexity(doc):
    # Return a numeric value representing the processing complexity
    return len(doc.text) / 100 if hasattr(doc, 'text') else 1

flow = Flow().add(
    uses=MyExecutor,
    uses_dynamic_batching={
        '/search': {
            'preferred_batch_size': 100,  # Now refers to total complexity
            'timeout': 1000,
            'custom_metric': document_complexity
        }
    }
)
```

Sources: [tests/integration/dynamic_batching/test_dynamic_batching.py](tests/integration/dynamic_batching/test_dynamic_batching.py), [tests/unit/serve/dynamic_batching/test_batch_queue.py](tests/unit/serve/dynamic_batching/test_batch_queue.py)

## Monitoring & Instrumentation

Jina-serve provides comprehensive monitoring capabilities through integration with OpenTelemetry and Prometheus, enabling observability of system performance, resource utilization, and request handling metrics.

```mermaid
flowchart TD
    subgraph "Monitoring Architecture"
        Client --> Gateway
        Gateway --> Deployment1["Deployment 1"]
        Gateway --> Deployment2["Deployment 2"]
        
        subgraph "Metrics Collection"
            Deployment1 --> |"expose metrics"| PrometheusExporter1["Prometheus Exporter (:port_monitoring)"]
            Deployment2 --> |"expose metrics"| PrometheusExporter2["Prometheus Exporter (:port_monitoring)"]
            Gateway --> |"expose metrics"| GatewayExporter["Gateway Exporter (:port_monitoring)"]
        end
        
        PrometheusExporter1 --> |"scrape"| PrometheusServer["Prometheus Server"]
        PrometheusExporter2 --> |"scrape"| PrometheusServer
        GatewayExporter --> |"scrape"| PrometheusServer
        
        PrometheusServer --> Grafana["Visualization (e.g., Grafana)"]
    end
```

Sources: [jina/serve/runtimes/worker/request_handling.py:82-138](jina/serve/runtimes/worker/request_handling.py:82-138), [tests/integration/monitoring/test_monitoring.py](tests/integration/monitoring/test_monitoring.py)

### Enabling Monitoring

Monitoring can be enabled at the Flow level or for individual Deployments:

```python
from jina import Flow

# Enable monitoring for the entire Flow
flow = Flow(monitoring=True, port_monitoring=8000)

# Enable monitoring for a specific Deployment
flow = Flow().add(
    uses=MyExecutor,
    monitoring=True,
    port_monitoring=8001
)
```

### Available Metrics

Jina-serve exposes several categories of metrics:

#### Request Processing Metrics

| Metric | Description |
|--------|-------------|
| `jina_receiving_request_seconds` | Time spent processing requests |
| `jina_failed_requests_total` | Number of failed requests |
| `jina_successful_requests_total` | Number of successful requests |

#### Document Processing Metrics

| Metric | Description |
|--------|-------------|
| `jina_document_processed` | Number of documents processed by executor |

#### Network Transfer Metrics

| Metric | Description |
|--------|-------------|
| `jina_received_request_bytes` | Size of received requests in bytes |
| `jina_sent_response_bytes` | Size of responses sent in bytes |

### Custom Metrics With the Monitor Decorator

You can add custom metrics to your Executor methods using the `@monitor` decorator:

```python
from jina import Executor, requests, monitor

class MyExecutor(Executor):
    @requests(on='/search')
    @monitor(name='search_latency', documentation='Search endpoint latency')
    def search(self, docs, **kwargs):
        # Method execution will be timed and recorded
        return docs
```

Sources: [jina/__init__.py:144-160](jina/__init__.py:144-160), [tests/integration/monitoring/test_manual_flow.py](tests/integration/monitoring/test_manual_flow.py)

## Indexers

Indexers in Jina-serve provide efficient storage and retrieval mechanisms for documents. They serve as the persistence layer in search systems, storing document vectors and metadata for fast retrieval.

```mermaid
flowchart TD
    subgraph "Indexer Architecture"
        Client --> |"search query"| Flow
        Flow --> Indexer["IndexerExecutor"]
        
        subgraph "Indexer Components"
            Storage["Storage Backend"]
            VectorIndex["Vector Index"]
            KVIndex["Key-Value Store"]
        end
        
        Indexer --> VectorIndex
        Indexer --> KVIndex
        VectorIndex --> Storage
        KVIndex --> Storage
        
        Storage --> |"retrieve"| Results["Search Results"]
        Results --> |"response"| Client
    end
```

### Common Indexer Types

Jina-serve supports various indexer types to meet different needs:

#### Vector Indexers

Optimize for similarity search operations on vector embeddings:

- **Approximate Nearest Neighbor (ANN) Indexers**: Use algorithms like HNSW, ANNOY, or FAISS for fast approximate similarity search
- **Exact Nearest Neighbor Indexers**: Provide precise but potentially slower matching

#### Key-Value Indexers

Store and retrieve documents by ID:

- **Simple Map-based Indexers**: In-memory storage for development
- **Persistent Storage Indexers**: LevelDB, SQLite, and other database backends for production

### Building a Simple Indexer

```python
from jina import Executor, requests, DocumentArray

class SimpleIndexer(Executor):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._index = DocumentArray()  # In-memory storage
        
    @requests(on='/index')
    def index(self, docs, **kwargs):
        self._index.extend(docs)  # Store documents
        
    @requests(on='/search')
    def search(self, docs, **kwargs):
        for doc in docs:
            doc.matches = self._index.find(doc.embedding, limit=10)
        return docs
```

## Sharding & Replication

Sharding and replication are advanced deployment strategies that improve scalability, throughput, and fault tolerance.

```mermaid
flowchart TD
    subgraph "Sharding & Replication Architecture"
        Client --> Gateway
        
        Gateway --> HeadReplicas["Head Runtime"]
        
        subgraph "Shards"
            HeadReplicas --> |"shard routing"| Shard1["Shard 1"]
            HeadReplicas --> |"shard routing"| Shard2["Shard 2"]
            
            subgraph "Shard 1 Replicas"
                Shard1 --> Replica1_1["Replica 1.1"]
                Shard1 --> Replica1_2["Replica 1.2"]
            end
            
            subgraph "Shard 2 Replicas"
                Shard2 --> Replica2_1["Replica 2.1"]
                Shard2 --> Replica2_2["Replica 2.2"]
            end
        end
        
        HeadReplicas --> |"results aggregation"| Gateway
        Gateway --> Client
    end
```

Sources: [tests/integration/docarray_v2/test_v2.py:26-166](tests/integration/docarray_v2/test_v2.py:26-166)

### Sharding

Sharding distributes data across multiple workers, where each shard handles a subset of the total data. This is useful for:

- Handling datasets too large to fit in a single machine's memory
- Distributing compute-intensive tasks across multiple instances
- Improving query throughput for large datasets

```python
from jina import Flow, Executor, requests

class MyIndexer(Executor):
    @requests(on='/index')
    def index(self, docs, **kwargs):
        # Each shard will process a subset of docs
        pass
        
    @requests(on='/search')
    def search(self, docs, **kwargs):
        # Each shard will search through its own subset of data
        pass

# Create a Flow with 3 shards of the indexer
flow = Flow().add(
    uses=MyIndexer,
    shards=3,
    polling=PollingType.ANY,  # or PollingType.ALL based on requirements
    reduce=True  # combine results from all shards
)
```

### Replication

Replication creates multiple identical copies of a deployment, improving:

- Fault tolerance: If one replica fails, others continue to serve requests
- Throughput: Multiple replicas can process requests in parallel
- Load balancing: Requests are distributed among replicas

```python
from jina import Flow, Executor, requests

class MyProcessor(Executor):
    @requests
    def process(self, docs, **kwargs):
        # Process documents
        pass

# Create a Flow with 3 replicas of the processor
flow = Flow().add(
    uses=MyProcessor,
    replicas=3
)
```

### Combined Sharding and Replication

For maximum scalability and reliability, you can combine sharding and replication:

```python
from jina import Flow, Executor, requests

# Create a Flow with 2 shards and 3 replicas per shard (6 instances total)
flow = Flow().add(
    uses=MyExecutor,
    shards=2,
    replicas=3
)
```

Sources: [tests/unit/orchestrate/deployments/test_deployments.py](tests/unit/orchestrate/deployments/test_deployments.py), [tests/integration/deployments/test_deployment.py](tests/integration/deployments/test_deployment.py)

## Write Methods for Stateful Deployments

Jina provides support for stateful deployments through the `@write` decorator, which ensures consistent state across replicas using the RAFT consensus algorithm.

```mermaid
flowchart TD
    subgraph "Stateful Deployment with RAFT"
        Client --> Gateway
        Gateway --> |"write operation"| Leader["Leader Replica"]
        Gateway --> |"read operation"| AnyReplica["Any Replica"]
        
        Leader --> |"replicate logs"| Follower1["Follower Replica 1"]
        Leader --> |"replicate logs"| Follower2["Follower Replica 2"]
        
        subgraph "State Machine"
            Leader --> StateMachine1["State Copy 1"]
            Follower1 --> StateMachine2["State Copy 2"]
            Follower2 --> StateMachine3["State Copy 3"]
        end
    end
```

Sources: [jina/serve/executors/decorators.py:94-216](jina/serve/executors/decorators.py:94-216)

### Using the Write Decorator

The `@write` decorator marks methods that modify the Executor's state and ensures these modifications are replicated consistently across all instances:

```python
from jina import Executor, requests
from jina.serve.executors.decorators import write

class StatefulExecutor(Executor):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._index = {}
    
    @requests(on='/index')
    @write  # This method changes state and will use RAFT consensus
    def index(self, docs, **kwargs):
        # Update internal state
        for doc in docs:
            self._index[doc.id] = doc
        return docs
    
    @requests(on='/search')  # No @write needed for read-only operations
    def search(self, docs, **kwargs):
        # Read from state without modification
        for doc in docs:
            if doc.id in self._index:
                doc.matches.append(self._index[doc.id])
        return docs
```

### Deploying Stateful Executors

To deploy a stateful Executor with RAFT consensus:

```python
from jina import Deployment

deployment = Deployment(
    uses=StatefulExecutor,
    replicas=3,
    stateful=True,  # Enable stateful mode with RAFT
    workspace='./raft_data',  # Storage for RAFT logs
    peer_ports=[12345, 12346, 12347]  # Ports for RAFT consensus
)
```

When `stateful=True`:
1. One replica becomes the leader through election
2. Write operations go to the leader first
3. Changes are replicated to followers via RAFT
4. Read operations can go to any replica

This ensures consistent state across all replicas, even in the face of network partitions or replica failures.

## Network Resilience

Jina-serve provides several features to enhance network resilience and handle failures gracefully.

```mermaid
flowchart TD
    subgraph "Network Resilience Features"
        Client --> |"request"| Gateway
        
        Gateway --> |"connection retries"| Exec1["Executor 1"]
        Gateway --> |"connection retries"| Exec2["Executor 2"]
        
        Exec1 --> |"timeout"| X["❌ Failure"]
        X --> |"retry"| Exec1
        X --> |"error handling"| Gateway
        
        subgraph "Circuit Breaker"
            FailCount["Failure Counter"]
            OpenState["Open Circuit (Fail Fast)"]
            HalfOpenState["Half-Open (Test Connection)"]
            ClosedState["Closed Circuit (Normal)"]
        end
        
        FailCount --> |"threshold reached"| OpenState
        OpenState --> |"after timeout"| HalfOpenState
        HalfOpenState --> |"successful"| ClosedState
        HalfOpenState --> |"failed"| OpenState
    end
```

Sources: [tests/integration/network_failures/test_network_failures.py](tests/integration/network_failures/test_network_failures.py), [jina/excepts.py](jina/excepts.py)

### Retry Mechanisms

Jina-serve includes built-in retry capabilities for handling transient failures:

```python
from jina import Flow

# Configure retries at the Flow level
flow = Flow(retries=3)  # Retry failed requests up to 3 times

# Or at the Deployment level
flow = Flow().add(
    uses=MyExecutor,
    retries=3
)
```

### Error Handling

Properly handle errors in Executors to prevent service disruptions:

```python
from jina import Executor, requests
from jina.excepts import ExecutorError

class RobustExecutor(Executor):
    @requests
    def process(self, docs, **kwargs):
        try:
            # Process documents
            pass
        except Exception as e:
            self.logger.error(f"Error processing documents: {e}")
            # Optionally, mark documents with error info
            for doc in docs:
                doc.tags['error'] = str(e)
            # You can still return partial results
            return docs
```

Clients can also handle errors gracefully:

```python
from jina import Client
from jina.excepts import ExecutorError

client = Client()
try:
    response = client.post('/search', inputs=docs)
except ExecutorError as e:
    print(f"Executor error: {e.name}, {e.args}, executor: {e.executor}")
    # Implement fallback strategy
```

## Conclusion

The advanced features in Jina-serve provide powerful tools for building robust, scalable, and observable systems. By utilizing dynamic batching, monitoring, indexing capabilities, and distributed architectures, you can create production-ready solutions that efficiently handle large-scale document processing workloads.

For deployment options and orchestration information, see [Deployment & Orchestration](#5).

---

# Page: Dynamic Batching

# Dynamic Batching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfiles/pip-perf.Dockerfile](Dockerfiles/pip-perf.Dockerfile)
- [Dockerfiles/pip.Dockerfile](Dockerfiles/pip.Dockerfile)
- [Dockerfiles/test-pip.Dockerfile](Dockerfiles/test-pip.Dockerfile)
- [jina/serve/executors/decorators.py](jina/serve/executors/decorators.py)
- [jina/serve/runtimes/worker/batch_queue.py](jina/serve/runtimes/worker/batch_queue.py)
- [jina/serve/runtimes/worker/request_handling.py](jina/serve/runtimes/worker/request_handling.py)
- [tests/integration/deployments/test_deployment.py](tests/integration/deployments/test_deployment.py)
- [tests/integration/docarray_v2/test_v2.py](tests/integration/docarray_v2/test_v2.py)
- [tests/integration/dynamic_batching/test_dynamic_batching.py](tests/integration/dynamic_batching/test_dynamic_batching.py)
- [tests/integration/network_failures/test_network_failures.py](tests/integration/network_failures/test_network_failures.py)
- [tests/unit/orchestrate/deployments/test_deployments.py](tests/unit/orchestrate/deployments/test_deployments.py)
- [tests/unit/serve/dynamic_batching/test_batch_queue.py](tests/unit/serve/dynamic_batching/test_batch_queue.py)
- [tests/unit/serve/executors/test_executor.py](tests/unit/serve/executors/test_executor.py)

</details>



Dynamic batching is a feature in Jina that optimizes processing by collecting documents from multiple requests in a queue and processing them in batches. This improves throughput and resource utilization at the expense of slightly increased latency.

This page covers the dynamic batching system in Jina and how to use it effectively. For information about general request handling, see [Request Handling](#3.2).

## What is Dynamic Batching?

In normal operation, each request to an Executor is processed individually as it arrives. With dynamic batching, incoming requests are held in a queue until enough have accumulated or a timeout occurs, then processed together as a batch.

This approach is particularly beneficial for operations that:
- Benefit from parallel processing (like GPU operations)
- Have significant per-call overhead
- Process similar types of data

### Diagram: Dynamic Batching Concept

```mermaid
graph TD
    subgraph "Without Batching"
        Req1["Request 1"] --> Exec1["Executor Process"]
        Req2["Request 2"] --> Exec2["Executor Process"]
        Req3["Request 3"] --> Exec3["Executor Process"]
    end
    
    subgraph "With Dynamic Batching"
        BReq1["Request 1"] --> Queue["BatchQueue"]
        BReq2["Request 2"] --> Queue
        BReq3["Request 3"] --> Queue
        Queue --> |"Batch triggered by size/timeout"| BatchExec["Single Executor Process"]
        BatchExec --> |"Results mapped back"| BRes1["Response 1"]
        BatchExec --> |"Results mapped back"| BRes2["Response 2"]
        BatchExec --> |"Results mapped back"| BRes3["Response 3"]
    end
```

Sources:
- [jina/serve/runtimes/worker/batch_queue.py:17-39](jina/serve/runtimes/worker/batch_queue.py:17-39)
- [jina/serve/executors/decorators.py:405-444](jina/serve/executors/decorators.py:405-444)

## Core Components

Dynamic batching is implemented through several key components in the Jina codebase:

1. **BatchQueue**: A class that collects documents from requests and triggers batch processing
2. **dynamic_batching decorator**: Marks Executor methods for batching with specific configuration
3. **WorkerRequestHandler**: Manages batch queues for different endpoints during execution

### Diagram: Dynamic Batching Architecture

```mermaid
graph TD
    Client["Client"] -->|"Send request"| Gateway["Gateway"]
    Gateway -->|"Route request"| Deployment["Deployment"]
    Deployment -->|"Forward to"| Worker["WorkerRuntime"]
    
    subgraph "Worker Request Handling"
        WorkerRequestHandler["WorkerRequestHandler"] -->|"Check endpoint"| EndpointCheck{"Batching enabled?"}
        EndpointCheck -->|"Yes"| GetBatchQueue["Get/Create BatchQueue"]
        EndpointCheck -->|"No"| DirectExecution["Direct execution"]
        
        GetBatchQueue -->|"Push request"| BatchQueue["BatchQueue"]
        BatchQueue -->|"When triggered"| ExecutorCall["_executor.__acall__()"]
        ExecutorCall -->|"Process batch"| Results["Results"]
        Results -->|"Map back to requests"| Responses["Individual Responses"]
        
        DirectExecution -->|"Process"| DirectResults["Direct Results"]
    end
    
    Responses -->|"Return"| Client
    DirectResults -->|"Return"| Client
```

Sources:
- [jina/serve/runtimes/worker/request_handling.py:51-181](jina/serve/runtimes/worker/request_handling.py:51-181)
- [jina/serve/runtimes/worker/batch_queue.py:17-39](jina/serve/runtimes/worker/batch_queue.py:17-39)

## Enabling Dynamic Batching

There are two ways to enable dynamic batching in Jina:

### Method 1: Using the `@dynamic_batching` decorator

```python
from jina import Executor, requests, dynamic_batching

class MyExecutor(Executor):
    @requests(on='/index')
    @dynamic_batching(preferred_batch_size=16, timeout=1000)
    def index(self, docs, **kwargs):
        # Process batch of docs
        return docs
```

### Method 2: Using `uses_dynamic_batching` parameter

```python
from jina import Flow, Executor, requests

class MyExecutor(Executor):
    @requests(on='/index')
    def index(self, docs, **kwargs):
        # Process docs
        return docs

flow = Flow().add(
    uses=MyExecutor,
    uses_dynamic_batching={
        '/index': {
            'preferred_batch_size': 16, 
            'timeout': 1000
        }
    }
)
```

Sources:
- [jina/serve/executors/decorators.py:405-444](jina/serve/executors/decorators.py:405-444)
- [jina/serve/runtimes/worker/request_handling.py:260-326](jina/serve/runtimes/worker/request_handling.py:260-326)

## Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `preferred_batch_size` | Target number of Documents in a batch | Required |
| `timeout` | Maximum wait time (milliseconds) | 10000 (10s) |
| `flush_all` | Flush everything in queue when triggered | False |
| `custom_metric` | Function to calculate document "weight" | None |
| `use_custom_metric` | Use custom metric for batch size calculation | False |
| `use_dynamic_batching` | Enable/disable dynamic batching | True |

Sources:
- [jina/serve/executors/decorators.py:405-444](jina/serve/executors/decorators.py:405-444)
- [jina/serve/runtimes/worker/batch_queue.py:20-42](jina/serve/runtimes/worker/batch_queue.py:20-42)

## How Dynamic Batching Works

### Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant WorkerRequestHandler as Worker Request Handler
    participant BatchQueue as Batch Queue
    participant Executor
    
    Client->>Gateway: Send request 1
    Gateway->>WorkerRequestHandler: Forward request 1
    WorkerRequestHandler->>BatchQueue: push(request 1)
    Note over BatchQueue: Start timer (_sleep_then_set)
    
    Client->>Gateway: Send request 2
    Gateway->>WorkerRequestHandler: Forward request 2
    WorkerRequestHandler->>BatchQueue: push(request 2)
    
    alt preferred_batch_size reached
        Note over BatchQueue: _metric_value >= preferred_batch_size
        BatchQueue-->>BatchQueue: _flush_trigger.set()
    else timeout reached
        Note over BatchQueue: timeout elapsed
        BatchQueue-->>BatchQueue: _flush_trigger.set()
    end
    
    Note over BatchQueue: _await_then_flush triggered
    BatchQueue->>Executor: func(docs=batched_docs)
    Executor->>BatchQueue: Return results
    
    BatchQueue->>WorkerRequestHandler: Map results to request 1
    WorkerRequestHandler->>Gateway: Return response 1
    Gateway->>Client: Send response 1
    
    BatchQueue->>WorkerRequestHandler: Map results to request 2
    WorkerRequestHandler->>Gateway: Return response 2
    Gateway->>Client: Send response 2
```

Sources:
- [jina/serve/runtimes/worker/request_handling.py:682-759](jina/serve/runtimes/worker/request_handling.py:682-759)
- [jina/serve/runtimes/worker/batch_queue.py:96-134](jina/serve/runtimes/worker/batch_queue.py:96-134)
- [jina/serve/runtimes/worker/batch_queue.py:135-364](jina/serve/runtimes/worker/batch_queue.py:135-364)

### Internal Process

When a request arrives at an endpoint with dynamic batching enabled:

1. `WorkerRequestHandler.handle()` checks if dynamic batching is configured for the endpoint:
   ```python
   if exec_endpoint in self._batchqueue_config:
       # Batching is enabled for this endpoint
       param_key = json.dumps(params, sort_keys=True)
       if param_key not in self._batchqueue_instances[exec_endpoint]:
           # Create new batch queue for this parameter set
           self._batchqueue_instances[exec_endpoint][param_key] = BatchQueue(...)
   ```

2. The request is pushed to the appropriate `BatchQueue`:
   ```python
   queue = await self._batchqueue_instances[exec_endpoint][param_key].push(requests[0])
   item = await queue.get()
   ```

3. Inside the `BatchQueue`, several things happen:
   - Documents are added to an internal collection (`self._big_doc`)
   - Document metrics are tracked to determine batch size
   - A timer is started (if not already running) to handle timeout

4. The batch is processed when either:
   - Total metric value (typically document count) reaches `preferred_batch_size`
   - The oldest request reaches the timeout

5. When processing, the Executor's function is called with the batched documents
   ```python
   batch_res_docs = await self.func(
       docs=docs_inner_batch,
       parameters=self.params,
       docs_matrix=None,
       tracing_context=None,
   )
   ```

6. Results are mapped back to the original requests and returned to clients

Sources:
- [jina/serve/runtimes/worker/request_handling.py:708-725](jina/serve/runtimes/worker/request_handling.py:708-725)
- [jina/serve/runtimes/worker/batch_queue.py:96-134](jina/serve/runtimes/worker/batch_queue.py:96-134)
- [jina/serve/runtimes/worker/batch_queue.py:239-264](jina/serve/runtimes/worker/batch_queue.py:239-264)
- [jina/serve/runtimes/worker/batch_queue.py:297-302](jina/serve/runtimes/worker/batch_queue.py:297-302)

## Example Use Cases

### 1. Machine Learning Model Inference

```python
from jina import Executor, requests, dynamic_batching
import numpy as np

class ModelInferenceExecutor(Executor):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.model = self._load_model()  # Load ML model
    
    @requests
    @dynamic_batching(preferred_batch_size=32, timeout=2000)
    def encode(self, docs, **kwargs):
        # Extract features from all docs at once
        batch_tensors = [d.tensor for d in docs]
        batch_embeddings = self.model.encode(batch_tensors)
        
        for idx, doc in enumerate(docs):
            doc.embedding = batch_embeddings[idx]
        
        return docs
```

### 2. Custom Metric for Variable-Size Inputs

```python
from jina import Executor, requests, dynamic_batching

class VariableSizeProcessor(Executor):
    @requests
    @dynamic_batching(
        preferred_batch_size=1000000,  # 1M total pixels
        timeout=5000,
        custom_metric=lambda d: d.tensor.shape[0] * d.tensor.shape[1] if hasattr(d, 'tensor') else 1,
        use_custom_metric=True
    )
    def process(self, docs, **kwargs):
        # This batches based on total pixels rather than document count
        # For example: 4 images of 500x500 = 1M pixels = preferred_batch_size
        self.logger.info(f"Processing batch of {len(docs)} images")
        return docs
```

Sources:
- [tests/integration/dynamic_batching/test_dynamic_batching.py:294-329](tests/integration/dynamic_batching/test_dynamic_batching.py:294-329)

## Implementation Details

### Batch Queue Creation and Management

The `WorkerRequestHandler` initializes and manages batch queues through the following process:

1. During initialization, `_init_batchqueue_dict()` parses dynamic batching configurations:
   - From decorator-based configurations in `self._executor.dynamic_batching`
   - From `uses_dynamic_batching` configurations passed to the Executor

2. For each endpoint with batching, configuration details are stored in `self._batchqueue_config`

3. Batch queues are created lazily when needed and stored in `self._batchqueue_instances` with structure:
   ```
   {
     endpoint_name: {
       parameters_key: BatchQueue
     }
   }
   ```

4. Different parameter sets for the same endpoint get different batch queues to ensure correct processing

Sources:
- [jina/serve/runtimes/worker/request_handling.py:260-326](jina/serve/runtimes/worker/request_handling.py:260-326)
- [jina/serve/runtimes/worker/request_handling.py:154-156](jina/serve/runtimes/worker/request_handling.py:154-156)

### Timeout Mechanism

The timeout mechanism uses an asynchronous timer:

1. When the first request arrives, `_start_timer()` is called
2. This creates an async task `self._timer_task` that sleeps for the timeout duration
3. After the timeout, it sets `self._flush_trigger` to trigger batch processing
4. If `preferred_batch_size` is reached before timeout, the timer is canceled

Sources:
- [jina/serve/runtimes/worker/batch_queue.py:76-94](jina/serve/runtimes/worker/batch_queue.py:76-94)
- [jina/serve/runtimes/worker/batch_queue.py:109-113](jina/serve/runtimes/worker/batch_queue.py:109-113)

### Batching with Custom Metrics

When using custom metrics:

1. The `custom_metric` function is applied to each document to calculate its "weight"
2. Documents are batched based on their cumulative weight instead of count
3. This enables intelligent batching based on document properties (size, complexity, etc.)

```python
if self._custom_metric is not None:
    metrics = [self._custom_metric(doc) for doc in docs]
    metric_value += sum(metrics)
    self._docs_metrics.extend(metrics)
self._metric_value += metric_value
```

Sources:
- [jina/serve/runtimes/worker/batch_queue.py:119-124](jina/serve/runtimes/worker/batch_queue.py:119-124)
- [jina/serve/runtimes/worker/batch_queue.py:239-264](jina/serve/runtimes/worker/batch_queue.py:239-264)

## Limitations and Considerations

### 1. Output Requirements

For endpoints using dynamic batching, the output length must match the input length. If your Executor function returns a `DocumentArray`/`DocList`, it must contain the same number of documents as the input:

```python
if (docarray_v2 and isinstance(batch_res_docs, DocList)) or (
        not docarray_v2
        and isinstance(batch_res_docs, DocumentArray)
):
    if not len(batch_res_docs) == input_len_before_call:
        raise ValueError(
            f'Dynamic Batching requires input size to equal output size. Expected output size {input_len_before_call}, but got {len(batch_res_docs)}'
        )
```

Sources:
- [jina/serve/runtimes/worker/batch_queue.py:304-317](jina/serve/runtimes/worker/batch_queue.py:304-317)

### 2. Error Handling

Errors in processing one document affect the entire batch. The `BatchQueue` distributes exceptions to all affected requests:

```python
except Exception as exc:
    # All the requests containing docs in this Exception should be raising it
    for request_full in requests_completed_in_batch[
                        involved_requests_min_indx: involved_requests_max_indx + 1
                        ]:
        await request_full.put(exc)
```

Sources:
- [jina/serve/runtimes/worker/batch_queue.py:325-332](jina/serve/runtimes/worker/batch_queue.py:325-332)

### 3. Performance Trade-offs

- **Latency vs. Throughput**: Larger `preferred_batch_size` increases throughput but also increases latency
- **Memory Usage**: Larger batches require more memory during processing
- **Timeout Tuning**: Short timeouts ensure consistent latency but may reduce batch efficiency

## Performance Tuning Recommendations

| Scenario | Recommended Settings |
|----------|---------------------|
| Throughput-critical | Larger `preferred_batch_size` (16-128), longer `timeout` (5000-30000ms) |
| Latency-sensitive | Smaller `preferred_batch_size` (4-16), shorter `timeout` (500-2000ms) |
| Variable-size inputs | Use `custom_metric` to account for document complexity |
| Memory-constrained | Smaller `preferred_batch_size`, set `flush_all=False` |

Sources:
- [tests/integration/dynamic_batching/test_dynamic_batching.py:294-329](tests/integration/dynamic_batching/test_dynamic_batching.py:294-329)
- [tests/unit/serve/dynamic_batching/test_batch_queue.py:118-166](tests/unit/serve/dynamic_batching/test_batch_queue.py:118-166)

## Conclusion

Dynamic batching is a powerful optimization technique in Jina that can significantly improve throughput and resource utilization for suitable workloads. By properly configuring batch parameters based on your specific use case, you can achieve the right balance between latency and throughput.

For complex scenarios involving variable document sizes or computational requirements, consider using custom metrics to create more intelligent batching logic.

---

# Page: Monitoring & Instrumentation

# Monitoring & Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/proto/docs.md](docs/proto/docs.md)
- [jina/logging/formatter.py](jina/logging/formatter.py)
- [jina/logging/logger.py](jina/logging/logger.py)
- [jina/resources/logging.default.yml](jina/resources/logging.default.yml)
- [jina/resources/logging.docker.yml](jina/resources/logging.docker.yml)
- [jina/resources/logging.profile.yml](jina/resources/logging.profile.yml)
- [jina/resources/logging.quiet.yml](jina/resources/logging.quiet.yml)
- [jina/resources/logging.remote.yml](jina/resources/logging.remote.yml)
- [tests/integration/monitoring/test_manual_flow.py](tests/integration/monitoring/test_manual_flow.py)
- [tests/integration/monitoring/test_monitoring.py](tests/integration/monitoring/test_monitoring.py)
- [tests/unit/logging/test_formatter.py](tests/unit/logging/test_formatter.py)
- [tests/unit/logging/test_logging.py](tests/unit/logging/test_logging.py)

</details>



This document details the monitoring and instrumentation capabilities provided by Jina-serve. These features allow you to observe and track the performance, health, and behavior of your Jina deployments in real-time. For deployment-specific scaling features, see [Sharding & Replication](#4.4).

## Monitoring Architecture

Jina-serve implements a metrics-based monitoring system that exposes Prometheus-compatible metrics via HTTP endpoints. Each runtime component (Gateway, Executor, Head) can expose its own metrics server on dedicated ports.

```mermaid
graph TD
    subgraph "System Components"
        Gateway["Gateway"]
        Executor["Executor"]
        Head["Head Runtime"]
        Worker["Worker Runtime"]
    end

    subgraph "Monitoring Endpoints"
        GatewayMetrics["Gateway Metrics HTTP Server"]
        ExecutorMetrics["Executor Metrics HTTP Server"]
        HeadMetrics["Head Metrics HTTP Server"]
    end

    subgraph "Metrics Categories"
        RequestMetrics["Request Metrics"]
        ProcessingMetrics["Processing Metrics"]
        DocumentMetrics["Document Metrics"]
        ErrorMetrics["Error Metrics"]
    end

    subgraph "External Tools"
        Prometheus["Prometheus"]
        Grafana["Grafana Dashboard"]
    end

    Gateway --> |"exposes"| GatewayMetrics
    Executor --> |"exposes"| ExecutorMetrics
    Head --> |"exposes"| HeadMetrics
    
    GatewayMetrics --> |"provides"| RequestMetrics
    GatewayMetrics --> |"provides"| ErrorMetrics
    
    ExecutorMetrics --> |"provides"| ProcessingMetrics
    ExecutorMetrics --> |"provides"| DocumentMetrics
    ExecutorMetrics --> |"provides"| ErrorMetrics
    
    HeadMetrics --> |"provides"| RequestMetrics
    
    GatewayMetrics --> |"scraped by"| Prometheus
    ExecutorMetrics --> |"scraped by"| Prometheus
    HeadMetrics --> |"scraped by"| Prometheus
    
    Prometheus --> |"visualized in"| Grafana
```

Sources:
- [tests/integration/monitoring/test_monitoring.py:42-62]()
- [tests/integration/monitoring/test_monitoring.py:89-121]()

## Enabling Monitoring

Monitoring can be enabled at the Flow level and/or for individual Deployments. When enabled, each component will start an HTTP server on a specified port that exposes Prometheus-compatible metrics.

### Basic Configuration

```python
# Enable monitoring on a Flow and its components
flow = Flow(monitoring=True, port_monitoring=8000).add(
    uses=MyExecutor, 
    port_monitoring=8001
)
```

The `monitoring` parameter enables or disables monitoring, while `port_monitoring` specifies which port to use for the metrics HTTP server.

### Configuration for Complex Deployments

For deployments with shards and replicas, you can specify multiple monitoring ports:

```python
# For a sharded deployment with multiple replicas
flow = Flow(monitoring=True, port_monitoring=8000).add(
    uses=MyExecutor,
    shards=2,
    replicas=3,
    port_monitoring='8001,8002,8003,8004,8005,8006,8007'
)
```

In this example:
- `8001` is used for the Head
- The remaining ports are distributed across shard and replica combinations

Sources:
- [tests/integration/monitoring/test_monitoring.py:146-197]()
- [tests/integration/monitoring/test_monitoring.py:123-144]()

## Available Metrics

Jina-serve exposes various metrics that provide insights into system performance and behavior.

### Request Processing Metrics

```mermaid
graph LR
    subgraph "Request Metrics"
        ProcessingTime["process_request_seconds"]
        ReceivingTime["jina_receiving_request_seconds"]
        SendingTime["jina_sending_request_seconds"]
        PendingRequests["jina_number_of_pending_requests"]
        SuccessfulRequests["jina_successful_requests_total"]
        FailedRequests["jina_failed_requests_total"]
    end

    subgraph "Byte Transfer Metrics"
        ReceivedRequestBytes["jina_received_request_bytes"]
        SentRequestBytes["jina_sent_request_bytes"]
        ReceivedResponseBytes["jina_received_response_bytes"]
        SentResponseBytes["jina_sent_response_bytes"]
    end

    subgraph "Document Metrics"
        ProcessedDocs["jina_document_processed_total"]
    end

    Client["Client"] --> |"sends request"| Gateway["Gateway"]
    Gateway --> |"forwards to"| Executor["Executor"]
    Executor --> |"processes"| ProcessingTime
    Executor --> |"counts"| ProcessedDocs
    Gateway --> |"tracks"| ReceivingTime
    Gateway --> |"tracks"| SendingTime
    Gateway --> |"tracks"| PendingRequests
    Gateway --> |"counts"| SuccessfulRequests
    Gateway --> |"counts"| FailedRequests
    Gateway --> |"measures"| ReceivedRequestBytes
    Gateway --> |"measures"| SentRequestBytes
    Gateway --> |"measures"| ReceivedResponseBytes
    Gateway --> |"measures"| SentResponseBytes
```

| Metric | Description | Component |
|--------|-------------|-----------|
| `process_request_seconds` | Time taken to process a request | Executor |
| `jina_receiving_request_seconds` | Time taken to receive a request | Gateway, Head |
| `jina_sending_request_seconds` | Time taken to send a request | Gateway, Head |
| `jina_number_of_pending_requests` | Number of requests currently being processed | Gateway |
| `jina_successful_requests_total` | Total number of successful requests | Gateway, Executor |
| `jina_failed_requests_total` | Total number of failed requests | Gateway, Executor |
| `jina_document_processed_total` | Total number of documents processed | Executor |
| `jina_received_request_bytes` | Size of received requests in bytes | Gateway |
| `jina_sent_request_bytes` | Size of sent requests in bytes | Gateway |
| `jina_received_response_bytes` | Size of received responses in bytes | Gateway |
| `jina_sent_response_bytes` | Size of sent responses in bytes | Gateway |

Each metric includes labels that provide additional context, such as:
- `runtime_name`: The name of the runtime component (e.g., "gateway/rep-0", "executor0/rep-0")
- `executor`: The executor class name
- `executor_endpoint`: The endpoint path (e.g., "/search", "/index")

Sources:
- [tests/integration/monitoring/test_monitoring.py:77-86]()
- [tests/integration/monitoring/test_monitoring.py:200-249]()
- [tests/integration/monitoring/test_monitoring.py:284-322]()

## Monitoring in Sharded and Replicated Deployments

Jina supports monitoring across complex deployment topologies with sharding and replication.

```mermaid
graph TD
    Client["Client"] --> |"request"| Gateway["Gateway\nport_monitoring=8000"]
    
    Gateway --> |"forwards to"| Head["Head Runtime\nport_monitoring=8001"]
    
    subgraph "Shards"
        subgraph "Shard 0"
            Replica0_0["Replica 0\nport_monitoring=8002"]
            Replica0_1["Replica 1\nport_monitoring=8003"]
            Replica0_2["Replica 2\nport_monitoring=8004"]
        end
        
        subgraph "Shard 1"
            Replica1_0["Replica 0\nport_monitoring=8005"]
            Replica1_1["Replica 1\nport_monitoring=8006"]
            Replica1_2["Replica 2\nport_monitoring=8007"]
        end
    end
    
    Head --> |"distributes to"| Shard0["Shard 0"]
    Head --> |"distributes to"| Shard1["Shard 1"]
    
    Shard0 --> Replica0_0
    Shard0 --> Replica0_1
    Shard0 --> Replica0_2
    
    Shard1 --> Replica1_0
    Shard1 --> Replica1_1
    Shard1 --> Replica1_2
    
    subgraph "External Monitoring"
        PrometheusServer["Prometheus Server"]
    end
    
    PrometheusServer --> |"scrapes"| Gateway
    PrometheusServer --> |"scrapes"| Head
    PrometheusServer --> |"scrapes"| Replica0_0
    PrometheusServer --> |"scrapes"| Replica0_1
    PrometheusServer --> |"scrapes"| Replica0_2
    PrometheusServer --> |"scrapes"| Replica1_0
    PrometheusServer --> |"scrapes"| Replica1_1
    PrometheusServer --> |"scrapes"| Replica1_2
```

In a sharded and replicated deployment:
- Each shard and replica exposes its own metrics endpoint
- The Head runtime aggregates metrics from all shards
- The Gateway provides end-to-end request metrics
- Each component can be individually monitored

Sources:
- [tests/integration/monitoring/test_monitoring.py:146-197]()
- [tests/integration/monitoring/test_monitoring.py:89-121]()

## Monitoring Failure Scenarios

Jina-serve's monitoring system tracks failures and timeouts, providing visibility into error conditions.

### Failed Requests

Failed requests are counted separately from successful ones, allowing you to track error rates:

```python
# Example metrics output for failed requests
jina_successful_requests_total{runtime_name="gateway/rep-0"} 5.0
jina_failed_requests_total{runtime_name="gateway/rep-0"} 5.0
```

### Request Timeouts

When requests timeout, they're recorded as failed:

```python
# Example metrics output for timeout scenarios
jina_successful_requests_total{runtime_name="gateway/rep-0"} 0.0
jina_failed_requests_total{runtime_name="gateway/rep-0"} 1.0
```

### Pending Requests

The system tracks requests that are currently being processed:

```python
# Example metrics output for pending requests
jina_number_of_pending_requests{runtime_name="gateway/rep-0"} 1.0
```

Sources:
- [tests/integration/monitoring/test_monitoring.py:284-322]()
- [tests/integration/monitoring/test_monitoring.py:325-352]()
- [tests/integration/monitoring/test_manually_flow.py:210-216]()

## Logging System

Jina-serve features a comprehensive logging system that complements the metrics-based monitoring. The logging system provides detailed information about system events, errors, and performance.

### Logger Components

```mermaid
graph LR
    subgraph "Logger Configuration"
        LogConfig["YAML Configuration Files"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "Logger Types"
        JinaLogger["JinaLogger"]
    end
    
    subgraph "Handlers"
        FileHandler["FileHandler"]
        StreamHandler["StreamHandler"]
        SysLogHandler["SysLogHandler"]
        RichHandler["RichHandler"]
        TimedRotatingFileHandler["TimedRotatingFileHandler"]
        RotatingFileHandler["RotatingFileHandler"]
    end
    
    subgraph "Formatters"
        PlainFormatter["PlainFormatter"]
        JsonFormatter["JsonFormatter"]
        ProfileFormatter["ProfileFormatter"]
    end
    
    LogConfig --> |"configures"| JinaLogger
    EnvVars --> |"configures"| JinaLogger
    
    JinaLogger --> |"uses"| FileHandler
    JinaLogger --> |"uses"| StreamHandler
    JinaLogger --> |"uses"| SysLogHandler
    JinaLogger --> |"uses"| RichHandler
    JinaLogger --> |"uses"| TimedRotatingFileHandler
    JinaLogger --> |"uses"| RotatingFileHandler
    
    FileHandler --> |"formats with"| PlainFormatter
    FileHandler --> |"formats with"| JsonFormatter
    StreamHandler --> |"formats with"| PlainFormatter
    SysLogHandler --> |"formats with"| PlainFormatter
    RichHandler --> |"formats with"| PlainFormatter
    TimedRotatingFileHandler --> |"formats with"| PlainFormatter
    RotatingFileHandler --> |"formats with"| JsonFormatter
```

Jina-serve's logging system is built around the `JinaLogger` class, which provides:
- Multiple output handlers (console, file, syslog)
- Different formatting options (plain text, JSON, rich text)
- Log level control
- Context-aware logging

Sources:
- [jina/logging/logger.py:102-276]()
- [jina/logging/formatter.py:7-77]()
- [jina/resources/logging.default.yml:1-23]()

### Log Configuration

The logging system can be configured through YAML files:

```yaml
handlers:  # enabled handlers
  - RichHandler
level: INFO  # verbose level
configs:
  RichHandler:
    format: '{name}@%(process)2d %(message)s'
    markup: false
    rich_tracebacks: false
    show_path: false
    log_time_format: '[%x %X]'
```

Different configurations are available for various environments:
- `logging.default.yml` - Standard logging configuration
- `logging.docker.yml` - Docker-optimized logging
- `logging.quiet.yml` - Minimal logging
- `logging.profile.yml` - Performance profiling logging

Sources:
- [jina/resources/logging.default.yml:1-23]()
- [jina/resources/logging.docker.yml:1-23]()
- [jina/resources/logging.quiet.yml:1-17]()
- [jina/resources/logging.profile.yml:1-11]()

## Integration with External Monitoring Tools

### Prometheus Integration

Since Jina-serve exposes Prometheus-compatible metrics, you can easily integrate with Prometheus by configuring it to scrape the metrics endpoints:

```yaml
# Example Prometheus configuration snippet
scrape_configs:
  - job_name: 'jina'
    static_configs:
      - targets: ['localhost:8000', 'localhost:8001']  # Gateway and Executor metrics ports
```

### Grafana Dashboards

Once metrics are collected in Prometheus, you can create Grafana dashboards to visualize Jina-serve's performance:

1. Add Prometheus as a data source in Grafana
2. Create dashboards using Jina-serve metrics
3. Set up alerting based on metric thresholds

## Best Practices

### Monitoring Configuration

1. **Enable monitoring for all components in production environments**:
   ```python
   flow = Flow(monitoring=True, port_monitoring=8000).add(
       uses=MyExecutor, 
       port_monitoring=8001,
       monitoring=True
   )
   ```

2. **Use different ports for each component** to avoid conflicts, especially in complex deployments.

3. **Set up periodic metrics collection** to track system health over time.

### Performance Considerations

1. **Monitoring adds overhead** - Be aware that enabling monitoring adds some performance overhead to your system.

2. **Use appropriate logging levels** - In high-throughput environments, set log levels appropriately to avoid excessive logging.

3. **Configure log rotation** - For long-running services, use the `RotatingFileHandler` or `TimedRotatingFileHandler` to manage log file sizes.

## Disabling Monitoring

You can selectively disable monitoring for specific components:

```python
# Enable monitoring on Gateway but disable on Executor
flow = Flow(monitoring=True, port_monitoring=8000).add(
    uses=MyExecutor,
    port_monitoring=8001,
    monitoring=False
)
```

Sources:
- [tests/integration/monitoring/test_monitoring.py:252-266]()
- [tests/integration/monitoring/test_monitoring.py:268-281]()

---

# Page: Indexers

# Indexers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release-template.ejs](.github/release-template.ejs)
- [jina/schemas/meta.py](jina/schemas/meta.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/issues/__init__.py](tests/integration/issues/__init__.py)

</details>



## Purpose and Scope

Indexers in Jina-serve are specialized Executors that enable efficient storage and retrieval of data. This document explains the indexing mechanisms within Jina-serve, their architecture, implementation, and best practices for using them. For information about Executors in general, see [Executor](#2.2). For details on scaling your indexers through sharding and replication, see [Sharding & Replication](#4.4).

## Introduction to Indexers

Indexers are fundamental components that provide persistent storage and efficient retrieval capabilities in Jina-serve. They extend the basic Executor functionality to include data indexing, which enables fast retrieval of relevant data based on various query criteria.

```mermaid
graph TD
    subgraph "Indexer Architecture"
        Executor["Executor (base class)"] --> Indexer["Indexer"]
        Indexer --> |Types| VectorIndexer["Vector Indexer"]
        Indexer --> |Types| DocumentIndexer["Document Indexer"]
        Indexer --> |Types| KeyValueIndexer["Key-Value Indexer"]
    end

    subgraph "Core Operations"
        IndexOperation["index()"] 
        SearchOperation["search()"]
        UpdateOperation["update()"]
        DeleteOperation["delete()"]
    end

    Indexer --> IndexOperation
    Indexer --> SearchOperation
    Indexer --> UpdateOperation
    Indexer --> DeleteOperation
```

Sources: Integration with system architecture based on diagrams provided

## Indexer Types and Use Cases

Jina-serve supports different types of indexers to handle various data formats and retrieval patterns:

### Vector Indexers

Vector indexers are designed for similarity search operations. They store vector embeddings and allow efficient nearest-neighbor searches.

```mermaid
graph LR
    subgraph "Vector Indexer Workflow"
        Query["Query Vector"] --> VectorIndexer["Vector Indexer"]
        VectorIndexer --> |"K-Nearest Neighbors"| SimilarVectors["Similar Vectors"]
        SimilarVectors --> RankedResults["Ranked Results"]
    end

    subgraph "Storage Backends"
        VectorIndexer --> |"May use"| FAISS["FAISS"]
        VectorIndexer --> |"May use"| AnnoyLib["Annoy"]
        VectorIndexer --> |"May use"| HNSW["HNSW"]
        VectorIndexer --> |"May use"| CustomBackend["Custom Backend"]
    end
```

### Document Indexers

Document indexers store and retrieve complete Documents, preserving their structure and metadata.

```mermaid
graph LR
    subgraph "Document Indexer Workflow"
        Documents["Documents"] --> |"Store"| DocumentIndexer["Document Indexer"]
        Query["Query"] --> |"Retrieve"| DocumentIndexer
        DocumentIndexer --> |"Results"| RetrievedDocuments["Retrieved Documents"]
    end

    subgraph "Storage Options"
        DocumentIndexer --> |"May use"| InMemory["In-Memory"]
        DocumentIndexer --> |"May use"| SQLite["SQLite"]
        DocumentIndexer --> |"May use"| ElasticSearch["ElasticSearch"] 
        DocumentIndexer --> |"May use"| CustomStorage["Custom Storage"]
    end
```

### Key-Value Indexers

Key-Value indexers provide simple but efficient storage and retrieval based on unique keys.

```mermaid
graph LR
    subgraph "Key-Value Indexer Workflow"
        KeyDocPairs["Key-Document Pairs"] --> |"Store"| KVIndexer["Key-Value Indexer"]
        Keys["Keys"] --> |"Retrieve"| KVIndexer
        KVIndexer --> |"Results"| Values["Values (Documents)"]
    end
```

Sources: Architecture derived from system design patterns in Jina

## Indexer Implementation

### Core Methods

Indexers implement several essential methods for data management:

1. **index()**: Stores documents in the index
2. **search()**: Retrieves documents matching a query 
3. **update()**: Modifies existing documents in the index
4. **delete()**: Removes documents from the index

### Integration with Executors

Indexers are specialized Executors, inheriting the Executor's capabilities while adding persistence and retrieval functionality:

```mermaid
classDiagram
    class Executor {
        +setup()
        +close()
        +__call__()
    }
    
    class Indexer {
        +index()
        +search()
        +update()
        +delete()
        +persist()
        +load_index()
    }
    
    Executor <|-- Indexer
    
    class VectorIndexer {
        +_add_vectors()
        +_search_vectors()
    }
    
    class DocumentIndexer {
        +_add_documents()
        +_get_documents()
    }
    
    class KeyValueIndexer {
        +_set()
        +_get()
    }
    
    Indexer <|-- VectorIndexer
    Indexer <|-- DocumentIndexer
    Indexer <|-- KeyValueIndexer
```

Sources: Class hierarchy inferred from system architecture

## Data Flow with Indexers

The following diagram illustrates how data flows through an Indexer within a Jina-serve Flow:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant Flow
    participant IndexerDeployment as Indexer Deployment
    participant IndexStorage as Index Storage
    
    Client->>Gateway: Send indexing/query request
    Gateway->>Flow: Route request
    
    alt Indexing Operation
        Flow->>IndexerDeployment: Forward documents for indexing
        IndexerDeployment->>IndexStorage: Store documents
        IndexStorage-->>IndexerDeployment: Confirm storage
        IndexerDeployment-->>Flow: Return results
    else Search Operation
        Flow->>IndexerDeployment: Forward search query
        IndexerDeployment->>IndexStorage: Retrieve matching documents
        IndexStorage-->>IndexerDeployment: Return matched documents
        IndexerDeployment-->>Flow: Return search results
    end
    
    Flow-->>Gateway: Combine results
    Gateway-->>Client: Return response
```

Sources: Integration with Flow architecture based on system diagrams provided

## Persistence and Storage

Indexers support various storage backends and persistence mechanisms:

1. **In-memory storage**: Fast but volatile storage suitable for development or small datasets
2. **File-based storage**: Persists indexes to disk for durability
3. **Database storage**: Uses external databases for scalable storage
4. **Cloud storage**: Leverages cloud services for distributed storage

### Configuring Persistence

Indexers can be configured to persist their data through configuration settings:

```yaml
jtype: VectorIndexer
with:
  index_file_path: './vector_index'
  distance: 'cosine'
metas:
  name: vector_indexer
  description: 'Vector indexer for similarity search'
```

## Performance Optimization

### Dynamic Batching

Indexers can leverage Jina-serve's dynamic batching capabilities to optimize throughput when handling large volumes of data:

```mermaid
graph TD
    subgraph "Dynamic Batching with Indexers"
        Client["Client"] --> |"Individual Requests"| Gateway["Gateway"]
        Gateway --> |"Routes to"| Flow["Flow"]
        Flow --> |"Routes to"| IndexerDeployment["Indexer Deployment"]
        
        subgraph "Inside Indexer"
            IndexerDeployment --> RequestHandler["Request Handler"]
            RequestHandler --> |"Collects into batches"| BatchQueue["Batch Queue"]
            BatchQueue --> |"Processes batch"| IndexerExecutor["Indexer Executor"]
            IndexerExecutor --> |"Stores/Retrieves"| Storage["Storage Backend"]
        end
    end
```

Sources: Integration with dynamic batching from system architecture

### Sharding for Scale

For large datasets, indexers can be sharded across multiple replicas to improve performance:

```mermaid
graph TD
    subgraph "Sharded Indexer"
        Client["Client"] --> Gateway["Gateway"]
        Gateway --> Flow["Flow"]
        Flow --> IndexerHead["Indexer Head"]
        
        IndexerHead --> |"Shard 1"| IndexerShard1["Indexer Shard 1"]
        IndexerHead --> |"Shard 2"| IndexerShard2["Indexer Shard 2"]
        IndexerHead --> |"Shard 3"| IndexerShard3["Indexer Shard 3"]
        
        IndexerShard1 --> |"Stores/Retrieves"| Storage1["Storage 1"]
        IndexerShard2 --> |"Stores/Retrieves"| Storage2["Storage 2"]
        IndexerShard3 --> |"Stores/Retrieves"| Storage3["Storage 3"]
    end
```

Sources: Derived from system architecture and sharding capabilities

## Best Practices for Using Indexers

### Choosing the Right Indexer

1. **Vector Indexers**: Use when similarity search is the primary operation
2. **Document Indexers**: Use when storing and retrieving complete document objects
3. **Key-Value Indexers**: Use when simple key-based lookup is required

### Performance Considerations

1. **Index Size**: Monitor the size of your index and consider sharding for large datasets
2. **Memory Usage**: Balance between in-memory performance and disk-based durability
3. **Query Complexity**: Optimize complex queries by breaking them down or using more appropriate index types

### Integration with Flow and Deployment

Indexers work best when properly configured within a Flow and Deployment:

```yaml
flow:
  with:
    port: 12345
  
deployments:
  - name: encoder
    uses: EncoderExecutor
  
  - name: indexer
    uses: VectorIndexer
    shards: 3
    polling: any
    uses_with:
      index_file_path: './sharded_index'
```

## Example: Building a Search System with Indexers

Here's how Indexers might be used in a complete search system:

```mermaid
graph TD
    subgraph "Search System Architecture"
        Client["Client"] --> |"Query/Documents"| Gateway["Gateway"]
        Gateway --> Flow["Flow"]
        
        subgraph "Flow Pipeline"
            Flow --> Preprocessor["Preprocessor"]
            Preprocessor --> Encoder["Encoder"]
            
            Encoder --> |"For indexing"| VectorIndexer["Vector Indexer"]
            Encoder --> |"For indexing"| DocIndexer["Document Indexer"]
            
            Encoder --> |"For searching"| VectorSearcher["Vector Search"]
            VectorSearcher --> |"doc_ids"| DocRetriever["Document Retriever"]
            
            VectorIndexer --> |"index.save()"| PersistentStorage["Persistent Storage"]
            DocIndexer --> |"index.save()"| PersistentStorage
            
            VectorSearcher --> |"index.load()"| PersistentStorage
            DocRetriever --> |"index.load()"| PersistentStorage
            
            DocRetriever --> Ranker["Ranker"]
        end
        
        Flow --> |"Results"| Gateway
        Gateway --> |"Results"| Client
    end
```

Sources: Derived from system architecture and common usage patterns

## Conclusion

Indexers are a fundamental component in Jina-serve that provide efficient data storage and retrieval capabilities. By choosing the appropriate Indexer type and configuring it properly within a Flow, you can build scalable and performant systems for managing and searching large datasets.

When designing systems with Indexers, consider the data volume, query patterns, and performance requirements to select the most appropriate indexing strategy. For large-scale deployments, leverage sharding and replication capabilities as described in [Sharding & Replication](#4.4).

---

# Page: Sharding & Replication

# Sharding & Replication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jina/orchestrate/deployments/__init__.py](jina/orchestrate/deployments/__init__.py)
- [jina/orchestrate/deployments/config/docker_compose.py](jina/orchestrate/deployments/config/docker_compose.py)
- [jina/orchestrate/deployments/config/helper.py](jina/orchestrate/deployments/config/helper.py)
- [jina/orchestrate/deployments/config/k8s.py](jina/orchestrate/deployments/config/k8s.py)
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py](jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py)
- [jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py](jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py)
- [jina/orchestrate/flow/base.py](jina/orchestrate/flow/base.py)
- [jina/orchestrate/pods/__init__.py](jina/orchestrate/pods/__init__.py)
- [jina/orchestrate/pods/container.py](jina/orchestrate/pods/container.py)
- [jina/orchestrate/pods/helper.py](jina/orchestrate/pods/helper.py)
- [jina/parsers/__init__.py](jina/parsers/__init__.py)
- [jina/parsers/flow.py](jina/parsers/flow.py)
- [jina/parsers/orchestrate/base.py](jina/parsers/orchestrate/base.py)
- [jina/parsers/orchestrate/pod.py](jina/parsers/orchestrate/pod.py)
- [jina/parsers/orchestrate/runtimes/container.py](jina/parsers/orchestrate/runtimes/container.py)
- [jina/parsers/orchestrate/runtimes/remote.py](jina/parsers/orchestrate/runtimes/remote.py)
- [jina/parsers/orchestrate/runtimes/worker.py](jina/parsers/orchestrate/runtimes/worker.py)
- [jina/resources/base-gateway/config.yml](jina/resources/base-gateway/config.yml)
- [jina/serve/executors/__init__.py](jina/serve/executors/__init__.py)
- [jina_cli/__init__.py](jina_cli/__init__.py)
- [jina_cli/autocomplete.py](jina_cli/autocomplete.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/hub_usage/test_hub_usage.py](tests/integration/hub_usage/test_hub_usage.py)
- [tests/integration/instrumentation/conftest.py](tests/integration/instrumentation/conftest.py)
- [tests/k8s/conftest.py](tests/k8s/conftest.py)
- [tests/k8s/test_k8s_deployment.py](tests/k8s/test_k8s_deployment.py)
- [tests/k8s/test_k8s_failures.py](tests/k8s/test_k8s_failures.py)
- [tests/k8s/test_k8s_flow.py](tests/k8s/test_k8s_flow.py)
- [tests/unit/orchestrate/deployments/config/test_docker_compose_pod_config.py](tests/unit/orchestrate/deployments/config/test_docker_compose_pod_config.py)
- [tests/unit/orchestrate/deployments/config/test_helper.py](tests/unit/orchestrate/deployments/config/test_helper.py)
- [tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py](tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py](tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py](tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py)
- [tests/unit/orchestrate/pods/container/test_container_pod.py](tests/unit/orchestrate/pods/container/test_container_pod.py)
- [tests/unit/orchestrate/pods/test_pod_factory.py](tests/unit/orchestrate/pods/test_pod_factory.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



This document explains sharding and replication strategies in Jina, which are fundamental mechanisms for scaling your deployments. These features allow you to distribute workloads across multiple instances to improve throughput, enhance reliability, and enable parallel processing.

For information about deploying your scaled deployments to different environments, see [Deployment & Orchestration](#5).

## Overview

In Jina, both sharding and replication are configured at the Deployment level, offering different approaches to scaling:

```mermaid
graph TD
    subgraph "Scaling Strategies"
        direction LR
        Sharding["Sharding"]
        Replication["Replication"]
    end
    
    subgraph "Deployment Configuration"
        S["--shards <num>"]
        R["--replicas <num>"]
        P["--polling ANY|ALL"]
    end
    
    Sharding --> |"Split workload<br>across instances"| S
    Replication --> |"Duplicate instances<br>for parallel processing"| R
    Sharding --> |"Controls distribution<br>to shards"| P
```

Sources: [jina/orchestrate/deployments/__init__.py](jina/orchestrate/deployments/__init__.py), [jina/parsers/orchestrate/pod.py](jina/parsers/orchestrate/pod.py)

## Sharding

Sharding is a method of horizontally scaling a deployment by splitting the workload across multiple instances (shards) of the same Executor. Each shard processes a subset of the data, enabling parallel processing of larger datasets.

### How Sharding Works

When you configure a Deployment with multiple shards, Jina creates:
1. A **Head** Deployment that manages the shards
2. Multiple **Worker** Deployments (one per shard) that process the data

```mermaid
graph TD
    Client["Client"]
    
    subgraph "Sharded Deployment (shards=3)"
        Head["Head Runtime"]
        
        Shard1["Worker Runtime<br>Shard 0"]
        Shard2["Worker Runtime<br>Shard 1"]
        Shard3["Worker Runtime<br>Shard 2"]
        
        Head --> |"Request Distribution"| Shard1
        Head --> |"Request Distribution"| Shard2
        Head --> |"Request Distribution"| Shard3
        
        Shard1 --> |"Results"| Head
        Shard2 --> |"Results"| Head
        Shard3 --> |"Results"| Head
    end
    
    Client --> |"Requests"| Head
    Head --> |"Aggregated Results"| Client
```

Sources: [jina/orchestrate/deployments/__init__.py:249-270](jina/orchestrate/deployments/__init__.py), [jina/orchestrate/deployments/config/k8s.py:205-240](jina/orchestrate/deployments/config/k8s.py)

### Polling Strategies

A key aspect of sharding is the **polling strategy**, which determines how requests are distributed among shards. Jina supports two polling strategies:

| Strategy | Description |
|----------|-------------|
| `ANY` | Only one shard (whichever is idle) processes each request |
| `ALL` | All shards process each request (like a broadcast) |

The polling strategy can be defined for the entire Deployment or per endpoint:

```python
# Define polling strategy for the entire Deployment
flow.add(name='encoder', shards=3, polling='ANY')

# Define polling strategy per endpoint
flow.add(
    name='indexer', 
    shards=3, 
    polling={'/index': 'ALL', '/search': 'ANY', '*': 'ANY'}
)
```

Sources: [jina/parsers/orchestrate/pod.py:378-386](jina/parsers/orchestrate/pod.py), [jina/orchestrate/deployments/__init__.py:502-509](jina/orchestrate/deployments/__init__.py)

### Consistency with Shards

When using shards with the `ANY` polling strategy, requests are distributed among shards. This means that data indexed by one shard may not be immediately available to other shards. If you need consistent reads and writes, consider the following options:

1. Use `ALL` polling strategy for write operations to ensure data is written to all shards
2. Use a [stateful deployment](#stateful-deployments) to ensure write operations are properly replicated

Sources: [jina/orchestrate/deployments/__init__.py:533-547](jina/orchestrate/deployments/__init__.py)

## Replication

Replication creates multiple identical instances (replicas) of a Deployment to handle concurrent requests. Unlike sharding, each replica contains the full dataset and processes requests independently.

### How Replication Works

When you configure a Deployment with multiple replicas, Jina creates multiple identical copies of the Deployment. Each replica handles requests independently, improving the overall throughput of the system.

```mermaid
graph TD
    Client["Client"]
    
    subgraph "Deployment with Replicas (replicas=3)"
        LB["Load Balancer"]
        Replica1["Executor<br>Replica 1"]
        Replica2["Executor<br>Replica 2"]
        Replica3["Executor<br>Replica 3"]
        
        LB --> Replica1
        LB --> Replica2
        LB --> Replica3
    end
    
    Client --> LB
```

Sources: [jina/orchestrate/deployments/__init__.py:150-252](jina/orchestrate/deployments/__init__.py), [jina/parsers/orchestrate/pod.py:402](jina/parsers/orchestrate/pod.py)

### Load Balancing

Jina handles load balancing for replicas automatically:

- In a local deployment, requests are round-robin distributed among replicas
- In Kubernetes, a Service object distributes traffic to multiple replica Pods
- In Docker Compose, the gateway distributes traffic to replica containers

Sources: [jina/orchestrate/deployments/config/k8s.py:171-196](jina/orchestrate/deployments/config/k8s.py), [jina/orchestrate/deployments/config/docker_compose.py:204-291](jina/orchestrate/deployments/config/docker_compose.py)

## Combining Sharding and Replication

For maximum scalability, you can combine sharding and replication. When you do so, Jina creates multiple replicas of each shard, enabling both parallel processing and higher concurrency.

```mermaid
graph TD
    Client["Client"]
    
    subgraph "Deployment (shards=2, replicas=2)"
        Head["Head"]
        
        subgraph "Shard 0"
            S0R1["Replica 0-1"]
            S0R2["Replica 0-2"]
        end
        
        subgraph "Shard 1"
            S1R1["Replica 1-1"]
            S1R2["Replica 1-2"]
        end
        
        Head --> |"Distribution"| S0R1
        Head --> |"Distribution"| S0R2
        Head --> |"Distribution"| S1R1
        Head --> |"Distribution"| S1R2
        
        S0R1 --> |"Results"| Head
        S0R2 --> |"Results"| Head
        S1R1 --> |"Results"| Head
        S1R2 --> |"Results"| Head
    end
    
    Client --> Head
    Head --> Client
```

This configuration creates:
- 1 Head Deployment to manage request routing
- 2 shards (for parallel processing)
- 2 replicas per shard (for handling concurrent requests)
- A total of 5 Deployments (1 head + 4 worker instances)

Sources: [jina/orchestrate/deployments/config/k8s.py:248-270](jina/orchestrate/deployments/config/k8s.py), [jina/orchestrate/deployments/config/docker_compose.py:292-345](jina/orchestrate/deployments/config/docker_compose.py)

### Example Configuration

```python
from jina import Flow

flow = Flow().add(
    name='indexer',
    uses='Indexer',  # Your executor
    shards=3,        # Split data across 3 shards
    replicas=2,      # Each shard has 2 replicas
    polling='ANY'    # Only one shard processes each request
)
```

This creates a deployment with 3 shards, each having 2 replicas, for a total of 6 worker instances plus 1 head instance.

## Stateful Deployments

Stateful deployments ensure that write operations are properly replicated across all replicas, maintaining data consistency. Jina implements this using the RAFT consensus algorithm.

### How Stateful Deployments Work

When you create a stateful deployment, Jina:
1. Designates one replica as the leader
2. Adds other replicas as voters (followers)
3. The leader replicates all write operations to followers
4. Read operations can be served by any replica

```mermaid
graph TD
    Client["Client"]
    
    subgraph "Stateful Deployment (replicas=3)"
        Leader["Leader Replica"]
        Follower1["Follower Replica 1"]
        Follower2["Follower Replica 2"]
        
        Leader -->|"Replicate Writes"| Follower1
        Leader -->|"Replicate Writes"| Follower2
    end
    
    Client -->|"Write Request"| Leader
    Client -->|"Read Request"| Leader
    Client -->|"Read Request"| Follower1
    Client -->|"Read Request"| Follower2
```

Sources: [jina/orchestrate/deployments/__init__.py:71-139](jina/orchestrate/deployments/__init__.py), [jina/orchestrate/deployments/__init__.py:533-547](jina/orchestrate/deployments/__init__.py)

### Enabling Stateful Deployments

To enable stateful behavior, use the `stateful` parameter:

```python
flow = Flow().add(
    name='indexer',
    uses='Indexer',
    replicas=3,
    stateful=True  # Enable replication of write operations
)
```

**Note**: Stateful deployments currently only work with the gRPC protocol and have limitations on Windows and macOS with Python 3.7.

Sources: [jina/orchestrate/deployments/__init__.py:533-547](jina/orchestrate/deployments/__init__.py)

## Sharding & Replication in Infrastructure Deployments

Both sharding and replication are supported when deploying to infrastructure platforms like Kubernetes and Docker Compose.

### Kubernetes

When deploying a sharded and replicated Flow to Kubernetes:

- Each shard becomes a separate Kubernetes Deployment
- The `replicas` field in the Kubernetes Deployment specifies the number of replicas
- A Head Deployment is created to manage the shards
- Services are created to enable communication between components

```yaml
# Example K8s Deployment for a shard with multiple replicas
apiVersion: apps/v1
kind: Deployment
metadata:
  name: indexer-0  # Shard 0
spec:
  replicas: 2      # 2 replicas of this shard
  template:
    spec:
      containers:
      - name: executor
        image: jinaai/jina:latest
        args: ["executor", "--uses", "config.yml"]
```

Sources: [jina/orchestrate/deployments/config/k8s.py:171-196](jina/orchestrate/deployments/config/k8s.py), [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py:11-346](tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py)

### Docker Compose

When deploying using Docker Compose:

- Each shard becomes a set of services in the docker-compose.yml file
- Multiple replicas are created as separate services
- A Head service is created to manage the shards

```yaml
# Example Docker Compose snippet for sharded & replicated deployment
services:
  indexer-head:
    image: jinaai/jina:latest
    command: ["executor", "--runtime-cls", "HeadRuntime", ...]
  
  indexer-0-replica-0:  # Shard 0, Replica 0
    image: jinaai/jina:latest
    command: ["executor", "--uses", "config.yml", ...]
  
  indexer-0-replica-1:  # Shard 0, Replica 1
    image: jinaai/jina:latest
    command: ["executor", "--uses", "config.yml", ...]
```

Sources: [jina/orchestrate/deployments/config/docker_compose.py:292-345](jina/orchestrate/deployments/config/docker_compose.py), [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py:13-57](tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py)

## Best Practices

### When to Use Sharding vs. Replication

| Strategy | Use Case |
|----------|----------|
| Sharding | - Large datasets that don't fit in memory<br>- Parallelizing computation-heavy tasks<br>- Independent data partitioning (e.g., by ID range) |
| Replication | - Handling high request rates<br>- Improving availability<br>- Read-heavy workloads |
| Combined | - Large datasets with high request rates<br>- Complex systems needing both parallelism and concurrency |

### Performance Considerations

- **Sharding** adds overhead for request distribution and result aggregation
- **Replication** requires more resources as each replica contains the full dataset
- **Stateful deployments** have higher write latency due to consensus requirements
- Test different configurations to find the optimal balance for your specific workload

### Integration with Flows

When integrating sharded and replicated Deployments in a Flow:

```python
from jina import Flow

flow = Flow().add(
    name='preprocessor',
    shards=2
).add(
    name='encoder',
    shards=3,
    replicas=2,
    needs='preprocessor'
).add(
    name='indexer',
    shards=3,
    polling='ANY',
    needs='encoder'
)
```

This creates a Flow with:
- A preprocessor with 2 shards
- An encoder with 3 shards, each having 2 replicas
- An indexer with 3 shards, using the 'ANY' polling strategy

The Flow handles the correct routing between these deployments.

Sources: [jina/orchestrate/flow/base.py:586-609](jina/orchestrate/flow/base.py)

## Conclusion

Sharding and replication are powerful tools for scaling Jina deployments. By understanding how each strategy works and when to apply them, you can build efficient and scalable systems that handle large datasets and high request rates.

For more information on deploying these scaled systems to different environments, refer to [Kubernetes Integration](#5.2) and [Docker Compose Support](#5.3).

---

# Page: Deployment & Orchestration

# Deployment & Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [jina/orchestrate/deployments/__init__.py](jina/orchestrate/deployments/__init__.py)
- [jina/orchestrate/deployments/config/docker_compose.py](jina/orchestrate/deployments/config/docker_compose.py)
- [jina/orchestrate/deployments/config/helper.py](jina/orchestrate/deployments/config/helper.py)
- [jina/orchestrate/deployments/config/k8s.py](jina/orchestrate/deployments/config/k8s.py)
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py](jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py)
- [jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py](jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py)
- [jina/orchestrate/flow/base.py](jina/orchestrate/flow/base.py)
- [jina/orchestrate/pods/__init__.py](jina/orchestrate/pods/__init__.py)
- [jina/orchestrate/pods/container.py](jina/orchestrate/pods/container.py)
- [jina/orchestrate/pods/helper.py](jina/orchestrate/pods/helper.py)
- [jina/parsers/__init__.py](jina/parsers/__init__.py)
- [jina/parsers/flow.py](jina/parsers/flow.py)
- [jina/parsers/orchestrate/base.py](jina/parsers/orchestrate/base.py)
- [jina/parsers/orchestrate/pod.py](jina/parsers/orchestrate/pod.py)
- [jina/parsers/orchestrate/runtimes/container.py](jina/parsers/orchestrate/runtimes/container.py)
- [jina/parsers/orchestrate/runtimes/remote.py](jina/parsers/orchestrate/runtimes/remote.py)
- [jina/parsers/orchestrate/runtimes/worker.py](jina/parsers/orchestrate/runtimes/worker.py)
- [jina/resources/base-gateway/config.yml](jina/resources/base-gateway/config.yml)
- [jina/serve/executors/__init__.py](jina/serve/executors/__init__.py)
- [jina_cli/__init__.py](jina_cli/__init__.py)
- [jina_cli/autocomplete.py](jina_cli/autocomplete.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/hub_usage/test_hub_usage.py](tests/integration/hub_usage/test_hub_usage.py)
- [tests/integration/instrumentation/conftest.py](tests/integration/instrumentation/conftest.py)
- [tests/k8s/conftest.py](tests/k8s/conftest.py)
- [tests/k8s/test_k8s_deployment.py](tests/k8s/test_k8s_deployment.py)
- [tests/k8s/test_k8s_failures.py](tests/k8s/test_k8s_failures.py)
- [tests/k8s/test_k8s_flow.py](tests/k8s/test_k8s_flow.py)
- [tests/unit/orchestrate/deployments/config/test_docker_compose_pod_config.py](tests/unit/orchestrate/deployments/config/test_docker_compose_pod_config.py)
- [tests/unit/orchestrate/deployments/config/test_helper.py](tests/unit/orchestrate/deployments/config/test_helper.py)
- [tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py](tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py](tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py](tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py)
- [tests/unit/orchestrate/pods/container/test_container_pod.py](tests/unit/orchestrate/pods/container/test_container_pod.py)
- [tests/unit/orchestrate/pods/test_pod_factory.py](tests/unit/orchestrate/pods/test_pod_factory.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



This page covers the deployment and orchestration capabilities of Jina-serve, which allow you to scale and distribute your AI services from local development to production environments. For information about Flow basics, see [Flow](#2.3). For details about Executors, see [Executor](#2.2).

## Overview

Jina-serve provides several deployment options for your services, ranging from simple local deployments to complex distributed systems on Kubernetes or cloud platforms. The framework handles the complexities of service communication, scaling, and resource management, allowing you to focus on your core business logic.

```mermaid
graph TD
    subgraph "Deployment Options"
        Local["Local Deployment"]
        Docker["Docker Container"]
        DockerCompose["Docker Compose"]
        K8s["Kubernetes"]
        JCloud["Jina AI Cloud"]
    end
    
    subgraph "Scaling Features"
        Replicas["Replicas"]
        Shards["Shards"]
        DynamicBatching["Dynamic Batching"]
    end
    
    subgraph "Runtime Types"
        WorkerRuntime["WorkerRuntime"]
        HeadRuntime["HeadRuntime"]
        GatewayRuntime["GatewayRuntime"]
    end
    
    Flow --> |export| K8sYAML["K8s YAML"]
    Flow --> |export| DockerComposeYAML["Docker Compose YAML"] 
    Flow --> |deploy| JCloud
    
    Deployment --> WorkerRuntime
    Deployment --> HeadRuntime
    Flow --> GatewayRuntime
    
    Deployment --> |can use| Replicas
    Deployment --> |can use| Shards
    Executor --> |can use| DynamicBatching
    
    WorkerRuntime --> |deployed via| Local
    WorkerRuntime --> |deployed via| Docker
    WorkerRuntime --> |deployed via| K8s
    WorkerRuntime --> |deployed via| DockerCompose
```

Sources: [README.md:127-152](), [jina/orchestrate/flow/base.py:105-140](), [jina/orchestrate/deployments/__init__.py:142-149]()

## Deployment Concepts

### Deployment

A `Deployment` in Jina-serve represents a collection of pods that run the same Executor code. It can be scaled horizontally through replicas and shards:

- **Replicas** - Multiple identical copies of an Executor for higher throughput
- **Shards** - Partitioning of data across multiple Executors
- **Dynamic Batching** - Grouping requests to optimize throughput, especially for GPU workloads

```mermaid
graph TD
    subgraph "Deployment Architecture"
        subgraph "Shard 1"
            R1["Replica 1-1"]
            R2["Replica 1-2"]
        end
        subgraph "Shard 2"
            R3["Replica 2-1"]
            R4["Replica 2-2"]
        end
        Head["Head Node"]
    end
    
    Head --> Shard1[Shard 1]
    Head --> Shard2[Shard 2]
    Shard1 --> R1
    Shard1 --> R2
    Shard2 --> R3
    Shard2 --> R4
```

Sources: [jina/orchestrate/deployments/__init__.py:142-146](), [jina/orchestrate/deployments/__init__.py:252-451]()

### Runtime Architecture

Jina-serve uses different runtime types to handle different aspects of a deployment:

1. **WorkerRuntime** - Runs the actual Executor code that processes requests
2. **HeadRuntime** - Coordinates multiple shards in a sharded deployment
3. **GatewayRuntime** - Acts as the entry point for client requests

```mermaid
graph TD
    subgraph "Flow"
        Gateway["GatewayRuntime"]
        
        subgraph "Deployment 1 (Sharded)"
            Head1["HeadRuntime"]
            Worker1_1["WorkerRuntime"]
            Worker1_2["WorkerRuntime"]
        end
        
        subgraph "Deployment 2 (Replicated)"
            Worker2_1["WorkerRuntime"]
            Worker2_2["WorkerRuntime"]
        end
    end
    
    Client["Client"] --> Gateway
    Gateway --> Head1
    Gateway --> Worker2_1
    Gateway --> Worker2_2
    Head1 --> Worker1_1
    Head1 --> Worker1_2
```

Sources: [jina/orchestrate/deployments/__init__.py:149-232](), [jina/orchestrate/pods/__init__.py:22-112]()

## Deployment Options

### Local Deployment

Local deployment runs Executors directly on your local machine. This is ideal for development and testing:

```python
from jina import Deployment

with Deployment(uses='MyExecutor') as dep:
    dep.block()  # Blocks until terminated
```

Sources: [README.md:137-142](), [jina/orchestrate/pods/__init__.py:22-112]()

### Docker Container

Docker container deployment runs Executors in containers, providing isolation and consistency:

```python
from jina import Deployment

with Deployment(uses='docker://my-executor:latest') as dep:
    dep.block()
```

Sources: [jina/orchestrate/pods/container.py:30-160]()

### Docker Compose Deployment

For multi-container deployments on a single machine, you can export your Flow to Docker Compose:

```python
from jina import Flow

flow = Flow().add(uses='docker://executor1').add(uses='docker://executor2')
flow.to_docker_compose_yaml('docker-compose.yml')
# Run: docker-compose -f docker-compose.yml up
```

The generated Docker Compose file includes:
- Services for each Executor
- Service for the Gateway
- Network configuration
- Volume mappings

Sources: [README.md:188-192](), [jina/orchestrate/deployments/config/docker_compose.py:29-99]()

### Kubernetes Deployment

For production-grade deployments, Jina-serve can generate Kubernetes manifests:

```python
from jina import Flow

flow = Flow().add(uses='docker://executor1').add(uses='docker://executor2')
flow.to_kubernetes_yaml('./k8s-config')
# Apply with: kubectl apply -R -f k8s-config
```

The generated Kubernetes resources include:
- Deployments for each Executor
- Services for each Deployment
- ConfigMaps for configuration
- Optional resources for monitoring

Sources: [README.md:182-186](), [jina/orchestrate/deployments/config/k8s.py:26-348]()

### Jina AI Cloud (JCloud)

For a fully managed experience, you can deploy to Jina AI Cloud:

```bash
jina cloud deploy flow.yml
```

This provides monitoring, scaling, and high availability without infrastructure management.

Sources: [README.md:196-198]()

## Scaling Features

### Replicas

Replicas create multiple identical instances of an Executor to handle more requests in parallel:

```python
from jina import Deployment

with Deployment(uses='MyExecutor', replicas=3) as dep:
    dep.block()
```

Sources: [README.md:133-134](), [jina/orchestrate/deployments/__init__.py:402-402]()

### Shards

Shards partition your data across multiple Executors. Each shard handles a subset of the data:

```python
from jina import Deployment

with Deployment(uses='MyExecutor', shards=3) as dep:
    dep.block()
```

When sharding is used, a HeadRuntime is created to coordinate the shards.

Sources: [README.md:134](), [jina/orchestrate/deployments/__init__.py:405-405]()

### Dynamic Batching

Dynamic batching groups incoming requests into batches before processing, which is particularly efficient for GPU workloads:

```python
from jina import Deployment

with Deployment(
    uses='MyExecutor', 
    uses_dynamic_batching={
        '/default': {
            'preferred_batch_size': 10,
            'timeout': 200  # ms
        }
    }
) as dep:
    dep.block()
```

Sources: [README.md:135](), [README.md:148-151](), [jina/serve/executors/__init__.py:404-404]()

## Configuration and Examples

### Deployment Configuration

A Deployment has many configurable parameters:

```python
from jina import Deployment

dep = Deployment(
    name='my-executor',
    uses='MyExecutor',           # Executor class or YAML
    uses_with={'param': 'value'}, # Parameters for Executor
    replicas=2,                   # Number of replicas
    shards=3,                     # Number of shards
    port=8080,                    # Port to expose
    protocol='http',              # Protocol (grpc, http, websocket)
    monitoring=True,              # Enable metrics endpoint
    env={'KEY': 'VALUE'},         # Environment variables
    volumes=['./data:/data'],     # Volume mounts (for containerized)
)
```

Sources: [jina/orchestrate/deployments/__init__.py:252-451](), [jina/parsers/orchestrate/pod.py:35-134]()

### Flow with Multiple Deployments

A Flow orchestrates multiple Deployments:

```python
from jina import Flow

f = Flow(protocol='http', port=8080)
f.add(name='preprocess', uses='PreprocessExecutor', replicas=2)
f.add(name='encode', uses='EncoderExecutor', 
      uses_with={'model_name': 'all-MiniLM-L6-v2'}, 
      replicas=2)
f.add(name='index', uses='IndexExecutor', shards=3)

with f:
    f.block()
```

Sources: [README.md:115-125](), [jina/orchestrate/flow/base.py:105-140]()

### Kubernetes Export Example

The Kubernetes export generates configurations for each component:

```python
from jina import Flow

f = Flow().add(uses='docker://my-executor')
f.to_kubernetes_yaml('./k8s-config', k8s_namespace='my-namespace')
```

This generates files like:
- `gateway/gateway.yml` - Gateway deployment and service
- `executor/executor.yml` - Executor deployment and service
- ConfigMaps for configuration

Sources: [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py:11-203](), [jina/orchestrate/deployments/config/k8s.py:26-348]()

## Advanced Features

### Stateful Deployments

For Executors that need to maintain state across replicas:

```python
from jina import Deployment

with Deployment(uses='MyExecutor', replicas=3, stateful=True) as dep:
    dep.block()
```

This enables consensus mechanisms to ensure all replicas have consistent state.

Sources: [jina/orchestrate/pods/helper.py:1-3](), [jina/orchestrate/deployments/__init__.py:107-139]()

### Custom Container Configuration

When using containerized deployments, you can customize the container:

```python
from jina import Deployment

with Deployment(
    uses='docker://my-executor',
    volumes=['/data:/data'],
    gpus='all',
    docker_kwargs={'runtime': 'nvidia'},
    env={'CUDA_VISIBLE_DEVICES': '0'} 
) as dep:
    dep.block()
```

Sources: [jina/orchestrate/pods/container.py:30-160](), [tests/unit/orchestrate/pods/container/test_container_pod.py:1-10]()

## Deployment Lifecycle Management

Jina-serve provides utilities for managing the lifecycle of deployments:

- **Starting/Stopping** - Through context managers or explicit start/stop methods
- **Health Checks** - Verify if deployments are responsive
- **Monitoring** - Collect metrics on performance 
- **Logging** - Configure log levels and output

```python
from jina import Deployment

# Using context manager (recommended)
with Deployment(uses='MyExecutor') as dep:
    # Deployment is started automatically
    # Do something with the deployment
    pass  # Deployment is closed automatically when exiting the context

# Manual management
dep = Deployment(uses='MyExecutor')
dep.start()  # Start explicitly
# Do something with the deployment
dep.close()  # Close explicitly
```

Sources: [jina/orchestrate/deployments/__init__.py:455-598](), [jina/orchestrate/pods/__init__.py:68-111]()

## Additional Resources

For more information on specific deployment targets and options, refer to:
- [Flow](#2.3) for Flow basics
- [Executor](#2.2) for creating Executors
- [Local Deployment](#5.1) for detailed local deployment options
- [Kubernetes Integration](#5.2) for more on Kubernetes deployments
- [Docker Compose Support](#5.3) for Docker Compose deployment
- [Jina Hub](#5.4) for using pre-built Executors

Sources: [README.md:180-199]()

---

# Page: Local Deployment

# Local Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [jina/orchestrate/deployments/__init__.py](jina/orchestrate/deployments/__init__.py)
- [jina/orchestrate/flow/base.py](jina/orchestrate/flow/base.py)
- [jina/orchestrate/pods/__init__.py](jina/orchestrate/pods/__init__.py)
- [jina/orchestrate/pods/container.py](jina/orchestrate/pods/container.py)
- [jina/orchestrate/pods/helper.py](jina/orchestrate/pods/helper.py)
- [jina/parsers/__init__.py](jina/parsers/__init__.py)
- [jina/parsers/flow.py](jina/parsers/flow.py)
- [jina/parsers/orchestrate/base.py](jina/parsers/orchestrate/base.py)
- [jina/parsers/orchestrate/pod.py](jina/parsers/orchestrate/pod.py)
- [jina/parsers/orchestrate/runtimes/container.py](jina/parsers/orchestrate/runtimes/container.py)
- [jina/parsers/orchestrate/runtimes/remote.py](jina/parsers/orchestrate/runtimes/remote.py)
- [jina/parsers/orchestrate/runtimes/worker.py](jina/parsers/orchestrate/runtimes/worker.py)
- [jina/serve/executors/__init__.py](jina/serve/executors/__init__.py)
- [jina_cli/autocomplete.py](jina_cli/autocomplete.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/instrumentation/conftest.py](tests/integration/instrumentation/conftest.py)
- [tests/unit/orchestrate/pods/container/test_container_pod.py](tests/unit/orchestrate/pods/container/test_container_pod.py)

</details>



This page explains how to deploy Jina components (Executors and Gateways) locally on a single machine. Local deployment is the simplest way to run Jina services and is ideal for development, testing, and small-scale applications. For information about cloud deployment options, see [Cloud Deployment](#5.4).

## Overview of Local Deployment

Local deployment in Jina refers to running Executors and Gateways directly on your local machine. This can be done using Python processes or Docker containers, with various scaling options available even on a single machine.

```mermaid
flowchart TD
    subgraph "Local Deployment Options"
        A["Python Process\n(Native)"] --> |"Simple setup"| C["Local Runtime"]
        B["Docker Container\n(Containerized)"] --> |"Isolated environment"| C
        C --> D["Deployment"]
        
        subgraph "Scaling Options"
            E["Replicas\n(Horizontal Scaling)"]
            F["Shards\n(Data Partitioning)"]
            G["Dynamic Batching\n(Request Aggregation)"]
        end
        
        D --> E
        D --> F
        D --> G
    end
```

Sources: [jina/orchestrate/flow/base.py:129-143](). [jina/orchestrate/deployments/__init__.py:142-546]()

## Deployment Architecture

In a local deployment, the architecture consists of the following key components:

```mermaid
flowchart TD
    subgraph "Local Deployment Architecture"
        Client["Client"] -->|"Sends requests"| Gateway["Gateway"]
        Gateway -->|"Routes requests"| Deployment["Deployment"]
        
        subgraph "Deployment"
            Head["Head Runtime"] -->|"Distributes work"| Worker1["Worker Runtime 1"]
            Head -->|"Distributes work"| Worker2["Worker Runtime 2"]
            Head -->|"Distributes work"| WorkerN["Worker Runtime N"]
        end
        
        Worker1 --> Executor1["Executor 1"]
        Worker2 --> Executor2["Executor 2"]
        WorkerN --> ExecutorN["Executor N"]
    end
```

Each component has a specific role:

- **Executor**: Contains your business logic for processing Documents
- **Runtime**: Manages the execution environment for the Executor
- **Deployment**: Manages a set of Pods that run in replicas
- **Pod**: Manages the lifecycle of a Runtime in a process or container
- **Gateway**: Entry point for client requests, routes to Deployments

Sources: [jina/orchestrate/deployments/__init__.py:142-546](). [jina/orchestrate/pods/__init__.py:22-351]()

## Deployment Configuration Options

Local deployments can be configured with many options to customize their behavior:

| Option | Description | Default |
|--------|-------------|---------|
| `name` | Name of the deployment | `executor` |
| `uses` | Executor configuration | `BaseExecutor` |
| `host` | Host address to bind to | `0.0.0.0` |
| `port` | Port to bind to | Random port |
| `protocol` | Communication protocol | `GRPC` |
| `replicas` | Number of replicas | `1` |
| `shards` | Number of shards | `1` |
| `workspace` | Working directory for I/O | Temp directory |
| `env` | Environment variables | None |
| `log_config` | Logging configuration | `default` |

Sources: [jina/parsers/orchestrate/pod.py:35-170](). [jina/parsers/orchestrate/base.py:11-169](). [jina/parsers/orchestrate/runtimes/worker.py:13-129]()

## Basic Local Deployment Methods

### Python API

The most common way to deploy locally is through the Python API:

```python
from jina import Deployment
from executor import MyExecutor

# Deploy a single Executor
dep = Deployment(uses=MyExecutor)
with dep:
    dep.block()  # Block until CTRL+C is pressed
```

You can also deploy using a Flow, which can contain multiple Deployments:

```python
from jina import Flow
from executor import MyExecutor

flow = Flow().add(uses=MyExecutor)
with flow:
    flow.block()
```

Sources: [README.md:82-90](). [README.md:114-125]()

### Command Line Interface

You can deploy from the command line:

```bash
# Deploy an Executor
jina deployment --uses executor.py --port 12345

# Deploy through a Flow
jina flow --uses flow.yml
```

Sources: [jina/parsers/__init__.py:44-61](). [jina/parsers/flow.py:54-68]()

### YAML Configuration

You can define deployments in YAML files:

```yaml
jtype: Deployment
with:
  uses: executor.py
  py_modules:
    - executor.py
  timeout_ready: -1
  port: 12345
```

Sources: [README.md:92-100]()

## Starting and Monitoring Local Deployments

When starting a local deployment, Jina follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Deployment
    participant Pod
    participant Runtime
    participant Executor

    User->>Deployment: start()
    Deployment->>Pod: start()
    Pod->>Runtime: run()
    Runtime->>Executor: load()
    Executor-->>Runtime: ready
    Runtime-->>Pod: set is_ready event
    Pod-->>Deployment: wait_start_success()
    Deployment-->>User: block() or return
```

Sources: [jina/orchestrate/pods/__init__.py:265-321](). [jina/orchestrate/deployments/__init__.py:556-607]()

### Monitoring and Logs

Local deployments emit logs that can be monitored:

```
INFO   executor0/rep-0@18328 ready and listening
INFO   gateway/rep-0@18329 ready and listening
```

You can control logging verbosity with the `--quiet` and `log_config` options.

Sources: [jina/orchestrate/pods/__init__.py:96-113]()

## Scaling Local Deployments

Even on a single machine, Jina supports several scaling options:

### Replicas

Replicas are identical copies of an Executor that run in parallel, enabling horizontal scaling:

```python
from jina import Deployment

dep = Deployment(uses='MyExecutor', replicas=3)
with dep:
    dep.block()
```

```yaml
jtype: Deployment
with:
  uses: MyExecutor
  replicas: 3
```

Sources: [jina/orchestrate/deployments/__init__.py:402-402](). [README.md:136-137]()

### Shards

Sharding distributes data across multiple Executors:

```python
from jina import Deployment

dep = Deployment(uses='MyExecutor', shards=3)
with dep:
    dep.block()
```

```yaml
jtype: Deployment
with:
  uses: MyExecutor
  shards: 3
```

Sources: [jina/orchestrate/deployments/__init__.py:405-405](). [README.md:138-138]()

### Dynamic Batching

Dynamic batching aggregates incoming requests to optimize throughput, especially for model inference:

```yaml
jtype: Deployment
with:
  uses: TextToImage
  uses_dynamic_batching:
    /default:
      preferred_batch_size: 10
      timeout: 200
```

Sources: [README.md:148-152]()

## Local Container Deployment

Instead of running natively in Python processes, you can deploy Executors in Docker containers locally:

```mermaid
flowchart TD
    subgraph "Local Container Deployment"
        Host["Host Machine"] -->|"Creates"| Container["Docker Container"]
        Container -->|"Runs"| Runtime["Worker Runtime"]
        Runtime -->|"Loads"| Executor["Executor"]
        
        subgraph "Network"
            Port["Exposed Port"] ---|"Maps to"| ContainerPort["Container Port"]
        end
        
        subgraph "Volumes"
            HostVol["Host Directory"] ---|"Mounts to"| ContainerVol["Container Directory"]
        end
    end
```

To run an Executor in a container:

```python
from jina import Deployment

dep = Deployment(uses='docker://my-executor:latest')
with dep:
    dep.block()
```

Or use the CLI:

```bash
jina deployment --uses docker://my-executor:latest
```

Sources: [jina/orchestrate/pods/container.py:30-309]()

### Container Configuration Options

| Option | Description |
|--------|-------------|
| `volumes` | Host directories to mount in the container |
| `entrypoint` | Override container entrypoint |
| `gpus` | GPU devices to make available |
| `docker_kwargs` | Additional Docker SDK arguments |
| `env` | Environment variables |

Sources: [jina/parsers/orchestrate/runtimes/container.py:9-92]()

## Local Development Workflow

A typical local development workflow looks like:

1. Develop your Executor code
2. Test it with a local Deployment
3. Scale with replicas/shards/batching as needed
4. Move to containerization for better isolation
5. When ready for production, transition to Docker Compose or Kubernetes

## Relationship to Other Deployment Options

Local deployment is the foundation of Jina's deployment options. As your needs grow, you can evolve to more sophisticated options:

```mermaid
flowchart LR
    A["Local Process\nDeployment"] -->|"Add isolation"| B["Local Container\nDeployment"]
    B -->|"Scale beyond\nsingle machine"| C["Docker Compose\nDeployment"]
    C -->|"Enterprise-grade\norchestration"| D["Kubernetes\nDeployment"]
    C -->|"Managed service"| E["Jina AI Cloud\nDeployment"]
```

Sources: [README.md:128-196]()

## Troubleshooting Local Deployments

Common issues with local deployments include:

- **Port conflicts**: Use the `--port` option to specify a different port
- **Resource limitations**: Monitor CPU/memory usage and adjust replicas/shards appropriately
- **Missing dependencies**: Install requirements with `--install-requirements`
- **Slow startup**: Increase `--timeout-ready` for resource-intensive Executors

Sources: [jina/orchestrate/pods/__init__.py:169-179](). [jina/parsers/orchestrate/pod.py:150-160]()

## Best Practices

- Start with simple, non-containerized deployments during early development
- Use containerization when your Executor has complex dependencies
- Set appropriate timeouts for your workload
- Configure logging appropriately for your environment
- Consider monitoring with Prometheus by enabling the `--monitoring` flag

Sources: [jina/parsers/orchestrate/pod.py:228-241]()

---

# Page: Kubernetes Integration

# Kubernetes Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jina/orchestrate/deployments/config/docker_compose.py](jina/orchestrate/deployments/config/docker_compose.py)
- [jina/orchestrate/deployments/config/helper.py](jina/orchestrate/deployments/config/helper.py)
- [jina/orchestrate/deployments/config/k8s.py](jina/orchestrate/deployments/config/k8s.py)
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py](jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py)
- [jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py](jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py)
- [jina/resources/base-gateway/config.yml](jina/resources/base-gateway/config.yml)
- [jina_cli/__init__.py](jina_cli/__init__.py)
- [tests/integration/hub_usage/test_hub_usage.py](tests/integration/hub_usage/test_hub_usage.py)
- [tests/k8s/conftest.py](tests/k8s/conftest.py)
- [tests/k8s/test_k8s_deployment.py](tests/k8s/test_k8s_deployment.py)
- [tests/k8s/test_k8s_failures.py](tests/k8s/test_k8s_failures.py)
- [tests/k8s/test_k8s_flow.py](tests/k8s/test_k8s_flow.py)
- [tests/unit/orchestrate/deployments/config/test_docker_compose_pod_config.py](tests/unit/orchestrate/deployments/config/test_docker_compose_pod_config.py)
- [tests/unit/orchestrate/deployments/config/test_helper.py](tests/unit/orchestrate/deployments/config/test_helper.py)
- [tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py](tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py](tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py](tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py)
- [tests/unit/orchestrate/pods/test_pod_factory.py](tests/unit/orchestrate/pods/test_pod_factory.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



This documentation explains how to deploy Jina Flows and Deployments to Kubernetes clusters. It covers the architecture, deployment workflow, and advanced features of Jina's Kubernetes integration.

For information about running Jina locally, see [Local Deployment](#5.1). For Docker Compose deployment, see [Docker Compose Support](#5.3).

## Architecture

When deploying a Jina Flow to Kubernetes, each component (Gateway, Executor) is converted to Kubernetes resources. The `K8sDeploymentConfig` class handles this conversion process.

### Component Mapping

```mermaid
graph TD
    subgraph "Jina Components"
        JFlow["Flow"]
        JGateway["Gateway"]
        JExecutor["Executor"]
        JShardedExecutor["Sharded Executor"]
        JHeadRuntime["Head Runtime"]
        JWorkerRuntime["Worker Runtime"]
    end

    subgraph "Kubernetes Resources"
        KConfigMap["ConfigMap"]
        KService["Service"]
        KDeployment["Deployment"]
        KStatefulSet["StatefulSet"]
    end

    JFlow --> JGateway
    JFlow --> JExecutor
    JFlow --> JShardedExecutor
    JShardedExecutor --> JHeadRuntime
    JShardedExecutor --> JWorkerRuntime

    JGateway --> KConfigMap
    JGateway --> KService
    JGateway --> KDeployment

    JExecutor --> KConfigMap
    JExecutor --> KService
    JExecutor --> KDeployment

    JHeadRuntime --> KConfigMap
    JHeadRuntime --> KService
    JHeadRuntime --> KDeployment

    JWorkerRuntime --> KConfigMap
    JWorkerRuntime --> KService
    JWorkerRuntime --> |non-volume| KDeployment
    JWorkerRuntime --> |with volume| KStatefulSet
```

Sources: 
- [jina/orchestrate/deployments/config/k8s.py]()
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py]()

### Resource Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant Flow
    participant K8sDeploymentConfig
    participant k8slib

    User->>Flow: Create Flow
    User->>Flow: Add Executors
    User->>Flow: flow.to_kubernetes_yaml(output_path, namespace)
    Flow->>K8sDeploymentConfig: Create config for each component
    K8sDeploymentConfig->>K8sDeploymentConfig: Process args
    K8sDeploymentConfig->>k8slib: Generate YAML templates
    k8slib-->>K8sDeploymentConfig: Return YAML templates
    K8sDeploymentConfig-->>Flow: Return YAML files
    Flow-->>User: Write YAML files to output_path
    User->>User: kubectl apply -f output_path
```

Sources:
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py]()

## Deployment Workflow

### 1. Create a Flow

First, create a Flow with Executors:

```python
from jina import Flow

flow = (
    Flow(name='my-flow', protocol='http')
    .add(name='encoder', uses='docker://encoder-image', replicas=2)
    .add(name='indexer', uses='docker://indexer-image', shards=2)
)
```

### 2. Generate Kubernetes YAML

Use the `to_kubernetes_yaml` method to generate Kubernetes YAML files:

```python
flow.to_kubernetes_yaml(
    output_base_path='./k8s-yaml',
    k8s_namespace='my-namespace'
)
```

This generates YAML files for each component in the Flow:

```
k8s-yaml/
├── gateway/
│   └── gateway.yml
├── encoder/
│   └── encoder.yml
└── indexer/
    ├── indexer-head.yml
    ├── indexer-0.yml
    └── indexer-1.yml
```

Sources:
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py:14-63]()

### 3. Apply YAML to Kubernetes

Apply the generated YAML files to your Kubernetes cluster:

```bash
kubectl apply -f ./k8s-yaml
```

Or apply each component separately:

```bash
kubectl apply -f ./k8s-yaml/gateway/
kubectl apply -f ./k8s-yaml/encoder/
kubectl apply -f ./k8s-yaml/indexer/
```

Sources:
- [tests/k8s/test_k8s_flow.py:26-121]()

### 4. Interact with the Deployed Flow

Use port forwarding to interact with the deployed Flow:

```bash
kubectl port-forward svc/gateway 8080:8080 -n my-namespace
```

Then, use the Jina Client to send requests:

```python
from jina import Client, Document

client = Client(host='localhost', port=8080)
response = client.post('/search', inputs=[Document(text='Hello, Kubernetes!')])
```

Sources:
- [tests/k8s/test_k8s_flow.py:124-159]()

## Advanced Features

### Sharding and Replication

Jina's Kubernetes integration supports sharding for data partitioning and replication for load balancing:

```python
flow.add(
    name='indexer',
    uses='docker://indexer-image',
    shards=2,  # Data partitioning
    replicas=3  # Load balancing
)
```

When a Deployment has shards, a Head Deployment is created to coordinate the shards:

```mermaid
graph TD
    subgraph "Logical View"
        Gateway["Gateway"]
        IndexerHead["Indexer Head"]
        Indexer0["Indexer Shard 0"]
        Indexer1["Indexer Shard 1"]
        Indexer0Rep0["Replica 0-0"]
        Indexer0Rep1["Replica 0-1"]
        Indexer1Rep0["Replica 1-0"]
        Indexer1Rep1["Replica 1-1"]
    end

    Gateway --> IndexerHead
    IndexerHead --> Indexer0
    IndexerHead --> Indexer1
    Indexer0 --> Indexer0Rep0
    Indexer0 --> Indexer0Rep1
    Indexer1 --> Indexer1Rep0
    Indexer1 --> Indexer1Rep1
```

Sources:
- [jina/orchestrate/deployments/config/k8s.py:249-316]()
- [tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py:31-94]()

### Environment Variables

You can pass environment variables to containers:

```python
flow.add(
    name='encoder',
    uses='docker://encoder-image',
    env={'MODEL_PATH': '/models/encoder'}
)
```

These environment variables are passed to the containers through Kubernetes ConfigMaps.

Sources:
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py:198-212]()
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py:88-94]()

### Secrets

For sensitive information, use Kubernetes secrets:

```python
flow.add(
    name='encoder',
    uses='docker://encoder-image',
    env_from_secret={
        'API_KEY': {'name': 'my-secret', 'key': 'api-key'}
    }
)
```

This allows you to reference existing Kubernetes secrets in your cluster.

Sources:
- [jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py:33-35]()
- [jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py:88-97]()
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py:36-42]()

### GPU Support

Request GPU resources for your Deployments:

```python
flow.add(
    name='encoder',
    uses='docker://encoder-image',
    gpus=1  # Request 1 GPU
)
```

This adds appropriate resource requests for GPUs in the Kubernetes Deployment.

Sources:
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py:123-124]()
- [jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py:70-77]()
- [tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py:243-266]()

### Volume Mounting

Mount volumes for persistent storage:

```python
flow.add(
    name='indexer',
    uses='docker://indexer-image',
    volumes=['host-path:/container-path']
)
```

When volumes are specified, Jina creates a StatefulSet instead of a Deployment to ensure volume persistence.

Sources:
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py:132-149]()
- [tests/k8s/test_k8s_flow.py:207-212]()

### Image Pull Secrets

Specify image pull secrets for private registries:

```python
flow.add(
    name='encoder',
    uses='docker://encoder-image',
    image_pull_secrets=['my-registry-secret']
)
```

This allows pulling images from private container registries.

Sources:
- [jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py:34-36]()
- [jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py:100-104]()
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py:27-42]()

### Multi-Protocol Support

Expose your Flow on multiple protocols:

```python
flow = Flow(name='my-flow', protocol=['grpc', 'http', 'websocket'])
```

This creates multiple Kubernetes Services, one for each protocol.

Sources:
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py:72-75]()
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py:183-196]()
- [tests/k8s/test_k8s_deployment.py:208-267]()

## Handling Failures

Jina's Kubernetes integration leverages Kubernetes' self-healing capabilities:

- When a pod fails, Kubernetes automatically restarts it
- Deployments can be scaled up and down
- Replicas provide redundancy for higher availability

The system has been tested with various failure scenarios including:
- Scaling deployments up and down
- Restarting pods
- Deleting pods
- Network failures

Sources:
- [tests/k8s/test_k8s_failures.py:19-125]()

## Generated Kubernetes Resources

For each component in a Flow, the following Kubernetes resources are generated:

| Resource Type | Purpose |
|---------------|---------|
| ConfigMap | Store environment variables and configuration |
| Service | Provide networking between components |
| Deployment | Run and manage the component containers |
| StatefulSet | Used for components with persistent volumes |

A typical Kubernetes resource structure looks like this:

```mermaid
graph TD
    subgraph "Gateway"
        GatewayConfigMap["ConfigMap"]
        GatewayService["Service"]
        GatewayDeployment["Deployment"]
    end
    
    subgraph "Executor"
        ExecutorConfigMap["ConfigMap"]
        ExecutorService["Service"]
        ExecutorDeployment["Deployment/StatefulSet"]
    end
    
    subgraph "Sharded Executor"
        HeadConfigMap["Head ConfigMap"]
        HeadService["Head Service"]
        HeadDeployment["Head Deployment"]
        
        Shard0ConfigMap["Shard-0 ConfigMap"]
        Shard0Service["Shard-0 Service"]
        Shard0Deployment["Shard-0 Deployment"]
        
        Shard1ConfigMap["Shard-1 ConfigMap"]
        Shard1Service["Shard-1 Service"]
        Shard1Deployment["Shard-1 Deployment"]
    end
```

Sources:
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py:13-221]()

## Limitations and Considerations

- **External Executors**: External Executors are ignored in Kubernetes-based Flows
- **Containerized Images**: All Executors must use containerized images (`docker://` or `jinaai+docker://`)
- **Networking**: Communication between components uses Kubernetes Services
- **Default Port**: The default port for gRPC communication is 8080 (defined as `GrpcConnectionPool.K8S_PORT`)
- **Head-Worker Architecture**: For sharded Deployments, a head Deployment coordinates the worker pods

Sources:
- [jina/orchestrate/deployments/config/k8s.py:203-209]()
- [jina/orchestrate/deployments/config/helper.py:149-176]()
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py:645-650]()

---

# Page: Docker Compose Support

# Docker Compose Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jina/orchestrate/deployments/config/docker_compose.py](jina/orchestrate/deployments/config/docker_compose.py)
- [jina/orchestrate/deployments/config/helper.py](jina/orchestrate/deployments/config/helper.py)
- [jina/orchestrate/deployments/config/k8s.py](jina/orchestrate/deployments/config/k8s.py)
- [jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py](jina/orchestrate/deployments/config/k8slib/kubernetes_deployment.py)
- [jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py](jina/orchestrate/deployments/config/k8slib/kubernetes_tools.py)
- [jina/resources/base-gateway/config.yml](jina/resources/base-gateway/config.yml)
- [jina_cli/__init__.py](jina_cli/__init__.py)
- [tests/integration/hub_usage/test_hub_usage.py](tests/integration/hub_usage/test_hub_usage.py)
- [tests/k8s/conftest.py](tests/k8s/conftest.py)
- [tests/k8s/test_k8s_deployment.py](tests/k8s/test_k8s_deployment.py)
- [tests/k8s/test_k8s_failures.py](tests/k8s/test_k8s_failures.py)
- [tests/k8s/test_k8s_flow.py](tests/k8s/test_k8s_flow.py)
- [tests/unit/orchestrate/deployments/config/test_docker_compose_pod_config.py](tests/unit/orchestrate/deployments/config/test_docker_compose_pod_config.py)
- [tests/unit/orchestrate/deployments/config/test_helper.py](tests/unit/orchestrate/deployments/config/test_helper.py)
- [tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py](tests/unit/orchestrate/deployments/config/test_k8s_deployment_config.py)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py](tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py](tests/unit/orchestrate/flow/flow-construct/test_flow_to_k8s_yaml.py)
- [tests/unit/orchestrate/pods/test_pod_factory.py](tests/unit/orchestrate/pods/test_pod_factory.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



Docker Compose Support in Jina provides a way to convert Flows and Deployments into multi-container Docker applications defined using Docker Compose YAML. This feature enables developers to easily deploy Jina applications in containerized environments without the complexity of Kubernetes. For Kubernetes-based deployments, see [Kubernetes Integration](#5.2).

## Overview

The Docker Compose support in Jina converts Flow and Deployment configurations into Docker Compose YAML files that define services, networks, and volumes. This allows for:

1. Containerized deployment of Jina applications
2. Simplified orchestration of multiple Executors
3. Support for sharding and replication
4. GPU resource allocation
5. Volume persistence for stateful Executors

```mermaid
graph TD
    subgraph "Deployment Options"
        Local["Local Deployment"]
        DockerCompose["Docker Compose"]
        K8s["Kubernetes"]
        JCloud["Jina AI Cloud"]
    end
    
    Flow["Flow"] --> Local
    Flow --> DockerCompose
    Flow --> K8s
    Flow --> JCloud
    
    Deployment["Deployment"] --> Local
    Deployment --> DockerCompose
    Deployment --> K8s
    Deployment --> JCloud
    
    DockerCompose --> DockerComposeConfig["DockerComposeConfig"]
    K8s --> K8sDeploymentConfig["K8sDeploymentConfig"]
```

Sources:
- [jina/orchestrate/deployments/config/docker_compose.py:29-437]()
- [jina/orchestrate/deployments/config/k8s.py:26-348]()

## Architecture

The Docker Compose support in Jina is built around two main classes:

1. `DockerComposeConfig`: Converts Jina Deployment configurations to Docker Compose configurations
2. `_DockerComposeService`: Nested class that handles service-specific configurations

```mermaid
classDiagram
    class DockerComposeConfig {
        +__init__(args, deployments_addresses)
        +to_docker_compose_config()
        -_get_services_args(args)
    }
    
    class _DockerComposeService {
        +__init__(name, version, pod_type, jina_deployment_name, shard_id, common_args, service_args, deployments_addresses)
        +get_gateway_config()
        +get_runtime_config()
        -_get_container_args(cargs)
        -_update_config_with_volumes(config, auto_volume)
    }
    
    DockerComposeConfig --> "_DockerComposeService: Creates"
    DockerComposeConfig --> "head_service: _DockerComposeService"
    DockerComposeConfig --> "uses_before_service: _DockerComposeService"
    DockerComposeConfig --> "uses_after_service: _DockerComposeService"
    DockerComposeConfig --> "worker_services: List[_DockerComposeService]"
```

Sources:
- [jina/orchestrate/deployments/config/docker_compose.py:29-212]()
- [jina/orchestrate/deployments/config/docker_compose.py:34-212]()

## Configuration Generation Process

When converting a Flow or Deployment to Docker Compose, the following process occurs:

1. Flow/Deployment invokes `to_docker_compose_yaml()`
2. For each Deployment in the Flow, a `DockerComposeConfig` is created
3. The `DockerComposeConfig` creates `_DockerComposeService` instances for:
   - Gateway (if this is a Flow)
   - Head runtime (if sharded)
   - Uses-before Executor (if specified)
   - Uses-after Executor (if specified)
   - Worker Executors (one per shard)
4. Each service generates its config using `get_gateway_config()` or `get_runtime_config()`
5. Configurations are combined into a single Docker Compose YAML

```mermaid
sequenceDiagram
    participant User
    participant Flow
    participant DockerComposeConfig
    participant _DockerComposeService
    
    User->>Flow: flow.to_docker_compose_yaml()
    Flow->>DockerComposeConfig: Create for each Deployment
    DockerComposeConfig->>_DockerComposeService: Create for each service component
    _DockerComposeService-->>DockerComposeConfig: Return service configs
    DockerComposeConfig-->>Flow: Return Docker Compose configs
    Flow->>User: Write YAML file
```

Sources:
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py:14-90]()
- [jina/orchestrate/deployments/config/docker_compose.py:389-436]()

## Docker Compose YAML Structure

The generated Docker Compose YAML includes:

- **version**: Set to '3.3'
- **services**: One service per component (Gateway, Executors)
- **networks**: A bridge network for component communication
- **volumes**: (Optional) For persistent storage

### Service Configuration

Each service in the Docker Compose file includes:

| Field | Description |
| ----- | ----------- |
| `image` | Docker image for the service |
| `entrypoint` | Command to run (usually `["jina"]`) |
| `command` | Arguments to the entrypoint (e.g., `["gateway", "--port", "8080"]`) |
| `expose` | Ports exposed by the container |
| `ports` | Port mappings between host and container |
| `healthcheck` | Health checking configuration |
| `environment` | Environment variables |
| `volumes` | (Optional) Volume mappings |
| `deploy` | (Optional) Resource constraints (e.g., GPUs) |

### Example YAML Structure

```yaml
version: '3.3'
services:
  gateway:
    image: jinaai/jina:latest
    entrypoint: ["jina"]
    command: ["gateway", "--port", "8080", ...]
    expose: [8080]
    ports: ["8080:8080"]
    healthcheck:
      test: jina ping gateway grpc://127.0.0.1:8080
      interval: 2s
    environment:
      - JINA_LOG_LEVEL=INFO
  
  executor0:
    image: my-executor:latest
    entrypoint: ["jina"]
    command: ["executor", "--name", "executor0", ...]
    healthcheck:
      test: jina ping executor 127.0.0.1:8081
      interval: 2s
    environment:
      - JINA_LOG_LEVEL=INFO

networks:
  jina-network:
    driver: bridge
```

Sources:
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py:39-42]()
- [jina/orchestrate/deployments/config/docker_compose.py:94-114]() (Gateway config)
- [jina/orchestrate/deployments/config/docker_compose.py:148-202]() (Executor config)

## Key Features

### Service Types

Docker Compose support handles different service types:

1. **Gateway**: Routes requests to Executors
2. **Head Runtime**: Manages sharded Executors
3. **Worker Executor**: Processes requests
4. **Uses-Before/After Executors**: Pre/post-processing Executors

### Sharding and Replication

Sharding distributes data across multiple instances, while replication runs multiple identical instances for scaling:

```mermaid
graph TD
    subgraph "Flow with Shards and Replicas"
        Gateway --> HeadRuntime
        HeadRuntime --> Shard0["Shard-0"]
        HeadRuntime --> Shard1["Shard-1"]
        
        Shard0 --> Replica00["Replica-0-0"]
        Shard0 --> Replica01["Replica-0-1"]
        
        Shard1 --> Replica10["Replica-1-0"]
        Shard1 --> Replica11["Replica-1-1"]
    end
```

When sharding is used:
- A head service is created to manage connections
- Each shard gets its own service
- For replicas, multiple instances of each shard service are created

Sources:
- [jina/orchestrate/deployments/config/docker_compose.py:287-324]() (Sharding configuration)
- [jina/orchestrate/deployments/config/docker_compose.py:427-435]() (Replica handling)

### Volume Management

Docker Compose support handles volumes in two ways:

1. **Automatic Volume Creation**: By default, a volume is created for each Executor to persist data
2. **Custom Volumes**: You can specify custom volumes using the `volumes` parameter

The volume configuration is handled by:

```python
def _update_config_with_volumes(self, config, auto_volume=True):
    # If custom volumes provided, use them
    if self.service_args.volumes:
        config['volumes'] = self.service_args.volumes
        return config

    # Otherwise create default volume if auto_volume is True
    if auto_volume:
        generated_volumes, workspace_in_container = generate_default_volume_and_workspace(
            workspace_id=self.service_args.workspace_id
        )
        config['volumes'] = generated_volumes
        if '--workspace' not in config['command']:
            config['command'].append('--workspace')
            config['command'].append(workspace_in_container)
    return config
```

You can disable automatic volume creation using `disable_auto_volume=True` when creating a Flow or Deployment.

Sources:
- [jina/orchestrate/deployments/config/docker_compose.py:125-147]()
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py:313-393]()

### GPU Support

Docker Compose support allows you to allocate GPUs to Executors:

```python
if cargs.gpus:
    try:
        count = int(cargs.gpus)
    except ValueError:
        count = cargs.gpus

    config['deploy'] = {
        'resources': {
            'reservations': {
                'devices': [
                    {
                        'driver': 'nvidia',
                        'count': count,
                        'capabilities': ['gpu'],
                    }
                ]
            }
        }
    }
```

You can specify GPU requirements using the `gpus` parameter when adding an Executor to a Flow.

Sources:
- [jina/orchestrate/deployments/config/docker_compose.py:175-193]()
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py:395-419]()

## Usage Examples

### Basic Flow to Docker Compose

```python
from jina import Flow

flow = (
    Flow(name='basic-flow')
    .add(name='executor0', uses='docker://my-executor:latest')
)

# Generate Docker Compose YAML
flow.to_docker_compose_yaml(output_path='docker-compose.yml')
```

### Flow with Shards and Replicas

```python
from jina import Flow

flow = (
    Flow(name='advanced-flow')
    .add(
        name='encoder',
        uses='docker://encoder:latest',
        shards=2,
        replicas=3
    )
    .add(
        name='indexer',
        uses='docker://indexer:latest',
        uses_with={'param': 'value'},
        needs='encoder'
    )
)

# Generate Docker Compose YAML
flow.to_docker_compose_yaml(output_path='docker-compose.yml')
```

### Flow with Custom Volumes and GPUs

```python
from jina import Flow

flow = (
    Flow(name='gpu-flow')
    .add(
        name='encoder',
        uses='docker://encoder:latest',
        volumes='my/host/path:/container/path',
        gpus=1
    )
)

# Generate Docker Compose YAML
flow.to_docker_compose_yaml(output_path='docker-compose.yml')
```

Sources:
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py:14-302]()
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py:313-393]() (Volumes)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py:395-419]() (GPUs)

## Limitations and Requirements

1. **Containerized Executors**: All Executors must be containerized (either as Docker images or Hub Executors)
2. **Docker Compose Version**: Requires Docker Compose version 3.3 or later
3. **GPU Support**: For GPU support, requires Docker with NVIDIA container runtime

If you attempt to use a non-containerized Executor, you'll get a `NoContainerizedError`:

```python
from jina.excepts import NoContainerizedError

if not validate_uses(args.uses):
    raise NoContainerizedError(
        f'Executor "{args.uses}" is not valid to be used in docker-compose. '
        'You need to use a containerized Executor. You may check `jina hub --help` to see how Jina Hub can help you building containerized Executors.'
    )
```

Sources:
- [jina/orchestrate/deployments/config/docker_compose.py:217-221]()
- [jina/orchestrate/deployments/config/helper.py:149-176]() (Validates containerized Executors)
- [tests/unit/orchestrate/flow/flow-construct/test_flow_to_docker_compose_yaml.py:305-310]() (Error handling)

## Relationship with Other Deployment Methods

Docker Compose is one of several deployment options in Jina:

| Deployment Method | Use Case | Complexity | Scalability |
| ----------------- | -------- | ---------- | ----------- |
| Local | Development, testing | Low | Limited |
| Docker Compose | Development, small deployments | Medium | Medium |
| Kubernetes | Production, large-scale deployments | High | High |
| Jina AI Cloud | Managed production deployments | Low (for users) | High |

The Docker Compose support shares some code with the Kubernetes support, including helper functions for resolving image names, validating Executors, and converting deployment names to compatible formats.

Sources:
- [jina/orchestrate/deployments/config/helper.py:18-42]() (Image resolution)
- [jina/orchestrate/deployments/config/helper.py:71-77]() (Name conversion)
- [jina/orchestrate/deployments/config/helper.py:149-176]() (Validation)

---

# Page: Jina Hub

# Jina Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [jina/resources/Python.gitignore](jina/resources/Python.gitignore)

</details>



Jina Hub is a centralized registry for sharing, discovering, and using Executors within the Jina ecosystem. It functions similarly to Docker Hub, but specifically for Jina Executors, allowing developers to package, version, and distribute their AI components. This document explains how to use Jina Hub to share your Executors and integrate pre-built Executors into your applications.

For information about deploying executors using Kubernetes or Docker Compose, see [Kubernetes Integration](#5.2) and [Docker Compose Support](#5.3).

## Architecture and Purpose

Jina Hub serves as a bridge between Executor developers and users, facilitating the sharing and reuse of Executors across different applications and deployment environments.

```mermaid
graph TD
    subgraph "Jina_Hub_System"
        Registry["Hub_Registry"]
        PushAPI["Hub_Push_API"]
        PullAPI["Hub_Pull_API"]
    end
    
    subgraph "Developer_Side"
        ExecutorCode["Executor_Code"]
        Config["config.yml"]
        Requirements["requirements.txt"]
        PushCmd["jina_hub_push_command"]
    end
    
    subgraph "User_Side"
        Flow["Flow"]
        Deployment["Deployment"]
        HubReference["jinahub://ExecutorName"]
    end
    
    ExecutorCode --> PushCmd
    Config --> PushCmd
    Requirements --> PushCmd
    PushCmd --> PushAPI
    PushAPI --> Registry
    Registry --> PullAPI
    PullAPI --> HubReference
    HubReference --> Flow
    HubReference --> Deployment
```

The diagram illustrates how Jina Hub connects Executor developers with users:
- Developers package and push their Executors to the Hub registry
- Users reference these Executors directly in their Flows or Deployments
- Jina automatically handles pulling the Executors when needed

Sources: [README.md:14](), [README.md:158-180]()

## Pushing Executors to Jina Hub

To share an Executor on Jina Hub, follow these steps:

### 1. Structure your Executor

Organize your Executor code into a directory with the following structure:

```
TextToImage/
├── executor.py      # Contains your Executor class
├── config.yml       # Configuration for the Hub
├── requirements.txt # Dependencies needed by your Executor
```

### 2. Configure with config.yml

Create a `config.yml` file that defines your Executor's metadata:

```yaml
# config.yml
jtype: TextToImage
py_modules:
 - executor.py
metas:
 name: TextToImage
 description: Text to Image generation Executor
```

### 3. Push to Hub

Use the `jina hub push` command to publish your Executor to Jina Hub:

```bash
jina hub push TextToImage
```

This command containerizes your Executor and pushes it to the Jina Hub registry, making it available for others to use.

Sources: [README.md:158-180]()

## Using Hub Executors

Once an Executor is published to Jina Hub, it can be used in various ways within the Jina ecosystem.

### Referencing in Flows and Deployments

You can reference Hub Executors directly in your Flow or Deployment using the `jinahub://` prefix:

```python
from jina import Flow

# Using a Hub Executor in a Flow
flow = Flow().add(uses='jinahub://TextToImage')

# Using a Hub Executor in a Deployment
from jina import Deployment
dep = Deployment(uses='jinahub://TextToImage', timeout_ready=-1)
```

### Integration with Deployment Environments

Hub Executors work seamlessly across different deployment environments:

```mermaid
graph TD
    Hub["Jina_Hub"]
    
    subgraph "Local_Development"
        LocalFlow["Flow"]
        LocalDep["Deployment"]
    end
    
    subgraph "Deployment_Environments"
        Docker["Docker_Compose"]
        K8s["Kubernetes"]
        JCloud["Jina_AI_Cloud"]
    end
    
    Hub -->|"pull"| LocalFlow
    Hub -->|"pull"| LocalDep
    Hub -->|"pull"| Docker
    Hub -->|"pull"| K8s
    Hub -->|"pull"| JCloud
    
    LocalFlow -->|"export"| Docker
    LocalFlow -->|"export"| K8s
    LocalFlow -->|"deploy"| JCloud
```

This diagram shows how Hub Executors can be used consistently across different environments:
- Local development with Flows and Deployments
- Docker Compose deployments via `jina export docker-compose`
- Kubernetes deployments via `jina export kubernetes`
- Direct deployment to Jina AI Cloud with `jina cloud deploy`

Sources: [README.md:182-199]()

## Executor Lifecycle with Jina Hub

The following diagram illustrates the typical lifecycle of an Executor from development to deployment:

```mermaid
sequenceDiagram
    participant Developer
    participant Hub as "Jina_Hub"
    participant User
    participant Deployment
    
    Developer->>Developer: Create_Executor_code
    Developer->>Developer: Configure_with_config.yml
    Developer->>Developer: Add_requirements.txt
    Developer->>Hub: jina_hub_push
    Hub->>Hub: Register_and_containerize
    
    User->>User: Create_Flow_or_Deployment
    User->>User: Reference_with_jinahub://ExecutorName
    User->>Hub: Auto_pull_on_first_use
    Hub->>User: Provide_containerized_Executor
    User->>Deployment: Deploy_application
```

This workflow demonstrates how Jina Hub streamlines the sharing and reuse of Executors across the development and deployment process.

Sources: [README.md:158-199]()

## Integration with Jina Ecosystem

Jina Hub is deeply integrated with the overall Jina architecture:

```mermaid
graph TD
    subgraph "Data_Layer"
        BaseDoc["BaseDoc"]
        DocList["DocList"]
    end
    
    subgraph "Serving_Layer"
        Executor["Executor"]
        RequestHandler["RequestHandler"]
    end
    
    subgraph "Orchestration_Layer"
        Flow["Flow"]
        Deployment["Deployment"]
        Gateway["Gateway"]
    end
    
    subgraph "Hub_Layer"
        JinaHub["Jina_Hub"]
    end
    
    subgraph "Deployment_Options"
        Local["Local"]
        Docker["Docker"]
        K8s["Kubernetes"]
        JCloud["Jina_AI_Cloud"]
    end
    
    BaseDoc --> DocList
    DocList --> Executor
    Executor --> JinaHub
    JinaHub --> Flow
    JinaHub --> Deployment
    Flow --> Gateway
    Deployment --> Gateway
    
    Flow --> Local
    Flow --> Docker
    Flow --> K8s
    Flow --> JCloud
```

This diagram demonstrates how Jina Hub connects the Executor components with the orchestration layer (Flows and Deployments), enabling seamless sharing and reuse across the entire Jina ecosystem.

Sources: [README.md:14](), [README.md:158-199]()

## Best Practices for Hub Executors

### Structure and Documentation

1. **Include complete requirements**: Ensure all dependencies are listed in `requirements.txt`
2. **Document thoroughly**: Provide clear descriptions in `config.yml` and docstrings in your code
3. **Follow naming conventions**: Use descriptive names for your Executors that reflect their functionality

### Versioning

While not explicitly mentioned in the documentation, following standard versioning practices is recommended:

1. Use semantic versioning (MAJOR.MINOR.PATCH) for your Executors
2. Document breaking changes between versions
3. Tag releases when pushing to Hub

## Summary

Jina Hub is a core component of the Jina ecosystem that enables the sharing and discovery of Executors. By providing a standardized way to package, distribute, and use Executors, it facilitates collaboration and reuse across the community. The simple push/pull mechanism allows developers to easily share their Executors and leverage work done by others, accelerating the development of AI applications.

Sources: [README.md:14](), [README.md:158-199]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CLA.md](.github/CLA.md)
- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/images/meetup.svg](.github/images/meetup.svg)
- [.github/workflows/autocommit.yml](.github/workflows/autocommit.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci-no-code-related.yml](.github/workflows/ci-no-code-related.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/commit-lint.yml](.github/workflows/commit-lint.yml)
- [.github/workflows/force-docker-build.yml](.github/workflows/force-docker-build.yml)
- [.github/workflows/force-docs-build.yml](.github/workflows/force-docs-build.yml)
- [.github/workflows/force-release.yml](.github/workflows/force-release.yml)
- [.github/workflows/hacktoberfest.yml](.github/workflows/hacktoberfest.yml)
- [.github/workflows/label-pr.yml](.github/workflows/label-pr.yml)
- [.github/workflows/nightly-tests.yml](.github/workflows/nightly-tests.yml)
- [.github/workflows/tag.yml](.github/workflows/tag.yml)
- [.github/workflows/update-announcement.yml](.github/workflows/update-announcement.yml)
- [Dockerfiles/debianx.Dockerfile](Dockerfiles/debianx.Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [RELEASE.md](RELEASE.md)
- [conda/meta.yaml](conda/meta.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/_static/main.css](docs/_static/main.css)
- [docs/_templates/page.html](docs/_templates/page.html)
- [docs/_templates/sidebar/brand.html](docs/_templates/sidebar/brand.html)
- [docs/cli/index.rst](docs/cli/index.rst)
- [docs/conf.py](docs/conf.py)
- [docs/jina-ai-cloud/login.md](docs/jina-ai-cloud/login.md)
- [docs/makedoc.sh](docs/makedoc.sh)
- [docs/requirements.txt](docs/requirements.txt)
- [jina/parsers/base.py](jina/parsers/base.py)
- [jina_cli/export.py](jina_cli/export.py)
- [scripts/announcement.py](scripts/announcement.py)
- [scripts/create-conda-recipe.py](scripts/create-conda-recipe.py)
- [scripts/prepend_version_json.py](scripts/prepend_version_json.py)
- [scripts/release.sh](scripts/release.sh)
- [setup.py](setup.py)

</details>



This page provides a comprehensive overview of the development infrastructure used in the Jina-serve repository. It covers the tooling, automation, and processes that support the development lifecycle, including CI/CD pipelines, documentation systems, package distribution mechanisms, and helper utilities.

For information about deployment and runtime environments, see [Deployment & Orchestration](#5).

## CI/CD Pipelines

Jina-serve employs a robust continuous integration and continuous deployment pipeline implemented using GitHub Actions. These pipelines automate testing, building, and deployment processes.

### Continuous Integration Pipeline

The CI pipeline is triggered on every pull request and performs a series of checks and tests to ensure code quality and compatibility.

```mermaid
flowchart TD
    PR["Pull Request"] --> Lint["Lint Checks"]
    Lint --> DocString["Docstring Checks"]
    DocString --> CodeFormat["Code Format"]
    CodeFormat --> Tests["Run Tests"]
    Tests --> Build["Build Wheels"]
    
    Tests --> K8sTest["Kubernetes Tests"]
    Tests --> DockerTest["Docker Tests"]
    Tests --> ImportTest["Import Compatibility"]
    
    subgraph "Core Tests"
        CoreTest["Core Tests"]
        DocV2Test["DocArray V2 Tests"]
        StatefulTest["Stateful Tests"]
    end
    
    Tests --> CoreTest
    Tests --> DocV2Test
    Tests --> StatefulTest
```

Sources: [.github/workflows/ci.yml:1-757]()

Key aspects of the CI pipeline:

1. **Code Quality Checks**:
   - Commit message linting
   - Flake8 for Python code linting
   - Docstring validation
   - Black code formatting checks

2. **Testing**:
   - Core unit and integration tests
   - Platform-specific tests (Kubernetes, Docker)
   - Cross-version compatibility tests
   - Import tests

3. **Build Verification**:
   - Wheel building for multiple Python versions
   - Multi-architecture builds (amd64, arm64)

### Continuous Deployment Pipeline

The CD pipeline is triggered on merges to the master branch and handles the automated release of development builds, documentation updates, and container images.

```mermaid
flowchart TD
    MergeMaster["Merge to Master"] --> SchemaUpdate["Update API Schema"]
    SchemaUpdate --> DockerUpdate["Update Docker Images"]
    DockerUpdate --> DevRelease["Dev Release to PyPI"]
    SchemaUpdate --> BenchmarkPrep["Prepare Benchmark"]
    
    subgraph "Build Pipeline"
        BuildWheels["Build Wheels"]
        subgraph "Platform Matrix"
            Linux["Linux"]
            MacOS["macOS x86_64"]
            MacOSArm["macOS ARM64"]
        end
        BuildWheels --> Linux
        BuildWheels --> MacOS
        BuildWheels --> MacOSArm
    end
    
    MergeMaster --> BuildWheels
    BuildWheels --> DevRelease
```

Sources: [.github/workflows/cd.yml:1-876]()

Key components of the CD pipeline:

1. **Schema and Documentation Updates**:
   - Updates API schema
   - Regenerates documentation
   - Updates Docker Hub description

2. **Artifact Building**:
   - Builds wheels for multiple Python versions (3.8, 3.9, 3.10, 3.11)
   - Supports multiple platforms (Linux, macOS with x86_64 and ARM64)

3. **Package Distribution**:
   - Publishes development packages to PyPI
   - Builds and pushes multi-architecture Docker images

### Release Process

Jina-serve follows a systematic release process for publishing stable versions:

```mermaid
flowchart TD
    TagCreation["Create Git Tag (v*)"] --> SchemaUpdate["Update API Schema"]
    SchemaUpdate --> DocUpdate["Update Documentation"]
    DocUpdate --> DockerUpdate["Update Docker Images"]
    DockerUpdate --> CreateGitHubRelease["Create GitHub Release"]
    CreateGitHubRelease --> BenchmarkTrigger["Trigger Benchmarks"]
    
    ManualRelease["Manual Release"] --> TokenCheck["Token Validation"]
    TokenCheck --> BuildWheels["Build Wheels"]
    BuildWheels --> PublishPyPI["Publish to PyPI"]
    PublishPyPI --> BumpVersion["Bump Version in Repository"]
```

Sources: [.github/workflows/tag.yml:1-109](), [.github/workflows/force-release.yml:1-168]()

The release process includes:

| Release Type | Trigger | Versioning Convention | Target |
|--------------|---------|------------------------|--------|
| Development | Merge to master | x.y.z.devN | Test users, early adopters |
| Release Candidate | Manual workflow | x.y.zrcN | Pre-release validation |
| Stable | Git tag (v*) | x.y.z | Production users |

The release script handles version incrementing, changelog generation, and package publishing:

Sources: [scripts/release.sh:1-125]()

## Documentation System

Jina-serve uses Sphinx for documentation generation, with a customized configuration to support multiple versions, API references, and rich formatting.

```mermaid
flowchart TD
    DocSources["Documentation Sources"]
    ConfigFiles["Configuration Files"]
    Templates["HTML Templates"]
    StyleSheets["Style Sheets"]
    
    DocSources --> SphinxBuild["Sphinx Build Process"]
    ConfigFiles --> SphinxBuild
    Templates --> SphinxBuild
    StyleSheets --> SphinxBuild
    
    SphinxBuild --> HTML["HTML Documentation"]
    SphinxBuild --> REST["REST API Reference"]
    
    subgraph "Documentation Components"
        APIRef["API Reference"]
        UserGuides["User Guides"]
        Tutorials["Tutorials"]
        CLIDocs["CLI Documentation"]
    end
    
    HTML --> APIRef
    HTML --> UserGuides
    HTML --> Tutorials
    HTML --> CLIDocs
    
    GHPages["GitHub Pages"]
    HTML --> GHPages
```

Sources: [docs/conf.py:1-227](), [docs/makedoc.sh:1-57](), [docs/_templates/page.html:1-227]()

Key features of the documentation system:

1. **Framework and Extensions**:
   - Built with Sphinx and extensive extensions
   - Custom extensions for API documentation, code snippets, and more
   - Support for Markdown and reStructuredText

2. **Multi-version Support**:
   - Documentation for multiple versions of Jina-serve
   - Version selector in the UI
   - Automatic version detection and building

3. **Documentation Workflow**:
   - Automated documentation building via GitHub Actions
   - Deployment to GitHub Pages
   - PR previews with Netlify for documentation changes

The documentation build is configured in `docs/conf.py` and includes various Sphinx extensions such as:
- `sphinx.ext.autodoc` for API documentation generation
- `sphinx_autodoc_typehints` for type hints
- `sphinxcontrib.apidoc` for API documentation
- `myst_parser` for Markdown support
- `sphinx_design` and `sphinx_inline_tabs` for UI components

Sources: [docs/conf.py:100-118](), [docs/requirements.txt:1-18]()

## Package Distribution

Jina-serve provides multiple distribution channels to reach different user environments:

### PyPI Package

```mermaid
flowchart TD
    SrcCode["Source Code"] --> Setup["setup.py"]
    Setup --> Build["Build Package"]
    
    Build --> WheelsLinux["Linux Wheels"]
    Build --> WheelsMacOS["macOS Wheels"]
    
    WheelsLinux --> PublishPyPI["Publish to PyPI"]
    WheelsMacOS --> PublishPyPI
    
    PublishPyPI --> UserInstall["User Installation"]
```

Sources: [setup.py:1-258]()

The PyPI packaging configuration includes:

1. **Package Variants**:
   - Core dependencies (minimal installation)
   - Performance-oriented dependencies
   - Standard dependencies (recommended)
   - Development dependencies

2. **Platform Support**:
   - Linux (x86_64, ARM64)
   - macOS (x86_64, ARM64)
   - Python versions 3.7, 3.8, 3.9, 3.10, 3.11

### Docker Images

```mermaid
flowchart TD
    Dockerfile["Dockerfiles/debianx.Dockerfile"] --> BuildProcess["Docker Build Process"]
    
    subgraph "Build Arguments"
        PyVersion["Python Version"]
        JinaVersion["Jina Version"]
        PipTag["PIP Tag (core/perf/standard)"]
    end
    
    PyVersion --> BuildProcess
    JinaVersion --> BuildProcess
    PipTag --> BuildProcess
    
    BuildProcess --> Images["Docker Images"]
    
    Images --> LatestImage["jinaai/jina:latest*"]
    Images --> VersionedImage["jinaai/jina:x.y.z*"]
    Images --> MasterImage["jinaai/jina:master*"]
```

Sources: [Dockerfiles/debianx.Dockerfile:1-79](), [.github/workflows/force-docker-build.yml:1-168](), [RELEASE.md:87-156]()

Docker image distribution features:

1. **Image Variants**:
   - By Python version (3.7, 3.8, 3.9, 3.10, 3.11)
   - By dependency level (core, performance, standard, development)

2. **Platform Support**:
   - Multi-arch images for Linux (amd64, arm64)

3. **Tagging Convention**:
   - `jinaai/jina:{version}{python_version}{extra}`
   - Example: `jinaai/jina:3.11.0-py310-standard`

### Conda Packages

Conda packages are created through automated scripts that convert PyPI packages to conda format:

Sources: [scripts/create-conda-recipe.py:1-216](), [conda/meta.yaml:1-158]()

## Helper Utilities

The repository includes various helper utilities to facilitate development workflows:

```mermaid
flowchart TD
    subgraph "Development Utilities"
        ReleaseScript["Release Script"]
        CondaConverter["Conda Recipe Generator"]
        AnnounceScript["Announcement Script"]
        VersionUtil["Version Utilities"]
    end
    
    ReleaseScript --> PublishPyPI["Publish to PyPI"]
    CondaConverter --> PublishConda["Create Conda Package"]
    AnnounceScript --> UpdateDocs["Update Documentation"]
    VersionUtil --> VersionJson["Update Version JSON"]
```

Sources: [scripts/release.sh:1-125](), [scripts/create-conda-recipe.py:1-216](), [scripts/announcement.py:1-90](), [scripts/prepend_version_json.py:1-22]()

Key helper utilities include:

1. **Release Scripts**:
   - Automates version bumping
   - Generates release notes
   - Publishes packages

2. **Documentation Helpers**:
   - Announcement management
   - Version tracking
   - Documentation building

3. **Development Tools**:
   - Code formatting and linting
   - Command-line interfaces
   - Test utilities

## Code Quality and Testing

Jina-serve maintains code quality through automated testing and quality checks:

```mermaid
flowchart TD
    subgraph "Quality Checks"
        CommitLint["Commit Message Linting"]
        CodeLint["Code Linting (Flake8)"]
        DocLint["Documentation Linting"]
        BlackFormat["Black Formatting"]
    end
    
    subgraph "Testing Infrastructure"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        K8sTests["Kubernetes Tests"]
        DockerTests["Docker Tests"]
    end
    
    PR["Pull Request"] --> CommitLint
    PR --> CodeLint
    PR --> DocLint
    PR --> BlackFormat
    
    PR --> UnitTests
    PR --> IntegrationTests
    PR --> K8sTests
    PR --> DockerTests
    
    UnitTests --> CodeCov["Code Coverage"]
    IntegrationTests --> CodeCov
    K8sTests --> CodeCov
    DockerTests --> CodeCov
```

Sources: [.github/workflows/ci.yml:14-756]()

Testing infrastructure includes:

1. **Test Types**:
   - Unit tests
   - Integration tests
   - Platform-specific tests (Kubernetes, Docker)
   - Cross-version compatibility tests

2. **Quality Enforcement**:
   - Automated linting and formatting checks
   - Commit message validation
   - Code coverage tracking with CodeCov

3. **Continuous Testing**:
   - Tests run on every PR
   - Nightly tests for broader compatibility checks
   - Cross-platform tests (Windows, Linux)

## Security and Compliance

The project includes security scanning and compliance checks:

1. **CodeQL Analysis**:
   - Automated code scanning for security vulnerabilities
   - Runs on every push to master and every PR

2. **Contributor License Agreement**:
   - Automated CLA verification for contributors
   - Required for all contributions

Sources: [.github/workflows/codeql-analysis.yml:1-77](), [.github/workflows/cla.yml:1-26](), [.github/CLA.md:1-111]()

## Project Management

The repository includes tooling for project management:

1. **Issue and PR Management**:
   - Automated labeling of PRs
   - Stale issue handling
   - Contributor guidelines enforcement

2. **Community Standards**:
   - Code of Conduct
   - Contribution guidelines
   - Licensing and attribution

Sources: [.github/workflows/label-pr.yml:1-83](), [.github/CODE_OF_CONDUCT.md:1-79]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/autocommit.yml](.github/workflows/autocommit.yml)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/force-docker-build.yml](.github/workflows/force-docker-build.yml)
- [.github/workflows/force-release.yml](.github/workflows/force-release.yml)
- [.github/workflows/nightly-tests.yml](.github/workflows/nightly-tests.yml)
- [.github/workflows/tag.yml](.github/workflows/tag.yml)
- [.github/workflows/update-announcement.yml](.github/workflows/update-announcement.yml)
- [Dockerfiles/debianx.Dockerfile](Dockerfiles/debianx.Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [RELEASE.md](RELEASE.md)
- [scripts/release.sh](scripts/release.sh)
- [setup.py](setup.py)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipelines used in the Jina Serve project. The pipelines automate testing, building, and deployment processes, ensuring code quality and streamlining releases.

## Overview

Jina Serve implements a comprehensive CI/CD system using GitHub Actions workflows. These workflows handle everything from validating pull requests to releasing new versions and updating documentation.

### CI/CD Pipeline Components

```mermaid
graph TD
    subgraph "Development Workflow"
        PR["Pull Request"] --> CI["CI Workflow"]
        CI --> |Passes| Merge["Merge to Master"]
        Merge --> CD["CD Workflow"]
        CD --> |Auto-prepare| DevRelease["Development Release"]
        Tag["Version Tag"] --> TagWorkflow["Tag Workflow"]
        TagWorkflow --> FinalRelease["Final Release"]
    end
    
    subgraph "Manual Operations"
        ForceRelease["Force Release"] --> |Authorized users| ManualRelease["Manual Release Process"]
        ForceBuild["Force Docker Build"] --> |Authorized users| ManualBuild["Manual Docker Build"]
    end
    
    subgraph "Artifacts"
        DevRelease --> PyPIDev["PyPI Dev Package"]
        DevRelease --> DockerDev["Docker Dev Images"]
        FinalRelease --> PyPIFinal["PyPI Final Package"]
        FinalRelease --> DockerFinal["Docker Final Images"]
        FinalRelease --> GitHubRelease["GitHub Release"]
        FinalRelease --> DocUpdate["Documentation Update"]
    end
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/cd.yml](), [.github/workflows/tag.yml](), [.github/workflows/force-release.yml](), [.github/workflows/force-docker-build.yml]()

## Continuous Integration Workflow

The CI workflow runs on every pull request to validate code changes before they are merged into the main branch.

### CI Workflow Processes

```mermaid
graph TD
    PR["Pull Request"] --> CITrigger["CI Workflow Triggered"]
    
    subgraph "Code Quality Checks"
        CITrigger --> CommitLint["commit-lint"]
        CITrigger --> Flake8["lint-flake-8"]
        CITrigger --> DocstringCheck["check-docstring"]
        CITrigger --> BlackCheck["check-black"]
        CITrigger --> CodeInj["code-injection"]
    end
    
    subgraph "Build Tests"
        CITrigger --> DockerTest["docker-image-test"]
        CITrigger --> BuildWheels["build-wheels"]
    end
    
    subgraph "Functional Tests"
        CITrigger --> PrepTest["prep-testbed"]
        PrepTest --> CoreTests["core-test"]
        PrepTest --> DocArrayTests["docarray-v-two-test"]
        PrepTest --> StatefulTests["stateful-docarray-v-two-test"]
    end
    
    subgraph "Integration Tests"
        CITrigger --> K8sFlowTest["k8s-flow-test"]
        CITrigger --> K8sDeployTest["k8s-deployment-test"]
        CITrigger --> K8sGracefulTest["k8s-graceful-test"]
        CITrigger --> K8sFailuresTest["k8s-failures-test"]
        CITrigger --> K8sOtelTest["k8s-otel-test"]
        CITrigger --> DockerComposeTest["docker-compose-test"]
    end
    
    CoreTests --> TestResults["Test Results"]
    DocArrayTests --> TestResults
    StatefulTests --> TestResults
    K8sFlowTest --> TestResults
    K8sDeployTest --> TestResults
    K8sGracefulTest --> TestResults
    K8sFailuresTest --> TestResults
    K8sOtelTest --> TestResults
    DockerComposeTest --> TestResults
    
    TestResults --> |Success| ReadyToMerge["Ready to Merge"]
    TestResults --> |Failure| FixRequired["Fix Required"]
```

The CI workflow includes:

1. **Code Quality Checks**:
   - `commit-lint`: Validates commit message format against conventions
   - `lint-flake-8`: Runs flake8 to detect syntax errors and coding issues
   - `check-docstring`: Validates docstrings with darglint and pydocstyle
   - `check-black`: Ensures code formatting follows black standards
   - `code-injection`: Performs automatic styling fixes

2. **Build Tests**:
   - `docker-image-test`: Tests Docker image building for multiple architectures
   - `build-wheels`: Builds Python wheels for different Python versions and platforms

3. **Functional and Integration Tests**:
   - Core functionality tests
   - DocArray v2 compatibility tests
   - Kubernetes deployment tests
   - Docker Compose tests

Sources: [.github/workflows/ci.yml:13-756]()

## Continuous Deployment Workflow

The CD workflow runs automatically when code is merged to the master branch.

### CD Workflow Processes

```mermaid
graph TD
    Merge["Merge to Master"] --> CDTrigger["CD Workflow Triggered"]
    
    subgraph "Schema & Documentation"
        CDTrigger --> UpdateSchema["update-schema"]
        UpdateSchema --> PushSchemaToAPI["Push Schema to API Repo"]
    end
    
    subgraph "Development Release"
        CDTrigger --> MarkDevN["mark-dev-N"]
        MarkDevN --> |Compute version delta| DevVersion["Create Dev Version Number"]
        DevVersion --> BuildWheels["build-wheels"]
        BuildWheels --> |Optional| PreRelease["pre-release"]
    end
    
    subgraph "Docker Images"
        CDTrigger --> UpdateDocker["update-docker"]
    end
    
    subgraph "Tests"
        CDTrigger --> PrepTest["prep-testbed"]
        PrepTest --> CoreTests["core-test"]
        PrepTest --> DocArrayTests["docarray-v-two-test"]
        PrepTest --> StatefulTests["stateful-docarray-v-two-test"]
        CDTrigger --> ImportTest["import-test"]
        CDTrigger --> DockerImageTest["docker-image-test"]
        CDTrigger --> K8sTests["k8s-*-test jobs"]
        CDTrigger --> DockerComposeTest["docker-compose-test"]
    end
    
    subgraph "Performance"
        CDTrigger --> BenchmarkPreRelease["benchmark-pre-release"]
    end
    
    CoreTests --> SuccessCheck["success-all-steps"]
    DocArrayTests --> SuccessCheck
    StatefulTests --> SuccessCheck
    ImportTest --> SuccessCheck
    DockerImageTest --> SuccessCheck
    K8sTests --> SuccessCheck
    DockerComposeTest --> SuccessCheck
    BenchmarkPreRelease --> SuccessCheck
    
    SuccessCheck --> |All passed| CDComplete["CD Complete"]
```

Key components:

1. **Schema & Documentation Updates**:
   - `update-schema`: Updates JSON schema and pushes to the API repository
   - Generates REST API documentation with redoc-cli

2. **Development Release Preparation**:
   - `mark-dev-N`: Computes the development version number based on commits since last release
   - `build-wheels`: Builds Python wheels for different Python versions and platforms

3. **Docker Image Updates**:
   - `update-docker`: Triggers Docker build workflow to create new development images

4. **Comprehensive Testing**:
   - Similar to CI workflow but runs after merge to ensure master remains stable
   - Includes both core tests and integration tests

Sources: [.github/workflows/cd.yml:14-875]()

## Release Process

Jina Serve supports both automated tag-based releases and manual releases.

### Release Pipeline Diagram

```mermaid
graph TD
    subgraph "Automatic Release (Tag-based)"
        Tag["Version Tag Push"] --> TagWorkflow["Tag Workflow Triggered"]
        TagWorkflow --> UpdateSchema["update-schema"]
        TagWorkflow --> UpdateDoc["update-doc"]
        TagWorkflow --> UpdateDocker["update-docker"]
        TagWorkflow --> CreateRelease["create-release"]
        
        UpdateSchema --> FinalRelease["Final Release Complete"]
        UpdateDoc --> FinalRelease
        UpdateDocker --> FinalRelease
        CreateRelease --> FinalRelease
    end
    
    subgraph "Manual Release Process"
        ManualTrigger["Manual Release Trigger"] --> TokenCheck["token-check"]
        TokenCheck --> BuildWheels["build-wheels"]
        BuildWheels --> RegularRelease["regular-release"]
        
        RegularRelease --> |Execute release.sh| ReleaseScript["release.sh Script"]
        ReleaseScript --> MakeReleaseNote["make_release_note()"]
        ReleaseScript --> PublishPyPI["pub_pypi()"]
        ReleaseScript --> UpdateVersion["Update Version"]
        ReleaseScript --> GitCommit["git_commit()"]
        ReleaseScript --> SlackNotify["slack_notif()"]
    end
```

### Automatic Release (Via Tags)

The tag-based release workflow is triggered when a version tag (e.g., `v1.0.0`) is pushed:

1. `update-schema`: Updates API schema and documentation
2. `update-doc`: Triggers documentation build workflow
3. `update-docker`: Rebuilds and tags Docker images for the release
4. `create-release`: Creates a GitHub release with automatically generated release notes

### Manual Release

The manual release workflow can be triggered by authorized users:

1. `token-check`: Validates release authorization
2. `build-wheels`: Builds Python wheels for all supported platforms
3. `regular-release`: Executes the `release.sh` script which:
   - Generates release notes
   - Publishes to PyPI
   - Updates version numbers
   - Creates Git tag and commits changes
   - Sends Slack notification

Sources: [.github/workflows/tag.yml:14-108](), [.github/workflows/force-release.yml:14-167](), [scripts/release.sh:1-124]()

## Docker Image Building

Docker images are built for various configurations to support different deployment scenarios.

### Docker Build Process

```mermaid
graph TD
    subgraph "Triggers"
        CDWorkflow["CD Workflow"] --> |Automatic| DockerBuild["Docker Build"]
        TagWorkflow["Tag Workflow"] --> |Automatic| DockerBuild
        ManualTrigger["Manual Trigger"] --> |With token| DockerBuild
    end
    
    subgraph "Configuration Matrix"
        DockerBuild --> BuildMatrix["Build Matrix"]
        BuildMatrix --> |Combination of| PipTags["PIP Tags"]
        PipTags --> CoreTag["Core (\"\")"]
        PipTags --> PerfTag["perf"]
        PipTags --> StandardTag["standard"]
        PipTags --> DevelTag["devel"]
        
        BuildMatrix --> |Combination of| PyVersions["Python Versions"]
        PyVersions --> Py37["3.7"]
        PyVersions --> Py38["3.8"]
        PyVersions --> Py39["3.9"]
        PyVersions --> Py310["3.10"]
        PyVersions --> Py311["3.11"]
    end
    
    subgraph "Build Process Steps"
        BuildMatrix --> SetEnvs["Set Environment Variables"]
        SetEnvs --> SetupBuildx["Setup Docker Buildx"]
        SetupBuildx --> DockerLogin["DockerHub Login"]
        DockerLogin --> BuildPushImages["Build and Push Images"]
    end
    
    BuildPushImages --> ImagePattern["jinaai/jina:{version}{python_version}{extra}"]
```

### Docker Image Versioning

The image naming follows a pattern: `jinaai/jina:{version}{python_version}{extra}`

| Component | Options | Description |
|-----------|---------|-------------|
| `{version}` | `latest`, `master`, `x.y.z`, `x.y` | Release status |
| `{python_version}` | Empty, `-py38`, `-py39`, `-py310`, `-py311` | Python version (empty=3.7) |
| `{extra}` | Empty, `-perf`, `-standard`, `-devel` | Dependencies (empty=core) |

Image tags are updated according to the following rules:

| Event | Updated Images | Aliases |
|-------|---------------|---------|
| Master Merge | `jinaai/jina:master{python_version}{extra}` | |
| `x.y.z` Release | `jinaai/jina:x.y.z{python_version}{extra}` | `jinaai/jina:latest{python_version}{extra}`, `jinaai/jina:x.y{python_version}{extra}` |

Sources: [.github/workflows/force-docker-build.yml:14-168](), [Dockerfiles/debianx.Dockerfile:1-77](), [RELEASE.md:87-156]()

## Manual Operations

The CI/CD system provides several manual operations for authorized users.

### Manual Release

To trigger a release without waiting for the scheduled release cycle:

1. Navigate to the "Manual Release" workflow in GitHub Actions
2. Input release token and reason
3. Run the workflow

### Manual Docker Build

To rebuild Docker images for a specific configuration:

1. Navigate to the "Manual Docker Build" workflow
2. Input release token and trigger type (CD/TAG/MANUAL)
3. Run the workflow

Sources: [.github/workflows/force-release.yml:14-167](), [.github/workflows/force-docker-build.yml:14-168](), [RELEASE.md:160-181]()

## Version Identifiers

Jina Serve follows semantic versioning with additional conventions for development releases.

### Release Versioning

- Release versions follow the pattern `x.y.z`:
  - `x`: Major version (breaking changes)
  - `y`: Minor version (new features, monthly release)
  - `z`: Patch version (bug fixes, weekly release)

### Development Versioning

Development releases use the format `x.y.z.devN` where `N` is a counter incremented on each master merge:

| Event | PyPI Release | Development Version |
|-------|-------------|---------------------|
| Release 0.9.0 | 0.9.0 | 0.9.1.dev0 |
| Master merge | 0.9.0 | 0.9.1.dev1 |
| Master merge | 0.9.0 | 0.9.1.dev2 |
| Release 0.9.1 | 0.9.1 | 0.9.2.dev0 |

This versioning scheme allows users to:
- Install the latest stable release with `pip install jina`
- Install the latest development release with `pip install --pre jina`
- Install a specific version with `pip install jina==x.y.z`

Sources: [RELEASE.md:15-86](), [.github/workflows/cd.yml:254-282]()

## CI/CD Repository Integration

The following diagram illustrates how CI/CD components interact with the repository code and infrastructure:

```mermaid
graph TD
    subgraph "Repository Events"
        PRCode["Pull Request"] --> CIYml["ci.yml Workflow"]
        MasterMerge["Master Merge"] --> CDYml["cd.yml Workflow"]
        VersionTag["Version Tag"] --> TagYml["tag.yml Workflow"]
    end
    
    subgraph "Testing Infrastructure"
        CIYml --> PyTest["pytest Runner"]
        CDYml --> PyTest
        PyTest --> CodeCov["Codecov Integration"]
    end
    
    subgraph "Build Infrastructure"
        CDYml --> SetuptoolsGolang["setuptools-golang"]
        CDYml --> Cibuildwheel["cibuildwheel"]
        SetuptoolsGolang --> PypiDev["PyPI Development Package"]
        Cibuildwheel --> PypiDev
        TagYml --> SetuptoolsGolang
        TagYml --> Cibuildwheel
        SetuptoolsGolang --> PypiRelease["PyPI Release Package"]
        Cibuildwheel --> PypiRelease
    end
    
    subgraph "Container Infrastructure"
        CDYml --> DockerBuildx["Docker Buildx"]
        TagYml --> DockerBuildx
        DockerBuildx --> DockerHubRepo["Docker Hub Repository"]
    end
    
    subgraph "Manual Workflows"
        ForceRelease["force-release.yml"] --> ReleaseScript["release.sh Script"]
        ReleaseScript --> PypiRelease
        ForceBuild["force-docker-build.yml"] --> DockerBuildx
    end
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/cd.yml](), [.github/workflows/tag.yml](), [setup.py:171-198]()

## Conclusion

The CI/CD pipeline system in Jina Serve provides a comprehensive approach to code validation, testing, and deployment. The automated workflows ensure high code quality, while the release process manages versioning and deployment of artifacts to various distribution channels.

By combining automated testing with a flexible release strategy, the project maintains a balance between development velocity and stability for users.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/images/meetup.svg](.github/images/meetup.svg)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [conda/meta.yaml](conda/meta.yaml)
- [docs/_static/banner.png](docs/_static/banner.png)
- [docs/_static/main.css](docs/_static/main.css)
- [docs/_templates/page.html](docs/_templates/page.html)
- [docs/concepts/preliminaries/coding-in-python-yaml.md](docs/concepts/preliminaries/coding-in-python-yaml.md)
- [docs/concepts/preliminaries/index.md](docs/concepts/preliminaries/index.md)
- [docs/conf.py](docs/conf.py)
- [docs/envs/index.md](docs/envs/index.md)
- [docs/get-started/create-app.md](docs/get-started/create-app.md)
- [docs/get-started/install.md](docs/get-started/install.md)
- [docs/get-started/install/apple-silicon-m1-m2.md](docs/get-started/install/apple-silicon-m1-m2.md)
- [docs/get-started/install/docker.md](docs/get-started/install/docker.md)
- [docs/get-started/install/index.md](docs/get-started/install/index.md)
- [docs/get-started/install/troubleshooting.md](docs/get-started/install/troubleshooting.md)
- [docs/get-started/install/windows.md](docs/get-started/install/windows.md)
- [docs/index.md](docs/index.md)
- [docs/telemetry.md](docs/telemetry.md)
- [jina/parsers/base.py](jina/parsers/base.py)
- [jina_cli/export.py](jina_cli/export.py)
- [scripts/announcement.py](scripts/announcement.py)
- [scripts/create-conda-recipe.py](scripts/create-conda-recipe.py)

</details>



The Jina-serve documentation system is responsible for generating the user-facing documentation at https://jina.ai/serve. This page covers the architecture, tools, and workflows used to create and maintain Jina's technical documentation, including how documentation is structured, built, and published.

## Documentation Architecture

Jina-serve's documentation is built using Sphinx, a powerful documentation generator that converts reStructuredText and Markdown files into HTML, PDF, and other formats. The system includes custom styling, templates, extensions, and automation to provide a consistent documentation experience.

```mermaid
graph TD
    subgraph "Source Files"
        A["Markdown Files (*.md)"]
        B["reStructuredText Files (*.rst)"]
        C["Python Source (*.py)"]
    end
    
    subgraph "Build System"
        D["Sphinx (conf.py)"]
        E["Extensions"]
        F["Theme (Furo)"]
    end
    
    subgraph "Output"
        G["HTML Documentation"]
        H["API Reference"]
        I["Sitemap/OpenGraph"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> G
    D --> H
    D --> I
    E --> D
    F --> D
```

Sources: [docs/conf.py:1-227]()

## Sphinx Configuration

The Sphinx configuration for Jina-serve is defined in `docs/conf.py`. This file is the central control point for the documentation build process, defining everything from project metadata to extension configuration.

### Basic Configuration

```python
project = 'Jina'
slug = re.sub(r'\W+', '-', project.lower())
author = 'Jina AI'
copyright = 'Jina AI Limited. All rights reserved.'
source_suffix = ['.rst', '.md']
master_doc = 'index'
language = 'en'
```

Sources: [docs/conf.py:12-18]()

### Extensions

Jina uses numerous Sphinx extensions to enhance documentation capabilities:

| Extension | Purpose |
|-----------|---------|
| `sphinx.ext.autodoc` | Automatically generates API documentation from docstrings |
| `sphinx.ext.autosummary` | Generates summary tables for modules |
| `sphinx_autodoc_typehints` | Includes type hints in the documentation |
| `sphinx.ext.viewcode` | Adds links to source code |
| `myst_parser` | Enables Markdown support |
| `sphinx_design` | Adds design components like cards and tabs |
| `sphinx_inline_tabs` | Provides tab interfaces within documentation |
| `sphinx_copybutton` | Adds copy buttons to code blocks |
| `sphinx_sitemap` | Generates sitemap.xml for SEO |
| `sphinxext.opengraph` | Adds OpenGraph metadata for social sharing |

Sources: [docs/conf.py:101-118]()

### Theme Configuration

Jina uses the Furo theme with custom styling:

```python
html_theme = 'furo'
html_theme_options = {
    'light_logo': 'logo-light.svg',
    'dark_logo': 'logo-dark.svg',
    "sidebar_hide_name": True,
    "light_css_variables": {
        "color-brand-primary": "#009191",
        "color-brand-content": "#009191",
    },
    "dark_css_variables": {
        "color-brand-primary": "#FBCB67",
        "color-brand-content": "#FBCB67",
    },
}
```

Sources: [docs/conf.py:49-74]()

## Documentation Structure

The documentation follows a hierarchical structure that organizes content logically for both new and experienced users. This structure is defined in `docs/index.md`.

```mermaid
graph TD
    subgraph "Section Hierarchy"
        A["index.md (Root)"]
        B["Get Started"]
        C["Concepts"]
        D["Cloud Native"]
        E["Developer Reference"]
        F["Tutorials"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        A --> F
        
        B --> B1["install/index.md"]
        B --> B2["create-app.md"]
        
        C --> C1["preliminaries/index.md"]
        C --> C2["serving/index.md"]
        C --> C3["orchestration/index.md"]
        C --> C4["client/index.md"]
        
        D --> D1["k8s.md"]
        D --> D2["docker-compose.md"]
        D --> D3["opentelemetry.md"]
        D --> D4["jina-ai-cloud/index.md"]
        
        E --> E1["api-rst"]
        E --> E2["cli/index.md"]
        E --> E3["yaml-spec.md"]
        E --> E4["envs/index.md"]
    end
```

Sources: [docs/index.md:116-177]()

The documentation hierarchy has the following main sections:

1. **Get Started** (1.x): Installation and quick tutorials
2. **Concepts** (2.x): Core components and architecture
3. **Cloud Native** (5.x): Kubernetes, Docker Compose, monitoring
4. **Developer Reference** (6.x): API reference, CLI, YAML specifications
5. **Tutorials** (4.x): End-to-end guides for specific use cases

Sources: [docs/index.md:1-182]()

## Styling and Templates

### CSS Styling

The documentation has custom styling defined in `docs/_static/main.css`, providing visual consistency and enhancements to the base Furo theme. Key styling features include:

- Dark/light theme support
- Responsive design
- Custom component styling (cards, tabs, code blocks)
- Animated gradient backgrounds for important elements

Sources: [docs/_static/main.css:1-182]()

### Page Templates

The documentation uses custom HTML templates located in `docs/_templates/`. The main template is `page.html`, which defines the structure of each documentation page:

```html
{% extends "base.html" %}

{% block body -%}
{{ super() }}
{% include "partials/icons.html" %}

<!-- Header, navigation, content, footer structure -->
<div class="page">
    <header class="mobile-header">
        <!-- Mobile header content -->
    </header>
    <aside class="sidebar-drawer">
        <!-- Sidebar content -->
    </aside>
    <div class="main">
        <div class="content">
            <!-- Main content area -->
            <article role="main">
                {% block content %}{{ body }}{% endblock %}
            </article>
        </div>
        <aside class="toc-drawer">
            <!-- Table of contents -->
        </aside>
    </div>
</div>
{%- endblock %}
```

Sources: [docs/_templates/page.html:1-227]()

## API Documentation Generation

One of the key features of Jina's documentation system is automatic API documentation generation from Python docstrings, powered by Sphinx's autodoc extension.

```mermaid
graph TD
    subgraph "API Documentation Process"
        A["Python Source Files"]
        B["Extract Docstrings"]
        C["Parse Type Hints"]
        D["Generate RST"]
        E["Convert to HTML"]
        F["Final API Reference"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
    end
```

The API documentation configuration includes:

```python
apidoc_module_dir = repo_dir
apidoc_output_dir = 'api'
apidoc_excluded_paths = ['tests', 'legacy', 'hub', 'toy*', 'setup.py']
apidoc_separate_modules = True
apidoc_extra_args = ['-t', 'template/']
autodoc_member_order = 'bysource'
autodoc_mock_imports = ['argparse', 'numpy', 'np', 'tensorflow', 'torch', 'scipy']
autoclass_content = 'both'
```

Sources: [docs/conf.py:140-148]()

## Announcement System

Jina includes a system for displaying important announcements in the documentation. This is managed by `scripts/announcement.py`, which can modify multiple files to display announcements.

```mermaid
graph LR
    subgraph "Announcement Script"
        A["scripts/announcement.py"]
    end
    
    subgraph "Modified Files"
        B["README.md"]
        C["docs/conf.py"]
        D[".github/images/meetup.svg"]
    end
    
    A -->|"updates"| B
    A -->|"updates"| C
    A -->|"updates"| D
    
    B -->|"displays on"| E["GitHub"]
    C -->|"displays on"| F["Documentation Site"]
    D -->|"used in"| B
```

The script can add or remove announcements using commands like:

```bash
python scripts/announcement.py "Announcement text" "https://announcement-url.com"
```

To remove all announcements:

```bash
python scripts/announcement.py
```

Sources: [scripts/announcement.py:1-90]()

## Continuous Integration

Documentation is built and deployed automatically using GitHub Actions workflows. The CI process runs on pull requests to check that documentation builds correctly, and on merges to automatically deploy updated documentation.

## Multiple Versions Support

Jina-serve documentation supports showing multiple versions of the documentation through version selectors, allowing users to access documentation for different versions of the software:

```python
version = __version__
release = __version__
SPHINX_MULTIVERSION_VERSION = os.environ.get('SPHINX_MULTIVERSION_VERSION', version)
```

Sources: [docs/conf.py:35-37]()

## Contributing to Documentation

To contribute to Jina-serve documentation:

1. Make changes to files in the `docs/` directory
2. For new pages, add them to the appropriate toctree in `docs/index.md`
3. Build documentation locally for testing
4. Submit a pull request

### Building Locally

To build the documentation locally:

```bash
cd docs
pip install -r requirements.txt
make html
```

The generated documentation will be available in `docs/_build/html/`.

## Best Practices

When writing documentation for Jina-serve:

1. Use Markdown for new content (`.md` files)
2. Follow the existing directory structure
3. Include code examples with syntax highlighting
4. Use tabs for showing alternative approaches
5. Add diagrams when explaining complex concepts
6. Keep API documentation up-to-date with code changes

## Conclusion

The Jina-serve documentation system provides a comprehensive framework for creating, maintaining, and publishing high-quality technical documentation. By leveraging Sphinx and a custom configuration, Jina delivers documentation that's both informative and visually appealing, enabling users to effectively understand and utilize the platform.

---

# Page: Helper Utilities

# Helper Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jina/enums.py](jina/enums.py)
- [jina/helper.py](jina/helper.py)
- [jina/jaml/__init__.py](jina/jaml/__init__.py)
- [jina/jaml/helper.py](jina/jaml/helper.py)
- [jina/jaml/parsers/__init__.py](jina/jaml/parsers/__init__.py)
- [jina/jaml/parsers/base.py](jina/jaml/parsers/base.py)
- [jina/jaml/parsers/executor/legacy.py](jina/jaml/parsers/executor/legacy.py)
- [jina/jaml/parsers/flow/v1.py](jina/jaml/parsers/flow/v1.py)
- [jina/logging/formatter.py](jina/logging/formatter.py)
- [jina/logging/logger.py](jina/logging/logger.py)
- [jina/parsers/deprecated.py](jina/parsers/deprecated.py)
- [jina/parsers/helper.py](jina/parsers/helper.py)
- [jina/proto/__init__.py](jina/proto/__init__.py)
- [jina/resources/logging.default.yml](jina/resources/logging.default.yml)
- [jina/resources/logging.docker.yml](jina/resources/logging.docker.yml)
- [jina/resources/logging.profile.yml](jina/resources/logging.profile.yml)
- [jina/resources/logging.quiet.yml](jina/resources/logging.quiet.yml)
- [jina/resources/logging.remote.yml](jina/resources/logging.remote.yml)
- [tests/integration/issues/github_4773/config.yaml](tests/integration/issues/github_4773/config.yaml)
- [tests/integration/issues/github_4773/test_load_config.py](tests/integration/issues/github_4773/test_load_config.py)
- [tests/unit/jaml/invalid.yml](tests/unit/jaml/invalid.yml)
- [tests/unit/jaml/test_type_parse.py](tests/unit/jaml/test_type_parse.py)
- [tests/unit/logging/test_formatter.py](tests/unit/logging/test_formatter.py)
- [tests/unit/logging/test_logging.py](tests/unit/logging/test_logging.py)
- [tests/unit/parsers/test_warnings.py](tests/unit/parsers/test_warnings.py)
- [tests/unit/test_helper.py](tests/unit/test_helper.py)
- [tests/unit/test_yamlparser.py](tests/unit/test_yamlparser.py)

</details>



The Helper Utilities module in Jina-serve provides a wide range of auxiliary functions and classes that support the core functionality of the framework. These utilities handle common operations like networking, argument parsing, logging, random generation, configuration management, and more. They form the foundation upon which higher-level components are built, offering reusable patterns and standardized approaches to common tasks.

## Overview of Helper Utilities

The helper utilities can be categorized into several functional areas, each addressing specific needs within the Jina ecosystem:

```mermaid
graph TD
    subgraph "Helper Utilities Categories"
        NetworkUtils["Network Utilities"]
        ArgParsing["Argument Parsing & Handling"]
        Logging["Logging System"]
        RandomGen["Random Generators"]
        YAML["YAML & Configuration"]
        Decorators["Decorators & Patterns"]
        Console["Console Output"]
        Async["Asynchronous Support"]
        PathUtils["Path & File Utilities"]
    end
    
    NetworkUtils --> PortManagement["Port Management"]
    NetworkUtils --> IPAddresses["IP Address Utilities"]
    
    ArgParsing --> ArgNamespace["ArgNamespace"]
    ArgParsing --> ParseArg["parse_arg"]
    
    Logging --> JinaLogger["JinaLogger"]
    Logging --> LogFormats["Formatters"]
    Logging --> LogLevels["LogVerbosity"]
    
    RandomGen --> RandomUUID["random_uuid"]
    RandomGen --> RandomName["random_name"]
    RandomGen --> RandomPort["random_port"]
    
    YAML --> JAMLParsing["JAML"]
    YAML --> EnvVarExpansion["Environment Variables"]
    YAML --> DictExpansion["Dictionary Expansion"]
    
    Decorators --> CachedProperty["cached_property"]
    Decorators --> RetryDecorator["retry"]
    Decorators --> DeprecatedAlias["deprecated_alias"]
    
    Console --> ColoredOutput["colored"]
    Console --> ReadableSize["get_readable_size"]
    
    Async --> EventLoop["get_or_reuse_loop"]
    Async --> RunAsync["run_async"]
    
    PathUtils --> ConfigSource["is_valid_local_config_source"]
    PathUtils --> CompletePath["complete_path"]
```

Sources: [jina/helper.py:1-1286](). This diagram is derived from the categories of helper functions defined in the main helper module.

## Network Utilities

Network utilities provide functions for managing network connections, finding available ports, and determining IP addresses.

### Port Management

Port management functions help find and manage available ports for Jina services:

- `random_port()`: Finds an available port from a configurable range (default: 49153-65535)
- `is_port_free()`: Checks if a specific port is available on a given host
- `reset_ports()`: Resets the tracking of assigned ports

These utilities ensure that Jina services can communicate without port conflicts, especially when running multiple components locally.

```python
# Example of port management
from jina.helper import random_port

# Get a random available port
port = random_port()  # Returns an integer between 49153 and 65535
```

Sources: [jina/helper.py:457-524]()

### IP Address Utilities

Functions to determine IP addresses for network communication:

- `get_internal_ip()`: Returns the private IP address for local network communication
- `get_public_ip()`: Returns the public IP address for internet communication

```python
# Example of IP address utilities
from jina.helper import get_internal_ip, get_public_ip

# Get internal IP for local network communication
internal_ip = get_internal_ip()  # e.g., '192.168.1.100'

# Get public IP for internet communication
public_ip = get_public_ip()  # e.g., '203.0.113.10'
```

Sources: [jina/helper.py:1183-1236]()

## Logging System

Jina provides a comprehensive logging system built on top of Python's standard logging, with enhanced formatting and configuration options.

```mermaid
graph TD
    subgraph "Logging System"
        JL["JinaLogger"]
        LV["LogVerbosity"]
        F["Formatters"]
        H["Handlers"]
    end
    
    JL --> debug["debug()"]
    JL --> info["info()"]
    JL --> warning["warning()"]
    JL --> error["error()"]
    JL --> critical["critical()"]
    JL --> success["success()"]
    
    LV --> DEBUG["DEBUG"]
    LV --> INFO["INFO"]
    LV --> SUCCESS["SUCCESS"]
    LV --> WARNING["WARNING"]
    LV --> ERROR["ERROR"]
    LV --> CRITICAL["CRITICAL"]
    
    F --> PlainF["PlainFormatter"]
    F --> JsonF["JsonFormatter"]
    F --> ProfileF["ProfileFormatter"]
    
    H --> FileH["FileHandler"]
    H --> StreamH["StreamHandler"]
    H --> SysLogH["SysLogHandler"]
    H --> RichH["RichHandler"]
```

Sources: [jina/logging/logger.py:1-277](), [jina/enums.py:154-164](), [jina/logging/formatter.py:1-78]()

### JinaLogger

The `JinaLogger` class provides a customizable logging interface:

- Configurable through YAML configuration files
- Support for multiple handlers (file, stream, syslog, rich console)
- Custom log levels including a special `SUCCESS` level
- Integration with the `rich` library for pretty console output

```python
# Example of using JinaLogger
from jina.logging.logger import JinaLogger

# Create a logger for a specific context
logger = JinaLogger('my_component')

# Log messages at different levels
logger.debug('Detailed debug information')
logger.info('General information')
logger.success('Operation completed successfully')
logger.warning('Warning message')
logger.error('Error message')
logger.critical('Critical error message')
```

Sources: [jina/logging/logger.py:102-176]()

### Log Formatters

Custom formatters for different output formats:

- `PlainFormatter`: Plain text without control characters
- `JsonFormatter`: JSON format for machine parsing
- `ProfileFormatter`: For performance profiling information

Sources: [jina/logging/formatter.py:1-78]()

### Log Configuration

Logging can be configured through YAML files, with several predefined configurations provided:

- `logging.default.yml`: Default configuration for general use
- `logging.docker.yml`: Configuration optimized for Docker environments
- `logging.remote.yml`: Configuration for remote deployments
- `logging.quiet.yml`: Minimal logging configuration
- `logging.profile.yml`: Configuration for profiling

Sources: [jina/resources/logging.default.yml:1-22](), [jina/resources/logging.docker.yml:1-23](), [jina/resources/logging.quiet.yml:1-17]()

## Argument Parsing and Handling

Utilities for parsing and handling command-line arguments and configuration parameters.

### ArgNamespace

The `ArgNamespace` class provides methods for converting between dictionaries and command-line arguments:

- `kwargs2list()`: Converts a dictionary to an argparse-friendly list
- `kwargs2namespace()`: Converts a dictionary to an argparse namespace
- `get_non_defaults_args()`: Gets non-default arguments as a dictionary
- `flatten_to_dict()`: Flattens nested namespaces to a dictionary

```python
# Example of using ArgNamespace
from jina.helper import ArgNamespace
import argparse

# Create a parser
parser = argparse.ArgumentParser()
parser.add_argument('--batch-size', type=int, default=32)
parser.add_argument('--workspace', type=str, default='./workspace')

# Convert kwargs to namespace
args = ArgNamespace.kwargs2namespace(
    {'batch_size': 64, 'workspace': '/tmp/jina'},
    parser
)

# args now contains the parsed arguments with batch_size=64 and workspace='/tmp/jina'
```

Sources: [jina/helper.py:795-908]()

### Argument Parsing Functions

Functions for parsing different types of arguments:

- `parse_arg()`: Parses string values into appropriate Python types (bool, int, str, list, float)
- `expand_env_var()`: Expands environment variables in string values
- `warn_unknown_args()`: Creates warnings for potentially unknown command-line arguments

Sources: [jina/helper.py:277-307](), [jina/helper.py:555-565](), [jina/helper.py:766-792]()

## YAML and Configuration Management

Jina extends YAML functionality with support for environment variables, context variables, and internal references.

```mermaid
graph TD
    subgraph "YAML Configuration"
        JAML["JAML Class"]
        JAMLCompatible["JAMLCompatible"]
        EnvVars["Environment Variables"]
        CtxVars["Context Variables"]
        IntRefs["Internal References"]
    end
    
    JAML --> load["load()"]
    JAML --> dump["dump()"]
    JAML --> register["register()"]
    JAML --> expand_dict["expand_dict()"]
    
    JAMLCompatible --> to_yaml["_to_yaml()"]
    JAMLCompatible --> from_yaml["_from_yaml()"]
    JAMLCompatible --> load_config["load_config()"]
    JAMLCompatible --> save_config["save_config()"]
    
    EnvVars --> syntax1["$VAR (deprecated)"]
    EnvVars --> syntax2["${{ ENV.VAR }}"]
    
    CtxVars --> syntax3["${{ var }}"]
    CtxVars --> syntax4["${{ CONTEXT.var }}"]
    
    IntRefs --> syntax5["${{root.path.to.var}}"]
    IntRefs --> syntax6["${{this.same_level_key}}"]
```

Sources: [jina/jaml/__init__.py:1-805](), [jina/jaml/helper.py:1-286]()

### JAML Class

The `JAML` class extends YAML functionality with advanced features:

- Environment variable substitution
- Context variable substitution
- Internal reference resolution
- Registration of custom types

```python
# Example of JAML with variable substitution
from jina.jaml import JAML

yaml_str = '''
name: ${{ ENV.USERNAME }}
workspace: my-${{ this.name }}-workspace
'''

# Load with substitution
config = JAML.load(yaml_str, substitute=True)
# If USERNAME environment variable is 'jina'
# config will contain {'name': 'jina', 'workspace': 'my-jina-workspace'}
```

Sources: [jina/jaml/__init__.py:63-468]()

### Dictionary Expansion

The `expand_dict` function recursively processes dictionaries to replace variables:

- Substitutes environment variables
- Resolves internal references
- Supports nested dictionaries and lists

```python
# Example of expand_dict
from jina.helper import expand_dict
import os

os.environ['API_KEY'] = 'secret-key'

config = {
    'name': 'my-service',
    'api_key': '$API_KEY',
    'nested': {
        'reference': '{root.name}-config'
    }
}

expanded = expand_dict(config)
# expanded will contain:
# {
#   'name': 'my-service',
#   'api_key': 'secret-key',
#   'nested': {
#     'reference': 'my-service-config'
#   }
# }
```

Sources: [jina/helper.py:568-630]()

## Decorators and Patterns

Jina provides several decorators and utility patterns for common coding needs.

### cached_property

The `cached_property` decorator caches the result of a property getter method:

- Computes the value once and caches it
- Subsequent accesses use the cached value
- Supports cache invalidation

```python
# Example of cached_property
from jina.helper import cached_property

class Processor:
    def __init__(self):
        self.value = 42
    
    @cached_property
    def expensive_computation(self):
        # This is only called once
        print("Computing expensive result...")
        return self.value * 10

processor = Processor()
result1 = processor.expensive_computation  # Prints "Computing expensive result..." and returns 420
result2 = processor.expensive_computation  # Returns 420 without computing again
```

Sources: [jina/helper.py:1075-1099](), [jina/helper.py:1102-1141]()

### retry Decorator

The `retry` decorator allows functions to be retried on failure:

- Configurable number of retry attempts
- Customizable error message
- Logs warnings on failures

```python
# Example of retry decorator
from jina.helper import retry

@retry(num_retry=3, message='API request failed, retrying {attempt}/{num_retry}')
def api_request():
    # Function that might fail temporarily
    # Will be retried up to 3 times if it raises an exception
    response = make_request()
    return response
```

Sources: [jina/helper.py:168-201]()

### deprecated_alias

The `deprecated_alias` decorator helps migrate code by supporting old parameter names:

- Maps deprecated argument names to new ones
- Configurable warning or error levels
- Maintains backward compatibility

```python
# Example of deprecated_alias
from jina.helper import deprecated_alias

@deprecated_alias(
    input_fn=('inputs', 0),  # Level 0: warning
    callback=('on_done', 1)   # Level 1: error
)
def process_data(inputs, on_done):
    # Function implementation
    pass

# Can be called with new parameters
process_data(inputs=[1, 2, 3], on_done=print)

# Can be called with old parameter (warning)
process_data(input_fn=[1, 2, 3], on_done=print)

# Will raise error if called with deprecated parameter with level 1
# process_data(inputs=[1, 2, 3], callback=print)  # Error
```

Sources: [jina/helper.py:73-150](), [jina/helper.py:153-165]()

## Random Generators

Utilities for generating random identifiers, names, and values.

### UUID Generation

Functions for generating UUIDs and identifiers:

- `random_uuid()`: Generates a random UUID (version 1 or 4)
- `random_identity()`: Generates a random hex string from a UUID

```python
# Example of UUID generation
from jina.helper import random_uuid, random_identity

# Generate a random UUID
uuid = random_uuid()  # UUID4 by default
uuid_v1 = random_uuid(use_uuid1=True)  # UUID1 (time-based)

# Generate a random identity string
identity = random_identity()  # Hex string
```

Sources: [jina/helper.py:527-552]()

### Random Name Generation

The `random_name` function generates readable random names:

- Combines adjectives and nouns from predefined lists
- Useful for generating human-readable identifiers

```python
# Example of random name generation
from jina.helper import random_name

# Generate a random name
name = random_name()  # e.g., 'happy_world', 'quick_sense', etc.
```

Sources: [jina/helper.py:340-454]()

## Console Output Utilities

Functions for formatting console output and user-friendly displays.

### Colored Output

The `colored` function adds ANSI color codes to terminal output:

- Supports text colors, backgrounds, and styles
- Configurable through environment variables
- Alternative version for rich-compatible output

```python
# Example of colored output
from jina.helper import colored

# Color text for console output
warning = colored('Warning: operation failed', 'yellow')
error = colored('Error!', 'red', attrs=['bold'])
success = colored('Success', 'green', attrs=['underline'])
```

Sources: [jina/helper.py:633-759]()

### Human-Readable Formatting

Functions for displaying information in human-readable formats:

- `get_readable_size()`: Formats byte sizes (e.g., "1.5 GB")
- `get_readable_time()`: Formats time durations (e.g., "2 days and 3 hours")
- `countdown()`: Displays a countdown timer in the console

```python
# Example of human-readable formatting
from jina.helper import get_readable_size, get_readable_time, countdown

# Format file size
size = get_readable_size(1_500_000_000)  # "1.5 GB"

# Format time duration
duration = get_readable_time(seconds=86400)  # "1 day"

# Display countdown
countdown(10, reason="Waiting for server to start")
```

Sources: [jina/helper.py:204-219](), [jina/helper.py:1144-1180](), [jina/helper.py:311-338]()

## Asynchronous Support

Utilities for working with Python's asyncio framework.

### Event Loop Management

The `get_or_reuse_loop` function simplifies event loop management:

- Gets the current event loop or creates a new one
- Updates the event loop policy for platform compatibility
- Optionally uses `uvloop` for better performance when available

```python
# Example of event loop management
from jina.helper import get_or_reuse_loop
import asyncio

# Get or create an event loop
loop = get_or_reuse_loop()

# Run a coroutine
async def async_task():
    await asyncio.sleep(1)
    return "Done"

result = loop.run_until_complete(async_task())
```

Sources: [jina/helper.py:1003-1037]()

## Integration with Jina Components

The helper utilities are used throughout the Jina ecosystem to support the operation of core components.

```mermaid
graph TD
    subgraph "Helper Utilities"
        NetworkUtils["Network Utilities"]
        ArgParsing["Argument Parsing"]
        LoggingSystem["Logging System"]
        YAMLConfig["YAML & Configuration"]
        RandomGen["Random Generators"]
        Decorators["Decorators & Patterns"]
        AsyncSupport["Asynchronous Support"]
    end
    
    subgraph "Core Components"
        Flow["Flow"]
        Executor["Executor"]
        Deployment["Deployment"]
        Gateway["Gateway"]
        Client["Client"]
    end
    
    Flow --> NetworkUtils
    Flow --> YAMLConfig
    Flow --> LoggingSystem
    Flow --> AsyncSupport
    
    Executor --> YAMLConfig
    Executor --> LoggingSystem
    Executor --> Decorators
    
    Deployment --> NetworkUtils
    Deployment --> ArgParsing
    Deployment --> YAMLConfig
    
    Gateway --> NetworkUtils
    Gateway --> LoggingSystem
    Gateway --> AsyncSupport
    
    Client --> ArgParsing
    Client --> NetworkUtils
    Client --> AsyncSupport
```

Sources: [jina/helper.py:1-1286](), [jina/logging/logger.py:1-277](), [jina/jaml/__init__.py:1-805]()

This diagram illustrates how the various helper utilities support different core components in the Jina ecosystem:

- **Flow** relies on network utilities for component communication, YAML configuration for defining flow topologies, logging for monitoring, and async support for handling requests.
- **Executor** depends on YAML configuration for loading parameters, logging for tracking execution, and decorators like `requests` and `cached_property`.
- **Deployment** uses network utilities for setting up component communication, argument parsing for configuration, and YAML utilities for loading configurations.
- **Gateway** leverages network utilities for managing connections, logging for request tracking, and async support for handling concurrent requests.
- **Client** utilizes argument parsing for command-line interfaces, network utilities for connectivity, and async support for non-blocking operations.

## Conclusion

The Helper Utilities in Jina provide essential infrastructure that supports the operation of all other components in the ecosystem. These utilities handle common tasks like networking, configuration, logging, and argument parsing with standardized approaches, allowing the higher-level components to focus on their specialized functionalities.

Understanding these utilities is crucial for developers working with Jina, as they provide powerful tools for common operations and establish patterns used throughout the framework.

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jina/jaml/__init__.py](jina/jaml/__init__.py)
- [jina/jaml/helper.py](jina/jaml/helper.py)
- [jina/jaml/parsers/__init__.py](jina/jaml/parsers/__init__.py)
- [jina/jaml/parsers/base.py](jina/jaml/parsers/base.py)
- [jina/jaml/parsers/executor/legacy.py](jina/jaml/parsers/executor/legacy.py)
- [jina/jaml/parsers/flow/v1.py](jina/jaml/parsers/flow/v1.py)
- [jina/parsers/deprecated.py](jina/parsers/deprecated.py)
- [jina/parsers/helper.py](jina/parsers/helper.py)
- [tests/integration/issues/github_4773/config.yaml](tests/integration/issues/github_4773/config.yaml)
- [tests/integration/issues/github_4773/test_load_config.py](tests/integration/issues/github_4773/test_load_config.py)
- [tests/unit/jaml/invalid.yml](tests/unit/jaml/invalid.yml)
- [tests/unit/jaml/test_type_parse.py](tests/unit/jaml/test_type_parse.py)
- [tests/unit/parsers/test_warnings.py](tests/unit/parsers/test_warnings.py)
- [tests/unit/test_yamlparser.py](tests/unit/test_yamlparser.py)

</details>



This wiki page documents the configuration management system in Jina Serve, detailing how configuration files are structured, loaded, and processed. This system enables you to configure components like Flows, Executors, Deployments, and Gateways through YAML files with powerful variable substitution capabilities.

For information about runtime arguments and command-line interfaces, see [Command Line Interface](#5.1).

## Core Configuration Components

Jina's configuration system revolves around several key components working together:

```mermaid
graph TD
    subgraph "Configuration Components"
        JAML["JAML Parser"] --> JAMLCompatible["JAMLCompatible Mixin"]
        JAML --> VersionedParsers["Versioned YAML Parsers"]
        VersionedParsers --> FlowParser["Flow Parser (v1)"]
        VersionedParsers --> ExecutorParser["Executor Parser (legacy)"]
        VersionedParsers --> DeploymentParser["Deployment Parser (legacy)"]
        VersionedParsers --> GatewayParser["Gateway Parser (legacy)"]
        
        JAMLCompatible --> |"implements"| LoadConfig["load_config()"]
        JAMLCompatible --> |"implements"| SaveConfig["save_config()"]
        
        JAML --> |"provides"| ExpandDict["expand_dict()"]
        JAML --> |"provides"| LoadMethod["load()"]
        JAML --> |"provides"| DumpMethod["dump()"]
    end
```

Sources: [jina/jaml/__init__.py:63-465](), [jina/jaml/parsers/__init__.py:11-103](), [jina/jaml/parsers/base.py:11-89]()

### JAML Parser

The `JAML` class is the core of Jina's configuration system, providing methods to load and dump YAML files with extended functionality:

1. **Loading configurations** from files, dictionaries, URLs, or streams
2. **Variable substitution** for environment variables, context variables, and internal references
3. **Class registration** for custom YAML tags
4. **Escaping and unescaping** YAML tags

The `JAMLCompatible` mixin provides high-level methods for components to load and save configurations.

## Configuration Loading Workflow

When a component loads a configuration, it follows a defined process:

```mermaid
flowchart TD
    A["Start load_config()"] --> B["Parse Config Source"]
    B --> C["load_no_tags()"]
    C --> D["Apply Overrides"]
    D --> E["expand_dict() if substitute=True"]
    E --> F["load_py_modules() if allowed"]
    F --> G["Create component instance"]
    G --> H["End"]
    
    subgraph "Config Sources"
        CS1["YAML File"]
        CS2["String Content"]
        CS3["Dictionary"]
        CS4["URL"]
        CS5["Python Module Path"]
    end
    
    CS1 --> B
    CS2 --> B
    CS3 --> B
    CS4 --> B
    CS5 --> B
```

Sources: [jina/jaml/__init__.py:605-800](), [jina/jaml/helper.py:125-157]()

The configuration loading process involves:

1. **Parsing the configuration source** with `parse_config_source()`
2. **Loading YAML without tags** to prevent premature object creation
3. **Applying overrides** for `uses_with`, `uses_metas`, `uses_requests`, etc.
4. **Expanding variables** via `expand_dict()` if substitution is enabled
5. **Loading Python modules** specified in the configuration
6. **Creating the component instance** using the appropriate parser

## Variable Substitution

Jina supports variable substitution in YAML configurations through the `expand_dict()` method in the `JAML` class.

```mermaid
flowchart LR
    subgraph "Variable Types"
        A["Environment Variables<br>${{ ENV.var }} or $var"]
        B["Context Variables<br>${{ context_var }}"]
        C["Internal References<br>${{root.path.to.var}}"]
    end
    
    subgraph "Substitution Process"
        E["1. Scan YAML structure"] --> F["2. Replace Env Variables"]
        F --> G["3. Replace Context Variables"]
        G --> H["4. Resolve Internal References"]
        H --> I["5. Repeat for nested references"]
    end
    
    A --> F
    B --> G
    C --> H
```

Sources: [jina/jaml/__init__.py:276-451]()

### Variable Types

Jina supports three types of variables in configurations:

1. **Environment Variables**:
   - Syntax: `${{ ENV.var }}` (recommended) or `$var` (deprecated)
   - Example: `${{ ENV.PORT }}` is replaced with the value of the `PORT` environment variable

2. **Context Variables**:
   - Syntax: `${{ context_var }}` or `${{ CONTEXT.var }}`
   - Example: `${{ model_name }}` is replaced with the value from the context dictionary

3. **Internal References**:
   - Syntax: `${{root.path.to.var}}` (no spaces)
   - Example: `${{root.executors[0].name}}` refers to the name of the first executor in the configuration

### Substitution Process

When `expand_dict()` is called, it:

1. **Scans** the entire YAML structure recursively
2. **Identifies** variables using regular expressions
3. **Replaces** environment variables using `os.path.expandvars()`
4. **Substitutes** context variables with values from the provided context
5. **Resolves** internal references by navigating the YAML structure
6. **Repeats** the process for nested references (up to `resolve_passes` times)

## Component-Specific Configuration

Different components in Jina have their own configuration structures and parsers.

### Flow Configuration

```yaml
!Flow
version: '1.0'
with:
  protocol: http
  port: 8080
executors:
  - name: encoder
    uses: MyEncoder
  - name: indexer
    uses: MyIndexer
    needs: encoder
```

The Flow parser (`V1Parser`) handles:
- Version information
- Flow-level parameters in the `with` section
- Executor definitions in the `executors` or `deployments` list
- Gateway configuration in the `gateway` section

Sources: [jina/jaml/parsers/flow/v1.py:20-162]()

### Executor Configuration

```yaml
!BaseExecutor
with:
  param1: value1
metas:
  name: my-executor
  workspace: /path/to/workspace
requests:
  /index: index_handler
dynamic_batching:
  preferred_batch_size: 64
```

The Executor parser handles:
- Constructor arguments in the `with` section
- Metadata in the `metas` section
- Request handlers in the `requests` section
- Dynamic batching in the `dynamic_batching` section

Sources: [jina/jaml/parsers/executor/legacy.py:9-123]()

### Deployment Configuration

```yaml
!Deployment
with:
  name: my-deployment
  replicas: 3
  shards: 2
  uses: MyExecutor
```

The Deployment parser handles deployment-specific parameters like:
- `replicas` for scaling
- `shards` for data partitioning
- `uses` for specifying the Executor
- Additional deployment parameters

## Best Practices

Based on the code analysis, here are recommended best practices for Jina configuration:

1. **Use modern variable syntax**:
   ```yaml
   # Good
   port: ${{ ENV.PORT }}
   
   # Deprecated
   port: $PORT
   ```

2. **Leverage context variables** for configuration reuse:
   ```python
   Flow.load_config('flow.yml', context={'model_name': 'my-model'})
   ```

3. **Structure configurations** by component type:
   - Follow the specific format for each component
   - Group related parameters in the appropriate sections

4. **Use internal references** for DRY configurations:
   ```yaml
   metas:
     name: my-executor
     workspace: ${{this.name}}-workspace
   ```

5. **Override at load time** for flexibility:
   ```python
   executor = BaseExecutor.load_config(
       'config.yml',
       uses_with={'param': 'new_value'},
       uses_metas={'name': 'new_name'}
   )
   ```

6. **Validate configurations** before deployment:
   - Test in development before production
   - Check logs for warnings about unknown parameters

## Advanced Features

### Python Module Integration

Jina supports loading Python modules specified in the configuration:

```yaml
!BaseExecutor
with:
  param: value
metas:
  py_modules:
    - my_module.py
    - path/to/another_module.py
```

The `load_py_modules()` function in `jina/jaml/helper.py` recursively searches for `py_modules` entries and loads the specified modules.

Sources: [jina/jaml/helper.py:263-285]()

### Configuration Overrides

When loading configurations, you can override specific sections:

```python
executor = BaseExecutor.load_config(
    'config.yml',
    uses_with={'batch_size': 128},    # Override 'with' section
    uses_metas={'name': 'new-name'},  # Override 'metas' section
    uses_requests={'/custom': 'custom_handler'}  # Override 'requests' section
)
```

This is implemented in the `_override_yml_params()` method of `JAMLCompatible`.

Sources: [jina/jaml/__init__.py:803-807]()

### Runtime Arguments

Runtime arguments can bypass the YAML parsing process and be directly attached to the created object:

```python
gateway = BaseGateway.load_config(
    'gateway.yml',
    runtime_args={'port': 12345}
)
```

This is handled by the `_add_runtime_args()` method, which creates a `SimpleNamespace` for accessing these arguments.

Sources: [jina/jaml/__init__.py:832-836]()

## Component Registration

Jina uses a registration system to map YAML tags to Python classes:

```mermaid
graph TD
    subgraph "Class Registration"
        ClassDef["Class Definition<br>class MyExecutor(BaseExecutor)"]
        MetaClass["JAMLCompatibleType<br>metaclass"]
        Register["JAML.register()"]
        YAMLTag["YAML Tag<br>!MyExecutor"]
        Constructor["Constructor Method<br>_from_yaml()"]
        Representer["Representer Method<br>_to_yaml()"]
        
        ClassDef --> |"uses"| MetaClass
        MetaClass --> |"calls"| Register
        Register --> |"creates"| YAMLTag
        Register --> |"registers"| Constructor
        Register --> |"registers"| Representer
    end
```

Sources: [jina/jaml/__init__.py:470-515](), [jina/jaml/__init__.py:518-840]()

When a class inherits from `JAMLCompatible`, it automatically registers itself for YAML serialization/deserialization. This is done through the `JAMLCompatibleType` metaclass, which calls `JAML.register()` on the class.

## Error Handling

Jina's configuration system includes several error checks:

1. **Bad configuration sources** - `BadConfigSource` exception when a config can't be found or parsed
2. **Bad YAML versions** - `BadYAMLVersion` exception for invalid version numbers
3. **Unknown parameters** - Warnings for unknown parameters in configurations
4. **Deprecated syntax** - Warnings for deprecated variable syntax

These checks help catch errors early and guide users toward the correct configuration formats.

Sources: [tests/unit/parsers/test_warnings.py:1-112](), [jina/jaml/parsers/__init__.py:67-93]()

## Summary

Jina's configuration management system provides a flexible and powerful way to configure all components of the framework. By using YAML with variable substitution, you can create portable and reusable configurations that adapt to different environments. The system's support for component-specific structure, runtime overrides, and Python module integration makes it suitable for both simple and complex use cases.

Sources: [jina/jaml/__init__.py:63-152]()