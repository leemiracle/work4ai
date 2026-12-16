<!-- source: DeepWiki mcp.deepwiki.com · repo op7418/guizang-ppt-skill · page 5 Licensing · fetched 2026-11-19 -->

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the legal framework governing the `guizang-ppt-skill` repository. The project is released under the **MIT License**, a permissive free software license that allows for high flexibility in use, modification, and distribution while maintaining a standard disclaimer of warranty.

## License Overview

The repository is owned and copyrighted by **op7418 (歸藏)** as of 2026 [LICENSE:3-3](). The MIT License is chosen to encourage the adoption of the "Electronic Magazine × Electronic Ink" aesthetic in automated presentation generation workflows.

### Permitted Actions
Under the terms of the MIT License, any person obtaining a copy of the software and associated documentation files is granted permission to:
*   **Use**: Execute the skill within `Claude Code` or other environments [LICENSE:5-7]().
*   **Copy & Distribute**: Share the original or modified source code [LICENSE:8-9]().
*   **Modify**: Alter the CSS layout engine, WebGL shaders, or AI prompt logic [LICENSE:7-7]().
*   **Merge & Sublicense**: Incorporate the code into larger projects or commercial products [LICENSE:7-9]().
*   **Sell**: Sell copies of the software as part of a package or service [LICENSE:8-9]().

### Compliance Requirements
The license imposes one primary condition for all users and redistributors:
*   **Preservation of Notice**: The original copyright notice and the permission notice must be included in all copies or substantial portions of the software [LICENSE:12-13]().

**Sources:**
* [LICENSE:1-22]()

---

## Technical Implementation of Licensing Terms

The following diagram illustrates how the license governs the interaction between the "Natural Language Space" (User Intent) and the "Code Entity Space" (Repository Assets).

### Diagram: License Governance Flow

| Type | Description |
| :--- | :--- |
| **User Entity** | The individual or organization interacting with the repository. |
| **Code Entity** | The specific files and logic defined in the `guizang-ppt-skill` codebase. |
| **Legal Boundary** | The MIT License wrapper defining the transition of rights. |

**License Interaction Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Actions)"
        A["'Install this skill'"]
        B["'Modify the WebGL shader'"]
        C["'Distribute custom templates'"]
    end

    subgraph "Legal Boundary (MIT License)"
        L1["Copyright Notice (c) 2026 op7418"]
        L2["Permission Grant"]
        L3["Warranty Disclaimer"]
    end

    subgraph "Code Entity Space (Repository Assets)"
        F1["assets/template.html"]
        F2["references/themes.md"]
        F3["SKILL.md"]
        F4["LICENSE"]
    end

    A --> L2
    B --> L2
    C --> L2
    
    L2 -.->|"Governs Access"| F1
    L2 -.->|"Governs Logic"| F3
    L1 -.->|"Must be included in"| F4
    L3 -.->|"Protects Author of"| F1
```
**Sources:**
* [LICENSE:3-13]()

---

## Warranty and Liability Disclaimer

The software is provided on an "AS IS" basis. This section clarifies the limits of the author's responsibility regarding the performance or output of the `guizang-ppt-skill`.

### Disclaimer Table

| Provision | Description | Code Reference |
| :--- | :--- | :--- |
| **No Warranty** | No guarantees of merchantability or fitness for a particular purpose (e.g., specific presentation outcomes). | [LICENSE:15-17]() |
| **Liability Limit** | The author (`op7418`) is not liable for any claims, damages, or other liability arising from the use of the code. | [LICENSE:17-21]() |
| **Scope of Protection** | Applies to contract actions, torts, or any other dealings related to the software. | [LICENSE:19-21]() |

### Data Flow of Liability Protection
This diagram bridges the functional execution of the code to the legal protections afforded to the author.

**Liability Protection Mapping**
```mermaid
graph LR
    subgraph "Code Execution (Code Entity Space)"
        E1["bootGL() Execution"]
        E2["go(n) Navigation"]
        E3["CSS Grid Rendering"]
    end

    subgraph "Outcome Space"
        O1["Visual Glitch"]
        O2["Runtime Error"]
        O3["Data Loss"]
    end

    subgraph "Legal Shield (License Disclaimer)"
        D["THE SOFTWARE IS PROVIDED 'AS IS'"]
    end

    E1 --> O1
    E2 --> O2
    E3 --> O3

    O1 --> D
    O2 --> D
    O3 --> D
```

**Sources:**
* [LICENSE:15-21]()

---

