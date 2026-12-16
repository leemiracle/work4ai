<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-framework · page 8 CI/CD and Testing · fetched 2026-11-19 -->

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ai_agents.yaml](.github/workflows/ai_agents.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/linux_arm64.yml](.github/workflows/linux_arm64.yml)
- [.github/workflows/linux_ubuntu2204.yml](.github/workflows/linux_ubuntu2204.yml)
- [.github/workflows/mac_arm64.yml](.github/workflows/mac_arm64.yml)
- [.github/workflows/mac_arm64_without_rust.yml](.github/workflows/mac_arm64_without_rust.yml)
- [.github/workflows/mac_x64.yml](.github/workflows/mac_x64.yml)
- [.github/workflows/tman_full_linux_x64.yml](.github/workflows/tman_full_linux_x64.yml)
- [.github/workflows/tman_full_mac_arm64.yml](.github/workflows/tman_full_mac_arm64.yml)
- [.github/workflows/tman_full_mac_x64.yml](.github/workflows/tman_full_mac_x64.yml)
- [.github/workflows/tman_full_win_x64.yml](.github/workflows/tman_full_win_x64.yml)
- [.github/workflows/win.yml](.github/workflows/win.yml)

</details>



The TEN Framework uses a comprehensive CI/CD system implemented with GitHub Actions to build, test, and distribute packages across multiple platforms and architectures. This document covers the automated testing infrastructure, build matrix strategies, and deployment pipelines.

