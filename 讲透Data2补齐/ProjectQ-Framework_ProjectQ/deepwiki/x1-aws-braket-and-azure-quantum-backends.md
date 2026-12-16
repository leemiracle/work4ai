<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · extra page AWS Braket and Azure Quantum Backends · fetched 2026-11-22 -->

# AWS Braket and Azure Quantum Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/awsbraket.ipynb](examples/awsbraket.ipynb)
- [examples/azure-quantum.ipynb](examples/azure-quantum.ipynb)
- [projectq/backends/_awsbraket/__init__.py](projectq/backends/_awsbraket/__init__.py)
- [projectq/backends/_awsbraket/_awsbraket.py](projectq/backends/_awsbraket/_awsbraket.py)
- [projectq/backends/_awsbraket/_awsbraket_boto3_client.py](projectq/backends/_awsbraket/_awsbraket_boto3_client.py)
- [projectq/backends/_awsbraket/_awsbraket_boto3_client_test_fixtures.py](projectq/backends/_awsbraket/_awsbraket_boto3_client_test_fixtures.py)
- [projectq/backends/_awsbraket/_awsbraket_test.py](projectq/backends/_awsbraket/_awsbraket_test.py)
- [projectq/backends/_awsbraket/_awsbraket_test_fixtures.py](projectq/backends/_awsbraket/_awsbraket_test_fixtures.py)
- [projectq/backends/_azure/__init__.py](projectq/backends/_azure/__init__.py)
- [projectq/backends/_azure/_azure_quantum.py](projectq/backends/_azure/_azure_quantum.py)
- [projectq/backends/_azure/_azure_quantum_client.py](projectq/backends/_azure/_azure_quantum_client.py)
- [projectq/backends/_azure/_exceptions.py](projectq/backends/_azure/_exceptions.py)
- [projectq/backends/_azure/_utils.py](projectq/backends/_azure/_utils.py)

</details>



## Purpose and Scope
This section covers the technical implementation of cloud hardware backends in ProjectQ, specifically targeting the Amazon Web Services (AWS) Braket and Microsoft Azure Quantum platforms. These backends allow ProjectQ circuits to be translated into cloud-native intermediate representations (IR) or QASM, submitted through provider SDKs (`boto3` and `azure-quantum`), executed on simulators or QPUs (such as Rigetti and IonQ devices), and polled for execution results.

---

## 1. AWS Braket Backend Architecture and Client (`projectq.backends._awsbraket`)

The AWS Braket integration consists of the compiler engine `AWSBraketBackend` (`[projectq/backends/_awsbraket/_awsbraket.py:51-124]()`), the Boto3 management client `AWSBraket` (`[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:34-163]()`), and wrapper initializers (`[projectq/backends/_awsbraket/__init__.py:1-31]()`).

### `AWSBraketBackend` Implementation
`AWSBraketBackend` inherits from `BasicEngine` (`[projectq/backends/_awsbraket/_awsbraket.py:51]()`). During initialization (`[projectq/backends/_awsbraket/_awsbraket.py:59-108]()`), it configures whether to use real hardware or the State Vector Simulator (`SV1`), sets up credentials, S3 storage buckets, and establishes a gate translation dictionary (`_gationary`) mapping ProjectQ gates (`XGate`, `YGate`, `ZGate`, `HGate`, `R`, `Rx`, `Ry`, `Rz`, `SGate`, `TGate`, `SwapGate`, `SqrtXGate`) to Braket IR action types (`[projectq/backends/_awsbraket/_awsbraket.py:110-123]()`).

The `is_available` method (`[projectq/backends/_awsbraket/_awsbraket.py:134-176]()`) enforces hardware-specific connectivity constraints and native gate support for targets such as `Aspen-8`, `IonQ Device`, and `SV1`.

```mermaid
graph TD
    subgraph "MainEngine & Compiler Pipeline"
        ME["MainEngine"] --> BE["AWSBraketBackend"]
    end
    subgraph "projectq/backends/_awsbraket"
        BE --> GAT["_gationary Map"]
        BE --> CH["_awsbraket_boto3_client.py"]
    end
    subgraph "AWS Ecosystem"
        CH --> BOTO["boto3.client('braket')"]
        BOTO --> S3["Amazon S3 Bucket"]
    end
    
    classDef default stroke:#333,fill:none;
```
*Diagram 1: AWS Braket backend compilation and submission flow.*  
Sources: `[projectq/backends/_awsbraket/_awsbraket.py:51-176](), [projectq/backends/_awsbraket/_awsbraket_boto3_client.py:34-138]()`

### Boto3 Client & Device Discovery
The `AWSBraket` client class (`[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:34-36]`) manages authentication (`[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:44-55]()`), S3 folder retrieval (`[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:57-70]()`), and device discovery via `boto3` (`[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:71-138]()`). It queries `search_devices` across AWS regions (`us-west-1`, `us-east-1`) to gather qubit counts (`nq`), coupling graphs, and hardware constraints.

