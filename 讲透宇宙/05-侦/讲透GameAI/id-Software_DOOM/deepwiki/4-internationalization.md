<!-- source: DeepWiki mcp.deepwiki.com · repo id-Software/DOOM · page 4 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ipx/IPX_FRCH.H
- sersrc/SER_FRCH.H

</details>



## Purpose and Scope

This document describes DOOM's internationalization (i18n) architecture, focusing specifically on localization components for networking systems. The internationalization system in DOOM is primarily implemented through header files containing localized string definitions that are used throughout the networking code. This document covers the French language support implementation for both Serial/Modem and IPX networking components.

For information about the networking systems themselves, see [Networking Architecture](#2) and its related sub-pages.

## Localization Architecture Overview

DOOM's internationalization approach for networking components follows a simple yet effective pattern: dedicated header files contain string definitions for user-facing messages. The implementation uses preprocessor `#define` directives to create constants that can be included in the appropriate networking module.

```mermaid
graph TD
    subgraph "Code Structure"
        direction TB
        MC["Main Code Files"] --> SIM["String Inclusion Mechanism"]
        SIM --> |"#include"| LFS["Localization Files"]
        
        subgraph "Localization Files"
            direction TB
            SERFRCH["SER_FRCH.H (Serial French)"]
            IPXFRCH["IPX_FRCH.H (IPX French)"]
        end
    end
```

Sources: [sersrc/SER_FRCH.H](), [ipx/IPX_FRCH.H]()

## French Language Support

DOOM's networking components include French language support through dedicated header files that contain translated strings for user-facing messages. These translations are organized by networking system (Serial/Modem and IPX).

### String Definition Mechanism

All localized strings are defined using the C preprocessor `#define` directive, which creates constants that can be referenced elsewhere in the code. This approach allows for easy replacement of string literals with localized versions without modifying the main code structure.

```mermaid
graph TD
    subgraph "String Localization Process"
        direction TB
        CODE["Networking Code"] -->|"References"| STRDEF["String Defines (STR_*)"]
        STRDEF -->|"Resolved by"| PREPROC["C Preprocessor"]
        PREPROC -->|"Compiles with"| FINAL["Final Executable"]
    end
```

Sources: [sersrc/SER_FRCH.H](), [ipx/IPX_FRCH.H]()

### Serial/Modem French Localization

The Serial/Modem networking component includes a comprehensive set of French translations for connection status messages, error notifications, and modem configuration information. These translations are stored in the `SER_FRCH.H` header file.

Key message categories include:
- Connection establishment status
- Modem command and response handling
- Hardware detection messages
- Error notifications

Example string definitions from the Serial French localization:

| Define Identifier | French String | Purpose |
|-------------------|---------------|---------|
| STR_DROPDTR | "Abandon de DTR" | DTR drop notification |
| STR_DIALING | "Composition du numéro..." | Dialing status |
| STR_WAITRING | "Attente d'appel..." | Waiting for call status |
| STR_DOOMSERIAL | "GESTIONNAIRE DE LIAISON SERIE DOOM II v1.4" | Serial driver title |

Sources: [sersrc/SER_FRCH.H:1-26]()

### IPX French Localization

The IPX networking component similarly includes French translations for network discovery, connection status, and error messages. These translations are stored in the `IPX_FRCH.H` header file.

Key message categories include:
- Network node discovery
- Player count and validation
- Connection establishment
- Error notifications

Example string definitions from the IPX French localization:

| Define Identifier | French String | Purpose |
|-------------------|---------------|---------|
| STR_NETABORT | "Synchronisation du jeu sur réseau annulée." | Network abort message |
| STR_FOUND | "Noeud détecté!" | Node discovery notification |
| STR_LOOKING | "Recherche d'un noeud" | Node search status |
| STR_DOOMNETDRV | "GESTIONNAIRE DE RESEAU DOOM II" | Network driver title |

Sources: [ipx/IPX_FRCH.H:1-22]()

## Integration with Networking Components

The localization system integrates with the main networking code through conditional inclusion based on the build target's language setting. When building for French localization, the compiler includes the appropriate French header files.

```mermaid
flowchart TD
    subgraph "Internationalization Integration"
        direction TB
        BUILD["Build Process"] -->|"Language Selection"| LANG
        
        LANG{"Target Language?"}
        LANG -->|"English"| ENHEAD["English Headers"]
        LANG -->|"French"| FRHEAD["French Headers"]
        
        ENHEAD -->|"#include"| ENSTR["English String Definitions"]
        FRHEAD -->|"#include"| FRSTR["French String Definitions"]
        
        ENSTR --> COMP["Compilation"]
        FRSTR --> COMP
        
        COMP --> EXE["Final Executable"]
    end
```

Sources: [sersrc/SER_FRCH.H](), [ipx/IPX_FRCH.H]()

## String Definition Pattern

Both Serial and IPX localization files follow a consistent naming convention. String constants are prefixed with `STR_` followed by an uppercase identifier that describes the string's purpose. This consistent pattern facilitates maintenance and updates to the localization files.

```mermaid
graph LR
    subgraph "String Definition Pattern"
        direction TB
        PREFIX["STR_ Prefix"] -->|"Combined with"| ID["Uppercase Identifier"]
        ID -->|"Maps to"| STRING["Localized String"]
    end
```

Examples:
- `STR_NETABORT`: Network abort message
- `STR_DIALING`: Dialing status
- `STR_DOOMSERIAL`: Serial driver title

Sources: [sersrc/SER_FRCH.H](), [ipx/IPX_FRCH.H]()

## Common Strings Between Systems

Several string definitions are common across both networking implementations, indicating shared functionality between the Serial and IPX systems:

| Define Identifier | Present in | Purpose |
|-------------------|------------|---------|
| STR_NETABORT | Both | Network abort message |
| STR_NORESP | Both | Response file missing error |
| STR_RETURNED | Both | Return from DOOM notification |
| STR_NONULL/STR_WARNING | Both | Vector warning message |

This overlap demonstrates the architectural similarity between the two networking systems despite their different underlying protocols.

Sources: [sersrc/SER_FRCH.H:4,14,20,16-18](), [ipx/IPX_FRCH.H:1,8,17,12-14]()

## Technical Implementation

The implementation of internationalization in DOOM's networking components demonstrates a straightforward but effective approach to localization:

1. The use of preprocessor definitions for string constants creates a clean separation between code logic and text content
2. Consistent naming conventions make the system maintainable
3. Separate header files for each language and networking system keep the codebase organized
4. The structure allows for easy addition of support for other languages by creating new header files

The implementation is a good example of pragmatic software engineering - achieving internationalization without complex infrastructure, suitable for the early 1990s MS-DOS gaming environment.

Sources: [sersrc/SER_FRCH.H](), [ipx/IPX_FRCH.H]()