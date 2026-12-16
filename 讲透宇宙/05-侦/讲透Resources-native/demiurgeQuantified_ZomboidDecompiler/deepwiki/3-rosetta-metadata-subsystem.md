<!-- source: DeepWiki mcp.deepwiki.com · repo demiurgeQuantified/ZomboidDecompiler · page 3 Rosetta Metadata Subsystem · fetched 2026-11-16 -->

# Rosetta Metadata Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java](src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java)

</details>



The Rosetta Metadata Subsystem is a core component of `ZomboidDecompiler` designed to ingest, parse, and apply community-driven documentation, parameter names, type hints, and annotations to the decompiled Project Zomboid bytecode. Because raw decompilation often results in obfuscated parameter names (such as `arg0`, `arg1`) and lacks domain-specific documentation, Rosetta files (written in JSON or YAML formats) enrich the output of Vineflower with accurate semantic information.

For details on how metadata is structured, see [Rosetta Data Model](#3.1). For details on file discovery and parsing logic, see [Rosetta Parser](#3.2).

```mermaid
graph TD
    RosettaFiles["Rosetta Files (YAML/JSON)"] -->|Parsed by| RosettaParser["RosettaParser"]
    RosettaParser -->|Builds| DataModel["Rosetta Data Model (RosettaPackage, RosettaClass, etc.)"]
    DataModel -->|Consumed by| RosettaPlugin["RosettaPlugin & RosettaJavadocProvider"]
    RosettaPlugin -->|Injects Javadocs & Names into| Vineflower["Vineflower Decompiler Output"]
```
Sources: `src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:1-89`

---

## Rosetta Data Model

The Rosetta Data Model represents the hierarchical structure of Java packages, classes, methods, constructors, fields, parameters, and return types defined within Rosetta metadata files. Classes such as `RosettaPackage`, `RosettaClass`, `RosettaField`, and `RosettaExecutable` hold metadata attributes such as deprecation flags, notes, and custom names.

For complete details on the underlying Java classes, attributes, and structures, see [Rosetta Data Model](#3.1).

```mermaid
graph TD
    RosettaPackage["RosettaPackage"] -->|Contains| RosettaClass["RosettaClass"]
    RosettaClass -->|Contains| RosettaField["RosettaField"]
    RosettaClass -->|Contains| RosettaMethod["RosettaMethod"]
    RosettaClass -->|Contains| RosettaConstructor["RosettaConstructor"]
    RosettaMethod -->|Contains| RosettaParameter["RosettaParameter"]
    RosettaMethod -->|Contains| RosettaReturn["RosettaReturn"]
    RosettaConstructor -->|Contains| RosettaParameter
```
Sources: `src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:97-185`

---

## Rosetta Parser

The Rosetta Parser subsystem is responsible for traversing metadata directories, identifying valid JSON and YAML resource files, validating version schemas (such as version `1.1`), and translating raw maps into instantiated data model objects. The central driver for this logic is `RosettaParser`, which interacts with external libraries like SnakeYAML and `org.json` to process schema definitions.

For complete details on file walking, stream reading, and mapping logic, see [Rosetta Parser](#3.2).

```mermaid
graph TD
    Directory["Directory Path"] -->|Files.walk| Walk["RosettaParser.parseDirectory"]
    Walk -->|Match .json| Json["RosettaParser.parseJson"]
    Walk -->|Match .yml| Yaml["RosettaParser.parseYaml"]
    Json --> ParseFile["RosettaParser.parseFile"]
    Yaml --> ParseFile
    ParseFile --> Populate["RosettaPackage List"]
```
Sources: `src/main/java/com/github/zomboiddecompiler/rosetta/RosettaParser.java:19-42`

---

