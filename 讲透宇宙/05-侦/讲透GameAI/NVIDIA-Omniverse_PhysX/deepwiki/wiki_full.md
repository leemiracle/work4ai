# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- blast/README.md

</details>



## Purpose and Scope

This wiki documents the **NVIDIA PhysX repository**, a monorepo hosted at https://github.com/NVIDIA-Omniverse/PhysX that contains multiple physics simulation SDKs and Omniverse extensions. The repository serves as a centralized hub for NVIDIA's core physics technologies.

While the repository contains several major projects, this wiki focuses primarily on the **Blast SDK** architecture, APIs, authoring tools, and workflows.

### Included Projects
The repository is organized into several key sub-projects:
- **ovphysx**: A self-contained Python/C library for USD-based physics simulation, optimized for reinforcement learning and robotics [AGENTS.md:3-6]().
- **PhysX SDK**: The core C++ real-time physics engine [AGENTS.md:23]().
- **Blast SDK**: The destruction and fracture simulation library [AGENTS.md:24]().
- **Flow SDK**: Fluid and fire simulation technology [AGENTS.md:25]().
- **Omniverse Extensions**: Physics extensions specifically for Kit-based applications [AGENTS.md:26]().

For general repository information including contribution guidelines and licensing, see [Contributing to PhysX](#1.2) and [Licensing](#1.3). For Blast-specific build instructions, see [Building Blast SDK](#2.1).

**Sources**: [AGENTS.md:1-29](), [README.md:36-50]()

---

## Repository Organization

The NVIDIA PhysX repository is structured as a monorepo where each SDK resides in its own top-level directory. This allows the projects to share common infrastructure while maintaining independent build outputs.

### Directory Structure

```mermaid
graph TD
    Root["Repository Root (/)"]
    ovphysx["ovphysx/ (Python/C USD Physics)"]
    physx["physx/ (PhysX SDK)"]
    blast["blast/ (Blast SDK)"]
    flow["flow/ (Flow SDK)"]
    omni["omni/ (Omniverse Extensions)"]
    
    subgraph BlastProject["Blast SDK Internal Structure"]
        BlastSource["blast/source/"]
        BlastInclude["blast/include/"]
        BlastDocs["blast/docs/"]
        BlastBuild["blast/_build/ (Generated)"]
    end
    
    Root --> ovphysx
    Root --> physx
    Root --> blast
    Root --> flow
    Root --> omni
    
    blast --> BlastSource
    blast --> BlastInclude
    blast --> BlastDocs
    blast --> BlastBuild
```

**Sources**: [AGENTS.md:19-29](), [README.md:36-50](), [blast/README.md:8-14]()

---

## Blast SDK Components

The Blast SDK implements a tiered architecture consisting of a low-level core API, a high-level toolkit, and specialized extensions. This design separates the mathematical simulation of destruction from the higher-level object management and authoring tools.

### Component Architecture

```mermaid
graph TD
    subgraph "Core Simulation (Natural Language Space)"
        CoreAPI["Blast Core API"]
        AssetData["Asset Definition"]
        ActorSim["Actor Simulation"]
    end

    subgraph "Code Entity Space (blast/source/sdk/)"
        NvBlastAsset["NvBlastAsset (Struct)"]
        NvBlastFamily["NvBlastFamily (Struct)"]
        NvBlastActor["NvBlastActor (Struct)"]
    end

    subgraph "Extensions & Tools"
        ExtAuth["NvBlastExtAuthoring"]
        ExtSerial["NvBlastExtSerialization"]
        Fracture["FractureTool"]
    end

    CoreAPI --- NvBlastActor
    AssetData --- NvBlastAsset
    ActorSim --- NvBlastFamily
    
    NvBlastAsset --> ExtAuth
    NvBlastAsset --> ExtSerial
    ExtAuth --> Fracture
```

**Diagram 1: Mapping Blast Concepts to Code Entities**

### Core Components and Extensions
| Component | Purpose |
|-----------|---------|
| **Core SDK** | Handles the low-level graph and chunk-based destruction logic. |
| **NvBlastExtAuthoring** | Provides tools for fracturing meshes and generating bonds. |
| **NvBlastExtSerialization** | Manages the universal `.blast` file format. |

For details on the monorepo organization, see [Repository Structure](#1.1). For the full architecture, see [Blast SDK Architecture](#3).

**Sources**: [README.md:48](), [blast/README.md:1-3]()

---

## Build System and Outputs

The repository uses platform-specific scripts to trigger the build process for individual SDKs. For Blast, the build results are isolated into a `_build` directory within the project folder.

### Build Process and Artifacts

```mermaid
graph LR
    subgraph "Scripts (Code Entity Space)"
        WinBuild["build.bat"]
        LinBuild["build.sh"]
        LinSetup["setup.sh"]
    end

    subgraph "Output (File System)"
        WinOut["_build/windows-x86_64/"]
        LinOut["_build/linux-x86_64/"]
        SDKFolder["blast-sdk/"]
    end

    WinBuild --> WinOut
    LinSetup --> LinBuild
    LinBuild --> LinOut
    WinOut --> SDKFolder
    LinOut --> SDKFolder
```

**Diagram 2: Build Pipeline to Output Mapping**

| Platform | Build Command | Output Location |
|----------|---------------|-----------------|
| **Windows** | `build.bat` | `blast/_build\windows-x86_64\release\blast-sdk` |
| **Linux** | `./build.sh` | `blast/_build/linux-x86_64/release/blast-sdk` |

For detailed build instructions, see [Building Blast SDK](#2.1).

**Sources**: [blast/README.md:5-15]()

---

## Community and Support

NVIDIA provides several channels for developers to interact with the PhysX team and the broader community.

| Channel | Purpose |
|---------|---------|
| **GitHub Discussions** | Questions, comments, and general feedback [README.md:53](). |
| **GitHub Issues** | Strictly for bug reports or documentation issues [README.md:54](). |
| **Discord** | Real-time chat in the NVIDIA Omniverse #physics channel [README.md:55](). |

For guidance on how to contribute, see [Contributing to PhysX](#1.2).

**Sources**: [README.md:51-56]()

---

## Licensing

The repository is primarily licensed under the **BSD 3-Clause License**. Users are permitted to redistribute and use the code in source and binary forms, provided they adhere to the copyright notice and conditions specified in the license [README.md:8-30]().

For more details on third-party licenses and full terms, see [Licensing](#1.3).

**Sources**: [README.md:3-34]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- blast/PACKAGE-INFO.yaml

</details>



This document describes the top-level organization of the NVIDIA Omniverse PhysX repository, explaining the monorepo structure that houses the PhysX, Blast, and Flow SDKs, as well as the specialized `ovphysx` library.

## Repository Overview

The NVIDIA Omniverse PhysX repository is a monorepo containing several distinct simulation libraries. While they share a common root for version control, each SDK maintains its own internal directory structure, build scripts, and documentation.

```mermaid
graph TB
    subgraph "Repository Root [/]"
        ROOT_README["README.md<br/>Monorepo Overview"]
        AGENTS_MD["AGENTS.md<br/>Project Map"]
        
        subgraph "Core Physics [physx/]"
            PHYSX_DIR["physx/<br/>PhysX SDK"]
        end
        
        subgraph "Destruction [blast/]"
            BLAST_DIR["blast/<br/>Blast SDK"]
            BLAST_INFO["PACKAGE-INFO.yaml"]
        end
        
        subgraph "Fluids [flow/]"
            FLOW_DIR["flow/<br/>Flow SDK"]
        end

        subgraph "Python/USD [ovphysx/]"
            OV_DIR["ovphysx/<br/>USD Physics Bindings"]
        end
        
        subgraph "Omniverse [omni/]"
            OMNI_DIR["omni/<br/>Kit Extensions"]
        end
    end
    
    ROOT_README --> PHYSX_DIR
    ROOT_README --> BLAST_DIR
    ROOT_README --> FLOW_DIR
    ROOT_README --> OV_DIR
    AGENTS_MD --> OMNI_DIR
```

**Monorepo Organization Diagram**

Sources: [README.md:36-50](), [AGENTS.md:19-28](), [blast/PACKAGE-INFO.yaml:1-6]()

## Top-Level Directory Layout

The repository is partitioned by functional SDKs. Each directory is designed to be largely self-contained for its specific simulation domain.

| Directory | Description | Primary Use Case |
|-----------|-------------|------------------|
| `physx/` | PhysX SDK | High-performance C++ real-time physics engine. | [README.md:41-41](), [AGENTS.md:23-23]() |
| `blast/` | Blast SDK | Destruction and fracture simulation. | [README.md:48-48](), [AGENTS.md:24-24]() |
| `flow/` | Flow SDK | Fluid and fire simulation. | [README.md:49-49](), [AGENTS.md:25-25]() |
| `ovphysx/` | ovphysx | Python/C library for USD-based physics (Reinforcement Learning). | [README.md:40-40](), [AGENTS.md:3-6]() |
| `omni/` | omni | Extensions specifically for NVIDIA Omniverse Kit-based applications. | [README.md:42-42](), [AGENTS.md:26-26]() |

Sources: [README.md:38-50](), [AGENTS.md:19-28]()

## SDK Internal Structures

### Blast SDK (Destruction)
The Blast SDK is managed as a distinct package within the monorepo. It includes the core simulation logic, authoring extensions, and serialization tools.

```mermaid
graph LR
    subgraph "blast/ Directory Structure"
        B_ROOT["blast/"]
        B_INFO["PACKAGE-INFO.yaml<br/>Metadata"]
        B_INC["include/<br/>Public Headers"]
        B_SRC["source/<br/>Implementation"]
        
        subgraph "SDK Layers"
            B_CORE["core/<br/>NvBlast low-level API"]
            B_EXT["extensions/<br/>Authoring & Serialization"]
            B_TK["toolkit/<br/>BlastTk High-level API"]
        end
    end

    B_ROOT --> B_INFO
    B_ROOT --> B_INC
    B_ROOT --> B_SRC
    B_SRC --> B_CORE
    B_SRC --> B_EXT
    B_SRC --> B_TK
```

**Blast SDK Component Mapping**

Sources: [blast/PACKAGE-INFO.yaml:1-6](), [AGENTS.md:24-24]()

### ovphysx (USD & Python)
The `ovphysx` project provides the fastest path for running PhysX from Python, specifically targeting robotics and reinforcement learning via USD (Universal Scene Description).

*   **Source:** Located in `ovphysx/` [AGENTS.md:13-13]().
*   **Samples:** Python samples such as `hello_world.py` and `clone.py` are located in `ovphysx/tests/python_samples/` [AGENTS.md:14-14]().
*   **Interoperability:** Supports DLPack tensor interop for seamless data exchange with machine learning frameworks [README.md:40-40]().

Sources: [AGENTS.md:3-17](), [README.md:40-40]()

## Shared Infrastructure and Support

While the SDKs are distinct, they share common support channels and licensing frameworks.

*   **Licensing:** The repository operates under a unified copyright (2008-2025 NVIDIA Corporation) and generally follows a BSD 3-Clause license, though individual subfolders may contain specific license files [README.md:3-34]().
*   **Communication:** 
    *   **Discussions:** GitHub [Discussions](https://github.com/NVIDIA-Omniverse/PhysX/discussions/) for general questions [README.md:53-53]().
    *   **Issues:** GitHub [Issues](https://github.com/NVIDIA-Omniverse/PhysX/issues) strictly for bug reports or documentation errors [README.md:54-54]().
    *   **Discord:** Real-time support via the NVIDIA Omniverse #physics channel [README.md:55-55]().

Sources: [README.md:3-34](), [README.md:51-56]()

---

# Page: Contributing to PhysX

# Contributing to PhysX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/Bug_report.md
- .github/PULL_REQUEST_TEMPLATE.md
- CONTRIBUTING.md
- SECURITY.md

</details>



## Purpose and Scope

This document provides comprehensive guidelines for contributing to the NVIDIA PhysX repository. It covers the processes for reporting bugs, submitting pull requests, handling security vulnerabilities, and using communication channels effectively. All contributors must adhere to the Developer Certificate of Origin (DCO) requirements when submitting code changes.

For information about repository structure and organization, see [Repository Structure](#1.1). For licensing information, see [Licensing](#1.3). For setting up your development environment, see [Development Environment Setup](#2.2).

---

## Contribution Workflow Overview

```mermaid
graph TD
    Contributor["Contributor"]
    
    BugPath["Bug Report Path"]
    CodePath["Code Contribution Path"]
    DocPath["Documentation Issue Path"]
    SecurityPath["Security Vulnerability Path"]
    QuestionPath["Question Path"]
    
    BugIssue["GitHub Issue<br/>(.github/ISSUE_TEMPLATE/Bug_report.md)"]
    DocIssue["GitHub Issue<br/>(documentation)"]
    PR["Pull Request<br/>(.github/PULL_REQUEST_TEMPLATE.md)"]
    SecurityForm["NVIDIA Security Portal<br/>(submit-security-vulnerability.html)"]
    Discussion["GitHub Discussions"]
    Discord["Discord #physics Channel"]
    
    DCOCheck["DCO Sign-off Check<br/>(git commit -s)"]
    CosmeticCheck["Cosmetic Patch Check"]
    Review["Code Review"]
    
    Accepted["Contribution Accepted"]
    Rejected["Contribution Rejected"]
    
    Contributor --> BugPath
    Contributor --> CodePath
    Contributor --> DocPath
    Contributor --> SecurityPath
    Contributor --> QuestionPath
    
    BugPath --> BugIssue
    CodePath --> PR
    DocPath --> DocIssue
    SecurityPath --> SecurityForm
    QuestionPath --> Discussion
    QuestionPath --> Discord
    
    PR --> DCOCheck
    DCOCheck --> CosmeticCheck
    CosmeticCheck --> Review
    
    DCOCheck -->|"Missing DCO"| Rejected
    CosmeticCheck -->|"Cosmetic Only"| Rejected
    Review -->|"Approved"| Accepted
    Review -->|"Changes Requested"| PR
```

**Diagram: Contribution Workflow and Quality Gates**

The repository implements a multi-path contribution system with distinct processes for different contribution types. Each path enforces specific quality gates to ensure contributions meet project standards.

**Sources:** [CONTRIBUTING.md:1-80](), [.github/ISSUE_TEMPLATE/Bug_report.md:1-50](), [.github/PULL_REQUEST_TEMPLATE.md:1-6](), [SECURITY.md:1-25]()

---

## Bug Reporting

Bug reports must be submitted through GitHub Issues using the structured template. Before creating a new issue:

1. **Check for existing reports**: Search [GitHub Issues](https://github.com/NVIDIA-Omniverse/PhysX/issues) to avoid duplicates [CONTRIBUTING.md:5-6]().
2. **Use descriptive titles**: Include relevant keywords for searchability [CONTRIBUTING.md:7]().
3. **Provide clear descriptions**: Document the bug with sufficient detail [CONTRIBUTING.md:8]().

### Bug Report Template Structure

The `.github/ISSUE_TEMPLATE/Bug_report.md` template enforces the following structured format:

| Section | Description | Required Information |
|---------|-------------|---------------------|
| **Library and Version** | Identifies the affected component | Example: "PhysX v5.1.0" [.github/ISSUE_TEMPLATE/Bug_report.md:15-19]() |
| **Operating System** | Environment specification | Example: "Windows 10" [.github/ISSUE_TEMPLATE/Bug_report.md:21-25]() |
| **Steps to Trigger Behavior** | Reproducible sequence | Numbered list of actions [.github/ISSUE_TEMPLATE/Bug_report.md:27-31]() |
| **Code Snippet to Reproduce** | Minimal reproduction case | Code block with example [.github/ISSUE_TEMPLATE/Bug_report.md:33-37]() |
| **Expected Behavior** | Intended functionality | Clear statement of expectations [.github/ISSUE_TEMPLATE/Bug_report.md:39-43]() |
| **Actual Behavior** | Observed malfunction | Description of actual outcome [.github/ISSUE_TEMPLATE/Bug_report.md:45-49]() |

### Additional Requirements

- **Environment documentation**: Include operating system, compiler version, and hardware specifications [CONTRIBUTING.md:9]().
- **Reproduction instructions**: Provide executable test cases with clear steps [CONTRIBUTING.md:10]().
- **Code samples**: Add minimal code that demonstrates the issue [CONTRIBUTING.md:10]().

**Sources:** [.github/ISSUE_TEMPLATE/Bug_report.md:1-50](), [CONTRIBUTING.md:3-10]()

---

## Documentation Issues

Documentation problems should be reported through GitHub Issues. This includes:

- Inaccurate API documentation
- Missing examples or explanations
- Broken links or formatting issues
- Outdated information

Create an issue with a clear description of the documentation problem, including the affected document and suggested improvements.

**Sources:** [CONTRIBUTING.md:12-14]()

---

## Contributing Code: Pull Requests

```mermaid
graph LR
    subgraph "Pull Request Submission"
        Fork["Fork Repository"]
        Branch["Create Feature Branch"]
        Commit["Commit Changes<br/>(git commit -s)"]
        Push["Push to Fork"]
        CreatePR["Create Pull Request"]
    end
    
    subgraph "PR Template Requirements"
        BugLink["Link to GitHub Issue<br/>(Fixes #33)"]
        Description["Describe Bug Fix"]
        Solution["Explain Solution"]
    end
    
    subgraph "Validation Checks"
        DCOPresent["DCO Sign-off Present?"]
        NotCosmetic["Not Cosmetic-Only?"]
        BuildPass["Build Passes?"]
        ReviewApproved["Review Approved?"]
    end
    
    Fork --> Branch
    Branch --> Commit
    Commit --> Push
    Push --> CreatePR
    
    CreatePR --> BugLink
    CreatePR --> Description
    CreatePR --> Solution
    
    BugLink --> DCOPresent
    Description --> DCOPresent
    Solution --> DCOPresent
    
    DCOPresent -->|"Yes"| NotCosmetic
    DCOPresent -->|"No"| PRRejected["PR Rejected"]
    
    NotCosmetic -->|"Yes"| BuildPass
    NotCosmetic -->|"No"| PRRejected
    
    BuildPass -->|"Yes"| ReviewApproved
    BuildPass -->|"No"| PRRejected
    
    ReviewApproved -->|"Yes"| Merged["PR Merged"]
    ReviewApproved -->|"No"| RequestChanges["Changes Requested"]
    
    RequestChanges --> Commit
```

**Diagram: Pull Request Submission and Validation Pipeline**

### Creating a Pull Request

When submitting a bug fix:

1. **Open a Pull Request**: Use the GitHub [Pull Requests](https://github.com/NVIDIA-Omniverse/PhysX/pulls) interface [CONTRIBUTING.md:18]().
2. **Link related issues**: If fixing a bug tracked in GitHub Issues, reference it using `Fixes #<issue-number>` [CONTRIBUTING.md:20]().
3. **Describe the problem**: Explain what bug is being fixed [CONTRIBUTING.md:19]().
4. **Explain the solution**: Provide a brief explanation of your approach [CONTRIBUTING.md:21]().

### Pull Request Template

The `.github/PULL_REQUEST_TEMPLATE.md` prompts contributors to:
- Write a bug report in GitHub Issues if the PR fixes a bug [PULL_REQUEST_TEMPLATE.md:4]().
- Add a link to the corresponding Issue [PULL_REQUEST_TEMPLATE.md:4]().

**Sources:** [CONTRIBUTING.md:16-21](), [.github/PULL_REQUEST_TEMPLATE.md:1-6]()

---

## Developer Certificate of Origin (DCO)

All code contributions require DCO sign-off. This certifies that you have the right to submit the contribution under the project's license.

### DCO Requirements

**Any contribution containing commits that are not signed-off will not be accepted** [CONTRIBUTING.md:33]().

### Signing Commits

Use the `--signoff` or `-s` flag when committing:

```bash
git commit -s -m "Add cool feature."
```

This appends the following to your commit message:

```
Signed-off-by: Your Name <your@email.com>
```

**Sources:** [CONTRIBUTING.md:35-42]()

### DCO Full Text

The Developer Certificate of Origin version 1.1 certifies that by making a contribution, you certify:

- **(a)** The contribution was created in whole or in part by you and you have the right to submit it under the open source license indicated in the file [CONTRIBUTING.md:63-64]().
- **(b)** The contribution is based upon previous work covered under an appropriate open source license and you have the right to submit modifications under the same license [CONTRIBUTING.md:65-66]().
- **(c)** The contribution was provided directly to you by someone who certified (a), (b), or (c) and you have not modified it [CONTRIBUTING.md:67-68]().
- **(d)** You understand that the project and contribution are public and that a record of the contribution (including all personal information) is maintained indefinitely [CONTRIBUTING.md:69-70]().

The full DCO text is available in [CONTRIBUTING.md:44-70]().

**Sources:** [CONTRIBUTING.md:29-70]()

---

## Cosmetic Patches Policy

**Cosmetic-only patches will not be considered and associated Pull Requests will be closed** [CONTRIBUTING.md:25]().

### Definition

Cosmetic patches are changes that do not improve stability, performance, or functionality [CONTRIBUTING.md:26]().

### Examples of Cosmetic Patches

The following changes are considered cosmetic and will be rejected:
- Code formatting changes [CONTRIBUTING.md:27]().
- Fixing whitespaces [CONTRIBUTING.md:27]().

**Rationale**: Manual cosmetic changes create noise in version history without providing value. Automated tools are preferred for these tasks.

**Sources:** [CONTRIBUTING.md:23-27]()

---

## Security Vulnerability Reporting

**Do not report security vulnerabilities through GitHub** [SECURITY.md:5]().

### Reporting Process

```mermaid
graph TD
    VulnDiscovery["Security Vulnerability<br/>Discovered"]
    
    ReportMethod{"Choose Reporting Method"}
    
    WebForm["NVIDIA Security Portal<br/>submit-security-vulnerability.html"]
    Email["E-Mail to psirt@nvidia.com"]
    
    EncryptEmail["Encrypt with<br/>NVIDIA PGP Key"]
    
    RequiredInfo["Include Required Information"]
    
    subgraph "Required Information"
        ProductName["Product/Driver name and version"]
        VulnType["Vulnerability type"]
        Reproduce["Reproduction instructions"]
        POC["Proof-of-concept code"]
        Impact["Potential impact"]
    end
    
    Acknowledgment["PSIRT Acknowledgment<br/>(if applicable)"]
    
    VulnDiscovery --> ReportMethod
    
    ReportMethod -->|"Web"| WebForm
    ReportMethod -->|"E-Mail"| Email
    
    Email --> EncryptEmail
    
    WebForm --> RequiredInfo
    EncryptEmail --> RequiredInfo
    
    RequiredInfo --> ProductName
    RequiredInfo --> VulnType
    RequiredInfo --> Reproduce
    RequiredInfo --> POC
    RequiredInfo --> Impact
    
    RequiredInfo --> Acknowledgment
```

**Diagram: Security Vulnerability Reporting Workflow**

### Submission Channels

**Web Form**: [Security Vulnerability Submission Form](https://www.nvidia.com/object/submit-security-vulnerability.html) [SECURITY.md:10]().

**E-Mail**: psirt@nvidia.com [SECURITY.md:11]().
- Encrypt sensitive information using the [NVIDIA public PGP Key](https://www.nvidia.com/en-us/security/pgp-key) [SECURITY.md:12]().

### Required Information

When reporting a security vulnerability, include:

| Field | Description |
|-------|-------------|
| **Product/Driver name and version** | The specific component and version containing the vulnerability [SECURITY.md:14]() |
| **Type of vulnerability** | Classification (e.g., code execution, denial of service, buffer overflow) [SECURITY.md:15]() |
| **Instructions to reproduce** | Step-by-step guide to trigger the vulnerability [SECURITY.md:16]() |
| **Proof-of-concept or exploit code** | Demonstration of the vulnerability [SECURITY.md:17]() |
| **Potential impact** | How an attacker could exploit the vulnerability [SECURITY.md:18]() |

**Sources:** [SECURITY.md:1-25]()

### Coordinated Disclosure

NVIDIA follows coordinated vulnerability disclosure policies. Externally reported security issues may receive acknowledgment when addressed. For more information, visit the [Product Security Incident Response Team (PSIRT) policies page](https://www.nvidia.com/en-us/security/psirt-policies/) [SECURITY.md:20]().

---

## Asking Questions

```mermaid
graph LR
    Question["Question About PhysX"]
    
    Search["Search Existing Resources"]
    
    GHDiscussions["GitHub Discussions"]
    DiscordChannel["Discord #physics Channel"]
    
    ExistingAnswer{"Answer Found?"}
    
    NewDiscussion["Create New Discussion"]
    AskDiscord["Ask in Discord"]
    
    AnswerReceived["Answer Received"]
    MarkAnswer["Mark as Answer"]
    
    WrongChannel["Question Posted<br/>as GitHub Issue"] --> ConvertedIssue
    ConvertedIssue --> GHDiscussions
```

**Diagram: Question and Answer Workflow**

### Communication Channels

**GitHub Discussions** (Recommended for Questions):
1. Search [GitHub Discussions](https://github.com/NVIDIA-Omniverse/PhysX/discussions/) for existing answers [CONTRIBUTING.md:74]().
2. If not found, create a new discussion [CONTRIBUTING.md:75]().
3. When you receive a satisfactory answer, click "Mark as answer" [CONTRIBUTING.md:76]().

**Discord**:
- Join the NVIDIA Omniverse #physics channel.
- Invite link: [https://discord.com/invite/XWQNJDNuaC](https://discord.com/invite/XWQNJDNuaC) [CONTRIBUTING.md:79]().

### Important Note

**GitHub Issues should only be used for bug reports** [CONTRIBUTING.md:77](). If you open an Issue with a question, it may be converted to a Discussion [CONTRIBUTING.md:78]().

**Sources:** [CONTRIBUTING.md:72-79]()

---

## Contribution Checklist

Before submitting any contribution, verify:

- [ ] **Bug Reports**: Used the `Bug_report.md` template with all required sections.
- [ ] **Pull Requests**: Linked to related GitHub Issues using `Fixes #<number>`.
- [ ] **DCO Sign-off**: All commits include `Signed-off-by` line (`git commit -s`).
- [ ] **Non-cosmetic**: Changes provide functional, performance, or stability improvements.
- [ ] **Security**: Vulnerabilities reported through PSIRT (not GitHub).
- [ ] **Questions**: Posted in GitHub Discussions or Discord, not GitHub Issues.

**Sources:** [CONTRIBUTING.md:1-80](), [.github/ISSUE_TEMPLATE/Bug_report.md:1-50](), [.github/PULL_REQUEST_TEMPLATE.md:1-6](), [SECURITY.md:1-25]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE.md
- blast/PACKAGE-LICENSES/blast-sdk-LICENSE.md
- blast/PACKAGE-LICENSES/boost-LICENSE.md
- blast/PACKAGE-LICENSES/vhacd-LICENSE.md

</details>



## Purpose and Scope

This document describes the licensing structure of the NVIDIA PhysX repository, including the primary BSD 3-Clause license that covers the PhysX, Flow, and Blast SDKs, as well as third-party component licenses. For information about contributing code to the repository, see [Contributing to PhysX](#1.2).

---

## Primary License

The NVIDIA PhysX repository is licensed under the **BSD 3-Clause License**. This license applies to all NVIDIA-authored code in the repository unless otherwise specified.

### License Terms

The BSD 3-Clause license grants users the right to:
- Redistribute source code with the copyright notice, conditions, and disclaimer [LICENSE.md:10-11]()
- Redistribute binaries with the copyright notice in documentation [LICENSE.md:13-15]()
- Modify the software for any purpose [LICENSE.md:6-7]()

The license prohibits:
- Using NVIDIA's name or contributor names to endorse derived products without permission [LICENSE.md:17-19]()

**Copyright holder:** NVIDIA Corporation (2008-2025) [LICENSE.md:3]()

**Sources:** [LICENSE.md:1-32]()

---

## Third-Party Component Licenses

The Blast SDK incorporates third-party libraries that maintain their own licenses. All third-party licenses are stored in the `blast/PACKAGE-LICENSES/` directory.

### License Overview Table

| Component | License Type | Purpose | License File |
|-----------|--------------|---------|--------------|
| Blast SDK | BSD 3-Clause | Core SDK license | `blast/PACKAGE-LICENSES/blast-sdk-LICENSE.md` |
| Boost Multiprecision | Boost Software License 1.0 | High-precision arithmetic operations | `blast/PACKAGE-LICENSES/boost-LICENSE.md` |
| V-HACD | BSD 3-Clause (modified) | Convex decomposition for collision hulls | `blast/PACKAGE-LICENSES/vhacd-LICENSE.md` |

**Sources:** [blast/PACKAGE-LICENSES/blast-sdk-LICENSE.md:1-26](), [blast/PACKAGE-LICENSES/boost-LICENSE.md:1-24](), [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:1-29]()

---

### Blast SDK License

The Blast SDK uses the same BSD 3-Clause license as the main repository. The Blast-specific license file contains the standard terms with a copyright range of 2016-2024.

**Key provisions:**
- Source distributions must retain copyright notice [blast/PACKAGE-LICENSES/blast-sdk-LICENSE.md:4-5]()
- Binary distributions must include copyright notice in documentation [blast/PACKAGE-LICENSES/blast-sdk-LICENSE.md:6-8]()
- NVIDIA name cannot be used for endorsement [blast/PACKAGE-LICENSES/blast-sdk-LICENSE.md:9-11]()

**Sources:** [blast/PACKAGE-LICENSES/blast-sdk-LICENSE.md:1-26]()

---

### Boost Software License

The Boost Multiprecision library is licensed under the **Boost Software License Version 1.0**. This library is used for high-precision arithmetic operations in the Blast SDK.

**Key terms:**
- Free to use, reproduce, display, distribute, execute, and transmit [blast/PACKAGE-LICENSES/boost-LICENSE.md:3-8]()
- Copyright notices and license must be included in all copies [blast/PACKAGE-LICENSES/boost-LICENSE.md:10-13]()
- Exception for machine-executable object code [blast/PACKAGE-LICENSES/boost-LICENSE.md:14-15]()
- No warranty provided [blast/PACKAGE-LICENSES/boost-LICENSE.md:17-23]()

**Sources:** [blast/PACKAGE-LICENSES/boost-LICENSE.md:1-24]()

---

### V-HACD License

The V-HACD (Hierarchical Approximate Convex Decomposition) library is licensed under a **BSD 3-Clause style license** with specific contributor attribution requirements.

**Copyright holder:** Khaled Mamou (2011) [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:1]()

**Key restrictions:**
- Contributor names may not be used to endorse derived products [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:15-16]()
- Copyright notice must be retained in source distributions [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:8-9]()
- Documentation must include copyright in binary distributions [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:11-13]()

**Usage in Blast SDK:** V-HACD provides convex decomposition functionality used in the `NvBlastExtAuthoring` extension for generating collision hulls from complex geometry. See [Collision Geometry](#4.4) for usage details.

**Sources:** [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:1-29]()

---

## License Hierarchy

The following diagram illustrates how licenses apply to different components of the repository:

### License Distribution Map
```mermaid
graph TD
    Root["PhysX Repository<br/>BSD 3-Clause"]
    
    MainLicense["LICENSE.md<br/>NVIDIA Copyright 2008-2025"]
    
    PhysXSDK["PhysX SDK<br/>BSD 3-Clause"]
    FlowSDK["Flow SDK<br/>BSD 3-Clause"]
    BlastSDK["Blast SDK<br/>BSD 3-Clause"]
    
    BlastLicense["blast/PACKAGE-LICENSES/<br/>blast-sdk-LICENSE.md<br/>NVIDIA Copyright 2016-2024"]
    
    BlastCore["Blast Core Library"]
    BlastTk["BlastTk Toolkit"]
    BlastExt["BlastExt Extensions"]
    
    BoostComp["Boost Multiprecision<br/>Used for arithmetic"]
    BoostLicense["boost-LICENSE.md<br/>Boost Software License 1.0"]
    
    VHACDComp["V-HACD Library<br/>Used for convex decomposition"]
    VHACDLicense["vhacd-LICENSE.md<br/>BSD 3-Clause<br/>K. Mamou Copyright 2011"]
    
    Root --> MainLicense
    Root --> PhysXSDK
    Root --> FlowSDK
    Root --> BlastSDK
    
    BlastSDK --> BlastLicense
    BlastSDK --> BlastCore
    BlastSDK --> BlastTk
    BlastSDK --> BlastExt
    
    BlastExt --> BoostComp
    BlastExt --> VHACDComp
    
    BoostComp --> BoostLicense
    VHACDComp --> VHACDLicense
```

**Sources:** [LICENSE.md:1-32](), [blast/PACKAGE-LICENSES/blast-sdk-LICENSE.md:1-26](), [blast/PACKAGE-LICENSES/boost-LICENSE.md:1-24](), [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:1-29]()

---

## License Compliance for Distributions

When distributing software that incorporates the PhysX/Blast SDK, the following requirements must be met:

### Source Code Distributions

| Requirement | BSD 3-Clause | Boost License | V-HACD License |
|-------------|--------------|---------------|----------------|
| Include copyright notice | Required | Required | Required |
| Include license text | Required | Required | Required |
| Include conditions and disclaimer | Required | Required | Required |
| Attribution file location | `LICENSE.md` | `blast/PACKAGE-LICENSES/boost-LICENSE.md` | `blast/PACKAGE-LICENSES/vhacd-LICENSE.md` |

### Binary Distributions

| Requirement | BSD 3-Clause | Boost License | V-HACD License |
|-------------|--------------|---------------|----------------|
| Copyright notice in documentation | Required | Required | Required |
| License text in documentation | Required | Required | Required |
| Endorsement restriction | Yes - no use of NVIDIA name | N/A | Yes - no use of contributor names |

### Compliance Logic Flow
```mermaid
graph LR
    subgraph "Root_Directory"
        RootLicense["LICENSE.md"]
    end
    
    subgraph "blast_PACKAGE_LICENSES"
        BlastLic["blast-sdk-LICENSE.md"]
        BoostLic["boost-LICENSE.md"]
        VHACDLic["vhacd-LICENSE.md"]
    end
    
    subgraph "Distribution_Requirements"
        SourceDist["Source Distribution"]
        BinaryDist["Binary Distribution"]
    end
    
    subgraph "Required_Notices"
        CopyrightNotice["Copyright Notices"]
        LicenseTerms["License Terms"]
        Disclaimer["Disclaimers"]
    end
    
    RootLicense --> SourceDist
    BlastLic --> SourceDist
    BoostLic --> SourceDist
    VHACDLic --> SourceDist
    
    RootLicense --> BinaryDist
    BlastLic --> BinaryDist
    BoostLic --> BinaryDist
    VHACDLic --> BinaryDist
    
    SourceDist --> CopyrightNotice
    SourceDist --> LicenseTerms
    SourceDist --> Disclaimer
    
    BinaryDist --> CopyrightNotice
    BinaryDist --> LicenseTerms
    BinaryDist --> Disclaimer
```

**Sources:** [LICENSE.md:10-19](), [blast/PACKAGE-LICENSES/blast-sdk-LICENSE.md:4-11](), [blast/PACKAGE-LICENSES/boost-LICENSE.md:10-13](), [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:8-16]()

---

## Warranty and Liability Disclaimers

All licenses in the repository include warranty disclaimers and liability limitations:

### BSD 3-Clause Disclaimer

The software is provided "AS IS" without any warranties, express or implied, including but not limited to:
- MERCHANTABILITY [LICENSE.md:23]()
- FITNESS FOR A PARTICULAR PURPOSE [LICENSE.md:24]()

Neither NVIDIA nor contributors are liable for:
- DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES [LICENSE.md:25-26]()
- PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES [LICENSE.md:27]()
- LOSS OF USE, DATA, OR PROFITS [LICENSE.md:28]()
- BUSINESS INTERRUPTION [LICENSE.md:28]()

**Sources:** [LICENSE.md:21-31](), [blast/PACKAGE-LICENSES/blast-sdk-LICENSE.md:13-24]()

### Boost License Disclaimer

The Boost license includes similar protections:
- No warranty of any kind (express or implied) [blast/PACKAGE-LICENSES/boost-LICENSE.md:17-19]()
- No liability for damages in contract, tort, or otherwise [blast/PACKAGE-LICENSES/boost-LICENSE.md:19-23]()

**Sources:** [blast/PACKAGE-LICENSES/boost-LICENSE.md:17-23]()

### V-HACD License Disclaimer

The V-HACD license disclaims:
- All express and implied warranties [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:19-20]()
- Any liability for consequential damages [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:22-25]()
- Liability regardless of theory (contract, strict liability, or tort) [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:26-27]()

**Sources:** [blast/PACKAGE-LICENSES/vhacd-LICENSE.md:18-28]()

---

## Summary

The PhysX repository uses permissive open-source licenses that allow commercial and non-commercial use with minimal restrictions. The primary requirement is attribution through copyright notices in distributions. Third-party components (Boost, V-HACD) maintain their own compatible licenses that must also be honored in distributions.

---

# Page: Getting Started with Blast SDK

# Getting Started with Blast SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/README.md
- blast/build.bat
- blast/build.sh

</details>



This page provides essential information for developers to begin building and developing with the Blast SDK. It covers the prerequisites, build process, and development environment setup required to compile the SDK from source and start integration work.

For detailed build instructions, see [Building Blast SDK](#2.1). For configuring code formatters and editor settings, see [Development Environment Setup](#2.2). For understanding the Packman dependency system, see [Dependency Management](#2.3). For architectural concepts and SDK usage, see [Blast SDK Architecture](#3).

## Overview

The Blast SDK is a destruction simulation library organized into three architectural layers:
- **Blast Core**: Low-level API for destruction simulation
- **BlastTk**: High-level toolkit with object-oriented wrappers
- **BlastExt**: Extension libraries for authoring, serialization, and utilities

The SDK uses a script-based build system that automatically manages dependencies through Packman and produces platform-specific binaries for both debug and release configurations.

## Quick Start Workflow

```mermaid
graph LR
    subgraph "Initial Setup"
        Clone["Clone Repository"]
        LinuxSetup["Run setup.sh<br/>(Linux only)"]
    end
    
    subgraph "Build Process"
        RunBuild["Execute build.bat<br/>or build.sh"]
        RepoScript["repo.sh invoked"]
        DepManage["Packman resolves<br/>dependencies"]
        Compile["Compilation"]
    end
    
    subgraph "Output"
        DebugBuild["_build/{platform}/debug/blast-sdk"]
        ReleaseBuild["_build/{platform}/release/blast-sdk"]
    end
    
    subgraph "Development"
        CodeFormat["Configure code<br/>formatters"]
        IDESetup["Setup IDE/Editor"]
        StartDev["Begin Development"]
    end
    
    Clone --> LinuxSetup
    LinuxSetup --> RunBuild
    Clone --> RunBuild
    RunBuild --> RepoScript
    RepoScript --> DepManage
    DepManage --> Compile
    Compile --> DebugBuild
    Compile --> ReleaseBuild
    ReleaseBuild --> CodeFormat
    DebugBuild --> CodeFormat
    CodeFormat --> IDESetup
    IDESetup --> StartDev
```

**Sources**: [blast/README.md:5-14](), [blast/build.bat:1-3](), [blast/build.sh:1-5]()

## Build Entry Points

The Blast SDK provides platform-specific build scripts that serve as the primary entry points for compilation:

| Platform | Script | Location | Purpose |
|----------|--------|----------|---------|
| Windows | `build.bat` | [blast/build.bat]() | Invokes `repo` script with build command |
| Linux | `build.sh` | [blast/build.sh]() | Sources `repo.sh` with build command |

Both scripts delegate to the central `repo` or `repo.sh` script which orchestrates the complete build process including dependency resolution, configuration, and compilation.

```mermaid
graph TD
    subgraph "Windows Build Flow"
        BuildBat["build.bat"]
        RepoCmd["repo command"]
    end
    
    subgraph "Linux Build Flow"
        BuildSh["build.sh"]
        RepoSh["repo.sh script"]
    end
    
    subgraph "Central Build Orchestration"
        RepoScript["repo.sh build"]
        PackmanResolve["Dependency Resolution"]
        PremakeGen["Premake Generation"]
        CompileStep["Native Compilation"]
    end
    
    subgraph "Dependency Files"
        HostDeps["host-deps.packman.xml"]
        RepoDeps["repo-deps.packman.xml"]
        TargetDeps["target-deps.packman.xml"]
    end
    
    BuildBat --> RepoCmd
    RepoCmd --> RepoScript
    BuildSh --> RepoSh
    RepoSh --> RepoScript
    
    RepoScript --> PackmanResolve
    PackmanResolve --> HostDeps
    PackmanResolve --> RepoDeps
    PackmanResolve --> TargetDeps
    PackmanResolve --> PremakeGen
    PremakeGen --> CompileStep
```

**Sources**: [blast/build.bat:1-3](), [blast/build.sh:1-5](), [blast/README.md:5-14]()

## Build Output Structure

After successful compilation, the SDK binaries and headers are organized in a structured output directory:

```mermaid
graph TD
    subgraph "Build Root"
        BuildRoot["_build/"]
    end
    
    subgraph "Platform Directories"
        WindowsDir["windows-x86_64/"]
        LinuxDir["linux-x86_64/"]
    end
    
    subgraph "Configuration Directories"
        WinRelease["release/blast-sdk/"]
        WinDebug["debug/blast-sdk/"]
        LinuxRelease["release/blast-sdk/"]
        LinuxDebug["debug/blast-sdk/"]
    end
    
    subgraph "SDK Contents"
        Includes["include/<br/>Public headers"]
        Binaries["bin/<br/>Libraries and executables"]
        Docs["docs/<br/>Generated documentation"]
    end
    
    BuildRoot --> WindowsDir
    BuildRoot --> LinuxDir
    
    WindowsDir --> WinRelease
    WindowsDir --> WinDebug
    LinuxDir --> LinuxRelease
    LinuxDir --> LinuxDebug
    
    WinRelease --> Includes
    WinRelease --> Binaries
    WinRelease --> Docs
```

**Output Paths**:

| Platform | Configuration | Path |
|----------|---------------|------|
| Windows | Release | `_build/windows-x86_64/release/blast-sdk` |
| Windows | Debug | `_build/windows-x86_64/debug/blast-sdk` |
| Linux | Release | `_build/linux-x86_64/release/blast-sdk` |
| Linux | Debug | `_build/linux-x86_64/debug/blast-sdk` |

**Sources**: [blast/README.md:9-14]()

## Prerequisites Summary

The Blast SDK requires specific tools and dependencies for successful compilation:

### Host Dependencies
- **Compilers**: MSVC 2017 (Windows), GCC/Clang (Linux)
- **Build Tool**: Premake 5.0.9
- **SDK**: Windows SDK (Windows only)

### Target Dependencies
- **Python**: Versions 2.7, 3.6, or 3.7 (for tooling)
- **Testing**: Google Test framework
- **Documentation**: Doxygen (for API docs generation)
- **Math Libraries**: Boost Multiprecision

All dependencies are automatically managed by the Packman system during the build process. For detailed dependency information, see [Dependency Management](#2.3).

**Sources**: [blast/README.md:5-14]()

## Platform-Specific Build Commands

### Windows Build Process

```mermaid
graph LR
    subgraph "Windows Command"
        Cmd["Command Prompt"]
        RunBat["build.bat"]
    end
    
    subgraph "Execution"
        CallRepo["call repo build"]
        PackmanWin["Packman downloads<br/>MSVC, Windows SDK"]
        PremakeWin["Premake generates<br/>Visual Studio solution"]
        MSBuild["MSBuild compilation"]
    end
    
    subgraph "Output"
        WinOut["_build/windows-x86_64/<br/>{release|debug}/blast-sdk"]
    end
    
    Cmd --> RunBat
    RunBat --> CallRepo
    CallRepo --> PackmanWin
    PackmanWin --> PremakeWin
    PremakeWin --> MSBuild
    MSBuild --> WinOut
```

**Command**: `build.bat` [blast/build.bat:2]()

No additional parameters required. The script automatically detects the system architecture and builds both debug and release configurations.

**Sources**: [blast/README.md:7-9](), [blast/build.bat:1-3]()

### Linux Build Process

```mermaid
graph LR
    subgraph "Linux Shell"
        Shell["Terminal"]
        Setup["setup.sh<br/>(first time only)"]
        RunSh["build.sh"]
    end
    
    subgraph "Execution"
        SourceRepo["source repo.sh build"]
        PackmanLinux["Packman downloads<br/>GCC/Clang, tools"]
        PremakeLinux["Premake generates<br/>Makefiles"]
        Make["Make compilation"]
    end
    
    subgraph "Output"
        LinuxOut["_build/linux-x86_64/<br/>{release|debug}/blast-sdk"]
    end
    
    Shell --> Setup
    Setup --> RunSh
    RunSh --> SourceRepo
    SourceRepo --> PackmanLinux
    PackmanLinux --> PremakeLinux
    PremakeLinux --> Make
    Make --> LinuxOut
```

**Commands**:
1. Initial setup (first time only): `./setup.sh` [blast/README.md:12]()
2. Build: `./build.sh` [blast/README.md:13]()

The setup script initializes the repository environment. Subsequent builds only require executing `build.sh`.

**Sources**: [blast/README.md:11-14](), [blast/build.sh:1-5]()

## Development Workflow

After building the SDK, developers typically follow this workflow:

| Stage | Action | Details |
|-------|--------|---------|
| 1. Build | Execute build script | Generates SDK binaries and headers |
| 2. Configure | Setup code formatters | Install `clang-format` and `flake8` |
| 3. Integrate | Link against SDK | Use headers from `blast-sdk/include`, link against `blast-sdk/bin` |
| 4. Develop | Write application code | Use Blast Core, BlastTk, or BlastExt APIs |
| 5. Format | Run formatting scripts | Execute `format_code.bat` or `format_code.sh` |
| 6. Test | Build and validate | Ensure code follows contribution standards |

For code formatting standards and tool configuration, see [Development Environment Setup](#2.2).

## Next Steps

After successfully building the Blast SDK:

1. **Understand Architecture**: Review [Blast SDK Architecture](#3) to learn about the three-tier design and core concepts like `NvBlastAsset`, `NvBlastFamily`, and `NvBlastActor`.

2. **Create Assets**: Explore [Asset Authoring](#4) to learn how to create destructible assets using the authoring tools and fracture methods.

3. **Use Extensions**: Review [Blast Extensions API](#5) for detailed documentation on `NvBlastExtAuthoring`, `NvBlastExtSerialization`, and other extension libraries.

4. **Online Documentation**: Access the complete API reference at the [Blast SDK Documentation](https://nvidia-omniverse.github.io/PhysX/blast/index.html). [blast/README.md:3]()

**Sources**: [blast/README.md:1-15]()

---

# Page: Building Blast SDK

# Building Blast SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/build.bat
- blast/build.sh
- blast/premake5.lua
- blast/setup.sh

</details>



This page provides detailed instructions for building the NVIDIA Blast SDK from source code. It covers the build process for both Windows and Linux platforms, including prerequisites, build commands, and output locations.

## Build System Overview

Blast SDK uses a Packman-based build system that orchestrates dependency management, project generation, and compilation. The build process is initiated through platform-specific wrapper scripts that invoke a central `repo` script. The build logic is defined in `premake5.lua`, which handles everything from Cap'n Proto schema compilation to project generation for MSVC and Make.

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        build_bat["build.bat"]
        build_sh["build.sh"]
    end
    
    subgraph "Central Build Orchestration"
        repo_script["repo / repo.sh"]
        premake_lua["premake5.lua"]
    end
    
    subgraph "Dependency Resolution (Packman)"
        host_deps["_build/host-deps"]
        target_deps["_build/target-deps"]
    end
    
    subgraph "Code Generation"
        capnp_tool["CapnProto/tools"]
        gen_src["serialization/generated"]
    end
    
    subgraph "Build Output"
        win_out["_build/windows-x86_64/release/blast-sdk"]
        linux_out["_build/linux-x86_64/release/blast-sdk"]
    end
    
    build_bat --> repo_script
    build_sh --> repo_script
    repo_script --> premake_lua
    
    premake_lua --> host_deps
    premake_lua --> target_deps
    
    premake_lua -- "capn_proto_precompile_step" --> capnp_tool
    capnp_tool -- "generates" --> gen_src
    
    premake_lua -- "defines" --> win_out
    premake_lua -- "defines" --> linux_out
```

Sources: [blast/build.bat:1-3](), [blast/build.sh:1-5](), [blast/premake5.lua:74-78](), [blast/premake5.lua:92-118]()

### Core Build Components

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `build.bat` | Windows build entry point | [blast/build.bat:1-3]() |
| `build.sh` | Linux build entry point | [blast/build.sh:1-5]() |
| `premake5.lua` | Main build configuration script | [blast/premake5.lua:1-165]() |
| `setup.sh` | Linux environment initialization | [blast/setup.sh:1-85]() |
| `capn_proto_precompile_step` | Function to compile `.capnp` schemas | [blast/premake5.lua:92-118]() |

Sources: [blast/build.bat:1-3](), [blast/build.sh:1-5](), [blast/premake5.lua:92-118](), [blast/setup.sh:1-5]()

## Prerequisites

### For Windows

The Windows build environment relies on the `repo` script to pull dependencies into `_build/host-deps` [blast/premake5.lua:74-74](). 

- **MSVC**: The build targets Visual Studio 2017 (v141) toolset [blast/premake5.lua:148-149]().
- **Windows SDK**: Specifically targets version 10.17763 [blast/premake5.lua:150-151]().
- **Cap'n Proto**: Tools are expected in `_build/host-deps/CapnProto/tools/win32` [blast/premake5.lua:97-97]().

### For Linux

The `setup.sh` script is provided to install system-level host dependencies for Ubuntu and CentOS [blast/setup.sh:10-25]().

- **Ubuntu**: Installs `python2.7` and `curl` [blast/setup.sh:19-19]().
- **CentOS**: Installs `libatomic` [blast/setup.sh:24-24]().
- **Docker**: Optionally installs Docker CE if not present [blast/setup.sh:37-56]().
- **Cap'n Proto**: Tools are expected in `_build/host-deps/CapnProto/tools/ubuntu64` [blast/premake5.lua:108-108]().

Sources: [blast/setup.sh:10-25](), [blast/premake5.lua:97-108](), [blast/premake5.lua:148-151]()

## Build Process Implementation

### Code Generation (Cap'n Proto)

Before C++ compilation, the build system runs `capn_proto_precompile_step` to generate C++ source from Cap'n Proto schemas [blast/premake5.lua:92-118]().

```mermaid
flowchart LR
    subgraph "Input Schemas"
        LL_Capnp["NvBlastExtLlSerialization-capn"]
        Tk_Capnp["NvBlastExtTkSerialization-capn"]
    end
    
    subgraph "Execution"
        capnp_exe["capnp compile"]
        plugin["capnpc-c++"]
    end
    
    subgraph "Generated Code"
        Gen_Dir["source/sdk/extensions/serialization/generated"]
    end
    
    LL_Capnp & Tk_Capnp --> capnp_exe
    capnp_exe -- "uses" --> plugin
    plugin --> Gen_Dir
```

The build system compiles these schemas:
1. `NvBlastExtLlSerialization-capn` [blast/premake5.lua:121-121]()
2. `NvBlastExtTkSerialization-capn` [blast/premake5.lua:122-122]()

Sources: [blast/premake5.lua:92-124]()

### Build Output Structure

The build system organizes output into a structured SDK layout. `premake5.lua` uses `repo_build.prebuild_copy` to stage headers and common files [blast/premake5.lua:83-88]().

| Output Category | Source Path | Destination Path (within `_build/%{platform}/%{config}/blast-sdk/`) |
|-----------------|-------------|---------------------------------------------------------------------|
| Public Headers  | `include`   | `include` [blast/premake5.lua:84-84]() |
| Common SDK Src  | `source/sdk/common` | `source/sdk/common` [blast/premake5.lua:85-85]() |
| Foundation      | `source/shared/NsFoundation` | `source/shared/NsFoundation` [blast/premake5.lua:86-86]() |
| Licenses        | `PACKAGE-LICENSES` | `PACKAGE-LICENSES` [blast/premake5.lua:87-87]() |

The binary output (DLLs, EXEs, SOs) is directed to `_build/%{platform}/%{config}/blast-sdk/bin` [blast/premake5.lua:145-146]().

Sources: [blast/premake5.lua:83-88](), [blast/premake5.lua:145-146]()

## Building on Windows

1.  **Execute Build**: Run `build.bat`. This script calls the `repo` tool with the `build` command [blast/build.bat:2-2]().
2.  **Project Generation**: Premake generates Visual Studio solution files in `_compiler/vs2017` (or similar depending on the action) [blast/premake5.lua:140-153]().
3.  **Compilation**: The system invokes MSVC to compile the solution.
4.  **Artifacts**: Results are placed in `_build/windows-x86_64/` [blast/premake5.lua:145-146]().

## Building on Linux

1.  **Initial Setup**: Run `./setup.sh` to install system requirements [blast/setup.sh:58-80]().
2.  **Execute Build**: Run `./build.sh`. This script sources `repo.sh` to trigger the build [blast/build.sh:4-4]().
3.  **Project Generation**: Premake generates Makefiles.
4.  **Compilation**: The system invokes `make` (via `linbuild`) using the defined `c++` rule for `.c++` files [blast/premake5.lua:127-133]().
5.  **Artifacts**: Results are placed in `_build/linux-x86_64/` [blast/premake5.lua:145-146]().

Sources: [blast/build.bat:1-3](), [blast/build.sh:1-5](), [blast/setup.sh:58-80](), [blast/premake5.lua:127-133]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/.clang-format
- blast/.editorconfig
- blast/.flake8
- blast/format_code.bat
- blast/format_code.sh

</details>



## Purpose and Scope

This document describes how to configure your development environment for contributing to the Blast SDK. It covers code formatting tools, editor configuration, and coding standards that must be followed when modifying source code. For instructions on building the SDK itself, see [Building Blast SDK](#2.1). For information about managing external dependencies, see [Dependency Management](#2.3).

The Blast SDK enforces consistent code quality through automated tooling rather than manual formatting. The repository explicitly rejects cosmetic-only patches, requiring all contributions to use the provided formatting tools.

---

## Code Quality Tool Chain

The development environment consists of three complementary systems that work together to maintain code consistency:

### Tool Integration Overview

```mermaid
graph TD
    SourceFiles["Source Files"]
    CppFiles["C++ Files<br/>(.h, .cpp)"]
    PyFiles["Python Files<br/>(.py)"]
    
    ClangFormat["clang-format"]
    Flake8["flake8"]
    EditorConfig["EditorConfig"]
    
    ClangCfg[".clang-format"]
    Flake8Cfg[".flake8"]
    EditorCfg[".editorconfig"]
    
    FormatScripts["format_code.bat/sh"]
    IDEIntegration["IDE/Editor Integration"]
    
    SourceFiles --> CppFiles
    SourceFiles --> PyFiles
    
    CppFiles --> ClangFormat
    PyFiles --> Flake8
    CppFiles --> EditorConfig
    PyFiles --> EditorConfig
    
    ClangCfg --> ClangFormat
    Flake8Cfg --> Flake8
    EditorCfg --> EditorConfig
    
    FormatScripts --> ClangFormat
    IDEIntegration --> EditorConfig
    
    ClangFormat --> EnforcedStandards["Enforced Standards:<br/>- 4-space indentation<br/>- 120 character lines<br/>- UTF-8 encoding<br/>- Allman brace style"]
    Flake8 --> EnforcedStandards
    EditorConfig --> EnforcedStandards
```

**Sources:** [blast/.clang-format:1-69](), [blast/.flake8:1-6](), [blast/.editorconfig:1-8](), [blast/format_code.bat:1-3](), [blast/format_code.sh:1-5]()

---

## C++ Code Formatting with clang-format

The repository uses `clang-format` to enforce consistent C++ code style. The configuration is defined in [blast/.clang-format:1-69]().

### clang-format Configuration Structure

```mermaid
graph LR
    ClangFormat[".clang-format"]
    
    BraceStyle["Brace Style:<br/>BreakBeforeBraces: Allman"]
    Indentation["Indentation:<br/>IndentWidth: 4<br/>UseTab: Never"]
    LineLength["Line Management:<br/>ColumnLimit: 120<br/>BreakStringLiterals: false"]
    Alignment["Alignment:<br/>AlignAfterOpenBracket: Align<br/>PointerAlignment: Left"]
    Includes["Include Sorting:<br/>SortIncludes: true<br/>IncludeCategories"]
    
    ClangFormat --> BraceStyle
    ClangFormat --> Indentation
    ClangFormat --> LineLength
    ClangFormat --> Alignment
    ClangFormat --> Includes
    
    IncludeOrder["Priority 1: Local headers<br/>Priority 2: Carb headers<br/>Priority 3: System paths<br/>Priority 4: Single-level system"]
    Includes --> IncludeOrder
```

**Sources:** [blast/.clang-format:1-69]()

### Key clang-format Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `BreakBeforeBraces` | `Allman` | Opening braces on new lines [blast/.clang-format:18]() |
| `IndentWidth` | `4` | Four spaces per indentation level [blast/.clang-format:33]() |
| `ColumnLimit` | `120` | Maximum line length of 120 characters [blast/.clang-format:22]() |
| `UseTab` | `Never` | Always use spaces, never tabs [blast/.clang-format:68]() |
| `PointerAlignment` | `Left` | Align pointer/reference symbols to the left [blast/.clang-format:56]() |
| `AllowShortFunctionsOnASingleLine` | `false` | No single-line functions [blast/.clang-format:8]() |
| `AllowShortIfStatementsOnASingleLine` | `false` | No single-line if statements [blast/.clang-format:9]() |
| `AllowShortLoopsOnASingleLine` | `false` | No single-line loops [blast/.clang-format:11]() |
| `SortIncludes` | `true` | Automatically sort and categorize includes [blast/.clang-format:34]() |

### Include File Organization

The configuration defines a four-tier priority system for organizing `#include` directives [blast/.clang-format:35-43]():

1. **Priority 1**: Local headers in double quotes (`"file.h"`) [blast/.clang-format:42-43]()
2. **Priority 2**: Carbonite framework headers (`<carb/...>`) [blast/.clang-format:36-37]()
3. **Priority 3**: System headers with paths (`<path/file.h>`) [blast/.clang-format:40-41]()
4. **Priority 4**: Single-level system headers (`<file.h>`) [blast/.clang-format:38-39]()

Headers are automatically regrouped according to these priorities when formatted [blast/.clang-format:44]().

**Sources:** [blast/.clang-format:1-69]()

---

## Python Code Quality with flake8

The repository uses `flake8` for Python code linting and style checking. Configuration is in [blast/.flake8:1-6]().

### flake8 Configuration

| Setting | Value | Description |
|---------|-------|-------------|
| `ignore` | `E402,E501,W503` | Ignored error codes [blast/.flake8:2]() |
| `max-line-length` | `120` | Maximum line length [blast/.flake8:3]() |
| `max-complexity` | `18` | Maximum cyclomatic complexity [blast/.flake8:4]() |
| `exclude` | `_*,.vscode,.git` | Excluded directories [blast/.flake8:5]() |

### Ignored Error Codes

- **E402**: Module level import not at top of file
- **E501**: Line too long (handled by max-line-length instead)
- **W503**: Line break before binary operator (style preference)

The `max-complexity` setting of 18 limits function complexity, encouraging smaller, more maintainable functions [blast/.flake8:4]().

**Sources:** [blast/.flake8:1-6]()

---

## Editor Configuration with EditorConfig

EditorConfig provides baseline editor settings that work across different IDEs and text editors. Configuration is in [blast/.editorconfig:1-8]().

### EditorConfig Settings

```mermaid
graph TD
    EditorConfig[".editorconfig"]
    
    AllFiles["[*]<br/>Applies to all files"]
    
    Setting1["indent_style = space"]
    Setting2["indent_size = 4"]
    Setting3["charset = utf-8"]
    Setting4["trim_trailing_whitespace = true"]
    Setting5["max_line_length = 120"]
    Setting6["insert_final_newline = true"]
    
    EditorConfig --> AllFiles
    AllFiles --> Setting1
    AllFiles --> Setting2
    AllFiles --> Setting3
    AllFiles --> Setting4
    AllFiles --> Setting5
    AllFiles --> Setting6
```

**Sources:** [blast/.editorconfig:1-8]()

### EditorConfig Properties

| Property | Value | Effect |
|----------|-------|--------|
| `indent_style` | `space` | Use spaces for indentation [blast/.editorconfig:2]() |
| `indent_size` | `4` | Four spaces per indentation level [blast/.editorconfig:3]() |
| `charset` | `utf-8` | UTF-8 file encoding [blast/.editorconfig:4]() |
| `trim_trailing_whitespace` | `true` | Remove trailing whitespace on save [blast/.editorconfig:5]() |
| `max_line_length` | `120` | Visual guide at 120 characters [blast/.editorconfig:6]() |
| `insert_final_newline` | `true` | Ensure files end with newline [blast/.editorconfig:7]() |

These settings apply to all files (`[*]`) [blast/.editorconfig:1]() and are automatically recognized by most modern IDEs and editors that support the EditorConfig standard.

**Sources:** [blast/.editorconfig:1-8]()

---

## Formatting Scripts

The repository provides platform-specific wrapper scripts for running code formatters.

### Script Architecture

```mermaid
graph LR
    User["Developer"]
    
    WindowsScript["format_code.bat"]
    LinuxScript["format_code.sh"]
    
    RepoScript["repo format command"]
    
    ClangFormat["clang-format execution"]
    
    SourceFiles["Modified source files"]
    
    User -->|"Windows"| WindowsScript
    User -->|"Linux/Mac"| LinuxScript
    
    WindowsScript --> RepoScript
    LinuxScript --> RepoScript
    
    RepoScript --> ClangFormat
    ClangFormat --> SourceFiles
```

**Sources:** [blast/format_code.bat:1-3](), [blast/format_code.sh:1-5]()

### Windows: format_code.bat

The Windows batch script is a thin wrapper that invokes the repository tool [blast/format_code.bat:1-3]():

```batch
@echo off
call "%~dp0repo" format %*
```

It passes all arguments (`%*`) to the `repo format` command, which is part of the repository's build infrastructure [blast/format_code.bat:2]().

### Linux/Unix: format_code.sh

The shell script version performs the same function [blast/format_code.sh:1-5]():

```bash
#!/bin/bash
set -e
SCRIPT_DIR=$(dirname ${BASH_SOURCE})
source "$SCRIPT_DIR/repo.sh" format $@ || exit $?
```

The script:
- Sets error-on-failure mode with `set -e` [blast/format_code.sh:2]()
- Determines its own directory location [blast/format_code.sh:3]()
- Sources the main `repo.sh` script and invokes the `format` command [blast/format_code.sh:4]()

### Usage

Both scripts accept command-line arguments that are forwarded to the underlying `repo format` command. Typical usage:

```bash
# Windows
format_code.bat [options]

# Linux/Mac
./format_code.sh [options]
```

**Sources:** [blast/format_code.bat:1-3](), [blast/format_code.sh:1-5]()

---

## Unified Coding Standards

All three tools converge on a common set of standards:

### Standards Comparison Table

| Standard | clang-format | flake8 | EditorConfig |
|----------|--------------|--------|--------------|
| **Indentation** | 4 spaces [blast/.clang-format:33]() | - | 4 spaces [blast/.editorconfig:3]() |
| **Tab Policy** | Never use tabs [blast/.clang-format:68]() | - | Use spaces [blast/.editorconfig:2]() |
| **Line Length** | 120 characters [blast/.clang-format:22]() | 120 characters [blast/.flake8:3]() | 120 characters [blast/.editorconfig:6]() |
| **Encoding** | - | - | UTF-8 [blast/.editorconfig:4]() |
| **Trailing Whitespace** | - | - | Trim on save [blast/.editorconfig:5]() |
| **Final Newline** | - | - | Insert [blast/.editorconfig:7]() |
| **Brace Style** | Allman (braces on new lines) [blast/.clang-format:18]() | - | - |
| **Pointer Alignment** | Left-aligned [blast/.clang-format:56]() | - | - |

### Consistency Enforcement Workflow

```mermaid
graph TD
    Developer["Developer writes code"]
    
    PreCommit["Pre-commit check"]
    
    EditorCheck["Editor automatically applies:<br/>- EditorConfig settings<br/>- Indentation<br/>- Encoding<br/>- Line endings"]
    
    ManualFormat["Run format_code script"]
    
    ClangCheck["clang-format validates:<br/>- C++ formatting<br/>- Brace style<br/>- Include ordering"]
    
    Flake8Check["flake8 validates:<br/>- Python style<br/>- Complexity<br/>- Line length"]
    
    CommitCode["Commit code"]
    
    Developer --> EditorCheck
    EditorCheck --> Developer
    Developer --> ManualFormat
    ManualFormat --> ClangCheck
    ManualFormat --> Flake8Check
    ClangCheck --> PreCommit
    Flake8Check --> PreCommit
    PreCommit --> CommitCode
```

**Sources:** [blast/.clang-format:1-69](), [blast/.flake8:1-6](), [blast/.editorconfig:1-8]()

---

## Setting Up Your Development Environment

### Step 1: Configure Your Editor/IDE

Install EditorConfig plugin for your editor if not built-in. Most modern IDEs (Visual Studio Code, CLion, Visual Studio) support EditorConfig natively or through plugins.

The [blast/.editorconfig:1-8]() file will be automatically detected when you open files in the repository.

### Step 2: Verify clang-format Installation

The `clang-format` tool is typically provided as a host dependency through Packman (see [Dependency Management](#2.3)). Verify it's available:

```bash
clang-format --version
```

### Step 3: Verify flake8 Installation (Python Development)

If contributing Python code, ensure `flake8` is installed:

```bash
flake8 --version
```

### Step 4: Format Before Committing

Before committing changes, run the formatting script:

```bash
# Windows
format_code.bat

# Linux/Mac
./format_code.sh
```

### Step 5: Verify No Cosmetic Changes

The repository contribution guidelines explicitly reject cosmetic-only patches. Ensure your changes include substantive improvements, not just formatting modifications.

**Sources:** [blast/.clang-format:1-69](), [blast/.flake8:1-6](), [blast/.editorconfig:1-8](), [blast/format_code.bat:1-3](), [blast/format_code.sh:1-5]()

---

## Summary of Configuration Files

| File | Purpose | Language | Key Settings |
|------|---------|----------|--------------|
| [blast/.clang-format]() | C++ code formatting | C++ | Allman braces, 4-space indent, 120 char lines, include sorting |
| [blast/.flake8]() | Python linting | Python | 120 char lines, complexity limit 18, ignored errors E402/E501/W503 |
| [blast/.editorconfig]() | Universal editor settings | All | UTF-8, 4-space indent, trim whitespace, final newline |
| [blast/format_code.bat]() | Windows formatting script | Batch | Wrapper for `repo format` command |
| [blast/format_code.sh]() | Linux formatting script | Shell | Wrapper for `repo format` command |

**Sources:** [blast/.clang-format:1-69](), [blast/.flake8:1-6](), [blast/.editorconfig:1-8](), [blast/format_code.bat:1-3](), [blast/format_code.sh:1-5]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/deps/host-deps.packman.xml
- blast/deps/repo-deps.packman.xml
- blast/deps/target-deps.packman.xml
- blast/repo.toml

</details>



## Purpose and Scope

This document explains the dependency management system used by the Blast SDK. The system is based on **Packman**, NVIDIA's package manager, which automates the retrieval and linking of external dependencies required for building and developing the SDK.

Dependencies are organized into three categories based on their purpose:
- **Host dependencies**: Compilers, build tools, and SDKs required to build the project.
- **Repository dependencies**: Tools for repository management and build orchestration.
- **Target dependencies**: Runtime libraries, testing frameworks, and documentation generators.

For information about the build process that uses these dependencies, see Building Blast SDK. For development environment configuration, see Development Environment Setup.

---

## Packman Dependency System

The Blast SDK uses Packman XML manifest files to declare dependencies. These manifests specify exact package names, versions, and target platforms, ensuring reproducible builds across development environments.

### Dependency Manifest Files

The dependency system is defined through three XML manifest files located in `blast/deps/`:

| Manifest File | Purpose | Key Contents |
|---------------|---------|--------------|
| `host-deps.packman.xml` | Build toolchain components | Compilers (MSVC, GCC, LLVM), SDKs (Windows SDK), build generators (Premake) |
| `repo-deps.packman.xml` | Repository management tools | `repo_man` for repository operations, `repo_build` for build orchestration |
| `target-deps.packman.xml` | Runtime and development libraries | Python interpreters, Google Test, Doxygen, Boost Multiprecision |

### Dependency Configuration in repo.toml

The `repo.toml` file orchestrates how these Packman manifests are pulled during the build process via the `repo_build` tool.

```toml
[repo_build]
fetch.packman_host_files_to_pull = [
    "${root}/deps/host-deps.packman.xml",
]
fetch.packman_target_files_to_pull = [
    "${root}/deps/target-deps.packman.xml",
]
```

**Sources:**
- [blast/deps/host-deps.packman.xml:1-35]()
- [blast/deps/repo-deps.packman.xml:1-8]()
- [blast/deps/target-deps.packman.xml:1-28]()
- [blast/repo.toml:15-23]()

---

## Host Dependencies

Host dependencies provide the core toolchain for building the Blast SDK. These include compilers, platform SDKs, and build system generators.

### Build Toolchain Components

```mermaid
graph LR
    subgraph "Windows_Toolchain"
        MSVC["msvc<br/>2017-15.9.17-1"]
        WinSDK["winsdk<br/>10.17763"]
    end
    
    subgraph "Linux_Toolchain"
        LLVM["llvm<br/>6.0.0-linux-x86_64"]
        GCC_x64["gcc_x64<br/>9.2.0"]
        GCC_aarch64["gcc_aarch64<br/>9.2.0"]
    end
    
    subgraph "Cross-Platform_Tools"
        Premake["premake<br/>5.0.9-nv-main-68e9a88a"]
        Mirror["mirror<br/>0.1.110-a2df2ebd"]
        CapnProto["CapnProto<br/>0.6.1.4"]
    end
    
    subgraph "Linux_Build_Support"
        LinBuild["linbuild<br/>1.10.112-044606b"]
    end
```

### Host Dependency Details

| Dependency | Version | Platforms | Link Path | Purpose |
|------------|---------|-----------|-----------|---------|
| `premake` | 5.0.9-nv-main-68e9a88a-${platform} | All | `../_build/host-deps/premake` | Build system generator |
| `msvc` | 2017-15.9.17-1 | windows-x86_64 | `../_build/host-deps/msvc` | Microsoft Visual C++ compiler |
| `winsdk` | 10.17763 | windows-x86_64 | `../_build/host-deps/winsdk` | Windows SDK for platform headers |
| `llvm` | 6.0.0-linux-x86_64 | linux-x86_64, linux-aarch64 | `../_build/host-deps/llvm` | LLVM/Clang compiler toolchain |
| `gcc_x64` | 9.2.0-binutils-2.30-x86_64-pc-linux-gnu-2 | linux-x86_64 | `../_build/host-deps/gcc-x86_64` | GCC compiler for x86_64 |
| `gcc_aarch64` | 9.2.0-aarch64-pc-linux-gnu | linux-aarch64 | `../_build/host-deps/gcc-aarch64` | GCC compiler for ARM64 |
| `mirror` | 0.1.110-a2df2ebd-windows-x86_64 | windows-x86_64 | `../_build/host-deps/mirror` | Dependency mirroring tool |
| `linbuild` | 1.10.112-044606b-x86_64 | linux-x86_64 | `../_build/host-deps/linbuild` | Linux build utilities |
| `CapnProto` | 0.6.1.4 | windows-x86_64, linux-x86_64 | `../_build/host-deps/CapnProto` | Cap'n Proto serialization compiler |

**Sources:**
- [blast/deps/host-deps.packman.xml:2-34]()

### Platform-Specific Compiler Selection

The host dependencies manifest uses the `platforms` attribute to conditionally select compilers:

- **Windows x86_64**: Uses `msvc` version 2017-15.9.17-1 with `winsdk` 10.17763.
- **Linux x86_64**: Uses `gcc` 9.2.0 with binutils 2.30, or `llvm` 6.0.0.
- **Linux aarch64**: Uses `gcc` 9.2.0 for ARM64 architecture.

The `${platform}` variable in package names is automatically substituted by Packman at resolution time.

**Sources:**
- [blast/deps/host-deps.packman.xml:5-18]()

---

## Repository Dependencies

Repository dependencies provide tools for managing the repository structure and orchestrating the build process.

### Repository Management Tools

```mermaid
graph TD
    RepoDeps["repo-deps.packman.xml"]
    
    RepoMan["repo_man<br/>version: 1.72.0"]
    RepoBuild["repo_build<br/>version: 0.73.3<br/>tags: non-redist"]
    
    RepoManLink["_repo/deps/repo_man"]
    RepoBuildLink["_repo/deps/repo_build"]
    
    RepoDeps --> RepoMan
    RepoDeps --> RepoBuild
    
    RepoMan --> RepoManLink
    RepoBuild --> RepoBuildLink
```

### Repository Dependency Details

| Package Name | Version | Link Path | Tags | Purpose |
|--------------|---------|-----------|------|---------|
| `repo_man` | 1.72.0 | `../_repo/deps/repo_man` | None | Repository management and version control utilities |
| `repo_build` | 0.73.3 | `../_repo/deps/repo_build` | `non-redist` | Build orchestration and automation framework |

The `repo_build` package is tagged as `non-redist`, indicating it is not redistributable and is intended for internal development use only.

**Sources:**
- [blast/deps/repo-deps.packman.xml:1-8]()

---

## Target Dependencies

Target dependencies include runtime libraries, testing frameworks, and documentation generation tools required during development and testing.

### Python Version Matrix

The SDK supports multiple Python versions. The version can be specified during the build using the `-py` argument, which maps to `--python-version` in Premake.

```toml
[[repo_build.argument]]
name = "-py"
kwargs.choices = ["0", "27", "36", "37"]
extra_premake_args = ["--python-version={}"]
```

| Dependency | Windows x86_64 | Linux x86_64 | Linux aarch64 | Link Path |
|------------|----------------|--------------|---------------|-----------|
| `python27` | 2.7.14-windows-x64-1 | - | - | `../_build/target-deps/python27` |
| `python36` | 3.6.7-windows-x86_64 | 3.6.5-linux-x64 | 3.6.8-34.a6e9b99d-linux-aarch64 | `../_build/target-deps/python36` |
| `python37` | 3.7.9-windows-x86_64 | 3.7.9-173.e9ee4ea0-linux-x86_64 | 3.7.9-173.e9ee4ea0-linux-aarch64 | `../_build/target-deps/python37` |

**Sources:**
- [blast/deps/target-deps.packman.xml:2-13]()
- [blast/repo.toml:50-56]()

### Testing and Documentation Tools

| Package | Version | Platforms | Link Path | Purpose |
|---------|---------|-----------|-----------|---------|
| `doxygen` | 1.8.5-windows-x86_64 | windows-x86_64 | `_dependencies/doxygen` | API documentation generator |
| `googletest-win` | 1.4.0.2 | windows-x86_64 | `../_build/target-deps/googletest` | Google Test framework for Windows |
| `googletest-linux-x86_64` | 1.8.0.1 | linux-x86_64 | `../_build/target-deps/googletest` | Google Test framework for Linux |
| `BoostMultiprecision` | 1.64.0.1 | windows-x86_64, linux-x86_64 | `../_build/target-deps/BoostMultiprecision` | Boost Multiprecision math library |

**Sources:**
- [blast/deps/target-deps.packman.xml:15-27]()

---

## Dependency Resolution and Linking

### Link Path Structure

Packman uses the `linkPath` attribute to create symbolic links or directory junctions to downloaded packages. This creates a predictable directory structure for build scripts to reference.

```mermaid
graph TD
    subgraph "Blast_Filesystem_Layout"
        BlastRoot["blast/"]
        
        BuildDir["_build/"]
        RepoDir["_repo/"]
        DepsDir["_dependencies/"]
        
        HostDepsDir["_build/host-deps/"]
        TargetDepsDir["_build/target-deps/"]
        RepoDepsDir["_repo/deps/"]
        
        BlastRoot --> BuildDir
        BlastRoot --> RepoDir
        BlastRoot --> DepsDir
        
        BuildDir --> HostDepsDir
        BuildDir --> TargetDepsDir
        RepoDir --> RepoDepsDir
        
        HostDepsDir --> Premake["premake/"]
        HostDepsDir --> MSVC["msvc/"]
        
        TargetDepsDir --> Python36["python36/"]
        TargetDepsDir --> GoogleTest["googletest/"]
        
        RepoDepsDir --> RepoMan["repo_man/"]
        RepoDepsDir --> RepoBuild["repo_build/"]
    end
```

### Configuration and IDE Integration

The `repo.toml` file configures how dependencies are integrated into the development environment, specifically for VS Code. It sets the `PYTHONPATH` and `PATH` based on the fetched dependencies.

```toml
[repo_build]
vscode.python = "${root}/_build/target-deps/python36"
vscode.python_env.PYTHONPATH= [
    "$$$${PYTHONPATH}",
    "${env:PYTHONPATH}"
]
vscode.python_env.PATH= [
    "$$$${PATH}", 
    "$root/_build/$platform/$config",
]
```

**Sources:**
- [blast/repo.toml:25-33]()
- [blast/deps/host-deps.packman.xml:2-34]()
- [blast/deps/target-deps.packman.xml:2-27]()

### XML Dependency Declaration Format

Each dependency in a Packman manifest follows this structure:

```xml
<dependency name="<dependency-name>" linkPath="<relative-link-path>">
  <package name="<package-name>" version="<version-string>" platforms="<platform-list>" />
</dependency>
```

**Example: Premake Dependency**

```xml
<dependency name="premake" linkPath="../_build/host-deps/premake">
  <package name="premake" version="5.0.9-nv-main-68e9a88a-${platform}" />
</dependency>
```

**Sources:**
- [blast/deps/host-deps.packman.xml:2-4]()

### Platform Filter Mechanism

The `platforms` attribute restricts package installation to specific target platforms. When a platform filter is omitted, the package applies to all platforms.

```xml
<package name="msvc" version="2017-15.9.17-1" platforms="windows-x86_64" />
```

**Sources:**
- [blast/deps/host-deps.packman.xml:6]()

---

## Dependency Version Management

### Version Pinning Strategy

All dependencies use exact version strings to ensure build reproducibility. Each manifest file specifies a `toolsVersion` attribute indicating the Packman tool version compatibility.

- `host-deps.packman.xml`: `toolsVersion="6.11"`
- `repo-deps.packman.xml`: `toolsVersion="5.0"`
- `target-deps.packman.xml`: `toolsVersion="5.0"`

**Sources:**
- [blast/deps/host-deps.packman.xml:1]()
- [blast/deps/repo-deps.packman.xml:1]()
- [blast/deps/target-deps.packman.xml:1]()

---

## Integration with Build System

The dependency system integrates with the Blast SDK build scripts, which invoke Packman to resolve and link dependencies before starting the build process. The `repo_build` tool (version 0.73.3) orchestrates the fetching of these files as defined in `repo.toml`.

**Sources:**
- [blast/deps/repo-deps.packman.xml:5-7]()
- [blast/repo.toml:15-23]()

---

# Page: Blast SDK Architecture

# Blast SDK Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/globals/NvBlastGlobals.h
- blast/include/lowlevel/NvBlast.h
- blast/include/lowlevel/NvBlastTypes.h
- blast/include/toolkit/NvBlastTk.h

</details>



## Purpose and Scope

This page documents the three-tier architecture of the Blast SDK: the low-level C API, the high-level BlastTk toolkit, and the BlastExt extension system. It explains how these layers interact, their design principles, and the key data structures that form the foundation of Blast's destruction simulation capabilities.

For details on core simulation data structures, see [Core Concepts](#3.1). For information about creating destructible assets, see [Asset Authoring](#4). For API reference documentation on individual extensions, see [Blast Extensions API](#5).

---

## Architectural Overview

The Blast SDK implements a layered architecture with three distinct tiers, ranging from raw data manipulation to high-level object management and physics integration.

```mermaid
graph TB
    subgraph "Application Layer"
        App["User Application"]
    end
    
    subgraph "BlastExt Extension Layer"
        ExtAuth["NvBlastExtAuthoring"]
        ExtAssetUtils["NvBlastExtAssetUtils"]
        ExtSer["NvBlastExtSerialization"]
        ExtStress["NvBlastExtStress"]
        ExtPx["NvBlastExtPx"]
        ExtShaders["NvBlastExtShaders"]
    end
    
    subgraph "BlastTk High-Level Toolkit"
        TkFramework["TkFramework"]
        TkAsset["TkAsset"]
        TkFamily["TkFamily"]
        TkActor["TkActor"]
        TkJoint["TkJoint"]
        TkGroup["TkGroup"]
    end
    
    subgraph "Blast Low-Level API"
        NvBlastAsset["NvBlastAsset"]
        NvBlastFamily["NvBlastFamily"]
        NvBlastActor["NvBlastActor"]
        Bonds["NvBlastBond"]
        Chunks["NvBlastChunk"]
    end
    
    App --> ExtAuth
    App --> ExtAssetUtils
    App --> ExtSer
    App --> ExtStress
    App --> ExtPx
    App --> ExtShaders
    App --> TkFramework
    
    ExtAuth --> TkAsset
    ExtAssetUtils --> NvBlastAsset
    ExtSer --> TkAsset
    ExtSer --> TkFamily
    ExtStress --> NvBlastActor
    ExtPx --> TkActor
    ExtShaders --> NvBlastActor
    
    TkFramework --> TkAsset
    TkFramework --> TkFamily
    TkAsset --> NvBlastAsset
    TkFamily --> NvBlastFamily
    TkActor --> NvBlastActor
    
    NvBlastFamily --> NvBlastActor
    NvBlastAsset --> NvBlastFamily
    NvBlastActor --> Bonds
    NvBlastActor --> Chunks
```

**Sources:** [blast/include/lowlevel/NvBlast.h:1-101](), [blast/include/toolkit/NvBlastTk.h:1-51](), [blast/include/lowlevel/NvBlastTypes.h:147-213]()

---

## Layer Responsibilities

| Layer | Purpose | Memory Management | API Style | Dependencies |
|-------|---------|-------------------|-----------|--------------|
| **Low-Level** | Core destruction logic, data structures | User-managed (In-place) | Pure C API | Minimal (NvFoundation) |
| **BlastTk** | High-level abstractions, object lifecycle | Automated (Global Allocator) | C++ Interfaces | Low-Level |
| **BlastExt** | Specialized functionality, integrations | Extension-specific | C++ and C | Low-Level, BlastTk |

**Sources:** [blast/include/lowlevel/NvBlast.h:101](), [blast/include/globals/NvBlastGlobals.h:42-80](), [blast/include/toolkit/NvBlastTk.h:43-49]()

---

## Low-Level API Layer

The low-level layer provides a pure C API designed for high performance and portability. It performs no internal memory allocations, requiring the user to provide memory blocks for all objects.

### Core Data Structures

The low-level API is built around three primary opaque types:

```mermaid
graph LR
    NvBlastAsset["NvBlastAsset<br/>(Immutable Template)"]
    NvBlastFamily["NvBlastFamily<br/>(Instance State)"]
    NvBlastActor["NvBlastActor<br/>(Active Fragment)"]
    
    AssetDesc["NvBlastAssetDesc"]
    ChunkDescs["NvBlastChunkDesc[]"]
    BondDescs["NvBlastBondDesc[]"]
    
    AssetDesc --> ChunkDescs
    AssetDesc --> BondDescs
    AssetDesc -->|"NvBlastCreateAsset()"| NvBlastAsset
    
    NvBlastAsset -->|"NvBlastAssetCreateFamily()"| NvBlastFamily
    NvBlastFamily -->|"NvBlastFamilyCreateFirstActor()"| NvBlastActor
    NvBlastActor -->|"NvBlastActorSplit()"| NvBlastActor
```

- **`NvBlastAsset`**: Contains the hierarchical and topological data (chunks and bonds). It is immutable once created [blast/include/lowlevel/NvBlast.h:101]().
- **`NvBlastFamily`**: Manages the state of a single instance of an asset, tracking which bonds are broken and which chunks are active [blast/include/lowlevel/NvBlast.h:148]().
- **`NvBlastActor`**: Represents a specific connected component within a family. When an actor is damaged, it may split into multiple new actors [blast/include/lowlevel/NvBlast.h:207]().

**Sources:** [blast/include/lowlevel/NvBlast.h:39-215](), [blast/include/lowlevel/NvBlastTypes.h:147-213]()

### Memory Management Pattern

The Low-Level API uses a specific pattern for memory allocation:
1. Call a `GetMemorySize` function (e.g., `NvBlastGetAssetMemorySize`) [blast/include/lowlevel/NvBlast.h:52]().
2. Allocate a 16-byte aligned block of that size.
3. Pass that memory to a `Create` function (e.g., `NvBlastCreateAsset`) [blast/include/lowlevel/NvBlast.h:101]().

---

## BlastTk High-Level Toolkit

BlastTk (Toolkit) provides a C++ object-oriented wrapper. It handles the complexities of the low-level API, such as memory management and event dispatching.

### Core Toolkit Objects

- **`TkFramework`**: The singleton manager for the toolkit [blast/include/toolkit/NvBlastTkFramework.h]().
- **`TkGroup`**: A processing container that allows for parallelizing destruction tasks across multiple actors [blast/include/toolkit/NvBlastTkGroup.h]().
- **`TkJoint`**: Manages logical constraints between actors, which can break based on destruction events [blast/include/toolkit/NvBlastTkJoint.h]().

**Sources:** [blast/include/toolkit/NvBlastTk.h:43-49]()

---

## BlastExt Extension System

Extensions provide high-level features that are not strictly part of the core destruction logic but are essential for a complete destruction system.

### Key Extensions

| Extension | Purpose |
|-----------|---------|
| **NvBlastExtAuthoring** | Tools for fracturing meshes and generating `NvBlastAsset` data [blast/include/extensions/authoring/NvBlastExtAuthoring.h](). |
| **NvBlastExtSerialization** | Universal serialization using Cap'n Proto for `.blast` files [blast/include/extensions/serialization/NvBlastExtSerialization.h](). |
| **NvBlastExtStress** | A stress solver to break bonds based on structural integrity and external forces. |
| **NvBlastExtShaders** | Damage shaders (Radial, Impact, etc.) that calculate how much health to remove from bonds [blast/include/extensions/shaders/NvBlastExtShaders.h](). |
| **NvBlastExtPx** | Integration with NVIDIA PhysX, mapping Blast actors to `PxRigidDynamic` bodies. |

**Sources:** [blast/include/globals/NvBlastGlobals.h:38-40]()

---

## Global Services

The SDK relies on a set of global callbacks for basic services, shared across all layers.

- **`NvBlastGlobalSetAllocatorCallback`**: Set the custom memory allocator used by BlastTk and Extensions [blast/include/globals/NvBlastGlobals.h:55]().
- **`NvBlastGlobalSetErrorCallback`**: Set the callback for error and warning logs [blast/include/globals/NvBlastGlobals.h:68]().
- **`NvBlastGlobalSetProfilerCallback`**: Enable performance profiling across the SDK [blast/include/globals/NvBlastGlobals.h:80]().

**Sources:** [blast/include/globals/NvBlastGlobals.h:42-82]()

---

## Architectural Evolution

For a detailed history of how this architecture has evolved, including API changes and feature additions, see [Changelog and Version History](#3.2).

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/lowlevel/NvBlast.h
- blast/include/lowlevel/NvBlastTypes.h
- blast/include/toolkit/NvBlastTkActor.h
- blast/include/toolkit/NvBlastTkAsset.h
- blast/include/toolkit/NvBlastTkFamily.h

</details>



This page introduces the fundamental data structures and concepts that form the foundation of the Blast SDK's destruction simulation model. Understanding these concepts is essential for working with any part of the Blast system, from asset creation to runtime simulation.

The Blast SDK is organized into three layers:
1.  **Low-Level (LL):** C-style API focused on memory efficiency and performance.
2.  **Toolkit (Tk):** High-level C++ objects that wrap the low-level structures.
3.  **Extensions (Ext):** Specialized functionality like authoring and serialization.

---

## The Blast Destruction Model

Blast models destruction through a hierarchical graph-based system where static asset definitions are instantiated into runtime actors that can fracture and split based on damage. The core architecture separates asset data (immutable) from simulation state (mutable).

### Code Entity Mapping: Simulation Flow

The following diagram maps the natural language concepts of destruction to the specific code entities in both the Low-Level and Toolkit layers.

```mermaid
graph TD
    subgraph "Asset Definition (Static)"
        LL_Asset["NvBlastAsset<br/>(struct)"]
        TK_Asset["Nv::Blast::TkAsset<br/>(class)"]
    end

    subgraph "Simulation Context (Stateful)"
        LL_Family["NvBlastFamily<br/>(struct)"]
        TK_Family["Nv::Blast::TkFamily<br/>(class)"]
    end

    subgraph "Physical Entities (Active)"
        LL_Actor["NvBlastActor<br/>(struct)"]
        TK_Actor["Nv::Blast::TkActor<br/>(class)"]
    end

    TK_Asset -- "Wraps" --> LL_Asset
    TK_Family -- "Wraps" --> LL_Family
    TK_Actor -- "Wraps" --> LL_Actor

    LL_Asset -- "NvBlastAssetCreateFamily" --> LL_Family
    LL_Family -- "NvBlastFamilyCreateFirstActor" --> LL_Actor
    
    TK_Actor -- "damage()" --> Damage["NvBlastDamageProgram"]
    Damage -- "NvBlastActorApplyFracture" --> LL_Actor
    LL_Actor -- "NvBlastActorSplit" --> NewActors["Multiple NvBlastActors"]
```

**Sources:** [blast/include/lowlevel/NvBlast.h:101-148](), [blast/include/toolkit/NvBlastTkActor.h:55-67](), [blast/include/toolkit/NvBlastTkAsset.h:61-69](), [blast/include/toolkit/NvBlastTkFamily.h:57-65]()

---

## Core Data Structures

### NvBlastAsset

The `NvBlastAsset` is the immutable template that defines the complete destructible structure. It contains the chunk hierarchy, bond connections, and support graph topology but no simulation state.

**Key Properties:**
- **Chunks:** Defining the hierarchical structure [blast/include/lowlevel/NvBlastTypes.h:155-186]().
- **Bonds:** Defining connections between chunks [blast/include/lowlevel/NvBlastTypes.h:192-214]().
- **Support Graph:** Nodes and edges for connectivity [blast/include/lowlevel/NvBlastTypes.h:222-243]().

**Asset Creation Requirements:**
- **Support Coverage:** Support chunks must provide full coverage; exactly one chunk must be "support" on any path from leaf to root [blast/include/lowlevel/NvBlast.h:83-86]().
- **Chunk Arrangement:** Sibling chunks must be contiguous, and leaf chunks should be at the end of the list [blast/include/lowlevel/NvBlast.h:90-92]().
- **Alignment:** Memory for an asset must be 16-byte aligned [blast/include/lowlevel/NvBlast.h:81-81]().

**Sources:** [blast/include/lowlevel/NvBlast.h:78-101](), [blast/include/lowlevel/NvBlastTypes.h:147-243]()

---

### NvBlastFamily

The `NvBlastFamily` is the runtime simulation context created from an `NvBlastAsset`. It manages all actors derived from the original asset and tracks their collective state, such as bond healths and chunk visibility.

**Family Functions:**
- `NvBlastAssetCreateFamily`: Constructs the family in-place [blast/include/lowlevel/NvBlast.h:148-148]().
- `NvBlastFamilyGetAsset`: Retrieves the linked immutable asset [blast/include/lowlevel/NvBlast.h:185-185]().
- `TkFamily::getActors`: (Toolkit) Retrieves pointers to all active actors in the family [blast/include/toolkit/NvBlastTkFamily.h:90-90]().

**Sources:** [blast/include/lowlevel/NvBlast.h:105-185](), [blast/include/toolkit/NvBlastTkFamily.h:57-90]()

---

### Actors

An actor (`NvBlastActor` or `TkActor`) represents an individual physically-simulated piece. Every actor belongs to a family and represents a group of chunks that may correspond to a single rigid body [blast/include/toolkit/NvBlastTkActor.h:55-58]().

**Key Actor Operations:**

| Function (Low-Level) | Toolkit Equivalent | Purpose |
|----------|---------|---------|
| `NvBlastActorApplyFracture` | `TkActor::damage` | Apply damage to bonds/chunks [blast/include/toolkit/NvBlastTkActor.h:178-178]() |
| `NvBlastActorSplit` | Implicit in `TkGroup` | Generate new actors from broken bonds [blast/include/lowlevel/NvBlast.h:345-345]() |
| `NvBlastActorGetVisibleChunkIndices` | `TkActor::getVisibleChunkIndices` | Get indices of chunks to render [blast/include/toolkit/NvBlastTkActor.h:121-121]() |

**Sources:** [blast/include/lowlevel/NvBlast.h:268-345](), [blast/include/toolkit/NvBlastTkActor.h:55-180]()

---

### Chunks

Chunks (`NvBlastChunk`) are the geometric building blocks. They form a hierarchy where a parent chunk's volume is decomposed into its children [blast/include/lowlevel/NvBlastTypes.h:147-153]().

**Hierarchy Mapping:**
- `parentChunkIndex`: Index of the parent (or `UINT32_MAX`) [blast/include/lowlevel/NvBlastTypes.h:170-170]().
- `firstChildIndex` / `childIndexStop`: Defines the range of child indices [blast/include/lowlevel/NvBlastTypes.h:175-180]().

**Sources:** [blast/include/lowlevel/NvBlastTypes.h:155-186]()

---

### Bonds

Bonds (`NvBlastBond`) represent the interface between two chunks. Only one bond is created for any chunk pair [blast/include/lowlevel/NvBlastTypes.h:192-192]().

**Bond Data:**
- `normal`: Average interface normal [blast/include/lowlevel/NvBlastTypes.h:197-197]().
- `area`: Area of the interface (often used as initial health) [blast/include/lowlevel/NvBlastTypes.h:202-202]().
- `centroid`: Center point of the interface [blast/include/lowlevel/NvBlastTypes.h:207-207]().

**World Bonds:**
Bonds can connect a chunk to the "world" (static environment) by using `UINT32_MAX` for one of the chunk indices in the descriptor [blast/include/lowlevel/NvBlastTypes.h:275-275]().

**Sources:** [blast/include/lowlevel/NvBlastTypes.h:192-214](), [blast/include/lowlevel/NvBlastTypes.h:270-280]()

---

### Support Graph

The support graph (`NvBlastSupportGraph`) defines the connectivity between "support chunks" via bonds. It is used to calculate how an actor should split when bonds are broken [blast/include/lowlevel/NvBlastTypes.h:222-225]().

```mermaid
graph LR
    subgraph "NvBlastSupportGraph"
        N1["Node (Chunk Index A)"]
        N2["Node (Chunk Index B)"]
        N3["Node (Chunk Index C)"]
        
        N1 -- "Bond Index X" --- N2
        N2 -- "Bond Index Y" --- N3
    end
    
    subgraph "Adjacency Data"
        AdjNode["adjacentNodeIndices"]
        AdjBond["adjacentBondIndices"]
    end
    
    N1 -.-> AdjNode
    N1 -.-> AdjBond
```

**Graph Properties:**
- `nodeCount`: Number of support chunks [blast/include/lowlevel/NvBlastTypes.h:248-248]().
- `chunkIndices`: Maps graph nodes back to asset chunk indices [blast/include/lowlevel/NvBlastTypes.h:253-253]().
- `adjacencyPartition`: Offsets into adjacency arrays [blast/include/lowlevel/NvBlastTypes.h:258-258]().

**Sources:** [blast/include/lowlevel/NvBlastTypes.h:222-263]()

---

## Health and Damage Model

Blast uses a health-based system. Damage is applied via an `NvBlastDamageProgram`, which consists of user-defined shaders that calculate how much health to subtract from bonds and chunks [blast/include/lowlevel/NvBlast.h:234-245]().

1.  **Damage Shader:** A function (e.g., `NvBlastGraphShader`) that processes bond/node data to produce health loss [blast/include/lowlevel/NvBlast.h:206-218]().
2.  **Fracture Buffers:** The result of damage application, containing lists of bonds/chunks to be broken [blast/include/lowlevel/NvBlast.h:250-264]().
3.  **State Update:** `NvBlastActorApplyFracture` updates the mutable health values stored in the `NvBlastFamily` [blast/include/lowlevel/NvBlast.h:268-281]().

**Sources:** [blast/include/lowlevel/NvBlast.h:200-281](), [blast/include/lowlevel/NvBlastTypes.h:79-96]()

---

## Actor Lifecycle and Splitting

Actors transition through a lifecycle of damage and transformation.

```mermaid
sequenceDiagram
    participant App as Application
    participant TkG as TkGroup
    participant TkA as TkActor
    participant LL as Low-Level (NvBlast)

    App->>TkA: damage(program, params)
    TkA->>TkG: Set Pending
    App->>TkG: process()
    TkG->>LL: NvBlastActorApplyFracture()
    LL-->>TkG: Fracture Buffers
    TkG->>LL: NvBlastActorSplit()
    LL-->>TkG: New Actor Data
    TkG->>App: TkEvent::Split (New Actors Created)
```

**Key Lifecycle Concepts:**
- **Pending State:** An actor is "pending" if it has received damage but hasn't been processed by its group yet [blast/include/toolkit/NvBlastTkActor.h:167-167]().
- **Split Buffer:** The user must provide memory for new actors during a split, the size of which is determined by `NvBlastActorGetMaxActorCountForSplit` [blast/include/lowlevel/NvBlast.h:329-340]().

**Sources:** [blast/include/lowlevel/NvBlast.h:329-355](), [blast/include/toolkit/NvBlastTkActor.h:154-179]()

---

## Summary

The Blast SDK core relies on:
*   **NvBlastAsset:** Static hierarchy and connectivity [blast/include/lowlevel/NvBlastTypes.h:147-263]().
*   **NvBlastFamily:** Runtime state tracking [blast/include/lowlevel/NvBlast.h:105-185]().
*   **NvBlastActor:** Individual physical pieces [blast/include/toolkit/NvBlastTkActor.h:55-80]().
*   **Support Graph:** The engine for connectivity-based splitting [blast/include/lowlevel/NvBlastTypes.h:222-263]().

This architecture allows for high-performance destruction by separating the complex authoring data from the lean runtime simulation state.

---

# Page: Changelog and Version History

# Changelog and Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/VERSION.md
- blast/docs/CHANGELOG.md

</details>



This document provides a comprehensive overview of the Blast SDK's version history, tracking major architectural changes, API evolution, and key milestones from its initial alpha release to the current version. The Blast SDK is NVIDIA's destruction simulation framework within the Omniverse PhysX repository, specializing in fracturing and damage systems.

For information about Blast's current architecture and core systems, see [Core Concepts](#3.1). For details about specific Blast extensions and tools, see [Blast Extensions API](#5) and [Asset Authoring](#4).

## Version Overview and Current Status

The Blast SDK is currently at version **5.0.6** as of May 29, 2024, representing nearly 8 years of development since its initial alpha release in October 2016. The SDK has undergone significant architectural evolution, transitioning from a PhysX-dependent system to a standalone destruction framework with optional PhysX integration.

**Version Timeline - Major Releases**

```mermaid
timeline
    title "Blast SDK Version Evolution"
    
    section Alpha/Beta Phase
        2016-10 : 1.0.0-alpha : "Initial Release"
                : "BlastTk/BlastExt Architecture"
                : "ApexImporter Tools"
        
        2017-01 : 1.0.0-beta : "API Reorganization"
                : "TkJoint System"
                : "Cap'n Proto Serialization"
    
    section 1.x Series  
        2017-02 : 1.0.0 : "API Stabilization"
                : "Linux Support"
                : "Memory Management Overhaul"
        
        2017-08 : 1.1.0 : "Serialization Extension"
                : "World Bonds"
                : "NvBlastGlobals API"
    
    section 2.x Series
        2021-02 : 2.0.0 : "Fracturing API Improvements"
                : "Chunk ID Parameters"
                : "Function Renaming"
    
    section 3.x Series
        2021-10 : 3.0.0 : "Folder Layout Reorganization"
                : "Public Include Structure"
        
        2022-01 : 3.1.0 : "Boolean Tool API"
                : "Spatial Accelerators"
    
    section 4.x Series
        2022-05 : 4.0.0 : "Stress-Damage Integration"
                : "New Stress Solver"
                : "Documentation Publishing"
    
    section 5.x Series
        2023-01 : 5.0.0 : "PhysX Dependency Removal"
                : "NvShared Types"
                : "Header Consolidation"
        
        2024-05 : 5.0.6 : "Current Version"
                : "Copyright Updates"
```

Sources: [blast/VERSION.md:1](), [blast/docs/CHANGELOG.md:3-557]()

## Major Architectural Milestones

### PhysX Dependency Evolution (Version 5.0.0)

One of the most significant architectural changes in Blast's history occurred in the 5.0.0 release, which removed all PhysX dependencies from the core system and authoring tools, moving them to a specialized extension.

**PhysX Dependency Architecture Evolution**

```mermaid
graph TB
    subgraph "Pre-5.0.0 Architecture"
        BLAST_CORE_OLD["NvBlast Core<br/>(PhysX Dependent)"]
        PX_TYPES_OLD["Px Types<br/>(PxVec3, PxTransform)"]
        EXT_PX_OLD["ExtPx Extension<br/>(Tightly Coupled)"]
        
        BLAST_CORE_OLD --> PX_TYPES_OLD
        BLAST_CORE_OLD --> EXT_PX_OLD
    end
    
    subgraph "5.0.0+ Architecture"
        BLAST_CORE_NEW["NvBlast Core<br/>(PhysX Independent)"]
        NV_SHARED["NvShared Types<br/>(NvVec3, NvTransform)"]
        NV_FOUNDATION["NvFoundation Headers<br/>(NvPreprocessor.h, NvcTypes.h)"]
        EXT_PX_NEW["ExtPx Extension<br/>(Optional Integration)"]
        
        BLAST_CORE_NEW --> NV_SHARED
        BLAST_CORE_NEW --> NV_FOUNDATION
        EXT_PX_NEW -.-> BLAST_CORE_NEW
    end
    
    subgraph "Header Structure Changes"
        OLD_HEADERS["include/lowlevel/<br/>NvBlastPreprocessor.h<br/>NVBLAST_API macro"]
        NEW_HEADERS["include/shared/NvFoundation/<br/>NvPreprocessor.h<br/>NV_C_API macro"]
        
        OLD_HEADERS --> NEW_HEADERS
    end
```

Key changes in 5.0.0 included replacing `Px` types with `NvShared` types (e.g., `NvVec3` used by the `Tk` library) and renaming the `NVBLAST_API` macro to `NV_C_API` within the consolidated `NvPreprocessor.h` header.

Sources: [blast/docs/CHANGELOG.md:39-50]()

### Serialization System Evolution

The serialization system transitioned from format-specific serializers to a universal Cap'n Proto-based system, facilitating better interoperability.

**Serialization Architecture Timeline**

```mermaid
graph LR
    subgraph "Legacy Era"
        OLD_SERIAL["Format-Specific<br/>Serializers"]
        LEGACY_FORMATS[".llasset<br/>.tkasset<br/>.bpxa files"]
        
        OLD_SERIAL --> LEGACY_FORMATS
    end
    
    subgraph "Modern Era (1.1.0+)"
        EXT_SERIALIZATION["NvBlastExtSerialization<br/>Modular Manager"]
        CAPN_PROTO["Cap'n Proto<br/>Binary Format"]
        UNIVERSAL_FORMAT[".blast files<br/>Universal Format"]
        
        EXT_SERIALIZATION --> CAPN_PROTO
        EXT_SERIALIZATION --> UNIVERSAL_FORMAT
    end
    
    OLD_SERIAL --> EXT_SERIALIZATION
    LEGACY_FORMATS --> UNIVERSAL_FORMAT
```

The `NvBlastExtSerialization` extension provides a modular manager that handles the `.blast` universal format. In version 2.1.1, a Cap'n Proto serialization path was added for `NvBlastFamily` to match the existing `NvBlastAsset` path.

Sources: [blast/docs/CHANGELOG.md:410-413](), [blast/docs/CHANGELOG.md:162-163]()

### Authoring Tools Evolution

The authoring pipeline expanded from basic fracturing to a comprehensive suite including boolean operations and spatial acceleration.

**Authoring System Component Evolution**

```mermaid
graph TB
    subgraph "Core Authoring Components"
        FRACTURE_TOOL["FractureTool<br/>NvBlastExtAuthoring"]
        VORONOI_GEN["VoronoiSitesGenerator"]
        BOND_GENERATOR["BlastBondGenerator"]
    end
    
    subgraph "3.1.0+ Boolean & Acceleration"
        BOOLEAN_TOOL["BooleanTool<br/>Nv::Blast::BooleanTool"]
        SPATIAL_ACCEL["SpatialAccelerator<br/>Virtual Base Class"]
        SPATIAL_GRID["SpatialGrid"]
        BBOX_ACCEL["BBoxBasedAccelerator"]
    end
    
    subgraph "Global Creation Functions"
        CREATE_BOOLEAN["NvBlastExtAuthoringCreateBooleanTool()"]
        CREATE_GRID["NvBlastExtAuthoringCreateSpatialGrid()"]
        CREATE_ACCEL["NvBlastExtAuthoringCreateGridAccelerator()"]
    end
    
    FRACTURE_TOOL --> VORONOI_GEN
    FRACTURE_TOOL --> BOND_GENERATOR
    
    BOOLEAN_TOOL --> SPATIAL_ACCEL
    SPATIAL_ACCEL --> SPATIAL_GRID
    SPATIAL_ACCEL --> BBOX_ACCEL
    
    CREATE_BOOLEAN --> BOOLEAN_TOOL
    CREATE_GRID --> SPATIAL_GRID
    CREATE_ACCEL --> SPATIAL_ACCEL
```

Version 3.1.0 introduced the `BooleanTool` API and several spatial accelerators (`SpatialGrid`, `GridAccelerator`, `SweepingAccelerator`, `BBoxBasedAccelerator`) to optimize authoring operations.

Sources: [blast/docs/CHANGELOG.md:101-110]()

## API Evolution and Breaking Changes

### Core API Transformations

| Version | Major API Changes | Examples |
|---------|------------------|----------|
| **1.0.0** | Function naming standardization | `NvBlastActorCreate` → `NvBlastFamilyCreateFirstActor` |
| **2.0.0** | Index Clarity | Renamed "chunkIndex" to specific index types in `FractureTool` |
| **3.1.2** | Const Correctness | `ExtStressSolver::create()` changed to take `const NvBlastFamily` |
| **5.0.0** | PhysX Decoupling | All `Px` types replaced with `NvShared` equivalents |

### Memory Management Evolution

Version 1.0.0 introduced a shift toward user-managed memory, eliminating internal allocations within the low-level API.

```mermaid
graph LR
    subgraph "Memory Management Model"
        USER_MANAGED["User-Managed<br/>Memory"]
        SCRATCH_FUNCS["GetScratchFor...<br/>Functions"]
        NVBLAST_GLOBALS["NvBlastGlobals<br/>Allocator API"]
    end
    
    USER_MANAGED --> SCRATCH_FUNCS
    USER_MANAGED --> NVBLAST_GLOBALS
```

In version 2.1.1, further refinements were made to ensure asset memory is allocated based on actual space requirements rather than serialized data size, and memory is released if deserialization fails.

Sources: [blast/docs/CHANGELOG.md:417](), [blast/docs/CHANGELOG.md:165-167]()

## Stress-Damage System Development

### Integrated Stress Solver (4.0.0)

Version 4.0.0 introduced a fully integrated stress-damage system where a stress solver determines how bond forces react to impacts and accelerations.

**Stress-Damage Logic Flow**

```mermaid
graph TB
    subgraph "Stress Solver Logic"
        INPUT_ACCEL["External Accelerations<br/>Impacts"]
        STRESS_SOLVER["ExtStressSolver<br/>(New Convergence Properties)"]
        BOND_FORCES["Bond Forces"]
    end
    
    subgraph "Damage Logic"
        LIMITS["Stress Limits<br/>(Elastic & Fatal)"]
        HEALTH_DET["Bond Health (Area)<br/>Deterioration"]
        BOND_BREAK["Bond Breakage"]
    end
    
    INPUT_ACCEL --> STRESS_SOLVER
    STRESS_SOLVER --> BOND_FORCES
    BOND_FORCES --> LIMITS
    LIMITS --> HEALTH_DET
    HEALTH_DET --> BOND_BREAK
```

Subsequent updates (4.0.1, 4.0.2) improved the stress solver's robustness, including better conversion from angular to linear pressures, force sign consistency, and SIMD alignment fixes for Linux.

Sources: [blast/docs/CHANGELOG.md:69-72](), [blast/docs/CHANGELOG.md:61-64](), [blast/docs/CHANGELOG.md:55]()

## Recent Maintenance and Bugfixes (5.0.1+)

Recent releases focus on stability, addressing edge cases in fracturing and memory safety.

| Version | Key Bugfixes |
|---------|--------------|
| **5.0.5** | Fixed crash in `NvBlastFamilyGetActors` when internal asset is NULL |
| **5.0.4** | Fixed Island removal logic (Issue #207) |
| **5.0.3** | Fixed memory leak in `NvBlastExtAuthoringFindAssetConnectingBonds` |
| **5.0.2** | Fixed slice fracturing bug affecting local chunk transforms |
| **5.0.1** | Fixed `NvTransform` and `NvVec3` constructors to avoid garbage data |

Sources: [blast/docs/CHANGELOG.md:3-38]()

---

# Page: Stress and Damage Systems

# Stress and Damage Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/shaders/NvBlastExtDamageShaders.h
- blast/include/extensions/stress/NvBlastExtStressSolver.h

</details>



## Purpose and Scope

This document describes the stress calculation and damage application systems in Blast SDK. These runtime systems determine how destructible objects fracture in response to external forces and impacts. The stress solver computes bond forces based on externally-supplied accelerations, while damage shaders apply localized damage patterns to actors and bonds. Together, these systems control when and how bonds break, causing actors to split into fragments.

For information about asset authoring and bond creation, see [Bond Generation](#4.3). For details on the low-level actor and bond data structures, see [Core Concepts](#3.1).

---

## System Architecture

The stress and damage systems operate at runtime on actors within an `NvBlastFamily`. The stress solver (`Nv::Blast::ExtStressSolver`) is a physics-independent extension that calculates bond forces, while damage shaders (`NvBlastExtDamageShaders.h`) provide various methods for applying damage to bonds based on geometric criteria.

```mermaid
graph TD
    subgraph "External Input"
        ExtForces["External Forces/Accelerations"]
        DamageEvents["Damage Events<br/>(impacts, explosions)"]
    end
    
    subgraph "NvBlastExtStressSolver"
        StressSolver["Nv::Blast::ExtStressSolver"]
        StressConfig["Nv::Blast::ExtStressSolverSettings"]
        BondForces["Bond Force Calculation"]
    end
    
    subgraph "NvBlastExtDamageShaders"
        RadialShader["NvBlastExtFalloffGraphShader"]
        CutterShader["NvBlastExtCutterGraphShader"]
        ImpactSpread["NvBlastExtImpactSpreadGraphShader"]
        ShearGraph["NvBlastExtShearGraphShader"]
        AccelStruct["NvBlastExtDamageAccelerator"]
    end
    
    subgraph "NvBlastFamily"
        Actors["NvBlastActor instances"]
        Bonds["Bond Network"]
        BondHealth["Bond Health (area)"]
    end
    
    ExtForces --> StressSolver
    StressSolver --> StressConfig
    StressSolver --> BondForces
    BondForces --> BondHealth
    
    DamageEvents --> RadialShader
    DamageEvents --> CutterShader
    DamageEvents --> ImpactSpread
    DamageEvents --> ShearGraph
    
    RadialShader --> AccelStruct
    CutterShader --> AccelStruct
    ImpactSpread --> AccelStruct
    ShearGraph --> AccelStruct
    
    AccelStruct --> BondHealth
    
    BondHealth --> Bonds
    Bonds --> Actors
    
    Actors --> |"Split when<br/>bonds break"| Actors
```

**Sources:** [blast/include/extensions/stress/NvBlastExtStressSolver.h:116-118](), [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:47-53](), [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:144-147]()

---

## Bond Health Model

Bonds in Blast use a health system where bond health represents the bond's cross-sectional area. When health reaches zero, the bond breaks, potentially causing an actor to split into multiple fragments.

### Health Properties

| Property | Description |
|----------|-------------|
| Initial Health | Set during asset authoring via `NvBlastBondDesc` |
| Health Range | `0.0` (broken) to `>Nv::Blast::kUnbreakableLimit` (unbreakable) |
| Damage Application | Health decreases when damage or stress exceeds limits |
| Bond Breaking | Occurs when health reaches zero |

### Material Normalization
The `NvBlastExtMaterial` structure provides helpers to normalize damage based on health thresholds.

- **minDamageThreshold**: Minimum damage fraction to be applied (e.g., 0.1 filters damage below 10% health). [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:101-101]()
- **maxDamageThreshold**: Maximum damage fraction allowed in a single application. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:102-102]()

**Sources:** [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:96-119](), [blast/docs/CHANGELOG.md:213-215]()

---

## Stress Solver System

The stress solver (`Nv::Blast::ExtStressSolver`) computes bond forces in response to external accelerations without requiring a full physics simulation.

### ExtStressSolver Interface

The stress solver is created using the `ExtStressSolver::create()` function, which takes an `NvBlastFamily` and `ExtStressSolverSettings`. [blast/include/extensions/stress/NvBlastExtStressSolver.h:129-129]()

```mermaid
graph TD
    subgraph "Nv::Blast::ExtStressSolver"
        Create["static create()"]
        SetNodes["setAllNodesInfoFromLL()"]
        Update["update()"]
        Fracture["generateFractureCommands()"]
    end
    
    subgraph "Data Entities"
        Family["NvBlastFamily"]
        Settings["ExtStressSolverSettings"]
        Commands["NvBlastFractureBuffers"]
    end
    
    Family --> Create
    Settings --> Create
    Create --> SetNodes
    SetNodes --> Update
    Update --> Fracture
    Fracture --> Commands
```

### Stress Limits
Stress on bonds is calculated using compression/tension (parallel to normal) and shear (perpendicular to normal) components. [blast/include/extensions/stress/NvBlastExtStressSolver.h:46-48]()

The `ExtStressSolverSettings` structure defines thresholds:
- **Elastic Limits**: Below these pressures, no damage is done to bonds. [blast/include/extensions/stress/NvBlastExtStressSolver.h:64-68]()
- **Fatal Limits**: Above these pressures, the bond is immediately broken. [blast/include/extensions/stress/NvBlastExtStressSolver.h:65-69]()

**Sources:** [blast/include/extensions/stress/NvBlastExtStressSolver.h:58-83](), [blast/include/extensions/stress/NvBlastExtStressSolver.h:102-115]()

---

## Damage Shaders

Damage shaders provide geometric methods for applying damage to bonds within actors.

### Radial Damage
`NvBlastExtRadialDamageDesc` defines a damage origin, inner `minRadius`, and outer `maxRadius`. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:129-135]()
- **Falloff Shader**: Damage magnitude decreases between min and max radius. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:144-145]()
- **Cutter Shader**: Uniform damage within the radius. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:146-147]()

### Capsule and Segment Damage
`NvBlastExtCapsuleRadialDamageDesc` defines damage along a line segment between two points (`position0`, `position1`). [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:157-164]()

### Impact Spread Shaders
Simulates damage propagating from an impact point through the graph.
- **Linear Falloff**: Damage reduces linearly based on graph distance. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:203-204]()
- **Radial Falloff**: Damage follows a radial distribution from the impact. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:205-206]()

**Sources:** [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:129-210]()

---

## Damage Shader Acceleration Structure

To optimize performance, `NvBlastExtDamageAccelerator` provides spatial query acceleration for damage shaders.

### API Usage
1. **Create**: `NvBlastExtDamageAcceleratorCreate(asset, type)` creates the structure. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:55-55]()
2. **Execute**: Pass the accelerator via `NvBlastExtProgramParams` to the shader function. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:75-83]()
3. **Debug**: Use `fillDebugRender()` to visualize the acceleration structure. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:52-52]()

**Sources:** [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:47-55](), [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:75-83]()

---

## Stress-Damage Integration Workflow

The complete workflow integrates both stress calculations and damage application to determine when actors split.

```mermaid
graph TD
    Start["Simulation Frame Start"]
    
    subgraph "Nv::Blast::ExtStressSolver Loop"
        AddForce["addForce() / addGravity()"]
        StressUpdate["update()"]
        GetOverstressed["getOverstressedBondCount()"]
    end
    
    subgraph "Damage Shader Execution"
        Params["NvBlastExtProgramParams"]
        ShaderCall["NvBlastExtFalloffGraphShader()"]
    end
    
    subgraph "NvBlast Core"
        FractureCmds["NvBlastFractureBuffers"]
        ApplyFracture["NvBlastActorApplyFracture()"]
        SplitActor["NvBlastActorSplit()"]
    end
    
    Start --> AddForce
    AddForce --> StressUpdate
    StressUpdate --> GetOverstressed
    
    Start --> Params
    Params --> ShaderCall
    
    GetOverstressed --> FractureCmds
    ShaderCall --> FractureCmds
    
    FractureCmds --> ApplyFracture
    ApplyFracture --> SplitActor
```

### Key Functions in Workflow

| Function | Description |
|----------|-------------|
| `ExtStressSolver::update()` | Calculates bond forces from accelerations. [blast/include/extensions/stress/NvBlastExtStressSolver.h:184-184]() |
| `ExtStressSolver::generateFractureCommands()` | Fills buffers with bonds that failed stress limits. [blast/include/extensions/stress/NvBlastExtStressSolver.h:208-208]() |
| `NvBlastExtFalloffGraphShader()` | Applies radial damage to the graph. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:144-144]() |

**Sources:** [blast/include/extensions/stress/NvBlastExtStressSolver.h:102-115](), [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:144-147]()

---

# Page: Serialization

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/serialization/NvBlastExtLlSerialization.h
- blast/include/extensions/serialization/NvBlastExtSerialization.h
- blast/include/extensions/serialization/NvBlastExtTkSerialization.h

</details>



## Purpose and Scope

This document covers the `NvBlastExtSerialization` extension, which provides universal asset and object serialization capabilities for the Blast SDK. The serialization system enables saving and loading of `NvBlastAsset`, `NvBlastFamily`, `TkAsset`, and `ExtPxAsset` objects to persistent storage using a modular, format-agnostic architecture based on Cap'n Proto.

For information about creating assets using authoring tools, see [Asset Authoring](#4). For details about the extension's API, see [Blast Extensions API](#5).

---

## Serialization System Overview

The `NvBlastExtSerialization` extension provides a modular serialization manager that handles multiple object types and file formats. The system uses a unified, extensible approach to replace deprecated legacy serialization methods.

### Key Features

| Feature | Description |
|---------|-------------|
| **Universal Format** | Single `.blast` file format for all object types |
| **Modular Architecture** | Pluggable serializers for different object types and formats |
| **Format Detection** | Automatic format detection via file headers using `peekHeader` |
| **Custom Allocators** | Support for user-defined memory management via `BufferProvider` |
| **Encoding Support** | Native support for Cap'n Proto binary and Raw binary encodings |

The serialization system uses **Cap'n Proto** binary encoding as the primary serialization format, providing efficient, schema-based serialization with forward and backward compatibility support.

**Sources:** [blast/include/extensions/serialization/NvBlastExtSerialization.h:44-143](), [blast/include/extensions/serialization/NvBlastExtSerialization.h:48-55]()

---

## Serialization Architecture

The `NvBlastExtSerialization` extension implements a manager-based architecture defined by the `ExtSerialization` class. It delegates serialization tasks to specialized serializer modules registered within the manager.

### Component Architecture

```mermaid
graph TD
    subgraph "Client Code"
        App["Application Code"]
    end
    
    subgraph "NvBlastExtSerialization Manager"
        SerMgr["ExtSerialization Interface"]
        HeaderProc["peekHeader / skipObject"]
        BufferProv["BufferProvider"]
    end
    
    subgraph "Serializer Modules (Internal Registry)"
        LLSer["Low-Level Serializer Set"]
        TkSer["Tk Serializer Set"]
    end
    
    subgraph "Code Entities"
        NvBlastAsset["NvBlastAsset (LLAS)"]
        NvBlastFamily["NvBlastFamily (LLFA)"]
        TkAsset["TkAsset (TKAS)"]
    end
    
    subgraph "Storage"
        BlastFile[".blast Files"]
    end
    
    App -->|"serializeIntoBuffer"| SerMgr
    App -->|"deserializeFromBuffer"| SerMgr
    SerMgr --> HeaderProc
    SerMgr --> BufferProv
    
    SerMgr -.->|"delegates to"| LLSer
    SerMgr -.->|"delegates to"| TkSer
    
    LLSer -->|"handles"| NvBlastAsset
    LLSer -->|"handles"| NvBlastFamily
    TkSer -->|"handles"| TkAsset
    
    SerMgr <-->|"I/O"| BlastFile
```

**Sources:** [blast/include/extensions/serialization/NvBlastExtSerialization.h:44-143](), [blast/include/extensions/serialization/NvBlastExtLlSerialization.h:56-63](), [blast/include/extensions/serialization/NvBlastExtTkSerialization.h:53-59]()

### Modular Serializer Loading

The serialization manager must be populated with serializers for each SDK layer. While Low-Level (LL) serializers are loaded by default, Toolkit (Tk) serializers must be explicitly registered.

| Loading Function | Target Manager | Layer |
|------------------|----------------|-------|
| `NvBlastExtLlSerializerLoadSet` | `ExtSerialization` | Low-Level (LL) |
| `NvBlastExtTkSerializerLoadSet` | `ExtSerialization` | Toolkit (Tk) |

**Note:** `NvBlastExtLlSerializerLoadSet` is called automatically when the manager is created via `NvBlastExtSerializationCreate`.

**Sources:** [blast/include/extensions/serialization/NvBlastExtLlSerialization.h:81-81](), [blast/include/extensions/serialization/NvBlastExtTkSerialization.h:74-74]()

---

## The ExtSerialization Interface

The core of the system is the `Nv::Blast::ExtSerialization` abstract class. It provides the primary API for managing encodings and processing buffers.

### Encoding and Object Identification

The system uses FourCC codes to identify both the encoding format and the object types stored within the buffers.

**Standard Encodings:**
- `CapnProtoBinary`: `NVBLAST_FOURCC('C', 'P', 'N', 'B')`
- `RawBinary`: `NVBLAST_FOURCC('R', 'A', 'W', ' ')`

**Standard Object Type IDs:**
| Object | FourCC Code | Identifier |
|--------|-------------|------------|
| `NvBlastAsset` | `LLAS` | `LlObjectTypeID::Asset` |
| `NvBlastFamily` | `LLFA` | `LlObjectTypeID::Family` |
| `TkAsset` | `TKAS` | `TkObjectTypeID::Asset` |

**Sources:** [blast/include/extensions/serialization/NvBlastExtSerialization.h:48-55](), [blast/include/extensions/serialization/NvBlastExtLlSerialization.h:56-63](), [blast/include/extensions/serialization/NvBlastExtTkSerialization.h:53-59]()

### Memory Management via BufferProvider

Clients can control how memory is allocated during the serialization process by implementing the `BufferProvider` interface and passing it to `setBufferProvider`.

```cpp
class BufferProvider
{
public:
    virtual void* requestBuffer(size_t size) = 0;
};
```

If no provider is set, the system defaults to `NVBLAST_ALLOC` defined in `NvBlastGlobals.h`.

**Sources:** [blast/include/extensions/serialization/NvBlastExtSerialization.h:58-62](), [blast/include/extensions/serialization/NvBlastExtSerialization.h:80-87]()

---

## Serialization Workflow

### Writing Objects to Buffers

The extension provides high-level utility wrappers for common objects, which internally call `serializeIntoBuffer`.

```mermaid
sequenceDiagram
    participant App as Application
    participant Wrapper as NvBlastExtSerialization Utility
    participant Manager as ExtSerialization Manager
    participant Provider as BufferProvider
    
    App->>Wrapper: NvBlastExtSerializationSerializeAssetIntoBuffer(asset)
    Wrapper->>Manager: serializeIntoBuffer(object, LLAS)
    Manager->>Provider: requestBuffer(calculatedSize)
    Provider-->>Manager: allocatedPointer
    Manager->>Manager: Encode data (Cap'n Proto)
    Manager-->>Wrapper: bytesWritten
    Wrapper-->>App: totalSize
```

**Key Functions:**
- `NvBlastExtSerializationSerializeAssetIntoBuffer`: Serializes `NvBlastAsset`.
- `NvBlastExtSerializationSerializeFamilyIntoBuffer`: Serializes `NvBlastFamily`.
- `NvBlastExtSerializationSerializeTkAssetIntoBuffer`: Serializes `TkAsset`.

**Sources:** [blast/include/extensions/serialization/NvBlastExtLlSerialization.h:98-98](), [blast/include/extensions/serialization/NvBlastExtLlSerialization.h:115-115](), [blast/include/extensions/serialization/NvBlastExtTkSerialization.h:91-91]()

### Reading and Deserializing

The manager provides a "peek" mechanism to inspect buffer contents before committing to a full deserialization.

| Function | Purpose |
|----------|---------|
| `peekHeader` | Reads FourCC IDs and data size from the buffer header. |
| `skipObject` | Advances the buffer pointer past the current object. |
| `deserializeFromBuffer` | Reconstructs the C++ object from the binary payload. |

**Sources:** [blast/include/extensions/serialization/NvBlastExtSerialization.h:98-98](), [blast/include/extensions/serialization/NvBlastExtSerialization.h:108-108](), [blast/include/extensions/serialization/NvBlastExtSerialization.h:120-120]()

---

## Implementation Details

### Low-Level (LL) Serialization
The LL serializers handle the core destruction data structures.
- **File:** `NvBlastExtLlSerialization.h`
- **Supported IDs:** `Asset` (LLAS), `Family` (LLFA)
- **Automatic Loading:** Yes, via `NvBlastExtSerializationCreate`.

**Sources:** [blast/include/extensions/serialization/NvBlastExtLlSerialization.h:27-43](), [blast/include/extensions/serialization/NvBlastExtLlSerialization.h:56-63]()

### Toolkit (Tk) Serialization
The Tk serializers handle high-level framework objects.
- **File:** `NvBlastExtTkSerialization.h`
- **Supported IDs:** `Asset` (TKAS)
- **Explicit Loading Required:** Yes, via `NvBlastExtTkSerializerLoadSet`.

**Sources:** [blast/include/extensions/serialization/NvBlastExtTkSerialization.h:27-38](), [blast/include/extensions/serialization/NvBlastExtTkSerialization.h:74-74]()

### Universal Header Format
The system uses a standardized header that allows the `ExtSerialization` manager to route data to the correct internal serializer. This header contains:
1. **Encoding ID**: Identifies the format (e.g., `CPNB`).
2. **Object Type ID**: Identifies the content (e.g., `LLAS`).
3. **Data Size**: Size of the payload excluding the header.

**Sources:** [blast/include/extensions/serialization/NvBlastExtSerialization.h:98-98]()

---

# Page: Asset Authoring

# Asset Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoring/NvBlastExtAuthoring.h
- blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h
- blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h

</details>



This document covers the Blast SDK authoring tools, which provide the content creation pipeline for generating destructible assets. The authoring tools enable artists and developers to take input meshes and fracture them into destructible chunks with appropriate collision geometry and bonds.

## Overview

The Blast authoring tools provide a comprehensive pipeline for creating destructible assets from input geometry. The authoring system transforms static meshes into fractured chunks with collision hulls and connectivity bonds, ultimately producing `NvBlastAsset` objects ready for runtime simulation.

The authoring pipeline follows this general flow:

```mermaid
graph TB
    INPUT["Input Mesh"] --> MESH["Mesh Creation<br/>NvBlastExtAuthoringCreateMesh()"]
    MESH --> PATTERN["Pattern Generation<br/>VoronoiSitesGenerator<br/>CutoutSet<br/>PatternGenerator"]
    PATTERN --> FRACTURE["Fracture Processing<br/>FractureTool"]
    FRACTURE --> BONDS["Bond Generation<br/>BlastBondGenerator"]
    BONDS --> COLLISION["Collision Building<br/>ConvexMeshBuilder"]
    COLLISION --> RESULT["AuthoringResult<br/>NvBlastAsset + Geometry"]
    
    MESH --> CLEAN["Mesh Cleaning<br/>MeshCleaner"]
    CLEAN --> FRACTURE
    
    ACCEL["Spatial Acceleration<br/>GridAccelerator<br/>SweepingAccelerator<br/>BBoxBasedAccelerator"] --> FRACTURE
    BOOLEAN["Boolean Operations<br/>BooleanTool"] --> FRACTURE
```

Sources: [blast/include/extensions/authoring/NvBlastExtAuthoring.h:57-160](), [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:143-146]()

## Core Authoring Components

The authoring system is built around several key factory functions and tool classes defined in the `NvBlastExtAuthoring` extension. These components bridge the gap between raw geometric data and the structured `NvBlastAsset`.

```mermaid
graph TB
    subgraph "Factory Functions (NvBlastExtAuthoring.h)"
        F1["NvBlastExtAuthoringCreateMesh()"]
        F2["NvBlastExtAuthoringCreateFractureTool()"]
        F3["NvBlastExtAuthoringCreateBondGenerator()"]
        F4["NvBlastExtAuthoringCreateVoronoiSitesGenerator()"]
        F5["NvBlastExtAuthoringCreateCutoutSet()"]
        F6["NvBlastExtAuthoringCreateMeshCleaner()"]
        F7["NvBlastExtAuthoringCreateBooleanTool()"]
    end
    
    subgraph "Core Classes (Code Entity Space)"
        MESH["Nv::Blast::Mesh"]
        FTOOL["Nv::Blast::FractureTool"]
        BONDGEN["Nv::Blast::BlastBondGenerator"]
        VGEN["Nv::Blast::VoronoiSitesGenerator"]
        CUTSET["Nv::Blast::CutoutSet"]
        CLEANER["Nv::Blast::MeshCleaner"]
        BOOL["Nv::Blast::BooleanTool"]
    end
    
    F1 --> MESH
    F2 --> FTOOL
    F3 --> BONDGEN
    F4 --> VGEN
    F5 --> CUTSET
    F6 --> CLEANER
    F7 --> BOOL
    
    MESH -.-> FTOOL
    VGEN -.-> FTOOL
    CUTSET -.-> FTOOL
```

Sources: [blast/include/extensions/authoring/NvBlastExtAuthoring.h:70-152](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:306-332]()

---

## [Mesh Processing](#4.1)
The pipeline begins with converting raw vertex/index data into an `Nv::Blast::Mesh` object. This process includes handling vertex positions, normals, and UVs [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:69-76](). To ensure stable fracturing, the `Nv::Blast::MeshCleaner` can be used to repair geometry.

For details, see [Mesh Processing](#4.1).

## [Fracture Methods](#4.2)
The `Nv::Blast::FractureTool` is the central class for performing geometric splits [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:237-240](). It supports various methods:
*   **Voronoi**: Uses `Nv::Blast::VoronoiSitesGenerator` to create cellular patterns [blast/include/extensions/authoring/NvBlastExtAuthoring.h:115-116]().
*   **Slicing**: Uses `SlicingConfiguration` for planar cuts [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:159-180]().
*   **Cutout**: Uses `CutoutSet` to project 2D bitmap patterns into 3D space [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:185-226]().

For details, see [Fracture Methods](#4.2).

## [Bond Generation](#4.3)
Once a mesh is fractured into chunks, the `Nv::Blast::BlastBondGenerator` calculates the connectivity between them [blast/include/extensions/authoring/NvBlastExtAuthoring.h:152](). It creates `NvBlastBondDesc` structures which define how chunks are physically attached at runtime.

For details, see [Bond Generation](#4.3).

## [Collision Geometry](#4.4)
For physics simulation, each chunk needs a simplified collision representation. The `Nv::Blast::ConvexMeshBuilder` generates collision hulls [blast/include/extensions/authoring/NvBlastExtAuthoring.h:152](). Configuration is handled via `ConvexDecompositionParams`, controlling hull count and vertex limits [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:197-206]().

For details, see [Collision Geometry](#4.4).

## [Spatial Acceleration](#4.5)
Authoring operations like boolean intersections and fracture site searching are computationally expensive. The system utilizes `Nv::Blast::SpatialAccelerator` implementations to optimize these tasks.

```mermaid
graph LR
    subgraph "Spatial Acceleration Entities"
        SGRID["Nv::Blast::SpatialGrid"]
        GACC["Nv::Blast::GridAccelerator"]
        SACC["Nv::Blast::SweepingAccelerator"]
        BACC["Nv::Blast::BBoxAccelerator"]
    end
    
    FTOOL["Nv::Blast::FractureTool"] -- "Uses" --> SGRID
    FTOOL -- "Uses" --> GACC
```

For details, see [Spatial Acceleration](#4.5).

Sources: [blast/include/extensions/authoring/NvBlastExtAuthoring.h:306-325](), [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:41]()

---

# Page: Mesh Processing

# Mesh Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h
- blast/include/extensions/authoring/NvBlastExtAuthoringMeshCleaner.h
- blast/include/extensions/authoringCommon/NvBlastExtAuthoringMesh.h

</details>



## Purpose and Scope

Mesh Processing provides the foundational mesh manipulation capabilities required before fracturing destructible assets in the Blast SDK. This system handles mesh representation, cleaning to prepare geometry for fracturing, and boolean operations for combining or subtracting mesh geometry. These operations ensure that source geometry meets the topological requirements of the fracture tools and bond generation systems.

The core requirements for successful fracturing include:
1. The mesh should be closed (watertight). [[blast/include/extensions/authoring/NvBlastExtAuthoringMeshCleaner.h:38-38]()]
2. There should be no self-intersections or open-edges. [[blast/include/extensions/authoring/NvBlastExtAuthoringMeshCleaner.h:39-39]()]

---

## Mesh Representation

The `Nv::Blast::Mesh` class is the primary data structure for internal polygonal geometry representation. It manages the lifecycle and access to vertex, edge, and facet data.

### Mesh Data Structure

```mermaid
graph TD
    subgraph "Nv::Blast::Mesh (Interface)"
        M_isValid["isValid()"]
        M_release["release()"]
        M_getVol["getMeshVolumeAndCentroid()"]
    end

    subgraph "Geometry Data"
        Vertex["Vertex Array<br/>(p, n, uv)"]
        Edge["Edge Array<br/>(v0, v1)"]
        Facet["Facet Array<br/>(userData, bbox)"]
    end

    M_isValid -.-> Vertex
    M_isValid -.-> Edge
    M_isValid -.-> Facet

    subgraph "Nv::Blast::Vertex"
        V_p["p: NvcVec3"]
        V_n["n: NvcVec3"]
        V_uv["uv: NvcVec2"]
    end

    subgraph "Nv::Blast::Facet"
        F_id["materialId: int32_t"]
        F_sm["smoothingGroup: int32_t"]
    end

    Vertex --- Nv::Blast::Vertex
    Facet --- Nv::Blast::Facet
```
**Diagram: Mesh Data Entity Mapping**

### Key Mesh Methods
*   **Memory Management**: Meshes must be manually freed using `release()`. [[blast/include/extensions/authoringCommon/NvBlastExtAuthoringMesh.h:53-53]()]
*   **Accessors**: Provides both read-only and writable pointers to internal buffers via `getVertices()`, `getEdges()`, and `getFacetsBuffer()`. [[blast/include/extensions/authoringCommon/NvBlastExtAuthoringMesh.h:63-89]()]
*   **Physical Properties**: `getMeshVolumeAndCentroid()` calculates the volume and center of mass, assuming outward-facing normals and no holes. [[blast/include/extensions/authoringCommon/NvBlastExtAuthoringMesh.h:149-149]()]
*   **Metadata**: Supports per-facet material IDs and smoothing groups. [[blast/include/extensions/authoringCommon/NvBlastExtAuthoringMesh.h:129-139]()]

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringMesh.h:44-161]()

---

## Mesh Cleaning

The `Nv::Blast::MeshCleaner` utility is designed to transform "dirty" input geometry (with self-intersections or internal open edges) into a solid, manifold mesh suitable for the `FractureTool`.

### Cleaning Process
The cleaner attempts to track the outer hull of the input geometry to create a solid volume. During this process, any internal cavities present in the source mesh are removed to ensure the resulting output is a single solid shell. [[blast/include/extensions/authoring/NvBlastExtAuthoringMeshCleaner.h:43-45]()]

| Function | Description |
|----------|-------------|
| `cleanMesh(const Mesh* mesh)` | Takes a source mesh and returns a new cleaned `Mesh*` or `nullptr` if the operation fails. [[blast/include/extensions/authoring/NvBlastExtAuthoringMeshCleaner.h:64-64]()]
| `release()` | Disposes of the `MeshCleaner` instance. [[blast/include/extensions/authoring/NvBlastExtAuthoringMeshCleaner.h:66-66]()]

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringMeshCleaner.h:54-67]()

---

## Boolean Operations

The `Nv::Blast::BooleanTool` performs constructive solid geometry (CSG) operations. This is critical for fracturing, as it allows the system to calculate the intersection or difference between a source mesh and a cutting volume.

### BooleanTool API Structure

```mermaid
graph LR
    subgraph "BooleanTool Class"
        Perform["performBoolean()"]
        PointIn["pointInMesh()"]
    end

    subgraph "Operation Types (Op)"
        Intersection["Intersection"]
        Union["Union"]
        Difference["Difference"]
    end

    subgraph "Acceleration"
        SA["SpatialAccelerator"]
    end

    Perform --> Intersection
    Perform --> Union
    Perform --> Difference
    Perform -.-> SA
```
**Diagram: Boolean Operation Flow**

### Supported Operations
The `BooleanTool::Op` enum defines the available logic:
*   **Intersection**: Keeps only the volume shared by both meshes. [[blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:64-64]()]
*   **Union**: Merges the volumes of both meshes. [[blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:65-65]()]
*   **Difference**: Subtracts the volume of Mesh B from Mesh A. [[blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:66-66]()]

### Performance and Spatial Acceleration
The `performBoolean` function accepts optional `SpatialAccelerator` pointers for both input meshes. [[blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:78-78]()] Using an accelerator (such as a `SpatialGrid` or `BBoxAccelerator`) significantly speeds up the triangle-triangle intersection tests required for the boolean operation.

### Point Testing
The `pointInMesh` method provides a utility to determine if a specific `NvcVec3` coordinate is contained within the volume of a closed mesh. [[blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:87-87]()]

### Requirements and Limitations
*   **Closed Meshes**: The tool only supports closed meshes. [[blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:47-47]()]
*   **Holes**: Input meshes with holes (non-watertight) can lead to unexpected behavior, such as holes in the resulting geometry. [[blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:47-47]()]

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:49-88]()

---

## Integration with Authoring Pipeline

Mesh processing acts as a bridge between raw geometric data and the `FractureTool`.

1.  **Creation**: Use factory functions (documented in `NvBlastExtAuthoring.h`) to create an initial `Nv::Blast::Mesh`.
2.  **Cleaning**: If the source mesh has self-intersections or is not watertight, pass it through `MeshCleaner::cleanMesh()`. [[blast/include/extensions/authoring/NvBlastExtAuthoringMeshCleaner.h:64-64]()]
3.  **Boolean Refinement**: Use `BooleanTool` if the asset requires complex shaping (e.g., subtracting a window frame from a wall). [[blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:78-78]()]
4.  **Analysis**: Use `getMeshVolumeAndCentroid()` to calculate physical properties for the destruction simulation. [[blast/include/extensions/authoringCommon/NvBlastExtAuthoringMesh.h:149-149]()]

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringMesh.h:44-161](), [blast/include/extensions/authoring/NvBlastExtAuthoringMeshCleaner.h:31-71](), [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:31-93]()

---

# Page: Fracture Methods

# Fracture Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h
- blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h
- blast/include/extensions/authoringCommon/NvBlastExtAuthoringPatternGenerator.h

</details>



This page documents the different fracturing techniques available in the `NvBlastExtAuthoring` extension for creating destructible geometry. It covers the `FractureTool` API and the primary fracture methods: Voronoi-based, cutout-based, pattern generation, and slicing.

## Overview

The Blast SDK provides multiple fracturing algorithms to create destructible geometry from source meshes. All fracture methods are accessed through the `FractureTool` interface, which maintains a hierarchical chunk structure and applies fracture operations to progressively subdivide the geometry.

### Fracture System Architecture

The following diagram maps the high-level fracture concepts to their corresponding code entities within the `NvBlastExtAuthoring` extension.

```mermaid
graph TD
    subgraph "Authoring Entry Points"
        CreateTool["NvBlastExtAuthoringCreateFractureTool()"]
        ProcessFracture["NvBlastExtAuthoringProcessFracture()"]
    end

    subgraph "Core Entity: FractureTool"
        FT["Nv::Blast::FractureTool"]
        ChunkInfo["Nv::Blast::ChunkInfo"]
        TransformST["Nv::Blast::TransformST"]
    end

    subgraph "Fracture Implementations"
        Voronoi["voronoiFracturing()"]
        Slicing["slicing()"]
        Cutout["cutout()"]
        Cut["cut()"]
    end

    subgraph "Configuration & Input"
        VoronoiGen["Nv::Blast::VoronoiSitesGenerator"]
        CutoutSet["Nv::Blast::CutoutSet"]
        SlicingConfig["Nv::Blast::SlicingConfiguration"]
        NoiseConfig["Nv::Blast::NoiseConfiguration"]
    end

    CreateTool --> FT
    FT -- "manages" --> ChunkInfo
    ChunkInfo -- "uses" --> TransformST
    
    FT -- "executes" --> Voronoi
    FT -- "executes" --> Slicing
    FT -- "executes" --> Cutout
    FT -- "executes" --> Cut

    VoronoiGen -- "provides sites to" --> Voronoi
    CutoutSet -- "provides loops to" --> Cutout
    SlicingConfig -- "configures" --> Slicing
    NoiseConfig -- "adds detail to" --> SlicingConfig
    
    FT --> ProcessFracture
```

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:231-300](), [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:49-112]()

## FractureTool Interface

The `FractureTool` is the central interface for all fracturing operations. It maintains the chunk hierarchy throughout the fracture process. Chunks are represented by the `ChunkInfo` struct [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:67-101]().

### Chunk Data Management
Chunks with a `parentChunkId` of -1 are considered source meshes [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:65-67](). Each chunk tracks:
*   **TransformST**: A transform used for chunk scaling (uniform scale and translation) [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:49-62]().
*   **Mesh Data**: The geometric representation of the chunk [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:85-85]().
*   **Hierarchy State**: `parentChunkId`, `chunkId`, and flags such as `isLeaf` or `isChanged` [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:93-97]().

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:49-112]()

## Voronoi Fracturing

Voronoi fracturing divides geometry using Voronoi cells generated from a set of seed points. This method creates natural-looking irregular fracture patterns.

### Voronoi Sites Generation
Before fracturing, sites must be generated. The `VoronoiSitesGenerator` interface provides methods to populate these points [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:231-278]().

| Method | Description |
|--------|-------------|
| `setBaseMesh()` | Sets the mesh used to constrain site generation [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:245-245](). |
| `generateInSphere()` | Generates sites uniformly within a spherical volume [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:255-255](). |
| `clusteredSitesGeneration()` | Generates clusters of sites for localized fracturing [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:271-271](). |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:231-278]()

## Cutout-Based Fracturing

Cutout fracturing projects 2D patterns onto 3D mesh surfaces. This is driven by the `CutoutSet` and `CutoutConfiguration`.

### CutoutSet Interface
A `CutoutSet` is typically created from a bitmap (e.g., a brick pattern). It represents 2D vertices forming closed loops [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:31-39]().

*   **Loops**: A single cutout can consist of multiple loops if forced to be convex [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:37-38]().
*   **Smoothing Groups**: The interface allows toggling smoothing groups for faces adjacent to specific vertices via `isCutoutVertexToggleSmoothingGroup()` [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:65-67]().
*   **Periodicity**: Supports tiled/periodic patterns [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:72-72]().

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:40-85]()

### Cutout Configuration
The `CutoutConfiguration` struct defines how the 2D `CutoutSet` is applied to the 3D volume [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:185-226]().

| Field | Description |
|-------|-------------|
| `transform` | Initial pattern position and orientation (default XY plane) [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:197-197](). |
| `scale` | Scale for the pattern; negative scale centers it on the chunk [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:203-204](). |
| `aperture` | Conic aperture in degrees; set to 0 for cylindrical cutouts [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:209-209](). |
| `noise` | `NoiseConfiguration` for surface displacement [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:225-225](). |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:185-226]()

## Pattern Generation

The `PatternGenerator` API allows for the procedural creation of fracture patterns [blast/include/extensions/authoringCommon/NvBlastExtAuthoringPatternGenerator.h:110-120]().

### Pattern Types and Descriptors
Patterns are defined by descriptors that inherit from `PatternDescriptor`, which includes an optional `RNG_CALLBACK` [blast/include/extensions/authoringCommon/NvBlastExtAuthoringPatternGenerator.h:42-47]().

| Descriptor | Purpose | Key Parameters |
|------------|---------|----------------|
| `UniformPatternDesc` | Uniformly distributed cells [blast/include/extensions/authoringCommon/NvBlastExtAuthoringPatternGenerator.h:49-58](). | `cellsCount`, `radiusMin/Max` |
| `BeamPatternDesc` | Patterns for beam-like structures [blast/include/extensions/authoringCommon/NvBlastExtAuthoringPatternGenerator.h:60-66](). | `cellsCount`, `radiusMin/Max` |
| `RegularRadialPatternDesc` | Radial "spiderweb" patterns [blast/include/extensions/authoringCommon/NvBlastExtAuthoringPatternGenerator.h:68-84](). | `radialSteps`, `angularSteps`, `aperture` |

The generator produces a `DamagePattern`, which contains the resulting cell meshes [blast/include/extensions/authoringCommon/NvBlastExtAuthoringPatternGenerator.h:87-108]().

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringPatternGenerator.h:40-120]()

## Slicing Fracturing

Slicing is configured via the `SlicingConfiguration` struct [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:159-180](). It allows for multi-axis subdivision with optional variations.

*   **Slices**: Define the number of cuts in X, Y, and Z directions [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:164-164]().
*   **Variations**: `offset_variations` and `angle_variations` (values in [0, 1]) add randomness to the slicing planes [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:169-174]().
*   **Noise**: Surface noise can be applied to the resulting faces using `NoiseConfiguration` [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:179-179]().

### Noise Configuration
`NoiseConfiguration` [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:131-154]() provides Perlin-style noise parameters:
*   **Amplitude**: Magnitude of the displacement [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:138-138]().
*   **Frequency**: Density of the noise [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:143-143]().
*   **Octave Number**: Detail level of the noise [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:148-148]().
*   **Sampling Interval**: Resolution of the surface grid used for noise calculation [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:153-153]().

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:131-180]()

---

# Page: Bond Generation

# Bond Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h

</details>



Bond generation is the process of creating connection definitions (bonds) between fractured chunks in a destructible asset. Bonds represent the interfaces where adjacent chunks touch and define how the asset will break apart during simulation. The bond generation system analyzes collision geometry or render mesh geometry to determine where chunks are connected, calculates bond properties (centroid, normal, area), and produces bond descriptors that can be used to create `NvBlastAsset` objects.

For information about using bonds in damage simulation, see [3.3 Stress and Damage Systems](). For the complete API reference, see [5.3 NvBlastExtAuthoringBondGenerator]().

## Purpose and Scope

This document covers:
- The two bond generation modes (EXACT and AVERAGE) [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:56-61]()
- The `BlastBondGenerator` interface and its methods [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:76-167]()
- Workflows for creating bonds from internally fractured meshes, between specific meshes, and from prefractured geometry [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:95-163]()
- Configuration options and their effects on bond quality [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:56-61]()

## Bond Generation Modes

The Blast SDK provides two distinct modes for generating bonds between chunks, configured through the `BondGenerationConfig` structure [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:56-61]().

| Mode | Description | Use Case |
|------|-------------|----------|
| **EXACT** | Searches for the actual common surface between chunks by analyzing mesh geometry [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:52]() | Best for internally fractured meshes where the cutting planes are known |
| **AVERAGE** | Approximates the interface by projecting chunks onto a midplane or computing intersections [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:53]() | Used for prefractured assets or when exact surface matching is not required |

### Mode Implementation Logic
The following diagram maps the logical flow of bond generation modes to the underlying configuration types.

**Bond Generation Logic Flow**
```mermaid
graph TD
    subgraph "EXACT Mode (BondGenMode::EXACT)"
        E1["Chunk A Geometry"]
        E2["Chunk B Geometry"]
        E3["Find Common Surface"]
        E4["Calculate Exact Interface"]
        E5["Bond with Precise Area/Normal"]
        
        E1 --> E3
        E2 --> E3
        E3 --> E4
        E4 --> E5
    end
    
    subgraph "AVERAGE Mode (BondGenMode::AVERAGE)"
        A1["Chunk A Geometry"]
        A2["Chunk B Geometry"]
        A3["Compute Midplane"]
        A4["Project/Intersect with Midplane"]
        A5["Check maxSeparation Threshold"]
        A6["Bond with Approximated Area/Normal"]
        
        A1 --> A3
        A2 --> A3
        A3 --> A4
        A4 --> A5
        A5 --> A6
    end
```
**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:51-61]()

### AVERAGE Mode Parameters
The `BondGenerationConfig` structure includes a `maxSeparation` parameter that applies specifically to `AVERAGE` mode [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:54-59](). This parameter defines the maximum distance between chunks and the midplane used in the decision whether to create a bond or if the chunks are considered too far from each other [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:54-55]().

## BlastBondGenerator Interface

The `BlastBondGenerator` class provides the core bond generation functionality [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:76-167](). It is created using the factory function `NvBlastExtAuthoringCreateBondGenerator` [blast/include/extensions/authoring/NvBlastExtAuthoring.h:152]().

**Generator Component Interaction**
```mermaid
graph LR
    User["User Code"]
    Factory["NvBlastExtAuthoringCreateBondGenerator"]
    Generator["BlastBondGenerator Instance"]
    Builder["ConvexMeshBuilder"]
    
    User -->|"calls"| Factory
    Builder -->|"required input"| Factory
    Factory -->|"returns"| Generator
    User -->|"calls methods on"| Generator
```
**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:76-167](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:152]()

### Key Methods

The `BlastBondGenerator` interface provides several primary methods for creating bonds depending on the input data source [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:95-163]().

**Method Dispatch and Output Types**
```mermaid
graph TD
    BBG["BlastBondGenerator"]
    
    M1["buildDescFromInternalFracture"]
    M2["createBondBetweenMeshes (2 meshes)"]
    M3["createBondBetweenMeshes (N meshes)"]
    M4["bondsFromPrefractured (geometry)"]
    M5["bondsFromPrefractured (collision hulls)"]
    
    BBG --> M1
    BBG --> M2
    BBG --> M3
    BBG --> M4
    BBG --> M5
    
    M1 -->|"Output"| BondDescs1["NvBlastBondDesc[] & NvBlastChunkDesc[]"]
    M2 -->|"Output"| BondDescs2["NvBlastBond"]
    M3 -->|"Output"| BondDescs3["NvBlastBondDesc[]"]
    M4 -->|"Output"| BondDescs4["NvBlastBondDesc[]"]
    M5 -->|"Output"| BondDescs5["NvBlastBondDesc[]"]
```
**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:95-163]()

## Bond Generation Methods

### From Internal Fracturing
The `buildDescFromInternalFracture` method creates bonds for meshes that have been fractured using the `FractureTool` [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:95-96](). This method is based on marking triangles during the fracture process, so it can only be used with internally fractured meshes [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:87]().

**Method Signature:**
```cpp
virtual int32_t buildDescFromInternalFracture(
    FractureTool* tool, 
    const bool* chunkIsSupport, 
    NvBlastBondDesc*& resultBondDescs, 
    NvBlastChunkDesc*& resultChunkDescriptors
) = 0;
```
[blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:95-96]()

| Parameter | Description |
|-----------|-------------|
| `tool` | `FractureTool` containing chunk representations; `finalizeFracturing()` must be called first [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:89]() |
| `chunkIsSupport` | Pointer to array of flags; if true, chunk is support. Size must equal chunk count in tool [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:90]() |
| `resultBondDescs` | Output pointer to array of created bond descriptors [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:91]() |
| `resultChunkDescriptors` | Output pointer to array of created chunk descriptors [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:92]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:87-96]()

### Between Specific Meshes
Two overloads allow bond creation between known pairs of meshes or sets of meshes:

#### Two Mesh Version
Creates a single bond description between two triangular meshes [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:100-110]():
```cpp
virtual int32_t createBondBetweenMeshes(
    uint32_t meshACount, const Triangle* meshA, 
    uint32_t meshBCount, const Triangle* meshB, 
    NvBlastBond& resultBond, BondGenerationConfig conf
) = 0;
```
[blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:109-110]()

#### Multiple Mesh Version
Creates bond descriptions between a number of meshes based on specified overlaps [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:113-128]():
```cpp
virtual int32_t createBondBetweenMeshes(
    uint32_t meshCount, const uint32_t* geometryOffset, const Triangle* geometry,
    uint32_t overlapsCount, const uint32_t* overlapsA, const uint32_t* overlapsB, 
    NvBlastBondDesc*& resultBond, BondGenerationConfig cfg
) = 0;
```
[blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:126-128]()

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:99-128]()

### From Prefractured Geometry
These methods handle meshes where bond connectivity is not predefined:

#### Triangle-Based Version
Analyzes triangle geometry to determine which chunks should be connected [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:132-146]():
```cpp
virtual int32_t bondsFromPrefractured(
    uint32_t meshCount, const uint32_t* geometryOffset, const Triangle* geometry,
    const bool* chunkIsSupport, NvBlastBondDesc*& resultBondDescs,
    BondGenerationConfig conf
) = 0;
```
[blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:144-146]()

#### Collision Hull Version
Uses existing collision hull data instead of triangle geometry [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:149-163](). This uses the same process as `bondsFromPrefractured` using `AVERAGE` mode but operates on existing collision data [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:150]().
```cpp
virtual int32_t bondsFromPrefractured(
    uint32_t meshCount, const uint32_t* convexHullOffset, const CollisionHull** chunkHulls,
    const bool* chunkIsSupport, const uint32_t* meshGroups, 
    NvBlastBondDesc*& resultBondDescs, float maxSeparation
) = 0;
```
[blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:162-163]()

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:131-163]()

## Bond Generation Workflow

### Standard Fracture-to-Asset Pipeline
The `NvBlastExtAuthoringProcessFracture` function integrates bond generation into the complete asset authoring pipeline [blast/include/extensions/authoring/NvBlastExtAuthoring.h:218-222]().

**Authoring Pipeline**
```mermaid
graph TD
    Start["Source Mesh"]
    FT["FractureTool"]
    Fracture["fracture/voronoi/slice/cutout"]
    Finalize["finalizeFracturing()"]
    BBG["BlastBondGenerator"]
    CMB["ConvexMeshBuilder"]
    Process["NvBlastExtAuthoringProcessFracture"]
    Result["AuthoringResult"]
    
    Start --> FT
    FT --> Fracture
    Fracture --> Finalize
    Finalize --> Process
    BBG --> Process
    CMB --> Process
    Process --> Result
    
    Result -->|"Asset"| Asset["NvBlastAsset"]
    Result -->|"Bonds"| Bonds["NvBlastBondDesc[]"]
```
**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:218-222]()

### Connecting Multiple Assets
The `NvBlastExtAuthoringFindAssetConnectingBonds` function analyzes collision hull proximity between multiple assets to create external bonds [blast/include/extensions/authoring/NvBlastExtAuthoring.h:292-295]().

**Multi-Asset Bonding**
```mermaid
graph TD
    Assets["Multiple NvBlastAssets"]
    Transforms["Scales/Rotations/Translations"]
    Hulls["CollisionHull Data"]
    Function["NvBlastExtAuthoringFindAssetConnectingBonds"]
    NewBonds["NvBlastExtAssetUtilsBondDesc[]"]
    
    Assets --> Function
    Transforms --> Function
    Hulls --> Function
    Function --> NewBonds
```
**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:292-295]()

## Configuration and Quality Considerations

### Choosing a Bond Generation Mode

**EXACT Mode** is recommended when:
- Meshes have been fractured internally using `FractureTool` [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:87]().
- Precise bond areas and normals are required for accurate stress calculations [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:52]().

**AVERAGE Mode** is recommended when:
- Working with prefractured assets from external sources [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:53]().
- Performance is critical and some approximation is acceptable.
- Collision hull data is already available [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:150]().

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:50-61]()

### Memory Management
All methods that return bond descriptor arrays allocate memory that the user must explicitly free using `NVBLAST_FREE` [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:88, 114, 133]().

```cpp
NvBlastBondDesc* bondDescs = nullptr;
NvBlastChunkDesc* chunkDescs = nullptr;
int32_t bondCount = bondGenerator->buildDescFromInternalFracture(tool, supportFlags, bondDescs, chunkDescs);

// ... process bonds ...

NVBLAST_FREE(bondDescs);  // Required cleanup
NVBLAST_FREE(chunkDescs); // Required cleanup
```
**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:88, 114, 133]()

## Supporting Types

### PlaneChunkIndexer
The `PlaneChunkIndexer` structure stores plane information associated with chunks during bond generation [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:64-69]():
```cpp
struct PlaneChunkIndexer
{
    int32_t chunkId;
    int32_t trId;
    NvcPlane plane;
};
```
[blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:64-69]()

### BondGenerationConfig Structure
The configuration structure for bond generation [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:56-61]():
```cpp
struct BondGenerationConfig
{
    enum BondGenMode { EXACT, AVERAGE };
    float maxSeparation;
    BondGenMode bondMode;
};
```
[blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:56-61]()

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:56-69]()

---

# Page: Collision Geometry

# Collision Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoringCommon/NvBlastExtAuthoringConvexMeshBuilder.h
- blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h

</details>



## Purpose and Scope

This document describes the collision geometry generation system in the Blast SDK authoring extension. Collision geometry consists of convex hulls that approximate fractured chunk shapes for physics simulation. This page covers the convex decomposition process, collision hull data structures, trimming, and transformation for physics simulation.

For information about how collision hulls are used in bond generation, see [Bond Generation](#4.3). For the complete API reference, see [NvBlastExtAuthoring](#5.2).

## Overview

Collision geometry in Blast SDK serves as the simplified physical representation of fractured chunks. While render meshes provide visual detail, collision hulls enable efficient physics simulation by representing chunk geometry as sets of convex shapes. The authoring system generates these hulls through convex decomposition algorithms and provides tools to manipulate, trim, and transform them.

```mermaid
graph TD
    RenderMesh["Render Mesh Geometry"]
    TriangleMesh["Triangle Array (Nv::Blast::Triangle)"]
    ConvexBuilder["Nv::Blast::ConvexMeshBuilder"]
    DecompParams["Nv::Blast::ConvexDecompositionParams"]
    ConvexDecomp["Convex Decomposition Algorithm"]
    CollisionHulls["Nv::Blast::CollisionHull**"]
    TrimOperation["NvBlastExtAuthoringTrimCollisionGeometry"]
    TransformOp["Transform Operations"]
    PhysicsSim["Physics Simulation"]
    BondGen["Bond Generation"]
    
    RenderMesh --> TriangleMesh
    TriangleMesh --> ConvexBuilder
    DecompParams --> ConvexBuilder
    ConvexBuilder --> ConvexDecomp
    ConvexDecomp --> CollisionHulls
    CollisionHulls --> TrimOperation
    TrimOperation --> TransformOp
    TransformOp --> PhysicsSim
    CollisionHulls --> BondGen
```

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringConvexMeshBuilder.h:48-49](), [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:197-206](), [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:135-143]()

## Convex Decomposition Process

Convex decomposition transforms complex mesh geometry into a collection of convex hulls. The process takes triangle mesh data and decomposes it into simpler convex shapes suitable for physics engines.

### ConvexDecompositionParams

The `ConvexDecompositionParams` structure controls the behavior of the convex decomposition algorithm. These parameters balance between accuracy (more hulls, better fit) and performance (fewer hulls, faster simulation).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `maximumNumberOfHulls` | `uint32_t` | 8 | Max hulls per chunk. If 1, decomposition is disabled. |
| `maximumNumberOfVerticesPerHull` | `uint32_t` | 64 | Max triangles per convex hull (range 4-1024). |
| `voxelGridResolution` | `uint32_t` | 1,000,000 | Voxel grid resolution (range 10k-16M). |
| `concavity` | `float` | 0.0025f | Controls accuracy (range 0-1). |

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:197-206]()

## ConvexMeshBuilder Interface

The `ConvexMeshBuilder` class manages the convex decomposition process and lifetime of collision hulls. It serves as a factory and manager for `CollisionHull` objects.

```mermaid
graph TD
    subgraph "ConvexMeshBuilder [Nv::Blast::ConvexMeshBuilder]"
        BuildHulls["buildCollisionGeometry()"]
        ReleaseHull["releaseCollisionHull()"]
        ReleaseBuilder["release()"]
    end
    
    subgraph "Data Entities"
        Hull["Nv::Blast::CollisionHull"]
        Vertices["NvcVec3* vertexData"]
    end
    
    Vertices --> BuildHulls
    BuildHulls --> Hull
    Hull --> ReleaseHull
```

**Key Functions:**
- `buildCollisionGeometry`: Creates a `CollisionHull` from an array of vertices. If convex hull generation fails, it falls back to a bounding box. [blast/include/extensions/authoringCommon/NvBlastExtAuthoringConvexMeshBuilder.h:63-63]()
- `releaseCollisionHull`: Releases memory for a specific hull. [blast/include/extensions/authoringCommon/NvBlastExtAuthoringConvexMeshBuilder.h:68-68]()
- `release`: Releases the builder instance itself. [blast/include/extensions/authoringCommon/NvBlastExtAuthoringConvexMeshBuilder.h:55-55]()

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringConvexMeshBuilder.h:48-69]()

## CollisionHull Data Structure

The `CollisionHull` represents a single convex hull. Each fractured chunk may have multiple collision hulls to approximate its shape.

### Data Layout

| Member | Type | Description |
|--------|------|-------------|
| `pointsCount` | `uint32_t` | Number of vertices in the hull. |
| `indicesCount` | `uint32_t` | Total number of indices in the index buffer. |
| `polygonDataCount` | `uint32_t` | Number of faces (polygons) in the hull. |
| `points` | `NvcVec3*` | Array of vertex positions. |
| `indices` | `uint32_t*` | Array of indices forming the polygons. |
| `polygonData` | `HullPolygon*` | Metadata for each face (plane, vertex count, index base). |

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:135-143](), [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:122-130]()

### Hull Storage in AuthoringResult

In the `AuthoringResult` structure produced by the authoring pipeline, collision hulls are organized per chunk:

- **`collisionHullOffset`**: Array containing `chunkCount + 1` elements. The first collision hull for chunk `i` is at `collisionHull[collisionHullOffset[i]]`. [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:178-182]()
- **`collisionHull`**: Raw array of pointers to `CollisionHull` objects for all chunks. [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:184-184]()

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:150-195]()

