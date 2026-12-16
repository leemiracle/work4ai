<!-- source: DeepWiki mcp.deepwiki.com · repo lmparppei/Beat · page 9 Localization · fetched 2026-11-12 -->

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Beat/fi.lproj/MainMenu.strings
- Beat/sl.lproj/MainMenu.strings
- Beat/sv.lproj/MainMenu.strings
- en.lproj/Localizable.strings
- fi.lproj/Localizable.strings
- sl.lproj/Localizable.strings
- sv.lproj/Localizable.strings

</details>



## Purpose and Scope

This document describes Beat's localization system, which provides multi-language support for the application UI. It covers the structure of localization files, key naming conventions, supported languages, and how localized strings are organized and accessed throughout the codebase. For information about document settings and export configuration, see [Document Settings and Export Configuration](#2.3). For cross-platform UI considerations, see [Cross-Platform Compatibility](#8).

---

## Supported Languages

Beat currently supports four languages, each with its own `.lproj` directory containing localized string resources:

| Language | Code | Directory | Completeness |
|----------|------|-----------|--------------|
| English | `en` | `en.lproj/` | 100% (base) |
| Finnish | `fi` | `fi.lproj/` | ~80% |
| Swedish | `sv` | `sv.lproj/` | ~75% |
| Slovenian | `sl` | `sl.lproj/` | ~65% |

English serves as the fallback language when translations are missing in other languages. The application uses the system's standard localization API (`NSLocalizedString`) to automatically select the appropriate language based on user preferences.

**Sources:** [en.lproj/Localizable.strings:1-349](), [fi.lproj/Localizable.strings:1-299](), [sv.lproj/Localizable.strings:1-480](), [sl.lproj/Localizable.strings:1-290]()

---

## Localization File Structure

Beat's localization follows the standard macOS/iOS pattern with `.lproj` directories and `.strings` files:

```mermaid
graph TB
    App["Beat Application"]
    
    subgraph "Language Resources"
        EnLproj["en.lproj/"]
        FiLproj["fi.lproj/"]
        SvLproj["sv.lproj/"]
        SlLproj["sl.lproj/"]
    end
    
    subgraph "String Files"
        EnStrings["Localizable.strings<br/>General UI strings"]
        EnMenu["MainMenu.strings<br/>Menu item strings"]
        FiStrings["Localizable.strings"]
        FiMenu["MainMenu.strings"]
        SvStrings["Localizable.strings"]
        SvMenu["MainMenu.strings"]
        SlStrings["Localizable.strings"]
        SlMenu["MainMenu.strings"]
    end
    
    App --> EnLproj
    App --> FiLproj
    App --> SvLproj
    App --> SlLproj
    
    EnLproj --> EnStrings
    EnLproj --> EnMenu
    FiLproj --> FiStrings
    FiLproj --> FiMenu
    SvLproj --> SvStrings
    SvLproj --> SvMenu
    SlLproj --> SlStrings
    SlLproj --> SlMenu
```

**File Types:**

1. **`Localizable.strings`**: Contains general application strings (alerts, labels, buttons, tooltips)
2. **`MainMenu.strings`**: Contains XIB-generated menu item localizations, with keys matching Interface Builder object IDs

**Sources:** [en.lproj/Localizable.strings:1-10](), [Beat/fi.lproj/MainMenu.strings:1-10]()

---

## Key Naming Conventions

Localization keys follow a hierarchical dot-notation pattern that groups related strings by context and component:

```mermaid
graph LR
    Root["Localization Key"]
    
    Category["Category/Component<br/>(prefix)"]
    Item["Specific Item<br/>(suffix)"]
    
    Root --> Category
    Root --> Item
    
    subgraph "Examples"
        Ex1["'general.yes'<br/>Category: general<br/>Item: yes"]
        Ex2["'statisticsPanel.title'<br/>Category: statisticsPanel<br/>Item: title"]
        Ex3["'export.printSceneNumbers'<br/>Category: export<br/>Item: printSceneNumbers"]
    end
    
    Category -.-> Ex1
    Category -.-> Ex2
    Category -.-> Ex3
```

### Common Prefixes

