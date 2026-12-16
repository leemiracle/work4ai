<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 6 Template System · fetched 2026-11-19 -->

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

The Template System manages all presentation layouts in Presenton, providing a flexible architecture for both built-in and user-defined custom templates. It handles template discovery, validation, compilation, caching, and rendering. This document covers the complete template lifecycle from definition to runtime rendering.

For information about how templates are used during AI-powered presentation generation, see [Presentation Generation](#5). For details on how slides are edited after generation, see [Presentation Editor](#7).

---

## Template System Architecture

The template system consists of four major subsystems: template discovery and loading, schema validation, runtime compilation (for custom templates), and slide rendering.

**Template System Component Diagram**

```mermaid
graph TB
    subgraph "Template Sources"
        BuiltInFiles["Built-in Templates<br/>presentation-templates/*/"]
        CustomDB["Custom Templates<br/>Database API"]
    end
    
    subgraph "LayoutContext Provider"
        LoadLayouts["loadLayouts()"]
        BuildData["buildData()"]
        LoadCustomLayouts["LoadCustomLayouts()"]
        
        LayoutCache["layoutCache<br/>Map<string, ComponentType>"]
        LayoutData["LayoutData<br/>layoutsById, layoutsByTemplateID, etc."]
    end
    
    subgraph "Compilation Pipeline"
        CompileCustom["compileCustomLayout()"]
        BabelTransform["Babel.transform()"]
        FunctionFactory["new Function()"]
    end
    
    subgraph "Rendering System"
        UseTemplateLayouts["useTemplateLayouts()"]
        GetLayout["getLayout()"]
        V1ContentRender["V1ContentRender Component"]
    end
    
    subgraph "UI Components"
        TemplatePreview["Template Preview Pages"]
        TemplateSelection["TemplateSelection"]
        NewSlide["NewSlide Dialog"]
    end
    
    BuiltInFiles --> LoadLayouts
    CustomDB --> LoadCustomLayouts
    
    LoadLayouts --> BuildData
    LoadLayouts --> LoadCustomLayouts
    
    BuildData --> LayoutData
    LoadCustomLayouts --> CompileCustom
    CompileCustom --> BabelTransform
    BabelTransform --> FunctionFactory
    FunctionFactory --> LayoutData
    
    BuildData --> LayoutCache
    FunctionFactory --> LayoutCache
    
    LayoutData --> UseTemplateLayouts
    LayoutCache --> GetLayout
    UseTemplateLayouts --> V1ContentRender
    GetLayout --> V1ContentRender
    
    LayoutData --> TemplatePreview
    LayoutData --> TemplateSelection
    LayoutData --> NewSlide
```

For details, see [Layout System Architecture](#6.1).

**Sources:** [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:15-17](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:12-13]()

---

## Built-in Templates

Built-in templates are static layouts stored within the codebase. They provide the foundational visual styles for presentations.

- **Storage**: Located in the `presentation-templates/` directory.
- **Discovery**: The system uses `getTemplatesByTemplateName` and the `templates` group constant to resolve built-in assets.
- **Structure**: Each template includes a React component and metadata defining the data it accepts.

For details, see [Built-in Template Library](#6.2).

**Sources:** [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:13-13](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:28-30]()

---

## Custom Template Creation

Users can create their own templates using HTML and Tailwind CSS. These are stored in the database and loaded dynamically.

- **Schema Definition**: Custom templates define their content structure using schemas retrieved via `useCustomTemplateDetails`.
- **Styling**: Tailwind CSS is used for styling; the system dynamically injects the Tailwind CDN via a script tag when custom templates are detected in `PdfMakerPage` or `GroupLayoutPreview`.
- **Management**: Users can delete and manage these via the `TemplateService.deleteCustomTemplate` interface.

For details, see [Custom Template Creation](#6.3).

**Sources:** [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:34-44](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:23-24](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:42-50](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:52-67]()

---

## Template Compilation

Because custom templates are stored as raw strings of code, they must be compiled at runtime to be executable by the browser.

- **Compilation State**: The UI tracks compilation progress, showing a "Compiling templates..." loader while processing custom layouts.
- **Dependency Injection**: The system ensures necessary environment scripts (like Tailwind) are present in the DOM before rendering compiled code.
- **Validation**: Runtime errors during custom template loading are caught and displayed as "Error loading template" alerts.

For details, see [Template Compilation](#6.4).

**Sources:** [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:71-81](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:84-98]()

---

## Template Preview

The preview system allows users to visualize how a template will look with sample data before applying it to a presentation.

- **Preview Page**: Accessible via the `GroupLayoutPreview` component at `/template-preview/[slug]`.
- **Dynamic Loading**: Fetches either static templates using `getTemplatesByTemplateName` or custom template details via the `useCustomTemplateDetails` hook based on the URL slug prefix.
- **Layout Management**: Provides controls for navigating back to the template gallery or deleting custom templates.

For details, see [Template Preview](#6.5).

**Sources:** [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:15-40](), [servers/nextjs/app/(presentation-generator)/template-preview/[slug]/page.tsx:137-185]()

---

## Slide Rendering

The final stage of the template system is rendering the slide content onto the screen or into a static format like PDF.

- **V1ContentRender**: The primary component responsible for rendering a slide's layout and content, used in both the editor and the `PdfMakerPage`.
- **Theme Application**: Supports dynamic theming in `applyTheme` by mapping CSS variables (e.g., `--primary-color`, `--background-color`) to the presentation's theme data.
- **Font Loading**: Uses `useFontLoader` to dynamically inject font stylesheets (Google Fonts or local) into the document head by creating `<style>` elements with `@import` rules.

**Theme Variable Mapping** [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:73-90]():

| CSS Variable | Theme Data Path |
|--------------|-----------------|
| `--primary-color` | `theme.data.colors['primary']` |
| `--background-color` | `theme.data.colors['background']` |
| `--card-color` | `theme.data.colors['card']` |
| `--primary-text` | `theme.data.colors['primary_text']` |
| `--graph-0` to `--graph-9` | `theme.data.colors['graph_N']` |

**Slide Rendering Flow**

```mermaid
sequenceDiagram
    participant P as "PdfMakerPage"
    participant T as "applyTheme"
    participant F as "useFontLoader"
    participant R as "V1ContentRender"

    P->>P: fetchUserSlides()
    P->>T: applyTheme(data.theme)
    T->>F: useFontLoader(fonts)
    F->>F: injectFonts() into document.head
    T->>T: element.style.setProperty(CSS_VARS)
    P->>R: <V1ContentRender slide={slide} />
```

For details, see [Slide Rendering](#6.6).

**Sources:** [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:68-102](), [servers/nextjs/app/(presentation-generator)/pdf-maker/PdfMakerPage.tsx:162-163](), [servers/nextjs/app/(presentation-generator)/hooks/useFontLoader.tsx:2-15]()

---

