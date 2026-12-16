<!-- source: DeepWiki mcp.deepwiki.com · repo EliotVU/Unreal-Library · page 4 Decompilation System · fetched 2026-11-16 -->

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Branch/DefaultEngineBranch.cs](src/Branch/DefaultEngineBranch.cs)
- [src/ByteCodeDecompiler.cs](src/ByteCodeDecompiler.cs)
- [src/Core/Classes/Props/UPropertyDecompiler.cs](src/Core/Classes/Props/UPropertyDecompiler.cs)
- [src/Core/Classes/UClassDecompiler.cs](src/Core/Classes/UClassDecompiler.cs)
- [src/Core/Classes/UFunctionDecompiler.cs](src/Core/Classes/UFunctionDecompiler.cs)
- [src/Core/Tokens/CastTokens.cs](src/Core/Tokens/CastTokens.cs)
- [src/Core/Tokens/ContextTokens.cs](src/Core/Tokens/ContextTokens.cs)
- [src/Core/Tokens/FieldTokens.cs](src/Core/Tokens/FieldTokens.cs)
- [src/Core/Tokens/FunctionTokens.cs](src/Core/Tokens/FunctionTokens.cs)
- [src/Core/Tokens/JumpTokens.cs](src/Core/Tokens/JumpTokens.cs)
- [src/Core/Tokens/OtherTokens.cs](src/Core/Tokens/OtherTokens.cs)
- [src/Core/Tokens/Token.cs](src/Core/Tokens/Token.cs)
- [src/UnrealFlags.cs](src/UnrealFlags.cs)
- [src/UnrealTokens.cs](src/UnrealTokens.cs)

</details>



## Purpose and Scope

The Decompilation System transforms deserialized binary bytecode and object metadata into human-readable UnrealScript source code. This includes reconstructing class declarations, function signatures, property declarations, control flow statements, and expressions from their compiled binary representations.

