<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-openj9/openj9 · page 7 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [buildenv/jenkins/ARTIFACTORY.md](buildenv/jenkins/ARTIFACTORY.md)
- [buildenv/jenkins/README.md](buildenv/jenkins/README.md)
- [buildenv/jenkins/common/build.groovy](buildenv/jenkins/common/build.groovy)
- [buildenv/jenkins/common/pipeline-functions.groovy](buildenv/jenkins/common/pipeline-functions.groovy)
- [buildenv/jenkins/common/variables-functions.groovy](buildenv/jenkins/common/variables-functions.groovy)
- [buildenv/jenkins/jobs/infrastructure/Cleanup-Nodes.groovy](buildenv/jenkins/jobs/infrastructure/Cleanup-Nodes.groovy)
- [buildenv/jenkins/jobs/infrastructure/Update-Reference-Repos.groovy](buildenv/jenkins/jobs/infrastructure/Update-Reference-Repos.groovy)
- [buildenv/jenkins/jobs/infrastructure/artifactory_cleanup.groovy](buildenv/jenkins/jobs/infrastructure/artifactory_cleanup.groovy)
- [buildenv/jenkins/jobs/infrastructure/lineEndingsCheck.groovy](buildenv/jenkins/jobs/infrastructure/lineEndingsCheck.groovy)
- [buildenv/jenkins/jobs/infrastructure/promote_repo.groovy](buildenv/jenkins/jobs/infrastructure/promote_repo.groovy)
- [buildenv/jenkins/jobs/infrastructure/signedOffByCheck.groovy](buildenv/jenkins/jobs/infrastructure/signedOffByCheck.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy](buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline-Initialize.groovy](buildenv/jenkins/jobs/pipelines/Pipeline-Initialize.groovy)
- [buildenv/jenkins/jobs/pipelines/Pipeline_Template.groovy](buildenv/jenkins/jobs/pipelines/Pipeline_Template.groovy)
- [buildenv/jenkins/variables/defaults.yml](buildenv/jenkins/variables/defaults.yml)
- [buildspecs/core.feature](buildspecs/core.feature)
- [buildspecs/j9.flags](buildspecs/j9.flags)
- [jcl/jpp_configuration.xml](jcl/jpp_configuration.xml)
- [runtime/bcutil/defineclass.c](runtime/bcutil/defineclass.c)
- [runtime/cmake/caches/aix_ppc-64.cmake](runtime/cmake/caches/aix_ppc-64.cmake)
- [runtime/cmake/caches/aix_ppc-64_cmprssptrs.cmake](runtime/cmake/caches/aix_ppc-64_cmprssptrs.cmake)
- [runtime/cmake/caches/common.cmake](runtime/cmake/caches/common.cmake)
- [runtime/cmake/caches/linux.cmake](runtime/cmake/caches/linux.cmake)
- [runtime/cmake/caches/linux_390-64.cmake](runtime/cmake/caches/linux_390-64.cmake)
- [runtime/cmake/caches/linux_390-64_cmprssptrs.cmake](runtime/cmake/caches/linux_390-64_cmprssptrs.cmake)
- [runtime/cmake/caches/linux_ppc-64_le.cmake](runtime/cmake/caches/linux_ppc-64_le.cmake)
- [runtime/cmake/caches/linux_x86-64.cmake](runtime/cmake/caches/linux_x86-64.cmake)
- [runtime/cmake/caches/osx_x86-64.cmake](runtime/cmake/caches/osx_x86-64.cmake)
- [runtime/cmake/caches/win_x86-64.cmake](runtime/cmake/caches/win_x86-64.cmake)
- [runtime/cmake/caches/win_x86.cmake](runtime/cmake/caches/win_x86.cmake)
- [runtime/cmake/caches/zos_390-64.cmake](runtime/cmake/caches/zos_390-64.cmake)
- [runtime/cmake/caches/zos_390-64_cmprssptrs.cmake](runtime/cmake/caches/zos_390-64_cmprssptrs.cmake)
- [runtime/cmake/options.cmake](runtime/cmake/options.cmake)
- [runtime/gc_glue_java/configure_includes/configure_common.mk.ftl](runtime/gc_glue_java/configure_includes/configure_common.mk.ftl)
- [runtime/include/j9cfg.h.ftl](runtime/include/j9cfg.h.ftl)
- [runtime/include/j9cfg.h.in](runtime/include/j9cfg.h.in)
- [runtime/jcl/common/mgmtruntime.c](runtime/jcl/common/mgmtruntime.c)
- [runtime/oti/j2sever.h](runtime/oti/j2sever.h)
- [runtime/tests/j9vm/jvmjni.c](runtime/tests/j9vm/jvmjni.c)
- [runtime/tests/j9vm/module.xml](runtime/tests/j9vm/module.xml)
- [runtime/vm/rasdump.c](runtime/vm/rasdump.c)

