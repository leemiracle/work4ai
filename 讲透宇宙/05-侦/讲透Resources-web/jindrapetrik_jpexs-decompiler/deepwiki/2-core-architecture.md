<!-- source: DeepWiki mcp.deepwiki.com · repo jindrapetrik/jpexs-decompiler · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/CustomConfigurationKeys.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/xfl/XFLConverter.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SWFStreamTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/SWFStreamTest.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java](src/com/jpexs/decompiler/flash/console/CommandLineArgumentParser.java)
- [src/com/jpexs/decompiler/flash/console/CommandLineHelp.java](src/com/jpexs/decompiler/flash/console/CommandLineHelp.java)
- [src/com/jpexs/decompiler/flash/console/help.txt](src/com/jpexs/decompiler/flash/console/help.txt)
- [src/com/jpexs/decompiler/flash/gui/ErrorLogFrame.java](src/com/jpexs/decompiler/flash/gui/ErrorLogFrame.java)
- [src/com/jpexs/decompiler/flash/gui/FolderListPanel.java](src/com/jpexs/decompiler/flash/gui/FolderListPanel.java)
- [src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java](src/com/jpexs/decompiler/flash/gui/GenericTagTreePanel.java)
- [src/com/jpexs/decompiler/flash/gui/ImagePanel.java](src/com/jpexs/decompiler/flash/gui/ImagePanel.java)
- [src/com/jpexs/decompiler/flash/gui/LoadFromMemoryFrame.java](src/com/jpexs/decompiler/flash/gui/LoadFromMemoryFrame.java)
- [src/com/jpexs/decompiler/flash/gui/Main.java](src/com/jpexs/decompiler/flash/gui/Main.java)
- [src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java](src/com/jpexs/decompiler/flash/gui/MainFrameMenu.java)
- [src/com/jpexs/decompiler/flash/gui/MainPanel.java](src/com/jpexs/decompiler/flash/gui/MainPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PinButton.java](src/com/jpexs/decompiler/flash/gui/PinButton.java)
- [src/com/jpexs/decompiler/flash/gui/PinsPanel.java](src/com/jpexs/decompiler/flash/gui/PinsPanel.java)
- [src/com/jpexs/decompiler/flash/gui/PreviewPanel.java](src/com/jpexs/decompiler/flash/gui/PreviewPanel.java)
- [src/com/jpexs/decompiler/flash/gui/TreeNodeType.java](src/com/jpexs/decompiler/flash/gui/TreeNodeType.java)
- [src/com/jpexs/decompiler/flash/gui/dumpview/DumpTree.java](src/com/jpexs/decompiler/flash/gui/dumpview/DumpTree.java)
- [src/com/jpexs/decompiler/flash/gui/graphics/asclasslink16.png](src/com/jpexs/decompiler/flash/gui/graphics/asclasslink16.png)
- [src/com/jpexs/decompiler/flash/gui/graphics/asclasslink32.png](src/com/jpexs/decompiler/flash/gui/graphics/asclasslink32.png)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/AdvancedSettingsDialog_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_cs.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_de.properties)
- [src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties](src/com/jpexs/decompiler/flash/gui/locales/MainFrame_sk.properties)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTree.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTree.java)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeCellRenderer.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeCellRenderer.java)
- [src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeModel.java](src/com/jpexs/decompiler/flash/gui/taglistview/TagListTreeModel.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTree.java](src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTree.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTreeModel.java](src/com/jpexs/decompiler/flash/gui/tagtree/AbstractTagTreeModel.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTree.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTree.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeContextMenu.java)
- [src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeModel.java](src/com/jpexs/decompiler/flash/gui/tagtree/TagTreeModel.java)

</details>



This page provides an overview of the core `ffdec_lib` library architecture, which handles the SWF container model, binary stream parsing, tag hierarchies, timeline states, configuration systems, and shared helper utilities. 

