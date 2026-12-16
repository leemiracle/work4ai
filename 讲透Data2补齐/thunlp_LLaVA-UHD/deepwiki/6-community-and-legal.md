<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLaVA-UHD · page 6 Community and Legal · fetched 2026-11-22 -->

# Community and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [VLMEvalKit/docs/en/advanced_guides/Contributors.md](VLMEvalKit/docs/en/advanced_guides/Contributors.md)

</details>



This document provides information about the community structure, contributor ecosystem, and legal framework governing the LLaVA-UHD repository. It covers communication channels, contribution workflows, and licensing terms for both the LLaVA-UHD v2 system and the VLMEvalKit framework. For detailed contributor recognition, see [Contributors and Acknowledgments](#6.1). For comprehensive license terms, see [License](#6.2).

## Overview

The LLaVA-UHD repository contains two distinct systems with separate but overlapping contributor bases. The LLaVA-UHD v2 model is developed by the core LLaVA-UHD team, while VLMEvalKit has evolved into a community-driven project with 20+ active contributors. Both systems are licensed under Apache License 2.0, permitting broad commercial and academic use with minimal restrictions.

## Community Structure

### Contributor Ecosystem

The repository has a dual-contributor model reflecting its two-system architecture:

```mermaid
graph TB
    subgraph "LLaVA-UHD v2 Contributors"
        CORE_TEAM["LLaVA-UHD<br/>Core Team"]
        MODEL_DEV["Model Development"]
        TRAINING["Training Pipeline"]
        DOCS_UHDA["LLaVA Documentation"]
    end
    
    subgraph "VLMEvalKit Contributors"
        MAJOR_CONTRIB["Major Contributors<br/>3+ Contributions"]
        COMMUNITY["Community Contributors"]
        DOCS_VLM["VLMEvalKit Documentation"]
        
        subgraph "Notable Contributors"
            AMITBCP["amitbcp<br/>MUIRBench, Phi-3.5, VILA"]
            CZCZUP["czczup<br/>InternVL Series"]
            DSEIDLI["DseidLi<br/>LLaVA-OneVision, GQA"]
            MAYUBO["mayubo2333<br/>MMLongBench, SlideVQA"]
            SUNHAILONG["sun-hailong<br/>A-OKVQA, Parrot"]
            PHOENIXZ["PhoenixZ810<br/>Video-ChatGPT"]
            CUIUNBO["Cuiunbo<br/>MiniCPM-V Series"]
        end
    end
    
    subgraph "Shared Infrastructure"
        GITHUB_REPO["GitHub Repository<br/>github.com/thunlp/LLaVA-UHD"]
        ISSUES["Issue Tracking"]
        PULL_REQUESTS["Pull Requests"]
    end
    
    CORE_TEAM --> MODEL_DEV
    CORE_TEAM --> TRAINING
    CORE_TEAM --> DOCS_UHDA
    
    MAJOR_CONTRIB --> AMITBCP
    MAJOR_CONTRIB --> CZCZUP
    MAJOR_CONTRIB --> DSEIDLI
    MAJOR_CONTRIB --> MAYUBO
    MAJOR_CONTRIB --> SUNHAILONG
    MAJOR_CONTRIB --> PHOENIXZ
    MAJOR_CONTRIB --> CUIUNBO
    
    COMMUNITY --> DOCS_VLM
    
    MODEL_DEV --> GITHUB_REPO
    DOCS_UHDA --> GITHUB_REPO
    MAJOR_CONTRIB --> GITHUB_REPO
    COMMUNITY --> GITHUB_REPO
    DOCS_VLM --> GITHUB_REPO
    
    GITHUB_REPO --> ISSUES
    GITHUB_REPO --> PULL_REQUESTS
```

**VLMEvalKit Major Contributors**

Contributors with 3+ significant contributions are recognized in [VLMEvalKit/docs/en/advanced_guides/Contributors.md:3-16](). The following table summarizes their contributions:

| Contributor | GitHub Handle | Key Contributions |
|-------------|---------------|-------------------|
| Amit | `amitbcp` | MUIRBench, Phi-3.5, Idefics3, VILA, xGen-MM |
| Czczup | `czczup` | InternVL Series (V1.5, Mini-InternVL, V2) |
| DseidLi | `DseidLi` | LLaVA-OneVision, GQA, ReadTheDocs site |
| Mayubo | `mayubo2333` | MMLongBench, SlideVQA, DUDE |
| Sun Hailong | `sun-hailong` | A-OKVQA, Parrot, MMMB, MTL-MMBench |
| PhoenixZ | `PhoenixZ810` | Video-ChatGPT, Chat-UniVI, Llama-VID |
| Cuiunbo | `Cuiunbo` | OmniLMM-12B, MiniCPM-V Series |

Sources: [VLMEvalKit/docs/en/advanced_guides/Contributors.md:1-22]()

### Communication Channels

The repository provides multiple channels for community interaction:

```mermaid
graph LR
    subgraph "Primary Channels"
        GITHUB["GitHub Repository<br/>Issues & Pull Requests"]
        DISCORD["Discord Server<br/>Invite: evDT4GZmxN"]
    end
    
    subgraph "Publication Venues"
        ARXIV["ArXiv Papers<br/>Research Publications"]
        LEADERBOARD["OpenCompass Leaderboard<br/>Model Performance"]
    end
    
    subgraph "Documentation Access"
        READTHEDOCS["ReadTheDocs Site<br/>Hosted Documentation"]
        HUGGINGFACE["HuggingFace Hub<br/>Model Weights & Datasets"]
    end
    
    USER["User/Developer"]
    
    USER -->|"Bug Reports<br/>Feature Requests"| GITHUB
    USER -->|"Real-time Help<br/>Discussions"| DISCORD
    USER -->|"Research Updates"| ARXIV
    USER -->|"Benchmark Results"| LEADERBOARD
    USER -->|"Setup Guides"| READTHEDOCS
    USER -->|"Download Models"| HUGGINGFACE
```

**Channel Purposes:**

| Channel | Purpose | Link Format |
|---------|---------|-------------|
| GitHub Issues | Bug reports, feature requests, technical questions | Standard GitHub issue tracker |
| Discord Server | Real-time help, community discussions | Invite code: `evDT4GZmxN` |
| ArXiv | Research paper publications and updates | Research publication platform |
| OpenCompass Leaderboard | Benchmark performance tracking | Community leaderboard |
| ReadTheDocs | Comprehensive documentation access | Documentation hosting |
| HuggingFace Hub | Model weights and dataset distribution | Model repository |

Sources: README.md references from cluster diagrams

### Contribution Workflow

Contributors can participate through multiple pathways depending on their focus area:

```mermaid
flowchart TB
    START["Contributor"]
    
    subgraph "Contribution Types"
        MODEL_CONTRIB["Model Integration<br/>New VLM Support"]
        BENCHMARK_CONTRIB["Benchmark Addition<br/>New Dataset Support"]
        BUG_FIX["Bug Fixes<br/>Code Improvements"]
        DOC_CONTRIB["Documentation<br/>Improvements"]
    end
    
    subgraph "Development Process"
        FORK["Fork Repository"]
        IMPLEMENT["Implement Changes"]
        TEST["Run Tests"]
        PR["Submit Pull Request"]
    end
    
    subgraph "Review Process"
        CODE_REVIEW["Code Review<br/>by Maintainers"]
        CI_CHECK["CI/CD Checks<br/>Automated Testing"]
        MERGE["Merge to Main"]
    end
    
    subgraph "Recognition"
        CONTRIBUTORS_MD["Added to<br/>Contributors.md"]
        MAJOR_CONTRIB["Major Contributor<br/>Recognition"]
    end
    
    START --> MODEL_CONTRIB
    START --> BENCHMARK_CONTRIB
    START --> BUG_FIX
    START --> DOC_CONTRIB
    
    MODEL_CONTRIB --> FORK
    BENCHMARK_CONTRIB --> FORK
    BUG_FIX --> FORK
    DOC_CONTRIB --> FORK
    
    FORK --> IMPLEMENT
    IMPLEMENT --> TEST
    TEST --> PR
    
    PR --> CODE_REVIEW
    PR --> CI_CHECK
    
    CODE_REVIEW --> MERGE
    CI_CHECK --> MERGE
    
    MERGE --> CONTRIBUTORS_MD
    CONTRIBUTORS_MD -->|"3+ Contributions"| MAJOR_CONTRIB
```

**Key Files for Contributors:**

- **Model Integration**: Implement `generate_inner()` in `vlmeval/vlm/` directory
- **Benchmark Integration**: Add dataset class inheriting from `ImageBaseDataset` in `vlmeval/dataset/`
- **Documentation**: Update files in `VLMEvalKit/docs/en/` or `docs/` directory
- **Recognition**: Contributors automatically added to [VLMEvalKit/docs/en/advanced_guides/Contributors.md:17-22]()

Sources: [VLMEvalKit/docs/en/advanced_guides/Contributors.md:1-22](), Development Guide references

## Legal Framework

### License Structure

Both LLaVA-UHD v2 and VLMEvalKit are licensed under Apache License 2.0, providing broad permissions for use, modification, and distribution:

```mermaid
graph TB
    subgraph "Apache License 2.0 Framework"
        LICENSE_FILE["LICENSE<br/>Apache-2.0 Full Text"]
        
        subgraph "Grant of Rights"
            COPYRIGHT["Copyright License<br/>Reproduce, Modify, Distribute"]
            PATENT["Patent License<br/>Use, Sell, Transfer"]
        end
        
        subgraph "Key Permissions"
            COMMERCIAL["Commercial Use<br/>Allowed"]
            MODIFICATION["Modification<br/>Allowed"]
            DISTRIBUTION["Distribution<br/>Allowed"]
            PRIVATE_USE["Private Use<br/>Allowed"]
        end
        
        subgraph "Requirements"
            LICENSE_INCLUDE["Include License Copy"]
            STATE_CHANGES["State Modifications"]
            PRESERVE_NOTICES["Preserve Copyright Notices"]
            NOTICE_FILE["Include NOTICE if Present"]
        end
        
        subgraph "Protections"
            NO_LIABILITY["No Liability<br/>AS-IS Basis"]
            NO_WARRANTY["No Warranty<br/>Express or Implied"]
            NO_TRADEMARK["No Trademark Rights"]
        end
    end
    
    LICENSE_FILE --> COPYRIGHT
    LICENSE_FILE --> PATENT
    
    COPYRIGHT --> COMMERCIAL
    COPYRIGHT --> MODIFICATION
    COPYRIGHT --> DISTRIBUTION
    COPYRIGHT --> PRIVATE_USE
    
    COMMERCIAL --> LICENSE_INCLUDE
    MODIFICATION --> STATE_CHANGES
    DISTRIBUTION --> PRESERVE_NOTICES
    
    LICENSE_INCLUDE --> NO_LIABILITY
    STATE_CHANGES --> NO_WARRANTY
    PRESERVE_NOTICES --> NO_TRADEMARK
```

**License Location and Structure:**

- **Primary License File**: [LICENSE:1-202]()
- **License Version**: Apache License 2.0, January 2004
- **Official URL**: http://www.apache.org/licenses/

Sources: [LICENSE:1-202]()

### Usage Rights Summary

The Apache License 2.0 grants users the following rights without charge:

| Permission | Scope | Requirements |
|------------|-------|--------------|
| **Use** | Commercial and non-commercial | Include license copy [LICENSE:66-71]() |
| **Modification** | Create derivative works | State changes made [LICENSE:97-98]() |
| **Distribution** | Source or binary form | Preserve copyright notices [LICENSE:100-104]() |
| **Patent Grant** | Use covered patents | No patent litigation [LICENSE:73-87]() |
| **Sublicensing** | Grant sublicenses | Follow license terms [LICENSE:66-71]() |

**Key Restrictions:**

- **No Warranty**: Software provided "AS IS" without warranties [LICENSE:143-151]()
- **No Liability**: Contributors not liable for damages [LICENSE:153-163]()
- **No Trademark Rights**: License does not grant use of trademarks [LICENSE:138-141]()

Sources: [LICENSE:66-87](), [LICENSE:89-129](), [LICENSE:138-163]()

### Redistribution Requirements

When redistributing the work or derivative works, you must comply with the following conditions outlined in [LICENSE:89-129]():

```mermaid
flowchart TD
    REDISTRIBUTE["Redistribute Work<br/>or Derivative"]
    
    subgraph "Required Actions"
        REQ1["Include Copy of<br/>Apache License 2.0"]
        REQ2["Mark Modified Files<br/>with Change Notices"]
        REQ3["Retain Copyright Notices<br/>from Source Form"]
        REQ4["Include NOTICE File<br/>if Present"]
    end
    
    subgraph "Permitted Locations"
        LOC1["In NOTICE Text File"]
        LOC2["In Source Documentation"]
        LOC3["In Generated Display"]
    end
    
    subgraph "Optional Actions"
        OPT1["Add Own Copyright<br/>to Modifications"]
        OPT2["Provide Different License<br/>for Modifications Only"]
    end
    
    REDISTRIBUTE --> REQ1
    REDISTRIBUTE --> REQ2
    REDISTRIBUTE --> REQ3
    REDISTRIBUTE --> REQ4
    
    REQ4 --> LOC1
    REQ4 --> LOC2
    REQ4 --> LOC3
    
    REDISTRIBUTE -.may.-> OPT1
    REDISTRIBUTE -.may.-> OPT2
```

**Redistribution Checklist:**

1. ✓ Include copy of [LICENSE:1-202]()
2. ✓ Mark modified files with prominent change notices [LICENSE:97-98]()
3. ✓ Retain all copyright, patent, trademark notices from source [LICENSE:100-104]()
4. ✓ Include NOTICE file content if present [LICENSE:106-121]()
5. ✓ (Optional) Add your own copyright statements [LICENSE:123]()

Sources: [LICENSE:89-129]()

### Contribution Terms

Contributions submitted to the repository are governed by the following terms from [LICENSE:130-136]():

**Submission Agreement:**

Unless explicitly stated otherwise, any contribution intentionally submitted for inclusion becomes subject to Apache License 2.0 terms without additional conditions. This means:

- Contributors grant the same rights they receive under the license
- No separate Contributor License Agreement (CLA) required
- Contributions automatically licensed under Apache 2.0
- Separate license agreements may override these default terms

**Contributor Definition:**

Per [LICENSE:62-64](), a "Contributor" means the Licensor and any individual or Legal Entity whose Contribution has been accepted and incorporated into the Work.

**Contribution Definition:**

Per [LICENSE:48-60](), a "Contribution" includes:
- Original version of the Work
- Modifications or additions to the Work
- Modifications to Derivative Works
- Intentionally submitted work by copyright owner or authorized entity

Sources: [LICENSE:48-64](), [LICENSE:130-136]()

### Patent License Terms

The Apache License 2.0 includes explicit patent protections defined in [LICENSE:73-87]():

```mermaid
graph TB
    PATENT_GRANT["Patent License Grant<br/>LICENSE:73-87"]
    
    subgraph "Grant Scope"
        PERPETUAL["Perpetual & Worldwide"]
        NO_CHARGE["No-Charge & Royalty-Free"]
        IRREVOCABLE["Irrevocable<br/>with exception"]
    end
    
    subgraph "Permitted Actions"
        MAKE["Make & Have Made"]
        USE["Use"]
        SELL["Offer to Sell & Sell"]
        IMPORT["Import"]
        TRANSFER["Transfer"]
    end
    
    subgraph "Applies To"
        CLAIMS["Patent Claims<br/>Necessarily Infringed"]
        CONTRIB_ALONE["By Contribution Alone"]
        CONTRIB_COMBINED["By Contribution + Work"]
    end
    
    subgraph "Termination Clause"
        LITIGATION["Patent Litigation Filed"]
        TERMINATE["Patent License<br/>Terminates"]
    end
    
    PATENT_GRANT --> PERPETUAL
    PATENT_GRANT --> NO_CHARGE
    PATENT_GRANT --> IRREVOCABLE
    
    PERPETUAL --> MAKE
    PERPETUAL --> USE
    PERPETUAL --> SELL
    PERPETUAL --> IMPORT
    PERPETUAL --> TRANSFER
    
    MAKE -.covers.-> CLAIMS
    CLAIMS --> CONTRIB_ALONE
    CLAIMS --> CONTRIB_COMBINED
    
    LITIGATION --> TERMINATE
    IRREVOCABLE -.exception.-> LITIGATION
```

**Patent License Summary:**

- **Coverage**: Only patents necessarily infringed by contributions
- **Termination**: License terminates if you file patent litigation claiming infringement
- **Scope**: Applies to making, using, selling, importing, and transferring the Work

Sources: [LICENSE:73-87]()

### Disclaimer and Liability

The license includes important disclaimers regarding warranties and liability:

**Warranty Disclaimer** ([LICENSE:143-151]()):
- Work provided "AS IS" without warranties
- No warranties of title, non-infringement, merchantability, or fitness
- User assumes all risks for appropriateness of use
- User responsible for determining if redistribution is appropriate

**Liability Limitation** ([LICENSE:153-163]()):
- No contributor liable for damages (direct, indirect, special, incidental, consequential)
- Includes damages from loss of goodwill, work stoppage, computer failure, commercial losses
- Applies under any legal theory (tort, contract, etc.)
- Exception: deliberate and grossly negligent acts under applicable law

**Acceptance of Additional Liability** ([LICENSE:165-174]()):
- Redistributors may offer support, warranty, or indemnity for a fee
- Such obligations are redistributor's sole responsibility
- Redistributor must indemnify and hold harmless all contributors

Sources: [LICENSE:143-174]()

## Integration with Documentation

The legal and community information is integrated throughout the documentation system:

| Document Location | Content Type | Purpose |
|-------------------|--------------|---------|
| [LICENSE:1-202]() | Legal text | Full Apache 2.0 license terms |
| [VLMEvalKit/docs/en/advanced_guides/Contributors.md:1-22]() | Contributor list | Recognition of VLMEvalKit contributors |
| README.md | Community links | Discord, GitHub, ArXiv references |
| Documentation pages | Attribution | License and contributor acknowledgments |

For documentation system details, see [Documentation System](#5). For specific contributor recognition, see [Contributors and Acknowledgments](#6.1). For detailed license analysis, see [License](#6.2).

Sources: [LICENSE:1-202](), [VLMEvalKit/docs/en/advanced_guides/Contributors.md:1-22]()

---

