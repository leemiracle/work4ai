<!-- source: DeepWiki mcp.deepwiki.com · repo EthicalML/awesome-production-machine-learning · extra page Data Storage Optimization · fetched 2026-11-17 -->

# Data Storage Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents tools and technologies for optimizing data storage in production machine learning systems. Data storage optimization encompasses format selection, database technologies, compression strategies, and specialized storage systems designed for high-volume ML workloads including training data, embeddings, model artifacts, and time-series telemetry.

For related data infrastructure topics, see:
- Data pipeline orchestration: [Data Pipeline Tools](#2.1.2)
- Stream processing: [Data Stream Processing](#2.1.4)
- Feature storage: [Feature Stores](#2.2.1)
- Model artifact versioning: [Model Storage and Versioning](#2.4.2)

The tools documented here address distinct storage optimization challenges: columnar data formats for analytics efficiency, data lake platforms for ACID transactions at scale, vector databases for similarity search, OLAP databases for real-time aggregations, and specialized formats for model serialization.

**Sources:** [README.md:213-237]()

## Storage Technology Categories

The repository organizes storage optimization tools into seven primary categories based on their technical architecture and ML workload requirements:

| Category | Primary Use Case | Representative Tools | Key Optimization |
|----------|-----------------|---------------------|------------------|
| **Columnar Formats** | Analytics, batch processing | Apache Arrow, Apache Parquet | CPU cache efficiency, compression |
| **Data Lakes** | Versioned datasets, ACID guarantees | Delta Lake, Apache Iceberg, Apache Hudi | Transaction semantics, schema evolution |
| **OLAP Databases** | Real-time aggregations | ClickHouse, Apache Druid, Apache Pinot | Column-oriented queries, distributed aggregation |
| **Vector Databases** | Embedding similarity search | Milvus, Weaviate, Chroma, Qdrant, pgvector | ANN indices, GPU acceleration |
| **Time-Series DBs** | Metrics, monitoring | InfluxDB, TimescaleDB | Temporal indexing, downsampling |
| **Object Storage** | Petascale datasets | AIStore, Alluxio | Distributed caching, S3 compatibility |
| **Model Formats** | Serialization, portability | Safetensors, ONNX, GGML | Zero-copy loading, framework interop |

**Sources:** [README.md:213-237]()

## Columnar Storage Formats

### Apache Arrow and Parquet

```mermaid
graph TB
    subgraph "In-Memory Layer"
        arrow["Apache Arrow<br/>arrow-cpp, pyarrow"]
    end
    
    subgraph "On-Disk Layer"
        parquet["Apache Parquet<br/>parquet-java"]
    end
    
    subgraph "Computation Frameworks"
        pandas["Pandas DataFrames"]
        spark["Spark RDDs"]
        dask["Dask Arrays"]
        cudf["cuDF GPU DataFrames"]
    end
    
    subgraph "Storage Backends"
        s3["S3/GCS/Azure Blob"]
        hdfs["HDFS"]
        local["Local Filesystem"]
    end
    
    arrow --> pandas
    arrow --> spark
    arrow --> dask
    arrow --> cudf
    
    parquet --> s3
    parquet --> hdfs
    parquet --> local
    
    arrow -.->|"serialize"| parquet
    parquet -.->|"deserialize"| arrow
```

**Apache Arrow** provides a language-agnostic in-memory columnar data format optimized for analytics workloads. The format enables zero-copy reads between processes and efficient vectorized operations on modern CPUs through SIMD instructions. Arrow's memory layout is compatible with Pandas, Spark, and GPU frameworks like cuDF.

**Apache Parquet** implements a columnar storage format for on-disk persistence with advanced compression and encoding schemes. Parquet files support predicate pushdown, enabling query engines to skip reading irrelevant column chunks. The format stores metadata (schema, statistics) separately from data, allowing efficient query planning.

The Arrow-Parquet combination forms the foundation of most modern ML data pipelines: Arrow for in-memory computation, Parquet for durable storage. This architecture appears throughout the repository's data pipeline tools.

**Sources:** [README.md:216](), [README.md:221]()

### Zarr for N-Dimensional Arrays

The `zarr-python` library provides chunked, compressed storage for N-dimensional arrays, particularly suited for scientific computing and large tensor datasets. Zarr's key optimization is its ability to parallelize both compression and I/O operations across chunks, enabling efficient distributed processing.

Zarr arrays are stored as directory hierarchies where each chunk is a separate file, allowing cloud object stores to serve as high-performance array backends. This design is particularly relevant for storing intermediate activations, gradient checkpoints, or large embedding matrices in distributed training scenarios.

**Sources:** [README.md:237]()

## Data Lake Technologies

### ACID-Compliant Table Formats

```mermaid
graph LR
    subgraph "Delta Lake Architecture"
        delta_log["_delta_log/<br/>transaction log"]
        delta_data["parquet files"]
        delta_api["delta-io/delta<br/>DeltaTable API"]
    end
    
    subgraph "Iceberg Architecture"
        ice_meta["metadata.json<br/>manifests"]
        ice_data["parquet/avro/orc"]
        ice_api["apache/iceberg<br/>Table API"]
    end
    
    subgraph "Hudi Architecture"
        hudi_timeline[".hoodie/<br/>timeline metadata"]
        hudi_data["base + log files"]
        hudi_api["apache/hudi<br/>HoodieTable API"]
    end
    
    subgraph "Query Engines"
        spark["Spark SQL"]
        presto["Presto/Trino"]
        flink["Flink SQL"]
    end
    
    delta_api --> spark
    ice_api --> presto
    hudi_api --> flink
```

**Delta Lake**, **Apache Iceberg**, and **Apache Hudi** implement transactional semantics on top of object storage (S3, GCS, Azure Blob). These systems solve critical ML infrastructure problems:

**Delta Lake** (databricks/delta) maintains an ordered transaction log in the `_delta_log` directory. Each commit appends a JSON file describing the operation (insert/update/delete), enabling ACID guarantees without distributed coordination. Delta's time travel feature allows accessing historical dataset versions by replaying the log to a specific commit.

**Apache Iceberg** decouples table metadata from data files using a three-level hierarchy: metadata files point to manifest lists, which point to manifests, which point to data files. This indirection enables atomic table updates and efficient metadata operations. Iceberg's hidden partitioning allows schema evolution without rewriting data.

**Apache Hudi** optimizes for streaming workloads with two storage types: Copy-on-Write (CoW) for read-heavy workloads and Merge-on-Read (MoR) for write-heavy workloads. Hudi's `.hoodie` directory contains a timeline of commits, compactions, and cleaning operations. The system supports incremental pulls, allowing downstream pipelines to consume only changed records.

All three formats integrate with the ecosystem documented in [Computation and Communication Optimisation](#2.3.1) (Spark, Flink) and [Data Stream Processing](#2.1.4) (Kafka, Beam).

**Sources:** [README.md:218-219](), [README.md:226]()

## OLAP and Real-Time Analytics Databases

### ClickHouse Architecture

```mermaid
graph TB
    subgraph "ClickHouse Deployment"
        ch_server["clickhouse-server"]
        ch_client["clickhouse-client"]
        
        subgraph "Storage Engine"
            mergetree["MergeTree<br/>Primary index + parts"]
            replicated["ReplicatedMergeTree<br/>ZooKeeper coordination"]
        end
        
        subgraph "Optimizations"
            compression["LZ4/ZSTD compression"]
            vectorized["Vectorized query execution"]
            codegen["Runtime code generation"]
        end
    end
    
    subgraph "ML Use Cases"
        feature_eng["Feature aggregation"]
        monitoring["Model performance metrics"]
        embeddings["Embedding storage + search"]
    end
    
    ch_server --> mergetree
    ch_server --> replicated
    
    mergetree --> compression
    mergetree --> vectorized
    mergetree --> codegen
    
    ch_client --> feature_eng
    ch_client --> monitoring
    ch_client --> embeddings
```

**ClickHouse** is a columnar OLAP database optimized for analytical queries over large datasets. The `ClickHouse/ClickHouse` repository implements several key optimizations for ML workloads:

The **MergeTree** table engine stores data in sorted parts that are periodically merged. Each part contains:
- Primary index (sparse index on sorted keys)
- Column data files (compressed, columnar)
- Marks file (offset pointers for column chunks)

ClickHouse achieves sub-second query performance on billions of rows through:
1. **Vectorized execution**: Processing data in SIMD-friendly batches
2. **Sparse indexing**: Skipping irrelevant data blocks using min/max statistics
3. **Compression**: LZ4 for speed or ZSTD for space, applied per-column
4. **Code generation**: JIT compilation of query execution pipelines

For ML systems, ClickHouse excels at feature aggregation (rolling windows, group-by operations) and storing model monitoring metrics. The database supports approximate algorithms (quantiles, sampling) for exploratory analysis on terabyte-scale datasets.

**Sources:** [README.md:225]()

### Apache Druid and Pinot

**Apache Druid** and **Apache Pinot** target similar use cases but with different architectural trade-offs:

**Druid** (`apache/druid`) organizes data into segments containing compressed columnar data and inverted indices. The system maintains three node types: Historical nodes (query execution), Broker nodes (query routing), and Coordinator nodes (segment management). Druid's real-time ingestion pipeline supports streaming data from Kafka with exactly-once semantics.

**Pinot** (`apache/pinot`) optimizes for ultra-low latency queries (millisecond p99) through aggressive pre-aggregation and inverted indices. The system uses StarTree indices for multi-dimensional OLAP cubes, enabling fast drill-down queries without scanning raw data.

Both systems integrate with [Data Stream Processing](#2.1.4) tools for real-time ingestion and [Evaluation and Monitoring](#2.6.1) platforms for model performance dashboards.

**Sources:** [README.md:217](), [README.md:222]()

## Vector Databases for Embeddings

### Taxonomy of Vector Search Systems

```mermaid
graph TB
    subgraph "Vector Database Landscape"
        subgraph "Standalone Databases"
            milvus["Milvus<br/>milvus-io/milvus<br/>GPU-accelerated ANN"]
            weaviate["Weaviate<br/>weaviate/weaviate<br/>GraphQL + RESTful"]
            qdrant["Qdrant<br/>qdrant/qdrant<br/>Rust-based, payload filtering"]
        end
        
        subgraph "Embedded Libraries"
            chroma["Chroma<br/>chroma-core/chroma<br/>Embedded + client-server"]
            faiss["Faiss<br/>facebookresearch/faiss<br/>C++ library, multiple indices"]
        end
        
        subgraph "Database Extensions"
            pgvector["pgvector<br/>pgvector/pgvector<br/>Postgres extension"]
            postgresml["PostgresML<br/>postgresml/postgresml<br/>SQL-based ML"]
        end
        
        subgraph "Application-Specific"
            gptcache["GPTCache<br/>zilliztech/GPTCache<br/>LLM response cache"]
            marqo["Marqo<br/>marqo-ai/marqo<br/>End-to-end search"]
        end
    end
    
    subgraph "Index Types"
        hnsw["HNSW<br/>Hierarchical NSW"]
        ivf["IVF<br/>Inverted File Index"]
        pq["PQ<br/>Product Quantization"]
    end
    
    milvus --> hnsw
    milvus --> ivf
    faiss --> pq
    qdrant --> hnsw
```

Vector databases solve the approximate nearest neighbor (ANN) search problem critical for embedding-based ML systems: retrieval-augmented generation (RAG), recommendation systems, and semantic search.

**Sources:** [README.md:224](), [README.md:228-236]()

### Milvus Architecture

**Milvus** (`milvus-io/milvus`) implements a cloud-native vector database with the following components:

- **Proxy**: Request routing and result aggregation
- **Query nodes**: Execute vector search operations
- **Data nodes**: Handle data persistence to object storage
- **Index nodes**: Build and maintain vector indices
- **Coordinator services**: Meta, query, data, and index coordination

Milvus supports multiple index types:
- **HNSW**: High recall, moderate build time, graph-based traversal
- **IVF_FLAT**: Fast build, clustering-based search
- **IVF_PQ**: High compression via product quantization
- **GPU_IVF_FLAT**: GPU-accelerated for high-throughput scenarios

The system stores vectors in MinIO/S3 and metadata in etcd, enabling horizontal scaling for billion-scale embedding collections. Integration with [Industry Strength Information Retrieval](#2.7.5) tools (LangChain, LlamaIndex) makes Milvus a common choice for RAG pipelines.

**Sources:** [README.md:230]()

### pgvector and PostgresML

**pgvector** (`pgvector/pgvector`) extends PostgreSQL with vector similarity search capabilities. The extension adds a `vector` data type and distance operators (`<->` for L2, `<#>` for inner product, `<=>` for cosine).

```sql
-- Example from pgvector documentation
CREATE TABLE embeddings (id bigserial PRIMARY KEY, embedding vector(1536));
CREATE INDEX ON embeddings USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);
SELECT * FROM embeddings ORDER BY embedding <-> '[0.1, 0.2, ...]' LIMIT 5;
```

**PostgresML** (`postgresml/postgresml`) builds on pgvector by adding SQL-based machine learning. The extension exposes functions for model training (`pgml.train`), prediction (`pgml.predict`), and embedding generation (`pgml.embed`). This enables in-database feature engineering and inference without ETL to external systems.

Both tools leverage PostgreSQL's ACID guarantees and replication features, making them suitable for applications requiring transactional consistency between vector search and structured data queries.

**Sources:** [README.md:232-233]()

## Specialized Storage Systems

### Time-Series Databases

```mermaid
graph LR
    subgraph "InfluxDB Architecture"
        influx_tsm["TSM Engine<br/>Time-Structured Merge Tree"]
        influx_query["InfluxQL/Flux queries"]
    end
    
    subgraph "TimescaleDB Architecture"
        timescale_hyper["Hypertables<br/>Automatic partitioning"]
        timescale_compress["Native compression<br/>Columnar chunks"]
    end
    
    subgraph "ML Monitoring Use Cases"
        metrics["Model performance metrics"]
        latency["Inference latency p50/p99"]
        drift["Feature drift detection"]
    end
    
    influx_tsm --> metrics
    timescale_hyper --> latency
    timescale_compress --> drift
```

**InfluxDB** (`influxdata/influxdb`) implements a time-series database optimized for write-heavy workloads. The TSM (Time-Structured Merge) storage engine organizes data by time ranges and applies delta encoding and compression. InfluxDB's retention policies automatically downsample and expire old data, reducing storage costs for long-running monitoring systems.

**TimescaleDB** (`timescale/timescaledb`) extends PostgreSQL with hypertables that automatically partition data by time intervals. The system compresses historical chunks into columnar format while keeping recent data row-based for efficient inserts. TimescaleDB's continuous aggregates materialize common queries (e.g., hourly averages) for fast dashboard rendering.

Both databases integrate with [Evaluation and Monitoring](#2.6.1) tools for tracking model performance metrics over time.

**Sources:** [README.md:229](), [README.md:235]()

### Object Storage and Caching

**AIStore** (`NVIDIA/aistore`) provides a lightweight object storage system with GPU-awareness. The system implements dataset sharding, prefetching, and transformation pipelines optimized for deep learning workloads. AIStore's key feature is linearly scaling I/O bandwidth by adding storage nodes, addressing the bottleneck of loading multi-terabyte datasets during training.

**Alluxio** (`Alluxio/alluxio`) implements a virtual distributed filesystem that caches data from remote storage systems (S3, HDFS) closer to compute nodes. The system provides a unified namespace across heterogeneous storage backends, enabling location-transparent data access. For ML workloads, Alluxio reduces training time by caching frequently accessed datasets in memory or on local SSDs.

**Sources:** [README.md:214-215]()

## Model Storage Formats

### Safetensors and ONNX

```mermaid
graph TB
    subgraph "Safetensors Format"
        safe_header["JSON header<br/>metadata + tensor offsets"]
        safe_data["Raw tensor bytes<br/>mmap-friendly layout"]
        safe_lib["huggingface/safetensors<br/>Rust + Python bindings"]
    end
    
    subgraph "ONNX Format"
        onnx_proto["Protocol Buffers<br/>graph definition"]
        onnx_weights["Tensor data<br/>external or embedded"]
        onnx_lib["onnx/onnx<br/>Framework conversion"]
    end
    
    subgraph "GGML Format"
        ggml_header["Quantization metadata<br/>4-bit/8-bit schemes"]
        ggml_weights["Quantized weights"]
        ggml_lib["ggml-org/ggml<br/>CPU inference"]
    end
    
    subgraph "Use Cases"
        safe_lib --> hf_models["HuggingFace model hub<br/>Safe loading"]
        onnx_lib --> cross_framework["Framework interop<br/>PyTorch → TensorRT"]
        ggml_lib --> local_llm["Local LLM inference<br/>Consumer hardware"]
    end
```

**Safetensors** (`huggingface/safetensors`) addresses security vulnerabilities in pickle-based model serialization. The format stores tensors as:
1. 8-byte header length
2. JSON header with tensor metadata (dtype, shape, offsets)
3. Raw tensor data in contiguous memory

This design enables memory-mapped loading without deserialization, reducing model load time and memory usage. Safetensors prevents arbitrary code execution, making it safe for loading untrusted models from model hubs.

**ONNX** (`onnx/onnx`) provides a framework-agnostic graph representation for neural networks. The Protocol Buffer format describes:
- Operators (convolution, matmul, etc.)
- Data flow between operators
- Initializers (weights and biases)

ONNX enables converting PyTorch or TensorFlow models to optimized inference engines like TensorRT or OpenVINO (see [Inference Optimization](#2.5.2)).

**GGML** (`ggml-org/ggml`) implements quantized model formats (Q4_0, Q5_1, Q8_0) that reduce memory footprint by 4-8x. The format stores quantization parameters per block, enabling CPU-based inference of large language models on consumer hardware.

**Sources:** [README.md:234]()

## Integration Patterns

### Storage Layer in MLOps Pipeline

```mermaid
graph TB
    subgraph "Data Ingestion"
        raw["Raw Data Sources<br/>S3, databases, streams"]
        pipeline["Data Pipeline<br/>Airflow, Prefect, Dagster"]
    end
    
    subgraph "Storage Layer"
        lake["Data Lake<br/>Delta Lake/Iceberg<br/>Versioned datasets"]
        feature["Feature Store<br/>FEAST, Hopsworks<br/>Online/offline features"]
        vector["Vector DB<br/>Milvus, Weaviate<br/>Embeddings"]
        olap["OLAP DB<br/>ClickHouse, Druid<br/>Aggregations"]
    end
    
    subgraph "Compute Layer"
        training["Model Training<br/>PyTorch, TensorFlow"]
        inference["Inference Serving<br/>Triton, vLLM"]
    end
    
    subgraph "Monitoring Layer"
        metrics["Time-Series DB<br/>InfluxDB, TimescaleDB<br/>Performance metrics"]
    end
    
    raw --> pipeline
    pipeline --> lake
    
    lake --> feature
    lake --> vector
    lake --> olap
    
    feature --> training
    vector --> inference
    
    training --> inference
    inference --> metrics
    metrics -.->|"drift detection"| pipeline
```

This diagram illustrates how storage optimization tools integrate across the MLOps lifecycle:

1. **Data ingestion**: Raw data flows through [Data Pipeline Tools](#2.1.2) (Airflow, Dagster) into data lakes
2. **Feature engineering**: Data lakes feed [Feature Stores](#2.2.1) (FEAST) for both offline training and online serving
3. **Embedding storage**: Vector databases serve [Inference Optimization](#2.5.2) systems for RAG applications
4. **Monitoring feedback**: Time-series databases capture metrics from [Evaluation and Monitoring](#2.6.1) tools, triggering retraining pipelines when drift is detected

**Sources:** [README.md:213-237]()

### Format Selection Decision Matrix

| Workload Pattern | Recommended Storage | Rationale | Integration Points |
|------------------|---------------------|-----------|-------------------|
| **Batch feature engineering** | Parquet on Delta Lake | Columnar compression, ACID guarantees, time travel | Spark, Dask (see [2.3.1](#2.3.1)) |
| **Streaming aggregations** | ClickHouse or Druid | Real-time ingestion, fast aggregations | Kafka, Flink (see [2.1.4](#2.1.4)) |
| **Embedding similarity search** | Milvus or Weaviate | ANN indices, billion-scale vectors | LangChain, LlamaIndex (see [2.7.5](#2.7.5)) |
| **Model artifact storage** | Safetensors | Safe loading, mmap support | HuggingFace Hub, MLflow (see [2.4.2](#2.4.2)) |
| **Time-series monitoring** | TimescaleDB | SQL compatibility, compression | Evidently, NannyML (see [2.6.1](#2.6.1)) |
| **Transactional + vector search** | PostgreSQL + pgvector | Single database, ACID + ANN | Django, FastAPI applications |
| **Large tensor checkpoints** | Zarr on object storage | Parallel I/O, chunking | PyTorch, JAX distributed training |

**Sources:** [README.md:213-237]()

## Performance Considerations

### Columnar Format Optimizations

Parquet and Arrow achieve superior performance for ML workloads through:

1. **Predicate pushdown**: Query engines read only necessary row groups by examining min/max statistics in Parquet metadata
2. **Column pruning**: Only required columns are read from disk, reducing I/O by 10-100x for wide tables
3. **Dictionary encoding**: Repeated values (categorical features) are stored as integer indices
4. **Bit packing**: Small integers use minimal bits (e.g., 3 bits for values 0-7)

**Example**: A dataset with 100 columns and 1B rows stored in Parquet requires reading only ~1% of data when querying a single column, compared to 100% for row-based formats.

### Vector Database Index Trade-offs

Different ANN index types offer different performance characteristics:

| Index Type | Build Time | Query Speed | Memory Usage | Recall |
|------------|-----------|-------------|--------------|--------|
| **HNSW** | High | Fast | High | 95-99% |
| **IVF_FLAT** | Low | Medium | Medium | 90-95% |
| **IVF_PQ** | Medium | Fast | Low | 85-90% |
| **FLAT (brute-force)** | None | Slow | High | 100% |

For production RAG systems, HNSW typically provides the best query latency while maintaining high recall. IVF_PQ is preferred when memory constraints dominate, accepting slightly lower recall for 4-8x memory reduction.

**Sources:** [README.md:224-236]()

### Data Lake Transaction Overhead

Delta Lake, Iceberg, and Hudi introduce transaction coordination overhead compared to raw Parquet:

- **Delta Lake**: ~50-100ms per commit for log append (dominated by S3 eventual consistency)
- **Iceberg**: ~100-200ms per commit for metadata file writes and manifest updates
- **Hudi**: Variable based on storage type (CoW: higher latency, MoR: lower latency but read complexity)

This overhead is negligible for batch workloads (hourly/daily jobs) but significant for high-frequency streaming writes. For streaming use cases, prefer Hudi's MoR mode or micro-batch commits in Delta Lake.

**Sources:** [README.md:218-219](), [README.md:226]()

---

