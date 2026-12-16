<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · page 5 Localization and Internationalization · fetched 2026-11-16 -->

# Localization and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_database_update/CMakeLists.txt](IMSProg_database_update/CMakeLists.txt)
- [IMSProg_database_update/language/chipUpdater_de_DE.ts](IMSProg_database_update/language/chipUpdater_de_DE.ts)
- [IMSProg_database_update/language/chipUpdater_es_ES.ts](IMSProg_database_update/language/chipUpdater_es_ES.ts)
- [IMSProg_database_update/language/chipUpdater_hu_HU.ts](IMSProg_database_update/language/chipUpdater_hu_HU.ts)
- [IMSProg_database_update/language/chipUpdater_it_IT.ts](IMSProg_database_update/language/chipUpdater_it_IT.ts)
- [IMSProg_database_update/language/chipUpdater_pt_BR.ts](IMSProg_database_update/language/chipUpdater_pt_BR.ts)
- [IMSProg_database_update/language/chipUpdater_ru_RU.ts](IMSProg_database_update/language/chipUpdater_ru_RU.ts)
- [IMSProg_database_update/language/chipUpdater_uk_UA.ts](IMSProg_database_update/language/chipUpdater_uk_UA.ts)
- [IMSProg_database_update/language/chipUpdater_zh_CN.ts](IMSProg_database_update/language/chipUpdater_zh_CN.ts)
- [IMSProg_database_update/language/chipUpdater_zh_TW.ts](IMSProg_database_update/language/chipUpdater_zh_TW.ts)
- [IMSProg_editor/CMakeLists.txt](IMSProg_editor/CMakeLists.txt)
- [IMSProg_editor/language/chipEditor_de_DE.ts](IMSProg_editor/language/chipEditor_de_DE.ts)
- [IMSProg_editor/language/chipEditor_es_ES.ts](IMSProg_editor/language/chipEditor_es_ES.ts)
- [IMSProg_editor/language/chipEditor_hu_HU.ts](IMSProg_editor/language/chipEditor_hu_HU.ts)
- [IMSProg_editor/language/chipEditor_it_IT.ts](IMSProg_editor/language/chipEditor_it_IT.ts)
- [IMSProg_editor/language/chipEditor_pt_BR.ts](IMSProg_editor/language/chipEditor_pt_BR.ts)
- [IMSProg_editor/language/chipEditor_ru_RU.ts](IMSProg_editor/language/chipEditor_ru_RU.ts)
- [IMSProg_editor/language/chipEditor_uk_UA.ts](IMSProg_editor/language/chipEditor_uk_UA.ts)
- [IMSProg_editor/language/chipEditor_zh_CN.ts](IMSProg_editor/language/chipEditor_zh_CN.ts)
- [IMSProg_programmer/CMakeLists.txt](IMSProg_programmer/CMakeLists.txt)
- [IMSProg_programmer/language/chipProgrammer_de_DE.ts](IMSProg_programmer/language/chipProgrammer_de_DE.ts)
- [IMSProg_programmer/language/chipProgrammer_es_ES.ts](IMSProg_programmer/language/chipProgrammer_es_ES.ts)
- [IMSProg_programmer/language/chipProgrammer_hu_HU.ts](IMSProg_programmer/language/chipProgrammer_hu_HU.ts)
- [IMSProg_programmer/language/chipProgrammer_it_IT.ts](IMSProg_programmer/language/chipProgrammer_it_IT.ts)
- [IMSProg_programmer/language/chipProgrammer_pt_BR.ts](IMSProg_programmer/language/chipProgrammer_pt_BR.ts)
- [IMSProg_programmer/language/chipProgrammer_ru_RU.ts](IMSProg_programmer/language/chipProgrammer_ru_RU.ts)
- [IMSProg_programmer/language/chipProgrammer_uk_UA.ts](IMSProg_programmer/language/chipProgrammer_uk_UA.ts)
- [IMSProg_programmer/language/chipProgrammer_zh_CN.ts](IMSProg_programmer/language/chipProgrammer_zh_CN.ts)
- [IMSProg_programmer/language/chipProgrammer_zh_TW.ts](IMSProg_programmer/language/chipProgrammer_zh_TW.ts)

</details>



IMSProg utilizes the Qt Linguist-based internationalization (i18n) system to provide a localized user experience across its three primary applications. The system supports nine locales and automates the translation workflow from source strings to compiled binary resources during the build process.