</details>



The Eclipse OpenJ9 Build System is a comprehensive infrastructure for compiling, testing, and distributing the OpenJ9 Java Virtual Machine across multiple platforms and JDK versions. This document outlines the architecture, configuration, and operation of the build system used to produce OpenJ9 binaries.

## Architecture Overview

The OpenJ9 build system consists of several integrated components that handle everything from source code management to artifact storage and testing.

```mermaid
graph TD
    Developer["Developer"] --> |"commits"| SCM["Source Code Management"]
    SCM --> |"triggers"| Jenkins["Jenkins CI/CD"]
    Jenkins --> |"runs"| BuildProcess["Build Process"]
    BuildProcess --> |"stores artifacts"| Artifactory["Artifactory"]
    BuildProcess --> |"provides SDK for"| TestProcess["Test Process"]
    TestProcess --> |"stores results"| Artifactory
    
    subgraph "Build Infrastructure"
        SCM
        Jenkins
        BuildProcess
        TestProcess
        Artifactory
    end
    
    subgraph "Build Process Components"
        BuildConfig["Build Configuration<br>(defaults.yml)"]
        BuildTools["Build Tools<br>(CMake/UMA)"]
        CompileTools["Compilers<br>(GCC, XLC, MSVC, etc)"]
    end
    
    BuildProcess --> BuildConfig
    BuildProcess --> BuildTools
    BuildProcess --> CompileTools
```

Sources: [buildenv/jenkins/variables/defaults.yml:22-548](), [buildenv/jenkins/common/build.groovy:21-513](), [buildenv/jenkins/README.md:21-125]()

## Build Configuration System

The build configuration is primarily controlled through YAML files that define variables for different platforms, JDK versions, and build types. The main configuration file is `defaults.yml`, which contains settings for all supported platforms and JDK versions.

### Configuration Hierarchy

```mermaid
flowchart TD
    DefaultsYml["defaults.yml"] --> Platforms["Platform Configurations"]
    DefaultsYml --> Repositories["Repository Settings"]
    DefaultsYml --> MiscSettings["Miscellaneous Settings"]
    
    Platforms --> LinuxPlatforms["Linux Platforms<br>(x86-64, ppc64le, s390x, aarch64)"]
    Platforms --> WindowsPlatforms["Windows Platforms<br>(x86-64, x86-32)"]
    Platforms --> MacPlatforms["Mac Platforms<br>(x86-64, aarch64)"]
    Platforms --> AixPlatform["AIX Platform<br>(ppc64)"]
    
    Repositories --> OpenJDKRepos["OpenJDK Repositories"]
    Repositories --> OpenJ9Repo["OpenJ9 Repository"]
    Repositories --> OMRRepo["OMR Repository"]
    
    MiscSettings --> ArtifactorySettings["Artifactory Settings"]
    MiscSettings --> BootJDK["Boot JDK Settings"]
    MiscSettings --> ExtraOptions["Extra Build Options"]
```

