<!-- source: DeepWiki mcp.deepwiki.com · repo Zezombye/overpy · page 7 Localization System · fetched 2026-11-16 -->

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [src/data/localizedStrings.ts](src/data/localizedStrings.ts)
- [src/data/other.ts](src/data/other.ts)
- [strings/strings.json](strings/strings.json)

</details>



The OverPy Localization System provides multi-language support throughout the OverPy framework, enabling Workshop code to be compiled and decompiled in various languages supported by Overwatch. This system ensures that strings, constants, and in-game text are correctly translated between languages, maintaining consistency with Overwatch's official localization.

## Overview

The localization system translates text between different language representations, allowing users to work with OverPy in their preferred language while maintaining compatibility with Overwatch's internal string system. It supports all languages officially available in Overwatch.

```mermaid
flowchart TB
    subgraph "Localization Data Flow"
        OW["Overwatch Game Files"] -->|Extraction| DT["DataTool"]
        DT -->|Extract strings| SJ["strings.json"]
        SJ -->|Processed by| GS["generate-the-other-languages-doc.js"]
        
        GS -->|Updates| TSF["TypeScript Definition Files"]
        
        TSF --> COMP["OverPy Compiler"]
        TSF --> DECOMP["Workshop Decompiler"]
        
        UI["Web UI / VS Code Extension"] -->|Language Selection| COMP
        UI -->|Language Selection| DECOMP
        
        COMP -->|Localized Workshop Code| WS["Workshop String Format"]
        WS -->|Localized Input| DECOMP
        DECOMP -->|Localized OverPy Code| OPC["OverPy Code"]
    end
```

Sources: [generate-the-other-languages-doc.js:1-201](), [demo.html:72-88]()

## String Extraction Process

The localization system relies on extracting strings directly from Overwatch game files using DataTool, ensuring perfect alignment with the game's official translations.

```mermaid
flowchart LR
    OW["Overwatch Game Files"] -->|DataTool Extraction| STR["strings.json"]
    STR -->|Processing| GEN["generate-the-other-languages-doc.js"]
    
    subgraph "TypeScript Files Updated"
        GEN --> AC["actions.ts"]
        GEN --> VA["values.ts"]
        GEN --> CO["constants.ts"]
        GEN --> HE["heroes.ts"]
        GEN --> MA["maps.ts"]
        GEN --> GM["gamemodes.ts"]
        GEN --> CGS["customGameSettings.ts"]
        GEN --> UI["ui.ts"]
        GEN --> AN["argnames.ts"]
        GEN --> LS["localizedStrings.ts"]
        GEN --> OT["other.ts"]
    end
```

Sources: [generate-the-other-languages-doc.js:29-40](), [generate-the-other-languages-doc.js:175-191]()

## String Structure and GUID System

The localization system uses GUIDs (Globally Unique Identifiers) to map between string values across different languages. This ensures consistent localization regardless of the language selected.

```mermaid
classDiagram
    class LocalizableString {
        guid: string
        "en-US": string
        "de-DE": string
        "es-ES": string
        "es-MX": string
        "fr-FR": string
        "it-IT": string
        "ja-JP": string
        "ko-KR": string
        "pl-PL": string
        "pt-BR": string
        "ru-RU": string
        "th-TH": string
        "tr-TR": string
        "zh-CN": string
        "zh-TW": string
    }

    class StringsJson {
        [GUID]: {
            [Language Code]: string
        }
    }

    StringsJson --> LocalizableString : transforms to
```

Sources: [strings/strings.json:1-35](), [src/data/localizedStrings.ts:18-63]()

## Supported Languages

The localization system supports all languages officially available in Overwatch:

| Language Code | Language |
|--------------|----------|
| en-US | English (United States) |
| de-DE | German |
| es-ES | Spanish (Spain) |
| es-MX | Spanish (Mexico) |
| fr-FR | French |
| it-IT | Italian |
| ja-JP | Japanese |
| ko-KR | Korean |
| pl-PL | Polish |
| pt-BR | Portuguese (Brazil) |
| ru-RU | Russian |
| th-TH | Thai |
| tr-TR | Turkish |
| zh-CN | Chinese (Simplified) |
| zh-TW | Chinese (Traditional) |

Sources: [demo.html:72-88](), [strings/strings.json:2-17]()

## User Interface Integration

The localization system is integrated into the user interface, allowing users to select their preferred language when compiling or decompiling code.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web UI/VS Code"
    participant Compiler as "OverPy Compiler"
    participant Workshop as "Workshop Code"
    
    User->>UI: Select language
    User->>UI: Input OverPy code
    UI->>Compiler: Compile(code, language)
    Compiler->>Compiler: Lookup localized strings
    Compiler->>Workshop: Generate localized Workshop code
    Workshop->>UI: Return Workshop code
    UI->>User: Display localized Workshop code