## Trimming and Transformation

### Trimming Collision Geometry
Fracturing with noisy slicing surfaces can produce overlapping collision hulls between adjacent chunks. Trimming resolves these intersections to prevent physics jittering. While the core data structures are defined in `authoringCommon`, the trimming logic is typically implemented in the authoring extension to remove overlaps while preserving chunk boundaries.

### Transforming Collision Hulls
Collision hulls must often be transformed (scaled, rotated, or translated) to match render mesh instances or world-space positions. 

```mermaid
graph LR
    subgraph "Geometry Transformation"
        Hull["Nv::Blast::CollisionHull"]
        HullPoly["Nv::Blast::HullPolygon"]
        Plane["Plane [float4]"]
        Points["Points [NvcVec3]"]
    end
    
    Transform["Transformation Logic"]
    
    Points --> Transform
    Plane --> Transform
    Transform --> Hull
```

When transforming a `CollisionHull`, both the vertex `points` and the `plane` equations in `HullPolygon` must be updated to maintain mathematical consistency for the physics engine.

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:122-143]()

## Integration with Authoring Result

The `AuthoringResult` structure aggregates all data generated during the fracture process, including the Blast asset, render geometry, and collision geometry.

```mermaid
graph TD
    AR["Nv::Blast::AuthoringResult"]
    Asset["NvBlastAsset*"]
    Geometry["Nv::Blast::Triangle* (Render Mesh)"]
    ColHulls["Nv::Blast::CollisionHull**"]
    Offsets["uint32_t* collisionHullOffset"]

    AR --> Asset
    AR --> Geometry
    AR --> ColHulls
    AR --> Offsets
```