Sources: [buildenv/jenkins/variables/defaults.yml:22-164](), [buildenv/jenkins/common/variables-functions.groovy:22-201]()

### Platform Configuration

Each platform has a dedicated configuration section in `defaults.yml` that defines platform-specific settings such as:

- Boot JDK locations and versions
- Release configuration
- Node labels for Jenkins
- Extra configuration options
- Compiler settings

For example, the Linux x86-64 platform configuration includes:

```yaml
x86-64_linux:
  extends: ['boot_jdk_default', 'cuda_default', 'debuginfo', 'openjdk_reference_repo', 'openssl', 'openssl_bundle']
  boot_jdk:
    arch: 'x64'
    os: 'linux'
  release:
    all: 'linux-x86_64-server-release'
    8: 'linux-x86_64-normal-server-release'
    11: 'linux-x86_64-normal-server-release'
  node_labels:
    build:
      all: 'ci.role.build && hw.arch.x86 && sw.tool.docker'
    docker_image:
      8: 'adoptopenjdk/centos6_build_image:latest'
      11: 'adoptopenjdk/centos6_build_image:latest'
      all: 'adoptopenjdk/centos7_build_image:latest'
  build_env:
    vars:
      all: 'CC=/usr/local/gcc11/bin/gcc-11.2 CXX=/usr/local/gcc11/bin/g++-11.2'
```

Sources: [buildenv/jenkins/variables/defaults.yml:285-309]()

### Inheritance and Extension

The configuration system uses an inheritance mechanism through the `extends` property, allowing platforms to reuse common settings. For example, many platforms extend `boot_jdk_default` to inherit default boot JDK settings.

```mermaid
graph TD
    BaseConfig["Base Configuration"] --> CommonExtensions["Common Extensions"]
    CommonExtensions --> PlatformConfig["Platform Configuration"]
    
    subgraph "Extension Examples"
        BootJDKDefault["boot_jdk_default"]
        CudaDefault["cuda_default"]
        OpenSSL["openssl"]
        Debuginfo["debuginfo"]
    end
    
    CommonExtensions --> BootJDKDefault
    CommonExtensions --> CudaDefault
    CommonExtensions --> OpenSSL
    CommonExtensions --> Debuginfo
```

Sources: [buildenv/jenkins/variables/defaults.yml:150-164](), [buildenv/jenkins/common/variables-functions.groovy:152-167]()

## Build Process

The OpenJ9 build process consists of several key stages, orchestrated by Jenkins pipelines and implemented through Groovy scripts.

```mermaid
flowchart LR
    GetSource["get_source()"] --> Configure["configure()"]
    Configure --> Compile["build()"]
    Compile --> Test["Java Version Check"]
    Test --> Archive["archive_sdk()"]
```

Sources: [buildenv/jenkins/common/build.groovy:29-303](), [buildenv/jenkins/common/build.groovy:303-337](), [buildenv/jenkins/common/build.groovy:337-513]()

### Source Code Acquisition

The `get_source()` function in `build.groovy` retrieves the required source code from various repositories:

1. OpenJDK repository (platform and version specific)
2. OpenJ9 repository
3. Eclipse OMR repository (OpenJ9's runtime component)

This function handles authentication, dependency resolution for pull requests, and sets up the workspace for building.

Sources: [buildenv/jenkins/common/build.groovy:29-126]()

### Build Configuration and Compilation

The build configuration step (`configure()`) prepares the build environment by running the OpenJDK `configure` script with appropriate options. The compilation step (`build()`) runs the actual build commands, typically calling `make all`.

For example, in the build process:

```groovy
sh "${BUILD_ENV_CMD} bash configure ${freemarker_option} --with-boot-jdk=${BOOT_JDK} ${EXTRA_CONFIGURE_OPTIONS} && ${get_compile_command()}"
```

Sources: [buildenv/jenkins/common/build.groovy:303-337]()

### SDK Packaging and Archiving

The `archive_sdk()` function packages the built SDK into archives and uploads them to an Artifactory server for storage. This includes:

1. Main SDK archive
2. Test natives archive
3. Debug information archive (if available)
4. Javadoc archive (if requested)

Sources: [buildenv/jenkins/common/build.groovy:344-512]()

## Jenkins Pipeline Structure

The OpenJ9 build system uses a sophisticated Jenkins pipeline structure to orchestrate builds across multiple platforms and JDK versions.

```mermaid
graph TD
    PipelineAll["Pipeline-Build-Test-All.groovy"] --> PipelineJDK8Plat1["Pipeline-Build-Test-JDK8_Platform1"]
    PipelineAll --> PipelineJDK8Plat2["Pipeline-Build-Test-JDK8_Platform2"]
    PipelineAll --> PipelineJDK11Plat1["Pipeline-Build-Test-JDK11_Platform1"]
    PipelineAll --> PipelineJDK11Plat2["Pipeline-Build-Test-JDK11_Platform2"]
    
    PipelineJDK8Plat1 --> BuildJDK8Plat1["Build-JDK8_Platform1"]
    PipelineJDK8Plat1 --> TestSanityJDK8Plat1["Test-Sanity-JDK8_Platform1"]
    PipelineJDK8Plat1 --> TestExtendedJDK8Plat1["Test-Extended-JDK8_Platform1"]
    
    BuildJDK8Plat1 -.-> |"artifacts"| TestSanityJDK8Plat1
    BuildJDK8Plat1 -.-> |"artifacts"| TestExtendedJDK8Plat1
```

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:21-92](), [buildenv/jenkins/README.md:153-234]()

### Main Pipeline Components

1. **Pipeline-Build-Test-All**: The top-level pipeline job that coordinates builds across all platforms and JDK versions.

2. **Pipeline-Build-Test-JDK{version}_{platform}**: Individual pipelines for each JDK version and platform combination.

3. **Build-JDK{version}_{platform}**: Specific build jobs that compile the code for a given JDK version and platform.

4. **Test-{type}-JDK{version}_{platform}**: Test jobs that run different test suites (sanity, extended, etc.) against the built SDKs.

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:69-120](), [buildenv/jenkins/README.md:187-199]()

### Pipeline Generation

The build system dynamically generates pipeline jobs using a template system. The `Pipeline_Template.groovy` script defines the job template, which is instantiated for each platform and JDK version combination.

```mermaid
flowchart LR
    Template["Pipeline_Template.groovy"] --> JobGenerator["Job Generator"]
    JobGenerator --> Jobs["Platform/JDK Jobs"]
    Variables["variables-functions.groovy"] --> JobGenerator
    DefaultsYml["defaults.yml"] --> Variables
```

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline_Template.groovy:21-70](), [buildenv/jenkins/common/variables-functions.groovy:210-246]()

## Supported Platforms and JDK Versions

The OpenJ9 build system supports a variety of platforms and JDK versions, as defined in the `SPECS` and `CURRENT_RELEASES` variables in `Pipeline-Build-Test-All.groovy`.

### JDK Versions

Current supported JDK versions include:
- JDK 8
- JDK 11
- JDK 17
- JDK 21
- JDK 24
- Next (development version)

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:69](), [buildenv/jenkins/README.md:87-90]()

### Platforms

The build system supports a wide range of platforms, including:

| Platform | Description | Architectures |
|----------|-------------|--------------|
| Linux | Various Linux distributions | x86-64, ppc64le, s390x, aarch64 |
| Windows | Windows OS | x86-64, x86-32 (JDK8 only) |
| macOS | Apple macOS | x86-64, aarch64 |
| AIX | IBM AIX | ppc64 |

Each platform may have additional variants, such as:
- With JITServer support
- With different compilers (GCC 11, etc.)
- Large heap variants
- Valhalla support

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:71-120](), [buildenv/jenkins/README.md:32-86]()

## Build System Integration with CMake

OpenJ9 uses CMake as one of its build tools, with platform-specific configurations defined in `.cmake` files.

