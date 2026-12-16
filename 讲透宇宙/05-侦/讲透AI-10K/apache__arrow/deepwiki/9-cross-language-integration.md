<!-- source: DeepWiki mcp.deepwiki.com · repo apache/arrow · page 9 Cross-Language Integration · fetched 2026-11-19 -->

# Cross-Language Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/src/arrow/util/converter.h](cpp/src/arrow/util/converter.h)
- [dev/archery/archery/benchmark/jmh.py](dev/archery/archery/benchmark/jmh.py)
- [dev/archery/archery/integration/cdata.py](dev/archery/archery/integration/cdata.py)
- [dev/archery/archery/integration/tester.py](dev/archery/archery/integration/tester.py)
- [dev/archery/archery/integration/tester_cpp.py](dev/archery/archery/integration/tester_cpp.py)
- [dev/archery/archery/integration/tester_go.py](dev/archery/archery/integration/tester_go.py)
- [dev/archery/archery/integration/tester_java.py](dev/archery/archery/integration/tester_java.py)
- [dev/archery/archery/integration/tester_js.py](dev/archery/archery/integration/tester_js.py)
- [dev/archery/archery/integration/tester_rust.py](dev/archery/archery/integration/tester_rust.py)
- [dev/archery/archery/lang/java.py](dev/archery/archery/lang/java.py)
- [dev/archery/archery/utils/maven.py](dev/archery/archery/utils/maven.py)
- [docs/source/python/api/arrays.rst](docs/source/python/api/arrays.rst)
- [docs/source/python/api/datatypes.rst](docs/source/python/api/datatypes.rst)
- [docs/source/python/extending_types.rst](docs/source/python/extending_types.rst)
- [python/pyarrow/__init__.py](python/pyarrow/__init__.py)
- [python/pyarrow/array.pxi](python/pyarrow/array.pxi)
- [python/pyarrow/lib.pxd](python/pyarrow/lib.pxd)
- [python/pyarrow/lib.pyx](python/pyarrow/lib.pyx)
- [python/pyarrow/public-api.pxi](python/pyarrow/public-api.pxi)
- [python/pyarrow/scalar.pxi](python/pyarrow/scalar.pxi)
- [python/pyarrow/src/arrow/python/common.h](python/pyarrow/src/arrow/python/common.h)
- [python/pyarrow/src/arrow/python/helpers.cc](python/pyarrow/src/arrow/python/helpers.cc)
- [python/pyarrow/src/arrow/python/helpers.h](python/pyarrow/src/arrow/python/helpers.h)
- [python/pyarrow/src/arrow/python/inference.cc](python/pyarrow/src/arrow/python/inference.cc)
- [python/pyarrow/src/arrow/python/python_to_arrow.cc](python/pyarrow/src/arrow/python/python_to_arrow.cc)
- [python/pyarrow/table.pxi](python/pyarrow/table.pxi)
- [python/pyarrow/tests/strategies.py](python/pyarrow/tests/strategies.py)
- [python/pyarrow/tests/test_array.py](python/pyarrow/tests/test_array.py)
- [python/pyarrow/tests/test_convert_builtin.py](python/pyarrow/tests/test_convert_builtin.py)
- [python/pyarrow/tests/test_extension_type.py](python/pyarrow/tests/test_extension_type.py)
- [python/pyarrow/tests/test_misc.py](python/pyarrow/tests/test_misc.py)
- [python/pyarrow/tests/test_scalars.py](python/pyarrow/tests/test_scalars.py)
- [python/pyarrow/tests/test_table.py](python/pyarrow/tests/test_table.py)
- [python/pyarrow/tests/test_types.py](python/pyarrow/tests/test_types.py)
- [python/pyarrow/types.pxi](python/pyarrow/types.pxi)
- [python/pyarrow/types.py](python/pyarrow/types.py)

</details>



## Overview

Apache Arrow enables zero-copy data exchange between different programming language implementations through standardized interfaces. Data structures created in one language can be accessed directly by another language without serialization overhead.

This page documents the mechanisms, testing infrastructure, and language-specific implementations that enable cross-language interoperability. The C Data Interface provides the core zero-copy mechanism for in-process data sharing, while the IPC format enables serialization for file and network transfer.

