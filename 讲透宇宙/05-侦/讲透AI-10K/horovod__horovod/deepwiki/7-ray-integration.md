<!-- source: DeepWiki mcp.deepwiki.com · repo horovod/horovod · page 7 Ray Integration · fetched 2026-11-19 -->

# Ray Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/gpus.rst](docs/gpus.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/mocks.py](docs/mocks.py)
- [docs/ray.rst](docs/ray.rst)
- [docs/summary.rst](docs/summary.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [horovod/ray/__init__.py](horovod/ray/__init__.py)
- [horovod/ray/adapter.py](horovod/ray/adapter.py)
- [horovod/ray/elastic.py](horovod/ray/elastic.py)
- [horovod/ray/runner.py](horovod/ray/runner.py)
- [horovod/ray/strategy.py](horovod/ray/strategy.py)
- [horovod/ray/utils.py](horovod/ray/utils.py)
- [horovod/ray/worker.py](horovod/ray/worker.py)
- [test/single/test_ray.py](test/single/test_ray.py)
- [test/single/test_ray_elastic.py](test/single/test_ray_elastic.py)

</details>



This page documents the integration between Horovod and [Ray](https://ray.io/), which enables distributed training on Ray clusters. Ray is a distributed computing framework that provides an API for parallel and distributed Python. The Horovod Ray integration allows you to leverage Ray's cluster management capabilities to run Horovod training jobs across multiple nodes.

## Overview of Horovod Ray Integration

The Ray integration in Horovod provides an abstraction layer that allows users to easily execute distributed training workloads on Ray clusters. Ray handles worker placement, resource allocation, and communication between nodes, while Horovod manages the distributed training coordination.

```mermaid
graph TD
    subgraph "Ray Cluster"
        subgraph "User Interface"
            RayExecutor["RayExecutor"]
            Settings["MiniSettings"]
        end
        
        subgraph "Execution Strategies"
            ColocatedStrategy["ColocatedStrategy"]
            PGStrategy["PGStrategy"]
        end
        
        subgraph "Resource Management"
            PG["Ray Placement Group"]
            Workers["BaseHorovodWorker Actors"]
        end
        
        subgraph "Horovod Core"
            Coordinator["Coordinator"]
            Rendezvous["RendezvousServer"]
            HVD["Horovod Collective Ops"]
        end
    end
    
    RayExecutor --> Settings
    RayExecutor --> Adapter["StaticAdapter/ElasticAdapter"]
    Adapter --> ColocatedStrategy
    Adapter --> PGStrategy
    
    ColocatedStrategy --> PG
    PGStrategy --> PG
    PG --> Workers
    
    RayExecutor --> Coordinator
    Coordinator --> Rendezvous
    Workers --> HVD
    
    RayExecutor -->|"execute()/run()"| Workers
```

Sources: [horovod/ray/runner.py](horovod/ray/runner.py), [horovod/ray/strategy.py](horovod/ray/strategy.py), [horovod/ray/worker.py](horovod/ray/worker.py)

## Key Components

### RayExecutor

The central component of Ray integration is the `RayExecutor` class, which serves as the main interface for running Horovod jobs on Ray. The executor is responsible for:

1. Creating Ray workers (actors)
2. Setting up the Horovod environment
3. Executing training functions across workers
4. Managing resource allocation through Ray placement groups

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Executor as "RayExecutor"
    participant Strategy as "Strategy"
    participant Worker as "BaseHorovodWorker"
    participant HVD as "Horovod"
    
    User->>Executor: create_settings(timeout_s, ...)
    User->>Executor: RayExecutor(settings, num_workers=N, use_gpu=True)
    User->>Executor: start()
    Executor->>Strategy: create_workers()
    Strategy->>+Worker: Create Ray actors
    Executor->>+Worker: start_executable()
    Worker->>Worker: Set environment variables
    User->>Executor: run(training_function)
    Executor->>Worker: Execute function on all workers
    Worker->>HVD: hvd.init()
    Worker->>HVD: Training operations
    Worker-->>Executor: Return results
    Executor-->>User: Return combined results
    User->>Executor: shutdown()
    Executor->>Strategy: shutdown()
    Strategy->>Worker: Terminate actors
```

Sources: [horovod/ray/runner.py:168-416](horovod/ray/runner.py), [test/single/test_ray.py:168-204](test/single/test_ray.py)

### Worker Management

Horovod Ray integration uses the `BaseHorovodWorker` class as the foundation for worker processes. These workers:

1. Execute on Ray actors across the cluster
2. Set up Horovod environment variables
3. Run the provided executable code or functions
4. Handle GPU allocation and device visibility

Sources: [horovod/ray/worker.py:8-66](horovod/ray/worker.py)

## Static vs Elastic Training

Horovod with Ray supports both static and elastic training:

### Static Training

Static training uses a fixed number of workers throughout the training process. This is the simplest form of distributed training and is suitable for environments where the number of resources is stable.

```python
# Example of static training
settings = RayExecutor.create_settings(timeout_s=30)
executor = RayExecutor(
    settings, 
    num_workers=4,  # Fixed number of workers
    use_gpu=True
)
executor.start()
executor.run(training_function)
executor.shutdown()
```

Sources: [test/single/test_ray.py:145-204](test/single/test_ray.py)

### Elastic Training

Elastic training allows the number of workers to change dynamically during training. This is useful in cloud environments where resources might come and go, or in autoscaling clusters.

```python
# Example of elastic training
settings = RayExecutor.create_settings(timeout_s=30)
executor = RayExecutor(
    settings,
    min_workers=2,  # Minimum number of workers required
    max_workers=8,  # Maximum number of workers to use
    use_gpu=True
)
executor.start()
executor.run(training_function)
executor.shutdown()
```

Sources: [horovod/ray/runner.py:253-262](horovod/ray/runner.py), [horovod/ray/elastic.py:150-328](horovod/ray/elastic.py)

## Placement Strategies

Ray integration provides two strategies for placing workers on a cluster:

### ColocatedStrategy

Ensures that workers are balanced across all hosts, providing optimal performance for distributed training.

- Places a specified number of workers on each host
- Guarantees that each worker on a host uses a different GPU
- Sets up proper environment variables for GPU visibility

Sources: [horovod/ray/strategy.py:66-136](horovod/ray/strategy.py)

### PGStrategy

Uses Ray's placement groups for worker allocation, which provides more flexibility in worker placement.

- Can use an existing placement group if available
- Packs workers together but doesn't guarantee balanced hosts
- Useful in multi-tenant environments or when sharing resources with other workloads

Sources: [horovod/ray/strategy.py:139-229](horovod/ray/strategy.py)

## Resource Allocation

Ray integration handles resource allocation through Ray's placement groups, which allow for fine-grained control over how resources are allocated to workers.

```mermaid
graph TD
    subgraph "Resource Allocation"
        RayExecutor -->|"Creates"| Adapter
        Adapter -->|"Uses"| Strategy["Strategy (Colocated/PG)"]
        Strategy -->|"Creates"| PlacementGroup["Ray Placement Group"]
        PlacementGroup -->|"Allocates"| Resources["CPUs/GPUs"]
        Resources -->|"Assigned to"| Workers["BaseHorovodWorker Actors"]
        
        subgraph "GPU Management"
            Workers -->|"Get GPU IDs"| GPUID["gpu_id_futures"]
            GPUID -->|"Set"| CUDA["CUDA_VISIBLE_DEVICES"]
            CUDA -->|"Enables"| NCCL["NCCL Communication"]
        end
    end
```

Sources: [horovod/ray/strategy.py:13-31](horovod/ray/strategy.py), [horovod/ray/runner.py:423-469](horovod/ray/runner.py)

## Execution Modes

The RayExecutor provides different methods to execute code on workers:

### Function Execution

The `run` method executes a provided function on all workers:

```python
def train_fn():
    import horovod.torch as hvd
    hvd.init()
    # Training code here
    return hvd.rank()

# Execute on all workers
results = executor.run(train_fn)
```

Sources: [horovod/ray/runner.py:354-376](horovod/ray/runner.py), [test/single/test_ray.py:258-276](test/single/test_ray.py)

### Remote Function Execution

The `run_remote` method is similar to `run` but returns Ray object references instead of waiting for results:

```python
# Execute and get Ray object refs
future_results = executor.run_remote(train_fn)
# Get results when needed
results = ray.get(future_results)
```

Sources: [horovod/ray/runner.py:378-396](horovod/ray/runner.py), [test/single/test_ray.py:280-299](test/single/test_ray.py)

### Stateful Execution

The executor can also maintain state across calls by using an executable class:

```python
class Trainer:
    def __init__(self, learning_rate):
        import horovod.torch as hvd
        hvd.init()
        self.model = Model()
        self.optimizer = hvd.DistributedOptimizer(
            torch.optim.SGD(self.model.parameters(), lr=learning_rate))
        
    def train_epoch(self):
        # Training code
        return loss
        
# Start executor with executable class
executor.start(executable_cls=Trainer, executable_args=[0.01])

# Execute methods on the stateful objects
results = executor.execute(lambda w: w.train_epoch())
```

Sources: [horovod/ray/runner.py:292-322](horovod/ray/runner.py), [test/single/test_ray.py:305-327](test/single/test_ray.py)

## Network Interface Selection

Proper network interface selection is critical for distributed training performance. The Ray integration provides utilities to:

1. Detect available network interfaces on all nodes
2. Choose the optimal interface for communication
3. Set appropriate environment variables for NCCL and Gloo

Sources: [horovod/ray/utils.py:36-79](horovod/ray/utils.py), [horovod/ray/utils.py:82-87](horovod/ray/utils.py)

## Setup and Configuration

### Installation

To use Horovod with Ray, you need to install Horovod with Ray support:

```bash
pip install 'horovod[ray]'
```

### Basic Configuration

The `RayExecutor.create_settings()` method provides a way to configure the execution environment:

```python
settings = RayExecutor.create_settings(
    timeout_s=30,                    # Timeout for Gloo rendezvous
    placement_group_timeout_s=100,   # Timeout for placement group creation
    ssh_identity_file=None,          # SSH identity file for communication
    nics=None                        # Network interfaces for communication
)
```

Sources: [horovod/ray/runner.py:210-241](horovod/ray/runner.py)

## Using with Ray Client

Ray integration works seamlessly with Ray Client, which allows you to connect to a remote Ray cluster:

```python
# Connect to a remote Ray cluster
ray.init(address="ray://my-cluster-address:10001")

# Use RayExecutor as normal
executor = RayExecutor(settings, num_workers=4, use_gpu=True)
executor.start()
executor.run(train_fn)
executor.shutdown()
```

Sources: [test/single/test_ray.py:419-436](test/single/test_ray.py)

## Limitations

- The Ray integration currently only supports the Gloo backend for communication.
- Resource allocation assumes homogeneous nodes (same CPU/GPU configuration) for optimal performance.
- `ElasticRayExecutor` is deprecated as of v0.24.0 in favor of the unified `RayExecutor` API.

Sources: [docs/ray.rst:10-11](docs/ray.rst), [horovod/ray/elastic.py:184-186](horovod/ray/elastic.py)

## Examples

Here's a complete example of using RayExecutor for distributed training with PyTorch:

```python
import ray
import torch
import horovod.torch as hvd
from horovod.ray import RayExecutor

# Define the training function
def train_func():
    hvd.init()
    
    # Set up PyTorch with Horovod
    torch.cuda.set_device(hvd.local_rank())
    model = torch.nn.Sequential(torch.nn.Linear(2, 2))
    optimizer = torch.optim.SGD(model.parameters(), lr=0.01 * hvd.size())
    optimizer = hvd.DistributedOptimizer(optimizer)
    
    # Broadcast parameters from rank 0 to all other processes
    hvd.broadcast_parameters(model.state_dict(), root_rank=0)
    hvd.broadcast_optimizer_state(optimizer, root_rank=0)
    
    # Training loop
    for epoch in range(10):
        # Your training code here
        pass
        
    return hvd.rank()

# Initialize Ray
ray.init(address="auto")  # Connect to an existing Ray cluster or start a local one

# Create RayExecutor
settings = RayExecutor.create_settings(timeout_s=30)
executor = RayExecutor(
    settings,
    num_workers=4,
    use_gpu=True
)

# Start the executor
executor.start()

# Run the training function
results = executor.run(train_func)
print(f"Results from all workers: {results}")

# Shutdown the executor
executor.shutdown()
```

Sources: [test/single/test_ray.py:330-384](test/single/test_ray.py)

---

