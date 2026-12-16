<!-- source: DeepWiki mcp.deepwiki.com · repo lkimuk/ReArk · page 9 Localization and Release Management · fetched 2026-11-16 -->

# Localization and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release-management.md](docs/release-management.md)
- [installer/ReArk.iss](installer/ReArk.iss)
- [src/controller/AgentRequestRouter.cpp](src/controller/AgentRequestRouter.cpp)
- [src/controller/AgentRequestRouter.h](src/controller/AgentRequestRouter.h)
- [src/controller/LanguageController.cpp](src/controller/LanguageController.cpp)
- [src/controller/LanguageController.h](src/controller/LanguageController.h)
- [src/controller/ReleaseNotesLocalizer.cpp](src/controller/ReleaseNotesLocalizer.cpp)
- [src/controller/ReleaseNotesLocalizer.h](src/controller/ReleaseNotesLocalizer.h)
- [src/core/Translator.cpp](src/core/Translator.cpp)
- [src/tests/AgentPromptContractTest.cpp](src/tests/AgentPromptContractTest.cpp)

</details>



The ReArk localization and release management systems ensure the application remains accessible to international users and provides a seamless update and packaging experience. This infrastructure bridges the gap between the C++ backend (which handles update logic, translation loading, and packaging dependencies) and the QML frontend (which displays translated strings and release notes).

### System Overview

ReArk utilizes a multi-layered approach to handle language, lifecycle management, and distribution:
1.  **Internationalization (i18n)**: Built on Qt's translation framework, utilizing `.ts` and `.qm` files to localize the UI at runtime [resources/translations/reark_zh_CN.ts:1-3]().
2.  **Release Management**: A specialized pipeline for fetching GitHub releases, comparing semantic versions, and parsing multi-language release notes using a custom Markdown tagging system [src/controller/ReleaseNotesLocalizer.cpp:43-60]().
3.  **Language Control**: A centralized controller that manages the current locale and persists user preferences via `QSettings` [src/controller/LanguageController.cpp:21-28]().
4.  **Packaging and Installers**: Deployment scripts and bundling configurations (including Inno Setup scripts and runtime ICU dependency handling) for Windows distribution [installer/ReArk.iss:1-25](), [docs/release-management.md:104-112]().

### Entity Space Mapping

The following diagram maps natural language concepts to their corresponding code entities within the localization, update, and release subsystems.

**Entity Association Diagram**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["UITranslation"]
        B["LanguageSwitching"]
        C["UpdateCheck"]
        D["ReleaseNotes"]
        E["InstallerScript"]
    end

    subgraph "Code_Entity_Space"
        A1["reark_zh_CN.ts"]
        A2["Translator.cpp"]
        B1["LanguageController"]
        C1["UpdateController"]
        D1["ReleaseNotesLocalizer"]
        D2["UpdateWindow.qml"]
        E1["ReArk.iss"]
    end

    A --- A1
    A --- A2
    B --- B1
    C --- C1
    D --- D1
    D --- D2
    E --- E1

    B1 -- "notifies" --> C1
    C1 -- "uses" --> D1
```
**Sources:** [src/controller/LanguageController.h:1-10](), [src/controller/ReleaseNotesLocalizer.h:7-12](), [installer/ReArk.iss:1-10]().

---

## Internationalization (i18n) System

The i18n system is responsible for providing a localized experience, primarily targeting English and Chinese (Simplified). The core logic resides in the `LanguageController` [src/controller/LanguageController.h:10-36](), which manages the application's locale state and interacts with the `Translator` class [src/core/Translator.h:1-27]() to load binary `.qm` files at runtime.

### Key Aspects
*   **Language Override & Persistence**: Users can switch languages dynamically via the UI, storing preferences in `QSettings` under the `Language` group with the `Locale` key [src/controller/LanguageController.cpp:11-15]().
*   **Runtime Locale Detection**: If no user override is present, `LanguageController` evaluates system UI languages to default to a supported locale (English or Chinese Simplified) [src/controller/LanguageController.cpp:112-127]().
*   **QML Integration**: Context mapping leverages Qt's translation pipeline, allowing QML components to dynamically retranslate when `languageChanged` is emitted [src/controller/LanguageController.h:26-26]().

For detailed coverage of translation file structures, QML context mappings, and menu integration, see **[Internationalization (i18n) System](#9.1)**.

**Sources:** [src/controller/LanguageController.cpp:1-127](), [src/controller/LanguageController.h:1-38]().

---

## Update System and Release Notes

The update system provides automated version checking against GitHub Releases, coupled with a localized release notes parser and Windows packaging scripts.

### Update Workflow and Localization
The `UpdateController` queries the GitHub Releases API (`https://api.github.com/repos/lkimuk/ReArk/releases/latest`) [docs/release-management.md:54-58]() and compares tag names against the running version [docs/release-management.md:67-67](). When update notes contain multi-language blocks using `<!-- reark:lang=<locale> -->` tags, the `ReleaseNotesLocalizer` parses and extracts the appropriate section for the active user locale [src/controller/ReleaseNotesLocalizer.cpp:43-60]().

**Update Check Flow**
```mermaid
sequenceDiagram
    participant UI as UpdateWindow.qml
    participant UC as UpdateController
    participant RNL as ReleaseNotesLocalizer
    participant GH as GitHub API

    UC->>GH: GET /releases/latest
    GH-->>UC: JSON (version, body, url)
    UC->>UC: isNewerVersion(candidate, current)
    UC->>RNL: selectForLocales(body, userLocales)
    RNL-->>UC: Localized Markdown
    UC->>UI: updateAvailable(version, changelog, ...)
    UI->>UI: Render MarkdownMessage
```
**Sources:** [src/controller/ReleaseNotesLocalizer.cpp:66-75](), [docs/release-management.md:54-68]().

### Packaging and Windows Dependencies
ReArk bundles installation scripts via Inno Setup (`installer/ReArk.iss`) [installer/ReArk.iss:1-55]() which package build outputs, configure desktop shortcuts, and support multi-language installer prompts. Additionally, Windows runtime builds explicitly manage direct ICU dependencies (`icuuc.dll`, `icuin.dll`, `icu.dll`) required by Qt 6 to prevent loader termination on systems lacking global ICU libraries [docs/release-management.md:102-113]().

For full details on semantic version comparison, changelog formatting rules, Inno Setup configurations, and release management guidelines, see **[Update System and Release Notes](#9.2)**.

**Sources:** [src/controller/ReleaseNotesLocalizer.cpp:1-95](), [installer/ReArk.iss:1-55](), [docs/release-management.md:1-125]().

---

### Component Summary Table

| Component | Responsibility | Primary Files |
| :--- | :--- | :--- |
| **LanguageController** | Manages locale state, user preferences, and system fallback. | `LanguageController.cpp` [src/controller/LanguageController.cpp:1-127]() |
| **Translator** | Handles Qt translation object installation and engine retranslation. | `Translator.cpp` [src/core/Translator.cpp:1-42]() |
| **UpdateController** | Interfaces with GitHub Releases API and throttles checks. | `UpdateController.cpp` |
| **ReleaseNotesLocalizer** | Parses and filters Markdown release bodies via `reark:lang` blocks. | `ReleaseNotesLocalizer.cpp` [src/controller/ReleaseNotesLocalizer.cpp:1-95]() |
| **Installer Script** | Inno Setup packaging script for Windows distribution. | `ReArk.iss` [installer/ReArk.iss:1-55]() |

**Sources:** [src/controller/LanguageController.h:1-38](), [src/controller/ReleaseNotesLocalizer.h:1-14](), [installer/ReArk.iss:1-55]().

---