## Supported Locales

The suite is translated into the following languages, identified by their standard locale codes:

| Locale | Language |
| :--- | :--- |
| `ru_RU` | Russian |
| `de_DE` | German |
| `es_ES` | Spanish |
| `pt_BR` | Portuguese (Brazil) |
| `it_IT` | Italian |
| `uk_UA` | Ukrainian |
| `zh_CN` | Chinese (Simplified) |
| `zh_TW` | Chinese (Traditional) |
| `hu_HU` | Hungarian |

Sources: [IMSProg_programmer/CMakeLists.txt:136-146](), [IMSProg_editor/CMakeLists.txt:97-107]()

## Translation Workflow and Build Integration

The i18n system relies on XML-based `.ts` (Translation Source) files which are compiled into binary `.qm` (Qt Message) files at build time. This process is managed by `LinguistTools` within the CMake configuration.

### Build-Time Compilation
The build system detects either Qt5 or Qt6 and uses the appropriate macro (`qt5_add_translation` or `qt_add_translation`) to compile the source files.

1.  **Source Files**: Located in the `language/` subdirectory of each project (e.g., `chipProgrammer_*.ts`).
2.  **Compilation**: CMake invokes `lrelease` to generate `.qm` files.
3.  **Deployment**: Compiled `.qm` files are installed to the system data directory (typically `/usr/share/imsprog/`) so they can be discovered by the applications at runtime.

### Translation Architecture
The following diagram illustrates the relationship between source UI files, translation sources, and the final compiled artifacts.

**Translation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TS["*.ts Files (XML)"]
        Linguist["Qt Linguist GUI"]
    end

    subgraph "Code Entity Space"
        UI["*.ui Files"]
        CPP["*.cpp (tr() calls)"]
        QM["*.qm Files (Binary)"]
        Main["main.cpp (QTranslator)"]
    end

    UI -- "lupdate" --> TS
    CPP -- "lupdate" --> TS
    Linguist -- "Manual Translation" --> TS
    TS -- "lrelease (via CMake)" --> QM
    QM -- "QTranslator::load()" --> Main
```

Sources: [IMSProg_programmer/CMakeLists.txt:148-154](), [IMSProg_editor/CMakeLists.txt:109-115](), [IMSProg_editor/CMakeLists.txt:144-144]()

## Runtime Loading Mechanism

Each application in the suite (Programmer, Editor, and Updater) follows a standard pattern in its `main.cpp` to initialize the translation engine before the main window is displayed.

1.  **System Locale Detection**: The application queries the operating system for the default locale settings.
2.  **Translator Initialization**: A `QTranslator` object is created.
3.  **Resource Discovery**: The application attempts to load the `.qm` file corresponding to the detected locale from the installation path.
4.  **Application Injection**: The translator is installed into the `QApplication` instance, enabling dynamic string replacement in all UI elements.

**Component Interaction Diagram**
```mermaid
graph LR
    subgraph "System Environment"
        Locale["System Locale (e.g., ru_RU)"]
    end

    subgraph "IMSProg Application"
        Main["main.cpp"]
        Translator["QTranslator Instance"]
        App["QApplication"]
        UI["MainWindow / Dialogs"]
    end

    subgraph "Filesystem"
        QM["/usr/share/imsprog/chipProgrammer_ru_RU.qm"]
    end

    Locale -- "Detected by" --> Main
    Main -- "Instantiates" --> Translator
    Translator -- "load()" --> QM
    Main -- "installTranslator()" --> App
    App -- "Applies tr() to" --> UI
```

Sources: [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:4-63](), [IMSProg_editor/language/chipEditor_it_IT.ts:4-21]()

## Sub-Project Translation Details

The translation effort is divided into two main categories based on application complexity and user interaction frequency.

### Programmer Application Translations
The primary GUI (`IMSProg`) contains the most extensive translation set, covering complex hardware management dialogs, bad block management (BBM) logic, and SFDP parsing results.

For details, see [Programmer Application Translations](#5.1).

### Editor and Updater Translations
The auxiliary tools (`IMSProg_editor` and `IMSProg_database_update`) use a separate set of translation domains. These focus on database field headers (e.g., JEDEC ID, Algorithm, Delay) and network update status messages.

For details, see [Editor and Updater Translations](#5.2).

Sources: [IMSProg_editor/ezp_chip_editor.cpp:82-90](), [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:65-75]()

---

