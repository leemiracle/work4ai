<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/tiny-cuda-nn · page 7 Building & Deployment · fetched 2026-11-17 -->

# Building & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [dependencies/cuda-cmake-github-actions/LICENSE](dependencies/cuda-cmake-github-actions/LICENSE)
- [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh](dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh)
- [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1](dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/optimizer.cu](src/optimizer.cu)

</details>



This document provides comprehensive instructions on building Tiny-CUDA-NN from source and deploying it in various environments. It covers build system requirements, CUDA compatibility considerations, platform-specific instructions, and CI integration. For using the library API after building, see [API & Integration](#6).

## 1. Build System Requirements

Before building Tiny-CUDA-NN, ensure your system meets the following requirements:

### Prerequisites

- **CMake**: Version 3.18 or higher
- **CUDA Toolkit**: Version 10.2 or higher
- **C++ Compiler**: Supporting C++14 standard
- **Git**: For cloning the repository with submodules

### Supported Platforms

Tiny-CUDA-NN has been tested on the following platforms:

| Platform | Tested Versions | Notes |
|----------|----------------|-------|
| Ubuntu | 20.04, 22.04, 24.04 | Primary development platform |
| Windows | 2019, 2025 | Using Visual Studio 2019 or 2022 |

Sources: [.github/workflows/main.yml:12-136](), [CMakeLists.txt:23-30]()

## 2. CUDA Compatibility

### CUDA Version Requirements

Tiny-CUDA-NN requires CUDA 10.2 or higher. Different CUDA versions support different GPU architectures:

```mermaid
flowchart TD
    subgraph "CUDA Version Compatibility"
        cuda10.2["CUDA 10.2+"]
        cuda11.0["CUDA 11.0+"]
        cuda11.1["CUDA 11.1+"]
        cuda11.8["CUDA 11.8+"]
        cuda12.0["CUDA 12.0+"]
    end
    
    subgraph "GPU Architecture Support"
        sm37["Compute 37 (Kepler)"]
        sm53["Compute 53 (Maxwell)"]
        sm61["Compute 61 (Pascal)"]
        sm70["Compute 70 (Volta)"]
        sm75["Compute 75 (Turing)"]
        sm80["Compute 80 (Ampere)"]
        sm86["Compute 86 (Ampere)"]
        sm89["Compute 89 (Ada Lovelace)"]
        sm90["Compute 90 (Hopper)"]
    end

    cuda10.2 --> sm37
    cuda10.2 --> sm53
    cuda10.2 --> sm61
    cuda10.2 --> sm70
    cuda10.2 --> sm75
    
    cuda11.0 --> sm80
    cuda11.1 --> sm86
    cuda11.8 --> sm89
    cuda12.0 --> sm90
    
    style cuda10.2 stroke-width:2px
    style cuda12.0 stroke-width:2px
```

Sources: [CMakeLists.txt:143-151]()

### GPU Architecture Considerations

The library automatically detects GPU architectures during the build process. Notable considerations:

- **Fully Fused MLPs**: GPU architectures above 70 (Turing and newer) support fully fused MLPs, which offer superior performance. Lower architectures fall back to CUTLASS MLPs.
- **CUDA 12.0 and later**: Only support compute capability 50 and higher.

Sources: [CMakeLists.txt:198-199](), [CMakeLists.txt:153-157]()

## 3. Building the Library

### Obtaining the Source Code

Clone the repository with submodules:

```bash
git clone --recursive https://github.com/NVlabs/tiny-cuda-nn.git
cd tiny-cuda-nn
```

If you forgot the `--recursive` flag, you can initialize submodules separately:

```bash
git submodule update --init --recursive
```

Sources: [CMakeLists.txt:48-53]()

### Build System Overview

```mermaid
flowchart TD
    subgraph "Build Process"
        direction TB
        cmake["CMake Configuration"]
        detect["GPU Architecture Detection"]
        src["Source Files Compilation"]
        lib["Static Library Generation"]
        examples["Optional Examples Build"]
        benchmark["Optional Benchmark Build"]
    end
    
    subgraph "Configuration Options"
        direction TB
        option1["TCNN_BUILD_BENCHMARK (ON)"]
        option2["TCNN_BUILD_EXAMPLES (ON)"]
        option3["TCNN_ALLOW_CUBLAS_CUSOLVER (OFF)"]
        option4["TCNN_CUDA_ARCHITECTURES (Auto)"]
    end
    
    subgraph "Dependencies"
        fmt["fmt Library"]
        cutlass["CUTLASS Library"]
    end

    cmake --> detect
    detect --> src
    src --> lib
    lib --> examples
    lib --> benchmark
    
    option1 --> cmake
    option2 --> cmake
    option3 --> cmake
    option4 --> cmake
    
    fmt --> lib
    cutlass --> lib
```

Sources: [CMakeLists.txt:32-35](), [CMakeLists.txt:237-286]()

### CMake Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| `TCNN_BUILD_BENCHMARK` | ON | Build the benchmarking application |
| `TCNN_BUILD_EXAMPLES` | ON | Build example applications |
| `TCNN_ALLOW_CUBLAS_CUSOLVER` | OFF | Enable cuBLAS/cuSolver support (needed for Shampoo optimizer) |
| `TCNN_CUDA_ARCHITECTURES` | Auto-detected | Manually specify GPU architectures to target |

Sources: [CMakeLists.txt:32-35]()

### Basic Build Commands

#### Linux

```bash
mkdir build
cd build
cmake ..
make -j
```

#### Windows

```bash
mkdir build
cd build
cmake .. -G "Visual Studio 17 2022" -A x64
cmake --build . --config Release
```

Sources: [.github/workflows/main.yml:69-73](), [.github/workflows/main.yml:132-135]()

## 4. Platform-Specific Considerations

### Linux

The build has been tested on Ubuntu 20.04, 22.04, and 24.04. The CUDA installation method depends on your distribution:

```bash
# Example for Ubuntu (replace XX.X with your CUDA version)
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2004/x86_64/cuda-keyring_1.1-1_all.deb
sudo dpkg -i cuda-keyring_1.1-1_all.deb
sudo apt-get update
sudo apt-get install -y cuda-toolkit-XX-X
```

Sources: [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh:70-94]()

### Windows

Windows builds are supported with Visual Studio 2019 and 2022. There are CUDA version compatibility requirements:

| Visual Studio Version | Minimum CUDA Version |
|-----------------------|----------------------|
| Visual Studio 2019 | CUDA 10.1 |
| Visual Studio 2017 | CUDA 10.0 |
| Visual Studio 2015 | CUDA 8.0 |

For installation, download the CUDA network installer from NVIDIA's website for your specific version.

Sources: [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1:36-40]()

## 5. Advanced Configuration

### Manual CUDA Architecture Selection

By default, the build system detects your GPU's architecture and targets it. You can manually specify architectures:

```bash
# Option 1: CMake command line
cmake .. -DTCNN_CUDA_ARCHITECTURES="75;86"

# Option 2: Environment variable
export TCNN_CUDA_ARCHITECTURES="75;86"
cmake ..
```

This is useful when:
- Building for deployment on different GPUs than your build machine
- Testing compatibility with specific architectures
- Optimizing for a specific target GPU

Sources: [CMakeLists.txt:130-139]()

### Optional Features

#### Shampoo Optimizer

To enable the Shampoo optimizer, build with the `TCNN_ALLOW_CUBLAS_CUSOLVER` option:

```bash
cmake .. -DTCNN_ALLOW_CUBLAS_CUSOLVER=ON
```

This requires CUDA 11.0 or higher and will link against cuBLAS and cuSOLVER.

Sources: [CMakeLists.txt:34](), [src/optimizer.cu:42-44](), [CMakeLists.txt:207-212]()

## 6. Continuous Integration

Tiny-CUDA-NN uses GitHub Actions for CI, testing multiple configurations:

```mermaid
flowchart LR
    subgraph "CI Testing Matrix"
        subgraph "Linux Tests"
            ubuntu2404["Ubuntu 24.04"]
            ubuntu2204["Ubuntu 22.04"]
            ubuntu2004["Ubuntu 20.04"]
        end
        
        subgraph "Windows Tests"
            win2025["Windows 2025"]
            win2019["Windows 2019"]
        end
        
        subgraph "CUDA Versions"
            cuda128["CUDA 12.8"]
            cuda126["CUDA 12.6"]
            cuda125["CUDA 12.5"]
            cuda118["CUDA 11.8"]
            cuda117["CUDA 11.7"]
            cuda113["CUDA 11.3"]
        end
        
        subgraph "GPU Architectures"
            arch120["Compute 120"]
            arch100["Compute 100"]
            arch89["Compute 89"]
            arch86["Compute 86"]
            arch75["Compute 75"]
            arch70["Compute 70"]
            arch61["Compute 61"]
            arch53["Compute 53"]
            arch37["Compute 37"]
        end
    end
```

The CI workflow verifies that the library builds correctly across various operating systems, CUDA versions, and GPU architectures. You can use it as a reference for compatible configurations.

Sources: [.github/workflows/main.yml:16-116]()

## 7. Troubleshooting

### Common Build Issues

| Issue | Solution |
|-------|----------|
| Missing CUDA | Ensure CUDA is installed and in PATH |
| Submodule errors | Run `git submodule update --init --recursive` |
| CPU-only build failure | This library requires CUDA - it cannot be built for CPU-only usage |
| GPU architecture not supported | Use a supported CUDA version for your GPU architecture |
| Shampoo optimizer unavailable | Build with `-DTCNN_ALLOW_CUBLAS_CUSOLVER=ON` |

### Verifying Your Build

After building, verify the library by running one of the examples:

```bash
# Run the image learning example (if built)
./imgui_test
```

Sources: [CMakeLists.txt:282-286]()

## 8. Deployment Considerations

When deploying applications that use Tiny-CUDA-NN:

1. **Runtime CUDA Dependencies**: Ensure target systems have the appropriate CUDA runtime libraries installed
2. **GPU Architecture Compatibility**: Build for architectures compatible with deployment targets
3. **Integration Options**:
   - Use as a static library in C++ applications
   - Use through the PyTorch bindings (see [PyTorch Integration](#6.3))

Sources: [CMakeLists.txt:269-279]()

---

