<!-- source: DeepWiki mcp.deepwiki.com · repo demiurgeQuantified/ZomboidDecompiler · page 4 Vineflower Plugin Integration · fetched 2026-11-16 -->

# Vineflower Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java)

</details>



## Purpose and Scope
This page provides an overview of the `com.github.zomboiddecompiler.rosetta.vineflower` package, which integrates the Rosetta metadata subsystem with the Vineflower decompiler [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:1-104](). The integration encompasses plugin lifecycle registration via service providers, custom variable and parameter naming factories, javadoc providers for injecting community documentation, and helper utilities.

As a parent page, this overview outlines the high-level architecture and links to child pages for detailed technical breakdowns.

Sources:
- `src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java`

---

## 4.1 RosettaPlugin & Plugin Options
The `RosettaPlugin` class implements Vineflower's `Plugin` interface [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:18] to register custom renaming strategies and configuration options. It loads Rosetta metadata packages from a specified directory via `RosettaParser` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:62-75] or from direct decompiler context property injections (`rosetta:namespaces`) [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java:83-95].

For full details on service registration, configuration options, and namespace loading, see [RosettaPlugin & Plugin Options](#4.1).

Sources:
- `src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java`

---

## 4.2 Variable & Parameter Naming
Vineflower invokes naming factories provided by plugins to restore original parameter and local variable names using Rosetta definitions. The renaming pipeline spans base name generation, collision resolution, type formatting, and specialized name index translation.

```mermaid
graph TD
    A["Plugin Initialization"] --> B["RosettaNamingFactory"]
    B --> C["RosettaNameProvider"]
    B --> D["Generic Name Providers"]
    C --> E["AbstractRosettaNameProvider"]
    E --> F["Type Namers (ITypeNameProvider)"]
```
*Figure 4.1: Variable and parameter naming subsystem hierarchy.*

For deep dives into the name resolution logic, reserved words handling, and type namers, see [Variable & Parameter Naming](#4.2).

Sources:
- `src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java`

---

## 4.3 Javadoc Injection & VineflowerUtils
To enrich output classes, fields, and methods with community documentation, `RosettaJavadocProvider` implements Vineflower's Javadoc extension hooks. It partners with a `JavadocBuilder` to format strings correctly and uses matching utilities in `VineflowerUtils` to map bytecode elements to Rosetta structures.

```mermaid
graph TD
    A["RosettaJavadocProvider"] --> B["JavadocBuilder"]
    A --> C["VineflowerUtils"]
    C --> D["Bytecode to Rosetta Mapping"]
```
*Figure 4.2: Javadoc injection workflow.*

For detailed explanations of documentation formatting and signature matching, see [Javadoc Injection & VineflowerUtils](#4.3).

Sources:
- `src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaPlugin.java`

---