```mermaid
graph TD
    CommonCMake["common.cmake"] --> PlatformCMake["Platform-specific .cmake"]
    PlatformCMake --> BuildFlags["Build Flags"]
    
    subgraph "Platform CMake Files"
        LinuxX86["linux_x86-64.cmake"]
        WindowsX86["win_x86-64.cmake"]
        AIX["aix_ppc-64.cmake"]
        LinuxS390["linux_390-64.cmake"]
        LinuxPPC["linux_ppc-64_le.cmake"]
        OSX["osx_x86-64.cmake"]
    end
```

Sources: [runtime/cmake/caches/common.cmake:21-95](), [runtime/cmake/caches/linux_x86-64.cmake:1-25](), [runtime/cmake/caches/win_x86-64.cmake:21-45]()

### CMake Configuration Options

The CMake build system includes a wide range of configuration options, defined in `options.cmake`. These options control various aspects of the build, such as:

- Garbage collection features
- JIT compiler features
- Interpreter features
- Platform-specific optimizations

For example:

```cmake
j9vm_shadowed_option(J9VM_GC_ALLOCATION_TAX "Enable allocation tax capabilities")
j9vm_shadowed_option(J9VM_GC_BATCH_CLEAR_TLH "Zero any TLH allocated")
j9vm_shadowed_option(J9VM_GC_COMBINATION_SPEC "Set on specs which implement LIR 16325: reduce memory footprint by combining multiple sidecars into the same set of libraries.")
```

Sources: [runtime/cmake/options.cmake:21-76](), [runtime/include/j9cfg.h.in:21-65]()

## Building OpenJ9

The OpenJ9 build process integrates with the OpenJDK build system. The build can be triggered through:

1. **Jenkins Pipeline**: For CI/CD builds and testing
2. **Manual Builds**: For development and testing
3. **Pull Request Builds**: For code review and contribution

### Pull Request Build Workflow

Pull request builds are initiated through GitHub comments and are processed by the Jenkins system:

```mermaid
sequenceDiagram
    Developer->>GitHub: Create PR
    Developer->>GitHub: Comment "Jenkins compile all jdk8,jdk11"
    GitHub->>Jenkins: Webhook Trigger
    Jenkins->>Jenkins: Parse comment
    Jenkins->>Jenkins: Trigger builds
    Jenkins->>GitHub: Update PR status
    Jenkins->>+Builder: Run build jobs
    Builder->>-Jenkins: Return results
    Jenkins->>GitHub: Post results
```

Sources: [buildenv/jenkins/README.md:87-108](), [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:99-120]()

## Artifactory Integration

The build system integrates with Artifactory for storing build artifacts. The `archive_sdk()` function in `build.groovy` handles the packaging and uploading of artifacts to Artifactory.

```mermaid
flowchart TD
    Build["Build Process"] --> |"SDK_FILENAME"| Packaging["Packaging"]
    Build --> |"TEST_FILENAME"| Packaging
    Build --> |"DEBUG_IMAGE_FILENAME"| Packaging
    
    Packaging --> |"upload_artifactory()"| Artifactory["Artifactory Server"]
    
    Artifactory --> BuildArtifacts["Build Artifacts Repository"]
```

Sources: [buildenv/jenkins/common/build.groovy:416-459](), [buildenv/jenkins/ARTIFACTORY.md:1-20]()

## Conclusion

The Eclipse OpenJ9 build system is a sophisticated infrastructure that supports building and testing the OpenJ9 JVM across multiple platforms and JDK versions. It leverages Jenkins for orchestration, CMake for build configuration, and Artifactory for artifact storage. The system is highly configurable through YAML files, allowing for easy adaptation to new platforms and JDK versions.

Sources: [buildenv/jenkins/jobs/pipelines/Pipeline-Build-Test-All.groovy:21-30](), [buildenv/jenkins/common/build.groovy:21-30](), [buildenv/jenkins/variables/defaults.yml:21-30]()

---

