<!-- source: DeepWiki mcp.deepwiki.com · repo jindrapetrik/jpexs-decompiler · page 3 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameClassic.java](src/com/jpexs/decompiler/flash/gui/MainFrameClassic.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameClassicMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameClassicMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameRibbon.java](src/com/jpexs/decompiler/flash/gui/MainFrameRibbon.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameRibbonMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameRibbonMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/MenuBuilder.java](src/com/jpexs/decompiler/flash/gui/MenuBuilder.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)

</details>



Overview of the Swing GUI architecture supporting ribbon, classic and Easy interface modes. Links to child pages.

## GUI Architecture and Interface Modes

The JPEXS Free Flash Decompiler (FFDec) user interface is built on top of Java Swing, providing a modular architecture centered around `MainPanel` [src/com/jpexs/decompiler/flash/gui/MainPanel.java:18-118]() and managed by different top-level window implementations depending on user preference. FFDec supports three primary interface layouts: a modern ribbon-based interface (`MainFrameRibbon`), a traditional menu-and-toolbar classic interface (`MainFrameClassic`), and a simplified Easy editing mode (`EasyPanel`).

```mermaid
graph TD
    EntryPoint["Main.java"] --> Choice{Configuration}
    Choice -->|"useRib3 = true"| Ribbon["MainFrameRibbon"]
    Choice -->|"useRib3 = false"| Classic["MainFrameClassic"]
    Choice -->|"Easy Mode"| Easy["EasySwfPanel"]
    
    Ribbon --> MainPanel["MainPanel"]
    Classic --> MainPanel
    Easy --> MainPanel
    
    MainPanel --> TagTree["TagListTree / TagTree"]
    MainPanel --> ContentPanel["CardLayout Content Area"]
    MainPanel --> DetailPanel["DetailPanel"]
```

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:18-118](), [src/com/jpexs/decompiler/flash/gui/Main.java:157-172]()

## Main Application Structure

The main application frame coordinates menus, toolbars, docking panes, and central content switching. Depending on settings in `Configuration` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:153-154](), either `MainFrameRibbon` or `MainFrameClassic` wraps the central `MainPanel`. The view architecture utilizes utility classes to organize tag hierarchies (`TagListTree`, `DumpTree`), pin frequently accessed elements, manage search dialogs across ActionScript and binary data, and handle logging and Substance-based theme skins.

For details, see [Main Application Structure](#3.1).

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:18-118](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:153-154]()

## ActionScript Editing Interface

Editing ActionScript 1, 2, and 3 bytecode and source is handled by dedicated panel components. `ABCPanel` governs ActionScript 3 (ABC) containers, exposing traits lists, method bodies, the ABC explorer, and linkage dialogs. Code views include `DecompiledEditorPane` for high-level source and `ASMSourceEditorPane` for P-code assembly, backed by the simple-parser based code intelligence engine.

For details, see [ActionScript Editing Interface](#3.2).

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:100-110]()

## Tag and Asset Editing

Low-level and media-specific SWF tags can be inspected and modified using generic and specialized editors. `GenericTagPanel` and components under `generictageditors` render property tables for raw fields, while `ImagePanel` and preview renderers handle visual transforms, shape point editing, text formatting, font metrics, and hex/dump views.

For details, see [Tag and Asset Editing](#3.3).

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:110-125](), [src/com/jpexs/decompiler/flash/gui/ImagePanel.java:158-165]()

## Easy Editor GUI

For non-technical users or quick modifications, FFDec provides a simplified "Easy" editing mode. This mode abstracts away raw SWF tag ordering, presenting users with `EasySwfPanel`, timeline modification panels, a library tree table, high-level properties panels, filter editors, and an integrated `UndoManager` workflow.

For details, see [Easy Editor GUI](#3.4).

Sources: [src/com/jpexs/decompiler/flash/gui/MainPanel.java:49-52]()

## Media Playback and Preview

Visual elements, animations, and sound tracks can be previewed directly inside the GUI. `PlayerControls` and `MediaDisplay` implementations handle frame-by-frame timeline playback, sound waveform rendering, and object preview exporting without requiring an external Flash player instance.

```mermaid
graph TD
    UserAction["User Interaction"] --> Controls["PlayerControls"]
    Controls --> Display["MediaDisplay (ImagePanel / PreviewPanel)"]
    Display --> Timeline["Timeline / Frame State"]
    Timeline --> Render["RenderContext & DrawableTag"]
    Controls --> Sound["Sound Playback / Waveform"]
```

Sources: [src/com/jpexs/decompiler/flash/gui/ImagePanel.java:158-165](), [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java:33-35]()

For details, see [Media Playback and Preview](#3.5).

Sources: [src/com/jpexs/decompiler/flash/gui/ImagePanel.java:158-165](), [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java:33-35]()

## Internationalization

All GUI labels, dialog text, error messages, and P-code documentation strings are localized through resource property bundles (`MainFrame.properties`, `AdvancedSettingsDialog.properties`, etc.). The localization system is managed via `AppResources`, supporting runtime language switching and providing developer tools like the `Translator` utility and resource consistency checkers.

For details, see [Internationalization](#3.6).

Sources: [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties:1-30]()

---

