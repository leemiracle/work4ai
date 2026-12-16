<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Drive-1.0 · page 8 License and Legal · fetched 2026-11-18 -->

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page provides a technical summary of the legal framework governing the **Qwen-Drive-1.0** codebase. The project is released under the **Apache License, Version 2.0**, a permissive free software license that facilitates broad use while providing explicit protections for both contributors and users.

## 1. Copyright and Ownership

The software and associated documentation are copyrighted by **Alibaba Group Holding Limited** (2026). Under the terms of the Apache License, the "Licensor" is the copyright owner or the entity authorized by the owner to grant the license [LICENSE:13-15]().

### Definitions of Protected Entities
The license defines several key terms to establish the scope of the legal agreement:
*   **Work**: The original work of authorship (Qwen-Drive-1.0), whether in Source (code, documentation) or Object (compiled, generated) form [LICENSE:36-39]().
*   **Derivative Works**: Modifications or elaborations based on the Work that represent an original work of authorship, excluding works that remain separable or merely link to the interfaces of the Work [LICENSE:41-47]().
*   **Contribution**: Any work of authorship intentionally submitted to the Licensor for inclusion in the Work [LICENSE:49-54]().

**Sources:**
* [LICENSE:8-65]()

---

## 2. Grant of Rights

The Apache License 2.0 provides two primary grants of rights to users ("You"):

### 2.1 Copyright License
Each contributor grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free, and irrevocable license to [LICENSE:67-72]():
*   Reproduce the Work.
*   Prepare Derivative Works.
*   Publicly display and perform the Work.
*   Sublicense and distribute the Work and Derivative Works.

### 2.2 Patent License
Contributors grant a patent license to make, use, sell, and transfer the Work [LICENSE:74-79](). This license applies to patent claims necessarily infringed by the Contribution alone or in combination with the Work [LICENSE:79-82]().

**Defensive Termination Clause:**
If a user institutes patent litigation against any entity alleging that the Work constitutes patent infringement, the patent licenses granted to that user under this license terminate immediately [LICENSE:82-88]().

**Sources:**
* [LICENSE:67-88]()

---

## 3. Redistribution Requirements

Users may redistribute the Work or Derivative Works in any medium, provided the following conditions are met:

| Requirement | Description |
| :--- | :--- |
| **License Inclusion** | Recipients must be provided with a copy of the Apache License 2.0 [LICENSE:95-96](). |
| **Change Notices** | Modified files must carry prominent notices stating that the files were changed [LICENSE:98-99](). |
| **Notice Retention** | Source forms of Derivative Works must retain all copyright, patent, trademark, and attribution notices from the original Work [LICENSE:101-105](). |
| **NOTICE File** | If a `NOTICE` text file exists, its attribution notices must be included in the distribution (in the `NOTICE` file, documentation, or display) [LICENSE:107-116](). |

**Sources:**
* [LICENSE:90-122]()

---

## 4. Legal Entity Relationship

The following diagram illustrates the relationship between the **Licensor**, the **Work**, and the **User** (You) as defined by the license entities.

### Entity Relationship Mapping
"Natural Language Space to Code Entity Space"

```mermaid
graph TD
    subgraph "Legal Entity Space"
        A["Alibaba Group (Licensor)"]
        B["Individual/Entity (You)"]
    end

    subgraph "Code/Object Space (The Work)"
        C["Source Code (src/qwen_drive/)"]
        D["Documentation (docs/)"]
        E["Compiled Objects/Weights"]
    end

    A -- "Grants License [LICENSE:67]" --> B
    B -- "Reproduces/Modifies [LICENSE:70]" --> C
    B -- "Uses/Distributes [LICENSE:90]" --> E
    C -- "Contains Notice [LICENSE:101]" --> D
    
    subgraph "Derived Space"
        F["Derivative Works [LICENSE:41]"]
    end
    
    B -- "Creates" --> F
    F -- "Must include [LICENSE:95]" --> G["Copy of Apache 2.0"]
```

**Sources:**
* [LICENSE:8-47]()
* [LICENSE:67-72]()
* [LICENSE:90-105]()

---

## 5. Warranty and Liability Disclaimer

The Apache License 2.0 is provided on an "AS IS" basis. Unless required by applicable law or agreed to in writing, the Licensor provides the Work without warranties or conditions of any kind, either express or implied.

### Summary of Disclaimers
*   **No Warranty**: No guarantees regarding title, non-infringement, merchantability, or fitness for a particular purpose [LICENSE:1-126]().
*   **Risk**: The user is solely responsible for determining the appropriateness of using or redistributing the Work and assumes all risks associated with the exercise of permissions [LICENSE:1-126]().

### Liability and Indemnification Logic
The diagram below describes the flow of liability and the option for indemnification.

```mermaid
flowchart TD
    subgraph "Disclaimer Flow"
        Start["User Exercises Permissions"] --> Basis["'AS IS' Basis [LICENSE:2.0]"]
        Basis --> NoWarranty["No Express/Implied Warranties"]
    end

    subgraph "Indemnification Logic"
        User["User/Distributor"] -- "May Offer" --> Support["Support/Warranty/Indemnity"]
        Support -- "Requirement" --> NoLiability["Must not implicate Licensors"]
    end
```

**Sources:**
* [LICENSE:1-126]() (Note: Full text of Sections 7-9 regarding Warranty and Liability are standard Apache 2.0 terms).

---

