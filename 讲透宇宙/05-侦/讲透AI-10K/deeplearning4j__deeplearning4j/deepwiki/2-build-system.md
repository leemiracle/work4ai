<!-- source: DeepWiki mcp.deepwiki.com · repo deeplearning4j/deeplearning4j · page 2 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-deploy-android-arm64.yml](.github/workflows/build-deploy-android-arm64.yml)
- [.github/workflows/build-deploy-android-x86_64.yml](.github/workflows/build-deploy-android-x86_64.yml)
- [.github/workflows/build-deploy-cross-platform.yml](.github/workflows/build-deploy-cross-platform.yml)
- [.github/workflows/build-deploy-linux-arm64.yml](.github/workflows/build-deploy-linux-arm64.yml)
- [.github/workflows/build-deploy-linux-x86_64.yml](.github/workflows/build-deploy-linux-x86_64.yml)
- [.github/workflows/build-deploy-mac.yml](.github/workflows/build-deploy-mac.yml)
- [.github/workflows/build-deploy-windows.yml](.github/workflows/build-deploy-windows.yml)
- [ADRs/0032- CPP Debugging.md](ADRs/0032- CPP Debugging.md)
- [change-cuda-versions.sh](change-cuda-versions.sh)
- [codegen/blas-lapack-generator/pom.xml](codegen/blas-lapack-generator/pom.xml)
- [contrib/blas-lapack-generator/pom.xml](contrib/blas-lapack-generator/pom.xml)
- [libnd4j/CMakeLists.txt](libnd4j/CMakeLists.txt)
- [libnd4j/CMakePresets.json](libnd4j/CMakePresets.json)
- [libnd4j/buildnativeoperations.sh](libnd4j/buildnativeoperations.sh)
- [libnd4j/include/build_info.cpp](libnd4j/include/build_info.cpp)
- [libnd4j/include/config.h.in](libnd4j/include/config.h.in)
- [libnd4j/include/exceptions/impl/graph_exception.cpp](libnd4j/include/exceptions/impl/graph_exception.cpp)
- [libnd4j/include/helpers/shape.h](libnd4j/include/helpers/shape.h)
- [libnd4j/include/math/platformmath.h](libnd4j/include/math/platformmath.h)
- [libnd4j/include/math/templatemath.h](libnd4j/include/math/templatemath.h)
- [libnd4j/include/ops/declarable/generic/shape/shape.cpp](libnd4j/include/ops/declarable/generic/shape/shape.cpp)
- [libnd4j/include/types/types.h](libnd4j/include/types/types.h)
- [libnd4j/pi_build.sh](libnd4j/pi_build.sh)
- [libnd4j/pom.xml](libnd4j/pom.xml)
- [libnd4j/tests_cpu/layers_tests/CMakeLists.txt](libnd4j/tests_cpu/layers_tests/CMakeLists.txt)
- [libnd4j/tests_cpu/libnd4j_tests/CMakeLists.txt](libnd4j/tests_cpu/libnd4j_tests/CMakeLists.txt)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-platform/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-platform/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-preset/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-preset/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native-preset/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native-preset/pom.xml)
- [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml)
- [nd4j/nd4j-common/pom.xml](nd4j/nd4j-common/pom.xml)
- [nd4j/nd4j-onnxruntime/pom.xml](nd4j/nd4j-onnxruntime/pom.xml)
- [nd4j/nd4j-tensorflow-lite/pom.xml](nd4j/nd4j-tensorflow-lite/pom.xml)
- [nd4j/nd4j-tvm/pom.xml](nd4j/nd4j-tvm/pom.xml)
- [pom.xml](pom.xml)
- [release-specified-component.sh](release-specified-component.sh)

</details>



The DeepLearning4J (DL4J) build system is responsible for compiling and packaging the entire codebase, including both JVM components and native C++/CUDA code, across multiple platforms and hardware configurations. This document explains the architecture and components of the build system, focusing on how it manages cross-platform builds, native code compilation, and continuous integration workflows.

