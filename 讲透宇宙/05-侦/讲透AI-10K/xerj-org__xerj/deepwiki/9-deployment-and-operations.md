<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 9 Deployment and Operations · fetched 2026-11-19 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AI_CONTRIBUTIONS.md](.github/AI_CONTRIBUTIONS.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [deploy/helm/xerj/templates/NOTES.txt](deploy/helm/xerj/templates/NOTES.txt)
- [deploy/helm/xerj/templates/statefulset.yaml](deploy/helm/xerj/templates/statefulset.yaml)
- [deploy/helm/xerj/values.yaml](deploy/helm/xerj/values.yaml)
- [docs/CONTRIBUTION_REVIEW.md](docs/CONTRIBUTION_REVIEW.md)
- [engine/Dockerfile](engine/Dockerfile)
- [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs](engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs)
- [landing/docs/compression.html](landing/docs/compression.html)
- [landing/docs/config.html](landing/docs/config.html)
- [landing/docs/index.html](landing/docs/index.html)
- [landing/docs/operations.html](landing/docs/operations.html)
- [landing/docs/recipes/semantic-search-rag.html](landing/docs/recipes/semantic-search-rag.html)
- [landing/docs/storage.html](landing/docs/storage.html)
- [landing/docs/vectors.html](landing/docs/vectors.html)
- [user-feedback/16-agent-field-reports/README.md](user-feedback/16-agent-field-reports/README.md)

</details>



This page provides a high-level overview of the various deployment options for XERJ, including binary, Docker, and Helm-based deployments. It also touches upon critical operational concerns and production hardening strategies. Detailed instructions and configurations for each deployment scenario are covered in their respective child pages.

## Deployment Options

XERJ offers flexible deployment options to suit different environments and operational needs. Whether you prefer a standalone binary, containerized deployments with Docker, or orchestrated environments with Kubernetes and Helm, XERJ provides the necessary tools and configurations.

### Binary Deployment

For simple, direct deployments, XERJ can be run as a standalone binary. This method is straightforward for local development, testing, or environments where containerization is not preferred. The binary is built from the `xerj-server` crate [CONTRIBUTING.md:24-25]().

Sources:
- [CONTRIBUTING.md:24-25]()

### Docker Deployment

XERJ provides a multi-arch Docker container for easy deployment in containerized environments. The Dockerfile [engine/Dockerfile:1-39]() defines a build stage and a runtime stage, resulting in a minimal image. The container is configured to bind to `0.0.0.0` by default, with explicit environment variables `XERJ_BIND_ADDRESS` and `XERJ_ALLOW_INSECURE_NETWORK_BIND` to manage network exposure [engine/Dockerfile:28-31]().

Sources:
- [engine/Dockerfile:1-39]()
- [engine/Dockerfile:28-31]()

### Kubernetes and Helm Deployment

For orchestrated environments, XERJ offers a Helm chart [deploy/helm/xerj/values.yaml:1-116]() to simplify deployment and management on Kubernetes. This chart allows for configuration of replicas, resource requests and limits, persistence, service ports, and probes. It also includes options for TLS, autoscaling, and Prometheus ServiceMonitor integration. For details, see [Kubernetes and Helm Deployment](#9.1).

Sources:
- [deploy/helm/xerj/values.yaml:1-116]()

## Operational Concerns

Operating XERJ in production involves considerations around security, network exposure, and handling of failed indices.

### Security Posture

XERJ prioritizes security by default. It enables authentication (`auth.enabled = true`) and TLS (`tls.enabled = true`) by default in its secure quickstart configuration [landing/docs/operations.html:157-158](). On first run, an admin API key is auto-generated and stored securely [landing/docs/operations.html:160-161](). The system also explicitly warns about insecure configurations through a deployment posture banner [landing/docs/operations.html:163-164]().

#### Network Binding and Insecurity

By default, XERJ binds to `127.0.0.1` to prevent accidental cleartext exposure of API keys over the network [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs:1-6](). If a non-loopback address like `0.0.0.0` is used without TLS, XERJ will refuse to start unless `server.allow_insecure_network_bind = true` is explicitly set [landing/docs/operations.html:154-155](). The `--insecure` flag disables both TLS and authentication, and is intended only for development or throwaway clusters [deploy/helm/xerj/values.yaml:55-61]().

Sources:
- [deploy/helm/xerj/values.yaml:55-61]()
- [engine/crates/xerj-server/tests/cleartext_bind_fail_closed.rs:1-6]()
- [landing/docs/operations.html:154-155]()
- [landing/docs/operations.html:157-158]()
- [landing/docs/operations.html:160-161]()
- [landing/docs/operations.html:163-164]()

### Handling Failed Indices

XERJ is designed to handle index failures robustly. If an index's directory refuses to open at boot (e.g., due to a corrupt `snapshot.json`), it is recorded as a failed index. This failed index is visible via `list_failed_indices()` [landing/docs/storage.html:168-169]() and on the `/_cat/indices` endpoint [landing/docs/storage.html:170-171](), allowing operators to diagnose and act upon it. Reads and writes to a failed index will return an `IndexUnavailable` error (HTTP 503) instead of `IndexNotFound` [landing/docs/storage.html:172-173](). Importantly, a failed index can be deleted without requiring a server restart [landing/docs/storage.html:174-175]().

#### Failed Index Lifecycle
```mermaid
graph TD
    A[XERJ Boot] --> B{Index Directory Open?}
    B -- "Yes" --> C[Index Healthy]
    B -- "No (e.g., Corrupt snapshot.json)" --> D[Index Failed]
    D --> E["Visible via list_failed_indices()"]
    D --> F["Visible via /_cat/indices (red status)"]
    D --> G["Reads/Writes return IndexUnavailable (HTTP 503)"]
    G --> H["Cannot auto-create or explicitly create over failed index"]
    D --> I["Can be deleted via delete_index()"]
    I --> J[Index Directory Removed]
    I --> K[Health Recovers, Name Reusable]
```
Sources:
- [landing/docs/storage.html:168-169]()
- [landing/docs/storage.html:170-171]()
- [landing/docs/storage.html:172-173]()
- [landing/docs/storage.html:174-175]()

## Production Hardening

Production hardening involves ensuring the system is secure, resilient, and performant.

### Air-Gapped Deployment

For environments without internet access, XERJ supports air-gapped deployments. This involves staging necessary artifacts, such as neural embedder models, and configuring XERJ to use local resources. For details, see [Air-Gapped Deployment](#9.2).

### Cluster Transport and Raft

While XERJ v0.8 is primarily single-node, the `xerj-cluster` crate lays the groundwork for multi-node capabilities using embedded Raft consensus for cluster metadata. This design aims for high availability and data consistency in future versions. For details, see [Cluster Transport and Raft](#9.3).

### Ingest Transform Pipeline (xerj-wasm)

The `xerj-wasm` crate provides a pluggable ingest transform pipeline, allowing for flexible data manipulation before indexing. This pipeline supports various built-in transformations and can be extended with custom WASM modules, enabling powerful data processing capabilities for production workloads. For details, see [Ingest Transform Pipeline (xerj-wasm)](#9.4).

### Operational Audit Protocol

The project maintains a rigorous contribution review protocol [docs/CONTRIBUTION_REVIEW.md:1-179]() that includes an operational audit for changes affecting deployment, configuration, or runnable recipes. This ensures that every shell, TOML, systemd, configuration, and copy-paste command in a recipe is treated as a program and thoroughly tested for both success and negative control paths [docs/CONTRIBUTION_REVIEW.md:36-42](). This includes verifying artifact integrity, process lifecycle, and durable state management [docs/CONTRIBUTION_REVIEW.md:43-66]().

Sources:
- [docs/CONTRIBUTION_REVIEW.md:1-179]()
- [docs/CONTRIBUTION_REVIEW.md:36-42]()
- [docs/CONTRIBUTION_REVIEW.md:43-66]()

---

