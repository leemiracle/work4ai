<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/Agentar-Scale-SQL · page 10 Legal and Licensing · fetched 2026-11-24 -->

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LEGAL.md](LEGAL.md)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page documents the licensing terms, legal disclaimers, and compliance requirements for the Agentar-Scale-SQL codebase. It covers the Apache License 2.0 terms under which the software is distributed and the specific comment language precedence rules established by the project maintainers. Users and contributors must understand these terms before using, modifying, or distributing the software.

For information about system configuration and setup, see [Configuration](#2.2). For contribution guidelines related to code structure, see [Core Modules](#4).

---

## Software License Overview

Agentar-Scale-SQL is licensed under the **Apache License, Version 2.0** (January 2004). The full license text is available in [LICENSE:1-201]().

### License Type and Scope

| Aspect | Details |
|--------|---------|
| **License Name** | Apache License, Version 2.0 |
| **License URL** | http://www.apache.org/licenses/LICENSE-2.0 |
| **License Type** | Permissive Open Source |
| **Applies To** | All source code, documentation, and configuration files in the repository |
| **Effective Date** | January 2004 (Apache 2.0 standard) |

### Key Permissions Granted

The Apache License 2.0 grants users the following rights under [LICENSE:66-71]():

```
Grant of Copyright License: Each Contributor hereby grants to You a perpetual,
worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license
to reproduce, prepare Derivative Works of, publicly display, publicly perform,
sublicense, and distribute the Work and such Derivative Works in Source or Object form.
```

**Permitted Actions:**
- **Reproduce**: Copy the software for any purpose
- **Prepare Derivative Works**: Modify and create derived versions
- **Publicly Display/Perform**: Use in public-facing applications
- **Sublicense**: Include in projects under different licenses
- **Distribute**: Share copies in source or compiled form
- **Commercial Use**: Use in commercial products without royalties

**Patent License Grant** [LICENSE:73-87]():
- Perpetual, worldwide, royalty-free patent license
- Applies to patent claims necessarily infringed by contributions
- Terminates if you initiate patent litigation against the Work

Sources: [LICENSE:1-201]()

---

## Key Obligations and Restrictions

### Redistribution Requirements

When redistributing the Work or Derivative Works, you **must** comply with the following conditions from [LICENSE:89-128]():

```mermaid
graph TB
    subgraph "Redistribution Actions"
        DIST["Distribute Work or<br/>Derivative Works"]
    end
    
    subgraph "Required Compliance Steps"
        REQ1["Include Copy of<br/>Apache License 2.0"]
        REQ2["Add Prominent Notices<br/>to Modified Files"]
        REQ3["Retain Copyright/Patent/<br/>Trademark Notices"]
        REQ4["Include NOTICE File<br/>Attributions"]
    end
    
    subgraph "Optional Actions"
        OPT1["Add Your Own<br/>Copyright Statement"]
        OPT2["Provide Additional<br/>License Terms"]
    end
    
    DIST --> REQ1
    DIST --> REQ2
    DIST --> REQ3
    DIST --> REQ4
    
    REQ4 --> OPT1
    REQ4 --> OPT2
    
    OPT1 -.must not.-> CONFLICT["Conflict with<br/>Apache 2.0 Terms"]
    OPT2 -.must not.-> CONFLICT
```

**Mandatory Compliance Checklist:**

| Requirement | Location | Description |
|-------------|----------|-------------|
| **Include License** | [LICENSE:94-95]() | Provide recipients a copy of the Apache License 2.0 |
| **Notice Modified Files** | [LICENSE:97-98]() | Mark changed files with prominent notices |
| **Retain Notices** | [LICENSE:100-104]() | Keep all copyright, patent, trademark notices from original |
| **NOTICE File Inclusion** | [LICENSE:106-121]() | Include attribution notices in at least one specified location |

### Warranty Disclaimer

**IMPORTANT**: The software is provided "AS IS" without warranties [LICENSE:143-151]():

```
Licensor provides the Work (and each Contributor provides its Contributions)
on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either
express or implied, including, without limitation, any warranties or conditions
of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A PARTICULAR PURPOSE.
```

**What This Means:**
- No guarantee the software will work for your purpose
- No guarantee of fitness for any particular use
- You assume all risks of using or redistributing
- Contributors have no liability for software defects

### Liability Limitation

Contributors have **limited liability** under [LICENSE:153-163]():

```
In no event shall any Contributor be liable to You for damages, including any
direct, indirect, special, incidental, or consequential damages arising as a
result of this License or out of the use or inability to use the Work.
```

**Excluded Liabilities:**
- Direct damages from software use
- Indirect or consequential damages
- Loss of goodwill, work stoppage, computer failure
- Any commercial damages or losses

Sources: [LICENSE:89-174]()

---

## Comment Language Precedence Rule

### Official Language Declaration

Agentar-Scale-SQL contains a **unique legal requirement** regarding code comments documented in [LEGAL.md:1-7](). This rule establishes language precedence for interpretation of code documentation.

```mermaid
graph LR
    subgraph "Code Comments in Repository"
        CH["Chinese Comments<br/>(中文注释)"]
        EN["English Comments"]
        OTH["Other Language<br/>Comments"]
    end
    
    subgraph "Interpretation Hierarchy"
        OFFICIAL["Official/Governing<br/>Version"]
        REF["Reference Only<br/>(参考)"]
    end
    
    subgraph "Conflict Resolution"
        CONF["Comment<br/>Conflict Exists?"]
        USE_CH["Use Chinese<br/>Comment Interpretation"]
    end
    
    CH --> OFFICIAL
    EN --> REF
    OTH --> REF
    
    OFFICIAL --> CONF
    REF --> CONF
    CONF -->|Yes| USE_CH
```

### Precedence Rule Statement

From [LEGAL.md:3]():

```
Within this source code, the comments in Chinese shall be the original,
governing version. Any comment in other languages are for reference only.
In the event of any conflict between the Chinese language version comments
and other language version comments, the Chinese language version shall prevail.
```

**Chinese Version** [LEGAL.md:7]():
```
关于代码注释部分，中文注释为官方版本，其它语言注释仅做参考。
中文注释可能与其它语言注释存在不一致，当中文注释与其它语言注释存在不一致时，
请以中文注释为准。
```

### Practical Implications

| Scenario | Action Required |
|----------|-----------------|
| **Conflict Between Languages** | Defer to Chinese comment interpretation |
| **Chinese Comment Missing** | Other language comments serve as reference documentation |
| **Legal Interpretation** | Chinese comments are authoritative for intent/meaning |
| **Contributing Code** | Ensure Chinese comments are accurate and complete |
| **Documentation Translation** | Treat non-Chinese versions as helpful but non-authoritative |

### Application in Codebase

This rule applies to:
- **Inline code comments**: Comments within `.py` files throughout the codebase
- **Docstrings**: Function and class documentation strings
- **Module-level documentation**: Header comments in source files

**Does NOT apply to:**
- README files and markdown documentation (separate documents)
- Configuration files (e.g., `pipeline_config.yaml`)
- License text (standardized legal document)
- API responses or runtime messages

Sources: [LEGAL.md:1-7]()

---

## Compliance Requirements for Different Use Cases

### Use Case: Running the Software Locally

```mermaid
graph TB
    USE["Use ScaleSQL<br/>for Local Text-to-SQL"]
    
    subgraph "Required Actions"
        READ["Read and Accept<br/>Apache 2.0 Terms"]
        KEEP["Keep LICENSE File<br/>in Repository"]
    end
    
    subgraph "Not Required"
        NO_ATTR["No Attribution<br/>in Output"]
        NO_NOTICE["No Public<br/>Notices"]
    end
    
    USE --> READ
    USE --> KEEP
    USE -.internal use.-> NO_ATTR
    USE -.internal use.-> NO_NOTICE
    
    KEEP --> LOCAL["Run preprocessing<br/>& future runtime"]
```

**Requirements:**
- Accept Apache 2.0 license terms
- Retain `LICENSE` file in your copy
- No additional obligations for internal use

### Use Case: Modifying and Redistributing

```mermaid
graph TB
    MOD["Modify ScaleSQL<br/>Source Code"]
    
    subgraph "Modification Requirements"
        MARK["Add Prominent Notice<br/>in Modified Files"]
        DOC["Document What<br/>Changed"]
    end
    
    subgraph "Distribution Requirements"
        INC_LIC["Include Apache 2.0<br/>LICENSE File"]
        INC_NOT["Include NOTICE<br/>if Present"]
        RETAIN["Retain All Original<br/>Copyright Notices"]
    end
    
    MOD --> MARK
    MOD --> DOC
    
    DIST["Distribute Modified<br/>Version"]
    
    MARK --> DIST
    DOC --> DIST
    
    DIST --> INC_LIC
    DIST --> INC_NOT
    DIST --> RETAIN
    
    RETAIN --> COMP["Compliant<br/>Redistribution"]
```

**Requirements from [LICENSE:97-104]():**
1. **Mark modified files**: Add notices stating you changed the files
2. **Include license**: Provide copy of Apache License 2.0
3. **Retain notices**: Keep all copyright, patent, trademark notices
4. **Document changes**: Make clear what was modified

**Example Modification Notice:**
```python
# Modified by: YourName/YourOrganization
# Date: 2024-01-15
# Changes: Enhanced database cell retrieval with additional filtering
# Original Copyright retained below:
```

### Use Case: Including in Commercial Product

```mermaid
graph TB
    COMM["Include ScaleSQL in<br/>Commercial Product"]
    
    subgraph "License Compatibility"
        PERM["Apache 2.0 Permits<br/>Commercial Use"]
        NO_FEE["No Royalty<br/>Required"]
    end
    
    subgraph "Attribution Requirements"
        ATTR1["Include LICENSE<br/>with Distribution"]
        ATTR2["Retain Copyright<br/>Notices"]
        ATTR3["Include NOTICE<br/>Attribution"]
    end
    
    subgraph "Additional Licensing"
        OWN_LIC["May Add Own<br/>License Terms"]
        NO_CONF["Must Not Conflict<br/>with Apache 2.0"]
    end
    
    COMM --> PERM
    COMM --> NO_FEE
    
    PERM --> ATTR1
    PERM --> ATTR2
    PERM --> ATTR3
    
    ATTR3 --> OWN_LIC
    OWN_LIC --> NO_CONF
    
    NO_CONF --> COMP["Compliant Commercial<br/>Distribution"]
```

**Allowed:**
- Sell products containing ScaleSQL
- Offer ScaleSQL as a paid service
- Include in proprietary software
- Add your own license terms for your additions

**Required [LICENSE:123-128]():**
- Your use must comply with Apache 2.0 conditions
- Cannot claim original code is yours
- Must provide Apache 2.0 license to recipients
- Additional terms cannot modify the original license

Sources: [LICENSE:66-128]()

---

## Trademark and Attribution

### Trademark Usage

From [LICENSE:138-141]():

```
This License does not grant permission to use the trade names, trademarks,
service marks, or product names of the Licensor, except as required for
reasonable and customary use in describing the origin of the Work and
reproducing the content of the NOTICE file.
```

**Permitted Trademark Use:**
- Describing the origin: "Built with Agentar-Scale-SQL"
- Factual references: "Uses ScaleSQL preprocessing pipeline"
- NOTICE file reproduction: Include as required

**Prohibited Trademark Use:**
- Implying endorsement without permission
- Using project name as your product name
- Suggesting official affiliation without authorization

### Copyright Holders

Based on repository structure and [LICENSE:189]():
- Copyright holder: Ant Group (antgroup)
- Repository: https://github.com/antgroup/Agentar-Scale-SQL
- Organization: AntGroup

Sources: [LICENSE:138-141]()

---

## Contribution Guidelines

### Implicit Licensing of Contributions

From [LICENSE:130-136]():

```
Unless You explicitly state otherwise, any Contribution intentionally submitted
for inclusion in the Work by You to the Licensor shall be under the terms and
conditions of this License, without any additional terms or conditions.
```

**What This Means for Contributors:**

| Contribution Action | Legal Effect |
|---------------------|--------------|
| Submit pull request | Contribution licensed under Apache 2.0 |
| No explicit license statement | Defaults to Apache 2.0 terms |
| Want different terms | Must explicitly state before submission |
| Grant of rights | Automatically grants same rights to all users |

### Language Compliance for Contributors

When contributing code with comments, follow [LEGAL.md:1-7]() requirements:

```mermaid
graph TD
    CONTRIB["Create New Code<br/>with Comments"]
    
    subgraph "Comment Requirements"
        CH_REQ["Write Chinese Comments<br/>(Official Version)"]
        OTH_OPT["Optionally Add<br/>Other Language Comments"]
    end
    
    subgraph "Quality Checks"
        ACC["Ensure Chinese<br/>Comments are Accurate"]
        CONS["Verify Consistency<br/>Across Languages"]
    end
    
    subgraph "Submission"
        PR["Submit Pull Request"]
        REVIEW["Maintainer Review"]
    end
    
    CONTRIB --> CH_REQ
    CH_REQ --> OTH_OPT
    
    CH_REQ --> ACC
    OTH_OPT --> CONS
    
    ACC --> PR
    CONS --> PR
    PR --> REVIEW
    
    REVIEW -->|Approved| MERGE["Merge to Repository"]
    REVIEW -->|Rejected| FIX["Fix Issues"]
    FIX --> ACC
```

**Best Practices:**
1. Always provide Chinese comments as the authoritative version
2. If adding other language comments, ensure they don't contradict Chinese
3. When in doubt, prioritize accuracy of Chinese comments
4. Review Chinese version in case of detected inconsistencies

Sources: [LICENSE:130-136](), [LEGAL.md:1-7]()

---

## License Application Summary

### Quick Reference Table

| Question | Answer | Reference |
|----------|--------|-----------|
| Can I use commercially? | Yes, without royalties | [LICENSE:66-71]() |
| Can I modify the code? | Yes, must mark changes | [LICENSE:97-98]() |
| Can I redistribute? | Yes, with license included | [LICENSE:94-95]() |
| Must I share modifications? | No, but encouraged | [LICENSE:123-128]() |
| Are there warranties? | No, "AS IS" only | [LICENSE:143-151]() |
| Can I get sued by contributors? | Very limited liability | [LICENSE:153-163]() |
| What language for comments? | Chinese is authoritative | [LEGAL.md:3]() |
| Do I need permission to use? | No, license grants rights | [LICENSE:66-71]() |
| Can I patent implementations? | Patent license granted | [LICENSE:73-87]() |
| Must I use same license? | No, but must include Apache 2.0 | [LICENSE:123-128]() |

### File Locations

| Legal Document | File Path | Purpose |
|----------------|-----------|---------|
| Full License Text | [LICENSE:1-201]() | Complete Apache 2.0 license |
| Legal Disclaimer | [LEGAL.md:1-7]() | Comment language precedence |

---

## Additional Considerations

### Third-Party Dependencies

ScaleSQL uses several third-party libraries (see [requirements.txt](#2.1) and installation documentation):

- **PyTorch**: BSD-style license
- **vLLM**: Apache 2.0 license
- **ChromaDB**: Apache 2.0 license
- **SQLAlchemy**: MIT license
- **sentence-transformers**: Apache 2.0 license

**License Compatibility:** All dependencies use permissive licenses compatible with Apache 2.0.

**User Responsibility:** When redistributing ScaleSQL, you must comply with all dependency licenses as well.

### Dataset Licensing

The BIRD dataset referenced in documentation and configuration files has its own licensing terms separate from ScaleSQL's Apache 2.0 license. Users must:

1. Obtain proper rights to use BIRD dataset
2. Comply with BIRD dataset license terms
3. Attribute dataset creators appropriately

**Note:** ScaleSQL license covers the code/pipeline only, not the datasets it processes.

### Patent Considerations

The Apache 2.0 patent grant [LICENSE:73-87]() means:

- Contributors grant you patent rights for their contributions
- Patent license is irrevocable unless you sue for patent infringement
- If you initiate patent litigation, your patent license terminates

This provides strong patent protection for users of the software.

Sources: [LICENSE:1-201](), [LEGAL.md:1-7]()

---

## Contact and Questions

For questions about licensing or legal matters:

- **Project Repository**: https://github.com/antgroup/Agentar-Scale-SQL
- **License Questions**: Refer to official Apache License 2.0 FAQ at apache.org
- **Comment Language Issues**: Defer to Chinese version per [LEGAL.md:3]()

**Disclaimer:** This documentation provides a summary and interpretation of licensing terms but is not legal advice. For legal questions, consult a qualified attorney.

---

## Summary

Agentar-Scale-SQL is released under the **Apache License 2.0**, a permissive open-source license that allows commercial use, modification, and redistribution with minimal restrictions. The key requirements are:

1. **Include the license** when redistributing
2. **Mark modified files** with notices
3. **Retain copyright notices** from original work
4. **Accept "AS IS" warranty disclaimer** and liability limitations
5. **Follow Chinese comment precedence** rule when interpreting code documentation

The license enables flexible use in research, commercial products, and derivative works while protecting contributors from liability and ensuring proper attribution.

Sources: [LICENSE:1-201](), [LEGAL.md:1-7]()