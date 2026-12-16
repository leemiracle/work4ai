<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 13 Legal Information · fetched 2026-11-19 -->

# Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms, copyright information, and legal obligations associated with using, modifying, or redistributing JoyAgent-JDGenie. For information about contributing to the project, see page 12.1. For deployment and configuration details, see page 2.

## License Overview

JoyAgent-JDGenie is licensed under the **Apache License, Version 2.0**. This is a permissive open-source license that allows for both commercial and non-commercial use, modification, and redistribution of the software.

**License File**: [LICENSE:1-73]()

**Copyright Holder**: JD大数据平台和智能算法组 (JD Big Data Platform and Intelligent Algorithm Group)

**Copyright Year**: 2025

### License Location in Codebase

**License file**: [LICENSE:1-73]()

The single `LICENSE` file at the repository root covers all four service components.

**License coverage by component**

```mermaid
graph TB
    Root["joyagent-jdgenie/ (repository root)"]
    LicenseFile["LICENSE (Apache 2.0, lines 1-73)"]

    Root --> LicenseFile

    Root --> BE["genie-backend/ (Java/Spring Boot)"]
    Root --> GT["genie-tool/ (Python 3.11)"]
    Root --> UI["ui/ (React/Vite)"]
    Root --> GC["genie-client/ (Python MCP)"]

    LicenseFile -.->|"covers"| BE
    LicenseFile -.->|"covers"| GT
    LicenseFile -.->|"covers"| UI
    LicenseFile -.->|"covers"| GC
```

Sources: [LICENSE:1-73]()

## Copyright and Ownership

| Aspect | Details |
|--------|---------|
| **Copyright Notice** | Copyright <2025> <JD大数据平台和智能算法组> |
| **License Type** | Apache License, Version 2.0 |
| **License Location** | [LICENSE:1-73]() |
| **Effective Date** | 2025 |

The copyright notice as specified in [LICENSE:3]() establishes ownership rights for JD's Big Data Platform and Intelligent Algorithm Group over the entire JoyAgent-JDGenie codebase.

Sources: [LICENSE:1-3]()

## Key Definitions

The Apache 2.0 license defines several important terms that govern usage:

| Term | Definition (from LICENSE) |
|------|---------------------------|
| **License** | Terms and conditions for use, reproduction, and distribution ([LICENSE:6-7]()) |
| **Licensor** | Copyright owner or entity authorized by copyright owner granting the License ([LICENSE:9]()) |
| **Work** | Work of authorship in Source or Object form made available under the License ([LICENSE:19]()) |
| **Derivative Works** | Work based on or derived from the Work representing original authorship ([LICENSE:21]()) |
| **Contribution** | Work of authorship intentionally submitted to Licensor for inclusion ([LICENSE:23]()) |
| **You/Your** | Individual or Legal Entity exercising permissions granted by this License ([LICENSE:13]()) |

Sources: [LICENSE:6-26]()

## Permissions Granted

### Copyright License

The Apache 2.0 license grants the following permissions to all users:

**Rights granted by Apache 2.0 (Section 2 — Grant of Copyright License)**

```mermaid
graph LR
    You["You (individual or Legal Entity)"]

    subgraph "Granted Rights — LICENSE lines 27-28"
        Reproduce["Reproduce the Work"]
        Derivative["Prepare Derivative Works"]
        Display["Publicly display and perform"]
        Sublicense["Sublicense"]
        Distribute["Distribute (Source or Object form)"]
    end

    Conditions["Subject to LICENSE terms and conditions"]

    You --> Reproduce
    You --> Derivative
    You --> Display
    You --> Sublicense
    You --> Distribute

    Conditions -.->|"Must comply"| Reproduce
    Conditions -.->|"Must comply"| Derivative
    Conditions -.->|"Must comply"| Display
    Conditions -.->|"Must comply"| Sublicense
    Conditions -.->|"Must comply"| Distribute
```

According to [LICENSE:27-28](), each Contributor grants you a:
- **Perpetual** copyright license
- **Worldwide** in scope
- **Non-exclusive** (others can also use it)
- **No-charge, royalty-free**
- **Irrevocable** (cannot be taken back)

These rights apply to both **Source** form (code, documentation, configuration) and **Object** form (compiled code, generated documentation).

