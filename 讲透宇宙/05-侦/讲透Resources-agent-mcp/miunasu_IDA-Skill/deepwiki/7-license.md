<!-- source: DeepWiki mcp.deepwiki.com · repo miunasu/IDA-Skill · page 7 License · fetched 2026-11-16 -->

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document describes the licensing terms under which IDA-Skill is distributed. It explains the GNU Affero General Public License v3.0 (AGPL-3.0), the specific rights and obligations it imposes, and how the license applies to different usage scenarios of the IDA-Skill system.

**Sources:** [LICENSE:1-662]()

---

## License Overview

IDA-Skill is released under the **GNU Affero General Public License v3.0** (AGPL-3.0), a copyleft license that ensures all users of the software—including those interacting with it over a network—have access to the source code and the freedom to modify and redistribute it.

The full license text is located in [LICENSE:1-662]().

### Key License Information

| Property | Value |
|----------|-------|
| **License Type** | GNU Affero General Public License v3.0 |
| **License Version** | Version 3, 19 November 2007 |
| **Copyright Holder** | Free Software Foundation, Inc. |
| **License URL** | https://www.gnu.org/licenses/agpl-3.0.html |
| **SPDX Identifier** | AGPL-3.0-or-later |

**Sources:** [LICENSE:1-7]()

---

## AGPL-3.0 vs GPL-3.0: Network Server Provision

The AGPL differs from the standard GPL in one critical aspect: **network server provision**. This is particularly relevant for IDA-Skill when deployed as part of an AI Agent service.

```mermaid
graph TB
    subgraph "GPL-3.0 Scenario"
        GPL_Deploy["Deploy Modified IDA-Skill<br/>on Internal Server"]
        GPL_Network["Users Interact via Network<br/>(No Binary Distribution)"]
        GPL_Obligation["No Source Code<br/>Distribution Required"]
        
        GPL_Deploy --> GPL_Network
        GPL_Network --> GPL_Obligation
    end
    
    subgraph "AGPL-3.0 Requirement"
        AGPL_Deploy["Deploy Modified IDA-Skill<br/>on Network Server"]
        AGPL_Network["Users Interact Remotely<br/>(e.g., AI Agent API)"]
        AGPL_Obligation["MUST Provide Source Code<br/>to Network Users"]
        AGPL_Mechanism["Network Download Mechanism<br/>Required (Section 13)"]
        
        AGPL_Deploy --> AGPL_Network
        AGPL_Network --> AGPL_Obligation
        AGPL_Obligation --> AGPL_Mechanism
    end
    
    GPL_Obligation -.->|"AGPL Closes<br/>This Loophole"| AGPL_Obligation
```

**Sources:** [LICENSE:8-57](), [LICENSE:540-560]()

### Section 13: Remote Network Interaction

The AGPL's defining feature is Section 13, which states:

> "If you modify the Program, your modified version must prominently offer all users interacting with it remotely through a computer network... an opportunity to receive the Corresponding Source"

This applies when:
- IDA-Skill is modified and deployed on a server
- Users interact with it remotely (e.g., through an AI Agent platform)
- The service does not distribute binaries to users

In such scenarios, you must provide a mechanism (e.g., download link) for users to access the source code.

**Sources:** [LICENSE:540-560]()

---

## Core License Terms

### Definitions

| Term | Definition (from License) | Line Reference |
|------|---------------------------|----------------|
| **The Program** | Any copyrightable work licensed under AGPL-3.0 (IDA-Skill) | [LICENSE:68-69]() |
| **Covered Work** | Either the unmodified Program or a work based on the Program | [LICENSE:77-78]() |
| **Source Code** | Preferred form of the work for making modifications | [LICENSE:102-103]() |
| **Corresponding Source** | All source code needed to generate, install, and run the object code | [LICENSE:122-133]() |
| **Convey** | Any kind of propagation that enables other parties to make or receive copies | [LICENSE:87-89]() |

**Sources:** [LICENSE:61-140]()

### Permissions

