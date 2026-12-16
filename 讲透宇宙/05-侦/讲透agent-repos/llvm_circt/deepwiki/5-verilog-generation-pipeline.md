<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/circt · page 5 Verilog Generation Pipeline · fetched 2026-11-19 -->

# Code Generation and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VerilogGeneration.md](docs/VerilogGeneration.md)
- [include/circt/Dialect/SV/SV.td](include/circt/Dialect/SV/SV.td)
- [include/circt/Dialect/SV/SVExpressions.td](include/circt/Dialect/SV/SVExpressions.td)
- [include/circt/Dialect/SV/SVInOutOps.td](include/circt/Dialect/SV/SVInOutOps.td)
- [include/circt/Dialect/SV/SVOps.h](include/circt/Dialect/SV/SVOps.h)
- [include/circt/Dialect/SV/SVStatements.td](include/circt/Dialect/SV/SVStatements.td)
- [include/circt/Dialect/SV/SVTypeDecl.td](include/circt/Dialect/SV/SVTypeDecl.td)
- [include/circt/Dialect/SV/SVVisitors.h](include/circt/Dialect/SV/SVVisitors.h)
- [include/circt/Support/LoweringOptions.h](include/circt/Support/LoweringOptions.h)
- [include/circt/Support/LoweringOptionsParser.h](include/circt/Support/LoweringOptionsParser.h)
- [lib/Bindings/Python/dialects/sv.py](lib/Bindings/Python/dialects/sv.py)
- [lib/Conversion/ExportVerilog/ExportVerilog.cpp](lib/Conversion/ExportVerilog/ExportVerilog.cpp)
- [lib/Conversion/ExportVerilog/PrepareForEmission.cpp](lib/Conversion/ExportVerilog/PrepareForEmission.cpp)
- [lib/Dialect/SV/CMakeLists.txt](lib/Dialect/SV/CMakeLists.txt)
- [lib/Dialect/SV/SVOps.cpp](lib/Dialect/SV/SVOps.cpp)
- [lib/Support/LoweringOptions.cpp](lib/Support/LoweringOptions.cpp)
- [test/Conversion/ExportVerilog/disallow-local-vars.mlir](test/Conversion/ExportVerilog/disallow-local-vars.mlir)
- [test/Conversion/ExportVerilog/hw-dialect.mlir](test/Conversion/ExportVerilog/hw-dialect.mlir)
- [test/Conversion/ExportVerilog/misc-lowering-opts.mlir](test/Conversion/ExportVerilog/misc-lowering-opts.mlir)
- [test/Conversion/ExportVerilog/name-legalize.mlir](test/Conversion/ExportVerilog/name-legalize.mlir)
- [test/Conversion/ExportVerilog/prepare-for-emission.mlir](test/Conversion/ExportVerilog/prepare-for-emission.mlir)
- [test/Conversion/ExportVerilog/sv-dialect.mlir](test/Conversion/ExportVerilog/sv-dialect.mlir)
- [test/Conversion/ExportVerilog/sv-interfaces.mlir](test/Conversion/ExportVerilog/sv-interfaces.mlir)
- [test/Conversion/ExportVerilog/verilog-basic.mlir](test/Conversion/ExportVerilog/verilog-basic.mlir)
- [test/Dialect/SV/basic.mlir](test/Dialect/SV/basic.mlir)
- [test/Dialect/SV/errors.mlir](test/Dialect/SV/errors.mlir)
- [test/firtool/firtool.fir](test/firtool/firtool.fir)
- [test/firtool/style.fir](test/firtool/style.fir)

</details>



The Code Generation and Export system in CIRCT is responsible for transforming various hardware dialects (like HW, Comb, and SV) into Verilog and SystemVerilog output. This system handles everything from preparing the IR for emission to name legalization and final code formatting. The result is synthesizable Verilog code that can be processed by downstream EDA tools.

## Architecture Overview

The Code Generation and Export system consists of several key components that work together to transform CIRCT dialects into Verilog code.

```mermaid
flowchart TB
    subgraph "Input"
        MLIR["MLIR Module with HW/SV/Comb Dialects"]
    end
    
    subgraph "Processing Pipeline"
        direction TB
        PreparePass["PrepareForEmission Pass"]
        LegalizeNames["Name Legalization"]
        ExportVerilog["ExportVerilog Pass"]
    end
    
    subgraph "Configuration"
        LoweringOptions["LoweringOptions"]
    end
    
    subgraph "Output"
        Verilog["Verilog/SystemVerilog Files"]
    end
    
    MLIR --> PreparePass
    PreparePass --> LegalizeNames
    LegalizeNames --> ExportVerilog
    ExportVerilog --> Verilog
    
    LoweringOptions --> PreparePass
    LoweringOptions --> LegalizeNames
    LoweringOptions --> ExportVerilog
```

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:18-68](lib/Conversion/ExportVerilog/ExportVerilog.cpp:18-68), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:8-17](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:8-17), [lib/Conversion/ExportVerilog/LegalizeNames.cpp:1-13](lib/Conversion/ExportVerilog/LegalizeNames.cpp:1-13)

