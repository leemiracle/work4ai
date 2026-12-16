<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/serve · page 1 Overview · fetched 2026-11-19 -->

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

