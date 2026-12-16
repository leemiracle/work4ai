<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/rocBLAS · page 10 CI/CD Pipeline · fetched 2026-11-17 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins/asan.groovy](.jenkins/asan.groovy)
- [.jenkins/common.groovy](.jenkins/common.groovy)
- [.jenkins/debug.groovy](.jenkins/debug.groovy)
- [.jenkins/extended.groovy](.jenkins/extended.groovy)
- [.jenkins/multigpu.groovy](.jenkins/multigpu.groovy)
- [.jenkins/precheckin.groovy](.jenkins/precheckin.groovy)
- [.jenkins/static.groovy](.jenkins/static.groovy)
- [.jenkins/staticanalysis.groovy](.jenkins/staticanalysis.groovy)
- [.jenkins/staticlibrary.groovy](.jenkins/staticlibrary.groovy)
- [.jenkins/weekly.groovy](.jenkins/weekly.groovy)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline used by the rocBLAS project. It covers the automated build, test, and release process implemented through Jenkins and supporting scripts. For information about the build system itself, see [Build System](#6).

## Overview of the CI/CD Infrastructure

rocBLAS uses a Jenkins-based CI/CD system implemented with Groovy pipeline scripts. The pipelines leverage the `rocJenkins` shared library (version `@pong`) and utilize Docker containers for consistent build environments across multiple operating systems and GPU architectures.

### Jenkins Pipeline Architecture

```mermaid
flowchart TB
    subgraph "Trigger Sources"
        PR["Pull Request Event"]
        CRON["Cron Triggers<br/>pipelineTriggers"]
        MANUAL["Manual Build"]
    end

    subgraph "Pipeline Definitions .jenkins/*.groovy"
        PRE["precheckin.groovy<br/>rocProject 'PreCheckin'<br/>gfilter: *quick*:*pre_checkin*"]
        EXT["extended.groovy<br/>rocProject 'Extended'<br/>gfilter: *nightly*"]
        DEBUG["debug.groovy<br/>rocProject 'Debug'<br/>-g flag"]
        WEEKLY["weekly.groovy<br/>rocProject 'weekly'<br/>gfilter: *stress*:*HMM*"]
        MULTIGPU["multigpu.groovy<br/>rocProject 'MultiGPU'<br/>gfilter: *multi_gpu*"]
        STATICLIB["staticlibrary.groovy<br/>rocProject 'StaticLibrary'<br/>--static flag"]
        STATIC["static.groovy<br/>rocProject 'static'<br/>-cs flags"]
        ASAN["asan.groovy<br/>rocProject 'address-sanitizer'<br/>--address-sanitizer"]
        ANALYSIS["staticanalysis.groovy<br/>rocProject 'StaticAnalysis'<br/>formatCheck: true"]
    end

    subgraph "Shared Library common.groovy"
        COMPILE["runCompileCommand()<br/>install.sh execution<br/>dependency fetching"]
        TEST["runTestCommand()<br/>rocblas-test binary<br/>gtest_filter application"]
        PACKAGE["runPackageCommand()<br/>CPack packaging<br/>artifact archival"]
        COVERAGE["runCoverageCommand()<br/>lcoverage report"]
    end

    subgraph "Docker Infrastructure"
        NODES["dockerNodes class<br/>platform configuration<br/>jenkinsLabel"]
        UBUNTU["ubuntu18/20/22<br/>dpkg -i *.deb"]
        CENTOS["centos7/8<br/>rpm -i *.rpm"]
        SLES["sles15sp1<br/>rpm -i *.rpm"]
    end

    subgraph "Execution Platform"
        BUILDPROJ["buildProject()<br/>orchestration"]
    end

    PR --> PRE
    PR --> EXT
    PR --> DEBUG
    PR --> MULTIGPU
    PR --> STATICLIB
    PR --> STATIC
    PR --> ASAN
    PR --> ANALYSIS
    
    CRON --> WEEKLY
    CRON --> PRE
    CRON --> EXT
    
    PRE --> COMPILE
    EXT --> COMPILE
    DEBUG --> COMPILE
    WEEKLY --> COMPILE
    MULTIGPU --> COMPILE
    STATICLIB --> COMPILE
    STATIC --> COMPILE
    ASAN --> COMPILE
    ANALYSIS --> BUILDPROJ
    
    COMPILE --> TEST
    TEST --> PACKAGE
    PACKAGE --> COVERAGE
    
    COMPILE --> NODES
    TEST --> NODES
    NODES --> UBUNTU
    NODES --> CENTOS
    NODES --> SLES
```

Sources: [.jenkins/common.groovy:1-280](), [.jenkins/precheckin.groovy:1-133](), [.jenkins/extended.groovy:1-134](), [.jenkins/debug.groovy:1-94](), [.jenkins/weekly.groovy:1-98](), [.jenkins/multigpu.groovy:1-128](), [.jenkins/staticlibrary.groovy:1-120](), [.jenkins/static.groovy:1-126](), [.jenkins/asan.groovy:1-132](), [.jenkins/staticanalysis.groovy:1-67]()

## Shared Library Functions in common.groovy

The [.jenkins/common.groovy]() file provides reusable functions called by all pipeline scripts. These functions encapsulate the build, test, and package workflows.

### runCompileCommand Function

```mermaid
flowchart TD
    subgraph "Function Entry"
        ENTRY["runCompileCommand(platform, project, jobName, settings, sameOrg)"]
    end

    subgraph "Build Configuration"
        PREFIX["project.paths.construct_build_prefix()"]
        CENTOS7["centos7 check:<br/>source scl_source enable devtoolset-7"]
        DEPS["getDependenciesCommand:<br/>auxiliary.getLibrary()"]
        PARSER["auxiliary.gfxTargetParser()"]
    end

    subgraph "PR Label Processing"
        NOTENSILE["noTensile label<br/>add -n flag"]
        NOHIPBLASLT["noHipblasLT label<br/>add --no_hipblaslt flag"]
        DEPENDENCIES["dependencies label<br/>add -d flag"]
        GFXALL["gfxall label check"]
        GFXARCH["no gfxall<br/>add -a $gfx_arch"]
        STATICLIB["ci:static-libraries label<br/>add --static flag"]
        CILABELS["other labels<br/>--ci_labels parameter"]
    end

    subgraph "Build Execution"
        COMMAND["dynamicBuildCommand<br/>./install.sh -c + dynamicOptions"]
        RUN["platform.runCommand(this, command)"]
    end

    ENTRY --> PREFIX
    PREFIX --> CENTOS7
    CENTOS7 --> DEPS
    DEPS --> PARSER
    PARSER --> NOTENSILE
    NOTENSILE --> NOHIPBLASLT
    NOHIPBLASLT --> DEPENDENCIES
    DEPENDENCIES --> GFXALL
    GFXALL -->|"no gfxall"| GFXARCH
    GFXALL -->|"gfxall"| STATICLIB
    GFXARCH --> STATICLIB
    STATICLIB --> CILABELS
    CILABELS --> COMMAND
    COMMAND --> RUN
```

The `runCompileCommand` function at [.jenkins/common.groovy:5-86]() orchestrates the build process:

1. **Build Prefix Construction**: Calls `project.paths.construct_build_prefix()` to set up build directories
2. **CentOS 7 Toolchain**: For CentOS 7 platforms, sources devtoolset-7 via `scl_source enable devtoolset-7`
3. **Dependency Fetching**: If `project.installLibraryDependenciesFromCI` is true, calls `auxiliary.getLibrary()` for each library in `project.libraryDependencies` (typically `hipBLAS-common` and `hipBLASLt`)
4. **Architecture Parsing**: Executes `auxiliary.gfxTargetParser()` to set `$gfx_arch` environment variable
5. **Label-Based Flags**: Processes PR labels to add build flags:
   - `noTensile` → `-n` flag
   - `noHipblasLT` → `--no_hipblaslt` flag
   - `dependencies` → `-d` flag
   - `ci:static-libraries` → `--static` flag
   - Other labels → `--ci_labels "label1;label2"` parameter
6. **Architecture Selection**: If `gfxall` label is not present and targeting develop branch, adds `-a $gfx_arch` to build only CI-tested architectures
7. **Command Execution**: Constructs final shell command and executes via `platform.runCommand()`

Sources: [.jenkins/common.groovy:5-86]()

### runTestCommand Function

```mermaid
flowchart TD
    subgraph "Function Entry"
        ENTRY["runTestCommand(platform, project, settings)"]
    end

    subgraph "Platform-Specific Setup"
        PKGINSTALL["Package Installation"]
        CENTOS["centos/sles:<br/>sudo rpm -i rocblas*.rpm"]
        UBUNTU["ubuntu:<br/>sudo dpkg -i rocblas*.deb"]
    end

    subgraph "Environment Variables"
        RAMGB["ROCBLAS_CLIENT_RAM_GB_LIMIT=90"]
        CHECKNUMERICS["ROCBLAS_CHECK_NUMERICS=6<br/>report 4 + log 2"]
        HELPWANTED["helpWanted label<br/>GTEST_LISTENER=PASS_LINE_IN_LOG"]
        USEHIPBLASLT["envUseHipblasLT label<br/>ROCBLAS_USE_HIPBLASLT=1"]
    end

    subgraph "Test Execution Paths"
        UBUNTUPATH["Ubuntu:<br/>ROCBLAS_TEST=/opt/rocm/bin/rocblas-test<br/>ROCBLAS_SMOKE=/opt/rocm/bin/rocblas_smoke.yaml"]
        OTHERPATH["Other:<br/>ROCBLAS_TEST=./rocblas-test<br/>ROCBLAS_SMOKE=./rocblas_smoke.yaml"]
    end

    subgraph "Test Commands"
        MAINTESTS["rocBLASTestCommand:<br/>$ROCBLAS_TEST --gtest_output=xml<br/>--gtest_filter=settings.gfilter-*known_bug*"]
        HMMTESTS["hmmTestCommand (gfx90a/942):<br/>HSA_XNACK=1 --gtest_filter=*HMM*-*known_bug*"]
        CHECKNUMTESTS["checkNumericsTestCommand (weekly):<br/>ROCBLAS_CHECK_NUMERICS=6 --yaml $ROCBLAS_SMOKE"]
    end

    subgraph "ASAN Support"
        ASANLD["LD_LIBRARY_PATH setup:<br/>/opt/rocm/llvm/lib/clang/18/lib/linux<br/>/opt/rocm/lib/asan"]
        ASANENV["HSA_XNACK=1<br/>ASAN_OPTIONS=detect_leaks=0<br/>ASAN_SYMBOLIZER_PATH=/opt/rocm/llvm/bin/llvm-symbolizer"]
    end

    ENTRY --> PKGINSTALL
    PKGINSTALL --> CENTOS
    PKGINSTALL --> UBUNTU
    CENTOS --> RAMGB
    UBUNTU --> RAMGB
    RAMGB --> CHECKNUMERICS
    CHECKNUMERICS --> HELPWANTED
    HELPWANTED --> USEHIPBLASLT
    USEHIPBLASLT --> UBUNTUPATH
    USEHIPBLASLT --> OTHERPATH
    UBUNTUPATH --> MAINTESTS
    OTHERPATH --> MAINTESTS
    MAINTESTS --> HMMTESTS
    HMMTESTS --> CHECKNUMTESTS
    CHECKNUMTESTS --> ASANLD
    ASANLD --> ASANENV
```

The `runTestCommand` function at [.jenkins/common.groovy:88-229]() executes tests:

1. **Package Installation**: Installs built packages using `rpm -i` (CentOS/SLES) or `dpkg -i` (Ubuntu)
2. **Environment Configuration**:
   - `ROCBLAS_CLIENT_RAM_GB_LIMIT=90` - Memory limit for test client
   - `ROCBLAS_CHECK_NUMERICS=6` - Numeric checking mode (report status 4 + log 2 on failure)
   - `GTEST_LISTENER=PASS_LINE_IN_LOG` - Enabled if `helpWanted` label present
   - `ROCBLAS_USE_HIPBLASLT=1` - Enabled if `envUseHipblasLT` label present on gfx942
3. **Test Binary Location**:
   - Ubuntu: `/opt/rocm/bin/rocblas-test` (installed package)
   - Other: `./rocblas-test` (build staging directory)
4. **Test Execution**:
   - Main tests: `--gtest_filter=${settings.gfilter}-*known_bug*`
   - HMM tests (gfx90a/942 on nightly): `HSA_XNACK=1 --gtest_filter=*HMM*-*known_bug*`
   - Check numerics (weekly): Additional run with `ROCBLAS_CHECK_NUMERICS=6` and smoke test YAML
5. **ASAN Configuration** (if `settings.addressSanitizer`):
   - Adds ASAN library paths to `LD_LIBRARY_PATH`
   - Sets `HSA_XNACK=1` for unified memory support
   - Configures `ASAN_OPTIONS=detect_leaks=0`
   - Sets `ASAN_SYMBOLIZER_PATH` for stack trace symbolization
6. **XML Output**: All tests output to `test_detail*.xml` for Jenkins parsing

Sources: [.jenkins/common.groovy:88-229]()

### runPackageCommand Function

The `runPackageCommand` function at [.jenkins/common.groovy:263-278]() creates distributable packages:

1. **Build Type Selection**: Uses `debug` or `release` directory based on `debug` parameter
2. **Package Creation**: Calls `platform.makePackage()` which invokes CPack
3. **Artifact Archival**: Calls `platform.archiveArtifacts()` to save packages to Jenkins
4. **Cleanup**: Removes intermediate build artifacts to reduce disk usage:
   - `*.o.d` dependency files
   - `*.o` object files
   - `*build_tmp*` temporary directories
   - `*_CPack_Packages*` CPack staging directories

Sources: [.jenkins/common.groovy:263-278]()

### runCoverageCommand Function

The `runCoverageCommand` function at [.jenkins/common.groovy:231-261]() generates code coverage reports:

1. **Directory**: Operates in `build/release-debug` or custom `cmddir`
2. **CentOS 7 Workaround**: Sets `LD_LIBRARY_PATH=/opt/rocm/lib64/` for library compatibility
3. **Coverage Targets**: Executes `make coverage_cleanup coverage` with `GTEST_FILTER=${gfilter}-*known_bug*`
4. **HTML Report**: Publishes coverage report from `lcoverage/index.html` using `publishHTML` Jenkins plugin

Sources: [.jenkins/common.groovy:231-261]()

## Pipeline Definitions and Configuration

Each pipeline is defined in a separate `.groovy` file that instantiates a `rocProject` object and configures execution parameters.

### Pipeline Configuration Table

| Pipeline File | rocProject Name | build_command | gfilter | libraryDependencies | timeout.compile | timeout.test | Cron Schedule |
|---------------|-----------------|---------------|---------|---------------------|-----------------|--------------|---------------|
| [precheckin.groovy]() | `'PreCheckin'` | `./install.sh -c` | `*quick*:*pre_checkin*` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | 360 min | `0 1 * * 6` (Sat 1 AM) |
| [extended.groovy]() | `'Extended'` | `./install.sh -c` | `*nightly*` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | 600 min | `0 1 * * 0` (Sun 1 AM) |
| [debug.groovy]() | `'Debug'` | `./install.sh -c -g` | `*quick*:*pre_checkin*` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | N/A | `0 1 * * 0` (Sun 1 AM) |
| [weekly.groovy]() | `'weekly'` | `./install.sh -c` | `*stress*:*HMM*:` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | 600 min | `0 1 * * 6` (Sat 1 AM) |
| [multigpu.groovy]() | `'MultiGPU'` | `./install.sh -c` | `*multi_gpu*` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | N/A | `0 1 * * 6` (Sat 1 AM) |
| [staticlibrary.groovy]() | `'StaticLibrary'` | `./install.sh -c --static` | `*quick*:*pre_checkin*` | None | 480 min | N/A | `0 1 * * 6` (Sat 1 AM) |
| [static.groovy]() | `'static'` | `./install.sh -cs` | `*quick*:*pre_checkin*` | None | 480 min | 360 min | `0 1 * * 6` (Sat 1 AM) |
| [asan.groovy]() | `'address-sanitizer'` | `./install.sh -c --address-sanitizer` | `*quick*:*pre_checkin*` | `['hipBLAS-common', 'hipBLASLt']` | 480 min | 360 min | `0 1 * * 6` (Sat 1 AM) |
| [staticanalysis.groovy]() | `'StaticAnalysis'` | N/A | `*quick*:*pre_checkin*` | None | N/A | N/A | `0 1 * * 6` (Sat 1 AM) |

### Pipeline Structure

Each pipeline follows this structure:

```groovy
@Library('rocJenkins@pong') _

def runCI = {
    nodeDetails, jobName->
    
    def settings = [formatCheck: false, addressSanitizer: false, gfilter: "..."]
    def prj = new rocProject('rocBLAS', 'PipelineName')
    prj.paths.build_command = './install.sh -c [flags]'
    prj.libraryDependencies = [...]
    prj.timeout.compile = 480
    prj.timeout.test = 360
    
    def nodes = new dockerNodes(nodeDetails, jobName, prj)
    
    def compileCommand = { platform, project ->
        commonGroovy = load "${project.paths.project_src_prefix}/.jenkins/common.groovy"
        commonGroovy.runCompileCommand(platform, project, jobName, settings)
    }
    
    def testCommand = { platform, project ->
        // PR label processing for test filter modification
        commonGroovy.runTestCommand(platform, project, settings)
    }
    
    def packageCommand = { platform, project ->
        commonGroovy.runPackageCommand(platform, project)
    }
    
    buildProject(prj, settings.formatCheck, nodes.dockerArray, compileCommand, testCommand, packageCommand)
}

ci: {
    String urlJobName = auxiliary.getTopJobName(env.BUILD_URL)
    def propertyList = ["job-name":[pipelineTriggers([cron('...')])]]
    def jobNameList = ["job-name":([ubuntu18:['gfx900'], ...])]
    // Property and job configuration...
}
```

### Platform and Architecture Configuration

The `jobNameList` maps Jenkins job names to platform-architecture combinations:

```groovy
// Example from precheckin.groovy
def jobNameList = [
    "compute-rocm-dkms-no-npi":([
        ubuntu18:['gfx900'],
        centos7:['gfx906'],
        sles15sp1:['gfx906']
    ]),
    "compute-rocm-dkms-no-npi-hipclang":([
        ubuntu18:['gfx900'],
        centos7:['gfx906'],
        centos8:['gfx906'],
        sles15sp1:['gfx908']
    ])
]
```

Sources: [.jenkins/precheckin.groovy:12-93](), [.jenkins/extended.groovy:13-94](), [.jenkins/debug.groovy:13-54](), [.jenkins/weekly.groovy:12-61](), [.jenkins/multigpu.groovy:12-92](), [.jenkins/staticlibrary.groovy:12-84](), [.jenkins/static.groovy:12-86](), [.jenkins/asan.groovy:12-92](), [.jenkins/staticanalysis.groovy:12-27]()

## PR Label Processing

The CI/CD system processes GitHub Pull Request labels to modify build and test behavior. Label detection occurs in `runCompileCommand` and `runTestCommand`, and in per-pipeline test filter customization.

### Build-Time Label Processing

```mermaid
flowchart TD
    subgraph "Label Detection env.BRANCH_NAME =~ /PR-\d+/"
        NOTENSILE["pullRequest.labels.contains('noTensile')"]
        NOHIPBLASLT["pullRequest.labels.contains('noHipblasLT')"]
        DEPENDENCIES["pullRequest.labels.contains('dependencies')"]
        GFXALL["pullRequest.labels.contains('gfxall')"]
        STATICLIBS["pullRequest.labels.contains('ci:static-libraries')"]
        OTHERLABELS["pullRequest.labels.size() > 0"]
    end

    subgraph "Build Command Modification"
        ADDN["dynamicBuildCommand += ' -n'<br/>skip Tensile build"]
        ADDNOHIPBLASLT["dynamicBuildCommand += ' --no_hipblaslt'<br/>skip hipBLASLt integration"]
        ADDD["dynamicBuildCommand += ' -d'<br/>build dependencies"]
        SKIPGFX["skip architecture filtering<br/>build all in GPU_TARGETS"]
        ADDGFX["dynamicOptions += ' -a $gfx_arch'<br/>build only CI arch"]
        ADDSTATIC["dynamicOptions += ' --static'<br/>build static libraries"]
        ADDLABELS["dynamicOptions += ' --ci_labels \"label1;label2\"'<br/>pass labels to install.sh"]
    end

    subgraph "install.sh Flag Processing"
        FLAGN["-n flag<br/>BUILD_WITH_TENSILE=OFF"]
        FLAGNOHIPBLASLT["--no_hipblaslt flag<br/>skip hipBLASLt dependency"]
        FLAGD["-d flag<br/>install dependencies"]
        FLAGA["-a flag<br/>set GPU_TARGETS"]
        FLAGSTATIC["--static flag<br/>BUILD_SHARED_LIBS=OFF"]
        FLAGCILABELS["--ci_labels flag<br/>environment variable export"]
    end

    NOTENSILE --> ADDN
    NOHIPBLASLT --> ADDNOHIPBLASLT
    DEPENDENCIES --> ADDD
    GFXALL -.->|"not present"| ADDGFX
    GFXALL -.->|"present"| SKIPGFX
    STATICLIBS --> ADDSTATIC
    OTHERLABELS --> ADDLABELS
    
    ADDN --> FLAGN
    ADDNOHIPBLASLT --> FLAGNOHIPBLASLT
    ADDD --> FLAGD
    ADDGFX --> FLAGA
    ADDSTATIC --> FLAGSTATIC
    ADDLABELS --> FLAGCILABELS
```

#### Build Label Details

**Label: `noTensile`**
- Detection: [.jenkins/common.groovy:25-28]()
- Effect: Adds `-n` flag to build command
- Result: Sets CMake variable `BUILD_WITH_TENSILE=OFF`, excludes Tensile kernel generation

**Label: `noHipblasLT`**
- Detection: [.jenkins/common.groovy:30-33]()
- Effect: Adds `--no_hipblaslt` flag
- Result: Skips hipBLASLt dependency fetch, excludes hipBLASLt backend code

**Label: `dependencies`**
- Detection: [.jenkins/common.groovy:35-39]()
- Effect: Adds `-d` flag (only on PRs targeting `develop` branch)
- Result: Builds and installs dependencies from source

**Label: `gfxall`**
- Detection: [.jenkins/common.groovy:42-55]()
- Effect: Prevents architecture filtering
- Result: Builds for all architectures in `GPU_TARGETS` instead of single `$gfx_arch`

**Label: `ci:static-libraries`**
- Detection: [.jenkins/common.groovy:57-61]()
- Effect: Adds `--static` flag (only on PRs targeting `develop` branch)
- Result: Sets CMake variable `BUILD_SHARED_LIBS=OFF`

**Other Labels**
- Detection: [.jenkins/common.groovy:63-67]()
- Effect: Passes all labels as semicolon-separated string via `--ci_labels "label1;label2"`
- Result: Labels exported as environment variables in build scripts

Sources: [.jenkins/common.groovy:23-67]()

### Test-Time Label Processing

```mermaid
flowchart TD
    subgraph "Test Filter Labels"
        TENSILEONLY["pullRequest.labels.contains('TestTensileOnly')"]
        LEVEL3["pullRequest.labels.contains('TestLevel3Only')"]
        LEVEL2["pullRequest.labels.contains('TestLevel2Only')"]
        LEVEL1["pullRequest.labels.contains('TestLevel1Only')"]
    end

    subgraph "Filter Modification precheckin/extended/multigpu"
        TENSILEFILTER["testFilter += '*blas3_tensile/*'<br/>testFilter += '*blas2_tensile/*'"]
        LEVEL3FILTER["testFilter += '*blas3*'"]
        LEVEL2FILTER["testFilter += '*blas2*'"]
        LEVEL1FILTER["testFilter += '*blas1*'"]
        CHOPCOLON["settings.gfilter = testFilter.substring(0, length-1)"]
    end

    subgraph "Environment Variable Labels"
        HELPWANTED["pullRequest.labels.contains('helpWanted')"]
        USEHIPBLASLT["pullRequest.labels.contains('envUseHipblasLT')"]
    end

    subgraph "Test Environment Modification"
        PASSLINE["gtestCommonEnv += ' GTEST_LISTENER=PASS_LINE_IN_LOG'"]
        USEHIPBLASLTENV["gtestCommonEnv += ' ROCBLAS_USE_HIPBLASLT=1'<br/>only on gfx942"]
    end

    TENSILEONLY --> TENSILEFILTER
    LEVEL3 --> LEVEL3FILTER
    LEVEL2 --> LEVEL2FILTER
    LEVEL1 --> LEVEL1FILTER
    TENSILEFILTER --> CHOPCOLON
    LEVEL3FILTER --> CHOPCOLON
    LEVEL2FILTER --> CHOPCOLON
    LEVEL1FILTER --> CHOPCOLON
    
    HELPWANTED --> PASSLINE
    USEHIPBLASLT --> USEHIPBLASLTENV
```

#### Test Label Details

**Test Filter Labels**

Processed in individual pipeline files (e.g., [.jenkins/precheckin.groovy:53-82]()):

- **`TestTensileOnly`**: Sets `testFilter` to `*blas3_tensile/quick*:*blas3_tensile/pre_checkin*:*blas2_tensile/quick*:*blas2_tensile/pre_checkin*`
- **`TestLevel3Only`**: Sets `testFilter` to `*blas3*quick*:*blas3*pre_checkin*`
- **`TestLevel2Only`**: Sets `testFilter` to `*blas2*quick*:*blas2*pre_checkin*`
- **`TestLevel1Only`**: Sets `testFilter` to `*blas1*quick*:*blas1*pre_checkin*`

The final filter appends the pipeline's category (e.g., `*nightly*`) unless completely overridden by labels.

**Environment Variable Labels**

Processed in `runTestCommand` at [.jenkins/common.groovy:110-120]():

- **`helpWanted`**: Sets `GTEST_LISTENER=PASS_LINE_IN_LOG` to enable verbose per-test logging
- **`envUseHipblasLT`**: Sets `ROCBLAS_USE_HIPBLASLT=1` (only on gfx942 platforms) to force hipBLASLt backend usage

Sources: [.jenkins/common.groovy:110-120](), [.jenkins/precheckin.groovy:52-82](), [.jenkins/extended.groovy:52-84](), [.jenkins/multigpu.groovy:49-81]()

## Docker Platform Configuration

The CI/CD pipeline uses the `dockerNodes` class to configure platform-specific Docker containers. Each pipeline specifies a `jobNameList` mapping Jenkins job names to platform-architecture pairs.

### Platform Specifications

| Platform Label | Operating System | Package Manager | Package Install Command | Test Binary Location |
|----------------|------------------|-----------------|-------------------------|----------------------|
| `ubuntu18` | Ubuntu 18.04 | dpkg | `sudo dpkg -i rocblas*.deb` | `/opt/rocm/bin/rocblas-test` |
| `ubuntu20` | Ubuntu 20.04 | dpkg | `sudo dpkg -i rocblas*.deb` | `/opt/rocm/bin/rocblas-test` |
| `ubuntu22` | Ubuntu 22.04 | dpkg | `sudo dpkg -i rocblas*.deb` | `/opt/rocm/bin/rocblas-test` |
| `centos7` | CentOS 7 | rpm | `sudo rpm -i rocblas*.rpm` | `./rocblas-test` (staging) |
| `centos8` | CentOS 8 | rpm | `sudo rpm -i rocblas*.rpm` | `./rocblas-test` (staging) |
| `sles15sp1` | SLES 15 SP1 | rpm | `sudo rpm -i rocblas*.rpm` | `./rocblas-test` (staging) |

### Platform-Specific Build Handling

**CentOS 7 Toolchain Setup**

CentOS 7 requires devtoolset-7 for modern C++ compiler:
```bash
source scl_source enable devtoolset-7
```
This is conditionally applied in [.jenkins/common.groovy:9-10]() when `platform.jenkinsLabel.contains('centos7')`.

**Ubuntu Test Execution**

Ubuntu platforms install the package and run tests from the installed location:
```bash
pushd ${project.paths.project_build_prefix}
mv build build_BAK
ROCBLAS_TEST=/opt/rocm/bin/rocblas-test
ROCBLAS_SMOKE=/opt/rocm/bin/rocblas_smoke.yaml
# run tests
mv build_BAK build
popd
```
Test output location: `${project.paths.project_build_prefix}/test_detail*.xml`

**CentOS/SLES Test Execution**

Non-Ubuntu platforms run tests from the build staging directory:
```bash
cd ${project.paths.project_build_prefix}/build/release/clients/staging
ROCBLAS_TEST=./rocblas-test
ROCBLAS_SMOKE=./rocblas_smoke.yaml
# run tests
```
Test output location: `${project.paths.project_build_prefix}/build/release/clients/staging/*.xml`

Sources: [.jenkins/common.groovy:9-10,93-196]()

## GPU Architecture Selection

The CI/CD pipeline controls which GPU architectures are built using the `auxiliary.gfxTargetParser()` function and build flags.

### Architecture Selection Logic

```mermaid
flowchart TD
    subgraph "Jenkins Job Configuration"
        JOBNAMELIST["jobNameList definition<br/>ubuntu18:['gfx900']<br/>centos7:['gfx906']<br/>sles15sp1:['gfx906']"]
    end

    subgraph "auxiliary.gfxTargetParser()"
        PARSER["Parse platform.jenkinsLabel<br/>extract architecture<br/>set gfx_arch variable"]
    end

    subgraph "PR Label Check"
        GFXALL["pullRequest.labels.contains('gfxall')"]
    end

    subgraph "Build Flag Decision"
        NOGFXALL["NO gfxall label:<br/>dynamicOptions += ' -a $gfx_arch'<br/>Build single architecture"]
        YESGFXALL["YES gfxall label:<br/>No -a flag added<br/>Build all GPU_TARGETS"]
    end

    subgraph "install.sh Processing"
        AFLAG["-a flag:<br/>GPU_TARGETS=$gfx_arch"]
        NOAFLAG["No -a flag:<br/>GPU_TARGETS from CMakeLists.txt<br/>or environment variable"]
    end

    subgraph "CMake Configuration"
        GPUTARGETS["set GPU_TARGETS CMake variable"]
        TENSILE["Pass to Tensile:<br/>TensileCreateLibraryFiles"]
    end

    JOBNAMELIST --> PARSER
    PARSER --> GFXALL
    GFXALL -->|"No"| NOGFXALL
    GFXALL -->|"Yes"| YESGFXALL
    NOGFXALL --> AFLAG
    YESGFXALL --> NOAFLAG
    AFLAG --> GPUTARGETS
    NOAFLAG --> GPUTARGETS
    GPUTARGETS --> TENSILE
```

### Architecture Assignment by Pipeline

Each pipeline's `jobNameList` specifies which GPU architectures are tested on each platform:

**PreCheckin Pipeline** ([.jenkins/precheckin.groovy:104-106]()):
```groovy
def jobNameList = [
    "compute-rocm-dkms-no-npi":([
        ubuntu18:['gfx900'],
        centos7:['gfx906'],
        sles15sp1:['gfx906']
    ]),
    "compute-rocm-dkms-no-npi-hipclang":([
        ubuntu18:['gfx900'],
        centos7:['gfx906'],
        centos8:['gfx906'],
        sles15sp1:['gfx908']
    ])
]
```

**Extended Pipeline** ([.jenkins/extended.groovy:105-107]()):
Similar to PreCheckin with same architectures.

**Weekly Pipeline** ([.jenkins/weekly.groovy:70]()):
```groovy
def jobNameList = ["main":([ubuntu20:['gfx90a']])]
```

**MultiGPU Pipeline** ([.jenkins/multigpu.groovy:101]()):
```groovy
def jobNameList = ["compute-rocm-dkms-no-npi-hipclang":([ubuntu18:['4gfx906']])]
```
Note: `4gfx906` indicates a node with 4 GPUs of architecture gfx906.

### gfxTargetParser Function

The `auxiliary.gfxTargetParser()` function (from rocJenkins shared library) performs:
1. Parses `platform.jenkinsLabel` to extract architecture string (e.g., `'gfx900'`)
2. Handles multi-GPU labels (e.g., `'4gfx906'` → `'gfx906'`)
3. Handles xnack variants (e.g., `'gfx906:xnack+'` on ASAN builds)
4. Sets shell variable `$gfx_arch` for use in build commands

Referenced at [.jenkins/common.groovy:82]().

### Architecture-Specific Considerations

**Develop Branch Special Case** ([.jenkins/common.groovy:71-75]()):
```groovy
else if (env.BRANCH_NAME ==~ /develop/ && platform.jenkinsLabel.contains('gfx908'))
{
    // gfx908 nodes have too few CPU cores to build full fat library
    dynamicOptions = dynamicOptions + ' -a "gfx908;gfx1101"'
}
```
On develop branch for gfx908 nodes, builds minimal fat binary with gfx908 and gfx1101 only.

**ASAN Builds** ([.jenkins/common.groovy:45-50]()):
For address sanitizer builds, the `$gfx_arch` may include xnack specification (e.g., `gfx906:xnack+`), which is passed through to the `-a` flag.

**Supported Architectures**

The full list of supported architectures is defined in the top-level CMakeLists.txt. Common CI-tested architectures:
- `gfx900` (Vega 10) - Primary testing on Ubuntu 18
- `gfx906` (Vega 20, MI50/MI60) - Testing on CentOS 7, SLES 15
- `gfx908` (MI100) - Testing on SLES 15
- `gfx90a` (MI200 series) - Weekly testing on Ubuntu 20
- `gfx942` (MI300 series) - Special testing with hipBLASLt
- `gfx1101` (RDNA 2) - Minimal coverage in develop builds

Sources: [.jenkins/common.groovy:42-75,82](), [.jenkins/precheckin.groovy:104-107](), [.jenkins/extended.groovy:105-107](), [.jenkins/weekly.groovy:70](), [.jenkins/multigpu.groovy:101]()

## Test Execution Details

The CI/CD pipeline executes the `rocblas-test` binary (Google Test executable) with environment variables and command-line filters to control test behavior.

### Test Command Construction

```mermaid
flowchart TD
    subgraph "Test Binary Location"
        UBUNTUBINARY["Ubuntu platforms:<br/>ROCBLAS_TEST=/opt/rocm/bin/rocblas-test<br/>ROCBLAS_SMOKE=/opt/rocm/bin/rocblas_smoke.yaml"]
        OTHERBINARY["CentOS/SLES:<br/>ROCBLAS_TEST=./rocblas-test<br/>ROCBLAS_SMOKE=./rocblas_smoke.yaml"]
    end

    subgraph "Base Environment"
        RAMGB["ROCBLAS_CLIENT_RAM_GB_LIMIT=90"]
        HELPWANTED["GTEST_LISTENER=PASS_LINE_IN_LOG<br/>if helpWanted label"]
        USEHIPBLASLT["ROCBLAS_USE_HIPBLASLT=1<br/>if envUseHipblasLT label + gfx942"]
    end

    subgraph "Test Execution Variants"
        MAINTESTS["Main Test Run:<br/>$ROCBLAS_TEST --gtest_output=xml<br/>--gtest_color=yes<br/>--gtest_filter=\${settings.gfilter}-*known_bug*"]
        HMMTESTS["HMM Test Run (nightly + gfx90a/942):<br/>HSA_XNACK=1 $ROCBLAS_TEST<br/>--gtest_output=xml:test_detail_hmm.xml<br/>--gtest_filter=*HMM*-*known_bug*"]
        CHECKNUMTESTS["Check Numerics (weekly only):<br/>ROCBLAS_CHECK_NUMERICS=6 $ROCBLAS_TEST<br/>--gtest_output=xml --yaml $ROCBLAS_SMOKE"]
    end

    subgraph "Exit Code Checking"
        EXITCHECK["if (( $? != 0 )); then exit 1; fi<br/>after each test command"]
    end

    UBUNTUBINARY --> RAMGB
    OTHERBINARY --> RAMGB
    RAMGB --> HELPWANTED
    HELPWANTED --> USEHIPBLASLT
    USEHIPBLASLT --> MAINTESTS
    MAINTESTS --> EXITCHECK
    EXITCHECK --> HMMTESTS
    HMMTESTS --> EXITCHECK
    EXITCHECK --> CHECKNUMTESTS
    CHECKNUMTESTS --> EXITCHECK
```

### Environment Variables

| Variable | Value | Purpose | Set Location |
|----------|-------|---------|--------------|
| `ROCBLAS_CLIENT_RAM_GB_LIMIT` | `90` | Memory limit for test client (was 95, reduced due to OOM kills) | [.jenkins/common.groovy:108]() |
| `ROCBLAS_CHECK_NUMERICS` | `6` | Enable numeric checking: report status (4) + log on fail (2) | [.jenkins/common.groovy:109]() |
| `GTEST_LISTENER` | `PASS_LINE_IN_LOG` | Verbose per-test output (enabled by `helpWanted` label) | [.jenkins/common.groovy:114]() |
| `ROCBLAS_USE_HIPBLASLT` | `1` | Force hipBLASLt backend (enabled by `envUseHipblasLT` label on gfx942) | [.jenkins/common.groovy:118]() |
| `HSA_XNACK` | `1` | Enable unified memory for HMM tests and ASAN builds | [.jenkins/common.groovy:126,213]() |
| `LD_LIBRARY_PATH` | ASAN paths | ASAN runtime library paths for address sanitizer builds | [.jenkins/common.groovy:202-214]() |
| `ASAN_OPTIONS` | `detect_leaks=0` | Disable leak detection in ASAN builds | [.jenkins/common.groovy:214]() |
| `ASAN_SYMBOLIZER_PATH` | `/opt/rocm/llvm/bin/llvm-symbolizer` | Symbolizer for ASAN stack traces | [.jenkins/common.groovy:210]() |

### Test Categories and GTest Filters

Test categories are defined in YAML files and filtered via `--gtest_filter`:

| Pipeline | settings.gfilter | Excluded Pattern | Test Categories Included |
|----------|------------------|------------------|--------------------------|
| PreCheckin | `*quick*:*pre_checkin*` | `-*known_bug*` | Quick validation + basic functionality |
| Extended | `*nightly*` | `-*known_bug*` | Comprehensive nightly tests |
| Debug | `*quick*:*pre_checkin*` | `-*known_bug*` | Quick validation + basic functionality |
| Weekly | `*stress*:*HMM*:` | `-*known_bug*` | Stress tests + Heterogeneous Memory Management |
| MultiGPU | `*multi_gpu*` | `-*known_bug*` | Multi-GPU scenarios |
| Static/StaticLibrary | `*quick*:*pre_checkin*` | `-*known_bug*` | Quick validation + basic functionality |
| ASAN | `*quick*:*pre_checkin*` | `-*known_bug*` | Quick validation + basic functionality |

Test naming convention: `*blas{1,2,3}[_tensile]/{category}*`
- Examples: `*blas3_tensile/pre_checkin*`, `*blas2/nightly*`, `*blas1/quick*`

### Test XML Output

All test runs produce XML output for Jenkins:
- Standard location: `${project.paths.project_build_prefix}/build/release/clients/staging/*.xml`
- Ubuntu installed tests: `${project.paths.project_build_prefix}/test_detail*.xml`
- HMM tests: `test_detail_hmm.xml`

The XML files are parsed by Jenkins to display test results, track failures, and generate trends.

Sources: [.jenkins/common.groovy:88-229](), [.jenkins/precheckin.groovy:16-18](), [.jenkins/extended.groovy:17-19](), [.jenkins/weekly.groovy:16-18]()

## Package Creation and Artifact Management

The `runPackageCommand` function creates distributable packages using CPack and archives them as Jenkins artifacts.

### Package Generation Process

```mermaid
flowchart TD
    subgraph "Input Artifacts"
        LIBSO["librocblas.so<br/>librocblas.so.5<br/>librocblas.so.5.0.0"]
        TENSILELIB["librocblas-tensile.so<br/>Tensile kernels"]
        HEADERS["Include files:<br/>rocblas.h<br/>rocblas-functions.h<br/>rocblas-types.h"]
        CLIENTS["Client binaries:<br/>rocblas-test<br/>rocblas-bench"]
        YAML["rocblas_smoke.yaml<br/>test configuration"]
    end

    subgraph "runPackageCommand()"
        BUILDTYPEDIR["buildTypeDir selection:<br/>debug ? 'debug' : 'release'"]
        MAKEPACKAGE["platform.makePackage():<br/>invokes CPack<br/>path: project_build_prefix/build/buildTypeDir"]
        ARCHIVE["platform.archiveArtifacts():<br/>saves to Jenkins"]
    end

    subgraph "Package Output"
        DEBPKG["rocblas_5.0.0-*.deb<br/>Debian/Ubuntu package"]
        RPMPKG["rocblas-5.0.0-*.rpm<br/>RPM package (CentOS/SLES)"]
    end

    subgraph "Cleanup"
        CLEANCMD["Remove build intermediates:<br/>find -name '*.o.d' -delete<br/>find -name '*.o' -delete<br/>find -type d -name '*build_tmp*' -exec rm -rf {}<br/>find -type d -name '*_CPack_Packages*' -exec rm -rf {}"]
    end

    LIBSO --> MAKEPACKAGE
    TENSILELIB --> MAKEPACKAGE
    HEADERS --> MAKEPACKAGE
    CLIENTS --> MAKEPACKAGE
    YAML --> MAKEPACKAGE
    
    BUILDTYPEDIR --> MAKEPACKAGE
    MAKEPACKAGE --> DEBPKG
    MAKEPACKAGE --> RPMPKG
    MAKEPACKAGE --> ARCHIVE
    ARCHIVE --> CLEANCMD
```

### Package Contents

**DEB Package** (Ubuntu):
- Libraries: `/opt/rocm/lib/librocblas.so*`, `/opt/rocm/lib/librocblas-tensile.so`
- Headers: `/opt/rocm/include/rocblas/`
- Binaries: `/opt/rocm/bin/rocblas-test`, `/opt/rocm/bin/rocblas-bench`
- Configuration: `/opt/rocm/bin/rocblas_smoke.yaml`
- Dependencies: `hip-rocclr`, optionally `hipblaslt` and others

**RPM Package** (CentOS/SLES):
Similar structure with RPM-specific metadata and dependencies.

### Cleanup Operations

The cleanup step at [.jenkins/common.groovy:269-276]() removes:
- `*.o.d` - Dependency files
- `*.o` - Object files
- `*build_tmp*` - Temporary build directories
- `*_CPack_Packages*` - CPack staging directories

This reduces disk usage on CI nodes after package creation.

Sources: [.jenkins/common.groovy:263-278]()

## Pipeline Scheduling and Triggering

Each pipeline defines cron-based scheduling in its `propertyList` configuration.

### Cron Schedule Table

| Pipeline | Cron Expression | Schedule Description | Configuration Location |
|----------|-----------------|----------------------|------------------------|
| precheckin.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/precheckin.groovy:99-101]() |
| extended.groovy | `0 1 * * 0` | Sunday at 1:00 AM | [.jenkins/extended.groovy:100-102]() |
| debug.groovy | `0 1 * * 0` | Sunday at 1:00 AM | [.jenkins/debug.groovy:60-62]() |
| weekly.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/weekly.groovy:67]() |
| multigpu.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/multigpu.groovy:98]() |
| staticlibrary.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/staticlibrary.groovy:90]() |
| static.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/static.groovy:92-94]() |
| asan.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/asan.groovy:98-100]() |
| staticanalysis.groovy | `0 1 * * 6` | Saturday at 1:00 AM | [.jenkins/staticanalysis.groovy:33-35]() |