**Related pages:** For C Data Interface implementation details, see page 9.1. For integration test orchestration, see page 9.2. For network-based RPC protocols, see page 8 (Flight RPC).

## Integration Mechanisms

Arrow provides three primary mechanisms for cross-language data exchange:

| Mechanism | Scope | Zero-Copy | Primary Use Cases |
|-----------|-------|-----------|-------------------|
| **C Data Interface** | In-process | Yes | Language bindings, plugin systems, zero-copy conversions |
| **PyCapsule Protocol** | Python-specific | Yes (via C Data) | Python-to-Python interoperability, library integration |
| **IPC Format** | File/network | No (requires serialization) | Persistent storage, network transmission, cross-process |
| **Flight RPC** | Network | No (uses IPC) | Client-server systems, distributed computing |

### C Data Interface

The C Data Interface defines ABI-stable C structures (`ArrowSchema`, `ArrowArray`, `ArrowArrayStream`) that enable zero-copy data sharing. These structures do not require linking against Arrow libraries, making them suitable for plugin architectures.

**Core structures:**
- `ArrowSchema`: Type metadata (format, name, flags, children)
- `ArrowArray`: Data buffers (length, buffers, null_count, children)
- `ArrowArrayStream`: Iterator protocol (get_schema, get_next callbacks)

Each structure includes a `release` callback that the consumer must call exactly once to deallocate resources. This contract enables safe memory management across language boundaries.

### PyCapsule Protocol

Python libraries implement `__arrow_c_schema__()`, `__arrow_c_array__()`, and `__arrow_c_stream__()` methods that return PyCapsule objects containing pointers to C Data Interface structures. This protocol allows Python libraries to share Arrow data without depending on PyArrow.

PyArrow constructors recognize objects implementing this protocol:
- `pa.array()` accepts objects with `__arrow_c_array__`
- `pa.schema()` accepts objects with `__arrow_c_schema__`
- `pa.chunked_array()` and `pa.Table.from_batches()` accept objects with `__arrow_c_stream__`

**Sources:** [python/pyarrow/types.pxi:18-24](), [python/pyarrow/types.pxi:434-446](), [python/pyarrow/array.pxi:255-280](), [dev/archery/archery/integration/cdata.py:34-79]()

## PyCapsule Protocol Implementation

PyArrow implements both the producer and consumer sides of the PyCapsule Protocol.

### Producer Side (Export)

PyArrow's `DataType`, `Array`, `RecordBatch`, `ChunkedArray`, and `Table` classes implement export methods:

**Type Export (`__arrow_c_schema__`):**
```python
# DataType.types.pxi:434-446
def __arrow_c_schema__(self):
    """Export to a ArrowSchema PyCapsule"""
    cdef ArrowSchema* c_schema
    capsule = alloc_c_schema(&c_schema)
    
    with nogil:
        check_status(ExportType(deref(self.type), c_schema))
    
    return capsule
```

**Array Export (`__arrow_c_array__`):**
Arrays and RecordBatches export themselves through the C Data Interface. The implementation allocates ArrowSchema and ArrowArray structures, populates them via `ExportArray()`, and wraps them in PyCapsules.

**Stream Export (`__arrow_c_stream__`):**
ChunkedArrays and Tables implement `__arrow_c_stream__` to export multiple batches through the streaming protocol.

### Consumer Side (Import)

PyArrow functions recognize and import objects implementing the protocol:

**In `pa.array()`:**
```python
# python/pyarrow/array.pxi:255-280
if hasattr(obj, '__arrow_array__'):
    return _handle_arrow_array_protocol(obj, type, mask, size)
elif hasattr(obj, '__arrow_c_device_array__'):
    # Device array import (CUDA, etc.)
    schema_capsule, array_capsule = obj.__arrow_c_device_array__(requested_type)
    out_array = Array._import_from_c_device_capsule(schema_capsule, array_capsule)
elif hasattr(obj, '__arrow_c_array__'):
    # Standard C Data Interface import
    schema_capsule, array_capsule = obj.__arrow_c_array__(requested_type)
    out_array = Array._import_from_c_capsule(schema_capsule, array_capsule)
```

**Import Implementation:**
The `_import_from_c_capsule()` static methods validate capsule names, extract C structure pointers, and call Arrow's `ImportArray()` or `ImportType()` functions to construct Arrow objects.

