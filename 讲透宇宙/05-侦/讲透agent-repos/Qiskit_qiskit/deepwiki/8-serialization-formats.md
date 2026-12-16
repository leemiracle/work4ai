<!-- source: DeepWiki mcp.deepwiki.com · repo Qiskit/qiskit · page 8 Serialization Formats · fetched 2026-11-19 -->

# Serialization Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/circuit/src/classical/expr/unary.rs](crates/circuit/src/classical/expr/unary.rs)
- [qiskit/circuit/classical/expr/__init__.py](qiskit/circuit/classical/expr/__init__.py)
- [qiskit/circuit/classical/expr/constructors.py](qiskit/circuit/classical/expr/constructors.py)
- [qiskit/circuit/classical/expr/expr.py](qiskit/circuit/classical/expr/expr.py)
- [qiskit/circuit/classical/expr/visitors.py](qiskit/circuit/classical/expr/visitors.py)
- [qiskit/qasm3/__init__.py](qiskit/qasm3/__init__.py)
- [qiskit/qasm3/ast.py](qiskit/qasm3/ast.py)
- [qiskit/qasm3/exporter.py](qiskit/qasm3/exporter.py)
- [qiskit/qasm3/printer.py](qiskit/qasm3/printer.py)
- [qiskit/qpy/__init__.py](qiskit/qpy/__init__.py)
- [qiskit/qpy/binary_io/circuits.py](qiskit/qpy/binary_io/circuits.py)
- [qiskit/qpy/binary_io/schedules.py](qiskit/qpy/binary_io/schedules.py)
- [qiskit/qpy/binary_io/value.py](qiskit/qpy/binary_io/value.py)
- [qiskit/qpy/common.py](qiskit/qpy/common.py)
- [qiskit/qpy/formats.py](qiskit/qpy/formats.py)
- [qiskit/qpy/interface.py](qiskit/qpy/interface.py)
- [qiskit/qpy/type_keys.py](qiskit/qpy/type_keys.py)
- [test/python/circuit/classical/test_expr_constructors.py](test/python/circuit/classical/test_expr_constructors.py)
- [test/python/circuit/classical/test_expr_helpers.py](test/python/circuit/classical/test_expr_helpers.py)
- [test/python/circuit/classical/test_expr_properties.py](test/python/circuit/classical/test_expr_properties.py)
- [test/python/circuit/test_circuit_load_from_qpy.py](test/python/circuit/test_circuit_load_from_qpy.py)
- [test/python/circuit/test_circuit_vars.py](test/python/circuit/test_circuit_vars.py)
- [test/python/circuit/test_store.py](test/python/circuit/test_store.py)
- [test/python/qasm3/test_export.py](test/python/qasm3/test_export.py)
- [test/python/qasm3/test_import.py](test/python/qasm3/test_import.py)
- [test/python/qpy/test_circuit_load_from_qpy.py](test/python/qpy/test_circuit_load_from_qpy.py)
- [test/qpy_compat/test_qpy.py](test/qpy_compat/test_qpy.py)

</details>



Qiskit provides several mechanisms for serializing quantum circuits, enabling users to save, share, and interchange circuit definitions. These formats serve different purposes, ranging from preserving the full Qiskit object structure to facilitating interoperability with other quantum computing tools. This page provides a high-level overview of the primary serialization formats supported in Qiskit: QPY, OpenQASM 2, and OpenQASM 3.

## QPY Binary Format

QPY is Qiskit's native binary serialization format for `QuantumCircuit` objects. It is designed to be cross-platform, Python version agnostic, and backwards compatible, ensuring that circuits saved with older Qiskit versions can be loaded by newer ones [qiskit/qpy/__init__.py:20-23](). Unlike generic serialization methods like Python's `pickle`, QPY specifically understands the structure of Qiskit circuits, preserving details that might be lost in other formats [qiskit/qpy/__init__.py:24-32]().

The primary functions for interacting with QPY are `qiskit.qpy.dump()` and `qiskit.qpy.load()` [qiskit/qpy/interface.py:89-96, 252-257](). QPY can serialize various components of a `QuantumCircuit`, including quantum and classical registers, gates, parameters, parameter expressions, and metadata [test/python/circuit/test_circuit_load_from_qpy.py:127-205](). It also supports complex structures like control-flow operations and custom instructions [qiskit/qpy/binary_io/circuits.py:31-45]().

### Code Entity Mapping: QPY Serialization

The following diagram associates high-level serialization concepts with the specific code entities in the `qiskit.qpy` module.