**Key AuthoringResult Members:**
- `chunkCount`: Number of chunks in the asset. [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:152-152]()
- `geometry`: Raw array of `Triangle` structures for visual representation. [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:171-171]()
- `collisionHull`: Pointers to generated collision hulls. [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:184-184]()

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringTypes.h:150-195]()

---

# Page: Spatial Acceleration

# Spatial Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h

</details>



## Purpose and Scope

Spatial acceleration structures optimize geometric queries during the asset authoring process by organizing mesh data for efficient spatial lookups. This page documents the various accelerator implementations provided by the `NvBlastExtAuthoring` extension and explains the underlying `SpatialAccelerator` and `SpatialGrid` interfaces.

These structures are primarily used by the `BooleanTool`, `FractureTool`, and `MeshCleaner` to perform operations like point-in-mesh tests and facet intersection detection.

---

## Overview

The authoring pipeline performs numerous geometric queries when creating fractured assets, including point-in-mesh tests, nearest surface searches, and intersection calculations. Without spatial acceleration, these operations would require checking every triangle in the mesh, resulting in O(n) complexity per query.

The Blast SDK provides four spatial acceleration implementations through the `NvBlastExtAuthoring` API:

| Accelerator Type | Base Structure | Best For | Creation Function |
|-----------------|----------------|----------|-------------------|
| **SpatialGrid** | Uniform grid | Preprocessing, reusable queries | `NvBlastExtAuthoringCreateSpatialGrid` |
| **GridAccelerator** | Grid-based lookup | Multiple queries on same mesh | `NvBlastExtAuthoringCreateGridAccelerator` |
| **SweepingAccelerator** | Sweep algorithm | Single-pass operations | `NvBlastExtAuthoringCreateSweepingAccelerator` |
| **BBoxBasedAccelerator** | Bounding box grid | Balanced performance | `NvBlastExtAuthoringCreateBBoxBasedAccelerator` |

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:47-94](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:306-327]()

