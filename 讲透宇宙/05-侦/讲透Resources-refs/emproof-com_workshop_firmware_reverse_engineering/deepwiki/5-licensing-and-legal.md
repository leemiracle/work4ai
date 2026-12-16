<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · page 5 Licensing and Legal · fetched 2026-11-16 -->

# Licensing and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the licensing structure of the workshop_firmware_reverse_engineering repository. The repository uses a dual licensing model: the majority of content is released under GPL-2.0 to ensure free use and modification, while specific third-party materials are explicitly excluded from GPL licensing due to their external origins. This page details which content is covered by which license, the rights and restrictions for each category, and practical guidance for educational use, redistribution, and derivative works.

For information about workshop content and task structure, see [Overview](#1). For setup instructions and environment configuration, see [Getting Started](#2).

---

## Licensing Architecture

The repository implements a two-tier licensing structure documented in [README.md:88-99]() and the full GPL-2.0 license text in [LICENSE:1-340]().

### License Distribution Diagram

```mermaid
graph TB
    REPO["workshop_firmware_reverse_engineering<br/>Repository Root"]
    
    subgraph GPL["GPL-2.0 Licensed Content"]
        INFRA["Infrastructure Code"]
        DOCS["Documentation"]
        CUSTOM["Custom Samples"]
        SOURCE["Source Code"]
    end
    
    subgraph EXCLUDED["Third-Party Excluded Content"]
        MIRAI["tasks/mirai/samples/"]
        EMB1["tasks/embedded_linux_1/samples/"]
        EMB2["tasks/embedded_linux_2/samples/"]
    end
    
    REPO -->|"Default License (README.md:90)"| GPL
    REPO -->|"Explicit Exclusion (README.md:92-96)"| EXCLUDED
    
    GPL -->|"Covered"| INFRA
    GPL -->|"Covered"| DOCS
    GPL -->|"Covered"| CUSTOM
    GPL -->|"Covered"| SOURCE
    
    INFRA -->|"Includes"| docker_run["docker_run.sh"]
    INFRA -->|"Includes"| compose["compose.yaml"]
    INFRA -->|"Includes"| dockerfile["Dockerfile"]
    
    DOCS -->|"Includes"| readme["README.md"]
    DOCS -->|"Includes"| tasks_md["tasks/*/task.md files"]
    
    CUSTOM -->|"Includes"| elf_bins["Custom-built ELF binaries"]
    CUSTOM -->|"Includes"| task_samples["Original task samples"]
    
    SOURCE -->|"Includes"| c_files["*.c source files"]
    SOURCE -->|"Includes"| build_scripts["Makefiles, build scripts"]
    
    EXCLUDED -->|"Not redistributable"| MIRAI
    EXCLUDED -->|"Not redistributable"| EMB1
    EXCLUDED -->|"Not redistributable"| EMB2
```

**Sources:** [README.md:88-99](), [LICENSE:1-340]()

### License Application Flow

```mermaid
flowchart TD
    START["File or Directory<br/>in Repository"]
    
    CHECK1{"Path matches<br/>tasks/mirai/samples/ ?"}
    CHECK2{"Path matches<br/>tasks/embedded_linux_1/samples/ ?"}
    CHECK3{"Path matches<br/>tasks/embedded_linux_2/samples/ ?"}
    CHECK4{"Subdirectory contains<br/>own LICENSE file?"}
    
    GPL_APPLY["Apply GPL-2.0<br/>LICENSE:1-340"]
    THIRD_PARTY["Third-Party Content<br/>Analysis/Education Only<br/>No Redistribution"]
    SUBDIR["Apply Subdirectory<br/>License"]
    
    START --> CHECK1
    CHECK1 -->|"Yes"| THIRD_PARTY
    CHECK1 -->|"No"| CHECK2
    CHECK2 -->|"Yes"| THIRD_PARTY
    CHECK2 -->|"No"| CHECK3
    CHECK3 -->|"Yes"| THIRD_PARTY
    CHECK3 -->|"No"| CHECK4
    CHECK4 -->|"Yes (README.md:98)"| SUBDIR
    CHECK4 -->|"No"| GPL_APPLY
    
    GPL_APPLY --> RIGHTS["Rights:<br/>✓ Use, modify, distribute<br/>✓ Commercial use<br/>✓ Fork repository<br/>Must: Preserve GPL-2.0"]
    
    THIRD_PARTY --> RESTRICT["Restrictions:<br/>✗ Cannot redistribute<br/>✓ Local analysis OK<br/>✓ Educational use OK"]
```

**Sources:** [README.md:88-99]()

---

## GPL-2.0 Licensed Content

The default license for all workshop materials is the GNU General Public License, version 2 (GPL-2.0), as stated in [README.md:90](). The full license text is available in [LICENSE:1-340]().

### Covered Materials

The following repository content is licensed under GPL-2.0:

| Category | Examples | File Paths |
|----------|----------|------------|
| **Infrastructure** | Docker orchestration, container definitions | `docker_run.sh`, `compose.yaml`, `Dockerfile` |
| **Documentation** | Workshop guide, task descriptions | `README.md`, `tasks/*/task.md` |
| **Custom Binaries** | Workshop-created samples | `tasks/hello_world/samples/*`, `tasks/license_check/samples/*`, etc. |
| **Source Code** | C implementations for tasks | `tasks/crypto_detection/samples/aes_detect.c`, task source files |
| **Build Scripts** | Compilation and packaging tools | `tasks/*/Makefile`, build automation scripts |

**Sources:** [README.md:88-91]()

### GPL-2.0 Rights and Obligations

The GPL-2.0 license grants users four fundamental freedoms, defined in [LICENSE:11-26]():

#### Permitted Actions

```mermaid
graph LR
    GPL["GPL-2.0 License"]
    
    subgraph FREEDOMS["Four Freedoms"]
        F0["Freedom 0:<br/>Run the program<br/>for any purpose"]
        F1["Freedom 1:<br/>Study and modify<br/>source code"]
        F2["Freedom 2:<br/>Redistribute copies<br/>to help others"]
        F3["Freedom 3:<br/>Distribute modified<br/>versions"]
    end
    
    GPL --> F0
    GPL --> F1
    GPL --> F2
    GPL --> F3
    
    F0 --> USE["Educational workshops<br/>Commercial training<br/>Self-study"]
    F1 --> MOD["Adapt tasks<br/>Create variants<br/>Improve samples"]
    F2 --> DIST["Share with students<br/>Distribute at events<br/>Host on platforms"]
    F3 --> DERIV["Custom workshop versions<br/>Extended task sets<br/>Derivative materials"]
```

**Sources:** [LICENSE:11-26](), [LICENSE:79-88](), [LICENSE:90-113]()

#### Copyleft Requirements

The GPL-2.0 license imposes specific obligations when distributing copies or derivatives, as defined in [LICENSE:90-113]():

1. **Source Code Availability** ([LICENSE:136-164]()): When distributing binaries, you must:
   - Provide complete source code, OR
   - Include a written offer valid for 3+ years to provide source, OR
   - Pass along source distribution information received

2. **License Preservation** ([LICENSE:79-88]()): All copies must:
   - Retain GPL-2.0 license terms
   - Include copyright notices
   - Display warranty disclaimer
   - Provide access to full license text

3. **Derivative Works** ([LICENSE:90-113]()): Modified versions must:
   - Carry prominent modification notices
   - Be licensed under GPL-2.0 as a whole
   - Be available to all third parties at no charge

**Sources:** [LICENSE:79-113](), [LICENSE:136-164]()

### Warranty Disclaimer

GPL-2.0 provides the software "AS IS" without warranty, as stated in [LICENSE:260-278]():

- No warranty for quality or performance ([LICENSE:260-268]())
- No liability for damages or data loss ([LICENSE:270-278]())
- Risk assumed entirely by the user

**Sources:** [LICENSE:260-278]()

---

## Third-Party Excluded Content

Three specific directories contain materials sourced from external origins and are **explicitly excluded** from GPL-2.0 licensing, as documented in [README.md:92-96]().

### Excluded Directories Mapping

```mermaid
graph TB
    EXCLUDED["Third-Party Excluded Content<br/>(README.md:92-96)"]
    
    subgraph MIRAI_DIR["tasks/mirai/samples/"]
        MIRAI_DESC["Real Mirai malware samples"]
        MIRAI_USE["Purpose: String decryption analysis<br/>Navigate obfuscated malware"]
    end
    
    subgraph EMB1_DIR["tasks/embedded_linux_1/samples/"]
        EMB1_DESC["Real embedded Linux firmware image"]
        EMB1_USE["Purpose: Firmware unpacking<br/>Filesystem exploration"]
    end
    
    subgraph EMB2_DIR["tasks/embedded_linux_2/samples/"]
        EMB2_DESC["Real embedded Linux firmware image"]
        EMB2_USE["Purpose: Hidden binary discovery<br/>Embedded analysis"]
    end
    
    EXCLUDED --> MIRAI_DIR
    EXCLUDED --> EMB1_DIR
    EXCLUDED --> EMB2_DIR
    
    MIRAI_DIR --> MIRAI_DESC
    MIRAI_DIR --> MIRAI_USE
    
    EMB1_DIR --> EMB1_DESC
    EMB1_DIR --> EMB1_USE
    
    EMB2_DIR --> EMB2_DESC
    EMB2_DIR --> EMB2_USE
```

**Sources:** [README.md:92-96]()

### Usage Restrictions

Materials in excluded directories are subject to the following constraints:

| Action | Permission | Notes |
|--------|------------|-------|
| **Local Analysis** | ✓ Permitted | Educational examination of samples |
| **Workshop Use** | ✓ Permitted | Teaching reverse engineering techniques |
| **Redistribution** | ✗ Prohibited | Cannot share, re-host, or distribute |
| **Modification** | ⚠ Restricted | Changes for local analysis only |
| **Commercial Use** | ⚠ Restricted | May violate third-party terms |
| **Derivative Works** | ✗ Prohibited | Cannot create public derivatives |

**Sources:** [README.md:92-96]()

### Legal Rationale

The exclusion of these materials serves multiple purposes:

1. **Malware Samples** (`tasks/mirai/samples/`):
   - Real-world IoT malware specimens
   - Unknown or incompatible original licensing
   - Redistribution could violate anti-malware regulations
   - Educational analysis permitted under fair use

2. **Vendor Firmware** (`tasks/embedded_linux_1/samples/`, `tasks/embedded_linux_2/samples/`):
   - Proprietary firmware from hardware vendors
   - Contains licensed third-party components
   - Vendor terms typically prohibit redistribution
   - Analysis protected as reverse engineering research

**Sources:** [README.md:92-96]()

---

## Subdirectory-Specific Licenses

The repository allows subdirectories to override the default GPL-2.0 license by including their own license files, as noted in [README.md:98]().

### License Precedence Hierarchy

```mermaid
graph TD
    FILE["File in Repository"]
    
    CHECK_SUBDIR["Check for LICENSE file<br/>in same directory"]
    CHECK_PARENT["Check parent directory<br/>up to repository root"]
    CHECK_EXCLUDED["Check if path matches<br/>excluded directories"]
    
    SUBDIR_LIC["Apply Subdirectory LICENSE"]
    DEFAULT_GPL["Apply Default GPL-2.0<br/>LICENSE:1-340"]
    THIRD_PARTY_LIC["Third-Party Terms<br/>Analysis/Education Only"]
    
    FILE --> CHECK_SUBDIR
    CHECK_SUBDIR -->|"LICENSE exists"| SUBDIR_LIC
    CHECK_SUBDIR -->|"No LICENSE"| CHECK_EXCLUDED
    
    CHECK_EXCLUDED -->|"Matches exclusion<br/>(README.md:94-96)"| THIRD_PARTY_LIC
    CHECK_EXCLUDED -->|"Not excluded"| DEFAULT_GPL
    
    SUBDIR_LIC -->|"Precedence Rule<br/>(README.md:98)"| OVERRIDE["Subdirectory license<br/>takes precedence"]
```

**Sources:** [README.md:98]()

### Verification Process

To determine the license for a specific file:

1. Navigate to the file's directory
2. Check for a `LICENSE` file in that directory
3. If found, that license applies ([README.md:98]())
4. If not found, check if path matches exclusions ([README.md:94-96]())
5. Otherwise, apply repository-level GPL-2.0 ([README.md:90]())

**Sources:** [README.md:88-99]()

---

## Practical Guidance for Users

### Educational and Personal Use

All repository content, including excluded materials, may be used for educational purposes:

```mermaid
graph LR
    USER["Student/Instructor"]
    
    subgraph ALLOWED["Permitted Activities"]
        CLONE["Clone Repository<br/>git clone ..."]
        ANALYZE["Analyze Samples<br/>Ghidra, Binary Ninja"]
        EXECUTE["Run in Docker<br/>./docker_run.sh"]
        LEARN["Study Techniques<br/>Complete Tasks"]
        TEACH["Teach Workshops<br/>Educational Context"]
    end
    
    USER --> CLONE
    CLONE --> ANALYZE
    ANALYZE --> EXECUTE
    EXECUTE --> LEARN
    LEARN --> TEACH
```

**Sources:** [README.md:20-31](), [README.md:92-96]()

### Redistribution Scenarios

When sharing or redistributing repository content, apply the following decision tree:

```mermaid
flowchart TD
    START["Want to Redistribute Content"]
    
    CHECK_EXCLUDED{"Content from<br/>excluded directories?"}
    
    STOP["✗ PROHIBITED<br/>Cannot redistribute<br/>third-party samples"]
    
    CHECK_MOD{"Modified the content?"}
    
    INCLUDE_SOURCE["✓ Include complete source<br/>LICENSE:136-164"]
    PRESERVE_GPL["✓ Preserve GPL-2.0 license<br/>LICENSE:79-88"]
    ADD_NOTICE["✓ Add modification notice<br/>LICENSE:95-96"]
    
    SHARE_ORIGINAL["✓ Share original repository<br/>with GPL-2.0"]
    
    START --> CHECK_EXCLUDED
    CHECK_EXCLUDED -->|"Yes (README.md:94-96)"| STOP
    CHECK_EXCLUDED -->|"No"| CHECK_MOD
    
    CHECK_MOD -->|"Yes"| INCLUDE_SOURCE
    CHECK_MOD -->|"No"| SHARE_ORIGINAL
    
    INCLUDE_SOURCE --> PRESERVE_GPL
    PRESERVE_GPL --> ADD_NOTICE
    ADD_NOTICE --> DISTRIBUTE["✓ May Distribute"]
    
    SHARE_ORIGINAL --> DISTRIBUTE
```

**Sources:** [README.md:88-99](), [LICENSE:79-113](), [LICENSE:136-164]()

### Creating Derivative Works

For instructors or organizations creating derivative workshops:

#### Compliant Derivative Workflow

| Step | Requirement | GPL-2.0 Reference |
|------|-------------|-------------------|
| 1. Fork Repository | Permitted under GPL-2.0 | [LICENSE:90-113]() |
| 2. Modify GPL Content | Add modification notices to changed files | [LICENSE:95-96]() |
| 3. Remove Excluded Samples | Delete `tasks/mirai/samples/`, `tasks/embedded_linux_1/samples/`, `tasks/embedded_linux_2/samples/` | [README.md:94-96]() |
| 4. Add Custom Samples | Ensure your samples are GPL-compatible | [LICENSE:90-113]() |
| 5. License Derivative | Must use GPL-2.0 for entire work | [LICENSE:98-101]() |
| 6. Publish Source | Provide complete source code | [LICENSE:136-164]() |

**Sources:** [README.md:88-99](), [LICENSE:90-164]()

#### Non-Compliant Actions to Avoid

```mermaid
graph TB
    VIOLATIONS["GPL-2.0 Violations"]
    
    V1["✗ Redistribute without source code<br/>LICENSE:136-164"]
    V2["✗ Change license to proprietary<br/>LICENSE:98-101"]
    V3["✗ Remove copyright notices<br/>LICENSE:83-84"]
    V4["✗ Redistribute excluded samples<br/>README.md:92-96"]
    V5["✗ Sublicense to third parties<br/>LICENSE:172-178"]
    
    VIOLATIONS --> V1
    VIOLATIONS --> V2
    VIOLATIONS --> V3
    VIOLATIONS --> V4
    VIOLATIONS --> V5
    
    V1 --> CONSEQUENCE["Automatic License Termination<br/>LICENSE:172-178"]
    V2 --> CONSEQUENCE
    V3 --> CONSEQUENCE
    V5 --> CONSEQUENCE
    
    V4 --> LEGAL["Potential Legal Action<br/>Third-Party Rights Violation"]
```

**Sources:** [README.md:88-99](), [LICENSE:79-88](), [LICENSE:98-101](), [LICENSE:136-164](), [LICENSE:172-178]()

---

## Summary Table: License Quick Reference

| Repository Component | License | Redistribution | Modification | Commercial Use |
|---------------------|---------|----------------|--------------|----------------|
| Infrastructure (`docker_run.sh`, `compose.yaml`, `Dockerfile`) | GPL-2.0 | ✓ Yes (with source) | ✓ Yes (GPL-2.0) | ✓ Yes |
| Documentation (`README.md`, `tasks/*/task.md`) | GPL-2.0 | ✓ Yes (with source) | ✓ Yes (GPL-2.0) | ✓ Yes |
| Custom Samples (most `tasks/*/samples/*`) | GPL-2.0 | ✓ Yes (with source) | ✓ Yes (GPL-2.0) | ✓ Yes |
| Source Code (`*.c`, `Makefile`) | GPL-2.0 | ✓ Yes (with source) | ✓ Yes (GPL-2.0) | ✓ Yes |
| `tasks/mirai/samples/` | Third-Party | ✗ No | ⚠ Local only | ✗ No |
| `tasks/embedded_linux_1/samples/` | Third-Party | ✗ No | ⚠ Local only | ✗ No |
| `tasks/embedded_linux_2/samples/` | Third-Party | ✗ No | ⚠ Local only | ✗ No |

**Sources:** [README.md:88-99](), [LICENSE:1-340]()

---

