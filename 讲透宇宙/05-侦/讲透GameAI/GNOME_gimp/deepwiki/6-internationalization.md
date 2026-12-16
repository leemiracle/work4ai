<!-- source: DeepWiki mcp.deepwiki.com · repo GNOME/gimp · page 6 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/gimpcore.def
- app/widgets/gimpimagepropview.c
- app/widgets/gimpthumbbox.c
- libgimp/gimpprocview.c
- libgimpthumb/gimp-thumbnail-list.c
- libgimpthumb/gimpthumbnail.c
- libgimpthumb/gimpthumbnail.h
- libgimpwidgets/gimpbrowser.h
- libgimpwidgets/gimpcellrenderertoggle.c
- libgimpwidgets/gimpcellrenderertoggle.h
- libgimpwidgets/gimpchainbutton.c
- libgimpwidgets/gimpchainbutton.h
- libgimpwidgets/gimpcolorarea.h
- libgimpwidgets/gimpcolordisplaystack.c
- libgimpwidgets/gimpcolordisplaystack.h
- libgimpwidgets/gimpcontroller.c
- libgimpwidgets/gimpfileentry.c
- libgimpwidgets/gimpfileentry.h
- libgimpwidgets/gimplabelstringwidget.c
- libgimpwidgets/gimppatheditor.c
- libgimpwidgets/gimpunitstore.c
- po-libgimp/POTFILES.in
- po-libgimp/ca.po
- po-libgimp/ru.po
- po-plug-ins/ca.po
- po-plug-ins/ru.po
- po-python/ca.po
- po-python/ru.po
- po-script-fu/ca.po
- po-script-fu/ru.po
- po-tips/ca.po
- po-tips/ru.po
- po-windows-installer/ca.po
- po-windows-installer/ru.po
- po/POTFILES.in
- po/ca.po
- po/ru.po

</details>



## Overview

The internationalization (i18n) system in GIMP enables localization of the user interface and various program assets into multiple languages. This system is built upon the GNU `gettext` framework, allowing GIMP to be translated into dozens of languages by a global community of contributors. The architecture is modular, split across multiple translation domains to manage the core application, libraries, and various scripting engines independently.

For details on the specific domains and their management, see:
* [Core Translation System](#6.1)
* [Plugin Translation](#6.2)

## Translation Domain Structure

GIMP divides its internationalization into multiple translation domains. Each domain corresponds to a specific functional area or component, ensuring that translations for the core engine are separated from those for specialized plugins or installers.

```mermaid
graph TD
    subgraph "Natural Language Space (PO Domains)"
        domain_core["Domain: gimp30 (po/)"]
        domain_lib["Domain: libgimp30 (po-libgimp/)"]
        domain_plugins["Domain: gimp30-std-plugins (po-plug-ins/)"]
        domain_scriptfu["Domain: gimp30-script-fu (po-script-fu/)"]
        domain_python["Domain: gimp30-python (po-python/)"]
        domain_tips["Domain: gimp30-tips (po-tips/)"]
    end
    
    subgraph "Code Entity Space (Components)"
        comp_app["app/ (Core Application)"]
        comp_lib["libgimp/ (Libraries)"]
        comp_common["plug-ins/common/ (C Plugins)"]
        comp_sf["plug-ins/script-fu/ (Scheme)"]
        comp_py["plug-ins/python/ (Python)"]
    end
    
    domain_core -.->|translates| comp_app
    domain_lib -.->|translates| comp_lib
    domain_plugins -.->|translates| comp_common
    domain_scriptfu -.->|translates| comp_sf
    domain_python -.->|translates| comp_py
```

Sources: [po/ca.po:1-30](), [po-libgimp/ca.po:1-25](), [po-plug-ins/ca.po:1-28](), [po-script-fu/ca.po:1-24](), [po-python/ca.po:1-25]()

## Core and Library Localization

The core of GIMP's UI is localized through the `po/` directory, while the shared libraries used by both GIMP and its plugins are localized via `po-libgimp/`.

*   **Core UI (`po/`)**: Handles the main application menus, tool options, and core dialogs like the "About" dialog [app/about.h:23-40](). It uses `POTFILES.in` to track source files containing translatable strings [po/POTFILES.in:1-14]().
*   **LibGIMP (`po-libgimp/`)**: Localizes strings embedded in the GIMP libraries (e.g., `libgimpwidgets`, `libgimpconfig`). This includes standard button labels like "Browse..." [libgimp/gimpbrushchooser.c:30-32]() and common file export options [libgimp/gimpexportoptions.c:38-46]().

For details, see [Core Translation System](#6.1).

Sources: [po/POTFILES.in:1-20](), [po-libgimp/POTFILES.in:1-10](), [libgimp/gimpexportoptions.c:38-46]()

## Plugin and Script Localization

GIMP's extensibility requires a distributed translation model. Plugins and scripts maintain their own message catalogs to allow for independent development and third-party contributions.

*   **C/C++ Plugins (`po-plug-ins/`)**: Covers standard plugins located in `plug-ins/common/` and various extensions like `goat-exercises` [po-plug-ins/ca.po:29-60]().
*   **Script-Fu (`po-script-fu/`)**: Specifically localizes the Scheme-based scripting engine, its console, and the scripts themselves [po-script-fu/ca.po:25-50]().
*   **Python (`po-python/`)**: Handles strings for Python-based plugins like `foggify.py` or `colorxhtml.py` [po-python/ca.po:26-90]().

For details, see [Plugin Translation](#6.2).

Sources: [po-plug-ins/ca.po:29-60](), [po-script-fu/ca.po:25-50](), [po-python/ca.po:26-90]()

## Language Selection and Initialization

GIMP initializes its localization system during application startup, typically checking system environment variables or user preferences.

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Main as app/main.c
    participant Lang as app/language.c
    participant Gettext as GNU gettext
    
    Main->>Lang: gimp_language_init()
    Lang->>OS: Get LC_MESSAGES / LANG
    Note over Lang: Check System Language vs Preferences
    Lang->>Gettext: bindtextdomain("gimp30", locale_dir)
    Lang->>Gettext: textdomain("gimp30")
    Gettext-->>Main: Localization Ready
```

Sources: [app/language.c:11](), [po/ca.po:185-192]() (referencing "System Language" strings).

## Translation File Format (PO/MO)

GIMP uses standard `.po` files for human-readable translations and `.mo` files for machine-readable runtime lookups.

| Feature | Description | Example from Codebase |
| :--- | :--- | :--- |
| **Plural Forms** | Logic for handling singular/plural counts. | `"Plural-Forms: nplurals=2; plural=n != 1;"` [po/ca.po:27]() |
| **Context (msgctxt)** | Disambiguates identical strings in different contexts. | `msgctxt "undo-type"` [po/ca.po:1004-1108]() |
| **Metadata** | Tracks translators, dates, and bug report URLs. | `Report-Msgid-Bugs-To: https://gitlab.gnome.org/GNOME/gimp/issues` [po/ca.po:18]() |
| **C-Format** | Placeholders for variables injected at runtime. | `msgid "Procedure '%s' only works with one drawable."` [po-plug-ins/ca.po:59]() |

Sources: [po/ca.po:15-30](), [po-plug-ins/ca.po:58-60](), [po-libgimp/ca.po:15-28]()

---