For information about specific components built by this system, see [Core Libraries](#3) and [Backends and Hardware Acceleration](#5).

## Overview

DeepLearning4J uses a comprehensive multi-layered build system combining Maven for JVM components with CMake for native C++/CUDA libraries. The system orchestrates builds across multiple platforms through GitHub Actions workflows and specialized build scripts.

**Key Build System Components:**

- **Maven Multi-Module Project**: Manages Java/Kotlin code, dependencies, and packaging
- **CMake Native Build**: Compiles `libnd4j` C++ library with platform-specific optimizations  
- **JavaCPP Integration**: Bridges Java and native code through automated JNI generation
- **GitHub Actions Matrix**: Parallelizes builds across platforms and configurations
- **Release Management**: Automated versioning and deployment to Maven repositories

**Supported Configurations:**

1. **Platforms**: Linux, Windows, macOS, Android, iOS
2. **Architectures**: x86_64, ARM32, ARM64, POWER
3. **Backends**: CPU (OpenBLAS), CUDA 11.x/12.x
4. **Optimizations**: AVX2, AVX512, oneDNN, ARM Compute Library

```mermaid
graph TD
    subgraph "Build System Architecture"
        RootPOM["pom.xml<br/>(Root Project)"] --> ND4JModule["nd4j module"]
        RootPOM --> DatavecModule["datavec module"] 
        RootPOM --> DL4JModule["deeplearning4j module"]
        RootPOM --> LibND4JModule["libnd4j module"]
        
        ND4JModule --> ND4JNative["nd4j-native"]
        ND4JModule --> ND4JCUDA["nd4j-cuda-12.3"]
        
        LibND4JModule --> CMakeLists["CMakeLists.txt"]
        CMakeLists --> BuildScript["buildnativeoperations.sh"]
        
        ND4JNative --> JavaCPP["javacpp-maven-plugin"]
        ND4JCUDA --> JavaCPP
        JavaCPP --> NativePresets["native-preset modules"]
        
        GitHubActions[".github/workflows/"] --> LinuxWorkflow["build-deploy-linux-x86_64.yml"]
        GitHubActions --> WindowsWorkflow["build-deploy-windows.yml"]
        GitHubActions --> MacWorkflow["build-deploy-mac.yml"]
        GitHubActions --> AndroidWorkflow["build-deploy-android-*.yml"]
        
        BuildScript --> LibND4JBinary["libnd4j shared libraries"]
        NativePresets --> PlatformJars["Platform-specific JARs"]
    end
```

Sources: [pom.xml:59-67](), [libnd4j/CMakeLists.txt:19-30](), [libnd4j/buildnativeoperations.sh:22-50](), [.github/workflows/build-deploy-linux-x86_64.yml:1-54]()

## Maven Build Configuration

Maven serves as the primary build orchestrator, managing the multi-module project structure, dependency resolution, and integration with native code compilation. The build system leverages Maven profiles extensively to handle platform-specific configurations.

**Module Structure**

```mermaid
graph TD
    subgraph "Maven Module Hierarchy"
        RootPOM["deeplearning4j<br/>(org.eclipse.deeplearning4j)"] --> ND4JModule["nd4j"]
        RootPOM --> DatavecModule["datavec"] 
        RootPOM --> DL4JModule["deeplearning4j"]
        RootPOM --> Python4JModule["python4j"]
        RootPOM --> OmnihubModule["omnihub"]
        RootPOM --> ResourcesModule["resources"]
        RootPOM --> CodegenModule["codegen"]
        
        ND4JModule --> ND4JBackends["nd4j-backends"]
        ND4JBackends --> BackendImpls["nd4j-backend-impls"]
        BackendImpls --> ND4JNative["nd4j-native"]
        BackendImpls --> ND4JCUDA["nd4j-cuda-12.3"]
        
        ND4JNative --> ND4JNativePreset["nd4j-native-preset"]
        ND4JNative --> ND4JNativeAPI["nd4j-native-api"]
        ND4JCUDA --> ND4JCUDAPreset["nd4j-cuda-12.3-preset"]
        
        RootPOM --> LibND4J["libnd4j<br/>(Native Library)"]
    end
```

**Key Maven Properties**

The root POM defines critical build properties:

| Property | Purpose | Default Value |
|----------|---------|---------------|
| `javacpp.version` | JavaCPP framework version | 1.5.11 |
| `javacpp.platform` | Target platform identifier | Auto-detected |
| `libnd4j.buildthreads` | Native compilation parallelism | CPU count |
| `libnd4j.chip` | Backend type (cpu/cuda) | cpu |
| `libnd4j.platform` | Platform classifier | `${javacpp.platform}` |
| `cuda.version` | CUDA toolkit version | 12.3 |
| `openblas.version` | OpenBLAS version | 0.3.28 |

**Maven Profiles for Platform Support**

```mermaid
graph LR
    subgraph "Maven Profiles"
        CPUProfile["cpu profile"] --> OpenBLAS["OpenBLAS dependency"]
        CUDAProfile["cuda profile"] --> CUDADeps["CUDA dependencies"]
        
        OSProfiles["OS-specific profiles"] --> LinuxProfile["linux profile"]
        OSProfiles --> WindowsProfile["windows profile"] 
        OSProfiles --> MacProfile["macos profile"]
        OSProfiles --> AndroidProfile["android profile"]
        
        OptProfiles["Optimization profiles"] --> AVX2Profile["avx2 profile"]
        OptProfiles --> AVX512Profile["avx512 profile"]
        OptProfiles --> OneDNNProfile["onednn profile"]
        
        ReleaseProfiles["Release profiles"] --> SnapshotProfile["snapshot deployment"]
        ReleaseProfiles --> ReleaseProfile["release deployment"]
        ReleaseProfiles --> CentralProfile["central repository"]
    end
```

**Critical Maven Plugins**

1. **JavaCPP Maven Plugin**: Handles native code integration and JNI generation
2. **Maven Compiler Plugin**: Compiles Java/Kotlin sources with Java 11 target
3. **Maven Surefire Plugin**: Executes tests with platform-specific configurations
4. **Central Publishing Plugin**: Manages deployment to Maven Central
5. **Git Commit ID Plugin**: Embeds build metadata

Sources: [pom.xml:59-67](), [pom.xml:86-252](), [pom.xml:313-684](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:28-87]()

## Native Library Build (CMake)

The `libnd4j` native library is built using CMake, providing cross-platform compilation with extensive optimization options. The build system supports multiple backends, architectures, and hardware-specific optimizations.

**CMake Build Configuration**

```mermaid
graph TD
    subgraph "CMake Build Process"
        CMakeLists["CMakeLists.txt<br/>(Root Configuration)"] --> OptionsConfig["Build Options"]
        CMakeLists --> PlatformDetect["Platform Detection"]
        CMakeLists --> ArchDetect["Architecture Detection"]
        
        OptionsConfig --> SD_CPU["SD_CPU option"]
        OptionsConfig --> SD_CUDA["SD_CUDA option"]
        OptionsConfig --> SD_BUILD_TESTS["SD_BUILD_TESTS option"]
        OptionsConfig --> SD_SANITIZE["SD_SANITIZE option"]
        
        PlatformDetect --> SD_APPLE_BUILD["SD_APPLE_BUILD"]
        PlatformDetect --> SD_ARM_BUILD["SD_ARM_BUILD"]
        PlatformDetect --> SD_ANDROID_BUILD["SD_ANDROID_BUILD"]
        PlatformDetect --> SD_IOS_BUILD["SD_IOS_BUILD"]
        
        ArchDetect --> SD_ARCH["SD_ARCH variable"]
        SD_ARCH --> x86_64_Config["x86-64 config"]
        SD_ARCH --> ARM_Config["ARM config (armv7/armv8)"]
        SD_ARCH --> POWER_Config["POWER config"]
        
        CompilerConfig["Compiler Configuration"] --> GNU_Flags["GNU GCC flags"]
        CompilerConfig --> Clang_Flags["Clang flags"]
        CompilerConfig --> MSVC_Flags["MSVC flags"]
        CompilerConfig --> NVCC_Flags["NVCC CUDA flags"]
        
        OptConfig["Optimization Config"] --> SD_EXTENSION["SD_EXTENSION"]
        SD_EXTENSION --> AVX2_Build["AVX2 build"]
        SD_EXTENSION --> AVX512_Build["AVX512 build"]
        
        HelperConfig["Helper Libraries"] --> SD_HELPER["SD_HELPER variable"]
        SD_HELPER --> oneDNN_Integration["oneDNN integration"]
        SD_HELPER --> ArmCompute_Integration["ARM Compute integration"]
        
        FinalBuild["Compilation & Linking"] --> SharedLib["libnd4jcpu.so/dll/dylib"]
        FinalBuild --> CUDALib["libnd4jcuda.so/dll/dylib"]
    end
```

**Build Entry Points**

The build system provides multiple entry points for different scenarios:

| Script | Purpose | Key Parameters |
|--------|---------|----------------|
| `buildnativeoperations.sh` | Main build script | `-o platform`, `-c chip`, `-a arch`, `-h helper` |
| `pi_build.sh` | Cross-compilation for ARM/Android | `-a arch`, `-m mvn` |
| Maven integration | Java-triggered builds | `libnd4j.chip`, `libnd4j.platform` |

**Build Script Command Line Options**

```mermaid
graph LR
    subgraph "buildnativeoperations.sh Parameters"
        Platform["-o platform"] --> LinuxOpt["linux-x86_64"]
        Platform --> WindowsOpt["windows-x86_64"] 
        Platform --> AndroidOpt["android-arm64"]
        
        Chip["-c chip"] --> CPUChip["cpu"]
        Chip --> CUDAChip["cuda"]
        
        Helper["-h helper"] --> OneDNNHelper["onednn"]
        Helper --> ArmComputeHelper["armcompute"]
        Helper --> CuDNNHelper["cudnn"]
        
        Extension["-e extension"] --> AVX2Ext["avx2"]
        Extension --> AVX512Ext["avx512"]
        
        BuildType["-b build-type"] --> DebugBuild["debug"]
        BuildType --> ReleaseBuild["release"]
    end
```

**Platform-Specific Configurations**

The CMake system automatically configures platform-specific settings:

- **Linux**: Uses GCC/Clang with OpenBLAS integration
- **Windows**: Supports both MinGW and MSVC compilers
- **macOS**: Handles both Intel and Apple Silicon architectures
- **Android**: Cross-compiles using Android NDK toolchain
- **iOS**: Static library builds for iOS deployment

**Generated Operations Framework**

CMake generates platform-optimized operation implementations through template instantiation:

```mermaid
graph TD
    subgraph "Operation Generation"
        Templates["C++ Templates<br/>(.cpp.in files)"] --> GenFunction["genCompilation() function"]
        GenFunction --> TypeExpansion["Type-specific expansion"]
        
        TypeExpansion --> SD_FLOAT_TYPES_GEN["SD_FLOAT_TYPES_GEN"]
        TypeExpansion --> SD_INTEGER_TYPES_GEN["SD_INTEGER_TYPES_GEN"] 
        TypeExpansion --> SD_COMMON_TYPES_GEN["SD_COMMON_TYPES_GEN"]
        
        ConfigureFile["configure_file() CMake"] --> GeneratedSources["Generated .cpp files"]
        GeneratedSources --> CompilationUnits["Platform-optimized binaries"]
    end
```

Sources: [libnd4j/CMakeLists.txt:19-84](), [libnd4j/buildnativeoperations.sh:98-243](), [libnd4j/CMakeLists.txt:505-580](), [libnd4j/pi_build.sh:22-66]()

## Cross-Platform Build Support

DeepLearning4J supports a wide range of platforms through dedicated build configurations and cross-compilation tools:

| Platform | Architecture | Build File | Special Considerations |
|----------|--------------|------------|------------------------|
| Linux    | x86_64       | build-deploy-linux-x86_64.yml | Primary development platform |
| Linux    | ARM64        | build-deploy-linux-arm64.yml  | Uses cross-compilation |
| Linux    | ARM32        | build-deploy-linux-arm32.yml  | Uses cross-compilation |
| Windows  | x86_64       | build-deploy-windows.yml      | Uses MSYS2 environment |
| macOS    | x86_64       | build-deploy-mac.yml          | Uses homebrew dependencies |
| Android  | ARM32        | build-deploy-android-arm32.yml | Uses Android NDK |
| Android  | ARM64        | build-deploy-android-arm64.yml | Uses Android NDK |
| Android  | x86          | build-deploy-android-x86.yml   | Uses Android NDK |
| Android  | x86_64       | build-deploy-android-x86_64.yml | Uses Android NDK |

For each platform, the build system:
1. Sets up the appropriate compiler toolchain
2. Configures platform-specific dependencies
3. Adjusts build flags for optimal performance
4. Packages the results in platform-specific artifacts

Cross-compilation is heavily utilized for ARM and Android targets, with toolchains being automatically downloaded and configured as part of the build process.

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:1-252](/.github/workflows/build-deploy-linux-x86_64.yml:1-252), [.github/workflows/build-deploy-windows.yml:1-236](/.github/workflows/build-deploy-windows.yml:1-236), [.github/workflows/build-deploy-mac.yml:1-230](/.github/workflows/build-deploy-mac.yml:1-230), [.github/workflows/build-deploy-android-arm64.yml:1-175](/.github/workflows/build-deploy-android-arm64.yml:1-175)

