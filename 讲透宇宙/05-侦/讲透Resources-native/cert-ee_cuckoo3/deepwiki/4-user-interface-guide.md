<!-- source: DeepWiki mcp.deepwiki.com · repo cert-ee/cuckoo3 · page 4 User Interface Guide · fetched 2026-11-16 -->

# User Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/cuckoo/web/clientsrc/docs/ui-kit/list.md](web/cuckoo/web/clientsrc/docs/ui-kit/list.md)
- [web/cuckoo/web/clientsrc/docs/ui-kit/tab.md](web/cuckoo/web/clientsrc/docs/ui-kit/tab.md)
- [web/cuckoo/web/clientsrc/sass/_box.sass](web/cuckoo/web/clientsrc/sass/_box.sass)
- [web/cuckoo/web/clientsrc/sass/_column.sass](web/cuckoo/web/clientsrc/sass/_column.sass)
- [web/cuckoo/web/clientsrc/sass/_footer.sass](web/cuckoo/web/clientsrc/sass/_footer.sass)
- [web/cuckoo/web/clientsrc/sass/_form.sass](web/cuckoo/web/clientsrc/sass/_form.sass)
- [web/cuckoo/web/clientsrc/sass/_helpers.sass](web/cuckoo/web/clientsrc/sass/_helpers.sass)
- [web/cuckoo/web/clientsrc/sass/_list.sass](web/cuckoo/web/clientsrc/sass/_list.sass)
- [web/cuckoo/web/clientsrc/sass/_misc.sass](web/cuckoo/web/clientsrc/sass/_misc.sass)
- [web/cuckoo/web/clientsrc/sass/_navbar.sass](web/cuckoo/web/clientsrc/sass/_navbar.sass)
- [web/cuckoo/web/clientsrc/sass/_reset.sass](web/cuckoo/web/clientsrc/sass/_reset.sass)
- [web/cuckoo/web/clientsrc/sass/_section.sass](web/cuckoo/web/clientsrc/sass/_section.sass)
- [web/cuckoo/web/clientsrc/sass/_tab.sass](web/cuckoo/web/clientsrc/sass/_tab.sass)
- [web/cuckoo/web/clientsrc/sass/_table.sass](web/cuckoo/web/clientsrc/sass/_table.sass)
- [web/cuckoo/web/clientsrc/sass/_typography.sass](web/cuckoo/web/clientsrc/sass/_typography.sass)
- [web/cuckoo/web/static/css/ui.css](web/cuckoo/web/static/css/ui.css)
- [web/cuckoo/web/templates/partial/footer.html.jinja2](web/cuckoo/web/templates/partial/footer.html.jinja2)
- [web/cuckoo/web/templates/partial/navbar.html.jinja2](web/cuckoo/web/templates/partial/navbar.html.jinja2)
- [web/cuckoo/web/templates/submit/partial/tabbar.html.jinja2](web/cuckoo/web/templates/submit/partial/tabbar.html.jinja2)

</details>



This guide provides a comprehensive overview of Cuckoo3's web user interface, covering the overall design system, navigation structure, core UI components, and user interaction patterns. The interface is built on a custom CSS framework designed specifically for malware analysis workflows.