```mermaid
graph LR
    subgraph "Section 2: Basic Permissions"
        Run["Run<br/>Unmodified Program"]
        Make["Make and Run<br/>Private Copies"]
        Propagate["Propagate<br/>Covered Works"]
    end
    
    subgraph "Section 4: Verbatim Copies"
        CopySource["Copy Source Code<br/>Verbatim"]
        PublishNotice["Publish Copyright<br/>and License Notices"]
        ChargePrice["May Charge<br/>Any Price"]
    end
    
    subgraph "Section 5: Modified Versions"
        ModifySource["Modify<br/>Source Code"]
        LicenseWhole["License Entire Work<br/>Under AGPL-3.0"]
        StateChanges["Mark Modifications<br/>with Date"]
    end
    
    Run --> Make
    Make --> Propagate
    
    Propagate --> CopySource
    CopySource --> PublishNotice
    PublishNotice --> ChargePrice
    
    Propagate --> ModifySource
    ModifySource --> LicenseWhole
    LicenseWhole --> StateChanges
```

**Sources:** [LICENSE:142-231]()

---

## IDA-Skill License Application

The following diagram shows how the AGPL-3.0 applies to different components and usage patterns of IDA-Skill:

```mermaid
graph TB
    subgraph "IDA-Skill Components"
        Config["config.json"]
        InitScript["init_analysis.py"]
        ExecScript["exec_ida.py"]
        
        subgraph "tools/"
            REAI["tools/reai.py"]
            FindCrypt["tools/findcrypt.py"]
            mkYARA["tools/mkyara.py"]
            Dump["tools/dump.py"]
            ExportCheck["tools/export_check.py"]
        end
        
        subgraph "docs/"
            Docs["*.md methodology files"]
        end
    end
    
    subgraph "License Coverage"
        AllCovered["All Files Licensed<br/>Under AGPL-3.0"]
    end
    
    subgraph "Usage Scenarios"
        LocalUse["Local Analysis<br/>(Security Researcher)"]
        ModifyLocal["Modify for Personal Use<br/>(No Distribution)"]
        DistributeBinary["Distribute Modified Binary"]
        NetworkService["Deploy as Network Service<br/>(AI Agent Platform)"]
    end
    
    Config --> AllCovered
    InitScript --> AllCovered
    ExecScript --> AllCovered
    REAI --> AllCovered
    FindCrypt --> AllCovered
    mkYARA --> AllCovered
    Dump --> AllCovered
    ExportCheck --> AllCovered
    Docs --> AllCovered
    
    AllCovered --> LocalUse
    AllCovered --> ModifyLocal
    AllCovered --> DistributeBinary
    AllCovered --> NetworkService
    
    LocalUse -->|"No Obligations"| NoReq["No Source Sharing<br/>Required"]
    ModifyLocal -->|"Section 2"| NoReq
    DistributeBinary -->|"Section 5 + 6"| MustProvide["Must Provide<br/>Source Code to Recipients"]
    NetworkService -->|"Section 13"| MustProvideNet["Must Provide Source<br/>to Network Users"]
```

**Sources:** [LICENSE:142-231](), [LICENSE:540-560]()

### Scenario-Specific Obligations

| Scenario | Obligation | Relevant Section |
|----------|-----------|------------------|
| Use `init_analysis.py` locally | None | Section 2 |
| Modify `tools/reai.py` for personal use | None | Section 2 |
| Distribute modified `exec_ida.py` | Provide source under AGPL-3.0 | Sections 4-6 |
| Deploy IDA-Skill in cloud AI Agent service | Provide source download mechanism | Section 13 |
| Combine IDA-Skill with proprietary code | Entire work must be AGPL-3.0 | Section 5(c) |

**Sources:** [LICENSE:142-231](), [LICENSE:540-560]()

---

## Copyleft and Derivative Works

### What Constitutes a Derivative Work

Under AGPL-3.0, a "work based on the Program" (derivative work) includes:

```mermaid
graph TD
    Original["IDA-Skill<br/>(Original Program)"]
    
    subgraph "Derivative Works (Must be AGPL-3.0)"
        Modified["Modified init_analysis.py<br/>or exec_ida.py"]
        Extended["New tool in tools/<br/>that imports ida_funcs"]
        Integrated["Application that links<br/>IDA-Skill modules"]
        Combined["Combined work with<br/>IDA-Skill code"]
    end
    
    subgraph "Not Derivative Works"
        Separate["Separate program that<br/>invokes init_analysis.py"]
        Aggregate["Mere aggregation on<br/>same storage medium"]
        SysLib["System Libraries<br/>(IDA Pro itself)"]
    end
    
    Original --> Modified
    Original --> Extended
    Original --> Integrated
    Original --> Combined
    
    Original -.->|"Not based on"| Separate
    Original -.->|"Not based on"| Aggregate
    Original -.->|"Not based on"| SysLib
```

