<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 6 UI Components · fetched 2026-11-17 -->

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/bookmarks/bookmarks.lib.php](htdocs/bookmarks/bookmarks.lib.php)
- [htdocs/core/class/html.form.class.php](htdocs/core/class/html.form.class.php)
- [htdocs/core/lib/functions.lib.php](htdocs/core/lib/functions.lib.php)
- [htdocs/main.inc.php](htdocs/main.inc.php)
- [htdocs/theme/eldy/badges.inc.php](htdocs/theme/eldy/badges.inc.php)
- [htdocs/theme/eldy/btn.inc.php](htdocs/theme/eldy/btn.inc.php)
- [htdocs/theme/eldy/dropdown.inc.php](htdocs/theme/eldy/dropdown.inc.php)
- [htdocs/theme/eldy/global.inc.php](htdocs/theme/eldy/global.inc.php)
- [htdocs/theme/eldy/main_menu_fa_icons.inc.php](htdocs/theme/eldy/main_menu_fa_icons.inc.php)
- [htdocs/theme/eldy/progress.inc.php](htdocs/theme/eldy/progress.inc.php)
- [htdocs/theme/eldy/style.css.php](htdocs/theme/eldy/style.css.php)
- [htdocs/theme/eldy/theme_vars.inc.php](htdocs/theme/eldy/theme_vars.inc.php)
- [htdocs/theme/eldy/timeline.inc.php](htdocs/theme/eldy/timeline.inc.php)
- [htdocs/theme/md/badges.inc.php](htdocs/theme/md/badges.inc.php)
- [htdocs/theme/md/btn.inc.php](htdocs/theme/md/btn.inc.php)
- [htdocs/theme/md/dropdown.inc.php](htdocs/theme/md/dropdown.inc.php)
- [htdocs/theme/md/main_menu_fa_icons.inc.php](htdocs/theme/md/main_menu_fa_icons.inc.php)
- [htdocs/theme/md/style.css.php](htdocs/theme/md/style.css.php)
- [htdocs/theme/md/theme_vars.inc.php](htdocs/theme/md/theme_vars.inc.php)
- [test/phpunit/.gitignore](test/phpunit/.gitignore)
- [test/phpunit/SecurityTest.php](test/phpunit/SecurityTest.php)

</details>



This page documents Dolibarr's user interface generation system, including form rendering, field types, templates, theming, and client-side JavaScript architecture. The UI system is designed to automatically generate forms and inputs based on metadata arrays (`$fields`), provide consistent styling through a dynamic theming system, and enable interactive features through jQuery and AJAX.

