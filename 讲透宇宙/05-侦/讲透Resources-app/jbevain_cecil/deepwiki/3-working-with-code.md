<!-- source: DeepWiki mcp.deepwiki.com · repo jbevain/cecil · page 3 Working with Code · fetched 2026-11-16 -->

# Working with Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Mono.Cecil.Cil/CodeReader.cs](Mono.Cecil.Cil/CodeReader.cs)
- [Mono.Cecil.Cil/CodeWriter.cs](Mono.Cecil.Cil/CodeWriter.cs)
- [Mono.Cecil.Cil/MethodBody.cs](Mono.Cecil.Cil/MethodBody.cs)
- [Mono.Cecil.Metadata/Buffers.cs](Mono.Cecil.Metadata/Buffers.cs)
- [Mono.Cecil.PE/TextMap.cs](Mono.Cecil.PE/TextMap.cs)
- [Mono.Cecil/DefaultAssemblyResolver.cs](Mono.Cecil/DefaultAssemblyResolver.cs)
- [Test/Mono.Cecil.Tests/FieldTests.cs](Test/Mono.Cecil.Tests/FieldTests.cs)
- [Test/Mono.Cecil.Tests/ILProcessorTests.cs](Test/Mono.Cecil.Tests/ILProcessorTests.cs)
- [Test/Resources/assemblies/Issue697.dll](Test/Resources/assemblies/Issue697.dll)
- [Test/Resources/assemblies/Issue697.dll.mdb](Test/Resources/assemblies/Issue697.dll.mdb)
- [Test/Resources/il/FieldRVAAlignment.il](Test/Resources/il/FieldRVAAlignment.il)

</details>