## Export Process Flow

The Verilog export process follows these main steps:

```mermaid
sequenceDiagram
    participant IR as "CIRCT IR (HW/SV/Comb)"
    participant Prepare as "PrepareForEmission"
    participant Legalize as "LegalizeNames"
    participant Export as "ExportVerilog"
    participant Output as "Verilog Output"
    
    IR->>Prepare: 1. Transform IR for emission
    Note over Prepare: Spill wires, handle complex expressions,<br>prepare instance connections
    
    Prepare->>Legalize: 2. Legalize names
    Note over Legalize: Ensure all names are valid Verilog<br>and resolve naming conflicts
    
    Legalize->>Export: 3. Process modules and operations
    Note over Export: Visit each operation in the IR<br>and emit corresponding Verilog
    
    Export->>Output: 4. Generate formatted Verilog code
    Note over Output: Format with proper indentation,<br>line breaks, and comments
```

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:58-118](lib/Conversion/ExportVerilog/ExportVerilog.cpp:58-118), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:35-48](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:35-48)

## Key Components

### PrepareForEmission

The `PrepareForEmission` pass is the first stage in the export process. It transforms the IR to make it suitable for Verilog emission by performing several key operations:

1. **Wire Spilling**: Converts complex expressions into temporary wires to make them expressible in Verilog
2. **Instance Connections**: Ensures instance inputs and outputs have proper connections
3. **Procedural Content Handling**: Prepares procedural regions for proper emission
4. **Always-Inline Operations**: Manages operations that need to be inlined at their use sites

```mermaid
flowchart TD
    IR["Input IR"] --> PreparePass["PrepareForEmission Pass"]
    PreparePass --> SpillWires["Spill Complex Expressions to Wires"]
    PreparePass --> HandleInstances["Handle Instance Connections"]
    PreparePass --> ManageProcedural["Manage Procedural Regions"]
    PreparePass --> ProcessInline["Process Always-Inline Operations"]
    
    SpillWires --> PreparedIR["Prepared IR"]
    HandleInstances --> PreparedIR
    ManageProcedural --> PreparedIR
    ProcessInline --> PreparedIR
```

The `shouldSpillWire` function determines whether an expression needs to be converted to a wire:

[lib/Conversion/ExportVerilog/PrepareForEmission.cpp:68-74](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:68-74)

Wire spilling is performed by `lowerUsersToTemporaryWire`, which creates a wire and assigns the expression to it:

[lib/Conversion/ExportVerilog/PrepareForEmission.cpp:230-306](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:230-306)

Sources: [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:49-195](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:49-195), [lib/Conversion/ExportVerilog/PrepareForEmission.cpp:307-370](lib/Conversion/ExportVerilog/PrepareForEmission.cpp:307-370)

### Name Legalization

The name legalization process ensures that all identifiers in the generated Verilog are legal and don't conflict with keywords or other identifiers. This is handled by several key classes:

- `GlobalNameResolver`: Handles global name resolution and legalization
- `NameCollisionResolver`: Resolves conflicts between names
- `FieldNameResolver`: Handles struct field names in particular

```mermaid
classDiagram
    class GlobalNameResolver {
        +legalizeModuleNames()
        +legalizeInterfaceNames()
        +legalizeFunctionNames()
        +gatherEnumPrefixes()
    }
    
    class NameCollisionResolver {
        +getLegalName()
        +insertUsedName()
    }
    
    class GlobalNameTable {
        +getParameterVerilogName()
        +getEnumPrefix()
        +addReservedNames()
    }
    
    class FieldNameResolver {
        +getRenamedFieldName()
        +getEnumFieldName()
    }
    
    GlobalNameResolver --> GlobalNameTable: creates
    GlobalNameResolver --> NameCollisionResolver: uses
    FieldNameResolver --> GlobalNameTable: references
    NameCollisionResolver --> "LoweringOptions": references
```

The legalization process renames identifiers that conflict with Verilog keywords or other identifiers, ensuring uniqueness across the design.

Sources: [lib/Conversion/ExportVerilog/LegalizeNames.cpp:31-94](lib/Conversion/ExportVerilog/LegalizeNames.cpp:31-94), [lib/Conversion/ExportVerilog/LegalizeNames.cpp:99-140](lib/Conversion/ExportVerilog/LegalizeNames.cpp:99-140)

