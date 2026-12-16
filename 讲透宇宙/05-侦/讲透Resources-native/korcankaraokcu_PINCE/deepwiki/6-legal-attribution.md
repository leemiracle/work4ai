<!-- source: DeepWiki mcp.deepwiki.com · repo korcankaraokcu/PINCE · page 6 Legal & Attribution · fetched 2026-11-16 -->

# Legal & Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [COPYING](COPYING)
- [COPYING.CC-BY](COPYING.CC-BY)
- [README.md](README.md)
- [THANKS](THANKS)

</details>



This document covers the licensing information, copyright notices, contributor acknowledgments, and legal requirements for the PINCE project. It provides essential legal information for users, contributors, and distributors of PINCE software.

For information about development workflows and contribution guidelines, see [Development](#5).

## Main License

PINCE is licensed under the **GNU General Public License version 3 (GPL v3)** or any later version [COPYING:1-4](). This is a copyleft free software license that guarantees users the freedom to use, study, modify, and distribute the software [COPYING:18-25]().

### License Terms

The GPL v3 license grants the following freedoms:
- **Freedom to run** the program for any purpose [COPYING:28-29]()
- **Freedom to study** how the program works and change it [COPYING:30-31]()
- **Freedom to redistribute** copies to help others [COPYING:31-31]()
- **Freedom to distribute** copies of modified versions [COPYING:32-33]()

### Key Obligations

Users who distribute PINCE must:
- Provide the complete source code [COPYING:39-41]()
- Include the GPL v3 license text [COPYING:41-43]()
- Preserve all copyright notices [COPYING:46-47]()
- Make any modifications available under GPL v3 [COPYING:33-33]()

## Licensing Structure

The PINCE project consists of a core application and several integrated third-party components with distinct licensing requirements.

### License Entity Mapping

```mermaid
graph TB
    subgraph "PINCE Core Application [GPL v3+]"
        MAIN_CODE["PINCE.py<br/>libpince/ (debugcore.py, scancore.py)<br/>GUI/Widgets/"]
        GDB_EXT["libpince/gdb_python_scripts/ (gdbextensions.py, gdbutils.py)"]
    end
    
    subgraph "Media Assets [CC-BY 3.0]"
        SILK_ICONS["Silk Icons<br/>media/icons/"]
        LOGO["Logo Assets<br/>media/logo/ozgurozbek"]
    end
    
    subgraph "External Submodules/Engines"
        LIBSCAN["libmemscan<br/>Git Submodule"]
        PTRSCAN["PointerSearcher-X<br/>Integrated Engine"]
        KEYSTONE["Keystone Engine<br/>Assembler Backend"]
    end
    
    MAIN_CODE --- COPYING["COPYING file"]
    GDB_EXT --- COPYING
    SILK_ICONS --- CC_BY["COPYING.CC-BY file"]
    LOGO --- CC_BY
    LIBSCAN --- SUBMODULE[".gitmodules"]
```

**Sources:** [COPYING:1-4](), [COPYING.CC-BY:1-11](), [AUTHORS:1-12](), [README.md:20-21](), [.gitmodules:1-5](), [CONTRIBUTING.md:2-21]()

## Copyright Holders

### Primary Contributors

The main copyright holders for PINCE are listed in the project's metadata:

| Contributor | Years | Email | Primary Role |
|-------------|--------|--------|--------------|
| Korcan Karaokçu | 2016-2020 | korcankaraokcu@gmail.com | Lead Developer [AUTHORS:1]() |
| Çağrı Ulaş | 2016-2020 | cagriulas@gmail.com | Core Developer [AUTHORS:2]() |
| Jakob Kreuze | 2016-2020 | jakob@memeware.net | Core Developer [AUTHORS:3]() |

### Additional Contributors

| Contributor | Year | Contact | Contribution |
|-------------|------|---------|-------------|
| Viktor Horsmanheimo | 2020 | github.com/vikke1234 | Code Contributions [AUTHORS:4]() |
| user202729 | 2018 | - | Code Contributions [AUTHORS:5]() |
| Özgür Özbek | 2018 | ozgurozbek1@yandex.com | Logo Design [AUTHORS:6]() |

**Sources:** [AUTHORS:1-6]()

## Contributors and Acknowledgments

### Community Acknowledgments

The following individuals have contributed code, bug reports, or other assistance to the project:

| Name | Contact | Contribution Type |
|------|---------|------------------|
| Sebastian Parschauer | s.parschauer@gmx.de | Development Support [THANKS:1]() |
| Andrea Stacchiotti | github.com/12345ieee | Code Contributions [THANKS:2]() |
| XutaxKamay | github.com/XutaxKamay | Code Contributions [THANKS:3]() |
| Salih Marangoz | salihmarangoz.github@gmail.com | Development Support [THANKS:4]() |
| Hjalte Skjold Hørsdal | hjaltello@gmail.com | Testing & Feedback [THANKS:5]() |
| Juuso Lapinlampi | wub@partyvan.eu | Localization [THANKS:6]() |
| Özcan Esen | ozcanesen@gmail.com | Development Support [THANKS:7]() |

**Sources:** [THANKS:1-8]()

## Third-Party Assets

### Silk Icons

The application uses Silk Icons by Mark James, licensed under Creative Commons Attribution 3.0 Unported License [AUTHORS:10-11]().

- **Copyright:** Mark James 2005, 2006 [AUTHORS:8]()
- **Source:** http://www.famfamfam.com [AUTHORS:8]()
- **Location:** `media/icons/` [AUTHORS:8]()
- **License:** CC-BY 3.0 [AUTHORS:10-11]()

### Attribution Requirements for Silk Icons

When distributing PINCE, the CC-BY 3.0 license requires:
- Provide attribution to Mark James [COPYING.CC-BY:125-130]()
- Include a copy of the license or a URI for it [COPYING.CC-BY:132-135]()
- Keep intact all notices that refer to the license [COPYING.CC-BY:136-138]()

## Legal Attribution Flow

The following diagram maps natural language legal entities to their representation in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        GPL_V3["GPL v3 License"]
        CC_BY_3["CC-BY 3.0 License"]
        AUTHORS_LIST["Project Authors"]
        THANKS_LIST["Community Credits"]
    end

    subgraph "Code Entity Space"
        COPYING_FILE["/COPYING"]
        CC_BY_FILE["/COPYING.CC-BY"]
        AUTHORS_FILE["/AUTHORS"]
        THANKS_FILE["/THANKS"]
        LICENSE_HINT["README.md [Disclaimer]"]
    end

    GPL_V3 -.-> COPYING_FILE
    CC_BY_3 -.-> CC_BY_FILE
    AUTHORS_LIST -.-> AUTHORS_FILE
    THANKS_LIST -.-> THANKS_FILE
    GPL_V3 -.-> LICENSE_HINT
```

**Sources:** [COPYING:1-12](), [COPYING.CC-BY:1-11](), [AUTHORS:1-12](), [THANKS:1-8](), [README.md:10-13]()

## Legal Obligations

### For Users

Users are responsible for their own actions when using PINCE [README.md:12](). PINCE does not take responsibility for damage caused by users [README.md:12]().

### For Distributors

Those who distribute PINCE must:

1. **Include Source Code**
   - Provide the "Corresponding Source" as defined by the GPL [COPYING:139-148]().
   - This includes all scripts to control activities such as installation and execution [COPYING:141-143]().

2. **License Compliance**
   - Include a copy of the GPL v3 license text ([COPYING]()).
   - Include a copy of the CC-BY 3.0 license for assets ([COPYING.CC-BY]()) [AUTHORS:11]().
   - Preserve all copyright notices from [AUTHORS]().

3. **Attribution Requirements**
   - Credit all contributors listed in [AUTHORS]() and [THANKS]().
   - Provide attribution for Silk Icons in `media/icons/` [AUTHORS:8]().

### AI Contribution Policy

Using AI tools for development is permitted under strict conditions:
- Contributors must fully understand all submitted code [CONTRIBUTING.md:40]().
- Contributors claim full responsibility/ownership of AI-generated content [CONTRIBUTING.md:40]().
- **Disclosure is mandatory** regarding the extent of AI intervention [CONTRIBUTING.md:42]().
- AI agents are prohibited from repository interactions (PR discussions, etc.) [CONTRIBUTING.md:44]().

## License File Locations

| License | File Path | Applies To |
|---------|-----------|------------|
| GPL v3 | [COPYING]() | Core PINCE application and logic |
| CC-BY 3.0 | [COPYING.CC-BY]() | Silk Icons and logo assets |

## Warranty Disclaimer

PINCE is provided "as is" without warranty of any kind. The GPL v3 license includes explicit warranty disclaimers:

- **Section 15:** No warranty for the program to the extent permitted by law [COPYING:594-603]().
- **Section 16:** No liability for damages unless required by law or agreed to in writing [COPYING:605-615]().

**Sources:** [COPYING:594-615](), [README.md:12]()

---

