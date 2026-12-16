<!-- source: DeepWiki mcp.deepwiki.com · repo REAndroid/APKEditor · page 4 Output Formats · fetched 2026-11-16 -->

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java](src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java](src/main/java/com/reandroid/apkeditor/info/InfoWriter.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java)
- [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java](src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java)
- [src/main/resources/strings/strings-fr.properties](src/main/resources/strings/strings-fr.properties)
- [src/main/resources/strings/strings.properties](src/main/resources/strings/strings.properties)

</details>



This page documents the various output formats available in APKEditor for displaying and exporting APK information and decompiled resources. When using the `info` command or the `decode` command, APKEditor allows outputting data in different structured formats to facilitate both human readability and machine processing.

## Output Format Architecture

APKEditor implements a Strategy pattern for handling different output formats, primarily through the `InfoWriter` hierarchy for the `info` command. The abstract `InfoWriter` class defines the interface for all output writers, which is then implemented by format-specific classes.

### InfoWriter Class Hierarchy

```mermaid
classDiagram
    class "InfoWriter" {
        <<abstract>>
        +writeStringPool(String, StringPool)
        +writeXmlDocument(String, ResXmlDocument)
        +writeCertificates(List~CertificateBlock~, boolean)
        +writeDexInfo(DexFile, boolean)
        +writeResources(ResourceEntry, boolean)
        +writePackageNames(Collection~PackageBlock~)
        +writeEntries(String, List~Entry~)
        +writeArray(String, Object[])
        +writeNameValue(String, Object)
        +flush()
    }
    
    class "InfoWriterJson" {
        -JSONWriter mJsonWriter
        -JSONObject mJsonObject
        +writeResources(PackageBlock, List~String~, boolean)
        +writeEntry(Entry)
    }
    
    class "InfoWriterXml" {
        -KXmlSerializer mSerializer
        -int mIndent
        +writeDexLayout(KXmlSerializer, DexLayout)
        +writeSectionInfo(KXmlSerializer, DexLayout)
    }
    
    class "InfoWriterText" {
        +writeElement(ResXmlElement)
        +writeAttribute(int, ResXmlAttribute)
    }
    
    "InfoWriter" <|-- "InfoWriterJson"
    "InfoWriter" <|-- "InfoWriterXml"
    "InfoWriter" <|-- "InfoWriterText"
```

Sources: [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:37-72](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:41-52](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java:48-55](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java:43-47]()

## Available Output Formats

APKEditor supports several primary output formats defined in `DecompileOptions` and `InfoOptions`:

1.  **XML Format (`-t xml`)**: The default format for decompilation. It converts binary Android XMLs back to readable XML and extracts resources into `res/values/` files. [XML and Text Output](#4.1).
2.  **JSON Format (`-t json`)**: Represents the entire resource table, manifest, and DEX markers as a JSON structure. [JSON Output](#4.2).
3.  **Text Format**: Used primarily by the `info` command for console-friendly, indented plain-text output.
4.  **Raw Format (`-t raw`)**: Keeps resources in their original binary format but organizes them into a directory structure.
5.  **Signature Format (`-t sig`)**: Specifically used to dump or restore APK signature blocks and certificates.

### Decompile Type Selection

The `-t` flag in `DecompileOptions` controls the output strategy used by the `Decompiler`.

```mermaid
graph LR
    subgraph "DecompileOptions"
        TYPE_XML["TYPE_XML (xml)"]
        TYPE_JSON["TYPE_JSON (json)"]
        TYPE_RAW["TYPE_RAW (raw)"]
        TYPE_SIG["TYPE_SIG (sig)"]
    end

    TYPE_XML --> XML_OUT["ResXmlDocument / res/values/*.xml"]
    TYPE_JSON --> JSON_OUT["ResourceTable.json / split-json"]
    TYPE_RAW --> RAW_OUT["Binary .arsc / .xml / .png"]
    TYPE_SIG --> SIG_OUT["Signature Block / .cer"]
```

Sources: [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:46-55](), [src/main/resources/strings/strings.properties:42-44]()

## Format Details

### XML and Text Output
The XML format is designed for compatibility with standard Android build tools. It uses `KXmlSerializer` to reconstruct the `ResXmlDocument` hierarchy. The Text format, implemented in `InfoWriterText`, provides a "dump" style view of internal structures like the `StringPool`.

- **String Pool**: Lists unique strings, their encoding (UTF-8/UTF-16), and styles.
- **Manifest**: Serializes `ResXmlElement` and `ResXmlAttribute` into a standard readable format.

For details, see [XML and Text Output](#4.1).

Sources: [src/main/java/com/reandroid/apkeditor/info/InfoWriterText.java:50-83](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterXml.java:58-87]()

### JSON Output
The JSON format is generated by `InfoWriterJson`. It is highly structured and ideal for automated tools. It includes `DexFile` versions, `Marker` objects (DEX markers), and full `PackageBlock` contents.

- **Split JSON**: Large resource tables can be partitioned using the `-split-json` flag to avoid massive single files.
- **DEX Markers**: Captures toolchain information (e.g., R8, D8 versioning) embedded in DEX files.

For details, see [JSON Output](#4.2).

Sources: [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:89-99](), [src/main/java/com/reandroid/apkeditor/decompile/DecompileOptions.java:57-58]()

### Signature and Raw Formats
- **Raw**: Useful for debugging resource obfuscation or when the user wants to manually handle binary resources without decompilation overhead.
- **Sig**: Targeted at signature migration. It allows extracting the `ApkSignatureBlock` and `CertificateBlock` into a directory, which can later be restored during the build process using `-sig`.

Sources: [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:43-49](), [src/main/resources/strings/strings.properties:32]()

## Common Implementation Details

All `InfoWriter` implementations utilize shared logic for processing low-level ARSC and DEX entities:

1.  **Value Resolution**: `getValueAsString(Value)` handles the conversion of `ValueType.REFERENCE`, `ValueType.ATTRIBUTE`, and `ValueType.STRING` into their textual representation.
2.  **Hex Formatting**: Uses `HexUtil` for consistent 8-digit hexadecimal resource IDs (e.g., `0x7f010000`).
3.  **Base64 Support**: Certificates can be optionally output as Base64 strings using `toBase64(byte[])`.

Sources: [src/main/java/com/reandroid/apkeditor/info/InfoWriter.java:93-112](), [src/main/java/com/reandroid/apkeditor/info/InfoWriterJson.java:80-82]()

---

