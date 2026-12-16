<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page REPL Language Syntax · fetched 2026-11-19 -->

# REPL Language Syntax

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



**Purpose**: This document provides a comprehensive reference for the REPL (REnode Platform Language) syntax, including grammar rules, language constructs, and examples for writing platform description files.

**Scope**: This page covers the textual syntax of `.repl` files. For information about how REPL files are parsed and transformed into actual hardware objects, see [Platform Creation Pipeline](#2.2.2). For examples of complete platform definitions, see the Platform Definitions Library pages (sections 3.x).

## Overview

REPL is a domain-specific language for describing hardware platforms in Renode. It uses a declarative syntax to specify peripherals, their types, registration points, properties, and interconnections (particularly interrupt routing).

The language is parsed by `Grammar.cs` using the Sprache parser combinator library, producing a syntax tree of `Description`, `Entry`, `Attribute`, and `Value` objects.

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:1-488]()

## REPL File Structure

```mermaid
graph TB
    Description["Description<br/>(root)"]
    Usings["Usings<br/>(optional)"]
    Entries["Entries<br/>(one or more)"]
    
    Entry["Entry<br/>(variable: type @ register)"]
    Attributes["Attributes<br/>(properties, IRQs, sections)"]
    
    Description --> Usings
    Description --> Entries
    Entries --> Entry
    Entry --> Attributes
    
    Attributes --> CtorProp["ConstructorOrPropertyAttribute"]
    Attributes --> IrqAttr["IrqAttribute"]
    Attributes --> PreinitAttr["PreinitAttribute"]
    Attributes --> InitAttr["InitAttribute"]
    Attributes --> ResetAttr["ResetAttribute"]
```

**REPL File Components**:
1. **Using statements** (optional): Import other REPL files
2. **Entries**: Device/peripheral declarations with optional attributes
3. **Separators**: Entries are separated by semicolons (`;`)

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:430-435](), [src/Renode/PlatformDescription/Syntax/Entry.cs:1-182]()

## Entry Declaration Syntax

An entry declares a peripheral or device with the following structure:

```
[local] variableName: [TypeName] [@registrationInfo] [as "alias"] [{attributes}]
```

```mermaid
graph LR
    VarName["Variable Name<br/>(identifier)"]
    Colon["':' separator"]
    Type["Type Name<br/>(optional)"]
    RegInfo["Registration Info<br/>(optional)"]
    Alias["Alias<br/>(optional)"]
    Attrs["Attributes<br/>(optional)"]
    
    VarName --> Colon
    Colon --> Type
    Type --> RegInfo
    RegInfo --> Alias
    Alias --> Attrs
```

### Entry Components

| Component | Syntax | Required | Description |
|-----------|--------|----------|-------------|
| **local keyword** | `local` | No | Marks variable as local-scope |
| **Variable name** | `identifier` | Yes | Name to reference this peripheral |
| **Colon** | `:` | Yes | Separator after variable name |
| **Type name** | `Namespace.Class.Name` | Creating entry only | Fully-qualified type name |
| **Registration info** | `@ register <address>` | No | Where to register peripheral |
| **Alias** | `as "name"` | No | Alternative registration name |
| **Attributes** | `{ ... }` | No | Properties, IRQs, sections |

**Example Entries**:
```repl
// Simple declaration with registration
cpu: Antmicro.Renode.Peripherals.CPU.CortexM @ sysbus

// With registration point
uart: Antmicro.Renode.Peripherals.UART.PL011 @ sysbus <0x10000000, +0x1000>

// Updating existing peripheral (no type)
cpu:
    frequency: 48000000

// With alias
timer: Timer @ sysbus <0x40000000, +0x100> as "timer0"

// With attributes in braces
gpio: GPIO @ sysbus <0x50000000, +0x1000>
{
    numberOfPins: 32;
    [IRQ0] -> nvic@10
}
```

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:414-423](), [src/Renode/PlatformDescription/Syntax/Entry.cs:18-32](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:84-100]()

## Value Types

REPL supports multiple value types that can be used in attributes and registration points:

```mermaid
graph TB
    Value["Value<br/>(base type)"]
    
    Value --> String["StringValue<br/>quoted strings"]
    Value --> Numerical["NumericalValue<br/>decimal/hex numbers"]
    Value --> Range["RangeValue<br/>address ranges"]
    Value --> Enum["EnumValue<br/>enum members"]
    Value --> Bool["BoolValue<br/>true/false"]
    Value --> Reference["ReferenceValue<br/>peripheral references"]
    Value --> Object["ObjectValue<br/>inline objects"]
    Value --> List["ListValue<br/>arrays/lists"]
    Value --> Empty["EmptyValue<br/>default values"]
    Value --> None["null<br/>none keyword"]
```

### Value Type Syntax Table

| Type | Syntax | Examples | Parser |
|------|--------|----------|--------|
| **String** | `"text"` or `'''multiline'''` | `"hello"`, `'''line1\nline2'''` | [Grammar.cs:143-153]() |
| **Decimal Number** | `[0-9_]+` | `123`, `1_000_000`, `-42` | [Grammar.cs:69-71]() |
| **Hexadecimal Number** | `0x[0-9A-Fa-f_]+` | `0xFF`, `0x1000_0000` | [Grammar.cs:80-81]() |
| **Range** | `<start, end>` or `<start, +size>` | `<0x1000, 0x2000>`, `<0x0, +0x100>` | [Grammar.cs:166-173]() |
| **Enum** | `Type.Value` or `.Value` | `State.Active`, `.Inactive` | [Grammar.cs:175-185]() |
| **Boolean** | `true` or `false` | `true`, `false` | [Grammar.cs:124-126]() |
| **Reference** | `variableName` | `cpu`, `sysbus` | [Grammar.cs:193]() |
| **Inline Object** | `new TypeName { ... }` | `new Range { start: 0 }` | [Grammar.cs:187-191]() |
| **List** | `[val1, val2, ...]` | `[1, 2, 3]`, `["a", "b"]` | [Grammar.cs:198-210]() |
| **Empty** | `empty` | `empty` | [Grammar.cs:130]() |
| **None** | `none` | `none` | [Grammar.cs:128]() |

**String Escaping**: In single-line strings (`"..."`), use `\"` for quotes and `\\` for backslashes. In multi-line strings (`'''...'''`), use `\'''` to escape the triple-quote delimiter.

**Number Separators**: Underscores (`_`) can be used as digit separators for readability: `0x1234_5678` or `1_000_000`.

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:212-220](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:103-128]()

## Registration Syntax

Registration specifies where a peripheral is attached in the system bus hierarchy:

```mermaid
graph TB
    RegInfo["RegistrationInfo"]
    
    RegInfo --> AtSign["'@' symbol"]
    AtSign --> Register["register (reference)"]
    Register --> RegPoint["Registration Point<br/>(optional)"]
    
    RegPoint --> None["none<br/>(cancel registration)"]
    RegPoint --> Simple["Simple Value<br/>(address, range)"]
    RegPoint --> Object["Object Value<br/>(custom registration)"]
    
    style None fill:#ffe0e0
```

### Registration Forms

| Form | Syntax | Example | Description |
|------|--------|---------|-------------|
| **Simple registration** | `@ register` | `@ sysbus` | Default registration point |
| **Address registration** | `@ register <addr, +size>` | `@ sysbus <0x1000, +0x100>` | Register at address range |
| **Object registration** | `@ register new Type { ... }` | `@ sysbus new BusRangeRegistration { range: <0, 100> }` | Custom registration point object |
| **Cancellation** | `@ none` | `@ none` | Unregister peripheral |
| **Multiple registrations** | `@ { reg1 point1; reg2 point2 }` | `@ { sysbus <0, 10>; apb <20, 30> }` | Register at multiple points |

**Updating Registration**: An entry without a type declaration updates an existing peripheral's registration:

```repl
cpu: MockCPU @ register1
cpu: @ register2  // Moves cpu to register2
```

**Canceling Registration**:
```repl
cpu: MockCPU @ sysbus <0, 1>
cpu: @ none  // Unregister cpu
```

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:222-240](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:32-57]()

## Constructor and Property Attributes

Attributes within braces `{ }` specify constructor parameters or set properties on peripherals:

```
variableName: Type @ register
{
    constructorParam: value;
    PropertyName: value
}
```

