<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page Platform Creation Pipeline · fetched 2026-11-19 -->

# Platform Creation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Renode/PlatformDescription/CreationDriver.cs](src/Renode/PlatformDescription/CreationDriver.cs)
- [src/Renode/PlatformDescription/FakeScriptHandler.cs](src/Renode/PlatformDescription/FakeScriptHandler.cs)
- [src/Renode/PlatformDescription/IScriptHandler.cs](src/Renode/PlatformDescription/IScriptHandler.cs)
- [src/Renode/PlatformDescription/ParsingError.cs](src/Renode/PlatformDescription/ParsingError.cs)
- [src/Renode/PlatformDescription/Syntax/Entry.cs](src/Renode/PlatformDescription/Syntax/Entry.cs)
- [src/Renode/PlatformDescription/Syntax/Grammar.cs](src/Renode/PlatformDescription/Syntax/Grammar.cs)
- [src/Renode/PlatformDescription/Syntax/PreinitAttribute.cs](src/Renode/PlatformDescription/Syntax/PreinitAttribute.cs)
- [src/Renode/PlatformDescription/UserInterface/MonitorScriptHandler.cs](src/Renode/PlatformDescription/UserInterface/MonitorScriptHandler.cs)
- [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs](tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs)

</details>



This page describes the multi-stage process by which REPL (Renode platform description) files are transformed into live emulation objects. This pipeline converts declarative hardware descriptions into instantiated C# peripheral objects connected to a machine's system bus.

For information about the REPL language syntax itself, see [REPL Language Syntax](#2.2.1). For the overall platform description system, see [Platform Description System](#2.2).

## Purpose and Scope

The Platform Creation Pipeline handles the complete transformation from text-based `.repl` files to running peripheral instances. This involves:

- Preprocessing source text (comment removal, indentation handling)
- Parsing declarative syntax into abstract syntax trees
- Resolving `using` directives and file dependencies
- Merging multi-declaration entries across files
- Validating type compatibility and references
- Computing creation and registration order based on dependencies
- Instantiating objects via .NET reflection
- Configuring properties and IRQ connections
- Registering peripherals with their parent registers
- Executing initialization scripts

## Pipeline Overview

```mermaid
flowchart TD
    Start["REPL File(s)"]
    PreLex["PreLexer.Process<br/>Comment removal<br/>Indentation to braces"]
    Parse["Grammar.Description<br/>Sprache parsing<br/>Syntax tree"]
    UsingsGraph["UsingsGraph<br/>File dependency resolution<br/>Depth-first traversal"]
    VarDecl["ProcessVariableDeclarations<br/>Collect type declarations"]
    VarEntry["CollectVariableEntries<br/>Collect entry updates"]
    Merge["VariableStore.GetMergedEntries<br/>Merge multi-declaration entries"]
    PreValid["ProcessEntryPreMerge<br/>Validate registration points<br/>Validate IRQ attributes"]
    PostValid["ProcessEntryPostMerge<br/>Match constructors<br/>Validate object values"]
    SortCreate["SortEntriesForCreation<br/>Dependency graph<br/>Topological sort"]
    Create["CreateFromEntry<br/>Invoke constructors<br/>via reflection"]
    Configure["SetPropertiesAndConnectInterrupts<br/>Set properties<br/>Wire IRQs"]
    SortReg["SortEntriesForRegistration<br/>Dependency graph<br/>Topological sort"]
    Register["RegisterFromEntries<br/>Register peripherals<br/>with parents"]
    Init["Execute Init Sections<br/>Run monitor commands"]
    End["Machine with<br/>Registered Peripherals"]
    
    Start --> PreLex
    PreLex --> Parse
    Parse --> UsingsGraph
    UsingsGraph --> VarDecl
    VarDecl --> VarEntry
    VarEntry --> Merge
    Merge --> PreValid
    PreValid --> PostValid
    PostValid --> SortCreate
    SortCreate --> Create
    Create --> Configure
    Configure --> SortReg
    SortReg --> Register
    Register --> Init
    Init --> End
```

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:178-279]()

