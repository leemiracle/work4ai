<!-- source: DeepWiki mcp.deepwiki.com · repo srsran/srsRAN_Project · page 6 Build System, Testing, and CI/CD · fetched 2026-11-19 -->

# Build System, Testing, and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [.gitlab/ci-shared/build.yml](.gitlab/ci-shared/build.yml)
- [.gitlab/ci-shared/plugin.yml](.gitlab/ci-shared/plugin.yml)
- [.gitlab/ci-shared/template.yml](.gitlab/ci-shared/template.yml)
- [.gitlab/ci/build.yml](.gitlab/ci/build.yml)
- [.gitlab/ci/builders.yml](.gitlab/ci/builders.yml)
- [.gitlab/ci/builders/archlinux/Dockerfile](.gitlab/ci/builders/archlinux/Dockerfile)
- [.gitlab/ci/builders/changed_tests.py](.gitlab/ci/builders/changed_tests.py)
- [.gitlab/ci/builders/debian-rtsan/Dockerfile](.gitlab/ci/builders/debian-rtsan/Dockerfile)
- [.gitlab/ci/builders/debian/Dockerfile](.gitlab/ci/builders/debian/Dockerfile)
- [.gitlab/ci/builders/fedora/Dockerfile](.gitlab/ci/builders/fedora/Dockerfile)
- [.gitlab/ci/builders/pyproject.toml](.gitlab/ci/builders/pyproject.toml)
- [.gitlab/ci/builders/ram_reporter.py](.gitlab/ci/builders/ram_reporter.py)
- [.gitlab/ci/builders/rhel/Dockerfile](.gitlab/ci/builders/rhel/Dockerfile)
- [.gitlab/ci/builders/version.yml](.gitlab/ci/builders/version.yml)
- [.gitlab/ci/docker.yml](.gitlab/ci/docker.yml)
- [.gitlab/ci/plugin_version.txt](.gitlab/ci/plugin_version.txt)
- [.gitlab/ci/release.yml](.gitlab/ci/release.yml)
- [.gitlab/ci/release/auto_merge.sh](.gitlab/ci/release/auto_merge.sh)
- [.gitlab/ci/release/update_headers.sh](.gitlab/ci/release/update_headers.sh)
- [.gitlab/ci/schedules.yml](.gitlab/ci/schedules.yml)
- [.gitlab/ci/trx.yml](.gitlab/ci/trx.yml)
- [.gitlab/configuration.json](.gitlab/configuration.json)
- [.gitlab/run_custom_pipeline.py](.gitlab/run_custom_pipeline.py)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/scripts/build_dpdk.sh](docker/scripts/build_dpdk.sh)
- [docker/scripts/build_rohc.sh](docker/scripts/build_rohc.sh)
- [docker/scripts/build_uhd.sh](docker/scripts/build_uhd.sh)
- [docker/scripts/builder.sh](docker/scripts/builder.sh)
- [docker/scripts/install_dependencies.sh](docker/scripts/install_dependencies.sh)
- [docker/scripts/install_dpdk_dependencies.sh](docker/scripts/install_dpdk_dependencies.sh)
- [docker/scripts/install_rohc_dependencies.sh](docker/scripts/install_rohc_dependencies.sh)
- [docker/scripts/install_uhd_dependencies.sh](docker/scripts/install_uhd_dependencies.sh)

</details>



## Purpose and Scope

This document describes the development infrastructure used in the srsRAN Project, covering three primary areas:

1. **Build System**: CMake configuration, Docker containerization, and cross-platform compilation
2. **CI/CD Pipeline**: GitLab-based automation for building, testing, and releasing software
3. **E2E Testing**: Comprehensive end-to-end validation using the Retina framework