For information about page structure and navigation, see [Menu and Navigation](#2.4). For business object definitions that use these UI components, see [CommonObject Architecture](#3.1).

---

## Overview

Dolibarr's UI components are built around several core subsystems:

1.  **Form Generation System**: The `Form` class provides methods to render input fields, select boxes, date pickers, and other HTML controls.
2.  **Metadata-Driven Fields**: The `$fields` array in `CommonObject` serves as a schema that defines both database structure and UI rendering.
3.  **Template System**: Reusable `.tpl.php` files render standardized layouts for object lines (create, edit, view, title).
4.  **Dynamic Theming**: CSS is generated dynamically via PHP based on user/global configuration, supporting multiple themes like Eldy and MD (Material Design).
5.  **JavaScript/AJAX Layer**: jQuery-based interactions including autocomplete, date pickers, and UI blocking.

### UI Architecture Flow

The following diagram bridges the natural language concepts of "Request" and "Theming" to the actual code entities that handle them.

```mermaid
graph TB
    subgraph "Metadata & Rendering"
        FIELDS["CommonObject::\$fields array<br/>(Metadata Schema)"]
        FORM_CLASS["Form class<br/>htdocs/core/class/html.form.class.php"]
        EDITKEY["Form::editfieldkey()"]
        EDITVAL["Form::editfieldval()"]
    end
    
    subgraph "Theming Engine"
        STYLE_PHP["style.css.php<br/>(Entry Point)"]
        THEME_VARS["theme_vars.inc.php<br/>(Color Constants)"]
        GLOBAL_INC["global.inc.php<br/>(CSS Rules)"]
        DROPDOWN_INC["dropdown.inc.php<br/>(Component CSS)"]
    end
    
    subgraph "Client Side"
        LIB_HEAD["lib_head.js.php<br/>(jQuery Initialization)"]
        AJAX_LIB["ajax.lib.php<br/>(ajax_autocompleter)"]
        BOOKMARK_LIB["bookmarks.lib.php<br/>(printDropdownBookmarksList)"]
    end

    FIELDS --> EDITVAL
    EDITVAL --> FORM_CLASS
    STYLE_PHP --> THEME_VARS
    STYLE_PHP --> GLOBAL_INC
    GLOBAL_INC --> DROPDOWN_INC
    LIB_HEAD --> AJAX_LIB
    BOOKMARK_LIB --> DROPDOWN_INC
```

**Sources:**
*   [htdocs/core/class/html.form.class.php:51-110]()
*   [htdocs/theme/eldy/style.css.php:58-102]()
*   [htdocs/theme/eldy/global.inc.php:21-28]()
*   [htdocs/bookmarks/bookmarks.lib.php:31-37]()

---

## Form Class and Field Rendering

The `Form` class ([htdocs/core/class/html.form.class.php:57-110]()) is the central component for generating HTML form elements. It provides methods for rendering various input types and handles internal caching for common lookup tables like payment types or VAT rates ([htdocs/core/class/html.form.class.php:82-100]()).

### Core Rendering Methods

*   **`editfieldkey()`**: Renders field labels with optional edit icons and translation support ([htdocs/core/class/html.form.class.php:166-166]()).
*   **`editfieldval()`**: Renders input fields or display values based on the `$typeofdata` parameter. It supports complex types like `datepicker`, `ckeditor`, and `select` ([htdocs/core/class/html.form.class.php:158-158]()).
*   **`getDurationTypes()`**: A helper to return localized duration units (Years, Months, etc.) in singular or plural forms ([htdocs/core/class/html.form.class.php:119-148]()).

For details on specialized form classes (e.g., `FormCompany`, `FormProject`), see [Form Generation](#6.1).

**Sources:**
*   [htdocs/core/class/html.form.class.php:57-166]()
*   [htdocs/core/class/html.form.class.php:119-148]()

---

## Theming System

Dolibarr uses a dynamic CSS generation system where PHP scripts serve CSS files. This allows real-time color customization and dark mode support.

### Theme Components

*   **`theme_vars.inc.php`**: Defines the base RGB color arrays and hex codes for a theme (e.g., `$colorbackhmenu1` for top menus) ([htdocs/theme/eldy/theme_vars.inc.php:52-78]()).
*   **`global.inc.php`**: Maps these PHP variables to CSS `:root` custom properties and defines core layout rules ([htdocs/theme/eldy/global.inc.php:168-185]()).
*   **`btn.inc.php`**: Handles button styling, including special logic for `butActionDelete` and dark mode overrides ([htdocs/theme/eldy/btn.inc.php:51-82]()).
*   **`dropdown.inc.php`**: Manages complex UI components like the top-menu search and bookmark dropdowns ([htdocs/theme/eldy/dropdown.inc.php:38-57]()).

### Dark Mode
Dark mode is handled via the `THEME_DARKMODEENABLED` global and `@media (prefers-color-scheme: dark)` blocks in the CSS generation scripts ([htdocs/theme/eldy/btn.inc.php:62-82]()).

For details on customization, see [Theming System](#6.4).

**Sources:**
*   [htdocs/theme/eldy/theme_vars.inc.php:52-123]()
*   [htdocs/theme/eldy/global.inc.php:168-185]()
*   [htdocs/theme/eldy/btn.inc.php:51-82]()

---

## Client-Side Architecture

The client-side layer is powered by jQuery and specialized libraries for notifications and AJAX interactions.

### Component Interaction Diagram

This diagram shows how PHP libraries interact with client-side components to produce the UI.

```mermaid
graph LR
    subgraph "PHP Backend"
        MAIN["main.inc.php<br/>(Session & Security)"]
        AJAX_LIB_PHP["ajax.lib.php<br/>(JS Generator)"]
        BOOKMARK_PHP["bookmarks.lib.php<br/>(SQL Query)"]
    end
    
    subgraph "Client JS"
        JQUERY["jQuery 3.x"]
        AUTOCOMPLETE["jQuery UI Autocomplete"]
        DOL_BLOCK["dolBlockUI()"]
    end
    
    subgraph "DOM Elements"
        SEARCH_INPUT["#top-bookmark-search-input"]
        LIST_DIV["#dropdown-bookmarks-list"]
    end

    MAIN --> AJAX_LIB_PHP
    AJAX_LIB_PHP --> AUTOCOMPLETE
    BOOKMARK_PHP --> SEARCH_INPUT
    SEARCH_INPUT -- "Filters" --> LIST_DIV
    AUTOCOMPLETE -- "Overlay" --> DOL_BLOCK
```

### AJAX Patterns
The system uses `ajax_autocompleter()` to bind text inputs to server-side search endpoints. For example, the bookmark system uses a search input with `data-search-tool-target` to filter items in real-time ([htdocs/bookmarks/bookmarks.lib.php:125-134]()).

For details on jQuery integration and AJAX patterns, see [JavaScript Architecture](#6.5).

**Sources:**
*   [htdocs/main.inc.php:119-146]()
*   [htdocs/bookmarks/bookmarks.lib.php:112-134]()
*   [htdocs/theme/eldy/dropdown.inc.php:60-81]()

---

## Security in UI Components

UI components are protected by multiple layers:
1.  **Input Filtering**: `GETPOST()` is used to retrieve and sanitize all user input ([htdocs/main.inc.php:93-108]()).
2.  **CSRF Protection**: Forms include a `newToken()` hidden field ([htdocs/bookmarks/bookmarks.lib.php:88-88]()).
3.  **SQL/Script Injection Tests**: The `testSqlAndScriptInject()` function validates parameters against known attack patterns ([test/phpunit/SecurityTest.php:114-184]()).

**Sources:**
*   [htdocs/main.inc.php:93-108]()
*   [test/phpunit/SecurityTest.php:114-184]()

---

## Child Pages

*   [Form Generation](#6.1) — Detailed documentation of the `Form` class, specialized form helpers, and metadata field types.
*   [List Views](#6.2) — Architecture for listing records, including filtering, sorting, and mass actions.
*   [Card Views](#6.3) — Architecture for object cards (CRUD), action handlers, and the tab system.
*   [Theming System](#6.4) — In-depth look at CSS variables, theme inheritance, and dark mode implementation.
*   [JavaScript Architecture](#6.5) — Client-side libraries, jQuery usage, and AJAX communication patterns.

---