For user interface details, see [User Interface](#3). For ActionScript decompilation specifics, see [ActionScript Decompilation](#4).

## 2.1. SWF File Processing

The core data model for SWF files centers around the `SWF` class (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:17-123]()`), which coordinates binary streams, tag parsing, compression handling, and caching. Binary parsing and serialization are performed by `SWFInputStream` (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java]()`) and `SWFOutputStream` (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java]()`), supporting various compression formats including ZLIB, LZMA, and Harman encryption (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/harman/HarmanSwfEncrypt.java]()`).

**SWF Processing Pipeline**

```mermaid
graph TD
    SWFInputStream["SWFInputStream"] --> SWFParser["SWF Parser"]
    SWFParser --> SWFHeader["SWF Header"]
    SWFParser --> ReadOnlyTagList["ReadOnlyTagList"]
    ReadOnlyTagList --> SWF["SWF"]
    SWF --> Timeline["Timeline"]
    SWF --> SWFOutputStream["SWFOutputStream"]
```

For detailed information on bit-level I/O, header structures, compression codecs, and disk caching helpers, see [SWF File Processing](#2.1).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:17-123](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFInputStream.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWFOutputStream.java]()

## 2.2. Tag System and Timeline

SWF files are structured as a sequential list of records known as tags. The base `Tag` class (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java:1-27]()`) defines common tag metadata and binary serialization interfaces. The timeline system (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/timeline/Timeline.java]()`) evaluates these tags across frames and depths using `Frame` and `DepthState` records.

**Tag and Timeline Structure**

```mermaid
graph TD
    SWF["SWF"] --> TagList["ReadOnlyTagList"]
    TagList --> Tag["Tag"]
    Tag --> CharacterTag["CharacterTag"]
    Tag --> ControlTag["ControlTag"]
    Tag --> ABCContainerTag["ABCContainerTag"]
    SWF --> Timeline["Timeline"]
    Timeline --> Frame["Frame"]
    Frame --> DepthState["DepthState"]
```

For detailed information on character/display tags (shapes, sprites, buttons, images), primitive types, bitmap filters, fonts, and the complete tag hierarchy, see [Tag System and Timeline](#2.2).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/Tag.java:1-27](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:17-123]()

## 2.3. Configuration and Settings

The configuration subsystem (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:57-192]()`) manages application-wide preferences, compiler flags, export options, and limits using type-safe `ConfigurationItem<T>` instances. It supports multiple persistence backends, including modern TOML storage (`[libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java]()`) and legacy storage (`LegacyConfigurationStorage`), alongside per-SWF custom settings (`SwfSpecificCustomConfiguration`).

**Configuration Architecture**

```mermaid
graph TD
    Configuration["Configuration"] --> ConfigurationItem["ConfigurationItem<T>"]
    ConfigurationItem --> TomlConfigurationStorage["TomlConfigurationStorage"]
    ConfigurationItem --> LegacyConfigurationStorage["LegacyConfigurationStorage"]
    Configuration --> SwfSpecificCustomConfiguration["SwfSpecificCustomConfiguration"]
```

For details on setting storage, preference dialog integration, and SWF-specific profiles, see [Configuration and Settings](#2.3).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/Configuration.java:57-192](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/configuration/TomlConfigurationStorage.java]()

## 2.4. Helpers and Bundled Libraries

The core library incorporates numerous shared utilities (such as `Helper`, `Path`, `ReflectionTools`, and `Cache`) and plugin hook mechanisms (`SWFDecompilerPlugin`). It also bundles several third-party libraries under `libsrc/` (e.g., `jsyntaxpane`, `gnujpdf`, LZMA decoders, TrueType font utilities, and GUI extensions).

**Helper and Library Ecosystem**

```mermaid
graph TD
    ffdec_lib["ffdec_lib Core"] --> Helper["Helper / ReflectionTools / Path / Cache"]
    ffdec_lib --> SWFDecompilerPlugin["SWFDecompilerPlugin"]
    ffdec_lib --> BundledLibs["Third-party libsrc<br/>(jsyntaxpane, gnujpdf, LZMA, ttf)"]
```

For details on shared helpers, plugin architectures, and bundled third-party projects, see [Helpers and Bundled Libraries](#2.4).

Sources: [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/SWFDecompilerPlugin.java](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/SWF.java:17-123]()

---

