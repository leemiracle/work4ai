<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · extra page IBM Quantum Backend · fetched 2026-11-22 -->

# IBM Quantum Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projectq/backends/_ibm/__init__.py](projectq/backends/_ibm/__init__.py)
- [projectq/backends/_ibm/_ibm.py](projectq/backends/_ibm/_ibm.py)
- [projectq/backends/_ibm/_ibm_http_client.py](projectq/backends/_ibm/_ibm_http_client.py)
- [projectq/backends/_ibm/_ibm_http_client_test.py](projectq/backends/_ibm/_ibm_http_client_test.py)
- [projectq/backends/_ibm/_ibm_test.py](projectq/backends/_ibm/_ibm_test.py)
- [projectq/cengines/_ibm5qubitmapper_test.py](projectq/cengines/_ibm5qubitmapper_test.py)
- [projectq/cengines/_manualmapper_test.py](projectq/cengines/_manualmapper_test.py)
- [projectq/setups/default.py](projectq/setups/default.py)
- [projectq/setups/ibm.py](projectq/setups/ibm.py)
- [projectq/setups/ibm_test.py](projectq/setups/ibm_test.py)

</details>



The IBM Quantum Backend provides integration between ProjectQ and IBM's Quantum Experience (IBM QE) cloud platform. This page covers the `IBMBackend` compiler engine, the `IBMQ` HTTP session and authentication manager, circuit translation into OpenQASM and JSON formats, object-storage-based job submission, polling mechanisms, and hardware-specific compilation setups.

---

## 1. Architecture and Core Components

The IBM backend infrastructure consists of two primary modules:
1. **`IBMBackend`**: A compiler engine subclassing `BasicEngine` that intercepts quantum commands, checks gate availability, converts circuits into OpenQASM strings and JSON payloads, and interfaces with the HTTP client [projectq/backends/_ibm/_ibm.py:40-45]().
2. **`IBMQ`**: A `requests.Session` subclass handling REST API authentication, device capability discovery, object storage job uploading, and result polling [projectq/backends/_ibm/_ibm_http_client.py:40-47]().

```mermaid
graph TD
    MainEngine["MainEngine"] -->|flush/send commands| IBMBackend["IBMBackend\n(projectq/backends/_ibm/_ibm.py)"]
    IBMBackend -->|QASM & JSON payload| IBMQ["IBMQ Session\n(projectq/backends/_ibm/_ibm_http_client.py)"]
    IBMQ -->|HTTP REST / Object Storage| IBMCloud["IBM Quantum Cloud API"]
    
    subclass IBMBackend code-entity
    subclass IBMQ code-entity
```
*Sources: [projectq/backends/_ibm/_ibm.py:40-45](), [projectq/backends/_ibm/_ibm_http_client.py:40-47]()*

---

## 2. Gate Availability and Circuit Translation

### Gate Support Validation
`IBMBackend.is_available(cmd)` evaluates whether a given quantum command can be executed natively or via supported decompositions on IBM hardware [projectq/backends/_ibm/_ibm.py:98-117](). IBM chips support `H`, rotation gates (`Rx`, `Ry`, `Rz`), single-control `NOT` (mapped to `CX`), `Measure`, `Allocate`, `Deallocate`, and `Barrier` operations, provided no negative controls are present [projectq/backends/_ibm/_ibm.py:108-117]().

### Serialization to OpenQASM and JSON
When commands are flushed, `IBMBackend._store(cmd)` translates operations into OpenQASM syntax and structured JSON dictionaries [projectq/backends/_ibm/_ibm.py:132-191](). For example:
- **CNOT (`NOT` with 1 control)** translates to `cx q[ctrl], q[target];` [projectq/backends/_ibm/_ibm.py:168-172]().
- **Rotation gates (`Rx`, `Ry`, `Rz`)** translate to IBM native `u3` or `u1` instructions [projectq/backends/_ibm/_ibm.py:181-191]().
- **Barriers** map directly to `barrier` instructions [projectq/backends/_ibm/_ibm.py:173-180]().

