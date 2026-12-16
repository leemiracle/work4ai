<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · page 4 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- css/layout.css
- css/reset.css
- css/widgets.css
- gfx/icons/up.svg

</details>



This document provides a comprehensive overview of the user interface system in AfterWriting Labs. It covers the UI architecture, layout structure, component hierarchy, theming capabilities, and responsive design features. For information about specific UI components used in plugins, see [Components and Widgets](#4.2).

## UI Architecture Overview

AfterWriting Labs implements a modular UI architecture organized around a central content area with a circular navigation menu. The UI is designed to be responsive and plugin-friendly, allowing different features to be accessed through a consistent interface.

```mermaid
graph TD
    subgraph "UI Hierarchy"
        app["App Container (.app)"]
        main["Main Container (.main)"]
        logo["Logo (.logo)"]
        menu["Menu (.menu)"]
        content["Content Area (.content)"]
        footer["Footer (.main-footer)"]
        
        app --> main
        main --> logo
        main --> menu
        main --> content
        main --> footer
        
        menu --> menuItems["Menu Items (.menu-item)"]
        
        content --> topBar["Top Bar (.top-bar)"]
        content --> pluginContents["Plugin Contents (.plugin-contents)"]
        
        topBar --> quickMenu["Quick Menu Items (.quick-menu-item)"]
        topBar --> contentActions["Content Actions (.content-action)"]
        
        pluginContents --> pluginContent["Plugin Content (.plugin-content)"]
    end
```

Sources: [css/layout.css:60-71](), [css/layout.css:72-91](), [css/layout.css:102-106](), [css/layout.css:160-170](), [css/layout.css:172-181](), [css/layout.css:184-188](), [css/layout.css:233-242]()

## Layout Structure

The UI layout is built using a structured CSS system that defines consistent positioning and styling across the application.

### Main Containers

- **App Container (`.app`)**: Root container for the entire application
- **Main Container (`.main`)**: Contains all visible UI elements
- **Content Area (`.content`)**: The main white area that displays plugin content
  - Has a default width of 800px but can be expanded to full width
  - Contains the top menu bar and plugin content

### Navigation Elements

- **Logo (`.logo`)**: The "afterwriting" logo displayed at the top
  - Uses a custom 'Day Roman' font
- **Menu (`.menu`)**: Contains circular menu items for main navigation
  - Menu items show text labels on hover
- **Top Bar (`.top-bar`)**: Contains quick menu items and content actions
  - **Quick Menu Items**: Small colored squares for quick navigation
  - **Content Actions**: Controls for expanding or closing the content area

### Plugin Content

- **Plugin Contents (`.plugin-contents`)**: Container for all plugin UI
- **Plugin Content (`.plugin-content`)**: Individual plugin UI containers

```mermaid
graph TD
    subgraph "Content Structure"
        content["Content Area (.content)"]
        topBar["Top Bar (.top-bar)"]
        plugins["Plugin Contents (.plugin-contents)"]
        
        content --> topBar
        content --> plugins
        
        topBar --> quickItems["Quick Menu Items"]
        topBar --> actions["Content Actions"]
        
        plugins --> editor["Editor Plugin UI"]
        plugins --> stats["Stats Plugin UI"]
        plugins --> preview["PDF Preview Plugin UI"]
        plugins --> io["IO Plugin UI"]
        plugins --> settings["Settings Plugin UI"]
    end
```

Sources: [css/layout.css:160-170](), [css/layout.css:172-181](), [css/layout.css:184-188](), [css/layout.css:189-213](), [css/layout.css:216-230]()

## Theme System

AfterWriting Labs implements a theme system with two main themes:

1. **Light Theme (Default)**: Light background with dark text
2. **Night Mode**: Dark background with light gray text

The theme implementation uses CSS classes to modify the appearance of UI elements:

```mermaid
graph TD
    subgraph "Theme System"
        themeToggle["Theme Toggle"]
        lightTheme["Light Theme (Default)"]
        nightMode["Night Mode (.night-mode)"]
        
        themeToggle -->|"Toggle"| lightTheme
        themeToggle -->|"Toggle"| nightMode
        
        lightTheme --> lightBg["White Background"]
        lightTheme --> darkText["Dark Text"]
        lightTheme --> lightControls["Light Form Controls"]
        
        nightMode --> darkBg["Black Background (.content)"]
        nightMode --> grayText["Gray Text (#7f7f7f)"]
        nightMode --> darkControls["Dark Form Controls"]
    end
```

Sources: [css/layout.css:335-342](), [css/widgets.css:256-267]()

## Responsive Design

The UI is designed to be responsive, with specialized styles for small screens (device width ≤ 800px):

```mermaid
graph TD
    subgraph "Responsive Design"
        viewport["Viewport Size"]
        desktop["Desktop Layout (>800px)"]
        mobile["Mobile Layout (≤800px)"]
        
        viewport -->|">800px"| desktop
        viewport -->|"≤800px"| mobile
        
        desktop --> desktopFeatures["- 800px content width
- Visible logo
- Full menu
- Standard typography"]
        
        mobile --> mobileFeatures["- Full width content
- Hidden logo
- Simplified menu
- Larger typography
- Hidden quick menu
- Simplified content actions"]
    end
```

Key responsive features:
- Content area expands to full width on small screens
- Logo is hidden on small screens
- Menu behavior is simplified on small screens
- Typography is scaled up for better readability
- Quick menu items are hidden
- Content action buttons are repositioned

Sources: [css/layout.css:245-316](), [css/widgets.css:176-190]()

## UI Components

The UI system includes various reusable components and styling conventions:

### Typography

- Defined font styles for headings, paragraphs, emphasis, and links
- Base font: Georgia, serif at 16px size with 1.5em line height
- Custom 'Day Roman' font for the logo and specific elements

### Interactive Elements

- **Menu Items**: Circular buttons with hover effects
- **Content Actions**: Small circular buttons for expanding/closing content
- **Quick Menu Items**: Small colored squares for navigation
- **Info Icons**: Clickable information icons that reveal additional details
- **Tooltips**: Small popup elements with contextual information

### Visual Indicators

- **Loading Animation**: Rotation animation for indicating background processes
- **Error Messages**: Styled error messages with red dashed borders
- **In-Progress State**: Reduced opacity for elements in a loading state

Sources: [css/widgets.css:1-49](), [css/layout.css:11-17](), [css/widgets.css:84-92](), [css/widgets.css:94-118](), [css/widgets.css:213-254]()

## Integration with Plugin System

The UI closely integrates with the plugin architecture, where each plugin provides its own UI components that are rendered within the main content area:

```mermaid
graph TD
    subgraph "UI-Plugin Integration"
        pluginSystem["Plugin System"]
        uiContainer["Plugin Contents Container"]
        
        pluginSystem --> editorPlugin["Editor Plugin"]
        pluginSystem --> statsPlugin["Stats Plugin"]
        pluginSystem --> previewPlugin["Preview Plugin"]
        pluginSystem --> ioPlugin["IO Plugin"]
        pluginSystem --> settingsPlugin["Settings Plugin"]
        
        editorPlugin --> uiContainer
        statsPlugin --> uiContainer
        previewPlugin --> uiContainer
        ioPlugin --> uiContainer
        settingsPlugin --> uiContainer
    end
```

When users navigate between plugins:
1. The UI system shows/hides the appropriate plugin content
2. Each plugin maintains its own state and UI elements
3. The content area adapts to the specific needs of each plugin

Sources: [css/layout.css:172-181]()

## CSS Architecture

The CSS is organized into three main files:

1. **reset.css**: Normalizes browser defaults for consistent rendering
2. **layout.css**: Defines the structure, positioning, and responsive behavior
3. **widgets.css**: Defines reusable UI components and typography

This separation allows for better maintainability and clearer organization of styling concerns.

Sources: [css/reset.css:1-32](), [css/layout.css:1-343](), [css/widgets.css:1-267]()

## CSS Implementation Details

### Scrollbar Styling

Custom scrollbar styling is implemented for WebKit-based browsers:
- 12px width
- Light gray track
- Dark gray thumb that darkens on hover

### Media Queries

Media queries are used to adjust the layout for different screen sizes:
```css
@media (max-device-width: 800px) {
    /* Mobile-specific styles */
}
```

### Animation

CSS animations are used for interactive elements and loading indicators:
- Defined using @keyframes rules
- Applied with vendor prefixes for cross-browser compatibility

Sources: [css/layout.css:318-333](), [css/layout.css:245-316](), [css/widgets.css:213-254]()

---