## Build Matrix

The build system uses a matrix approach to efficiently build multiple configurations. Each build workflow defines a matrix with the following dimensions:

```mermaid
graph TD
    subgraph "Build Matrix"
        Platform["Platform"] --> Linux["Linux"]
        Platform --> Windows["Windows"]
        Platform --> MacOS["macOS"]
        Platform --> Android["Android"]
        
        Architecture["Architecture"] --> x86_64["x86_64"]
        Architecture --> ARM32["ARM32"]
        Architecture --> ARM64["ARM64"]
        
        Helper["Helper Library"] --> None["None"]
        Helper --> OneDNN["oneDNN"]
        
        Extension["CPU Extension"] --> NoExt["None"]
        Extension --> AVX2["AVX2"]
        Extension --> AVX512["AVX512"]
        
        Backend["Backend"] --> CPU["CPU (OpenBLAS)"]
        Backend --> CUDA["CUDA"]
    end
    
    Platform --> BuildJob["Build Job"]
    Architecture --> BuildJob
    Helper --> BuildJob
    Extension --> BuildJob
    Backend --> BuildJob
    
    BuildJob --> Artifact["Platform-specific Artifact"]
```

This matrix approach allows the build system to:
1. Parallelize builds across multiple configurations
2. Share common setup and build steps
3. Ensure consistent build environments
4. Efficiently manage build resources

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:57-105](/.github/workflows/build-deploy-linux-x86_64.yml:57-105), [.github/workflows/build-deploy-windows.yml:55-104](/.github/workflows/build-deploy-windows.yml:55-104)