For specific workflow guidance, see [Dashboard and Statistics](#4.1), [Submitting Samples](#4.2), [Analysis Results](#4.3), and [Search and Discovery](#4.4). For backend API architecture details, see [Web Interface Architecture](#2.2).

## UI Architecture Overview

The Cuckoo3 web interface follows a modular component-based architecture with a custom CSS framework built using SASS. The system provides both light and dark themes with responsive design principles.

```mermaid
graph TB
    subgraph "Frontend Architecture"
        Templates["`Templates Layer
        • navbar.html.jinja2
        • footer.html.jinja2
        • partial templates`"]
        
        SASS["`SASS Framework
        • _ui.sass (main)
        • _table.sass
        • _form.sass
        • _button.sass`"]
        
        Components["`UI Components
        • .navbar system
        • .table with sorting
        • .form controls
        • .box containers`"]
    end
    
    subgraph "Navigation Structure"
        NavBar["`Navbar Links
        • Analyses/index
        • Dashboard
        • Compare/index
        • Submit/index`"]
        
        TabBars["`Tab Navigation
        • .tabbar containers
        • .tabbar-link elements
        • Active state management`"]
    end
    
    subgraph "Core UI Elements"
        Tables["`Data Tables
        • .table.has-striped-rows
        • .has-sort columns
        • Responsive layouts`"]
        
        Forms["`Form System
        • .field containers
        • .control wrappers
        • .input validation`"]
        
        Layout["`Layout System
        • .container sizing
        • .columns flexbox
        • .section spacing`"]
    end
    
    Templates --> Components
    SASS --> Components
    NavBar --> TabBars
    Components --> Tables
    Components --> Forms
    Components --> Layout
```

Sources: [web/cuckoo/web/static/css/ui.css:1-65516](), [web/cuckoo/web/templates/partial/navbar.html.jinja2:1-34](), [web/cuckoo/web/clientsrc/sass/_table.sass:1-239]()

## Navigation System

The primary navigation is implemented through the `.navbar` component with distinct sections for different functional areas.

### Main Navigation Structure

```mermaid
graph LR
    subgraph "Navbar Component Structure"
        Logo["`navbar-logo
        • Cuckoo3 branding
        • Logo image asset`"]
        
        Start["`navbar-start
        • Primary navigation
        • Analyses, Dashboard, Compare, Submit`"]
        
        End["`navbar-end
        • Secondary features
        • Search, Settings, Loader`"]
        
        Toggle["`navbar-toggle
        • Mobile hamburger menu
        • Responsive behavior`"]
    end
    
    subgraph "Navigation Routes"
        AnalysesRoute["`'Analyses/index'
        • Main analysis listing
        • Task management`"]
        
        DashboardRoute["`'Dashboard'
        • Statistics overview
        • System status`"]
        
        SubmitRoute["`'Submit/index'
        • File upload interface
        • Analysis configuration`"]
        
        SearchRoute["`'Search/index'
        • Analysis search
        • Filter capabilities`"]
    end
    
    Start --> AnalysesRoute
    Start --> DashboardRoute
    Start --> SubmitRoute
    End --> SearchRoute
```

The navbar uses a responsive design that collapses into a hamburger menu on mobile devices. The active page highlighting is controlled through the `active_page` template variable.

Sources: [web/cuckoo/web/templates/partial/navbar.html.jinja2:1-34](), [web/cuckoo/web/clientsrc/sass/_navbar.sass:1-101]()

## Core UI Components

### Table System

The table component provides sophisticated data display capabilities with sorting, theming, and responsive behavior:

```mermaid
graph TB
    subgraph "Table Component Classes"
        BaseTable["`table
        • Base table styling
        • Border collapse behavior`"]
        
        TableMods["`Table Modifiers
        • .has-border
        • .has-striped-rows
        • .has-sticky-header`"]
        
        CellTypes["`Cell Types
        • th.has-sort (sortable headers)
        • td.is-auto-width
        • td.has-ellipsis`"]
        
        SortStates["`Sort States
        • .has-sort.is-asc
        • .has-sort.is-desc
        • Unsorted state`"]
    end
    
    subgraph "Table Features"
        Responsive["`Responsive Design
        • Column auto-sizing
        • Mobile adaptations
        • Horizontal scrolling`"]
        
        Theming["`Theme Support
        • Light/dark mode
        • Row highlighting
        • Border adaptations`"]
        
        Interaction["`User Interaction
        • Click-to-sort
        • Row hover effects
        • Selection states`"]
    end
    
    BaseTable --> TableMods
    TableMods --> CellTypes
    CellTypes --> SortStates
    BaseTable --> Responsive
    BaseTable --> Theming
    CellTypes --> Interaction
```

Sources: [web/cuckoo/web/clientsrc/sass/_table.sass:1-239](), [web/cuckoo/web/static/css/ui.css:767-1578]()

### Form System

The form framework provides comprehensive input handling with validation and responsive layouts:

Key form classes include:
- `.field` - Form field container with margin and layout control
- `.control` - Input control wrapper with positioning and validation states  
- `.input` - Base input styling with focus states and theming
- `.label` - Form labels with consistent typography
- `.field.is-inline` - Inline form layouts using flexbox

Special form components:
- `.multi-toggle` - Radio button groups styled as toggle switches
- `.control.is-file` - File upload controls with custom styling
- `.control.has-addon` - Input fields with icon addons

Sources: [web/cuckoo/web/clientsrc/sass/_form.sass:1-240]()

### Layout System

The layout framework uses a flexbox-based column system:

- `.container` - Main content container with responsive width constraints
- `.columns` - Flexbox container for column layouts
- `.column` - Individual column with flexible sizing options
- `.section` - Content sections with consistent padding

Layout modifiers include sizing (`.is-auto`, `.is-fill`), alignment (`.is-vcenter`, `.is-center`), and responsive behavior.

Sources: [web/cuckoo/web/clientsrc/sass/_column.sass:1-72](), [web/cuckoo/web/static/css/ui.css:409-582]()

## Theme System

Cuckoo3 implements a comprehensive theming system supporting light, dark, and automatic modes based on system preferences.

### Theme Implementation

```mermaid
graph TB
    subgraph "Theme Classes"
        ThemeAuto["`is-theme-auto
        • System preference detection
        • Automatic switching`"]
        
        ThemeDark["`is-theme-dark
        • Forced dark mode
        • Manual selection`"]
        
        ThemeLight["`Default (no class)
        • Light mode styling
        • Default state`"]
    end
    
    subgraph "Theme Controls"
        Toggle["`dark-mode-toggle
        • Range input slider
        • Three position states
        • Cookie persistence`"]
        
        MediaQuery["`@media prefers-color-scheme
        • System detection
        • Automatic application`"]
    end
    
    subgraph "Component Theming"
        Colors["`Color Variables
        • $background-dark
        • $text-color-dark
        • $border-dark`"]
        
        Components["`Component Adaptation
        • Table row colors
        • Button states
        • Border colors`"]
    end
    
    Toggle --> ThemeAuto
    Toggle --> ThemeDark
    MediaQuery --> ThemeAuto
    ThemeAuto --> Colors
    ThemeDark --> Colors
    Colors --> Components
```

The theme toggle is implemented as a three-position range input located in the footer, allowing users to select between light, dark, and automatic modes. The selection is persisted via cookies.

Sources: [web/cuckoo/web/templates/partial/footer.html.jinja2:14-42](), [web/cuckoo/web/clientsrc/sass/_misc.sass:126-196]()

## Responsive Design

The interface adapts to different screen sizes using CSS media queries with a mobile breakpoint at 40rem (640px).

### Responsive Behaviors

- **Navigation**: Navbar collapses to hamburger menu on mobile
- **Tables**: Horizontal scrolling on narrow screens
- **Columns**: Stack vertically on mobile devices
- **Forms**: Full-width inputs and simplified layouts
- **Containers**: Adjusted padding and margins

The responsive system ensures usability across desktop, tablet, and mobile devices while maintaining the full feature set of the interface.

Sources: [web/cuckoo/web/clientsrc/sass/_navbar.sass:69-101](), [web/cuckoo/web/clientsrc/sass/_column.sass:65-72]()

## Key Interface Elements

### Tab Navigation

Secondary navigation within sections uses the `.tabbar` component:

```mermaid
graph LR
    subgraph "Tab Components"
        TabBar["`tabbar
        • Container for tabs
        • Bottom border styling`"]
        
        TabLink["`tabbar-link
        • Individual tab element
        • Active state indicator`"]
        
        TabButton["`tabbar-button
        • Action buttons in tabs
        • Right-aligned placement`"]
    end
    
    subgraph "Tab States"
        Active["`is-active
        • Blue bottom border
        • Bold font weight`"]
        
        Responsive["`is-rs-static
        • Hide inactive on mobile
        • Show only active tab`"]
    end
    
    TabBar --> TabLink
    TabBar --> TabButton
    TabLink --> Active
    TabBar --> Responsive
```

Sources: [web/cuckoo/web/templates/submit/partial/tabbar.html.jinja2:1-18](), [web/cuckoo/web/clientsrc/sass/_tab.sass:1-100]()

### Data Display Components

- **Box containers** (`.box`) - Content areas with consistent padding and theming
- **Lists** (`.list`) - Various list styles including tree views and horizontal layouts  
- **Tags** - Label elements for categorization and status indication
- **Banners** - Alert and notification areas with color coding

### Interactive Elements

- **Buttons** - Multiple styles including `.is-blue`, `.is-red`, and `.is-beveled` variants
- **Popovers** - Contextual overlays for additional information
- **Loaders** - Progress indicators for asynchronous operations

The interface maintains consistency through the shared design system while providing specialized components for malware analysis workflows.

Sources: [web/cuckoo/web/clientsrc/sass/_box.sass:1-154](), [web/cuckoo/web/clientsrc/sass/_list.sass:1-216](), [web/cuckoo/web/static/css/ui.css:589-729]()

---

