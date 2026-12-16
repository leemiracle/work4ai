<!-- source: DeepWiki mcp.deepwiki.com · repo Qiskit/qiskit · page 6 Quantum Information · fetched 2026-11-19 -->

# Quantum Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiskit/quantum_info/__init__.py](qiskit/quantum_info/__init__.py)
- [qiskit/quantum_info/operators/__init__.py](qiskit/quantum_info/operators/__init__.py)
- [qiskit/quantum_info/operators/random.py](qiskit/quantum_info/operators/random.py)
- [qiskit/quantum_info/operators/symplectic/__init__.py](qiskit/quantum_info/operators/symplectic/__init__.py)
- [qiskit/quantum_info/operators/symplectic/base_pauli.py](qiskit/quantum_info/operators/symplectic/base_pauli.py)
- [qiskit/quantum_info/operators/symplectic/clifford.py](qiskit/quantum_info/operators/symplectic/clifford.py)
- [qiskit/quantum_info/operators/symplectic/clifford_circuits.py](qiskit/quantum_info/operators/symplectic/clifford_circuits.py)
- [qiskit/quantum_info/operators/symplectic/pauli.py](qiskit/quantum_info/operators/symplectic/pauli.py)
- [qiskit/quantum_info/operators/symplectic/pauli_list.py](qiskit/quantum_info/operators/symplectic/pauli_list.py)
- [qiskit/quantum_info/operators/symplectic/pauli_utils.py](qiskit/quantum_info/operators/symplectic/pauli_utils.py)
- [qiskit/quantum_info/operators/symplectic/random.py](qiskit/quantum_info/operators/symplectic/random.py)
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py](qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py)
- [qiskit/quantum_info/random.py](qiskit/quantum_info/random.py)
- [qiskit/quantum_info/states/random.py](qiskit/quantum_info/states/random.py)
- [test/__init__.py](test/__init__.py)
- [test/python/quantum_info/operators/symplectic/test_clifford.py](test/python/quantum_info/operators/symplectic/test_clifford.py)
- [test/python/quantum_info/operators/symplectic/test_pauli.py](test/python/quantum_info/operators/symplectic/test_pauli.py)
- [test/python/quantum_info/operators/symplectic/test_pauli_list.py](test/python/quantum_info/operators/symplectic/test_pauli_list.py)
- [test/python/quantum_info/operators/symplectic/test_sparse_pauli_op.py](test/python/quantum_info/operators/symplectic/test_sparse_pauli_op.py)
- [test/python/quantum_info/operators/test_random.py](test/python/quantum_info/operators/test_random.py)

</details>



The Quantum Information module (`qiskit.quantum_info`) provides classes for representing and manipulating quantum operators, states, and channels. This page focuses on the operator representations, particularly the efficient symplectic-based classes for Pauli and Clifford operators that form the foundation for many quantum algorithms.

## Overview

The module provides a hierarchy of operator classes optimized for different use cases:

**Operator Classes:**
- **`Operator`**: General N-qubit unitary represented as a $2^N \times 2^N$ complex matrix [qiskit/quantum_info/operators/operator.py:41-84]().
- **`Pauli`**: Single N-qubit Pauli operator using symplectic representation [qiskit/quantum_info/operators/symplectic/pauli.py:39-158]().
- **`PauliList`**: Collection of N-qubit Pauli operators [qiskit/quantum_info/operators/symplectic/pauli_list.py:33-120]().
- **`SparsePauliOp`**: Weighted sum of Pauli operators, used for Hamiltonians and observables [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:50-93]().
- **`Clifford`**: N-qubit Clifford operator using stabilizer tableau representation [qiskit/quantum_info/operators/symplectic/clifford.py:44-143]().
- **`CNOTDihedral`**: N-qubit operator from the CNOT-Dihedral group.

The symplectic representation stores an N-qubit Pauli as two length-N boolean arrays ($z$ and $x$) plus a phase, requiring only $O(N)$ space instead of $O(2^N)$.

**Operator Class Hierarchy**

```mermaid
graph TB
    BaseOperator["BaseOperator<br/>(qiskit.quantum_info.operators.base_operator.BaseOperator)"]
    LinearOp["LinearOp<br/>(qiskit.quantum_info.operators.linear_op.LinearOp)"]
    QuantumState["QuantumState<br/>(qiskit.quantum_info.states.quantum_state.QuantumState)"]
    
    Operator["Operator<br/>(qiskit.quantum_info.operators.operator.Operator)"]
    Statevector["Statevector<br/>(qiskit.quantum_info.states.statevector.Statevector)"]
    DensityMatrix["DensityMatrix<br/>(qiskit.quantum_info.states.densitymatrix.DensityMatrix)"]
    
    Pauli["Pauli<br/>(qiskit.quantum_info.operators.symplectic.Pauli)"]
    PauliList["PauliList<br/>(qiskit.quantum_info.operators.symplectic.PauliList)"]
    SparsePauliOp["SparsePauliOp<br/>(qiskit.quantum_info.operators.symplectic.SparsePauliOp)"]
    Clifford["Clifford<br/>(qiskit.quantum_info.operators.symplectic.Clifford)"]
    
    BaseOperator --> LinearOp
    BaseOperator --> QuantumState
    
    LinearOp --> Operator
    LinearOp --> SparsePauliOp
    
    QuantumState --> Statevector
    QuantumState --> DensityMatrix
    
    BaseOperator --> Pauli
    BaseOperator --> PauliList
    BaseOperator --> Clifford
```

Sources:
- [qiskit/quantum_info/__init__.py:12-120]()
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:50-58]()
- [qiskit/quantum_info/operators/symplectic/pauli.py:39-44]()

## Symplectic Representation