Sources: [LICENSE:27-28](), [LICENSE:15-17]()

### Patent License

In addition to copyright permissions, [LICENSE:30-31]() grants patent rights:

- Right to **make, use, offer to sell, sell, import, and transfer** the Work
- Applies to patent claims necessarily infringed by Contributions
- **Terminates** if you initiate patent litigation against the Work

Sources: [LICENSE:30-31]()

## Redistribution Requirements

If you redistribute JoyAgent-JDGenie or derivative works, you **must** comply with the following conditions:

### Mandatory Redistribution Conditions

**Redistribution requirements flow (LICENSE Section 4)**

```mermaid
graph TB
    Redistribution["Redistributing joyagent-jdgenie or Derivative Works"]

    subgraph "Required Actions — LICENSE lines 34-40"
        ProvideLicense["Provide copy of LICENSE (Apache 2.0)"]
        StateModifications["State modifications in prominent notices"]
        RetainNotices["Retain copyright/patent/trademark notices"]
        IncludeNoticeFile["Include NOTICE file attribution if present"]
    end

    Redistribution --> ProvideLicense
    Redistribution --> StateModifications
    Redistribution --> RetainNotices
    Redistribution --> IncludeNoticeFile
```

According to [LICENSE:34-40](), you must:

1. **Provide License**: Give recipients a copy of this License ([LICENSE:36]())
2. **State Modifications**: Modified files must carry prominent notices stating changes ([LICENSE:37]())
3. **Retain Notices**: Keep all copyright, patent, trademark, and attribution notices from the Source form ([LICENSE:38]())
4. **Include NOTICE file**: If the Work includes a NOTICE text file, Derivative Works must include a readable copy of attribution notices ([LICENSE:39]())

### Optional Additions

You **may** add ([LICENSE:40]()):
- Your own copyright statement to modifications
- Additional or different license terms for your modifications
- Provided the core Work remains under Apache 2.0 terms

Sources: [LICENSE:33-40]()

## Contribution Submission

### Default Contribution Terms

**Contribution submission flow (LICENSE Section 5)**

```mermaid
graph LR
    Contributor["Contributor (You)"]
    Contribution["Contribution (code, docs, etc.)"]
    Licensor["Licensor (JD Big Data Platform and Intelligent Algorithm Group)"]

    Contributor -->|"submits"| Contribution
    Contribution -->|"under Apache 2.0 by default — LICENSE lines 42-43"| Licensor

    SeparateAgreement["Separate license agreement (if executed) takes precedence"]
    SeparateAgreement -.->|"overrides default"| Contribution
```

Unless explicitly stated otherwise, any Contribution submitted for inclusion in the Work is automatically under Apache 2.0 terms ([LICENSE:42-43]()):

- **No additional terms or conditions** apply by default
- Separate license agreements with the Licensor take precedence if executed
- Applies to code, documentation, bug reports, and feature requests

Sources: [LICENSE:42-43]()

## Trademark Restrictions

The Apache 2.0 license **does not grant** permission to use ([LICENSE:45-46]()):

- Trade names
- Trademarks
- Service marks
- Product names of the Licensor

**Exception**: Reasonable and customary use for describing the origin of the Work and reproducing the NOTICE file content.

This means you **cannot**:
- Use "JD", "JoyAgent", or "JDGenie" trademarks in derivative product names without permission
- Imply endorsement by JD or the original authors
- Use JD's logos or branding materials

You **can**:
- State that your work is "based on JoyAgent-JDGenie"
- Reference the project name in documentation
- Include attribution as required by the license

Sources: [LICENSE:45-46]()

## Warranty Disclaimer

### No Warranties Provided

The software is provided **"AS IS"** without any warranties ([LICENSE:48-49]()):

| Warranty Type | Status |
|---------------|--------|
| **Title** | NOT PROVIDED |
| **Non-infringement** | NOT PROVIDED |
| **Merchantability** | NOT PROVIDED |
| **Fitness for a particular purpose** | NOT PROVIDED |

**Warranty disclaimer (LICENSE Section 7 — lines 48-49)**

