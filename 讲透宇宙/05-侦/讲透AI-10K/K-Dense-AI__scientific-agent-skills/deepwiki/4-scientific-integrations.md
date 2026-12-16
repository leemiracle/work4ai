<!-- source: DeepWiki mcp.deepwiki.com · repo K-Dense-AI/scientific-agent-skills · page 4 Scientific Integrations · fetched 2026-11-19 -->

# Scientific Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dnanexus-integration/SKILL.md](skills/dnanexus-integration/SKILL.md)
- [skills/dnanexus-integration/references/app-development.md](skills/dnanexus-integration/references/app-development.md)
- [skills/dnanexus-integration/references/authentication.md](skills/dnanexus-integration/references/authentication.md)
- [skills/dnanexus-integration/references/configuration.md](skills/dnanexus-integration/references/configuration.md)
- [skills/dnanexus-integration/references/data-operations.md](skills/dnanexus-integration/references/data-operations.md)
- [skills/dnanexus-integration/references/job-execution.md](skills/dnanexus-integration/references/job-execution.md)
- [skills/dnanexus-integration/references/operations-and-troubleshooting.md](skills/dnanexus-integration/references/operations-and-troubleshooting.md)
- [skills/dnanexus-integration/references/python-sdk.md](skills/dnanexus-integration/references/python-sdk.md)
- [skills/dnanexus-integration/references/sources.md](skills/dnanexus-integration/references/sources.md)
- [skills/dnanexus-integration/references/workflow-languages.md](skills/dnanexus-integration/references/workflow-languages.md)
- [skills/omero-integration/SKILL.md](skills/omero-integration/SKILL.md)
- [skills/omero-integration/references/advanced.md](skills/omero-integration/references/advanced.md)
- [skills/omero-integration/references/connection.md](skills/omero-integration/references/connection.md)
- [skills/omero-integration/references/data_access.md](skills/omero-integration/references/data_access.md)
- [skills/omero-integration/references/image_processing.md](skills/omero-integration/references/image_processing.md)
- [skills/omero-integration/references/metadata.md](skills/omero-integration/references/metadata.md)
- [skills/omero-integration/references/rois.md](skills/omero-integration/references/rois.md)
- [skills/omero-integration/references/scripts.md](skills/omero-integration/references/scripts.md)
- [skills/omero-integration/references/tables.md](skills/omero-integration/references/tables.md)
- [skills/omero-integration/scripts/export_image_metadata.py](skills/omero-integration/scripts/export_image_metadata.py)

</details>



The **Scientific Integrations** category encompasses specialized skills that bridge the gap between AI agents and physical laboratory hardware, enterprise R&D platforms, and high-performance cloud computing environments [README.md:53-54](). These integrations allow agents to move beyond data analysis into the realm of experimental execution, sample management, and infrastructure orchestration.

This page provides a high-level overview of how these platforms interact. For deep technical implementation details, please refer to the specific child pages.

## Integration Landscape

The integrations are categorized by their role in the scientific lifecycle, from initial protocol design to cloud-based data processing and final image management.

### Platform Categories

| Category | Platforms / Skills | Primary Use Case |
| :--- | :--- | :--- |
| **LIMS & ELN** | Benchling, LabArchives, Protocols.io | Managing registry entities, inventory, and experimental notes [skills/omero-integration/SKILL.md:3](). |
| **Cloud Genomics** | DNAnexus, LatchBio | Scalable bioinformatics pipelines and managed genomics data [skills/dnanexus-integration/SKILL.md:2-3](). |
| **Lab Automation** | Opentrons, Ginkgo Cloud Lab, Adaptyv Bio | Programmatic control of liquid handlers and autonomous lab execution [skills/dnanexus-integration/SKILL.md:118](). |
| **Compute & GPU** | Modal, optimize-for-gpu | Serverless GPU scaling and hardware-accelerated data science [README.md:5](). |
| **Microscopy** | OMERO | High-content screening and multi-dimensional image management [skills/omero-integration/SKILL.md:2-3](). |

**Sources:** [README.md:5, 53-54](), [skills/omero-integration/SKILL.md:2-3](), [skills/dnanexus-integration/SKILL.md:2-3]()

---

## 4.1 Laboratory & R&D Platform Integrations
These skills focus on the "Source of Truth" for laboratory data. They enable agents to query biological registries (DNA, proteins), track sample locations in freezers, and document findings in electronic lab notebooks.