For information about the build system that CI/CD orchestrates, see [Build System](#7). For information about deploying applications built with TEN, see [Deployment](#9).

## Overview

The CI/CD system provides:

- **Multi-platform builds**: Linux (x64, ARM64, x86), macOS (x64, ARM64), Windows (x64)
- **Multi-compiler support**: gcc, clang, msvc, mingw with debug and release configurations
- **Comprehensive testing**: Standalone unit tests, integration tests, UI tests with Playwright
- **Automated publishing**: GitHub Releases, TEN Cloud Store, Ubuntu PPA
- **Security scanning**: CodeQL analysis for multiple languages
- **Resource optimization**: Automatic cancellation of redundant workflow runs

## CI/CD Pipeline Architecture

The pipeline follows a multi-stage approach with parallelized execution across build configurations.

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>(opened, synchronize, reopened)"]
        REL["Release<br/>(created)"]
        PUSH["Push to main"]
        SCHED["Schedule<br/>(CodeQL weekly)"]
    end
    
    subgraph "Pre-Build"
        CHECK_PR["_check_pr_status.yml<br/>Check if PR is still open"]
        PATHS["paths-ignore filter<br/>Skip if only docs changed"]
    end
    
    subgraph "Build Stage"
        BUILD_LINUX["Build Job (Linux)<br/>Matrix: gcc/clang × debug/release × x64/x86"]
        BUILD_MAC["Build Job (macOS)<br/>Matrix: debug/release × x64/arm64"]
        BUILD_WIN["Build Job (Windows)<br/>Matrix: msvc/mingw × debug/release"]
        BUILD_ARM64["Build Job (Linux ARM64)<br/>gcc × release"]
    end
    
    subgraph "Test Stage - Parallel Execution"
        TEST_STANDALONE["test-standalone<br/>Unit tests:<br/>ten_utils_unit_test<br/>ten_runtime_unit_test<br/>ten_rust tests<br/>ten_manager tests<br/>ten_runtime_smoke_test"]
        TEST_TMAN["test-integration-ten-manager<br/>pytest tests for tman"]
        TEST_CPP["test-integration-cpp<br/>C++ integration tests"]
        TEST_PY["test-integration-python<br/>Python integration tests"]
        TEST_GO["test-integration-go<br/>Go integration tests"]
        TEST_NODE["test-integration-nodejs<br/>Node.js integration tests"]
    end
    
    subgraph "Package & Publish"
        PACKAGE["Package assets:<br/>ZIP/TAR.GZ archives"]
        PUB_GH["GitHub Releases<br/>Platform-specific packages"]
        PUB_CLOUD["TEN Cloud Store<br/>tman publish command"]
        PUB_PPA["Ubuntu PPA<br/>tman distribution"]
    end
    
    subgraph "UI Testing (TMAN Designer)"
        TMAN_BUILD["tman_full_* workflows<br/>Build with frontend"]
        PLAYWRIGHT["Playwright Tests<br/>Designer UI tests"]
    end
    
    subgraph "Security Analysis"
        CODEQL["CodeQL Analysis<br/>Languages: C/C++, Go,<br/>Python, JavaScript, Actions"]
    end
    
    PR --> CHECK_PR
    REL --> CHECK_PR
    PUSH --> PATHS
    SCHED --> CODEQL
    
    CHECK_PR --> PATHS
    PATHS --> BUILD_LINUX
    PATHS --> BUILD_MAC
    PATHS --> BUILD_WIN
    PATHS --> BUILD_ARM64
    
    BUILD_LINUX --> TEST_STANDALONE
    BUILD_MAC --> TEST_STANDALONE
    BUILD_WIN --> TEST_STANDALONE
    
    BUILD_LINUX --> TEST_TMAN
    BUILD_MAC --> TEST_TMAN
    BUILD_WIN --> TEST_TMAN
    
    BUILD_LINUX --> TEST_CPP
    BUILD_MAC --> TEST_CPP
    BUILD_WIN --> TEST_CPP
    
    BUILD_LINUX --> TEST_PY
    BUILD_MAC --> TEST_PY
    BUILD_WIN --> TEST_PY
    
    BUILD_LINUX --> TEST_GO
    BUILD_MAC --> TEST_GO
    BUILD_WIN --> TEST_GO
    
    BUILD_LINUX --> TEST_NODE
    BUILD_MAC --> TEST_NODE
    BUILD_WIN --> TEST_NODE
    
    TEST_STANDALONE --> PACKAGE
    TEST_TMAN --> PACKAGE
    TEST_CPP --> PACKAGE
    TEST_PY --> PACKAGE
    TEST_GO --> PACKAGE
    TEST_NODE --> PACKAGE
    
    PACKAGE --> PUB_GH
    PACKAGE --> PUB_CLOUD
    PACKAGE --> PUB_PPA
    
    PATHS --> TMAN_BUILD
    TMAN_BUILD --> PLAYWRIGHT
    
    PATHS --> CODEQL
```

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:1-1500]()
- [.github/workflows/win.yml:1-900]()
- [.github/workflows/mac_x64.yml:1-800]()
- [.github/workflows/tman_full_linux_x64.yml:1-289]()

## Workflow Files and Triggers

The CI/CD system is organized into multiple workflow files, each with specific triggers and purposes.

| Workflow File | Triggers | Purpose | Platforms |
|--------------|----------|---------|-----------|
| `linux_ubuntu2204.yml` | release, pull_request | Main Linux builds with full test suite | Ubuntu 22.04 x64/x86 |
| `linux_arm64.yml` | release, pull_request | Linux ARM64 builds | Ubuntu 24.04 ARM64 |
| `mac_x64.yml` | release, pull_request | macOS Intel builds | macOS x64 |
| `mac_arm64.yml` | release, pull_request | macOS Apple Silicon builds | macOS ARM64 |
| `win.yml` | release, pull_request | Windows builds with msvc/mingw | Windows x64 |
| `tman_full_linux_x64.yml` | release, pull_request (tman paths) | TMAN with Designer UI + Playwright tests | Ubuntu 22.04 x64 |
| `tman_full_mac_x64.yml` | release, pull_request (tman paths) | TMAN with Designer UI + Playwright tests | macOS x64 |
| `tman_full_mac_arm64.yml` | release, pull_request (tman paths) | TMAN with Designer UI + Playwright tests | macOS ARM64 |
| `tman_full_win_x64.yml` | release, pull_request (tman paths) | TMAN with Designer UI + Playwright tests | Windows x64 |
| `ai_agents.yaml` | pull_request (ai_agents paths) | AI agent builds and tests | Ubuntu (container) |
| `codeql.yml` | push to main, pull_request, schedule (weekly) | Security analysis | Ubuntu (container) |

### Path Filters

Workflows use `paths-ignore` to skip builds when only non-code files change:

```yaml
paths-ignore:
  - "tools/**"
  - ".vscode/**"
  - ".devcontainer/**"
  - ".github/**"
  - "core/src/ten_manager/designer_frontend/**"
  - "**.md"
  - "ai_agents/**"
```

Specific workflows watch for changes in their relevant paths using `paths` instead of `paths-ignore`.

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:3-16]()
- [.github/workflows/tman_full_linux_x64.yml:3-11]()
- [.github/workflows/ai_agents.yaml:3-24]()

## Build Matrix Strategy

The build system uses matrix strategies to parallelize builds across multiple configurations.

### Linux Ubuntu 22.04 Matrix

```yaml
matrix:
  compiler: [gcc, clang]
  build_type: [debug, release]
  arch: [x64, x86]
  include:
    - compiler: gcc
      build_type: debug
      arch: x86
  exclude:
    - compiler: clang
      arch: x86
```

This creates builds for:
- gcc + debug + x64
- gcc + release + x64
- gcc + debug + x86
- clang + debug + x64
- clang + release + x64

**Total: 5 Linux Ubuntu configurations**

### macOS Matrix

```yaml
matrix:
  build_type: [debug, release]
```

For both x64 and ARM64, creating **4 macOS configurations**.

### Windows Matrix

```yaml
matrix:
  build_type: [debug, release]
  compiler: [msvc, mingw]
```

This creates **4 Windows configurations**.

### Complete Build Matrix Summary

| Platform | Architectures | Compilers | Build Types | Total Configs |
|----------|---------------|-----------|-------------|---------------|
| Linux Ubuntu 22.04 | x64, x86 | gcc, clang | debug, release | 5 |
| Linux ARM64 | arm64 | gcc | release | 1 |
| macOS Intel | x64 | clang | debug, release | 2 |
| macOS Apple Silicon | arm64 | clang | debug, release | 2 |
| Windows | x64 | msvc, mingw | debug, release | 4 |
| **Total** | | | | **14** |

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:35-46]()
- [.github/workflows/mac_x64.yml:35-37]()
- [.github/workflows/win.yml:37-41]()

## Pipeline Stages

### Stage 1: Pre-Build Checks

Each workflow starts with a reusable workflow call to check PR status:

```yaml
jobs:
  call-check-pr-status:
    uses: ./.github/workflows/_check_pr_status.yml
  
  build:
    needs: call-check-pr-status
    if: ${{ needs.call-check-pr-status.outputs.should_continue == 'true' }}
```

Within each matrix job, an additional check prevents wasted resources:

```yaml
- name: Check PR status before matrix execution
  uses: actions/github-script@v7
  with:
    script: |
      if (context.eventName !== 'pull_request') {
        return;
      }
      const pr = await github.rest.pulls.get({
        owner, repo, pull_number: prNumber,
      });
      if (pr.data.state === 'closed') {
        core.setFailed('PR has been closed, stopping execution to save resources.');
      }
```

This optimization stops builds immediately if a PR is merged or closed while matrix jobs are queuing.

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:28-33]()
- [.github/workflows/linux_ubuntu2204.yml:58-107]()

### Stage 2: Build

The build stage compiles the TEN Framework for each platform/architecture/compiler combination.

#### Build Process Flow

```mermaid
graph LR
    CHECKOUT["Checkout<br/>actions/checkout@v4<br/>with submodules"]
    SETUP["Setup Environment<br/>- Node.js 20<br/>- Python 3.10<br/>- Go 1.24.3<br/>- Rust toolchain"]
    VERSION["Update Version<br/>update_version_in_ten_framework.py<br/>check_version_in_ten_framework.py"]
    TGN_GEN["tgn gen<br/>Generate build files<br/>with platform-specific args"]
    TGN_BUILD["tgn build<br/>Execute compilation"]
    UPDATE_SUPPORT["Update manifest supports<br/>update_supports_in_manifest_json.py"]
    PACKAGE_TESTS["Package test artifacts<br/>tar/zip with tests/<br/>ten_manager/<br/>tgn_args.txt"]
    UPLOAD["Upload Artifacts<br/>tests-artifacts-*"]
    
    CHECKOUT --> SETUP
    SETUP --> VERSION
    VERSION --> TGN_GEN
    TGN_GEN --> TGN_BUILD
    TGN_BUILD --> UPDATE_SUPPORT
    UPDATE_SUPPORT --> PACKAGE_TESTS
    PACKAGE_TESTS --> UPLOAD
```

#### Platform-Specific Build Arguments

**Linux Debug:**
```bash
tgn gen linux x64 debug -- \
  is_clang=false \
  ten_rust_force_release=true \
  log_level=1 \
  enable_serialized_actions=true \
  ten_enable_cargo_clean=true \
  ten_enable_go_lint=true \
  ten_enable_rust_incremental_build=false
```

**Linux Release:**
```bash
tgn gen linux x64 release -- \
  is_clang=false \
  ten_rust_force_release=true \
  log_level=1 \
  enable_serialized_actions=true
```

**macOS:**
```bash
tgn gen mac x64 release -- \
  log_level=1 \
  enable_serialized_actions=true \
  ten_rust_enable_gen_cargo_config=false \
  ten_enable_cargo_clean=true \
  ten_enable_python_binding=true \
  ten_manager_enable_frontend=false
```

**Windows (MSVC):**
```powershell
tgn gen win x64 release -- `
  is_mingw=false `
  is_clang=true `
  vs_version=2022 `
  log_level=1 `
  ten_enable_nodejs_binding=true
```

#### Rust Toolchain Selection

Linux debug builds use nightly Rust for ASAN support:

```bash
if [ "${{ matrix.build_type }}" = "debug" ]; then
  rustup update nightly
  rustup default nightly
else
  rustup default stable
fi
```

Windows builds use nightly for both msvc and mingw due to CGO requirements.

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:144-187]()
- [.github/workflows/mac_x64.yml:146-192]()
- [.github/workflows/win.yml:260-296]()
- [.github/workflows/linux_ubuntu2204.yml:160-170]()

