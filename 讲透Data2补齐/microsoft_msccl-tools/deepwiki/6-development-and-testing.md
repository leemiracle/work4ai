<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msccl-tools · page 6 Development and Testing · fetched 2026-11-22 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dockerfiles/Dockerfile](dockerfiles/Dockerfile)
- [examples/dgx1_allgather.ipynb](examples/dgx1_allgather.ipynb)
- [tests/test_language.py](tests/test_language.py)

</details>



This section provides guidance for developers contributing to MSCCL-tools, covering development environment setup, testing framework, and development workflows. It focuses on the infrastructure and processes for maintaining and extending the codebase.

For information about creating algorithms using MSCCL-tools, see [Algorithm Development](#4). For examples of using the system, see [Examples and Use Cases](#5).

## Development Environment Setup

MSCCL-tools requires a complex stack of dependencies including PyTorch, MSCCL runtime, Z3 solver, and various system libraries. The project provides a Docker-based development environment for consistent setup across different platforms.

### Docker Environment

The primary development environment uses a PyTorch-based Docker container with MSCCL runtime integration. The container setup process involves multiple stages:

```mermaid
graph TD
    BASE["pytorch/pytorch:1.9.0-cuda11.1-cudnn8-devel"] --> UTILS["System Utilities<br/>build-essential, cmake, git"]
    UTILS --> MPI["OpenMPI 4.0.1<br/>Message Passing Interface"]
    MPI --> PYTORCH_UNINSTALL["Remove Default PyTorch<br/>pip uninstall torch"]
    PYTORCH_UNINSTALL --> DEPS["Python Dependencies<br/>numpy, ninja, pyyaml, z3-solver"]
    DEPS --> MAGMA["MAGMA CUDA Support<br/>conda install magma-cuda111"]
    MAGMA --> PYTORCH_MSCCL["Custom PyTorch Build<br/>with MSCCL Runtime"]
    PYTORCH_MSCCL --> MSCCL_INSTALL["MSCCL Installation<br/>github.com/microsoft/msccl"]
    MSCCL_INSTALL --> INSPECTOR["inspector-topo<br/>Topology Detection"]
    INSPECTOR --> READY["Development Environment Ready"]
```

The Docker container replaces the standard NCCL backend with MSCCL runtime by modifying PyTorch's git submodules and applying patches during the build process.

Sources: [dockerfiles/Dockerfile:1-97]()

### Key Dependencies

| Component | Version | Purpose |
|-----------|---------|---------|
| PyTorch | 1.9.0 | Deep learning framework integration |
| CUDA | 11.1 | GPU computing support |
| OpenMPI | 4.0.1 | Multi-node communication |
| Z3 Solver | Latest | Algorithm synthesis constraint solving |
| MSCCL Runtime | Latest | Custom collective communication library |
| inspector-topo | Latest | Hardware topology detection |

The development stack integrates multiple external systems through specific version requirements and custom patches.

Sources: [dockerfiles/Dockerfile:32-97]()

## Testing Framework

The testing framework validates both the MSCCLang language constructs and the algorithm synthesis capabilities. Tests are organized around core functionality areas and use pytest as the test runner.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Categories"
        LANG_TESTS["Language Tests<br/>test_language.py"]
        COLLECTIVE_TESTS["Collective Tests<br/>Send, Reduce, AllGather"]
        ROUTINE_TESTS["Routine Tests<br/>allgather_ring_inplace"]
        INSTRUCTION_TESTS["Instruction Tests<br/>test_instruction_fusion"]
    end
    
    subgraph "Test Infrastructure"
        PYTEST["pytest Framework"]
        CUSTOM_COLLECTIVES["Custom Test Collectives<br/>Send, Reduce classes"]
        ASSERTIONS["Check() Assertions<br/>Buffer validation"]
    end
    
    subgraph "Core Components Under Test"
        MSCCL_PROGRAM["MSCCLProgram Context"]
        TOPOLOGIES["Topology Objects<br/>line(), fully_connected()"]
        BUFFERS["Buffer Management<br/>input, output, scratch"]
        OPERATIONS["Operations<br/>copy(), reduce()"]
    end
    
    LANG_TESTS --> PYTEST
    COLLECTIVE_TESTS --> CUSTOM_COLLECTIVES
    ROUTINE_TESTS --> ASSERTIONS
    INSTRUCTION_TESTS --> MSCCL_PROGRAM
    
    PYTEST --> MSCCL_PROGRAM
    CUSTOM_COLLECTIVES --> TOPOLOGIES
    ASSERTIONS --> BUFFERS
    MSCCL_PROGRAM --> OPERATIONS
```

### Custom Test Collectives

The test suite defines specialized collective classes that inherit from the base `Collective` class to test specific behaviors:

**Send Collective**: Tests basic data movement from rank 0 to rank 2, validating that chunks are correctly transferred between buffers.

**Reduce Collective**: Tests reduction operations where multiple ranks contribute data that gets aggregated on a target rank.

These test collectives implement two key methods:
- `init_buffers()`: Sets up initial data distribution
- `check()`: Validates final state correctness

Sources: [tests/test_language.py:12-69]()

### Test Function Categories

| Test Category | Functions | Purpose |
|---------------|-----------|---------|
| Basic Operations | `test_send()`, `test_reduce()` | Core copy and reduce functionality |
| Local Operations | `test_local_copy()`, `test_local_reduce()` | Same-rank operations |
| Collectives | `test_allgather()`, `test_allreduce()`, `test_alltoall()` | Standard collective patterns |
| Advanced Features | `test_instruction_fusion()`, `test_replication()` | Optimization features |
| Error Handling | `test_illegal_tb_assignment()` | Validation and error cases |

### Running Tests

The test framework uses pytest with custom assertions through the `Check()` function, which validates that the collective postconditions are satisfied:

```python
with MSCCLProgram("test_name", topology, collective, instances):
    # Define algorithm operations
    chunk(0, Buffer.input, 0).copy(1, Buffer.output, 0)
    assert Check()  # Validates correctness
```

Sources: [tests/test_language.py:71-92]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant TEST as "Test Function"
    participant COLLECTIVE as "Custom Collective"
    participant PROGRAM as "MSCCLProgram"
    participant CHECK as "Check() Function"
    
    TEST->>COLLECTIVE: init_buffers()
    COLLECTIVE->>TEST: Initial buffer state
    TEST->>PROGRAM: Create MSCCLProgram context
    TEST->>PROGRAM: Define operations (copy, reduce)
    TEST->>CHECK: assert Check()
    CHECK->>COLLECTIVE: call check(prog)
    COLLECTIVE->>CHECK: validation result
    CHECK->>TEST: assertion pass/fail
```

The test execution validates both the operational semantics and the final correctness of algorithms defined using MSCCLang.

Sources: [tests/test_language.py:78-80](), [tests/test_language.py:89-92]()

## Development Workflows

### Interactive Development

The project supports interactive development through Jupyter notebooks, enabling algorithm exploration and performance analysis:

```mermaid
graph LR
    subgraph "Development Tools"
        JUPYTER["Jupyter Notebooks<br/>*.ipynb files"]
        CLI["msccl CLI<br/>Command-line tools"]
        PYTHON["Python Scripts<br/>Direct API usage"]
    end
    
    subgraph "Development Activities"
        ALGO_DEV["Algorithm Development<br/>MSCCLang programming"]
        PERF_ANALYSIS["Performance Analysis<br/>solve_all_latency_bandwidth_tradeoffs"]
        SYNTHESIS["Algorithm Synthesis<br/>Z3 solver integration"]
    end
    
    subgraph "Validation"
        TESTING["Test Execution<br/>pytest test_language.py"]
        CORRECTNESS["Correctness Checking<br/>Check() assertions"]
        XML_GEN["XML Generation<br/>NCCL compatibility"]
    end
    
    JUPYTER --> ALGO_DEV
    CLI --> SYNTHESIS
    PYTHON --> PERF_ANALYSIS
    
    ALGO_DEV --> TESTING
    PERF_ANALYSIS --> CORRECTNESS
    SYNTHESIS --> XML_GEN
```

### Algorithm Development Cycle

The typical development workflow involves:

1. **Algorithm Definition**: Using MSCCLProgram context manager to define collective operations
2. **Topology Setup**: Configuring network topology (DGX1, fully connected, custom)
3. **Validation**: Running correctness checks and performance analysis
4. **Optimization**: Tuning parameters like chunk size, steps, and rounds

Sources: [examples/dgx1_allgather.ipynb:30-51](), [examples/dgx1_allgather.ipynb:125-164]()

### Performance Analysis Tools

The development environment includes sophisticated performance analysis capabilities:

- **Algorithm Synthesis**: Automated generation using Z3 constraint solver
- **Pareto Optimization**: Filtering non-optimal algorithms
- **Trade-off Analysis**: Balancing latency vs bandwidth efficiency

Performance analysis functions like `solve_all_latency_bandwidth_tradeoffs()` systematically explore the algorithm design space to find optimal solutions for different input sizes.

Sources: [examples/dgx1_allgather.ipynb:274-276](), [examples/dgx1_allgather.ipynb:297-299]()

---