This document covers the manipulation of Common Intermediate Language (CIL) code within .NET assemblies using Mono.Cecil. It explains how to read, analyze, and modify method bodies, IL instructions, local variables, and exception handlers. For detailed information about specific IL instruction manipulation, see [CIL Instructions](#3.1). For type name parsing and conversion, see [Type Parsing](#3.2). For working with metadata attributes, see [Custom Attributes](#3.3).

## Overview

Mono.Cecil provides comprehensive support for working with CIL code through several key components that handle the complete lifecycle from reading bytecode to manipulating instructions to writing modified code back to assemblies.

### Core Code Processing Architecture

```mermaid
flowchart TD
    MethodDefinition["MethodDefinition"] --> MethodBody["MethodBody"]
    MethodBody --> Instructions["Instructions Collection"]
    MethodBody --> Variables["Variables Collection"] 
    MethodBody --> ExceptionHandlers["ExceptionHandlers Collection"]
    
    Instructions --> Instruction1["Instruction"]
    Instructions --> Instruction2["Instruction"]
    Instructions --> InstructionN["..."]
    
    Instruction1 --> OpCode1["OpCode"]
    Instruction1 --> Operand1["Operand"]
    
    CodeReader["CodeReader"] --> MethodBody
    MethodBody --> CodeWriter["CodeWriter"]
    
    MethodBody --> ILProcessor["ILProcessor"]
    ILProcessor --> |"Append, Insert, Replace, Remove"| Instructions
    
    Variables --> VariableDefinition["VariableDefinition"]
    ExceptionHandlers --> ExceptionHandler["ExceptionHandler"]
```

Sources: [Mono.Cecil.Cil/MethodBody.cs:18-133](), [Mono.Cecil.Cil/CodeReader.cs:20-665](), [Mono.Cecil.Cil/CodeWriter.cs:23-653]()

## Method Bodies and Instructions

The `MethodBody` class represents the executable content of a method, containing the IL instructions, local variables, and exception handling information. Each method body provides access to its instruction sequence through the `Instructions` property.

```mermaid
classDiagram
    class MethodBody {
        +Instructions : Collection~Instruction~
        +Variables : Collection~VariableDefinition~
        +ExceptionHandlers : Collection~ExceptionHandler~
        +MaxStackSize : int
        +CodeSize : int
        +InitLocals : bool
        +GetILProcessor() : ILProcessor
    }
    
    class Instruction {
        +OpCode : OpCode
        +Operand : object
        +Offset : int
        +Previous : Instruction
        +Next : Instruction
    }
    
    class VariableDefinition {
        +VariableType : TypeReference
        +Index : int
    }
    
    class ExceptionHandler {
        +HandlerType : ExceptionHandlerType
        +TryStart : Instruction
        +TryEnd : Instruction
        +HandlerStart : Instruction
        +HandlerEnd : Instruction
        +CatchType : TypeReference
    }
    
    MethodBody ||--o{ Instruction
    MethodBody ||--o{ VariableDefinition
    MethodBody ||--o{ ExceptionHandler
```

Sources: [Mono.Cecil.Cil/MethodBody.cs:18-88](), [Mono.Cecil.Cil/MethodBody.cs:212-494]()

### Instruction Collections

Instructions are stored in a specialized collection that maintains bidirectional linking between consecutive instructions and automatically updates debug information when the instruction sequence is modified.

| Property | Type | Purpose |
|----------|------|---------|
| `Instructions` | `Collection<Instruction>` | Sequence of IL instructions |
| `Variables` | `Collection<VariableDefinition>` | Local variable definitions |
| `ExceptionHandlers` | `Collection<ExceptionHandler>` | Exception handling blocks |
| `MaxStackSize` | `int` | Maximum evaluation stack depth |
| `CodeSize` | `int` | Total size of IL code in bytes |
| `InitLocals` | `bool` | Whether to zero-initialize local variables |

Sources: [Mono.Cecil.Cil/MethodBody.cs:55-87]()

## Reading and Writing IL Code

The IL code processing pipeline involves reading bytecode from PE files, creating in-memory instruction representations, and writing modified code back to PE format.

### Code Reading Pipeline

```mermaid
flowchart LR
    PEFile["PE File Bytecode"] --> CodeReader["CodeReader"]
    CodeReader --> ReadOpCode["ReadOpCode()"]
    CodeReader --> ReadOperand["ReadOperand()"]
    ReadOpCode --> Instruction["Instruction Objects"]
    ReadOperand --> Instruction
    Instruction --> ResolveBranches["ResolveBranches()"]
    ResolveBranches --> MethodBody["MethodBody"]
    
    CodeReader --> ReadSection["ReadSection()"]
    ReadSection --> ExceptionHandlers["Exception Handlers"]
    ExceptionHandlers --> MethodBody
```

Sources: [Mono.Cecil.Cil/CodeReader.cs:141-164](), [Mono.Cecil.Cil/CodeReader.cs:166-221](), [Mono.Cecil.Cil/CodeReader.cs:298-369]()

### Code Writing Pipeline

```mermaid
flowchart LR
    MethodBody["MethodBody"] --> CodeWriter["CodeWriter"]
    CodeWriter --> ComputeHeader["ComputeHeader()"]
    ComputeHeader --> WriteInstructions["WriteInstructions()"]
    WriteInstructions --> WriteOpCode["WriteOpCode()"]
    WriteInstructions --> WriteOperand["WriteOperand()"]
    WriteOpCode --> PEBytecode["PE File Bytecode"]
    WriteOperand --> PEBytecode
    
    MethodBody --> WriteExceptionHandlers["WriteExceptionHandlers()"]
    WriteExceptionHandlers --> PEBytecode
```

Sources: [Mono.Cecil.Cil/CodeWriter.cs:101-138](), [Mono.Cecil.Cil/CodeWriter.cs:171-182](), [Mono.Cecil.Cil/CodeWriter.cs:509-610]()

The `CodeReader` class handles the parsing of IL bytecode from PE files, while `CodeWriter` handles the reverse process of encoding modified instructions back to bytecode format. Both classes handle opcode encoding, operand parsing, and branch target resolution.

## IL Manipulation with ILProcessor

The `ILProcessor` class provides the primary interface for modifying IL instruction sequences. It maintains instruction linking and automatically updates debug information when instructions are added, removed, or replaced.

### ILProcessor Operations

| Method | Purpose | Example Use Case |
|--------|---------|------------------|
| `Append(instruction)` | Add instruction at end | Adding return statements |
| `InsertBefore(target, instruction)` | Insert before target | Adding logging calls |
| `InsertAfter(target, instruction)` | Insert after target | Adding cleanup code |
| `Replace(target, instruction)` | Replace existing instruction | Changing method calls |
| `Remove(instruction)` | Remove instruction | Dead code elimination |
| `Create(opcode, operand)` | Create new instruction | Building new IL sequences |

Sources: [Test/Mono.Cecil.Tests/ILProcessorTests.cs:16-25](), [Test/Mono.Cecil.Tests/ILProcessorTests.cs:28-40](), [Test/Mono.Cecil.Tests/ILProcessorTests.cs:104-116]()

### Debug Information Updates

When instructions are modified, the instruction collection automatically updates various types of debug information including sequence points, local variable scopes, and async method debug information.

```mermaid
flowchart TD
    InstructionEdit["Instruction Modification"] --> UpdateDebugInfo["UpdateDebugInformation()"]
    UpdateDebugInfo --> UpdateLocalScope["UpdateLocalScope()"]
    UpdateDebugInfo --> UpdateStateMachineScope["UpdateStateMachineScope()"]  
    UpdateDebugInfo --> UpdateAsyncMethodBody["UpdateAsyncMethodBody()"]
    
    UpdateLocalScope --> SequencePoints["Sequence Points"]
    UpdateLocalScope --> VariableScopes["Variable Scopes"]
    UpdateStateMachineScope --> StateMachineDebugInfo["State Machine Debug Info"]
    UpdateAsyncMethodBody --> AsyncDebugInfo["Async Debug Info"]
```

Sources: [Mono.Cecil.Cil/MethodBody.cs:309-395](), [Mono.Cecil.Cil/MethodBody.cs:355-368](), [Mono.Cecil.Cil/MethodBody.cs:370-395]()

## Working with Local Variables

Local variables in method bodies are represented by `VariableDefinition` objects that specify the variable type and index. The variables collection maintains index consistency when variables are added or removed.

### Variable Index Management

The `VariableDefinitionCollection` automatically manages variable indices and updates debug information when the variable collection is modified:

```mermaid
flowchart TD
    AddVariable["Add Variable"] --> UpdateIndices["UpdateVariableIndices()"]
    RemoveVariable["Remove Variable"] --> UpdateIndices
    UpdateIndices --> UpdateDebugScopes["Update Debug Variable Scopes"]
    UpdateIndices --> ResolveVariableRefs["Resolve Variable References"]
    
    UpdateDebugScopes --> VariableDebugInfo["VariableDebugInformation"]
    ResolveVariableRefs --> InstructionOperands["Instruction Operands"]
```

Sources: [Mono.Cecil.Cil/MethodBody.cs:172-209](), [Mono.Cecil.Cil/MethodBody.cs:150-170]()

## Exception Handler Processing

Exception handlers define protected regions and their corresponding handler blocks. The system supports different handler types including catch blocks, finally blocks, and filter blocks.

### Exception Handler Structure

Exception handlers are read from PE metadata sections and maintain references to specific instructions that mark the boundaries of try and handler blocks:

```mermaid
graph LR
    TryStart["Try Start"] --> TryEnd["Try End"]
    HandlerStart["Handler Start"] --> HandlerEnd["Handler End"]
    
    TryStart -.-> CatchType["Catch Type"]
    TryStart -.-> FilterStart["Filter Start"]
    
    subgraph "Exception Handler"
        HandlerType["Handler Type"]
        TryStart
        TryEnd
        HandlerStart  
        HandlerEnd
        CatchType
        FilterStart
    end
```

Sources: [Mono.Cecil.Cil/CodeReader.cs:338-369](), [Mono.Cecil.Cil/CodeWriter.cs:580-610]()

The exception handler reading and writing process handles both small and fat section formats depending on the offset ranges and number of handlers in the method.

---