## Stage 1: Preprocessing (PreLexer)

The `PreLexer` converts raw REPL source text into a form suitable for parsing by handling comments, multiline strings, and converting indentation-based syntax into brace-delimited blocks.

### PreLexer Processing Steps

| Step | Operation | Example |
|------|-----------|---------|
| Multiline string handling | Detects triple-quoted strings across lines | `'''string\nwith\nnewlines'''` |
| Comment removal | Strips `//` and `/* */` comments | `line // comment` → `line` |
| Indentation to braces | Converts 4-space indents to `{` `}` | Indented block → `{ ... }` |
| Semicolon insertion | Adds `;` between same-level statements | Two lines → `line1; line2` |

```mermaid
flowchart LR
    Raw["Raw REPL Text<br/>with indentation<br/>and comments"]
    MS["HandleMultilineStrings<br/>Process ''' strings"]
    Com["HandleComments<br/>Remove // and /* */"]
    Ind["Process Indentation<br/>Convert to braces<br/>Insert semicolons"]
    Out["Preprocessed Text<br/>Ready for parsing"]
    
    Raw --> MS
    MS --> Com
    Com --> Ind
    Ind --> Out
```

The indentation rules require 4 spaces per level and the first non-empty line cannot be indented. Braces within strings are preserved, and multiline comments in indent mode must finish at line end.

**Sources:** [src/Renode/PlatformDescription/PreLexer.cs:95-193](), [src/Renode/PlatformDescription/PreLexer.cs:195-290]()

## Stage 2: Parsing (Grammar)

The `Grammar` class defines Sprache parser combinators that convert preprocessed text into a strongly-typed syntax tree (`Description` object).

### Key Grammar Elements

```mermaid
graph TD
    Desc["Description"]
    Using["UsingEntry[]"]
    Entry["Entry[]"]
    Type["StringWithPosition<br/>Type name"]
    RegInfo["RegistrationInfo[]<br/>@ sysbus &lt;addr&gt;"]
    Attrs["Attribute[]"]
    CtorProp["ConstructorOrPropertyAttribute<br/>name: value"]
    IrqAttr["IrqAttribute<br/>source -> dest@pin"]
    InitAttr["InitAttribute<br/>init: { commands }"]
    Value["Value<br/>(string, number, range,<br/>reference, object, list)"]
    
    Desc --> Using
    Desc --> Entry
    Entry --> Type
    Entry --> RegInfo
    Entry --> Attrs
    Attrs --> CtorProp
    Attrs --> IrqAttr
    Attrs --> InitAttr
    CtorProp --> Value
```

The parser handles:
- **Type names**: Dotted identifiers like `Antmicro.Renode.Peripherals.UART`
- **Registration info**: `@ register <0x1000, +0x100>` or `@ register new RegistrationPoint { ... }`
- **Values**: Strings, numbers (hex/decimal), ranges, enums, references, inline objects, lists
- **IRQ connections**: `[source] -> destination@[pin]` with multiplexing via `|`
- **Init sections**: `init: { command1; command2 }`

**Sources:** [src/Renode/PlatformDescription/Syntax/Grammar.cs:18-426](), [src/Renode/PlatformDescription/CreationDriver.cs:281-298]()

## Stage 3: Using Directive Resolution

The `UsingsGraph` resolves file dependencies declared via `using` directives and ensures no circular dependencies or duplicate imports.

### UsingsGraph Traversal

```mermaid
flowchart TD
    Main["Main REPL file<br/>using 'A'<br/>using 'B'"]
    FileA["File A<br/>using 'C'"]
    FileB["File B"]
    FileC["File C"]
    
    Resolver["IUsingResolver<br/>Resolve(path, includer)"]
    Parse1["Parse main file"]
    Parse2["Parse file A"]
    Parse3["Parse file B"]
    Parse4["Parse file C"]
    
    Main --> Resolver
    Resolver --> Parse1
    Parse1 --> FileA
    Parse1 --> FileB
    FileA --> Parse2
    Parse2 --> FileC
    FileB --> Parse3
    FileC --> Parse4
    
    TraverseDF["TraverseDepthFirst<br/>C → A → B → main<br/>Process deepest first"]
    
    Parse4 --> TraverseDF
    Parse2 --> TraverseDF
    Parse3 --> TraverseDF
    Parse1 --> TraverseDF
```

