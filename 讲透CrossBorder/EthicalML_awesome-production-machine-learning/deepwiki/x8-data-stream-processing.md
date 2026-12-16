<!-- source: DeepWiki mcp.deepwiki.com · repo EthicalML/awesome-production-machine-learning · extra page Data Stream Processing · fetched 2026-11-17 -->

# Data Stream Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section documents real-time data stream processing frameworks and libraries that enable continuous ingestion, transformation, and analysis of data as it arrives. These tools are critical for production ML systems that require low-latency processing of high-volume data streams, including event-driven ML pipelines, online learning systems, and real-time feature computation.

For batch-oriented workflow orchestration, see [Data Pipeline Tools](#2.1.2). For storage backends optimized for streaming data, see [Data Storage Optimization](#2.1.1). For frameworks focused on training with streaming data, see [Computation and Communication Optimization](#2.3.1).

**Sources**: [README.md:239-250]()

## Overview

Data stream processing frameworks in this curated list fall into three primary categories:

1. **Unified Batch/Stream Processing Engines** - Frameworks that provide a single programming model for both batch and streaming workloads (Apache Beam, Apache Flink, Apache Spark)

2. **Message Broker-Based Systems** - Frameworks built around publish-subscribe messaging patterns (Apache Kafka, Apache Samza, FastStream)

3. **ML-Specific Streaming Libraries** - Libraries optimized for machine learning training and inference workloads (MosaicML Streaming, TensorStore, MOA)

These tools enable production ML systems to process data continuously rather than in discrete batches, supporting use cases like real-time model serving with feature computation, online learning, and stream mining.

**Sources**: [README.md:239-250]()

## Stream Processing Architecture Patterns

### Conceptual Stream Processing Pipeline

```mermaid
graph LR
    subgraph "Data Sources"
        Events["Event Streams"]
        Sensors["IoT/Sensors"]
        Logs["Application Logs"]
        DB["Database CDC"]
    end
    
    subgraph "Message Brokers"
        Kafka["Apache Kafka<br/>kafka clusters"]
        RabbitMQ["RabbitMQ"]
        NATS["NATS"]
    end
    
    subgraph "Stream Processing Engines"
        Flink["Apache Flink<br/>stream processing"]
        Spark["Apache Spark Streaming<br/>micro-batch"]
        Beam["Apache Beam<br/>unified model"]
        Samza["Apache Samza<br/>YARN integration"]
        Bytewax["Bytewax<br/>Python/Rust"]
        FastStream["FastStream<br/>broker-agnostic"]
    end
    
    subgraph "ML-Specific Processing"
        MOA["MOA<br/>stream mining"]
        MosaicStreaming["MosaicML Streaming<br/>distributed training"]
        TensorStore["TensorStore<br/>multi-dimensional arrays"]
    end
    
    subgraph "Outputs"
        FeatureStore["Feature Store"]
        Models["Online Learning Models"]
        Analytics["Real-time Analytics"]
        Storage["Data Lake/Warehouse"]
    end
    
    Events --> Kafka
    Sensors --> Kafka
    Logs --> RabbitMQ
    DB --> NATS
    
    Kafka --> Flink
    Kafka --> Samza
    Kafka --> Spark
    RabbitMQ --> FastStream
    NATS --> FastStream
    
    Flink --> FeatureStore
    Spark --> Analytics
    Samza --> Models
    
    Kafka --> MOA
    MOA --> Models
    
    MosaicStreaming --> Models
    TensorStore --> MosaicStreaming
    
    Bytewax --> FeatureStore
    Bytewax --> Analytics
    
    FastStream --> FeatureStore
    
    Beam --> Storage
    Beam --> FeatureStore
```

This diagram illustrates how stream processing frameworks integrate into production ML systems. Message brokers (Kafka, RabbitMQ, NATS) provide durable, scalable event storage, while processing engines transform streams into ML-ready features or perform real-time model updates.

**Sources**: [README.md:239-250]()

## Framework Categories

### Unified Batch and Stream Processing

#### Apache Beam

Apache Beam provides a unified programming model that abstracts over both batch and streaming execution modes. The framework separates the logical pipeline definition from the physical execution engine (runners).

**Key Characteristics**:
- Unified API for batch and streaming
- Multiple runner backends (Flink, Spark, Dataflow)
- Windowing and triggering abstractions
- Time-based processing semantics (event time vs. processing time)

**Typical Use Cases**:
- ETL pipelines that need to run in both batch and streaming modes
- Multi-cloud deployments requiring portability across execution engines
- Complex windowing and aggregation logic over unbounded data

**Sources**: [README.md:240]()

#### Apache Flink

Apache Flink is a true stream-first processing engine with built-in support for both bounded (batch) and unbounded (streaming) data processing.

**Key Characteristics**:
- Native streaming engine with event-time processing
- Stateful computation with fault-tolerant state management
- Exactly-once processing guarantees
- Rich windowing and complex event processing capabilities
- Low-latency processing (milliseconds to seconds)

**Integration Points**:
- Connects to Kafka for event ingestion
- Supports Hadoop YARN and Kubernetes for cluster management
- Integrates with feature stores for real-time feature computation
- Works with model serving frameworks for online predictions

**Sources**: [README.md:241]()

#### Apache Spark Streaming

Spark Streaming extends the Apache Spark batch processing framework with micro-batch stream processing capabilities.

**Key Characteristics**:
- Micro-batch processing model (processes streams as small batches)
- Leverages Spark's RDD/DataFrame APIs
- Stateful exactly-once semantics
- Integration with Spark MLlib for streaming ML
- Higher latency than true streaming engines (seconds to minutes)

**Trade-offs**:
- Higher throughput than Flink for large batch sizes
- Higher latency than Flink due to micro-batching
- Easier for teams already using Spark for batch processing
- Better for ML training pipelines that can tolerate batch delays

**Sources**: [README.md:244]()

### Message Broker and Integration Frameworks

#### Apache Kafka

While primarily a distributed message broker, Kafka is foundational to most streaming ML architectures. The Kafka client libraries enable applications to produce and consume event streams.

**Key Characteristics**:
- Distributed, partitioned, replicated commit log
- Horizontal scalability via partitioning
- Persistent storage of events
- Consumer groups for parallel processing
- Exactly-once semantics with idempotent producers

**Role in ML Systems**:
- Central event bus for all streaming data
- Source for feature computation pipelines
- Storage for model predictions and feedback
- Coordination between training and serving systems

**Sources**: [README.md:242]()

#### Apache Samza

Samza is a stream processing framework tightly integrated with Kafka and Hadoop YARN.

**Key Characteristics**:
- Uses Kafka as both message broker and storage layer
- YARN integration for resource management
- Local state management with changelog-based fault tolerance
- Designed for long-running streaming jobs

**Architecture**:
- Each task maintains local state backed by Kafka changelog
- Partitioned processing aligned with Kafka partitions
- Container-based deployment via YARN

**Sources**: [README.md:243]()

#### FastStream

FastStream provides a broker-agnostic Python framework for building streaming applications with an API inspired by FastAPI.

**Key Characteristics**:
- Supports multiple brokers: Kafka, RabbitMQ, NATS
- Type-safe message handling with Pydantic
- Automatic API documentation generation
- Easy integration with web frameworks
- Dependency injection pattern similar to FastAPI

**ML Use Cases**:
- Building event-driven model serving APIs
- Real-time feature computation microservices
- Online learning feedback loops
- Model monitoring and observability pipelines

**Sources**: [README.md:246]()

### ML-Optimized Streaming Frameworks

#### MosaicML Streaming

MosaicML Streaming provides deterministic, high-performance streaming of large datasets from cloud storage for distributed model training.

**Key Characteristics**:
- Optimized for distributed deep learning workloads
- Deterministic ordering for reproducible training
- Efficient cloud storage integration (S3, GCS, Azure)
- Minimal preprocessing overhead
- Designed for large-scale LLM training

**Architecture Pattern**:
```mermaid
graph TB
    subgraph "Cloud Storage"
        S3["S3/GCS/Azure Blob<br/>dataset shards"]
    end
    
    subgraph "Training Cluster"
        Streaming1["MosaicML Streaming<br/>worker 1"]
        Streaming2["MosaicML Streaming<br/>worker 2"]
        StreamingN["MosaicML Streaming<br/>worker N"]
    end
    
    subgraph "Training Framework"
        PyTorch1["PyTorch DataLoader<br/>GPU 1"]
        PyTorch2["PyTorch DataLoader<br/>GPU 2"]
        PyTorchN["PyTorch DataLoader<br/>GPU N"]
    end
    
    S3 --> Streaming1
    S3 --> Streaming2
    S3 --> StreamingN
    
    Streaming1 --> PyTorch1
    Streaming2 --> PyTorch2
    StreamingN --> PyTorchN
```

**Sources**: [README.md:248]()

#### MOA (Massive Online Analysis)

MOA is a framework specifically designed for stream mining and online machine learning on unbounded data streams.

**Key Characteristics**:
- Algorithms for classification, regression, clustering on streams
- Concept drift detection and adaptation
- Evaluation framework for streaming algorithms
- Integration with Weka data mining toolkit

**ML Capabilities**:
- Incremental learning algorithms (Hoeffding Trees, SGD)
- Ensemble methods for streaming data
- Change detection algorithms
- Performance evaluation on evolving data distributions

**Sources**: [README.md:247]()

#### TensorStore

TensorStore is a library for reading and writing large multi-dimensional arrays, particularly useful for streaming tensor data in ML training pipelines.

**Key Characteristics**:
- Efficient I/O for multi-dimensional arrays
- Support for chunked storage formats (Zarr, N5, Neuroglancer Precomputed)
- Async I/O operations
- Cloud storage integration

**ML Use Cases**:
- Streaming large model checkpoints during training
- Efficient loading of high-dimensional training data
- Incremental writing of embeddings and feature tensors
- Large-scale computer vision and 3D data processing

**Sources**: [README.md:249]()

### Python-Native Stream Processing

#### Bytewax

Bytewax provides a Python-centric stateful stream processing framework built on a high-performance Rust engine.

**Key Characteristics**:
- Python API with Rust execution engine
- Stateful dataflow processing
- Windowing and aggregation primitives
- Recovery and fault tolerance mechanisms
- Native Python operators for ML libraries

**Architecture**:
```mermaid
graph LR
    subgraph "Python API Layer"
        Dataflow["Dataflow Definition<br/>Python operators"]
    end
    
    subgraph "Rust Execution Engine"
        Runtime["Bytewax Runtime<br/>stateful processing"]
        State["State Management<br/>checkpointing"]
    end
    
    subgraph "Input Sources"
        Kafka["Kafka Topics"]
        Files["File Systems"]
        APIs["HTTP APIs"]
    end
    
    subgraph "Output Sinks"
        FeatureStore["Feature Store"]
        Database["Databases"]
        Queue["Message Queues"]
    end
    
    Input --> Dataflow
    Dataflow --> Runtime
    Runtime --> State
    Runtime --> Output
    
    Kafka --> Input["Input Connectors"]
    Files --> Input
    APIs --> Input
    
    Output["Output Connectors"] --> FeatureStore
    Output --> Database
    Output --> Queue
```

**ML Integration Points**:
- Real-time feature engineering with NumPy, Pandas
- Online model inference with scikit-learn, PyTorch
- Streaming feature computation for feature stores
- Real-time model monitoring and alerting

**Sources**: [README.md:245]()

## Stream Processing Patterns in ML Pipelines

### Real-Time Feature Computation

Stream processing frameworks enable computing features from raw events immediately as they arrive:

```mermaid
graph LR
    subgraph "Event Stream"
        Events["User Events<br/>clicks, views, purchases"]
    end
    
    subgraph "Stream Processing"
        Window["Windowing<br/>tumbling/sliding/session"]
        Aggregate["Aggregation<br/>count, sum, avg"]
        Enrich["Enrichment<br/>join with reference data"]
    end
    
    subgraph "Feature Store"
        Online["Online Features<br/>low-latency serving"]
        Offline["Offline Features<br/>batch training"]
    end
    
    subgraph "Downstream"
        Serving["Model Serving"]
        Training["Model Training"]
    end
    
    Events --> Window
    Window --> Aggregate
    Aggregate --> Enrich
    
    Enrich --> Online
    Enrich --> Offline
    
    Online --> Serving
    Offline --> Training
```

Common stream processing operations for feature engineering:
- **Windowed Aggregations**: Count of events in last 1 hour, 24 hours, 7 days
- **Sessionization**: Group events into user sessions
- **Stream-Stream Joins**: Join event streams (e.g., clicks with impressions)
- **Stream-Table Joins**: Enrich events with slowly-changing dimension data
- **Stateful Computations**: Running totals, exponential moving averages

**Sources**: [README.md:239-250]()

### Online Learning and Model Updates

Stream processing enables continuous model training and updates:

```mermaid
graph TB
    subgraph "Data Stream"
        Stream["Event Stream<br/>features + labels"]
    end
    
    subgraph "Stream Processing"
        Buffer["Mini-batch Buffer"]
        MOAFramework["MOA Stream Mining<br/>incremental algorithms"]
    end
    
    subgraph "Model Management"
        ModelRegistry["Model Registry<br/>versioned models"]
        OnlineModel["Online Model<br/>incrementally updated"]
    end
    
    subgraph "Serving"
        Inference["Inference Service<br/>predictions"]
        Feedback["Feedback Loop<br/>prediction + outcome"]
    end
    
    Stream --> Buffer
    Buffer --> MOAFramework
    
    MOAFramework --> OnlineModel
    OnlineModel --> ModelRegistry
    OnlineModel --> Inference
    
    Inference --> Feedback
    Feedback --> Stream
```

Frameworks like MOA support:
- Incremental classification (Hoeffding Trees, Naive Bayes)
- Online regression (stochastic gradient descent)
- Concept drift detection (ADWIN, DDM, EDDM)
- Ensemble methods (streaming random forests, boosting)

**Sources**: [README.md:247]()

### Distributed Training Data Streaming

Large-scale model training benefits from deterministic streaming of training data:

```mermaid
graph TB
    subgraph "Cloud Storage"
        Shards["Dataset Shards<br/>S3/GCS buckets"]
    end
    
    subgraph "Training Nodes"
        Node1["Training Node 1<br/>MosaicML Streaming"]
        Node2["Training Node 2<br/>MosaicML Streaming"]
        NodeN["Training Node N<br/>MosaicML Streaming"]
    end
    
    subgraph "GPU Memory"
        GPU1["GPU 1 Batch"]
        GPU2["GPU 2 Batch"]
        GPUN["GPU N Batch"]
    end
    
    subgraph "Training Loop"
        Forward["Forward Pass"]
        Backward["Backward Pass"]
        Sync["Gradient Sync"]
    end
    
    Shards --> Node1
    Shards --> Node2
    Shards --> NodeN
    
    Node1 --> GPU1
    Node2 --> GPU2
    NodeN --> GPUN
    
    GPU1 --> Forward
    GPU2 --> Forward
    GPUN --> Forward
    
    Forward --> Backward
    Backward --> Sync
    Sync --> Node1
    Sync --> Node2
    Sync --> NodeN
```

MosaicML Streaming optimizes for:
- **Deterministic Ordering**: Reproducible training runs
- **Efficient Prefetching**: Minimize GPU idle time
- **Sharded Downloads**: Parallel data loading from cloud storage
- **Resume Support**: Checkpoint and resume from specific data points

**Sources**: [README.md:248]()

## Integration with ML Ecosystem

### Relationship with Other Components

Stream processing frameworks integrate with multiple components in the MLOps stack:

| Component Category | Stream Processing Role | Example Integration |
|-------------------|----------------------|---------------------|
| **Feature Stores** (2.2.1) | Compute online features | Flink → FEAST for real-time feature serving |
| **Data Storage** (2.1.1) | Sink processed streams | Kafka → Delta Lake for queryable history |
| **Model Serving** (2.5) | Real-time inference | FastStream → vLLM for event-driven predictions |
| **Monitoring** (2.6.1) | Stream metrics and logs | Flink → Evidently for drift detection |
| **Training Orchestration** (2.3.2) | Online training pipelines | Bytewax → MLflow for continuous training |

**Sources**: [README.md:239-250](), [README.md:376-380](), [README.md:213-238](), [README.md:252-296](), [README.md:297-359]()

### Common Deployment Patterns

```mermaid
graph TB
    subgraph "Infrastructure Layer"
        K8s["Kubernetes Cluster"]
        YARN["Hadoop YARN<br/>for Samza"]
    end
    
    subgraph "Message Layer"
        KafkaCluster["Kafka Cluster<br/>partitioned topics"]
    end
    
    subgraph "Processing Layer"
        FlinkJob["Flink Jobs<br/>feature computation"]
        SamzaTask["Samza Tasks<br/>stream processing"]
        BytewaxFlow["Bytewax Dataflows<br/>Python processing"]
    end
    
    subgraph "Storage Layer"
        FeatureDB["Feature Store<br/>online + offline"]
        StateStore["State Backends<br/>RocksDB, Redis"]
    end
    
    subgraph "Serving Layer"
        ModelAPI["Model Serving API<br/>real-time predictions"]
    end
    
    K8s --> FlinkJob
    K8s --> BytewaxFlow
    YARN --> SamzaTask
    
    KafkaCluster --> FlinkJob
    KafkaCluster --> SamzaTask
    KafkaCluster --> BytewaxFlow
    
    FlinkJob --> StateStore
    SamzaTask --> StateStore
    
    FlinkJob --> FeatureDB
    BytewaxFlow --> FeatureDB
    
    FeatureDB --> ModelAPI
```

**Deployment Considerations**:
- **Kubernetes**: Flink, Spark, Bytewax deploy as containerized applications
- **YARN**: Samza integrates with Hadoop ecosystem for resource management
- **State Management**: Stateful operators require checkpointing to persistent storage
- **Scaling**: Auto-scaling based on lag metrics, throughput, or resource utilization

**Sources**: [README.md:239-250]()

## Framework Selection Criteria

### Decision Matrix

| Requirement | Recommended Frameworks | Rationale |
|------------|----------------------|-----------|
| **Python-first ML teams** | Bytewax, FastStream, MOA | Native Python APIs, easy integration with ML libraries |
| **Low latency (<100ms)** | Apache Flink, Bytewax | True streaming engines with event-time processing |
| **High throughput batch** | Apache Spark Streaming, Apache Beam | Micro-batch processing optimized for large volumes |
| **Multi-cloud portability** | Apache Beam | Unified API with multiple runner backends |
| **Kafka-centric architecture** | Apache Samza, Apache Flink | Tight integration with Kafka ecosystem |
| **Distributed LLM training** | MosaicML Streaming | Optimized for large-scale model training |
| **Online learning** | MOA | Built-in streaming ML algorithms |
| **Multi-dimensional arrays** | TensorStore | Efficient chunked tensor I/O |
| **Event-driven microservices** | FastStream | FastAPI-inspired async framework |
| **Existing Spark investment** | Apache Spark Streaming | Leverage existing Spark infrastructure |

**Sources**: [README.md:239-250]()

### Performance Characteristics

| Framework | Latency | Throughput | State Size | Fault Tolerance |
|-----------|---------|-----------|------------|----------------|
| Apache Flink | Milliseconds | Very High | Terabytes | Exactly-once |
| Apache Spark Streaming | Seconds | Very High | Gigabytes-Terabytes | Exactly-once |
| Apache Beam | Varies by runner | Varies | Varies | Depends on runner |
| Apache Kafka | N/A (broker) | Very High | Petabytes | At-least-once |
| Apache Samza | Milliseconds-Seconds | High | Gigabytes | At-least-once |
| Bytewax | Milliseconds | Medium-High | Gigabytes | At-least-once |
| FastStream | Milliseconds | Medium | Limited | Depends on broker |
| MOA | Milliseconds | Medium | Limited | Application-dependent |
| MosaicML Streaming | Seconds (training batches) | Very High | N/A (stateless) | Checkpoint-based |

**Sources**: [README.md:239-250]()

## Tool Listing

The following table provides quick reference to all stream processing frameworks curated in this repository:

| Framework | Primary Language | Key Strength | GitHub Stars |
|-----------|-----------------|--------------|--------------|
| [Apache Beam](https://github.com/apache/beam) | Java, Python | Unified batch/stream API | ~7.8k |
| [Apache Flink](https://github.com/apache/flink) | Java, Scala | True streaming, low latency | ~24k |
| [Apache Kafka](https://github.com/apache/kafka) | Java, Scala | Distributed messaging | ~29k |
| [Apache Samza](https://github.com/apache/samza) | Java, Scala | Kafka-native streaming | ~800+ |
| [Apache Spark](https://github.com/apache/spark) | Scala, Java, Python | Micro-batch, high throughput | ~40k |
| [Bytewax](https://github.com/bytewax/bytewax) | Python, Rust | Python-native streaming | ~1.6k |
| [FastStream](https://github.com/airtai/faststream) | Python | Broker-agnostic, FastAPI-like | ~2.6k |
| [MOA](https://github.com/Waikato/moa) | Java | Stream mining algorithms | ~600+ |
| [MosaicML Streaming](https://github.com/mosaicml/streaming) | Python | LLM training data streams | ~300+ |
| [TensorStore](https://github.com/google/tensorstore) | C++, Python | Multi-dimensional array I/O | ~1.3k |

**Sources**: [README.md:239-250]()

## References and Further Reading

For complete tool descriptions, repository links, and inclusion criteria, see the main repository documentation at [README.md:239-250](). 

Related sections:
- [Data Pipeline Tools](#2.1.2) - Batch-oriented workflow orchestration
- [Data Storage Optimization](#2.1.1) - Storage backends for streaming data
- [Feature Stores](#2.2.1) - Online/offline feature serving systems
- [Evaluation and Monitoring](#2.6.1) - Real-time model monitoring

**Sources**: [README.md:1-610]()

---