```mermaid
graph TD
    Cmd["Command\n(projectq/ops)"] --> Check{"IBMBackend.is_available()\n(projectq/backends/_ibm/_ibm.py)"}
    Check -->|Supported| Store["IBMBackend._store()\n(projectq/backends/_ibm/_ibm.py)"]
    Store --> QASM["OpenQASM String\n(self.qasm)"]
    Store --> JSON["JSON Instructions\n(self._json)"]
    
    subclass IBMBackend code-entity
    subclass Check code-entity
    subclass Store code-entity
```
*Sources: [projectq/backends/_ibm/_ibm.py:98-191]()*

---

## 3. HTTP Session, Authentication, and Job Lifecycle

The `IBMQ` class manages cloud communication with the IBM Quantum API [projectq/backends/_ibm/_ibm_http_client.py:40-47]().

### Authentication Flow
Users authenticate via `IBMQ.authenticate(token)` [projectq/backends/_ibm/_ibm_http_client.py:108-129]() by sending the API token to `_AUTH_API_URL` [projectq/backends/_ibm/_ibm_http_client.py:33]() and updating the session access token [projectq/backends/_ibm/_ibm_http_client.py:128]().

### Object Storage Execution Protocol
Job submission uses IBM's object storage protocol:
1. `IBMQ.run(info, device)` requests an execution slot via a `POST` request to create a job and obtain an upload URL [projectq/backends/_ibm/_ibm_http_client.py:130-164]().
2. The compiled circuit JSON and qobj configuration are uploaded.
3. Job completion is polled until the execution status reaches `COMPLETED`.

```mermaid
sequenceDiagram
    participant Eng as IBMBackend
    participant Sess as IBMQ
    participant API as IBM REST API
    
    Eng->>Sess: run(info, device)
    Sess->>API: POST /Jobs (init job)
    API-->>Sess: Returns uploadUrl & execution_id
    Sess->>API: PUT /uploadUrl (upload JSON/Qobj data)
    Sess->>API: POST /jobDataUploaded
    loop Polling
        Sess->>API: GET /Jobs/{execution_id}
        API-->>Sess: Status (RUNNING / COMPLETED)
    end
    Sess->>API: GET /resultDownloadUrl
    API-->>Sess: Execution Results
    Sess-->>Eng: Counts / Statistics
```
*Sources: [projectq/backends/_ibm/_ibm_http_client.py:130-180]()*

---

## 4. Hardware Setups and Compiler Pipelines

The `projectq.setups.ibm` module configures compiler engine lists tailored to specific IBM device topologies (such as 5-qubit chips, 15-qubit Melbourne, or the 32-qubit simulator) [projectq/setups/ibm.py:15-26]().

```mermaid
graph TD
    Main["MainEngine"] --> Restricted["restrictedgateset\n(projectq/setups/restrictedgateset.py)"]
    Restricted --> MapperChoice{"Device NQ?"}
    MapperChoice -->|5 Qubits| Map5["IBM5QubitMapper\n(projectq/cengines)"]
    MapperChoice -->|16 Qubits| MapGrid["GridMapper\n(projectq/cengines)"]
    MapperChoice -->|Simulator| MapBase["BasicMapperEngine\n(projectq/cengines)"]
    Map5 --> Swap["SwapAndCNOTFlipper\n(projectq/cengines)"]
    MapGrid --> Swap
    Swap --> Opt["LocalOptimizer\n(projectq/cengines)"]
    Opt --> Backend["IBMBackend\n(projectq/backends)"]

    subclass IBM5QubitMapper code-entity
    subclass GridMapper code-entity
    subclass BasicMapperEngine code-entity
    subclass SwapAndCNOTFlipper code-entity
    subclass LocalOptimizer code-entity
    subclass IBMBackend code-entity
```
*Sources: [projectq/setups/ibm.py:41-113]()*

---