The `IUsingResolver` interface handles path resolution, supporting:
- Absolute paths: `/path/to/file.repl`
- Relative paths: `./file.repl`, `../other/file.repl`
- Path prefixes: Searched directories for non-rooted paths

The system detects recurring usings (circular dependencies) and duplicate using entries in the same file.

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:178-184](), [src/Renode/PlatformDescription/UserInterface/PlatformDescriptionMachineExtensions.cs:38-74](), [tests/unit-tests/RenodeTests/PlatformDescription/UsingTests.cs:327-358]()

## Stage 4: Variable Declaration Collection

During the first depth-first traversal, `ProcessVariableDeclarations` collects all type declarations for variables.

### Variable Declaration Rules

| Scenario | Action | Example |
|----------|--------|---------|
| First declaration | Add to `VariableStore` | `cpu: ARM.Cortex_M3` |
| Redeclaration in same file | Error: `VariableAlreadyDeclared` | `cpu: ARM.Cortex_M3`<br/>`cpu: Other.Type` |
| Declaration without type | Deferred until later entries | `cpu: @ sysbus <0x1000>` |
| Local variable | Marked as local scope | `local temp: SomeType` |
| Already registered peripheral | Treated as builtin | `sysbus`, existing peripherals |

```mermaid
flowchart TD
    Entry["Entry with type:<br/>cpu: ARM.Cortex_M3"]
    Check{"Variable<br/>declared?"}
    Builtin{"Is<br/>builtin?"}
    Error["Throw VariableAlreadyDeclared"]
    Resolve["ResolveTypeOrThrow<br/>Find .NET type"]
    Declare["VariableStore.DeclareVariable<br/>Store type + position"]
    
    Entry --> Check
    Check -->|No| Resolve
    Check -->|Yes| Builtin
    Builtin -->|No| Error
    Builtin -->|Yes| Declare
    Resolve --> Declare
```

The `VariableStore` maintains separate scopes for local and global variables. Local variables (marked with `local` keyword) are only visible within their declaring file.

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:100-121](), [src/Renode/PlatformDescription/CreationDriver.cs:300-309]()

## Stage 5: Variable Entry Collection

During the second depth-first traversal, `CollectVariableEntries` associates entries with their declared variables and performs pre-merge validation.

### Entry Collection Process

Each entry is validated and added to its variable's entry list:

```mermaid
flowchart TD
    Entry["Entry:<br/>cpu: @ sysbus<br/>    Frequency: 1000000"]
    CheckVar{"Variable<br/>declared?"}
    ErrorNever["Error: VariableNeverDeclared"]
    CheckEmpty{"Entry<br/>empty?"}
    ErrorEmpty["Error: EmptyEntry"]
    AddEntry["Variable.AddEntry<br/>Store for merging"]
    PreMerge["ProcessEntryPreMerge<br/>Validate attributes"]
    
    Entry --> CheckVar
    CheckVar -->|No| ErrorNever
    CheckVar -->|Yes| CheckEmpty
    CheckEmpty -->|Yes| ErrorEmpty
    CheckEmpty -->|No| AddEntry
    AddEntry --> PreMerge
```

An entry is considered empty if it has no type, no registration info, and no attributes. Updating constructors (changing constructor parameters without redeclaring type) is logged but allowed.

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:123-161](), [src/Renode/PlatformDescription/CreationDriver.cs:444-572]()

## Stage 6: Entry Merging

After collection, the `VariableStore` merges multiple entries for the same variable into a single canonical entry.

### Merge Rules

