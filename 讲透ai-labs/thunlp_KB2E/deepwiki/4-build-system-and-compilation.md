<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/KB2E · page 4 Build System and Compilation · fetched 2026-11-19 -->

# Build System and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CTransR/makefile](CTransR/makefile)
- [PTransE/PTransE_RNN/makefile](PTransE/PTransE_RNN/makefile)
- [PTransE/PTransE_add/makefile](PTransE/PTransE_add/makefile)
- [PTransE/PTransE_mul/makefile](PTransE/PTransE_mul/makefile)
- [PTransE/makefile](PTransE/makefile)

</details>



This document covers the makefile-based build system used throughout the KB2E repository to compile the various knowledge graph embedding model implementations. The build system orchestrates compilation of training and testing executables for all model variants including TransE, TransH, TransR, CTransR, and PTransE models.

For information about the individual model architectures and their implementations, see [Knowledge Graph Embedding Models](#2). For details about the path processing pipeline that some build targets depend on, see [Path Processing Pipeline](#3.1).

## Build System Overview

The KB2E repository uses a hierarchical makefile-based build system that mirrors the modular structure of the codebase. The build system is designed to compile C++ implementations of multiple knowledge graph embedding models, each with their own training and testing components.

### Hierarchical Build Structure

The build system follows a top-down approach where a root makefile delegates compilation tasks to model-specific makefiles in subdirectories.

```mermaid
graph TD
    Root["PTransE/makefile<br/>Top-Level Build Orchestrator"] --> CTransR["CTransR/makefile<br/>Clustered TransR Build"]
    Root --> TransR["TransR/makefile<br/>TransR Build"]
    Root --> TransE["TransE/makefile<br/>TransE Build"]
    Root --> Cluster["cluster/makefile<br/>Clustering Utilities"]
    
    subgraph "PTransE Variants"
        PTransE_add["PTransE_add/makefile"]
        PTransE_mul["PTransE_mul/makefile"] 
        PTransE_RNN["PTransE_RNN/makefile"]
    end
    
    CTransR --> CTransR_Train["Train_CTransR"]
    CTransR --> CTransR_Test["Test_CTransR"]
    
    PTransE_add --> Add_Train["Train_TransE<br/>Train_TransE_path<br/>Train_TransE_RNN"]
    PTransE_add --> Add_Test["Test_TransE<br/>Test_TransE_path"]
    
    PTransE_mul --> Mul_Train["Train_TransE<br/>Train_TransE_path<br/>Train_TransE_RNN"]
    PTransE_mul --> Mul_Test["Test_TransE<br/>Test_TransE_path"]
    
    PTransE_RNN --> RNN_Train["Train_TransE<br/>Train_TransE_path<br/>Train_TransE_RNN"]
    PTransE_RNN --> RNN_Test["Test_TransE<br/>Test_TransE_path"]
```

**Sources:** [PTransE/makefile:1-6](), [CTransR/makefile:1-6](), [PTransE/PTransE_add/makefile:1-12](), [PTransE/PTransE_mul/makefile:1-12](), [PTransE/PTransE_RNN/makefile:1-12]()

## Top-Level Build Orchestration

The primary build coordination is handled by the root makefile located at [PTransE/makefile:1-6](). This makefile uses recursive make calls to build components across multiple subdirectories.

### Build Targets and Directory Structure

```mermaid
graph LR
    subgraph "make all"
        A["make -C CTransR"] --> B["CTransR/Train_CTransR<br/>CTransR/Test_CTransR"]
        C["make -C TransR"] --> D["TransR Build Outputs"]
        E["make -C TransE"] --> F["TransE Build Outputs"] 
        G["make -C cluster"] --> H["cluster/generate"]
    end
```

The top-level `all` target executes the following commands in sequence:
- `make -C CTransR` - Builds clustered TransR components
- `make -C TransR` - Builds TransR model components  
- `make -C TransE` - Builds basic TransE model components
- `make -C cluster` - Builds clustering utility executables

**Sources:** [PTransE/makefile:2-5]()

## Model-Specific Build Targets

### CTransR Build Configuration

The CTransR model has a simplified build structure with two primary targets:

| Target | Source File | Output Executable | Purpose |
|--------|-------------|-------------------|---------|
| `train_CTransR` | `Train_CTransR.cpp` | `Train_CTransR` | Training executable |
| `test_CTransR` | `Test_CTransR.cpp` | `Test_CTransR` | Testing/evaluation executable |

**Sources:** [CTransR/makefile:1-5]()

### PTransE Variant Build Patterns

All three PTransE variants (`PTransE_add`, `PTransE_mul`, `PTransE_RNN`) share an identical makefile structure with the following targets:

```mermaid
graph TD
    subgraph "PTransE Build Targets"
        All["all: train test"] --> Train["train target"]
        All --> Test["test target"]
        
        Train --> TrainTransE["Train_TransE.cpp → Train_TransE"]
        TrainPath["train_path target"] --> TrainTransEPath["Train_TransE_path.cpp → Train_TransE_path"]
        TrainRNN["train_RNN target"] --> TrainTransERNN["Train_TransE_RNN.cpp → Train_TransE_RNN"]
        
        Test --> TestTransE["Test_TransE.cpp → Test_TransE"]
        TestPath["test_path target"] --> TestTransEPath["Test_TransE_path.cpp → Test_TransE_path"]
    end
```

#### Common PTransE Build Targets

| Target | Source File | Output Executable | Description |
|--------|-------------|-------------------|-------------|
| `train` | `Train_TransE.cpp` | `Train_TransE` | Basic TransE training |
| `test` | `Test_TransE.cpp` | `Test_TransE` | Basic TransE testing |
| `train_path` | `Train_TransE_path.cpp` | `Train_TransE_path` | Path-enhanced training |
| `train_RNN` | `Train_TransE_RNN.cpp` | `Train_TransE_RNN` | RNN-based path training |
| `test_path` | `Test_TransE_path.cpp` | `Test_TransE_path` | Path-enhanced testing |

**Sources:** [PTransE/PTransE_add/makefile:1-12](), [PTransE/PTransE_mul/makefile:1-12](), [PTransE/PTransE_RNN/makefile:1-12]()

## Compilation Configuration

### Compiler and Optimization Settings

All makefiles in the build system use consistent compilation configuration:

- **Compiler:** `g++` (GNU C++ compiler)
- **Optimization Level:** `-O2` (moderate optimization for performance)
- **No additional flags:** The build system uses minimal compiler flags, relying on default C++ standard and linking behavior

### Compilation Command Pattern

The standard compilation pattern used across all makefiles follows this template:
```bash
g++ [source_file].cpp -o [executable_name] -O2
```

For example, the CTransR training executable is compiled with:
```bash
g++ Train_CTransR.cpp -o Train_CTransR -O2
```

**Sources:** [CTransR/makefile:3](), [PTransE/PTransE_add/makefile:3](), [PTransE/PTransE_mul/makefile:3](), [PTransE/PTransE_RNN/makefile:3]()

## Build Dependencies and Execution

### Build System Execution Flow

```mermaid
graph TD
    subgraph "Build Execution"
        Start["make all"] --> Root["PTransE/makefile"]
        Root --> CTransR_Dir["cd CTransR && make"]
        Root --> TransR_Dir["cd TransR && make"]  
        Root --> TransE_Dir["cd TransE && make"]
        Root --> Cluster_Dir["cd cluster && make"]
        
        CTransR_Dir --> CTransR_Compile["g++ Train_CTransR.cpp -o Train_CTransR -O2<br/>g++ Test_CTransR.cpp -o Test_CTransR -O2"]
        
        subgraph "PTransE Variants (Parallel)"
            PTransE_Add["PTransE_add/make all"]
            PTransE_Mul["PTransE_mul/make all"] 
            PTransE_RNN["PTransE_RNN/make all"]
        end
        
        PTransE_Add --> Add_Compile["g++ Train_TransE.cpp -o Train_TransE -O2<br/>g++ Test_TransE.cpp -o Test_TransE -O2"]
    end
```

### Build Target Dependencies

The build system has minimal internal dependencies:
- Each makefile can be executed independently
- No cross-directory compilation dependencies exist
- Model executables depend only on their corresponding source files
- The `all` target in subdirectory makefiles typically depends on `train` and `test` targets

**Sources:** [PTransE/makefile:1-6](), [PTransE/PTransE_add/makefile:1](), [CTransR/makefile:1]()

---

