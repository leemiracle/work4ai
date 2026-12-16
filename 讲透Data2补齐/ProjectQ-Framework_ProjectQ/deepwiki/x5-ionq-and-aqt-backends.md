<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · extra page IonQ and AQT Backends · fetched 2026-11-22 -->

# IonQ and AQT Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/control_tester.py](examples/control_tester.py)
- [examples/ionq.ipynb](examples/ionq.ipynb)
- [examples/ionq.py](examples/ionq.py)
- [examples/ionq_bv.py](examples/ionq_bv.py)
- [examples/ionq_half_adder.py](examples/ionq_half_adder.py)
- [projectq/backends/_aqt/__init__.py](projectq/backends/_aqt/__init__.py)
- [projectq/backends/_aqt/_aqt.py](projectq/backends/_aqt/_aqt.py)
- [projectq/backends/_aqt/_aqt_http_client.py](projectq/backends/_aqt/_aqt_http_client.py)
- [projectq/backends/_aqt/_aqt_http_client_test.py](projectq/backends/_aqt/_aqt_http_client_test.py)
- [projectq/backends/_aqt/_aqt_test.py](projectq/backends/_aqt/_aqt_test.py)
- [projectq/backends/_awsbraket/_awsbraket_boto3_client_test.py](projectq/backends/_awsbraket/_awsbraket_boto3_client_test.py)
- [projectq/backends/_ionq/__init__.py](projectq/backends/_ionq/__init__.py)
- [projectq/backends/_ionq/_ionq.py](projectq/backends/_ionq/_ionq.py)
- [projectq/backends/_ionq/_ionq_http_client.py](projectq/backends/_ionq/_ionq_http_client.py)
- [projectq/backends/_ionq/_ionq_http_client_test.py](projectq/backends/_ionq/_ionq_http_client_test.py)
- [projectq/backends/_ionq/_ionq_mapper_test.py](projectq/backends/_ionq/_ionq_mapper_test.py)
- [projectq/backends/_ionq/_ionq_test.py](projectq/backends/_ionq/_ionq_test.py)
- [projectq/setups/aqt.py](projectq/setups/aqt.py)
- [projectq/setups/aqt_test.py](projectq/setups/aqt_test.py)
- [projectq/setups/awsbraket_test.py](projectq/setups/awsbraket_test.py)
- [projectq/setups/ionq.py](projectq/setups/ionq.py)
- [projectq/setups/ionq_test.py](projectq/setups/ionq_test.py)
- [projectq/setups/trapped_ion_decomposer_test.py](projectq/setups/trapped_ion_decomposer_test.py)

</details>



## Purpose and Scope

This document details the architecture, implementation, and data flow of the cloud hardware backends and HTTP clients for trapped-ion quantum computing platforms provided by **IonQ** and **AQT** within ProjectQ. It covers backend engine restrictions, gate mapping, HTTP session management, qubit mappers, and integration setups.

---

## 1. IonQ Backend and HTTP Client

The IonQ integration consists of `IonQBackend`, which processes compiler commands, translates them into IonQ's JSON circuit format, and delegates network communication to the `Ion` HTTP client session class.

### Gate Mapping and Availability

`IonQBackend` is defined in `projectq/backends/_ionq/_ionq.py:71-371`. It supports a designated set of single-qubit and multi-qubit native gates mapped via `GATE_MAP` [projectq/backends/_ionq/_ionq.py:52-67]:

* **Single-qubit gates**: `XGate`, `YGate`, `ZGate`, `HGate`, `Rx`, `Ry`, `Rz`, `SGate`, `TGate`, `SqrtXGate` (mapped to `'v'`), `Sdag`, `Tdag`.
* **Two-qubit gates**: `SwapGate` (`'swap'`), `Rxx`, `Ryy`, `Rzz`.
* **Control logic**: Supports up to 7 control qubits for `XGate` (CNOT) without negative controls [projectq/backends/_ionq/_ionq.py:132-146].

The `is_available(cmd)` method verifies whether a given command can be executed directly or requires decomposition [projectq/backends/_ionq/_ionq.py:116-146].

### HTTP Client Implementation

The HTTP communication is implemented in `projectq/backends/_ionq/_ionq_http_client.py:37-393` via the `Ion` class, which inherits from `requests.Session`. 

Key methods of the `Ion` class include:
* `update_devices_list()`: Queries the `/backends` endpoint to retrieve available devices, qubit counts (`nq`), and targets [projectq/backends/_ionq/_ionq_http_client.py:48-70].
* `authenticate(token)`: Configures the HTTP `Authorization` header using an API key (`apiKey <token>`) [projectq/backends/_ionq/_ionq_http_client.py:104-118].
* `run(info, device)`: Submits JSON payloads containing circuit descriptions and measurement metadata to `/jobs` [projectq/backends/_ionq/_ionq_http_client.py:119-168].
* `get_result(device, execution_id)`: Polls job completion status and retrieves output probabilities [projectq/backends/_ionq/_ionq_http_client.py:169-393].