**Sources:** [python/pyarrow/types.pxi:434-472](), [python/pyarrow/array.pxi:255-280](), [python/pyarrow/table.pxi:19]()

---

## Integration Testing Environment

Arrow's integration testing framework requires all language implementations and their dependencies to be present simultaneously. The `conda-integration` Docker container provides this unified environment.

### Integration Container Components

```mermaid
graph TB
    subgraph "conda-integration Container"
        BASE["conda-cpp base image<br/>C++ Arrow libraries"]
        
        subgraph "Language Runtimes"
            JDK["OpenJDK 17<br/>Maven 3.8.7"]
            NODE["Node.js 20<br/>Yarn 1.22"]
            GO["Go toolchain"]
            RUST["Rust + Cargo<br/>rustfmt component"]
            DOTNET[".NET 8.0 SDK"]
            PYTHON["Python < 3.12<br/>(pythonnet constraint)"]
        end
        
        subgraph "Integration Tools"
            ARCHERY["Archery tool<br/>Test orchestration"]
            CONDA_DEPS["numpy, compilers<br/>zstd, go, maven"]
        end
        
        subgraph "Build Configuration"
            ENV_VARS["ARROW_BUILD_INTEGRATION=ON<br/>ARROW_FLIGHT=ON<br/>ARROW_FLIGHT_SQL=ON<br/>Most other features OFF"]
        end
    end
    
    BASE --> PYTHON
    BASE --> JDK
    BASE --> NODE
    BASE --> GO
    BASE --> RUST
    BASE --> DOTNET
    
    PYTHON --> ARCHERY
    CONDA_DEPS --> ARCHERY
    
    ENV_VARS -.->|"Configure"| BASE
    
    ARCHERY --> JDK
    ARCHERY --> NODE
    ARCHERY --> GO
    ARCHERY --> RUST
    ARCHERY --> DOTNET
```

**Build Configuration:**
The integration build is minimalist, enabling only IPC, Flight, and Flight SQL support while disabling compute, dataset, Parquet, and other features. This reduces build time and focuses testing on data exchange rather than data processing.

**Sources:** [ci/docker/conda-integration.dockerfile:1-79]()

---

## Tester Interface Architecture

Each language implementation provides a `Tester` subclass that implements integration test operations. The base `Tester` class defines capability flags and abstract methods for data conversion and validation.

### Tester Class Hierarchy

```mermaid
classDiagram
    class Tester {
        +bool PRODUCER
        +bool CONSUMER
        +bool FLIGHT_SERVER
        +bool FLIGHT_CLIENT
        +bool C_DATA_SCHEMA_EXPORTER
        +bool C_DATA_ARRAY_EXPORTER
        +bool C_DATA_SCHEMA_IMPORTER
        +bool C_DATA_ARRAY_IMPORTER
        +str name
        +json_to_file(json_path, arrow_path)
        +validate(json_path, arrow_path, quirks)
        +stream_to_file(stream_path, file_path)
        +file_to_stream(file_path, stream_path)
        +flight_server(scenario_name)
        +flight_request(port, json_path, scenario_name)
        +make_c_data_exporter() CDataExporter
        +make_c_data_importer() CDataImporter
    }
    
    class CppTester {
        +name = "C++"
        +_EXE_PATH
        +_INTEGRATION_EXE
        +_FLIGHT_SERVER_CMD
        +_FLIGHT_CLIENT_CMD
        +_ARROW_DLL
        -_run(arrow_path, json_path, command, quirks)
    }
    
    class JavaTester {
        +name = "Java"
        +_ARROW_TOOLS_JAR
        +_ARROW_C_DATA_JAR
        +_ARROW_FLIGHT_JAR
        +_JAVA_OPTS
        -_run(arrow_path, json_path, command)
        -setup_jpype()
    }
    
    class GoTester {
        +name = "Go"
        +_GO_INTEGRATION_EXE
        +_FLIGHT_SERVER_CMD
        +_INTEGRATION_DLL
        -_run(arrow_path, json_path, command)
    }
    
    class RustTester {
        +name = "Rust"
        +_INTEGRATION_EXE
        +_FLIGHT_SERVER_CMD
        +_INTEGRATION_DLL
        -_run(arrow_path, json_path, command)
    }
    
    class JSTester {
        +name = "JS"
        +ARROW_JS_ROOT
        +_VALIDATE
        +_JSON_TO_ARROW
        -_run(exe_cmd, arrow_path, json_path, command)
    }
    
    Tester <|-- CppTester
    Tester <|-- JavaTester
    Tester <|-- GoTester
    Tester <|-- RustTester
    Tester <|-- JSTester
```

