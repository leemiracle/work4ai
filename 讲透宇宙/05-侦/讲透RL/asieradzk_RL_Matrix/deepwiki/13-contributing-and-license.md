<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 13 Contributing and License · fetched 2026-12-07 -->

# Contributing and License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RLMatrix.sln](RLMatrix.sln)
- [RLMatrixDualLicense.md](RLMatrixDualLicense.md)
- [examples/Godot/BallBalance/.godot/editor/BallBalanceEnv.cs-folding-81ddcb1f0d1d89e4c4ee56ed09a7d3ff.cfg](examples/Godot/BallBalance/.godot/editor/BallBalanceEnv.cs-folding-81ddcb1f0d1d89e4c4ee56ed09a7d3ff.cfg)

</details>



This document describes the licensing model for RLMatrix and guidelines for contributing to the project. RLMatrix uses a dual-license system that provides free use under the MIT License for individuals, academic institutions, and small organizations, while requiring a commercial license for larger entities. Understanding which license applies to your use case is essential before using or contributing to RLMatrix.

For information about the package structure and distribution of RLMatrix components, see [Package Structure](#1.2).

## License Overview

RLMatrix operates under a **dual-license model** that balances open-source accessibility with commercial sustainability. The framework and all its components (RLMatrix, RLMatrix.Common, RLMatrix.Toolkit, RLMatrix.Server, RLMatrix.Remote, RLMatrix.Dashboard, RLMatrix.Godot) are licensed under either the MIT License or a Commercial License, depending on the user's organizational characteristics.

### License Selection Criteria

```mermaid
graph TD
    Start["User wants to use RLMatrix"]
    CheckType{"Is user an individual,<br/>academic institution, or<br/>small organization?"}
    CheckCapital{"Does organization have<br/>capital/value > $100,000 USD?"}
    CheckRevenue{"Does organization have<br/>annual revenue > $100,000 USD?"}
    CheckAffiliate{"Is organization a subsidiary,<br/>parent, or affiliate of<br/>company meeting above criteria?"}
    
    UseMIT["Use under MIT License<br/>(Free)"]
    NeedCommercial["Requires Commercial License<br/>(Contact adrian@sieradzki.io)"]
    
    Start --> CheckType
    CheckType -->|Individual/Academic| UseMIT
    CheckType -->|Organization| CheckCapital
    CheckCapital -->|No| CheckRevenue
    CheckCapital -->|Yes| NeedCommercial
    CheckRevenue -->|No| CheckAffiliate
    CheckRevenue -->|Yes| NeedCommercial
    CheckAffiliate -->|No| UseMIT
    CheckAffiliate -->|Yes| NeedCommercial
```

**Sources:** [RLMatrixDualLicense.md:17-29]()

### Dual License Structure

| License Type | Eligibility | Cost | Use Cases |
|--------------|-------------|------|-----------|
| **MIT License** | Individuals, academic institutions, organizations with capital < $100k USD AND revenue < $100k USD AND not affiliated with larger entities | Free | Research, education, indie game development, personal projects, small business applications |
| **Commercial License** | Organizations with capital ≥ $100k USD OR revenue ≥ $100k USD OR subsidiaries/affiliates of such companies | Contact for pricing | Enterprise applications, commercial products at scale, large corporation usage |

**Sources:** [RLMatrixDualLicense.md:5-29]()

## MIT License Terms

The MIT License portion of RLMatrix provides permissive terms for eligible users, allowing commercial use, modification, and distribution.

### MIT License Text

The MIT License for RLMatrix grants the following permissions [RLMatrixDualLicense.md:7-13]():

- **Use**: Run RLMatrix for any purpose
- **Copy**: Create copies of the software
- **Modify**: Make changes to the source code
- **Merge**: Combine with other software
- **Publish**: Make the software available publicly
- **Distribute**: Share with others
- **Sublicense**: Grant these rights to others
- **Sell**: Include in commercial products (for eligible users)

### Key Requirements for MIT License Users

When using RLMatrix under the MIT License, you must:

1. **Include License Notice**: Include the full text of the Comprehensive Dual License Agreement with any distribution [RLMatrixDualLicense.md:49-52]()
2. **Retain Attribution**: Keep all copyright, patent, trademark, and attribution notices from the source [RLMatrixDualLicense.md:51]()
3. **Indicate Modifications**: Clearly mark any changes made to RLMatrix [RLMatrixDualLicense.md:52]()

### Permitted Commercial Activities Under MIT License

For users qualifying for the MIT License, the following commercial activities are explicitly permitted [RLMatrixDualLicense.md:39-44]():

- Creating and selling games or software that incorporate RLMatrix
- Developing and monetizing products or services built with RLMatrix
- Using RLMatrix in commercial projects, including game development
- No additional fees beyond the eligibility criteria in Section 2

**Sources:** [RLMatrixDualLicense.md:5-14](), [RLMatrixDualLicense.md:39-52]()

## Commercial License Requirements

Organizations that meet any of the following criteria must obtain a commercial license [RLMatrixDualLicense.md:15-23]():

### Commercial License Criteria

```mermaid
graph LR
    subgraph "Requires Commercial License"
        Capital["Capital or value<br/>≥ $100,000 USD"]
        Revenue["Annual revenue<br/>≥ $100,000 USD"]
        Affiliate["Subsidiary, parent, or affiliate<br/>of company meeting criteria"]
    end
    
    Commercial["Commercial License Required<br/>Contact: adrian@sieradzki.io"]
    
    Capital --> Commercial
    Revenue --> Commercial
    Affiliate --> Commercial
```

### Transition to Commercial License

If an entity initially qualifies for the MIT License but later meets commercial license criteria, they must transition within 30 days [RLMatrixDualLicense.md:103-105]():

1. Entity experiences growth exceeding $100k capital/revenue threshold
2. Entity becomes affiliated with larger organization
3. **Required Action**: Obtain commercial license within 30 days
4. Contact: adrian@sieradzki.io

**Sources:** [RLMatrixDualLicense.md:15-29](), [RLMatrixDualLicense.md:103-105]()

## Derivative Works and Partial Code Usage

A critical aspect of RLMatrix licensing is that **all derivative works and partial code usage** are subject to the same dual-license terms.

### Scope of Application

The dual-license terms apply to [RLMatrixDualLicense.md:67-73]():

```mermaid
graph TB
    RLMatrix["RLMatrix Source Code"]
    
    subgraph "Subject to Dual License"
        Complete["Complete derivative works<br/>or modifications"]
        Partial["Partial code usage:<br/>functions, classes, algorithms"]
        Snippets["Code snippets"]
        Derived["Any software incorporating<br/>or derived from any part"]
    end
    
    RLMatrix --> Complete
    RLMatrix --> Partial
    RLMatrix --> Snippets
    RLMatrix --> Derived
    
    Complete --> License["Must comply with<br/>Dual License Agreement"]
    Partial --> License
    Snippets --> License
    Derived --> License
```

### Requirements for Derivative Works

When creating works derived from or incorporating RLMatrix code [RLMatrixDualLicense.md:74-84]():

#### For MIT-Licensed Derivatives

1. Work MUST be licensed under the Comprehensive Dual License Agreement
2. Include copy of entire license agreement with distribution
3. State clearly that it uses/is based on RLMatrix
4. Include link to original RLMatrix project

#### For Commercially-Licensed Derivatives

1. Terms of commercial license apply to the work
2. Distribution must comply with commercial license terms

### User Requirements for Derivative Works

Users of derivative works or partial code are subject to the same criteria as original RLMatrix users [RLMatrixDualLicense.md:85-93]():

| User Type | License Required |
|-----------|------------------|
| Meets MIT criteria (< $100k capital/revenue, not affiliated) | May use under MIT terms |
| Meets commercial criteria (≥ $100k capital/revenue OR affiliated) | MUST obtain commercial license |

**Important**: A derivative work created under MIT License still requires commercial licensing for users meeting commercial criteria [RLMatrixDualLicense.md:90]().

### No Circumvention Provision

The use of derivative works, partial code, or any incorporation of RLMatrix does not exempt entities from commercial licensing requirements [RLMatrixDualLicense.md:97-98]().

**Sources:** [RLMatrixDualLicense.md:66-102]()

## Contributing to RLMatrix

RLMatrix welcomes contributions from the community. The project is hosted at https://github.com/asieradzk/RL_Matrix.

### Contribution License Agreement

By submitting modifications to RLMatrix, contributors agree that their contributions will be licensed under the same Comprehensive Dual License Agreement [RLMatrixDualLicense.md:57-60]():

```mermaid
sequenceDiagram
    participant Contributor
    participant GitHub as "GitHub Repository"
    participant Project as "RLMatrix Project"
    participant License as "Dual License Agreement"
    
    Contributor->>GitHub: Submit Pull Request
    Note over Contributor,GitHub: Contribution includes code changes
    GitHub->>Project: Review contribution
    Project->>License: Contribution licensed under<br/>Dual License Agreement
    License->>Contributor: Grants same rights as MIT License<br/>for eligible users
    License->>License: Requires commercial license<br/>for commercial users
```

### Intellectual Property

Contributors should note [RLMatrixDualLicense.md:62-63]():

- This license does not grant rights to use RLMatrix trademarks, service marks, or logos
- Use of such marks requires separate written permission from the copyright holder

### Project Structure

The RLMatrix solution consists of multiple projects [RLMatrix.sln:6-45]():

| Project | Path | Type | Purpose |
|---------|------|------|---------|
| RLMatrix | `src/RLMatrix/RLMatrix.csproj` | Core Library | RL algorithms (PPO, DQN, GAIL) |
| RLMatrix.Common | `src/RLMatrix.Common/RLMatrix.Common.csproj` | Shared Library | Common types and options |
| RLMatrix.Toolkit | `src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj` | Source Generator | Compile-time code generation |
| RLMatrix.Server | `src/RLMatrix.Server/RLMatrix.Server.csproj` | Server | Distributed training hub |
| RLMatrix.Remote | `src/RLMatrix.Remote/RLMatrix.Remote.csproj` | Client Library | Remote agent infrastructure |
| RLMatrix.Common.Remote | `src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj` | Shared Library | SignalR client utilities |
| RLMatrix.Dashboard | `src/RLMatrix.Dashboard/RLMatrix.Dashboard.csproj` | Web Application | Blazor monitoring UI |

### Example Projects

The repository includes example projects demonstrating various features [RLMatrix.sln:10-39]():

- **CartPole-v1**: Basic PPO/DQN training example
- **LunarLander**: Continuous control example
- **BallBalance** (Godot): Game engine integration example
- **CartPole-v1-Server/Client**: Networked training example

**Sources:** [RLMatrixDualLicense.md:57-63](), [RLMatrix.sln:1-173]()

## Enforcement and Compliance

RLMatrix maintains strict enforcement mechanisms to protect the dual-license model.

### Audit Rights

By using RLMatrix, users agree to [RLMatrixDualLicense.md:107-112]():

1. **Proof of Eligibility**: May be requested for MIT License use
2. **Financial Information**: Must be provided within one month of request to verify eligibility
3. **Audit Cooperation**: Must cooperate with audits and provide necessary information

### Violation Penalties

License violations result in immediate termination and the following penalties [RLMatrixDualLicense.md:113-123]():

| Violation Type | Penalty |
|----------------|---------|
| Each instance of unauthorized use | $300,000 USD |
| Continued unauthorized use per day (after notification) | $10,000 USD per day |
| Legal fees and costs | Full payment required |
| Additional damages | As determined by court |

```mermaid
graph TD
    Violation["License Violation Detected"]
    Notification["Notification sent to violator"]
    Immediate["Immediate license termination"]
    
    OneTime["One-time fee:<br/>$300,000 USD per instance"]
    Daily["Daily fee:<br/>$10,000 USD per day<br/>for continued violation"]
    Legal["Legal fees and costs"]
    Additional["Additional damages"]
    
    Violation --> Notification
    Notification --> Immediate
    Immediate --> OneTime
    Notification --> Daily
    Immediate --> Legal
    Immediate --> Additional
```

### Termination Conditions

License may be terminated for [RLMatrixDualLicense.md:124-126]():

- Failure to comply with agreement terms
- Failure to provide requested information
- Refusal to cooperate with audit

Upon termination:
- Cease all use of RLMatrix
- Destroy all copies in possession

### Retroactive License Changes

The project reserves the right to modify license terms, with changes applying retroactively [RLMatrixDualLicense.md:140-142]():

- Changes effective immediately upon online posting
- Apply retroactively to all existing versions
- Apply to all derivative works and partial implementations
- Users responsible for checking for updates and ensuring compliance

**Sources:** [RLMatrixDualLicense.md:107-126](), [RLMatrixDualLicense.md:140-142]()

## Warranty and Liability

### Warranty Disclaimer

RLMatrix is provided "AS IS" without warranty of any kind [RLMatrixDualLicense.md:132-134]():

- No express or implied warranties
- No warranties of merchantability
- No warranties of fitness for particular purpose
- No warranties of non-infringement

### Export Compliance

Users are responsible for complying with all applicable export and re-export control laws and regulations [RLMatrixDualLicense.md:136-138]().

**Sources:** [RLMatrixDualLicense.md:132-138]()

## Governing Law

This agreement is governed by the laws of Poland, and any disputes will be resolved in Polish courts [RLMatrixDualLicense.md:128-130]().

**Sources:** [RLMatrixDualLicense.md:128-130]()

## Contact Information

For licensing questions, commercial license inquiries, contribution discussions, or any concerns:

**Adrian Sieradzki**  
Email: adrian@sieradzki.io

### Common Contact Reasons

| Inquiry Type | Action |
|--------------|--------|
| Commercial license purchase | Contact adrian@sieradzki.io |
| License clarification (uncertain which applies) | Contact adrian@sieradzki.io |
| Contribution guidelines | Review this page, submit PR to GitHub |
| Trademark usage permission | Contact adrian@sieradzki.io |
| Transition from MIT to Commercial | Contact adrian@sieradzki.io within 30 days |

**Sources:** [RLMatrixDualLicense.md:144-147]()

## Summary of Key License Points

```mermaid
graph TB
    subgraph "Free MIT License"
        MIT_Who["Individual, academic,<br/>small org < $100k"]
        MIT_What["Use, modify, distribute,<br/>commercial products allowed"]
        MIT_Req["Include license,<br/>retain attribution"]
    end
    
    subgraph "Paid Commercial License"
        Comm_Who["Organization ≥ $100k<br/>capital/revenue<br/>OR affiliate"]
        Comm_What["Contact for terms<br/>adrian@sieradzki.io"]
        Comm_Req["30-day transition<br/>if criteria met"]
    end
    
    subgraph "All Licenses"
        All_Deriv["Derivative works<br/>subject to same terms"]
        All_Partial["Partial code usage<br/>subject to same terms"]
        All_Enforce["Audit rights,<br/>violation penalties"]
    end
    
    MIT_Who --> MIT_What
    MIT_What --> MIT_Req
    
    Comm_Who --> Comm_What
    Comm_What --> Comm_Req
    
    MIT_Req --> All_Deriv
    Comm_Req --> All_Deriv
    All_Deriv --> All_Partial
    All_Partial --> All_Enforce
```

**Sources:** [RLMatrixDualLicense.md:1-147]()