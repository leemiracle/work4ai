<!-- source: DeepWiki mcp.deepwiki.com · repo zrax/pycdc · page 8 License · fetched 2026-11-16 -->

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms applicable to the pycdc Python bytecode decompiler project. It provides information about the rights granted to users and the obligations they must fulfill when using, modifying, or distributing the software.

## License Overview

The pycdc project is licensed under the GNU General Public License version 3 (GPL-3.0), a free, copyleft license published by the Free Software Foundation on June 29, 2007 [LICENSE:1-2](). This license ensures users have the freedom to use, study, modify, and share the software while requiring that derivative works remain under the same license terms [LICENSE:10-20]().

```mermaid
flowchart TD
    subgraph "GNU GPL v3 Core Freedoms"
        Freedom0["Freedom to Run"]
        Freedom1["Freedom to Study"]
        Freedom2["Freedom to Share"]
        Freedom3["Freedom to Modify"]
        
        Freedom0 --- Copyleft["Copyleft Protection"]
        Freedom1 --- Copyleft
        Freedom2 --- Copyleft
        Freedom3 --- Copyleft
        
        Copyleft --> Derivatives["Derivative Works<br>Must Remain GPL"]
    end
```

Sources: [LICENSE:1-67]()

## License Applicability to pycdc Components

The GPL-3.0 license applies to "The Program", which refers to any copyrightable work licensed under these terms [LICENSE:80-82](). In this repository, it encompasses all source code, including the decompiler logic, disassembler logic, and the core library.

```mermaid
graph TD
    subgraph "pycdc Codebase Entities"
        GPL["GNU GPL v3 License"] --> Components
        
        subgraph "Components"
            Tools["Executable Tools"]
            Core["pycxx Library"]
        end
        
        subgraph "Tools"
            pycdc["pycdc.cpp"]
            pycdas["pycdas.cpp"]
        end
        
        subgraph "Core Library (pycxx)"
            AST["AST.cpp / ASTNode.h"]
            BytecodeProc["pyc_code.cpp / bytecode_ops.inl"]
            PycObjects["pyc_object.cpp / PycObject.h"]
        end
    end
    
    Tools --> pycdc
    Tools --> pycdas
    Core --> AST
    Core --> BytecodeProc
    Core --> PycObjects
```

Sources: [LICENSE:80-91]()

## User Rights and Obligations

### Rights Granted

Under the GPL-3.0, users of pycdc have the following rights:

1.  **Run the Software**: Use pycdc and pycdas tools without restriction [LICENSE:22-27]().
2.  **Access Source Code**: The "Corresponding Source" must be available for any object code distributed [LICENSE:134-144]().
3.  **Modify**: Create "modified versions" based on the original Program [LICENSE:84-88]().
4.  **Convey**: Distribute copies of the software to others [LICENSE:99-101]().

### License Compliance Requirements

When using or distributing pycdc, users must comply with the following requirements:

| Activity | Requirements |
| :--- | :--- |
| Using pycdc/pycdas without modification | No special requirements for private use. |
| Modifying pycdc for private use | No requirement to publish changes if not "conveying" [LICENSE:92-97](). |
| Distributing original pycdc | Must include a copy of the license and copyright notices [LICENSE:154-159](). |
| Distributing modified pycdc | Must provide "Corresponding Source" and mark the work as modified [LICENSE:208-215](). |
| Incorporating pycdc code into another project | The combined work becomes a "covered work" and must be GPL-3.0 [LICENSE:89-91](). |

Sources: [LICENSE:92-101](), [LICENSE:154-178](), [LICENSE:195-244]()

## Source Code Distribution Requirements

The GPL-3.0 requires that when "conveying" (distributing) pycdc in object code form, the "Corresponding Source" must be provided [LICENSE:245-250]().

```mermaid
flowchart TD
    Distribution["Conveying Object Code<br>(e.g. Compiled Binaries)"]
    
    Distribution --> OptionA["Section 6a:<br>Physical Distribution"]
    Distribution --> OptionB["Section 6b:<br>Written Offer"]
    Distribution --> OptionC["Section 6d:<br>Network Server Access"]
    
    OptionA --> RequirementA["Include Source on<br>Physical Medium"]
    OptionB --> RequirementB["Provide Written Offer<br>Valid for 3+ Years"]
    OptionC --> RequirementC["Offer Source from same<br>Network Location"]
    
    RequirementA --> Compliance["GPL-3.0 Compliance"]
    RequirementB --> Compliance
    RequirementC --> Compliance
```

Sources: [LICENSE:245-294]()

## No Warranty Provision

As specified in the license, the Program is provided "as is" without warranty of any kind [LICENSE:589-594](). The authors and copyright holders are not liable for damages resulting from the use of the software [LICENSE:604-610]().

```mermaid
graph LR
    subgraph "Warranty and Liability Disclaimers"
        NoWarranty["Disclaimer of Warranty<br>(Section 15)"]
        LimitedLiability["Limitation of Liability<br>(Section 16)"]
    end
    
    NoWarranty --> UserRisk["'AS IS' Condition"]
    LimitedLiability --> UserRisk["No Liability for Damages"]
```

Sources: [LICENSE:589-619]()

## License Implications for Derivative Works

When creating projects that build upon or incorporate pycdc code, the GPL-3.0 "copyleft" nature applies to the "work as a whole" [LICENSE:227-230]().

| Type of Work | License Requirement |
| :--- | :--- |
| Modified version of `AST.cpp` | Must be licensed under GPL-3.0 [LICENSE:211-213](). |
| Linking `pycxx` library into a new app | The entire application must be licensed under GPL-3.0 [LICENSE:227-230](). |
| Shell script calling `pycdc` binary | Generally considered "mere aggregation" if they remain separate programs [LICENSE:237-244](). |
| Documentation or non-software assets | May be under different licenses unless they contain Program code. |

Sources: [LICENSE:208-244](), [LICENSE:343-405]()

## Full License Text

The complete text of the GNU General Public License version 3 is included in the repository in the `LICENSE` file [LICENSE:1-674](). It contains detailed definitions of "Corresponding Source", "System Libraries", and the legal framework for termination of rights in case of violation [LICENSE:406-424]().

For additional guidance on GPL compliance, users can refer to:
*   [GNU GPL Frequently Asked Questions](https://www.gnu.org/licenses/gpl-faq.html)
*   [Free Software Foundation Licensing Information](https://www.fsf.org/licensing/)

Sources: [LICENSE:1-674]()

---