### Capability Matrix

Each tester declares its capabilities through boolean flags:

| Language | Producer | Consumer | Flight Server | Flight Client | C Data Export | C Data Import |
|----------|----------|----------|---------------|---------------|---------------|---------------|
| C++ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Java | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Go | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Rust | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| JavaScript | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ |

**Sources:** [dev/archery/archery/integration/tester.py:202-278](), [dev/archery/archery/integration/tester_cpp.py:48-149](), [dev/archery/archery/integration/tester_java.py:233-356](), [dev/archery/archery/integration/tester_go.py:51-138](), [dev/archery/archery/integration/tester_rust.py:48-135](), [dev/archery/archery/integration/tester_js.py:32-75]()

---

## Test Data Flow

Integration tests follow a standardized data flow that validates both IPC serialization and C Data Interface export/import across all language pairs.

### IPC Test Flow

```mermaid
flowchart TD
    JSON["JSON Test File<br/>(canonical format)<br/>schema + batches"]
    
    subgraph "Producer Language A"
        PROD_PARSE["Parse JSON<br/>Create Arrow structures"]
        PROD_WRITE["json_to_file()<br/>Write IPC format"]
    end
    
    IPC_FILE["Arrow IPC File<br/>(binary format)"]
    
    subgraph "Consumer Language B"
        CONS_READ["Read IPC File<br/>Parse Arrow structures"]
        CONS_JSON["Read JSON File<br/>Expected values"]
        CONS_VALIDATE["validate()<br/>Compare structures<br/>and data"]
    end
    
    JSON --> PROD_PARSE
    PROD_PARSE --> PROD_WRITE
    PROD_WRITE --> IPC_FILE
    
    IPC_FILE --> CONS_READ
    JSON --> CONS_JSON
    CONS_READ --> CONS_VALIDATE
    CONS_JSON --> CONS_VALIDATE
    
    CONS_VALIDATE -->|"Match"| SUCCESS["✓ Test passes"]
    CONS_VALIDATE -->|"Mismatch"| FAIL["✗ Test fails"]
```

### C Data Interface Test Flow

```mermaid
flowchart LR
    JSON["JSON Test File"]
    
    subgraph "Exporter (Language A)"
        EXP["CDataExporter instance"]
        EXP_PARSE["export_schema_from_json()<br/>export_batch_from_json()"]
        EXP_MEM["Allocate C structs<br/>ArrowSchema*<br/>ArrowArray*"]
    end
    
    subgraph "C Memory"
        C_SCHEMA["ArrowSchema struct<br/>format, name, metadata<br/>children, dictionary<br/>release callback"]
        C_ARRAY["ArrowArray struct<br/>length, null_count<br/>buffers, children<br/>release callback"]
    end
    
    subgraph "Importer (Language B)"
        IMP_MEM["Read C structs"]
        IMP["CDataImporter instance"]
        IMP_PARSE["import_schema_and_compare_to_json()<br/>import_batch_and_compare_to_json()"]
        IMP_VALIDATE["Compare imported data<br/>to JSON file"]
    end
    
    JSON --> EXP_PARSE
    EXP_PARSE --> EXP_MEM
    EXP_MEM --> C_SCHEMA
    EXP_MEM --> C_ARRAY
    
    C_SCHEMA --> IMP_MEM
    C_ARRAY --> IMP_MEM
    IMP_MEM --> IMP_PARSE
    JSON --> IMP_VALIDATE
    IMP_PARSE --> IMP_VALIDATE
    
    IMP_VALIDATE -->|"Match"| RELEASE["Call release callbacks<br/>Check memory freed"]
    RELEASE -->|"Memory released"| SUCCESS["✓ Test passes"]
    RELEASE -->|"Memory leak"| FAIL["✗ Test fails"]
```

**Key Differences:**
- **IPC tests** validate serialization/deserialization correctness
- **C Data Interface tests** validate zero-copy memory sharing and proper resource cleanup
- C Data tests explicitly check for memory leaks by tracking allocation state before/after

