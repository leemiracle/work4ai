<!-- source: DeepWiki mcp.deepwiki.com · repo GNOME/gimp · extra page Dialog System · fetched 2026-11-12 -->

# Dialog System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/app.c
- app/app.h
- app/config/gimpconfig-dump.c
- app/config/gimpcoreconfig.c
- app/config/gimpcoreconfig.h
- app/config/gimpguiconfig.c
- app/config/gimpguiconfig.h
- app/config/gimprc-blurbs.h
- app/core/gimp-batch.h
- app/dialogs/preferences-dialog.c
- app/dialogs/welcome-dialog.c
- app/display/gimpdisplayshell-callbacks.c
- app/gimp-update.c
- app/gimp-update.h
- app/operations/gimpoperationsettings.c
- app/operations/gimpoperationsettings.h
- app/plug-in/gimppluginmanager-call.c
- app/widgets/gimpcoloreditor.c
- app/widgets/gimpcoloreditor.h
- etc/gimprc.in
- libgimp/gimpexportproceduredialog.c
- libgimp/gimpexportproceduredialog.h
- libgimp/gimpproceduredialog.c
- libgimp/gimpproceduredialog.h
- libgimp/gimpui.c
- libgimp/gimpui.def
- libgimp/gimpui.h
- libgimp/gimpuitypes.h
- libgimp/gimpvectorloadproceduredialog.c
- libgimp/gimpvectorloadproceduredialog.h
- libgimpwidgets/gimpcolorarea.c
- libgimpwidgets/gimpcolorhexentry.c
- libgimpwidgets/gimpcolorhexentry.h
- libgimpwidgets/gimpcolornotebook.c
- libgimpwidgets/gimpcolornotebook.h
- libgimpwidgets/gimpcolorscale.c
- libgimpwidgets/gimpcolorscale.h
- libgimpwidgets/gimpcolorscales.c
- libgimpwidgets/gimpcolorselect.c
- libgimpwidgets/gimpcolorselection.c
- libgimpwidgets/gimpcolorselection.h
- libgimpwidgets/gimpcolorselector.c
- libgimpwidgets/gimpcolorselector.h
- libgimpwidgets/gimpdialog.h
- libgimpwidgets/gimplabelspin.c

</details>



## Purpose and Scope

The Dialog System in GIMP provides a standardized framework for creating and managing dialogs. It encompasses the core preferences system, specialized application dialogs (like the Welcome and About dialogs), and the infrastructure for plugin interfaces. For plugins, the `GimpProcedureDialog` system automatically generates appropriate widgets based on procedure parameters, providing common features like help buttons, reset functionality, and settings management.

## Core Dialog Infrastructure

GIMP dialogs are built upon a hierarchy of specialized classes, extending GTK's native dialog functionality to provide GIMP-specific behaviors like help integration and transient window management.

### Class Hierarchy

```mermaid
classDiagram
    class GtkDialog {
        <<GTK Entity>>
    }
    class GimpDialog {
        <<libgimpwidgets>>
        +gimp_dialog_new()
        +gimp_dialog_run()
    }
    class GimpProcedureDialog {
        <<libgimp>>
        -GimpProcedureDialogPrivate* priv
        +gimp_procedure_dialog_new()
        +gimp_procedure_dialog_run()
        +gimp_procedure_dialog_fill()
    }
    class GimpExportProcedureDialog {
        <<libgimp>>
        +gimp_export_procedure_dialog_new()
    }
    class GimpVectorLoadProcedureDialog {
        <<libgimp>>
        +gimp_vector_load_procedure_dialog_new()
    }

    GtkDialog <|-- GimpDialog
    GimpDialog <|-- GimpProcedureDialog
    GimpProcedureDialog <|-- GimpExportProcedureDialog
    GimpProcedureDialog <|-- GimpVectorLoadProcedureDialog
```

**Sources:**
- [libgimpwidgets/gimpdialog.h:34-52]()
- [libgimp/gimpproceduredialog.h:33-62]()
- [libgimp/gimpexportproceduredialog.h:33-34]()
- [libgimp/gimpvectorloadproceduredialog.h:33-34]()

## GimpProcedureDialog System

The `GimpProcedureDialog` is the primary interface for GIMP plugins. It maps `GimpProcedure` parameters to UI widgets via a `GimpProcedureConfig` object.

### Internal Data Structures

The dialog maintains internal state to manage widget mappings, mnemonics, and sensitivity rules.

```mermaid
classDiagram
    class GimpProcedureDialogPrivate {
        +GimpProcedure* procedure
        +GimpProcedureConfig* config
        +GimpProcedureConfig* initial_config
        +GHashTable* widgets
        +GHashTable* mnemonics
        +GHashTable* sensitive_data
        +GtkSizeGroup* label_group
        +gboolean fill_started
    }
    GimpProcedureDialog *-- GimpProcedureDialogPrivate
```