```mermaid
graph TD
    Entries["Multiple entries<br/>for same variable"]
    
    Type["Type:<br/>First non-null type"]
    Reg["Registration:<br/>Last registration info"]
    Props["Properties:<br/>Later values override"]
    IRQs["IRQs:<br/>Later connections override"]
    Init["Init sections:<br/>Merged if 'add' suffix"]
    
    Merged["Merged Entry"]
    
    Entries --> Type
    Entries --> Reg
    Entries --> Props
    Entries --> IRQs
    Entries --> Init
    
    Type --> Merged
    Reg --> Merged
    Props --> Merged
    IRQs --> Merged
    Init --> Merged
```

**Merging Example:**

```repl
// File A
cpu: ARM.Cortex_M3 @ sysbus <0x1000>
    Frequency: 1000000

// File B (using "A")
cpu:
    Frequency: 2000000
    Placeholder: "override"
```

Result: Type from A, registration from A, Frequency=2000000, Placeholder="override"

**Init Section Merging:**

```repl
cpu: SomeType
    init: { Command1 }

cpu:
    init add: { Command2 }
```

Result: Both Command1 and Command2 executed in order.

**Sources:** [src/Renode/PlatformDescription/Syntax/Entry.cs:42-105](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:85-100](), [tests/unit-tests/RenodeTests/PlatformDescription/UsingTests.cs:120-217]()

## Stage 7: Pre-Merge Validation

`ProcessEntryPreMerge` validates attributes before merging, checking registration point compatibility and IRQ attribute consistency.

### Registration Point Validation

The validation ensures that the register's `IPeripheralRegister<TPeripheral, TRegistrationPoint>` interface matches the peripheral type and registration point type.

```mermaid
flowchart TD
    RegInfo["RegistrationInfo<br/>@ sysbus &lt;0x1000, +0x100&gt;"]
    
    CheckReg{"Register<br/>exists?"}
    ErrorMissing["Error: MissingReference"]
    
    GetInterfaces["Get IPeripheralRegister&lt;T,U&gt;<br/>interfaces from register"]
    
    CheckMatch{"Any interface<br/>matches peripheral<br/>type?"}
    ErrorNoInterface["Error: NoUsableRegisterInterface"]
    
    ValidatePoint["Validate registration point:<br/>Range, ObjectValue, ReferenceValue,<br/>or simple value → constructor"]
    
    FindCtor{"Find constructor<br/>for point?"}
    ErrorNoCtor["Error: NoCtorForRegistrationPoint"]
    
    FindDerived["Find most derived<br/>registration point type"]
    
    CheckAmbiguous{"Ambiguous?"}
    ErrorAmbiguous["Error: AmbiguousRegistrationPointType"]
    
    Success["Store RegistrationInterface,<br/>Constructor, ConvertedValue"]
    
    RegInfo --> CheckReg
    CheckReg -->|No| ErrorMissing
    CheckReg -->|Yes| GetInterfaces
    GetInterfaces --> CheckMatch
    CheckMatch -->|No| ErrorNoInterface
    CheckMatch -->|Yes| ValidatePoint
    ValidatePoint --> FindCtor
    FindCtor -->|No| ErrorNoCtor
    FindCtor -->|Yes| FindDerived
    FindDerived --> CheckAmbiguous
    CheckAmbiguous -->|Yes| ErrorAmbiguous
    CheckAmbiguous -->|No| Success
```

### IRQ Attribute Validation

IRQ validation checks:
- Source exists (GPIO property or numbered GPIO output)
- Destination exists and is `IGPIOReceiver`
- Arity matches (number of sources = number of destinations)
- No source used multiple times in same entry
- Default IRQ is unambiguous

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:444-572](), [tests/unit-tests/RenodeTests/PlatformDescription/VerificationTests.cs:358-398]()

## Stage 8: Post-Merge Validation

`ProcessEntryPostMerge` finds constructors for entries and nested `ObjectValue` instances.

### Constructor Matching Algorithm

