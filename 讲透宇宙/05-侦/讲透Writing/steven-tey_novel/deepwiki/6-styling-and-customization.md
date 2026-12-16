<!-- source: DeepWiki mcp.deepwiki.com · repo steven-tey/novel · page 6 Styling and Customization · fetched 2026-11-12 -->

# Styling and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/web/styles/globals.css
- apps/web/styles/prosemirror.css
- packages/headless/src/components/editor-bubble-item.tsx

</details>



This page describes the styling architecture of the Novel editor and explains how to customize its appearance. The styling system leverages Tailwind CSS for utility-based styling while providing a set of CSS variables for theming and component-specific styling.

For information about extending the editor with custom functionality, see [Custom Extensions](#5.3).

## Styling Architecture

Novel uses a layered approach to styling, combining Tailwind CSS utilities with custom CSS variables and ProseMirror-specific styles.

```mermaid
flowchart TD
    subgraph "Styling Layers"
        A["Tailwind CSS Base"]
        B["CSS Variables"]
        C["ProseMirror Styles"]
        D["Component-Specific Styles"]
        
        A --> B
        B --> C
        B --> D
    end
    
    subgraph "Applied To"
        E["Editor Root"]
        F["Editor Content"]
        G["Editor Bubble"]
        H["Command Menu"]
        
        C --> E
        C --> F
        D --> G
        D --> H
    end
```

Sources: [apps/web/styles/globals.css](), [apps/web/styles/prosemirror.css]()

### CSS Variables for Theming

Novel defines a comprehensive set of CSS variables that control the color scheme, spacing, and other visual aspects of the editor. These variables support both light and dark themes by default.

```mermaid
classDiagram
    class "CSS Variables" {
        --background
        --foreground
        --card
        --card-foreground
        --popover
        --popover-foreground
        --primary
        --primary-foreground
        --secondary
        --secondary-foreground
        --muted
        --muted-foreground
        --accent
        --accent-foreground
        --destructive
        --destructive-foreground
        --border
        --input
        --ring
        --radius
    }
    
    class "Highlight Variables" {
        --novel-highlight-default
        --novel-highlight-purple
        --novel-highlight-red
        --novel-highlight-yellow
        --novel-highlight-blue
        --novel-highlight-green
        --novel-highlight-orange
        --novel-highlight-pink
        --novel-highlight-gray
    }
    
    "CSS Variables" -- "Highlight Variables" : includes
```

These CSS variables are defined in the global stylesheet and can be customized to match your application's design system.

Sources: [apps/web/styles/globals.css:5-86]()

## Tailwind CSS Integration

Novel is built with Tailwind CSS, a utility-first CSS framework. The integration allows for consistent styling across the editor components and easy customization.

### Base Configuration

The base Tailwind configuration is imported at the top of the global stylesheet:

```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

This sets up the foundation for all styling in the application, including the editor.

Sources: [apps/web/styles/globals.css:1-3]()

### Theme Extension

The theme is extended through CSS variables defined in the `:root` selector for light mode and the `.dark` selector for dark mode. These variables are referenced throughout the application to ensure consistent styling.

Example of how light/dark mode variables are defined:

```css
:root {
  --background: 0 0% 100%;
  --foreground: 222.2 84% 4.9%;
  /* More variables... */
  --novel-highlight-blue: #c1ecf9;
}

.dark {
  --background: 222.2 84% 4.9%;
  --foreground: 210 40% 98%;
  /* More variables... */
  --novel-highlight-blue: #1a3d5c;
}
```

Sources: [apps/web/styles/globals.css:5-86]()

## ProseMirror-Specific Styling

Novel is built on top of ProseMirror and Tiptap, which require specific styles to function properly. These styles are defined in a dedicated CSS file and affect the appearance of the editor content.

### Basic Editor Styling

The core ProseMirror editor container has basic styling applied:

```css
.ProseMirror {
  @apply p-12 px-8 sm:px-12;
}
```

This uses Tailwind's `@apply` directive to apply padding to the editor container.

Sources: [apps/web/styles/prosemirror.css:1-3]()

### Placeholder Text

Novel provides custom styling for placeholder text in empty editor blocks:

```css
.ProseMirror .is-editor-empty:first-child::before {
  content: attr(data-placeholder);
  float: left;
  color: hsl(var(--muted-foreground));
  pointer-events: none;
  height: 0;
}
```

This style displays placeholder text when the editor is empty, using the color defined by the `--muted-foreground` CSS variable.

Sources: [apps/web/styles/prosemirror.css:5-18]()

## Customizing Editor Elements

Novel provides custom styling for various editor elements that can be customized to match your application's design.

### Images

Images in the editor have hover and selection states styled:

```css
.ProseMirror img {
  transition: filter 0.1s ease-in-out;
  
  &:hover {
    cursor: pointer;
    filter: brightness(90%);
  }
  
  &.ProseMirror-selectednode {
    outline: 3px solid #5abbf7;
    filter: brightness(90%);
  }
}
```

Sources: [apps/web/styles/prosemirror.css:22-34]()

### Task Lists

Task lists have custom checkbox styling:

```css
ul[data-type="taskList"] li > label input[type="checkbox"] {
  -webkit-appearance: none;
  appearance: none;
  background-color: hsl(var(--background));
  margin: 0;
  cursor: pointer;
  /* More styles... */
}
```

Sources: [apps/web/styles/prosemirror.css:62-116]()

### Drag Handle

The drag handle for moving blocks has custom styling:

```css
.drag-handle {
  position: fixed;
  opacity: 1;
  transition: opacity ease-in 0.2s;
  border-radius: 0.25rem;
  /* More styles... */
}
```

Sources: [apps/web/styles/prosemirror.css:131-166]()

## Component Customization

Novel provides a component-based architecture that allows for customization of editor UI elements through React props and composition.

```mermaid
flowchart TD
    subgraph "Editor Components"
        A["EditorRoot"]
        B["EditorContent"]
        C["EditorBubble"]
        D["EditorBubbleItem"]
        
        A --> B
        A --> C
        C --> D
    end
    
    subgraph "Styling Methods"
        E["Props (className)"]
        F["CSS Variables"]
        G["Direct CSS Overrides"]
        H["Component Composition"]
        
        E --> A
        E --> B
        E --> C
        E --> D
        F --> A
        G --> B
        H --> C
    end
```

The `EditorBubbleItem` component, for example, allows you to customize the appearance and behavior of menu items in the floating toolbar:

```tsx
<EditorBubbleItem 
  asChild 
  onSelect={(editor) => editor.chain().focus().toggleBold().run()}
  className="custom-style"
>
  <button>Bold</button>
</EditorBubbleItem>
```

Sources: [packages/headless/src/components/editor-bubble-item.tsx]()

## How to Customize the Editor

Here's a practical guide for customizing the Novel editor's appearance:

### 1. Customizing Colors and Theme

To customize the editor's color scheme, modify the CSS variables in your global stylesheet:

```css
:root {
  /* Customize light theme variables */
  --primary: 222.2 47.4% 11.2%;
  --novel-highlight-blue: #d1f1fa;
}

.dark {
  /* Customize dark theme variables */
  --primary: 210 40% 98%;
  --novel-highlight-blue: #1a3d5c;
}
```

### 2. Customizing Editor Elements

To customize specific editor elements, add CSS overrides for the ProseMirror classes:

```css
/* Custom image styles */
.ProseMirror img {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* Custom link styles */
.ProseMirror a {
  color: hsl(var(--primary));
  text-decoration: underline;
}
```

### 3. Responsive Styling

Novel includes responsive styling out of the box. For example, the drag handle is hidden on smaller screens:

```css
.drag-handle {
  /* ... */
  @media screen and (max-width: 600px) {
    display: none;
    pointer-events: none;
  }
}
```

Sources: [apps/web/styles/prosemirror.css:162-165]()

## Integration with Application Styles

When integrating Novel into your application, ensure your global styles don't conflict with the editor styles. One approach is to scope your application styles to avoid affecting the editor content:

```css
/* Scope styles to your app container */
.my-app:not(.ProseMirror) {
  /* Your application styles */
}
```

Alternatively, you can customize the editor styles to match your application:

```css
/* Customize editor to match app */
.ProseMirror {
  font-family: your-app-font;
  color: your-app-text-color;
}
```

Sources: [apps/web/styles/prosemirror.css](), [apps/web/styles/globals.css]()

By following these guidelines, you can create a fully customized editor experience that integrates seamlessly with your application's design system.

---

