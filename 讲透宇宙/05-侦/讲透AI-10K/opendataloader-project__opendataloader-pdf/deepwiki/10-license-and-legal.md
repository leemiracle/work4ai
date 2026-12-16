<!-- source: DeepWiki mcp.deepwiki.com · repo opendataloader-project/opendataloader-pdf · page 10 License and Legal · fetched 2026-11-19 -->

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [LICENSE_TEMPLATE/license.txt](LICENSE_TEMPLATE/license.txt)
- [NOTICE](NOTICE)
- [THIRD_PARTY/THIRD_PARTY_LICENSES.md](THIRD_PARTY/THIRD_PARTY_LICENSES.md)
- [THIRD_PARTY/THIRD_PARTY_NOTICES.md](THIRD_PARTY/THIRD_PARTY_NOTICES.md)
- [THIRD_PARTY/licenses/BSD-2-Clause.txt](THIRD_PARTY/licenses/BSD-2-Clause.txt)
- [THIRD_PARTY/licenses/BSD-3-Clause.txt](THIRD_PARTY/licenses/BSD-3-Clause.txt)
- [THIRD_PARTY/licenses/Blue-Oak-1.0.0.txt](THIRD_PARTY/licenses/Blue-Oak-1.0.0.txt)
- [THIRD_PARTY/licenses/CDDL-1.1.txt](THIRD_PARTY/licenses/CDDL-1.1.txt)
- [THIRD_PARTY/licenses/EDL-1.0.txt](THIRD_PARTY/licenses/EDL-1.0.txt)
- [THIRD_PARTY/licenses/EPL-1.0.txt](THIRD_PARTY/licenses/EPL-1.0.txt)
- [THIRD_PARTY/licenses/EPL-2.0.txt](THIRD_PARTY/licenses/EPL-2.0.txt)
- [THIRD_PARTY/licenses/ISC.txt](THIRD_PARTY/licenses/ISC.txt)
- [THIRD_PARTY/licenses/LICENSE-JJ2000.txt](THIRD_PARTY/licenses/LICENSE-JJ2000.txt)
- [THIRD_PARTY/licenses/MIT.txt](THIRD_PARTY/licenses/MIT.txt)

</details>



This document covers the licensing terms, legal requirements, and compliance considerations for the OpenDataLoader PDF project. As of version 2.0, the project has transitioned to the **Apache License 2.0**, a permissive open-source license that facilitates enterprise integration and commercial use [NOTICE:36-38]().

## License Transition and Overview

OpenDataLoader PDF v2.0 moved from the **Mozilla Public License 2.0 (MPL-2.0)** to the **Apache License 2.0** [NOTICE:36-38](). This change was implemented to streamline usage rights and remove file-level source disclosure requirements common in weak-copyleft licenses, lowering the legal barrier for organizations integrating the tool into internal data pipelines and proprietary products [LICENSE:123-128]().

### Key License Characteristics

The Apache-2.0 license provides the following permissions and requirements:

| Permission | Requirement | Restriction |
|------------|-------------|-------------|
| Commercial use [LICENSE:66-71]() | Include copy of `LICENSE` [LICENSE:94-95]() | No trademark rights [LICENSE:101-102]() |
| Modification [LICENSE:89-91]() | Retain `NOTICE` file [LICENSE:106-115]() | No warranty provided [LICENSE:145-148]() |
| Distribution [LICENSE:89-91]() | Retain copyright/attribution [LICENSE:100-104]() | No liability coverage [LICENSE:150-155]() |
| Patent use [LICENSE:73-77]() | Mark modified files [LICENSE:97-98]() | Patent litigation termination [LICENSE:81-87]() |

### Historical Note
Versions prior to v2.0 remain under the MPL-2.0 license and are unaffected by this change [NOTICE:36-37](). The Apache-2.0 terms apply strictly to v2.0 and later [NOTICE:37-38]().

Sources: [LICENSE:1-180](), [NOTICE:1-39](), [LICENSE_TEMPLATE/license.txt:1-14]()

## Core Definitions and Implementation

The Apache License 2.0 defines specific entities and forms that govern how the code is handled.

### Legal Entity Mapping

This diagram maps the natural language concepts of software ownership and use to the specific definitions found in the `LICENSE` file.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Developer or User"]
        B["Company or Organization"]
        C["The Original Repository"]
        D["Modified Fork"]
    end

    subgraph "Code Entity Space (LICENSE Definitions)"
        E["'You' (or 'Your') [LICENSE:23-24]"]
        F["'Legal Entity' [LICENSE:15-21]"]
        G["'Work' [LICENSE:35-38]"]
        H["'Derivative Works' [LICENSE:40-47]"]
    end

    A --- E
    B --- F
    C --- G
    D --- H