```mermaid
flowchart TD
    Entry["Entry with attributes"]
    
    GetCtors["Get all public constructors<br/>for entry type"]
    
    FilterParams["For each constructor:<br/>Match parameters to attributes"]
    
    CheckParam{"Parameter<br/>name matches<br/>attribute?"}
    
    CheckType{"Parameter type<br/>compatible with<br/>attribute value?"}
    
    CheckOptional{"Parameter<br/>has default<br/>value?"}
    
    Compatible["Constructor compatible"]
    NotCompatible["Constructor not compatible"]
    
    CountCompat{"How many<br/>compatible?"}
    
    ErrorNone["Error: NoCtor"]
    ErrorMany["Error: AmbiguousCtor"]
    Success["Store constructor<br/>in Entry.Constructor"]
    
    Entry --> GetCtors
    GetCtors --> FilterParams
    FilterParams --> CheckParam
    CheckParam -->|No| CheckOptional
    CheckParam -->|Yes| CheckType
    CheckType -->|Yes| Compatible
    CheckType -->|No| NotCompatible
    CheckOptional -->|Yes| Compatible
    CheckOptional -->|No| NotCompatible
    
    Compatible --> CountCompat
    NotCompatible --> CountCompat
    
    CountCompat -->|0| ErrorNone
    CountCompat -->|&gt;1| ErrorMany
    CountCompat -->|1| Success
```

The algorithm considers:
- **Parameter name matching**: Case-insensitive, supports name aliases via `[NameAlias]` attribute
- **Type compatibility**: Uses `TryConvertSimpleValue` for primitives, checks reference types
- **Default values**: Optional parameters can be omitted
- **Object values**: Recursively finds constructors for nested inline objects

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:597-625](), [src/Renode/PlatformDescription/CreationDriver.cs:1057-1209]()

## Stage 9: Dependency-Based Creation Ordering

`SortEntriesForCreation` builds a dependency graph and performs topological sorting to determine object instantiation order.

### Dependency Graph Construction

```mermaid
flowchart TD
    Entry1["Entry: cpu"]
    Entry2["Entry: uart<br/>depends on cpu"]
    
    BuildGraph["BuildDependencyGraph<br/>creationNotRegistration: true"]
    
    ScanCtors["Scan constructor attributes<br/>for ReferenceValue"]
    
    AddEdge["Add edge: uart → cpu"]
    
    TopoSort["Topological sort<br/>using WalkGraph DFS"]
    
    Ordered["Sorted: [cpu, uart]"]
    
    Entry1 --> BuildGraph
    Entry2 --> BuildGraph
    BuildGraph --> ScanCtors
    ScanCtors --> AddEdge
    AddEdge --> TopoSort
    TopoSort --> Ordered
```

**Dependency Sources:**

| Element | Creates Dependency |
|---------|-------------------|
| Constructor parameter with `ReferenceValue` | Yes |
| Property with `ReferenceValue` | No (skipped for creation) |
| Registration info `@ register` | Yes |
| IRQ connection | No (skipped for creation) |

**Cycle Detection:**

If a cycle is detected, the system throws `ParsingError.CreationOrderCycle` with a detailed path showing the circular dependency.

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:311-377](), [src/Renode/PlatformDescription/CreationDriver.cs:383-442]()

## Stage 10: Object Creation

`CreateFromEntry` instantiates objects by invoking their constructors via .NET reflection.

### Creation Process

```mermaid
flowchart TD
    Entry["Sorted Entry"]
    
    CheckType{"Entry.Type<br/>is null?"}
    Skip["Skip (already exists)"]
    
    GetCtor["Entry.Constructor"]
    PrepParams["PrepareConstructorParameters<br/>Resolve references<br/>Convert values<br/>Create nested objects"]
    
    Invoke["constructor.Invoke(params)"]
    
    CatchEx{"Exception?"}
    ErrorCtor["Error: ConstructionException<br/>with inner exception"]
    
    StoreDisposable{"Is IDisposable?"}
    TrackDisposable["Add to createdDisposables"]
    
    StoreValue["Entry.Variable.Value = result"]
    Success["Object created"]
    
    Entry --> CheckType
    CheckType -->|Yes| Skip
    CheckType -->|No| GetCtor
    GetCtor --> PrepParams
    PrepParams --> Invoke
    Invoke --> CatchEx
    CatchEx -->|Yes| ErrorCtor
    CatchEx -->|No| StoreDisposable
    StoreDisposable -->|Yes| TrackDisposable
    StoreDisposable -->|No| StoreValue
    TrackDisposable --> StoreValue
    StoreValue --> Success
```

