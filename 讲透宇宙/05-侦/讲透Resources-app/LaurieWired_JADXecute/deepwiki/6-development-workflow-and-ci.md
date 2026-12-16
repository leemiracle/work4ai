<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/JADXecute · page 6 Development Workflow and CI · fetched 2026-11-16 -->

# Development Workflow and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/CODE_OF_CONDUCT.md](jadx-with-jadxecute/CODE_OF_CONDUCT.md)
- [jadx-with-jadxecute/CONTRIBUTING.md](jadx-with-jadxecute/CONTRIBUTING.md)
- [jadx-with-jadxecute/SECURITY.md](jadx-with-jadxecute/SECURITY.md)

</details>



The purpose of this page is to provide a high-level overview of the development workflow, contribution rules, code style enforcement, and automated continuous integration (CI) pipelines established for JADXecute. Maintaining code health and reliability across the JADX ecosystem relies on rigorous automated validation, standardized contribution guidelines, and structured testing frameworks.

For specific implementation details and configuration files, refer to the child pages linked throughout this document.

---

## 6.1. GitHub Actions and Other Pipelines

Automated pipelines enforce build stability, package releases, code quality, and security posture across multiple target platforms. Continuous integration workflows run on every pull request and push event to validate compilation integrity, run test suites, and generate distribution archives.

For details, see [GitHub Actions and Other Pipelines](#6.1).

Sources:
- `jadx-with-jadxecute/CONTRIBUTING.md:32-32`

---

## 6.2. Code Style, Templates and Contribution Rules

Maintaining uniform code formatting and contribution standards ensures that all modifications adhere to project expectations. Contributors must follow predefined guidelines regarding issue reporting, pull request workflows, and strict Java version limits [jadx-with-jadxecute/CONTRIBUTING.md:1-32](). Additionally, community interactions are governed by a standard code of conduct [jadx-with-jadxecute/CODE_OF_CONDUCT.md:1-76]() and security disclosure policies [jadx-with-jadxecute/SECURITY.md:1-7]().

For details, see [Code Style, Templates and Contribution Rules](#6.2).

### Diagram: Contribution and Governance Architecture

```mermaid
graph TD
  User["Contributor"] --> |"reports via"| Issue["OpenIssue"]
  User --> |"submits"| PR["PullRequest"]
  PR --> |"must follow"| Contrib["jadx-with-jadxecute/CONTRIBUTING.md"]
  PR --> |"must adhere to"| Conduct["jadx-with-jadxecute/CODE_OF_CONDUCT.md"]
  SecurityReport["SecurityVulnerability"] --> |"reported to"| Sec["jadx-with-jadxecute/SECURITY.md"]
```
Sources:
- `jadx-with-jadxecute/CONTRIBUTING.md:1-32`
- `jadx-with-jadxecute/CODE_OF_CONDUCT.md:1-77`
- `jadx-with-jadxecute/SECURITY.md:1-8`

---

## 6.3. Testing Strategy

The JADXecute test suite validates decompilation output, command-line argument parsing, AST transformations, and user script execution. Tests span across core modules and command-line entry points using integrated sample resources to verify correct behavior under various decompilation modes.

For details, see [Testing Strategy](#6.3).

### Diagram: Testing and Validation Pipeline

```mermaid
graph TD
  subgraph "Validation Mechanisms"
  BuildProcess["gradlewCleanBuildDist"] --> TestExec["TestExecution"]
  end
  subgraph "Repository Guidelines"
  ContribGuide["jadx-with-jadxecute/CONTRIBUTING.md"] --> |"requires build pass"| BuildProcess
  end
```
Sources:
- `jadx-with-jadxecute/CONTRIBUTING.md:32-32`

---