For information about the binary deserialization process that precedes decompilation, see [Deserialization System](#3). For details on the build-specific customizations that affect decompilation output, see [Game-Specific Support](#5).

---

## Architecture Overview

The decompilation system operates on two parallel tracks: **bytecode decompilation** and **object structure decompilation**.

### Component Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        Deserialized["DeserializedTokens<br/>(List&lt;Token&gt;)"]
        Objects["Loaded UObjects<br/>(UClass, UFunction, UProperty, etc.)"]
    end
    
    subgraph "Bytecode Track"
        ByteCodeMgr["UByteCodeDecompiler<br/>src/ByteCodeDecompiler.cs"]
        TokenFactory["TokenFactory<br/>Opcode → Token mapping"]
        NestMgr["NestManager<br/>Control flow reconstruction"]
        
        ByteCodeMgr --> TokenFactory
        ByteCodeMgr --> NestMgr
    end
    
    subgraph "Object Track"
        ClassDecomp["UClass.Decompile()<br/>src/Core/Classes/UClassDecompiler.cs"]
        FunctionDecomp["UFunction.Decompile()<br/>src/Core/Classes/UFunctionDecompiler.cs"]
        PropertyDecomp["UProperty.Decompile()<br/>src/Core/Classes/Props/UPropertyDecompiler.cs"]
        
        ClassDecomp --> FunctionDecomp
        ClassDecomp --> PropertyDecomp
    end
    
    subgraph "Output Layer"
        UnrealScript["UnrealScript Source<br/>.uc files"]
    end
    
    Deserialized --> ByteCodeMgr
    Objects --> ClassDecomp
    
    ByteCodeMgr --> UnrealScript
    ClassDecomp --> UnrealScript
    FunctionDecomp --> ByteCodeMgr
```

**Key Components:**

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| `UByteCodeDecompiler` | [src/ByteCodeDecompiler.cs:19-1000]() | Core bytecode token processor and decompilation orchestrator |
| `TokenFactory` | [src/Branch/EngineBranch.cs]() | Maps opcodes to token types based on build configuration |
| `NestManager` | [src/ByteCodeDecompiler.cs:243-351]() | Reconstructs control flow structures (if/else, loops, switch) |
| `UClass.Decompile()` | [src/Core/Classes/UClassDecompiler.cs:66-79]() | Generates class declarations and structure |
| `UFunction.Decompile()` | [src/Core/Classes/UFunctionDecompiler.cs:22-30]() | Generates function signatures and code |
| `UProperty.Decompile()` | [src/Core/Classes/Props/UPropertyDecompiler.cs:19-26]() | Generates property declarations with flags |

Sources: [src/ByteCodeDecompiler.cs:1-1000](), [src/Core/Classes/UClassDecompiler.cs:1-621](), [src/Core/Classes/UFunctionDecompiler.cs:1-366](), [src/Core/Classes/Props/UPropertyDecompiler.cs:1-574]()

---

## Token System

Tokens represent individual bytecode operations and expressions. Each token type implements deserialization and decompilation logic specific to its operation.

### Token Type Hierarchy

```mermaid
graph TB
    Token["Token (abstract)<br/>src/Core/Tokens/Token.cs:13"]
    
    Token --> FieldToken["FieldToken<br/>Variable references"]
    Token --> FunctionToken["FunctionToken<br/>Function calls"]
    Token --> JumpToken["JumpToken<br/>Control flow"]
    Token --> CastToken["CastToken<br/>Type conversions"]
    Token --> ContextToken["ContextToken<br/>Member access"]
    Token --> OtherToken["Other Tokens<br/>Literals, operators, etc."]
    
    FieldToken --> InstanceVarTok["InstanceVariableToken"]
    FieldToken --> LocalVarTok["LocalVariableToken"]
    FieldToken --> DefaultVarTok["DefaultVariableToken"]
    
    FunctionToken --> FinalFuncTok["FinalFunctionToken"]
    FunctionToken --> VirtualFuncTok["VirtualFunctionToken"]
    FunctionToken --> NativeFuncTok["NativeFunctionToken"]
    
    JumpToken --> JumpIfNotTok["JumpIfNotToken"]
    JumpToken --> ReturnTok["ReturnToken"]
    
    CastToken --> PrimitiveCastTok["PrimitiveCastToken"]
    CastToken --> DynamicCastTok["DynamicCastToken"]
    
    ContextToken --> ClassContextTok["ClassContextToken"]
    ContextToken --> StructMemberTok["StructMemberToken"]
```

### Token Base Class

The `Token` base class provides core functionality for all token types:

| Member | Type | Purpose |
|--------|------|---------|
| `OpCode` | `byte` | Raw serialized byte-code value |
| `Position` | `int` | Position in memory relative to `ScriptOffset` |
| `Size` | `short` | Size in memory, inclusive of child tokens |
| `Deserialize()` | `virtual` | Reads token-specific data from stream |
| `Decompile()` | `virtual` | Generates UnrealScript source text |
| `DeserializeNext()` | `protected` | Deserializes the next token in sequence |
| `DecompileNext()` | `protected` | Decompiles the next token in sequence |

Sources: [src/Core/Tokens/Token.cs:13-180]()

### Token Categories

**Field Tokens** ([src/Core/Tokens/FieldTokens.cs:10-149]())
- `InstanceVariableToken` - References to class properties (`this.Field`)
- `LocalVariableToken` - References to function-local variables
- `DefaultVariableToken` - References to default property values (`default.Field`)
- `StateVariableToken` - References to state-local variables

**Function Tokens** ([src/Core/Tokens/FunctionTokens.cs:20-349]())
- `FinalFunctionToken` - Calls to final/non-virtual functions
- `VirtualFunctionToken` - Calls to virtual functions
- `GlobalFunctionToken` - Calls to global functions (`global.Func()`)
- `NativeFunctionToken` - Calls to native/intrinsic functions

**Jump Tokens** ([src/Core/Tokens/JumpTokens.cs:13-697]())
- `JumpToken` - Unconditional jumps (`goto`, `break`, implicit control flow)
- `JumpIfNotToken` - Conditional jumps (`if`, `while`, `do-until`)
- `ReturnToken` - Function returns with optional expression
- `SwitchToken` - Switch statement with case expressions

**Cast Tokens** ([src/Core/Tokens/CastTokens.cs:15-334]())
- `PrimitiveCastToken` - Primitive type conversions (`int()`, `float()`, etc.)
- `DynamicCastToken` - Dynamic class casts (`Class(expr)`)
- `MetaCastToken` - Meta-class casts (`<Class>(expr)`)
- `InterfaceCastToken` - Interface type casts

**Context Tokens** ([src/Core/Tokens/ContextTokens.cs:13-172]())
- `ContextToken` - Member access (`obj.field`)
- `ClassContextToken` - Static member access (`Class'Pkg.Class'.static.Func()`)
- `InterfaceContextToken` - Interface member access
- `StructMemberToken` - Struct member access with copy/modification flags

Sources: [src/Core/Tokens/FieldTokens.cs:1-151](), [src/Core/Tokens/FunctionTokens.cs:1-353](), [src/Core/Tokens/JumpTokens.cs:1-697](), [src/Core/Tokens/CastTokens.cs:1-334](), [src/Core/Tokens/ContextTokens.cs:1-174]()

---

## Bytecode Decompilation Process

The `UByteCodeDecompiler` orchestrates the token-by-token decompilation of bytecode into executable UnrealScript statements.

### Decompilation Flow

```mermaid
graph TB
    Start["UFunction/UStruct.Decompile()"]
    Init["InitDecompile()<br/>ByteCodeDecompiler.cs:377-415"]
    
    Start --> Init
    
    Init --> ResetState["Reset decompiler state<br/>- Clear nest chain<br/>- Reset token index<br/>- Clear temp labels"]
    
    ResetState --> LoopStart{"CurrentTokenIndex + 1<br/>< DeserializedTokens.Count?"}
    
    LoopStart -->|Yes| NextToken["NextToken<br/>Get next token"]
    
    NextToken --> CheckDebug{"Token is<br/>DebugInfoToken?"}
    
    CheckDebug -->|Yes| DecompileNests1["DecompileNests()<br/>Output nesting structures"]
    CheckDebug -->|No| DecompileToken["token.Decompile()<br/>Generate statement"]
    
    DecompileNests1 --> LoopStart
    
    DecompileToken --> CheckSemi{"CanAddSemicolon?"}
    
    CheckSemi -->|Yes| AddSemi["Append ';'"]
    CheckSemi -->|No| DecompileNests2
    
    AddSemi --> DecompileNests2["DecompileNests()<br/>Check for closing braces"]
    
    DecompileNests2 --> CheckLabel["DecompileLabelForToken()<br/>Check for goto labels"]
    
    CheckLabel --> LoopStart
    
    LoopStart -->|No| FinalNests["DecompileNests(true)<br/>Close remaining nests"]
    
    FinalNests --> Output["Return decompiled<br/>UnrealScript code"]
```

### Initialization Phase

The `InitDecompile()` method prepares the decompiler state before processing tokens:

```
State Variables Reset:
- _NestChain (List<Nest>) - Active nesting stack
- CurrentTokenIndex = -1 - Current position in token stream
- _CanAddSemicolon = false - Whether to append semicolon
- _MustCommentStatement = false - Whether to comment out statement
- _IsWithinClassContext = false - Static member access tracking
- _TempLabels - Label references for goto statements
```

Sources: [src/ByteCodeDecompiler.cs:377-415]()

### Token Processing Loop

The main decompilation loop iterates through all deserialized tokens:

**Key Operations:**
1. **Label Processing** - Check if current position has a goto label
2. **Token Decompilation** - Call `token.Decompile()` to generate source text
3. **Nest Processing** - Insert opening/closing braces for control structures
4. **Error Handling** - Catch exceptions and output error comments

**State Tracking:**
- `_CanAddSemicolon` - Set by expression tokens to indicate statement termination
- `_MustCommentStatement` - Set to comment out invalid/redundant statements
- `PreComment` / `PostComment` - Additional metadata annotations

Sources: [src/ByteCodeDecompiler.cs:459-753]()

### Token Decompilation Patterns

**Expression Tokens** return their decompiled representation as strings:
```
FloatConst: "1.5"
StringConst: "\"Hello World\""
LocalVariable: "myVariable"
```

**Statement Tokens** coordinate with `NestManager` to create proper scoping:
```
JumpIfNotToken: "if(condition)" + creates NestBegin/NestEnd
SwitchToken: "switch(expression)" + creates Switch nest
ReturnToken: "return value;" + marks semicolon
```

**Operator Tokens** handle precedence and formatting:
```
NativeFunctionToken ("+"):
  - DecompileOperator() → "a + b"
NativeFunctionToken ("!"):
  - DecompilePreOperator() → "!condition"
```

Sources: [src/Core/Tokens/FunctionTokens.cs:42-162](), [src/Core/Tokens/JumpTokens.cs:154-458]()

---

## Control Flow Reconstruction

The `NestManager` reconstructs high-level control flow structures from low-level jump instructions.

### NestManager Architecture

```mermaid
graph TB
    subgraph "Nest Types"
        Scope["Scope<br/>Generic code block"]
        If["If<br/>Conditional block"]
        Else["Else<br/>Alternative block"]
        ForEach["ForEach<br/>Iterator loop"]
        Switch["Switch<br/>Multi-branch"]
        Case["Case<br/>Switch case"]
        Default["Default<br/>Switch default"]
        Loop["Loop<br/>Do-until/while"]
    end
    
    subgraph "Nest Lifecycle"
        Create["Token creates nest<br/>AddNest/AddNestBegin/AddNestEnd"]
        Store["Store in Nests list<br/>Sorted by Position"]
        Decompile["DecompileNests()<br/>Output at correct positions"]
        Track["Track in _NestChain<br/>Active scope stack"]
    end
    
    Create --> Store
    Store --> Decompile
    Decompile --> Track
    
    subgraph "Nest Structure"
        NestBegin["NestBegin<br/>Opening brace '{'"]
        NestEnd["NestEnd<br/>Closing brace '}'"]
        HasElseNest["HasElseNest<br/>Link to else branch"]
        
        NestBegin -.linked.- NestEnd
        NestEnd -.optional.- HasElseNest
    end
```

### Nest Types and Usage

| Nest Type | Created By | Purpose | Example Output |
|-----------|------------|---------|----------------|
| `Scope` | `FilterEditorOnlyToken` | Generic code block | `filtereditoronly { ... }` |
| `If` | `JumpIfNotToken` | Conditional execution | `if(condition) { ... }` |
| `Else` | `JumpToken` (linked) | Alternative execution | `else { ... }` |
| `ForEach` | `IteratorToken` | Iterator loop | `foreach Array(item) { ... }` |
| `Switch` | `SwitchToken` | Multi-way branch | `switch(expr) { ... }` |
| `Case` | `CaseToken` | Switch case | `case value: ...` |
| `Default` | `CaseToken` (IsDefault) | Switch default | `default: ...` |
| `Loop` | `JumpIfNotToken` (IsLoop) | Do-until loop | Implicit loop structure |

Sources: [src/ByteCodeDecompiler.cs:243-351]()

### Control Flow Detection

The decompiler detects control structures by analyzing jump patterns:

**If-Else Detection** ([src/Core/Tokens/JumpTokens.cs:416-448]())
```
Pattern:
  JumpIfNot → CodeOffsetA (condition fails, skip then-block)
  [then-block]
  Jump → CodeOffsetB (skip else-block)
  [else-block at CodeOffsetA]
  
Detection Logic:
  1. JumpIfNotToken creates If nest ending at CodeOffsetA
  2. Find Jump token at CodeOffsetA-1
  3. If Jump.CodeOffset != CodeOffsetA, likely if-else
  4. Link Jump to If's NestEnd via HasElseNest
```

**Loop Detection** ([src/Core/Tokens/JumpTokens.cs:371-380]())
```
Pattern:
  [loop body]
  JumpIfNot → StartPosition (backward jump)
  
Detection Logic:
  1. JumpIfNotToken with CodeOffset < Position
  2. Sets IsLoop = true
  3. Creates Loop nest instead of If nest
```

**Switch-Case Detection** ([src/Core/Tokens/JumpTokens.cs:472-697]())
```
Pattern:
  Switch(expr)
    Case value → JumpIfNot (skip to next case if not match)
    [case body]
    Jump → SwitchEnd (break)
    Case nextValue → ...
    Default → ...
  SwitchEnd
  
Detection Logic:
  1. SwitchToken creates Switch nest
  2. Each CaseToken creates Case nest
  3. Jump tokens check JumpsOutOfSwitch()
  4. Final Case/Default auto-closes Switch
```

Sources: [src/Core/Tokens/JumpTokens.cs:154-697]()

### Nest Stack Management

The `_NestChain` tracks the currently active nesting scopes:

**Operations:**
- `AddNestBegin()` - Push nest onto chain when opening brace is output
- `RemoveNestEnd()` - Pop nest from chain when closing brace is output
- `IsWithinNest()` - Check if currently inside a specific nest type
- `IsInNest()` - Check if top of stack is a specific nest type

**Auto-closing Logic:**
```
When a NestEnd is processed:
  1. Check if top of stack is Default nest
  2. If closing a non-Default nest, auto-close Default first
  3. Output implicit "break;" statement
  4. Check if Switch should also close
```

Sources: [src/ByteCodeDecompiler.cs:755-900]()

---

## Object Structure Decompilation

Object decompilation transforms deserialized UObjects into their UnrealScript declarations.

### Class Decompilation Pipeline

```mermaid
graph TB
    UClassDecompile["UClass.Decompile()<br/>UClassDecompiler.cs:66"]
    
    UClassDecompile --> FormatHeader["FormatHeader()<br/>Class declaration"]
    FormatHeader --> FormatCPPText["FormatCPPText()<br/>Native C++ block"]
    FormatCPPText --> FormatConstants["FormatConstants()<br/>Const declarations"]
    FormatConstants --> FormatEnums["FormatEnums()<br/>Enum definitions"]
    FormatEnums --> FormatStructs["FormatStructs()<br/>Struct definitions"]
    FormatStructs --> FormatProperties["FormatProperties()<br/>Variable declarations"]
    FormatProperties --> FormatReplication["FormatReplication()<br/>Replication block"]
    FormatReplication --> FormatFunctions["FormatFunctions()<br/>Function definitions"]
    FormatFunctions --> FormatStates["FormatStates()<br/>State definitions"]
    FormatStates --> FormatDefaultProperties["FormatDefaultProperties()<br/>DefaultProperties block"]
    
    FormatDefaultProperties --> Output["Complete .uc file"]
```

### Class Header Formatting

The `FormatHeader()` method generates the class declaration line:

**Output Format:**
```
[metadata]
class|interface Name extends SuperName [within WithinName] [implements Interfaces]
    [modifiers];
```

**Key Components:**
- **Metadata** - Tooltip, category tags from `DecompileMeta()`
- **Keyword** - "class" or "interface" based on `IsClassInterface()`
- **Inheritance** - "extends SuperName" if Super is not null
- **Within** - "within WithinName" if Within is specified
- **Implements** - Comma-separated interface list (Vengeance branch)
- **Modifiers** - Abstract, transient, native, config, etc. from `FormatFlags()`

Sources: [src/Core/Classes/UClassDecompiler.cs:100-130]()

### Class Flags Formatting

The `FormatFlags()` method outputs class modifiers:

| Flag | Condition | Output |
|------|-----------|--------|
| Abstract | `ClassFlags & Abstract` | `abstract` |
| Transient | `ClassFlags & Transient` | `transient` |
| Native | `ObjectFlags & Native` | `native` or `native(ClassName)` |
| Config | `ClassFlags & Config` | `config` or `config(ConfigName)` |
| EditInlineNew | `ClassFlags & EditInlineNew` | `editinlinenew` |
| Placeable | `ClassFlags & Placeable` (if Actor) | `placeable` or `notplaceable` |
| HideDropDown | `ClassFlags & HideDropDown` | `hidedropdown` |

Sources: [src/Core/Classes/UClassDecompiler.cs:180-456]()

### Replication Block Formatting

The `FormatReplication()` method reconstructs network replication rules:

**Process:**
1. Collect replicated properties (`PropertyFlags.Net` && `RepOffset != ushort.MaxValue`)
2. Collect replicated functions (`FunctionFlags.Net` && `RepOffset != ushort.MaxValue`, pre-UE3)
3. Group by `RepKey` (RepOffset + RepReliable)
4. For each group:
   - Jump to RepOffset in bytecode
   - Decompile condition expression
   - Output: `[reliable|unreliable] if(condition) property1, property2;`

**Output Format:**
```
replication
{
    // Pos:0x123
    reliable if(Role == ROLE_Authority)
        Health, Armor;
    
    if(bNetOwner)
        OwnerProperty;
}
```

Sources: [src/Core/Classes/UClassDecompiler.cs:461-592]()

---

## Function Decompilation

Function decompilation generates complete function definitions including signatures, local variables, and executable code.

### Function Structure

```mermaid
graph TB
    UFunctionDecompile["UFunction.Decompile()<br/>UFunctionDecompiler.cs:22"]
    
    UFunctionDecompile --> FormatHeader["FormatHeader()<br/>Function signature"]
    UFunctionDecompile --> FormatCode["FormatCode()<br/>Body or declaration"]
    
    FormatHeader --> FormatFlags["FormatFlags()<br/>Modifiers"]
    FormatHeader --> ReturnType["ReturnProperty.GetFriendlyType()"]
    FormatHeader --> FormatParms["FormatParms()<br/>Parameter list"]
    
    FormatCode --> FormatLocals["FormatLocals()<br/>Local variable declarations"]
    FormatCode --> DecompileScript["DecompileScript()<br/>Bytecode → statements"]
    
    DecompileScript --> ByteCodeMgr["ByteCodeManager.Decompile()"]
    
    FormatLocals --> Output["Function definition"]
    ByteCodeMgr --> Output
```

### Function Flags Formatting

The `FormatFlags()` method outputs function modifiers in a specific order:

**Modifier Order:**
1. Access: `private`, `protected`, `public`
2. Network: `reliable`/`unreliable` + `client`/`server`
3. Native: `native` or `native(NativeToken)`
4. Execution: `static`, `final`, `simulated`, `exec`
5. Type: `event`, `delegate`, `operator(Precedence)`, `preoperator`, `postoperator`
6. Default: `function` (if not event/delegate/operator)
7. Modifiers: `const`, `iterator`, `latent`, `singular`, `invariant`

Sources: [src/Core/Classes/UFunctionDecompiler.cs:32-254]()

### Parameter Formatting

The `FormatParms()` method generates the parameter list:

**Process:**
1. Enumerate all `UProperty` fields with `PropertyFlag.Parm` (excluding `ReturnParm`)
2. For each parameter:
   - Call `property.Decompile()` to get type and modifiers
   - If `OptionalParm` and bytecode available:
     - Deserialize `DefaultParameterToken`
     - Append: `= defaultExpression`
   - Separate multiple parameters with `, `

**Output Examples:**
```
() - No parameters
(int x, float y) - Required parameters
(optional int count = 10) - Optional with default
(out string result, optional bool flag) - Mixed modifiers
```

Sources: [src/Core/Classes/UFunctionDecompiler.cs:281-326]()

### Code Body Formatting

The `FormatCode()` method generates the function body:

**Process:**
1. Increase indentation (`UDecompilingState.AddTabs(1)`)
2. Format local variables: `FormatLocals()`
3. Decompile bytecode: `DecompileScript()` via `ByteCodeManager.Decompile()`
4. Restore indentation (`UDecompilingState.RemoveTabs(1)`)
5. If empty locals and code, return empty string (declaration only)
6. Otherwise, wrap in braces: `{ locals + code }`

**Empty Function Detection:**
- If both `FormatLocals()` and `DecompileScript()` return empty strings
- Function signature followed by `;` instead of `{ }`
- Indicates abstract, native-only, or interface function

Sources: [src/Core/Classes/UFunctionDecompiler.cs:328-362]()

---

## Property Decompilation

Property decompilation generates variable declarations with complete flag specifications.

### Property Structure

```mermaid
graph TB
    UPropertyDecompile["UProperty.Decompile()<br/>UPropertyDecompiler.cs:19"]
    
    UPropertyDecompile --> PreDecompile["PreDecompile()<br/>FormatTooltipMetaData()"]
    UPropertyDecompile --> FormatFlags["FormatFlags()<br/>Access and modifiers"]
    UPropertyDecompile --> GetFriendlyType["GetFriendlyType()<br/>Type name"]
    UPropertyDecompile --> Name["Property Name"]
    UPropertyDecompile --> FormatSize["FormatSize()<br/>Array dimensions"]
    UPropertyDecompile --> DecompileEditorData["DecompileEditorData()<br/>Editor metadata"]
    UPropertyDecompile --> DecompileMeta["DecompileMeta()<br/>Additional metadata"]
    UPropertyDecompile --> PostDecompile["PostDecompile()<br/>Post-semicolon content"]
    
    FormatFlags --> FormatAccess["FormatAccess()<br/>private/protected"]
    FormatFlags --> ParameterFlags["Parameter flags<br/>const, out, optional, coerce, skip"]
    FormatFlags --> PropertyFlags["Property flags<br/>native, const, config, etc."]
    
    PreDecompile --> Output["Property declaration"]
    FormatFlags --> Output
    GetFriendlyType --> Output
    Name --> Output
    FormatSize --> Output
    DecompileEditorData --> Output
    DecompileMeta --> Output
    PostDecompile --> Output
```

### Property Flags Formatting

The `FormatFlags()` method handles two distinct contexts:

**Function Parameter Context** (`Outer is UFunction && PropertyFlag.Parm`)
```
Flags processed:
- const (UE3+)
- coerce
- optional
- out
- skip
- (ReturnParm is implicit, not output)
```

**Class Variable Context** (not a parameter)
```
Flags processed (in order):
- Access: private, protected, privatewrite, protectedwrite
- Replication: repnotify, repnotify(FunctionName)
- Storage: noclear, noimport, databinding
- Editor: edithide, edittextbox, editconst, editfixedsize, editconstarray
- Behavior: interp, nontransactional, duplicatetransient, editoronly
- Network: crosslevelpassive, crosslevelactive, archetype, notforconsole, repretry
- Serialization: serializetext, native, const, noexport/export, editinline variants
- Config: globalconfig, config, config(ConfigName), localized
- Persistence: transient, travel, input, deprecated
```

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:80-570]()

### Array Size Formatting

The `FormatSize()` method handles static array declarations:

**Logic:**
```
if (!_IsArray) return empty string
if (ArrayEnum != null) return "[EnumName]"
else return "[ArrayDim]"
```

**Examples:**
```
var int SingleValue;           // No array
var int Values[10];            // Static array with literal size
var int Flags[EMyEnum];        // Static array with enum size
```

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:49-60]()

### Property Type Formatting

Property types are formatted by their specific subclasses:

| Property Type | GetFriendlyType() Output | Example |
|---------------|--------------------------|---------|
| `UIntProperty` | `"int"` | `var int Count;` |
| `UFloatProperty` | `"float"` | `var float Distance;` |
| `UBoolProperty` | `"bool"` | `var bool bEnabled;` |
| `UStrProperty` | `"string"` | `var string Name;` |
| `UNameProperty` | `"name"` | `var name Tag;` |
| `UObjectProperty` | `Class.Name` | `var Actor Target;` |
| `UStructProperty` | `Struct.Name` | `var Vector Location;` |
| `UArrayProperty` | `"array<InnerType>"` | `var array<int> Items;` |
| `UDelegateProperty` | `"delegate<Signature>"` | `var delegate<OnEvent> Handler;` |

Sources: Property-specific implementations in [src/Core/Classes/Props/]()

---

## Output Formatting

The decompilation system maintains consistent formatting through global state management and configuration.

### Indentation Management

The `UDecompilingState` static class manages indentation levels:

**API:**
- `UDecompilingState.Tabs` - Current indentation string
- `UDecompilingState.AddTab()` - Increase indentation by one level
- `UDecompilingState.RemoveTab()` - Decrease indentation by one level
- `UDecompilingState.AddTabs(count)` - Increase by multiple levels
- `UDecompilingState.RemoveTabs(count)` - Decrease by multiple levels

**Configuration:**
- Indentation character/string defined in `UnrealConfig.Indention`
- Default: tab character (`"\t"`)

### Brace Formatting

The `UnrealConfig` class provides brace formatting methods:

**API:**
- `UnrealConfig.PrintBeginBracket()` - Returns opening brace with newline
- `UnrealConfig.PrintEndBracket()` - Returns closing brace with newline

**Default Format:**
```
\r\n{UDecompilingState.Tabs}{
\r\n{UDecompilingState.Tabs}}
```

### Comment Annotations

The decompiler can inject comments for additional context:

**PreComment** - Output before the statement:
```
Decompiler.PreComment = "// End:0x123";
```

**PostComment** - Output after the statement:
```
Decompiler.PostComment = " // Explicit Continue";
```

**Statement Commenting** - Comment out entire statements:
```
Decompiler._MustCommentStatement = true;
// Output: //return;
```

### Label Formatting

Goto labels are formatted using `UDecompilingState.OffsetLabelName()`:

**Format:**
```
State Labels: StateName:
Jump Labels:  J0x{Offset:X}:
```

**Example:**
```
Begin:
    // State code
    goto J0x123;
    
J0x123:
    // Jump destination
```

Sources: [src/ByteCodeDecompiler.cs:805-822]()

---

## Error Handling

The decompilation system includes comprehensive error handling to gracefully degrade when encountering malformed or unsupported bytecode.

### Error Recovery Strategies

**Token Decompilation Errors** ([src/ByteCodeDecompiler.cs:568-587]()):
```
Try:
  tokenOutput = token.Decompile()
Catch:
  Output multi-line comment:
    /* Statement decompilation error: {exception.Message}
         {FormatAndDecompileTokens()} // Nested token details
    */
  Continue with: /*@Error*/
```

**Nest Formatting Errors** ([src/ByteCodeDecompiler.cs:709-718]()):
```
Try:
  DecompileNests()
Catch:
  Output: // Failed to format nests!:{exception}
  Include: // {Nests.Count} & {LastNest}
```

**Complete Decompilation Failure** ([src/ByteCodeDecompiler.cs:736-746]()):
```
Catch:
  Output:
    // Cannot recover from this decompilation error.
    // Error: {exception.Message}
    // Token Index: {CurrentTokenIndex} / {DeserializedTokens.Count}
```

### Diagnostic Output

When `DEBUG_TOKENPOSITIONS` is defined, the decompiler outputs detailed token information:

```
[TokenType1 (0xOp1), TokenType2 (0xOp2)]
(+0x123  0x456)
statement;
```

This includes:
- Token type names and opcodes
- Position and size information
- Original statement output

Sources: [src/ByteCodeDecompiler.cs:643-682]()

---

