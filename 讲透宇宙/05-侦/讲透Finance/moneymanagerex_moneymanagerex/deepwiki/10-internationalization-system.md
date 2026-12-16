<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 10 Internationalization System · fetched 2026-11-12 -->

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [po/ar_SA.po](po/ar_SA.po)
- [po/be_BY.po](po/be_BY.po)
- [po/bg_BG.po](po/bg_BG.po)
- [po/ca_ES.po](po/ca_ES.po)
- [po/cs_CZ.po](po/cs_CZ.po)
- [po/de_DE.po](po/de_DE.po)
- [po/el_GR.po](po/el_GR.po)
- [po/es_ES.po](po/es_ES.po)
- [po/fr_FR.po](po/fr_FR.po)
- [po/he_IL.po](po/he_IL.po)
- [po/hr_HR.po](po/hr_HR.po)
- [po/hu_HU.po](po/hu_HU.po)
- [po/it_IT.po](po/it_IT.po)
- [po/ja_JP.po](po/ja_JP.po)
- [po/nl_NL.po](po/nl_NL.po)
- [po/pl_PL.po](po/pl_PL.po)
- [po/pt_BR.po](po/pt_BR.po)
- [po/pt_PT.po](po/pt_PT.po)
- [po/ru_RU.po](po/ru_RU.po)
- [po/sv_SE.po](po/sv_SE.po)
- [po/tr_TR.po](po/tr_TR.po)
- [po/zh_CN.po](po/zh_CN.po)
- [src/dbwrapper.cpp](src/dbwrapper.cpp)
- [src/dbwrapper.h](src/dbwrapper.h)
- [src/mmex.cpp](src/mmex.cpp)
- [src/mmex.h](src/mmex.h)

</details>



## Purpose and Scope

This document describes the internationalization (i18n) system in MoneyManagerEx, which enables the application to support 22 languages through a Gettext-based translation infrastructure. This page covers the translation file architecture, the workflow for creating and managing translations, runtime language selection, and integration with the build system.

