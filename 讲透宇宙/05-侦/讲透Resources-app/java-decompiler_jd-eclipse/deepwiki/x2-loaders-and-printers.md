<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-eclipse · extra page Loaders and Printers · fetched 2026-11-16 -->

# Loaders and Printers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java)
- [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java](org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java)

</details>



This section details the implementations of `jd-core`'s `Loader` and `Printer` APIs within JD-Eclipse. These components form the boundary between Eclipse's classpath representations (ZIP/JAR archives and directories) and `jd-core`'s decompilation pipeline, as well as the mechanism for rendering decompiled tokens into formatted Java source strings with optional line numbers, unicode escaping, and line realignment.

---

## Classpath Loaders (`ZipLoader` and `DirectoryLoader`)

`jd-core` defines a lightweight `Loader` interface to retrieve raw byte arrays of `.class` files using internal type names (e.g., `java/lang/String`). JD-Eclipse provides two concrete implementations located in `org.jd.ide.eclipse.util.loader`: `DirectoryLoader` and `ZipLoader`.

### `DirectoryLoader`
`DirectoryLoader` resolves internal type names against a file system directory root. 
- **Initialization:** Accepts a `File` root directory [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java:21-23]().
- **Existence Check (`canLoad`):** Verifies if `new File(root, internalName + ".class")` exists on disk [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java:44-47]().
- **Loading (`load`):** Opens a `FileInputStream` on the resolved `.class` file, streams its contents into a `ByteArrayOutputStream`, and returns the raw `byte[]` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java:26-42]().

### `ZipLoader`
`ZipLoader` loads and caches entries from ZIP or JAR archives.
- **Initialization:** Reads the entire ZIP input stream upon construction, iterating through `ZipEntry` items and storing non-directory entries into a internal `HashMap<String, byte[]>` keyed by zip entry names [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java:21-50]().
- **Existence Check (`canLoad`):** Queries the in-memory map using `internalName + ".class"` [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java:57-60]().
- **Loading (`load`):** Retrieves the pre-cached byte array directly from the map [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java:52-55]().

### Diagram: Loader Architecture and Flow

```mermaid
graph TD
    JDSourceMapper["JDSourceMapper"] -->|requests internalName| LoaderAPI["org.jd.core.v1.api.loader.Loader"]
    LoaderAPI -->|implemented by| DirectoryLoader["DirectoryLoader"]
    LoaderAPI -->|implemented by| ZipLoader["ZipLoader"]
    
    DirectoryLoader -->|reads file system| FileSys["File System (.class)"]
    ZipLoader -->|parses zip stream| ZipArchive["ZIP / JAR Archive"]
    
    subgraph NaturalLanguageSpace
        DirectoryLoader -->|FileSystemPath| FileSys
        ZipLoader -->|ArchiveCache| ZipArchive
    end
```

Sources:
- `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/DirectoryLoader.java:18-48`
- `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/loader/ZipLoader.java:21-61`

---

## Source Printers (`StringBuilderPrinter` and `LineNumberStringBuilderPrinter`)

`jd-core` outputs decompiled source through the `Printer` API. JD-Eclipse implements this API using `StringBuilderPrinter` and its subclass `LineNumberStringBuilderPrinter`, located in `org.jd.ide.eclipse.util.printer`.

### `StringBuilderPrinter`
`StringBuilderPrinter` accumulates decompiled tokens into a `StringBuilder` buffer (`stringBuffer`) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java:16]().
- **Unicode & Control Character Escaping:** The `escape(String s)` method inspects strings for non-ASCII characters (`> 127`) and control characters (`< 32`), converting them into Java unicode (`\uXXXX`) or octal escape sequences (`\0XX`), while preserving tabs and standard characters [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java:32-65]().
- **Token Rendering:** Implements callbacks for keywords (`printKeyword`), numeric constants (`printNumericConstant`), string constants (`printStringConstant`), declarations (`printDeclaration`), and references (`printReference`), routing string values through the escape filter or appending directly [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java:78-84]().
- **Indentation & Formatting:** Tracks indentation level (`indent()`, `unindent()`) and appends tabs and newlines (`startLine`, `endLine`, `extraLine`) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java:86-92]().

### `LineNumberStringBuilderPrinter`
`LineNumberStringBuilderPrinter` extends `StringBuilderPrinter` to support source line numbering and bytecode line realignment [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java:10]().
- **Line Number Prefixing:** When `showLineNumbers` is enabled, calculates digit padding and prefixes lines with comment blocks containing original line numbers (e.g., `/* 123 */`) [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java:41-87]().
- **Unknown Line Numbers:** Handles `UNKNOWN_LINE_NUMBER` by emitting padded whitespace placeholders [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java:74-76]().
- **Line Realignment:** Overrides `extraLine(int count)` to emit extra blank lines and line number markers when `realignmentLineNumber` is active, matching original bytecode line distributions [org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java:93-105]().

### Diagram: Printer Hierarchy and Rendering Flow

```mermaid
graph TD
    JDCoreDecompiler["jd-core Decompiler"] -->|calls Printer API| StringBuilderPrinter["StringBuilderPrinter"]
    StringBuilderPrinter -->|extends| LineNumberStringBuilderPrinter["LineNumberStringBuilderPrinter"]
    
    StringBuilderPrinter -->|escapes unicode/control chars| Escape["escape(String s)"]
    StringBuilderPrinter -->|appends to buffer| StringBuffer["stringBuffer (StringBuilder)"]
    
    LineNumberStringBuilderPrinter -->|injects line prefixes| LinePrefix["/* lineNumber */"]
    LineNumberStringBuilderPrinter -->|realigns lines| Realignment["extraLine(int count)"]
    
    subgraph CodeEntitySpace
        StringBuilderPrinter -->|renders tokens| StringBuffer
        LineNumberStringBuilderPrinter -->|formats numbers| LinePrefix
    end
```

Sources:
- `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/StringBuilderPrinter.java:12-95`
- `org.jd.ide.eclipse.plugin/src/org/jd/ide/eclipse/util/printer/LineNumberStringBuilderPrinter.java:10-106`

---

