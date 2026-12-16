<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 10 Resource Management and Localization · fetched 2026-11-16 -->

# Resource Management and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/Properties/Resources.Designer.cs](UE Explorer/Properties/Resources.Designer.cs)
- [UE Explorer/Properties/Resources.nl.resx](UE Explorer/Properties/Resources.nl.resx)
- [UE Explorer/Properties/Resources.resx](UE Explorer/Properties/Resources.resx)

</details>



## Purpose and Scope

This document describes the resource management and localization system used throughout UE Explorer. The system manages all user-facing strings, images, and other assets, providing support for multiple languages through .NET's standard resource framework.

For information about application configuration and settings management, see [Configuration System](#7).

## Overview

UE Explorer uses .NET's ResX-based resource management system to centralize all user-facing content. The system provides:

- **Centralized string management** - All UI text, messages, and labels are stored in resource files
- **Multi-language support** - Culture-specific resource files enable localization (currently English and Dutch)
- **Type-safe access** - Auto-generated strongly-typed class provides compile-time safety
- **Binary resource storage** - Icons and images are referenced through the resource system

The resource system is implemented in the `UEExplorer.Properties` namespace using three primary files:
- `Resources.resx` - Default English resources
- `Resources.nl.resx` - Dutch localization overrides
- `Resources.Designer.cs` - Auto-generated accessor class

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:1-913](), [UE Explorer/Properties/Resources.resx:1-422](), [UE Explorer/Properties/Resources.nl.resx:1-369]()

## Architecture

```mermaid
graph TB
    subgraph "Resource Definition"
        ResX["Resources.resx<br/>(Default English)"]
        ResXNL["Resources.nl.resx<br/>(Dutch Overrides)"]
    end
    
    subgraph "Build-Time Generation"
        Builder["StronglyTypedResourceBuilder"]
        Designer["Resources.Designer.cs<br/>(Auto-generated)"]
    end
    
    subgraph "Runtime Access Layer"
        ResourcesClass["Properties.Resources<br/>(Static Class)"]
        ResourceManager["System.Resources.ResourceManager"]
        CultureInfo["System.Globalization.CultureInfo"]
    end
    
    subgraph "Application Components"
        ProgramForm["ProgramForm"]
        PackageExplorer["UC_PackageExplorer"]
        OptionsUI["UC_Options"]
        HexViewer["HexViewerForm"]
        OtherUI["Other UI Components"]
    end
    
    ResX --> Builder
    ResXNL -.->|"Overrides for nl-NL"| Builder
    Builder -->|"Generates"| Designer
    Designer -->|"Defines"| ResourcesClass
    
    ResourcesClass --> ResourceManager
    ResourceManager --> CultureInfo
    
    CultureInfo -.->|"Selects"| ResX
    CultureInfo -.->|"Selects"| ResXNL
    
    ResourcesClass --> ProgramForm
    ResourcesClass --> PackageExplorer
    ResourcesClass --> OptionsUI
    ResourcesClass --> HexViewer
    ResourcesClass --> OtherUI
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:11-61](), [UE Explorer/Properties/Resources.resx:1-119]()

## Resource File Format

### ResX Structure

Resource files use the XML-based ResX format defined by Microsoft. Each resource entry contains:

| Element | Description |
|---------|-------------|
| `name` | Unique identifier for the resource |
| `value` | The actual string content or file reference |
| `comment` | Optional context information for translators |
| `type` | Data type for non-string resources |
| `mimetype` | Encoding format for binary resources |

Example string resource from [UE Explorer/Properties/Resources.resx:126-130]():

```xml
<data name="NEW_VERSION_AVAILABLE_MESSAGE" xml:space="preserve">
  <value>Clicking yes will bring you to the page with the latest version!
Your version: {0}
Latest version: {1}</value>
  <comment>Dialog description.</comment>
</data>
```

Example image resource from [UE Explorer/Properties/Resources.resx:133-135]():

```xml
<data name="History" type="System.Resources.ResXFileRef, System.Windows.Forms">
  <value>..\Resources\History.png;System.Drawing.Bitmap, ...</value>
</data>
```

**Sources:** [UE Explorer/Properties/Resources.resx:1-119]()

### Culture-Specific Resources

The Dutch localization file `Resources.nl.resx` follows the same structure but only contains entries that differ from the default English version. When the application runs with Dutch culture settings, the `ResourceManager` automatically selects Dutch strings where available and falls back to English for untranslated items.

Example from [UE Explorer/Properties/Resources.nl.resx:120-122]():

```xml
<data name="NAME_IS" xml:space="preserve">
  <value>Naam is {0}</value>
