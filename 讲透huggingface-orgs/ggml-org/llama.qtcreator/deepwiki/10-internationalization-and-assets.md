<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.qtcreator · page 10 Internationalization and Assets · fetched 2026-11-18 -->

# Internationalization and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [LlamaCpp.json.in](LlamaCpp.json.in)
- [images/heroicons_outline.ttf](images/heroicons_outline.ttf)
- [images/llama.png](images/llama.png)
- [images/llama.svg](images/llama.svg)
- [images/llama@2x.png](images/llama@2x.png)
- [images/settingscategory_llama.png](images/settingscategory_llama.png)
- [images/settingscategory_llama@2x.png](images/settingscategory_llama@2x.png)
- [llama.qrc](llama.qrc)
- [translations/llamacpp_cs.ts](translations/llamacpp_cs.ts)

</details>



This section provides a high-level overview of how the `llama.qtcreator` plugin handles multi-language support and manages static resources such as icons and fonts. The plugin leverages standard Qt mechanisms (`Qt Linguist` and `Qt Resource System`) to ensure a native look and feel across different locales and desktop environments.

### System Overview: Assets and Localization

The plugin's assets are centralized in the `llama.qrc` resource file, while translations are managed through `.ts` (XML-based) source files that are compiled into binary `.qm` files during the build process.

#### Translation Flow to Code Entity Mapping
The following diagram illustrates how natural language translation files relate to the C++ source code via the `tr()` macro and the Qt build system.

**Translation Integration Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TS_CS["llamacpp_cs.ts (Czech)"]
        TS_ZH["llamacpp_zh_CN.ts (Chinese)"]
        TS_UN["llamacpp_untranslated.ts"]
    end

    subgraph "Code Entity Space"
        PLUGIN_CPP["llamaplugin.cpp"]
        SETTINGS_CPP["llamasettings.cpp"]
        L_NAME["LlamaCpp Context"]
    end

    subgraph "Build System"
        CMAKE_TRANS["translations/CMakeLists.txt"]
        LRELEASE["lrelease tool"]
    end

    PLUGIN_CPP -- "uses tr()" --> L_NAME
    SETTINGS_CPP -- "uses tr()" --> L_NAME
    TS_UN -- "Source for" --> TS_CS
    TS_UN -- "Source for" --> TS_ZH
    TS_CS -- "Compiled by" --> LRELEASE
    LRELEASE -- "Driven by" --> CMAKE_TRANS
    L_NAME -- "Matches context in" --> TS_UN
```
**Sources:** [translations/llamacpp_cs.ts:1-10](), [translations/CMakeLists.txt:1-20](), [llamaplugin.cpp:121-125]()

---

### Translations

The plugin supports a wide array of locales, including Czech (cs), Danish (da), German (de), English (en), French (fr), Croatian (hr), Japanese (ja), Polish (pl), Russian (ru), Slovenian (sl), Swedish (sv), Ukrainian (uk), and Chinese (zh_CN, zh_TW). 

Translations are scoped under the `LlamaCpp` context [translations/llamacpp_cs.ts:4-5](). This context covers UI strings for:
*   **Menu Actions:** Such as "Request llama.cpp Suggestion" [translations/llamacpp_cs.ts:13-15]().
*   **Settings Labels:** Including "Endpoint", "API Key", and "Max Token Predictions" [translations/llamacpp_cs.ts:75-150]().
*   **Error Messages:** Handling network or server-side completion failures [translations/llamacpp_cs.ts:52-55]().

For details on adding new languages or updating existing ones, see [Translations](#10.1).

**Sources:** [translations/llamacpp_cs.ts:1-190](), [LlamaCpp.json.in:1-15]()

---

### Icons and Image Assets

Visual assets are compiled into the plugin binary using the `llama.qrc` resource file [llama.qrc:1-9](). This ensures that icons are available regardless of the user's local filesystem structure.

#### Resource Mapping
The plugin utilizes several types of assets:
*   **Branding Icons:** `llama.png` and `llama.svg` are used for the main plugin identification [llama.qrc:5-6]().
*   **Settings Icons:** `settingscategory_llama.png` provides the visual anchor in the Qt Creator Options dialog [llama.qrc:3-4]().
*   **Icon Fonts:** The plugin bundles `heroicons_outline.ttf` [llama.qrc:7](). This font is specifically used within the `ChatInput` widget to render UI controls (like the "Send" or "Stop" buttons) using specific character mappings [images/heroicons_outline.ttf:1-3]().

**Asset to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Asset Files"
        ICON_PNG["llama.png"]
        ICON_SVG["llama.svg"]
        FONT_TTF["heroicons_outline.ttf"]
        QRC["llama.qrc"]
    end

    subgraph "UI Components"
        CHAT_INPUT["ChatInput Widget"]
        SET_PAGE["LlamaSettingsPage"]
        PROJ_PANEL["LlamaProjectPanel"]
    end

    QRC -- "Bundles" --> ICON_PNG
    QRC -- "Bundles" --> FONT_TTF
    ICON_PNG -- "Icon for" --> SET_PAGE
    ICON_PNG -- "Icon for" --> PROJ_PANEL
    FONT_TTF -- "Provides Glyphs for" --> CHAT_INPUT
```
**Sources:** [llama.qrc:1-9](), [images/llama.svg:1-100](), [images/heroicons_outline.ttf:1-23]()

For details on resolution-independent SVG usage and the `LlamaSpinner` animation system, see [Icons and Image Assets](#10.2).

**Sources:** [llama.qrc:1-9](), [images/llama.svg:1-100](), [images/settingscategory_llama.png:1-4]()

---