| Prefix | Purpose | Example Keys |
|--------|---------|--------------|
| `general.*` | Universal UI elements | `general.yes`, `general.cancel`, `general.OK` |
| `plugins.*` | Plugin system UI | `plugins.library`, `plugins.installed`, `plugins.download` |
| `editor.*` | Editor-specific actions | `editor.setSceneNumber`, `editor.goToSceneNumber` |
| `export.*` | Export options | `export.prefix`, `export.includeRevisions` |
| `import.*` | Import operations | `import.prefix` |
| `statisticsPanel.*` | Statistics view | `statisticsPanel.title`, `statisticsPanel.averageSceneLength` |
| `revisions.*` | Revision tracking | `revisions.commitPrompt.title`, `revision.1` |
| `templates.*` | Template names/descriptions | `templates.tutorial.title`, `templates.novel.description` |
| `color.*` | Color names | `color.red`, `color.blue`, `color.none` |
| `gender.*` | Gender categories | `gender.man`, `gender.woman.plural` |
| `tag.*` | Production tags | `tag.cast`, `tag.prop`, `tag.vfx` |
| `documentSettings.*` | Document preferences | `documentSettings.style`, `documentSettings.pageSize` |

**Sources:** [en.lproj/Localizable.strings:10-25](), [en.lproj/Localizable.strings:26-49](), [en.lproj/Localizable.strings:70-89](), [en.lproj/Localizable.strings:294-306]()

---

## String Categories

### General UI Strings

Common UI elements shared across the application:

| Key | English | Usage |
|-----|---------|-------|
| `general.yes` | "Yes" | Dialog confirmations |
| `general.no` | "No" | Dialog rejections |
| `general.OK` | "OK" | Default accept button |
| `general.cancel` | "Cancel" | Default cancel button |
| `general.undo` | "Undo" | Undo action |
| `general.redo` | "Redo" | Redo action |
| `general.close` | "Close" | Close window/dialog |
| `general.untitled` | "Untitled" | Default document name |

**Sources:** [en.lproj/Localizable.strings:10-25]()

### Plugin System Strings

Strings related to the plugin library and management:

```
"plugins.library" = "Plugin Library";
"plugins.installed" = "Installed";
"plugins.download" = "Download";
"plugins.update" = "Update";
"plugins.compatibilityWarning" = "<b>Warning</b>: This plugin might not be compatible...";
"plugins.libraryWelcome" = "<p>A selection of official plugins for Beat...</p>";
```

Note: Some plugin strings contain HTML markup for rich text formatting in web views.

**Sources:** [en.lproj/Localizable.strings:42-52]()

### Element Type Strings

Fountain element types for UI display:

```
"type.heading" = "Scene Heading";
"type.action" = "Action";
"type.character" = "Character Cue";
"type.dialogue" = "Dialogue";
"type.transition" = "Transition";
"type.lyrics" = "Lyrics";
```

**Sources:** [en.lproj/Localizable.strings:276-289]()

### Gender Categories

Used in character statistics and analysis:

```
"gender.man" = "Man";
"gender.woman" = "Woman";
"gender.other" = "Other";
"gender.unspecified" = "Unspecified";

"gender.man.plural" = "Men";
"gender.woman.plural" = "Women";
```

**Sources:** [en.lproj/Localizable.strings:57-65]()

### Production Tag Types

Categories for tagging screenplay elements:

```
"tag.cast" = "Cast";
"tag.prop" = "Props";
"tag.costume" = "Costume";
"tag.makeup" = "Makeup";
"tag.vfx" = "VFX";
"tag.sfx" = "Special effects";
"tag.music" = "Music";
"tag.animal" = "Animal";
"tag.extras" = "Extras";
"tag.vehicle" = "Vehicle";
```

**Sources:** [en.lproj/Localizable.strings:294-303]()

### Color Names

Localized color names for scene/character highlighting:

```
"color.red" = "Red";
"color.green" = "Green";
"color.blue" = "Blue";
"color.pink" = "Pink";
"color.yellow" = "Yellow";
"color.orange" = "Orange";
```

**Sources:** [en.lproj/Localizable.strings:101-116]()

### Revision Generation Labels

Revision levels displayed in UI:

```
"revision.1" = "First";
"revision.2" = "Second";
"revision.3" = "Third";
...
"revision.8" = "Eighth";
```

**Sources:** [en.lproj/Localizable.strings:118-125]()

---

## Menu Localization

Menu items are localized separately in `MainMenu.strings` files, which are generated from Interface Builder XIB files. These use object IDs as keys:

```
/* Class = "NSMenuItem"; title = "Print..."; ObjectID = "30L-NJ-b29"; */
"30L-NJ-b29.title" = "Tulosta…";

/* Class = "NSMenuItem"; title = "Save As…"; ObjectID = "Bw7-FT-i3A"; */
"Bw7-FT-i3A.title" = "Tallenna nimellä…";
```

The comments include the original English title and Interface Builder class for reference.