</data>
```

**Sources:** [UE Explorer/Properties/Resources.nl.resx:120-369]()

## Strongly-Typed Access

### Generated Resources Class

The `Resources.Designer.cs` file is automatically generated by Visual Studio's `StronglyTypedResourceBuilder` and should never be manually edited. The class structure is:

```mermaid
classDiagram
    class Resources {
        -static ResourceManager resourceMan
        -static CultureInfo resourceCulture
        +static ResourceManager ResourceManager$
        +static CultureInfo Culture$
        +static Bitmap Backwards$
        +static string CANNOT_IMPORT_BINARY_NOTEQUAL_LENGTH$
        +static string Error$
        ... (100+ properties)
    }
    
    class ResourceManager {
        +GetString(name, culture)
        +GetObject(name, culture)
    }
    
    class CultureInfo {
        +Name
        +CurrentUICulture
    }
    
    Resources --> ResourceManager : uses
    Resources --> CultureInfo : uses
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:22-60]()

### Property Accessors

Each resource is exposed as a static property. String resources return `string`, while image resources return `System.Drawing.Bitmap`. The accessor implementation from [UE Explorer/Properties/Resources.Designer.cs:76-80]():

```csharp
internal static string CANNOT_IMPORT_BINARY_NOTEQUAL_LENGTH {
    get {
        return ResourceManager.GetString("CANNOT_IMPORT_BINARY_NOTEQUAL_LENGTH", resourceCulture);
    }
}
```

For image resources from [UE Explorer/Properties/Resources.Designer.cs:66-71]():

```csharp
internal static System.Drawing.Bitmap Backwards {
    get {
        object obj = ResourceManager.GetObject("Backwards", resourceCulture);
        return ((System.Drawing.Bitmap)(obj));
    }
}
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:63-911]()

## Resource Categories

### String Resources

String resources are organized by functional category:

#### UI Labels and Titles

| Resource Key | Purpose | Example Usage |
|--------------|---------|---------------|
| `Homepage` | Tab title for homepage | Main window tab headers |
| `Options` | Settings tab title | Options dialog |
| `HexView_Offset` | Hex viewer column header | Hex viewer control |
| `Open_File` | File dialog title | File selection dialogs |

**Sources:** [UE Explorer/Properties/Resources.resx:290-293](), [UE Explorer/Properties/Resources.resx:210-212]()

#### Status Messages

Progress and operation status strings with format placeholders:

| Resource Key | Format | Example |
|--------------|--------|---------|
| `PACKAGE_LOADING` | Simple message | "Loading Package..." |
| `CONSTRUCTING_OBJECTS` | Simple message | "Constructing Objects..." |
| `DESERIALIZING_OBJECTS` | Simple message | "Deserializing Objects..." |
| `ProgramForm_LoadFile_Loading_file` | `{0}` = filename | "Loading file {0}..." |

**Sources:** [UE Explorer/Properties/Resources.resx:369-371](), [UE Explorer/Properties/Resources.resx:119-125]()

#### Error and Warning Messages

Messages for user notifications and dialogs:

| Resource Key | Format | Usage Context |
|--------------|--------|---------------|
| `PACKAGE_IS_COMPRESSED` | Multi-line | Package validation failure |
| `INVALID_NAME_INDEX` | `{0}` = index | Data validation error |
| `CLASS_ISNT_SUPPORTED` | `{0}` = class name | Decompilation limitation |
| `COULDNT_SAVE_EXCEPTION` | `{0}` = exception | File save error |

**Sources:** [UE Explorer/Properties/Resources.resx:312-318](), [UE Explorer/Properties/Resources.resx:177-179]()

#### Context Menu Items

Node action labels used in tree views and context menus:

| Resource Key | Display Text | Action |
|--------------|--------------|--------|
| `NodeItem_ViewScript` | "View Script" | Show decompiled UnrealScript |
| `NodeItem_ViewBuffer` | "View Buffer" | Open hex viewer |
| `NodeItem_ViewTokens` | "View Tokens" | Display bytecode tokens |
| `NodeItem_ViewDefaultProperties` | "View DefaultProperties" | Show property data |

**Sources:** [UE Explorer/Properties/Resources.resx:299-301](), [UE Explorer/Properties/Resources.resx:348-350]()

#### Dialog Messages

Confirmation and information dialogs with placeholders:

| Resource Key | Format | Dialog Type |
|--------------|--------|-------------|
| `NEW_VERSION_AVAILABLE_MESSAGE` | `{0}` = current, `{1}` = latest | Update notification |
| `EXPORTED_ALL_PACKAGE_CLASSES` | `{0}` = package, `{1}` = path | Export confirmation |
| `SAVE_QUESTION_WARNING` | Fixed text | Save confirmation |

**Sources:** [UE Explorer/Properties/Resources.resx:126-130](), [UE Explorer/Properties/Resources.resx:196-200]()

### Image Resources

Images are stored as file references and accessed as `System.Drawing.Bitmap` objects:

| Resource Key | File Path | Purpose |
|--------------|-----------|---------|
| `Backwards` | `Resources\Backwards.png` | Navigation button icon |
| `Forwards` | `Resources\Forwards.png` | Navigation button icon |
| `Copy` | `Resources\Copy.png` | Clipboard operation icon |
| `Paste` | `Resources\Paste.png` | Clipboard operation icon |
| `search` | `Resources\Search.png` | Search function icon |
| `History` | `Resources\History.png` | History navigation icon |
| `UE_ProgramLogo` | `UI\Main\ProgramLogo.png` | Application logo |

**Sources:** [UE Explorer/Properties/Resources.resx:133-135](), [UE Explorer/Properties/Resources.resx:171-173](), [UE Explorer/Properties/Resources.resx:253-255]()

## Usage Patterns

### Accessing String Resources

Components throughout the application access resources through the static `Resources` class:

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant Resources as "Properties.Resources"
    participant ResourceManager as "ResourceManager"
    participant ResX as "Resources.resx /<br/>Resources.nl.resx"
    
    UI->>Resources: PACKAGE_LOADING
    Resources->>ResourceManager: GetString("PACKAGE_LOADING", culture)
    ResourceManager->>ResX: Lookup key in culture-specific file
    ResX-->>ResourceManager: "Loading Package..." or "Pakket aan het laden..."
    ResourceManager-->>Resources: Localized string
    Resources-->>UI: Return value
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:39-47]()

### String Formatting

Many resources include format placeholders for dynamic content. The pattern is:

1. Retrieve the format string from resources
2. Use `string.Format` with runtime values

Example pattern:
```csharp
// Resource definition: "Loading file {0}..."
string message = string.Format(
    Resources.ProgramForm_LoadFile_Loading_file,
    filename
);
```

**Sources:** [UE Explorer/Properties/Resources.resx:262-265]()

### Image Resource Usage

Image resources are loaded as bitmaps for use in UI controls:

```csharp
// Example: Setting a button icon
button.Image = Resources.Copy;