---

## Spatial Acceleration Architecture

The system is built around two primary interfaces defined in `NvBlastExtAuthoringAccelerator.h`: `SpatialAccelerator` and `SpatialGrid`.

```mermaid
classDiagram
    class SpatialAccelerator {
        <<Interface>>
        +setState(bounds)
        +setState(pos, ed, fc)
        +setState(point)
        +getNextFacet() int32_t
        +setPointCmpDirection(dir)
        +release()
    }
    class SpatialGrid {
        <<Interface>>
        +setMesh(m)
        +release()
    }
    class GridAccelerator {
    }
    class SweepingAccelerator {
    }
    class BBoxBasedAccelerator {
    }

    SpatialAccelerator <|-- GridAccelerator
    SpatialAccelerator <|-- SweepingAccelerator
    SpatialAccelerator <|-- BBoxBasedAccelerator
    SpatialGrid <.. GridAccelerator : uses
```

**Diagram: Spatial Acceleration Class Hierarchy**

The `SpatialAccelerator` interface is stateful. A consumer sets the query state (e.g., a point for containment testing or a facet for intersection testing) and then calls `getNextFacet()` iteratively until it returns `-1`.

### Interface Definition: SpatialAccelerator

The interface provides three ways to set the search state:
1. **Bounding Box**: Find all facets potentially intersecting a volume [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:57-57]().
2. **Facet**: Find all facets potentially intersecting a specific mesh facet [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:65-65]().
3. **Point**: Find all facets that could "cover" a point (used for point-in-mesh parity tests) [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:70-70]().

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:47-83]()