### ExportVerilog

The `ExportVerilog` pass is the final stage that processes the prepared IR and emits Verilog code. It includes several key components:

- `VerilogEmitter`: Main class that coordinates the emission process
- Dialect Visitors: Specific visitors for each dialect (HW, Comb, SV)
- Pretty Printing: Handles code formatting and indentation

```mermaid
flowchart TD
    ExportVerilog["ExportVerilog Pass"] --> VerilogEmitter["VerilogEmitter"]
    VerilogEmitter --> ProcessModules["Process Modules and Interfaces"]
    ProcessModules --> EmitHeader["Emit Module Headers"]
    ProcessModules --> EmitBody["Emit Module Bodies"]
    
    EmitBody --> HWVisitor["HW Dialect Visitor"]
    EmitBody --> CombVisitor["Comb Dialect Visitor"]
    EmitBody --> SVVisitor["SV Dialect Visitor"]
    
    HWVisitor --> PrettyPrinter["Pretty Printer"]
    CombVisitor --> PrettyPrinter
    SVVisitor --> PrettyPrinter
    
    PrettyPrinter --> VerilogCode["Verilog Code"]
```

The exporter uses expression precedence handling to ensure correct parenthesization:

[lib/Conversion/ExportVerilog/ExportVerilog.cpp:78-97](lib/Conversion/ExportVerilog/ExportVerilog.cpp:78-97)

Location information can be included as comments in the output:

[lib/Conversion/ExportVerilog/ExportVerilog.cpp:456-698](lib/Conversion/ExportVerilog/ExportVerilog.cpp:456-698)

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:119-218](lib/Conversion/ExportVerilog/ExportVerilog.cpp:119-218), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:699-866](lib/Conversion/ExportVerilog/ExportVerilog.cpp:699-866)

## LoweringOptions Configuration

The `LoweringOptions` class provides extensive configuration options for controlling the Verilog export process. These options affect both the preparation and emission phases.

```mermaid
classDiagram
    class LoweringOptions {
        +bool noAlwaysComb
        +bool allowExprInEventControl
        +bool disallowPackedArrays
        +bool disallowPackedStructAssignments
        +bool disallowLocalVariables
        +bool enforceVerifLabels
        +unsigned maximumNumberOfTermsPerExpression
        +unsigned emittedLineLength
        +bool explicitBitcast
        +LocationInfoStyle locationInfoStyle
        +bool disallowPortDeclSharing
        +bool disallowExpressionInliningInPorts
        +bool disallowMuxInlining
        +bool mitigateVivadoArrayIndexConstPropBug
        +bool emitWireInPorts
        +bool emitBindComments
        +bool caseInsensitiveKeywords
        +parse(StringRef options)
        +toString()
        +parseFromAttribute(ModuleOp module)
    }
    
    class LocationInfoStyle {
        <<enumeration>>
        Plain
        WrapInAtSquareBracket
        None
    }
    
    class WireSpillingHeuristic {
        <<enumeration>>
        SpillLargeTermsWithNamehints
    }
    
    LoweringOptions --> LocationInfoStyle
    LoweringOptions --> WireSpillingHeuristic
```

Key categories of options include:

1. **Language Feature Control**: Options like `noAlwaysComb` control whether SystemVerilog-specific features are used
2. **Output Formatting**: Options like `emittedLineLength` and `locationInfoStyle` control the appearance of the output
3. **Compatibility Options**: Options like `disallowPackedArrays` and `mitigateVivadoArrayIndexConstPropBug` ensure compatibility with older tools
4. **Code Generation Control**: Options like `maximumNumberOfTermsPerExpression` and `wireSpillingHeuristicSet` control how code is generated

The options can be set programmatically or via command-line flags with the `--lowering-options` flag.

Sources: [include/circt/Support/LoweringOptions.h:12-173](include/circt/Support/LoweringOptions.h:12-173), [lib/Support/LoweringOptions.cpp:24-208](lib/Support/LoweringOptions.cpp:24-208)

## Wire Spilling and Expression Handling

One of the most important aspects of the export process is handling complex expressions. The system uses several heuristics to determine when to "spill" an expression to a wire:

```mermaid
flowchart TD
    Expression["Expression in IR"] --> CheckInline{"Can be inlined?"}
    CheckInline -->|Yes| Inline["Emit inline"]
    CheckInline -->|No| SpillWire["Spill to wire"]
    
    CheckInline --> CheckTerms{"Too many terms?"}
    CheckTerms -->|Yes| SpillWire
    
    CheckInline --> CheckUses{"Multiple uses?"}
    CheckUses -->|Yes| SpillWire
    
    CheckInline --> CheckStructure{"Structural constraints?"}
    CheckStructure -->|Yes| SpillWire
    
    SpillWire --> Wire["Temporary wire declaration"]
    Wire --> UseWire["Use wire reference"]
```