```mermaid
graph LR
    CtorOrProp["ConstructorOrPropertyAttribute"]
    Name["Attribute Name<br/>(identifier)"]
    Colon["':' separator"]
    Value["Value<br/>(any value type)"]
    
    CtorOrProp --> Name
    Name --> Colon
    Colon --> Value
```

### Attribute Semantics

The CreationDriver determines whether an attribute is a constructor parameter or property based on:
1. **Constructor matching**: If a constructor parameter with that name exists
2. **Property existence**: If a writable property with that name exists
3. **Type compatibility**: The value type must be compatible

**Example**:
```repl
cpu: Antmicro.Renode.UnitTests.Mocks.MockCPU @ sysbus
{
    // Constructor parameter
    cpuId: 0;
    
    // Property
    Placeholder: "example";
    EnumValue: TwoStateEnum.Two;
    
    // Boolean property
    enableCache: true;
    
    // List property
    interruptNumbers: [10, 20, 30]
}
```

**Updating Attributes**: Later entries can update constructor parameters and properties:
```repl
cpu: MockCPU @ sysbus
{
    Placeholder: "one";
    EnumValue: TwoStateEnum.Two
}

cpu:
{
    Placeholder: "two"  // Updates to "two", EnumValue stays TwoStateEnum.Two
}
```

**The `none` Keyword**: Sets a value to its default (typically null):
```repl
cpu:
{
    EnumValue: none  // Resets to default enum value
}
```

**The `empty` Keyword**: Sets a value to its type's default value:
```repl
peripheral:
{
    mockInt: empty;      // Sets to 0
    mockString: empty;   // Sets to null
    mockList: empty      // Sets to null (not empty list)
}
```

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:242-246](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:84-100]()

## IRQ Routing Syntax

IRQ attributes define interrupt connections between peripherals. This is one of REPL's most complex syntax features:

```mermaid
graph TB
    IrqAttr["IrqAttribute"]
    
    IrqAttr --> Sources["Source IRQs<br/>(optional)"]
    IrqAttr --> Arrow["'->' operator"]
    IrqAttr --> Destinations["Destination(s)"]
    
    Sources --> DefaultSrc["Default IRQ<br/>(implicit)"]
    Sources --> NamedSrc["Named IRQ<br/>[Irq, OtherIrq]"]
    Sources --> NumberedSrc["Numbered GPIO<br/>[0-5, 10]"]
    
    Destinations --> SingleDest["Single Destination<br/>receiver@10"]
    Destinations --> MultiDest["Multiple Destinations<br/>rcv@[0-2] | rcv2@[3-5]"]
    Destinations --> NoneDest["None<br/>(disconnect)"]
    
    style NoneDest fill:#ffe0e0
```

### IRQ Syntax Forms

| Form | Syntax | Example | Description |
|------|--------|---------|-------------|
| **Default source** | `-> dest@N` | `-> nvic@10` | Uses default IRQ output |
| **Named source** | `[IrqName] -> dest@N` | `[Irq] -> nvic@10` | Specific named IRQ |
| **Numbered source** | `[N] -> dest@M` | `[5] -> nvic@10` | GPIO pin number |
| **Range source** | `[N-M] -> dest@[X-Y]` | `[0-3] -> nvic@[10-13]` | Multiple connections |
| **Multiple sources** | `[Irq, N-M] -> dest@[X-Y]` | `[Irq, 0-2] -> nvic@[5-7]` | Mixed source types |
| **Multiplexed** | `src -> d1@N \| d2@M` | `Irq -> nvic@5 \| gic@10` | One-to-many |
| **Disconnect** | `[Irq] -> none` | `Irq -> none` | Remove connection |

### IRQ Syntax Details

**Source Specification**:
- **Omitted**: Uses the default IRQ (if only one exists)
- **Named**: `[IrqName]` - references a named GPIO property
- **Numbered**: `[N]` - references GPIO by index in a numbered connector
- **Range**: `[N-M]` - expands to multiple connections

**Destination Specification**:
- **Single**: `peripheral@number` - connect to specific IRQ input
- **Range**: `peripheral@[N-M]` - parallel connections to multiple inputs
- **Local Index**: `peripheral#index@number` - for peripherals with multiple IRQ receivers

