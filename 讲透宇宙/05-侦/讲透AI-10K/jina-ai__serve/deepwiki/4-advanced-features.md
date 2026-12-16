<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/serve · page 4 Advanced Features · fetched 2026-11-19 -->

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

