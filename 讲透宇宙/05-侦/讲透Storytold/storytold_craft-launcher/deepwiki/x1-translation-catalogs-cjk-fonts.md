<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-launcher · extra page Translation Catalogs & CJK Fonts · fetched 2026-11-16 -->

# Translation Catalogs & CJK Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/i18n/cs.tsv](crates/ui-egui/src/i18n/cs.tsv)
- [crates/ui-egui/src/i18n/de.tsv](crates/ui-egui/src/i18n/de.tsv)
- [crates/ui-egui/src/i18n/es.tsv](crates/ui-egui/src/i18n/es.tsv)
- [crates/ui-egui/src/i18n/fr.tsv](crates/ui-egui/src/i18n/fr.tsv)
- [crates/ui-egui/src/i18n/hu.tsv](crates/ui-egui/src/i18n/hu.tsv)
- [crates/ui-egui/src/i18n/ja.tsv](crates/ui-egui/src/i18n/ja.tsv)
- [crates/ui-egui/src/i18n/pl.tsv](crates/ui-egui/src/i18n/pl.tsv)
- [crates/ui-egui/src/i18n/pt-BR.tsv](crates/ui-egui/src/i18n/pt-BR.tsv)
- [crates/ui-egui/src/i18n/ru.tsv](crates/ui-egui/src/i18n/ru.tsv)
- [crates/ui-egui/src/i18n/zh-CN.tsv](crates/ui-egui/src/i18n/zh-CN.tsv)

</details>



This section details the structure, file layout, and processing of per-language Tab-Separated Value (TSV) translation catalogs within `artcraft-launcher-ui-egui`, alongside the cross-platform system font resolution strategy for Chinese, Japanese, and Korean (CJK) scripts. It covers how localized strings are organized, how new languages are introduced to the workspace, and how system typography fallbacks guarantee complete visual coverage without embedding oversized font assets.

---

## 1. Per-Language TSV File Structure

ArtCraft Launcher manages internationalization strings through plain-text TSV files stored in the localization directory. Each file represents a target locale (e.g., `ru.tsv`, `zh-CN.tsv`, `ja.tsv`, `fr.tsv`) and follows a strict three-column or directive-based format: `context<TAB>source<TAB>translation`.

- **Empty Context (`""`)**: Represents standard user-interface literal strings resolved via macros like `tl!` or runtime helper functions `t` `[crates/ui-egui/src/i18n/ru.tsv:1-3]()`.
- **Command IDs (`@id`)**: Maps localized text directly to command identifiers (`tr_id`), allowing UI elements to query translations via stable identifiers rather than raw English text strings `[crates/ui-egui/src/i18n/ru.tsv:1-4](), [crates/ui-egui/src/i18n/zh-CN.tsv:181-191]()`.
- **Plural Rules (`@plural`)**: Defines grammatical pluralization variations (e.g., English `one|other` versus Slavic or East Asian rules) `[crates/ui-egui/src/i18n/ru.tsv:1-5](), [crates/ui-egui/src/i18n/zh-CN.tsv:178-180]()`.
- **Message Templates (`@msg`)**: Handles status and error formatting templates (`message`, `msg`) containing dynamic placeholders like `{version}`, `{n}`, `{done}`, and `{total}` `[crates/ui-egui/src/i18n/ru.tsv:1-6]()`.

