<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · page 6 Development and Contribution · fetched 2026-11-16 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE/bug_report_new.yaml](.github/ISSUE_TEMPLATE/bug_report_new.yaml)
- [docs/BUILDING.md](docs/BUILDING.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)

</details>



This page guides contributors through the development workflow, build system, and CI/CD pipeline for the BepInEx project. It outlines how to set up a development environment, build the project, understand automated processes, and contribute effectively.

As a parent page, this section provides high-level architectural summaries and workflow overviews. For detailed instructions, refer to the child pages:
- [Building BepInEx](#6.1) — Detailed guide on the build system, `build.sh`/`build.ps1` scripts, and Cake Frosting tasks.
- [CI/CD Pipeline](#6.2) — Comprehensive documentation of GitHub Actions workflows, build configurations, and automated releases.
- [Project Structure](#6.3) — In-depth walkthrough of the solution structure, project organization, and shared configuration properties.

Sources: [docs/BUILDING.md:1-48](), [docs/CONTRIBUTING.md:1-129]()

---

## Development Environment Setup

To contribute code or documentation to BepInEx, set up your local workspace with the required dependencies and toolchains.

### Prerequisites

BepInEx uses a Cake-based build system that requires [.NET 6.0 SDK](https://dotnet.microsoft.com/download) or newer [docs/BUILDING.md:9](). Git is required for version control [docs/CONTRIBUTING.md:81-91]().

### Cloning and Branching

Clone the repository and configure your upstream remotes according to the standard contribution guidelines [docs/CONTRIBUTING.md:81-91]():

```bash
git clone https://github.com/BepInEx/BepInEx.git
cd BepInEx
git remote add upstream https://github.com/<upstream-owner>/BepInEx.git
```

Sources: [docs/CONTRIBUTING.md:81-91](), [docs/BUILDING.md:7-9]()

---

## 6.1 Building BepInEx

BepInEx utilizes an automated build project powered by Cake Frosting (`build/Build.csproj`) [docs/BUILDING.md:7](). Developers can trigger compilation and packaging via platform-specific shell scripts [docs/BUILDING.md:11-38]().

For detailed task definitions, script flags, and dependency caching mechanics, see [Building BepInEx](#6.1).

### Build System Architecture

```mermaid
graph TD
    Developer["Developer"] --> ScriptWin["build.cmd / build.ps1"]
    Developer --> ScriptLinux["build.sh"]
    ScriptWin --> BuildProject["build/Build.csproj"]
    ScriptLinux --> BuildProject
    BuildProject --> CakeFrosting["Cake.Frosting Engine"]
    CakeFrosting --> TargetCompile["Compile Target"]
    CakeFrosting --> TargetMakeDist["MakeDist Target"]
    CakeFrosting --> TargetPublish["Publish Target"]
    TargetCompile & TargetMakeDist & TargetPublish --> OutputDir["bin/dist Outputs"]
```
**Figure 6.1.1: Build System Workflow and Cake Frosting Integration**

Sources: [docs/BUILDING.md:6-48]()

---

## 6.2 CI/CD Pipeline

The BepInEx project uses GitHub Actions workflows located in `.github/workflows/` to automate pull request verification, continuous integration builds, and release packaging.

For a complete breakdown of workflow definitions, environment variables, and publishing steps, see [CI/CD Pipeline](#6.2).

### Pipeline Workflows

```mermaid
graph TD
    TriggerPush["Push to master or branch"] --> WorkflowMain["build.yml"]
    TriggerPR["Open/Update Pull Request"] --> WorkflowPR["build_pr.yml"]
    WorkflowPR --> WorkflowComment["comment_pr.yml"]
    WorkflowMain --> Artifacts["GitHub Artifacts & BleedingEdge"]
    WorkflowComment --> PRFeedback["PR Comment with Artifact Links"]
```
**Figure 6.2.1: CI/CD Workflow Execution Pipeline**

Sources: [.github/workflows/build.yml:1-79](), [.github/workflows/build_pr.yml:1-24](), [.github/workflows/comment_pr.yml:1-64]()

---

## 6.3 Project Structure

The BepInEx solution consists of multiple sub-projects organized for modular execution across platforms like Unity Mono, IL2CPP, and standard .NET runtimes. Global build parameters, language version constraints (`LangVersion`), and output directories are standardized via root properties [Directory.Build.props:1-26]().

For a complete breakdown of project directories, shared libraries, and inter-project references, see [Project Structure](#6.3).

Sources: [Directory.Build.props:1-26]()

---

## Contribution Workflow

All contributions are vetted through GitHub pull requests following a structured review lifecycle [docs/CONTRIBUTING.md:64-129](). Contributors must adhere to formatting and style rules defined in `.editorconfig` [.editorconfig:1-118]().

```mermaid
graph TD
    ForkRepo["Fork BepInEx Repository"] --> CloneLocal["Clone Local Repository"]
    CloneLocal --> TopicBranch["Create Topic Branch"]
    TopicBranch --> ModifyCode["Implement Changes"]
    ModifyCode --> CommitChanges["Commit Logical Chunks"]
    CommitChanges --> PushRemote["Push to Origin Fork"]
    PushRemote --> OpenPR["Open Pull Request to master"]
    OpenPR --> ReviewProcess{Code Review}
    ReviewProcess -- "Changes Requested" --> ModifyCode
    ReviewProcess -- "Approved" --> MergeMaster["Merge into master"]
```
**Figure 6.2.2: Standard Contribution and Pull Request Lifecycle**

Sources: [docs/CONTRIBUTING.md:78-129]()

---