## GitHub Actions Workflows

The project uses GitHub Actions for automated multi-platform builds, testing, and deployment. Each workflow targets specific platform and architecture combinations using build matrices.

**Workflow Structure**

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        WorkflowDispatch["workflow_dispatch trigger"] --> InputParams["Build Parameters"]
        InputParams --> BuildThreads["buildThreads"]
        InputParams --> DeployStaging["deployToReleaseStaging"]
        InputParams --> ReleaseVersion["releaseVersion"]
        InputParams --> SnapshotVersion["snapshotVersion"]
        InputParams --> ServerId["serverId (central)"]
        
        PlatformWorkflows["Platform Workflows"] --> LinuxWorkflow["build-deploy-linux-x86_64.yml"]
        PlatformWorkflows --> WindowsWorkflow["build-deploy-windows.yml"]
        PlatformWorkflows --> MacWorkflow["build-deploy-mac.yml"]
        PlatformWorkflows --> AndroidARM64["build-deploy-android-arm64.yml"]
        PlatformWorkflows --> AndroidX86["build-deploy-android-x86_64.yml"]
        PlatformWorkflows --> LinuxARM64["build-deploy-linux-arm64.yml"]
        
        BuildMatrix["Build Matrix"] --> HelperMatrix["helper: [onednn, armcompute, '']"]
        BuildMatrix --> ExtensionMatrix["extension: [avx2, avx512, '']"]
        
        StepSequence["Workflow Steps"] --> EnvSetup["Environment Setup"]
        StepSequence --> DepsInstall["Dependencies Installation"]
        StepSequence --> JavaSetup["Java 11 Setup"]
        StepSequence --> NativeBuild["Native Library Build"]
        StepSequence --> MavenBuild["Maven Build & Deploy"]
    end
