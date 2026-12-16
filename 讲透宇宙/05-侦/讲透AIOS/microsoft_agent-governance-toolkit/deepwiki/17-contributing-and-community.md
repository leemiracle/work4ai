<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 17 Contributing and Community · fetched 2026-11-16 -->

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/contributor-check/action.yml](.github/actions/contributor-check/action.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/contributor-check.yml](.github/workflows/contributor-check.yml)
- [ANTITRUST.md](ANTITRUST.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [agent-governance-python/agt-policies/README.md](agent-governance-python/agt-policies/README.md)
- [docs/ADOPTERS.md](docs/ADOPTERS.md)
- [docs/COMMUNITY.md](docs/COMMUNITY.md)
- [docs/GOVERNANCE.md](docs/GOVERNANCE.md)
- [docs/MAINTAINERS.md](docs/MAINTAINERS.md)
- [docs/compliance/eu-ai-act-checklist.md](docs/compliance/eu-ai-act-checklist.md)
- [docs/proposals/LFAI-PROPOSAL.md](docs/proposals/LFAI-PROPOSAL.md)
- [docs/proposals/OWASP-ASI-PROPOSAL.md](docs/proposals/OWASP-ASI-PROPOSAL.md)
- [docs/reference/contributing.md](docs/reference/contributing.md)
- [docs/tutorials/45-shift-left-governance.md](docs/tutorials/45-shift-left-governance.md)
- [scripts/contributor_check_action.py](scripts/contributor_check_action.py)
- [scripts/tests/test_contributor_check_action.py](scripts/tests/test_contributor_check_action.py)

</details>



The Agent Governance Toolkit (AGT) is a multi-language monorepo designed for the runtime governance of AI agents. This page provides a high-level overview of the contribution landscape, including repository structure, legal requirements (CLA/DCO), AI-assisted contribution policies, the `AGENTS.md` routing system, and community governance models.

## Repository Structure and Routing

The toolkit is organized as a monorepo containing core Python packages, multiple language SDKs, and extensive integration examples. To ensure efficient reviews, contributors are encouraged to use the `AGENTS.md` routing system.

### Monorepo Layout
The repository uses a flat structure for major language implementations and specific directories for core modules.

| Change Area | Canonical Path |
|:---|:---|
| **Published Python Packages** | `agent-governance-python/` [CONTRIBUTING.md:133-133]() |
| **Core Python Kernel/OS** | `packages/agent-os` (`agent_os_kernel`) [.github/copilot-instructions.md:12-12]() |
| **AgentMesh (Identity/Trust)** | `packages/agent-mesh` (`agentmesh_platform`) [.github/copilot-instructions.md:13-13]() |
| **.NET SDK** | `agent-governance-dotnet/` [CONTRIBUTING.md:148-149]() |
| **Go SDK** | `agent-governance-golang/` [CONTRIBUTING.md:127-127]() |
| **Rust SDK** | `packages/agent-mesh/sdks/rust/` [.github/copilot-instructions.md:28-28]() |
| **TypeScript SDK** | `packages/agent-mesh/sdks/typescript/` [.github/copilot-instructions.md:27-27]() |
| **Documentation** | `docs/` [CONTRIBUTING.md:137-137]() |
| **Framework Integrations** | `examples/` or `agent-governance-python/agentmesh-integrations/` [CONTRIBUTING.md:154-155]() |

### The AGENTS.md Routing System
Each major subdirectory contains an `AGENTS.md` file. These files serve as local instruction sets that take precedence over the root instructions. They capture area-specific commands, boundaries, and review expectations [CONTRIBUTING.md:143-144]().

**Contributor Routing Logic**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
    A["I want to contribute a change"]
    end

    subgraph "Code_Entity_Space"
    B["Read root AGENTS.md"]
    C{"Language/Area?"}
    D["agent-governance-python/"]
    E["agent-governance-dotnet/"]
    F["agent-governance-golang/"]
    H["docs/"]
    I["examples/"]
    
    J["Read local AGENTS.md (if present)"]
    K["Submit PR"]
    end

    A --> B
    B --> C
    C -- "Python" --> D
    C -- ".NET" --> E
    C -- "Go" --> F
    C -- "Documentation" --> H
    C -- "Examples/Integrations" --> I
    D --> J
    E --> J
    F --> J
    H --> J
    I --> J
    J --> K
```
Sources: [CONTRIBUTING.md:122-150](), [.github/copilot-instructions.md:7-32]()

## Contribution Requirements

### CLA and DCO
1.  **Contributor License Agreement (CLA):** Most contributions require a signed CLA with Microsoft [CONTRIBUTING.md:3-5](). A bot automatically checks this on PR submission [CONTRIBUTING.md:7-9]().
2.  **Developer Certificate of Origin (DCO):** Every commit must include a `Signed-off-by` trailer (e.g., `git commit -s`) to certify the right to submit the code [CONTRIBUTING.md:11-15](). This is verified by CI checks in the pull request [CONTRIBUTING.md:24-24]().

### Attribution and Prior Art
AGT enforces a strict attribution policy. If a contribution implements functionality similar to an existing project, the contributor **must** credit that project in the PR description and code comments [CONTRIBUTING.md:160-164](). PRs found to contain uncredited derivatives will be closed [CONTRIBUTING.md:166-166]().

### AI-Assisted Contributions and Quality Gates
AI tools are welcomed but held to high standards.
- **Responsibility:** The contributor must review and stand behind every line submitted [docs/reference/contributing.md:112-112]().
- **Reputation Checks:** The `Contributor Reputation Check` workflow [.github/workflows/contributor-check.yml:1-8]() uses `contributor_check_action.py` to screen for account-shape anomalies, cross-repo patterns, and credential signals [.github/actions/contributor-check/action.yml:2-5]().
- **Consolidated Reporting:** If filing issues from automated scanners or LLM-assisted reviews, contributors must consolidate low-severity findings into a single tracking issue [CONTRIBUTING.md:99-104]().

For details on the development environment, PR pipeline (including `code-reviewer` and `security-scanner`), and setup for various languages, see [Contribution Workflow and Development Setup](#17.1).

## Community Governance

The project operates under a merit-based governance model, ensuring high-quality contributions through sustained activity and peer review.

### Roles and Advancement
The project defines clear paths for community members to advance in responsibility [GOVERNANCE.md:12-30]():
- **Contributor:** Anyone who submits PRs or participates in discussions [GOVERNANCE.md:14-17]().
- **Reviewer:** Contributors with 3+ merged PRs in a specific area and 1+ months of activity [GOVERNANCE.md:18-23]().
- **Maintainer:** Sustained contribution over 2+ months, 5+ merged PRs, and nomination by consensus [GOVERNANCE.md:24-28](). Maintainers are listed in `.github/CODEOWNERS` [.github/CODEOWNERS:10-11]().
- **Project Lead:** Sets overall technical direction and resolves disputes [GOVERNANCE.md:30-32]().

### Decision-Making and Escalation
Significant changes require maintainer consensus. Contributors must escalate to a maintainer before proceeding with [.github/copilot-instructions.md:104-112]():
- New packages or modules that change the repo structure.
- Cross-cutting changes spanning 3+ packages.
- Security model changes (identity, trust, policy engine).
- Breaking API changes to public interfaces.

**Governance and Community Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
    Role["Community Roles (Contributor, Maintainer)"]
    Prin["Governance Principles"]
    Dec["Decision-Making & Escalation"]
    end

    subgraph "Code_Entity_Space"
    CONTRIB["CONTRIBUTING.md"]
    GOVERNANCE["GOVERNANCE.md"]
    MAINTAINERS["MAINTAINERS.md"]
    CODEOWNERS[".github/CODEOWNERS"]
    CHARTER["CHARTER.md"]
    
    Role -- "Advancement Path in" --> GOVERNANCE
    Role -- "List of members in" --> MAINTAINERS
    Role -- "Permissions via" --> CODEOWNERS
    
    Prin -- "Openness/Neutrality in" --> GOVERNANCE
    Prin -- "Mission Statement" --> CHARTER
    
    Dec -- "Voting Thresholds" --> GOVERNANCE
    Dec -- "Escalation Rules" --> CONTRIB
end
```
Sources: [GOVERNANCE.md:1-114](), [CONTRIBUTING.md:1-30](), [.github/CODEOWNERS:1-11](), [MAINTAINERS.md:1-34]()

## Communication and Conduct
- **Code of Conduct:** The project follows the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/) [CONTRIBUTING.md:26-28]().
- **Security Reporting:** Vulnerabilities should be reported via `SECURITY.md`, not through public issues [GOVERNANCE.md:103-105]().
- **Adopters:** Organizations using AGT in production or evaluation (e.g., Microsoft, Dayos, Nobulex, Vortex MSP) are encouraged to add themselves to `docs/ADOPTERS.md` [docs/ADOPTERS.md:5-28]().
- **Compliance Alignment:** The toolkit maps to standards like [EU AI Act](docs/compliance/eu-ai-act-checklist.md) and OWASP Agentic Top 10 [docs/COMMUNITY.md:67-74]().

For details on the maintainer list, `CHARTER.md`, and the `RELEASE.md` process, see [Project Governance and Maintainers](#17.2).

Sources: [CONTRIBUTING.md:1-166](), [GOVERNANCE.md:1-114](), [.github/copilot-instructions.md:1-116](), [.github/workflows/contributor-check.yml:1-32](), [.github/actions/contributor-check/action.yml:1-37](), [docs/ADOPTERS.md:1-66](), [docs/COMMUNITY.md:1-90]()

---