**Multiplexing**: Use `|` to connect one source to multiple destinations:
```repl
sender: MockSender @ sysbus
{
    Irq -> receiver1@10 | receiver2@20 | receiver3@30
}
```

**IRQ Range Expansion**: When sources and destinations are ranges, they're paired element-wise:
```repl
gpio: GPIO @ sysbus
{
    gpios: 8;
    [0-3] -> nvic@[10-13]  // Connects: 0->10, 1->11, 2->12, 3->13
}
```

**Example: Complete IRQ Configuration**:
```repl
sender: MockGPIOByNumberConnectorPeripheral @ sysbus
{
    gpios: 64;
    
    // Mixed sources to multiple destinations
    [0-2, 3-5, Irq, OtherIrq] -> receiver@[0-7] | receiver@[8-15];
    
    // Single numbered GPIO
    6 -> receiver2@7;
    
    // Disconnecting
    Irq -> none
}
```

**Automatic IRQ Combining**: If multiple sources connect to the same destination input, Renode automatically inserts a `CombinedInput` peripheral:
```repl
receiver: MockReceiver @ sysbus
sender: MockSender @ sysbus
{
    Irq -> receiver@0;
    AnotherIrq -> receiver@0  // Creates CombinedInput automatically
}
```

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:289-400](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:581-594](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:714-823]()

## Special Sections

REPL supports three special sections that execute monitor commands at specific lifecycle points:

```mermaid
graph TB
    Sections["Special Sections"]
    
    Sections --> Preinit["preinit:<br/>Before peripheral creation"]
    Sections --> Init["init:<br/>After registration"]
    Sections --> Reset["reset:<br/>On machine reset"]
    
    Preinit --> PreinitAdd["preinit add:<br/>Append to existing"]
    Init --> InitAdd["init add:<br/>Append to existing"]
    Reset --> ResetAdd["reset add:<br/>Append to existing"]
    
    style Preinit fill:#e0f0ff
    style Init fill:#e0ffe0
    style Reset fill:#ffe0e0
```

### Section Syntax

All sections use monitor command syntax enclosed in braces:

```repl
peripheral: Type @ register
{
    sectionName: {
        monitor command 1;
        monitor command 2;
        ...
    }
}
```

### Preinit Section

Executes **before** the peripheral is created. Useful for compiling custom peripherals or setting up dependencies.

```repl
customPeripheral: MyNamespace.CustomType @ sysbus
{
    preinit: {
        i @custom_peripheral.cs
    }
}
```

**Preinit Add**: Appends commands to existing preinit section from earlier entry:
```repl
cpu: CPU @ sysbus
{
    preinit: {
        echo "First preinit"
    }
}

cpu:
{
    preinit add: {
        echo "Added to preinit"
    }
}
// Result: both echo commands execute
```

### Init Section

Executes **after** the peripheral is registered. Used for configuration that requires the peripheral to be fully created and registered.

```repl
uart: UART @ sysbus <0x40000000, +0x1000>
{
    init: {
        RecordToFile @uart.log
    }
}
```

**Init Add**: Appends to existing init section:
```repl
uart: UART @ sysbus
{
    init: {
        RecordToFile @output.log
    }
}

uart:
{
    init add: {
        WriteChar 0x41  # 'A'
    }
}
```

### Reset Section

Registers a macro to execute on machine reset. The commands are stored and executed every time `machine Reset` is called.

```repl
cpu: CPU @ sysbus
{
    reset: {
        PC 0x08000000
    }
}
```

**Reset Add**: Appends to existing reset macro:
```repl
cpu: CPU @ sysbus
{
    reset: {
        PC 0x08000000
    }
}

cpu:
{
    reset add: {
        SetRegisterValue 0 0x12345678
    }
}
```

### Section Execution Context

Monitor commands in sections are prefixed with the peripheral name automatically:
```repl
uart: UART @ sysbus <0x1000, +0x100>
{
    init: {
        RecordToFile @uart.log
    }
}
// Executes as: "uart RecordToFile @uart.log"
```

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:261-287](), [src/Renode/PlatformDescription/UserInterface/MonitorScriptHandler.cs:27-101](), [src/Renode/PlatformDescription/Syntax/PreinitAttribute.cs:1-40]()

## Using Statements

Using statements import other REPL files, enabling modular platform definitions:

