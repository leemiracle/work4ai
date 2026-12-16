<!-- source: DeepWiki mcp.deepwiki.com · repo vectordotdev/vector · page 7 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/install.sh](distribution/install.sh)
- [website/content/en/highlights/2021-11-12-event-throttle-transform.md](website/content/en/highlights/2021-11-12-event-throttle-transform.md)
- [website/content/en/highlights/2021-11-18-csv-enrichment.md](website/content/en/highlights/2021-11-18-csv-enrichment.md)
- [website/content/en/releases/0.21.1.md](website/content/en/releases/0.21.1.md)
- [website/content/en/releases/0.21.2.md](website/content/en/releases/0.21.2.md)
- [website/cue/reference/administration/interfaces/kubectl.cue](website/cue/reference/administration/interfaces/kubectl.cue)
- [website/cue/reference/releases.cue](website/cue/reference/releases.cue)
- [website/cue/reference/releases/0.18.0.cue](website/cue/reference/releases/0.18.0.cue)
- [website/cue/reference/releases/0.21.0.cue](website/cue/reference/releases/0.21.0.cue)
- [website/cue/reference/releases/0.21.1.cue](website/cue/reference/releases/0.21.1.cue)
- [website/cue/reference/releases/0.21.2.cue](website/cue/reference/releases/0.21.2.cue)
- [website/cue/reference/versions.cue](website/cue/reference/versions.cue)

</details>



## Purpose and Scope

This page provides a high-level map of Vector’s deployment options: archive-based binary installation, container images, and Kubernetes manifests. It links to child pages for implementation details. The installer defaults to a release version and downloads a platform-specific archive; Kubernetes installation instructions are represented in the website’s `kubectl` reference metadata. [distribution/install.sh:13-21](), [distribution/install.sh:128-175](), [website/cue/reference/administration/interfaces/kubectl.cue:19-44]()

Sources: [distribution/install.sh:13-21](), [distribution/install.sh:128-175](), [website/cue/reference/administration/interfaces/kubectl.cue:19-44]()

## Deployment Methods Overview

The deployment methods provide different ways to put Vector into an operating environment: install a binary from a release archive, run a container image, or apply Kubernetes resources. The installer handles archive selection and extraction, while the Kubernetes reference describes preparing a namespace and Kustomize configuration before applying resources. [distribution/install.sh:128-212](), [website/cue/reference/administration/interfaces/kubectl.cue:34-44](), [website/cue/reference/administration/interfaces/kubectl.cue:45-79]()

**Deployment methods mapped to code entities**

```mermaid
graph LR
    Install["Binary installation"] --> Script["distribution/install.sh"]
    Script --> Archive["Platform-specific release archive"]
    Containers["Container deployment"] --> Docker["Docker images"]
    Kubernetes["Kubernetes deployment"] --> Kubectl["kubectl commands"]
    Kubectl --> Kustomize["Kustomize configuration"]
    Kustomize --> Manifests["distribution/kubernetes/vector-agent"]
```

The installer maps detected platform identifiers to archive target names. Its visible mapping covers macOS ARM64 and Linux GNU, musl, and ARM variants; consult the binary-installation child page for the full installation workflow. [distribution/install.sh:142-175]()

Sources: [distribution/install.sh:142-175](), [website/cue/reference/administration/interfaces/kubectl.cue:19-44]()

## Binary Installation

`distribution/install.sh` is an archive-based installer. It selects a release version, maps the detected architecture to an archive target, downloads and extracts the archive, and supports a configurable installation prefix. [distribution/install.sh:13-21](), [distribution/install.sh:128-175](), [distribution/install.sh:184-212]()

For details, see [Binary Installation](#7.1).

Sources: [distribution/install.sh:13-21](), [distribution/install.sh:128-175](), [distribution/install.sh:184-212]()

## Container Images

Container images are another deployment route. Release notes document Vector Docker images and a fix related to the default `data_dir`; this parent page does not enumerate image variants or build procedures. [website/cue/reference/releases/0.21.2.cue:25-31]()

For details, see [Container Images](#7.2).

Sources: [website/cue/reference/releases/0.21.2.cue:25-31]()

## Kubernetes Deployment

The Kubernetes reference describes a `kubectl` workflow that prepares a namespace and Kustomize configuration, generates a ConfigMap, verifies the rendered configuration, and applies the resources. It defines an Agent role using a DaemonSet and a `kubernetes_logs` source. The reference’s Aggregator example is commented out, so consult the Kubernetes child page for the deployment roles and supported manifests in detail. [website/cue/reference/administration/interfaces/kubectl.cue:34-44](), [website/cue/reference/administration/interfaces/kubectl.cue:45-79](), [website/cue/reference/administration/interfaces/kubectl.cue:108-136](), [website/cue/reference/administration/interfaces/kubectl.cue:138-159]()

**Kubernetes workflow mapped to code entities**

```mermaid
flowchart LR
    PrepareNamespace["prepare_namespace"] --> PrepareKustomization["prepare_kustomization"]
    PrepareKustomization --> Configure["configure"]
    Configure --> Verify["verify_config"]
    Verify --> Install["kubectl apply -k ."]
    Install --> Agent["vector-agent"]
    Agent --> DaemonSet["daemonset"]
    Agent --> LogsSource["kubernetes_logs"]
```

For details, see [Kubernetes Deployment](#7.3).

Sources: [website/cue/reference/administration/interfaces/kubectl.cue:34-44](), [website/cue/reference/administration/interfaces/kubectl.cue:45-79](), [website/cue/reference/administration/interfaces/kubectl.cue:108-136]()

---

