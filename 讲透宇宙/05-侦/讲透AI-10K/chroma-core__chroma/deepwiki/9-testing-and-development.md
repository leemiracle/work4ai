<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 9 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.github/actions/tilt/action.yaml](.github/actions/tilt/action.yaml)
- [.github/workflows/_deploy.yml](.github/workflows/_deploy.yml)
- [.github/workflows/_go-tests.yml](.github/workflows/_go-tests.yml)
- [.github/workflows/_python-tests.yml](.github/workflows/_python-tests.yml)
- [.github/workflows/_rust-tests.yml](.github/workflows/_rust-tests.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release-chromadb.yml](.github/workflows/release-chromadb.yml)
- [.github/workflows/release-dev-javascript-client.yml](.github/workflows/release-dev-javascript-client.yml)
- [.github/workflows/release-helm-chart.yml](.github/workflows/release-helm-chart.yml)
- [.github/workflows/release-javascript-client.yml](.github/workflows/release-javascript-client.yml)
- [RELEASE_PROCESS.md](RELEASE_PROCESS.md)
- [chromadb/test/conftest.py](chromadb/test/conftest.py)
- [chromadb/test/property/invariants.py](chromadb/test/property/invariants.py)
- [chromadb/test/property/strategies.py](chromadb/test/property/strategies.py)
- [chromadb/test/property/test_add.py](chromadb/test/property/test_add.py)
- [chromadb/test/property/test_add_gc.py](chromadb/test/property/test_add_gc.py)
- [chromadb/test/property/test_cross_version_persist.py](chromadb/test/property/test_cross_version_persist.py)
- [chromadb/test/property/test_embeddings.py](chromadb/test/property/test_embeddings.py)
- [chromadb/test/property/test_persist.py](chromadb/test/property/test_persist.py)
- [k8s/distributed-chroma/artifacthub-repo.yml](k8s/distributed-chroma/artifacthub-repo.yml)

</details>





This document covers ChromaDB's testing infrastructure, development workflows, and build system. It explains the property-based testing framework, CI/CD pipeline architecture, test fixtures, and processes for local development and releases.