```
using "path/to/file.repl"
using "other_file.repl" prefixed "prefix_"
```

```mermaid
graph TB
    Using["Using Statement"]
    
    Using --> Path["File Path<br/>(quoted string)"]
    Using --> Prefix["Prefixed<br/>(optional)"]
    
    Prefix --> PrefixStr["Prefix String<br/>(quoted)"]
    
    Path --> Absolute["Absolute Path<br/>/full/path/file.repl"]
    Path --> Relative["Relative Path<br/>../other/file.repl"]
    Path --> AtPath["@ Path<br/>@platforms/board.repl"]
```

### Using Syntax

**Basic Import**:
```repl
using "common/cortexm.repl"
```

**With Prefix**: All variables from the imported file are prefixed:
```repl
using "cpu_cluster.repl" prefixed "cluster0_"
// If cpu_cluster.repl declares 'cpu', it becomes 'cluster0_cpu'
```

**Multiple Usings**: Separated by semicolons:
```repl
using "memory.repl";
using "peripherals.repl";
using "interrupts.repl"
```

### Path Resolution

1. **Relative paths**: Resolved relative to the current REPL file's directory
2. **Absolute paths**: Used as-is
3. **@ paths**: Resolved through Renode's platform path search mechanism

### Using Behavior

**Variable Merging**: Variables declared in multiple files are merged:
```repl
// file1.repl
cpu: ARM.CortexM @ sysbus
{
    frequency: 48000000
}

// file2.repl
using "file1.repl"
cpu:  // Updates existing cpu
{
    nvic: nvic
}
```

**Duplicate Detection**: Using the same file multiple times in the hierarchy is detected:
```repl
using "common.repl"
using "base.repl"  // If base.repl also uses common.repl, error is raised
```

**Local Variables**: Variables declared with `local` keyword are not visible to files that import the declaring file:
```repl
// internal.repl
local helper: Helper @ none  // Not exported

// main.repl
using "internal.repl"
// 'helper' is not accessible here
```

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:155-164](), [src/Renode/PlatformDescription/CreationDriver.cs:62-75]()

## Variable Scoping and Merging

REPL supports variable declaration, updating, and merging across entries and files:

```mermaid
graph TB
    VarStore["Variable Store"]
    
    VarStore --> Builtin["Builtin Variables<br/>machine, sysbus"]
    VarStore --> Declared["Declared Variables<br/>with type"]
    VarStore --> Local["Local Variables<br/>file-scoped"]
    
    Declared --> Creating["Creating Entry<br/>variableName: Type"]
    Declared --> Updating["Updating Entry<br/>variableName: (no type)"]
    
    Creating --> Merge["Merge Process"]
    Updating --> Merge
    
    Merge --> Final["Final Merged Entry"]
    
    style Builtin fill:#e0e0ff
    style Local fill:#ffe0e0
```

### Variable Declaration

**Creating Entry**: Declares a new variable with a type:
```repl
cpu: Antmicro.Renode.Peripherals.CPU.CortexM @ sysbus
```

**Updating Entry**: Updates an existing variable (no type specified):
```repl
cpu:
{
    frequency: 48000000
}
```

### Merging Rules

When multiple entries reference the same variable, they are merged according to these rules:

| Component | Merge Behavior |
|-----------|----------------|
| **Type** | Last non-null type wins |
| **Registration** | Last non-null registration wins |
| **Alias** | Last non-null alias wins |
| **Constructor/Property Attributes** | Later attributes override earlier ones with same name |
| **IRQ Attributes** | All IRQ attributes are collected, later ones override sources |
| **Preinit Section** | Merged or replaced based on `add` suffix |
| **Init Section** | Merged or replaced based on `add` suffix |
| **Reset Section** | Merged or replaced based on `add` suffix |

**Example Merge**:
```repl
// Entry 1
cpu: MockCPU @ register1
{
    Placeholder: "one";
    EnumValue: TwoStateEnum.Two
}

// Entry 2 - merges with Entry 1
cpu: @ register2
{
    Placeholder: "two"
}

// Result:
// - Type: MockCPU (from Entry 1)
// - Registration: register2 (from Entry 2)
// - Placeholder: "two" (overridden by Entry 2)
// - EnumValue: TwoStateEnum.Two (kept from Entry 1)
```