The Pauli operators (`Pauli`, `PauliList`, `SparsePauliOp`) use a symplectic representation for memory efficiency. An N-qubit Pauli operator $P = (-i)^{q + z \cdot x} Z^z X^x$ is stored as:

- **z**: length-N boolean array indicating Z component [qiskit/quantum_info/operators/symplectic/base_pauli.py:58-58]().
- **x**: length-N boolean array indicating X component [qiskit/quantum_info/operators/symplectic/base_pauli.py:59-59]().
- **phase**: integer $q \in \mathbb{Z}_4$ representing coefficient $\{1, -i, -1, i\}$ [qiskit/quantum_info/operators/symplectic/pauli.py:104-112]().

**Symplectic Encoding**

| Pauli | z | x |
|-------|---|---|
| I | 0 | 0 |
| X | 0 | 1 |
| Y | 1 | 1 |
| Z | 1 | 0 |

**Internal Phase Convention**
The `BasePauli` class uses an internal ZX-phase convention where the phase accounts for the number of Y operators. `SparsePauliOp` leverages this to efficiently handle coefficients [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:160-175]().

Sources:
- [qiskit/quantum_info/operators/symplectic/pauli.py:104-128]()
- [qiskit/quantum_info/operators/symplectic/base_pauli.py:41-62]()
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:160-175]()

## Pauli and Clifford Operators

The Pauli and Clifford operator classes use specialized representations for efficiency. For details, see [Pauli and Clifford Operators](#6.1).

- **`Pauli`**: Single N-qubit Pauli operator [qiskit/quantum_info/operators/symplectic/pauli.py:39-39]().
- **`PauliList`**: Collection of N-qubit Pauli operators, supporting efficient indexing and vectorization [qiskit/quantum_info/operators/symplectic/pauli_list.py:33-40]().
- **`Clifford`**: N-qubit Clifford operator stored as a $2N \times (2N+1)$ boolean tableau [qiskit/quantum_info/operators/symplectic/clifford.py:64-74]().

**Natural Language to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        PStr["Pauli String 'XYZ'"]
        Stab["Stabilizer Generator"]
        CliffCirc["Clifford Circuit"]
    end

    subgraph "Code Entity Space"
        PauliClass["Pauli('XYZ')<br/>(qiskit.quantum_info.operators.symplectic.pauli.Pauli)"]
        Tableau["Clifford.tableau<br/>(numpy.ndarray)"]
        AppendOp["_append_operation<br/>(qiskit.quantum_info.operators.symplectic.clifford_circuits._append_operation)"]
    end

    PStr --> PauliClass
    Stab --> Tableau
    CliffCirc --> AppendOp
```

Sources:
- [qiskit/quantum_info/operators/symplectic/pauli.py:39-44]()
- [qiskit/quantum_info/operators/symplectic/clifford.py:64-74]()
- [qiskit/quantum_info/operators/symplectic/clifford_circuits.py:82-100]()

## Sparse Operators and Hamiltonians

The `SparsePauliOp` class represents linear combinations of Pauli operators with complex coefficients. For details, see [Sparse Operators and Hamiltonians](#6.2).

- **Representation**: Stores a `PauliList` and a complex Numpy array of coefficients (`coeffs`) [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:60-64]().
- **Performance**: Optimized using Rust via `_accelerate.sparse_pauli_op` for dense matrix conversion and decomposition [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:26-33]().
- **Symbolic Support**: Can store `ParameterExpression` coefficients for parameterized Hamiltonians [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:69-83]().

**SparsePauliOp Operations**

| Operation | Method | Description |
|-----------|--------|-------------|
| Simplify | `simplify()` | Combines duplicate Paulis and removes zero coefficients [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:92-92](). |
| Matrix | `to_matrix()` | Converts to dense or sparse matrix using Rust acceleration [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:29-30](). |
| Arithmetic | `_add()`, `_multiply()` | Supports operator arithmetic for hundreds of qubits [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:57-59](). |

Sources:
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:50-93]()
- [qiskit/quantum_info/operators/symplectic/sparse_pauli_op.py:140-155]()

## Operator Algebra and Evolution

All operator classes support standard algebraic operations.

**Pauli Evolution**
The `evolve()` method transforms a Pauli operator under conjugation by a Clifford operator or circuit [qiskit/quantum_info/operators/symplectic/pauli.py:23-27]().

**Evolution Mapping**

```mermaid
graph TD
    InputPauli["Pauli P<br/>(qiskit.quantum_info.operators.symplectic.Pauli)"]
    Cliff["Clifford C<br/>(qiskit.quantum_info.operators.symplectic.Clifford)"]
    
    subgraph "Evolution (qiskit.quantum_info.operators.symplectic.pauli.Pauli.evolve)"
        Heisenberg["Heisenberg Picture<br/>C† P C"]
        Schrodinger["Schrödinger Picture<br/>C P C†"]
    end
    
    InputPauli --> Heisenberg
    InputPauli --> Schrodinger
    Cliff --> Heisenberg
    Cliff --> Schrodinger
```

Sources:
- [qiskit/quantum_info/operators/symplectic/pauli.py:33-37]()
- [qiskit/quantum_info/operators/symplectic/clifford_circuits.py:25-50]()

## Quantum States and Measures

The `qiskit.quantum_info` module also provides:
- **States**: `Statevector` and `DensityMatrix` for representing pure and mixed states [qiskit/quantum_info/__init__.py:43-54]().
- **Measures**: Functions for calculating fidelity, entropy, and purity [qiskit/quantum_info/__init__.py:68-80]().
- **Random**: Utilities for generating random states and operators [qiskit/quantum_info/__init__.py:97-108]().

Sources:
- [qiskit/quantum_info/__init__.py:12-120]()

---

