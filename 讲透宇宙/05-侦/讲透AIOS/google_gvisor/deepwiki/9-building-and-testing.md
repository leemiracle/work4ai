<!-- source: DeepWiki mcp.deepwiki.com · repo google/gvisor · page 9 Building and Testing · fetched 2026-11-16 -->

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.buildkite/hooks/libhook](.buildkite/hooks/libhook)
- [.buildkite/hooks/post-command](.buildkite/hooks/post-command)
- [.buildkite/hooks/pre-command](.buildkite/hooks/pre-command)
- [.buildkite/pipeline.yaml](.buildkite/pipeline.yaml)
- [.buildkite/release.yaml](.buildkite/release.yaml)
- [BUILD](BUILD)
- [MODULE.bazel](MODULE.bazel)
- [Makefile](Makefile)
- [g3doc/architecture_guide/BUILD](g3doc/architecture_guide/BUILD)
- [g3doc/architecture_guide/intro_to_gvisor.md](g3doc/architecture_guide/intro_to_gvisor.md)
- [g3doc/architecture_guide/isolation_with_gvisor.svg](g3doc/architecture_guide/isolation_with_gvisor.svg)
- [g3doc/architecture_guide/isolation_with_linux_security_primitives.svg](g3doc/architecture_guide/isolation_with_linux_security_primitives.svg)
- [g3doc/architecture_guide/isolation_with_virtualization.svg](g3doc/architecture_guide/isolation_with_virtualization.svg)
- [g3doc/architecture_guide/packetflow.svg](g3doc/architecture_guide/packetflow.svg)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [images/README.md](images/README.md)
- [images/default/Dockerfile](images/default/Dockerfile)
- [images/gpu/triton/Dockerfile.x86_64](images/gpu/triton/Dockerfile.x86_64)
- [images/gpu/triton/tensorrt/Dockerfile.llama-2-7b-chat-hf](images/gpu/triton/tensorrt/Dockerfile.llama-2-7b-chat-hf)
- [images/gpu/triton/tensorrt/README.md](images/gpu/triton/tensorrt/README.md)
- [images/tpu/vllm/Dockerfile.x86_64](images/tpu/vllm/Dockerfile.x86_64)
- [nogo.yaml](nogo.yaml)
- [pkg/ring0/BUILD](pkg/ring0/BUILD)
- [pkg/sentry/loader/vdsodata/BUILD](pkg/sentry/loader/vdsodata/BUILD)
- [pkg/sentry/loader/vdsodata/vdsodata_amd64.go](pkg/sentry/loader/vdsodata/vdsodata_amd64.go)
- [pkg/sentry/loader/vdsodata/vdsodata_arm64.go](pkg/sentry/loader/vdsodata/vdsodata_arm64.go)
- [test/gpu/triton_test.go](test/gpu/triton_test.go)
- [test/tpu/BUILD](test/tpu/BUILD)
- [test/tpu/vllm_test.go](test/tpu/vllm_test.go)
- [tools/BUILD](tools/BUILD)
- [tools/bazel.mk](tools/bazel.mk)
- [tools/bazeldefs/BUILD](tools/bazeldefs/BUILD)
- [tools/bazeldefs/cc.bzl](tools/bazeldefs/cc.bzl)
- [tools/bazeldefs/defs.bzl](tools/bazeldefs/defs.bzl)
- [tools/bazeldefs/go.bzl](tools/bazeldefs/go.bzl)
- [tools/build_cover.sh](tools/build_cover.sh)
- [tools/builkite-check-paths.sh](tools/builkite-check-paths.sh)
- [tools/checkescape/BUILD](tools/checkescape/BUILD)
- [tools/checkescape/checkescape.go](tools/checkescape/checkescape.go)
- [tools/checkescape/test1/test1.go](tools/checkescape/test1/test1.go)
- [tools/checkescape/test2/test2.go](tools/checkescape/test2/test2.go)
- [tools/com_github_cloudflare_circl.patch](tools/com_github_cloudflare_circl.patch)
- [tools/defs.bzl](tools/defs.bzl)
- [tools/deps.bzl](tools/deps.bzl)
- [tools/github/BUILD](tools/github/BUILD)
- [tools/github/main.go](tools/github/main.go)
- [tools/github/reviver/BUILD](tools/github/reviver/BUILD)
- [tools/github/reviver/reviver.go](tools/github/reviver/reviver.go)
- [tools/go-allow-internal.patch](tools/go-allow-internal.patch)
- [tools/go_branch.sh](tools/go_branch.sh)
- [tools/go_marshal/BUILD](tools/go_marshal/BUILD)
- [tools/gpu/all_drivers_test.sh](tools/gpu/all_drivers_test.sh)
- [tools/images.mk](tools/images.mk)
- [tools/install_containerd.sh](tools/install_containerd.sh)
- [tools/nogo/BUILD](tools/nogo/BUILD)
- [tools/nogo/check/BUILD](tools/nogo/check/BUILD)
- [tools/nogo/check/analyzers.go](tools/nogo/check/analyzers.go)
- [tools/nogo/check/build.go](tools/nogo/check/build.go)
- [tools/nogo/check/check.go](tools/nogo/check/check.go)
- [tools/nogo/check/findings.go](tools/nogo/check/findings.go)
- [tools/nogo/cli/BUILD](tools/nogo/cli/BUILD)
- [tools/nogo/cli/cli.go](tools/nogo/cli/cli.go)
- [tools/nogo/defs.bzl](tools/nogo/defs.bzl)
- [tools/nogo/flags/flags.go](tools/nogo/flags/flags.go)
- [vdso/BUILD](vdso/BUILD)

