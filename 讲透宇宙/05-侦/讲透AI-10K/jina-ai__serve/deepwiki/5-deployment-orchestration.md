<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/serve · page 5 Deployment & Orchestration · fetched 2026-11-19 -->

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

