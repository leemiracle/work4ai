<!-- source: DeepWiki mcp.deepwiki.com · repo 0ad/0ad · page 9 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- binaries/data/l10n/.tx/config
- binaries/data/mods/mod/globalscripts/l10n.js
- binaries/data/mods/mod/gui/common/l10n.js
- binaries/data/mods/mod/gui/modmod/help/help.xml
- binaries/data/mods/mod/gui/msgbox/msgbox.xml
- binaries/data/mods/mod/gui/page_msgbox.xml
- binaries/data/mods/mod/l10n/.tx/config
- binaries/data/mods/mod/l10n/messages.json
- binaries/data/mods/public/art/textures/ui/session/portraits/units/han/hero_han_xin.png
- binaries/data/mods/public/gui/credits/credits.js
- binaries/data/mods/public/gui/credits/credits.xml
- binaries/data/mods/public/gui/credits/texts/art.json
- binaries/data/mods/public/gui/credits/texts/balancing.json
- binaries/data/mods/public/gui/credits/texts/community.json
- binaries/data/mods/public/gui/credits/texts/donators.json
- binaries/data/mods/public/gui/credits/texts/history.json
- binaries/data/mods/public/gui/credits/texts/programming.json
- binaries/data/mods/public/gui/credits/texts/special.json
- binaries/data/mods/public/gui/credits/texts/translators.json
- binaries/data/mods/public/l10n/.tx/config
- binaries/data/mods/public/l10n/messages.json
- build/jenkins/pipelines/macos-all-bundles.Jenkinsfile
- build/resources/InfoPlist.strings
- source/lib/sysdep/os/osx/osx_bundle.h
- source/lib/sysdep/os/osx/osx_bundle.mm
- source/lib/sysdep/os/osx/osx_paths.h
- source/lib/sysdep/os/osx/osx_paths.mm
- source/lib/sysdep/os/osx/osx_sys_version.mm
- source/tools/dist/0ad.nsi
- source/tools/dist/build-archives.sh
- source/tools/dist/build-osx-bundle.py
- source/tools/dist/build-osx-executable.sh
- source/tools/dist/build-unix-win32.sh
- source/tools/dist/build.sh
- source/tools/dist/dmgbuild-settings.py
- source/tools/i18n/README.md
- source/tools/i18n/checkDiff.py
- source/tools/i18n/checkTranslations.py
- source/tools/i18n/cleanTranslationFiles.py
- source/tools/i18n/creditTranslators.py
- source/tools/i18n/extractors/extractors.py
- source/tools/i18n/generateDebugTranslation.py
- source/tools/i18n/i18n_helper/__init__.py
- source/tools/i18n/i18n_helper/catalog.py
- source/tools/i18n/i18n_helper/globber.py
- source/tools/i18n/maintenanceTasks.sh
- source/tools/i18n/pullTranslations.py
- source/tools/i18n/requirements.txt
- source/tools/i18n/updateTemplates.py

</details>



The 0 A.D. internationalization (i18n) system enables the game to be played in multiple languages by managing the extraction, translation, and integration of text strings throughout the codebase. This document describes the architecture and workflow of the i18n system, including the translation process, file organization, and runtime mechanisms that make localization possible.

## Translation System Overview

The internationalization system in 0 A.D. follows the standard gettext pattern using POT (Portable Object Template) and PO (Portable Object) files. The game uses a Transifex-based workflow to coordinate translations contributed by the community.

### Translation File Organization

```mermaid
graph TD
    Root["0 A.D. Repository"] --> Binaries["binaries/"]
    Binaries --> Data["data/"]
    Data --> Mods["mods/"]
    
    Mods --> Public["public/"]
    Mods --> Mod["mod/"]
    
    Public --> PublicL10n["public/l10n/"]
    Mod --> ModL10n["mod/l10n/"]
    
    PublicL10n --> TXConfig["public/.tx/config"]
    PublicL10n --> PublicPOT["*.pot files"]
    PublicL10n --> PublicPO["*.po files"]
    
    ModL10n --> ModTXConfig["mod/.tx/config"]
    ModL10n --> ModPOT["*.pot files"]
    ModL10n --> ModPO["*.po files"]
    
    Root --> Source["source/"]
    Source --> Tools["tools/"]
    Tools --> I18nTools["i18n/"]
    
    I18nTools --> UpdateTemplatesPy["updateTemplates.py"]
    I18nTools --> PullTranslationsPy["pullTranslations.py"]
    I18nTools --> CleanTranslationsPy["cleanTranslationFiles.py"]
    I18nTools --> CreditTranslatorsPy["creditTranslators.py"]
    I18nTools --> CheckTranslationsPy["checkTranslations.py"]
```

Sources: [source/tools/i18n/i18n_helper/__init__.py](), [binaries/data/mods/public/l10n/.tx/config](), [binaries/data/mods/mod/l10n/.tx/config]()

Each mod in 0 A.D. contains its own `l10n` folder which stores translation files and Transifex configuration:

- `.pot` files: Template files containing original strings to be translated
- `.po` files: Language-specific files containing translated strings
- `.tx/config`: Transifex configuration for syncing translations with the platform

The translation tools are located in the `source/tools/i18n/` directory, which contains scripts for managing the translation workflow.

## Translation Workflow and Tools

```mermaid
flowchart TD
    SourceCode["Source Code\n(JS, XML, JSON, TXT)"] --> MessagesJSON["messages.json\n(Extraction Rules)"]
    MessagesJSON --> UpdateTemplates["updateTemplates.py"]
    UpdateTemplates --> Extractors["Extractors\n(javascript, xml, json, txt)"]
    Extractors --> POTFiles["POT Template Files"]
    POTFiles --> Transifex["Transifex Platform"]
    Transifex --> PullTrans["pullTranslations.py"]
    PullTrans --> POFiles["PO Translation Files"]
    POFiles --> CleanTrans["cleanTranslationFiles.py"]
    POFiles --> CheckTrans["checkTranslations.py"]
    POFiles --> CreditTrans["creditTranslators.py"]
    CreditTrans --> TranslatorsJSON["translators.json"]
    TranslatorsJSON --> CreditsScreen["In-Game Credits Screen"]
    POFiles --> BuildArchives["build-archives.sh"]
    BuildArchives --> GamePackages["Game Packages\nwith Translations"]
```

Sources: [source/tools/i18n/updateTemplates.py](), [source/tools/i18n/pullTranslations.py](), [source/tools/i18n/cleanTranslationFiles.py](), [source/tools/i18n/creditTranslators.py](), [source/tools/i18n/maintenanceTasks.sh]()

The translation workflow involves several key steps and tools:

1. **Message Extraction**: The `updateTemplates.py` script scans the codebase for translatable strings based on rules defined in `messages.json` files.

2. **Template Generation**: Extracted strings are saved into POT files, which serve as templates for translations.

3. **Translation via Transifex**: POT files are uploaded to Transifex where community translators provide translations.

4. **Translation Retrieval**: The `pullTranslations.py` script downloads translated PO files from Transifex.

5. **Translation Processing**:
   - `cleanTranslationFiles.py` removes unnecessary personal data from the PO files
   - `checkTranslations.py` validates translations for potential issues
   - `creditTranslators.py` updates the translators credits in the game

6. **Build Integration**: During the build process, translations are included in the game packages.

The `maintenanceTasks.sh` script combines these steps into a single workflow for maintainers.

## Message Extraction System

```mermaid
classDiagram
    class Extractor {
        +directoryPath
        +filemasks
        +options
        +run()
        +extractFromFile()
    }
    
    class javascript {
        +extractJavascriptFromFile()
    }
    
    class xml {
        +getJsonExtractor()
    }
    
    class json {
        +extractFromString()
        +parseList()
        +parseDictionary()
    }
    
    class txt {
    }
    
    Extractor <|-- javascript
    Extractor <|-- xml
    Extractor <|-- json
    Extractor <|-- txt
    
    class Catalog {
        +locale
        +project
        +copyright_holder
        +readFrom(filePath)
        +writeTo(filePath)
    }
    
    class MessagesJSON {
        +output: string
        +inputRoot: string
        +project: string
        +copyrightHolder: string
        +rules: Rule[]
    }
    
    MessagesJSON "1" --> "*" Rule
    Extractor -- "uses" --> Catalog
```

Sources: [source/tools/i18n/extractors/extractors.py](), [source/tools/i18n/i18n_helper/catalog.py](), [binaries/data/mods/public/l10n/messages.json]()

The message extraction system uses a plugin architecture with different extractors for various file types:

- `javascript`: Extracts strings from JavaScript files
- `xml`: Extracts strings from XML UI files
- `json`: Extracts strings from JSON data files
- `txt`: Extracts strings from plain text files

The extraction rules are defined in `messages.json` files, which specify:
- Which files to scan
- Which extractors to use
- Which keywords or attributes to look for
- Additional context information

The `Catalog` class handles creation and management of POT/PO files, using the Babel library for internationalization support.

## Runtime Translation System

```mermaid
flowchart TD
    subgraph "JavaScript API (gui/common/l10n.js)"
        translate["translate(message)"]
        translatePlural["translatePlural(singular, plural, n)"]
        translateWithContext["translateWithContext(context, message)"]
        translatePluralWithContext["translatePluralWithContext(context, singular, plural, n)"]
        
        TranslationCache["Translation Caches\ng_Translations\ng_PluralTranslations\ng_TranslationsWithContext\ng_PluralTranslationsWithContext"]
    end
    
    translate --> TranslationCache
    translatePlural --> TranslationCache
    translateWithContext --> TranslationCache
    translatePluralWithContext --> TranslationCache
    
    TranslationCache -- "Cache miss" --> EngineTranslate["Engine.Translate()\nEngine.TranslatePlural()\nEngine.TranslateWithContext()"]
    
    EngineTranslate --> LoadedTranslations["Loaded Translations\n(.po files)"]
    
    LoadedTranslations --> UIText["Localized UI Text"]
    
    subgraph "Extraction Markers"
        markForTranslation["markForTranslation(message)"]
        markForTranslationWithContext["markForTranslationWithContext(context, message)"]
        markForPluralTranslation["markForPluralTranslation(singular, plural, n)"]
        XMLTranslate["<translatableAttribute>\n<translate>"]
    end
    
    markForTranslation -.- translate
    markForTranslationWithContext -.- translateWithContext
    markForPluralTranslation -.- translatePlural
```