---

## SpatialGrid

The `SpatialGrid` divides the mesh's bounding volume into a uniform 3D grid of cells. Each cell stores references to mesh elements (vertices, edges, facets) that intersect it.

### Creation and Initialization
A `SpatialGrid` is created via the authoring extension and must be associated with a `Mesh` object.

```cpp
Nv::Blast::SpatialGrid* grid = NvBlastExtAuthoringCreateSpatialGrid(resolution, mesh);
// Or manually set/change mesh
grid->setMesh(mesh);
```

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:88-94](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:303-306]()

---

## Accelerator Implementations

### GridAccelerator
The `GridAccelerator` wraps a `SpatialGrid` to provide the `SpatialAccelerator` interface. It is optimal when the same mesh undergoes multiple fracture operations, as the grid structure is reused across queries.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:309-312]()

### SweepingAccelerator
The `SweepingAccelerator` uses a sweep-line algorithm. It does not pre-compute a full spatial subdivision, making it faster to initialize but slower for individual queries compared to grid-based approaches. It is best suited for single-pass operations.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:315-318]()

### BBoxBasedAccelerator
The `BBoxBasedAccelerator` combines bounding box hierarchies with grid-based lookup. It provides a balance between the grid's query speed and the sweeping accelerator's memory efficiency. It uses a default resolution of 10 if not specified.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:321-326]()