```mermaid
graph LR
    subgraph "Natural Language Space"
        BinaryIO["Binary File/Stream"]
        CircuitObj["QuantumCircuit Object"]
        Serialization["Serialization Process"]
        Deserialization["Deserialization Process"]
    end

    subgraph "Code Entity Space"
        dump_func["qiskit.qpy.dump()"]
        load_func["qiskit.qpy.load()"]
        CircuitData["qiskit.qpy.binary_io.circuits.write_circuit()"]
        ValueIO["qiskit.qpy.binary_io.value.dumps_value()"]
        HeaderStruct["qiskit.qpy.formats.FILE_HEADER"]
    end

    CircuitObj --> dump_func
    dump_func --> Serialization
    Serialization --> CircuitData
    CircuitData --> ValueIO
    ValueIO --> HeaderStruct
    HeaderStruct --> BinaryIO
    
    BinaryIO --> load_func
    load_func --> Deserialization
    Deserialization --> CircuitObj
```
Sources: [qiskit/qpy/interface.py:89-96](), [qiskit/qpy/binary_io/circuits.py:506-510](), [qiskit/qpy/binary_io/value.py:541-545](), [qiskit/qpy/formats.py:37-45]()

QPY maintains versioning to manage compatibility. The current QPY format version is `17` [qiskit/qpy/common.py:26](), and the minimum compatible version for loading is `13` [qiskit/qpy/common.py:27](). This ensures that QPY files generated with a specific Qiskit version can generally be loaded by newer versions, though loading with older versions is not officially supported [qiskit/qpy/__init__.py:133-137]().

For details on the internal structure, versioning, and the Rust implementation of QPY, see [QPY Binary Format](#8.1).

## OpenQASM 2 and 3

OpenQASM (Open Quantum Assembly Language) is a widely adopted text-based intermediate representation for quantum circuits. Qiskit provides capabilities to export circuits to both OpenQASM 2 and OpenQASM 3 formats.

### OpenQASM 2

Qiskit supports exporting `QuantumCircuit` objects to OpenQASM 2. This format is suitable for representing basic quantum circuits with gates, measurements, and classical registers. It includes standard gates from `stdgates.inc` (or the older `qelib1.inc`) and can define custom gates for composite operations [qiskit/qasm3/exporter.py:196-197]().

### OpenQASM 3

OpenQASM 3 is an evolution of OpenQASM 2, offering enhanced capabilities for classical control flow, classical expressions, and more flexible circuit definitions. Qiskit provides an `Exporter` class in `qiskit.qasm3.exporter` to convert `QuantumCircuit` objects into OpenQASM 3 format [qiskit/qasm3/exporter.py:191-192]().

### Code Entity Mapping: OpenQASM 3 Export

The following diagram maps the OpenQASM 3 export workflow to the internal AST and Printer classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        QC["QuantumCircuit"]
        AST["Abstract Syntax Tree"]
        Text["QASM 3 String"]
    end

    subgraph "Code Entity Space"
        Exporter["qiskit.qasm3.exporter.Exporter"]
        ASTNodes["qiskit.qasm3.ast.Program"]
        Printer["qiskit.qasm3.printer.BasicPrinter"]
    end

    QC --> Exporter
    Exporter --> ASTNodes
    ASTNodes --> Printer
    Printer --> Text
```
Sources: [qiskit/qasm3/exporter.py:191-192](), [qiskit/qasm3/ast.py:79-89](), [qiskit/qasm3/printer.py:64-92]()

Key features supported by the OpenQASM 3 exporter include:
*   **Classical Expressions**: Representation of complex classical logic using `qiskit.circuit.classical.expr` [qiskit/qasm3/exporter.py:47]().
*   **Control Flow**: Support for advanced statements like `IfElseOp`, `ForLoopOp`, `WhileLoopOp`, and `SwitchCaseOp` [qiskit/qasm3/exporter.py:48-58]().
*   **Parameterized Circuits**: Handling of `Parameter` and `ParameterExpression` objects [qiskit/qasm3/exporter.py:36-37]().
*   **Custom Gate Definitions**: Generation of `gate` blocks for composite instructions [test/python/qasm3/test_export.py:193-197]().

The exporter also handles register aliasing and implicit `defcal` statements for hardware-level definitions [qiskit/qasm3/exporter.py:68-114, 199-200]().

| Feature | OpenQASM 2 | OpenQASM 3 | QPY |
| :--- | :--- | :--- | :--- |
| **Format** | Text | Text | Binary |
| **Classical Logic** | Basic (c_if) | Full Expression Support | Full Qiskit Expr Support |
| **Control Flow** | Limited | loops, switch, if-else | Full Qiskit Support |
| **Compatibility** | High (Interop) | High (Interop) | Qiskit Native |
| **Implementation** | Python/Rust | Python/Rust | Python/Rust |

For a detailed discussion on OpenQASM 2 parsing and export, OpenQASM 3 export with classical expression support, and the Rust-based parsers, refer to [OpenQASM 2 and 3](#8.2).

Sources: [qiskit/qpy/common.py:26-27](), [qiskit/qasm3/exporter.py:47-58](), [qiskit/qasm3/exporter.py:191-205](), [qiskit/qasm3/ast.py:79-89](), [qiskit/qasm3/printer.py:64-92](), [qiskit/qpy/interface.py:89-96](), [qiskit/qpy/binary_io/circuits.py:31-45]()

---