**Sources:** [dev/archery/archery/integration/tester.py:31-117](), [dev/archery/archery/integration/cdata.py:92-127]()

---

## Language-Specific Implementation Details

### C++ Integration Implementation

The C++ implementation serves as the reference and exports integration testing functions through a shared library (`libarrow_c_data_integration.so`/`.dll`/`.dylib`):

**Exported Functions:**
- `ArrowCpp_CDataIntegration_ExportSchemaFromJson()`
- `ArrowCpp_CDataIntegration_ImportSchemaAndCompareToJson()`
- `ArrowCpp_CDataIntegration_ExportBatchFromJson()`
- `ArrowCpp_CDataIntegration_ImportBatchAndCompareToJson()`
- `ArrowCpp_BytesAllocated()`

The C++ tester loads these functions via CFFI and wraps them in Python:

```mermaid
graph LR
    PYTEST["Python Test Runner<br/>(Archery)"]
    CPP_TESTER["CppCDataExporter<br/>CppCDataImporter"]
    FFI["CFFI interface<br/>ffi.cdef()"]
    DLL["libarrow_c_data_integration<br/>Shared library"]
    CPP_IMPL["C++ implementation<br/>Integration test code"]
    
    PYTEST --> CPP_TESTER
    CPP_TESTER --> FFI
    FFI --> DLL
    DLL --> CPP_IMPL
```

**Memory Tracking:**
C++ sets `ARROW_DEBUG_MEMORY_POOL=trap` to enable precise memory leak detection. `ArrowCpp_BytesAllocated()` returns the current allocation count for validation.

**Key implementation details:**
- CFFI `ffi.cdef()` declares function signatures for the exported functions
- `ffi.dlopen()` loads the shared library
- Error strings are C-allocated and must be freed with `ffi.gc()`
- Memory tracking via `ARROW_DEBUG_MEMORY_POOL=trap` environment variable

**Sources:** [dev/archery/archery/integration/tester_cpp.py:48-234]()

### Java Integration Implementation

Java integration uses JPype to run Java code in-process from Python, avoiding subprocess overhead:

**Key Components:**
- `arrow-tools-{version}-jar-with-dependencies.jar` - IPC integration tool
- `arrow-c-data-{version}.jar` - C Data Interface support
- `arrow-flight-integration-tests-{version}.jar` - Flight testing

**JPype Setup:**
```
setup_jpype():
    jpype.startJVM(classpath=TOOLS_JAR:CDATA_JAR,
                   options=JAVA_OPTS + "-Darrow.memory.debug.allocator=true")
```

**Java-specific considerations:**
- Requires `--add-opens=java.base/java.nio=ALL-UNNAMED` for memory access
- Uses `RootAllocator` for memory management
- AutoCloseable pattern ensures resource cleanup
- Dictionary validation compares dictionary IDs and providers

**Integration test classes:**
- `IntegrationTestData`: JSON test data container
- `CDataJavaExporter`: Exports Arrow data to C Data Interface
- `CDataJavaImporter`: Imports and validates C Data Interface structures
- `Validator`: Compares Arrow schemas and data for equality

**Sources:** [dev/archery/archery/integration/tester_java.py:44-356]()

### Go Integration Implementation

Go exports integration functions through CGo as a shared library:

**Exported Functions:**
- `ArrowGo_ExportSchemaFromJson()`
- `ArrowGo_ImportSchemaAndCompareToJson()`
- `ArrowGo_ExportBatchFromJson()`
- `ArrowGo_ImportBatchAndCompareToJson()`
- `ArrowGo_BytesAllocated()`
- `ArrowGo_RunGC()`
- `ArrowGo_FreeError()`

**Go-specific considerations:**
- Error strings are dynamically allocated in Go and must be explicitly freed with `ArrowGo_FreeError()`
- Export functions expect zero-initialized output structures
- Explicit refcounting means GC calls are not strictly necessary for memory release
- `uintptr_t` casting is used to pass pointers across the CGo boundary

**Error handling:**
Error strings are allocated in Go with `C.CString()` and ownership transfers to the caller. The Python side must explicitly call `ArrowGo_FreeError()` to prevent memory leaks. The tester uses CFFI's `ffi.gc()` to automatically register cleanup.

**Sources:** [dev/archery/archery/integration/tester_go.py:51-241]()