*   **Benchling**: Programmatic access to DNA/Protein sequences, inventory tracking, and notebook entries via Python SDK.
*   **LabArchives**: REST API integration for notebook management and experimental documentation.
*   **Protocols.io**: Access to standardized experimental protocols and method sharing.
*   **OMERO**: Securely inspect and automate microscopy data workflows using `BlitzGateway` (`omero-py`) to manage images, annotations, and ROIs [skills/omero-integration/SKILL.md:84-85]().

For details, see [Laboratory & R&D Platform Integrations](#4.1).

**Sources:** [skills/omero-integration/SKILL.md:2-3, 84-85](), [skills/omero-integration/references/metadata.md:9-20]()

---

## 4.2 Cloud Genomics & Workflow Platforms
These integrations facilitate the transition from local scripts to massive-scale cloud processing.

*   **DNAnexus**: Build and operate genomics workloads using `dxpy`, `dxapp.json` configuration, and `dxCompiler` for WDL/CWL [skills/dnanexus-integration/SKILL.md:2-3, 22-23]().
*   **LatchBio**: Provides a serverless environment for Nextflow/Snakemake pipelines with automatic UI generation.
*   **Ginkgo Cloud Lab**: Submission of protocols for autonomous execution on reconfigurable automation carts.

For details, see [Cloud Genomics & Workflow Platforms](#4.2).

**Sources:** [skills/dnanexus-integration/SKILL.md:2-3, 15-23](), [skills/dnanexus-integration/references/configuration.md:15-27]()

---

## 4.3 Cloud Compute & GPU Acceleration
Scientific workloads often require hardware beyond the local desktop. These skills allow the agent to detect available local resources or burst to the cloud.

*   **Modal**: Enables serverless GPU functions (H100/A100) and scheduled jobs for heavy workloads [README.md:5]().
*   **Optimize-for-GPU**: Leverages the RAPIDS ecosystem (cuDF, cuML, cuGraph) to accelerate data processing.
*   **Resource Detection**: The `get-available-resources` skill helps the agent decide whether to run locally or scale out.

For details, see [Cloud Compute & GPU Acceleration](#4.3).

**Sources:** [README.md:5]()

---

## 4.4 Laboratory Automation
These skills allow the AI agent to "act" in the physical world by generating instructions for robotic systems.

*   **Opentrons**: Generation and debugging of Python Protocol API v2 for Flex and OT-2 liquid handlers.
*   **PyLabRobot**: A hardware-agnostic framework for controlling various liquid handling robots.
*   **Adaptyv Bio**: Integration with cloud-based protein optimization experiments via API.

For details, see [Laboratory Automation](#4.4).

**Sources:** [skills/dnanexus-integration/SKILL.md:118]()

---

## System Architecture Diagrams

### Microscopy Data Management Flow
This diagram illustrates how natural language microscopy requests map to `omero-py` gateway entities and OMERO.server objects.

**Microscopy Data Integration**
```mermaid
graph TD
    User["User Request: 'Find ROIs in Image 123'"] --> Agent["AI Agent"]
    Agent --> Gateway["omero.gateway.BlitzGateway"]
    Gateway --> RoiService["conn.getRoiService()"]
    RoiService --> ROI["omero.model.RoiI"]
    ROI --> Shape["omero.model.Shape (RectangleI, EllipseI, etc.)"]
    
    subgraph "Code Entity Space"
        Gateway
        RoiService
        [skills/omero-integration/references/rois.md:38-40]
    end
    
    subgraph "OMERO.server Space"
        ROI
        Shape
    end
```
**Sources:** [skills/omero-integration/references/rois.md:8-18, 38-40](), [skills/omero-integration/SKILL.md:84-85]()

### Cloud Genomics Workload Lifecycle
This diagram maps the relationship between the local agent environment and the DNAnexus cloud platform entities.

**DNAnexus Platform Orchestration**
```mermaid
graph LR
    subgraph "Local Environment"
        Agent["AI Agent"]
        DXPY["dxpy.find_data_objects()"]
        Manifest["dxapp.json"]
    end

    subgraph "DNAnexus Cloud Space"
        Agent -- "authenticates" --> DX_AUTH["DX_SECURITY_CONTEXT"]
        DXPY -- "queries" --> Project["project-xxxx"]
        Manifest -- "builds to" --> Applet["applet-xxxx"]
    end

    Project --- File["file-xxxx (BAM/VCF)"]
    Applet --- Job["job-xxxx (Execution)"]
```
**Sources:** [skills/dnanexus-integration/SKILL.md:15-23, 42, 150-160](), [skills/dnanexus-integration/references/configuration.md:15-27]()

---