### Stage 3: Test Execution

Tests run in parallel jobs that depend on the build stage. Each test job downloads the packaged test artifacts.

#### Test Job Dependencies

```mermaid
graph TB
    BUILD["Build Job<br/>Produces tests-artifacts.tar.gz"]
    
    subgraph "Test Jobs (Parallel)"
        STANDALONE["test-standalone<br/>Downloads artifacts<br/>Runs unit tests"]
        TMAN["test-integration-ten-manager<br/>Downloads artifacts<br/>Runs pytest tests"]
        CPP["test-integration-cpp<br/>Downloads artifacts<br/>Runs C++ integration tests"]
        PY["test-integration-python<br/>Downloads artifacts<br/>Runs Python integration tests"]
        GO["test-integration-go<br/>Downloads artifacts<br/>Runs Go integration tests"]
        NODE["test-integration-nodejs<br/>Downloads artifacts<br/>Runs Node.js integration tests"]
    end
    
    BUILD --> STANDALONE
    BUILD --> TMAN
    BUILD --> CPP
    BUILD --> PY
    BUILD --> GO
    BUILD --> NODE
```

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:450-849]()

## Test Types and Execution

### Standalone Unit Tests

These tests run without dependencies on external services and test individual components.

#### Test Binaries

| Test Binary | Component Tested | Language | Location |
|------------|------------------|----------|----------|
| `ten_utils_unit_test` | Utility library | C++ | `out/{platform}/{arch}/tests/standalone/` |
| `ten_runtime_unit_test` | Core runtime | C++ | `out/{platform}/{arch}/tests/standalone/` |
| `ten_runtime_smoke_test` | Basic runtime functionality | C++ | `out/{platform}/{arch}/tests/standalone/` |
| `ten_rust/unit_test` | Rust runtime components | Rust | `out/{platform}/{arch}/tests/standalone/ten_rust/` |
| `ten_rust/integration_test` | Rust integration | Rust | `out/{platform}/{arch}/tests/standalone/ten_rust/` |
| `ten_manager/unit_test` | Package manager | Rust | `out/{platform}/{arch}/tests/standalone/ten_manager/` |
| `ten_manager/integration_test` | TMAN integration | Rust | `out/{platform}/{arch}/tests/standalone/ten_manager/` |

