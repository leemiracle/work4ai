<!-- source: DeepWiki mcp.deepwiki.com · repo dnSpyEx/dnSpy · page 8 Theming System · fetched 2026-11-16 -->

# Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnSpy/dnSpy.Contracts.DnSpy/Images/DsImageStrings.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/DsImageStrings.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Images/DsImages.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/DsImages.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Images/DsImagesAttribute.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/DsImagesAttribute.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNameKeys.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNameKeys.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNames.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNames.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs](dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs)
- [dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs](dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs)
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationFormatDefinitions.cs](dnSpy/dnSpy/Text/Classification/ThemeClassificationFormatDefinitions.cs)
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs](dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs)
- [dnSpy/dnSpy/Themes/ColorInfos.cs](dnSpy/dnSpy/Themes/ColorInfos.cs)
- [dnSpy/dnSpy/Themes/blue.dntheme](dnSpy/dnSpy/Themes/blue.dntheme)
- [dnSpy/dnSpy/Themes/dark.dntheme](dnSpy/dnSpy/Themes/dark.dntheme)
- [dnSpy/dnSpy/Themes/hc.dntheme](dnSpy/dnSpy/Themes/hc.dntheme)
- [dnSpy/dnSpy/Themes/light.dntheme](dnSpy/dnSpy/Themes/light.dntheme)

</details>



## Overview

The dnSpy Theming System provides a comprehensive framework for customizing the visual appearance of the application. It controls the colors and styles of all UI elements, text rendering, and syntax highlighting throughout the application. This document describes the architecture of the theming system, its components, and how themes are defined and applied.

Sources:
- [dnSpy/dnSpy/Themes/dark.dntheme:1-3]()
- [dnSpy/dnSpy/Themes/blue.dntheme:1-3]()
- [dnSpy/dnSpy/Themes/light.dntheme:1-3]()

## Theme File Format

Themes in dnSpy are defined using XML files with the `.dntheme` extension. Each theme file contains a root `<theme>` element with metadata attributes and a collection of color definitions.

```xml
<theme guid="64EFBB2C-0ACA-467C-8389-9FA350376F3F" name="dark" menu-name="_Dark" order="200" is-dark="true" is-high-contrast="false">
    <colors>
        <color name="defaulttext" fg="#DCDCDC" bg="#1E1E1E" />
        <color name="operator" fg="#B4B4B4" />
        <!-- Many more color definitions -->
    </colors>
</theme>
```

### Theme Attributes

| Attribute | Description |
| --------- | ----------- |
| `guid` | Unique identifier for the theme |
| `name` | Internal name of the theme |
| `menu-name` | Display name in menus (with optional underscore for access key) |
| `order` | Ordering value for menu display |
| `is-dark` | Boolean indicating if theme is dark (affects contrast calculations) |
| `is-high-contrast` | Boolean indicating if theme is high-contrast |

### Color Definition

Each color is defined with a `<color>` element that has a `name` attribute matching one of the predefined color types, and attributes defining its appearance:

| Attribute | Description |
| --------- | ----------- |
| `fg` | Foreground color (hexadecimal format) |
| `bg` | Background color (hexadecimal format) |
| `bold` | Whether text should be bold (true/false) |
| `italics` | Whether text should be italic (true/false) |

Sources:
- [dnSpy/dnSpy/Themes/dark.dntheme:1-10]()
- [dnSpy/dnSpy/Themes/blue.dntheme:1-10]()
- [dnSpy/dnSpy/Themes/light.dntheme:1-10]()
- [dnSpy/dnSpy/Themes/hc.dntheme:1-10]()

## Theme System Architecture

The theming system consists of several interconnected components that work together to define and apply visual styles.

### Theme System Architecture Diagram

```mermaid
graph TD
    A["Theme Definitions<br>(.dntheme files)"] --> B["ThemeService"]
    B --> C["ColorInfos<br>Default Colors"]
    B --> D["Application UI"]
    B --> E["Text Editor"]
    
    F["ColorType Enum"] --> B
    G["TextColor Enum"] --> E
    H["ThemeClassificationTypeNames"] --> E
    I["ThemeClassificationTypeService"] --> E
    
    J["Theme Selection UI"] --> B
```

Sources:
- [dnSpy/dnSpy/Themes/ColorInfos.cs:24-25]()
- [dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs:20-25]()
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs:28-32]()

## Color Type System

dnSpy defines colors using a hierarchical system of enumerations and constants that organize the colors by their purpose.

### Color Type Hierarchy

```mermaid
graph TD
    A["ColorType Enum<br>(All color types)"] --> B["Text Colors<br>(0x00004000-range)"]
    A --> C["UI Colors<br>(0x00100000-range)"]
    
    B --> D["TextColor Enum<br>(Mirrors text color types)"]
    
    D --> E["ThemeClassificationTypeNames<br>(String constants)"]
    E --> F["ThemeClassificationFormatDefinitions<br>(Editor Classifications)"]
```

Sources:
- [dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs:24-57]()
- [dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs:26-52]()
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNames.cs:24-83]()

### Color Categories

The color types defined in the system are broadly categorized into:

1.  **Text and Syntax Highlighting Colors**:
    *   Programming language elements (keywords, comments, strings)
    *   Type system elements (classes, methods, properties)
    *   Assembly elements (namespaces, modules)
    *   Editor elements (line numbers, selection)

2.  **UI Element Colors**:
    *   Window backgrounds and borders
    *   Button and control states
    *   Menu items and toolbars
    *   Dialog elements
    *   System colors (used for WPF element styling)

