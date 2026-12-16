<!-- source: DeepWiki mcp.deepwiki.com · repo demiurgeQuantified/ZomboidDecompiler · extra page AbstractRosettaNameProvider & Type Namers · fetched 2026-11-16 -->

# AbstractRosettaNameProvider & Type Namers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java](src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java)
- [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/ITypeNameProvider.java](src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/ITypeNameProvider.java)

</details>



## Purpose and Scope
This page details the variable and type naming subsystem used during Vineflower decompilation. Specifically, it covers `AbstractRosettaNameProvider`, which provides shared logic for assigning clean variable names, handling scope collisions, and filtering reserved names. It also documents `ITypeNameProvider` along with its concrete implementations: `DefaultTypeNameProvider` and `ZomboidTypeNameProvider`.

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:1-114](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/ITypeNameProvider.java:1-15](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java:1-113](), [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:1-44]()`

---

## 1. Architecture & Subsystem Overview
The variable renaming subsystem bridges Vineflower's variable lifecycle management with semantic type-to-name inference. 

- `IVariableNameProvider`: The base Vineflower interface for providing variable names.
- `AbstractRosettaNameProvider`: An abstract base implementation providing common variable name generation, reserved name protection, and collision resolution.
- `ITypeNameProvider`: An interface defining rules to convert a `VarType` into a human-readable prefix or variable name.
- `DefaultTypeNameProvider`: Standard implementation stripping package qualifiers, outer class scopes, interface prefixes (`I`), and applying generic camel-casing.
- `ZomboidTypeNameProvider`: Project Zomboid-specific implementation containing domain overrides (e.g., mapping `zombie/iso/IsoGridSquare` to `square`) and trimming `iso` package prefixes.

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:18-22](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/ITypeNameProvider.java:8-15](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java:13-38](), [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:10-28]()`

---

## 2. Variable Renaming Pipeline (`AbstractRosettaNameProvider`)
`AbstractRosettaNameProvider` implements `IVariableNameProvider`. Its primary protected helper, `assignUnknownVariableNames`, processes un-aliased variables by inspecting their types and generating unique names within the current scope.

### Key Logic & Data Flow
1. **Type Mapping**: Iterates through the given `Map<VarVersionPair, VarType>` variables, querying the active `ITypeNameProvider` via `DecompilerContext.getProperty(RosettaPlugin.TYPE_NAMER_PROPERTY_NAME)` (falling back to `DefaultTypeNameProvider`) to obtain a base string name for each variable type.
2. **Grouping**: Groups variables by their string type name to handle multiple variables of the same type within a single scope.
3. **Collision Avoidance & Suffixing**: 
   - If a single variable exists for a type, its name is checked against `reservedNames`. If reserved, a `0` suffix is appended.
   - If multiple variables share a type name, an incremental integer index (`typeName + i`) is appended.
4. **Validation**: Calls `getValidName` to verify that the generated string satisfies Java source naming conventions (`SourceVersion.isName`) and does not conflict with `invalidNames`. If invalid, an underscore (`_`) prefix is prepended.

```mermaid
graph TD
    A["assignUnknownVariableNames"] --> B["getDefaultVariableName"]
    B --> C["ITypeNameProvider.nameVar"]
    C --> D["Group Variables by Type Name"]
    D --> E{"Count for Type == 1?"}
    E -- Yes --> F["Check reservedNames"]
    E -- No --> G["Append Index (typeName + i)"]
    F --> H["getValidName"]
    G --> H["getValidName"]
    H --> I["SourceVersion.isName & invalidNames Check"]
    I --> J["Return Map<VarVersionPair, String>"]
```
Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:30-113]()`

### Reserved Names
`AbstractRosettaNameProvider` maintains a static set of reserved identifiers that cannot be used directly as variable names without suffixing:
- Primitive types: `"byte"`, `"short"`, `"int"`, `"long"`, `"float"`, `"double"`, `"boolean"`, `"char"`
- Domain-specific reserved term: `"zombie"`

Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:64-75]()`

---

## 3. Type Namers (`ITypeNameProvider` Implementations)