#### Execution Example (Linux)

```bash
# Set environment variables for memory tracking and ASAN
export ASAN_OPTIONS="detect_leaks=1:detect_stack_use_after_return=1:color=always:unmap_shadow_on_exit=1:abort_on_error=1"
export MALLOC_CHECK_=3
export TEN_ENABLE_MEMORY_TRACKING="true"
export TEN_ENABLE_BACKTRACE_DUMP="true"

# Run C++ unit tests
chmod +x out/linux/x64/tests/standalone/ten_utils_unit_test
out/linux/x64/tests/standalone/ten_utils_unit_test

chmod +x out/linux/x64/tests/standalone/ten_runtime_unit_test
out/linux/x64/tests/standalone/ten_runtime_unit_test

# Run Rust tests with single-threaded execution
cd out/linux/x64/tests/standalone/ten_rust
./unit_test --nocapture --test-threads=1
./integration_test --nocapture --test-threads=1
```

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:571-627]()
- [.github/workflows/linux_ubuntu2204.yml:609-624]()

### Integration Tests - ten_manager

These tests verify `tman` functionality using pytest.

```bash
# Install pytest dependencies
python .github/tools/setup_pytest_dependencies.py

# Update tman config for local registry
CONFIG_FILE="out/linux/x64/tests/local_registry/config.json"
sed -i "s|\(file://\)[^\"]*\(out\/linux\/x64\/tests\/local_registry\)|\1${GITHUB_WORKSPACE}/\2|" $CONFIG_FILE

# Run pytest tests
cd out/linux/x64/
pytest -s tests/ten_manager/
```

The tests use a local registry configured in `config.json` to avoid network dependencies.

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:823-840]()
- [.github/workflows/linux_ubuntu2204.yml:561-569]()

### Integration Tests - Language Bindings

Each language binding has its own integration test suite.

#### C++ Integration Tests

```bash
cd out/linux/x64/tests/ten_runtime
pytest -s .
```

**Test categories include:**
- Message passing between extensions
- Graph validation and execution
- Extension lifecycle management
- Cross-language communication

#### Python Integration Tests

```bash
cd out/linux/x64/tests/ten_runtime_python
pytest -s .
```

Tests Python-specific bindings and async extension patterns.

#### Go Integration Tests

```bash
cd out/linux/x64/tests/ten_runtime_go
go test ./... -v
```

#### Node.js Integration Tests

```bash
cd out/linux/x64/tests/ten_runtime_nodejs
npm test
```

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:850-1250]()
- [.github/workflows/linux_ubuntu2204.yml:1050-1150]()
- [.github/workflows/linux_ubuntu2204.yml:1250-1350]()
- [.github/workflows/linux_ubuntu2204.yml:1450-1550]()

### UI Tests - TMAN Designer

The TMAN Designer frontend is tested with Playwright in dedicated workflows.

```mermaid
graph LR
    BUILD_TMAN["Build tman with frontend<br/>ten_manager_enable_frontend=true"]
    START_BACKEND["Start tman designer<br/>./tman --verbose designer &<br/>Port 49483"]
    WAIT["Wait for server<br/>curl http://127.0.0.1:49483/<br/>Max 30 seconds"]
    PLAYWRIGHT["Run Playwright Tests<br/>npx playwright test"]
    CLEANUP["Cleanup<br/>kill tman process"]
    UPLOAD["Upload Report<br/>playwright-report/"]
    
    BUILD_TMAN --> START_BACKEND
    START_BACKEND --> WAIT
    WAIT --> PLAYWRIGHT
    PLAYWRIGHT --> CLEANUP
    CLEANUP --> UPLOAD
```

#### Test Execution

```bash
# Install Playwright browsers
cd core/src/ten_manager/designer_frontend
npx playwright install --with-deps

# Start tman designer backend
cd out/linux/x64/ten_manager/bin
./tman --verbose designer &
TMAN_PID=$!

# Wait for server availability
timeout=30
while [ $timeout -gt 0 ]; do
  if curl -s http://127.0.0.1:49483/ > /dev/null; then
    echo "Server is up!"
    break
  fi
  sleep 1
  timeout=$((timeout-1))
done

# Run Playwright tests
cd core/src/ten_manager/designer_frontend
npx playwright test

# Cleanup
kill $TMAN_PID
```

