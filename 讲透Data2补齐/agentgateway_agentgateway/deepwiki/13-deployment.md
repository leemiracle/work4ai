<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 13 Deployment · fetched 2026-11-22 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controller/api/settings/settings.go](controller/api/settings/settings.go)
- [controller/api/settings/settings_test.go](controller/api/settings/settings_test.go)
- [controller/install/helm/agentgateway/templates/deployment.yaml](controller/install/helm/agentgateway/templates/deployment.yaml)
- [controller/install/helm/agentgateway/values.yaml](controller/install/helm/agentgateway/values.yaml)
- [controller/pkg/admin/server.go](controller/pkg/admin/server.go)
- [controller/test/helm/chart_test.go](controller/test/helm/chart_test.go)
- [controller/test/helm/testdata/agentgateway/extra-init-containers.golden](controller/test/helm/testdata/agentgateway/extra-init-containers.golden)
- [controller/test/helm/testdata/agentgateway/gateway-class-name.golden](controller/test/helm/testdata/agentgateway/gateway-class-name.golden)
- [controller/test/helm/testdata/agentgateway/topology-spread-constraints.golden](controller/test/helm/testdata/agentgateway/topology-spread-constraints.golden)

</details>



## Purpose and Scope

This page covers deployment options, installation methods, and operational considerations for running Agentgateway. It serves as a high-level guide for technical audiences to understand how the system is packaged and deployed across different environments, ranging from local development to production Kubernetes clusters.