### `DefaultTypeNameProvider`
`DefaultTypeNameProvider` standardizes variable name generation from Vineflower `VarType` objects through a series of deterministic string cleaning steps:
- **Package Stripping (`trimPackages`)**: Removes all leading package segments using `lastIndexOf("/")`.
- **Outer Class Stripping (`trimOuterClasses`)**: Removes enclosing class prefixes for inner classes using `lastIndexOf('$')`.
- **Interface Prefix Removal (`trimInterfacePrefix`)**: Inspects the decompiler context to check if the target type is an interface (`CodeConstants.ACC_INTERFACE`). If the name starts with `I` followed by an uppercase letter and a lowercase letter (avoiding acronyms like `IOStream`), the leading `I` is stripped.
- **Array Pluralization**: Appends `"s"` if `type.arrayDim > 0`.
- **Case Conversion**: Converts the resulting string to camelCase, or fully lowercase if the entire string is uppercase.

```mermaid
graph TD
    A["VarType"] --> B["VineflowerUtils.getRawTypeName"]
    B --> C["DefaultTypeNameProvider.nameVar"]
    C --> D["TYPE_NAME_OVERRIDES check"]
    D -- Miss --> E["trimPackages"]
    E --> F["trimOuterClasses"]
    F --> G["trimInterfacePrefix"]
    G --> H{"arrayDim > 0?"}
    H -- Yes --> I["Append s"]
    H -- No --> J["convertToCamelCase"]
    I --> J["convertToCamelCase"]
    J --> K["Return String Name"]
```
Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java:13-112]()`

### `ZomboidTypeNameProvider`
`ZomboidTypeNameProvider` extends the naming strategy specifically for Project Zomboid's codebase conventions:
- **Type Overrides**: Maps fully-qualified Zomboid types to concise domain terms:
  - `zombie/iso/IsoGridSquare` $\to$ `square`
  - `zombie/iso/Vector2` / `Vector3` $\to$ `vector`
  - `zombie/characters/IsoGameCharacter` $\to$ `character`
  - `zombie/inventory/InventoryItem` $\to$ `item`
  - `zombie/inventory/ItemContainer` $\to$ `container`
  - `zombie/vehicles/BaseVehicle` $\to$ `vehicle`
  - `zombie/vehicles/VehiclePart` $\to$ `part`
  - `zombie/inventory/types/HandWeapon` $\to$ `weapon`
  - `se/krka/kahlua/vm/KahluaTable` $\to$ `table`
- **Prefix Processing**: If the resulting type name starts with `"iso"`, the prefix is removed, and the subsequent character is lowercased.

Sources: `[src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:10-41]()`

---

## 4. Subsystem Integration Diagram
The following diagram illustrates how variable renaming requests flow from Vineflower through `AbstractRosettaNameProvider` to the active `ITypeNameProvider` implementation.

```mermaid
graph TD
    A["Vineflower Variable Processor"] -->|assignVariables| B["AbstractRosettaNameProvider"]
    B -->|assignUnknownVariableNames| C["getDefaultVariableName"]
    C -->|Reads Property| D["RosettaPlugin.TYPE_NAMER_PROPERTY_NAME"]
    D -->|Configured Instance| E{"Active Provider"}
    E -->|Zomboid Run| F["ZomboidTypeNameProvider"]
    E -->|Default Fallback| G["DefaultTypeNameProvider"]
    F -->|Raw Type & Overrides| H["Code Entity Space: zombie/iso/IsoGridSquare"]
    G -->|Raw Type & Trimming| I["Code Entity Space: java/lang/String"]
    H -->|Named Variable| J["Natural Language Space: square"]
    I -->|Named Variable| K["Natural Language Space: string"]
```
Sources: `[src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/AbstractRosettaNameProvider.java:18-113](), [src/main/java/com/github/zomboiddecompiler/ZomboidTypeNameProvider.java:10-28](), [src/main/java/com/github/zomboiddecompiler/rosetta/vineflower/DefaultTypeNameProvider.java:13-38]()`

---