**Sources:**
- [.github/workflows/tman_full_linux_x64.yml:230-280]()
- [.github/workflows/tman_full_linux_x64.yml:177-234]()

## Testing Environment Configuration

### Container Images

Most Linux builds and tests run in pre-configured containers:

- **Framework builds**: `ghcr.io/ten-framework/ten_building_ubuntu2204`
- **AI agent builds**: `ghcr.io/ten-framework/ten_agent_build:0.7.14`

These containers include all required build tools and dependencies.

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:47-48]()
- [.github/workflows/ai_agents.yaml:42-43]()

### System Configuration

Tests that involve concurrent connections require system tuning:

```bash
# Increase file descriptor limit
TARGET=102400
HARD=$(ulimit -Hn)
if [ "$HARD" != "unlimited" ] && [ "$HARD" -lt "$TARGET" ]; then
  TARGET="$HARD"
fi
ulimit -n "$TARGET"

# Increase TCP listening backlog
sysctl -w net.core.somaxconn=8192

# macOS also increases stack size
ulimit -s 32768  # 32MB stack
```

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:534-555]()
- [.github/workflows/mac_x64.yml:465-478]()

### Environment Variables for Testing

#### ASAN (AddressSanitizer) Configuration

Linux debug builds enable comprehensive memory error detection:

```bash
export ASAN_OPTIONS="detect_leaks=1:detect_stack_use_after_return=1:color=always:unmap_shadow_on_exit=1:abort_on_error=1"
export MALLOC_CHECK_=3
export TEN_ENABLE_MEMORY_TRACKING="true"
export TEN_ENABLE_BACKTRACE_DUMP="true"
export RUST_BACKTRACE="full"
```

- `detect_leaks=1`: Enable leak detection
- `detect_stack_use_after_return=1`: Detect use-after-return bugs
- `abort_on_error=1`: Stop on first error for faster debugging
- `MALLOC_CHECK_=3`: Additional malloc corruption checks

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:572-576]()
- [.github/workflows/linux_ubuntu2204.yml:611-616]()

## Artifact Management

### Build Artifacts

After successful builds, artifacts are packaged and uploaded for use by test jobs.

#### Test Artifacts

```bash
# Package tests preserving permissions
files=""
for item in tests ten_manager tgn_args.txt; do
  if [ -e "out/linux/x64/$item" ]; then
    files="$files out/linux/x64/$item"
  fi
done

if [ -n "$files" ]; then
  tar -czvf tests-artifacts.tar.gz $files
fi
```

The tarball includes:
- `tests/` - All test binaries and test data
- `ten_manager/` - TMAN binary for package operations
- `tgn_args.txt` - Build configuration for reference

**Upload:**
```yaml
- name: Upload tests relevant artifacts
  uses: actions/upload-artifact@v4
  with:
    name: tests-artifacts-linux-ubuntu2204-${{ matrix.compiler }}-${{ matrix.build_type }}-${{ matrix.arch }}
    path: tests-artifacts.tar.gz
```

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:223-241]()
- [.github/workflows/linux_ubuntu2204.yml:236-241]()

### Release Artifacts

On release events or tag pushes, packages are created for distribution.

#### Package Contents

Linux/macOS/Windows packages include:

**System Packages:**
- `ten_packages/system/ten_runtime`
- `ten_packages/system/ten_runtime_go`
- `ten_packages/system/ten_runtime_python`
- `ten_packages/system/ten_runtime_nodejs`
- `ten_packages/system/pytest_ten`

**Extension Templates:**
- `ten_packages/extension/default_extension_cpp`
- `ten_packages/extension/default_extension_go`
- `ten_packages/extension/default_extension_python`
- `ten_packages/extension/default_async_extension_python`
- `ten_packages/extension/default_asr_extension_python`
- `ten_packages/extension/default_llm_extension_python`
- `ten_packages/extension/default_tts_extension_python`
- `ten_packages/extension/default_mllm_extension_python`
- `ten_packages/extension/default_extension_nodejs`
- `ten_packages/extension/webrtc_vad_cpp`

**Addon Loaders:**
- `ten_packages/addon_loader/python_addon_loader`
- `ten_packages/addon_loader/nodejs_addon_loader`

**Sample Apps:**
- `app/default_app_cpp`
- `app/default_app_go`
- `app/default_app_python`
- `app/default_app_nodejs`
- `app/transcriber_demo`

#### Package Creation

```bash
cd out/linux/x64

# Filter existing files only
EXISTING_FILES=()
for file in "${FILES_TO_PACKAGE[@]}"; do
  if [ -e "$file" ]; then
    EXISTING_FILES+=("$file")
  fi
done

# Create platform-specific archive
zip -vr ten_packages-linux-gcc-release-x64.zip "${EXISTING_FILES[@]}"
```

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:243-296]()
- [.github/workflows/linux_ubuntu2204.yml:249-273]()

## Package Publishing

### GitHub Releases