**Parameter Preparation:**

1. **Simple values**: Convert using `TryConvertSimpleValue` (numbers, strings, enums, ranges)
2. **References**: Retrieve from `VariableStore.GetVariableFromReference`
3. **Object values**: Recursively call `CreateFromObjectValue`
4. **Default values**: Use parameter's default value if not provided

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:641-697](), [src/Renode/PlatformDescription/CreationDriver.cs:708-760]()

## Stage 11: Property Configuration and IRQ Wiring

After creation, `SetPropertiesAndConnectInterrupts` configures object properties and wires interrupt connections.

### Property Setting

```mermaid
flowchart TD
    Attrs["ConstructorOrPropertyAttribute<br/>that are properties"]
    
    GetProp["Get PropertyInfo<br/>via reflection"]
    
    CheckWritable{"Is<br/>writable?"}
    ErrorNotWritable["Error: PropertyNotWritable"]
    
    PrepValue["Prepare value:<br/>Simple/Reference/ObjectValue"]
    
    SetProp["property.SetValue(object, value)"]
    
    CatchEx{"Exception?"}
    ErrorSet["Error: PropertySettingException"]
    
    Success["Property set"]
    
    Attrs --> GetProp
    GetProp --> CheckWritable
    CheckWritable -->|No| ErrorNotWritable
    CheckWritable -->|Yes| PrepValue
    PrepValue --> SetProp
    SetProp --> CatchEx
    CatchEx -->|Yes| ErrorSet
    CatchEx -->|No| Success
```

### IRQ Connection

IRQ connections support:
- **Simple connections**: `Irq -> receiver@5`
- **Multiplexed connections**: `Irq -> recv1@5 | recv2@10`
- **Multi-source/destination**: `[0-3, Irq] -> receiver@[5-8]`
- **Cancellation**: `Irq -> none`
- **Automatic combiners**: Multiple sources to same destination create `CombinedInput`

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:1534-1656](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:581-594](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:826-845]()

## Stage 12: Dependency-Based Registration Ordering

`SortEntriesForRegistration` builds a separate dependency graph considering registration dependencies.

### Registration Dependencies

```mermaid
flowchart TD
    Entry["Entry with<br/>RegistrationInfo"]
    
    BuildGraph["BuildDependencyGraph<br/>creationNotRegistration: false"]
    
    ScanReg["Scan RegistrationInfo<br/>for ReferenceValue register"]
    
    SkipCtorProp["Skip ConstructorOrPropertyAttribute<br/>Skip IrqAttribute"]
    
    AddEdge["Add edge: entry → register"]
    
    TopoSort["Topological sort"]
    
    Ordered["Sorted for registration"]
    
    Entry --> BuildGraph
    BuildGraph --> ScanReg
    BuildGraph --> SkipCtorProp
    ScanReg --> AddEdge
    AddEdge --> TopoSort
    TopoSort --> Ordered
```

The registration graph only considers `RegistrationInfo.Register` references, ensuring that parent registers are created before children attempt registration.

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:317-321](), [src/Renode/PlatformDescription/CreationDriver.cs:383-442]()

## Stage 13: Peripheral Registration

`RegisterFromEntries` registers peripherals with their parent registers using the appropriate `IPeripheralRegister<T, U>` interface.

### Registration Process