### Diagram: IonQ Code Entity Space
```mermaid
graph TD
    A["MainEngine"] --> B["IonQBackend"]
    B --> C["BoundedQubitMapper"]
    B --> D["Ion"]
    D --> E["_job_api_url"]
    
    sub5["projectq/backends/_ionq/_ionq.py"]
    sub6["projectq/backends/_ionq/_ionq_mapper.py"]
    sub7["projectq/backends/_ionq/_ionq_http_client.py"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Component architecture bridging abstract execution engines to the IonQ HTTP client (`projectq/backends/_ionq/_ionq.py`, `projectq/backends/_ionq/_ionq_mapper.py`, `projectq/backends/_ionq/_ionq_http_client.py`).*

Sources:
- `projectq/backends/_ionq/_ionq.py:52-146`
- `projectq/backends/_ionq/_ionq_http_client.py:37-168`

---

## 2. IonQ Qubit Mapper and Setup

To target IonQ devices with strict qubit index limits (such as the 11-qubit QPU or 29-qubit simulator), ProjectQ provides a bounded mapper and setup configuration.

### BoundedQubitMapper

The `BoundedQubitMapper` (`projectq/backends/_ionq/_ionq_mapper.py`) checks that the number of allocated logical qubits does not exceed the hardware target's maximum capacity (`max_qubits`) [projectq/setups/ionq.py:59].

### Setup Configuration

The setup module `projectq/setups/ionq.py` defines `get_engine_list(token=None, device=None)` [projectq/setups/ionq.py:47-71]:
1. Initializes an `Ion` service instance and authenticates if a token is provided [projectq/setups/ionq.py:49-51].
2. Validates the device against available remote backends [projectq/setups/ionq.py:52-54].
3. Instantiates a `BoundedQubitMapper` using the device's qubit capacity (`nq`) [projectq/setups/ionq.py:59].
4. Restricts the compiler gate set via `restrictedgateset.get_engine_list()` to IonQ native operations [projectq/setups/ionq.py:66-70].

Sources:
- `projectq/setups/ionq.py:22-71`

---

## 3. AQT Backend and HTTP Client

The Austrian Quantum Technologies (AQT) integration provides direct submission to AQT's Marmot cloud platform via `AQTBackend` and the `AQT` HTTP client.

### Backend Execution and Gate Translation

`AQTBackend` (`projectq/backends/_aqt/_aqt.py:41-310`) converts commands into AQT's custom JSON-based instruction format:
* **Gate Restrictions**: `is_available(cmd)` restricts un-controlled operations to `Rx`, `Ry`, and `Rxx` (Mølmer-Sørensen gate), alongside meta instructions (`Measure`, `Allocate`, `Deallocate`, `Barrier`) [projectq/backends/_aqt/_aqt.py:95-110].
* **Instruction Serialization**: `_store(cmd)` scales rotation angles by $\pi$ and maps gate classes to AQT identifiers (`Rx` $\rightarrow$ `"X"`, `Ry` $\rightarrow$ `"Y"`, `Rxx` $\rightarrow$ `"MS"`) [projectq/backends/_aqt/_aqt.py:149-161].
* **Result Formatting**: `_format_counts(samples, length)` rearranges raw measurement arrays into sorted histogram dictionaries using `_rearrange_result` [projectq/backends/_aqt/_aqt.py:30-38].

### HTTP Client Implementation

The `AQT` session class inherits from `requests.Session` in `projectq/backends/_aqt/_aqt_http_client.py:34-271`:
* `update_devices_list(verbose)`: Populates internal backend descriptions (`aqt_simulator`, `aqt_simulator_noise`, `aqt_device`) [projectq/backends/_aqt/_aqt_http_client.py:44-67].
* `authenticate(token)`: Updates session headers with `'Ocp-Apim-Subscription-Key'` and `'SDK': 'ProjectQ'` [projectq/backends/_aqt/_aqt_http_client.py:95-106].
* `run(info, device)`: Sends PUT requests to the device-specific URL endpoint (`sim/`, `sim/noise-model-1`, or `lint/`) with circuit data and repetition counts [projectq/backends/_aqt/_aqt_http_client.py:107-122].
* `get_result(device, execution_id)`: Polls execution status with timeout handling and SIGINT signal interception [projectq/backends/_aqt/_aqt_http_client.py:123-163].

### Diagram: AQT Code Entity Space
```mermaid
graph TD
    A["MainEngine"] --> B["AQTBackend"]
    B --> C["AQT"]
    C --> D["_API_URL"]
    
    sub8["projectq/backends/_aqt/_aqt.py"]
    sub9["projectq/backends/_aqt/_aqt_http_client.py"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Component architecture for AQT execution flow (`projectq/backends/_aqt/_aqt.py`, `projectq/backends/_aqt/_aqt_http_client.py`).*

Sources:
- `projectq/backends/_aqt/_aqt.py:41-164`
- `projectq/backends/_aqt/_aqt_http_client.py:34-122`

---

## 4. Error Handling and Shared Exceptions

Both cloud backends utilize common exception definitions located in `projectq/backends/_exceptions.py` to handle remote execution failures:
* `DeviceOfflineError`: Raised when a requested target device is inactive or unrecognized [projectq/backends/_ionq/_ionq_http_client.py:189, projectq/backends/_aqt/_aqt_http_client.py:154].
* `DeviceTooSmall`: Raised when the circuit requires more qubits than the target device supports [projectq/backends/_ionq/_ionq_http_client.py:146].
* `JobSubmissionError`: Raised if the API returns non-ready status codes or validation failures upon job creation [projectq/backends/_ionq/_ionq_http_client.py:128].
* `RequestTimeoutError`: Raised when job polling exceeds `num_retries` intervals [projectq/backends/_aqt/_aqt_http_client.py:162].

Sources:
- `projectq/backends/_ionq/_ionq_http_client.py:26-31`
- `projectq/backends/_aqt/_aqt_http_client.py:25`

---

