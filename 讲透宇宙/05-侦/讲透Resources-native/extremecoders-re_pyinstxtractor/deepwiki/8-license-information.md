<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/pyinstxtractor · page 8 License Information · fetched 2026-11-16 -->

# License Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms that govern the PyInstXtractor tool and outlines the rights and responsibilities of users and contributors. PyInstXtractor is free and open-source software distributed under the GNU General Public License.

## License Overview

PyInstXtractor is licensed under the GNU General Public License version 3 (GNU GPL v3), a copyleft license that ensures the software remains free and that derivatives of the software are also distributed under the same terms.

The complete license text is provided in the `LICENSE` file at the root of the repository [LICENSE:1-674]().

Sources: [LICENSE:1-674]()

## GNU GPL v3 Core Principles

The GNU General Public License is intended to guarantee freedom to share and change all versions of a program [LICENSE:14-17](). It is founded on four essential freedoms:

1.  **Freedom to use** - The freedom to run the program for any purpose [LICENSE:22-23]().
2.  **Freedom to study** - The freedom to receive source code and change the software [LICENSE:24-26]().
3.  **Freedom to share** - The freedom to distribute copies of free software [LICENSE:23-24]().
4.  **Freedom to improve** - The freedom to use pieces of it in new free programs [LICENSE:26-27]().

These freedoms ensure that users have control over the software they use and protect against attempts to deny these rights [LICENSE:29-30]().

### Key License Characteristics

```mermaid
flowchart TD
    gpl["GNU GPL v3"] --> freedoms["Four Freedoms"]
    gpl --> copyleft["Copyleft Protection"]
    gpl --> patents["Patent Protection"]
    gpl --> compat["License Compatibility"]
    
    freedoms --> use["Freedom to Use"]
    freedoms --> study["Freedom to Study/Modify"]
    freedoms --> share["Freedom to Share"]
    freedoms --> improve["Freedom to Improve"]
    
    copyleft --> same["Derivatives must use<br>same license"]
    
    patents --> grant["Automatic patent grant<br>from contributors"]
    
    compat --> affero["Compatible with AGPL v3"]
    compat --> lgpl["Compatible with LGPL v3"]
```

Sources: [LICENSE:10-67]()

## License Application to PyInstXtractor

### Code Components and License Coverage

The "Program" refers to any copyrightable work licensed under this License [LICENSE:80-81](). In the context of this repository, it covers the source code, including the `PyInstArchive` and `CTOCEntry` classes, and the extraction logic.

```mermaid
flowchart TD
    license["GNU GPL v3 License"] --> repository["PyInstXtractor Repository"]
    
    repository --> source["Source Code"]
    repository --> docs["Documentation"]
    
    source --> main["pyinstxtractor.py"]
    
    main --> PyInstArchive["class PyInstArchive"]
    main --> CTOCEntry["class CTOCEntry"]
    
    docs --> readme["README.md"]
    docs --> license_file["LICENSE"]
    
    subgraph "License Coverage"
        source
        docs
    end
```

Sources: [LICENSE:75-90]()

## User Rights and Responsibilities

### What You Can Do

*   **Use PyInstXtractor** for any purpose, including commercial use [LICENSE:22-23]().
*   **Study and modify** the PyInstXtractor code to suit your needs [LICENSE:25-26]().
*   **Propagate and convey** the work, which includes copying and distribution with or without modification [LICENSE:92-102]().
*   **Access Corresponding Source**, which includes all the source code needed to generate, install, and run the object code [LICENSE:134-137]().

### What You Must Do

When conveying a "covered work" (the unmodified Program or a work based on it) [LICENSE:89-90](), you must:

1.  **Convey the source code**: You must convey the Corresponding Source in a way that allows recipients to receive it [LICENSE:245-247]().
2.  **Include the License**: You must give all recipients a copy of this License [LICENSE:197-198]().
3.  **Preserve Notices**: You must keep intact all notices stating that this License applies to the work [LICENSE:195-197]().
4.  **Mark Modifications**: If you modify the Program, you must carry prominent notices stating that you changed it and the date of change [LICENSE:211-213]().
5.  **License under GPL v3**: You must license the entire work, as a whole, under this License to anyone who comes into possession of a copy [LICENSE:215-217]().

Sources: [LICENSE:134-137](), [LICENSE:195-241]()

## Distribution Requirements Table

