<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-eclipse · extra page JDClassFileEditor and JDSourceMapper · fetched 2026-11-16 -->

# JDClassFileEditor and JDSourceMapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java)

</details>



This leaf wiki page covers the implementation details of `JDClassFileEditor` and `JDSourceMapper` within the `org.jd.ide.eclipse.plugin` project. These classes replace Eclipse's native Class File Viewer and hook into the Eclipse Java Development Tools (JDT) source mapping infrastructure to drive the JD-Core decompilation pipeline.

---

## Purpose and Scope

When an end-user opens a `.class` file lacking attached source code in Eclipse, `JDClassFileEditor` intercepts the editor input lifecycle, sets up a custom `JDSourceMapper` instance, and cleans up standard JDT buffers. `JDSourceMapper` extends Eclipse's internal `SourceMapper` to locate class bytes, query the preference store for decompilation settings, delegate execution to `ClassFileToJavaSourceDecompiler`, configure loaders and printers, and optionally append a metadata footer containing file locations, compiler versions, and JD-Core version identifiers.

---

## 1. `JDClassFileEditor`: Replacing the Class File Viewer

`JDClassFileEditor` inherits from `org.eclipse.jdt.internal.ui.javaeditor.ClassFileEditor` and implements `IPropertyChangeListener` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:49](). It registers itself as a listener on the plug-in's preference store upon instantiation [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:50-55] and unregisters upon disposal [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:158-160].

### Editor Input Lifecycle and Buffer Cleanup

When an editor input is assigned via `doSetInput(IEditorInput input)`, the editor checks whether the input is an instance of `IFileEditorInput` or `IClassFileEditorInput` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:58-72]. It cleans up any existing JDT internal buffers and initializes the source mapper before delegating to `super.doSetInput(input)` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:74].

Buffer cleanup uses reflection to invoke `removeBuffer` on Eclipse's singleton `BufferManager`, preventing stale binary buffers from overriding decompiled output [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:77-92].

```mermaid
sequenceDiagram
    title "Editor Input and Source Mapper Setup"
    participant EclipseUI as "Eclipse UI"
    participant JDClassFileEditor as "JDClassFileEditor"
    participant BufferManager as "BufferManager"
    participant PackageFragmentRoot as "PackageFragmentRoot"
    participant JDSourceMapper as "JDSourceMapper"

    EclipseUI->>JDClassFileEditor: doSetInput(IEditorInput input)
    JDClassFileEditor->>JDClassFileEditor: cleanupBuffer(IClassFile file)
    JDClassFileEditor->>BufferManager: getBuffer(file)
    BufferManager-->>JDClassFileEditor: IBuffer buffer
    JDClassFileEditor->>BufferManager: removeBuffer(buffer) [reflection]
    JDClassFileEditor->>JDClassFileEditor: setupSourceMapper(IClassFile file)
    JDClassFileEditor->>PackageFragmentRoot: getPath() / getSourceAttachmentPath()
    PackageFragmentRoot-->>JDClassFileEditor: basePath, sourcePath, rootPath
    JDClassFileEditor->>JDSourceMapper: new JDSourceMapper(baseFile, sourcePath, sourceRootPath, options)
    PackageFragmentRoot->>PackageFragmentRoot: setSourceMapper(JDSourceMapper)
    JDClassFileEditor->>EclipseUI: super.doSetInput(input)
```
*Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java`*

---

## 2. `JDSourceMapper`: Source Resolution and Decompilation

`JDSourceMapper` extends `org.eclipse.jdt.internal.core.SourceMapper` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:35] to intercept calls requesting source code for binary types.

### `findSource` Fallback over `rootPaths`

When Eclipse requests source via `findSource(String javaSourcePath)`, `JDSourceMapper` inspects the parent container's `rootPaths` collection [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:54-67]:
1. If `rootPaths` is `null`, it falls back to `super.findSource(javaSourcePath)` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:58-59].
2. If `rootPaths` contains entries, it iterates over each path, prepending it to `javaSourcePath` until source is found [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:60-67].
3. If standard mapping fails and the path ends with `.java`, it extracts the internal type name and invokes `decompile(this.basePath.getAbsolutePath(), internalTypeName)` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:69-80].

### Configuration Options and Decompilation Flow

The `decompile` method retrieves user preferences from `JavaDecompilerPlugin` and sets up the appropriate loader (`ZipLoader` for `.jar`/`.zip` containers or `DirectoryLoader` for file system folders) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:91-118].

```mermaid
graph TD
    sublink["JDSourceMapper.findSource()"] --> checkNull{"rootPaths == null?"}
    checkNull -- Yes --> superFind["super.findSource(javaSourcePath)"]
    checkNull -- No --> iterRoots["Iterate rootPaths"]
    iterRoots --> prependPath["super.findSource(rootPath + / + javaSourcePath)"]
    
    superFind --> found{"Source Found?"}
    prependPath --> found
    
    found -- Yes --> returnSource["Return char[] source"]
    found -- No --> checkSuffix{"Ends with .java?"}
    
    checkSuffix -- Yes --> extractName["Extract internalTypeName"]
    extractName --> decompileCall["decompile(basePath, internalTypeName)"]
    decompileCall --> loadPrefs["Load Preferences: realign, unicode, lines, metadata"]
    loadPrefs --> initLoader{"base.isFile()?"}
    
    initLoader -- Yes --> zipLoader["ZipLoader(base)"]
    initLoader -- No --> dirLoader["DirectoryLoader(base)"]
    
    zipLoader --> runDecompile["DECOMPILER.decompile(loader, printer, internalTypeName, configuration)"]
    dirLoader --> runDecompile
    
    runDecompile --> appendMeta{"showMetaData == true?"}
    appendMeta -- Yes --> addMetadata["Append Location, Compiler Version, JD-Core Version"]
    appendMeta -- No --> returnChars["Return char[] from printer"]
    addMetadata --> returnChars
```
*Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java`*

---

## 3. Metadata Footer Generation

When `showMetaData` is enabled in preferences, `JDSourceMapper` appends a comment block to the end of the decompiled source buffer [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:131-159]. This footer includes:
- **Location**: Absolute path to the class file container or directory, with `\u` escape sequences sanitized to prevent parser errors [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:133-137].
- **Java Compiler Version**: Mapped major and minor class file version numbers (e.g., mapping major versions like `52` to Java `8`) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:138-154].
- **JD-Core Version**: The underlying decompiler version string obtained from `JavaDecompilerPlugin.VERSION_JD_CORE` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:155-158].

---

## Summary of Key Classes

| Class Name | Package | Role |
| :--- | :--- | :--- |
| `JDClassFileEditor` | `org.jd.ide.eclipse.editors` | Replaces Eclipse `ClassFileEditor`, manages buffer lifecycle, and instantiates `JDSourceMapper` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java:31-49]. |
| `JDSourceMapper` | `org.jd.ide.eclipse.editors` | Extends JDT `SourceMapper` to handle class file fallback search, preference configuration, and JD-Core invocation [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:35]. |
| `ClassFileToJavaSourceDecompiler` | `org.jd.core.v1` | Core JD library decompiler engine invoked by `JDSourceMapper` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:40]. |
| `LineNumberStringBuilderPrinter` | `org.jd.ide.eclipse.util.printer` | Printer implementation receiving token streams and formatting lines [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java:44]. |

Sources: `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDClassFileEditor.java`, `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/editors/JDSourceMapper.java`

---

