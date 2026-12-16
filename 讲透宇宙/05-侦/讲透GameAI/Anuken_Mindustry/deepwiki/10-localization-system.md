<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 10 Localization System · fetched 2026-11-12 -->

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle_be.properties
- core/assets/bundles/bundle_da.properties
- core/assets/bundles/bundle_de.properties
- core/assets/bundles/bundle_es.properties
- core/assets/bundles/bundle_et.properties
- core/assets/bundles/bundle_eu.properties
- core/assets/bundles/bundle_fil.properties
- core/assets/bundles/bundle_fr.properties
- core/assets/bundles/bundle_hu.properties
- core/assets/bundles/bundle_id_ID.properties
- core/assets/bundles/bundle_ko.properties
- core/assets/bundles/bundle_lt.properties
- core/assets/bundles/bundle_nl_BE.properties
- core/assets/bundles/bundle_pl.properties
- core/assets/bundles/bundle_pt_BR.properties
- core/assets/bundles/bundle_pt_PT.properties
- core/assets/bundles/bundle_ru.properties
- core/assets/bundles/bundle_sv.properties
- core/assets/bundles/bundle_tk.properties
- core/assets/bundles/bundle_uk_UA.properties
- core/assets/bundles/bundle_vi.properties
- core/assets/bundles/bundle_zh_CN.properties
- core/assets/bundles/bundle_zh_TW.properties

</details>



This document covers the internationalization (i18n) system in Mindustry, which supports 30+ languages through a bundle-based localization architecture. The system uses `.properties` files with hierarchical keys, supports rich text formatting, and provides runtime string interpolation.