Sources: `[projectq/backends/_awsbraket/_awsbraket_boto3_client.py:34-163]()`

---

## 2. Azure Quantum Backend Architecture and Client (`projectq.backends._azure`)

The Azure Quantum backend provides integration for IonQ and Quantinuum targets (`[projectq/backends/_azure/_azure_quantum.py:48-51]()`).

### `AzureQuantumBackend` Implementation
`AzureQuantumBackend` initializes a connection via the `Workspace` class from the `azure-quantum` SDK (`[projectq/backends/_azure/_azure_quantum.py:53-111]()`). It maps target names to specific providers:
- `IONQ_PROVIDER_ID` (`[projectq/backends/_azure/_azure_quantum.py:86-87]`)
- `QUANTINUUM_PROVIDER_ID` (`[projectq/backends/_azure/_azure_quantum.py:88-89]`)

If `use_hardware` is disabled, it routes execution to default simulators (`ionq.simulator` or `quantinuum.hqs-lt-s1-apival`) (`[projectq/backends/_azure/_azure_quantum.py:93-104]()`).

The `_store` method (`[projectq/backends/_azure/_azure_quantum.py:133-183]()`) intercepts incoming commands, filters meta-instructions (`AllocateQubitGate`, `DeallocateQubitGate`), tracks measurement targets via `LogicalQubitIDTag`, and translates gates into JSON (for IonQ) or OpenQASM (for Quantinuum).

```mermaid
graph TD
    subgraph "ProjectQ Runtime"
        AQB["AzureQuantumBackend"] --> STORE["_store(cmd)"]
    end
    subgraph "Translation Layer"
        STORE -->|IonQ Provider| JSON["to_json(cmd)"]
        STORE -->|Quantinuum Provider| QASM["to_qasm(cmd)"]
    end
    subgraph "Azure Client and SDK"
        JSON --> CLN["_azure_quantum_client.send"]
        QASM --> CLN
        CLN --> TGT["azure.quantum.target.Target"]
    end

    classDef default stroke:#333,fill:none;
```
*Diagram 2: Azure Quantum translation and target submission architecture.*  
Sources: `[projectq/backends/_azure/_azure_quantum.py:48-183](), [projectq/backends/_azure/_azure_quantum_client.py:32-70]()`

### Client Submission and Polling
The helper module `_azure_quantum_client.py` handles job submission and status polling (`[projectq/backends/_azure/_azure_quantum_client.py:20-96]()`). `send(...)` validates device availability (`[projectq/backends/_azure/_azure_quantum_client.py:56-57]()`), invokes `target.submit(...)` (`[projectq/backends/_azure/_azure_quantum_client.py:62]()`), and polls `_get_results(...)` with configurable retries and intervals (`[projectq/backends/_azure/_azure_quantum_client.py:20-30]()`).

Sources: `[projectq/backends/_azure/_azure_quantum.py:48-183](), [projectq/backends/_azure/_azure_quantum_client.py:20-96]()`

---

## 3. Common Exceptions and Error Handling

Cloud-backed execution engines rely on specialized exceptions when hardware is offline, job limits are exceeded, requests time out, or invalid targets are specified:
- `DeviceOfflineError` (`[projectq/backends/_exceptions.py]()` / `[projectq/backends/_azure/_azure_quantum_client.py:56-57]()`): Raised when the remote QPU status is not available.
- `RequestTimeoutError` (`[projectq/backends/_exceptions.py]()` / `[projectq/backends/_azure/_azure_quantum_client.py:26-29]()`): Raised when polling exceeds `num_retries * interval`.
- `AzureQuantumTargetNotFoundError` (`[projectq/backends/_azure/_exceptions.py:18-19]()`): Raised when an invalid target string is supplied to `AzureQuantumBackend`.

Sources: `[projectq/backends/_azure/_exceptions.py:18-19](), [projectq/backends/_azure/_azure_quantum_client.py:24-29]()`

---

## 4. Test Fixtures and Verification Suite

The test suite for cloud backends uses extensive pytest fixtures to mock network interactions, job statuses, and boto3 streaming bodies without needing active cloud credentials.
- `_awsbraket_test.py` (`[projectq/backends/_awsbraket/_awsbraket_test.py:1-226]()`) exercises gate availability rules across `Aspen-8`, `IonQ Device`, and `SV1`.
- `_awsbraket_test_fixtures.py` (`[projectq/backends/_awsbraket/_awsbraket_test_fixtures.py:1-222]()`) and `_awsbraket_boto3_client_test_fixtures.py` (`[projectq/backends/_awsbraket/_awsbraket_boto3_client_test_fixtures.py:1-221]()`) provide mock S3 objects, task ARNs (`arntask`), device capabilities JSON strings, and completion dictionaries.

Sources: `[projectq/backends/_awsbraket/_awsbraket_test.py:1-226](), [projectq/backends/_awsbraket/_awsbraket_test_fixtures.py:1-185](), [projectq/backends/_awsbraket/_awsbraket_boto3_client_test_fixtures.py:1-221]()`

---

