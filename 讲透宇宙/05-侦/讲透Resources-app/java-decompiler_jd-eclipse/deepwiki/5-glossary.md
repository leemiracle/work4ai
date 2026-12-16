<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-eclipse · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.gradle](build.gradle)
- [org.jd.ide.eclipse.plugin/plugin.xml](org.jd.ide.eclipse.plugin/plugin.xml)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java)

</details>



This page defines technical terms, architectural components, classes, and build mechanisms specific to JD-Eclipse and its integration with the Eclipse platform. It serves as a reference for the codebase, architecture, and extension points.

---

## Term Definitions

### Class File Viewer
Eclipse's built-in text editor component responsible for rendering binary Java `.class` files. JD-Eclipse registers its own custom editor extension (`org.jd.ide.eclipse.editors.JDClassFileEditor`) under the name `"JD Class File Viewer"`, replacing or augmenting the default Eclipse viewer via file association settings `README.md:34-38`, `org.jd.ide.eclipse.plugin/plugin.xml:22-31`.

Sources: `README.md:34-38`, `org.jd.ide.eclipse.plugin/plugin.xml:22-31`

### distZip
A Gradle distribution task defined in the root `build.gradle` configuration. It depends on subproject jar generation, flattens internal directory paths by removing root directory prefixes, and packages the final update-site ZIP distribution containing features, plugins, and metadata files `build.gradle:1-38`.

Sources: `build.gradle:1-38`

### Early Startup
An Eclipse platform extension mechanism (`org.eclipse.ui.startup`) that triggers code execution immediately upon workbench initialization. JD-Eclipse uses the `org.jd.ide.eclipse.startup.JDStartupClass` implementation to initialize core components early [org.jd.ide.eclipse.plugin/plugin.xml:4-7]().

Sources: `org.jd.ide.eclipse.plugin/plugin.xml:4-7`

### Feature
An Eclipse packaging unit that groups a set of OSGi bundles (plug-ins) together for distribution and installation. Defined by `org.jd.ide.eclipse.feature` in the build structure and assembled into the `features/` directory during distribution packaging [build.gradle:25-29]().

Sources: `build.gradle:25-29`

### Internal Type Name
The internal binary representation of a Java class name using forward slashes instead of dots (e.g., `java/lang/String`). This format is passed directly from Eclipse's mapping mechanisms into the decompiler pipeline [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:70-74]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:70-74`

### JD-Core
The underlying Java decompiler library (`org.jd.core.v1.ClassFileToJavaSourceDecompiler`) that parses bytecode via a `Loader` API and writes source text to a `Printer` implementation [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:15-40]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:15-40`

### Loader
A JD-Core API interface (`org.jd.core.v1.api.loader.Loader`) implemented by `ZipLoader` and `DirectoryLoader` to load class files from JAR/ZIP archives or directory paths on the classpath [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:16-19]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:16-19`

### OSGi Bundle
The modular runtime component architecture used by Eclipse. JD-Eclipse's core plug-in project `org.jd.ide.eclipse.plugin` is packaged as an OSGi bundle and placed in the `plugins/` directory of the distribution [build.gradle:30-34]().

Sources: `build.gradle:30-34`

### Preference Store
The Eclipse configuration repository (`IPreferenceStore`) used to persist and retrieve user choices such as line number realignment and unicode escaping options [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:24-96](). Default values are initialized via `PreferenceInitializer` [org.jd.ide.eclipse.plugin/plugin.xml:18-20]().

Sources: `org.jd.ide.eclipse.plugin/plugin.xml:18-20`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:24-96`

### Printer
A JD-Core output component. `LineNumberStringBuilderPrinter` accumulates decompiled source text, manages line numbers, handles unicode escaping, and tracks bytecode version metadata [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:20-44]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:20-44`

### realignLineNumbers
A configuration toggle (`PREF_REALIGN_LINE_NUMBERS`) that instructs the decompiler and printer to attempt matching bytecode line numbers with original source line numbers where possible [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:95-101]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:95-101`

### SourceMapper
An Eclipse JDT internal base class (`org.eclipse.jdt.internal.core.SourceMapper`) that JD-Eclipse extends via `JDSourceMapper` to intercept class lookup requests and fallback to bytecode decompilation when source attachments are missing [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:23-48]().

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:23-48`

### Update Site
An Eclipse repository format defined by an XML descriptor (`org.jd.ide.eclipse.site/site.xml`) that groups features and plugins together so Eclipse's update manager can download and install them [build.gradle:35-35]().

Sources: `build.gradle:35-35`

---

## Concept-to-Code Mapping Diagrams

### Architecture Term to Code Entity Mapping

```mermaid
graph TD
    JDCore["\"JD-Core Engine\""] --> DecompilerClass["org.jd.core.v1.ClassFileToJavaSourceDecompiler"]
    SourceMapperTerm["\"SourceMapper Extension\""] --> JDSourceMapperClass["org.jd.ide.eclipse.editors.JDSourceMapper"]
    LoaderTerm["\"Bytecode Loader\""] --> ZipLoaderClass["org.jd.ide.eclipse.util.loader.ZipLoader"]
    LoaderTerm --> DirLoaderClass["org.jd.ide.eclipse.util.loader.DirectoryLoader"]
    PrinterTerm["\"Source Printer\""] --> PrinterClass["org.jd.ide.eclipse.util.printer.LineNumberStringBuilderPrinter"]
    StartupTerm["\"Early Startup Hook\""] --> StartupClass["org.jd.ide.eclipse.startup.JDStartupClass"]

    style JDCore fill:#fff,stroke:#333,stroke-width:2px
    style DecompilerClass fill:#fff,stroke:#333,stroke-width:2px
    style SourceMapperTerm fill:#fff,stroke:#333,stroke-width:2px
    style JDSourceMapperClass fill:#fff,stroke:#333,stroke-width:2px
    style LoaderTerm fill:#fff,stroke:#333,stroke-width:2px
    style ZipLoaderClass fill:#fff,stroke:#333,stroke-width:2px
    style DirLoaderClass fill:#fff,stroke:#333,stroke-width:2px
    style PrinterTerm fill:#fff,stroke:#333,stroke-width:2px
    style PrinterClass fill:#fff,stroke:#333,stroke-width:2px
    style StartupTerm fill:#fff,stroke:#333,stroke-width:2px
    style StartupClass fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `org.jd.ide.eclipse.plugin/plugin.xml:4-7`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:15-44`

### Build and Packaging Term to Gradle Task Mapping

```mermaid
graph TD
    DistZipTerm["\"distZip Distribution Task\""] --> GradleDistBlock["build.gradle: distributions { distZip { ... } }"]
    FeatureTerm["\"Eclipse Feature\""] --> FeatureProject["org.jd.ide.eclipse.feature"]
    BundleTerm["\"OSGi Bundle Plugin\""] --> PluginProject["org.jd.ide.eclipse.plugin"]
    UpdateSiteTerm["\"Update Site XML\""] --> SiteXML["org.jd.ide.eclipse.site/site.xml"]

    style DistZipTerm fill:#fff,stroke:#333,stroke-width:2px
    style GradleDistBlock fill:#fff,stroke:#333,stroke-width:2px
    style FeatureTerm fill:#fff,stroke:#333,stroke-width:2px
    style FeatureProject fill:#fff,stroke:#333,stroke-width:2px
    style BundleTerm fill:#fff,stroke:#333,stroke-width:2px
    style PluginProject fill:#fff,stroke:#333,stroke-width:2px
    style UpdateSiteTerm fill:#fff,stroke:#333,stroke-width:2px
    style SiteXML fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `build.gradle:1-38`