// Example: Setting form icon
this.Icon = Icon.FromHandle(Resources.UE_ProgramLogo.GetHicon());
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:130-135]()

## Localization Support

### Culture Selection

The `Resources.Culture` property can be set to override the default culture selection:

```mermaid
graph LR
    Start["Application Start"] --> CheckCulture{"Culture<br/>Specified?"}
    CheckCulture -->|"Yes"| SetCulture["Resources.Culture<br/>= specified culture"]
    CheckCulture -->|"No"| UseCurrent["Use Thread.CurrentUICulture"]
    SetCulture --> ResourceManager["ResourceManager<br/>selects resources"]
    UseCurrent --> ResourceManager
    ResourceManager --> NLCheck{"nl-NL<br/>requested?"}
    NLCheck -->|"Yes"| LoadNL["Load Resources.nl.resx<br/>fallback to Resources.resx"]
    NLCheck -->|"No"| LoadDefault["Load Resources.resx"]
```

From [UE Explorer/Properties/Resources.Designer.cs:54-60]():

```csharp
internal static global::System.Globalization.CultureInfo Culture {
    get {
        return resourceCulture;
    }
    set {
        resourceCulture = value;
    }
}
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:49-61]()

### Supported Languages

| Culture Code | Language | Resource File | Coverage |
|-------------|----------|---------------|----------|
| (default) | English | `Resources.resx` | 100% (base) |
| `nl-NL` | Dutch | `Resources.nl.resx` | ~80% of strings |

The Dutch translation includes most user-facing strings but does not duplicate image resources or URLs that don't require translation.

**Sources:** [UE Explorer/Properties/Resources.nl.resx:1-369]()

### Translation Workflow

To add or update localized strings:

1. Add the English string to `Resources.resx` with a descriptive key name
2. Build the project to regenerate `Resources.Designer.cs`
3. Add translated entries to culture-specific `.resx` files (e.g., `Resources.nl.resx`)
4. Use the same key name in all resource files

Example comparison:

**English** [UE Explorer/Properties/Resources.resx:196-200]():
```xml
<data name="EXPORTED_ALL_PACKAGE_CLASSES" xml:space="preserve">
  <value>Exported all package classes of {0} to {1}

Click Yes if you want to go to the output directory!</value>
</data>
```

**Dutch** [UE Explorer/Properties/Resources.nl.resx:211-215]():
```xml
<data name="EXPORTED_ALL_PACKAGE_CLASSES" xml:space="preserve">
  <value>Alle klassen van {0} zijn naar {1} geëxporteerd.

