<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/serve · page 2 Core Components · fetched 2026-11-19 -->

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

