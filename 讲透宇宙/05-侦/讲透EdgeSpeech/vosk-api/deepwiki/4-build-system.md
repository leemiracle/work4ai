<!-- source: DeepWiki mcp.deepwiki.com · repo alphacep/vosk-api · page 4 Build System · fetched 2026-11-25 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [android/build.gradle](android/build.gradle)
- [python/setup.py](python/setup.py)
- [travis/Dockerfile.dockcross](travis/Dockerfile.dockcross)
- [travis/Dockerfile.dockcross-musl](travis/Dockerfile.dockcross-musl)
- [travis/build-dockcross-musl.sh](travis/build-dockcross-musl.sh)
- [travis/build-dockcross.sh](travis/build-dockcross.sh)
- [travis/build-wheels-dockcross.sh](travis/build-wheels-dockcross.sh)

</details>



The Vosk build system is responsible for compiling the core C/C++ speech recognition library and creating packages for multiple programming languages and platforms. It enables cross-compilation for various architectures (x86, ARM, RISC-V) and operating systems (Linux, Windows, macOS, Android), ensuring that Vosk can be easily used regardless of the development environment.

## Overall Architecture

The build system uses a layered approach where the core library is first built, then cross-compiled for different architectures, and finally packaged for each supported programming language.

### Build System Architecture

```mermaid
graph TD
    Source["Source Code"] --> CoreBuild["Core Library Build (CMake)"]
    CoreBuild --> CrossComp["Cross-Compilation (Docker)"]
    CrossComp --> LinuxBins["Linux Binaries (.so)"]
    CrossComp --> WindowsBins["Windows Binaries (.dll)"]
    CrossComp --> MacBins["macOS Binaries (.dylib)"]
    CrossComp --> AndroidBins["Android Binaries (.so)"]
    
    LinuxBins --> PyWheel["Python Wheels (setup.py)"]
    WindowsBins --> PyWheel
    MacBins --> PyWheel
    
    AndroidBins --> AndroidPkg["Android Package (build.gradle)"]
    
    LinuxBins --> JvmPkg["Java Package (build.gradle)"]
    WindowsBins --> JvmPkg
    
    subgraph "Packaging Tools"
        "python/setup.py"
        "android/build.gradle"
        "CMakeLists.txt"
    end
```

Sources:
- [CMakeLists.txt:1-21]()
- [python/setup.py:1-75]()
- [android/build.gradle:1-53]()

## Core Library Build

The core Vosk library is built using CMake or a standard Makefile, which compiles the C/C++ source files and links against the Kaldi speech recognition framework.

### Core Library Build Process

```mermaid
graph LR
    VoskSrc["src/vosk_api.cc"] --> CMake["CMakeLists.txt"]
    ModelSrc["src/model.cc"] --> CMake
    RecognizerSrc["src/recognizer.cc"] --> CMake
    LMSrc["src/language_model.cc"] --> CMake
    SpkModelSrc["src/spk_model.cc"] --> CMake
    PostprocessorSrc["src/postprocessor.cc"] --> CMake
    
    KaldiBase["kaldi-base"] --> CMake
    KaldiOnline2["kaldi-online2"] --> CMake
    KaldiRnnlm["kaldi-rnnlm"] --> CMake
    FSTNgram["fstngram"] --> CMake
    
    CMake --> LibVosk["libvosk.so/dll/dylib"]
```

Sources:
- [CMakeLists.txt:7-21]()

The `CMakeLists.txt` file defines the core library targets and dependencies. The main library consists of source files that handle model loading, speech recognition, and speaker identification [CMakeLists.txt:7-14](). It requires the `kaldi` package and links against specific Kaldi modules like `kaldi-online2` and `kaldi-rnnlm` [CMakeLists.txt:16-17]().

## Cross-Platform Compilation

Vosk uses Docker-based cross-compilation to build for different architectures. The project maintains specialized Docker images based on `dockcross` and `manylinux` with all necessary dependencies for compiling Kaldi and Vosk on various target platforms.