```mermaid
flowchart TD
    Entry["Entry with<br/>RegistrationInfo"]
    
    CheckCancel{"Registration<br/>cancelled?<br/>(@ none)"}
    Unregister["Unregister from<br/>previous parent"]
    SkipReg["Skip registration"]
    
    CheckParents{"All parent<br/>registers<br/>registered?"}
    Defer["Defer registration<br/>to next iteration"]
    
    PrepPoint["Prepare registration point:<br/>Invoke constructor if needed"]
    
    GetInterface["Get IPeripheralRegister&lt;T,U&gt;<br/>interface from register"]
    
    InvokeReg["interface.Register(peripheral, point)"]
    
    SetName{"Alias<br/>specified?"}
    SetAlias["machine.SetLocalName(alias)"]
    SetDefault["machine.SetLocalName(variableName)"]
    
    Success["Registered"]
    
    Entry --> CheckCancel
    CheckCancel -->|Yes| Unregister
    Unregister --> SkipReg
    CheckCancel -->|No| CheckParents
    CheckParents -->|No| Defer
    CheckParents -->|Yes| PrepPoint
    PrepPoint --> GetInterface
    GetInterface --> InvokeReg
    InvokeReg --> SetName
    SetName -->|Yes| SetAlias
    SetName -->|No| SetDefault
    SetAlias --> Success
    SetDefault --> Success
```

**Registration Retry Logic:**

If registration fails because parent registers aren't ready, entries are deferred and retried. If no progress is made across iterations, an error is thrown: `ParsingError.RegistrationException`.

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:1658-1814](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:32-57]()

## Stage 14: Init Section Execution

After registration, init sections are executed via the `IScriptHandler` interface.

### Init Section Processing

```mermaid
flowchart TD
    Entry["Entry with<br/>InitAttribute"]
    
    Validate["scriptHandler.ValidateInit<br/>Check syntax"]
    
    Valid{"Validation<br/>passed?"}
    ErrorInit["Error: InitSectionValidationError"]
    
    Execute["scriptHandler.Execute<br/>Run monitor commands"]
    
    Success["Init completed"]
    
    Entry --> Validate
    Validate --> Valid
    Valid -->|No| ErrorInit
    Valid -->|Yes| Execute
    Execute --> Success
```

**Init Section Features:**

- Commands are executed in the monitor context
- Can reference the created peripheral by name
- Support for base init: `init: { base init; AdditionalCommand }`
- Object values can also have init sections (executed during creation)

**Reset Sections:**

Reset sections (declared with `reset:`) are registered but not executed immediately. They are invoked when the machine is reset.

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:245-265](), [src/Renode/PlatformDescription/CreationDriver.cs:627-639]()

## Complete Creation Flow Example

### Input REPL Files

**base.repl:**
```repl
cpu: CPU.ARM.Cortex_M3 @ sysbus
    Frequency: 48000000
```

**platform.repl:**
```repl
using "base.repl"

uart: UART.NS16550 @ sysbus <0x40001000, +0x1000>
    -> cpu@15
    
uart:
    BaudRate: .B115200
    init:
        LogLevel -1
```

### Processing Stages

| Stage | Action | Result |
|-------|--------|--------|
| 1. PreLex | Convert indentation to braces | Brace-delimited structure |
| 2. Parse | Build syntax tree | `Description` with entries |
| 3. Usings | Resolve "base.repl" | Loaded and parsed |
| 4. Var Decl | Collect types | `cpu: Cortex_M3`, `uart: NS16550` |
| 5. Var Entry | Associate entries | 1 entry for cpu, 2 for uart |
| 6. Merge | Merge uart entries | Combined registration + properties |
| 7. Pre-valid | Validate | Registration point, IRQ valid |
| 8. Post-valid | Find constructors | Matched for cpu, uart |
| 9. Sort Create | Order by deps | [cpu, uart] (uart depends on cpu) |
| 10. Create | Invoke constructors | Objects instantiated |
| 11. Configure | Set properties, wire IRQ | BaudRate set, IRQ connected |
| 12. Sort Reg | Order for registration | [cpu, uart] (uart registers with sysbus) |
| 13. Register | Register peripherals | uart at sysbus.uart |
| 14. Init | Execute init | LogLevel command executed |

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:178-279](), [tests/unit-tests/RenodeTests/PlatformDescription/UsingTests.cs:23-34]()

## Error Handling and Validation

