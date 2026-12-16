<!-- source: DeepWiki mcp.deepwiki.com · repo pyinstxtractor/pyinstxtractor-ng · page 8 License Information · fetched 2026-11-16 -->

# License Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This document provides detailed information about the licensing of PyInstxtractor-NG, explaining the terms under which the software is distributed and the implications for users, contributors, and distributors.

## License Overview

PyInstxtractor-NG is licensed under the GNU General Public License version 3 (GPL-3.0-only) as specified in the project configuration.

```mermaid
graph TD
    A["PyInstxtractor-NG"] -->|"Licensed under"| B["GNU GPL-3.0-only"]
    B --> C["Free Software License"]
    B --> D["Copyleft License"]
    
    C --> E["Freedom to Run"]
    C --> F["Freedom to Study"]
    C --> G["Freedom to Modify"]
    C --> H["Freedom to Distribute"]
    
    D --> I["Derivative Works Must Use<br>Same License"]
```

Sources: [pyproject.toml:6](), [LICENSE:1-4]()

## License Details

The GNU General Public License version 3 (GPL-3.0) is a free, copyleft license for software and other kinds of works. It was published by the Free Software Foundation on June 29, 2007.

Key characteristics of the GPL-3.0 license:

| Aspect | Description |
|--------|-------------|
| Type | Copyleft free software license |
| Permissions | Run, study, modify, and distribute the software |
| Conditions | Source code must be made available when distributing |
| | Modifications must be released under the same license |
| | License and copyright notice must be preserved |
| Limitations | No warranty provided |
| | No liability assumed by copyright holders |

Sources: [LICENSE:10-67]()

## License Application to PyInstxtractor-NG

The license applies to all components of PyInstxtractor-NG, covering both the main extraction functionality and supporting code.

```mermaid
graph TD
    A["PyInstxtractor-NG Repository"] --> B["Source Code"]
    A --> C["Documentation"]
    A --> D["Build Scripts"]
    
    B --> E["pyinstxtractor_ng.py"]
    B --> F["Dependencies"]
    
    G["GPL-3.0 License"] -->|"Covers"| A
    G -->|"Does Not Cover"| F
    
    F --> H["xdis v6.1.3"]
    F --> I["pycryptodome v3.17"]
    
    H -->|"Has Its Own License"| J["Individual Dependency Licenses"]
    I -->|"Has Its Own License"| J
```

Sources: [pyproject.toml:1-13](), [LICENSE:71-102]()

## User Rights and Obligations

### Rights Granted

The GPL-3.0 license grants users of PyInstxtractor-NG several fundamental rights:

1. **Freedom to use**: You can use PyInstxtractor-NG for any purpose, including commercial use.
2. **Freedom to study**: You can examine how PyInstxtractor-NG works and adapt it to your needs.
3. **Freedom to modify**: You can alter the source code of PyInstxtractor-NG.
4. **Freedom to distribute**: You can share the original or your modified versions of PyInstxtractor-NG.

Sources: [LICENSE:154-177]()

### Obligations When Distributing

When distributing PyInstxtractor-NG or modified versions, you must:

1. Provide the complete source code (or information on how to obtain it).
2. Include the full license text.
3. Preserve copyright notices and attributions.
4. License the entire work under GPL-3.0 (no mixing with incompatible licenses).
5. Indicate significant modifications you've made.

```mermaid
flowchart TD
    A["Distribution of PyInstxtractor-NG"] --> B{"Original or Modified?"}
    B -->|"Original"| C["Include Original License and Notices"]
    B -->|"Modified"| D["Include License and Notices"]
    D --> E["Indicate Your Modifications"]
    D --> F["Provide Source Code"]
    C --> F
    F --> G["License Entire Work Under GPL-3.0"]
```

Sources: [LICENSE:194-244](), [LICENSE:245-292]()

## Patent Provisions

The GPL-3.0 license includes provisions regarding software patents to protect users from patent litigation risks:

1. Contributors implicitly grant patent licenses for their contributions.
2. If you sue anyone over patent issues related to the software, your rights under the license may be terminated.

Sources: [LICENSE:471-538]()

## Disclaimer of Warranty and Limitation of Liability

PyInstxtractor-NG is provided "as is" without warranty of any kind. The license explicitly disclaims:

- Implied warranties of merchantability
- Fitness for a particular purpose
- Any guarantee of quality or performance

Additionally, the authors and contributors of PyInstxtractor-NG cannot be held liable for damages arising from the use of the software.

Sources: [LICENSE:589-619]()

## Relationship with Dependencies

PyInstxtractor-NG relies on external libraries that have their own licenses:

| Dependency | Version | Purpose | License Type |
|------------|---------|---------|-------------|
| xdis | 6.1.3 | Python bytecode disassembly | [Individual license] |
| pycryptodome | 3.17 | Cryptographic operations | [Individual license] |

While PyInstxtractor-NG itself is GPL-3.0 licensed, these dependencies maintain their original licenses. When distributing PyInstxtractor-NG, these dependencies' licenses must also be respected.

Sources: [pyproject.toml:9]()

## License Compatibility

When developing additions or extensions to PyInstxtractor-NG:

```mermaid
graph TD
    A["External Code"] --> B{"License Compatible with GPL-3.0?"}
    B -->|"Yes"| C["Can be Combined with PyInstxtractor-NG"]
    B -->|"No"| D["Cannot be Directly Incorporated"]
    
    E["GPL-3.0 Compatible Licenses"] --> F["GPL-2.0 with 'or later' clause"]
    E --> G["Apache 2.0*"]
    E --> H["LGPL-3.0"]
    E --> I["MIT*"]
    E --> J["BSD*"]
    
    K["*With Special Considerations"]
```

Sources: [LICENSE:553-561]()

## Full License Text

The complete text of the GNU General Public License version 3 is included in the repository's LICENSE file. It is recommended that users and contributors review the full license to understand all terms and conditions.

Sources: [LICENSE:1-675]()

## For Further Information

For more information about the GNU GPL-3.0 license and its application, you can visit the Free Software Foundation's website or contact the PyInstxtractor-NG maintainers directly.

For information about installing and using PyInstxtractor-NG, see [Installation and Usage](#2).

For information about contributing to the project, see [Development Guide](#7).