For details, see [Cross-Platform Building](#4.1).

### Cross-Platform Docker Environment

```mermaid
graph TD
    DockerBase["Base Docker Images"] --> DockcrossARMv7["alphacep/dockcross-linux-armv7"]
    DockerBase --> DockcrossX86["dockcross/linux-x86"]
    DockerBase --> DockcrossRISCV["dockcross/linux-riscv64"]
    
    DockcrossARMv7 --> KaldiARMv7["Kaldi for ARMV7"]
    DockcrossX86 --> KaldiX86["Kaldi for CORE2"]
    DockcrossRISCV --> KaldiRISCV["Kaldi for RISCV64"]
    
    KaldiARMv7 --> VoskARMv7["Vosk for armv7l"]
    KaldiX86 --> VoskX86["Vosk for x86"]
    KaldiRISCV --> VoskRISCV["Vosk for riscv64"]
    
    VoskARMv7 --> OutputARMv7["/io/wheelhouse/vosk-linux-armv7l"]
```

Sources:
- [travis/Dockerfile.dockcross:1-50]()
- [travis/build-dockcross.sh:1-12]()
- [travis/build-wheels-dockcross.sh:1-38]()

The cross-compilation process involves:
1. Creating specialized Docker images with Kaldi and dependencies (OpenBLAS, OpenFST) for each target architecture [travis/Dockerfile.dockcross:25-49]().
2. Building the Vosk library inside these Docker containers using the provided scripts [travis/build-wheels-dockcross.sh:8]().
3. Copying the compiled libraries and headers to an output directory [travis/build-wheels-dockcross.sh:38]().

## Python Packaging

Python wheels are created with platform-specific tags to ensure the right binary is installed. The `setup.py` script detects the build environment and creates custom wheel tags.

### Python Wheel Building Process

```mermaid
graph TD
    SetupPy["python/setup.py"] --> DetectEnv["Detect Environment\nos.environ.get('VOSK_SYSTEM')"]
    DetectEnv --> BuildWheel["Build Wheel\nbdist_wheel_tag_name"]
    VoskLib["Copy Libraries\nsrc/lib*.* to vosk/"] --> BuildWheel
    BuildWheel --> TagOS["Tag OS\nmacosx/win_amd64/manylinux/linux"]
    TagOS --> PyWheel["Platform-specific Wheel"]
```

Sources:
- [python/setup.py:10-41]()
- [python/setup.py:15-17]()

The Python setup script handles several important tasks:
1. Determining the build environment via environment variables like `VOSK_SYSTEM` and `VOSK_ARCHITECTURE` [python/setup.py:10-12]().
2. Copying precompiled Vosk libraries from the `src/` directory into the `vosk/` package folder [python/setup.py:15-17]().
3. Creating platform-specific wheel tags (e.g., `manylinux2014_aarch64` or `macosx_10_6_universal2`) to ensure pip installs the correct binary [python/setup.py:25-40]().

## Android Packaging

For Android, Gradle builds and publishes the packages. The build.gradle files configure the build and publishing to Maven Central via the `gradle-maven-publish-plugin`.

For details, see [Android Building](#4.2).

### Android Build Process

```mermaid
graph TD
    AndroidSrc["Android Source Files"] --> GradleBuild["Gradle Build\nandroid/build.gradle"]
    GradleBuild --> MavenPublish["Maven Publish\npublishToMavenCentral"]
    MavenPublish --> MavenCentral["Maven Central"]
```

Sources:
- [android/build.gradle:1-53]()

The Android build process configures the `com.android.library` plugin and sets up the `com.vanniktech.maven.publish` plugin for artifact distribution [android/build.gradle:18-19](). It manages metadata such as the version (currently `0.3.75`) and license information for the generated AAR files [android/build.gradle:13, 34-39]().

## Version Management

All packages share the same version number across platforms, which is currently `0.3.75`.

| Platform | File | Current Version |
|-------------------|------|----------------|
| Python | `python/setup.py` | `0.3.75` [python/setup.py:48]() |
| Android | `android/build.gradle` | `0.3.75` [android/build.gradle:13]() |

## Build and Release Workflow

The overall build workflow can be summarized as follows:

1. **Environment Setup**: Docker images are built for specific architectures (e.g., `alphacep/kaldi-dockcross-armv7`) [travis/build-dockcross.sh:6]().
2. **Library Compilation**: The `build-wheels-dockcross.sh` script clones the repository and runs `make` with `KALDI_ROOT` [travis/build-wheels-dockcross.sh:6-8]().
3. **Artifact Collection**: Native binaries (`.so` files) and headers (`vosk_api.h`) are collected [travis/build-wheels-dockcross.sh:38]().
4. **Packaging**: Python wheels are generated using `pip wheel` [travis/build-wheels-dockcross.sh:42]().
5. **Distribution**: Android libraries are published to Maven Central using `publishToMavenCentral` [android/build.gradle:27]().

Sources:
- [travis/build-dockcross.sh:1-12]()
- [travis/build-wheels-dockcross.sh:1-42]()
- [android/build.gradle:26-29]()

---

