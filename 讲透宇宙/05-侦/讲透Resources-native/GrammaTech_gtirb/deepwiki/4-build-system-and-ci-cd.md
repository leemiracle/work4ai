<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/gtirb · page 4 Build System and CI/CD · fetched 2026-11-16 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/build.py](.ci/build.py)
- [.ci/gitlab-ci.yml](.ci/gitlab-ci.yml)
- [.flake8](.flake8)
- [CMakeLists.txt](CMakeLists.txt)
- [conanfile.py](conanfile.py)
- [cpack-config.cmake](cpack-config.cmake)
- [include/gtirb/gtirb.hpp](include/gtirb/gtirb.hpp)
- [python/tests/helpers.py](python/tests/helpers.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/TypedNodeTest.cpp](src/test/TypedNodeTest.cpp)

</details>



This page documents GTIRB's comprehensive build system architecture, continuous integration pipeline, and packaging strategy. The build system supports multi-language APIs (C++, Python, Common Lisp, Java) across multiple platforms and generates various package formats for distribution.

For information about language-specific API configurations, see [Language APIs](#3). For details about packaging formats and distribution channels, see [Packaging and Distribution](#4.3).

## Overview

GTIRB employs a sophisticated multi-stage build system orchestrated through GitLab CI/CD. The system builds Docker images, performs quality checks, compiles across multiple configurations, creates packages, validates them, and deploys to various repositories.

### Build System Architecture

```mermaid
graph TB
    subgraph "CI Pipeline Orchestration"
        GitLabCI["gitlab-ci.yml<br/>Pipeline Definition"]
        BuildImages["build-images Stage<br/>Docker Image Creation"]
        Prebuild["prebuild Stage<br/>Code Quality Checks"]
        Build["build Stage<br/>Multi-Config Compilation"]
        BuildInstallers["build-installers Stage<br/>Package Creation"]
        TestStages["test-* Stages<br/>Package Validation"]
        Deploy["deploy Stage<br/>Artifact Deployment"]
    end
    
    subgraph "Build System Core"
        CMakeRoot["CMakeLists.txt<br/>Root Configuration"]
        CMakeSrc["src/CMakeLists.txt<br/>Library Build"]
        CMakeTest["src/test/CMakeLists.txt<br/>Test Configuration"]
        CPackConfig["cpack-config.cmake<br/>Package Configuration"]
    end
    
    subgraph "Package Managers"
        ConanFile["conanfile.py<br/>Conan Configuration"]
        SetupPy["python/setup.py<br/>Python Packaging"]
        MavenPom["java/pom.xml<br/>Java Packaging"]
    end
    
    subgraph "Build Environments"
        Ubuntu20["ubuntu20 Image<br/>Dockerfile.ubuntu20"]
        Ubuntu22["ubuntu22 Image<br/>Dockerfile.ubuntu22"] 
        Ubuntu24["ubuntu24 Image<br/>Dockerfile.ubuntu24"]
        StaticImage["static Image<br/>Dockerfile.static"]
        WindowsEnv["Windows Build Environment<br/>VirtualBox Runners"]
    end
    
    GitLabCI --> BuildImages
    BuildImages --> Ubuntu20
    BuildImages --> Ubuntu22
    BuildImages --> Ubuntu24
    BuildImages --> StaticImage
    
    BuildImages --> Prebuild
    Prebuild --> Build
    Build --> BuildInstallers
    BuildInstallers --> TestStages
    TestStages --> Deploy
    
    Build --> CMakeRoot
    CMakeRoot --> CMakeSrc
    CMakeRoot --> CMakeTest
    
    BuildInstallers --> ConanFile
    BuildInstallers --> CPackConfig
    BuildInstallers --> SetupPy
    BuildInstallers --> MavenPom
```

Sources: [.ci/gitlab-ci.yml:1-809](), [CMakeLists.txt:1-609](), [src/CMakeLists.txt:1-239](), [cpack-config.cmake:1-48]()

## GitLab CI/CD Pipeline

The pipeline consists of 8 sequential stages that build, test, and deploy GTIRB across multiple platforms and package formats.

### Pipeline Stages and Jobs

```mermaid
graph TB
    subgraph "Stage 1: build-images"
        ImageUbuntu20["build-ci-image-ubuntu20<br/>Dockerfile.ubuntu20"]
        ImageUbuntu22["build-ci-image-ubuntu22<br/>Dockerfile.ubuntu22"]
        ImageUbuntu24["build-ci-image-ubuntu24<br/>Dockerfile.ubuntu24"]
        ImageStatic["build-ci-image-static<br/>Dockerfile.static"]
    end
    
    subgraph "Stage 2: prebuild"
        CheckFormat["check-format<br/>pre-commit validation"]
    end
    
    subgraph "Stage 3: build"
        BuildDocs["build-docs<br/>Documentation Generation"]
        BuildUbuntu20["build-ubuntu20-gcc<br/>GTIRB_CXX_API=ON"]
        BuildUbuntu22["build-ubuntu22-gcc<br/>GTIRB_CXX_API=ON"]
        BuildUbuntu24["build-ubuntu24-gcc<br/>GTIRB_CXX_API=ON"]
        BuildStatic["build-static<br/>GTIRB_BUILD_SHARED_LIBS=OFF"]
        BuildJava["build-java<br/>GTIRB_JAVA_API=ON"]
        BuildLisp["build-lisp<br/>GTIRB_CL_API=ON"]
        BuildPython["build-ubuntu*-python<br/>GTIRB_PY_API=ON"]
        GenerateCoverage["generate-coverage<br/>ENABLE_CODE_COVERAGE=ON"]
    end
    
    subgraph "Stage 4: build-installers"
        PythonWheel["python-wheel<br/>pip3 wheel build/python"]
        UbuntuPackages["build-ubuntu*-packages<br/>cpack -G DEB"]
    end
    
    subgraph "Stage 5-7: test-*"
        TestCapstone["test-capstone-example<br/>libcapstone integration"]
        TestInstall["test-default-install<br/>installation validation"]
        TestInterop["test-interop<br/>cross-language testing"]
        TestPackages["test-ubuntu*-libgtirb-*<br/>package validation"]
    end
    
    subgraph "Stage 8: deploy"
        ConanLinux["conan-linux-gcc*<br/>Conan package upload"]
        ConanWindows["conan-windows-*<br/>Windows package creation"]
        ExternalPyPI["external-pypi<br/>PyPI.org upload"]
        InternalPyPI["internal-pypi<br/>internal PyPI upload"]
        MavenUpload["maven-central-upload<br/>Maven Central deployment"]
    end
    
    ImageUbuntu20 --> CheckFormat
    ImageUbuntu22 --> CheckFormat
    ImageUbuntu24 --> CheckFormat
    ImageStatic --> CheckFormat
    
    CheckFormat --> BuildDocs
    CheckFormat --> BuildUbuntu20
    CheckFormat --> BuildUbuntu22
    CheckFormat --> BuildUbuntu24
    CheckFormat --> BuildStatic
    CheckFormat --> BuildJava
    CheckFormat --> BuildLisp
    CheckFormat --> BuildPython
    CheckFormat --> GenerateCoverage
    
    BuildUbuntu24 --> PythonWheel
    BuildUbuntu20 --> UbuntuPackages
    BuildUbuntu22 --> UbuntuPackages
    BuildUbuntu24 --> UbuntuPackages
    
    BuildUbuntu24 --> TestCapstone
    BuildUbuntu24 --> TestInstall
    PythonWheel --> TestInterop
    UbuntuPackages --> TestPackages
    
    CheckFormat --> ConanLinux
    CheckFormat --> ConanWindows
    PythonWheel --> ExternalPyPI
    PythonWheel --> InternalPyPI
    BuildJava --> MavenUpload
```

Sources: [.ci/gitlab-ci.yml:16-27](), [.ci/gitlab-ci.yml:84-244](), [.ci/gitlab-ci.yml:306-809]()

### Key Build Variables and Configuration

The pipeline uses several important configuration variables:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `IMAGE_TAG` | Docker image versioning | `$CI_COMMIT_REF_SLUG` |
| `CONAN_VERSION` | Conan package manager version | `1.59` |
| `MAKE_JOBS` | Parallel build limit | `8` |
| `GTIRB_*_API` | API enable flags | Various per job |
| `BUILD_TYPE` | CMake build type | `RelWithDebInfo`/`Debug` |
| `PACKAGE_POLICY` | Package format policy | `unix`/`conan` |

Sources: [.ci/gitlab-ci.yml:1-15](), [.ci/gitlab-ci.yml:134-162]()

## CMake Build System

The CMake system provides cross-platform build support with fine-grained control over language APIs and build configurations.

### CMake Configuration Hierarchy

```mermaid
graph TB
    subgraph "Root Configuration"
        RootCMake["CMakeLists.txt<br/>Project: GTIRB<br/>Version from version.txt"]
        VersionTxt["version.txt<br/>VERSION_MAJOR/MINOR/PATCH<br/>VERSION_PROTOBUF"]
        MacrosCMake["Macros.cmake<br/>gtirb_add_library()<br/>gtirb_find_python()"]
    end
    
    subgraph "API Configuration"
        CxxAPI["GTIRB_CXX_API<br/>C++ library build"]
        PythonAPI["GTIRB_PY_API<br/>Python bindings"]
        LispAPI["GTIRB_CL_API<br/>Common Lisp bindings"]
        JavaAPI["GTIRB_JAVA_API<br/>Java bindings"]
    end
    
    subgraph "Build Components"
        ProtoSub["proto/<br/>Protocol Buffers"]
        SrcSub["src/<br/>C++ library"]
        PythonSub["python/<br/>Python package"]
        ClSub["cl/<br/>Lisp package"]
        JavaSub["java/<br/>Java package"]
        DocSub["doc/<br/>Documentation"]
    end
    
    subgraph "Dependencies"
        Boost["Boost >= 1.68<br/>Multi-index containers"]
        Protobuf["Protocol Buffers >= 3.0<br/>Serialization"]
        GoogleTest["GoogleTest<br/>Unit testing framework"]
        JUnit["JUnit Platform<br/>Java testing"]
    end
    
    RootCMake --> VersionTxt
    RootCMake --> MacrosCMake
    
    RootCMake --> CxxAPI
    RootCMake --> PythonAPI 
    RootCMake --> LispAPI
    RootCMake --> JavaAPI
    
    CxxAPI --> SrcSub
    CxxAPI --> ProtoSub
    PythonAPI --> PythonSub
    LispAPI --> ClSub
    JavaAPI --> JavaSub
    
    SrcSub --> Boost
    SrcSub --> Protobuf
    SrcSub --> GoogleTest
    JavaSub --> JUnit
    
    RootCMake --> DocSub
```

Sources: [CMakeLists.txt:10-28](), [CMakeLists.txt:96-202](), [CMakeLists.txt:454-473]()

### Core Build Options

The CMake system provides extensive configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `GTIRB_BUILD_SHARED_LIBS` | Build shared libraries | `ON` |
| `GTIRB_ENABLE_TESTS` | Enable unit tests | `ON` |
| `GTIRB_CXX_API` | Build C++ API | `ON` |
| `GTIRB_PY_API` | Build Python API | `ON` |
| `GTIRB_CL_API` | Build Common Lisp API | `ON` |
| `GTIRB_JAVA_API` | Build Java API | `ON` |
| `ENABLE_CODE_COVERAGE` | Code coverage instrumentation | `OFF` |
| `GTIRB_STRIP_DEBUG_SYMBOLS` | Strip debug symbols | `OFF` |

Sources: [CMakeLists.txt:57-111]()

### Library Target Configuration

```mermaid
graph TB
    subgraph "gtirb Library Target"
        LibTarget["gtirb<br/>SHARED/STATIC Library"]
        ProtoTarget["gtirb_proto<br/>Protocol Buffer Library"]
        Headers["Public Headers<br/>include/gtirb/*.hpp"]
        Sources["Source Files<br/>src/*.cpp"]
    end
    
    subgraph "Target Properties"
        Version["VERSION: GTIRB_VERSION<br/>set_target_properties()"]
        Includes["Include Directories<br/>$<BUILD_INTERFACE:...>"]
        Definitions["Compile Definitions<br/>GTIRB_gtirb_EXPORTS"]
        LinkLibs["Link Libraries<br/>Boost, Protobuf, gtirb_proto"]
    end
    
    subgraph "Platform-Specific"
        MSVCFlags["MSVC Options<br/>-bigobj -W4 -WX"]
        GccFlags["GCC/Clang Options<br/>-Wall -Wextra -Werror"]
        WindowsRC["Windows Resources<br/>version.rc"]
    end
    
    LibTarget --> ProtoTarget
    LibTarget --> Headers
    LibTarget --> Sources
    
    LibTarget --> Version
    LibTarget --> Includes
    LibTarget --> Definitions
    LibTarget --> LinkLibs
    
    LibTarget --> MSVCFlags
    LibTarget --> GccFlags
    LibTarget --> WindowsRC
```

Sources: [src/CMakeLists.txt:101-174](), [src/CMakeLists.txt:214-238]()

## Package Generation System

GTIRB generates multiple package formats for different distribution channels and package managers.

### Package Creation Pipeline

```mermaid
graph TB
    subgraph "Debian Packages (CPack)"
        LibPackage["libgtirb<br/>CPACK_GTIRB_PACKAGE=debian-lib<br/>Runtime library"]
        DevPackage["libgtirb-dev<br/>CPACK_GTIRB_PACKAGE=debian-dev<br/>Development headers"]
        DbgPackage["libgtirb-dbg<br/>CPACK_GTIRB_PACKAGE=debian-debug<br/>Debug symbols"]
    end
    
    subgraph "Python Packages"
        PythonWheel["gtirb-*.whl<br/>pip3 wheel --no-deps"]
        UnstableWheel["gtirb-unstable.whl<br/>master branch builds"]
    end
    
    subgraph "Conan Packages"
        ConanLinux["conan create<br/>Linux GCC 9/11"]
        ConanWindows["conan create<br/>Windows MSVC"]
        Conan32["conan create<br/>Windows 32-bit"]
    end
    
    subgraph "Java Packages"
        MavenJar["gtirb-*.jar<br/>Maven build"]
        MavenPom["pom.xml<br/>Maven Central metadata"]
    end
    
    subgraph "Package Dependencies"
        DebianDeps["libstdc++6, libc6<br/>libprotobuf17/23/32t64"]
        ConanDeps["boost/1.69.0<br/>protobuf/3.15.5"]
        PythonDeps["protobuf<br/>typing_extensions"]
    end
    
    LibPackage --> DebianDeps
    DevPackage --> LibPackage
    DbgPackage --> LibPackage
    
    ConanLinux --> ConanDeps
    ConanWindows --> ConanDeps
    Conan32 --> ConanDeps
    
    MavenJar --> MavenPom
```

Sources: [cpack-config.cmake:12-47](), [.ci/gitlab-ci.yml:306-330](), [.ci/gitlab-ci.yml:411-507](), [conanfile.py:94-180]()

### Deployment Targets

The build system deploys packages to multiple repositories:

| Package Type | Repository | Conditions |
|--------------|------------|------------|
| Debian | APT (public/internal) | `stable`/`unstable` components |
| Python | PyPI.org | `release-*` branches only |
| Python | Internal PyPI | `master` + `release-*` branches |
| Conan | GitLab Conan Registry | Archived channels |
| Java | Maven Central | All builds |
| Windows | File servers | `master` + `release-*` branches |

Sources: [.ci/gitlab-ci.yml:508-564](), [.ci/gitlab-ci.yml:711-796]()

### Version Management

Version information flows through the build system via multiple mechanisms:

```mermaid
graph LR
    subgraph "Version Sources"
        VersionTxt["version.txt<br/>VERSION_MAJOR 2<br/>VERSION_MINOR 1<br/>VERSION_PATCH 0<br/>VERSION_PROTOBUF 5"]
        GitBranch["Git Branch<br/>CI_COMMIT_REF_NAME"]
    end
    
    subgraph "CMake Variables" 
        CMakeVersion["GTIRB_*_VERSION<br/>CMAKE_MATCH_*"]
        ProjectVersion["PROJECT_VERSION<br/>GTIRB_VERSION"]
    end
    
    subgraph "Package Versions"
        CPackVersion["CPACK_PACKAGE_VERSION_*<br/>Debian packages"]
        ConanVersion["conanfile.get_gtirb_version()<br/>Conan packages"]
        PythonVersion["setup.py version<br/>Python packages"]
        JavaVersion["pom.xml version<br/>Java packages"]
    end
    
    subgraph "Branch-based Suffixes"
        DevSuffix[".dev suffix<br/>master branch"]
        StableSuffix["No suffix<br/>release-* branches"]
        SnapshotSuffix["-SNAPSHOT<br/>Java packages"]
    end
    
    VersionTxt --> CMakeVersion
    GitBranch --> CMakeVersion
    CMakeVersion --> ProjectVersion
    
    ProjectVersion --> CPackVersion
    VersionTxt --> ConanVersion
    GitBranch --> ConanVersion
    ProjectVersion --> PythonVersion
    ProjectVersion --> JavaVersion
    
    GitBranch --> DevSuffix
    GitBranch --> StableSuffix
    GitBranch --> SnapshotSuffix
```

Sources: [CMakeLists.txt:10-28](), [conanfile.py:9-32](), [.ci/gitlab-ci.yml:517-561]()

## Testing and Quality Assurance

The build system includes comprehensive testing at multiple levels to ensure package quality and cross-language compatibility.

### Test Categories

| Test Type | Purpose | Implementation |
|-----------|---------|----------------|
| Unit Tests | API functionality | Google Test (C++), unittest (Python), JUnit (Java) |
| Integration Tests | Cross-language interop | `test-interop.sh` |
| Package Tests | Installation validation | `test-install-*.sh` |
| Format Checks | Code style | `pre-commit` hooks |
| Coverage Tests | Code coverage | `gcovr`, `coverage.py` |

Sources: [.ci/gitlab-ci.yml:84-112](), [.ci/gitlab-ci.yml:331-410](), [.ci/gitlab-ci.yml:606-695]()

The build system represents a sophisticated example of multi-language, multi-platform CI/CD orchestration with comprehensive package generation and deployment automation.

---

