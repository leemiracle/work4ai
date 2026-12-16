<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/kubeflow · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)

</details>



Kubeflow is the foundation of tools for AI Platforms on Kubernetes [README.md:9-9](). It provides a comprehensive ecosystem of tools for each stage of the AI lifecycle—from experimentation and development to training, tuning, and serving. This repository serves primarily as a **gateway** to Kubeflow subprojects and shared project metadata; actual development occurs within individual subproject repositories [README.md:26-29]().

For detailed architectural information, see [Architecture](#1.1). For release information and roadmaps, see [Roadmap and Releases](#1.2). For contribution guidelines and governance, see [Development Practices](#1.3).

Sources: [README.md:9-29]()

## The Kubeflow Ecosystem

The platform is organized into four distinct categories to ensure a composable, modular, and scalable experience:

*   **Kubeflow Subprojects**: Independently developed tools that form the core functionality [README.md:11-20]().
*   **Kubeflow Community Distribution**: A modular and portable distribution of these subprojects tested to work together [README.md:12-13]().
*   **Kubeflow Ecosystem**: Kubernetes-native projects that integrate with and complement Kubeflow [README.md:13-15]().
*   **Kubeflow Packaged Distributions**: Downstream distributions provided by vendors or specific community packages [README.md:20-21]().

For a deep dive into the modular structure and the topology of subprojects, see [Architecture](#1.1).

Sources: [README.md:11-21]()

### Code Entity Map: Subproject Gateway Structure

```mermaid
graph TD
    subgraph "kubeflow/kubeflow"
        README["README.md"]
        ROADMAP["ROADMAP.md"]
        CONTRIB["CONTRIBUTING.md"]
    end

    subgraph "Subprojects and Ecosystem"
        SUB["Subprojects"]
        ECO["Kubeflow Ecosystem"]
        DIST["Community Distribution"]
    end

    README -->|"links to"| SUB
    README -->|"links to"| ECO
    ROADMAP -->|"tracks via"| SUB
    CONTRIB -->|"guides to"| DIST
```

Sources: [README.md:26-29](), [ROADMAP.md:3-7](), [CONTRIBUTING.md:1-6]()

## Governance and Community

Kubeflow is a community-led project maintained by **Working Groups** under the guidance of the Kubeflow Outreach Committee, Kubeflow Distribution Committee, and Kubeflow Steering Committee [README.md:31-38]().

For details on the ownership model and how to contribute, see [Development Practices](#1.3).

Sources: [README.md:31-41]()

## Roadmap and Release Strategy

Kubeflow follows a federated tracking model. Because each subproject is independent, detailed component-level roadmap items are tracked in the relevant subproject repositories, release issues, milestones, and release notes, as referenced in `ROADMAP.md` [ROADMAP.md:1-7]().

For the current release status and subproject roadmap links, see [Roadmap and Releases](#1.2).

Sources: [ROADMAP.md:1-7]()

## Gateway Configuration and Contribution Entry

As a metadata gateway, this repository uses core documentation files like `README.md`, `ROADMAP.md`, and `CONTRIBUTING.md` to direct contributors and users to the correct subproject repositories and community resources [README.md:26-29](), [CONTRIBUTING.md:1-6]().

### Code Entity Map: Repository Gateway and Guides

```mermaid
graph LR
    subgraph "kubeflow/kubeflow Repository"
        RM["README.md"]
        RD["ROADMAP.md"]
        CO["CONTRIBUTING.md"]
    end

    subgraph "External Resources"
        OFFICIAL["official documentation"]
        COMMUNITY["community guide"]
        TABLES["subproject tables"]
    end

    RM -->|"references"| OFFICIAL
    RD -->|"links via"| TABLES
    CO -->|"directs to"| COMMUNITY
```

Sources: [README.md:23-24](), [ROADMAP.md:7-7](), [CONTRIBUTING.md:6-6]()

---

