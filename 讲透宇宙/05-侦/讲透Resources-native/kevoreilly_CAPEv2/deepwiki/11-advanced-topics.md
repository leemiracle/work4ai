<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 11 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILLS.md](SKILLS.md)
- [docs/book/src/_images/screenshots/debugger2disassembler.png](docs/book/src/_images/screenshots/debugger2disassembler.png)
- [docs/book/src/usage/cluster_administration.rst](docs/book/src/usage/cluster_administration.rst)
- [docs/book/src/usage/index.rst](docs/book/src/usage/index.rst)
- [docs/book/src/usage/internals.rst](docs/book/src/usage/internals.rst)
- [docs/book/src/usage/monitor.rst](docs/book/src/usage/monitor.rst)
- [docs/book/src/usage/performance.rst](docs/book/src/usage/performance.rst)
- [modules/processing/script_log_processing.py](modules/processing/script_log_processing.py)
- [tests/test_agent_worktree.py](tests/test_agent_worktree.py)
- [utils/agent_worktree.py](utils/agent_worktree.py)

</details>



## Purpose and Scope

This section covers advanced operational topics for production CAPEv2 deployments: security hardening, monitoring infrastructure, cloud/specialized machinery implementations, guest-side agent details, multi-tenancy enforcement, interactive analysis via Guacamole, and advanced network routing. As a parent page, it provides a high-level architectural overview and links to dedicated child pages for deep technical details.

Advanced topics assume familiarity with host installation [lib/cuckoo/core/startup.py:92-136](), core task orchestration [lib/cuckoo/core/analysis_manager.py:101-118](), and system daemon configuration [cuckoo.py:98-112]().

Sources: [lib/cuckoo/core/startup.py:92-136](), [lib/cuckoo/core/analysis_manager.py:101-118](), [cuckoo.py:98-112]()

## Production Deployment Architecture

Production CAPEv2 deployments integrate security gateways, cloud machinery modules, resource-bounded workers, and privileged network routing daemons. The architecture isolates user-facing components from internal sandbox execution nodes.

### Production Deployment Topology
```mermaid
graph TB
    subgraph "Web_Tier_Nginx_WAF"
        Nginx["Nginx"]
        ModSecurity["ModSecurity"]
        CrowdSecurity["CrowdSecurity"]
    end

    subgraph "Application_Tier_Master"
        WebUI_Django["web/manage.py"]
        Scheduler["lib/cuckoo/core/scheduler.py"]
        MachineryManager["lib/cuckoo/core/machinery_manager.py"]
    end

    subgraph "Application_Tier_Specialized_Workers"
        Azure_Machinery_az_py["modules/machinery/az.py"]
        AWS_Machinery_aws_py["modules/machinery/aws.py"]
        RooterDaemon["utils/rooter.py"]
    end

    subgraph "Monitoring_and_Storage"
        Prometheus["Prometheus"]
        ScalingBoundedSemaphore["lib/cuckoo/core/machinery_manager.py::ScalingBoundedSemaphore"]
    end

    Nginx --> ModSecurity
    ModSecurity --> CrowdSecurity
    Nginx --> WebUI_Django
    WebUI_Django --> Scheduler
    Scheduler --> MachineryManager
    MachineryManager --> Azure_Machinery_az_py
    MachineryManager --> AWS_Machinery_aws_py
    MachineryManager --> ScalingBoundedSemaphore
    RooterDaemon --> MachineryManager

    classDef entity font-family:monospace
    class Nginx,ModSecurity,CrowdSecurity,WebUI_Django,Scheduler,MachineryManager,Azure_Machinery_az_py,AWS_Machinery_aws_py,RooterDaemon,Prometheus,ScalingBoundedSemaphore entity
```

Sources: [lib/cuckoo/core/machinery_manager.py:1-42](), [modules/machinery/az.py:1-124](), [modules/machinery/aws.py:1-136](), [utils/rooter.py:1-50]()

## Security Hardening

Production deployments implement comprehensive security layers to defend the host environment and web interface against compromise. This includes Nginx `ModSecurity` integration [installer/cape2.sh:50](), `CrowdSec` behavioral threat intelligence [installer/cape2.sh:45](), strict firewall rule enforcement, and execution safelists.