```

Sources: [demo.html:72-88](), [demo.html:350-390]()

## String Preprocessing

The localization system preprocesses strings to ensure they are in the correct format for use in OverPy and Workshop code.

```mermaid
flowchart TD
    RJ["Raw JSON Data"] -->|Parse| GP["Extract GUID mapping"]
    GP -->|Build maps| MAP["GUID => Locale mapping
    enUS => GUID mapping"]
    
    TS["TypeScript Files"] -->|Scan| FJ["Find JSON Objects"]
    FJ -->|Process| RE["Replace with localized data"]
    
    MAP --> RE
    RE -->|Write back| UTS["Updated TypeScript Files"]
    
    subgraph "String Processing"
        PRE["Preprocess Strings"]
        PRE -->|Replace %%| PC1["% characters"]
        PRE -->|Remove parentheses| PC2["Clean formatting"]
        PRE -->|Format conversion| PC3["DataTool format to OverPy format"]
    end
```

Sources: [generate-the-other-languages-doc.js:99-119](), [generate-the-other-languages-doc.js:153-157](), [generate-the-other-languages-doc.js:193-201]()

## Implementation in Code

The localization system is implemented through several TypeScript files that store localized strings:

1. `localizedStrings.ts`: Contains general UI strings
2. `actions.ts`: Workshop action names and descriptions
3. `values.ts`: Value names and descriptions
4. `constants.ts`: Game constants
5. `customGameSettings.ts`: Custom game setting names
6. `other.ts`: Miscellaneous strings

Each file contains objects with localized text in the following format:

```javascript
{
    "stringKey": {
        "guid": "UNIQUE_GUID",
        "en-US": "English text",
        "de-DE": "German text",
        // Other languages...
    }
}
```

Sources: [src/data/localizedStrings.ts:26-108](), [src/data/other.ts:22-168]()

## Using the Localization System

The OverPy compiler and decompiler use the localization system automatically based on the selected language. In the web UI, users can select their preferred language using the dropdown menu.

```mermaid
flowchart TB
    subgraph "Localization in Compilation Process"
        OPC["OverPy Code"] --> COMP["Compiler"]
        LANG["Language Selection"] --> COMP
        COMP --> LSL["Lookup Localized Strings"]
        LSL --> GWC["Generate Workshop Code"]
        GWC --> LOC["Localized Workshop Code"]
    end
    
    subgraph "Localization in Decompilation Process"
        WC["Workshop Code"] --> DECOMP["Decompiler"]
        LANG2["Language Selection"] --> DECOMP
        DECOMP --> PST["Parse String Tokens"]
        PST --> RLSL["Reverse Lookup Localized Strings"]
        RLSL --> GOP["Generate OverPy Code"]
        GOP --> LOPC["Localized OverPy Code"]
    end
```

Sources: [demo.html:350-365](), [demo.html:366-390]()

## Generating or Updating Localization Data

The localization system includes tools to extract and update string data from Overwatch:

1. Extract strings from Overwatch using DataTool
2. Process the strings with `generate-the-other-languages-doc.js`
3. Update the TypeScript files with new localization data

```mermaid
flowchart LR
    subgraph "Localization Update Process"
        DT["Run DataTool"] -->|Extract strings| SJ["strings.json"]
        SJ -->|Process with| GS["generate-the-other-languages-doc.js"]
        GS -->|Update| TSF["TypeScript Files"]
        
        ENV["Environment Variables"]
        ENV -->|DATATOOL_PATH| DT
        ENV -->|OVERWATCH_PATH| DT
    end
```

Sources: [generate-the-other-languages-doc.js:5-11](), [generate-the-other-languages-doc.js:29-40](), [generate-the-other-languages-doc.js:174-191]()

## Technical Implementation

The localization system relies on several key functions to process and manage localized strings:

### String Lookup and Mapping

The system creates mappings between GUIDs and localized strings to enable lookup in either direction:

- GUID to locales mapping: Retrieve all localized versions of a string by GUID
- English to GUID mapping: Find the GUID for a known English string
- Fuzzy English to GUID mapping: Find the GUID even with minor formatting differences

Sources: [generate-the-other-languages-doc.js:42-66]()

### String Transformation

The system transforms strings in several ways:

1. Removing unnecessary characters (parentheses, commas, etc.)
2. Converting DataTool locale format (e.g., "enUS") to OverPy format (e.g., "en-US")
3. Handling special character sequences like "%%" which need to be converted to "%"

Sources: [generate-the-other-languages-doc.js:153-156](), [generate-the-other-languages-doc.js:193-201]()

## Conclusion

The OverPy Localization System provides a comprehensive solution for handling multiple languages in the OverPy framework. By extracting strings directly from Overwatch game files, it ensures accurate translations and maintains compatibility with the game's internationalization system.

The system allows users to work with OverPy in their preferred language while maintaining the ability to generate Workshop code that will work correctly with the corresponding language settings in Overwatch.

---