Klik op ja als je nu naar deze map wilt gebracht worden!</value>
</data>
```

**Sources:** [UE Explorer/Properties/Resources.resx:196-200](), [UE Explorer/Properties/Resources.nl.resx:211-215]()

## Resource Organization

### Naming Conventions

Resource keys follow consistent naming patterns:

| Pattern | Example | Purpose |
|---------|---------|---------|
| `ACTION_DESCRIPTION` | `PACKAGE_LOADING` | Operation status messages |
| `ERROR_DESCRIPTION` | `INVALID_NAME_INDEX` | Error messages |
| `ComponentName_ContextDescription` | `HexView_Offset` | Component-specific labels |
| `NodeItem_ActionName` | `NodeItem_ViewScript` | Context menu actions |
| `DialogContext_TYPE` | `ExceptionDialog_THANKS` | Dialog messages |

**Sources:** [UE Explorer/Properties/Resources.resx:1-422]()

### Resource Key Mapping

```mermaid
graph TB
    subgraph "UI Components"
        PF["ProgramForm"]
        PE["UC_PackageExplorer"]
        HV["HexViewerForm"]
        Opt["UC_Options"]
    end
    
    subgraph "String Resources"
        PF_Strings["'ProgramForm_*'<br/>keys"]
        PE_Strings["'NodeItem_*'<br/>'PACKAGE_*'<br/>keys"]
        HV_Strings["'HexView_*'<br/>keys"]
        Gen_Strings["'SAVE_*'<br/>'ERROR_*'<br/>'SUCCESS'<br/>general keys"]
    end
    
    subgraph "Image Resources"
        Icons["'Backwards'<br/>'Forwards'<br/>'Copy'<br/>'Paste'<br/>'search'<br/>'History'"]
        Logo["'UE_ProgramLogo'"]
    end
    
    PF --> PF_Strings
    PF --> Gen_Strings
    PF --> Logo
    PE --> PE_Strings
    PE --> Gen_Strings
    HV --> HV_Strings
    HV --> Icons
    Opt --> Gen_Strings
```

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:63-911]()

## Adding New Resources

### Adding String Resources

1. Open `Resources.resx` in Visual Studio's resource editor or XML editor
2. Add a new `<data>` entry with unique key and value
3. Optionally add a `<comment>` for translator context
4. Save the file - `Resources.Designer.cs` will auto-regenerate
5. Add translations to culture-specific files if needed

Example addition:
```xml
<data name="MY_NEW_MESSAGE" xml:space="preserve">
  <value>This is a new message with parameter {0}</value>
  <comment>Shown when user performs action X</comment>
</data>
```

**Sources:** [UE Explorer/Properties/Resources.resx:1-422]()

### Adding Image Resources

1. Place the image file in an appropriate subdirectory (e.g., `Resources\` or `UI\Main\`)
2. Add to `Resources.resx` as a `ResXFileRef`:

```xml
<data name="MyIcon" type="System.Resources.ResXFileRef, System.Windows.Forms">
  <value>..\Resources\MyIcon.png;System.Drawing.Bitmap, ...</value>
</data>
```

3. The generated property will be:
```csharp
internal static System.Drawing.Bitmap MyIcon {
    get {
        object obj = ResourceManager.GetObject("MyIcon", resourceCulture);
        return ((System.Drawing.Bitmap)(obj));
    }
}
```

**Sources:** [UE Explorer/Properties/Resources.resx:133-135](), [UE Explorer/Properties/Resources.Designer.cs:66-71]()

## Best Practices

### Resource Management Guidelines

| Guideline | Rationale |
|-----------|-----------|
| Never modify `Resources.Designer.cs` directly | File is auto-generated and will be overwritten |
| Use descriptive, uppercase key names | Improves searchability and consistency |
| Include format placeholders (`{0}`, `{1}`) where needed | Enables dynamic message construction |
| Add translator comments to complex strings | Provides context for localization |
| Keep image resources separate from string resources | Different update cycles and localization needs |
| Test with non-default culture settings | Verifies fallback behavior |

**Sources:** [UE Explorer/Properties/Resources.Designer.cs:1-9]()

### Localization Considerations

When adding or modifying resources:

- Avoid embedding punctuation in format strings when possible
- Keep sentences complete rather than concatenating fragments
- Consider text expansion in translations (Dutch/German typically 30% longer)
- Use neutral language that works across cultures
- Document any cultural assumptions in comments

Example of proper formatting:
```xml
<!-- Good: Complete sentence with placeholder -->
<data name="FILE_SAVED">
  <value>File {0} has been saved successfully.</value>
</data>

<!-- Avoid: Concatenated fragments -->
<!-- Would require separate "File", "has been saved", "successfully" keys -->
```

**Sources:** [UE Explorer/Properties/Resources.resx:196-200](), [UE Explorer/Properties/Resources.nl.resx:211-215]()

---