For details on testing infrastructure and property-based testing, see [Testing Infrastructure](#9.1).
For details on the build system and package management, see [Build System and Dependencies](#9.2).
For details on the release workflow and versioning, see [Release Process](#9.3).

---

## Testing Philosophy and Architecture

ChromaDB employs a multi-layered testing strategy that combines property-based testing, integration tests, cluster tests, and cross-version compatibility verification. The testing framework is designed to validate correctness across thousands of randomly generated operation sequences while ensuring backward compatibility and distributed system behavior.

### Test Configuration System

The test suite uses environment variables and Hypothesis profiles to control test behavior. The `PROPERTY_TESTING_PRESET` environment variable selects between `fast` (50 examples), `normal` (100 examples), and `slow` (500 examples) profiles [chromadb/test/conftest.py:49-97]().

```mermaid
graph TB
    subgraph "Test Execution Contexts"
        RustOnly["CHROMA_RUST_BINDINGS_TEST_ONLY<br/>Direct Rust API Access"]
        Integration["CHROMA_INTEGRATION_TEST_ONLY<br/>Single Node Docker"]
        Cluster["CHROMA_CLUSTER_TEST_ONLY<br/>Distributed K8s/Tilt"]
    end
    
    subgraph "Test Harnesses"
        PyTest["pytest + chromadb.test.pytest_inventory"]
        Hypothesis["Hypothesis State Machines"]
        Tilt["Tilt CI Orchestration"]
    end

    RustOnly --> PyTest
    Integration --> PyTest
    Cluster --> Tilt
    Tilt --> PyTest
```
**Sources:** [chromadb/test/conftest.py:49-104](), [.github/workflows/_python-tests.yml:21-27]()

---

## Property-Based Testing

Property-based tests use Hypothesis state machines to generate random operation sequences (add, update, delete, upsert) and verify that invariants hold true.

### State Machine Architecture
The `EmbeddingStateMachineBase` [chromadb/test/property/test_embeddings.py:155-164]() defines the core logic for testing collection operations. It uses `strategies.recordsets` [chromadb/test/property/strategies.py:555-712]() to generate valid data and `invariants` to verify system state.

| Invariant Function | Role |
|:---|:---|
| `count()` | Verifies `collection.count()` matches expected records [chromadb/test/property/invariants.py:109-116]() |
| `ann_accuracy()` | Verifies KNN recall meets precision thresholds [chromadb/test/property/invariants.py:276-416]() |
| `ids_match()` | Verifies `collection.get()` returns correct IDs [chromadb/test/property/invariants.py:173-181]() |

For details, see [Testing Infrastructure](#9.1).

---

## CI/CD Pipeline

The CI pipeline is orchestrated via GitHub Actions, splitting tests across multiple environments to ensure stability.

### Pipeline Stages
1. **Change Detection**: Determines which tests to run based on file diffs (Rust, Python, Go, or Helm) [.github/workflows/pr.yml:18-121]().
2. **Build**: Compiles Rust bindings using `maturin` [.github/workflows/_python-tests.yml:29-56]() and builds the `chroma` CLI [.github/workflows/_python-tests.yml:57-74]().
3. **Test Sharding**: Python tests are sharded (e.g., `core-1` through `core-6`) to reduce total runtime [chromadb/test/conftest.py:200-201](), [.github/workflows/_python-tests.yml:82-176]().
4. **Integration**: Runs cluster tests using Tilt to spin up a full distributed environment including SysDB, Log Service, and Workers [.github/actions/tilt/action.yaml:1-41]().

```mermaid
graph LR
    subgraph "CI Pipeline: .github/workflows/release-chromadb.yml"
        CheckTag["check-tag"] --> GetVer["get-version"]
        GetVer --> TestLinux["python-tests-linux"]
        GetVer --> TestWin["python-tests-windows"]
        GetVer --> TestRust["rust-tests"]
        GetVer --> TestJS["javascript-client-tests"]
        
        TestLinux & TestWin & TestRust & TestJS --> ReleaseDocker["release-docker"]
        TestLinux & TestWin & TestRust & TestJS --> ReleasePyPI["release-pypi"]
    end
```
**Sources:** [.github/workflows/release-chromadb.yml:13-114](), [.github/workflows/pr.yml:18-121]()

---

## Development Workflows

### Local Rust & Python Development
Developers typically use a combination of `maturin` for Rust bindings and `pytest` for testing. The `maturin-action` is used in CI to build wheels for multiple Python versions [.github/workflows/_python-tests.yml:46-55]().

### Distributed System Development with Tilt
For testing distributed features (multi-tenancy, compaction, etc.), developers use **Tilt**. The Tilt configuration starts a local Kubernetes cluster (minikube) and deploys the full stack, including:
- **SysDB**: gRPC metadata store on port 50051 [.github/actions/tilt/action.yaml:34]().
- **Log Service**: Distributed WAL on port 50054 [.github/actions/tilt/action.yaml:35]().
- **Query Service**: Vector search workers on port 50053 [.github/actions/tilt/action.yaml:36]().

For details, see [Testing Infrastructure](#9.1).

---

## Build and Release

ChromaDB is distributed as a Python package, a JavaScript client, and Docker images.

### Build System
- **Python**: Uses `maturin` to bridge Rust core and Python API [pyproject.toml:40-60]().
- **Docker**: Builds specialized images for each microservice (log-service, query-service, compactor) [.github/actions/tilt-setup-prebuild/docker-bake.hcl:1-76]().

### Release Workflow
Releases are triggered by Git tags. The process includes publishing to PyPI, Test PyPI, and DockerHub [.github/workflows/release-chromadb.yml:81-114](). A specialized "thin client" is also built and published, which contains only the HTTP client logic without the heavy Rust dependencies [.github/workflows/release-chromadb.yml:115-152]().

For details, see [Build System and Dependencies](#9.2) and [Release Process](#9.3).

---