### Builtin Variables

These variables are always available:
- **`machine`**: The Machine instance itself
- **Already-registered peripherals**: Any peripheral registered before parsing

### Local Variables

Variables declared with `local` keyword are file-scoped:
```repl
local temp: TempPeripheral @ none
cpu: CPU @ sysbus
{
    helper: temp  // OK: temp is in same file
}

// Another file using this one cannot access 'temp'
```

**Sources**: [src/Renode/PlatformDescription/CreationDriver.cs:109-174](), [src/Renode/PlatformDescription/Syntax/Entry.cs:46-118]()

## Keywords and Reserved Words

REPL reserves the following keywords:

| Keyword | Purpose | Context |
|---------|---------|---------|
| `using` | Import statement | File-level |
| `prefixed` | Prefix modifier for using | After using path |
| `new` | Inline object creation | Value context |
| `as` | Alias declaration | After registration |
| `local` | Local variable scope | Before variable name |
| `preinit` | Preinit section | Attribute |
| `init` | Init section | Attribute |
| `reset` | Reset section | Attribute |
| `add` | Append modifier | After section keyword |
| `true` | Boolean true | Value context |
| `false` | Boolean false | Value context |
| `none` | Null/unset value | Value/registration/IRQ context |
| `empty` | Default value | Value context |

Keywords cannot be used as identifiers (variable names, property names, etc.).

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:23](), [src/Renode/PlatformDescription/Syntax/Grammar.cs:108-130]()

## Comments and Whitespace

**Comments**: REPL uses C++-style line comments:
```repl
// This is a comment
cpu: CPU @ sysbus  // End-of-line comment

/* Multi-line comments are NOT supported */
```

**Whitespace**: Insignificant except within strings. Indentation is flexible but conventionally attributes are indented.

**Separators**: Entries and attributes within braces must be separated by semicolons (`;`):
```repl
cpu: CPU @ sysbus;  // Semicolon required between entries
uart: UART @ sysbus

peripheral: Device @ sysbus
{
    property1: value1;  // Semicolon required between attributes
    property2: value2
}
```

**Multi-line Strings**: Preserve newlines and internal whitespace:
```repl
cpu: CPU @ sysbus
{
    Placeholder: '''This is
    a multi-line
    string'''
}
// Result: "This is\n    a multi-line\n    string"
```

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:149-153](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:361-376]()

## Inline Object Values

REPL supports creating objects inline using the `new` keyword:

```repl
register: Register @ sysbus new BusRangeRegistration
{
    range: <0x100, +0x100>
}
```

```mermaid
graph LR
    ObjVal["ObjectValue"]
    New["'new' keyword"]
    Type["Type Name"]
    Attrs["Attributes<br/>(optional)"]
    
    ObjVal --> New
    New --> Type
    Type --> Attrs
    
    Attrs --> Props["Properties<br/>name: value"]
    Attrs --> Sections["Init/Reset Sections<br/>(supported)"]
```

**Inline Object Syntax**:
```repl
new FullyQualified.TypeName
{
    property1: value1;
    property2: value2
}
```

**Inline Objects Can**:
- Be used as constructor parameters
- Be used as registration points
- Be used as property values
- Have their own attributes (properties, init sections)
- Be nested within other inline objects

**Example with Nested Objects**:
```repl
peripheral: Device @ sysbus new CustomRegistration
{
    config: new Configuration
    {
        mode: .Advanced;
        parameters: [1, 2, 3]
    };
    
    init: {
        EnableFeature "xyz"
    }
}
```

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:187-191](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:34-36]()

## Collections (Lists and Arrays)

REPL supports list and array literals:

```repl
peripheral: Device @ sysbus
{
    intList: [1, 2, 3, 4];
    stringList: ["alpha", "beta", "gamma"];
    rangeList: [<0, 10>, <20, 30>];
    emptyList: []
}
```

**List Syntax**:
- Elements enclosed in square brackets: `[elem1, elem2, ...]`
- Elements separated by commas
- Optional trailing comma allowed: `[1, 2, 3,]`
- Empty list: `[]`

**Type Constraints**:
- All elements must be the same type or compatible types
- Lists are type-checked against the property/parameter type

