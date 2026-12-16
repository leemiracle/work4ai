<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/inter-operator-scheduler · page 9 Developer Guide · fetched 2026-11-22 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [experiments/latency/run_expr_batchsize.sh](experiments/latency/run_expr_batchsize.sh)
- [experiments/latency/run_expr_schedules.sh](experiments/latency/run_expr_schedules.sh)
- [experiments/latency/tvm_schedule_configs/inception_v3_None_1.log](experiments/latency/tvm_schedule_configs/inception_v3_None_1.log)
- [experiments/latency/tvm_schedule_configs/nasnet_large_None_1.log](experiments/latency/tvm_schedule_configs/nasnet_large_None_1.log)

</details>



This guide provides essential information for contributors and developers working on the IOS (Inter-Operator Scheduler) codebase. It covers project structure, development workflow, testing procedures, and debugging practices specific to the system implementation.

For information about using the IOS system as an end user, see [Getting Started](#2). For details about the core architecture components, see [Core Architecture](#3).

## Project Structure and Organization

The IOS codebase follows a structured layout that separates Python frontend code, C++ runtime implementation, experimental framework, and build configuration.

### Repository Layout

```mermaid
graph TD
    subgraph "Root Directory"
        A["LICENSE"] --> B["MIT License"]
        C[".gitignore"] --> D["Build artifacts<br/>Python bytecode<br/>IDE files"]
    end
    
    subgraph "Source Code Organization"
        E["python/"] --> F["Python IR System<br/>Model definitions<br/>Optimization engine"]
        G["src/"] --> H["C++ runtime<br/>CUDA kernels<br/>cuDNN integration"]
        I["include/"] --> J["Public C++ headers<br/>API definitions"]
    end
    
    subgraph "Build and Configuration"
        K["CMakeLists.txt"] --> L["Main build script<br/>Dependency detection"]
        M["config.cmake"] --> N["Hardware configuration<br/>Feature flags"]
        O["cmake/"] --> P["Custom CMake modules<br/>FindCUDA.cmake"]
    end
    
    subgraph "Experimental Framework"
        Q["experiments/"] --> R["Latency benchmarks<br/>Utilization analysis<br/>Framework comparisons"]
        S["experiments/latency/"] --> T["Performance evaluation<br/>Schedule comparison<br/>Batch size studies"]
    end
```

**Sources:** [.gitignore:1-138](), [LICENSE:1-22]()

### Development Dependencies

The project requires specific development tools and libraries for building and testing:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| CMake | Build system | [CMakeLists.txt]() |
| CUDA Toolkit | GPU computation | [FindCUDA.cmake]() |
| cuDNN | Neural network primitives | [config.cmake]() |
| TensorRT | Framework integration | [config.cmake]() |
| Python 3.x | Frontend and scripting | [.gitignore:11-135]() |

**Sources:** [.gitignore:11-135]()

## Development Workflow

The development process involves building both Python and C++ components, running experiments, and validating performance improvements.

### Build Process Workflow

```mermaid
flowchart LR
    subgraph "Configuration Phase"
        A["config.cmake"] --> B["Hardware Detection"]
        B --> C["Feature Flags<br/>USE_CUDA<br/>USE_TRT<br/>USE_TENSOR_CORE"]
    end
    
    subgraph "Build Phase"
        C --> D["CMakeLists.txt"]
        D --> E["FindCUDA.cmake<br/>Library Detection"]
        E --> F["Compile C++ Sources<br/>src/ios/<br/>src/trt/"]
        F --> G["Link Shared Libraries<br/>libios_runtime.so<br/>libtrt_runtime.so"]
    end
    
    subgraph "Python Integration"
        G --> H["ctypes Bindings"]
        H --> I["Python Package<br/>python/ios/"]
        I --> J["Development Install<br/>pip install -e ."]
    end
    
    subgraph "Validation"
        J --> K["Unit Tests"]
        K --> L["Experiment Scripts<br/>experiments/latency/"]
        L --> M["Performance Validation"]
    end
```

**Sources:** [.gitignore:19-38](), [.gitignore:133-138]()

### Experimental Development Cycle

The project includes a comprehensive experimental framework for validating optimizations and comparing against other frameworks.

```mermaid
graph TB
    subgraph "Experiment Design"
        A["run_expr_schedules.sh"] --> B["Schedule Comparison<br/>sequential, greedy<br/>dp_merge, dp_parallel<br/>dp_parallel_merge"]
        C["run_expr_batchsize.sh"] --> D["Batch Size Analysis<br/>1, 16, 32, 64, 128"]
    end
    
    subgraph "Model Testing"
        E["Model Selection"] --> F["inception_v3<br/>randwire<br/>nasnet<br/>squeezenet"]
        F --> G["TVM Configuration<br/>*.log files"]
        G --> H["Schedule Tuning<br/>Auto-tuning results"]
    end
    
    subgraph "Execution Pipeline"
        B --> I["main.py"]
        D --> I
        I --> J["Performance Collection<br/>Latency measurement<br/>GPU utilization"]
        J --> K["Result Analysis<br/>outputs/ directory<br/>summary files"]
    end
    
    subgraph "Validation"
        K --> L["Framework Comparison<br/>TRT, TVM, TASO"]
        L --> M["Performance Regression<br/>Detection"]
        M --> N["CI/CD Integration"]
    end
```

**Sources:** [experiments/latency/run_expr_schedules.sh:1-18](), [experiments/latency/run_expr_batchsize.sh:1-18]()

## Code Organization and Development Patterns

### Python Package Structure

The Python frontend follows a modular design with clear separation between IR definition, optimization, and runtime integration.

```mermaid
graph TD
    subgraph "ios Python Package"
        A["__init__.py"] --> B["Public API<br/>placeholder()<br/>conv2d()<br/>pool2d()"]
        C["ir.py"] --> D["Intermediate Representation<br/>Graph, Block, Node<br/>Value definitions"]
        E["optimizer.py"] --> F["Dynamic Programming<br/>Schedule generation<br/>Cost model integration"]
        G["cost_model.py"] --> H["IOSCostModel<br/>RandomCostModel<br/>Hardware profiling"]
    end
    
    subgraph "Model Definitions"
        I["models/"] --> J["common.py<br/>Shared utilities<br/>Layer definitions"]
        J --> K["ResNet<br/>RandWire<br/>NASNet<br/>SqueezeNet"]
    end
    
    subgraph "Runtime Integration"
        L["contrib/"] --> M["ios_runtime.py<br/>ctypes interface"]
        M --> N["trt_runtime.py<br/>TensorRT bridge"]
        N --> O["ctypes_utils.py<br/>Shared utilities"]
    end
    
    A --> C
    A --> E
    E --> G
    M --> A
    I --> A
```

**Sources:** [.gitignore:11-14]()

### C++ Runtime Architecture

The C++ runtime implements GPU execution with CUDA kernels and cuDNN integration.

```mermaid
graph TB
    subgraph "Core Runtime"
        A["ios_runtime.cu"] --> B["Graph Execution<br/>Scheduling<br/>Memory management"]
        C["ops.cu"] --> D["CUDA Kernels<br/>Convolution<br/>Pooling<br/>Activation"]
        E["profile.cu"] --> F["CUPTI Integration<br/>Performance metrics<br/>Utilization tracking"]
    end
    
    subgraph "TensorRT Integration"
        G["trt_runtime/"] --> H["TensorRT Bridge<br/>Engine creation<br/>Inference execution"]
        H --> I["Framework comparison<br/>Baseline performance"]
    end
    
    subgraph "Shared Infrastructure"
        J["utils/"] --> K["Memory utilities<br/>Error handling<br/>Debug support"]
        K --> L["Profiling helpers<br/>Timer utilities"]
    end
    
    B --> C
    B --> E
    B --> K
    H --> K
    C --> F
```

**Sources:** [.gitignore:17]()

## Testing and Validation Framework

### Experiment Execution

The experimental framework provides systematic performance evaluation across different models, batch sizes, and optimization strategies.

#### Schedule Comparison Testing

The schedule comparison experiments evaluate different optimization strategies:

```bash
# From run_expr_schedules.sh
models="inception_v3 randwire nasnet squeezenet"
opt_types="sequential greedy dp_merge dp_parallel dp_parallel_merge"
```

Each experiment combination is executed with:
- Model specification (`--model`)
- Batch size (`--bs`)
- Optimization type (`--opt_type`)
- Device target (`--device v100`)
- Experiment name (`--ename schedule`)

**Sources:** [experiments/latency/run_expr_schedules.sh:2-3]()

#### Batch Size Analysis

The batch size experiments focus on scalability analysis:

```bash
# From run_expr_batchsize.sh
models="inception_v3"
opt_types="sequential trt dp_parallel_merge"
# Batch sizes: 1 16 32 64 128
```

This provides insights into:
- Memory scaling behavior
- Throughput optimization
- Framework comparison at different scales

**Sources:** [experiments/latency/run_expr_batchsize.sh:2-3]()

### TVM Integration and Auto-tuning

The project includes extensive TVM configuration files that store auto-tuned schedules for different operations and models.

| Model | Configuration File | Operations Covered |
|-------|-------------------|-------------------|
| NASNet Large | `nasnet_large_None_1.log` | Depthwise conv, standard conv |
| Inception v3 | `inception_v3_None_1.log` | Multi-scale convolutions |

Each log entry contains:
- Operator configuration (`topi_nn_conv2d`, `topi_nn_depthwise_conv2d_nchw`)
- Tensor shapes and data types
- Tiling strategies (`tile_f`, `tile_y`, `tile_x`, `tile_rc`)
- Unrolling parameters (`auto_unroll_max_step`, `unroll_explicit`)
- Performance results and validation scores

**Sources:** [experiments/latency/tvm_schedule_configs/nasnet_large_None_1.log:1-52](), [experiments/latency/tvm_schedule_configs/inception_v3_None_1.log:1-44]()

## Development Environment Setup

### Build Configuration

The build system supports multiple hardware configurations and optional features:

```cmake
# Key configuration options in config.cmake
set(USE_CUDA ON)           # Enable CUDA support
set(USE_TRT ON)            # Enable TensorRT integration
set(USE_TENSOR_CORE ON)    # Enable Tensor Core usage
set(FLOAT32 ON)            # Enable FP32 precision
set(FLOAT16 OFF)           # Disable FP16 precision
set(INT8 OFF)              # Disable INT8 quantization
```

### Ignored Files and Build Artifacts

The development environment excludes specific files from version control:

| Category | Pattern | Purpose |
|----------|---------|---------|
| Build outputs | `build/`, `cmake-build-debug/` | Compiled binaries |
| Python bytecode | `__pycache__/`, `*.py[cod]` | Runtime artifacts |
| Shared libraries | `*.so` | Native libraries |
| IDE files | `.vscode`, `.idea/` | Editor configuration |
| Experiment outputs | `**/outputs`, `**/*_ignore` | Result files |

**Sources:** [.gitignore:1-138]()

## Debugging and Profiling

### GPU Profiling Integration

The system includes CUPTI integration for detailed GPU performance analysis:

```cpp
// profile.cu provides:
// - Kernel execution timing
// - Memory transfer profiling  
// - GPU utilization metrics
// - Active warp tracking
```

### Experiment Result Analysis

Experiment scripts generate summary files for performance analysis:

```bash
# From experiment scripts
echo "Summaries: "
cat $(find outputs/. | grep "summary" | grep "$ename")
```

Results include:
- Latency measurements across different configurations
- Framework comparison metrics
- GPU utilization statistics
- Memory usage patterns

**Sources:** [experiments/latency/run_expr_schedules.sh:16-17](), [experiments/latency/run_expr_batchsize.sh:16-17]()

## Contributing Guidelines

### Code Organization Principles

1. **Separation of Concerns**: Python frontend handles graph construction and optimization, C++ runtime handles execution
2. **Modular Design**: Clear interfaces between IR system, optimizer, and runtime
3. **Comprehensive Testing**: Experimental framework validates all changes
4. **Performance Focus**: All modifications must demonstrate performance improvements

### Development Workflow

1. **Environment Setup**: Configure build system with appropriate hardware flags
2. **Code Changes**: Implement modifications in appropriate language layer
3. **Build Validation**: Ensure clean compilation of both Python and C++ components
4. **Experimental Validation**: Run relevant experiment scripts to validate performance
5. **Result Analysis**: Compare against baseline performance metrics

### File Organization Standards

- Python modules in `python/` directory with clear API boundaries
- C++ implementation in `src/` with public headers in `include/`
- Experimental scripts in `experiments/` with consistent naming conventions
- Build configuration centralized in root-level CMake files

**Sources:** [.gitignore:1-138](), [LICENSE:1-22]()