Several key functions determine whether an expression should be inlined or spilled:

- `isExpressionEmittedInline`: Determines if an expression can be emitted inline
- `isExpressionUnableToInline`: Checks if an expression can never be inlined due to Verilog structural constraints
- `isDuplicatableExpression`: Checks if an expression can be duplicated when it has multiple uses

Sources: [lib/Conversion/ExportVerilog/ExportVerilog.cpp:870-894](lib/Conversion/ExportVerilog/ExportVerilog.cpp:870-894), [lib/Conversion/ExportVerilog/ExportVerilog.cpp:730-817](lib/Conversion/ExportVerilog/ExportVerilog.cpp:730-817)

## Name Handling and Symbol References

The system carefully manages names and symbol references throughout the export process:

```mermaid
flowchart TD
    Symbol["Symbol in IR"] --> IsKeyword{"Is Verilog keyword?"}
    IsKeyword -->|Yes| Rename["Append suffix (e.g., '_0')"]
    IsKeyword -->|No| CheckCollision{"Name collision?"}
    
    CheckCollision -->|Yes| Rename
    CheckCollision -->|No| UseOriginal["Use original name"]
    
    Rename --> UpdateReferences["Update all references"]
    UseOriginal --> UpdateReferences
    
    UpdateReferences --> EmitVerilog["Emit to Verilog"]
```

The system maintains a global name table to track renamed symbols and ensure consistent use throughout the generated code:

[lib/Conversion/ExportVerilog/ExportVerilogInternals.h:42-86](lib/Conversion/ExportVerilog/ExportVerilogInternals.h:42-86)

The `getVerilogValueName` function retrieves the Verilog name for a value:

[lib/Conversion/ExportVerilog/ExportVerilog.cpp:976-988](lib/Conversion/ExportVerilog/ExportVerilog.cpp:976-988)

Sources: [lib/Conversion/ExportVerilog/LegalizeNames.cpp:141-446](lib/Conversion/ExportVerilog/LegalizeNames.cpp:141-446)

## Usage Examples

The Code Generation and Export system is typically used through the `ExportVerilog` pass or the `firtool` command-line utility. Here are some basic usage patterns:

1. **Using the pass in MLIR-based tools**:
```
circt-opt input.mlir -export-verilog > output.sv
```

2. **Using with specific lowering options**:
```
circt-opt input.mlir --test-apply-lowering-options='options=noAlwaysComb,emittedLineLength=120' -export-verilog
```

3. **With firtool** (for FIRRTL input):
```
firtool input.fir --lowering-options=disallowLocalVariables --verilog > output.sv
```

The lowering options can be embedded directly in the IR using an attribute:

[lib/Support/LoweringOptions.cpp:196-208](lib/Support/LoweringOptions.cpp:196-208)

Sources: [test/firtool/style.fir:1-12](test/firtool/style.fir:1-12), [docs/VerilogGeneration.md:53-75](docs/VerilogGeneration.md:53-75)

## Common Challenges and Solutions

The Verilog export system addresses several common challenges in generating high-quality Verilog code:

1. **Expression Complexity**: Handles complex expressions by spilling to temporary wires when needed
2. **Name Collisions**: Resolves conflicts between identifiers and with Verilog keywords
3. **Tool Compatibility**: Provides options to ensure compatibility with various Verilog tools
4. **Location Information**: Preserves source location information as comments in the output
5. **Code Formatting**: Uses a sophisticated pretty-printing system for readable output

The system addresses compatibility issues with options like `disallowLocalVariables` for older Verilog tools:

[test/Conversion/ExportVerilog/disallow-local-vars.mlir:1-17](test/Conversion/ExportVerilog/disallow-local-vars.mlir:1-17)

Sources: [docs/VerilogGeneration.md:13-40](docs/VerilogGeneration.md:13-40)

## Related Systems

The Code Generation and Export system interfaces with several other CIRCT systems:

1. For FIRRTL Dialect lowering to HW and emission, see [FIRRTL to HW Lowering](#2.4)
2. For SystemVerilog import via the Moore dialect, see [SystemVerilog to CIRCT Conversion](#6.2)

The system is built on top of the core hardware dialects (HW, Comb, SV) and their visitors:

[lib/Conversion/ExportVerilog/ExportVerilog.cpp:19-34](lib/Conversion/ExportVerilog/ExportVerilog.cpp:19-34)

---