```

**Platform-Specific Workflow Details**

| Workflow File | Target Platform | Key Features |
|---------------|-----------------|---------------|
| `build-deploy-linux-x86_64.yml` | Linux x86_64 | Primary platform, full matrix |
| `build-deploy-windows.yml` | Windows x86_64 | MSYS2 environment, MinGW toolchain |
| `build-deploy-mac.yml` | macOS x86_64/ARM64 | Homebrew dependencies, Xcode tools |
| `build-deploy-android-arm64.yml` | Android ARM64 | Android NDK r21d, ARM Compute Library |
| `build-deploy-android-x86_64.yml` | Android x86_64 | Android NDK r26d, oneDNN support |
| `build-deploy-linux-arm64.yml` | Linux ARM64 | Native ARM64 runners |

**Workflow Matrix Configuration**

```mermaid
graph LR
    subgraph "Build Matrix Dimensions"
        HelperDim["Helper Libraries"] --> OneDNNHelper["onednn"]
        HelperDim --> ArmComputeHelper["armcompute"]
        HelperDim --> NoHelper["'' (none)"]
        
        ExtensionDim["CPU Extensions"] --> AVX2Ext["avx2"]
        ExtensionDim --> AVX512Ext["avx512"]
        ExtensionDim --> NoExt["'' (none)"]
        
        PlatformDim["Platform Variants"] --> BaseClassifier["linux-x86_64"]
        PlatformDim --> HelperClassifier["linux-x86_64-onednn"]
        PlatformDim --> ExtClassifier["linux-x86_64-avx2"]
        PlatformDim --> CombinedClassifier["linux-x86_64-onednn-avx2"]
    end
```

**Dependency Installation Actions**

The workflows use custom composite actions for dependency management:

- `.github/actions/set-linux-distro-version`: Detects Linux distribution
- `.github/actions/update-deps-linux`: Installs system dependencies
- `.github/actions/install-protobuf-linux`: Builds Protocol Buffers from source
- `.github/actions/install-cmake-linux`: Installs latest CMake

**Maven Command Generation**

Each workflow dynamically generates Maven commands based on matrix parameters:

```bash
# Example from linux-x86_64 workflow
mvn ${{ matrix.mvn_ext }} -pl :nd4j-native,:nd4j-native-preset,:libnd4j \
  -Pcpu -Dlibnd4j.buildthreads=${{ matrix.build_threads }} \
  -Djavacpp.platform=linux-x86_64 \
  -Dlibnd4j.helper=${{ matrix.helper }} \
  -Dlibnd4j.extension=${{ matrix.extension }} \
  --also-make --batch-mode deploy -DskipTests
```

**Release Management Integration**

Workflows integrate with `release-specified-component.sh` for release builds:

```bash
if [ "$PERFORM_RELEASE" == 1 ]; then
    bash ${GITHUB_WORKSPACE}/release-specified-component.sh \
      "${RELEASE_VERSION}" "${SNAPSHOT_VERSION}" "${RELEASE_REPO_ID}" "${command}"
else
    eval "${COMMAND}"
fi
```

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:1-54](), [.github/workflows/build-deploy-linux-x86_64.yml:127-151](), [.github/workflows/build-deploy-windows.yml:187-221](), [.github/workflows/build-deploy-android-arm64.yml:139-172](), [release-specified-component.sh:35-111]()

## Maven and Native Code Integration

The integration between Maven and native code compilation uses JavaCPP as the primary bridge, automating JNI binding generation and native library packaging. This system enables seamless integration between Java APIs and high-performance C++/CUDA implementations.

**JavaCPP Integration Architecture**

```mermaid
graph TD
    subgraph "Maven-Native Integration Pipeline"
        MavenBuild["Maven Build Process"] --> JavaCPPPlugin["javacpp-maven-plugin"]
        JavaCPPPlugin --> ParserPhase["Parser Phase"]
        JavaCPPPlugin --> CompilerPhase["Compiler Phase"]
        
        ParserPhase --> ConfigClasses["@Platform Configuration Classes"]
        ConfigClasses --> LibND4JPresets["LibND4JPresets.java"]
        ConfigClasses --> CudaPresets["CudaPresets.java"]
        
        CompilerPhase --> JNIGeneration["JNI Code Generation"]
        CompilerPhase --> NativeBuildTrigger["Native Build Trigger"]
        
        NativeBuildTrigger --> BuildOperations["buildnativeoperations.sh"]
        BuildOperations --> CMakeBuild["CMake Build"]
        CMakeBuild --> LibND4JOutput["libnd4jcpu.so/libnd4jcuda.so"]
        
        JNIGeneration --> JNIWrapper["Generated JNI Wrappers"]
        LibND4JOutput --> LibraryLoading["Dynamic Library Loading"]
        JNIWrapper --> LibraryLoading
        
        LibraryLoading --> PlatformJars["Platform-specific JAR Artifacts"]
        PlatformJars --> nd4j_native_linux_x86_64["nd4j-native-linux-x86_64.jar"]
        PlatformJars --> nd4j_cuda_linux_x86_64["nd4j-cuda-12.3-linux-x86_64.jar"]
    end
