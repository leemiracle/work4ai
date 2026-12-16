<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/kubeflow · page 3 Community and Governance · fetched 2026-11-19 -->

# Community and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OWNERS](OWNERS)
- [README.md](README.md)

</details>



The Kubeflow project is a community-led initiative designed to provide a modular and scalable foundation for AI platforms on Kubernetes [README.md:9-13](). Because Kubeflow is composed of multiple independent subprojects, its governance and community structures are designed to facilitate federated development while maintaining a cohesive platform identity.

This page provides a high-level overview of the organizational bodies that oversee the project and the mechanisms used to manage contributions across the ecosystem. For detailed information, see the child pages:
- [Governance Structure](#3.1)
- [Contributing to Kubeflow](#3.2)

## Governance Structure

Kubeflow operates under a multi-tier governance model that separates high-level strategy, ecosystem standards, and day-to-day technical execution. The primary units of development are the Working Groups, which focus on specific functional areas of the platform [README.md:33-34]().

Strategic oversight is provided by three main committees:
*   **Kubeflow Steering Committee:** The top-level governing body responsible for the overall project health and direction [README.md:38-38]().
*   **Kubeflow Distribution Committee:** Oversees the standards and requirements for the Kubeflow Community Distribution to ensure interoperability [README.md:37-37]().
*   **Kubeflow Outreach Committee:** Focuses on community growth, marketing, and user engagement [README.md:36-36]().

Technical authority is codified in `OWNERS` files located throughout the repositories. These files define the individuals authorized to approve changes, with the root `OWNERS` file (`[OWNERS:1-15]()`) serving as a backup for fine-grained files found in specific subdirectories [OWNERS:1-3]().

For details on the roles and responsibilities of these bodies, see [Governance Structure](#3.1).

### Governance Hierarchy and Code Authority

The following diagram illustrates how the natural language governance bodies map to the code-level authority defined in the repository.

**Governance to Code Mapping**
```mermaid
graph TD
    subgraph "Governance Space (Natural Language)"
        KSC["Kubeflow Steering Committee"]
        KDC["Kubeflow Distribution Committee"]
        KOC["Kubeflow Outreach Committee"]
        WG["Working Groups"]
    end

    subgraph "Code Entity Space (kubeflow/kubeflow)"
        ROOT_OWNERS["/OWNERS Root Approvers"]
        SUB_OWNERS[".github/OWNERS"]
    end

    KSC -.->|"Backup Authority"| ROOT_OWNERS
    WG -.->|"Technical Implementation"| SUB_OWNERS
    KDC -.->|"Distribution Standards"| ROOT_OWNERS
    
    ROOT_OWNERS --- ApproverNodes["andreyvelich, chasecadet, etc."]
```
**Sources:** [README.md:33-38](), [OWNERS:1-15]()

## Contributing to Kubeflow

Contributions to Kubeflow are welcomed across all subprojects, ranging from documentation updates to core feature development [README.md:40-41](). Because the project is federated, development primarily happens in individual subproject repositories rather than this meta-repository [README.md:28-29]().

Key elements of the contribution workflow include:
*   **Entry Point:** Official documentation and repository guides direct new contributors on how to engage with the community [README.md:40-41]().
*   **Issue Routing:** The project uses structured issue templates and community channels to direct bug reports and feature requests to the appropriate subproject repository.
*   **Review Process:** Changes are gated by the `OWNERS` file hierarchy, ensuring that domain experts review code within their specific areas of responsibility [OWNERS:1-3]().

For details on the pull request workflow, contribution guidelines, and issue filing, see [Contributing to Kubeflow](#3.2).

### Contributor Workflow and Routing

The following diagram shows how a contributor interacts with the project's metadata and routing systems to engage with the correct subproject.

**Contribution Routing Workflow**
```mermaid
graph LR
    subgraph "Contributor Entry"
        START["New Contributor"] --> GUIDE["README Community Docs"]
        START --> ISSUES["Issue Templates"]
    end

    subgraph "Subproject Repositories"
        TRAINER["kubeflow/trainer"]
        PIPELINES["kubeflow/pipelines"]
        KATIB["kubeflow/katib"]
    end

    subgraph "Review Gates"
        OWNERS_FILE["OWNERS approvers"]
    end

    ISSUES -.->|"Route to Subproject"| TRAINER
    ISSUES -.->|"Route to Subproject"| PIPELINES
    GUIDE -.->|"External Docs"| WEB["kubeflow.org docs"]
    
    TRAINER --- OWNERS_FILE
    PIPELINES --- OWNERS_FILE
    KATIB --- OWNERS_FILE
```
**Sources:** [README.md:28-41](), [OWNERS:1-9]()

***

**Sources:**
* [README.md:9-41]()
* [OWNERS:1-15]()

---