</details>



This page provides a high-level overview of how to build gVisor from source and run its test suites. It covers the build system architecture, orchestration via Makefile, and the CI/CD pipeline.

For detailed information on the build system, static analysis, and code generation, see [Build System and CI/CD](#9.1).
For information about the specific testing framework used to validate system call implementation, see [Syscall Testing Framework](#9.2).

## Build System Architecture

gVisor uses Bazel as its primary build system with a Makefile wrapper for convenience. The build can be run locally or within a Docker container for a consistent, hermetic environment.

**Build System Components**

```mermaid
graph TD
    Developer["Developer"] -->|"make target"| Makefile["Makefile"]
    Makefile -->|"includes"| BazelMk["tools/bazel.mk"]
    Makefile -->|"includes"| ImagesMk["tools/images.mk"]
    
    BazelMk -->|"DOCKER_BUILD=true"| DockerCheck{{"Docker Build?"}}
    DockerCheck -->|"Yes"| BuilderImage["gvisor-builder-HASH-ARCH"]
    DockerCheck -->|"No"| LocalBazel["Local Bazel"]
    
    BuilderImage -->|"bazel-server"| BazelServer["Bazel Server<br>in Docker Container"]
    BazelServer -->|"wrapper()"| BazelCmd["bazel build/test"]
    LocalBazel -->|"direct call"| BazelCmd
    
    BazelCmd -->|"builds"| Targets["Build Targets"]
    
    Targets --> RunscBinary["//runsc:runsc"]
    Targets --> TestBinaries["//test/..."]
    
    BazelCmd -->|"caches to"| BazelCache["BAZEL_CACHE<br>~/.cache/bazel"]
```

The system has three layers:

1.  **Makefile Layer**: High-level targets defined in [Makefile:17-186]() that orchestrate builds and provide convenient shortcuts.
2.  **Docker Wrapper Layer**: Implemented in [tools/bazel.mk:19-170]() that manages the builder container (`gvisor-builder-HASH-ARCH`) and executes Bazel inside it.
3.  **Bazel Layer**: The actual build system that compiles code, runs tests, and manages dependencies.

Key build variables in `tools/bazel.mk`:
*   `DOCKER_BUILD`: Controls whether to wrap Bazel in a Docker container [tools/bazel.mk:44]().
*   `BAZEL_CACHE`: Directory for persistent build artifacts [tools/bazel.mk:75]().
*   `BUILDER_NAME`: The name of the Docker container used for building [tools/bazel.mk:69]().

Sources: [Makefile:1-186](), [tools/bazel.mk:1-170]()

## Building gVisor

### Prerequisites

To build gVisor, you need:
*   Go 1.26.3 (version specified in `go.mod` [go.mod:3]()).
*   Bazel (version specified in `images/default/bazelversion` [buildkite/hooks/pre-command:11]()).
*   GNU Make.
*   Docker (recommended).

### Basic Build Commands

Common build commands via the Makefile wrapper:

```bash
# Build the runsc binary
make build TARGETS="//runsc"

# Build with race detection enabled
make RACE_FLAGS="--config=race" build TARGETS="//runsc"

# Run a target with arguments
make run TARGETS="//runsc" ARGS="-version"
```

The Makefile includes various shortcuts for common operations:

| Command | Description | Source |
| :--- | :--- | :--- |
| `make build` | Builds specified `$(TARGETS)` | [Makefile:60-62]() |
| `make test` | Tests specified `$(TARGETS)` | [Makefile:64-66]() |
| `make copy` | Copies targets to `$(DESTINATION)` | [Makefile:68-70]() |
| `make run` | Runs target with `$(ARGS)` | [Makefile:72-74]() |
| `make sudo` | Runs target with `sudo -E` | [Makefile:80-82]() |

Sources: [Makefile:30-82]()

### Building Inside a Docker Container

By default, builds run inside a Docker container to ensure a consistent environment. This is controlled by `DOCKER_BUILD := true` in [tools/bazel.mk:44]().

**Container Build Flow**

```mermaid
graph TD
    MakeTarget["make build"] -->|"uses"| DOCKER_RUN_OPTIONS["DOCKER_RUN_OPTIONS"]
    DOCKER_RUN_OPTIONS -->|"mounts"| Volumes["Volumes"]
    
    Volumes --> CurDir["REPO_DIR:REPO_DIR"]
    Volumes --> BazelCache["BAZEL_CACHE:~/.cache/bazel"]
    Volumes --> DockerSocket["DOCKER_SOCKET"]
    
    DOCKER_RUN_OPTIONS -->|"config"| UID["UID/GID Mapping"]
    UID -->|"exec"| ExecBazel["bazel build //runsc"]
```

Key Docker options configured in [tools/bazel.mk:130-170]():
*   `--user $(UID):$(GID)`: Ensures files created in the container are owned by the host user [tools/bazel.mk:132]().
*   `-v "$(BAZEL_CACHE)"`: Persists Bazel's internal cache across runs [tools/bazel.mk:140]().
*   `--runtime=$(UNSANDBOXED_RUNTIME)`: Uses a standard runtime (default: `runc`) for the builder container itself [tools/bazel.mk:137]().

Sources: [tools/bazel.mk:41-170]()

## Testing gVisor

gVisor utilizes a multi-tiered testing strategy, ranging from unit tests to complex integration tests.

### Types of Tests

```mermaid
graph TD
    Tests["gVisor Tests"]
    Tests --> Unit["Unit Tests<br>pkg/..."]
    Tests --> Syscall["Syscall Tests<br>test/syscalls/..."]
    Tests --> Integration["Integration Tests<br>test/e2e/..."]
    Tests --> GPU["GPU Tests<br>test/gpu/..."]
    
    Unit -->|"cmd"| UnitCmd["make test TARGETS=//pkg/buffer:buffer_test"]
    Syscall -->|"macro"| SyscallMacro["syscall_test rule"]
    GPU -->|"cmd"| GPUCmd["make gpu-smoke-tests"]
```

The codebase uses custom Bazel macros and rules to wrap standard Go and C++ tests, often adding gVisor-specific requirements like `nogo` analysis [tools/defs.bzl:74-111]().

### Test Infrastructure Components

| Component | Purpose | Location |
| :--- | :--- | :--- |
| `nogo` | Static analysis tool integrated into the build [nogo.yaml:1-88](). | [tools/nogo/defs.bzl:1-144]() |
| `syscall_test` | Bazel macro to generate test variants for different platforms. | [tools/defs.bzl:1-200]() |
| `images.mk` | Orchestrates building and loading Docker images for tests. | [tools/images.mk:1-160]() |

Sources: [tools/nogo/defs.bzl:1-144](), [tools/defs.bzl:1-200](), [tools/images.mk:1-160]()

## Continuous Integration

gVisor uses Buildkite for CI/CD, defined in [.buildkite/pipeline.yaml:1-220]().

**CI Pipeline Stages:**
1.  **Smoke Tests**: Quick validation on AMD64 and ARM64 [.buildkite/pipeline.yaml:72-83]().
2.  **Build**: Verifies that all packages and the `runsc` binary compile [.buildkite/pipeline.yaml:98-122]().
3.  **Netstack Cross-Platform**: Ensures netstack builds on Darwin, Windows, FreeBSD, and OpenBSD [.buildkite/pipeline.yaml:135-175]().
4.  **GPU Workflow**: Specialized queue for NVIDIA driver and CUDA compatibility tests [.buildkite/pipeline.yaml:177-214]().

The CI environment is prepared using a `pre-command` hook that installs dependencies and configures the `buildkite_runtime` for integration testing [.buildkite/hooks/pre-command:90-122]().

Sources: [.buildkite/pipeline.yaml:1-220](), [.buildkite/hooks/pre-command:1-180](), [.buildkite/release.yaml:1-98]()

For details on specific build tools and CI analysis, see [Build System and CI/CD](#9.1).
For details on syscall validation, see [Syscall Testing Framework](#9.2).

---