### Rust Integration Implementation

Rust provides integration through a compiled dynamic library:

**Exported Functions:**
- `arrow_rs_cdata_integration_export_schema_from_json()`
- `arrow_rs_cdata_integration_import_schema_and_compare_to_json()`
- `arrow_rs_cdata_integration_export_batch_from_json()`
- `arrow_rs_cdata_integration_import_batch_and_compare_to_json()`
- `arrow_rs_free_error()`

**Rust-specific considerations:**
- Error strings dynamically allocated and freed via `arrow_rs_free_error()`
- Memory tracking not yet implemented (tracked in GH-38822)
- Uses `uintptr_t` for pointer passing like Go

**Error handling:**
Similar to Go, error strings are heap-allocated and must be freed via `arrow_rs_free_error()`. The tester registers cleanup with `ffi.gc()`.

**Future work:**
Memory tracking is not yet implemented (tracked in GitHub issue GH-38822). The tester returns `False` from `supports_releasing_memory()` until this is resolved.

**Sources:** [dev/archery/archery/integration/tester_rust.py:48-228]()

### JavaScript Integration Implementation

JavaScript integration is limited to IPC format testing (no C Data Interface support):

**Executable Scripts:**
- `bin/integration.ts` - Validation
- `bin/json-to-arrow.ts` - JSON to Arrow conversion
- `bin/stream-to-file.ts` - Stream format conversion
- `bin/file-to-stream.ts` - File format conversion

JavaScript tests run as Node.js processes and do not support Flight or C Data Interface testing.

**Build configuration:**
JavaScript integration requires building the TypeScript source before running tests. The tester locates executables relative to `ARROW_JS_ROOT`.

**Sources:** [dev/archery/archery/integration/tester_js.py:24-75]()

---

## C Data Interface Structures

The C Data Interface defines three ABI-stable C structures. These structures do not require linking against Arrow libraries.

### Structure Layout and Purpose

Diagram: C Data Interface Structure Definitions

```mermaid
classDiagram
    class ArrowSchema {
        +const char* format
        +const char* name
        +const char* metadata
        +int64_t flags
        +int64_t n_children
        +ArrowSchema** children
        +ArrowSchema* dictionary
        +void (*release)(ArrowSchema*)
        +void* private_data
    }
    
    class ArrowArray {
        +int64_t length
        +int64_t null_count
        +int64_t offset
        +int64_t n_buffers
        +int64_t n_children
        +const void** buffers
        +ArrowArray** children
        +ArrowArray* dictionary
        +void (*release)(ArrowArray*)
        +void* private_data
    }
    
    class ArrowArrayStream {
        +int (*get_schema)(ArrowArrayStream*, ArrowSchema*)
        +int (*get_next)(ArrowArrayStream*, ArrowArray*)
        +const char* (*get_last_error)(ArrowArrayStream*)
        +void (*release)(ArrowArrayStream*)
        +void* private_data
    }
    
    ArrowSchema ..> ArrowSchema : children
    ArrowSchema ..> ArrowSchema : dictionary
    ArrowArray ..> ArrowArray : children
    ArrowArray ..> ArrowArray : dictionary
    ArrowArrayStream ..> ArrowSchema : get_schema
    ArrowArrayStream ..> ArrowArray : get_next
```

### Structure Usage in Integration Tests

**Export functions:**
- C++: `ArrowCpp_CDataIntegration_ExportSchemaFromJson()`, `ArrowCpp_CDataIntegration_ExportBatchFromJson()`
- Java: `CDataJavaExporter.exportSchemaFromJson()`, `CDataJavaExporter.exportBatchFromJson()`
- Go: `ArrowGo_ExportSchemaFromJson()`, `ArrowGo_ExportBatchFromJson()`
- Rust: `arrow_rs_cdata_integration_export_schema_from_json()`, `arrow_rs_cdata_integration_export_batch_from_json()`

**Import functions:**
- C++: `ArrowCpp_CDataIntegration_ImportSchemaAndCompareToJson()`, `ArrowCpp_CDataIntegration_ImportBatchAndCompareToJson()`
- Java: `CDataJavaImporter.importSchemaAndCompareToJson()`, `CDataJavaImporter.importBatchAndCompareToJson()`
- Go: `ArrowGo_ImportSchemaAndCompareToJson()`, `ArrowGo_ImportBatchAndCompareToJson()`
- Rust: `arrow_rs_cdata_integration_import_schema_and_compare_to_json()`, `arrow_rs_cdata_integration_import_batch_and_compare_to_json()`