Sources:
- [dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs:27-346]()
- [dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs:30-351]()

## Built-in Themes

dnSpy comes with four built-in themes:

| Theme Name | Description | GUID |
| :--------- | :---------- | :--- |
| Dark | Dark theme (black/gray) | `64EFBB2C-0ACA-467C-8389-9FA350376F3F` |
| Blue | Blue-tinted light theme | `61AA341E-281D-4154-985F-C81E9269034B` |
| Light | Standard light theme | `B3D71E74-C353-4206-9AD1-05847BE95CBE` |
| High Contrast | Accessibility theme | `D0EA082A-BF0D-439F-B396-547C29D97E37` |

### Theme Color Mapping

```mermaid
flowchart TD
    A["Theme File<br>(.dntheme)"] --> B["Color Definition<br>name='keyword' fg='#569CD6'"]
    B --> C["ColorType Enum<br>ColorType.Keyword"]
    C --> D["TextColor Enum<br>TextColor.Keyword"]
    D --> E["ThemeClassificationTypeName<br>'Theme-Keyword'"]
    E --> F["Text Classification<br>Applied in Editor"]
```

Sources:
- [dnSpy/dnSpy/Themes/dark.dntheme:1-3]()
- [dnSpy/dnSpy/Themes/blue.dntheme:1-3]()
- [dnSpy/dnSpy/Themes/light.dntheme:1-3]()
- [dnSpy/dnSpy/Themes/hc.dntheme:1-3]()

## Text Classification System

The text classification system maps color types to classification types used by the text editor to apply syntax highlighting.

### Text Classification Architecture

```mermaid
graph TD
    A["TextColor Enum"] --> B["BoxedTextColor<br>Static Class"]
    A --> C["ThemeClassificationTypeService"]
    D["ThemeClassificationTypeNames"] --> C
    C --> E["IClassificationType[]<br>Array of Classification Types"]
    E --> F["Editor Text Formatting"]
    
    G["ThemeClassificationFormatDefinitions"] --> H["IClassificationTypeRegistryService"]
    H --> C
```

The `ThemeClassificationTypeService` is responsible for mapping from `TextColor` values to classification types that are used by the text editor.
The `ThemeClassificationFormatDefinitions` class defines the WPF classification format definitions, which are exported via MEF. These definitions link the `ThemeClassificationTypeNames` (string constants) to actual `IClassificationType` objects managed by the `IClassificationTypeRegistryService`. The `ThemeClassificationTypeService` then uses this registry to retrieve the appropriate `IClassificationType` for each `TextColor` enum member.

Sources:
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs:28-35]()
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationFormatDefinitions.cs:29-63]()
- [dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs:358-404]()

## Color Info and Default Colors

Default colors for UI elements are defined in the `ColorInfos` class. These are used when a theme doesn't explicitly define a color for a particular element.

### Default Color Definition Example

```csharp
internal static readonly ColorInfo[] RootColorInfos = new ColorInfo[] {
    new BrushColorInfo(ColorType.SelectedText, "Selected text") {
        DefaultBackground = "#FF3399FF",
    },
    new BrushColorInfo(ColorType.InactiveSelectedText, "Inactive Selected text") {
        DefaultBackground = "#FFBFCDDB",
    },
    // Many more default color definitions
};
```

The `ColorInfos.RootColorInfos` array [dnSpy/dnSpy/Themes/ColorInfos.cs:25-25]() contains `ColorInfo` objects, each representing a specific UI element or text classification. These objects store a `ColorType` enum value, a descriptive name, and default foreground/background colors. For some system colors, `BackgroundResourceKey` and `ForegroundResourceKey` properties are used to link to WPF system resource keys, allowing for dynamic updates based on OS theme settings.

Sources:
- [dnSpy/dnSpy/Themes/ColorInfos.cs:25-35]()

## Creating Custom Themes

Custom themes can be created by:

1.  Creating a copy of an existing `.dntheme` file
2.  Modifying the `guid`, `name`, and other attributes
3.  Changing color definitions as desired
4.  Placing the file in the dnSpy themes directory

A theme file doesn't need to define all possible colors. Any colors not explicitly defined will use either:
-   The default color from the `ColorInfos` class
-   System default colors for certain elements

### Theme Definition Files

The complete set of colors that can be themed is extensive, with hundreds of different elements that can be customized. Each theme file typically contains between 300-600 color definitions covering:

1.  Syntax highlighting for multiple languages
2.  UI elements in different states
3.  Debug and editor features
4.  System control colors

Sources:
- [dnSpy/dnSpy/Themes/dark.dntheme:1-321]()
- [dnSpy/dnSpy/Themes/blue.dntheme:1-321]()
- [dnSpy/dnSpy/Themes/light.dntheme:1-326]()
- [dnSpy/dnSpy/Themes/hc.dntheme:1-189]()

## Theme Application Process

When a theme is applied, the following process occurs:

1.  The theme file is loaded and parsed.
2.  Color definitions are mapped to `ColorType` enum values.
3.  UI elements are updated with new colors from the theme.
4.  Text classification types are updated with new colors.
5.  The editor refreshes its display with the new colors.

Sources:
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs:33-290]()

## Conclusion

The dnSpy theming system provides a flexible and comprehensive way to customize the appearance of the application. With hundreds of customizable elements and support for different theme types (dark, light, high contrast), it allows for both aesthetic preferences and accessibility needs.

---