**Sources:** [Beat/fi.lproj/MainMenu.strings:29-30](), [Beat/fi.lproj/MainMenu.strings:121-122]()

---

## Localization Lookup Flow

The following diagram shows how the application retrieves localized strings at runtime:

```mermaid
flowchart TD
    CodeCall["Code calls<br/>NSLocalizedString(@'key', nil)"]
    
    GetLocale["Get user's preferred language<br/>from system settings"]
    
    LookupLproj["Look in language.lproj/<br/>Localizable.strings"]
    
    FindKey{"Key exists<br/>in file?"}
    
    ReturnLocalized["Return localized string<br/>from language.lproj"]
    
    FallbackEn["Fallback to en.lproj/<br/>Localizable.strings"]
    
    ReturnKey["Return key itself<br/>(no translation found)"]
    
    CodeCall --> GetLocale
    GetLocale --> LookupLproj
    LookupLproj --> FindKey
    FindKey -->|Yes| ReturnLocalized
    FindKey -->|No| FallbackEn
    FallbackEn --> ReturnKey
```

### Example Code Usage

In the codebase, localized strings are accessed using the standard `NSLocalizedString` macro:

```objective-c
// Simple string lookup
NSString *yesText = NSLocalizedString(@"general.yes", nil);

// String with comment for translators
NSString *warning = NSLocalizedString(@"plugins.compatibilityWarning", 
                                     @"Warning shown when plugin may be incompatible");

// Usage in alert
NSAlert *alert = [[NSAlert alloc] init];
alert.messageText = NSLocalizedString(@"language.alert", nil);
alert.informativeText = NSLocalizedString(@"language.informative", nil);
[alert addButtonWithTitle:NSLocalizedString(@"general.OK", nil)];
```

For menu items defined in XIB files, Interface Builder automatically generates `MainMenu.strings` entries that localize the title properties using the object ID as the key.

**Sources:** [en.lproj/Localizable.strings:36-37]()

---

## Key Organization by Feature Area

```mermaid
graph TB
    subgraph "Core UI"
        General["general.*<br/>yes, no, cancel, OK"]
        Launch["launch.*<br/>newDocument.subtitle<br/>tutorial.subtitle"]
    end
    
    subgraph "Editor Features"
        Editor["editor.*<br/>setSceneNumber<br/>goToSceneNumber"]
        Force["force.*<br/>character, heading, action"]
        Mode["mode.*<br/>taggingMode, reviewMode"]
    end
    
    subgraph "Document Management"
        Export["export.*<br/>prefix, includeRevisions"]
        Import["import.*<br/>prefix"]
        Backup["backup.*<br/>revertToSaved, backupVault"]
    end
    
    subgraph "Analysis Tools"
        Stats["statisticsPanel.*<br/>title, averageSceneLength"]
        CardView["cardView.*<br/>noScenes, print"]
        Timeline["timer.*<br/>start, reset"]
    end
    
    subgraph "Revision System"
        Revisions["revisions.*<br/>commitPrompt.title"]
        RevisionMode["revisionMode.*<br/>reviseLine, clearSelection"]
        RevisionNums["revision.1 through revision.8"]
    end
    
    subgraph "Content Types"
        Types["type.*<br/>heading, action, dialogue"]
        Colors["color.*<br/>red, blue, green"]
        Gender["gender.*<br/>man, woman, other"]
        Tags["tag.*<br/>cast, prop, vfx"]
    end
    
    subgraph "Templates"
        Templates["templates.*<br/>tutorial.title<br/>novel.description"]
    end
    
    subgraph "Extensions"
        Plugins["plugins.*<br/>library, installed, update"]
    end
```

**Sources:** [en.lproj/Localizable.strings:10-349]()

---

## Template and Tutorial Localization

Templates and tutorials have structured localization with title and description pairs:

```
"templates.tutorial.title" = "Tutorial";
"templates.tutorial.description" = "Quickstart guide to Beat!";

"templates.outliningTutorial.title" = "Outlining Tutorial";
"templates.outliningTutorial.description" = "Learn more advanced outlining tricks";

"templates.comicBook.title" = "Comic Book";
"templates.comicBook.description" = "A simple comic book template";

"templates.novel.title" = "Novel";
"templates.novel.description" = "Bare-bones novel template";
```

These appear in the template selector UI and help users choose appropriate starting points for different types of writing.

**Sources:** [en.lproj/Localizable.strings:169-191]()

---

## Export and Print Settings

Export-related strings control option labels in export dialogs:

```
"export.includeInvisibleElements" = "Include Invisible Elements";
"export.printSections" = "Sections";
"export.printSynopsis" = "Synopsis";
"export.printNotes" = "Notes";
"export.printSceneNumbers" = "Scene Numbers";
"export.includeRevisions" = "Include Revision Markers";
"export.highlightRevisions" = "Highlight Revisions";
"export.highlightRevisions.none" = "None";
"export.highlightRevisions.text" = "Text Color";
"export.highlightRevisions.background" = "Background Color";
```

These strings appear in `BeatPrintDialog` and export view controllers to configure PDF generation and printing options.

**Sources:** [en.lproj/Localizable.strings:203-346]()

---

## Document Settings Strings

Document-level settings have dedicated localization keys:

```
"documentSettings.title" = "Document Settings";
"documentSettings.style" = "Style";
"documentSettings.pageSize" = "Page Size";
"documentSettings.firstSceneNumber" = "First Scene Number";
"documentSettings.firstPageNumber" = "First Page Number";
"documentSettings.pageNumberingMode" = "Page Numbering Starts at...";

"pagination.pageNumberingMode.anyContent" = "Any Content";
"pagination.pageNumberingMode.firstScene" = "First Scene";
"pagination.pageNumberingMode.forcedPageBreak" = "First Forced Page Break";
```

These appear in document settings panels and are stored in `BeatDocumentSettings` objects.

**Sources:** [en.lproj/Localizable.strings:249-261]()

---

## Special String Formatting

### HTML in Strings

Some strings contain HTML markup for display in `WKWebView` components:

```
"plugins.compatibilityWarning" = "<b>Warning</b>: This plugin might not be compatible...";

"plugins.libraryWelcome" = "<p>A selection of official plugins for Beat...</p>\
   <p class='small gray'>Click on the folder icon to manually manage...</p>";
```

The plugin library UI (`BeatPluginLibraryView`) renders these strings with HTML formatting.

**Sources:** [en.lproj/Localizable.strings:49-52]()

### Multi-line Strings

Line breaks in strings are handled with escape sequences:

```
"timer.charactersTyped" = "characters\ntyped";
```

**Sources:** [en.lproj/Localizable.strings:164]()

---

## Language-Specific Considerations

### Finnish Localization

Finnish translations include language-specific grammar:

```
"statistics.lines" = "repliikkiä";  // lines (partitive case)
"statistics.scenes" = "kohtausta";   // scenes (partitive case)
```

**Sources:** [fi.lproj/Localizable.strings:59-60]()

### Swedish Localization

Swedish uses specific terminology for film/screenplay concepts:

```
"force.heading" = "Scenhuvud";        // Scene heading
"force.action" = "Scenbeskrivning";   // Action/scene description
"statisticsPanel.locations.interior" = "Interiör";
"statisticsPanel.locations.exterior" = "Exteriör";
```

**Sources:** [sv.lproj/Localizable.strings:87-88](), [sv.lproj/Localizable.strings:262-265]()

### Slovenian Localization

Slovenian includes dual number forms and specific screenplay terminology:

```
"force.heading" = "Naslov prizora";    // Scene heading
"gender.woman.plural" = "Ženske";      // Women (plural)
"statisticsPanel.locations.interior" = "Interier";
```

**Sources:** [sl.lproj/Localizable.strings:129](), [sl.lproj/Localizable.strings:59](), [sl.lproj/Localizable.strings:80]()

---

## Adding New Localizations

To add support for a new language:

1. **Create `.lproj` directory** named with the ISO 639-1 language code (e.g., `de.lproj` for German)

2. **Copy English base files:**
   - Copy `en.lproj/Localizable.strings` to `newlang.lproj/Localizable.strings`
   - Copy `Beat/en.lproj/MainMenu.strings` to `Beat/newlang.lproj/MainMenu.strings`

3. **Translate string values** (right side of equals sign), preserving:
   - Key names (left side)
   - Format specifiers (`%@`, `%d`, etc.) if present
   - HTML tags in plugin strings
   - Line breaks (`\n`)

4. **Update project file** to include new `.lproj` directories in build settings

5. **Test fallback behavior** - untranslated keys should fall back to English

### Translation Priority

Focus on these high-frequency strings first:

1. `general.*` - Used throughout the app
2. `editor.*` - Core editing functions
3. `type.*` - Element type names visible in UI
4. Menu items in `MainMenu.strings`
5. `export.*` and `print.*` - Export dialogs
6. `plugins.*` - Plugin system
7. `templates.*` - Template descriptions

**Sources:** [en.lproj/Localizable.strings:1-349](), [Beat/fi.lproj/MainMenu.strings:1-646]()

---

