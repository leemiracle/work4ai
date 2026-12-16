<!-- source: DeepWiki mcp.deepwiki.com · repo EliotVU/Unreal-Library · page 5 Game-Specific Support · fetched 2026-11-16 -->

# Game-Specific Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Test/upk/Builds/PackageTests.cs](Test/upk/Builds/PackageTests.cs)
- [src/Branch/UE3/Willow/EngineBranchWillow.cs](src/Branch/UE3/Willow/EngineBranchWillow.cs)
- [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs](src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)

</details>



UELib must handle binary format variations across hundreds of games spanning Unreal Engine 1 through early Unreal Engine 4. While Unreal Engine provides a baseline package format, individual games often introduce custom serialization logic, new bytecode opcodes, modified flag layouts, and proprietary class types. The game-specific support system enables UELib to adapt its deserialization and decompilation behavior to match the exact binary format produced by each game's custom engine branch.

This section describes the architecture that allows a single codebase to support ~100 distinct game builds without requiring separate implementations for each. For information about the core deserialization pipeline that these customizations modify, see [Deserialization System](#3). For details on how decompiled output is generated, see [Decompilation System](#4).

---

## Build Detection and Attribute Matching

Every package file begins with a `PackageFileSummary` containing version numbers that identify the game. UELib matches these version numbers against a database of ~100 registered game builds to determine the appropriate deserialization strategy.

### Version Number Schema

```mermaid
graph LR
    Summary["PackageFileSummary"] --> Version["Version (uint32)<br/>Engine version"]
    Summary --> LicenseeVersion["LicenseeVersion (uint32)<br/>Game-specific version"]
    Summary --> EngineVersion["EngineVersion (int32)<br/>Build changelist"]
    
    Detect["Build Detection"] --> Version
    Detect --> LicenseeVersion
    Detect --> EngineVersion
    
    Detect --> Match["BuildAttribute Matching"]
    Match --> BuildName["BuildName Enum<br/>~100 game identifiers"]
    BuildName --> Branch["EngineBranch Instance<br/>Customization logic"]
```

**Version Number Components:**
- `Version`: The package format version (e.g., 832 for Borderlands 2)
- `LicenseeVersion`: Game-specific revision within that format (e.g., 46 for BL2)
- `EngineVersion`: Optional changelist number, sometimes encoded with licensee version

Sources: [src/UnrealPackage.cs:108-174]()

### BuildAttribute System

Game builds are identified using the `BuildAttribute` class, which defines version ranges for matching:

```mermaid
graph TB
    BuildAttribute["BuildAttribute<br/>Pattern Matcher"] --> MinVersion["MinVersion (int)"]
    BuildAttribute --> MaxVersion["MaxVersion (int)"]
    BuildAttribute --> MinLicensee["MinLicenseeVersion (uint)"]
    BuildAttribute --> MaxLicensee["MaxLicenseeVersion (uint)"]
    BuildAttribute --> Generation["BuildGeneration<br/>UE1/UE2/UE3/etc"]
    BuildAttribute --> Flags["BuildFlags<br/>ConsoleCooked, etc"]
    
    BuildAttribute --> VerifyMethod["Verify()<br/>Range check logic"]
    
    Summary["Package Summary"] --> VerifyMethod
    VerifyMethod -->|Match| BuildName["BuildName.Borderlands2"]
    VerifyMethod -->|No Match| NextAttribute["Try Next Attribute"]
```

**Attribute Types:**

| Pattern Type | Example | Usage |
|-------------|---------|-------|
| Exact Match | `[Build(832, 46)]` | Single version combination |
| Range Match | `[Build(130, 143, 56u, 59u)]` | Version ranges for BioShock series |
| Multi-Attribute | Multiple `[Build(...)]` on one enum | Games with multiple revisions |

**Example BuildName Definitions:**

```csharp
// Borderlands 2: Exact version match
[Build(832, 46)]
[BuildEngineBranch(typeof(EngineBranchWillow))]
Borderlands2,

// BioShock series: Range match for multiple games
[Build(130, 143, 56u, 59u, BuildGeneration.Vengeance)]
BioShock,

// UDK: Multiple exact versions
[Build(664, 0)]
[Build(727, 0)]
[Build(860, 0)]
UDK,
```

Sources: [src/UnrealPackage.cs:110-174](), [src/UnrealPackage.cs:177-916]()

### Detection Algorithm

```mermaid
flowchart TD
    Start([Package Loaded]) --> ReadSummary["Read PackageFileSummary<br/>Extract Version + LicenseeVersion"]
    ReadSummary --> DetectPlatform["Auto-detect BuildPlatform<br/>Check directory name patterns"]
    
    DetectPlatform --> ManualTarget{BuildTarget<br/>manually set?}
    ManualTarget -->|Yes| UseForcedBuild["Use specified BuildName"]
    ManualTarget -->|No| EnumBuilds["Enumerate BuildName enum<br/>~100 entries"]
    
    EnumBuilds --> IterateAttrs["For each BuildAttribute<br/>on current BuildName"]
    IterateAttrs --> VerifyAttr["attribute.Verify(summary)"]
    VerifyAttr -->|Match| FoundBuild["Found matching build"]
    VerifyAttr -->|No Match| NextAttr{More attributes?}
    
    NextAttr -->|Yes| IterateAttrs
    NextAttr -->|No| NextBuild{More BuildNames?}
    NextBuild -->|Yes| EnumBuilds
    NextBuild -->|No| DefaultBuild["Use BuildName.Default"]
    
    UseForcedBuild --> CreateBranch["Instantiate EngineBranch"]
    FoundBuild --> CreateBranch
    DefaultBuild --> CreateBranch
    
    CreateBranch --> ConfigureBranch["Configure deserialization:<br/>- Token maps<br/>- Flag mappings<br/>- Class types"]
    ConfigureBranch --> Ready([Ready for deserialization])
    
    style VerifyAttr fill:#e1f5ff
    style CreateBranch fill:#ffe1e1
```

The detection occurs in `UnrealPackage` constructor and is cached for the lifetime of the package instance. Manual override is possible via `UnrealPackage.BuildTarget` for packages that fail auto-detection.

Sources: [src/UnrealPackage.cs:108-174](), [README.md:37-42]()

---

## EngineBranch Hierarchy

The `EngineBranch` class hierarchy provides game-specific customization points. Each game family (e.g., Borderlands, Batman, Mass Effect) can define a specialized branch that overrides token maps, flag positions, and deserialization behavior.

### Branch Class Hierarchy

```mermaid
graph TB
    EngineBranch["EngineBranch<br/>(abstract base)"] --> DefaultBranch["DefaultEngineBranch<br/>Standard UE behavior"]
    
    DefaultBranch --> WillowBranch["EngineBranchWillow<br/>Borderlands series"]
    DefaultBranch --> RSSBranch["EngineBranchRSS<br/>Batman series"]
    DefaultBranch --> SFXBranch["EngineBranchSFX<br/>Mass Effect series"]
    DefaultBranch --> APBBranch["EngineBranchAPB<br/>APB: Reloaded"]
    DefaultBranch --> OtherBranches["Other specialized branches<br/>~15 total"]
    
    WillowBranch --> CustomTokens["Custom token map:<br/>AttributeVariableToken<br/>LetAttributeToken"]
    WillowBranch --> CustomProps["Custom properties:<br/>UByteAttributeProperty<br/>UFloatAttributeProperty<br/>UIntAttributeProperty"]
    WillowBranch --> FlagMods["Modified flags:<br/>PropertyFlags.AttributeVariable"]
    
    RSSBranch --> BatmanTokens["Batman-specific tokens"]
    RSSBranch --> BatmanFlags["Remapped flag positions"]
    
    SFXBranch --> MassEffectLogic["ME-specific serialization"]
```

**BuildEngineBranchAttribute Linkage:**

Game builds are linked to their branch via attribute:

```csharp
[BuildEngineBranch(typeof(EngineBranchWillow))]
[Build(832, 46)]
Borderlands2,
```

Sources: [src/UnrealPackage.cs:177-916](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:9-92]()

### Branch Customization Points

```mermaid
graph TB
    subgraph "EngineBranch Abstract Methods"
        BuildTokenMap["BuildTokenMap()<br/>Opcode → Token type mapping"]
        SetupEnumFlags["Setup flag mappings:<br/>- SetupEnumObjectFlags()<br/>- SetupEnumPropertyFlags()<br/>- SetupEnumFunctionFlags()<br/>- SetupEnumClassFlags()"]
        PostDeserialize["PostDeserializePackage()<br/>Register custom class types"]
    end
    
    subgraph "Customization Outputs"
        TokenMap["TokenMap<br/>Dictionary<byte, Type>"]
        FlagMaps["EnumFlagsMap<br/>Dictionary<Type, ulong[]>"]
        ClassTypes["Registered UObject types<br/>Dictionary<string, Type>"]
    end
    
    BuildTokenMap --> TokenMap
    SetupEnumFlags --> FlagMaps
    PostDeserialize --> ClassTypes
    
    TokenMap --> Decompiler["UByteCodeDecompiler<br/>Token instantiation"]
    FlagMaps --> FlagSystem["UnrealFlags<T><br/>Version-agnostic access"]
    ClassTypes --> ObjectFactory["UObject construction<br/>Export instantiation"]
    
    style BuildTokenMap fill:#e1f5ff
    style SetupEnumFlags fill:#e1f5ff
    style PostDeserialize fill:#e1f5ff
```

**Example: Willow Branch Customizations**

The Borderlands series uses a custom attribute system requiring specialized tokens and properties:

| Customization | Purpose |
|---------------|---------|
| `AttributeVariableToken` | Bytecode token for reading attribute variables |
| `LetAttributeToken` | Bytecode token for assigning attribute values |
| `UByteAttributeProperty` | Property type storing byte-based attributes |
| `UFloatAttributeProperty` | Property type storing float-based attributes |
| `UIntAttributeProperty` | Property type storing integer-based attributes |
| `PropertyFlags.AttributeVariable` | Flag bit identifying attribute properties (0x80000000) |

Sources: [src/Branch/UE3/Willow/EngineBranchWillow.cs:9-92]()

### Branch Lifecycle

```mermaid
sequenceDiagram
    participant Loader as UnrealLoader
    participant Package as UnrealPackage
    participant Branch as EngineBranch
    participant Factory as Token Factory
    
    Loader->>Package: LoadPackage(path)
    Package->>Package: Deserialize summary
    Package->>Package: Auto-detect BuildName
    
    Package->>Branch: Instantiate branch class
    Branch->>Branch: SetupEnumObjectFlags()
    Branch->>Branch: SetupEnumPropertyFlags()
    Branch->>Branch: SetupEnumFunctionFlags()
    Branch->>Branch: SetupEnumClassFlags()
    Branch->>Branch: BuildTokenMap()
    
    Branch-->>Package: EngineBranch instance
    Package->>Package: Store in Package.Branch
    
    Package->>Branch: PostDeserializePackage()
    Branch->>Package: AddClassType("ByteAttributeProperty", typeof(...))
    Branch->>Package: AddClassType("FloatAttributeProperty", typeof(...))
    
    Note over Package: Ready for InitializePackage()
    
    Package->>Factory: GetTokenFactory()
    Factory->>Branch: Use branch's token map
    Factory-->>Package: Token instances
```

The branch is instantiated once during package deserialization and persists for the lifetime of the `UnrealPackage` instance.

Sources: [src/UnrealPackage.cs:108-174](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:23-35]()

---

## UnrealFlags System

Traditional flag checking uses hardcoded bit masks (e.g., `0x00000001` for `ObjectFlags.Transactional`), which breaks when games remap flag positions. The `UnrealFlags<T>` system provides version-agnostic flag access by mapping semantic flag names to their bit positions in each game build.

### Flag Mapping Architecture

```mermaid
graph TB
    subgraph "Flag Definition (Abstract)"
        FlagEnum["Flag Enum<br/>PropertyFlag, ObjectFlag, etc."]
        FlagIndices["Semantic indices:<br/>0=Edit, 1=Const, 2=Input..."]
    end
    
    subgraph "Build-Specific Mapping"
        EnumFlagsMap["EnumFlagsMap<br/>Dictionary<Type, ulong[]>"]
        BitPositions["ulong[] bit positions<br/>Per-build mappings"]
    end
    
    subgraph "Runtime Usage"
        UnrealFlags["UnrealFlags<PropertyFlag><br/>Wrapper instance"]
        RawValue["RawValue: ulong<br/>Serialized bit field"]
        HasFlag["HasFlag(PropertyFlag.Edit)<br/>Semantic check"]
    end
    
    FlagEnum --> EnumFlagsMap
    FlagIndices --> EnumFlagsMap
    EnumFlagsMap --> BitPositions
    
    BitPositions --> UnrealFlags
    RawValue --> UnrealFlags
    UnrealFlags --> HasFlag
    
    HasFlag --> LookupBit["Look up bit position<br/>from EnumFlagsMap"]
    LookupBit --> TestBit["Test bit in RawValue"]
    TestBit --> Result["bool result"]
```

### Standard vs. Remapped Flags

**Standard UE3 PropertyFlags (DefaultEngineBranch):**
```
PropertyFlag.Edit     → bit 0 (0x0000000000000001)
PropertyFlag.Const    → bit 1 (0x0000000000000002)
PropertyFlag.Input    → bit 2 (0x0000000000000004)
PropertyFlag.ExportObject → bit 3 (0x0000000000000008)
...
```

**Batman Arkham Knight PropertyFlags (EngineBranchRSS with LicenseeVersion ≥ 101):**

The Batman games extensively remap flags using a 47-element mask table. Bits are shuffled to different positions:

```
Serialized bit 0 → Standard flag 0x0000000000000001
Serialized bit 1 → Standard flag 0x0000000000000002
Serialized bit 2 → Standard flag 0x0000000000000004
Serialized bit 3 → Standard flag 0x0000000000000080  // Remapped!
Serialized bit 4 → Standard flag 0x0000000000000010
...
```

The full remapping logic is in [src/Core/Classes/Props/UProperty.cs:232-270]().

### Flag Usage Pattern

```mermaid
sequenceDiagram
    participant Code as User Code
    participant UProperty as UProperty Instance
    participant Flags as UnrealFlags<PropertyFlag>
    participant Map as EnumFlagsMap
    
    Code->>UProperty: HasPropertyFlag(PropertyFlag.Edit)
    UProperty->>Flags: HasFlag(flagIndex)
    Flags->>Map: Get bit position for PropertyFlag.Edit
    Map-->>Flags: Return 0x0000000000000001
    Flags->>Flags: Test bit in RawValue
    Flags-->>UProperty: Return true/false
    UProperty-->>Code: Return result
```

**Code Example:**

Before (hardcoded):
```csharp
// Breaks with remapped flags
if ((PropertyFlags & 0x00000001) != 0) { /* Edit flag */ }
```

After (UnrealFlags):
```csharp
// Works across all builds
if (PropertyFlags.HasFlag(PropertyFlag.Edit)) { /* Edit flag */ }
```

The `UnrealFlags<T>` class handles the bit position lookup internally using the branch's `EnumFlagsMap`.

Sources: [src/Core/Classes/Props/UProperty.cs:26-27](), [src/Core/Classes/Props/UProperty.cs:506-509](), [src/Core/Classes/Props/UProperty.cs:232-270]()

### Flag Types

| Flag Type | Applies To | Typical Bit Count | Example Flags |
|-----------|-----------|-------------------|---------------|
| `ObjectFlag` | `UObject` | 32-64 bits | `Transactional`, `Public`, `LoadForClient` |
| `PropertyFlag` | `UProperty` | 32-64 bits | `Edit`, `Const`, `Net`, `RepNotify` |
| `FunctionFlag` | `UFunction` | 32-64 bits | `Final`, `Native`, `Event`, `Operator` |
| `ClassFlag` | `UClass` | 32 bits | `Abstract`, `Compiled`, `Config` |
| `StructFlag` | `UStruct` | 32 bits | `Native`, `Export`, `HasComponents` |
| `StateFlag` | `UState` | 16-32 bits | `Editable`, `Auto`, `Simulated` |

Each flag type has its own `EnumFlagsMap` entry, allowing per-type remapping.

Sources: [src/Core/Classes/UClass.cs:59](), [src/Core/Classes/Props/UProperty.cs:26](), [src/Core/Classes/UFunction.cs:24](), [src/Core/Classes/UStruct.cs:31](), [src/Core/Classes/UState.cs:42]()

---

## Custom Tokens and Properties

Games frequently extend UnrealScript bytecode with custom opcodes for engine features. UELib supports this through custom token classes and property types registered by `EngineBranch` subclasses.

### Custom Token Registration

```mermaid
graph TB
    subgraph "Token Map Construction"
        BuildTokenMap["EngineBranch.BuildTokenMap()"]
        BaseTokenMap["Call base.BuildTokenMap()<br/>Get standard tokens"]
        ModifyMap["Modify token map:<br/>tokenMap[0x59] = typeof(CustomToken)"]
    end
    
    subgraph "Token Instantiation"
        ByteCodeDecompiler["UByteCodeDecompiler"]
        ReadOpcode["Read opcode byte<br/>from script buffer"]
        LookupToken["tokenMap[opcode]<br/>Get Type"]
        CreateToken["Activator.CreateInstance(type)"]
    end
    
    subgraph "Custom Token Types"
        AttributeVarToken["AttributeVariableToken<br/>Read attribute variable"]
        LetAttrToken["LetAttributeToken<br/>Assign attribute value"]
        LocalVarToken["LocalVariableToken<T><br/>Type-specific local access"]
        ConversionToken["ScriptConversionConstToken<br/>Type conversion logic"]
    end
    
    BuildTokenMap --> BaseTokenMap
    BaseTokenMap --> ModifyMap
    ModifyMap --> TokenMap["Final TokenMap<br/>Dictionary<byte, Type>"]
    
    ByteCodeDecompiler --> ReadOpcode
    ReadOpcode --> LookupToken
    LookupToken --> TokenMap
    TokenMap --> CreateToken
    CreateToken --> AttributeVarToken
    CreateToken --> LetAttrToken
    CreateToken --> LocalVarToken
    CreateToken --> ConversionToken
```

### Borderlands Token Examples

**AttributeVariableToken (Opcode 0x59 in BL1, 0x5E in BL2):**

Reads an attribute property variable reference from bytecode:

```
Bytecode Stream:
  [0x5E] [Object Index] [Property Index]
  
Decompiled Output:
  AttributeClass.AttributeProperty
```

**LetAttributeToken (Opcode 0x5A in BL1, 0x5F in BL2):**

Assigns a value to an attribute property:

```
Bytecode Stream:
  [0x5F] [Target Attribute] [Value Expression]
  
Decompiled Output:
  AttributeProperty = <expression>;
```

Sources: [src/Branch/UE3/Willow/EngineBranchWillow.cs:49-90]()

### Custom Property Types

Borderlands also defines custom property classes for its attribute system:

```mermaid
graph TB
    UProperty["UProperty<br/>Base property class"]
    
    UProperty --> ByteProp["UByteAttributeProperty<br/>byte-based attributes"]
    UProperty --> FloatProp["UFloatAttributeProperty<br/>float-based attributes"]
    UProperty --> IntProp["UIntAttributeProperty<br/>int-based attributes"]
    
    ByteProp --> Registration["Registered via<br/>PostDeserializePackage()"]
    FloatProp --> Registration
    IntProp --> Registration
    
    Registration --> Export["ExportTable.ClassName"]
    Export --> Lookup["UnrealPackage.ConstructObject()"]
    Lookup --> Instantiate["new UByteAttributeProperty()"]
```

**Registration Code Pattern:**

```csharp
public override void PostDeserializePackage(UnrealPackage linker, IUnrealStream stream)
{
    base.PostDeserializePackage(linker, stream);
    
    if (linker.Build == BuildName.Borderlands2 || 
        linker.Build == BuildName.Battleborn)
    {
        linker.AddClassType("ByteAttributeProperty", typeof(UByteAttributeProperty));
        linker.AddClassType("FloatAttributeProperty", typeof(UFloatAttributeProperty));
        linker.AddClassType("IntAttributeProperty", typeof(UIntAttributeProperty));
    }
}
```

When deserializing exports, `UnrealPackage` checks registered class types before falling back to `UnknownObject`.

Sources: [src/Branch/UE3/Willow/EngineBranchWillow.cs:23-35]()

### Battleborn ScriptConversionConstToken

Battleborn (a later Borderlands-engine game) introduces additional token types for runtime script conversions:

**Token Structure:**
```
[Opcode 0x5B] [Conversion Type: byte] [Type-specific data]

Conversion Types:
  0: Single null-terminated byte array
  1: Three null-terminated byte arrays
  2: uint64 + null-terminated byte array
  3: Null-terminated byte array + uint64
  4-6: Single null-terminated byte array
```

This token handles dynamic type conversions that weren't expressible in standard UnrealScript, likely for Battleborn's hero ability system.

Sources: [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs:1-69]()

---

## Conditional Compilation

UELib uses preprocessor directives to enable/disable game-specific code at compile time:

```mermaid
graph TB
    ProjectFile["Eliot.UELib.csproj"] --> DefineConstants["DefineConstants"]
    
    DefineConstants --> UE1["UE1, UE2, UE3, UE4<br/>Engine generation flags"]
    DefineConstants --> GameFlags["BORDERLANDS2, BATMAN,<br/>MASS_EFFECT, etc.<br/>~30 game-specific flags"]
    DefineConstants --> BranchFlags["VENGEANCE, SPLINTERCELLX,<br/>SHADOWSTRIKE, etc.<br/>Branch family flags"]
    
    SourceCode["Source Code<br/>.cs files"] --> Ifdef["#if BORDERLANDS2<br/>Game-specific logic<br/>#endif"]
    
    DefineConstants --> Ifdef
    
    Ifdef -->|Defined| IncludeCode["Include code block"]
    Ifdef -->|Not Defined| ExcludeCode["Exclude code block"]
```

**Example Conditional Logic:**

```csharp
// In UClass.cs
protected override void Deserialize()
{
    base.Deserialize();
    
#if BORDERLANDS
    // Swapped serialization order in Borderlands
    if (Package.Build == BuildName.Borderlands)
    {
        Children = _Buffer.ReadObject<UField>();
        ScriptText = _Buffer.ReadObject<UTextBuffer>();
        goto skipChildren;
    }
#endif
    
    // Standard order for most games
    ScriptText = _Buffer.ReadObject<UTextBuffer>();
    Children = _Buffer.ReadObject<UField>();
    
skipChildren:
    // ...
}
```

This allows dead code elimination for games not included in the build configuration, reducing binary size and improving runtime performance.

**Active Defines:**
```
DECOMPILE, BINARYMETADATA, UE1, UE2, UE3, UE4, VENGEANCE, SWAT4, 
UNREAL2, INFINITYBLADE, BORDERLANDS2, GOW2, APB, SPECIALFORCE2, 
XIII, SINGULARITY, THIEF_DS, DEUSEX_IW, BORDERLANDS, MIRRORSEDGE, 
BIOSHOCK, HAWKEN, UT, DISHONORED, REMEMBERME, ALPHAPROTOCOL, 
VANGUARD, TERA, MKKE, TRANSFORMERS, XCOM2, DD2, DCUO, AA2, 
SPELLBORN, BATMAN, MOH, ROCKETLEAGUE, DNF, LSGAME, UNDYING, HP, 
DEVASTATION, BATTLEBORN, SPLINTERCELLX, AHIT, GIGANTIC, ENDWAR, 
SG1, MASS_EFFECT, MOV, MIDWAY, SHADOWSTRIKE, R6, HUXLEY, RM, 
LEAD, BULLETSTORM, ADVENT, SWRepublicCommando, GOWUE, SA2, ACM
```

Sources: [src/Eliot.UELib.csproj:3]()

---

## Testing Game-Specific Builds

UELib's test suite validates each game build using real package files:

```mermaid
graph TB
    TestMethod["PackageTests.TestPackages()"] --> EnvVar["Environment Variable:<br/>UEGamesTestDirectory"]
    
    EnvVar --> GamePath["Path.Join(gamesPath, 'Borderlands2')"]
    GamePath --> EnumFiles["Enumerate *.upk, *.u, *.uasset"]
    
    EnumFiles --> Parallel["Process up to 3 packages<br/>in parallel"]
    
    Parallel --> LoadPkg["UnrealLoader.LoadPackage()"]
    LoadPkg --> DetectBuild["Auto-detect build"]
    DetectBuild --> AssertBuild["Assert detected build<br/>== expected build"]
    
    AssertBuild --> InitPkg["InitializePackage()"]
    InitPkg --> LoadObjects["Load all export objects"]
    LoadObjects --> DeserBytecode["Deserialize bytecode"]
    
    DeserBytecode --> CheckExceptions["Collect exceptions<br/>from failed objects"]
    CheckExceptions --> ReportResults["Report test results"]
```

**Test Data Structure:**

```csharp
[TestMethod]
[DataRow(@"Borderlands2\",
    BuildName.Borderlands2,
    BuildPlatform.PC)]
[DataRow(@"Batman Knight\",
    BuildName.Batman4,
    BuildPlatform.Undetermined)]
public async Task TestPackages(
    string packagesPath,
    BuildName packagesBuild,
    BuildPlatform packagesPlatform)
{
    // Test implementation validates:
    // 1. Build detection accuracy
    // 2. Package initialization success
    // 3. Object deserialization completeness
    // 4. Bytecode deserialization correctness
}
```

Tests cover 40+ game builds with multiple package versions each, ensuring comprehensive validation of the game-specific support system.

Sources: [Test/upk/Builds/PackageTests.cs:1-475]()

---

## Summary

The game-specific support system enables UELib to handle binary format variations through three primary mechanisms:

1. **Build Detection**: Version-based pattern matching using `BuildAttribute` identifies the game from package metadata
2. **EngineBranch Customization**: Subclasses override token maps, flag positions, and class registrations for each game family
3. **UnrealFlags Mapping**: Version-agnostic flag access abstracts away bit position differences between builds

This architecture allows a single codebase to support packages from 1998 (Unreal 1) through 2015+ (early UE4), spanning ~100 distinct game builds with minimal code duplication. New game support is added by defining a `BuildAttribute`, optionally creating an `EngineBranch` subclass, and registering any custom tokens or property types.

For implementation details of the deserialization pipeline that uses these customizations, see [Deserialization System](#3). For information on how custom tokens affect decompiled output, see [Bytecode Token System](#4.4).

---