### Pipeline Trigger Configuration

Pipelines use `pipelineTriggers([cron('...')])` to configure automated builds:

```groovy
def propertyList = [
    "compute-rocm-dkms-no-npi":[pipelineTriggers([cron('0 1 * * 6')])],
    "compute-rocm-dkms-no-npi-hipclang":[pipelineTriggers([cron('0 1 * * 6')])]
]
```

This is processed by `auxiliary.addCommonProperties()` from the rocJenkins shared library.

### Manual and PR-Triggered Builds

All pipelines can be manually triggered through Jenkins UI. Pull request builds are triggered automatically when:
- A pull request is created or updated
- The PR targets a branch configured in the pipeline (typically `develop` or `main`)

PR builds may skip certain pipelines based on configuration or run with modified parameters based on PR labels.

Sources: [.jenkins/precheckin.groovy:99-114](), [.jenkins/extended.groovy:100-115](), [.jenkins/debug.groovy:60-75](), [.jenkins/weekly.groovy:67-78](), [.jenkins/multigpu.groovy:98-109]()

## Common Issues and Troubleshooting

Common CI/CD pipeline issues and their solutions:

1. **Test failures on specific architectures**:
   - Check architecture-specific optimizations
   - Verify test parameters are appropriate for the architecture

2. **Dependency issues**:
   - Ensure required libraries are available in the Docker image
   - Check compatibility of dependency versions

3. **Memory-related issues**:
   - Adjust `ROCBLAS_CLIENT_RAM_GB_LIMIT` environment variable (default: 90GB)
   - Split large test cases or reduce batch sizes

4. **Build timeout issues**:
   - Build only necessary GPU architectures using `-a` flag
   - Disable components not needed for testing with appropriate flags

5. **HipBLASLt integration issues**:
   - Add "noHipblasLT" label to PR if necessary
   - Check compatibility between rocBLAS and HipBLASLt versions

Sources: [.jenkins/common.groovy:102-127](), [.jenkins/common.groovy:33-66]()

---