Packages are published to GitHub Releases on release events:

```yaml
- name: Publish to release assets
  uses: softprops/action-gh-release@v2
  if: matrix.arch == 'x64' && (github.event_name == 'release' || startsWith(github.ref, 'refs/tags/'))
  with:
    tag_name: ${{ github.event_name == 'release' && github.event.release.tag_name || github.ref_name }}
    files: |
      out/linux/x64/ten_packages-linux-gcc-release-x64.zip
```

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:298-304]()

### TEN Cloud Store

After building release packages, they are published to the TEN Cloud Store using `tman`:

```bash
TMAN_BIN=$(pwd)/out/linux/x64/ten_manager/bin/tman

cd out/linux/x64
ARRAY=(
  "app/default_app_cpp"
  "ten_packages/system/ten_runtime"
  "ten_packages/extension/default_extension_python"
  # ... more packages
)

for item in "${ARRAY[@]}"; do
  cd "$item"
  
  # Get package identity
  identity=$(${TMAN_BIN} package --get-identity 2>/dev/null)
  
  # Delete existing package (optional)
  read -r pkg_type pkg_name pkg_version pkg_hash <<< "$identity"
  ${TMAN_BIN} --admin-token $TOKEN delete "$pkg_type" "$pkg_name" "$pkg_version" "$pkg_hash"
  
  # Publish new version
  ${TMAN_BIN} --user-token $TOKEN publish
  
  cd -
done
```

Publishing only occurs for:
- Release events or tagged commits
- Linux gcc release x64 builds
- macOS release builds
- Windows msvc release builds

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:314-395]()
- [.github/workflows/linux_ubuntu2204.yml:365-378]()

### Ubuntu PPA

The TMAN binary is distributed via Ubuntu PPA for easy installation on Ubuntu-based systems.

```bash
# Get version from binary
TMAN_BINARY="out/linux/x64/ten_manager/bin/tman"
VERSION=$($TMAN_BINARY --version 2>&1 | head -1 | grep -oP '\d+\.\d+\.\d+')

# Set PPA configuration
export PPA_VERSION="$VERSION"
export PPA_PACKAGE_NAME="tman"
export PPA_SOURCE_BINARY="$TMAN_BINARY"
export PPA_ARCH="amd64"
export PPA_DISTRIBUTIONS="jammy noble plucky questing"

# Run upload script
bash tools/tman/upload-to-ppa.sh
```

The PPA supports multiple Ubuntu releases:
- **jammy**: Ubuntu 22.04 LTS
- **noble**: Ubuntu 24.04 LTS
- **plucky**: Ubuntu 24.10
- **questing**: Ubuntu 25.04

**Sources:**
- [.github/workflows/tman_full_linux_x64.yml:186-229]()
- [.github/workflows/tman_full_linux_x64.yml:208-220]()

## Platform-Specific Build Details

### Linux (Ubuntu 22.04) Configuration

```mermaid
graph TB
    CONTAINER["Container:<br/>ghcr.io/ten-framework/ten_building_ubuntu2204"]
    TOOLS["Install Tools:<br/>- Go 1.24.3<br/>- Rust (nightly for debug)<br/>- Node.js 20"]
    MULTILIB["Install gcc-multilib<br/>(for x86 builds only)"]
    BUILD_ARGS["Build Arguments:<br/>is_clang=false/true<br/>ten_rust_force_release=true<br/>ten_enable_go_lint=true<br/>ten_enable_ffmpeg_extensions=true"]
    BUILD["Execute Build:<br/>tgn gen linux x64 debug<br/>tgn build linux x64 debug"]
    
    CONTAINER --> TOOLS
    TOOLS --> MULTILIB
    MULTILIB --> BUILD_ARGS
    BUILD_ARGS --> BUILD
```

**x86 32-bit Build Support:**

The x86 architecture has limited support:
- Only gcc compiler (no clang)
- Only debug builds for gcc
- Rust, Go, Python, and Node.js bindings disabled

```bash
if [ "${{ matrix.arch }}" = "x86" ]; then
  EXTRA_ARGS="is_clang=false ten_enable_ten_rust=false ten_enable_ten_manager=false ten_manager_enable_tests=false ten_enable_go_binding=false ten_enable_python_binding=false ten_enable_nodejs_binding=false ten_manager_enable_frontend=false"
fi
```

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:144-189]()
- [.github/workflows/linux_ubuntu2204.yml:178-182]()
- [.github/workflows/linux_ubuntu2204.yml:138-142]()

### macOS Configuration

macOS builds require special handling for LLVM and library paths.

```bash
# Install LLVM 20 (workaround for issue #155531)
brew install llvm@20

# For debug builds, use LLVM's libc++
if [ ${{ matrix.build_type }} == "debug" ]; then
  export PATH="/usr/local/opt/llvm/bin:$PATH"
  
  # Find and link LLVM's libc++
  LLVM_PREFIX="$(brew --prefix llvm)"
  LLVM_LIBCXX_DYLIB="$(find "$LLVM_PREFIX" -name 'libc++.1.dylib' -print -quit)"
  LLVM_LIBCXX_DIR="$(dirname "$LLVM_LIBCXX_DYLIB")"
  export LIBRARY_PATH="$LLVM_LIBCXX_DIR:$LIBRARY_PATH"
  export LDFLAGS="-L$LLVM_LIBCXX_DIR $LDFLAGS"
fi

# Add gettext for intl library
GETTEXT_LIB_PATH="$(brew --prefix gettext)/lib"
export LIBRARY_PATH="$GETTEXT_LIB_PATH:$LIBRARY_PATH"
export LDFLAGS="-L$GETTEXT_LIB_PATH $LDFLAGS"
```