```mermaid
graph TB
    Work["joyagent-jdgenie provided AS IS"]

    subgraph "Excluded warranties — LICENSE lines 48-49"
        Title["TITLE"]
        NonInfringe["NON-INFRINGEMENT"]
        Merchant["MERCHANTABILITY"]
        Fitness["FITNESS FOR A PARTICULAR PURPOSE"]
    end

    Responsibility["User solely responsible for appropriateness and risk"]

    Work -.->|"no warranty of"| Title
    Work -.->|"no warranty of"| NonInfringe
    Work -.->|"no warranty of"| Merchant
    Work -.->|"no warranty of"| Fitness

    Work --> Responsibility
```

You are **solely responsible** for:
- Determining the appropriateness of using or redistributing the Work
- Assuming any risks associated with exercising permissions under this License

Sources: [LICENSE:48-49]()

## Limitation of Liability

### Contributor Liability Protection

According to [LICENSE:51-52](), Contributors are **not liable** for damages including:

- Direct damages
- Indirect damages
- Special damages
- Incidental damages
- Consequential damages

This includes but is not limited to loss of goodwill, work stoppage, computer failure or malfunction, and commercial damages or losses.

**Limitation of liability flow (LICENSE Section 8 — lines 51-52)**

```mermaid
graph TB
    Event["Use or inability to use joyagent-jdgenie"]

    subgraph "Damage categories — LICENSE lines 51-52"
        Direct["Direct damages"]
        Indirect["Indirect damages"]
        Special["Special damages"]
        Consequential["Consequential damages (loss of goodwill, work stoppage, etc.)"]
    end

    Liability["Contributor liability"]
    Result["NO LIABILITY under any legal theory"]

    Event --> Direct
    Event --> Indirect
    Event --> Special
    Event --> Consequential

    Direct -.->|"claimed against"| Liability
    Indirect -.->|"claimed against"| Liability
    Special -.->|"claimed against"| Liability
    Consequential -.->|"claimed against"| Liability

    Liability --> Result
```

This protection applies **unless** required by applicable law (e.g., deliberate and grossly negligent acts) or agreed to in writing.

Sources: [LICENSE:51-52]()

## Accepting Additional Liability

If you choose to offer support, warranty, indemnity, or other liability obligations while redistributing the Work ([LICENSE:54-55]()):

### Conditions for Offering Additional Terms

| Requirement | Description |
|-------------|-------------|
| **Act on your own behalf** | You may not act on behalf of other Contributors |
| **Sole responsibility** | You bear sole responsibility for obligations |
| **Indemnification required** | You must indemnify, defend, and hold harmless each Contributor |
| **Scope** | For any liability incurred or claims asserted due to your warranty/liability acceptance |

Sources: [LICENSE:54-55]()

## Applying the License to New Work

### Standard Apache 2.0 Notice

To apply the Apache License to your derivative work, [LICENSE:59-72]() recommends attaching this boilerplate notice:

```
Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

  http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

Include this notice in appropriate comment syntax for each file format.

Sources: [LICENSE:59-72]()

## License Compliance Checklist

### For Users

| Action | Required? | Reference |
|--------|-----------|-----------|
| Read and understand LICENSE | Recommended | [LICENSE:1-73]() |
| Comply with license terms when using | Yes | [LICENSE:6-7]() |
| Attribute original authors | When redistributing | [LICENSE:38]() |

### For Redistributors

| Action | Required? | Reference |
|--------|-----------|-----------|
| Include LICENSE file | Yes | [LICENSE:36]() |
| State modifications made | Yes | [LICENSE:37]() |
| Retain copyright notices | Yes | [LICENSE:38]() |
| Include NOTICE file if present | Yes | [LICENSE:39]() |
| Do not use trademarks without permission | Yes | [LICENSE:45-46]() |

### For Contributors

| Action | Required? | Reference |
|--------|-----------|-----------|
| Submit under Apache 2.0 terms | Yes (default) | [LICENSE:42-43]() |
| Explicitly state if different terms apply | If applicable | [LICENSE:42-43]() |
| Follow contribution guidelines | Recommended | See page 12.1 |

Sources: [LICENSE:1-73]()

## Full License Text

The complete Apache License, Version 2.0 text is available at:
- **Repository**: [LICENSE:1-73]()
- **Official Source**: http://www.apache.org/licenses/LICENSE-2.0

For any questions about licensing, redistribution rights, or commercial use, refer to the full license text or consult with legal counsel.

**Sources**: [LICENSE:1-73]()