```

**JavaCPP Configuration Classes**

The preset modules define JavaCPP configurations that specify how to integrate with native libraries:

| Module | Configuration Class | Purpose |
|--------|-------------------|---------|
| `nd4j-native-preset` | `LibND4JPresets` | CPU backend configuration |
| `nd4j-cuda-preset` | `CudaPresets` | CUDA backend configuration |

**Maven Properties for Native Integration**

```mermaid
graph LR
    subgraph "Maven Property Flow"
        MavenProps["Maven Properties"] --> javacpp_platform["javacpp.platform"]
        MavenProps --> libnd4j_chip["libnd4j.chip"]
        MavenProps --> libnd4j_buildthreads["libnd4j.buildthreads"]
        MavenProps --> libnd4j_helper["libnd4j.helper"]
        MavenProps --> libnd4j_extension["libnd4j.extension"]
        
        javacpp_platform --> PlatformDetection["Platform Detection Logic"]
        libnd4j_chip --> BackendSelection["CPU/CUDA Backend"]
        libnd4j_buildthreads --> ParallelBuild["Build Parallelism"]
        libnd4j_helper --> HelperLibs["oneDNN/ARM Compute"]
        libnd4j_extension --> CPUOptimizations["AVX2/AVX512"]
        
        PlatformDetection --> BuildScript["buildnativeoperations.sh args"]
        BackendSelection --> BuildScript
        ParallelBuild --> BuildScript
        HelperLibs --> BuildScript
        CPUOptimizations --> BuildScript
    end
```

**JAR Packaging Strategy**

The build system produces multiple JAR artifacts per backend:

1. **API JAR** (`nd4j-native-1.0.0-SNAPSHOT.jar`): Java classes only
2. **Platform JAR** (`nd4j-native-1.0.0-SNAPSHOT-linux-x86_64.jar`): Native libraries for specific platform
3. **Helper JAR** (`nd4j-native-1.0.0-SNAPSHOT-linux-x86_64-onednn.jar`): Optimized variants

**Maven Execution Phases**

```mermaid
graph TD
    subgraph "Maven Build Phases"
        Generate["generate-sources"] --> ParsePresets["JavaCPP Parser Execution"]
        ParsePresets --> Compile["compile"]
        Compile --> JavaCPPCompiler["JavaCPP Compiler Execution"]
        JavaCPPCompiler --> NativeBuild["Native Library Build"]
        NativeBuild --> Package["package"]
        Package --> PlatformJarCreation["Platform JAR Creation"]
        PlatformJarCreation --> Deploy["deploy"]
        Deploy --> RepositoryUpload["Repository Upload"]
    end
```

**Native Library Resolution**

At runtime, the system uses JavaCPP's `Loader` class to:

1. Detect the current platform (`Loader.getPlatform()`)
2. Search for appropriate platform-specific JAR on classpath
3. Extract native libraries to temporary directory
4. Load libraries using `System.loadLibrary()`

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native-preset/pom.xml:1-100](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:151-222](), [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-cuda-preset/pom.xml:1-100](), [libnd4j/pom.xml:43-82]()

## Build Scripts and Automation

The build system includes several specialized scripts that automate complex build scenarios, cross-compilation, and release management tasks.

**Core Build Scripts**

| Script | Purpose | Key Parameters |
|--------|---------|----------------|
| `buildnativeoperations.sh` | Primary native build entry point | `-o platform`, `-c chip`, `-h helper`, `-j threads` |
| `pi_build.sh` | ARM/Android cross-compilation | `-a arch`, `-m mvn`, `BUILD_USING_MAVEN` |
| `release-specified-component.sh` | Release version management | `release_version`, `snapshot_version`, `staging_repository` |
| `change-cuda-versions.sh` | CUDA version synchronization | `cuda_version` (9.2-12.6) |

**Native Build Script Flow**

```mermaid
graph TD
    subgraph "buildnativeoperations.sh Execution"
        ArgsParser["Argument Parsing"] --> PlatformDetect["Platform Detection"]
        PlatformDetect --> HostKernel["HOST/KERNEL variables"]
        HostKernel --> LinuxPlatform["Linux Platform"]
        HostKernel --> WindowsPlatform["Windows Platform (MINGW/MSYS)"]
        HostKernel --> MacPlatform["macOS Platform"]
        HostKernel --> AndroidPlatform["Android Platform"]
        
        PlatformDetect --> ArchConfig["Architecture Configuration"]
        ArchConfig --> x86_64_Arch["x86-64 (ARCH_TUNE)"]
        ArchConfig --> ARM_Arch["ARM (armv7-a/armv8-a)"]
        ArchConfig --> POWER_Arch["POWER (power8/power9)"]
        
        AndroidPlatform --> NDKSetup["Android NDK Setup"]
        NDKSetup --> ANDROID_NDK["ANDROID_NDK environment"]
        NDKSetup --> ANDROID_VERSION["ANDROID_VERSION (21)"]
        
        ArchConfig --> CMakeExec["CMAKE_COMMAND execution"]
        CMakeExec --> MakeExec["MAKE_COMMAND execution"]
        MakeExec --> NativeOutput["Native library output"]
    end
```

**Cross-Compilation Script (pi_build.sh)**

```mermaid
graph TD
    subgraph "pi_build.sh Cross-Compilation"
        TargetSelection["Target Selection"] --> ARM32Target["arm32 (armv7-a)"]
        TargetSelection --> ARM64Target["arm64 (armv8-a)"]
        TargetSelection --> AndroidTargets["android-arm/arm64/x86/x86_64"]
        TargetSelection --> JetsonTarget["jetson-arm64 (CUDA)"]
        
        CrossCompilerSetup["Cross-Compiler Setup"] --> DownloadToolchain["Download Toolchain"]
        DownloadToolchain --> CompilerURLs["COMPILER_ARRS URLs"]
        CompilerURLs --> ARM32Compiler["GCC ARM 8.3-2019.03"]
        CompilerURLs --> ARM64Compiler["GCC AArch64 8.3-2019.03"]
        CompilerURLs --> AndroidNDK["Android NDK r21d"]
        
        DependencyBuild["Dependency Building"] --> OpenBLASBuild["OpenBLAS Cross-Build"]
        DependencyBuild --> ArmComputeBuild["ARM Compute Library"]
        
        OpenBLASBuild --> OPENBLAS_TARGETS["OPENBLAS_TARGETS (ARMV7/ARMV8)"]
        ArmComputeBuild --> ARMCOMPUTE_TARGETS["ARMCOMPUTE_TARGETS (armv7a/arm64-v8a)"]
        
        FinalBuild["Native Build Execution"] --> MavenIntegration["Maven Integration"]
        MavenIntegration --> DeployStep["Deploy/Install Step"]
    end