The pipeline performs extensive validation at each stage, throwing `ParsingException` with specific `ParsingError` codes:

### Common Error Types

| Error Code | Stage | Cause |
|------------|-------|-------|
| `SyntaxError` | PreLex/Parse | Invalid syntax |
| `VariableNeverDeclared` | Var Entry | Variable used without type declaration |
| `VariableAlreadyDeclared` | Var Decl | Type declared multiple times |
| `TypeNotResolved` | Var Decl | C# type not found |
| `MissingReference` | Pre-valid | Referenced variable doesn't exist |
| `NoUsableRegisterInterface` | Pre-valid | Register can't accept peripheral type |
| `TypeMismatch` | Pre-valid | Value type doesn't match parameter |
| `NoCtor` | Post-valid | No matching constructor found |
| `AmbiguousCtor` | Post-valid | Multiple constructors match |
| `CreationOrderCycle` | Sort Create | Circular dependency in creation |
| `RegistrationOrderCycle` | Sort Reg | Circular dependency in registration |
| `ConstructionException` | Create | Constructor threw exception |
| `PropertySettingException` | Configure | Property setter threw exception |
| `RegistrationException` | Register | Registration failed |

Each error includes detailed context: file path, line number, column number, and descriptive message.

**Sources:** [src/Renode/PlatformDescription/ParsingError.cs:9-60](), [src/Renode/PlatformDescription/CreationDriver.cs:336-377]()

## Key Classes and Interfaces

### Primary Classes

```mermaid
classDiagram
    class CreationDriver {
        +ProcessFile(path)
        +ProcessDescription(source)
        -ProcessInner()
        -ParseDescription()
        -SortEntriesForCreation()
        -CreateFromEntry()
        -RegisterFromEntries()
    }
    
    class VariableStore {
        +DeclareVariable(name, type)
        +GetVariableFromReference()
        +GetMergedEntries()
        +AddBuiltinOrAlreadyRegisteredVariable()
    }
    
    class UsingsGraph {
        +TraverseDepthFirst(callback)
    }
    
    class PreLexer {
        +Process(source) IEnumerable~string~
        +HandleMultilineStrings()
        +HandleComments()
    }
    
    class Grammar {
        +Description Parser~Description~
        +Entry Parser~Entry~
        +Value Parser~Value~
        +IrqAttribute Parser~IrqAttribute~
    }
    
    class Entry {
        +VariableName string
        +Type StringWithPosition
        +RegistrationInfos
        +Attributes
        +Constructor ConstructorInfo
        +Variable Variable
        +MergeWith(Entry)
    }
    
    CreationDriver --> VariableStore
    CreationDriver --> UsingsGraph
    CreationDriver --> PreLexer
    CreationDriver --> Grammar
    CreationDriver --> Entry
```

### Supporting Types

| Type | Purpose |
|------|---------|
| `Value` | Base class for attribute values (String, Number, Range, Reference, Object, List, Enum, Bool) |
| `Attribute` | Base class for entry attributes (ConstructorOrProperty, Irq, Init, Reset) |
| `RegistrationInfo` | Describes where/how to register a peripheral |
| `Variable` | Tracks variable name, type, declaration location, and entries |
| `IUsingResolver` | Interface for resolving using directive paths |
| `IScriptHandler` | Interface for executing init/reset sections |

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:35-50](), [src/Renode/PlatformDescription/Syntax/Entry.cs:16-160]()

## Performance Considerations

The pipeline is designed for correctness and clarity rather than raw speed, as platform descriptions are typically processed once at machine startup. However, several optimizations are present:

1. **Lazy parsing**: Files are only parsed when reached via using directives
2. **Single-pass merging**: Entries are merged in a single traversal
3. **Cached constructor matching**: Once found, constructors are stored in entries
4. **Parallel-safe registration**: Registration retry allows eventual consistency
5. **Disposable tracking**: Created disposables are tracked for cleanup on error

**Sources:** [src/Renode/PlatformDescription/CreationDriver.cs:266-279]()

---

