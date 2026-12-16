<!-- source: DeepWiki mcp.deepwiki.com · repo demiurgeQuantified/ZomboidDecompiler · extra page Rosetta & Generic Name Providers · fetched 2026-11-16 -->

# Rosetta & Generic Name Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java)

</details>



## Purpose and Scope

This page covers the variable and parameter renaming architecture used within the Rosetta Vineflower integration. Specifically, it details `RosettaNameProvider`, which translates raw local variable and parameter indices using Rosetta metadata (handling the `this` pointer and wide types), the fallback `RosettaGenericNameProvider` for methods lacking Rosetta metadata, and `RosettaNamingFactory`, which inspects context and dispatches the appropriate name provider during decompilation.

---

## Rosetta Naming Architecture & Dispatch (`RosettaNamingFactory`)

`RosettaNamingFactory` implements Vineflower's `IVariableNamingFactory` interface to supply custom variable name providers for classes and methods being decompiled [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:15-15]().

When Vineflower requests a variable name provider for a specific method via `createFactory(StructMethod method)`, the factory performs the following resolution steps:
1. It looks up the enclosing class in the pre-built class map using the method's qualified name [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:18-18].
2. If no matching `RosettaClass` is found, it falls back to `RosettaGenericNameProvider` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:19-21].
3. If the class exists, it searches for a matching `RosettaExecutable` (method or constructor) using `VineflowerUtils.getMatchingExecutable` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:23-23].
4. If no matching executable is found in the Rosetta metadata, it falls back to `RosettaGenericNameProvider` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:25-27].
5. Otherwise, it instantiates and returns a `RosettaNameProvider` supplied with the matched executable, the current class from the decompiler context, and the method [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:29-34].

```mermaid
graph TD
    A["StructMethod method"] --> B["RosettaNamingFactory.createFactory"]
    B --> C{"class found in classes map?"}
    C -->|No| D["RosettaGenericNameProvider"]
    C -->|Yes| E{"VineflowerUtils.getMatchingExecutable"}
    E -->|Not Found| D
    E -->|Found| F["RosettaNameProvider"]

    subgraph "Code Entities"
    B
    C
    D
    E
    F
    end

    Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:15-34]()
```

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:15-41]()

---

## Rosetta Name Provider (`RosettaNameProvider`)

`RosettaNameProvider` extends `AbstractRosettaNameProvider` to rename method parameters and local variables using community-provided names stored in Rosetta metadata [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:14-14].

### Index Translation (`getTrueVariableIndex`)

A key challenge when mapping bytecode local variable indices to Rosetta parameter definitions is accounting for:
- The implicit `this` pointer in non-static methods [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:22-22].
- Wide types (`long` and `double`), which occupy two local variable slots in bytecode (`index` increments by 2) [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:21-21, 37-39].

`getTrueVariableIndex(int index)` adjusts raw bytecode variable indices to align with the parameter list defined in `RosettaExecutable` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:26-44]:
1. For instance methods where parameters are present, the raw index is decremented by `1` to bypass the `this` reference [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:26-30].
2. It iterates through the parameter list, decrementing the adjusted index for any preceding `long` or `double` parameters that consume extra slot widths [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:35-42].

```mermaid
graph TD
    A["Raw Bytecode Index (var)"] --> B{"Is Instance Method & Parameters > 0?"}
    B -->|Yes| C["Subtract 1 for 'this' pointer"]
    B -->|No| D["Keep Raw Index"]
    C --> E["Iterate Parameters & Adjust for wide types (long/double)"]
    D --> E
    E --> F["True Parameter Index"]

    subgraph "Code Entities"
    A
    B
    C
    D
    E
    F
    end

    Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:26-44]()
```

### Renaming Logic

- **`rename`**: If local variable table attributes exist in the bytecode (`StructMethod.getLocalVariableAttr()`), it uses them directly [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:48-51]. Otherwise, it maps unknown local variables (those outside parameter indices) and delegates assignment to `assignUnknownVariableNames` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:53-69].
- **`renameAbstractParameter` / `renameParameter`**: Translates parameter names by translating the raw parameter index via `getTrueVariableIndex`, retrieving the name from the `RosettaExecutable` parameter list, and sanitizing it through `VineflowerUtils.renameParameterIfNeeded` [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:73-90].

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:1-97]()

---

## Generic Fallback Name Provider (`RosettaGenericNameProvider`)

When a class or specific method has no corresponding Rosetta metadata entry, `RosettaGenericNameProvider` serves as the fallback name provider [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:11-12].

- It checks if the underlying `StructMethod` contains local variable attributes (`getLocalVariableAttr()`), returning those names if present [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:14-18].
- If no debug attributes exist, it collects unknown variables and delegates to `assignUnknownVariableNames` to generate fallback variable names [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:20-30].

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:1-38]()

---

## Summary of Name Provider Collaborations

| Component | Class Path | Role |
| :--- | :--- | :--- |
| **RosettaNamingFactory** | `com.github.zomboiddecompiler.rosetta.vineflower.RosettaNamingFactory` | Factory implementing `IVariableNamingFactory` to inspect context and choose between Rosetta and generic providers. [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:15-15]() |
| **RosettaNameProvider** | `com.github.zomboiddecompiler.rosetta.vineflower.RosettaNameProvider` | Renames parameters and local variables using `RosettaExecutable` metadata, handling `this` pointers and wide types. [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:14-14]() |
| **RosettaGenericNameProvider**| `com.github.zomboiddecompiler.rosetta.vineflower.RosettaGenericNameProvider` | Fallback provider for methods lacking Rosetta definitions. [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:11-12]() |

Sources: [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNamingFactory.java:15-41](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaNameProvider.java:14-97](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/RosettaGenericNameProvider.java:11-38]()

---

