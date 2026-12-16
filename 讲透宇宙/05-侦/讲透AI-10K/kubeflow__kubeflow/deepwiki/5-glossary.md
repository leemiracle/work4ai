<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/kubeflow · page 5 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [OWNERS](OWNERS)
- [README.md](README.md)

</details>



This glossary provides technical definitions for Kubeflow-specific terminology, governance roles, and subproject identifiers. It serves as a reference for onboarding engineers to understand the relationship between conceptual terms and their implementation across the federated repository structure.

### Project Taxonomy

The Kubeflow ecosystem is categorized into distinct layers of distribution and development.

| Term | Definition |
| :--- | :--- |
| **Kubeflow Subproject** | An independently developed component (e.g., Katib, Pipelines) with its own roadmap, maintainers, and repository [README.md:11-12](). |
| **Kubeflow Community Distribution** | The composable, modular collection of subprojects packaged together as a cohesive platform [README.md:12-13](). |
| **Kubeflow Ecosystem** | A broader set of Kubernetes-native projects that integrate with or extend Kubeflow functionality [README.md:13-15](). |
| **Kubeflow Packaged Distribution** | Specific downstream distributions of Kubeflow provided by vendors or cloud providers [README.md:20-21](). |

**Sources:**
- [README.md:11-21]()

---

### Subproject Identifiers

Each subproject is mapped to a specific GitHub repository. The `kubeflow/kubeflow` repository acts as a metadata gateway, routing issues and contributions to these specific entities.

#### Subproject Mapping Diagram
The following diagram maps the logical subproject names to their physical repository destinations as defined in the project's issue routing configuration.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["KubeflowTrainer"]
        B["KubeflowHub"]
        C["Katib"]
        D["KServe"]
        E["CentralDashboard"]
    end

    subgraph "Code Entity Space (Repositories)"
        A_Repo["kubeflow/trainer"]
        B_Repo["kubeflow/hub"]
        C_Repo["kubeflow/katib"]
        D_Repo["kserve/kserve"]
        E_Repo["kubeflow/dashboard"]
    end

    A --> A_Repo
    B --> B_Repo
    C --> C_Repo
    D --> D_Repo
    E --> E_Repo

    style A_Repo font-family:monospace
    style B_Repo font-family:monospace
    style C_Repo font-family:monospace
    style D_Repo font-family:monospace
    style E_Repo font-family:monospace
```

**Sources:**
- [.github/ISSUE_TEMPLATE/config.yml:15-58]()
- [README.md:28-29]()

---

### Governance and Roles

Kubeflow follows a distributed governance model where authority is delegated to specific committees and working groups.

*   **KSC (Kubeflow Steering Committee):** The top-level governing body providing project-wide guidance [README.md:38-38]().
*   **KDC (Kubeflow Distribution Committee):** Oversees the standards and releases of the Community Distribution [README.md:37-37]().
*   **KOC (Kubeflow Outreach Committee):** Manages community engagement and growth [README.md:36-36]().
*   **WG (Working Group):** The primary unit of development; each subproject typically falls under the jurisdiction of a specific WG [README.md:33-34]().
*   **Approver:** An individual with the authority to review and merge code changes. Root-level approvers are defined in the top-level `OWNERS` file as backups for sub-directory owners [OWNERS:1-9]().
*   **Emeritus Approver:** Former maintainers who have transitioned out of active approval duties [OWNERS:11-15]().

**Sources:**
- [README.md:33-38]()
- [OWNERS:1-15]()

---

### System Metadata and Configuration

Terms related to the internal organization of the `kubeflow/kubeflow` repository.

*   **Issue Routing:** The mechanism using `.github/ISSUE_TEMPLATE/config.yml` to prevent "blank issues" and redirect users to subproject-specific trackers [.github/ISSUE_TEMPLATE/config.yml:1-62]().
*   **Fine-grained OWNERS:** The practice of placing `OWNERS` files in specific sub-directories to delegate authority to component specialists rather than relying on global maintainers [OWNERS:1-2]().
*   **Model Registry (Legacy):** The previous name for what is now known as **Kubeflow Hub** [.github/ISSUE_TEMPLATE/config.yml:27-29]().

#### Repository Routing Logic
This diagram illustrates how the `config.yml` logic processes incoming requests to the meta-repository.

```mermaid
flowchart TD
    Start["User creates Issue"] --> CheckBlank{"Is Blank Issue?"}
    CheckBlank -- "Yes (blank_issues_enabled: false)" --> Block["Blocked by GitHub UI"]
    CheckBlank -- "No" --> Route{"Match 'contact_links'?"}
    
    Route -- "Trainer" --> Redirect["Redirect to kubeflow/trainer"]
    Route -- "Pipelines" --> Redirect2["Redirect to kubeflow/pipelines"]
    Route -- "Community" --> Redirect3["Redirect to kubeflow/community"]
    
    subgraph "config.yml Logic"
        CheckBlank
        Route
    end
```

**Sources:**
- [.github/ISSUE_TEMPLATE/config.yml:1-62]()
- [OWNERS:1-2]()
- [README.md:31-41]()