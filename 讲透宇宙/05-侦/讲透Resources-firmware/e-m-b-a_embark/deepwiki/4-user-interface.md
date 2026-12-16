<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/embark · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/static/content/css/globalStyle.css](embark/static/content/css/globalStyle.css)
- [embark/static/content/css/individualReportDashboard.css](embark/static/content/css/individualReportDashboard.css)
- [embark/static/content/css/login.css](embark/static/content/css/login.css)
- [embark/static/content/css/mainDashboard.css](embark/static/content/css/mainDashboard.css)
- [embark/static/content/css/navigation.css](embark/static/content/css/navigation.css)
- [embark/static/scripts/accumulatedReports.js](embark/static/scripts/accumulatedReports.js)
- [embark/static/scripts/individualReportDashboard.js](embark/static/scripts/individualReportDashboard.js)
- [embark/templates/base.html](embark/templates/base.html)
- [embark/templates/dashboard/individualReportDashboard.html](embark/templates/dashboard/individualReportDashboard.html)
- [embark/templates/navigation.html](embark/templates/navigation.html)

</details>



The EMBArk User Interface provides a web-based frontend for firmware security analysis through Django templates, JavaScript components, and CSS styling. This document covers the frontend architecture including navigation, dashboard visualizations, template structure, and styling systems. For backend API endpoints that serve UI data, see [Core Systems](#3). For user authentication and permissions that control UI access, see [User Management and Security](#5).

## Navigation System

EMBArk uses a collapsible sidebar navigation system implemented in Django templates with responsive CSS styling. The navigation provides access to all major application areas including dashboards, file upload, worker management, and user settings.

### Navigation Structure

```mermaid
graph TB
    subgraph "Navigation Template"
        nav_html["`embark/templates/navigation.html`"]
        nav_css["`embark/static/content/css/navigation.css`"]
        nav_js["`embark/static/scripts/main.js`"]
    end
    
    subgraph "Navigation Items"
        dashboard["`Dashboard Link`<br/>embark-MainDashboard"]
        tracker["`Tracker Link`<br/>embark-tracker"] 
        uploader["`Uploader Dropdown`<br/>embark-uploader-home<br/>embark-uploader-manage-file"]
        porter["`Im-/Exporter Dropdown`<br/>embark-import-menu<br/>embark-export-menu"]
        progress["`Progress Link`<br/>embark-dashboard-service"]
        reports["`Reports Link`<br/>embark-ReportDashboard"]
        updater["`Updater Link`<br/>embark-updater-home"]
        workers["`Workers Link`<br/>embark-worker-main"]
        settings["`Settings Link`<br/>embark-settings-main"]
        account["`My Account Dropdown`<br/>embark-user-main<br/>embark-password-change<br/>embark-acc-delete"]
    end
    
    subgraph "Navigation Behavior"
        toggle["`navToggle() function`"]
        active_state["`#navigation.active CSS class`"]
        responsive["`Responsive width: 80px -> 300px`"]
    end
    
    nav_html --> dashboard
    nav_html --> tracker
    nav_html --> uploader
    nav_html --> porter
    nav_html --> progress
    nav_html --> reports
    nav_html --> updater
    nav_html --> workers
    nav_html --> settings
    nav_html --> account
    
    nav_js --> toggle
    toggle --> active_state
    active_state --> responsive
```

The navigation template defines a fixed sidebar at [embark/templates/navigation.html:2-242]() with collapsible behavior controlled by the `navToggle()` JavaScript function. The sidebar contains:

- **Primary Navigation Items**: Dashboard, Tracker, Progress, Reports, Updater, Settings
- **Dropdown Menus**: Uploader (Upload/Manage), Im-/Exporter (Import/Export), My Account (User Menu/Change Password/Delete Account)  
- **Conditional Items**: Workers section only displays when `show_worker_app` context variable is true
- **User Information**: Current username display and logout functionality

**Sources**: [embark/templates/navigation.html:1-242](), [embark/static/content/css/navigation.css:1-211](), [embark/static/scripts/main.js:1-50]()

### Navigation CSS Architecture

```mermaid
graph TB
    subgraph "CSS Classes and IDs"
        nav_container["`#navigation`<br/>Fixed sidebar container"]
        nav_active["`#navigation.active`<br/>Expanded state (300px width)"]
        logo_content["`#navigation .logo-content`<br/>EMBArk logo area"]
        menu_btn["`#menuBtn`<br/>Toggle button"]
        nav_container_id["`#nav-container`<br/>Scrollable navigation area"]
        nav_item["`#navigation .nav-item`<br/>Individual navigation items"]
        nav_bottom["`#nav-bottom`<br/>User info and logout"]
        main_content["`#navigation.active~.main`<br/>Content area adjustment"]
    end
    
    subgraph "Responsive Behavior"
        collapsed["`Default: 80px width`<br/>Icons only"]
        expanded["`Active: 300px width`<br/>Icons + text labels"]
        content_shift["`Content shifts left: 300px`<br/>Maintains layout"]
    end
    
    nav_container --> collapsed
    nav_active --> expanded
    nav_active --> content_shift
    
    menu_btn --> nav_active
    nav_item --> nav_active
```

The CSS implements a two-state navigation system where the sidebar defaults to 80px width showing only icons, and expands to 300px when activated via [embark/static/content/css/navigation.css:14-16](). Key styling features include:

- **Fixed Positioning**: `position: fixed` with `z-index: 1000` for always-visible navigation
- **Background Styling**: Dark theme with `#29043f` background and `#ffcc00` hover accents
- **Responsive Layout**: Main content area automatically adjusts width and position when navigation expands
- **Icon Integration**: SVG icons with consistent sizing and hover effects

**Sources**: [embark/static/content/css/navigation.css:1-211]()

## Dashboard Components

The dashboard system uses Chart.js for data visualization with separate JavaScript modules handling individual firmware reports and accumulated analytics across all analyses.

### Dashboard Chart Architecture

```mermaid
graph TB
    subgraph "JavaScript Modules"
        individual_js["`individualReportDashboard.js`<br/>Individual firmware charts"]
        accumulated_js["`accumulatedReports.js`<br/>Accumulated analytics charts"]
        main_js["`main.js`<br/>Common utilities"]
    end
    
    subgraph "Chart.js Chart Types"
        pie_charts["`Pie Charts`<br/>CVE distribution, Binary protections"]
        doughnut_charts["`Doughnut Charts`<br/>CVE severity breakdown"]
        bar_charts["`Bar Charts`<br/>Architecture/OS distribution"]
        canvas_elements["`Canvas Elements`<br/>HTML5 rendering contexts"]
    end
    
    subgraph "Data Sources"
        individual_api["`get_individual_report()`<br/>/get_individual_report/ID"]
        accumulated_api["`get_accumulated_reports()`<br/>/get_accumulated_reports/"]
        ajax_calls["`$.getJSON() calls`<br/>jQuery AJAX requests"]
    end
    
    subgraph "Chart Configurations"
        make_chart["`make_chart() function`<br/>Generic pie chart factory"]
        makeCharts["`makeCharts() function`<br/>Accumulated charts builder"]
        getRandomColors["`getRandomColors() function`<br/>Dynamic color generation"]
    end
    
    individual_js --> individual_api
    accumulated_js --> accumulated_api
    individual_api --> ajax_calls
    accumulated_api --> ajax_calls
    
    individual_js --> make_chart
    accumulated_js --> makeCharts
    accumulated_js --> getRandomColors
    
    make_chart --> pie_charts
    makeCharts --> bar_charts
    makeCharts --> pie_charts
    individual_js --> doughnut_charts
    
    pie_charts --> canvas_elements
    doughnut_charts --> canvas_elements
    bar_charts --> canvas_elements
```

**Sources**: [embark/static/scripts/individualReportDashboard.js:1-220](), [embark/static/scripts/accumulatedReports.js:1-638]()

### Individual Report Dashboard

The individual firmware dashboard displays detailed analysis results for a single firmware sample through multiple Chart.js visualizations:

**Chart Components**:
- **CVE Doughnut Chart** (`accumulatedCveDoughnut`): Displays CVE severity distribution (Critical/High/Medium/Low) at [embark/static/scripts/individualReportDashboard.js:102-160]()
- **Binary Protection Pie Charts**: Five pie charts showing security feature adoption:
  - NX (No Execute) protection via `make_chart(nxpie, ...)` at [embark/static/scripts/individualReportDashboard.js:164-165]()  
  - PIE (Position Independent Executable) via `make_chart(piepie, ...)` at [embark/static/scripts/individualReportDashboard.js:166-167]()
  - RELRO (Read-Only Relocations) via `make_chart(relropie, ...)` at [embark/static/scripts/individualReportDashboard.js:162-163]()
  - Stack Canaries via `make_chart(canarypie, ...)` at [embark/static/scripts/individualReportDashboard.js:168-169]()
  - Debug Symbol Stripping via `make_chart(strippedpie, ...)` at [embark/static/scripts/individualReportDashboard.js:170-171]()

**Data Processing**:
The `get_individual_report()` function at [embark/static/scripts/individualReportDashboard.js:20-28]() retrieves firmware analysis data and populates a detailed information table showing firmware metadata, scan results, and security metrics at [embark/static/scripts/individualReportDashboard.js:173-219]().

**Sources**: [embark/static/scripts/individualReportDashboard.js:1-220](), [embark/templates/dashboard/individualReportDashboard.html:1-72]()

### Accumulated Reports Dashboard  

The accumulated dashboard aggregates security metrics across all analyzed firmware samples:

**Statistical Summary Cards**:
Text elements display aggregate totals at [embark/static/scripts/accumulatedReports.js:16-21]():
- `firmwareAnalysed`: Total firmware count
- `totalFiles`: Aggregate file count  
- `totalDirectories`: Aggregate directory count
- `totalBinaries`: Aggregate binary count
- `totalCve`: Combined CVE count
- `totalIssues`: Total exploit count

**Visualization Charts**:
- **CVE Pie Chart** (`accumulatedCvePie`): Severity distribution across all firmware at [embark/static/scripts/accumulatedReports.js:77-135]()
- **Architecture Bar Chart** (`accumulatedArchitecture`): Processor architecture distribution at [embark/static/scripts/accumulatedReports.js:399-448]()  
- **Operating System Bar Chart** (`accumulatedOs`): OS distribution at [embark/static/scripts/accumulatedReports.js:452-501]()
- **Binary Analysis Charts**: Aggregate security feature statistics using the same pie chart structure as individual reports at [embark/static/scripts/accumulatedReports.js:137-395]()

**Dynamic Color Generation**:
The `getRandomColors(num)` function at [embark/static/scripts/accumulatedReports.js:37-53]() generates RGB color arrays for charts with variable data series.

**Sources**: [embark/static/scripts/accumulatedReports.js:1-638]()

## Template Structure  

EMBArk uses Django's template inheritance system with a base template providing common structure and specialized templates for specific functionality.

### Template Hierarchy

```mermaid
graph TB
    subgraph "Base Template System"
        base_html["`base.html`<br/>Root template with common structure"]
        navigation_html["`navigation.html`<br/>Sidebar navigation component"]
        bootstrap_css["`Bootstrap CSS Framework`<br/>External styling library"]
        custom_css["`Custom CSS Files`<br/>EMBArk-specific styling"]
    end
    
    subgraph "JavaScript Dependencies"
        jquery["`jQuery Library`<br/>DOM manipulation and AJAX"]
        bootstrap_js["`Bootstrap JavaScript`<br/>UI component behavior"]
        charts_js["`Chart.js Library`<br/>Data visualization"]
        datatables["`DataTables Plugin`<br/>Table enhancements"]
        confirm_js["`jQuery Confirm`<br/>Modal dialogs"]
    end
    
    subgraph "Template Blocks"
        title_block["`{% block title %}`<br/>Page-specific titles"]
        style_block["`{% block style %}`<br/>Additional CSS includes"]  
        navigation_block["`{% block navigation %}`<br/>Navigation component"]
        content_block["`{% block maincontent %}`<br/>Primary page content"]
        js_block["`{% block inlinejs %}`<br/>Page-specific JavaScript"]
    end
    
    subgraph "Child Templates"
        individual_dashboard["`individualReportDashboard.html`<br/>Extends base.html"]
        other_templates["`Other Dashboard Templates`<br/>Login, settings, etc."]
    end
    
    base_html --> title_block
    base_html --> style_block  
    base_html --> navigation_block
    base_html --> content_block
    base_html --> js_block
    
    navigation_html --> navigation_block
    
    individual_dashboard --> base_html
    other_templates --> base_html
    
    base_html --> jquery
    base_html --> bootstrap_js
    base_html --> charts_js
    base_html --> datatables
    base_html --> confirm_js
    
    base_html --> bootstrap_css
    base_html --> custom_css
```

**Sources**: [embark/templates/base.html:1-88](), [embark/templates/navigation.html:1-242](), [embark/templates/dashboard/individualReportDashboard.html:1-72]()

### Base Template Structure

The base template at [embark/templates/base.html:1-88]() establishes the common HTML structure and includes all necessary dependencies:

**HTML Document Structure**:
- Standard HTML5 doctype and meta tags for responsive design at [embark/templates/base.html:4-11]()
- EMBArk favicon and branding metadata at [embark/templates/base.html:13-15]()
- Footer with project links and version information at [embark/templates/base.html:64-83]()

**CSS Dependencies** (loaded in order):
1. Bootstrap CSS framework at [embark/templates/base.html:23]()
2. jQuery Confirm modal styling at [embark/templates/base.html:27]()  
3. DataTables CSS at [embark/templates/base.html:30]()
4. Global EMBArk styles at [embark/templates/base.html:33]()
5. Page-specific styles via `{% block style %}` at [embark/templates/base.html:34]()

**JavaScript Dependencies** (loaded in order):
1. jQuery library at [embark/templates/base.html:37]()
2. jQuery Confirm plugin at [embark/templates/base.html:40]()
3. DataTables plugin at [embark/templates/base.html:43]()  
4. Chart.js visualization library at [embark/templates/base.html:46]()
5. EMBArk utilities (`main.js`, `alertBox.js`) at [embark/templates/base.html:49-50]()
6. Page-specific scripts via `{% block inlinejs %}` at [embark/templates/base.html:85]()

**Sources**: [embark/templates/base.html:1-88]()

### Individual Dashboard Template

The individual report dashboard template demonstrates the template inheritance pattern:

**Template Extension**:
Extends `base.html` at [embark/templates/dashboard/individualReportDashboard.html:1]() and overrides specific blocks:
- `title`: "EMBArk individual dashboard" at [embark/templates/dashboard/individualReportDashboard.html:5]()
- `style`: Links individual dashboard CSS at [embark/templates/dashboard/individualReportDashboard.html:4]()
- `navigation`: Includes navigation component at [embark/templates/dashboard/individualReportDashboard.html:6]()
- `maincontent`: Dashboard-specific content at [embark/templates/dashboard/individualReportDashboard.html:7-67]()
- `inlinejs`: Loads dashboard JavaScript at [embark/templates/dashboard/individualReportDashboard.html:70]()

**Layout Structure**:
Uses Bootstrap grid system with two-column layout at [embark/templates/dashboard/individualReportDashboard.html:9-64]():
- **Left Column**: Chart visualizations in card components
- **Right Column**: Action buttons, association form, and detailed data table

**Sources**: [embark/templates/dashboard/individualReportDashboard.html:1-72]()

## Styling Framework

EMBArk implements a custom styling system built on Bootstrap with specialized CSS for navigation, dashboards, and component theming.

### CSS Architecture

```mermaid
graph TB
    subgraph "CSS File Structure"
        global_css["`globalStyle.css`<br/>Base styles and theme"]
        navigation_css["`navigation.css`<br/>Sidebar navigation styles"]
        login_css["`login.css`<br/>Authentication pages"]
        main_dashboard_css["`mainDashboard.css`<br/>Dashboard-specific styles"]  
        individual_dashboard_css["`individualReportDashboard.css`<br/>Individual report styles"]
    end
    
    subgraph "Bootstrap Integration"
        bootstrap_base["`Bootstrap 5.x Framework`<br/>Component library"]
        bootstrap_override["`Custom Bootstrap Overrides`<br/>EMBArk theme application"]
        grid_system["`Bootstrap Grid System`<br/>Responsive layout"]
        components["`Bootstrap Components`<br/>Cards, buttons, forms"]
    end
    
    subgraph "Theme System"
        color_palette["`Color Palette`<br/>#29043f (primary dark)<br/>#493791 (accent purple)<br/>#ffcc00 (highlight gold)"]
        dark_theme["`Dark Background Theme`<br/>#1a1a1a base with texture"]
        typography["`Typography System`<br/>Helvetica font stack"]
        spacing["`Spacing System`<br/>Grid gaps and padding"]
    end
    
    subgraph "Component Styling"
        button_styles["`Button Variants`<br/>Submit, general, delete types"]
        card_styles["`Card Components`<br/>Dashboard cards and containers"]
        form_styles["`Form Elements`<br/>Inputs, selects, validation"]
        chart_containers["`Chart Containers`<br/>Canvas sizing and responsiveness"]
    end
    
    global_css --> color_palette
    global_css --> dark_theme  
    global_css --> typography
    global_css --> button_styles
    global_css --> form_styles
    
    navigation_css --> color_palette
    main_dashboard_css --> card_styles
    main_dashboard_css --> chart_containers
    individual_dashboard_css --> card_styles
    
    bootstrap_base --> grid_system
    bootstrap_base --> components
    bootstrap_override --> bootstrap_base
```

**Sources**: [embark/static/content/css/globalStyle.css:1-164](), [embark/static/content/css/navigation.css:1-211](), [embark/static/content/css/mainDashboard.css:1-99]()

### Global Styling System

The global stylesheet establishes EMBArk's dark theme and component styling:

**Base Theme** at [embark/static/content/css/globalStyle.css:9-15]():
- Dark background (`#1a1a1a`) with textured background image
- White text color for main content areas
- Helvetica font stack with medium weight (500)

**Button System** at [embark/static/content/css/globalStyle.css:49-104]():
- **Submit Buttons**: Purple theme (`#493791`) with hover state (`#2d2357`)
- **General Buttons**: Gray theme (`#7b919d`) with hover state (`#525d63`)  
- **Delete/Reset Buttons**: Red theme (`#e3141b`) with hover state (`#870005`)
- Consistent sizing (40px height) and no border radius for flat design

**Form Components** at [embark/static/content/css/globalStyle.css:118-127]():
- `.form-select`: Custom select styling with no borders
- Focus states remove default browser outlines
- Integration with Bootstrap form validation

**Layout Utilities** at [embark/static/content/css/globalStyle.css:134-164]():
- `.box`: White content containers with rounded corners
- `.buttonRow`: Action button grouping with Bootstrap gutter spacing
- Progress bar styling with theme colors

**Sources**: [embark/static/content/css/globalStyle.css:1-164]()

### Dashboard-Specific Styling

Dashboard CSS files provide specialized layouts for data visualization:

**Main Dashboard Grid** at [embark/static/content/css/mainDashboard.css:1-10]():
- `.cardBox`: 6-column grid system for metric cards at 125px height
- Responsive card sizing with consistent 10px grid gaps

**Chart Container Styling** at [embark/static/content/css/mainDashboard.css:37-99]():
- `.card-wide`: 400px height for wide charts
- `.card-left`/`.card-right`: 600px height for detailed dashboards  
- `.card-pie`: 350px height for pie chart containers
- Canvas responsive sizing with `width: auto !important`

**Individual Report Layout** at [embark/static/content/css/individualReportDashboard.css:1-18]():
- `.dataCardIRRow1`: Single-column grid with auto sizing for chart stacking
- `.IRReportCard`: Maximum 350px height constraint for chart cards

**Sources**: [embark/static/content/css/mainDashboard.css:1-99](), [embark/static/content/css/individualReportDashboard.css:1-18]()

---

