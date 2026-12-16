<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · page 5 Fleet Operations & Deployment · fetched 2026-11-16 -->

# Fleet Operations & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [bench/fleet/README.md](bench/fleet/README.md)
- [bench/fleet/loadtest.py](bench/fleet/loadtest.py)
- [docs/RUNBOOK.md](docs/RUNBOOK.md)
- [packaging/install.sh](packaging/install.sh)
- [scripts/fleet.sh](scripts/fleet.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of provisioning, packaging, and operating a multi-node fleet of `sandstormd` nodes managed by a central master control plane. Sandstorm fleet operations leverage automated bootstrap scripts, secure token exchange, systemd unit hardening, and observability metrics to scale sandbox microVMs and sandboxes across physical hosts.

For deep technical details, see the child pages:
- [Node Bootstrap & Installation](#5.1)
- [Packaging & Releases](#5.2)
- [Hub Snapshot Registry](#5.3)
- [Operations Runbook & Observability](#5.4)

---

## 5.1 Node Bootstrap & Installation

Provisioning new worker nodes into a sandstorm fleet relies on a trust-on-first-use (TOFU) CA fingerprinting pipeline implemented in `packaging/install.sh`. Registration tokens carry a SHA-256 fingerprint prefix (`<fingerprint>.<secret>`) allowing nodes to securely fetch, verify, and install the master's static binary [packaging/install.sh:1-35]().

The installation script writes a robust `systemd` service unit (`sandstorm-node.service`) configured with necessary Linux capabilities (`CAP_SYS_ADMIN`, `CAP_NET_ADMIN`, `CAP_SETFCAP`, etc.) and process sandboxing (`ProtectSystem=strict`, `NoNewPrivileges=true`) to manage network namespaces and `runsc` runtimes [packaging/install.sh:110-157](). Fleet-wide orchestration is managed via `scripts/fleet.sh`, which provides verbs (`up`, `add`, `seed`, `verify`, `down`) to stand up or tear down multi-node topologies safely [scripts/fleet.sh:1-43]().

For details, see [Node Bootstrap & Installation](#5.1).

```mermaid
graph TD
    subgraph "Natural Language Space: Fleet Provisioning"
        MasterServer["Master Control Plane"] -->|"GET /install.sh + token"| NodeMachine["Target Worker Node"]
        NodeMachine -->|"Verify CA fingerprint via openssl"| CAValidate["CA Validation"]
        CAValidate -->|"Fetch binary & write unit"| SystemdService["sandstorm-node.service"]
    end

    subgraph "Code Entity Space: Provisioning Modules"
        MasterServer -.->|"serves"| InstallScript["packaging/install.sh"]
        NodeMachine -.->|"runs"| SandstormNodeBin["sandstormd serve --node"]
        SystemdService -.->|"ExecStart"| SandstormNodeBin
    end

    classDef default fill:#ffffff,stroke:#52606d,color:#1f2933;
```

**Sources:** `packaging/install.sh`, `scripts/fleet.sh`

---

## 5.2 Packaging & Releases

Distributing `sandstorm` across diverse environments requires multiple packaging targets, including Arch Linux PKGBUILDs, container definitions (`Dockerfile`), and Kubernetes manifests. Release pipelines automate cross-compilation and publishing workflows for Rust crates, Python SDKs (PyPI), and TypeScript SDKs (npm).

For details, see [Packaging & Releases](#5.2).

**Sources:** `DESIGN.md`

---

## 5.3 Hub Snapshot Registry

The Hub Snapshot Registry coordinates base images and snapshot bundles across the fleet. It relies on a structured `registry.json` schema, v1/v2 pack layouts, and sidecar rootfs definitions to enable rapid pull and pack flows while ensuring extraction security.

For details, see [Hub Snapshot Registry](#5.3).

**Sources:** `DESIGN.md`

---

## 5.4 Operations Runbook & Observability

Day-to-day operations and production hardening are guided by the operator runbook (`docs/RUNBOOK.md`). The control plane exposes Prometheus metrics on its telemetry port (`/metrics`), capturing key operational signals such as active sandboxes, store lock contention (`sandstorm_store_lock_wait_seconds`), HTTP latencies, and node memory pressure indicators [docs/RUNBOOK.md:1-89]().

Fleet capacity and scheduling efficiency can be evaluated under load using `bench/fleet/loadtest.py`, which simulates concurrent sandbox creation storms across registered nodes, monitors tier transitions, and cross-references client latency percentiles against server-side telemetry [bench/fleet/loadtest.py:1-42](), [bench/fleet/README.md:1-35]().

For details, see [Operations Runbook & Observability](#5.4).

```mermaid
graph TD
    subgraph "Natural Language Space: Telemetry & Load Testing"
        LoadTester["Load Test Harness (loadtest.py)"] -->|"Concurrent API Requests"| MasterAPI["Master Control Plane API"]
        MasterAPI -->|"Scrape /metrics"| Prometheus["Prometheus Monitoring"]
        MasterAPI -->|"Audit Events"| AuditLog["/var/log/sandstorm/audit.log"]
    end

    subgraph "Code Entity Space: Observability Modules"
        LoadTester -.->|"drives"| LoadTestScript["bench/fleet/loadtest.py"]
        MasterAPI -.->|"exposes"| MetricsEndpoint["metrics.rs"]
        AuditLog -.->|"records"| AuditModule["audit.rs"]
    end

    classDef default fill:#ffffff,stroke:#52606d,color:#1f2933;
```

**Sources:** `docs/RUNBOOK.md`, `bench/fleet/loadtest.py`, `bench/fleet/README.md`

---

