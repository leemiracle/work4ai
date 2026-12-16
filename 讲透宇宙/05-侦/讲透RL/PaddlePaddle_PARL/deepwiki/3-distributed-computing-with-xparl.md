<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PARL · page 3 Distributed Computing with XPARL · fetched 2026-11-13 -->

# Distributed Computing with XPARL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)
- [docs/zh_CN/Overview.md](docs/zh_CN/Overview.md)
- [docs/zh_CN/tutorial/csv_logger.md](docs/zh_CN/tutorial/csv_logger.md)
- [docs/zh_CN/xparl/example1.md](docs/zh_CN/xparl/example1.md)
- [docs/zh_CN/xparl/example2.md](docs/zh_CN/xparl/example2.md)
- [parl/__init__.py](parl/__init__.py)
- [parl/remote/client.py](parl/remote/client.py)
- [parl/remote/cluster_monitor.py](parl/remote/cluster_monitor.py)
- [parl/remote/job.py](parl/remote/job.py)
- [parl/remote/master.py](parl/remote/master.py)
- [parl/remote/remote_constants.py](parl/remote/remote_constants.py)
- [parl/remote/remote_decorator.py](parl/remote/remote_decorator.py)
- [parl/remote/scripts.py](parl/remote/scripts.py)
- [parl/remote/tests/remote_class_test.py](parl/remote/tests/remote_class_test.py)
- [parl/remote/tests/utils_test.py](parl/remote/tests/utils_test.py)
- [parl/remote/utils.py](parl/remote/utils.py)
- [parl/remote/worker.py](parl/remote/worker.py)
- [parl/utils/csv_logger.py](parl/utils/csv_logger.py)
- [parl/utils/tests/csv_logger_test.py](parl/utils/tests/csv_logger_test.py)
- [parl/utils/tests/not_import_dl_framework_test.py](parl/utils/tests/not_import_dl_framework_test.py)
- [parl/utils/utils.py](parl/utils/utils.py)

</details>



XPARL is the distributed computing component of the PARL framework, designed to enable efficient parallel execution of reinforcement learning algorithms across multiple machines. It provides a seamless interface for distributing computation tasks without requiring users to handle the complexities of networking, job scheduling, or resource management.