---

## Integration and Data Flow

The following diagram illustrates how the `BooleanTool` and `FractureTool` interact with these accelerators to optimize geometric operations.

```mermaid
sequenceDiagram
    participant Tool as "BooleanTool / FractureTool"
    participant Accel as "SpatialAccelerator"
    participant Mesh as "Mesh Data"

    Tool->>Accel: setState(Vertex* pos, Edge* ed, Facet& fc)
    Note over Accel: Filter potential candidates
    loop Until getNextFacet returns -1
        Tool->>Accel: getNextFacet()
        Accel-->>Tool: facetIndex
        Tool->>Mesh: Perform narrow-phase intersection(facetIndex)
    end
```

**Diagram: Accelerator Query Workflow**

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:65-75]()

---

## Memory Management

All spatial acceleration structures are created through factory functions and must be explicitly released by the caller using the `release()` method.

```cpp
// Create accelerator
Nv::Blast::SpatialAccelerator* accel = NvBlastExtAuthoringCreateSweepingAccelerator(mesh);

// ... use accelerator ...

// Release when done
accel->release();
```

For `GridAccelerator`, the caller must manage the lifetime of the underlying `SpatialGrid` as well.

**Sources:** [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:80-80](), [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:93-93]()

---

## Performance Considerations

### Resolution Selection

For grid-based accelerators (`SpatialGrid`, `BBoxBasedAccelerator`), the resolution parameter significantly impacts performance:

| Resolution | Complexity | Use Case |
|-----------|------------|----------|
| **Low (5-10)** | Low Memory | Coarse meshes or memory-constrained environments. |
| **Medium (10-20)** | Balanced | General purpose authoring (Default for BBox is 10). |
| **High (50+)** | High Memory | High-detail meshes with complex intersection requirements. |

### Accelerator Selection Guide

*   **Use `GridAccelerator`** when: The mesh is processed multiple times (e.g., multiple fracture patterns). Setup cost is amortized.
*   **Use `SweepingAccelerator`** when: Performing a one-time operation or when memory is limited.
*   **Use `BBoxBasedAccelerator`** when: You need a reliable default that balances setup time and query performance.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:306-326]()

---

# Page: Blast Extensions API

# Blast Extensions API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/assetutils/NvBlastExtAssetUtils.h
- blast/include/extensions/authoring/NvBlastExtAuthoring.h
- blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h

</details>



## Purpose and Scope

The Blast Extensions API (BlastExt) provides specialized functionality built on top of the Blast low-level API and BlastTk toolkit. Extensions are modular libraries that handle specific tasks such as asset authoring, asset manipulation, serialization, stress simulation, and data export. This page provides an overview of the extension ecosystem and its architecture.