**Stack Size Adjustment:**

macOS tests increase the stack size limit:

```bash
ulimit -s 32768  # 32MB instead of default 8MB
```

**Sources:**
- [.github/workflows/mac_x64.yml:146-185]()
- [.github/workflows/mac_x64.yml:148-167]()
- [.github/workflows/mac_x64.yml:471-473]()

### Windows Configuration

Windows builds support two compiler toolchains with different configurations.

#### MSVC Build

```powershell
# Setup MSVC environment
- uses: ilammy/msvc-dev-cmd@v1

# Build arguments for MSVC
$buildArgs = @(
  "is_mingw=false",
  "is_clang=true",           # Use clang-cl.exe
  "vs_version=2022",
  "ten_enable_nodejs_binding=true"
)
```

#### MinGW Build

```powershell
# Download and install MinGW 15.2.0
$mingwUrl = "https://github.com/niXman/mingw-builds-binaries/releases/download/15.2.0-rt_v13-rev0/x86_64-15.2.0-release-posix-seh-ucrt-rt_v13-rev0.7z"

# Extract and add to PATH
& "C:\Program Files\7-Zip\7z.exe" x $mingwArchive -o"$mingwBase" -y
$mingwBinPath = Join-Path $mingw64Path.FullName "bin"
echo "$mingwBinPath" | Out-File -FilePath $env:GITHUB_PATH -Encoding utf8 -Append

# Build arguments for MinGW
$buildArgs = @(
  "is_mingw=true",
  "is_clang=false",
  "ten_enable_nodejs_binding=false"  # MinGW doesn't support Node.js binding
)
```

#### Rust Toolchain for Windows

Both toolchains require nightly Rust:

```powershell
if ("${{ matrix.compiler }}" -eq "mingw") {
  rustup default nightly-x86_64-pc-windows-gnu
} else {
  # MSVC also needs nightly due to CGO using MinGW
  rustup default nightly-x86_64-pc-windows-msvc
}
```

**MSVC-Specific: Import Library Copying**

For MSVC release builds, import libraries (`.lib` files) must be copied to package directories before publishing:

```powershell
# Copy .lib files for ten_runtime package
$ten_runtime_lib_dir = "ten_packages/system/ten_runtime/lib"
Copy-Item "ten_runtime.dll.lib" "$ten_runtime_lib_dir/" -Force
Copy-Item "ten_utils.dll.lib" "$ten_runtime_lib_dir/" -Force

# Copy .lib files for ten_runtime_python package
$ten_runtime_python_lib_dir = "ten_packages/system/ten_runtime_python/lib"
Copy-Item "libten_runtime_python.pyd.lib" "$ten_runtime_python_lib_dir/" -Force
```

**Sources:**
- [.github/workflows/win.yml:124-127]()
- [.github/workflows/win.yml:137-208]()
- [.github/workflows/win.yml:219-232]()
- [.github/workflows/win.yml:286-293]()
- [.github/workflows/win.yml:412-472]()

## ASAN and Memory Testing

AddressSanitizer (ASAN) is enabled for Linux debug builds to catch memory errors.

### ASAN Configuration

Linux debug builds use Rust nightly toolchain for ASAN support:

```bash
if [ "${{ matrix.build_type }}" = "debug" ]; then
  rustup update nightly
  rustup default nightly
fi
```

The build system is configured with ASAN-friendly options:

```bash
EXTRA_ARGS="is_clang=true"  # ASAN works best with clang
```

### Runtime ASAN Options

Test jobs set comprehensive ASAN options:

```bash
export ASAN_OPTIONS="detect_leaks=1:detect_stack_use_after_return=1:color=always:unmap_shadow_on_exit=1:abort_on_error=1"
export MALLOC_CHECK_=3
export TEN_ENABLE_MEMORY_TRACKING="true"
export TEN_ENABLE_BACKTRACE_DUMP="true"
export RUST_BACKTRACE="full"
```

| Option | Purpose |
|--------|---------|
| `detect_leaks=1` | Enable memory leak detection |
| `detect_stack_use_after_return=1` | Detect use-after-scope bugs |
| `color=always` | Colored output for easier reading |
| `unmap_shadow_on_exit=1` | Clean up shadow memory on exit |
| `abort_on_error=1` | Stop immediately on first error |
| `MALLOC_CHECK_=3` | Additional glibc malloc checks |
| `TEN_ENABLE_MEMORY_TRACKING` | TEN Framework's internal tracking |
| `TEN_ENABLE_BACKTRACE_DUMP` | Dump stack traces on errors |
| `RUST_BACKTRACE=full` | Full Rust backtraces |

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:160-170]()
- [.github/workflows/linux_ubuntu2204.yml:572-576]()
- [.github/workflows/linux_ubuntu2204.yml:591-596]()