The infrastructure supports multiple architectures (x86-64 AVX2/AVX512, ARM64), operating systems (Ubuntu, Debian, RHEL, ArchLinux), and deployment scenarios (ZMQ simulation, real RF hardware, professional test equipment). For information about the applications being built, see [Applications and Configuration](#2). For details on protocol stack components being tested, see [Control Plane Components](#3), [User Plane Components](#4), and [MAC Scheduler](#5).

**Sources:** [.gitlab-ci.yml:1-738](), [.gitlab/ci/build.yml:1-1316](), [docker/Dockerfile:1-178]()

## Build System and Docker

The build system provides automated compilation and packaging infrastructure supporting multiple platforms, compilers, and configurations. It consists of CMake build scripts, Docker images for consistent build environments, and helper scripts for dependency management.

### CMake Build Configuration

The build system is orchestrated by `builder.sh` [docker/scripts/builder.sh:1-259](), which provides a unified interface for configuring and building the project:

**builder.sh Command Line Interface:**

```bash
builder.sh -args /folder
  -b | --build-folder    # Build folder, default: build
  -x | --cache-folder    # ccache folder, default: ccache
  -r | --clean-build     # Clean build folder, default: True
  -c | --compiler        # gcc or clang
  -m | --make            # Args to pass to make
  -u | --uhd             # UHD version
  -d | --dpdk            # DPDK version
  [cmake args...]        # Extra args passed to cmake
  /folder                # Source directory (last parameter)
```

**Build Process Flow:**

```mermaid
graph TB
    subgraph "builder.sh Execution Flow"
        PARSE["Parse Arguments<br/>--compiler, --uhd, --dpdk<br/>--make, --build-folder"]
        SETUP_ENV["Setup Environment<br/>export CC/CXX<br/>export ROHC_DIR=/opt/rohc<br/>export UHD_DIR=/opt/uhd/VERSION<br/>export DPDK_DIR=/opt/dpdk/VERSION"]
        SETUP_CACHE["Setup ccache<br/>export CCACHE_BASEDIR<br/>export CCACHE_DIR<br/>export CCACHE_COMPILERCHECK=content"]
        CLEAN["Conditional Clean<br/>rm -Rf build/<br/>if CLEAN_BUILD=True"]
        CMAKE_SETUP["cmake configure<br/>CCACHE_CMAKE_ARGS<br/>cmake [args] ..<br/>Save output to cmake_output.log"]
        EXTRACT_TARGETS["Extract Targets<br/>Parse cmake_output.log<br/>Find 'Adding binary target:'<br/>Build target list"]
        CMAKE_BUILD["cmake build<br/>cmake --build .<br/>-- [make args] [targets]"]
        CACHE_STATS["ccache Statistics<br/>ccache -sv"]
    end
    
    PARSE --> SETUP_ENV
    SETUP_ENV --> SETUP_CACHE
    SETUP_CACHE --> CLEAN
    CLEAN --> CMAKE_SETUP
    CMAKE_SETUP --> EXTRACT_TARGETS
    EXTRACT_TARGETS --> CMAKE_BUILD
    CMAKE_BUILD --> CACHE_STATS
```

**Key Environment Setup:**

The builder script configures multiple dependency paths based on provided versions:

```bash
# ROHC library (always available)
export ROHC_DIR="/opt/rohc"

# UHD setup (if --uhd specified)
if [[ -n "$UHD_VERSION" ]]; then
    export UHD_DIR="/opt/uhd/$UHD_VERSION"
fi

# DPDK setup (if --dpdk specified, with AVX2/AVX512 aliasing)
if [[ -n "$DPDK_VERSION" ]]; then
    # Create symlink for _avx2/_avx512 versions to base name
    if [[ $DPDK_VERSION == *_* ]]; then
        DPDK_VERSION_BASE=${DPDK_VERSION%_*}
        ln -s "/opt/dpdk/$DPDK_VERSION" "/opt/dpdk/$DPDK_VERSION_BASE"
    fi
    export DPDK_DIR="/opt/dpdk/$DPDK_VERSION"
fi

# ARM Performance Libraries (ARM64 only)
if [[ "$ARCH" == "aarch64" ]]; then
    if ARMPL_DIR=$(ls -d /opt/arm/armpl_* 2>/dev/null); then
        export ARMPL_DIR
    fi
fi
```

**Sources:** [docker/scripts/builder.sh:142-209]()

### Multi-Platform Docker Images

The project maintains Docker builder images for multiple platforms, created by [.gitlab/ci/builders.yml:1-1037](). These images provide consistent build environments with pre-installed dependencies.

**Builder Image Structure:**

```mermaid
graph TB
    subgraph "Debian-based Builders"
        UBUNTU_BASE["ubuntu:VERSION<br/>Base OS image"]
        DEBIAN_DEPS["Install Dependencies<br/>cmake, make, gcc, g++<br/>clang, llvm, lld, mold<br/>ccache, gcovr, valgrind<br/>python3, git, gdb"]
        BUILDER_SCRIPTS["Add Build Scripts<br/>/usr/local/bin/builder.sh<br/>/usr/local/bin/install_dependencies.sh<br/>/usr/local/bin/changed_tests.py<br/>/usr/local/bin/ram_reporter.py"]
        PREBUILT_DEPS["Copy Pre-built Dependencies<br/>/opt/rohc (ROHC library)<br/>/opt/uhd (multiple versions)<br/>/opt/dpdk (multiple versions)"]
        
        UBUNTU_BASE --> DEBIAN_DEPS
        DEBIAN_DEPS --> BUILDER_SCRIPTS
        BUILDER_SCRIPTS --> PREBUILT_DEPS
    end
    
    subgraph "ArchLinux Builders"
        ARCH_BASE["archlinux:VERSION<br/>Base OS image"]
        ARCH_DEPS["pacman Install<br/>cmake, base-devel<br/>clang, ccache<br/>python-pip, valgrind"]
        ARCH_SCRIPTS["Add Build Scripts<br/>Same as Debian"]
        
        ARCH_BASE --> ARCH_DEPS
        ARCH_DEPS --> ARCH_SCRIPTS
    end
    
    subgraph "RHEL Builders"
        RHEL_BASE["ubi8:pre-builder<br/>Red Hat base"]
        RHEL_GCC["gcc-toolset-12<br/>Modern compiler"]
        RHEL_GTEST["Build gtest<br/>From source"]
        
        RHEL_BASE --> RHEL_GCC
        RHEL_GCC --> RHEL_GTEST
    end
```

**Supported Platforms Matrix:**

| Platform | Architectures | Compilers | Image Tag Format |
|----------|---------------|-----------|------------------|
| Ubuntu 22.04 | amd64, arm64 | gcc, clang | `builder-ubuntu-22.04:VERSION-ARCH` |
| Ubuntu 24.04 | amd64, arm64 | gcc, clang | `builder-ubuntu-24.04:VERSION-ARCH` |
| Ubuntu 25.04 | amd64, arm64 | gcc, clang | `builder-ubuntu-25.04:VERSION-ARCH` |
| Ubuntu 25.10 | amd64, arm64 | gcc, clang | `builder-ubuntu-25.10:VERSION-ARCH` |
| Debian 12 | amd64 | gcc, clang | `builder-debian-12:VERSION-amd64` |
| ArchLinux | amd64 | gcc, clang | `builder-archlinux-latest:VERSION-amd64` |
| RHEL 8 | amd64 | gcc-toolset-12 | `builder-rhel-8:VERSION-amd64` |

**Sources:** [.gitlab/ci/builders.yml:398-459](), [.gitlab/ci/builders/debian/Dockerfile:1-38](), [.gitlab/ci/builders/archlinux/Dockerfile:1-38](), [.gitlab/ci/builders/rhel/Dockerfile:1-36]()

### Dependency Pre-building

To accelerate CI builds, dependencies are compiled once and cached in the GitLab package registry. The build pipeline has dedicated jobs for each dependency:

**ROHC Build Process:**

```mermaid
graph LR
    CHECK_REGISTRY["Check Registry<br/>curl package API<br/>ubuntu-VERSION-ARCH"]
    REUSE["Reuse Binary<br/>tar -xf rohc.tar.gz<br/>Return cached"]
    BUILD["Build ROHC<br/>install_rohc_dependencies.sh<br/>build_rohc.sh MARCH NCORES<br/>Output: /opt/rohc"]
    PUBLISH["Publish to Registry<br/>tar -czf rohc.tar.gz<br/>curl --upload-file"]
    
    CHECK_REGISTRY -->|200 OK| REUSE
    CHECK_REGISTRY -->|404 Not Found| BUILD
    BUILD --> PUBLISH
```

**UHD Build Process:**

UHD (USRP Hardware Driver) is compiled for specific versions:

```bash
# From docker/scripts/build_uhd.sh
main() {
    local uhd_version=$1  # e.g., 4.7.0.0
    local arch="${2:-native}"  # e.g., x86-64-v3
    local ncores="${3:-$(nproc)}"
    
    cd /tmp
    git clone --depth 1 --branch "v${uhd_version}" https://github.com/EttusResearch/uhd.git
    cd uhd/host
    mkdir build && cd build
    cmake -DCMAKE_INSTALL_PREFIX="/opt/uhd/${uhd_version}" \
          -DCMAKE_CXX_FLAGS="-march=${arch}" ..
    make -j"${ncores}"
    make install
}
```

**DPDK Build Process:**

DPDK (Data Plane Development Kit) uses Meson build system:

```bash
# From docker/scripts/build_dpdk.sh
main() {
    local dpdk_version=$1  # e.g., 24.11.2
    local arch="${2:-native}"  # x86-64-v3, x86-64-v4
    local ncores="${3:-$(nproc)}"
    
    cd /tmp
    curl -L "https://fast.dpdk.org/rel/dpdk-${dpdk_version}.tar.xz" | tar xJf -
    cd dpdk*"${dpdk_version}"
    meson setup build --prefix "/opt/dpdk/${dpdk_version}" \
          -Dcpu_instruction_set="${arch}"
    meson compile -j "${ncores}" -C build
    meson install -C build
}
```

**Dependency Versions Matrix:**

| Dependency | Ubuntu 22.04 | Ubuntu 24.04 | Ubuntu 25.04/25.10 | Purpose |
|------------|-------------|--------------|-------------------|---------|
| **UHD** | 4.3.0.0, 4.4.0.0, 4.6.0.0, 4.7.0.0, 4.8.0.0 | 4.6.0.0 (default), 4.7.0.0, 4.8.0.0 | 4.7.0.0 (default), 4.8.0.0 | USRP radio support |
| **DPDK** | 21.08, 22.11.8, 23.11.4, 24.11.2 | 23.11.4, 24.11.2 | 24.11.2 | High-speed packet I/O |
| **ROHC** | Single version (built for target arch) | Single version | Single version | RoHC compression |

**DPDK ISA-Specific Builds:**

DPDK is built with three different instruction set optimizations for x86-64:

- **No ISA**: `x86-64` baseline, maximum compatibility
- **AVX2**: `x86-64-v3` with `_avx2` suffix, optimized for Haswell+
- **AVX512**: `x86-64-v4` with `_avx512` suffix, optimized for Skylake-X+

The builder script creates symlinks to remove the suffix when used [docker/scripts/builder.sh:186-199]().

**Sources:** [.gitlab/ci/builders.yml:84-230](), [docker/scripts/build_uhd.sh:1-45](), [docker/scripts/build_dpdk.sh:1-45](), [docker/scripts/build_rohc.sh:1-45]()

### Docker Runtime Images

The project provides runtime Docker images for deploying the gNB. The multi-stage Dockerfile [docker/Dockerfile:1-178]() produces optimized images:

**Multi-Stage Docker Build:**

```mermaid
graph TB
    subgraph "Stage 1: builder-base"
        BASE["ubuntu:OS_VERSION"]
        ADD_SRC["ADD . /src<br/>Complete repository"]
        INSTALL_DEPS["Install Build Dependencies<br/>install_dependencies.sh<br/>install_uhd_dependencies.sh<br/>install_dpdk_dependencies.sh"]
    end
    
    subgraph "Stage 2: builder-rohc"
        BUILD_ROHC["Build ROHC<br/>build_rohc.sh MARCH NCORES<br/>Output: /opt/rohc"]
    end
    
    subgraph "Stage 3: builder"
        COPY_ROHC["COPY --from=builder-rohc<br/>/opt/rohc → /opt/rohc"]
        BUILD_UHD_DPDK["Build UHD & DPDK<br/>build_uhd.sh VERSION MARCH<br/>build_dpdk.sh VERSION MARCH"]
        BUILD_SRSRAN["Build srsRAN<br/>builder.sh -c COMPILER<br/>-DBUILD_TESTING=False<br/>-DENABLE_UHD=On -DENABLE_DPDK=On<br/>make install to /opt/srs"]
    end
    
    subgraph "Stage 4: runtime"
        COPY_BINS["COPY --from=builder<br/>/opt/rohc → /opt/rohc<br/>/opt/uhd → /opt/uhd<br/>/opt/dpdk → /opt/dpdk<br/>/opt/srs → /usr/local"]
        INSTALL_RUNTIME["Install Runtime Dependencies<br/>No build tools<br/>Libraries only"]
        SET_LDPATH["ENV LD_LIBRARY_PATH<br/>/opt/rohc/lib<br/>/opt/uhd/VERSION/lib<br/>/opt/dpdk/VERSION/lib"]
    end
    
    subgraph "Stage 5: spdx-merger"
        GEN_SBOM["Generate Container SBOM<br/>syft dir:/rootfs<br/>Output: container.spdx"]
        MERGE_SBOM["Merge Build + Container<br/>spdxmerge<br/>Output: merged-SBoM-deep.spdx"]
    end
    
    subgraph "Stage 6: Final"
        COPY_SPDX["COPY --from=spdx-merger<br/>merged-SBoM-deep.spdx<br/>→ /usr/local/etc/srsran_image.spdx"]
    end
    
    BASE --> ADD_SRC
    ADD_SRC --> INSTALL_DEPS
    INSTALL_DEPS --> BUILD_ROHC
    BUILD_ROHC --> COPY_ROHC
    COPY_ROHC --> BUILD_UHD_DPDK
    BUILD_UHD_DPDK --> BUILD_SRSRAN
    BUILD_SRSRAN --> COPY_BINS
    COPY_BINS --> INSTALL_RUNTIME
    INSTALL_RUNTIME --> SET_LDPATH
    SET_LDPATH --> GEN_SBOM
    GEN_SBOM --> MERGE_SBOM
    MERGE_SBOM --> COPY_SPDX
```

**Build Arguments:**

```dockerfile
# From docker/Dockerfile
ARG OS_VERSION=24.04
ARG UHD_VERSION=4.7.0.0
ARG DPDK_VERSION=24.11.2
ARG MARCH=native           # or x86-64-v3, x86-64-v4, armv8.2-a+crypto
ARG NUM_JOBS=""            # Empty for nproc
ARG EXTRA_CMAKE_ARGS=""    # e.g., -DFORCE_DEBUG_INFO=On
```

**Runtime Image Contents:**

The final image includes:
- Executables: `gnb`, `srscu`, `srsdu`, `gnb_split_8`, `gnb_split_7_2`, `ru_emulator`
- Runtime libraries: UHD, DPDK, ROHC, FFTW, mbedTLS, SCTP, YAML-CPP
- SPDX SBOM: Software Bill of Materials at `/usr/local/etc/srsran_image.spdx`
- No build tools or source code (multi-stage optimization)

**Sources:** [docker/Dockerfile:21-178]()

### Build System Integration with CI

The CI pipeline uses the build system with various configurations:

**CI Build Template:**

```yaml
# From .gitlab/ci-shared/build.yml
.build_and_unit_template:
  image: ${CR_REGISTRY_URI}/srsgnb/builder-${OS}:${DOCKER_BUILDER_VERSION}
  variables:
    OS: "ubuntu-24.04"
    COMPILER: "gcc"
    CMAKE_BUILD_TYPE: ""  # Empty for default
    MARCH: ""             # Empty for native
    ENABLE_FFTW: ""       # Empty for default
    ENABLE_UHD: ""
    ENABLE_DPDK: ""
    ENABLE_GCOV: ""       # Coverage instrumentation
    ENABLE_ASAN: ""       # Address sanitizer
    ENABLE_TSAN: ""       # Thread sanitizer
  before_script:
    - |
      # Construct BUILD_CMD from variables
      for var in CMAKE_BUILD_TYPE LINKER ASSERT_LEVEL ENABLE_FFTW \
                 ENABLE_UHD ENABLE_DPDK MARCH; do
        if [ -n "${!var}" ]; then
          BUILD_ARGS="-D${var}=${!var} ${BUILD_ARGS}"
        fi
      done
    - |
      # Setup library paths
      export LD_LIBRARY_PATH=/opt/rohc/lib:${LD_LIBRARY_PATH}
      if [ -n "${DPDK_VERSION}" ]; then
        BUILD_CMD="-d ${DPDK_VERSION} ${BUILD_CMD}"
        export LD_LIBRARY_PATH=/opt/dpdk/${DPDK_VERSION}/lib/...:${LD_LIBRARY_PATH}
      fi
    - |
      # Define build and test functions
      build_srsran() {
        builder.sh -m "-j${KUBERNETES_CPU_REQUEST} ${SRS_TARGET}" ${BUILD_CMD} ${SRSRANDIR}
      }
      launch_tests_srsran() {
        cd ${SRSRANDIR}/build
        ctest -j${KUBERNETES_CPU_REQUEST} --schedule-random --output-on-failure
      }
```

**Sources:** [.gitlab/ci-shared/build.yml:4-132]()

## CI/CD Pipeline Architecture

The srsRAN Project employs a comprehensive GitLab CI/CD pipeline that orchestrates builds, tests, and releases across multiple environments. The pipeline is defined in [.gitlab-ci.yml:1-738]() with additional configuration in [.gitlab/ci/build.yml:1-1316](), [.gitlab/ci/e2e.yml:1-774](), and [.gitlab/ci/release.yml:1-665]().

### Pipeline Stages and Flow

```mermaid
graph TB
    subgraph "Merge Request Pipeline"
        MR_CI["ci stage<br/>Plugin Resolution<br/>Builder Triggers"]
        MR_STATIC["static stage<br/>Headers Check<br/>Include Guards<br/>Code Format<br/>clang-tidy incremental"]
        MR_BUILD["build and unit tests<br/>smoke relwithdeb cached<br/>intermediate commits<br/>valgrind changed tests"]
        MR_MANUAL["manual stage<br/>smoke zmq<br/>User-triggered tests"]
        MR_DOC["documentation<br/>unit coverage<br/>Coverage Report"]
        MR_POST[".post<br/>validate blocked MRs"]
    end
    
    subgraph "Nightly Pipeline"
        NIGHT_BUILD["build and unit tests<br/>smoke release update cache<br/>Matrix: ubuntu/rhel/archlinux<br/>Matrix: gcc/clang<br/>Matrix: Release/Debug"]
        NIGHT_ZMQ["zmq stage<br/>amari 1-64 UEs<br/>CUDU split tests<br/>RIC tests"]
        NIGHT_TM["test mode stage<br/>test mode ue<br/>test mode ru<br/>sanitizer variants"]
        NIGHT_RF["rf stage<br/>android b200/x300<br/>amari b200<br/>viavi tests"]
        NIGHT_STATIC["static analysis<br/>clang-tidy<br/>cppcheck<br/>clangsa"]
        NIGHT_DOC["documentation<br/>unit coverage dev<br/>pages deployment"]
    end
    
    subgraph "Release Pipeline"
        REL_PRE["pre private<br/>check version updated<br/>generate testvector tar"]
        REL_PRIV["private<br/>update private branch<br/>update plugins"]
        REL_PUB["public<br/>push to GitHub<br/>sync branches"]
        REL_POST["post release<br/>create GitLab release<br/>upload artifacts"]
    end
    
    MR_CI --> MR_STATIC
    MR_STATIC --> MR_BUILD
    MR_BUILD --> MR_MANUAL
    MR_BUILD --> MR_DOC
    MR_DOC --> MR_POST
    
    NIGHT_BUILD --> NIGHT_STATIC
    NIGHT_BUILD --> NIGHT_ZMQ
    NIGHT_ZMQ --> NIGHT_TM
    NIGHT_TM --> NIGHT_RF
    NIGHT_RF --> NIGHT_DOC
    
    REL_PRE --> REL_PRIV
    REL_PRIV --> REL_PUB
    REL_PUB --> REL_POST
```

**Sources:** [.gitlab-ci.yml:44-60](), [.gitlab/ci/build.yml:1-255]()

The pipeline consists of three primary workflows:

| Workflow | Trigger | Purpose | Duration |
|----------|---------|---------|----------|
| Merge Request | Git push to MR | Fast validation of changes | 1-2 hours |
| Nightly | Scheduled at 23:00 CET | Comprehensive testing matrix | 8-12 hours |
| Release | Git tag creation | Package and publish releases | 2-4 hours |

### Build Job Matrix

The build system generates multiple configurations to ensure compatibility across platforms and build types. The primary build job template is `.build_and_unit_template` defined in [.gitlab/ci-shared/build.yml:4-132]().

**Build Configuration Variables:**

```mermaid
graph LR
    subgraph "Platform Variables"
        OS["OS<br/>ubuntu-22.04/24.04/25.04/25.10<br/>debian-11/12<br/>rhel-8<br/>archlinux-latest"]
        COMPILER["COMPILER<br/>gcc<br/>clang"]
        INFRASTRUCTURE_TAG["INFRASTRUCTURE_TAG<br/>amd64 (x86-64 baseline)<br/>amd64-avx2 (x86-64-v3)<br/>amd64-avx2-avx512 (x86-64-v4)<br/>arm64 (armv8-a)"]
        MARCH["MARCH<br/>x86-64 / x86-64-v3 / x86-64-v4<br/>armv8-a / armv8.2-a+crypto+fp16"]
    end
    
    subgraph "Build Type Variables"
        CMAKE_BUILD_TYPE["CMAKE_BUILD_TYPE<br/>Release<br/>RelWithDebInfo<br/>Debug"]
        ASSERT_LEVEL["ASSERT_LEVEL<br/>MINIMAL<br/>NORMAL<br/>PARANOID"]
        LINKER["LINKER<br/>mold (fast)<br/>lld<br/>ld (default)"]
    end
    
    subgraph "Feature Flags"
        ENABLE_FFTW["ENABLE_FFTW<br/>True/False"]
        ENABLE_MKL["ENABLE_MKL<br/>Intel MKL (x86-64)"]
        ENABLE_ARMPL["ENABLE_ARMPL<br/>ARM Perf Libs (arm64)"]
        ENABLE_UHD["ENABLE_UHD<br/>USRP support"]
        ENABLE_DPDK["ENABLE_DPDK<br/>DPDK support"]
        ENABLE_ZEROMQ["ENABLE_ZEROMQ<br/>ZMQ RF simulator"]
    end
    
    subgraph "Testing Flags"
        TEST_MODE["TEST_MODE<br/>default<br/>coverage<br/>valgrind<br/>tsan<br/>asan<br/>none"]
        ENABLE_GCOV["ENABLE_GCOV<br/>Coverage instrumentation"]
        ENABLE_ASAN["ENABLE_ASAN<br/>Address Sanitizer"]
        ENABLE_TSAN["ENABLE_TSAN<br/>Thread Sanitizer"]
        ENABLE_UBSAN["ENABLE_UBSAN<br/>UB Sanitizer"]
    end
    
    subgraph "Output Artifacts"
        BINARIES["Build Artifacts<br/>gnb, srscu, srsdu executables<br/>Stored in build/ directory"]
        XUNIT["Test Results<br/>xunit.xml<br/>JUnit-format test report"]
        COVERAGE["Coverage Report<br/>coverage.xml<br/>Cobertura format"]
        FINGERPRINT["Binary Fingerprints<br/>MD5 hashes of executables<br/>For incremental testing"]
    end
    
    OS --> BINARIES
    COMPILER --> BINARIES
    CMAKE_BUILD_TYPE --> BINARIES
    MARCH --> BINARIES
    ENABLE_FFTW --> BINARIES
    ENABLE_GCOV --> COVERAGE
    TEST_MODE --> XUNIT
    BINARIES --> FINGERPRINT
```

**Key Build Configurations:**

**Smoke Builds (Merge Request):**

These provide fast feedback on merge requests with build caching enabled:

```yaml
# From .gitlab/ci/build.yml:419-433
smoke relwithdeb cached:
  extends: .smoke relwithdeb
  timeout: 1 hour
  variables:
    OS: ubuntu-24.04
    COMPILER: clang
    CMAKE_BUILD_TYPE: RelWithDebInfo
    ASSERT_LEVEL: PARANOID
    MARCH: x86-64-v3
    LINKER: mold
  cache:
    - key: ${OS}-${COMPILER}-${CMAKE_BUILD_TYPE}-${MARCH}
      paths: [ccache]
      policy: pull-push  # Reuse and update cache
```

**Intermediate Commits Validation:**

Validates that each commit in the MR branch builds successfully:

```yaml
# From .gitlab/ci/build.yml:643-673
intermediate commits cached:
  script:
    - git fetch origin $CI_MERGE_REQUEST_TARGET_BRANCH_NAME
    - |
      for rev in $(git rev-list origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME..origin/$CI_MERGE_REQUEST_SOURCE_BRANCH_NAME)
      do
        git checkout $rev
        build_srsgnb
      done
    - launch_tests  # Only run tests on final commit
```

**Nightly Build Matrix:**

Comprehensive validation across all supported platforms:

```yaml
# From .gitlab/ci/build.yml:1035-1051
ubuntu-24.04 amd64 avx2:
  extends: .build_and_unit
  variables:
    OS: ubuntu-24.04
    MARCH: x86-64-v3
    INFRASTRUCTURE_TAG: amd64-avx2
  parallel:
    matrix:
      # Basic matrix: 2 compilers × 3 build types × 3 assert levels = 18 jobs
      - COMPILER: [gcc, clang]
        CMAKE_BUILD_TYPE: [Release, RelWithDebInfo, Debug]
        ASSERT_LEVEL: [MINIMAL, NORMAL, PARANOID]
      # MKL variant: Additional 18 jobs with Intel MKL instead of FFTW
      - COMPILER: [gcc, clang]
        CMAKE_BUILD_TYPE: [Release, RelWithDebInfo, Debug]
        ASSERT_LEVEL: [MINIMAL, NORMAL, PARANOID]
        ENABLE_FFTW: "False"
        ENABLE_MKL: "True"
```

**Sanitizer Builds:**

Special builds for detecting bugs:

```yaml
# Address Sanitizer (from .gitlab/ci/build.yml:886-900)
smoke asan:
  variables:
    OS: ubuntu-24.04
    COMPILER: clang
    CMAKE_BUILD_TYPE: Debug
    ENABLE_ASAN: "True"

# Thread Sanitizer (from .gitlab/ci/build.yml:293-305)
smoke tsan:
  variables:
    OS: ubuntu-25.10
    COMPILER: clang
    CMAKE_BUILD_TYPE: Debug
    ENABLE_TSAN: "True"
    TEST_MODE: tsan

# Valgrind (from .gitlab/ci/build.yml:336-352)
smoke valgrind:
  variables:
    OS: ubuntu-24.04
    COMPILER: gcc
    CMAKE_BUILD_TYPE: Debug
    TEST_MODE: valgrind
    CTEST_TIMEOUT: 3600  # 1 hour per test
```

**Packaging:**

Debian package generation for distribution:

```yaml
# From .gitlab/ci/build.yml:920-964
package:
  extends: .deb-package
  variables:
    PROJECT_NAME: srsran-project
    RELEASE_VERSION: "99.9"
    extraopts: -DMARCH=x86-64-v3
  parallel:
    matrix:
      - OS_VERSION: ["22.04", "24.04", "25.04", "25.10"]
```

**Sources:** [.gitlab/ci/build.yml:258-391](), [.gitlab/ci/build.yml:419-433](), [.gitlab/ci/build.yml:643-673](), [.gitlab/ci/build.yml:1035-1070](), [.gitlab/ci/build.yml:886-916]()

### Static Analysis and Code Quality

The pipeline enforces code quality through multiple static analysis tools running in the `static` stage:

```mermaid
graph TB
    subgraph "Pre-merge Checks"
        HEADERS["headers<br/>License header validation<br/>AGPL compliance"]
        GUARDS["include-guards<br/>Header guard format<br/>Path-based naming"]
        FORMAT["full-code-format<br/>clang-format validation<br/>On .clang-format changes"]
    end
    
    subgraph "Static Analysis Tools"
        TIDY_INC["clang-tidy incremental<br/>Changed files only<br/>Fork point comparison<br/>Manual/auto on approval"]
        TIDY["clang-tidy<br/>Full codebase<br/>Nightly execution<br/>Index generation"]
        CPPCHECK["cppcheck<br/>Static bug detection<br/>Template recursion: 5<br/>2-hour timeout"]
        CLANGSA["clangsa<br/>Cross-translation unit<br/>Manual trigger<br/>8-hour timeout"]
    end
    
    subgraph "Output Formats"
        CODEQUALITY["CodeChecker Reports<br/>code-quality-report.json<br/>HTML visualization"]
        ARTIFACTS["Analysis Artifacts<br/>codechecker-*-html/"]
    end
    
    HEADERS --> FORMAT
    GUARDS --> FORMAT
    
    TIDY_INC --> CODEQUALITY
    TIDY --> CODEQUALITY
    CPPCHECK --> CODEQUALITY
    CLANGSA --> CODEQUALITY
    
    CODEQUALITY --> ARTIFACTS
```

**Sources:** [.gitlab-ci.yml:336-449](), [.gitlab-ci.yml:440-511]()

The static analysis infrastructure uses a custom Docker image with CodeChecker [.gitlab-ci.yml:371-442](). Key features:

- **Incremental Analysis**: `clang-tidy incremental` analyzes only changed files by comparing against the merge request target branch [.gitlab-ci.yml:455-486]()
- **Per-file Timeout**: Analysis processes are monitored and killed after 600 seconds to prevent hangs [.gitlab-ci.yml:394-430]()
- **Skip List**: Excludes test code, external libraries, and auto-generated ASN.1 code [.gitlab-ci.yml:397-410]()


### Build Caching Strategy

The CI system uses ccache (compiler cache) to accelerate rebuilds by caching compilation results:

**Cache Configuration:**

```yaml
# Cache key construction from .gitlab/ci/build.yml:63-71
.cache_build_set: &cache_build_set
  - key: ${OS}-${COMPILER}-${CMAKE_BUILD_TYPE}-${MARCH}
    paths: [ccache]
    policy: push  # Only write, don't read

.cache_build_get: &cache_build_get
  - key: ${OS}-${COMPILER}-${CMAKE_BUILD_TYPE}-${MARCH}
    paths: [ccache]
    policy: pull-push  # Read and update
```

**ccache Setup in builder.sh:**

```bash
# From docker/scripts/builder.sh:212-215
export CCACHE_BASEDIR=${PWD}
export CCACHE_DIR=${PWD}/${CACHE_FOLDER}  # Default: ccache/
export CCACHE_COMPILERCHECK=content       # Hash file contents, not timestamps
```

**Cache Management Strategies:**

| Job Type | Cache Policy | Purpose | Cache Size Limit |
|----------|-------------|---------|------------------|
| **MR Builds** | `pull-push` | Reuse nightly cache, update with MR changes | 3 GB (CCACHE_MAXSIZE) |
| **Nightly Builds** | `push` only | Rebuild cache from scratch for freshness | 3 GB |
| **Manual Builds** | `pull-push` | Standard reuse | 3 GB |

**Cache Key Components:**

The cache key ensures isolation between incompatible build configurations:
- `${OS}`: Prevents mixing Ubuntu 22.04 and 24.04 object files
- `${COMPILER}`: Separates gcc and clang outputs
- `${CMAKE_BUILD_TYPE}`: Isolates Release, Debug, RelWithDebInfo
- `${MARCH}`: Prevents mixing AVX2 (x86-64-v3) and AVX512 (x86-64-v4) code

**Example Cache Keys:**
- `ubuntu-24.04-gcc-Release-x86-64-v3`
- `ubuntu-24.04-clang-RelWithDebInfo-x86-64-v3`
- `ubuntu-24.04-gcc-Release-armv8.2-a+crypto+fp16+dotprod`

**Cache Statistics:**

The build system reports ccache effectiveness:

```bash
# From docker/scripts/builder.sh:228,258
ccache -z  # Zero statistics before build
ccache -sv # Show verbose statistics after build
```

**Sources:** [.gitlab/ci/build.yml:63-71](), [docker/scripts/builder.sh:212-215,228,258](), [.gitlab/ci-shared/build.yml:42-44]()

### Test Fingerprinting and Incremental Testing

The CI system includes a test fingerprinting mechanism to run only tests affected by code changes:

**Fingerprint Generation:**

```python
# From .gitlab/ci/builders/changed_tests.py:24-44
def _get_md5_sum(file_list):
    """Generate MD5 hashes of test executables"""
    args = " ".join(f'"{f}"' for f in file_list)
    stream = os.popen(f"md5sum -b {args}")
    result = [l.split()[0] for l in stream.readlines()]
    return result

def _get_file_info(files):
    """Extract MD5 and modification time for each file"""
    md5 = _get_md5_sum(files)
    mtime = [_get_mod_time(f) for f in files]
    return {"filename": files, "md5": md5, "mtime": mtime}

def _get_ctests(directory):
    """Query CTest for test list"""
    stream = os.popen(f"ctest --test-dir {directory} --show-only=json-v1")
    js = stream.read()
    data = json.loads(js)
    return data
```

**Fingerprint-Based Test Selection:**

Used in `valgrind changed tests` job:

```yaml
# From .gitlab/ci/build.yml:675-725
valgrind changed tests:
  variables:
    FINGERPRINT: "fingerprints.csv"
  script:
    # Build at fork point, generate fingerprints
    - git checkout $FORK_POINT
    - OUTPUT_FINGERPRINT="${FINGERPRINT}" build_srsgnb
    
    # Build at MR head
    - git checkout origin/$CI_MERGE_REQUEST_SOURCE_BRANCH_NAME
    - build_srsgnb
    
    # Run only changed tests with valgrind
    - |
      cd ${CI_PROJECT_DIR}/build
      CTEST_SUBSET=$(/usr/local/builder_tools/bin/python /usr/local/bin/changed_tests.py -b . -i "../${FINGERPRINT}" -d md5)
      if [ -n "${CTEST_SUBSET}" ]; then
        ctest -I 0,0,0,${CTEST_SUBSET} -T memcheck
      fi
```

**Benefits:**
- Reduces valgrind runtime from hours to minutes by testing only affected executables
- Compares MD5 hashes of test binaries before and after code changes
- Avoids redundant memory checking of unchanged components

**Sources:** [.gitlab/ci/builders/changed_tests.py:1-136](), [.gitlab/ci/build.yml:675-728]()

## E2E Testing Framework

The End-to-End (E2E) testing framework, called **Retina**, orchestrates integration tests across multiple testbed types. It manages network components (gNB, 5G Core, UE) and executes comprehensive test scenarios. The framework is implemented in Python using pytest and gRPC.

### Retina Architecture

```mermaid
graph TB
    subgraph "Test Orchestration Layer"
        PYTEST["pytest Test Runner<br/>tests/e2e/tests/*.py<br/>Parametrization<br/>Fixtures"]
        RETINA_MGR["RetinaTestManager<br/>Resource allocation<br/>Pod lifecycle<br/>Artifact collection"]
        RETINA_DATA["RetinaTestData<br/>Test configuration<br/>Parameter storage<br/>Result metadata"]
    end
    
    subgraph "Component Control (gRPC Stubs)"
        GNB_STUB["GNBStub<br/>Start/Stop<br/>Configuration<br/>Command execution"]
        UE_STUB["UEStub<br/>Attach/Detach<br/>IPerf/Ping<br/>Mobility<br/>RRC messages"]
        FIVEGC_STUB["FiveGCStub<br/>Subscriber mgmt<br/>Session setup<br/>Network config"]
        RIC_STUB["NearRtRicStub<br/>xApp management<br/>E2 interface<br/>KPM/RC"]
        CE_STUB["ChannelEmulatorStub<br/>NTN scenarios<br/>Fading profiles<br/>Delay injection"]
        VIAVI_STUB["Viavi Client<br/>Campaign execution<br/>Test automation<br/>KPI collection"]
    end
    
    subgraph "Test Step Helpers"
        CONFIG["configure_test_parameters<br/>Band/BW/SCS setup<br/>NTN configuration<br/>Metric server config"]
        STUB_HELPERS["start_and_attach<br/>iperf_parallel<br/>ping_start<br/>ue_move<br/>stop"]
        KPIS["get_kpis<br/>Throughput analysis<br/>Latency stats<br/>Error rates"]
    end
    
    subgraph "Testbed Types"
        ZMQ["ZMQ Testbed<br/>Simulated air interface<br/>Amarisoft UE simulator<br/>1-64 UEs"]
        RF["RF Testbed<br/>Real hardware<br/>USRP B200/N300<br/>Android devices"]
        VIAVI_TB["Viavi Testbed<br/>TS8000 equipment<br/>32 simulated UEs<br/>Fading channels"]
        TEST_MODE["Test Mode<br/>Internal traffic gen<br/>No external UE<br/>PHY validation"]
    end
    
    PYTEST --> RETINA_MGR
    PYTEST --> RETINA_DATA
    
    RETINA_MGR --> GNB_STUB
    RETINA_MGR --> UE_STUB
    RETINA_MGR --> FIVEGC_STUB
    RETINA_MGR --> RIC_STUB
    RETINA_MGR --> CE_STUB
    RETINA_MGR --> VIAVI_STUB
    
    PYTEST --> CONFIG
    PYTEST --> STUB_HELPERS
    PYTEST --> KPIS
    
    CONFIG --> GNB_STUB
    STUB_HELPERS --> UE_STUB
    STUB_HELPERS --> GNB_STUB
    STUB_HELPERS --> FIVEGC_STUB
    
    GNB_STUB -.runs on.-> ZMQ
    GNB_STUB -.runs on.-> RF
    GNB_STUB -.runs on.-> VIAVI_TB
    GNB_STUB -.runs on.-> TEST_MODE
```

**Core Components:**

The Retina framework is located in `tests/e2e/` and consists of:

| Component | Location | Purpose |
|-----------|----------|---------|
| **Test Suite** | `tests/e2e/tests/*.py` | Pytest test implementations (iperf, ping, viavi, etc.) |
| **Test Steps** | `tests/e2e/tests/steps/` | Reusable test helpers (stub.py, configuration.py, kpis.py) |
| **gRPC Stubs** | `tests/e2e/tests/steps/stub.py` | Component control interfaces (GNBStub, UEStub, FiveGCStub) |
| **Configuration** | `tests/e2e/pyproject.toml` | Pytest markers, dependencies, test organization |
| **Test Declarations** | `tests/e2e/tests/viavi/test_declaration.yml` | Viavi test definitions and pass/fail criteria |

**Sources:** [tests/e2e/tests/steps/stub.py:1-174](), [tests/e2e/tests/steps/configuration.py:1-147](), [tests/e2e/tests/iperf.py:1-340]()

### Testbed Configurations

The E2E framework supports four primary testbed types, each optimized for different testing scenarios:

| Testbed | Air Interface | UE Type | Typical Load | Test Duration | Use Case |
|---------|---------------|---------|--------------|---------------|----------|
| **ZMQ** | Simulated (ZeroMQ) | Amarisoft UE simulator | 1-64 UEs | 5-30 min | Functional testing, multi-UE scenarios |
| **RF** | Real (USRP) | Android phones, COTS UE | 1-4 UEs | 10-60 min | Integration testing, real device validation |
| **Viavi** | Simulated (TS8000) | Professional test equipment | 1-32 UEs | 25 min - 24 hrs | Conformance testing, long-duration stability |
| **Test Mode** | Internal loopback | None (internal traffic gen) | N/A | 5-15 min | PHY layer validation, performance benchmarks |

#### ZMQ Testbed

ZMQ tests use the Amarisoft UE simulator connected via ZeroMQ sockets for a fully simulated air interface. This enables high-speed testing without real RF hardware.

**ZMQ Test Examples:**

```python
# From tests/e2e/tests/iperf.py:79-124
@mark.parametrize("direction", (
    param(IPerfDir.DOWNLINK, id="downlink", marks=mark.downlink),
    param(IPerfDir.UPLINK, id="uplink", marks=mark.uplink),
    param(IPerfDir.BIDIRECTIONAL, id="bidirectional", marks=mark.bidirectional),
))
@mark.parametrize("protocol", (
    param(IPerfProto.UDP, id="udp", marks=mark.udp),
    param(IPerfProto.TCP, id="tcp", marks=mark.tcp),
))
@mark.parametrize("band, common_scs, bandwidth", (
    param(3, 15, 10, id="band:%s-scs:%s-bandwidth:%s"),
    param(41, 30, 50, id="band:%s-scs:%s-bandwidth:%s"),
    param(78, 30, 20, id="band:%s-scs:%s-bandwidth:%s"),
))
@mark.zmq
def test_zmq(
    ue_4: Sequence[UEStub],
    fivegc: FiveGCStub,
    gnb: GNBStub,
    band: int,
    common_scs: int,
    bandwidth: int,
    protocol: IPerfProto,
    direction: IPerfDir,
):
    """
    ZMQ 4 UE IPerf test with parametrized band/SCS/BW and traffic direction
    """
```

**CI Job Definitions:**

```yaml
# From .gitlab/ci/e2e.yml:139-157
amari 1UE:
  extends: .zmq
  variables:
    TESTBED: zmq
    MARKERS: "zmq and smoke"  # Run quick smoke tests

amari 4UE:
  extends: .zmq
  variables:
    TESTBED: zmq_4x4_mimo
    MARKERS: "zmq_4x4_mimo"

amari 32UE:
  extends: .zmq
  timeout: 2 hours
  variables:
    TESTBED: zmq_srsue_asan
    MARKERS: "zmq_2x2_mimo or zmq_pucch"

amari 64UE 2x2 mimo:
  extends: .zmq
  timeout: 2 hours
  variables:
    TESTBED: zmq_2x2_mimo
    MARKERS: "zmq_2x2_mimo and not android and not viavi"
```

**Sources:** [tests/e2e/tests/iperf.py:79-157](), [.gitlab/ci/e2e.yml:139-286]()

#### RF Testbed

RF tests use real USRP hardware (B200, N300, X300) and commercial Android devices to validate performance with real radio conditions.

**Testbed Variants:**
- `rf_b200`: Entry-level USRP with single Android device [.gitlab/ci/e2e.yml:466-499]()
- `android_b200`: Standard Android testing [.gitlab/ci/e2e.yml:504-531]()
- `android_x300`: High-performance testing with USRP X300 [.gitlab/ci/e2e.yml:533-544]()

**RF Test Configuration:**

```python
# From tests/e2e/tests/iperf.py:433-468
@mark.rf
@mark.android_hp
def test_android_hp(
    ue: UEStub,
    fivegc: FiveGCStub,
    gnb: GNBStub,
    band: int,
    common_scs: int,
    bandwidth: int,
    protocol: IPerfProto,
    direction: IPerfDir,
):
    """
    High-performance Android UE test with RF-specific tuning
    """
    _iperf(
        ue_array=(ue,),
        gnb=gnb,
        fivegc=fivegc,
        band=band,
        common_scs=common_scs,
        bandwidth=bandwidth,
        sample_rate=None,
        protocol=protocol,
        bitrate=None,
        duration=20,
        direction=direction,
        # RF-specific parameters
        time_alignment_calibration="auto",  # Auto timing adjustment
        warning_as_errors=False,  # RF may have timing warnings
        global_timing_advance=-1,
        gnb_post_cmd=("ru_sdr expert_cfg --low_phy_dl_throttling=0.5",),  # Reduce DL throttling
    )
```

**CI Job Definitions:**

```yaml
# From .gitlab/ci/e2e.yml:466-544
rf b200:
  extends: .rf
  parallel:
    matrix:
      - TESTBED: [rf_b200, rf_b200_tdd]
  variables:
    MARKERS: "rf_b200"

android b200:
  extends: .rf
  parallel:
    matrix:
      - TESTBED: [android_b200, android_b200_tdd]
        MARKERS: "android_b200"
      - TESTBED: [android_b200_asan_tdd, android_b200_asan]
        MARKERS: "android_b200 and smoke"

android x300:
  extends: .rf
  variables:
    TESTBED: android_x300
    MARKERS: "android_x300"
```

**Sources:** [tests/e2e/tests/iperf.py:433-468](), [.gitlab/ci/e2e.yml:466-544]()

#### Viavi Testbed

Viavi tests use professional TS8000 test equipment for certification-grade validation with configurable fading channels and precise measurements.

```mermaid
graph LR
    subgraph "Viavi Test Flow"
        YAML["test_declaration.yml<br/>Test definitions<br/>KPI criteria<br/>GNB config"]
        PYTEST["viavi.py<br/>Test execution<br/>Campaign loader"]
        VIAVI_API["Viavi Client<br/>REST API<br/>Campaign control<br/>Result retrieval"]
        TS8000["TS8000 Equipment<br/>RF generation<br/>UE simulation<br/>Measurement"]
        GNB_DUT["gNB (DUT)<br/>Open RAN FH interface<br/>O-RU connection"]
    end
    
    YAML --> PYTEST
    PYTEST --> VIAVI_API
    VIAVI_API --> TS8000
    TS8000 -.RF/Ethernet.-> GNB_DUT
```

**Test Declaration Format:**
```yaml
# From tests/e2e/tests/viavi/test_declaration.yml
tests:
  - id: "32UE ideal UDP bidirectional"
    campaign_filename: "C:\\ci\\CI 4x4 ORAN-FH-complete.xml"
    test_name: "32UE ideal UDP bidirectional"
    test_timeout: 1500  # 25 minutes
    gnb_extra_config:
      ru_ofh:
        t1a_max_up: 400
        t1a_min_up: 120
      metrics:
        enable_log: true
    # Pass/Fail Criteria
    expected_dl_bitrate: 1.2e+9
    expected_ul_bitrate: 72.0e+6
    expected_max_late_harqs: 4
    expected_nof_kos: 5
    warning_as_errors: true
```

**Viavi Job Variants:**
- `viavi 1UE`: Single UE ideal/fading scenarios [.gitlab/ci/e2e.yml:580-603]()
- `viavi 32UE UDP/TCP`: Multi-UE throughput tests [.gitlab/ci/e2e.yml:605-628]()
- `viavi 1h/3h/24h`: Long-duration stability tests [.gitlab/ci/e2e.yml:630-684]()

**Sources:** [.gitlab/ci/e2e.yml:562-684](), [tests/e2e/tests/viavi/test_declaration.yml:1-544](), [tests/e2e/tests/viavi.py:1-775]()

#### Test Mode

Test mode validates the PHY layer and RU interface without requiring external UEs. The gNB generates internal test traffic.

**Test Mode Variants:**
- `test mode ue`: UE-side test mode [.gitlab/ci/e2e.yml:364-376]()
- `test mode ru`: RU-side test mode with RU emulator [.gitlab/ci/e2e.yml:392-406]()
- `test mode ru acc100`: Hardware FEC acceleration testing [.gitlab/ci/e2e.yml:444-454]()

**Sources:** [.gitlab/ci/e2e.yml:364-461](), [tests/e2e/tests/test_mode.py:1-569]()

### Test Execution Workflow

```mermaid
sequenceDiagram
    participant pytest
    participant retina_manager
    participant gnb_stub as GNBStub
    participant ue_stub as UEStub
    participant fivegc_stub as FiveGCStub
    participant kpis as get_kpis
    
    Note over pytest: Test Function Invocation
    pytest->>retina_manager: configure_artifacts()
    pytest->>retina_manager: Configure test parameters
    
    Note over retina_manager,fivegc_stub: Network Setup
    retina_manager->>fivegc_stub: AddUESubscriber()
    retina_manager->>fivegc_stub: Start(FiveGCStartInfo)
    retina_manager->>gnb_stub: Start(GNBStartInfo)
    gnb_stub-->>retina_manager: Started (timeout: 2s check)
    
    Note over ue_stub: UE Attach Phase
    loop For each UE
        retina_manager->>ue_stub: Start(UEStartInfo)
        ue_stub-->>retina_manager: UEAttachedInfo (timeout: 90s)
    end
    
    Note over ue_stub: Traffic Generation
    alt IPerf Test
        retina_manager->>ue_stub: IPerf(IPerfRequest)
        ue_stub-->>retina_manager: IPerfResponse (bitrate, jitter)
    else Ping Test
        retina_manager->>ue_stub: Ping(PingRequest)
        ue_stub-->>retina_manager: PingResponse (latency, packet loss)
    end
    
    Note over gnb_stub,kpis: KPI Collection
    retina_manager->>gnb_stub: GetMetrics()
    gnb_stub-->>retina_manager: Metrics (throughput, latency, errors)
    retina_manager->>kpis: get_kpis(gnb_metrics)
    kpis-->>retina_manager: KPIs object
    
    Note over retina_manager,fivegc_stub: Teardown
    retina_manager->>ue_stub: Stop(timeout: 5s)
    retina_manager->>gnb_stub: Stop(timeout: 15s)
    retina_manager->>fivegc_stub: Stop()
    
    Note over pytest: Artifact Download
    pytest->>retina_manager: Download logs/pcaps/traces
    pytest->>pytest: Assert KPIs
```

**Sources:** [tests/e2e/tests/steps/stub.py:134-174](), [tests/e2e/tests/iperf.py:616-783]()

### Test Parameterization and Markers

The E2E tests use pytest markers and parameterization to create test matrices:

```python
# From tests/e2e/tests/iperf.py
@mark.parametrize("direction", (
    param(IPerfDir.DOWNLINK, id="downlink", marks=mark.downlink),
    param(IPerfDir.UPLINK, id="uplink", marks=mark.uplink),
    param(IPerfDir.BIDIRECTIONAL, id="bidirectional", marks=mark.bidirectional),
))
@mark.parametrize("protocol", (
    param(IPerfProto.UDP, id="udp", marks=mark.udp),
    param(IPerfProto.TCP, id="tcp", marks=mark.tcp),
))
@mark.parametrize("band, common_scs, bandwidth", (
    param(3, 15, 10, id="band:%s-scs:%s-bandwidth:%s"),
    param(78, 30, 20, id="band:%s-scs:%s-bandwidth:%s"),
))
@mark.android
def test_android(ue, fivegc, gnb, band, common_scs, bandwidth, protocol, direction):
    # Test implementation
```

**Key Pytest Markers:**
- Testbed selection: `zmq`, `rf_b200`, `android`, `viavi`, `test_mode`
- Traffic type: `udp`, `tcp`, `downlink`, `uplink`, `bidirectional`
- Special configs: `zmq_2x2_mimo`, `zmq_4x4_mimo`, `android_hp`, `fr2`
- Test scope: `smoke` (quick validation), standard (full test)

**Sources:** [tests/e2e/tests/iperf.py:79-340](), [tests/e2e/pyproject.toml:31-64]()

### Test Helper Functions

The test framework provides reusable helper functions in `tests/e2e/tests/steps/stub.py`:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `start_and_attach()` | Initialize network and attach UEs | `ue_startup_timeout`, `attach_timeout`, `inter_ue_start_period` |
| `iperf_parallel()` | Run IPerf on multiple UEs simultaneously | `ue_iperf_timeout_per_mb`, `bitrate_threshold` |
| `iperf_sequentially()` | Run IPerf on UEs one by one | `duration`, `protocol`, `direction` |
| `ping_start()` | Initiate ping tests | `count`, `interval`, `packet_size` |
| `ue_move()` | Trigger UE mobility/handover | `target_position`, `initial_position` |
| `ue_reestablishment()` | Force RRC reestablishment | `cause`, `wait_for_completion` |
| `stop()` | Graceful shutdown of all components | `ue_stop_timeout`, `gnb_stop_timeout` |

**Example Usage:**
```python
# From tests/e2e/tests/steps/stub.py
attached_ues = start_and_attach(
    ue_array=ue_array,
    gnb=gnb,
    fivegc=fivegc,
    attach_timeout=90,
    inter_ue_start_period=0.5,  # Stagger UE starts
)

iperf_result = iperf_parallel(
    ue_attached_info_dict=attached_ues,
    fivegc=fivegc,
    duration=30,
    bitrate=50e6,
    protocol=IPerfProto.UDP,
    direction=IPerfDir.BIDIRECTIONAL,
)
```

**Sources:** [tests/e2e/tests/steps/stub.py:134-810]()

## CI/CD Test Execution Strategy

The pipeline executes tests in multiple stages with increasing resource requirements and duration:

### Merge Request Testing

Fast feedback loop for code changes with selective test execution:

```mermaid
graph TB
    subgraph "Immediate Validation (< 10 min)"
        STATIC_MR["Static Checks<br/>headers<br/>include-guards<br/>clang-tidy incremental"]
    end
    
    subgraph "Build Validation (30-60 min)"
        SMOKE_BUILD["smoke relwithdeb cached<br/>Quick compile check<br/>Unit tests"]
        INTERMEDIATE["intermediate commits<br/>Build every commit<br/>Catch build breakage"]
    end
    
    subgraph "Manual Trigger (1 hr)"
        SMOKE_ZMQ["smoke zmq<br/>1 UE basic scenario<br/>Attach + ping + iperf"]
        VALGRIND_CHANGED["valgrind changed tests<br/>Incremental memcheck<br/>20-minute timeout"]
    end
    
    STATIC_MR --> SMOKE_BUILD
    SMOKE_BUILD --> INTERMEDIATE
    SMOKE_BUILD --> SMOKE_ZMQ
    SMOKE_BUILD --> VALGRIND_CHANGED
```

**Key Jobs:**
- `smoke relwithdeb cached`: Primary MR build with ccache [.gitlab/ci/build.yml:376-391]()
- `intermediate commits cached`: Validates buildability of each commit [.gitlab/ci/build.yml:600-630]()
- `smoke zmq`: Quick E2E sanity test, manual or auto on approval [.gitlab/ci/e2e.yml:90-117]()
- `valgrind changed tests`: Memcheck only tests with changed fingerprints [.gitlab/ci/build.yml:632-695]()

**Sources:** [.gitlab/ci/build.yml:372-703](), [.gitlab/ci/e2e.yml:90-117]()

### Nightly Testing

Comprehensive validation across all supported configurations and testbeds:

```mermaid
graph TB
    subgraph "Build Matrix (2-4 hrs)"
        UBUNTU2204["ubuntu-22.04 amd64 avx2<br/>gcc/clang × Release/Debug<br/>18 combinations"]
        UBUNTU2404["ubuntu-24.04 amd64 avx2<br/>gcc/clang × Release/Debug<br/>18 combinations + MKL"]
        UBUNTU2404_512["ubuntu-24.04 amd64 avx512<br/>18 combinations + MKL"]
        RHEL8["rhel-8 amd64 avx2<br/>18 combinations"]
        ARM["ubuntu-24.04 arm64<br/>armv8-a, armv8.2-a+neon"]
    end
    
    subgraph "ZMQ Tests (2-4 hrs)"
        ZMQ_1UE["amari 1UE<br/>Single UE scenarios<br/>FR2 testing"]
        ZMQ_4UE["amari 4UE<br/>RAN slicing<br/>ASAN/TSAN variants"]
        ZMQ_32UE["amari 32UE<br/>iperf/ping/pucch<br/>2x2 MIMO"]
        ZMQ_64UE["amari 64UE 2x2 mimo<br/>Maximum capacity"]
        ZMQ_CUDU["CUDU split tests<br/>8-64 UEs"]
    end
    
    subgraph "RF Tests (4-8 hrs)"
        ANDROID_B200["android b200<br/>Real device tests"]
        ANDROID_X300["android x300<br/>High-performance"]
        AMARI_B200["amari b200 asan<br/>RF with sanitizers"]
    end
    
    subgraph "Test Mode (1-2 hrs)"
        TM_UE["test mode ue<br/>Internal traffic"]
        TM_RU["test mode ru<br/>RU emulation<br/>ASAN/TSAN/memcheck"]
    end
    
    subgraph "Viavi Tests (8+ hrs)"
        VIAVI_1UE["viavi 1UE<br/>Ideal/fading/MIMO"]
        VIAVI_32UE["viavi 32UE<br/>UDP/TCP/TDD"]
        VIAVI_LONG["viavi 1h/3h<br/>Long duration"]
    end
    
    UBUNTU2204 --> ZMQ_1UE
    UBUNTU2404 --> ZMQ_32UE
    UBUNTU2404_512 --> ZMQ_64UE
    
    ZMQ_32UE --> TM_UE
    ZMQ_32UE --> TM_RU
    
    TM_RU --> ANDROID_B200
    TM_RU --> AMARI_B200
    
    ANDROID_B200 --> VIAVI_1UE
    VIAVI_1UE --> VIAVI_32UE
    VIAVI_32UE --> VIAVI_LONG
```

**Nightly Schedule:**
- **23:00 CET**: "Nightly Build Unit Tests Plugin" - Build matrix, sanitizers, static analysis [.gitlab/ci/schedules.yml:23-31]()
- **21:00 CET**: "Nightly E2E Tests Plugin" - ZMQ, RF, Viavi testbeds [.gitlab/ci/schedules.yml:33-41]()

**Sources:** [.gitlab/ci/build.yml:752-1060](), [.gitlab/ci/e2e.yml:119-684](), [.gitlab/ci/schedules.yml:23-41]()

### Weekly Testing

Extended tests that require significant resources or time:

```yaml
# From .gitlab/ci/schedules.yml
Weekly:
  cron: "00 0 * * 6"  # Saturday at midnight
  variables:
    - CI_DESCRIPTION: "Weekly"
```

**Weekly Jobs:**
- `viavi um`: Unacknowledged mode (UM) RLC testing [.gitlab/ci/e2e.yml:652-659]()
- `viavi 3h`: 3-hour stability test [.gitlab/ci/e2e.yml:661-672]()
- `viavi 24h`: 24-hour endurance test [.gitlab/ci/e2e.yml:674-684]()
- Additional sanitizer builds: `clangsa` with cross-translation unit analysis [.gitlab-ci.yml:501-514]()

**Sources:** [.gitlab/ci/schedules.yml:43-51](), [.gitlab/ci/e2e.yml:652-684]()

## Build Artifacts and Packaging

### Artifact Types

The CI system produces multiple artifact types for different purposes:

| Artifact Type | Retention | Purpose | Storage Location |
|--------------|-----------|---------|------------------|
| **Build Binaries** | 10 minutes | Inter-stage communication | GitLab artifacts |
| **Unit Test Results** | 10 minutes | xUnit reports for CI dashboard | GitLab reports |
| **Coverage Reports** | 10 minutes (MR), 1 day (nightly) | Code coverage analysis | GitLab artifacts, registry |
| **Static Analysis** | 10 minutes (MR), 7 days (nightly) | CodeChecker HTML reports | GitLab artifacts |
| **E2E Logs** | Test duration | gNB logs, pcaps, metrics | Downloaded by Retina |
| **Debian Packages** | 30 days | Installation packages | GitLab package registry |
| **Docker Images** | Indefinite | Runtime containers | GitLab container registry |

### Debian Packaging

The project generates `.deb` packages for multiple Ubuntu versions:

```yaml
# From .gitlab/ci/build.yml
package:
  extends: .deb-package
  variables:
    PROJECT_NAME: srsran-project
    RELEASE_VERSION: "99.9"
    extraopts: -DMARCH=x86-64-v3
  parallel:
    matrix:
      - OS_VERSION: ["22.04", "24.04", "25.04", "25.10"]
```

**Package Contents:**
- Binary executables: `gnb`, `srscu`, `srsdu`
- Configuration files: Example YAML configs
- Documentation: Man pages, README
- Dependencies: Linked libraries (UHD, DPDK, FFTW)

**Installation Validation:**
```yaml
install-package:
  script:
    - gnb --version
```

**Sources:** [.gitlab/ci/build.yml:896-941]()

### Docker Image Build

The project maintains Docker images for containerized deployment:

```dockerfile
# From docker/Dockerfile (simplified)
FROM ubuntu:24.04 as builder
RUN apt-get update && apt-get install -y build-essential cmake
COPY . /src
RUN cmake -B/build -S/src && make -C/build

FROM ubuntu:24.04
COPY --from=builder /build/apps/gnb/gnb /usr/local/bin/
COPY docker/scripts/entrypoint.sh /
ENTRYPOINT ["/entrypoint.sh"]
```

**Docker Job:**
```yaml
gnb docker:
  extends: .docker build and push
  variables:
    DOCKER_IMAGE_NAME: ${CI_REGISTRY_IMAGE}
    DOCKER_FILE: docker/Dockerfile
    EXTRA_BUILD_ARGS: --target=gnb
```

**Sources:** [docker/Dockerfile:1-184](), [.gitlab/ci/docker.yml:1-281]()

## Release Process

The release pipeline synchronizes code between private development repositories and public GitHub repositories:

```mermaid
graph TB
    subgraph "Tag Creation"
        TAG_FORMAT["Tag Format<br/>YYYY.MM.DD (daily)<br/>YY.MM (release)<br/>name_YYYY.MM.DD (custom)"]
    end
    
    subgraph "Pre-Release Validation"
        VERSION_CHECK["check version updated<br/>Validate CHANGELOG<br/>Validate cmake version"]
        TESTVECTOR["generate testvector tar<br/>Package PHY test vectors<br/>30-day retention"]
    end
    
    subgraph "Private Branch Update"
        AUTO_MERGE["auto_merge.sh<br/>Merge to private branch<br/>Update submodules"]
        UPDATE_HEADERS["update_headers.sh<br/>Apply AGPL license<br/>Or custom headers"]
        UPDATE_PLUGIN["update plugin<br/>Trigger plugin pipelines<br/>Coordinate releases"]
    end
    
    subgraph "Public Synchronization"
        GITHUB_PUSH["push to public github<br/>Mirror to GitHub<br/>Create GitHub release"]
        RELEASE_NOTES["extract release notes<br/>Parse CHANGELOG<br/>Attach artifacts"]
    end
    
    subgraph "Post-Release"
        PUBLISH_DOCKER["publish docker<br/>Tag container images<br/>Update latest"]
        PUBLISH_DOCS["publish documentation<br/>Generate doxygen<br/>Update GitLab pages"]
    end
    
    TAG_FORMAT --> VERSION_CHECK
    VERSION_CHECK --> TESTVECTOR
    TESTVECTOR --> AUTO_MERGE
    AUTO_MERGE --> UPDATE_HEADERS
    AUTO_MERGE --> UPDATE_PLUGIN
    UPDATE_HEADERS --> GITHUB_PUSH
    UPDATE_PLUGIN --> GITHUB_PUSH
    GITHUB_PUSH --> RELEASE_NOTES
    RELEASE_NOTES --> PUBLISH_DOCKER
    RELEASE_NOTES --> PUBLISH_DOCS
```

**Sources:** [.gitlab/ci/release.yml:1-772](), [.gitlab/ci/release/auto_merge.sh:1-178]()

### Release Branches

The project maintains multiple release variants:

| Branch | Target Repository | License | Content |
|--------|------------------|---------|---------|
| `agpl_main` | `srsran/srsRAN_Project` | AGPL-3.0 | Open source release |
| `dev_<name>` | `softwareradiosystems/srsRAN_<name>` | Custom | Customer-specific variants |

**Release Job:**
```yaml
update private branch:
  variables:
    PRIVATE_BRANCH: ""  # Set from tag
    HEADERS: ""  # "true" for AGPL
    PUBLIC_PUSH_TOKEN: ""  # GitHub access
  script:
    - .gitlab/ci/release/auto_merge.sh ${CI_COMMIT_SHA} ${PRIVATE_BRANCH}
    - git submodule update
    - .gitlab/ci/release/update_headers.sh  # If HEADERS=true
    - git push origin "${PRIVATE_BRANCH}"
```

**Sources:** [.gitlab/ci/release.yml:188-237]()

## Development Workflows

### Local Development and Testing

Developers can run tests locally before pushing to CI:

```bash
# Build with same settings as CI
mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=RelWithDebInfo \
      -DASSERT_LEVEL=PARANOID \
      -DMARCH=x86-64-v3 \
      -DENABLE_FFTW=True ..
make -j$(nproc)

# Run unit tests
ctest -j$(nproc) --output-on-failure

# Run specific test
ctest -R mac_test --verbose

# Run with valgrind
ctest -R mac_test -T memcheck
```

### Code Quality Checks

Run static analysis locally:

```bash
# Format check
git diff -U0 --no-color HEAD^ | clang-format-diff -p1 > format.patch
if [ -s format.patch ]; then
    echo "Code formatting issues found"
    exit 1
fi

# Include guard check
python3 scripts/check_include_guards.py include/srsran

# License header check
.gitlab/ci/release/update_headers.sh
```

**Sources:** [.gitlab-ci.yml:337-365]()

### Triggering Manual CI Jobs

Some CI jobs require manual triggering or are available on-demand:

```bash
# Trigger custom E2E test via GitLab API
curl --request POST \
  --header "PRIVATE-TOKEN: $TOKEN" \
  "${CI_API_V4_URL}/projects/${PROJECT_ID}/pipeline" \
  --form ref=my-branch \
  --form "variables[TESTBED]=zmq" \
  --form "variables[MARKERS]=smoke"
```

**Manual Jobs:**
- `smoke zmq`: Quick E2E validation [.gitlab/ci/e2e.yml:90-117]()
- `clang-tidy incremental`: Incremental static analysis [.gitlab-ci.yml:455-486]()
- `valgrind changed tests`: Memory check on changed tests [.gitlab/ci/build.yml:632-695]()

**Sources:** [.gitlab/ci/e2e.yml:69-84](), [.gitlab-ci.yml:455-486]()

### Debugging Test Failures

The CI system provides multiple mechanisms for debugging:

1. **Artifact Download**: Logs, pcaps, and traces are available in job artifacts
2. **GDB Backtraces**: On timeout, the system collects GDB backtraces [tests/e2e/tests/viavi.py:58]()
3. **Metrics Collection**: Built-in metrics for throughput, latency, error rates [tests/e2e/tests/steps/kpis.py:1-332]()
4. **Log Search**: Automated warning/error detection with configurable allowlists [tests/e2e/tests/viavi/test_declaration.yml:74-76]()

**Example Artifact Structure:**
```
artifacts/
├── gnb_0.log                  # gNB application log
├── gnb_0.pcap                 # Air interface capture
├── gnb_0_metrics.json         # Performance metrics
├── ue_0.log                   # UE simulator log
├── core_dump                  # If crash occurred
└── gdb_backtrace.txt         # Stack trace on hang
```

**Sources:** [tests/e2e/tests/viavi.py:48-58](), [tests/e2e/tests/steps/kpis.py:1-332]()

---