### Memory Management Contract

The `release` callback implements the ownership transfer protocol:

**Exporter obligations:**
1. Allocate structures and set `release` to a deallocation function
2. `release` must be safe to call from any thread
3. `release` must recursively free children and dictionary structures
4. After `release` is called, the exporter must not access the structure

**Importer obligations:**
1. Call `release` exactly once when finished with the structure
2. Move the structure rather than copying it (prevents double-free)
3. Do not access the structure after calling `release`

**Integration test validation:**
```python
# dev/archery/archery/integration/cdata.py
class CDataExporter:
    def record_allocation_state(self):
        """Record memory baseline before export"""
        
    def export_schema_from_json(self, json_path, out_ptr):
        """Export ArrowSchema* to out_ptr"""
        
class CDataImporter:
    def import_schema_and_compare_to_json(self, json_path, c_ptr):
        """Import ArrowSchema* from c_ptr, validate, call release"""
```

The test framework records memory state, performs export/import, calls release callbacks, runs GC in both languages, and verifies memory returns to baseline.

**Sources:** [dev/archery/archery/integration/cdata.py:34-127](), [dev/archery/archery/integration/tester.py:64-117]()

---

## Memory Leak Detection

Cross-language integration tests include sophisticated memory leak detection to ensure the C Data Interface is used correctly.

### Memory Release Testing Flow

```mermaid
sequenceDiagram
    participant Test as "Test Framework"
    participant Exp as "Exporter"
    participant Imp as "Importer"
    
    Test->>Exp: record_allocation_state()
    Note over Exp: baseline_memory
    
    Test->>Exp: export_schema_from_json()
    Note over Exp: Allocate C structs<br/>Set release callback
    
    Test->>Imp: import_schema_and_compare_to_json()
    Note over Imp: Import data<br/>Validate correctness
    
    Test->>Imp: Call release callback
    Note over Exp: Release callback triggered<br/>Mark memory for dealloc
    
    loop For max(exporter.required_gc_runs, importer.required_gc_runs)
        Test->>Imp: run_gc()
        Test->>Exp: run_gc()
    end
    
    Test->>Exp: record_allocation_state()
    Note over Exp: final_memory
    
    alt final_memory == baseline_memory
        Test->>Test: ✓ Memory released correctly
    else
        Test->>Test: ✗ Memory leak detected
    end
```

### Language-Specific GC Requirements

Each language's `CDataExporter` and `CDataImporter` classes specify garbage collection requirements:

| Language | Class | `supports_releasing_memory` | `required_gc_runs` | Memory Tracking |
|----------|-------|----------------------------|-------------------|-----------------|
| C++ | `CppCDataExporter` | True | 1 | `ArrowCpp_BytesAllocated()` via CFFI |
| Java | `JavaCDataExporter` | True | 1 | `-Darrow.memory.debug.allocator=true` |
| Go | `GoCDataExporter` | True | 1 | `ArrowGo_BytesAllocated()` |
| Rust | `RustCDataExporter` | True | 1 | Not yet implemented (GH-38822) |
| JavaScript | N/A | N/A | N/A | No C Data Interface support |

**Memory tracking functions:**
- **C++:** `ArrowCpp_BytesAllocated()` returns current allocation count from debug memory pool
- **Java:** JPype queries `RootAllocator.getAllocatedMemory()` after enabling debug allocator
- **Go:** `ArrowGo_BytesAllocated()` exported via CGo, plus explicit `ArrowGo_RunGC()`
- **Rust:** Planned for future implementation

**Deterministic release:**
If a language cannot deterministically release memory, `supports_releasing_memory` returns `False` and memory leak checks are skipped for that implementation.

**Sources:** [dev/archery/archery/integration/tester.py:64-117](), [dev/archery/archery/integration/cdata.py:92-127](), [dev/archery/archery/integration/tester_cpp.py:144-234](), [dev/archery/archery/integration/tester_java.py:176-232](), [dev/archery/archery/integration/tester_go.py:140-241]()

---

## Flight RPC Integration Testing