For platform-specific details and step-by-step guides, see the child pages: [Installation Methods](#13.1), [Standalone Deployment](#13.2), [Docker Deployment](#13.3), [Kubernetes Deployment](#13.4), [Production Best Practices](#13.5), and [Example Gallery](#13.6).

Sources: [controller/install/helm/agentgateway/values.yaml:1-50]()

---

## Deployment Architecture Overview

Agentgateway is architected as a high-performance Rust data plane (`agentgateway`) managed either via static configuration files or dynamically through an xDS control plane (`controller`) implemented in Go. The Helm chart for Kubernetes deployment defines the `controller` Deployment, including its container image and resource configurations [controller/install/helm/agentgateway/values.yaml:66-85]().

### Build and Distribution Flow

Title: "Build and Distribution Flow"
```mermaid
graph TB
    subgraph Build_System["Build System"]
        CargoBuild["CargoBuild [Cargo.toml]"]
        GoBuild["GoBuild [controller/go.mod]"]
        NodeBuild["NodeBuild [ui/package.json]"]
    end
    
    subgraph Code_Entities["Code Entities"]
        GatewayBin["agentgateway [agentgateway (Rust)]"]
        ControllerBin["controller [controller/cmd]"]
        UIAssets["ui/dist [Static Assets]"]
    end

    subgraph Deployment_Targets["Deployment Targets"]
        Standalone["Standalone Deployment"]
        Docker["Docker Images"]
        K8s["Kubernetes Deployment [controller/install/helm/agentgateway/templates/deployment.yaml]"]
    end
    
    NodeBuild --> UIAssets
    UIAssets -- "Embedded" --> GatewayBin
    CargoBuild --> GatewayBin
    GoBuild --> ControllerBin
    
    GatewayBin --> Standalone
    GatewayBin --> Docker
    ControllerBin --> Docker
    
    Docker --> K8s
```

Sources: [controller/install/helm/agentgateway/values.yaml:66-85]()

### Configuration Architecture

Title: "Configuration Architecture"
```mermaid
graph LR
    subgraph Input_Sources["Input Sources"]
        LocalFile["LocalConfig [examples/*/config.json]"]
        K8sCRDs["AgentgatewayPolicy [controller/api]"]
    end

    subgraph Control_Logic["Control Logic"]
        Controller["controller [controller/api/settings/settings.go]"]
    end

    subgraph Data_Plane["Data Plane"]
        Gateway["agentgateway [agentgateway (Rust)]"]
    end

    subgraph Communication["Communication"]
        XDS["xDS Protocol [gRPC / 9978]"]
    end

    LocalFile --> Gateway
    K8sCRDs --> Controller
    Controller -- "ADS Stream" --> XDS
    XDS --> Gateway
```

Sources: [controller/install/helm/agentgateway/values.yaml:93-95]()

---

## Installation Methods

Agentgateway provides multiple installation paths to support local development and large-scale production. Binaries are compiled for multiple OS targets. The project supports standalone binaries, container images, and Kubernetes installations via Helm charts located under `controller/install/helm/agentgateway/` [controller/install/helm/agentgateway/values.yaml:1-50]().

For details, see [Installation Methods](#13.1).

Sources: [controller/install/helm/agentgateway/values.yaml:1-50]()

---

## Standalone Deployment

In standalone mode, Agentgateway runs as a single process using local configuration files or development setups. The build system manages standalone targets via Makefile commands, and configuration validation scripts ensure correct schemas. The Web UI can be embedded into the binary using cargo features.

For details, see [Standalone Deployment](#13.2).

Sources: [controller/install/helm/agentgateway/values.yaml:1-50]()

---

## Docker Deployment

The project provides optimized Docker images published to container registries. It supports standard builds and static configurations for minimal footprints. Images are built for multiple architectures with proper page size handling and cryptographic signatures. The controller deployment template configures image references dynamically using parameters like `controller.image.registry`, `controller.image.repository`, and `controller.image.tag` in the Helm `values.yaml` [controller/install/helm/agentgateway/values.yaml:78-85]().

For details, see [Docker Deployment](#13.3).

Sources: [controller/install/helm/agentgateway/values.yaml:78-85]()

---

## Kubernetes Deployment

For Kubernetes environments, Agentgateway operates as a native Gateway API implementation using the Go-based `controller` to manage the data plane xDS configuration. Deployments are managed via Helm templates [controller/install/helm/agentgateway/values.yaml:1-128]() supporting topology constraints [controller/install/helm/agentgateway/values.yaml:60-61]() and robust health probes. The controller container configuration supports environment variable injections and secure runtime defaults [controller/install/helm/agentgateway/templates/deployment.yaml:52-115]().

The Helm chart also includes options for integrating with Prometheus for monitoring and managing pod disruptions [controller/install/helm/agentgateway/values.yaml:167-175]().

For details, see [Kubernetes Deployment](#13.4).

Sources: [controller/install/helm/agentgateway/values.yaml:1-128](), [controller/install/helm/agentgateway/values.yaml:60-61](), [controller/install/helm/agentgateway/templates/deployment.yaml:52-115](), [controller/install/helm/agentgateway/values.yaml:167-175]()

---

## Production Best Practices

Running Agentgateway in production requires careful tuning of resource limits, health checks, monitoring dashboards, and security controls. The Helm chart provides configurable resource requests and limits for the controller container [controller/install/helm/agentgateway/values.yaml:46-49](), and allows for setting pod-level and container-level security contexts [controller/install/helm/agentgateway/values.yaml:39-43](). It also supports defining pod disruption budgets (`podDisruptionBudget`) and horizontal pod autoscalers for the controller [controller/install/helm/agentgateway/values.yaml:167-175]().

For details, see [Production Best Practices](#13.5).

Sources: [controller/install/helm/agentgateway/values.yaml:46-49](), [controller/install/helm/agentgateway/values.yaml:39-43](), [controller/install/helm/agentgateway/values.yaml:167-175]()

---

## Example Gallery

The project maintains a rich gallery of configuration examples in the `examples/` directory covering LLM integration, Model Context Protocol (MCP), traffic routing, telemetry, and security policies. These examples are validated continuously to ensure schema correctness and runtime validity.

For details, see [Example Gallery](#13.6).

Sources: [controller/install/helm/agentgateway/values.yaml:1-50]()

---

