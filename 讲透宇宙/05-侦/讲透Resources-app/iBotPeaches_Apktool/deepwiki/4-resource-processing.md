<!-- source: DeepWiki mcp.deepwiki.com · repo iBotPeaches/Apktool · page 4 Resource Processing · fetched 2026-11-16 -->

# Resource Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java)

</details>



This document describes the resource processing subsystem in Apktool. It covers how Apktool decodes and reconstructs Android application resources, focusing on the dual-pipeline approach for resource tables (`resources.arsc`) and resource files (XML, PNG, etc.).

**Scope:**  
- This page covers the decoding and transformation of Android resources, including the parsing of the resource table, decoding of individual files, and the generation of human-readable resource outputs.
- For details on the overall APK decode/build pipeline, see [APK Processing](#3).
- For specifics on the ARSC resource table, resource values, and identity qualifiers, see [Android Resource Table (ARSC)](#4.1).
- For binary and text XML resource handling, see [XML Resource Handling](#4.2).
- For file-level decoding logic and stream decoders, see [Resource File Decoding](#4.3).

---

## Purpose of Resource Processing

Android APKs store resources in both a binary resource table (`resources.arsc`) and as individual files (e.g., XML layouts, PNG images). Apktool's resource processing system is responsible for:

- Decoding the binary resource table into structured, editable XML files.
- Decoding and transforming individual resource files (binary XML, 9-patch PNGs, etc.) into human-readable formats.
- Mapping resource metadata to file outputs and maintaining resource integrity for later rebuilding.
- Managing framework resources required for decoding system-dependent applications.

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:1-50]()  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:53-75]()  

---

## High-Level Architecture

The resource processing subsystem is composed of several key classes and workflows. The following diagram maps the main code entities to their roles in the resource processing pipeline.

### Diagram: "Resource Processing Pipeline (Code Entities)"

```mermaid
graph TD
    subgraph "APK_Input"
        APK_File["ApkFile"]
        ARSC["resources.arsc"]
        res_files["res/*"]
    end

    subgraph "Resource_Table_Decoding"
        ResDecoder["ResDecoder"]
        ResTable["ResTable"]
        BinaryResourceParser["BinaryResourceParser"]
    end

    subgraph "File_Decoding"
        ResFileDecoder["ResFileDecoder"]
        ResStreamDecoder["ResStreamDecoder"]
        ResNinePatchStreamDecoder["ResNinePatchStreamDecoder"]
        ResXmlPullStreamDecoder["ResXmlPullStreamDecoder"]
        ResRawStreamDecoder["ResRawStreamDecoder"]
    end

    APK_File --> ARSC
    APK_File --> res_files

    ARSC --> BinaryResourceParser
    BinaryResourceParser --> ResTable
    ResDecoder --> ResTable

    res_files --> ResFileDecoder
    ResFileDecoder --> ResStreamDecoder
    ResStreamDecoder --> ResNinePatchStreamDecoder
    ResStreamDecoder --> ResXmlPullStreamDecoder
    ResStreamDecoder --> ResRawStreamDecoder
```

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:36-96]()  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:53-70]()  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java:1-60]()  

---

## Resource Decoding Workflow

The resource decoding process is orchestrated by the `ResDecoder` class [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:53-76](). The workflow consists of two main branches:

1. **Resource Table Decoding:**  
   - The binary `resources.arsc` file is parsed into an in-memory `ResTable` structure via `ResTable.load()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:81-81]().
   - For details, see [Android Resource Table (ARSC)](#4.1).

2. **Resource File Decoding:**  
   - Each resource entry representing a file (e.g., `ResFileReference`) is examined and routed to the appropriate decoder based on its type [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:106-110]().
   - For details, see [Resource File Decoding](#4.3).

### Diagram: "Resource Decoding Flow"

```mermaid
flowchart TD
    ResDecoder_decode["ResDecoder.decodeResources"]
    ResTable_load["ResTable.load"]
    ResFileDecoder_decode["ResFileDecoder.decode"]
    ValuesXmls["generateValuesXmls"]

    ResDecoder_decode --> ResTable_load
    ResDecoder_decode -->|Iterates ResFileReference| ResFileDecoder_decode
    ResDecoder_decode -->|Serializes Values| ValuesXmls
```

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:76-125]()  

---

## Resource File Decoding: Type Routing

The `ResFileDecoder` class determines the type of each resource file and dispatches it to the correct decoder. The routing logic is primarily based on file extension and resource type.

| File Extension | Resource Type | Decoder Type (`ResFileDecoder.Type`) | Output Format |
| :--- | :--- | :--- | :--- |
| `.xml`, `.xsd` | Not `raw` | `BINARY_XML` | Human-readable XML |
| `.9.png` | Any | `PNG_9PATCH` | PNG with 9-patch chunks |
| Other | Any | `UNKNOWN` | Raw copy (fallback) |

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:86-95]()  

---

## Error Handling and Fallbacks

- **Missing Files:** If a resource entry points to a file that does not exist in the input directory, file decoders gracefully handle the missing payload.
- **Decoding Failures:** If a binary XML is malformed, exception handlers catch parsing errors and trigger appropriate fallbacks.
- **Table Consistency:** Unparseable or problematic entries are handled to maintain table consistency during round-tripping.

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:112-116]()

---

## Relationship to Other Systems

- **XML Handling:** Uses `ResXmlSerializer` to generate values XMLs and publicized resources [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:120-124](). For details, see [XML Resource Handling](#4.2).
- **Configuration:** Uses `ResConfig` and qualifiers to determine output directory paths (e.g., `res/values-v21/`) via qualifier formatting [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:150-168]().
- **Building:** The `ApkBuilder` uses tool invocations to re-compile these processed resources back into binary form.

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:120-168]()

---

## Summary Table: Key Classes and Responsibilities

| Class Name | Responsibility | File Path |
| :--- | :--- | :--- |
| `ResDecoder` | Orchestrates the high-level resource decoding process | [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java]() |
| `ResTable` | Manages the in-memory representation of `resources.arsc` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java]() |
| `ResFileDecoder` | Routes and decodes individual resource files (XML, 9-patch) | [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java]() |
| `BinaryResourceParser` | Specialized parser for `resources.arsc` and binary XML streams | [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java]() |

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:53-70]()  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java:1-50]()  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:1-50]()  

---

## See Also

- [Android Resource Table (ARSC)](#4.1)
- [XML Resource Handling](#4.2)
- [Resource File Decoding](#4.3)

---

