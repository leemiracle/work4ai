<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · page 7 Deployment and Serving · fetched 2026-11-28 -->

# Deployment and Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/run](bin/run)
- [bin/serve](bin/serve)
- [bin/serve_local_cluster](bin/serve_local_cluster)
- [docker-compose.yml](docker-compose.yml)
- [tools/gcp/README.md](tools/gcp/README.md)

</details>



This document covers the deployment and serving infrastructure for tf-encrypted models in production environments. It details the distributed architecture, node configuration, and deployment strategies for running secure multi-party computation protocols across multiple servers.

For information about model conversion before deployment, see [Model Conversion](#4). For details about the underlying MPC protocols, see [MPC Protocols](#3.1).

## Architecture Overview

The tf-encrypted serving architecture uses a distributed multi-node system where different nodes have specialized roles in the secure computation protocol. The system supports both local simulation and remote distributed deployment across multiple machines or cloud instances.

### Node Architecture

```mermaid
graph TB
    subgraph "TFE Serving Cluster"
        Master[Master<br/>"master"<br/>Orchestrates computation]
        Server0[Server0<br/>"server0"<br/>MPC participant]
        Server1[Server1<br/>"server1"<br/>MPC participant]
        Producer[CryptoProducer<br/>"crypto-producer"<br/>Generates random values]
        Provider[WeightsProvider<br/>"weights-provider"<br/>Provides model weights]
    end
    
    subgraph "External Components"
        Client[Client<br/>Sends prediction requests]
        ModelFile["model.pb"<br/>TensorFlow GraphDef]
    end
    
    Client --> Master
    ModelFile --> Master
    Master --> Server0
    Master --> Server1
    Master --> Producer
    Master --> Provider
    
    Server0 <--> Server1
    Producer --> Server0
    Producer --> Server1
    Provider --> Master
```

Sources: [bin/serve:17-27](), [docker-compose.yml:4-80]()

### Serving Workflow

```mermaid
sequenceDiagram
    participant Client
    participant Master
    participant Server0
    participant Server1
    participant Producer
    participant Provider
    
    Note over Master,Provider: Cluster Initialization
    Master->>Provider: Request model weights
    Master->>Producer: Initialize crypto primitives
    Master->>Server0: Setup MPC protocol
    Master->>Server1: Setup MPC protocol
    
    Note over Master,Provider: Model Loading
    Master->>Master: Load GraphDef from model.pb
    Master->>Master: Convert to secure computation
    Master->>Master: Initialize variables
    
    Note over Client,Provider: Prediction Request
    Client->>Master: Send input data
    Master->>Server0: Distribute secret shares
    Master->>Server1: Distribute secret shares
    Server0->>Server1: Execute MPC operations
    Server1->>Server0: Exchange intermediate results
    Server0->>Master: Return result shares
    Server1->>Master: Return result shares
    Master->>Master: Reveal final result
    Master->>Client: Return prediction
```

Sources: [bin/serve:157-198](), [bin/run:170-206]()

## Node Types and Roles

### Master Node
The master node (`TFE_NODE_NAME=master`) orchestrates the entire serving process. It loads the model, coordinates the secure computation, and handles client requests.

**Key responsibilities:**
- Load TensorFlow GraphDef from `model.pb` file
- Convert model to secure computation using `tfe.convert.convert.Converter`
- Initialize variables and warm up the graph
- Handle prediction requests and return results

**Configuration:**
```bash
TFE_NODE_NAME=master
TFE_MASTER_ADDRESS=0.0.0.0:4440
TFE_API_PORT=8080
```

Sources: [bin/serve:51-86](), [bin/serve:110-198]()

### MPC Server Nodes
The `server0` and `server1` nodes participate in the multi-party computation protocol. They execute secret-shared operations without seeing the plaintext data.

**Key responsibilities:**
- Participate in secret sharing protocols (Pond, SecureNN, ABY3)
- Execute secure arithmetic and comparison operations
- Exchange intermediate computation results

**Configuration:**
```bash
# Server 0
TFE_NODE_NAME=server0
TFE_SERVER0_ADDRESS=0.0.0.0:4441

# Server 1  
TFE_NODE_NAME=server1
TFE_SERVER1_ADDRESS=0.0.0.0:4442
```

Sources: [bin/serve:111-112](), [docker-compose.yml:4-26]()

### Crypto Producer
The crypto producer (`crypto-producer`) generates cryptographic randomness and preprocessing material like Beaver triples for multiplication protocols.

**Configuration:**
```bash
TFE_NODE_NAME=crypto-producer
TFE_CRYPTO_PRODUCER_ADDRESS=0.0.0.0:4443
```

Sources: [bin/serve:20](), [docker-compose.yml:28-38]()

### Weights Provider
The weights provider (`weights-provider`) supplies the trained model parameters to the serving cluster.

**Configuration:**
```bash
TFE_NODE_NAME=weights-provider
TFE_WEIGHTS_PROVIDER_ADDRESS=0.0.0.0:4444
```

Sources: [bin/serve:21](), [docker-compose.yml:40-51]()

## Configuration Management

### Environment Variables
The serving system uses environment variables for node configuration:

| Variable | Purpose | Required |
|----------|---------|-----------|
| `TFE_NODE_NAME` | Identifies the role of this node | Yes |
| `TFE_SERVER0_ADDRESS` | Address of server0 | Yes |
| `TFE_SERVER1_ADDRESS` | Address of server1 | Yes |
| `TFE_CRYPTO_PRODUCER_ADDRESS` | Address of crypto producer | Yes |
| `TFE_WEIGHTS_PROVIDER_ADDRESS` | Address of weights provider | Yes |
| `TFE_MASTER_ADDRESS` | Address of master node | Yes |
| `TFE_PROTOCOL_NAME` | Protocol to use (`securenn`, `pond`) | No (default: `securenn`) |
| `TFE_BATCH_SIZE` | Batch size for predictions | No (default: 1) |
| `TFE_API_PORT` | Port for client API | No (default: 8080) |

Sources: [bin/serve:17-34]()

### Remote Configuration
For distributed deployment, tf-encrypted uses `RemoteConfig` to manage cluster topology:

```python
remote_config = tfe.RemoteConfig(
    OrderedDict([
        ('master', master_address),
        ('server0', server0_address), 
        ('server1', server1_address),
        ('crypto-producer', producer_address),
        ('weights-provider', provider_address)
    ])
)
```

Sources: [bin/serve:90-98]()

## Local Deployment

### Local Cluster Script
The `bin/serve_local_cluster` script sets up a complete local cluster for testing:

```bash
#!/bin/bash
# Start all nodes locally with different ports
TFE_NODE_NAME=server0 TFE_SERVER0_ADDRESS=0.0.0.0:4441 ... ./serve &
TFE_NODE_NAME=server1 TFE_SERVER1_ADDRESS=0.0.0.0:4442 ... ./serve &
TFE_NODE_NAME=crypto-producer TFE_CRYPTO_PRODUCER_ADDRESS=0.0.0.0:4443 ... ./serve &
TFE_NODE_NAME=weights-provider TFE_WEIGHTS_PROVIDER_ADDRESS=0.0.0.0:4444 ... ./serve &
TFE_NODE_NAME=master TFE_MASTER_ADDRESS=0.0.0.0:4000 ... ./serve
```

Sources: [bin/serve_local_cluster:4-18]()

### Docker Compose Deployment
The `docker-compose.yml` provides containerized local deployment:

```yaml
services:
  server0:
    image: tfencrypted/tf-encrypted:latest
    environment:
      TFE_NODE_NAME: server0
      TFE_SERVER0_ADDRESS: 0.0.0.0:4440
  # ... other services
```

**Starting the cluster:**
```bash
docker-compose up
```

Sources: [docker-compose.yml:1-80]()

## Distributed Deployment

### Manual Distributed Setup
For production distributed deployment, each node runs on a separate machine:

1. **Configure network addresses:** Set environment variables pointing to actual IP addresses/hostnames
2. **Start nodes in order:** Launch supporting nodes (servers, producer, provider) before master
3. **Verify connectivity:** Ensure all nodes can communicate on configured ports

### Model Serving Process
The master node follows this initialization sequence:

```python
# 1. Load model from GraphDef
with gfile.GFile(model_file, 'rb') as f:
    graph_def = tf.GraphDef()
    graph_def.ParseFromString(f.read())

# 2. Convert to secure computation  
c = tfe.convert.convert.Converter(
    tfe.convert.registry(),
    config=remote_config,
    protocol=prot,
    model_provider=remote_config.get_player('weights-provider'),
)
y = c.convert(graph_def, remote_config.get_player('master'), inputs)

# 3. Initialize and warm up
sess.run(tfe.global_variables_initializer(), tag='init')
predict(warmup_data)  # Warm up the graph
```

Sources: [bin/serve:121-188]()

## Cloud Deployment

### Google Cloud Platform
The `tools/gcp/` directory provides scripts for GCP deployment:

**Base image creation:**
```bash
gcloud compute instances create tfe-template \
    --machine-type=n1-standard-4 \
    --image=ubuntu-minimal-1804-bionic-v20180814 \
    --boot-disk-size=20GB

gcloud compute images create tfe-image --source-disk tfe-template
```

**Instance management:**
```bash
export INSTANCE_NAMES="master server0 server1 server2 model-owner prediction-client"

# Create instances
./tools/gcp/create $INSTANCE_NAMES

# Link and configure
./tools/gcp/link $INSTANCE_NAMES

# Start serving
./tools/gcp/serve $INSTANCE_NAMES
```

Sources: [tools/gcp/README.md:15-84]()

### Cloud Configuration
For cloud deployment, the system automatically discovers instance IP addresses and generates appropriate configuration files distributed to each node.

**Instance roles:**
- `master`: Orchestration and client API
- `server0`, `server1`: MPC computation nodes  
- `model-owner`: Provides trained model weights
- `prediction-client`: Sends prediction requests

Sources: [tools/gcp/README.md:40-84]()

## CLI Tools

### bin/run
The `bin/run` script provides a command-line interface for running predictions:

**Basic usage:**
```bash
python bin/run \
    --protocol_name securenn \
    --model_name model.pb \
    --batch_size 1 \
    --iterations 10
```

**Remote model loading:**
```bash
python bin/run \
    --model_url https://example.com/model.pb \
    --input_file input_data.npy
```

**Plaintext mode for testing:**
```bash
python bin/run --plaintext --iterations 100
```

Sources: [bin/run:28-53](), [bin/run:150-206]()

### Data Preprocessing
The CLI supports data preprocessing pipelines using saved TensorFlow models:

```bash
python bin/run \
    --data_prep_path /path/to/preprocessing_model \
    --data_dir /path/to/tfrecords \
    --data_prep_start_node "serialized_example:0" \
    --data_prep_end_node "DatasetToSingleElement:0"
```

Sources: [bin/run:43-52](), [bin/run:101-120]()

---