**Sources:**
- [libgimp/gimpproceduredialog.c:55-74]()
- [libgimp/gimpproceduredialog.c:145-146]()

### Widget Generation and Mapping

The system uses `gimp_procedure_dialog_get_widget()` to automatically instantiate widgets based on the `GParamSpec` of the procedure's properties.

| Parameter Type | Logic Handler | Primary Widget Type |
| :--- | :--- | :--- |
| `GParamBoolean` | `gimp_prop_check_button_new` | `GtkCheckButton` |
| `GParamInt` / `Double` | `gimp_prop_spin_scale_new` | `GimpSpinScale` |
| `GParamEnum` | `gimp_prop_int_combo_box_new` | `GimpIntComboBox` |
| `GimpParamColor` | `gimp_prop_color_button_new` | `GimpColorButton` |
| `GimpParamResource` | `gimp_prop_resource_chooser_new` | `GimpResourceChooser` |

**Sources:**
- [libgimp/gimpproceduredialog.c:681-918]()
- [libgimp/gimpproceduredialog.c:1040-1070]()

## Core Application Dialogs

GIMP includes several complex internal dialogs that manage global state and user onboarding.

### Preferences Dialog
The preferences dialog ([app/dialogs/preferences-dialog.c]()) is a massive multi-page interface generated from `GimpGuiConfig` and `GimpCoreConfig`. It uses `GimpPrefsBox` as the primary container.

- **Data Flow:** When a user changes a setting, it is applied to a copy of the configuration. Upon "OK", the settings are merged into the main `Gimprc` object and saved to disk.
- **Reset Logic:** Supports resetting individual pages (Folders, Color Management) or all defaults via `RESPONSE_RESET`.

**Sources:**
- [app/dialogs/preferences-dialog.c:89-166]()
- [app/dialogs/preferences-dialog.c:96-103]()
- [app/config/gimprc-blurbs.h:1-150]()

### Welcome Dialog
Introduced in GIMP 3.0, the Welcome Dialog ([app/dialogs/welcome-dialog.c]()) provides a landing page for new users.

- **Pages:**
  - **Welcome:** General introduction and splash.
  - **Personalize:** Quick access to theme and icon settings.
  - **Contribute:** Links to documentation and donation pages.
  - **Create:** Recent files and new image templates.
  - **Release Notes:** Highlights of the current version.

**Sources:**
- [app/dialogs/welcome-dialog.c:79-95]()
- [app/dialogs/welcome-dialog.c:133-161]()

## Layout and Sensitivity Management

### Automated Layouts
The system provides "Fill" functions to organize widgets without manual GTK container management.

| Function | Container Created |
| :--- | :--- |
| `gimp_procedure_dialog_fill_box()` | `GtkBox` |
| `gimp_procedure_dialog_fill_notebook()` | `GtkNotebook` |
| `gimp_procedure_dialog_fill_frame()` | `GtkFrame` |
| `gimp_procedure_dialog_fill_expander()` | `GtkExpander` |

**Sources:**
- [libgimp/gimpproceduredialog.h:119-145]()
- [libgimp/gimpproceduredialog.c:1158-1200]()

### Property Sensitivity
Dialogs can define dependencies between properties. For example, a "Compression" slider can be automatically disabled if "Enable Compression" is unchecked.

```c
// Example logic in gimpproceduredialog.c
gimp_procedure_dialog_set_sensitive (dialog, "compression-level", 
                                    TRUE, config, "use-compression", FALSE);
```

**Sources:**
- [libgimp/gimpproceduredialog.c:1382-1400]()
- [libgimp/gimpproceduredialog.h:163-175]()

## Update and Versioning Integration

The dialog system integrates with `gimp-update.c` to notify users of new releases. This logic often triggers the "Release Notes" page in the Welcome Dialog or the "About" dialog.

```mermaid
flowchart TD
    startup["app_run()"] --> check["gimp_update_known()"]
    check --> json["Parse gimp.org/tars/gimp_versions.json"]
    json --> config["Update GimpCoreConfig last-known-release"]
    config --> ui["Trigger Welcome/About Dialog"]
```

**Sources:**
- [app/gimp-update.c:99-162]()
- [app/gimp-update.c:165-200]()
- [app/app.c:196-240]()

## Specialized Plugin Dialogs

### Export Procedure Dialog
Used by file export plugins (e.g., JPEG, PNG). It includes a standard "Metadata" section handled by `gimp_export_procedure_dialog_add_metadata()`.

**Sources:**
- [libgimp/gimpexportproceduredialog.c:109-150]()
- [libgimp/gimpexportproceduredialog.h:43-55]()

### Vector Load Procedure Dialog
Specialized for SVG and other vector formats. It provides a resolution/size entry and preview logic specifically for scaling vector data during import.

**Sources:**
- [libgimp/gimpvectorloadproceduredialog.c:77-120]()
- [libgimp/gimpvectorloadproceduredialog.h:38-45]()

---