Product names (such as "ArtCraft Launcher", "Craft App Suite"), third-party brand names ("GitHub", "Discord"), individual application IDs (`photocraft`, `vectorcraft`), and keyboard shortcut cap names (`Shift`, `Alt`, `Ctrl`, `Cmd`, `Esc`) are intentionally left untranslated or mapped explicitly per locale guidelines `[crates/ui-egui/src/i18n/ru.tsv:13-19](), [crates/ui-egui/src/i18n/zh-CN.tsv:3-6]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Locale (zh-CN, ru, fr)"]
        B["TSV Catalog Files"]
    end

    subgraph "CodeEntitySpace"
        C["i18n Engine Parser"]
        D["HashMap<String, String> Lookup"]
        E["Macro Expansion (tl! / tn)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: `[crates/ui-egui/src/i18n/ru.tsv:1-20](), [crates/ui-egui/src/i18n/zh-CN.tsv:1-7]()`

---

## 2. Adding and Integrating a New Language

Adding a new localized language to ArtCraft Launcher involves creating a structured TSV catalog and registering it within the UI crate initialization pipeline. 

1. **Create the Catalog File**: Add a new ISO-compliant TSV file under the localization directory (e.g., `crates/ui-egui/src/i18n/<locale-code>.tsv`).
2. **Define Metadata & Headers**: Insert comment headers outlining the locale name, plural forms, and clean-room translation rules.
3. **Populate Translations**: Provide translations for standard strings, contextual tags, and `@id` bindings, ensuring all formatting placeholders (e.g., `{name}`, `{v}`, `{ago}`) are preserved verbatim.
4. **Register in Rust Code**: Expose and include the new `.tsv` asset via the workspace's static asset compilation hooks so the runtime locale switcher recognizes the language code.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant TSV as "NewLocaleTSV"
    participant Engine as "i18nEngine"
    participant UI as "egui UI Layer"

    Dev->>TSV: "Create <locale>.tsv with context/source/translation"
    TSV->>Engine: "Include file contents via compile-time macro"
    Engine->>Engine: "Parse tab-separated lines & validate placeholders"
    UI->>Engine: "Request localized string for current Lang enum"
    Engine-->>UI: "Return translated string or fallback to English"
```

Sources: `[crates/ui-egui/src/i18n/ru.tsv:1-20](), [crates/ui-egui/src/i18n/zh-CN.tsv:1-7](), [crates/ui-egui/src/i18n/pt-BR.tsv:1-8]()`

---

## 3. CJK System Font Resolution

Non-Latin rendering for East Asian languages (Simplified/Traditional Chinese, Japanese, and Korean) requires native font fallback mapping. Because embedding complete CJK font files would excessively inflate binary sizes across WASM and desktop builds, ArtCraft Launcher resolves system-installed CJK typography dynamically.

- **System Font Detection**: The UI checks available platform fonts to locate standard typefaces such as `PingFang`, `Microsoft YaHei`, `Noto Sans CJK`, or `Meiryo` `[crates/ui-egui/src/i18n/zh-CN.tsv:3-6](), [crates/ui-egui/src/i18n/ja.tsv:21-23]()`.
- **Graceful Degradation**: If a system lacks native CJK font coverage (common on minimal Linux headless environments or specific container images), the launcher safely falls back to standard English rendering for the affected elements rather than rendering unresolvable glyph blocks (tofu) `[crates/ui-egui/src/i18n/ja.tsv:21-23]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["East Asian Locale (zh-CN, ja, ko)"]
    end

    subgraph "CodeEntitySpace"
        B["egui Context FontDefinitions"]
        C["Platform System Font Query"]
        D["CJK Fallback Priority List"]
        E["Galley Text Layout & Rendering"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: `[crates/ui-egui/src/i18n/zh-CN.tsv:3-6](), [crates/ui-egui/src/i18n/ja.tsv:21-23]()`

---

## 4. Font Coverage Guarantees

To maintain high visual fidelity across all supported platforms (Windows, macOS, Linux, and WebAssembly), the UI font system enforces strict coverage rules:

- **Latin & Symbol Baseline**: Essential UI icons, ASCII symbols, and numeric characters are bound to embedded high-performance vector fonts.
- **Dynamic Glyphs**: Complex scripts rely on system font chaining to inherit operating system rendering optimizations, subpixel antialiasing, and native font hinting.
- **Placeholder Safety**: Translation parsers validate that runtime string interpolation parameters (e.g., `{count}`, `{version}`) match expected template tokens to prevent formatting panics during rendering.

Sources: `[crates/ui-egui/src/i18n/ru.tsv:15-20](), [crates/ui-egui/src/i18n/zh-CN.tsv:1-7]()`

---