For information about UI rendering and display components, see [User Interface Components](#11). For application startup and initialization, see [Application Lifecycle and Startup](#2).

---

## Architecture Overview

MoneyManagerEx uses the GNU Gettext system for internationalization, with Crowdin as the translation management platform. The system follows a standard POT → PO → MO workflow where translatable strings are extracted from source code, translated through Crowdin, and compiled into binary message catalogs for runtime use.

**Internationalization Architecture**

```mermaid
graph TB
    subgraph "Source Code"
        CPP["C++ Source Files<br/>src/**/*.cpp"]
        HEADERS["Header Files<br/>src/**/*.h"]
    end
    
    subgraph "Translation Template"
        POT["mmex.pot<br/>Master Translation Template<br/>~11,000 strings"]
    end
    
    subgraph "Translation Management"
        CROWDIN["Crowdin Platform<br/>Project ID: 342055"]
        TRANSLATORS["Human Translators<br/>22 Language Teams"]
    end
    
    subgraph "Language Files (PO)"
        PO_BE["be_BY.po - Belarusian"]
        PO_FR["fr_FR.po - French"]
        PO_ES["es_ES.po - Spanish"]
        PO_DE["de_DE.po - German"]
        PO_RU["ru_RU.po - Russian"]
        PO_IT["it_IT.po - Italian"]
        PO_ZH["zh_CN.po - Chinese Simplified"]
        PO_OTHER["... 15 more languages"]
    end
    
    subgraph "Compilation (Build Time)"
        MSGFMT["msgfmt<br/>PO → MO Compiler"]
        MO["Binary Message Catalogs<br/>*.mo files"]
    end
    
    subgraph "Runtime (wxWidgets)"
        WXTRANS["wxTranslations"]
        WXLOCALE["wxLocale"]
        CATALOG["Loaded Message Catalog"]
    end
    
    subgraph "Application"
        DIALOGS["Dialogs & Windows"]
        MENUS["Menus & Toolbars"]
        MESSAGES["Error Messages"]
    end
    
    CPP --> POT
    HEADERS --> POT
    
    POT --> CROWDIN
    CROWDIN --> TRANSLATORS
    TRANSLATORS --> CROWDIN
    
    CROWDIN --> PO_BE
    CROWDIN --> PO_FR
    CROWDIN --> PO_ES
    CROWDIN --> PO_DE
    CROWDIN --> PO_RU
    CROWDIN --> PO_IT
    CROWDIN --> PO_ZH
    CROWDIN --> PO_OTHER
    
    PO_BE --> MSGFMT
    PO_FR --> MSGFMT
    PO_ES --> MSGFMT
    PO_DE --> MSGFMT
    PO_RU --> MSGFMT
    PO_IT --> MSGFMT
    PO_ZH --> MSGFMT
    PO_OTHER --> MSGFMT
    
    MSGFMT --> MO
    
    MO --> WXTRANS
    WXTRANS --> WXLOCALE
    WXLOCALE --> CATALOG
    
    CATALOG --> DIALOGS
    CATALOG --> MENUS
    CATALOG --> MESSAGES
```

**Sources:** [po/be_BY.po:1-18](), [po/fr_FR.po:1-18](), [po/mmex.pot]() (referenced but not shown)

---

## Gettext System Foundation

MoneyManagerEx uses the **GNU Gettext** system, which is the de facto standard for open-source internationalization. The system operates on three file types:

| File Type | Extension | Purpose | Format |
|-----------|-----------|---------|--------|
| **Template** | `.pot` | Master list of translatable strings extracted from source code | Text (Gettext) |
| **Translation** | `.po` | Human-readable translations for a specific language | Text (Gettext) |
| **Compiled Catalog** | `.mo` | Binary message catalog for runtime use | Binary |

### Key Gettext Concepts

**Message Identification**: Each translatable string is identified by a `msgid` (typically the English source string) and mapped to a `msgstr` (the translated string):

```
msgid "Account Name:"
msgstr "Nom du compte :"
```

**Context Markers**: Each message includes source location information for translator context:

```
#: accountdialog.cpp:124
msgid "Account Name:"
msgstr "Nome da Conta:"
```

**Plural Forms**: Languages with complex plural rules are supported through `msgid_plural`:

```
msgid "Delete Asset"
msgid_plural "Delete Assets"
msgstr[0] "Supprimer l'actif"
msgstr[1] "Supprimer les actifs"
```

**Sources:** [po/be_BY.po:70-72](), [po/fr_FR.po:65-76](), [po/pt_BR.po:65-76]()

---

## Translation File Structure

### PO File Headers

Each PO file begins with metadata headers that define translation properties:

```
"Project-Id-Version: moneymanagerex\n"
"Report-Msgid-Bugs-To: developer@moneymanagerex.org\n"
"POT-Creation-Date: 2025-12-02 11:07+0000\n"
"PO-Revision-Date: 2025-12-05 01:02\n"
"MIME-Version: 1.0\n"
"Content-Type: text/plain; charset=UTF-8\n"
"Content-Transfer-Encoding: 8bit\n"
"Plural-Forms: nplurals=2; plural=(n != 1);\n"
"X-Crowdin-Project: moneymanagerex\n"
"X-Crowdin-Project-ID: 342055\n"
"X-Crowdin-Language: fr\n"
"X-Crowdin-File: /master/po/mmex.pot\n"
"X-Crowdin-File-ID: 470\n"
```

### Critical Header Fields

| Field | Purpose | Example |
|-------|---------|---------|
| `POT-Creation-Date` | Timestamp when template was generated | `2025-12-02 11:07+0000` |
| `PO-Revision-Date` | Last translation update | `2025-12-05 01:02` |
| `Language` | ISO 639-1 language code + country | `fr_FR`, `zh_CN`, `pt_BR` |
| `Plural-Forms` | Plural rule formula | `nplurals=4; plural=(...)` |
| `X-Crowdin-Project-ID` | Crowdin project identifier | `342055` |
| `X-Crowdin-File-ID` | Source template file ID | `470` |

### Plural Forms Rules

Different languages have different plural rules. Examples:

| Language | nplurals | Rule |
|----------|----------|------|
| **English** | 2 | `plural=(n != 1)` |
| **French** | 2 | `plural=(n > 1)` |
| **Russian** | 4 | `plural=((n%10==1 && n%100!=11) ? 0 : ...)` |
| **Chinese** | 1 | `plural=0` (no plurals) |
| **Polish** | 4 | `plural=(n==1 ? 0 : (n%10>=2 && n%10<=4) && ...)` |
| **Belarusian** | 4 | `plural=(n%10==1 && n%100!=11 ? 0 : ...)` |

**Sources:** [po/fr_FR.po:10-14](), [po/ru_RU.po:10-13](), [po/zh_CN.po:10-13](), [po/pl_PL.po:10-13](), [po/be_BY.po:10-13]()

---

## Supported Languages

MoneyManagerEx supports **22 languages** with varying degrees of translation completeness. All translations are managed through the Crowdin platform.

### Complete Language Support Matrix

| Code | Language | Region | nplurals | Status |
|------|----------|--------|----------|--------|
| `ar_SA` | Arabic | Saudi Arabia | 6 | Active |
| `be_BY` | Belarusian | Belarus | 4 | Active |
| `bg_BG` | Bulgarian | Bulgaria | 2 | Active |
| `ca_ES` | Catalan | Spain | 2 | Active |
| `cs_CZ` | Czech | Czech Republic | 4 | Active |
| `de_DE` | German | Germany | 2 | Active |
| `el_GR` | Greek | Greece | 2 | Active |
| `es_ES` | Spanish | Spain | 2 | Active |
| `fr_FR` | French | France | 2 | Active |
| `he_IL` | Hebrew | Israel | 4 | Active |
| `hr_HR` | Croatian | Croatia | 3 | Active |
| `hu_HU` | Hungarian | Hungary | 2 | Active |
| `it_IT` | Italian | Italy | 2 | Active |
| `ja_JP` | Japanese | Japan | 1 | Active |
| `nl_NL` | Dutch | Netherlands | 2 | Active |
| `pl_PL` | Polish | Poland | 4 | Active |
| `pt_BR` | Portuguese | Brazil | 2 | Active |
| `pt_PT` | Portuguese | Portugal | 2 | Active |
| `ru_RU` | Russian | Russia | 4 | Active |
| `sv_SE` | Swedish | Sweden | 2 | Active |
| `tr_TR` | Turkish | Turkey | 2 | Active |
| `zh_CN` | Chinese | China (Simplified) | 1 | Active |

### Language-Specific Characteristics

**Right-to-Left (RTL) Languages**:
- Arabic (`ar_SA`) and Hebrew (`he_IL`) require RTL text direction handling
- These languages have 6 and 4 plural forms respectively

**Complex Plural Systems**:
- Slavic languages (Russian, Polish, Belarusian, Czech, Croatian) have 3-4 plural forms
- Hebrew has 4 plural forms
- Arabic has 6 plural forms (singular, dual, plural for each gender)

**Simplified Languages**:
- Chinese and Japanese have no plural forms (`nplurals=1`)
- Vietnamese would similarly have no plurals if supported

**Sources:** [po/ar_SA.po:1-18](), [po/be_BY.po:1-18](), [po/bg_BG.po:1-18](), [po/ca_ES.po:1-18](), [po/cs_CZ.po:1-18](), [po/de_DE.po:1-18](), [po/el_GR.po:1-18](), [po/es_ES.po:1-18](), [po/fr_FR.po:1-18](), [po/he_IL.po:1-18](), [po/hr_HR.po:1-18](), [po/hu_HU.po:1-18](), [po/it_IT.po:1-18](), [po/ja_JP.po:1-18](), [po/nl_NL.po:1-18](), [po/pl_PL.po:1-18](), [po/pt_BR.po:1-18](), [po/pt_PT.po:1-18](), [po/ru_RU.po:1-18](), [po/sv_SE.po:1-18](), [po/tr_TR.po:1-18](), [po/zh_CN.po:1-18]()

---

## Translation Workflow

The translation workflow integrates source code extraction, Crowdin management, and build-time compilation.

**Translation Lifecycle**

```mermaid
graph TB
    subgraph "Development Phase"
        DEV["Developer writes code<br/>with _() macros"]
        EXTRACT["Extract strings<br/>xgettext or similar"]
        UPDATE_POT["Update mmex.pot<br/>Add new strings"]
    end
    
    subgraph "Crowdin Synchronization"
        PUSH["Push mmex.pot to Crowdin"]
        CROWDIN_UPDATE["Crowdin detects<br/>new/changed strings"]
        NOTIFY["Notify translators"]
    end
    
    subgraph "Translation Phase"
        TRANSLATE["Translators work<br/>in Crowdin UI"]
        REVIEW["Translation review<br/>by language teams"]
        APPROVE["Approve translations"]
    end
    
    subgraph "Integration Phase"
        PULL["Pull updated PO files<br/>from Crowdin"]
        COMMIT["Commit PO files<br/>to repository"]
        BUILD["Build system runs msgfmt"]
    end
    
    subgraph "Build Output"
        MO_FILES["Generate .mo files"]
        PACKAGE["Package with application"]
        INSTALL["Install to locale directories"]
    end
    
    subgraph "Runtime"
        DETECT["Detect system locale"]
        LOAD["Load appropriate .mo"]
        DISPLAY["Display translated UI"]
    end
    
    DEV --> EXTRACT
    EXTRACT --> UPDATE_POT
    UPDATE_POT --> PUSH
    
    PUSH --> CROWDIN_UPDATE
    CROWDIN_UPDATE --> NOTIFY
    NOTIFY --> TRANSLATE
    
    TRANSLATE --> REVIEW
    REVIEW --> APPROVE
    APPROVE --> PULL
    
    PULL --> COMMIT
    COMMIT --> BUILD
    BUILD --> MO_FILES
    
    MO_FILES --> PACKAGE
    PACKAGE --> INSTALL
    INSTALL --> DETECT
    
    DETECT --> LOAD
    LOAD --> DISPLAY
```

### String Extraction

Translatable strings are marked in C++ source code using standard Gettext macros:

```cpp
// Simple translation
msgid "Account Name:"
// Context: accountdialog.cpp:124

// With format specifiers
msgid "Initial Balance: %s"
// Context: accountdialog.cpp:154

// Plural forms
msgid "Delete Asset"
msgid_plural "Delete Assets"
// Context: assetspanel.cpp:480
```

### Crowdin Integration

All PO files contain Crowdin-specific metadata:

```
"X-Crowdin-Project: moneymanagerex\n"
"X-Crowdin-Project-ID: 342055\n"
"X-Crowdin-Language: fr\n"
"X-Crowdin-File: /master/po/mmex.pot\n"
"X-Crowdin-File-ID: 470\n"
```

This metadata enables:
- **Automatic synchronization** between Git repository and Crowdin
- **Version tracking** of translation updates
- **File mapping** between POT template and language PO files
- **Change detection** for modified source strings

### Translation Memory

Crowdin maintains translation memory across all strings, enabling:
- Automatic suggestions for similar strings
- Consistency across the application
- Faster translation of repeated phrases
- Quality assurance checks

**Sources:** [po/fr_FR.po:14-18](), [po/de_DE.po:14-18](), [po/it_IT.po:14-18]()

---

## Runtime Language Selection

### Language Detection and Loading Flow

```mermaid
graph TB
    subgraph "Application Startup"
        START["mmGUIApp::OnInit()"]
        CHECK_SETTING["Check Model_Setting<br/>for LANGUAGE preference"]
    end
    
    subgraph "Language Determination"
        HAS_PREF{"User preference<br/>exists?"}
        USE_PREF["Use saved language"]
        USE_SYSTEM["Use system default<br/>wxLocale::GetSystemLanguage()"]
    end
    
    subgraph "wxWidgets Initialization"
        INIT_LOCALE["Initialize wxLocale<br/>with language code"]
        ADD_CATALOG["wxLocale::AddCatalog('mmex')"]
        LOOKUP_MO["Search locale paths for<br/>locale/XX_YY/LC_MESSAGES/mmex.mo"]
    end
    
    subgraph "Catalog Loading"
        FOUND{"MO file<br/>found?"}
        LOAD_MO["Load binary catalog<br/>into memory"]
        FALLBACK["Fall back to English<br/>(built-in strings)"]
    end
    
    subgraph "Runtime Translation"
        GET_TEXT["wxGetTranslation(msgid)"]
        HASH_LOOKUP["Hash table lookup<br/>in loaded catalog"]
        RETURN_TRANS["Return msgstr"]
    end
    
    START --> CHECK_SETTING
    CHECK_SETTING --> HAS_PREF
    
    HAS_PREF -->|Yes| USE_PREF
    HAS_PREF -->|No| USE_SYSTEM
    
    USE_PREF --> INIT_LOCALE
    USE_SYSTEM --> INIT_LOCALE
    
    INIT_LOCALE --> ADD_CATALOG
    ADD_CATALOG --> LOOKUP_MO
    LOOKUP_MO --> FOUND
    
    FOUND -->|Yes| LOAD_MO
    FOUND -->|No| FALLBACK
    
    LOAD_MO --> GET_TEXT
    FALLBACK --> GET_TEXT
    
    GET_TEXT --> HASH_LOOKUP
    HASH_LOOKUP --> RETURN_TRANS
```

### User Interface Language Selection

Users can change the language through two entry points:

1. **Startup Dialog** (`appstartdialog.cpp`):
   - "User Interface &Language" button
   - Displays language picker dialog
   - Changes take effect on next application restart

2. **Main Menu** (`mmframe.cpp`):
   - Menu: Tools → Options → General → Language
   - Similar language picker
   - Requires restart to apply

### Language Setting Storage

The selected language is persisted in the settings database:

| Setting Key | Value | Storage |
|-------------|-------|---------|
| `LANGUAGE` | ISO language code (e.g., `fr_FR`) | `Model_Setting` table |
| `"System default"` | Special value for OS language | Default if not set |

When the user selects "System default", the application queries `wxLocale::GetSystemLanguage()` to determine the appropriate language.

**Sources:** [src/mmex.cpp]() (initialization logic), [po/fr_FR.po:333-341](), [po/es_ES.po:333-341]()

---

## Integration with UI Components

### Translation Macro Usage

All UI strings are wrapped in translation macros. The most common pattern:

```cpp
// Dialog titles
msgid "Edit Account"           // accountdialog.cpp:96
msgid "New Account"            // accountdialog.h:41

// Labels and prompts
msgid "Account Name:"          // accountdialog.cpp:124
msgid "Currency:"              // accountdialog.cpp:165

// Buttons
msgid "&OK "                   // Multiple dialogs
msgid "&Cancel "               // Multiple dialogs

// Error messages
msgid "Invalid URL"            // accountdialog.cpp:514
msgid "Invalid Date"           // accountdialog.cpp:522
```

### Component-Specific Translation Patterns

**Dialogs**: All dialog classes use translated strings for:
- Window titles
- Field labels
- Button text
- Tooltip text
- Help text
- Validation messages

**Menus**: Menu items are translated including:
- Menu titles ("&File", "&Edit", "&View")
- Menu items ("&New Account", "&Edit Account")
- Keyboard shortcuts (preserved in translation)
- Status bar help text

**Reports**: Report templates include translatable:
- Column headers
- Section titles
- Summary labels
- Footer text

**Error Messages**: All user-facing errors are translated:
- Validation failures
- File operation errors
- Database errors
- Network errors

### Context Markers for Translators

Each string includes source location context to help translators:

```
#: accountdialog.cpp:124
msgid "Account Name:"
msgstr "Nom du compte :"

#: accountdialog.cpp:165 import_export/univcsvdialog.cpp:588
#: import_export/univcsvdialog.cpp:2667
msgid "Currency:"
msgstr "Devise :"
```

Multiple context markers indicate the string is used in multiple locations. Translators can see where strings appear to provide appropriate translations based on context.

**Sources:** [po/fr_FR.po:65-117](), [po/de_DE.po:65-117](), [po/it_IT.po:65-117]()

---

## Build System Integration

### CMake Translation Compilation

The CMake build system handles PO to MO compilation:

```mermaid
graph LR
    subgraph "CMake Configuration"
        CMAKE["CMakeLists.txt"]
        FIND_GETTEXT["find_program(MSGFMT msgfmt)"]
    end
    
    subgraph "Source Files"
        PO_FILES["po/*.po<br/>22 language files"]
    end
    
    subgraph "Compilation"
        MSGFMT_CMD["msgfmt --output-file=file.mo file.po"]
        CHECK_ERRORS["Check for compilation errors"]
    end
    
    subgraph "Output"
        MO_FILES["*.mo binary catalogs"]
        LOCALE_DIR["locale/XX_YY/LC_MESSAGES/"]
    end
    
    subgraph "Installation"
        INSTALL_TARGET["install(FILES ... DESTINATION ...)"]
        PACKAGE["Application bundle/installer"]
    end
    
    CMAKE --> FIND_GETTEXT
    FIND_GETTEXT --> PO_FILES
    
    PO_FILES --> MSGFMT_CMD
    MSGFMT_CMD --> CHECK_ERRORS
    CHECK_ERRORS --> MO_FILES
    
    MO_FILES --> LOCALE_DIR
    LOCALE_DIR --> INSTALL_TARGET
    INSTALL_TARGET --> PACKAGE
```

### Translation File Organization

After compilation, translation files are organized in the standard Gettext directory structure:

```
locale/
├── ar_SA/
│   └── LC_MESSAGES/
│       └── mmex.mo
├── be_BY/
│   └── LC_MESSAGES/
│       └── mmex.mo
├── de_DE/
│   └── LC_MESSAGES/
│       └── mmex.mo
├── es_ES/
│   └── LC_MESSAGES/
│       └── mmex.mo
├── fr_FR/
│   └── LC_MESSAGES/
│       └── mmex.mo
├── it_IT/
│   └── LC_MESSAGES/
│       └── mmex.mo
... (22 languages total)
```

### Platform-Specific Installation

| Platform | Installation Path | Notes |
|----------|------------------|-------|
| **Windows** | `<install_dir>/locale/` | Adjacent to executable |
| **macOS** | `MMEX.app/Contents/Resources/locale/` | Inside application bundle |
| **Linux** | `/usr/share/locale/` or `~/.local/share/mmex/locale/` | System or user directory |

### Build-Time Validation

The build system performs validation:
- **Syntax checking**: `msgfmt` validates PO file syntax
- **Format string validation**: Ensures format specifiers match between `msgid` and `msgstr`
- **Character encoding**: Verifies UTF-8 encoding
- **Plural forms**: Validates plural form counts

**Sources:** [po/be_BY.po:10-18](), [po/fr_FR.po:10-18](), Build system details from CMakeLists.txt references in diagrams

---

## String Extraction and Maintenance

### Extractable String Patterns

The translation system recognizes standard Gettext string patterns in C++ source:

| Macro | Purpose | Example |
|-------|---------|---------|
| `_("text")` | Simple translation | `_("Account Name:")` |
| `wxTRANSLATE("text")` | Mark for extraction only | Menu definitions |
| `wxPLURAL()` | Plural forms | Count-dependent strings |
| `wxGETTEXT_IN_CONTEXT()` | Disambiguate identical strings | Context-specific translations |

### Common Translation Challenges

**Format Specifiers**: Care must be taken with format strings:
```cpp
// C-style format
msgid "Initial Balance: %s"      // accountdialog.cpp:154
msgstr "Saldo inicial: %s"       // Spanish

// Multiple parameters
msgid "Attachment Manager | %1$s | %2$lld"  // attachmentdialog.cpp:114
msgstr "Gestionnaire de pièces jointes | %1$s | %2$lld"  // French
```

Translators must preserve:
- Format specifier type (`%s`, `%d`, `%lld`)
- Parameter order markers (`%1$s`, `%2$s`) when reordering
- Escape sequences (`\n`, `\t`)

**Keyboard Shortcuts**: Ampersand characters (`&`) denote keyboard shortcuts:
```cpp
msgid "&OK "
msgstr "&OK "           // Keep ampersand

msgid "&New Account"
msgstr "&Nouveau compte"  // May move ampersand for different letter
```

**Plurals**: Ensure correct plural form count:
```cpp
// English (2 forms)
msgid "Delete Asset"
msgid_plural "Delete Assets"

// French (2 forms)
msgstr[0] "Supprimer l'actif"
msgstr[1] "Supprimer les actifs"

// Russian (4 forms)
msgstr[0] "Удалить актив"      // 1 asset
msgstr[1] "Удалить актива"     // 2-4 assets
msgstr[2] "Удалить активов"    // 5+ assets
msgstr[3] "Удалить активов"    // genitive plural
```

**Sources:** [po/fr_FR.po:52-63](), [po/ru_RU.po:52-63](), [po/es_ES.po:52-63](), [po/de_DE.po:52-63]()

---

## Translation Completeness and Quality

### Quality Assurance

The Crowdin platform provides several QA features:

1. **Automatic Checks**:
   - Format string validation
   - Leading/trailing whitespace consistency
   - Placeholder preservation
   - Special character validation
   - Length restrictions (for UI labels)

2. **Translation Memory**:
   - Suggestions from previously translated similar strings
   - Consistency across the application
   - Global translation memory for common terms

3. **Human Review**:
   - Proofreading by language team coordinators
   - Community voting on alternatives
   - Discussion threads for ambiguous strings

### Maintaining Translation Quality

**Consistent Terminology**: Key terms should be translated consistently:

| English | French | German | Spanish | Russian |
|---------|--------|--------|---------|---------|
| Account | Compte | Konto | Cuenta | Счёт |
| Transaction | Opération | Transaktion | Transacción | Операция |
| Category | Catégorie | Kategorie | Categoría | Категория |
| Payee | Bénéficiaire | Zahlungsempfänger | Beneficiario | Получатель |
| Asset | Actif | Anlage | Activo | Актив |
| Budget | Budget | Budget | Presupuesto | Бюджет |

**Context-Appropriate Translations**: Same English string may require different translations based on context:
```cpp
// "Date" in different contexts
msgid "Date"
// As column header: "Date"
// As field label: "Date:"
// As dialog title: "Select Date"
```

### Handling Missing Translations

When a translation is missing:
1. **Fallback to English**: The original `msgid` is displayed
2. **Visual indicator**: No special marking (appears as English text)
3. **Runtime behavior**: Application continues normally
4. **Log entry**: May log missing translation for QA

**Sources:** [po/fr_FR.po:270-276](), [po/de_DE.po:270-276](), [po/ru_RU.po:270-276]()

---

## Database Schema and Settings Storage

### Language Preference Storage

The user's language preference is stored in the settings database:

**Model_Setting Table**:
```
SETTINGID | SETTINGNAME | SETTINGVALUE
----------|-------------|-------------
...       | LANGUAGE    | "fr_FR"
```

Special values:
- `"System default"` - Use OS locale
- `""` (empty) - Also means system default
- ISO code - Specific language (e.g., `"de_DE"`, `"zh_CN"`)

### Settings Database Schema

The settings are managed through the `Model_Setting` class which provides:
- `Model_Setting::instance().Set("LANGUAGE", language_code)`
- `Model_Setting::instance().GetStringSetting("LANGUAGE", "System default")`

This ensures the language choice persists across application sessions and is available at startup before the main UI is shown.

**Sources:** [src/mmex.cpp](), References to Model_Setting in initialization

---

## Special Considerations

### Right-to-Left (RTL) Languages

Arabic and Hebrew require special handling:

1. **Text Direction**: wxWidgets must set text direction to RTL
2. **Layout Mirroring**: UI elements may need mirroring (e.g., back/forward buttons)
3. **Bidi Text**: Mixed LTR/RTL text (e.g., numbers, URLs) requires proper handling
4. **Font Support**: Ensure proper Arabic/Hebrew font availability

### Character Encoding

All translation files use **UTF-8** encoding:
```
"Content-Type: text/plain; charset=UTF-8\n"
"Content-Transfer-Encoding: 8bit\n"
```

This ensures support for:
- Accented characters (French, Spanish, Portuguese)
- Non-Latin scripts (Russian, Greek, Arabic, Hebrew, Chinese, Japanese)
- Special symbols and currency signs

### Translation Update Process

When source strings change:

1. **Modified strings**: New entry with old translation marked "fuzzy"
2. **Deleted strings**: Marked as obsolete with `#~` prefix
3. **New strings**: Added to POT, appear untranslated in PO files
4. **Context changes**: Updated location markers

Example of fuzzy translation:
```
#, fuzzy
#: accountdialog.cpp:127
msgid "Enter the Name of the Account. This name can be renamed at any time."
msgstr "Entrez le nom du compte. Il peut être modifié à tout moment."
```

Translators must review and update fuzzy strings.

**Sources:** [po/ar_SA.po:1-18](), [po/he_IL.po:1-18](), [po/fr_FR.po:10-12]()

---

