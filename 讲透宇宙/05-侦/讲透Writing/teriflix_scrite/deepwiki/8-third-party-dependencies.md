<!-- source: DeepWiki mcp.deepwiki.com · repo teriflix/scrite · page 8 Third-Party Dependencies · fetched 2026-11-12 -->

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/openssl/README
- 3rdparty/openssl/license.txt
- 3rdparty/openssl/openssl-1.1.1w-src.zip
- 3rdparty/sonnet/README
- 3rdparty/sonnet/config-hunspell.h
- 3rdparty/sonnet/hunspelldebug.cpp
- 3rdparty/sonnet/hunspelldebug.h
- 3rdparty/sonnet/plugins/windows/windowsclient.cpp
- 3rdparty/sonnet/plugins/windows/windowsclient.h
- 3rdparty/sonnet/sonnet.pri
- 3rdparty/sonnet/sonnet/src/core/loader.cpp
- 3rdparty/sonnet/sonnet/src/plugins/hunspell/hunspellclient.h
- 3rdparty/sonnet/sonnet/src/plugins/hunspell/hunspelldict.cpp
- 3rdparty/sonnet/spellcheckservice.cpp
- 3rdparty/sonnet/spellcheckservice.h
- LICENSE.txt

</details>



This document provides an overview of external libraries and components integrated into Scrite, focusing on their technical integration patterns and licensing compliance. For spell checking implementation details, see [Spell Checking](#5.3).

Scrite integrates multiple third-party libraries to provide core functionality including spell checking, text processing, network communication, file compression, and UI components. These dependencies are carefully selected to maintain GPLv3 license compatibility while minimizing external build requirements.

## Dependency Overview

Scrite's third-party dependencies can be categorized into several functional areas:

| Category | Libraries | Primary Use |
|----------|-----------|-------------|
| Spell Checking | Sonnet (KDE Frameworks) | Multi-language spell checking with platform-specific backends |
| File Processing | QuaZip, SimpleCrypt | Document compression and basic encryption |
| Text Processing | phtranslator | Phonetic text transliteration |
| Mathematical | poly2tri | Polygon triangulation for graphics |
| Network/Security | OpenSSL | Secure network communications |
| UI Components | Quill, curved-arrows | Rich text editing and visual connectors |
| Fonts | Google Fonts collection | Typography support |

**Sources:** [LICENSE.txt:1-59]()

## Spell Checking Framework Integration

The most significant third-party integration is the Sonnet spell checking framework from KDE Frameworks 5.62.0, which provides cross-platform spell checking capabilities through a plugin architecture.

### Sonnet Architecture Integration

```mermaid
graph TB
    subgraph "Scrite Application Layer"
        SCS["SpellCheckService<br/>QML Component"]
        SE["SceneElement<br/>Text Content"]
        TF["TextFragment<br/>Error Representation"]
    end
    
    subgraph "Sonnet Core Framework"
        SL["Sonnet::Loader<br/>Plugin Manager"]
        SP["Sonnet::Speller<br/>Main API"]
        TB["Sonnet::TextBreaks<br/>Word Boundary Detection"]
    end
    
    subgraph "Platform Spell Check Backends"
        WC["WindowsClient<br/>ISpellChecker API"]
        NSC["NSSpellCheckerClient<br/>macOS AppKit"]
        HC["HunspellClient<br/>Linux libhunspell"]
        DC["DummyClient<br/>Fallback"]
    end
    
    SCS --> SP
    SCS --> TF
    SE --> SCS
    SP --> SL
    SP --> TB
    SL --> WC
    SL --> NSC
    SL --> HC
    SL --> DC
    
    WC --> WSP["WindowsSpellerPlugin"]
    NSC --> NSSP["NSSpellCheckerDict"]
    HC --> HD["HunspellDict"]
```

**Sources:** [3rdparty/sonnet/spellcheckservice.cpp:29-36](), [3rdparty/sonnet/sonnet/src/core/loader.cpp:346-392]()

### SpellCheckService Integration

The `SpellCheckService` class serves as the primary interface between Scrite's QML UI and the Sonnet framework:

```mermaid
graph LR
    subgraph "Background Processing"
        TP["SpellCheckServiceThreadPool<br/>Single Thread Pool"]
        CSR["CheckSpellings()<br/>Background Function"]
        ESS["EnglishLanguageSpeller<br/>Platform Wrapper"]
    end
    
    subgraph "Main Thread"
        SCS["SpellCheckService<br/>QML Component"]
        TT["TextTracker<br/>Modification Tracking"]
        FW["QFutureWatcher<br/>Async Result Handler"]
    end
    
    subgraph "Result Processing"
        TF["TextFragment[]<br/>Misspelled Words"]
        JSON["QJsonArray<br/>QML Interface"]
    end
    
    SCS --> TP
    TP --> CSR
    CSR --> ESS
    CSR --> TF
    FW --> SCS
    TF --> JSON
    TT --> SCS
```

**Sources:** [3rdparty/sonnet/spellcheckservice.cpp:181-215](), [3rdparty/sonnet/spellcheckservice.cpp:80-161]()

### Platform-Specific Spell Check Backends

Each platform uses its native spell checking system through dedicated client implementations:

```mermaid
graph TB
    subgraph "Windows Platform"
        WC["WindowsClient"]
        WSP["WindowsSpellerPlugin"]
        ISC["ISpellChecker<br/>Windows API"]
        ISCF["ISpellCheckerFactory<br/>COM Interface"]
    end
    
    subgraph "macOS Platform"  
        NSC["NSSpellCheckerClient"]
        NSD["NSSpellCheckerDict"]
        NSSC["NSSpellChecker<br/>AppKit Framework"]
    end
    
    subgraph "Linux Platform"
        HC["HunspellClient"]
        HD["HunspellDict"]
        HS["Hunspell<br/>libhunspell"]
    end
    
    WC --> WSP
    WSP --> ISC
    WC --> ISCF
    
    NSC --> NSD
    NSD --> NSSC
    
    HC --> HD
    HD --> HS
```

**Sources:** [3rdparty/sonnet/plugins/windows/windowsclient.cpp:121-141](), [3rdparty/sonnet/sonnet/src/plugins/hunspell/hunspelldict.cpp:36-85]()

## Text and Document Processing Libraries

### Transliteration Engine Support

The `phtranslator` library provides phonetic transliteration capabilities integrated into Scrite's `TransliterationEngine`:

- **License:** LGPLv2 (statically linked)
- **Integration:** Used for multi-language script conversion
- **Source:** SourceForge phtranslator project

### File Compression and Encryption

**QuaZip Library:**
- **Purpose:** ZIP archive handling for `.scrite` document format
- **Integration:** Used by `DocumentFileSystem` for internal file storage
- **Version:** Statically linked with Scrite

**SimpleCrypt Library:**
- **Purpose:** Basic data encryption using seed-based encryption
- **License:** BSD 3-Clause (Andre Somers)
- **Use Case:** Non-critical data protection within documents

**Sources:** [LICENSE.txt:25-35]()

## Network and Security Libraries

### OpenSSL Integration

OpenSSL 1.1.1w is bundled with Scrite distributions for secure network communications:

- **Integration:** Used by Qt's network stack for HTTPS/TLS
- **Distribution:** Prebuilt binaries in Linux AppImage and Windows installers
- **License:** Dual license (OpenSSL License + SSLeay License)
- **Compatibility:** Matches Qt 5.15.18 requirements

**Sources:** [3rdparty/openssl/README:1-7](), [3rdparty/openssl/license.txt:1-126]()

## UI and Mathematical Libraries

### Graphics and UI Components

**Curved Arrows (dragonman225):**
- **Purpose:** Visual connector generation between structure elements
- **License:** MIT License
- **Integration:** Modified JavaScript for QML Canvas drawing
- **Use:** Structure view relationship lines and character graphs

**Quill Rich Text Editor:**
- **Purpose:** HTML/JavaScript rich text editing in Notebook
- **License:** BSD 3-Clause
- **Integration:** Embedded in QML WebView components

**poly2tri Triangulation:**
- **Purpose:** Polygon triangulation for complex graphics rendering
- **License:** BSD 3-Clause
- **Integration:** Mathematical operations for visual elements

### Font Resources

Google Fonts collection provides typography support:
- **License:** Open Font License (OFL)
- **Distribution:** Bundled font files with source attribution
- **Usage:** Application typography and document formatting

**Sources:** [LICENSE.txt:37-52]()

## Licensing and Compliance

### License Compatibility Matrix

| Library | License | Link Type | GPLv3 Compatible |
|---------|---------|-----------|------------------|
| Sonnet | LGPL 2.1+ | Static | ✓ |
| QuaZip | LGPL | Static | ✓ |
| SimpleCrypt | BSD 3-Clause | Static | ✓ |
| poly2tri | BSD 3-Clause | Static | ✓ |
| phtranslator | LGPL 2.1 | Static | ✓ |
| OpenSSL | Dual (OpenSSL/SSLeay) | Dynamic | ✓ |
| Google Fonts | OFL | Bundled | ✓ |
| Curved Arrows | MIT | Modified | ✓ |
| Quill | BSD 3-Clause | Embedded | ✓ |

### LGPL Compliance Strategy

For LGPL-licensed components (Sonnet, QuaZip, phtranslator), Scrite maintains compliance by:

1. **Source Code Availability:** Complete Scrite source code under GPLv3
2. **Relinking Capability:** Users can rebuild with different LGPL library versions
3. **License Documentation:** Clear attribution and license texts provided
4. **Modification Rights:** Original LGPL library modifications are documented

**Sources:** [LICENSE.txt:1-66](), [3rdparty/sonnet/README:11-16]()

---