For detailed API documentation of individual extensions, see:
- [NvBlastExtAssetUtils](#5.1) — Asset manipulation and merging utilities
- [NvBlastExtAuthoring](#5.2) — Complete authoring pipeline API
- [NvBlastExtAuthoringBondGenerator](#5.3) — Bond generation between chunks
- [NvBlastExtAuthoringBooleanTool](#5.4) — Boolean operations on meshes
- [NvBlastExtAuthoringCutout](#5.5) — Cutout-based fracturing from bitmaps

For information about core Blast concepts, see [Core Concepts](#3.1). For serialization details, see [Serialization](#3.4).

---

## Extension Architecture

The Blast SDK implements a three-tier architecture where extensions sit alongside or above the BlastTk layer, providing specialized capabilities without adding complexity to the core libraries.

### Extension Layering Diagram

```mermaid
graph TD
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "Extension Layer - BlastExt"
        ExtAuth["NvBlastExtAuthoring"]
        ExtAsset["NvBlastExtAssetUtils"]
        ExtSer["NvBlastExtSerialization"]
        ExtStress["NvBlastExtStress"]
        ExtExport["NvBlastExtExporter"]
        ExtPx["NvBlastExtPx"]
    end
    
    subgraph "High-Level Toolkit"
        BlastTk["BlastTk Library"]
    end
    
    subgraph "Low-Level Core"
        LowLevel["Blast Low-Level API"]
        NvBlastAsset["NvBlastAsset"]
        NvBlastFamily["NvBlastFamily"]
    end
    
    App --> ExtAuth
    App --> ExtAsset
    App --> ExtSer
    App --> ExtStress
    App --> ExtExport
    App --> ExtPx
    
    ExtAuth --> LowLevel
    ExtAsset --> LowLevel
    ExtSer --> BlastTk
    ExtSer --> LowLevel
    ExtStress --> LowLevel
    ExtPx --> BlastTk
    ExtExport --> ExtAuth
    
    BlastTk --> LowLevel
    LowLevel --> NvBlastAsset
    LowLevel --> NvBlastFamily
```

**Sources:** [blast/docs/CHANGELOG.md:112-115](), [blast/docs/CHANGELOG.md:383-391](), [blast/docs/CHANGELOG.md:519-530]()

---

## Extension Overview

The BlastExt libraries are organized by functionality and major dependencies. The following table summarizes the available extensions:

| Extension | Purpose | Primary Dependencies | Key Use Cases |
|-----------|---------|---------------------|---------------|
| **NvBlastExtAssetUtils** | Asset manipulation and merging | Low-level API | Adding external bonds, merging multiple assets, transforming asset geometry |
| **NvBlastExtAuthoring** | Content creation pipeline | Low-level API, VHACD | Fracturing meshes, generating collision geometry, creating Blast assets |
| **NvBlastExtSerialization** | Universal serialization format | Cap'n Proto, BlastTk, Low-level | Saving/loading assets and families in .blast format |
| **NvBlastExtStress** | Physics-independent stress calculation | Low-level API | Computing bond forces and stress-based damage |
| **NvBlastExtExporter** | Collision data export | Authoring extension | Exporting collision hulls to JSON or FBX formats |
| **NvBlastExtPx** | PhysX integration | BlastTk, PhysX SDK | Creating PhysX rigid bodies from Blast actors |

**Sources:** [blast/docs/CHANGELOG.md:383-391](), [blast/docs/CHANGELOG.md:519-530]()

---

## Key Extension APIs

### NvBlastExtAssetUtils API Functions

The AssetUtils extension provides functions for manipulating `NvBlastAsset` structures without requiring a full authoring pipeline.

```mermaid
graph LR
    subgraph "NvBlastExtAssetUtils Functions"
        AddBonds["NvBlastExtAssetUtilsAddExternalBonds()"]
        CreateDesc["NvBlastExtAssetUtilsCreateDesc()"]
        MergeAssets["NvBlastExtAssetUtilsMergeAssets()"]
        TransformAsset["NvBlastExtAssetTransformInPlace()"]
    end
    
    subgraph "Input Data"
        OrigAsset["NvBlastAsset*"]
        BondData["NvBlastExtAssetUtilsBondDesc"]
        Transforms["Scale/Rotation/Translation"]
        MultiAssets["Multiple NvBlastAsset*"]
    end
    
    subgraph "Output Data"
        ModifiedAsset["Modified NvBlastAsset*"]
        AssetDesc["NvBlastAssetDesc"]
        MergedAsset["Merged NvBlastAsset*"]
    end
    
    OrigAsset --> AddBonds
    BondData --> AddBonds
    AddBonds --> ModifiedAsset
    
    OrigAsset --> CreateDesc
    CreateDesc --> AssetDesc
    
    MultiAssets --> MergeAssets
    BondData --> MergeAssets
    Transforms --> MergeAssets
    MergeAssets --> MergedAsset
    
    OrigAsset --> TransformAsset
    Transforms --> TransformAsset
    TransformAsset --> ModifiedAsset
```

**Sources:** [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:51-58](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:71-74](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:88](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:129-141](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:154-160]()

### NvBlastExtAuthoring API Functions

The Authoring extension provides the complete asset creation pipeline, from mesh input to fractured output.

```mermaid
graph TD
    subgraph "Mesh Creation Functions"
        CreateMesh["NvBlastExtAuthoringCreateMesh()"]
        CreateMeshTri["NvBlastExtAuthoringCreateMeshOnlyTriangles()"]
        CreateMeshFacets["NvBlastExtAuthoringCreateMeshFromFacets()"]
    end
    
    subgraph "Fracture Setup Functions"
        CreateVoronoi["NvBlastExtAuthoringCreateVoronoiSitesGenerator()"]
        CreateCutout["NvBlastExtAuthoringCreateCutoutSet()"]
        BuildCutout["NvBlastExtAuthoringBuildCutoutSet()"]
        CreateFractureTool["NvBlastExtAuthoringCreateFractureTool()"]
        CreatePattern["NvBlastExtAuthoringCreatePatternGenerator()"]
    end
    
    subgraph "Bond and Collision Functions"
        CreateBondGen["NvBlastExtAuthoringCreateBondGenerator()"]
        BuildConvex["NvBlastExtAuthoringBuildMeshConvexDecomposition()"]
        TrimCollision["NvBlastExtAuthoringTrimCollisionGeometry()"]
        TransformHull["NvBlastExtAuthoringTransformCollisionHullInPlace()"]
    end
    
    subgraph "Processing Functions"
        ProcessFracture["NvBlastExtAuthoringProcessFracture()"]
        UpdateGraphics["NvBlastExtAuthoringUpdateGraphicsMesh()"]
        BuildCollisionMeshes["NvBlastExtAuthoringBuildCollisionMeshes()"]
        FindConnectingBonds["NvBlastExtAuthoringFindAssetConnectingBonds()"]
    end
    
    subgraph "Utility Functions"
        CreateMeshCleaner["NvBlastExtAuthoringCreateMeshCleaner()"]
        CreateSpatialGrid["NvBlastExtAuthoringCreateSpatialGrid()"]
        CreateBoolTool["NvBlastExtAuthoringCreateBooleanTool()"]
    end
    
    CreateMesh --> CreateFractureTool
    CreateVoronoi --> CreateFractureTool
    CreateCutout --> BuildCutout
    BuildCutout --> CreateFractureTool
    CreatePattern --> CreateFractureTool
    
    CreateFractureTool --> ProcessFracture
    CreateBondGen --> ProcessFracture
    BuildConvex --> ProcessFracture
    ProcessFracture --> UpdateGraphics
    ProcessFracture --> BuildCollisionMeshes
```

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:70-106](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:115-146](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:152-223]()

---

## Extension Dependencies and External Libraries

Extensions have varying dependencies on external libraries and each other. Understanding these dependencies is important for build configuration and integration.

### Extension Dependency Graph

```mermaid
graph TD
    subgraph "External Libraries"
        PhysX["PhysX SDK"]
        CapnProto["Cap'n Proto"]
        VHACD["V-HACD Library"]
        Boost["Boost Multiprecision"]
    end
    
    subgraph "Blast Core"
        LowLevel["Blast Low-Level API"]
        BlastTk["BlastTk"]
    end
    
    subgraph "Blast Extensions"
        ExtAsset["NvBlastExtAssetUtils"]
        ExtAuth["NvBlastExtAuthoring"]
        ExtSer["NvBlastExtSerialization"]
        ExtStress["NvBlastExtStress"]
        ExtExport["NvBlastExtExporter"]
        ExtPx["NvBlastExtPx"]
    end
    
    PhysX --> ExtPx
    CapnProto --> ExtSer
    VHACD --> ExtAuth
    Boost --> ExtAuth
    
    LowLevel --> ExtAsset
    LowLevel --> ExtAuth
    LowLevel --> ExtStress
    LowLevel --> ExtSer
    
    BlastTk --> ExtSer
    BlastTk --> ExtPx
    
    ExtAuth --> ExtExport
    ExtAsset -.->|"Used by"| ExtAuth
```

**Sources:** [blast/docs/CHANGELOG.md:519-530](), [blast/docs/CHANGELOG.md:383-391]()

---

## Common API Patterns

### Memory Management

All extension functions that allocate memory use the allocator defined in `NvBlastGlobals`. Functions that return newly allocated data structures document this explicitly and require the user to free memory using `NVBLAST_FREE`.

**Example from NvBlastExtAssetUtils:**

[blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:80-87]() — `NvBlastExtAssetUtilsCreateDesc()` allocates chunk and bond descriptor arrays that must be freed by the user.

[blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:103-105]() — `NvBlastExtAssetUtilsMergeAssets()` allocates descriptor arrays that must be freed.

**Sources:** [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:80-88](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:103-106]()

### Object Lifecycle

Extensions that create objects (like `FractureTool`, `BlastBondGenerator`, `VoronoiSitesGenerator`) return pointers to interface classes. These objects must be explicitly released by calling their `release()` method.

**Examples:**
- [blast/include/extensions/authoring/NvBlastExtAuthoring.h:115-116]() — `NvBlastExtAuthoringCreateVoronoiSitesGenerator()` returns an object requiring `release()`
- [blast/include/extensions/authoring/NvBlastExtAuthoring.h:146]() — `NvBlastExtAuthoringCreateFractureTool()` returns an object requiring `release()`
- [blast/include/extensions/authoring/NvBlastExtAuthoring.h:152]() — `NvBlastExtAuthoringCreateBondGenerator()` returns an object requiring `release()`

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:108-152](), [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:84]()

### Transformation API Consistency

Functions that apply geometric transformations follow a consistent pattern: they accept optional pointers to scale (`NvcVec3`), rotation (`NvcQuat`), and translation (`NvcVec3`). If a pointer is NULL, that transformation is not applied.

**Examples:**
- [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:154-160]() — `NvBlastExtAssetTransformInPlace()`
- [blast/include/extensions/authoring/NvBlastExtAuthoring.h:187-194]() — `NvBlastExtAuthoringTransformCollisionHullInPlace()`

**Sources:** [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:154-160](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:187-205]()

---

## Extension Evolution

The extension system has evolved significantly since the initial Blast release. Key architectural changes include:

| Version | Changes |
|---------|---------|
| **1.0.0-alpha** | Initial extensions: AssetAuthoring, DataConverter, Materials, Physics Manager |
| **1.1.0** | New serialization system using Cap'n Proto, universal .blast format, world bonds support, ExtStress introduced |
| **1.1.5** | Extensions API refactored to eliminate PhysX types, using Nv types instead |
| **3.1.0** | Boolean tool and spatial accelerators exposed in public API |
| **4.0.0** | Fully integrated stress-damage system |
| **5.0.0** | Removed all PhysX dependencies from code outside ExtPx, replaced Px types with NvShared types |

**Sources:** [blast/docs/CHANGELOG.md:550-574](), [blast/docs/CHANGELOG.md:405-472](), [blast/docs/CHANGELOG.md:255-283](), [blast/docs/CHANGELOG.md:98-110](), [blast/docs/CHANGELOG.md:39-50]()

---

## Extension Function Categories

### Asset Manipulation Functions (NvBlastExtAssetUtils)

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `NvBlastExtAssetUtilsAddExternalBonds()` | Add bonds to external world/body | Asset, chunk indices, bond directions | New asset with added bonds |
| `NvBlastExtAssetUtilsCreateDesc()` | Create descriptor from asset | Asset | `NvBlastAssetDesc` |
| `NvBlastExtAssetUtilsMergeAssets()` | Merge multiple assets into one | Array of assets, transforms, bonds | Merged asset descriptor |
| `NvBlastExtAssetTransformInPlace()` | Transform asset geometry | Asset, scale, rotation, translation | Modified asset |

**Sources:** [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:51-161]()

### Authoring Pipeline Functions (NvBlastExtAuthoring)

| Category | Functions |
|----------|-----------|
| **Mesh Creation** | `NvBlastExtAuthoringCreateMesh()`, `NvBlastExtAuthoringCreateMeshOnlyTriangles()`, `NvBlastExtAuthoringCreateMeshFromFacets()` |
| **Fracture Setup** | `NvBlastExtAuthoringCreateVoronoiSitesGenerator()`, `NvBlastExtAuthoringCreateCutoutSet()`, `NvBlastExtAuthoringBuildCutoutSet()`, `NvBlastExtAuthoringCreateFractureTool()`, `NvBlastExtAuthoringCreatePatternGenerator()` |
| **Bond Generation** | `NvBlastExtAuthoringCreateBondGenerator()`, `NvBlastExtAuthoringFindAssetConnectingBonds()` |
| **Collision** | `NvBlastExtAuthoringBuildMeshConvexDecomposition()`, `NvBlastExtAuthoringTrimCollisionGeometry()`, `NvBlastExtAuthoringTransformCollisionHullInPlace()`, `NvBlastExtAuthoringTransformCollisionHull()` |
| **Processing** | `NvBlastExtAuthoringProcessFracture()`, `NvBlastExtAuthoringUpdateGraphicsMesh()`, `NvBlastExtAuthoringBuildCollisionMeshes()` |
| **Utilities** | `NvBlastExtAuthoringCreateMeshCleaner()`, `NvBlastExtAuthoringCreateSpatialGrid()`, `NvBlastExtAuthoringCreateBooleanTool()` |
| **Spatial Acceleration** | `NvBlastExtAuthoringCreateGridAccelerator()`, `NvBlastExtAuthoringCreateSweepingAccelerator()`, `NvBlastExtAuthoringCreateBBoxBasedAccelerator()` |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:70-333]()

---

## Using Extensions in Applications

### Basic Extension Usage Pattern

1. **Initialize Global Allocator**: Extensions use the allocator from `NvBlastGlobals`.
2. **Create Extension Objects**: Call factory functions (e.g., `NvBlastExtAuthoringCreateFractureTool`) to create extension objects.
3. **Process Data**: Call extension functions with appropriate parameters.
4. **Release Resources**: Call `release()` on extension objects (e.g., `FractureTool::release()`) and `NVBLAST_FREE` on allocated memory.
5. **Use Output**: Integrate results into application pipeline.

### Integration with Core Blast API

Extensions produce data structures compatible with the low-level Blast API:

```mermaid
graph LR
    subgraph "Extension Output"
        AuthResult["Nv::Blast::AuthoringResult"]
        AssetDesc["NvBlastAssetDesc"]
        ModAsset["Modified NvBlastAsset*"]
    end
    
    subgraph "Low-Level API Input"
        CreateAsset["NvBlastCreateAsset()"]
        CreateFamily["NvBlastAssetCreateFamily()"]
    end
    
    subgraph "Runtime Objects"
        Asset["NvBlastAsset*"]
        Family["NvBlastFamily*"]
        Actor["NvBlastActor*"]
    end
    
    AuthResult --> AssetDesc
    AssetDesc --> CreateAsset
    ModAsset --> CreateFamily
    CreateAsset --> Asset
    Asset --> CreateFamily
    CreateFamily --> Family
    Family --> Actor
```

**Sources:** [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:88](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:129]()

---

## Performance Considerations

### Spatial Acceleration Structures

The authoring extension provides multiple spatial acceleration implementations for different use cases:

| Accelerator Type | Function | Best Use Case |
|------------------|----------|---------------|
| **SpatialGrid** | `NvBlastExtAuthoringCreateSpatialGrid()` | Base grid structure for other accelerators |
| **GridAccelerator** | `NvBlastExtAuthoringCreateGridAccelerator()` | Uniform spatial queries |
| **SweepingAccelerator** | `NvBlastExtAuthoringCreateSweepingAccelerator()` | Ray/segment queries |
| **BBoxBasedAccelerator** | `NvBlastExtAuthoringCreateBBoxBasedAccelerator()` | Bounding box overlap tests |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:303-325](), [blast/docs/CHANGELOG.md:100-110]()

### Memory Allocation Patterns

Extensions that perform complex operations (like fracturing or asset merging) allocate temporary working memory internally. For optimal performance:
- Reuse extension objects across multiple operations.
- Pre-allocate output buffers when buffer sizes are known.
- Release resources promptly after use to avoid memory fragmentation.

**Sources:** [blast/docs/CHANGELOG.md:402](), [blast/docs/CHANGELOG.md:471-472]()

---

## Historical Notes

### Removed Extensions

The following extensions were present in earlier versions but have been removed:

- **ExtImport** (removed in v1.2.0): Previously used for APEX Destructible asset import.
- **DataConverter** (deprecated in v1.1.0): Replaced by universal serialization and LegacyConverter tool.
- **BlastTool** (removed in v1.2.0): Consolidated into authoring tools.
- **ApexImporter** (removed in v1.2.0): APEX dependency eliminated.

**Sources:** [blast/docs/CHANGELOG.md:240-246](), [blast/docs/CHANGELOG.md:411](), [blast/docs/CHANGELOG.md:345-351]()

### API Naming Evolution

- External bonds were previously called "world bonds" (deprecated in v1.4.1).
- `NVBLAST_API` macro renamed to `NV_C_API` in v5.0.0.
- Functions reorganized to use consistent naming: `NvBlast[ObjectName][Action]` pattern.

**Sources:** [blast/docs/CHANGELOG.md:234-238](), [blast/docs/CHANGELOG.md:48-50](), [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:60-61]()

---

# Page: NvBlastExtAssetUtils

# NvBlastExtAssetUtils

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/assetutils/NvBlastExtAssetUtils.h

</details>



The **NvBlastExtAssetUtils** extension provides utilities for manipulating and transforming `NvBlastAsset` objects at the descriptor level. This extension is part of the BlastExt layer and offers functions for adding external bonds, merging multiple assets, creating descriptors from existing assets, and applying geometric transformations.

This extension focuses on asset-level operations that occur during authoring or asset preparation workflows. For runtime destruction simulation and actor management, see [Blast SDK Architecture](#3). For detailed authoring workflows including fracturing and mesh processing, see [Asset Authoring](#4).

**Sources**: [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:1-162]()

---

## Purpose and Capabilities

The NvBlastExtAssetUtils extension provides four primary capabilities:

| Capability | Function | Use Case |
|------------|----------|----------|
| External Bond Addition | `NvBlastExtAssetUtilsAddExternalBonds` | Attach support chunks to external bodies (e.g., walls, floors) |
| Descriptor Creation | `NvBlastExtAssetUtilsCreateDesc` | Convert existing assets to editable descriptor format |
| Asset Merging | `NvBlastExtAssetUtilsMergeAssets` | Combine multiple assets with transformations and cross-bonds |
| In-Place Transformation | `NvBlastExtAssetTransformInPlace` | Apply scale, rotation, and translation to asset geometry |

These utilities operate on `NvBlastAsset` structures and their corresponding `NvBlastAssetDesc` descriptors, enabling complex asset composition workflows that would be difficult to achieve through direct low-level API manipulation.

**Sources**: [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:40-161]()

---

## API Function Overview

```mermaid
graph TD
    subgraph "Input Assets"
        OriginalAsset["NvBlastAsset* (original)"]
        ComponentAssets["NvBlastAsset** (components array)"]
    end
    
    subgraph "NvBlastExtAssetUtils Functions"
        AddExtBonds["NvBlastExtAssetUtilsAddExternalBonds"]
        CreateDesc["NvBlastExtAssetUtilsCreateDesc"]
        MergeAssets["NvBlastExtAssetUtilsMergeAssets"]
        TransformInPlace["NvBlastExtAssetTransformInPlace"]
    end
    
    subgraph "Geometric Parameters"
        ExternalBondParams["externalBoundChunks[]<br/>bondDirections[]<br/>bondUserData[]"]
        TransformParams["scales[]<br/>rotations[]<br/>translations[]"]
        InPlaceParams["scale*<br/>rotation*<br/>translation*"]
    end
    
    subgraph "Output"
        NewAsset["NvBlastAsset* (with external bonds)"]
        AssetDesc["NvBlastAssetDesc (descriptor)"]
        MergedDesc["NvBlastAssetDesc (merged descriptor)"]
        ModifiedAsset["NvBlastAsset* (modified in-place)"]
    end
    
    OriginalAsset --> AddExtBonds
    ExternalBondParams --> AddExtBonds
    AddExtBonds --> NewAsset
    
    OriginalAsset --> CreateDesc
    CreateDesc --> AssetDesc
    
    ComponentAssets --> MergeAssets
    TransformParams --> MergeAssets
    MergeAssets --> MergedDesc
    
    OriginalAsset --> TransformInPlace
    InPlaceParams --> TransformInPlace
    TransformInPlace --> ModifiedAsset
```

**Diagram: NvBlastExtAssetUtils API Functions and Data Flow**

This diagram illustrates how each function in the extension transforms input assets and parameters into output formats suitable for different use cases.

**Sources**: [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:51-160]()

---

## Adding External Bonds

The `NvBlastExtAssetUtilsAddExternalBonds` function creates a new asset with additional bonds that attach specified support chunks to an external body. This is commonly used to fix parts of a destructible asset to the world or other static geometry.

### Function Signature

```cpp
NvBlastAsset* NvBlastExtAssetUtilsAddExternalBonds(
    const NvBlastAsset* asset,
    const uint32_t* externalBoundChunks,
    uint32_t externalBoundChunkCount,
    const NvcVec3* bondDirections,
    const uint32_t* bondUserData
);
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `asset` | `const NvBlastAsset*` | Original asset (not modified) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:53]() |
| `externalBoundChunks` | `const uint32_t*` | Array of support chunk indices to bind externally [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:54]() |
| `externalBoundChunkCount` | `uint32_t` | Size of `externalBoundChunks` array [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:55]() |
| `bondDirections` | `const NvcVec3*` | Normal vectors for each bond (size = `externalBoundChunkCount`) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:56]() |
| `bondUserData` | `const uint32_t*` | User data for new bonds (may be NULL; defaults to zero) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:57]() |

### Behavior

- Creates a new `NvBlastAsset` with the original structure plus additional external bonds [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:41-49]().
- External bonds connect support chunks to an implicit external body.
- Bond directions define the surface normal at the connection point [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:56]().
- Returns `NULL` if the operation fails [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:49]().
- Original asset remains unmodified [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:43]().

### Legacy Naming

The deprecated name `NvBlastExtAssetUtilsAddWorldBonds` refers to the same function and should not be used in new code [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:61]().

**Sources**: [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:40-61]()

---

## Creating Asset Descriptors

The `NvBlastExtAssetUtilsCreateDesc` function converts an existing `NvBlastAsset` into an editable `NvBlastAssetDesc` descriptor. This is useful when you need to inspect or modify an asset's structure.

### Function Signature

```cpp
NvBlastAssetDesc NvBlastExtAssetUtilsCreateDesc(const NvBlastAsset* asset);
```

### Memory Management

This function allocates memory using the allocator in `NvBlastGlobals` for the chunk and bond descriptor arrays referenced in the returned `NvBlastAssetDesc` [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:80-81](). The caller must free this memory after use by applying `NVBLAST_FREE` to the pointers in the returned descriptor [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:81-82]().

### Return Value

Returns an `NvBlastAssetDesc` that will build an exact duplicate of the input asset when passed to `NvBlastCreateAsset` [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:87-88]().

**Sources**: [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:77-88]()

---

## Merging Assets

The `NvBlastExtAssetUtilsMergeAssets` function combines multiple assets into a single asset descriptor, with individual transformation parameters for each component and optional new bonds connecting components.

### Function Signature

```cpp
NvBlastAssetDesc NvBlastExtAssetUtilsMergeAssets(
    const NvBlastAsset** components,
    const NvcVec3* scales,
    const NvcQuat* rotations,
    const NvcVec3* translations,
    uint32_t componentCount,
    const NvBlastExtAssetUtilsBondDesc* newBondDescs,
    uint32_t newBondCount,
    uint32_t* chunkIndexOffsets,
    uint32_t* chunkReorderMap,
    uint32_t chunkReorderMapSize
);
```

### Asset Merging Workflow

```mermaid
graph TD
    subgraph "Input Components"
        Asset1["Component Asset 1"]
        Asset2["Component Asset 2"]
        AssetN["Component Asset N"]
    end
    
    subgraph "Per-Component Transforms"
        Scale1["scales[0]"]
        Rot1["rotations[0]"]
        Trans1["translations[0]"]
        Scale2["scales[1]"]
        Rot2["rotations[1]"]
        Trans2["translations[1]"]
    end
    
    subgraph "NvBlastExtAssetUtilsMergeAssets"
        ApplyTransforms["Apply Transforms to Geometry"]
        CombineChunks["Combine Chunk Descriptors"]
        AddNewBonds["Add New Bonds (NvBlastExtAssetUtilsBondDesc)"]
        EnsureCoverage["NvBlastEnsureAssetExactSupportCoverage"]
        ReorderChunks["NvBlastReorderAssetDescChunks (if chunkReorderMap provided)"]
    end
    
    subgraph "Output"
        MergedDesc["NvBlastAssetDesc (merged descriptor)"]
        ChunkOffsets["chunkIndexOffsets[] (mapping info)"]
        ReorderMap["chunkReorderMap[] (index mapping)"]
    end
    
    Asset1 --> ApplyTransforms
    Asset2 --> ApplyTransforms
    AssetN --> ApplyTransforms
    
    Scale1 --> ApplyTransforms
    Rot1 --> ApplyTransforms
    Trans1 --> ApplyTransforms
    Scale2 --> ApplyTransforms
    Rot2 --> ApplyTransforms
    Trans2 --> ApplyTransforms
    
    ApplyTransforms --> CombineChunks
    CombineChunks --> AddNewBonds
    AddNewBonds --> EnsureCoverage
    EnsureCoverage --> ReorderChunks
    
    ReorderChunks --> MergedDesc
    ReorderChunks --> ChunkOffsets
    ReorderChunks --> ReorderMap
```

**Diagram: Asset Merging Pipeline**

**Sources**: [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:91-141]()

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `components` | `const NvBlastAsset**` | Array of assets to merge (size = `componentCount`) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:107]() |
| `scales` | `const NvcVec3*` | Per-component scales (may be NULL) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:108-109]() |
| `rotations` | `const NvcQuat*` | Per-component rotations as normalized quaternions (may be NULL) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:110-112]() |
| `translations` | `const NvcVec3*` | Per-component translations (may be NULL) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:113-114]() |
| `componentCount` | `uint32_t` | Number of components [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:115]() |
| `newBondDescs` | `const NvBlastExtAssetUtilsBondDesc*` | New bonds between components (may be NULL if `newBondCount` is 0) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:116]() |
| `newBondCount` | `uint32_t` | Number of new bonds [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:117]() |
| `chunkIndexOffsets` | `uint32_t*` | Output: starting indices for each component in `chunkReorderMap` [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:118-119]() |
| `chunkReorderMap` | `uint32_t*` | Output: mapping from old to new chunk indices [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:120-124]() |
| `chunkReorderMapSize` | `uint32_t` | Size of `chunkReorderMap` array (for safety) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:125]() |

### Chunk Index Mapping

When merging assets, chunk indices are remapped. If you provide valid arrays for `chunkIndexOffsets` and `chunkReorderMap`, you can map from the original chunk indexing to the merged asset's indexing:

```
new_index = chunkReorderMap[old_chunk_index + chunkIndexOffsets[component_index]]
```
[blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:124]()

### Automatic Processing

This function automatically:
1. Calls `NvBlastEnsureAssetExactSupportCoverage` on returned chunk descriptors [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:99]().
2. Calls `NvBlastReorderAssetDescChunks` if valid `chunkReorderMap` and `chunkReorderMapSize` are provided [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:100]().
3. Allocates memory using the `NvBlastGlobals` allocator (caller must free with `NVBLAST_FREE`) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:103-105]().

### Duplicate Assets

The same `NvBlastAsset` may appear multiple times in the `components` array, allowing for asset instancing within the merged result [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:97]().

**Sources**: [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:91-141]()

---

## NvBlastExtAssetUtilsBondDesc Structure

The `NvBlastExtAssetUtilsBondDesc` structure extends the base `NvBlastBondDesc` to include component indices, enabling bonds to reference chunks from different component assets during merging.

### Structure Definition

```cpp
struct NvBlastExtAssetUtilsBondDesc : public NvBlastBondDesc
{
    uint32_t componentIndices[2];  // Asset component for corresponding chunkIndices[2]
};
```
[blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:71-74]()

### Fields

| Field | Type | Description |
|-------|------|-------------|
| (inherited) | `NvBlastBondDesc` | Base bond descriptor fields (chunk indices, centroid, area, normal, user data) |
| `componentIndices` | `uint32_t[2]` | Component asset index for each chunk in the bond [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:73]() |

### Usage

When calling `NvBlastExtAssetUtilsMergeAssets`, new bonds between components are specified using this structure. The `componentIndices` array indicates which component asset each `chunkIndices` value refers to [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:67-69]().

**Sources**: [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:64-74]()

---

## In-Place Transformation

The `NvBlastExtAssetTransformInPlace` function applies geometric transformations directly to an existing asset, modifying its internal data.

### Function Signature

```cpp
void NvBlastExtAssetTransformInPlace(
    NvBlastAsset* asset,
    const NvcVec3* scale,
    const NvcQuat* rotation,
    const NvcVec3* translation
);
```
[blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:155-160]()

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `asset` | `NvBlastAsset*` | Asset to be modified [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:156]() |
| `scale` | `const NvcVec3*` | Scale to apply (may be NULL) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:157]() |
| `rotation` | `const NvcQuat*` | Rotation to apply (may be NULL) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:158]() |
| `translation` | `const NvcVec3*` | Translation to apply (may be NULL) [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:159]() |

### Transformed Data

The following geometric data is transformed [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:145-152]():
- Chunk centroids
- Chunk bond centroids
- Bond normals (direction vectors)
- Chunk volume (scaled appropriately)
- Bond area (scaled appropriately)

### Transformation Pipeline

```mermaid
graph LR
    subgraph "Input Asset Data"
        ChunkCentroids["Chunk Centroids"]
        BondCentroids["Bond Centroids"]
        BondNormals["Bond Normals"]
        ChunkVolumes["Chunk Volumes"]
        BondAreas["Bond Areas"]
    end
    
    subgraph "Transform Parameters"
        ScaleParam["scale (NvcVec3*)"]
        RotParam["rotation (NvcQuat*)"]
        TransParam["translation (NvcVec3*)"]
    end
    
    subgraph "NvBlastExtAssetTransformInPlace"
        ApplyScale["Apply Scale"]
        ApplyRotation["Apply Rotation"]
        ApplyTranslation["Apply Translation"]
    end
    
    subgraph "Modified Asset Data"
        NewCentroids["Transformed Centroids"]
        NewBondCentroids["Transformed Bond Centroids"]
        NewNormals["Transformed Normals"]
        NewVolumes["Scaled Volumes"]
        NewAreas["Scaled Areas"]
    end
    
    ChunkCentroids --> ApplyScale
    BondCentroids --> ApplyScale
    BondNormals --> ApplyScale
    ChunkVolumes --> ApplyScale
    BondAreas --> ApplyScale
    
    ScaleParam --> ApplyScale
    RotParam --> ApplyRotation
    TransParam --> ApplyTranslation
    
    ApplyScale --> ApplyRotation
    ApplyRotation --> ApplyTranslation
    
    ApplyTranslation --> NewCentroids
    ApplyTranslation --> NewBondCentroids
    ApplyTranslation --> NewNormals
    ApplyTranslation --> NewVolumes
    ApplyTranslation --> NewAreas
```

**Diagram: In-Place Transformation Pipeline**

**Sources**: [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:144-160]()

---

## Memory Management Considerations

Two functions in this extension allocate memory that must be manually freed:

### NvBlastExtAssetUtilsCreateDesc

- Allocates memory for chunk and bond descriptor arrays [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:80-81]().
- Uses the allocator in `NvBlastGlobals` [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:80]().
- Caller must free using `NVBLAST_FREE` on the descriptor's array pointers [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:81-82]().

### NvBlastExtAssetUtilsMergeAssets

- Allocates memory for merged chunk and bond descriptor arrays [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:103-104]().
- Uses the allocator in `NvBlastGlobals` [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:103]().
- Caller must free using `NVBLAST_FREE` on the descriptor's array pointers [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:104-105]().

### Example Memory Cleanup Pattern

```cpp
NvBlastAssetDesc desc = NvBlastExtAssetUtilsCreateDesc(asset);
// Use descriptor...
NVBLAST_FREE((void*)desc.chunkDescs);
NVBLAST_FREE((void*)desc.bondDescs);
```

**Sources**: [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:80-105]()

---

## Important Notes

### Chunk Ordering Requirements

When using `NvBlastExtAssetUtilsMergeAssets`:
- The function automatically calls `NvBlastEnsureAssetExactSupportCoverage` to ensure proper chunk hierarchy [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:99]().
- If `chunkReorderMap` is provided, it calls `NvBlastReorderAssetDescChunks` to ensure valid ordering [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:100]().
- Without `chunkReorderMap`, the user must manually ensure returned chunk descriptors are in valid order before using them [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:100-101]().

### Quaternion Normalization

When using `NvBlastExtAssetUtilsMergeAssets` or `NvBlastExtAssetTransformInPlace`:
- Rotation quaternions **must be normalized** [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:111]().
- Unnormalized quaternions produce undefined transformation behavior.

### Null Parameter Handling

Most transformation parameters accept `NULL`:
- `scales`, `rotations`, `translations` in `NvBlastExtAssetUtilsMergeAssets` [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:109-114]().
- `scale`, `rotation`, `translation` in `NvBlastExtAssetTransformInPlace` [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:157-159]().
- When `NULL`, that transformation component is not applied.
- `bondUserData` in `NvBlastExtAssetUtilsAddExternalBonds` defaults to zero when `NULL` [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:47]().

**Sources**: [blast/include/extensions/assetutils/NvBlastExtAssetUtils.h:47-159]()

---

# Page: NvBlastExtAuthoring

# NvBlastExtAuthoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoring/NvBlastExtAuthoring.h

</details>



## Purpose and Scope

The **NvBlastExtAuthoring** extension provides the C API for creating destructible assets from source geometry. This page documents the complete API surface defined in [blast/include/extensions/authoring/NvBlastExtAuthoring.h]().

This extension is the primary entry point for the asset authoring pipeline, providing functions for mesh creation, fracturing, collision generation, bond creation, and spatial optimization. It coordinates the use of several specialized components documented in separate pages:

- For bond generation details, see [NvBlastExtAuthoringBondGenerator]()
- For boolean operations, see [NvBlastExtAuthoringBooleanTool]()  
- For cutout-based fracturing, see [NvBlastExtAuthoringCutout]()
- For high-level authoring concepts and workflows, see [Asset Authoring]()

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:1-335]()

---

## API Architecture

The NvBlastExtAuthoring API is organized around a pipeline that transforms input geometry into a complete destructible asset. The following diagram shows the primary object types and their relationships:

### Authoring Entity Relationship
Title: Authoring Entity Relationship
```mermaid
graph TD
    subgraph "Input Creation"
        CreateMesh["NvBlastExtAuthoringCreateMesh()"]
        CreateMeshOnlyTri["NvBlastExtAuthoringCreateMeshOnlyTriangles()"]
        CreateMeshFacets["NvBlastExtAuthoringCreateMeshFromFacets()"]
    end
    
    subgraph "Core Objects"
        Mesh["Nv::Blast::Mesh"]
        FractureTool["Nv::Blast::FractureTool"]
        ConvexBuilder["Nv::Blast::ConvexMeshBuilder"]
        BondGen["Nv::Blast::BlastBondGenerator"]
    end
    
    subgraph "Fracture Support"
        VoronoiGen["Nv::Blast::VoronoiSitesGenerator"]
        CutoutSet["Nv::Blast::CutoutSet"]
        PatternGen["Nv::Blast::PatternGenerator"]
        MeshCleaner["Nv::Blast::MeshCleaner"]
        BooleanTool["Nv::Blast::BooleanTool"]
    end
    
    subgraph "Spatial Optimization"
        SpatialGrid["Nv::Blast::SpatialGrid"]
        GridAccel["Nv::Blast::SpatialAccelerator (Grid)"]
        SweepAccel["Nv::Blast::SpatialAccelerator (Sweep)"]
        BBoxAccel["Nv::Blast::SpatialAccelerator (BBox)"]
    end
    
    subgraph "Processing & Output"
        ProcessFracture["NvBlastExtAuthoringProcessFracture()"]
        AuthResult["Nv::Blast::AuthoringResult"]
    end
    
    CreateMesh --> Mesh
    CreateMeshOnlyTri --> Mesh
    CreateMeshFacets --> Mesh
    
    Mesh --> FractureTool
    Mesh --> VoronoiGen
    Mesh --> SpatialGrid
    
    VoronoiGen --> FractureTool
    CutoutSet --> FractureTool
    PatternGen --> FractureTool
    MeshCleaner --> Mesh
    BooleanTool --> Mesh
    
    SpatialGrid --> GridAccel
    Mesh --> SweepAccel
    Mesh --> BBoxAccel
    
    FractureTool --> ProcessFracture
    BondGen --> ProcessFracture
    ConvexBuilder --> ProcessFracture
    ProcessFracture --> AuthResult
```

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:36-53](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:70-333]()

---

## Function Categories Overview

The API provides functions organized into the following categories:

| Category | Purpose |
|----------|---------|
| Mesh Creation | Create `Mesh` objects from various input formats [blast/include/extensions/authoring/NvBlastExtAuthoring.h:70-106]() |
| Fracture Setup | Create tools for fracture pattern generation [blast/include/extensions/authoring/NvBlastExtAuthoring.h:108-147]() |
| Main Processing | Execute the complete fracture pipeline [blast/include/extensions/authoring/NvBlastExtAuthoring.h:218-222]() |
| Collision Processing | Build and transform collision geometry [blast/include/extensions/authoring/NvBlastExtAuthoring.h:154-205]() |
| Result Management | Update and release authoring results [blast/include/extensions/authoring/NvBlastExtAuthoring.h:225-257]() |
| Spatial Acceleration | Create optimized spatial queries [blast/include/extensions/authoring/NvBlastExtAuthoring.h:302-326]() |
| Utilities | Mesh cleaning, pattern generation, boolean operations [blast/include/extensions/authoring/NvBlastExtAuthoring.h:259-332]() |
| Asset Composition | Find bonds between separate assets [blast/include/extensions/authoring/NvBlastExtAuthoring.h:266-295]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:57-333]()

---

## Mesh Creation Functions

Three functions create `Nv::Blast::Mesh` objects from different input representations. All created meshes must be released by calling `Mesh::release()`.

### Mesh Input Mapping
Title: Mesh Input Mapping
```mermaid
graph LR
    subgraph "Mesh Creation Pathways"
        PosNormUV["Positions + Normals + UV"]
        VertexIndices["Vertices + Indices + Materials"]
        VertEdgeFacet["Vertices + Edges + Facets"]
    end
    
    subgraph "Creation Functions"
        CreateMesh["NvBlastExtAuthoringCreateMesh()"]
        CreateMeshTri["NvBlastExtAuthoringCreateMeshOnlyTriangles()"]
        CreateMeshFacets["NvBlastExtAuthoringCreateMeshFromFacets()"]
    end
    
    subgraph "Output"
        Mesh["Nv::Blast::Mesh*"]
    end
    
    PosNormUV --> CreateMesh
    VertexIndices --> CreateMeshTri
    VertEdgeFacet --> CreateMeshFacets
    
    CreateMesh --> Mesh
    CreateMeshTri --> Mesh
    CreateMeshFacets --> Mesh
```

### Function Reference

| Function | Input Format | Use Case |
|----------|--------------|----------|
| `NvBlastExtAuthoringCreateMesh` | Positions, normals, UVs, indices | Full mesh with texture coordinates [blast/include/extensions/authoring/NvBlastExtAuthoring.h:70-72]() |
| `NvBlastExtAuthoringCreateMeshOnlyTriangles` | Vertices, indices, optional materials | Simple triangle meshes with material IDs [blast/include/extensions/authoring/NvBlastExtAuthoring.h:87-89]() |
| `NvBlastExtAuthoringCreateMeshFromFacets` | Vertices, edges, facets | Complex mesh topology [blast/include/extensions/authoring/NvBlastExtAuthoring.h:104-106]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:57-106]()

---

## Fracture Tool Creation

The following functions create objects that define fracture patterns and process fracture operations:

| Function | Creates | Purpose |
|----------|---------|---------|
| `NvBlastExtAuthoringCreateFractureTool` | `FractureTool` | Main fracture processing engine [blast/include/extensions/authoring/NvBlastExtAuthoring.h:146]() |
| `NvBlastExtAuthoringCreateVoronoiSitesGenerator` | `VoronoiSitesGenerator` | Generates Voronoi cell centers [blast/include/extensions/authoring/NvBlastExtAuthoring.h:115-116]() |
| `NvBlastExtAuthoringCreateCutoutSet` | `CutoutSet` | Container for cutout patterns [blast/include/extensions/authoring/NvBlastExtAuthoring.h:119]() |
| `NvBlastExtAuthoringBuildCutoutSet` | (modifies `CutoutSet`) | Builds cutouts from bitmap [blast/include/extensions/authoring/NvBlastExtAuthoring.h:137-140]() |
| `NvBlastExtAuthoringCreatePatternGenerator` | `PatternGenerator` | Generates fracture patterns [blast/include/extensions/authoring/NvBlastExtAuthoring.h:300]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:108-147](), [blast/include/extensions/authoring/NvBlastExtAuthoring.h:299-300]()

---

## Collision Geometry Processing

Collision geometry is derived from the fractured triangle mesh using convex decomposition.

### Collision Pipeline
Title: Collision Pipeline
```mermaid
graph TD
    subgraph "Input"
        TriMesh["Triangle Mesh"]
        Params["ConvexDecompositionParams"]
    end
    
    subgraph "Processing"
        BuildDecomp["NvBlastExtAuthoringBuildMeshConvexDecomposition()"]
        ConvexBuilder["ConvexMeshBuilder"]
    end
    
    subgraph "Post-Processing"
        TrimCollision["NvBlastExtAuthoringTrimCollisionGeometry()"]
        TransformInPlace["NvBlastExtAuthoringTransformCollisionHullInPlace()"]
        TransformCopy["NvBlastExtAuthoringTransformCollisionHull()"]
    end
    
    subgraph "Output"
        CollisionHulls["CollisionHull**"]
    end
    
    TriMesh --> BuildDecomp
    Params --> BuildDecomp
    ConvexBuilder --> BuildDecomp
    
    BuildDecomp --> CollisionHulls
    CollisionHulls --> TrimCollision
    CollisionHulls --> TransformInPlace
    CollisionHulls --> TransformCopy
    
    TrimCollision --> CollisionHulls
    TransformInPlace --> CollisionHulls
    TransformCopy --> CollisionHulls
```

- **`NvBlastExtAuthoringBuildMeshConvexDecomposition`**: Decomposes a triangle mesh into convex hulls [blast/include/extensions/authoring/NvBlastExtAuthoring.h:163-167]().
- **`NvBlastExtAuthoringTrimCollisionGeometry`**: Removes interpenetrating geometry between collision hulls to ensure physical stability [blast/include/extensions/authoring/NvBlastExtAuthoring.h:182-183]().
- **`NvBlastExtAuthoringTransformCollisionHullInPlace`**: Transforms a collision hull by scale, rotation, and translation directly [blast/include/extensions/authoring/NvBlastExtAuthoring.h:193-194]().

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:154-205]()

---

## Main Processing Function

### NvBlastExtAuthoringProcessFracture

The primary function that executes the complete fracture pipeline and generates the final asset.

Title: Fracture Pipeline Execution
```mermaid
graph TD
    subgraph "Required Inputs"
        FTool["FractureTool (configured)"]
        BondGen["BlastBondGenerator"]
        CollBuilder["ConvexMeshBuilder"]
        CollParams["ConvexDecompositionParams"]
    end
    
    subgraph "Optional Input"
        SupportDepth["defaultSupportDepth"]
    end
    
    subgraph "Processing Pipeline"
        ProcessFx["NvBlastExtAuthoringProcessFracture()"]
    end
    
    subgraph "Output"
        AuthResult["AuthoringResult"]
        RenderMeshes["Render Meshes per Chunk"]
        CollisionGeom["Collision Hulls per Chunk"]
        BlastAsset["NvBlastAsset"]
        Bonds["Bond Descriptors"]
    end
    
    FTool --> ProcessFx
    BondGen --> ProcessFx
    CollBuilder --> ProcessFx
    CollParams --> ProcessFx
    SupportDepth --> ProcessFx
    
    ProcessFx --> AuthResult
    AuthResult --> RenderMeshes
    AuthResult --> CollisionGeom
    AuthResult --> BlastAsset
    AuthResult --> Bonds
```

**Declaration:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:218-222]()

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:207-222]()

---

## Asset Composition

### NvBlastExtAuthoringFindAssetConnectingBonds

Finds bonds that connect chunks across multiple separate assets. This is essential for composing large structures from modular pre-fractured pieces.

Title: Multi-Asset Bonding
```mermaid
graph LR
    subgraph "Input: Multiple Assets"
        Asset1["NvBlastAsset 1"]
        Asset2["NvBlastAsset 2"]
        Asset3["NvBlastAsset 3"]
        Transforms["Transforms (scale, rotation, translation)"]
        Hulls["CollisionHull arrays"]
    end
    
    subgraph "Processing"
        FindBonds["NvBlastExtAuthoringFindAssetConnectingBonds()"]
    end
    
    subgraph "Output"
        NewBonds["NvBlastExtAssetUtilsBondDesc*"]
    end
    
    Asset1 --> FindBonds
    Asset2 --> FindBonds
    Asset3 --> FindBonds
    Transforms --> FindBonds
    Hulls --> FindBonds
    
    FindBonds --> NewBonds
```

**Declaration:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:292-295]()

**Important Note:** The function allocates `newBondDescs` using the internal allocator; the caller must free this memory using `NVBLAST_FREE` after use [blast/include/extensions/authoring/NvBlastExtAuthoring.h:284-285]().

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:266-295]()

---

## Spatial Acceleration Structures

Spatial accelerators optimize geometric queries during authoring.

| Type | Creation Function | Use Case |
|------|-------------------|----------|
| `SpatialGrid` | `NvBlastExtAuthoringCreateSpatialGrid` | Base grid structure [blast/include/extensions/authoring/NvBlastExtAuthoring.h:306]() |
| Grid-based | `NvBlastExtAuthoringCreateGridAccelerator` | Fast spatial lookups via uniform grid [blast/include/extensions/authoring/NvBlastExtAuthoring.h:312]() |
| Sweeping | `NvBlastExtAuthoringCreateSweepingAccelerator` | Sweep algorithm for queries [blast/include/extensions/authoring/NvBlastExtAuthoring.h:318]() |
| BBox-based | `NvBlastExtAuthoringCreateBBoxBasedAccelerator` | Bounding box hierarchy [blast/include/extensions/authoring/NvBlastExtAuthoring.h:324]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:302-326]()

---

## Memory Management Pattern

All object creation functions return pointers that must be released using the `release()` method of the interface.

Title: Resource Lifecycle
```mermaid
graph LR
    Create["NvBlastExtAuthoringCreate*()"]
    Object["Object*"]
    Use["Use Object"]
    Release["object->release()"]
    
    Create --> Object
    Object --> Use
    Use --> Release
```

**Exception:** `AuthoringResult` must be freed with `NvBlastExtAuthoringReleaseAuthoringResult()` [blast/include/extensions/authoring/NvBlastExtAuthoring.h:233]().

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoring.h:1-335]()

---

# Page: NvBlastExtAuthoringBondGenerator

# NvBlastExtAuthoringBondGenerator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h

</details>



## Purpose and Scope

The `NvBlastExtAuthoringBondGenerator` provides the interface for creating bonds between fractured chunks in destructible assets. Bonds define the connections that hold fractured pieces together and control how assets break apart during destruction simulation. This page documents the `BlastBondGenerator` interface, bond generation modes, and methods for creating bonds from different mesh representations.

For information about the broader authoring workflow, see Asset Authoring. For details on how bonds are used in the core Blast system, see Core Concepts.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:27-32]()

## Overview

Bonds represent the physical connections between adjacent chunks in a fractured asset. The `BlastBondGenerator` creates `NvBlastBondDesc` structures that describe:
- Which chunks are connected
- The area of contact between chunks
- The bond's centroid position and normal direction
- Health values for damage simulation

The bond generator supports multiple workflows:
- Generating bonds from internally fractured meshes (created by `FractureTool`)
- Creating bonds between pre-fractured mesh geometry
- Building bonds from collision hull data

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:72-167]()

## Bond Generation Modes

The `BondGenerationConfig` structure controls how bonds are computed between chunks. Two modes are available, each with different accuracy and performance characteristics.

### System Mode Mapping

The following diagram maps the high-level bond generation logic to the configuration entities defined in the code.

```mermaid
graph TD
    subgraph "Nv::Blast::BondGenerationConfig"
        Mode["BondGenMode"]
        Sep["maxSeparation"]
    end

    subgraph "Logic: EXACT Mode"
        ExactProcess["Search Common Surface"]
        ExactOutput["Bond from Actual Contact Area"]
    end
    
    subgraph "Logic: AVERAGE Mode"
        AvgMidplane["Compute Midplane"]
        AvgProject["Project Geometry to Midplane"]
        AvgCheck{"Distance < maxSeparation?"}
        AvgOutput["Bond from Approximation"]
    end
Mode -- "EXACT" --> ExactProcess
    ExactProcess --> ExactOutput
    
    Mode -- "AVERAGE" --> AvgMidplane
    AvgMidplane --> AvgProject
    AvgProject --> AvgCheck
    AvgCheck -- "Yes" --> AvgOutput
    Sep -.-> AvgCheck
```

### BondGenerationConfig Structure

| Field | Type | Description |
|-------|------|-------------|
| `bondMode` | `BondGenMode` | Either `EXACT` or `AVERAGE` mode [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:60-60]() |
| `maxSeparation` | `float` | Maximum distance for AVERAGE mode; chunks farther apart will not be bonded [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:59-59]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:56-61]()

### EXACT Mode

In `EXACT` mode, the generator searches for the actual common surface between adjacent chunks. This mode:
- Computes bonds from the precise contact area between meshes
- Provides accurate bond properties (area, centroid, normal)
- Requires more computation time
- Works best with clean, well-formed mesh intersections

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:52-52]()

### AVERAGE Mode

In `AVERAGE` mode, the generator approximates the bond interface using projections onto a midplane between chunks. This mode:
- Uses `maxSeparation` to determine if chunks are close enough to bond
- Creates approximate bonds based on projected geometry
- Performs faster than `EXACT` mode
- Suitable for prefractured assets or when precise contact is unknown

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:53-54]()

## API Reference

### Interface Lifecycle

```cpp
class BlastBondGenerator
{
public:
    virtual ~BlastBondGenerator() {}
    virtual void release() = 0;
};
```

The `BlastBondGenerator` interface follows Blast's standard memory management pattern:
- Call `release()` to destroy the generator and its memory when finished [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:84-84]().
- Do not use `delete` directly.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:76-84]()

### Methods for Internal Fracturing

#### buildDescFromInternalFracture

```cpp
virtual int32_t buildDescFromInternalFracture(
    FractureTool* tool, 
    const bool* chunkIsSupport, 
    NvBlastBondDesc*& resultBondDescs, 
    NvBlastChunkDesc*& resultChunkDescriptors) = 0;
```

Creates bonds from a `FractureTool` that has completed fracturing. This method:
- Uses triangle marking data from the fracture process [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:87-87]().
- Only works with meshes fractured by `FractureTool`.
- Requires `tool->finalizeFracturing()` to be called first [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:89-89]().
- Outputs both bond descriptors and chunk descriptors.

| Parameter | Description |
|-----------|-------------|
| `tool` | `FractureTool` containing fractured chunk representations [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:95-95]() |
| `chunkIsSupport` | Array of flags indicating which chunks are support chunks [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:95-95]() |
| `resultBondDescs` | Output array of bond descriptors (caller must call `NVBLAST_FREE`) [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:96-96]() |
| `resultChunkDescriptors` | Output array of chunk descriptors (caller must call `NVBLAST_FREE`) [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:96-96]() |
| **Returns** | Number of bonds created [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:93-93]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:87-96]()

### Methods for Explicit Mesh Pairs

#### createBondBetweenMeshes (Two Meshes)

```cpp
virtual int32_t createBondBetweenMeshes(
    uint32_t meshACount, const Triangle* meshA, 
    uint32_t meshBCount, const Triangle* meshB, 
    NvBlastBond& resultBond, 
    BondGenerationConfig conf) = 0;
```

Creates a single bond between two triangle meshes. This is the most basic bond creation method.

| Parameter | Description |
|-----------|-------------|
| `meshACount` | Number of triangles in mesh A [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:101-101]() |
| `meshA` | Array of triangles for first mesh [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:102-102]() |
| `meshBCount` | Number of triangles in mesh B [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:103-103]() |
| `meshB` | Array of triangles for second mesh [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:104-104]() |
| `resultBond` | Output bond description [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:105-105]() |
| `conf` | Bond generation configuration [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:106-106]() |
| **Returns** | 0 on success [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:107-107]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:101-110]()

#### createBondBetweenMeshes (Multiple Meshes with Overlaps)

```cpp
virtual int32_t createBondBetweenMeshes(
    uint32_t meshCount, 
    const uint32_t* geometryOffset, 
    const Triangle* geometry,
    uint32_t overlapsCount, 
    const uint32_t* overlapsA, 
    const uint32_t* overlapsB, 
    NvBlastBondDesc*& resultBond, 
    BondGenerationConfig cfg) = 0;
```

Creates bonds between multiple meshes when the overlap pairs are known.

| Parameter | Description |
|-----------|-------------|
| `meshCount` | Number of meshes (chunks) [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:115-115]() |
| `geometryOffset` | Array of triangle offsets for each mesh [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:116-117]() |
| `geometry` | Flat array of all triangles [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:118-119]() |
| `overlapsCount` | Number of overlaps [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:120-120]() |
| `overlapsA` | Array of first chunk indices [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:127-127]() |
| `overlapsB` | Array of second chunk indices [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:127-127]() |
| `resultBond` | Output array of result bonds (caller must call `NVBLAST_FREE`) [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:128-128]() |
| `cfg` | Bond generation configuration [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:128-128]() |
| **Returns** | Number of bonds created [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:124-124]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:112-128]()

### Methods for Prefractured Assets

#### bondsFromPrefractured (Triangle Mesh Version)

```cpp
virtual int32_t bondsFromPrefractured(
    uint32_t meshCount, 
    const uint32_t* geometryOffset, 
    const Triangle* geometry,
    const bool* chunkIsSupport, 
    NvBlastBondDesc*& resultBondDescs,
    BondGenerationConfig conf) = 0;
```

Creates bonds for prefractured meshes when chunk adjacency is unknown. This method automatically detects which chunks should be bonded.

| Parameter | Description |
|-----------|-------------|
| `meshCount` | Number of meshes (chunks) [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:134-134]() |
| `geometryOffset` | Array of triangle offsets [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:135-136]() |
| `geometry` | Flat array of all triangles [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:137-138]() |
| `chunkIsSupport` | Flags indicating support chunks [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:139-139]() |
| `resultBondDescs` | Output array of bond descriptors [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:140-140]() |
| `conf` | Bond generation configuration [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:141-141]() |
| **Returns** | Number of bonds created [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:142-142]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:131-146]()

#### bondsFromPrefractured (Collision Hull Version)

```cpp
virtual int32_t bondsFromPrefractured(
    uint32_t meshCount, 
    const uint32_t* convexHullOffset, 
    const CollisionHull** chunkHulls,
    const bool* chunkIsSupport, 
    const uint32_t* meshGroups, 
    NvBlastBondDesc*& resultBondDescs, 
    float maxSeparation) = 0;
```

Creates bonds from collision hull data. This uses the `AVERAGE` mode process but operates on existing collision data [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:149-150]().

| Parameter | Description |
|-----------|-------------|
| `meshCount` | Number of meshes [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:154-154]() |
| `convexHullOffset` | Offsets for each mesh's hulls [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:155-156]() |
| `chunkHulls` | Array of collision hulls [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:157-157]() |
| `chunkIsSupport` | Flags for support chunks [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:158-158]() |
| `meshGroups` | Optional group IDs to prevent intra-group bonding [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:159-160]() |
| `resultBondDescs` | Output array of bond descriptors [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:161-161]() |
| `maxSeparation` | Distance threshold for bonding [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:162-162]() |
| **Returns** | Number of bonds created [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:163-163]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:148-163]()

## Bond Generation Workflow

The following diagram bridges the authoring methods to the resulting code structures.

```mermaid
graph LR
    subgraph "BlastBondGenerator Interface"
        IF["buildDescFromInternalFracture"]
        PM["bondsFromPrefractured (Mesh)"]
        PC["bondsFromPrefractured (Hull)"]
        CB["createBondBetweenMeshes"]
    end
    
    subgraph "Code Entity Space: Outputs"
        BD["NvBlastBondDesc"]
        CD["NvBlastChunkDesc"]
        B["NvBlastBond"]
    end
    
    IF -- "Allocates" --> BD
    IF -- "Allocates" --> CD
    PM -- "Allocates" --> BD
    PC -- "Allocates" --> BD
    CB -- "Populates" --> B
    CB -- "Allocates" --> BD
```

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:86-163]()

## Data Structures

### PlaneChunkIndexer

The `PlaneChunkIndexer` structure associates chunk and triangle identifiers with geometric planes:

| Field | Type | Description |
|-------|------|-------------|
| `chunkId` | `int32_t` | Chunk identifier [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:66-66]() |
| `trId` | `int32_t` | Triangle identifier within the chunk [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:67-67]() |
| `plane` | `NvcPlane` | Geometric plane [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:68-68]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:64-69]()

## Memory Management

All methods that return arrays of descriptors allocate memory using Blast's allocation system. The caller is responsible for freeing this memory using `NVBLAST_FREE` [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:88-88](), [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:114-114]().

```cpp
NvBlastBondDesc* resultBondDescs = nullptr;
// Call a generation method...
// ...
NVBLAST_FREE(resultBondDescs);
```

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:88-145]()

---

# Page: NvBlastExtAuthoringBooleanTool

# NvBlastExtAuthoringBooleanTool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h

</details>



## Purpose and Scope

This document covers the `BooleanTool` interface, which provides boolean operations (intersection, union, difference) on polygonal meshes for the Blast SDK authoring pipeline. The `BooleanTool` is part of the NvBlastExtAuthoring extension and is primarily used for mesh processing operations during asset creation and fracture generation.

For general mesh processing utilities, see [Mesh Processing](#4.1). For the complete authoring API, see [NvBlastExtAuthoring](#5.2). For fracture tools that utilize boolean operations, see [Fracture Methods](#4.2).

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:1-94]()

---

## Overview

The `BooleanTool` is an abstract interface for performing computational geometry operations on polygonal meshes. It enables the combination, subtraction, and intersection of mesh geometries, which are fundamental operations in the asset authoring pipeline for creating complex fractured structures.

The tool operates exclusively on closed meshes (manifold geometry without holes). Boolean operations on meshes with holes or non-manifold geometry can produce unexpected results or undefined behavior.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:45-48]()

---

## System Integration

The following diagram shows how `BooleanTool` integrates with other authoring components, bridging the "Natural Language Space" to the "Code Entity Space".

### Boolean Tool Architecture Mapping
```mermaid
graph TD
    subgraph "NvBlastExtAuthoring"
        FractureTool["FractureTool"]
        MeshCreate["Mesh Creation API"]
        MeshClean["Mesh Cleaner"]
        BooleanTool["BooleanTool Interface"]
    end
    
    subgraph "Spatial Acceleration Structures"
        SpatialAccel["SpatialAccelerator"]
        GridAccel["GridAccelerator"]
        SweepAccel["SweepingAccelerator"]
        BBoxAccel["BBoxAccelerator"]
    end
    
    subgraph "Core Data Entities"
        Mesh["Mesh"]
        AuthResult["AuthoringResult"]
    end
    
    subgraph "BooleanTool::Op"
        Intersection["Op::Intersection"]
        Union["Op::Union"]
        Difference["Op::Difference"]
    end
    
    MeshCreate --> Mesh
    Mesh --> MeshClean
    MeshClean --> BooleanTool
    
    SpatialAccel --> GridAccel
    SpatialAccel --> SweepAccel
    SpatialAccel --> BBoxAccel
    
    Mesh --> SpatialAccel
    SpatialAccel --> BooleanTool
    
    BooleanTool --> Intersection
    BooleanTool --> Union
    BooleanTool --> Difference
    
    Intersection --> FractureTool
    Union --> FractureTool
    Difference --> FractureTool
    
    FractureTool --> AuthResult
```

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:34-43]()

---

## Interface Documentation

### BooleanTool Class

The `BooleanTool` class is a pure virtual interface that must be implemented by concrete boolean operation providers. It defines the contract for performing mesh boolean operations.

### Entity Relationship Diagram
```mermaid
classDiagram
    class BooleanTool {
        <<interface>>
        +release() void
        +performBoolean(const Mesh* meshA, SpatialAccelerator* accelA, const Mesh* meshB, SpatialAccelerator* accelB, Op op) Mesh*
        +pointInMesh(const Mesh* mesh, SpatialAccelerator* accel, const NvcVec3& point) bool
    }
    
    class Op {
        <<enumeration>>
        Intersection
        Union
        Difference
    }
    
    class Mesh {
        <<data structure>>
    }
    
    class SpatialAccelerator {
        <<interface>>
    }
    
    BooleanTool --> Op : "defines Op"
    BooleanTool ..> Mesh : "operates on Mesh*"
    BooleanTool ..> SpatialAccelerator : "uses SpatialAccelerator*"
```

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:49-88]()

---

### Memory Management

#### release()

```cpp
virtual void release() = 0;
```

Releases all memory allocated by the `BooleanTool` instance. After calling this method, the `BooleanTool` pointer becomes invalid and must not be used.

| Aspect | Details |
|--------|---------|
| **Return Type** | `void` |
| **Thread Safety** | Not thread-safe |
| **Usage** | Call when the `BooleanTool` is no longer needed |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:54-57]()

---

### Boolean Operations

#### Op Enumeration

The `Op` enum defines the three supported boolean operation types:

| Operation | Description | Mathematical Definition |
|-----------|-------------|------------------------|
| `Intersection` | Produces geometry that exists in both input meshes | A ∩ B |
| `Union` | Produces geometry that exists in either input mesh | A ∪ B |
| `Difference` | Produces geometry that exists in mesh A but not in mesh B | A - B |

**Note:** The `Difference` operation is non-commutative. Subtracting B from A produces a different result than subtracting A from B.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:59-67]()

---

#### performBoolean()

```cpp
virtual Mesh* performBoolean(
    const Mesh* meshA,
    SpatialAccelerator* accelA,
    const Mesh* meshB,
    SpatialAccelerator* accelB,
    Op op
) = 0;
```

Performs a boolean operation on two polygonal meshes and returns the resulting mesh.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `meshA` | `const Mesh*` | First input mesh (operand A) |
| `accelA` | `SpatialAccelerator*` | Optional spatial accelerator for `meshA`. Can be `nullptr`. |
| `meshB` | `const Mesh*` | Second input mesh (operand B) |
| `accelB` | `SpatialAccelerator*` | Optional spatial accelerator for `meshB`. Can be `nullptr`. |
| `op` | `Op` | Boolean operation type (see `BooleanTool::Op`) |

**Return Value:**

Returns a newly allocated `Mesh*` containing the result of the boolean operation. If the result is an empty set (no geometry), returns `nullptr`. The caller is responsible for managing the lifetime of the returned mesh.

**Spatial Accelerators:**

While spatial accelerators are optional, providing them can significantly improve performance for complex meshes by reducing the number of triangle-triangle intersection tests required. If `nullptr` is passed, the boolean tool will compute accelerators internally or use brute-force methods.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:69-78]()

---

### Point Containment Testing

#### pointInMesh()

```cpp
virtual bool pointInMesh(
    const Mesh* mesh,
    SpatialAccelerator* accel,
    const NvcVec3& point
) = 0;
```

Tests whether a given point is contained within a mesh volume.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `mesh` | `const Mesh*` | Mesh geometry to test against |
| `accel` | `SpatialAccelerator*` | Optional spatial accelerator for `mesh`. Can be `nullptr`. |
| `point` | `const NvcVec3&` | 3D point coordinates to test |

**Return Value:**

Returns `true` if and only if the point is strictly inside the mesh volume. Returns `false` if the point is outside or on the boundary.

**Implementation Notes:**

This method typically uses ray casting algorithms to determine containment. The spatial accelerator, if provided, accelerates the ray-mesh intersection queries.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:80-87]()

---

## Usage Patterns

### Typical Boolean Operation Workflow

```mermaid
sequenceDiagram
    participant Client
    participant BooleanTool
    participant SpatialAccelerator
    participant Mesh
    
    Client->>SpatialAccelerator: Create accelerators for meshA and meshB
    Client->>BooleanTool: performBoolean(meshA, accelA, meshB, accelB, op)
    BooleanTool->>SpatialAccelerator: Query spatial structures
    BooleanTool->>BooleanTool: Compute triangle intersections
    BooleanTool->>BooleanTool: Reconstruct topology
    BooleanTool->>Mesh: Create result mesh
    BooleanTool-->>Client: Return Mesh* (or nullptr)
    Client->>Mesh: Use result mesh
    Client->>Mesh: Release when done
    Client->>BooleanTool: release()
```

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:69-87]()

---

### Integration with Fracture Pipeline

The `BooleanTool` is typically used in conjunction with fracture generation to create complex fractured structures:

```mermaid
graph LR
    SourceMesh["Source Mesh"] --> FracturePlanes["Generate Fracture Planes"]
    FracturePlanes --> BooleanOps["Boolean Operations<br/>BooleanTool"]
    BooleanOps --> ChunkA["Chunk A<br/>Op::Intersection"]
    BooleanOps --> ChunkB["Chunk B<br/>Op::Difference"]
    ChunkA --> AuthResult["AuthoringResult"]
    ChunkB --> AuthResult
    
    SpatialAccel["SpatialAccelerator"] -.->|accelerates| BooleanOps
```

In this workflow:
1. Fracture planes are generated using various methods (Voronoi, cutout, etc.)
2. For each fracture plane, `BooleanTool` performs:
   - **Intersection** to create the chunk on one side of the plane
   - **Difference** to create the chunk on the other side
3. Results are collected into the `AuthoringResult`

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:69-78]()

---

## Requirements and Limitations

### Mesh Requirements

| Requirement | Description | Consequence of Violation |
|-------------|-------------|-------------------------|
| **Closed Meshes** | Input meshes must be closed (manifold) | Holes in result geometry, undefined behavior |
| **No Holes** | Meshes should not contain holes | Unexpected results, potential topology errors |
| **Valid Topology** | Meshes must have consistent face orientation | Boolean operations may fail or produce invalid results |

### Performance Considerations

1. **Spatial Accelerators:** Always provide spatial accelerators for large meshes (>1000 triangles) to avoid O(n²) complexity.
2. **Mesh Complexity:** Boolean operations are computationally expensive; simplify meshes when possible before performing operations.
3. **Result Mesh Management:** The returned mesh must be manually released to avoid memory leaks.

### Numerical Stability

Boolean operations on meshes involve floating-point computations that can suffer from numerical precision issues:
- Very thin or small features may be lost or produce degenerate triangles.
- Nearly coplanar or coincident geometry can produce inconsistent results.
- Consider using epsilon thresholds appropriate for your mesh scale.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:45-48]()

---

## Related Components

### Spatial Acceleration Integration

The `BooleanTool` accepts `SpatialAccelerator` pointers to optimize geometric queries. For details on available spatial acceleration structures, see [Spatial Acceleration](#4.5).

Common accelerator implementations include:
- `GridAccelerator` - Uniform spatial grid
- `SweepingAccelerator` - Sweep and prune algorithm
- `BBoxAccelerator` - Bounding box hierarchy

### Mesh Data Structure

The `Mesh` class represents polygonal geometry with vertices, edges, and faces. While the `BooleanTool` operates on `Mesh` objects, the mesh data structure itself is documented in [Mesh Processing](#4.1).

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:42-43]()

---

## API Summary Table

| Method | Purpose | Returns | Notes |
|--------|---------|---------|-------|
| `release()` | Free tool resources | `void` | Must be called before destruction |
| `performBoolean()` | Execute boolean operation | `Mesh*` or `nullptr` | Caller owns returned mesh |
| `pointInMesh()` | Test point containment | `bool` | Uses ray casting internally |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringBooleanTool.h:49-88]()

---

# Page: NvBlastExtAuthoringCutout

# NvBlastExtAuthoringCutout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h

</details>



## Purpose and Scope

This document describes the `CutoutSet` interface defined in the NvBlastExtAuthoringCutout extension. The `CutoutSet` class provides an abstraction for bitmap-based cutout fracturing, where 2D patterns (such as brick patterns, tiles, or chips) extracted from bitmaps are projected onto mesh surfaces to create fracture patterns.

This interface is specifically used for **cutout and chippable fracturing** methods. For other fracturing techniques such as Voronoi-based fracturing, see [Fracture Methods](#4.2). For the complete authoring API including fracture tool usage, see [NvBlastExtAuthoring](#5.2).

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:1-91]()

---

## Overview

The `CutoutSet` interface represents a collection of 2D cutout patterns that are derived from a bitmap image. These cutouts define fracture lines that are projected onto mesh surfaces during the fracturing process. For example:

- A **brick pattern bitmap** generates individual cutouts for each brick [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:33-34]()
- A **tile pattern** creates cutouts matching the tile boundaries
- A **chipped surface** bitmap produces irregular cutout shapes representing chips or cracks [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:32-32]()

Each cutout in the set is a 2D entity consisting of one or more closed loops of vertices [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:36-39](). These cutouts are then projected onto various faces of a 3D mesh to generate fracture geometry.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:31-39]()

---

## Bitmap to CutoutSet Conversion Flow

```mermaid
graph TD
    Bitmap["Bitmap Image<br/>(e.g., brick pattern)"]
    Parser["Bitmap Parser"]
    FeatureDetect["Feature Detection"]
    Loops["Loop Extraction"]
    CutoutSet["CutoutSet Instance"]
    Cutout1["Cutout[0]<br/>Loop[0]: vertices<br/>Loop[1]: vertices"]
    Cutout2["Cutout[1]<br/>Loop[0]: vertices"]
    CutoutN["Cutout[N]<br/>..."]
    
    Bitmap --> Parser
    Parser --> FeatureDetect
    FeatureDetect --> Loops
    Loops --> CutoutSet
    CutoutSet --> Cutout1
    CutoutSet --> Cutout2
    CutoutSet --> CutoutN
```

**Diagram: Bitmap-to-CutoutSet Conversion Process**

The conversion process extracts distinct features from the bitmap (e.g., individual bricks, tiles, or chips) and converts each feature into a cutout consisting of one or more closed loops of 2D vertices [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:31-39]().

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:31-39]()

---

## CutoutSet Interface

The `CutoutSet` class is defined in [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:40-85]() and provides the following interface for accessing cutout data:

### Class Definition

```mermaid
classDiagram
    class CutoutSet {
        <<interface>>
        +getCutoutCount() uint32_t
        +getCutoutLoopCount(cutoutIndex) uint32_t
        +getCutoutVertexCount(cutoutIndex, loopIndex) uint32_t
        +getCutoutVertex(cutoutIndex, loopIndex, vertexIndex) NvcVec3
        +isCutoutVertexToggleSmoothingGroup(cutoutIndex, loopIndex, vertexIndex) bool
        +isPeriodic() bool
        +getDimensions() NvcVec2
        +release() void
        -~CutoutSet()
    }
```

**Diagram: CutoutSet Interface Methods**

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:40-85]()

---

## Core Methods

### Cutout Enumeration

| Method | Return Type | Description |
|--------|------------|-------------|
| `getCutoutCount()` | `uint32_t` | Returns the total number of cutouts in the set [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:44-44]() |
| `getCutoutLoopCount(cutoutIndex)` | `uint32_t` | Returns the number of loops in the specified cutout [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:56-56]() |
| `getCutoutVertexCount(cutoutIndex, loopIndex)` | `uint32_t` | Returns the number of vertices in the specified loop [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:50-50]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:43-56]()

### Vertex Access

The `getCutoutVertex()` method returns the vertex at the specified position within a cutout's loop:

```cpp
virtual const NvcVec3& getCutoutVertex(
    uint32_t cutoutIndex, 
    uint32_t loopIndex, 
    uint32_t vertexIndex
) const = 0;
```

**Note:** Only the X and Y coordinates are used since cutouts are 2D entities [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:60-60](). The Z coordinate is typically ignored during projection operations.

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:58-62]()

### Smoothing Group Control

The `isCutoutVertexToggleSmoothingGroup()` method indicates whether faces adjacent to a specific vertex should have their smoothing groups changed [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:65-65]():

```cpp
virtual bool isCutoutVertexToggleSmoothingGroup(
    uint32_t cutoutIndex, 
    uint32_t loopIndex, 
    uint32_t vertexIndex
) const = 0;
```

This is used to control mesh smoothing at fracture boundaries, ensuring proper visual appearance of fractured edges [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:65-65]().

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:64-67]()

### Pattern Properties

| Method | Return Type | Description |
|--------|------------|-------------|
| `isPeriodic()` | `bool` | Returns whether the cutout set should be tiled/repeated [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:72-72]() |
| `getDimensions()` | `const NvcVec2&` | Returns the dimensions of the fracture map used to create the cutout set [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:77-77]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:69-77]()

### Memory Management

The `release()` method deallocates all memory and deletes the `CutoutSet` instance [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:80-80]():

```cpp
virtual void release() = 0;
```

The destructor is protected, enforcing the use of `release()` for cleanup [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:84-84]().

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:79-84]()

---

## Cutout Structure and Loop Organization

A cutout consists of one or more closed loops of 2D vertices. Multiple loops are used when cutouts are forced to be convex, allowing concave shapes to be represented by multiple convex loops [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:37-38]().

```mermaid
graph TD
    subgraph "CutoutSet"
        CS["CutoutSet"]
    end
    
    subgraph "Cutout 0"
        C0["Cutout Index: 0"]
        L0_0["Loop 0"]
        L0_1["Loop 1"]
        V0_0_0["Vertex 0: NvcVec3(x, y, z)"]
        V0_0_1["Vertex 1: NvcVec3(x, y, z)"]
        V0_0_N["Vertex N: NvcVec3(x, y, z)"]
        V0_1_0["Vertex 0: NvcVec3(x, y, z)"]
        V0_1_M["Vertex M: NvcVec3(x, y, z)"]
    end
    
    subgraph "Cutout 1"
        C1["Cutout Index: 1"]
        L1_0["Loop 0"]
        V1_0_0["Vertex 0: NvcVec3(x, y, z)"]
        V1_0_P["Vertex P: NvcVec3(x, y, z)"]
    end
    
    CS --> C0
    CS --> C1
    C0 --> L0_0
    C0 --> L0_1
    L0_0 --> V0_0_0
    L0_0 --> V0_0_1
    L0_0 --> V0_0_N
    L0_1 --> V0_1_0
    L0_1 --> V0_1_M
    C1 --> L1_0
    L1_0 --> V1_0_0
    L1_0 --> V1_0_P
```

**Diagram: Hierarchical Organization of CutoutSet Data**

### Loop Representation

| Scenario | Loop Count | Description |
|----------|------------|-------------|
| **Convex Cutout** | 1 | A single closed loop represents the entire cutout [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:38-39]() |
| **Concave Cutout** | 2+ | Multiple convex loops represent the concave shape [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:37-38]() |
| **Cutout with Hole** | 2+ | Outer loop and inner hole loops |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:36-39]()

---

## Integration with Fracture Pipeline

The `CutoutSet` integrates with the broader authoring pipeline, specifically with the `FractureTool` for applying cutout patterns to mesh geometry:

```mermaid
graph LR
    BitmapFile["Bitmap File<br/>(brick.png)"]
    CreateCutout["Create CutoutSet<br/>from Bitmap"]
    CutoutSet["CutoutSet Instance"]
    FractureTool["FractureTool"]
    SourceMesh["Source Mesh"]
    ProjectCutouts["Project Cutouts<br/>onto Mesh Faces"]
    FracturedMesh["Fractured Mesh<br/>with Cutout Pattern"]
    
    BitmapFile --> CreateCutout
    CreateCutout --> CutoutSet
    CutoutSet --> FractureTool
    SourceMesh --> FractureTool
    FractureTool --> ProjectCutouts
    ProjectCutouts --> FracturedMesh
```

**Diagram: CutoutSet Integration in Authoring Pipeline**

The `CutoutSet` provides the 2D patterns that `FractureTool` projects onto 3D mesh surfaces [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:31-39](). The projection process involves:

1. Selecting appropriate mesh faces for cutout projection
2. Transforming 2D cutout vertices into 3D mesh space
3. Applying boolean operations to cut the mesh along cutout boundaries
4. Generating bonds between the resulting fractured chunks

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:31-39]()

---

## Usage Example Pattern

A typical usage pattern for `CutoutSet` involves the following steps:

### 1. Cutout Set Query

```cpp
// Query the cutout set properties
uint32_t cutoutCount = cutoutSet->getCutoutCount(); // [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:44]
bool periodic = cutoutSet->isPeriodic(); // [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:72]
NvcVec2 dimensions = cutoutSet->getDimensions(); // [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:77]
```

### 2. Iterate Through Cutouts

```cpp
for (uint32_t cutoutIdx = 0; cutoutIdx < cutoutCount; ++cutoutIdx)
{
    uint32_t loopCount = cutoutSet->getCutoutLoopCount(cutoutIdx); // [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:56]
    
    // Process each loop in the cutout
    for (uint32_t loopIdx = 0; loopIdx < loopCount; ++loopIdx)
    {
        uint32_t vertexCount = cutoutSet->getCutoutVertexCount(cutoutIdx, loopIdx); // [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:50]
        
        // Process each vertex in the loop
        for (uint32_t vertIdx = 0; vertIdx < vertexCount; ++vertIdx)
        {
            const NvcVec3& vertex = cutoutSet->getCutoutVertex(cutoutIdx, loopIdx, vertIdx); // [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:62]
            bool toggleSmoothing = cutoutSet->isCutoutVertexToggleSmoothingGroup(cutoutIdx, loopIdx, vertIdx); // [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:67]
            
            // Use vertex.x and vertex.y for 2D projection
            // Apply smoothing group changes if toggleSmoothing is true
        }
    }
}
```

### 3. Memory Cleanup

```cpp
// Release the cutout set when done
cutoutSet->release(); // [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:80]
cutoutSet = nullptr;
```

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:43-80]()

---

## Periodic Tiling

The `isPeriodic()` method indicates whether the cutout set should be tiled across the mesh surface [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:70-72](). This is useful for creating repeating patterns:

```mermaid
graph LR
    subgraph "Non-Periodic"
        NP1["Single Application"]
        NP2["Cutouts applied once"]
    end
    
    subgraph "Periodic"
        P1["Tiled Application"]
        P2["Cutouts repeated<br/>across surface"]
        P3["Seamless tiling<br/>at boundaries"]
    end
    
    NPFlag["isPeriodic() = false"] --> NP1
    PFlag["isPeriodic() = true"] --> P1
    P1 --> P2
    P2 --> P3
```

**Diagram: Periodic vs Non-Periodic Cutout Application**

When `isPeriodic()` returns `true`, the cutout pattern repeats seamlessly across the mesh surface. The `getDimensions()` method provides the reference dimensions for proper tiling alignment [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:75-77]().

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:69-77]()

---

## Key Design Characteristics

| Characteristic | Description |
|----------------|-------------|
| **2D Representation** | Cutouts are 2D entities (only X and Y coordinates used) [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:36,60]() |
| **Multi-Loop Support** | Cutouts can consist of multiple loops for complex shapes [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:37-39]() |
| **Memory Management** | Interface-based with protected destructor enforcing `release()` [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:80-84]() |
| **Projection-Ready** | Designed for efficient projection onto 3D mesh faces [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:36-37]() |
| **Smoothing Control** | Per-vertex smoothing group toggle for visual quality [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:65-67]() |
| **Tiling Support** | Optional periodic tiling for repeating patterns [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:70-72]() |

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:40-85]()

---

## Related Interfaces

- **FractureTool**: Uses `CutoutSet` to apply cutout patterns to meshes - see [NvBlastExtAuthoring](#5.2)
- **BooleanTool**: Performs the actual mesh cutting operations - see [NvBlastExtAuthoringBooleanTool](#5.4)
- **Mesh Processing**: Prepares geometry for cutout application - see [Mesh Processing](#4.1)

**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringCutout.h:1-91]()

---

# Page: Additional Resources

# Additional Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/Bug_report.md
- CONTRIBUTING.md
- blast/README.md

</details>



This page provides links to external documentation, community support channels, and technical resources for the NVIDIA PhysX and Blast SDKs.

## External Documentation

The primary source for high-level guides and conceptual documentation is hosted on GitHub Pages.

*   **Blast SDK Documentation**: [https://nvidia-omniverse.github.io/PhysX/blast/index.html](https://nvidia-omniverse.github.io/PhysX/blast/index.html)
    *   Covers the three-tier architecture (Low-level, Tk, Ext).
    *   Includes authoring guides and serialization details.
    *   Sources: [blast/README.md:3-3]()

## Community and Support

For technical questions, bug reports, and feature requests, the following channels are available:

### GitHub Discussions
The repository uses GitHub Discussions for general questions and troubleshooting. Users are encouraged to search existing discussions before opening new ones.
*   **Link**: [https://github.com/NVIDIA-Omniverse/PhysX/discussions/](https://github.com/NVIDIA-Omniverse/PhysX/discussions/)
*   Sources: [CONTRIBUTING.md:74-76](), [.github/ISSUE_TEMPLATE/Bug_report.md:12-12]()

### Discord
Real-time technical support and community interaction happen on the NVIDIA Omniverse Discord.
*   **Channel**: #physics
*   **Invite**: [https://discord.com/invite/XWQNJDNuaC](https://discord.com/invite/XWQNJDNuaC)
*   Sources: [CONTRIBUTING.md:79-79](), [.github/ISSUE_TEMPLATE/Bug_report.md:12-12]()

### Bug Reporting
Official bug reports should be submitted via GitHub Issues using the provided template.
*   **Link**: [https://github.com/NVIDIA-Omniverse/PhysX/issues](https://github.com/NVIDIA-Omniverse/PhysX/issues)
*   **Requirements**: Reports must include Library/Version, OS, steps to trigger, and a code snippet.
*   Sources: [CONTRIBUTING.md:3-11](), [.github/ISSUE_TEMPLATE/Bug_report.md:15-38]()

## Contribution Resources

Developers looking to contribute code must adhere to the Developer Certificate of Origin (DCO) process.

### Developer Certificate of Origin (DCO)
Every commit must be "signed-off" to certify the original work or right to submit under the project's license.
*   **Command**: `git commit -s -m "Commit message"`
*   **Result**: Appends `Signed-off-by: Name <email>` to the message.
*   Sources: [CONTRIBUTING.md:29-42]()

### Contribution Workflow

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        BugFound["User finds a bug"]
        DocIssue["User finds doc error"]
        FixWritten["User writes a fix"]
    end

    subgraph "Code Entity Space (GitHub/Git)"
        Issue["GitHub Issue"]
        PR["Pull Request"]
        SignOff["git commit --signoff"]
        
        BugFound --> Issue
        DocIssue --> Issue
        FixWritten --> SignOff
        SignOff --> PR
    end

    style Issue stroke-dasharray: 5 5
    style PR stroke-dasharray: 5 5
```
Sources: [CONTRIBUTING.md:3-38]()

## Technical Reference Summary

### Build Output Locations
After running the build scripts, the SDK binaries and headers are organized into specific directories based on the target OS and configuration.

| Platform | Script | Output Path (Release) |
| :--- | :--- | :--- |
| **Windows** | `build.bat` | `_build\windows-x86_64\release\blast-sdk` |
| **Linux** | `./build.sh` | `_build/linux-x86_64/release/blast-sdk` |

Sources: [blast/README.md:7-14]()

### System Interaction Map

This diagram bridges the high-level community interaction with the underlying repository management.

```mermaid
graph LR
    subgraph "External Interaction"
        "Discord_Channel"["#physics Discord"]
        "GH_Discussions"["GitHub Discussions"]
        "GH_Issues"["GitHub Issues"]
    end

    subgraph "Repository Management"
        "CONTRIBUTING_MD"["CONTRIBUTING.md"]
        "BUG_TEMPLATE"["Bug_report.md"]
        "DCO_Check"["Developer Certificate of Origin"]
    end

    "GH_Issues" --> "BUG_TEMPLATE"
    "GH_Issues" --> "DCO_Check"
    "CONTRIBUTING_MD" --> "GH_Discussions"
    "CONTRIBUTING_MD" --> "Discord_Channel"
```
Sources: [CONTRIBUTING.md:1-80](), [.github/ISSUE_TEMPLATE/Bug_report.md:1-50]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h
- blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h
- blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h
- blast/include/extensions/serialization/NvBlastExtSerialization.h
- blast/include/extensions/shaders/NvBlastExtDamageShaders.h
- blast/include/extensions/stress/NvBlastExtStressSolver.h
- blast/include/globals/NvBlastAllocator.h
- blast/include/globals/NvBlastGlobals.h
- blast/include/globals/NvCMath.h
- blast/include/lowlevel/NvBlast.h
- blast/include/lowlevel/NvBlastTypes.h
- blast/include/toolkit/NvBlastTk.h
- blast/include/toolkit/NvBlastTkFramework.h
- blast/include/toolkit/NvBlastTkGroup.h
- blast/include/toolkit/NvBlastTkJoint.h

</details>



This glossary defines technical terms, architectural components, and data structures specific to the Blast SDK within the PhysX repository. It serves as a reference for onboarding engineers to map conceptual destruction terminology to specific code entities and interfaces.

## Core Simulation Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Asset** | An immutable template for a destructible object, containing chunk and bond hierarchies. | `NvBlastAsset` [blast/include/lowlevel/NvBlast.h:52-101]() |
| **Family** | An instance of an Asset in the simulation world. It tracks the current state of destruction for a specific object. | `NvBlastFamily` [blast/include/lowlevel/NvBlast.h:105-148]() |
| **Actor** | A single physical part of a destructible. When an actor is damaged, it may split into multiple new actors. | `NvBlastTkActor` [blast/include/toolkit/NvBlastTk.h:45-45]() |
| **Chunk** | A piece of the asset. Chunks are hierarchical; leaf chunks are the smallest pieces, while parent chunks represent grouped geometry. | `NvBlastChunk` [blast/include/lowlevel/NvBlastTypes.h:155-186]() |
| **Bond** | The interface between two support chunks. Bonds have health and can be broken by damage or stress. | `NvBlastBond` [blast/include/lowlevel/NvBlastTypes.h:192-213]() |
| **Support Graph** | A graph where nodes represent "support chunks" and edges represent bonds. It is used to calculate connectivity and island discovery. | `NvBlastSupportGraph` [blast/include/lowlevel/NvBlastTypes.h:217-230]() |

**Sources:** [blast/include/lowlevel/NvBlast.h:52-148](), [blast/include/lowlevel/NvBlastTypes.h:155-230](), [blast/include/toolkit/NvBlastTk.h:43-48]()

---

## Authoring and Fracture Terms

### Fracture Concepts
*   **FractureTool**: The primary interface for performing boolean operations and Voronoi partitioning on meshes to create destructible hierarchies. [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:76-115]()
*   **Voronoi Sites**: Points in space used to generate Voronoi cells. The `VoronoiSitesGenerator` handles the placement of these sites inside a mesh volume. [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:231-239]()
*   **Slicing**: A fracture method that cuts a mesh using planes, often configured with noise for irregular surfaces. [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:159-180]()
*   **Cutout**: A fracture method that uses a 2D pattern (bitmap or vector) projected through a mesh to create specific shapes (e.g., bullet holes). [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:185-226]()

### Bond Generation
*   **EXACT Mode**: A bond generation mode that searches for common surfaces between chunk meshes. [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:52-61]()
*   **AVERAGE Mode**: A bond generation mode where the interface is approximated by projections or intersections with a midplane. [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:53-61]()

**Fracture Authoring Data Flow**
The following diagram shows how raw mesh data is transformed into a Blast Asset through the authoring extensions.

```mermaid
graph TD
    subgraph "Authoring Extension Space"
        A["Mesh (Raw Geometry)"] --> B["FractureTool"]
        B --> C["VoronoiSitesGenerator"]
        B --> D["SlicingConfiguration"]
        B --> E["CutoutSet"]
        B --> F["finalizeFracturing()"]
    end

    subgraph "Bond Generation Space"
        F --> G["BlastBondGenerator"]
        G --> H["BondGenerationConfig (EXACT/AVERAGE)"]
        H --> I["buildDescFromInternalFracture()"]
    end

    subgraph "Low-Level Asset Space"
        I --> J["NvBlastAssetDesc"]
        J --> K["NvBlastCreateAsset()"]
        K --> L["NvBlastAsset"]
    end
```
**Sources:** [blast/include/extensions/authoring/NvBlastExtAuthoringFractureTool.h:76-239](), [blast/include/extensions/authoring/NvBlastExtAuthoringBondGenerator.h:51-110](), [blast/include/lowlevel/NvBlast.h:78-101]()

---

## Damage and Stress Systems

### Damage Shaders
Shaders are functions that translate a "Damage Description" (like a radial explosion) into health reduction on bonds and chunks.
*   **Radial Damage**: Damage applied within a spherical or capsule-shaped volume. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:126-135]()
*   **Falloff/Cutter**: Specific shader implementations that determine how damage intensity decreases over distance. [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:144-147]()

### Stress Solver
The `ExtStressSolver` calculates the structural integrity of an object based on external forces (gravity, impact) and bond strength.
*   **Elastic Limit**: The pressure threshold below which no permanent damage is done to bonds. [blast/include/extensions/stress/NvBlastExtStressSolver.h:64-64]()
*   **Fatal Limit**: The pressure threshold above which a bond is immediately broken. [blast/include/extensions/stress/NvBlastExtStressSolver.h:65-65]()
*   **Graph Reduction**: An optimization that merges nodes in the support graph to speed up the solver. [blast/include/extensions/stress/NvBlastExtStressSolver.h:61-61]()

**Stress and Damage Code Entities**
```mermaid
graph LR
    subgraph "Damage Application"
        DS["NvBlastExtRadialDamageDesc"] --> Shader["NvBlastExtFalloffGraphShader"]
        Shader --> CB["NvBlastFractureBuffers"]
    end

    subgraph "Structural Stress"
        Solver["ExtStressSolver"] --> Settings["ExtStressSolverSettings"]
        Force["ExtForceMode"] --> Solver
        Solver --> Commands["generateFractureCommands()"]
    end

    CB --> LL["NvBlastFamilyApplyFracture()"]
    Commands --> LL
```
**Sources:** [blast/include/extensions/shaders/NvBlastExtDamageShaders.h:129-147](), [blast/include/extensions/stress/NvBlastExtStressSolver.h:58-115]()

---

## Global Utilities and Serialization

| Component | Description | Code Reference |
| :--- | :--- | :--- |
| **ExtSerialization** | Manager for converting Blast objects to/from persistent buffers (e.g., Cap'n Proto). | `Nv::Blast::ExtSerialization` [blast/include/extensions/serialization/NvBlastExtSerialization.h:44-143]() |
| **Allocator** | Global callback interface for 16-byte aligned memory management. | `NvBlastGlobalSetAllocatorCallback` [blast/include/globals/NvBlastGlobals.h:55-55]() |
| **SpatialAccelerator** | Interface for spatial data structures (Grids, BBox) used to optimize authoring booleans. | `Nv::Blast::SpatialAccelerator` [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:47-83]() |
| **NvcVec3 / NvcPlane** | Basic math types used across the SDK to avoid heavy external dependencies. | `NvCTypes.h` (referenced in [blast/include/globals/NvCMath.h:34-34]()) |

### Serialization Encodings
The SDK supports multiple formats for saving assets:
*   **CapnProtoBinary**: `NVBLAST_FOURCC('C', 'P', 'N', 'B')` [blast/include/extensions/serialization/NvBlastExtSerialization.h:52-52]()
*   **RawBinary**: `NVBLAST_FOURCC('R', 'A', 'W', ' ')` [blast/include/extensions/serialization/NvBlastExtSerialization.h:53-53]()

**Sources:** [blast/include/extensions/serialization/NvBlastExtSerialization.h:44-143](), [blast/include/globals/NvBlastGlobals.h:50-56](), [blast/include/extensions/authoringCommon/NvBlastExtAuthoringAccelerator.h:47-83]()