| Action | Requirements |
| :--- | :--- |
| **Using PyInstXtractor privately** | No requirement to share source or modifications [LICENSE:94-95](). |
| **Conveying verbatim copies** | Include copyright notice, disclaimer of warranty, and a copy of the License [LICENSE:195-200](). |
| **Conveying modified versions** | Must mark changes [LICENSE:211-213](), license the whole work under GPL v3 [LICENSE:215-217](), and provide source [LICENSE:245-247](). |
| **Combining into a larger work** | If the combination is a "work based on the Program," the entire work must be GPL v3 [LICENSE:215-217](). |

Sources: [LICENSE:94-95](), [LICENSE:195-247]()

## License Compatibility

The GNU GPL v3 allows for combining code with works licensed under different terms under specific conditions, such as Section 7 "Additional Terms" [LICENSE:343-345](). It is explicitly compatible with the GNU Affero General Public License version 3 [LICENSE:552-555]().

```mermaid
flowchart LR
    pyinst["PyInstXtractor<br>GPL v3"] --> combined["Combined Software"]
    
    subgraph "Compatible for Integration"
        gpl3["Other GPL v3 Software"]
        agpl3["AGPL v3 Software"]
        lgpl3["LGPL v3 Software"]
        permissive["MIT/BSD/Apache Licensed Software"]
        public["Public Domain Software"]
    end
    
    subgraph "Incompatible for Integration"
        prop["Proprietary Software"]
        gpl2["GPL v2 only Software"]
        otherlicense["Incompatible Licensed Software"]
    end
    
    gpl3 --> combined
    agpl3 --> combined
    lgpl3 --> combined
    permissive --> combined
    public --> combined
    
    combined --> mustbe["Must be distributed<br>under GPL v3"]
```

Sources: [LICENSE:343-345](), [LICENSE:552-555]()

## Disclaimer of Warranty

THERE IS NO WARRANTY FOR THE PROGRAM, TO THE EXTENT PERMITTED BY APPLICABLE LAW [LICENSE:598-599](). THE ENTIRE RISK AS TO THE QUALITY AND PERFORMANCE OF THE PROGRAM IS WITH YOU [LICENSE:602-604](). IN NO EVENT UNLESS REQUIRED BY APPLICABLE LAW WILL ANY COPYRIGHT HOLDER BE LIABLE TO YOU FOR DAMAGES [LICENSE:609-612]().

Sources: [LICENSE:598-619]()

## How to Comply with the License

### When Using PyInstXtractor
Running the tool for personal or internal use does not trigger the requirement to distribute source code [LICENSE:94-95]().

### When Conveying PyInstXtractor
If you provide the script to others:
1.  Provide a copy of the `LICENSE` file [LICENSE:197-198]().
2.  Maintain the copyright headers in `pyinstxtractor.py`.
3.  Ensure the recipient can access the source code (which is the script itself in this case) [LICENSE:112-114]().

### When Building Upon PyInstXtractor
If you use the `PyInstArchive` class in another project:
1.  Your project must also be licensed under GNU GPL v3 [LICENSE:215-217]().
2.  You must provide the Corresponding Source for your entire project [LICENSE:245-247]().

Sources: [LICENSE:94-95](), [LICENSE:112-114](), [LICENSE:197-217](), [LICENSE:245-247]()

## License and Contribution Workflow

```mermaid
sequenceDiagram
    participant User
    participant Contributor
    participant PyInstXtractor
    participant FSF as "Free Software Foundation"
    
    FSF->>PyInstXtractor: Provides GPL-3.0 License Terms
    PyInstXtractor->>User: Grants Rights (Use, Study, Share, Modify)
    User->>User: Uses PyInstXtractor
    
    Contributor->>PyInstXtractor: Makes Modifications
    PyInstXtractor->>Contributor: Requires GPL-3.0 on Modifications
    Contributor->>User: Shares Modified Version
    Note over Contributor,User: Must provide source code<br>and license under GPL-3.0
    
    User->>User: Receives Same Rights<br>for Modified Version
```

Sources: [LICENSE:448-461]()

## Implications for Commercial Use

The GPL does not prohibit charging a fee for the physical act of transferring a copy, nor does it prohibit providing support for a fee [LICENSE:205-206](). However, you cannot restrict the recipient's rights to further redistribute or modify the code they received from you [LICENSE:388-391]().

Sources: [LICENSE:205-206](), [LICENSE:388-391]()

---