## AI Agent Testing

AI agents in `ai_agents/` have a separate workflow with lint and test jobs.

```mermaid
graph LR
    CONTAINER["Container:<br/>ten_agent_build:0.7.14"]
    USE_AGENT["task use AGENT=<br/>agents/examples/voice-assistant"]
    FORMAT["Format Check:<br/>task check"]
    BUILD_DEPS["Build Dependencies:<br/>task build-agent-deps"]
    LINT["Lint:<br/>task lint"]
    TEST["Tests:<br/>task test -- -s -v"]
    
    CONTAINER --> USE_AGENT
    USE_AGENT --> FORMAT
    FORMAT --> BUILD_DEPS
    BUILD_DEPS --> LINT
    LINT --> TEST
```

The workflow tests multiple agent examples:
- `agents/examples/voice-assistant`
- `agents/examples/voice-assistant-realtime`

**Task Commands:**
```bash
cd ai_agents

# Select agent to test
task use AGENT=agents/examples/voice-assistant

# Run format check (black, flake8, biome)
task check

# Build agent dependencies
task build-agent-deps

# Run linters
task lint

# Run tests with verbose output
task test -- -s -v
```

**Sources:**
- [.github/workflows/ai_agents.yaml:34-127]()
- [.github/workflows/ai_agents.yaml:42-50]()
- [.github/workflows/ai_agents.yaml:106-126]()

## CodeQL Security Analysis

CodeQL runs on a schedule and for pull requests to scan for security vulnerabilities.

### Language Coverage

```yaml
matrix:
  include:
    - language: actions
      build-mode: none
    - language: c-cpp
      build-mode: manual
    - language: go
      build-mode: autobuild
    - language: javascript-typescript
      build-mode: none
    - language: python
      build-mode: none
```

### C/C++ Manual Build

For C/C++, a minimal build is performed to analyze code:

```bash
export PATH=$(pwd)/core/ten_gn:$PATH
go env -w GOFLAGS="-buildvcs=false"

# Minimal debug build without language bindings
tgn gen linux x64 debug -- \
  enable_serialized_actions=true \
  ten_rust_enable_gen_cargo_config=false \
  ten_enable_ten_rust=false \
  ten_enable_rust_incremental_build=false \
  ten_manager_enable_frontend=false \
  ten_enable_nodejs_binding=false \
  ten_enable_python_binding=false \
  ten_enable_go_binding=false

# Build only smoke test target
tgn build:ten_runtime_smoke_test linux x64 debug
```

This minimal build reduces analysis time while covering the core C++ codebase.

**Sources:**
- [.github/workflows/codeql.yml:23-148]()
- [.github/workflows/codeql.yml:34-47]()
- [.github/workflows/codeql.yml:128-138]()

## Concurrency and Optimization

### Concurrency Groups

Each workflow defines a concurrency group to cancel redundant runs:

```yaml
concurrency:
  group: linux-intel-ubuntu2204-${{ github.head_ref }}
  cancel-in-progress: true
```

This ensures:
- Only the latest commit in a PR triggers builds
- Previous builds are automatically cancelled
- Resources are not wasted on outdated code

### PR Status Checking

Two-level PR status checking prevents wasted CI time:

1. **Workflow level**: Reusable workflow checks PR status before any jobs run
2. **Matrix level**: Each matrix job rechecks before starting

This catches PRs that are merged or closed while matrix jobs are queuing:

```javascript
if (pr.data.state === 'closed') {
  if (pr.data.merged) {
    core.setFailed('PR has been merged, stopping execution to save resources.');
  } else {
    core.setFailed('PR has been closed, stopping execution to save resources.');
  }
}
```

### Disk Space Management

Large builds monitor and manage disk space:

```bash
df -h .  # Check available space

# Clean up after each test phase
rm -rf out/linux/x64/tests/standalone/ten_utils_unit_test
df -h .
```

For CodeQL analysis:

```bash
apt-get clean  # Free up space before analysis
```

**Sources:**
- [.github/workflows/linux_ubuntu2204.yml:23-25]()
- [.github/workflows/linux_ubuntu2204.yml:28-107]()
- [.github/workflows/linux_ubuntu2204.yml:583-588]()
- [.github/workflows/codeql.yml:140-142]()

## Summary

The TEN Framework's CI/CD system provides comprehensive automated testing and deployment across 14+ platform/compiler/architecture combinations. Key features include:

- **Multi-platform coverage**: Linux (x64, ARM64, x86), macOS (x64, ARM64), Windows (x64)
- **Comprehensive testing**: Unit tests, integration tests, UI tests, security scanning
- **Memory safety**: ASAN-enabled debug builds with extensive error detection
- **Automated publishing**: GitHub Releases, TEN Cloud Store, Ubuntu PPA
- **Resource efficiency**: Concurrency controls and PR status checking minimize wasted resources
- **Security analysis**: Weekly CodeQL scans across 5 languages

All workflows are defined in `.github/workflows/` and can be monitored via the GitHub Actions tab in the repository.

---