For information about the core architecture of PARL, see [Core Architecture](#2). For specific details about how to use remote class execution, see [Remote Class Execution](#3.1). For more information about the master-worker architecture, see [Master-Worker Architecture](#3.2).

## Architecture Overview

```mermaid
graph TD
    subgraph "Client Side"
        Client["Client Code"] --> Connect["parl.connect()"]
        Client --> RemoteClass["@parl.remote_class\nDecorator"]
        RemoteClass --> RemoteObj["Remote Object"]
    end
    
    subgraph "Server Side"
        Master["Master Node"] --> WorkerMgr["Worker Manager"]
        WorkerMgr --> Workers["Worker Nodes"]
        Workers --> Jobs["Jobs"]
    end
    
    Connect --> Master
    RemoteObj -.-> Master
    Master --> JobAssignment["Job Assignment"]
    JobAssignment --> Jobs
    
    subgraph "Communication"
        Heartbeat["Heartbeat System"]
    end
    
    Master <--> Heartbeat
    Workers <--> Heartbeat
    RemoteObj <--> Heartbeat
    Jobs <--> Heartbeat
```

XPARL employs a master-worker architecture where:
- **Master Node**: Coordinates workers and manages job assignments
- **Worker Nodes**: Provide computing resources (CPU/GPU)
- **Jobs**: Execute actual tasks on workers
- **Client**: User interface for submitting tasks to the cluster

Sources: [parl/remote/master.py:32-109](parl/remote/master.py), [parl/remote/worker.py:41-73](parl/remote/worker.py), [parl/remote/job.py:55-107](parl/remote/job.py), [parl/remote/client.py:34-51](parl/remote/client.py)

## Key Components

### Master Node

The master node serves as the central coordinator for the XPARL cluster:
- Manages worker registration and resource allocation
- Receives job requests from clients
- Assigns jobs to workers based on available resources
- Monitors the health of workers through heartbeat mechanisms
- Maintains a queue of pending jobs when resources are limited

Sources: [parl/remote/master.py:32-112](parl/remote/master.py)

### Worker Node

Workers are nodes that provide computational resources to the cluster:
- Connect to the master and register their available resources (CPU/GPU)
- Create and manage job processes
- Monitor job health through heartbeats
- Replace failed jobs automatically
- Report resource usage and status to the master

Sources: [parl/remote/worker.py:41-71](parl/remote/worker.py)

### Job

Jobs are the actual processes that execute remote code:
- Run in separate processes on worker nodes
- Receive and execute commands from clients
- Send results back to clients
- Support loading of user-defined Python modules
- Enforce memory limits

Sources: [parl/remote/job.py:55-107](parl/remote/job.py)

### Client

The client provides an interface for users to interact with the cluster:
- Connects to the master node
- Sends job requests when users create instances of remote classes
- Transfers code and data to remote jobs
- Handles communication between user code and remote jobs

Sources: [parl/remote/client.py:34-51](parl/remote/client.py)

## Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant Master
    participant Worker
    participant Job
    
    User->>Client: parl.connect(master_address)
    Client->>Master: Connect request
    Master-->>Client: Connection established
    
    User->>Client: Create @remote_class instance
    Client->>Master: Request job allocation
    Master->>Worker: Allocate job
    Worker->>Job: Create job process
    Worker-->>Master: Job created
    Master-->>Client: Job address
    
    Client->>Job: Send class code & initialize
    Job-->>Client: Initialization complete
    
    User->>Client: Call remote method
    Client->>Job: Method call request
    Job->>Job: Execute method
    Job-->>Client: Method result
    Client-->>User: Return result
```

Sources: [parl/remote/client.py:318-384](parl/remote/client.py), [parl/remote/job.py:230-283](parl/remote/job.py), [parl/remote/job.py:297-326](parl/remote/job.py)

## Setting Up and Using XPARL

### Starting a Cluster

XPARL provides a command-line interface to set up and manage a cluster:

```bash
# Start a master node on port 6006
xparl start --port 6006

# Start a master node with 4 CPUs
xparl start --port 6006 --cpu_num 4

# Start a GPU cluster
xparl start --port 6006 --gpu_cluster
```

Sources: [parl/remote/scripts.py:104-196](parl/remote/scripts.py)

### Connecting Workers to a Cluster

To add computing resources to an existing cluster:

```bash
# Connect a worker with all available CPUs
xparl connect --address master_ip:6006

# Connect a worker with 8 CPUs
xparl connect --address master_ip:6006 --cpu_num 8

# Connect a worker with GPUs
xparl connect --address master_ip:6006 --gpu 0,1,2,3
```

Sources: [parl/remote/scripts.py:263-301](parl/remote/scripts.py)

### Connecting to a Cluster from Code

To use a cluster from your Python code:

```python
import parl

# Connect to the master node
parl.connect('master_ip:6006')

# Connect and distribute additional local files
parl.connect('master_ip:6006', distributed_files=['config.json', './models/*.py'])
```

Sources: [parl/remote/client.py:390-449](parl/remote/client.py)

## Remote Class Execution

The core feature of XPARL is the ability to execute classes remotely through the `@parl.remote_class` decorator:

```python
import parl

parl.connect('master_ip:6006')

@parl.remote_class
class Calculator:
    def add(self, a, b):
        return a + b

# This instance will be created on a remote worker
calc = Calculator()

# This method call will be executed remotely
result = calc.add(3, 4)
```

Sources: [parl/remote/remote_decorator.py:25-113](parl/remote/remote_decorator.py)

### Resource Allocation for Remote Classes

XPARL allows specifying resource requirements for remote classes:

```python
# Limit memory usage to 300MB
@parl.remote_class(max_memory=300)
class MemoryLimitedActor:
    ...

# Request 2 GPUs
@parl.remote_class(n_gpu=2)
class GPUActor:
    ...
```

Sources: [parl/remote/remote_decorator.py:25-113](parl/remote/remote_decorator.py)

### Synchronous vs Asynchronous Execution

XPARL supports both synchronous (wait) and asynchronous (no-wait) execution modes:

```python
# Synchronous execution (default)
@parl.remote_class
class SyncActor:
    ...

# Asynchronous execution
@parl.remote_class(wait=False)
class AsyncActor:
    ...

actor = AsyncActor()
# Returns immediately with a future object
future = actor.some_method()
# Later, block until the result is ready
result = future.get()
```

Sources: [parl/remote/remote_decorator.py:83-90](parl/remote/remote_decorator.py)

## File Distribution

XPARL automatically distributes Python files from the client's working directory to the workers. Additional files can be distributed using the `distributed_files` parameter:

```python
# Distribute specific files
parl.connect('master_ip:6006', 
            distributed_files=['config.json', 'model_weights.npy'])

# Distribute files using glob patterns
parl.connect('master_ip:6006', 
            distributed_files=['./*.npy', './models/*'])
```

Sources: [parl/remote/client.py:107-168](parl/remote/client.py)

## Heartbeat Mechanism

XPARL implements a robust heartbeat mechanism to detect and handle component failures:

```mermaid
graph TD
    subgraph "Heartbeat System"
        Client["Client"] -->|"Sends heartbeat"| JobHB["Job Heartbeat Server"]
        Master["Master"] -->|"Sends heartbeat"| WorkerHB["Worker Heartbeat Server"]
        Worker["Worker"] -->|"Sends heartbeat"| MasterHB["Master Heartbeat Server"]
        Job["Job"] -->|"Sends heartbeat"| ClientHB["Client Heartbeat Server"]
        
        JobHB -->|"Failure Detection"| Job
        WorkerHB -->|"Failure Detection"| Worker
        MasterHB -->|"Failure Detection"| Master
        ClientHB -->|"Failure Detection"| Client
    end
    
    style Client fill:#f9f,stroke:#333,stroke-width:1px
    style Master fill:#f9f,stroke:#333,stroke-width:1px
    style Worker fill:#f9f,stroke:#333,stroke-width:1px
    style Job fill:#f9f,stroke:#333,stroke-width:1px
```

Key features of the heartbeat system:
- Bidirectional heartbeats between components to detect failures
- Automatic cleanup of failed components
- Replacement of failed jobs with new ones
- Client notification when remote objects become unavailable

Sources: [parl/remote/client.py:217-226](parl/remote/client.py), [parl/remote/worker.py:209-223](parl/remote/worker.py), [parl/remote/job.py:137-141](parl/remote/job.py)

## Cluster Monitoring

XPARL provides a web-based monitoring interface to track cluster status:

- Resource usage (CPU, memory, GPU)
- Worker status and health
- Client connections and jobs
- Live logs from workers and jobs

The monitor URL is displayed when starting the cluster with `xparl start`.

Sources: [parl/remote/cluster_monitor.py:21-146](parl/remote/cluster_monitor.py)

## Common Use Cases

### Parallel Computation

XPARL excels at parallelizing CPU-bound tasks across multiple machines:

```python
import parl
import threading

parl.connect('master_ip:6006')

@parl.remote_class
class Counter:
    def count(self):
        sum = 0
        for i in range(100000000):
            sum += i
        return sum

# Create multiple instances and run in parallel
counters = [Counter() for _ in range(5)]
threads = []

for counter in counters:
    t = threading.Thread(target=counter.count)
    t.start()
    threads.append(t)

for t in threads:
    t.join()
```

Sources: [docs/zh_CN/xparl/example1.md:11-68](docs/zh_CN/xparl/example1.md)

### Non-Blocking Parallel Computation

XPARL also supports non-blocking parallel computation without threads:

```python
import parl

parl.connect('master_ip:6006')

@parl.remote_class(wait=False)
class Counter:
    def count(self):
        sum = 0
        for i in range(100000000):
            sum += i
        return sum

# Create multiple instances
counters = [Counter() for _ in range(5)]

# Start all computations (non-blocking)
futures = [counter.count() for counter in counters]

# Wait for results when needed
results = [future.get() for future in futures]
```

Sources: [docs/zh_CN/xparl/example2.md:30-52](docs/zh_CN/xparl/example2.md)

## Debugging Remote Code

Debugging remote code can be challenging since it runs on worker nodes. XPARL provides two approaches:

1. **Comment out the remote decorator** - Run the code locally first for debugging, then add the decorator back for distributed execution
2. **Use XPARL's log service** - Access remote logs through the web monitor provided by XPARL

Sources: [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:33-57](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)

## Performance Considerations

### Serialization

XPARL uses `cloudpickle` for serialization by default, but can use `pyarrow` for better performance with large NumPy arrays:

| Data Type | Recommended Serialization |
|-----------|---------------------------|
| Small objects | `cloudpickle` (default) |
| Large NumPy arrays | `pyarrow` (optional) |
| Python 3.8+ | Protocol 5 pickle (improved performance) |

Sources: [docs/locale/zh_CN/LC_MESSAGES/parallel_training.po:298-352](docs/locale/zh_CN/LC_MESSAGES/parallel_training.po)

### Data Types

For best performance, use native Python data types when passing data between local and remote objects:
- Integers, floats, strings
- Lists, dictionaries, tuples
- NumPy arrays
- Avoid custom classes that may have serialization issues

Sources: [docs/questions/distributed_training.rst:1-6](docs/questions/distributed_training.rst)

## Conclusion

XPARL provides a powerful and flexible framework for distributed computing that simplifies the process of running code across multiple machines. It is particularly well-suited for reinforcement learning tasks that can benefit from parallelization, but can be used for any CPU or GPU-intensive computation.

The combination of simple client interface (`@parl.remote_class` decorator), robust infrastructure (master-worker architecture), and effective resource management makes XPARL an excellent choice for scaling computation beyond a single machine.

---