**List of References**:
```repl
cpu1: CPU @ sysbus
cpu2: CPU @ sysbus

peripheral: MultiCPUDevice @ sysbus
{
    cpuList: [cpu1, cpu2]
}
```

**Replacing vs. Merging**: Lists are replaced entirely on update, not merged:
```repl
device: Device @ sysbus
{
    list: [1, 2, 3]
}

device:
{
    list: [4, 5]  // Replaces entirely, not appended
}
// Result: [4, 5]
```

**Sources**: [src/Renode/PlatformDescription/Syntax/Grammar.cs:198-210](), [tests/unit-tests/RenodeTests/PlatformDescription/MergeAndCreationTests.cs:597-712]()

## Common Patterns and Examples

### Pattern: Platform with Multiple CPU Clusters

```repl
// Base CPU configuration
using "cortex_a53.repl" prefixed "apu_"
using "cortex_r5f.repl" prefixed "rpu_"

// Memory regions
ddr: Memory.MappedMemory @ sysbus <0x0, +0x80000000>
ocm: Memory.MappedMemory @ sysbus <0xFFFC0000, +0x40000>

// Shared interrupt controller
gic: IRQControllers.ARM_GenericInterruptController @ sysbus <0xF9000000, +0x10000>

// Connect CPUs to GIC
apu_cpu0: @ sysbus
{
    [0-7] -> gic@[0-7]
}

rpu_cpu0: @ sysbus
{
    [0-7] -> gic@[100-107]
}
```

### Pattern: Peripheral with Complex IRQ Routing

```repl
// UART with multiple interrupt sources
uart0: UART.PL011 @ sysbus <0x40001000, +0x1000>
{
    // TX interrupt
    [0] -> nvic@20;
    
    // RX interrupt
    [1] -> nvic@21;
    
    // Error interrupts combined
    [2-4] -> nvic@22
}
```

### Pattern: Device with Init Configuration

```repl
ethernet: Network.CadenceGEM @ sysbus <0xE000B000, +0x1000>
{
    // Constructor parameters
    maxDescriptorsCount: 16;
    
    // Properties
    MAC: "AA:BB:CC:DD:EE:FF";
    
    // IRQ routing
    IRQ -> gic@54;
    
    // Post-registration configuration
    init: {
        EnablePromiscuousMode true;
        RecordToFile @eth.pcap
    };
    
    // Reset behavior
    reset: {
        MAC "AA:BB:CC:DD:EE:FF"
    }
}
```

### Pattern: Platform with Conditional Sections via Preinit

```repl
custom: CustomPeripheral @ sysbus <0x50000000, +0x1000>
{
    preinit: {
        $config_mode = "advanced"
        $bin_path = @custom_peripheral.so
        i $bin_path
    };
    
    mode: .Advanced;
    
    init: {
        Configure $config_mode
    }
}
```

**Sources**: Platform definitions in [platforms/]() directories provide extensive real-world examples.

## Error Handling and Validation

The REPL parser and CreationDriver perform extensive validation and produce detailed error messages:

### Common Parsing Errors

| Error | Cause | Example |
|-------|-------|---------|
| `SyntaxError` | Invalid syntax | Missing colon, unmatched brace |
| `VariableNeverDeclared` | Variable used without type | `cpu:` without prior `cpu: Type` |
| `VariableAlreadyDeclared` | Variable declared twice | Same variable with two types |
| `TypeNotResolved` | Unknown type name | Misspelled class name |
| `TypeMismatch` | Incompatible value type | String where number expected |
| `PropertyDoesNotExist` | Unknown property name | Typo in property name |
| `WrongIrqArity` | IRQ count mismatch | `[0-5] -> dest@[0-3]` |
| `CreationOrderCycle` | Circular dependency | A depends on B depends on A |
| `AmbiguousCtor` | Multiple matching constructors | Multiple constructors fit parameters |

### Error Message Format

```
Parsing error at <file>:line:column:
<Error Type>
<Detailed message>
```

Example:
```
Parsing error at platform.repl:15:5:
VariableNeverDeclared
Variable 'uart' is never declared - type is unknown.
```

**Sources**: [src/Renode/PlatformDescription/ParsingError.cs:1-64](), [src/Renode/PlatformDescription/CreationDriver.cs:77-107]()

---