Sources: [binaries/data/mods/public/gui/common/l10n.js](), [binaries/data/mods/mod/globalscripts/l10n.js]()

At runtime, the translation system works as follows:

1. **Translation Functions**: The JavaScript API provides functions for translating strings:
   - `translate(message)`: Basic translation
   - `translatePlural(singular, plural, n)`: Plural-aware translation
   - `translateWithContext(context, message)`: Context-specific translation
   - `translatePluralWithContext(context, singular, plural, n)`: Combines context and plurals

2. **Translation Caching**: For performance, translations are cached in JavaScript objects:
   - `g_Translations`: Basic translations
   - `g_PluralTranslations`: Plural translations
   - `g_TranslationsWithContext`: Context-specific translations
   - `g_PluralTranslationsWithContext`: Context-specific plural translations

3. **Engine Interface**: When a translation is not found in the cache, the system calls native engine functions:
   - `Engine.Translate()`
   - `Engine.TranslatePlural()`
   - `Engine.TranslateWithContext()`

4. **Markup Functions**: Special functions and XML attributes are used to mark strings for translation:
   - `markForTranslation()`: Marks a string for translation (does nothing at runtime)
   - `markForTranslationWithContext()`: Marks a string with context
   - `markForPluralTranslation()`: Marks plural forms
   - `<translatableAttribute>` and `<translate>`: XML markup for translation

## Build and Distribution Process

```mermaid
flowchart TD
    POFiles["Translation Files\n(*.po)"] --> BuildArchives["build-archives.sh"]
    BuildArchives --> LanguageFilter["Language Filtering\n(Configured Languages)"]
    LanguageFilter --> ModArchives["Mod Archives\n(.zip files)"]
    
    ModArchives --> WindowsBuild["Windows Build\n(0ad.nsi)"]
    ModArchives --> OSXBuild["OSX Build\n(build-osx-bundle.py)"]
    ModArchives --> LinuxBuild["Linux Build\n(Unix Tarballs)"]
    
    WindowsBuild --> WindowsInstaller["Windows Installer\n(.exe)"]
    OSXBuild --> OSXBundle["OSX Bundle\n(.dmg)"]
    LinuxBuild --> LinuxPackages["Linux Packages\n(.tar.xz)"]
```

Sources: [source/tools/dist/build-archives.sh](), [source/tools/dist/0ad.nsi](), [source/tools/dist/build-osx-bundle.py](), [source/tools/dist/build-unix-win32.sh]()

During the build and distribution process:

1. **Language Filtering**: The `build-archives.sh` script filters translations to include only supported languages:
   ```
   LANGS=("ast" "ca" "cs" "de" "el" "en_GB" "es" "eu" "fi" "fr" "gd" "hu" "id" "it" "nl" "pl" "pt_BR" "ru" "sk" "sv" "tr" "uk")
   ```

2. **Mod Archiving**: Translations are bundled with the mod files into ZIP archives.

3. **Platform-Specific Packaging**:
   - Windows: The NSIS installer script (`0ad.nsi`) includes translations and language options
   - macOS: The bundle script (`build-osx-bundle.py`) includes translations in the app bundle
   - Linux: Translations are included in the tarball packages

4. **Language Selection**: At runtime, users can select their preferred language through the game's settings interface.

## Translator Credits

The system includes a special process for crediting translators in the game:

1. Translator names are extracted from PO files by the `creditTranslators.py` script.
2. Names are added to `translators.json` in the credits folder.
3. The credits system (in `credits.js`) displays these names in the in-game credits screen.

This ensures that all translators are properly acknowledged for their contributions to the project.

Sources: [source/tools/i18n/creditTranslators.py](), [binaries/data/mods/public/gui/credits/texts/translators.json](), [binaries/data/mods/public/gui/credits/credits.js]()

## Debug Translation Support

For development purposes, the i18n system includes tools to create special debug translations:

1. `generateDebugTranslation.py` creates special PO files:
   - `debug.po`: Adds a prefix to strings to identify untranslated text
   - `long.po`: Contains the longest translations to test UI layout

These debug translations help developers identify untranslated strings and ensure the UI can accommodate various text lengths.

Sources: [source/tools/i18n/generateDebugTranslation.py]()

## Conclusion

The 0 A.D. internationalization system provides a comprehensive framework for translating the game into multiple languages. By using standard gettext tools and Transifex integration, the project enables community translators to contribute effectively. The runtime translation system with caching ensures good performance, while the build process integrates translations seamlessly into the game packages.

---