```

**Release Management Script**

The `release-specified-component.sh` script orchestrates version updates and deployment:

```mermaid
graph LR
    subgraph "Release Process"
        VersionInput["Input Versions"] --> ReleaseVer["RELEASE_VERSION"]
        VersionInput --> SnapshotVer["SNAPSHOT_VERSION"]
        VersionInput --> StagingRepo["STAGING_REPOSITORY"]
        
        VersionUpdate["Version Update"] --> UpdateScript["update-versions.sh"]
        UpdateScript --> POMUpdates["POM version updates"]
        
        DeployCmd["Deploy Command"] --> MavenDeploy["Maven Deploy"]
        MavenDeploy --> ReleaseProfile["Release Profile (-Prelease)"]
        MavenDeploy --> StagingRepoId["Staging Repository ID"]
        
        ReleaseProfile --> CentralRepo["Maven Central"]
        ReleaseProfile --> GitHubPackages["GitHub Packages"]
    end
```

**CUDA Version Management**

```mermaid
graph TD
    subgraph "change-cuda-versions.sh"
        ValidVersions["VALID_VERSIONS<br/>(9.2, 10.0-10.2, 11.0-11.8, 12.1-12.6)"] --> VersionMapping["Version Mapping"]
        VersionMapping --> CUDAVersion["CUDA Toolkit Version"]
        VersionMapping --> CUDNNVersion["cuDNN Version"]
        VersionMapping --> JavaCPPVersion["JavaCPP Version"]
        
        CUDAVersion --> POMUpdates["POM Updates"]
        CUDNNVersion --> POMUpdates
        JavaCPPVersion --> POMUpdates
        
        POMUpdates --> find_exec["find . -name 'pom.xml'"]
        find_exec --> sed_replacements["sed version replacements"]
    end
```

**Script Environment Variables**

| Variable | Script | Purpose |
|----------|--------|---------|
| `BUILD_USING_MAVEN` | pi_build.sh | Enables Maven-based build vs direct script |
| `CURRENT_TARGET` | pi_build.sh | Target architecture (arm32/arm64/android-*) |
| `LIBND4J_BUILD_THREADS` | pi_build.sh | Parallel compilation threads |
| `CROSS_COMPILER_DIR` | pi_build.sh | Cross-compiler toolchain location |
| `ANDROID_NDK` | buildnativeoperations.sh | Android NDK path |
| `CMAKE_COMMAND` | buildnativeoperations.sh | CMake executable (cmake/cmake3) |

Sources: [libnd4j/buildnativeoperations.sh:50-97](), [libnd4j/pi_build.sh:68-130](), [release-specified-component.sh:24-85](), [change-cuda-versions.sh:29-109]()

## Build Artifacts

The build process produces several types of artifacts:

1. **Java Libraries**: JAR files containing Java code and resources
2. **Native Libraries**: Platform-specific shared libraries (`.so`, `.dll`, `.dylib`)
3. **Platform-specific JARs**: JARs containing native libraries for specific platforms
4. **Multi-platform artifacts**: JARs that detect and load the appropriate native library at runtime

Maven profiles and classifiers are used to organize and identify these artifacts. For example:

- `nd4j-native-1.0.0-SNAPSHOT.jar`: Java code only
- `nd4j-native-1.0.0-SNAPSHOT-linux-x86_64.jar`: Native libraries for Linux x86_64
- `nd4j-native-1.0.0-SNAPSHOT-linux-x86_64-avx2.jar`: Native libraries optimized for AVX2

The build system ensures that appropriate artifacts are generated for each supported platform and optimization level.

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:90-142](nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:90-142), [pom.xml:540-580](pom.xml:540-580)

## Build Artifacts and Deployment

The build system produces multiple types of artifacts organized by platform, backend, and optimization level. The deployment process manages these artifacts across development, staging, and release repositories.

**Artifact Classification**

```mermaid
graph TD
    subgraph "Build Artifacts"
        JavaArtifacts["Java Artifacts"] --> APIJars["API JARs<br/>(nd4j-api, nd4j-native)"]
        JavaArtifacts --> TestJars["Test JARs<br/>(test-scope dependencies)"]
        
        NativeArtifacts["Native Artifacts"] --> PlatformJars["Platform JARs"]
        PlatformJars --> BaseClassifier["nd4j-native-linux-x86_64.jar"]
        PlatformJars --> HelperClassifier["nd4j-native-linux-x86_64-onednn.jar"]
        PlatformJars --> ExtensionClassifier["nd4j-native-linux-x86_64-avx2.jar"]
        PlatformJars --> CombinedClassifier["nd4j-native-linux-x86_64-onednn-avx2.jar"]
        
        CUDAArtifacts["CUDA Artifacts"] --> CUDAJars["CUDA Platform JARs"]
        CUDAJars --> CUDABase["nd4j-cuda-12.3-linux-x86_64.jar"]
        CUDAJars --> CUDAHelper["nd4j-cuda-12.3-linux-x86_64-cudnn.jar"]
        
        SourceArtifacts["Source Artifacts"] --> SourceJars["Sources JARs"]
        SourceArtifacts --> JavadocJars["Javadoc JARs"]
    end