For details, see [Security Hardening](#11.1).

Sources: [installer/cape2.sh:45](), [installer/cape2.sh:50]()

## Monitoring and Performance

Advanced operations leverage Prometheus and Grafana for metrics collection, LibreNMS via SNMP for infrastructure health, and `node_exporter` for host telemetry [installer/cape2.sh:41](). Processing performance is optimized using engine tuning parameters like `Pebble` for concurrency [pyproject.toml:15](), alongside memory resource restrictions. The `ram_boost` option in `conf/processing.conf` can keep the entire API list in RAM for faster processing, requiring significant memory resources [docs/book/src/usage/performance.rst:31-35]().

For details, see [Monitoring and Performance](#11.2).

Sources: [installer/cape2.sh:41](), [pyproject.toml:15](), [docs/book/src/usage/performance.rst:31-35]()

## Cloud and Specialized Machinery

CAPEv2 supports dynamic scaling and specialized virtualization backends, including Azure VM Scale Sets (`az.py`), AWS EC2, GCP (with GCS reporting and Pub/Sub), KVMRemote, Hyper-V, Proxmox, and physical bare-metal machinery integration. Optional dependencies for cloud providers are defined in `pyproject.toml` under `[project.optional-dependencies]` [pyproject.toml:96-107](). The `utils/fstab.py` utility is also available for distributed CAPE with NFS mode, particularly useful for cloud setups like Google Cloud Platform for auto-scaling [docs/book/src/usage/internals.rst:15-16]().

For details, see [Cloud and Specialized Machinery](#11.3).

Sources: [pyproject.toml:96-107](), [docs/book/src/usage/internals.rst:15-16]()

## Guest Agent — Python and Go Implementations

The guest environment relies on agents to execute samples and communicate with the host via HTTP API endpoints. CAPEv2 provides both the traditional Python implementation (`agent/agent.py`) and a zero-dependency Go port (`agent/go/`) designed for lightweight guest environments, supporting self-updates, artifact staging, and administrative tooling. The debugger, a powerful feature of the sandbox, is configured at submission and allows for dynamic breakpoint setting, instruction tracing, and actions like control flow manipulation or memory dumping [docs/book/src/usage/monitor.rst:1-99]().

For details, see [Guest Agent — Python and Go Implementations](#11.4).

Sources: [SKILLS.md:28](), [docs/book/src/usage/monitor.rst:1-99]()

## Multi-Tenancy and Authentication

Multi-tenancy enforcement provides strict logical isolation between organizational units through visibility levels (public, tenant, private), OIDC/allauth integration [pyproject.toml:67](), API key permissions, and advisory-lock visibility reconciliation in the hybrid database layer.

For details, see [Multi-Tenancy and Authentication](#11.5).

Sources: [pyproject.toml:67]()

## Interactive Desktop (Guacamole)

Interactive analysis sessions are powered by Apache Guacamole integration. This system handles view routing (`web/guac/`), WebSocket connection consumers, session token minting, Nginx reverse-proxy configuration, and Guacamole recording playback. The `pyguacamole` library is used for this integration [pyproject.toml:85]().

For details, see [Interactive Desktop (Guacamole)](#11.6).

Sources: [pyproject.toml:85]()

## Network Routing and the Rooter

Network traffic isolation and advanced routing are managed by the privileged rooter daemon (`utils/rooter.py`, `lib/cuckoo/core/rooter.py`). The rooter configures `iptables`, Linux routing tables, next-hop gateway pools, fail-closed policies, and traffic interception via `mitmdump` auxiliary modules.

### Network Routing and Rooter Control Flow
```mermaid
graph TB
    subgraph "Core_Orchestration"
        Scheduler["lib/cuckoo/core/scheduler.py"]
        AnalysisManager["lib/cuckoo/core/analysis_manager.py"]
    end

    subgraph "Routing_Configuration_and_Daemons"
        routing_conf["conf/default/routing.conf.default"]
        rooter_py["lib/cuckoo/core/rooter.py"]
        utils_rooter["utils/rooter.py"]
    end

    subgraph "Interception_and_Egress"
        MitmdumpAux["modules/auxiliary/Mitmdump.py"]
        IptablesEngine["iptables / iproute2"]
    end

    Scheduler --> AnalysisManager
    AnalysisManager --> rooter_py
    routing_conf --> rooter_py
    rooter_py --> utils_rooter
    utils_rooter --> IptablesEngine
    AnalysisManager --> MitmdumpAux
    MitmdumpAux --> utils_rooter

    classDef entity font-family:monospace
    class Scheduler,AnalysisManager,routing_conf,rooter_py,utils_rooter,MitmdumpAux,IptablesEngine entity
```

For details, see [Network Routing and the Rooter](#11.7).

Sources: [docs/book/src/usage/rooter.rst:1-2](), [SKILLS.md:46]()

## Summary

Advanced CAPEv2 operations unite host-level security hardening, cloud elasticity, guest agent versatility, and privilege-separated networking. By delegating specific operational domains to child pages, administrators can tailor security, performance, and routing to production environments.

Sources: [SKILLS.md:1-316]()

---

