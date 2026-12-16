<!-- source: DeepWiki mcp.deepwiki.com · repo memvid/memvid · page 9 License and Legal · fetched 2026-11-19 -->

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms and legal framework governing the use, modification, and distribution of Memvid. It covers the Apache License 2.0 terms, copyright information, contributor agreements, and how these legal provisions apply across different distribution channels and components of the Memvid ecosystem.

For information about contributing code and the development workflow, see [Contributing Guidelines](#7.4).

---

## License Overview

Memvid is licensed under the **Apache License, Version 2.0** (January 2004). This is a permissive open-source license that grants broad rights to users while including explicit patent licenses and clear disclaimer terms.

**Key Characteristics:**
- Permissive usage, modification, and distribution rights
- Explicit patent grant from contributors
- Commercial use allowed
- No copyleft requirements (can be incorporated into proprietary software)
- Requires preservation of copyright and license notices
- Includes patent retaliation clause

Sources: [LICENSE:1-190]()

---

## Copyright and Ownership

The copyright for Memvid is held by **Memvid** as of the year **2026**:

```
Copyright 2026 Memvid
```

The copyright notice appears at [LICENSE:178]() and establishes the primary rights holder for the work. All contributions to the project are made under the terms of the Apache License 2.0, which means contributors retain copyright to their individual contributions but grant broad usage rights to users of the software.

Sources: [LICENSE:178]()

---

## License Application Across Distribution Channels

The Apache License 2.0 applies uniformly across all distribution mechanisms and package formats used by Memvid:

### License Distribution Flow

```mermaid
graph TB
    License["LICENSE file<br/>Apache 2.0"]
    
    subgraph "Source Repository"
        GitHubRepo["GitHub Repository<br/>memvid/memvid"]
    end
    
    subgraph "Rust Distribution"
        CratesPkg["Crates.io Package<br/>memvid-core"]
        CargoToml["Cargo.toml<br/>license = Apache-2.0"]
    end
    
    subgraph "Node.js Distribution"
        NPMPkg["npm Package<br/>@memvid/sdk, memvid-cli"]
        PackageJson["package.json<br/>license: Apache-2.0"]
    end
    
    subgraph "Python Distribution"
        PyPIPkg["PyPI Package<br/>memvid-sdk"]
        SetupPy["setup.py / pyproject.toml<br/>license: Apache-2.0"]
    end
    
    subgraph "Docker Distribution"
        DockerImage["Docker Hub<br/>memvid/cli"]
        ImageLabel["Image labels<br/>org.opencontainers.image.licenses"]
    end
    
    License --> GitHubRepo
    GitHubRepo --> CratesPkg
    GitHubRepo --> NPMPkg
    GitHubRepo --> PyPIPkg
    GitHubRepo --> DockerImage
    
    License -.embedded in.-> CargoToml
    License -.embedded in.-> PackageJson
    License -.embedded in.-> SetupPy
    License -.embedded in.-> ImageLabel
```

**Distribution Requirements:**

Each distribution channel must include:
- A copy of the LICENSE file or reference to it
- License identifier in package metadata
- Preservation of copyright notices from [LICENSE:178]()

Sources: [LICENSE:1-190]()

---

## Rights Granted to Users

The Apache License 2.0 grants users comprehensive rights through two primary mechanisms defined in Sections 2 and 3 of the license.

### Copyright License Grant

Section 2 [LICENSE:66-71]() grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license with the following permissions:

| Permission | Scope |
|------------|-------|
| **Reproduce** | Make copies of the Work |
| **Prepare Derivative Works** | Modify and create derivative versions |
| **Publicly Display** | Show the Work publicly |
| **Publicly Perform** | Execute/run the Work publicly |
| **Sublicense** | Grant licenses to others |
| **Distribute** | Share in Source or Object form |

### Patent License Grant

Section 3 [LICENSE:73-87]() grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free patent license covering:

- Making, using, and selling the Work
- Importing and transferring the Work
- Patent claims necessarily infringed by Contributions

**Patent Retaliation Clause:** If you initiate patent litigation claiming the Work infringes your patents, all patent licenses granted to you terminate on the date litigation is filed [LICENSE:82-87]().

### Permission Flow Diagram

```mermaid
graph LR
    subgraph "Contributors"
        Contributor1["Original Author<br/>Copyright Holder"]
        Contributor2["Code Contributors<br/>Additional Authors"]
    end
    
    subgraph "License Terms"
        Section2["Section 2<br/>Copyright Grant"]
        Section3["Section 3<br/>Patent Grant"]
        Section5["Section 5<br/>Contribution Terms"]
    end
    
    subgraph "Users/Recipients"
        EndUser["End Users<br/>Use, modify, distribute"]
        Commercial["Commercial Users<br/>Proprietary derivatives"]
        Redistributor["Redistributors<br/>Downstream licensing"]
    end
    
    Contributor1 -->|"Grants via"| Section2
    Contributor1 -->|"Grants via"| Section3
    Contributor2 -->|"Submits under"| Section5
    Contributor2 -->|"Grants via"| Section2
    Contributor2 -->|"Grants via"| Section3
    
    Section2 --> EndUser
    Section2 --> Commercial
    Section2 --> Redistributor
    Section3 --> EndUser
    Section3 --> Commercial
    Section3 --> Redistributor
```

Sources: [LICENSE:66-87]()

---

## Contributor Terms

### Submission of Contributions

Section 5 [LICENSE:130-136]() establishes the default terms for contributions:

**Default Rule:** Unless explicitly stated otherwise, any Contribution intentionally submitted for inclusion in the Work is automatically licensed under the Apache License 2.0, without additional terms or conditions.

**Definition of Contribution:** Per Section 1 [LICENSE:48-64](), a "Contribution" means:
- Any work of authorship, including the original version
- Modifications or additions to the Work or Derivative Works
- Intentionally submitted to the Licensor for inclusion
- Communication through electronic mailing lists, source control systems, or issue trackers managed by the Licensor
- Excludes communications marked "Not a Contribution"

### Contribution Lifecycle

```mermaid
graph TB
    Developer["Developer<br/>Creates code/documentation"]
    
    subgraph "Submission Process"
        PR["Pull Request<br/>GitHub submission"]
        IssueTracker["Issue Tracker<br/>Bug reports, features"]
        MailingList["Communication Channels<br/>Discussions"]
    end
    
    subgraph "Contribution Terms"
        Section5Terms["Section 5 Terms<br/>Apache 2.0 by default"]
        CopyrightGrant["Copyright Grant<br/>Section 2 rights"]
        PatentGrant["Patent Grant<br/>Section 3 rights"]
    end
    
    subgraph "Integration"
        MemvidRepo["Memvid Repository<br/>Incorporated work"]
        DownstreamUsers["Downstream Users<br/>Receive full rights"]
    end
    
    Developer --> PR
    Developer --> IssueTracker
    Developer --> MailingList
    
    PR -->|"Submitted under"| Section5Terms
    IssueTracker -->|"Submitted under"| Section5Terms
    MailingList -->|"Submitted under"| Section5Terms
    
    Section5Terms --> CopyrightGrant
    Section5Terms --> PatentGrant
    
    CopyrightGrant --> MemvidRepo
    PatentGrant --> MemvidRepo
    MemvidRepo --> DownstreamUsers
```

**Key Point:** Contributors do not need to sign a separate Contributor License Agreement (CLA). The act of submitting code under the Apache License 2.0 serves as the contribution agreement.

Sources: [LICENSE:48-64](), [LICENSE:130-136]()

---

## Redistribution Requirements

Section 4 [LICENSE:89-128]() establishes specific conditions for redistributing Memvid or derivative works. These requirements apply whether you're distributing the original Work or modified versions, in source or compiled form.

### Mandatory Requirements Table

| Requirement | Description | License Reference |
|-------------|-------------|-------------------|
| **Include License** | Provide copy of Apache License 2.0 | [LICENSE:94-95]() |
| **Mark Modifications** | Modified files must carry prominent change notices | [LICENSE:97-98]() |
| **Retain Notices** | Keep copyright, patent, trademark, attribution notices | [LICENSE:100-104]() |
| **NOTICE File** | Include NOTICE file contents if present (currently N/A) | [LICENSE:106-121]() |

### Redistribution Compliance Flow

```mermaid
graph TB
    subgraph "Your Derivative Work"
        ModifiedCode["Modified Source Code"]
        YourNotices["Your Additional Notices"]
        YourCopyright["Your Copyright Statement"]
    end
    
    subgraph "Required From Original"
        LICENSEFile["Copy of LICENSE<br/>Apache 2.0 text"]
        OriginalCopyright["Original Copyright Notice<br/>Copyright 2026 Memvid"]
        ChangeNotices["Modification Notices<br/>Changed files marked"]
        AttributionNotices["Attribution Notices<br/>From Source form"]
    end
    
    subgraph "Your Distribution Package"
        DistPackage["Distributed Work<br/>Source or Object form"]
    end
    
    ModifiedCode --> DistPackage
    YourNotices --> DistPackage
    YourCopyright --> DistPackage
    
    LICENSEFile -->|"REQUIRED"| DistPackage
    OriginalCopyright -->|"REQUIRED"| DistPackage
    ChangeNotices -->|"REQUIRED"| DistPackage
    AttributionNotices -->|"REQUIRED"| DistPackage
```

### Permitted Modifications

You may [LICENSE:123-128]():
- Add your own copyright statement to modifications
- Provide different license terms for your modifications
- License the derivative work as a whole under different terms

**Condition:** Your use, reproduction, and distribution must still comply with the Apache License 2.0 conditions for the original Work.

Sources: [LICENSE:89-128]()

---

## Disclaimers and Limitations

The Apache License 2.0 includes explicit disclaimers that limit liability and establish the "as-is" nature of the software.

### Warranty Disclaimer

Section 7 [LICENSE:143-151]() provides:

```
THE WORK IS PROVIDED "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND
```

**No Warranties:**
- Title
- Non-infringement
- Merchantability
- Fitness for a particular purpose

**User Responsibility:** You are solely responsible for determining the appropriateness of using or redistributing the Work and assume all risks.

### Limitation of Liability

Section 8 [LICENSE:153-163]() limits contributor liability:

**No Liability For:**
- Direct, indirect, special, incidental, or consequential damages
- Loss of goodwill
- Work stoppage
- Computer failure or malfunction
- Other commercial damages or losses

**Applies To:**
- All contributors
- All legal theories (tort, negligence, contract)
- Even if contributor was advised of possibility of damages

### Liability Framework

```mermaid
graph TB
    subgraph "Memvid Software"
        CoreLib["memvid-core<br/>Rust library"]
        CLITool["memvid-cli<br/>Command line tool"]
        SDKs["SDKs<br/>Node.js, Python"]
        DockerImg["Docker Image<br/>memvid/cli"]
    end
    
    subgraph "License Terms Applied"
        Section7["Section 7<br/>AS IS + No Warranty"]
        Section8["Section 8<br/>No Liability"]
    end
    
    subgraph "User Actions"
        Usage["Use Software"]
        Modification["Modify Software"]
        Redistribution["Redistribute Software"]
        AssumedRisk["User Assumes All Risk"]
    end
    
    CoreLib -.provided under.-> Section7
    CLITool -.provided under.-> Section7
    SDKs -.provided under.-> Section7
    DockerImg -.provided under.-> Section7
    
    Section7 --> AssumedRisk
    Section8 --> AssumedRisk
    
    AssumedRisk --> Usage
    AssumedRisk --> Modification
    AssumedRisk --> Redistribution
```

### Optional Support and Warranty

Section 9 [LICENSE:165-174]() allows you to optionally offer support, warranty, or indemnity when redistributing, but:
- You act on your own behalf only
- You accept sole responsibility
- You must indemnify and hold harmless all contributors

Sources: [LICENSE:143-174]()

---

## Trademark Usage

Section 6 [LICENSE:138-141]() addresses trademark rights:

**Not Granted:** The license does NOT grant permission to use:
- Trade names of the Licensor
- Trademarks
- Service marks
- Product names

**Exception:** Reasonable and customary use in:
- Describing the origin of the Work
- Reproducing the NOTICE file content

**Practical Implication:** You can state "based on Memvid" or "uses Memvid" to describe origin, but cannot use "Memvid" as part of your product's branding in a way that suggests endorsement or origin from the original project.

Sources: [LICENSE:138-141]()

---

## Key Definitions

The license includes precise definitions in Section 1 [LICENSE:7-64]() that establish the scope and meaning of key terms:

### Core Term Definitions

| Term | Definition | License Reference |
|------|------------|-------------------|
| **License** | The terms and conditions for use, reproduction, and distribution | [LICENSE:9-10]() |
| **Licensor** | Copyright owner or entity authorized by copyright owner | [LICENSE:12-13]() |
| **You / Your** | Individual or Legal Entity exercising permissions | [LICENSE:23-24]() |
| **Source** | Preferred form for modifications (source code, documentation, config) | [LICENSE:26-28]() |
| **Object** | Result of transformation of Source (compiled code, generated docs) | [LICENSE:30-33]() |
| **Work** | Work of authorship made available under the License | [LICENSE:35-38]() |
| **Derivative Works** | Work based on the Work representing original authorship | [LICENSE:40-46]() |
| **Contribution** | Work intentionally submitted for inclusion by copyright owner | [LICENSE:48-60]() |
| **Contributor** | Licensor and any entity whose Contribution was incorporated | [LICENSE:62-64]() |

### Legal Entity Definition

For entities, "Legal Entity" [LICENSE:15-21]() means:
- The acting entity PLUS
- All entities that control, are controlled by, or are under common control
- "Control" means:
  - Power to direct management (by contract or otherwise), OR
  - Ownership of 50%+ of outstanding shares, OR
  - Beneficial ownership of the entity

Sources: [LICENSE:7-64]()

---

## How to Comply

### For Users

When using Memvid in your projects:

1. **No additional requirements** for private use or internal modifications
2. **For public use:** Continue to include the Apache License 2.0 notice
3. **For modifications:** You can use the modified code freely, including in proprietary software

### For Redistributors

When redistributing Memvid or derivative works:

```mermaid
graph TD
    Start["Planning to Redistribute"]
    
    Q1{"Modified the<br/>source code?"}
    Q2{"Creating source<br/>distribution?"}
    Q3{"Creating binary<br/>distribution?"}
    
    A1["Add modification notices<br/>to changed files"]
    A2["Include LICENSE file<br/>in source package"]
    A3["Include LICENSE file<br/>in binary package"]
    A4["Retain all copyright notices<br/>from original source"]
    
    Complete["Compliant Distribution"]
    
    Start --> Q1
    Q1 -->|Yes| A1
    Q1 -->|No| Q2
    A1 --> Q2
    
    Q2 -->|Yes| A2
    Q2 -->|No| Q3
    
    Q3 -->|Yes| A3
    Q3 -->|No| A4
    
    A2 --> A4
    A3 --> A4
    A4 --> Complete
```

### For Contributors

When contributing to Memvid:

1. **Understand:** Your contribution is automatically under Apache 2.0 [LICENSE:130-136]()
2. **No CLA required:** Submission serves as agreement
3. **Patent grant:** You grant patent licenses for your contributions [LICENSE:73-87]()
4. **Retain copyright:** You keep copyright to your work while granting broad usage rights

Sources: [LICENSE:1-190]()

---

## License Text Location

The complete Apache License 2.0 text is available at:

- **Repository:** [LICENSE:1-190]()
- **Online:** http://www.apache.org/licenses/LICENSE-2.0

All package distributions (npm, PyPI, Crates.io, Docker Hub) include or reference this license file.

Sources: [LICENSE:1-190]()

---