**Sources:** [LICENSE:72-76](), [LICENSE:210-216](), [LICENSE:223-231]()

### Section 5(c): Entire Work Requirement

Section 5(c) states:

> "You must license the entire work, as a whole, under this License to anyone who comes into possession of a copy."

**Practical Implications:**
- If you create a new analysis tool in `tools/new_tool.py` that imports IDA-Skill modules, it must be AGPL-3.0
- If you integrate IDA-Skill into a larger malware analysis platform, the entire platform must be AGPL-3.0
- You cannot combine IDA-Skill with proprietary code unless the result is also licensed under AGPL-3.0

**Sources:** [LICENSE:210-216]()

---

## Source Code Distribution Requirements

### Section 6: Conveying Non-Source Forms

When distributing IDA-Skill in compiled or binary form, you must also provide the "Corresponding Source":

```mermaid
graph LR
    subgraph "Distribution Methods"
        Physical["Physical Medium<br/>(USB Drive)"]
        Written["Written Offer<br/>(Valid 3+ Years)"]
        Network["Network Server<br/>Download"]
        P2P["Peer-to-Peer<br/>Transmission"]
    end
    
    subgraph "Corresponding Source Content"
        AllSource["All Source Files<br/>(*.py, *.md)"]
        ConfigFiles["config.json<br/>Template"]
        BuildScripts["Installation Scripts<br/>(if any)"]
        InterfaceDefs["Interface Definitions<br/>(if any)"]
    end
    
    Physical --> AllSource
    Written --> AllSource
    Network --> AllSource
    P2P --> AllSource
    
    AllSource --> ConfigFiles
    AllSource --> BuildScripts
    AllSource --> InterfaceDefs
```

**Sources:** [LICENSE:233-283]()

### What Must Be Included

The "Corresponding Source" for IDA-Skill includes:
- All Python source files: `init_analysis.py`, `exec_ida.py`, files in `tools/`
- Configuration templates: `config.json`
- Documentation: All `.md` files in `docs/`
- This LICENSE file itself

**Not included** (System Libraries exception):
- IDA Pro binary (`idat64.exe`) - this is a "Major Component" of the operating system's analysis tools
- Python interpreter
- Standard Python libraries

**Sources:** [LICENSE:111-133](), [LICENSE:233-283]()

---

## Warranty Disclaimer and Liability Limitation

### Section 15: No Warranty

The license explicitly disclaims all warranties:

> "THERE IS NO WARRANTY FOR THE PROGRAM, TO THE EXTENT PERMITTED BY APPLICABLE LAW."

This means:
- No guarantee that `init_analysis.py` will successfully analyze any given binary
- No guarantee that `tools/reai.py` will provide accurate function analysis
- No guarantee that `tools/findcrypt.py` will detect all cryptographic constants
- All risk of quality and performance is with the user

**Sources:** [LICENSE:587-597]()

### Section 16: No Liability

> "IN NO EVENT... WILL ANY COPYRIGHT HOLDER... BE LIABLE TO YOU FOR DAMAGES"

This includes:
- Loss of data from faulty analysis scripts
- Inaccurate results from REAI leading to incorrect conclusions
- Failure of tools to integrate with IDA Pro
- Any consequential damages from using IDA-Skill

**Sources:** [LICENSE:598-608]()

---

## License Compatibility

### Compatible with GPL-3.0

Section 13 explicitly permits combining AGPL-3.0 works with GPL-3.0 works:

```mermaid
graph LR
    AGPLWork["IDA-Skill<br/>(AGPL-3.0)"]
    GPLWork["GPL-3.0 Library"]
    Combined["Combined Work"]
    
    AGPLWork --> Combined
    GPLWork --> Combined
    
    Combined --> AGPLPart["IDA-Skill Components<br/>Remain AGPL-3.0"]
    Combined --> GPLPart["GPL Components<br/>Remain GPL-3.0"]
    
    Combined --> NetworkReq["Network Server Provision<br/>Applies to Entire Work"]
```

