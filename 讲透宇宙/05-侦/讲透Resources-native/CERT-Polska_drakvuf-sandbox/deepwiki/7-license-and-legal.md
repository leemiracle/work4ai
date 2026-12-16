<!-- source: DeepWiki mcp.deepwiki.com · repo CERT-Polska/drakvuf-sandbox · page 7 License and Legal · fetched 2026-11-16 -->

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [LICENSE](LICENSE)

</details>



This page provides comprehensive information about the licensing terms and legal considerations for DRAKVUF Sandbox. It covers the primary license, special exceptions, copyright ownership, and how the license affects usage, distribution, and modification of the software.

## License Overview

DRAKVUF Sandbox is licensed under the GNU General Public License version 2 (GPLv2) with special exceptions and clarifications. The project incorporates DRAKVUF, which is a separate project with its own license.

```mermaid
flowchart TD
    subgraph "DRAKVUF Sandbox Project"
        DS["DRAKVUF Sandbox"] --> |"GPLv2 with\nspecial exceptions"| SD["Source Distribution"]
        DS --> |"Special licensing\npossible"| PU["Proprietary Usage"]
    end
    
    subgraph "Incorporated Projects"
        DV["DRAKVUF"]
        OS["OpenSSL"]
    end
    
    DS --> |"Incorporates"| DV
    DS --> |"Special exception\nfor linking"| OS
    
    subgraph "Copyright Holders"
        CP["CERT Polska - NASK PIB\n(2019-2023)"]
        TL["Tamas K Lengyel\n(DRAKVUF)"]
    end
    
    DS --> |"Copyright"| CP
    DV --> |"Copyright"| TL
```

Sources: [LICENSE:1-119]()

## Copyright Information

DRAKVUF Sandbox is copyrighted by CERT Polska - NASK PIB (2019-2023). The incorporated DRAKVUF project is copyrighted by Tamas K Lengyel (2014-2023).

The license specifically refers to CERT Polska - NASK PIB and Tamas K Lengyel as "the authors" throughout the license text.

Sources: [LICENSE:3-11]()

## License Terms and Special Exceptions

### Primary License

DRAKVUF Sandbox is licensed under the GNU General Public License version 2 (GPLv2). This license guarantees users the rights to:

- Use the software for any purpose
- Study and modify the source code
- Redistribute the software
- Distribute modified versions

### Special Exceptions

The standard GPLv2 is modified with several important clarifications and exceptions:

1. **Broad interpretation of "derivative works"**: The license applies a broad interpretation of what constitutes a derivative work, including:
   - Software that integrates source code from DRAKVUF Sandbox
   - Software that reads or includes copyrighted data files
   - Software specifically designed to execute DRAKVUF Sandbox and parse its results
   - Including DRAKVUF Sandbox in proprietary executable installers
   - Software that links to a library that does any of the above
   - Software that executes a helper program, module, or script to do any of the above

2. **OpenSSL exception**: The license explicitly grants permission to link the code with any version of the OpenSSL library that is distributed under a license identical to that listed in the included docs/licenses/OpenSSL.txt file.

3. **Incompatibility with plain GPL software**: The license terms make DRAKVUF Sandbox incompatible with plain GPL software due to its special exceptions.

```mermaid
flowchart LR
    subgraph "License Interpretation"
        GPLv2["Base GPLv2\nLicense"]
        DSSpl["DRAKVUF Sandbox\nSpecial Exceptions"]
    end
    
    subgraph "What Constitutes Derivative Work"
        IntSrc["Integrates Source Code"]
        ReadData["Reads Data Files"]
        ExecParse["Executes & Parses Results"]
        PropInst["Proprietary Installer"]
        Links["Links to Libraries"]
        Helper["Executes Helper Programs"]
    end
    
    GPLv2 --> DSSpl
    DSSpl --> IntSrc
    DSSpl --> ReadData
    DSSpl --> ExecParse
    DSSpl --> PropInst
    DSSpl --> Links
    DSSpl --> Helper
    
    subgraph "Special Permissions"
        OpenSSL["OpenSSL Linking\nPermission"]
        AltLic["Alternative Licensing\nOptions"]
    end
    
    DSSpl --> OpenSSL
    DSSpl --> AltLic
```

Sources: [LICENSE:13-84](), [LICENSE:61-65]()

## Alternative Licensing

The license explicitly states that alternative licenses can be acquired for embedding DRAKVUF Sandbox technology into proprietary software, after obtaining consent from both authors (CERT Polska and Tamas K Lengyel).

For licensing inquiries, contacts are provided:
- DRAKVUF Sandbox team: drakvuf@cert.pl
- Tamas K Lengyel: tamas.k.lengyel@gmail.com

Sources: [LICENSE:17-20](), [LICENSE:80-90]()

## License Compliance Requirements

### Distribution Requirements

When distributing DRAKVUF Sandbox or derivative works, you must:

1. Include the original license terms
2. Provide the complete source code for the entire work
3. Maintain all copyright notices and attributions
4. Apply the same license terms to the entire derivative work
5. Include all special exceptions and clarifications

### Modification Requirements

When modifying DRAKVUF Sandbox:

1. Modified files must include prominent notices stating they were changed
2. The entire work must remain under the same license terms
3. Any interactive program must display appropriate copyright notices

Sources: [LICENSE:67-78](), [LICENSE:210-243]()

## Warranty Disclaimer and Liability Limitation

Like most open-source software, DRAKVUF Sandbox comes with:

1. **No warranty**: The software is provided "as is" without warranty of any kind
2. **No liability**: The copyright holders are not liable for damages arising from the use of the software

| Disclaimer Type | Description |
|-----------------|-------------|
| Warranty | No warranty of any kind, either expressed or implied |
| Fitness | No guarantees of merchantability or fitness for a particular purpose |
| Performance | All risk regarding quality and performance is with the user |
| Liability | No liability for damages, including general, special, incidental, or consequential damages |

Sources: [LICENSE:112-118](), [LICENSE:383-402]()

## Relationship with DRAKVUF License

DRAKVUF Sandbox incorporates DRAKVUF, which is a separate project with its own license. The license for DRAKVUF can be found at: https://github.com/tklengyel/drakvuf/blob/master/COPYING

```mermaid
flowchart TD
    subgraph "Project Structure"
        DrakSand["DRAKVUF Sandbox"]
        DrakCore["drakcore\n(Web UI & API)"]
        DrakRun["drakrun\n(Analysis Manager)"]
        DRAKVUF["DRAKVUF Engine"]
    end
    
    DrakSand --> DrakCore
    DrakSand --> DrakRun
    DrakRun --> DRAKVUF
    
    subgraph "License Application"
        DS_License["DRAKVUF Sandbox License\n(GPLv2 with exceptions)"]
        DV_License["DRAKVUF License"]
    end
    
    DrakSand --> DS_License
    DrakCore --> DS_License
    DrakRun --> DS_License
    DRAKVUF --> DV_License
```

Sources: [LICENSE:5-8]()

## Contributing to DRAKVUF Sandbox

When submitting changes to DRAKVUF Sandbox, contributors grant unlimited, non-exclusive right to reuse, modify, and relicense the code, unless specified otherwise. This is important for ensuring the project can continue to evolve and be integrated with other software.

To specify special license conditions for contributions, contributors must explicitly state those conditions when submitting their changes.

Sources: [LICENSE:102-110]()

## Documentation for License

The full license text can be found in the [LICENSE]() file in the root of the repository. Additionally, a reference to this license file is included in the [COPYING]() file.

Sources: [LICENSE:1-467](), [COPYING:1-6]()