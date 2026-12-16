<!-- source: DeepWiki mcp.deepwiki.com · repo triton-inference-server/server · page 2 Building and Deployment · fetched 2026-11-19 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile.sdk](Dockerfile.sdk)
- [README.md](README.md)
- [TRITON_VERSION](TRITON_VERSION)
- [build.py](build.py)
- [compose.py](compose.py)
- [deploy/alibaba-cloud/README.md](deploy/alibaba-cloud/README.md)
- [deploy/aws/values.yaml](deploy/aws/values.yaml)
- [deploy/gcp/values.yaml](deploy/gcp/values.yaml)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml)
- [deploy/gke-marketplace-app/server-deployer/build_and_push.sh](deploy/gke-marketplace-app/server-deployer/build_and_push.sh)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml)
- [deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml](deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml)
- [deploy/gke-marketplace-app/server-deployer/schema.yaml](deploy/gke-marketplace-app/server-deployer/schema.yaml)
- [qa/L0_infer/install_and_test.sh](qa/L0_infer/install_and_test.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/grpc/CMakeLists.txt](src/grpc/CMakeLists.txt)
- [src/python/CMakeLists.txt](src/python/CMakeLists.txt)
- [src/python/tritonfrontend/CMakeLists.txt](src/python/tritonfrontend/CMakeLists.txt)

</details>



This page is a landing page for build and deployment topics. It summarizes the overall toolchain, the Docker images produced, and the cloud deployment configurations available in this repository. For detailed coverage of each area, see the sub-pages:

- **[Build System](#2.1)** — full `build.py` flag reference, CMake options, and platform targets.
- **[Docker Containers](#2.2)** — per-image contents, multi-stage structure, and the SDK image.
- **[Cloud Deployment](#2.3)** — Helm charts for GKE, GCP, AWS, and Alibaba Cloud.

---

## Toolchain Overview

Triton Inference Server is built via a two-layer system:

1.  **`build.py`** — the top-level Python orchestration script. It generates shell scripts, clones sub-repositories, invokes Docker (optionally), and drives CMake for each component.
2.  **CMake** — the underlying build system. The root `CMakeLists.txt` wires together third-party dependencies (fetched via `FetchContent`) and a nested `ExternalProject` for the server executable itself.

The version of a release is stored in [TRITON_VERSION]() and cross-referenced to container versions through the `DEFAULT_TRITON_VERSION_MAP` dictionary in [build.py:73-82]().

**Component version map (as of current `main` branch)**

| Key | Value |
|---|---|
| `release_version` | `2.69.0dev` |
| `triton_container_version` | `26.05dev` |
| `upstream_container_version` | `26.03` |
| `ort_version` | `1.24.4` |
| `ort_openvino_version` | `2026.0.0` |
| `standalone_openvino_version` | `2026.0.0` |
| `dcgm_version` | `4.5.3-1` |

Sources: [build.py:73-82](), [TRITON_VERSION:1-1]()

---

## Build Entry Points

**Overall build flow** (Docker path)

```mermaid
flowchart TD
    A["build.py"] -->|"generates"| B["BuildScript (bash/ps1)"]
    B -->|"git clone each sub-repo"| C["backend repos\nrepoagent repos\ncache repos"]
    B -->|"runs cmake"| D["CMakeLists.txt (root)"]
    D -->|"FetchContent"| E["repo-common\nrepo-core\nrepo-backend"]
    D -->|"ExternalProject_Add"| F["src/CMakeLists.txt\n(tritonserverexe project)"]
    F -->|"builds"| G["tritonserver executable\nlibtritonserver.so\nendpoint libraries"]
    B -->|"docker build"| H["Docker images"]
```

Sources: [build.py:150-202](), [src/CMakeLists.txt:29-55](), [src/CMakeLists.txt:96-108]()

---

The `build.py` script can operate in two modes:

| Mode | Description |
|---|---|
| Docker build (default) | Generates a `Dockerfile.buildbase` and runs the full build inside a container. |
| Non-Docker build | Runs CMake/make directly on the host using the `--no-container-build` flag. |

The `compose.py` script is an alternative entry point for creating a custom server image from an existing pre-built NGC container without rebuilding from source. It assembles a `Dockerfile` that copies only the requested backends, repoagents, and caches from a "full" image into a "minimal" base image [compose.py:60-110]().

Sources: [build.py:47-50](), [compose.py:60-110](), [compose.py:112-127]()

---

## CMake Feature Flags

The `src/CMakeLists.txt` controls optional features via CMake variables. `build.py` translates its command-line flags into the corresponding `-D` arguments for the build process.

**Feature flag summary**

| CMake Variable | Description |
|---|---|
| `TRITON_ENABLE_HTTP` | Enables HTTP/REST endpoint [src/CMakeLists.txt:222-227]() |
| `TRITON_ENABLE_GRPC` | Enables gRPC endpoint [src/CMakeLists.txt:57-60]() |
| `TRITON_ENABLE_SAGEMAKER` | Enables SageMaker endpoint [src/CMakeLists.txt:229-234]() |
| `TRITON_ENABLE_VERTEX_AI` | Enables Vertex AI endpoint [src/CMakeLists.txt:236-241]() |
| `TRITON_ENABLE_GPU` | Enables CUDA support [src/CMakeLists.txt:198-210]() |
| `TRITON_ENABLE_METRICS` | Enables Prometheus metrics [src/CMakeLists.txt:73-77]() |
| `TRITON_ENABLE_TRACING` | Enables OpenTelemetry tracing [src/CMakeLists.txt:81-87]() |
| `TRITON_ENABLE_ASAN` | Enables Address Sanitizer [src/CMakeLists.txt:187-196]() |

Sources: [src/CMakeLists.txt:57-241]()

---

## Build Targets and Output

**Diagram: CMake targets and their resulting artifacts**

```mermaid
flowchart LR
    subgraph "src/CMakeLists.txt"
        main["main (executable)\n→ tritonserver"]
        common["triton-common-logging\n(repo-common)"]
        core["triton-core-serverapi\n(repo-core)"]
        shm["shared_memory_manager.cc"]
    end
    main --> common
    main --> core
    main --> shm
```

Sources: [src/CMakeLists.txt:96-108](), [src/CMakeLists.txt:177-185]()

The `tritonserver` binary is generated from `main.cc` [src/CMakeLists.txt:101-101](). On Linux, it is configured with an `INSTALL_RPATH` set to `../lib` relative to the binary location to ensure it finds required shared libraries [src/CMakeLists.txt:167-175]().

---

## Docker Images

The build system produces several Docker images. At a high level:

```mermaid
flowchart TD
    upstream["nvcr.io/nvidia/tritonserver:XX.XX-py3-min\n(Base Image)"]
    sdk_build["sdk_build (Stage)\nCompiles clients"]
    sdk["nvcr.io/nvidia/tritonserver:XX.XX-py3-sdk\n(Final SDK Image)"]
    full["nvcr.io/nvidia/tritonserver:XX.XX-py3\n(Full Server)"]
    compose["Custom Image\n(via compose.py)"]

    upstream --> sdk_build
    sdk_build --> sdk
    full --> compose
```

Sources: [Dockerfile.sdk:32-53](), [Dockerfile.sdk:138-178](), [compose.py:69-91]()

The **SDK image** (`Dockerfile.sdk`) is a multi-stage build:
1.  **Stage `sdk_build`**: Installs build tools and compiles C++, Python, and Java client libraries [Dockerfile.sdk:53-125]().
2.  **Final Stage**: Copies the compiled artifacts and installs runtime dependencies like `grpcio` [Dockerfile.sdk:138-181]().

Sources: [Dockerfile.sdk:53-181]()

---

## Platform Targets

`build.py` evaluates the target platform and architecture, which affects how Dockerfiles are generated and which dependencies are included.

| `target_platform()` value | Description |
|---|---|
| `linux` | Debian/Ubuntu-based Linux distributions [build.py:127-128]() |
| `rhel` | Red Hat Enterprise Linux / CentOS [build.py:130-131]() |
| `windows` | Windows 10 (PowerShell based build) [build.py:132-133]() |

Sources: [build.py:118-133](), [build.py:135-141]()

---

## Cloud Deployment

The `deploy/` directory contains Helm charts and configuration files for running Triton on Kubernetes clusters across several cloud platforms.

**Deployment targets at a glance**

| Directory | Platform | Model storage |
|---|---|---|
| `deploy/gcp/` | Google Kubernetes Engine (manual Helm) | GCS bucket (`gs://...`) |
| `deploy/aws/` | Amazon EKS (manual Helm) | S3 bucket (`s3://...`) |
| `deploy/gke-marketplace-app/` | GKE Marketplace (deployer image) | GCS bucket (`gs://...`) |

**GKE Marketplace autoscaling** uses Horizontal Pod Autoscaler (HPA) based on GPU utilization (Duty Cycle):

```yaml
minReplicaCount: 1
maxReplicaCount: 3
HPATargetAverageValue: 85   # GPU utilization % target
tritonProtocol: HTTP        # Request protocol
```

Sources: [deploy/gcp/values.yaml:32-32](), [deploy/aws/values.yaml:32-32](), [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:28-34]()

---