**Sources:** [LICENSE:553-560]()

### Incompatible Licenses

AGPL-3.0 is **incompatible** with:
- Proprietary licenses
- Apache 2.0 (patent clause conflict)
- GPL-2.0 (version incompatibility)
- Any license with additional restrictions beyond AGPL-3.0

**Sources:** [LICENSE:331-394]()

---

## Termination Conditions

### Section 8: Automatic Termination

Your rights under the license automatically terminate if you:
1. Propagate or modify IDA-Skill in violation of the license
2. Fail to provide source code when required
3. Add further restrictions beyond those in AGPL-3.0

```mermaid
graph TD
    Violation["License Violation<br/>Detected"]
    
    AutoTerm["Automatic Termination<br/>of Rights"]
    
    CeaseViolation["Cease All Violations"]
    
    Provisional["License Reinstated<br/>Provisionally"]
    
    Wait60["Copyright Holder<br/>Has 60 Days to Object"]
    
    Permanent1["Permanent Reinstatement<br/>(No Objection)"]
    
    FirstTime["First Violation<br/>from This Holder"]
    
    Cure30["Cure Within<br/>30 Days"]
    
    Permanent2["Permanent Reinstatement<br/>(Cured)"]
    
    Violation --> AutoTerm
    AutoTerm --> CeaseViolation
    CeaseViolation --> Provisional
    Provisional --> Wait60
    Wait60 --> Permanent1
    
    AutoTerm --> FirstTime
    FirstTime --> Cure30
    Cure30 --> Permanent2
```

**Sources:** [LICENSE:395-421]()

---

## Patent Provisions

### Section 11: Patent License Grant

Each contributor to IDA-Skill grants:
- Non-exclusive, worldwide, royalty-free patent license
- Under the contributor's essential patent claims
- To make, use, sell, modify, and propagate IDA-Skill

This protects users from patent claims by contributors.

### Discriminatory Patent Licenses Prohibited

You cannot:
- Convey IDA-Skill while subject to a discriminatory patent license
- Make payment arrangements with software distributors that grant discriminatory patent licenses

**Sources:** [LICENSE:459-527]()

---

## Applying the License to Contributions

If you create new tools for IDA-Skill or modify existing components, follow these steps:

### 1. Add Copyright Notice to Each File

```python
# Example for new file: tools/my_new_tool.py
"""
IDA-Skill Custom Analysis Tool
Copyright (C) 2024 Your Name

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published
by the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.
"""
```

**Sources:** [LICENSE:621-647]()

### 2. State Modifications Prominently

For modifications to existing files (e.g., `tools/reai.py`), add:

```python
# Modified by Your Name on 2024-01-15
# Changes: Added support for new LLM provider
```

**Sources:** [LICENSE:202-203]()

### 3. Maintain License Notices

Keep all existing license notices intact when modifying files.

**Sources:** [LICENSE:188-190]()

---

## Compliance Checklist

Use this table to verify AGPL-3.0 compliance for different IDA-Skill usage scenarios:

| Action | Requirements | Status |
|--------|-------------|--------|
| Use locally for personal analysis | None | ✓ Always compliant |
| Modify for personal use (no distribution) | None | ✓ Always compliant |
| Distribute modified `init_analysis.py` | Include LICENSE, provide source | ⚠️ Verify source provided |
| Deploy IDA-Skill on analysis server for team | None (internal use) | ✓ Compliant if no external access |
| Offer IDA-Skill as cloud service to external users | Provide source download mechanism | ⚠️ Verify Section 13 compliance |
| Combine IDA-Skill with proprietary tool | License entire work under AGPL-3.0 or keep separate | ⚠️ Verify separation |
| Create new tool in `tools/` directory | License new tool under AGPL-3.0 | ⚠️ Verify license header |

**Sources:** [LICENSE:1-662]()

---

## Additional Resources

- Full license text: [LICENSE:1-662]()
- Official AGPL-3.0 page: https://www.gnu.org/licenses/agpl-3.0.html
- GNU licenses FAQ: https://www.gnu.org/licenses/gpl-faq.html
- AGPL vs GPL comparison: [LICENSE:37-48]()

For questions about applying the license to your use case, consult the Free Software Foundation's licensing resources or seek legal counsel.

**Sources:** [LICENSE:1-662]()