```

**Maven JAR Plugin Configuration**

The `maven-jar-plugin` creates multiple JAR executions per module:

| Execution ID | Classifier | Contents |
|-------------|------------|----------|
| `default-jar` | None | Java classes only |
| `${javacpp.platform}${javacpp.platform.extension}` | Platform-specific | Native libraries and JNI code |

**Repository Deployment Strategy**

```mermaid
graph TD
    subgraph "Deployment Targets"
        SnapshotRepo["Snapshot Repository"] --> GitHubPackages["GitHub Packages<br/>(SNAPSHOT builds)"]
        SnapshotRepo --> OSS_Snapshots["OSS Sonatype Snapshots"]
        
        ReleaseRepo["Release Repository"] --> MavenCentral["Maven Central<br/>(Release builds)"]
        ReleaseRepo --> StagingRepo["Sonatype Staging<br/>(Pre-release)"]
        
        ProfileConfig["Maven Profiles"] --> CentralProfile["-Pcentral"]
        ProfileConfig --> GitHubProfile["-Pgithub"]
        ProfileConfig --> ReleaseProfile["-Prelease"]
        
        CentralProfile --> CentralPublishing["central-publishing-maven-plugin"]
        GitHubProfile --> GitHubPackages
        ReleaseProfile --> StagingRepo
    end
```

**Platform Matrix Artifacts**

Each GitHub Actions workflow produces artifacts for its target matrix:

| Platform | Base Classifier | Helper Variants | Extension Variants |
|----------|-----------------|-----------------|-------------------|
| Linux x86_64 | `linux-x86_64` | `onednn`, `armcompute` | `avx2`, `avx512` |
| Windows x86_64 | `windows-x86_64` | `onednn` | `avx2`, `avx512` |
| macOS x86_64 | `macosx-x86_64` | `onednn` | `avx2`, `avx512` |
| Android ARM64 | `android-arm64` | `armcompute` | None |
| Linux ARM64 | `linux-arm64` | `armcompute` | None |

**Maven Deploy Plugin Configuration**

The deployment process uses custom executions to deploy both Java and native components:

```xml
<execution>
  <id>java-classes</id>
  <sources>${project.build.directory}/nd4j-native-${project.version}.jar</sources>
</execution>
<execution>
  <id>native-deps</id>
  <classifier>${javacpp.platform}</classifier>
  <sources>${project.build.directory}/nd4j-native-${project.version}-${javacpp.platform}.jar</sources>
</execution>
```

**Artifact Coordinates**

| Artifact Type | Group ID | Artifact ID | Classifier Example |
|---------------|----------|-------------|-------------------|
| CPU Backend | `org.eclipse.deeplearning4j` | `nd4j-native` | `linux-x86_64-onednn-avx2` |
| CUDA Backend | `org.eclipse.deeplearning4j` | `nd4j-cuda-12.3` | `linux-x86_64-cudnn` |
| API Layer | `org.eclipse.deeplearning4j` | `nd4j-api` | None (pure Java) |

**Release Staging Process**

```mermaid
graph LR
    subgraph "Release Workflow"
        VersionUpdate["Version Update<br/>(update-versions.sh)"] --> StagingDeploy["Staging Deploy"]
        StagingDeploy --> StagingValidation["Staging Validation"]
        StagingValidation --> StagingRelease["Staging Release"]
        StagingRelease --> CentralSync["Central Sync"]
        
        StagingRepo_ID["STAGING_REPOSITORY_ID"] --> StagingDeploy
        ReleaseProfile_Flag["-Prelease flag"] --> StagingDeploy
        GPG_Signing["GPG Signing"] --> StagingDeploy
    end
```

Sources: [nd4j/nd4j-backends/nd4j-backend-impls/nd4j-native/pom.xml:94-149](), [pom.xml:639-649](), [.github/workflows/build-deploy-linux-x86_64.yml:127-151](), [release-specified-component.sh:84-111]()

## Troubleshooting the Build System

Common issues and solutions when working with the build system:

1. **Missing dependencies**: Ensure all required tools (Maven, CMake, compilers) are installed
2. **Memory limitations**: Use the `buildThreads` parameter to reduce parallel compilation
3. **Cross-compilation issues**: Verify that the correct toolchain is installed and configured
4. **CUDA version conflicts**: Use `change-cuda-versions.sh` to ensure consistent CUDA versions
5. **JavaCPP errors**: Check that the native code was built correctly and matches the JavaCPP configuration

The build system provides extensive logging and error messages to help diagnose issues. GitHub Actions workflows also include debug options to facilitate troubleshooting in CI environments.

Sources: [.github/workflows/build-deploy-linux-x86_64.yml:207-232](/.github/workflows/build-deploy-linux-x86_64.yml:207-232), [libnd4j/buildnativeoperations.sh:98-242](libnd4j/buildnativeoperations.sh:98-242)

---