```

### Usage and Distribution Flow

The following diagram illustrates the legal requirements when moving from the core repository (`Source` form) to a distributed product (`Object` form).

```mermaid
graph TD
    SRC["'Source' Form [LICENSE:26-28]"] --> PROC["Mechanical Transformation (Build/Compile)"]
    PROC --> OBJ["'Object' Form [LICENSE:30-34]"]
    
    OBJ --> DIST{"Distributing?"}
    
    DIST -- "Yes" --> REQ1["Provide LICENSE copy [LICENSE:94-95]"]
    DIST -- "Yes" --> REQ2["Provide NOTICE copy [LICENSE:106-115]"]
    DIST -- "Yes" --> REQ3["Retain Attribution Notices [LICENSE:100-104]"]
    DIST -- "Yes" --> REQ4["Mark Modified Files [LICENSE:97-98]"]
    
    style REQ1 stroke-dasharray: 5 5
    style REQ2 stroke-dasharray: 5 5
    style REQ3 stroke-dasharray: 5 5
    style REQ4 stroke-dasharray: 5 5
```

Sources: [LICENSE:7-64](), [LICENSE:89-122]()

## Third-Party Components and Notices

OpenDataLoader PDF integrates several third-party libraries. These are documented in the `THIRD_PARTY/` directory. Hancom, Inc. maintains specific distribution rights for components like veraPDF under the Mozilla Public License 2.0 (MPL-2.0) [THIRD_PARTY/THIRD_PARTY_LICENSES.md:4]().

### Major Third-Party Dependencies

| Component | Version | License | Attribution |
| :--- | :--- | :--- | :--- |
| **veraPDF** | Varies | MPL-2.0 | Hancom, Inc. / veraPDF Consortium [THIRD_PARTY/THIRD_PARTY_LICENSES.md:4]() |
| **Apache PDFBox** | 3.0.4 | Apache-2.0 | Apache Software Foundation [THIRD_PARTY/THIRD_PARTY_NOTICES.md:68]() |
| **esbuild** | 0.25.12 | MIT | Evan Wallace [THIRD_PARTY/THIRD_PARTY_NOTICES.md:87]() |
| **AssertJ** | 3.27.7 | Apache-2.0 | original author or authors [THIRD_PARTY/THIRD_PARTY_NOTICES.md:72]() |
| **Byte Buddy** | 1.18.3 | Apache-2.0 | Rafael Winterhalter [THIRD_PARTY/THIRD_PARTY_NOTICES.md:76]() |

### Third-Party License Types
The project includes a variety of permissive and weak-copyleft licenses found in the `THIRD_PARTY/licenses/` directory:
*   **Apache-2.0**: Used by many Java and Node.js utilities (e.g., `@eslint/config-array`) [THIRD_PARTY/THIRD_PARTY_LICENSES.md:36-46]().
*   **MIT**: Predominant in the Node.js/TypeScript ecosystem (e.g., `@types/node`, `esbuild`) [THIRD_PARTY/THIRD_PARTY_LICENSES.md:8-33]().
*   **MPL-2.0**: Specifically for veraPDF components [THIRD_PARTY/THIRD_PARTY_LICENSES.md:4]().
*   **BSD-2-Clause / BSD-3-Clause**: Used by specific sub-components [THIRD_PARTY/licenses/BSD-2-Clause.txt:1-22](), [THIRD_PARTY/licenses/BSD-3-Clause.txt:1-30]().
*   **ISC**: Used by CLI utilities like `@isaacs/cliui` [THIRD_PARTY/licenses/ISC.txt:1-16]().
*   **EPL-1.0 / EPL-2.0**: Used by Eclipse-related components [THIRD_PARTY/licenses/EPL-1.0.txt:1-100]().

Sources: [THIRD_PARTY/THIRD_PARTY_LICENSES.md:1-92](), [THIRD_PARTY/THIRD_PARTY_NOTICES.md:1-101](), [THIRD_PARTY/licenses/BSD-2-Clause.txt:1-22](), [THIRD_PARTY/licenses/EPL-1.0.txt:1-50]()

## Legal Considerations and Disclaimers

### Warranty and Liability
As per the Apache-2.0 terms, the software is provided on an **"AS IS" BASIS**, without warranties or conditions of any kind, either express or implied, including warranties of title, non-infringement, merchantability, or fitness for a particular purpose [LICENSE:145-148](). 

In no event and under no legal theory shall any contributor be liable for damages, including any direct, indirect, special, incidental, or consequential damages arising out of the use or inability to use the Work [LICENSE:150-155]().

### Patent License and Termination
Each contributor grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free patent license [LICENSE:73-77](). However, if "You" institute patent litigation against any entity (including a cross-claim or counterclaim) alleging that the Work constitutes direct or contributory patent infringement, then any patent licenses granted to "You" under this License for that Work shall terminate as of the date such litigation is filed [LICENSE:81-87]().

### Contribution Policy
Unless explicitly stated otherwise, any contribution intentionally submitted for inclusion in the Work by "You" to the Licensor shall be under the terms and conditions of the Apache-2.0 license, without any additional terms or conditions [LICENSE:130-136]().

Sources: [LICENSE:145-161](), [LICENSE:73-87](), [NOTICE:1-14]()

---