Flight integration tests validate that any language can act as a server and any other language can act as a client. This ensures the gRPC-based protocol is correctly implemented across all languages.

### Flight Test Architecture

```mermaid
sequenceDiagram
    participant Runner as "Test Runner"
    participant ServerLang as "Server Language<br/>(e.g., Java)"
    participant ClientLang as "Client Language<br/>(e.g., C++)"
    
    Runner->>ServerLang: flight_server(scenario_name)
    Note over ServerLang: Start server on port 0<br/>(OS assigns free port)
    ServerLang-->>Runner: port number
    
    Runner->>ClientLang: flight_request(port, json_path)
    Note over ClientLang: Connect to localhost:port
    
    ClientLang->>ServerLang: DoGet / DoPut / DoExchange
    ServerLang-->>ClientLang: Stream data
    
    Note over ClientLang: Validate received data<br/>matches JSON file
    
    ClientLang-->>Runner: Success/Failure
    Runner->>ServerLang: Shutdown server
```

**Test Scenarios:**
Flight tests use either:
- `json_path` - Transfer data from a JSON integration file
- `scenario_name` - Execute a named test scenario (e.g., authentication, middleware)

**Server Startup:**
Each language tester implements `flight_server()` as a context manager:
```python
with tester.flight_server(scenario_name) as port:
    other_tester.flight_request(port, json_path)
```

The server prints `"Server listening on localhost:{port}"` to stdout, which the test framework parses to determine the port.

**Sources:** [dev/archery/archery/integration/tester.py:262-271](), [dev/archery/archery/integration/tester_cpp.py:104-142](), [dev/archery/archery/integration/tester_java.py:305-350]()

---

## Java Configuration for Integration

Java integration requires specific JVM options to function correctly in integration tests:

### Required JVM Options

```java
// Required for all Java integration tests
--add-opens=java.base/java.nio=org.apache.arrow.memory.core,ALL-UNNAMED

// Netty configuration
-Dio.netty.tryReflectionSetAccessible=true

// Arrow configuration
-Darrow.struct.conflict.policy=CONFLICT_APPEND

// Performance: avoid /tmp/hsperfdata issues
-XX:-UsePerfData
```

**Memory Debugging (C Data Interface only):**
```java
-Darrow.memory.debug.allocator=true  // Only for C Data tests
```

This flag adds significant CPU overhead but provides detailed allocation tracking for memory leak detection. It's enabled only for C Data Interface tests, not for IPC or Flight tests.

**Sources:** [dev/archery/archery/integration/tester_java.py:44-99](), [dev/archery/archery/lang/java.py:36-54]()

---

## Quirks and Special Cases

Some language implementations have known limitations or special handling requirements:

### Validation Quirks

C++ integration tests support validation quirks for cross-language edge cases:

```cpp
--validate_decimals=false   // Skip decimal validation
--validate_date64=false     // Skip date64 validation
--validate_times=false      // Skip time validation
```

These flags are passed when a consumer language has known compatibility issues with specific data types.

### Dictionary Handling

Dictionary validation is complex because:
- Dictionary IDs must match between schema and data
- Dictionary providers must be compared separately from data
- Different languages may assign dictionary IDs differently

Java's integration testing explicitly handles this:
```java
// Schema comparison is fragile for dictionaries
Validator.compareSchemas(expected, actual)

// Dictionary providers compared separately
Validator.compareDictionaryProviders(expected, actual)
```

**Sources:** [dev/archery/archery/integration/tester_cpp.py:77-88](), [dev/archery/archery/integration/tester_java.py:130-143]()

---

## Summary

Apache Arrow's cross-language integration relies on three key mechanisms:

1. **C Data Interface** - Zero-copy in-process data exchange via ABI-stable C structs
2. **IPC Format** - Serialization format for file and network transfer
3. **Flight RPC** - gRPC-based protocol for client-server architectures

The integration testing framework (`Archery`) validates all implementations against:
- IPC serialization/deserialization correctness
- C Data Interface export/import correctness
- Memory management (leak detection)
- Flight RPC interoperability

Each language provides a `Tester` implementation that declares capabilities and implements test operations. Tests run in a unified Docker environment with all language runtimes present, ensuring comprehensive validation of cross-language data exchange.

For deeper coverage of specific topics, see [C Data Interface](#9.1) and [Integration Testing Framework](#9.2).

---