For information about UI text display and rendering, see [User Interface](#11). For mod content localization, see [Content Extensions and Parsing](#9.2).

---

## Bundle File Architecture

Mindustry's localization system is built on Java's `.properties` file format, with bundles stored in `core/assets/bundles/`. Each language has a dedicated bundle file following the naming convention `bundle_<locale>.properties`.

```mermaid
graph TB
    subgraph "Bundle Storage [core/assets/bundles/]"
        Default["bundle.properties\n(English default)"]
        Russian["bundle_ru.properties"]
        Korean["bundle_ko.properties"]
        Chinese["bundle_zh_CN.properties"]
        Spanish["bundle_es.properties"]
        Other["... 25+ more languages"]
    end
    
    subgraph "Bundle Structure"
        KeyValue["Key-Value Pairs"]
        Hierarchy["Hierarchical Keys\n(prefix.category.item)"]
        Placeholders["Format Placeholders\n({0}, {1}, ...)"]
        RichText["Rich Text Tags\n([accent], [royal], ...)"]
    end
    
    subgraph "Runtime System [Arc/libGDX]"
        LocaleManager["LocaleManager"]
        I18NBundle["I18NBundle\n(com.badlogic.gdx.utils.I18NBundle)"]
        KeyResolver["Key Resolution"]
        Formatter["String Formatting"]
    end
    
    Default --> LocaleManager
    Russian --> LocaleManager
    Korean --> LocaleManager
    Chinese --> LocaleManager
    Spanish --> LocaleManager
    Other --> LocaleManager
    
    LocaleManager --> I18NBundle
    I18NBundle --> KeyResolver
    KeyResolver --> Formatter
    
    KeyValue --> I18NBundle
    Hierarchy --> KeyResolver
    Placeholders --> Formatter
    RichText --> Formatter
```

For details on how bundles are loaded and managed at runtime, see [Bundle Architecture and Key Hierarchy](#10.1).

**Sources:** [core/assets/bundles/bundle_ru.properties:1-30](), [core/assets/bundles/bundle_ko.properties:1-30](), [core/assets/bundles/bundle_zh_CN.properties:1-30](), [core/assets/bundles/bundle_es.properties:1-30]()

---

## Bundle File Format

Each bundle file uses the Java `.properties` format with key-value pairs separated by `=`. Keys are hierarchical identifiers, and values are the localized text strings.

### Basic Key-Value Structure

| Key | Value | Purpose |
|-----|-------|---------|
| `credits.text` | Translated author credits | Main credits display [bundle_ru.properties:1]() |
| `credits` | "Credits" (localized) | Button/menu label [bundle_ru.properties:2]() |
| `gameover` | "Game Over" (localized) | End game message [bundle_ru.properties:23]() |
| `highscore` | "[accent]New high score!" | Achievement notification [bundle_ru.properties:27]() |

### Example Bundle Entries

```properties
# Simple strings
credits = Credits
quit = Quit
close = Close

# Strings with formatting placeholders
screenshot = Screenshot saved to {0}
wave = [accent]Wave {0}
players = {0} players

# Strings with rich text markup
coreattack = < Core is under attack! >
gameover.pvp = [accent]{0}[] team is victorious!
highscore = [accent]New high score!
```

**Sources:** [core/assets/bundles/bundle_ru.properties:1-100](), [core/assets/bundles/bundle_ko.properties:1-100]()

---

## Hierarchical Key Namespace

Bundle keys follow a hierarchical namespace structure with dot-separated components. This organizes translations by feature area and makes key discovery easier.

```mermaid
graph LR
    subgraph "Top-Level Categories"
        Root["Bundle Root"]
        Mods["mods.*"]
        Server["server.*"]
        Schematic["schematic.*"]
        Save["save.*"]
        Editor["editor.*"]
    end
    
    subgraph "mods.* Hierarchy"
        ModsBrowser["mods.browser"]
        ModsBrowserSelected["mods.browser.selected"]
        ModsBrowserAdd["mods.browser.add"]
        ModsGithub["mods.github.open"]
    end
    
    subgraph "schematic.* Hierarchy"
        SchematicAdd["schematic.add"]
        SchematicTags["schematic.tags"]
        SchematicEdit["schematic.edittags"]
    end
    
    Root --> Mods
    Root --> Server
    Root --> Schematic
    Root --> Save
    Root --> Editor
    
    Mods --> ModsBrowser
    Mods --> ModsGithub
    ModsBrowser --> ModsBrowserSelected
    ModsBrowser --> ModsBrowserAdd
    
    Schematic --> SchematicAdd
    Schematic --> SchematicTags
    Schematic --> SchematicEdit
```

**Common Key Prefixes:**

| Prefix | Purpose | Example Keys |
|--------|---------|--------------|
| `mods.*` | Mod system UI and messages | `mods.browser`, `mods.guide`, `mod.enabled` [bundle_ru.properties:47,144,159]() |
| `schematic.*` | Blueprint system | `schematic.add`, `schematic.tags`, `schematic.edittags` [bundle_ru.properties:69,81,82]() |
| `load.*` | Asset loading status | `load.sound`, `load.map`, `load.content` [bundle_ru.properties:32-35]() |
| `be.*` | Bleeding Edge (Beta) updates | `be.update`, `be.check`, `be.updating` [bundle_ru.properties:40,42,45]() |

For details on the full namespace, see [Bundle Architecture and Key Hierarchy](#10.1).

**Sources:** [core/assets/bundles/bundle_ru.properties:40-197](), [core/assets/bundles/bundle_ko.properties:40-197]()

---

## String Formatting System

The localization system supports placeholder interpolation and rich text markup.

### Placeholder Interpolation

Placeholders use the format `{N}` where N is a zero-indexed integer. These are replaced with arguments at runtime via `I18NBundle.format()`.

| Bundle Entry | Runtime Usage | Result |
|--------------|-------------------|--------|
| `screenshot = Screenshot saved to {0}` | `format("screenshot", path)` | "Screenshot saved to /path" [bundle_ru.properties:20]() |
| `gameover.pvp = [accent]{0}[] team won!` | `format("gameover.pvp", team)` | "[accent]Alpha[] team won!" [bundle_ru.properties:25]() |
| `schematic.info = {0}x{1}, {2} blocks` | `format("schematic.info", w, h, b)` | "10x10, 50 blocks" [bundle_ru.properties:79]() |

### Rich Text Markup

Bundle values support inline markup tags for text styling, processed by the `Scene2D` font rendering system.

**Common Rich Text Tags:**

| Tag | Effect | Example Usage |
|-----|--------|---------------|
| `[accent]..[]` | Accent color (orange) | `[accent]New record![]` [bundle_ru.properties:27]() |
| `[royal]..[]` | Royal purple | `[royal]Anuken[]` [bundle_ru.properties:1]() |
| `[scarlet]..[]` | Scarlet red (errors) | `[scarlet]Schematics disabled[]` [bundle_ru.properties:80]() |
| `[lightgray]..[]` | Light gray (secondary) | `[lightgray]Nothing found[]` [bundle_ru.properties:117]() |

**Sources:** [core/assets/bundles/bundle_ru.properties:1-120](), [core/assets/bundles/bundle_ko.properties:1-120]()

---

## Supported Languages

Mindustry supports 30+ languages. Each language has a dedicated bundle file with its ISO locale code.

| Language | Bundle File | ISO Code |
|----------|------------|-------------|
| English (Default) | `bundle.properties` | - |
| Russian | `bundle_ru.properties` | ru |
| Korean | `bundle_ko.properties` | ko |
| Chinese (Simplified) | `bundle_zh_CN.properties` | zh_CN |
| Spanish | `bundle_es.properties` | es |
| French | `bundle_fr.properties` | fr |
| German | `bundle_de.properties` | de |
| Polish | `bundle_pl.properties` | pl |
| Vietnamese | `bundle_vi.properties` | vi |
| Portuguese (Brazil) | `bundle_pt_BR.properties` | pt_BR |

**Sources:** [core/assets/bundles/bundle_ru.properties](), [core/assets/bundles/bundle_ko.properties](), [core/assets/bundles/bundle_zh_CN.properties](), [core/assets/bundles/bundle_es.properties](), [core/assets/bundles/bundle_fr.properties](), [core/assets/bundles/bundle_de.properties](), [core/assets/bundles/bundle_pl.properties](), [core/assets/bundles/bundle_vi.properties](), [core/assets/bundles/bundle_pt_BR.properties]()

---

