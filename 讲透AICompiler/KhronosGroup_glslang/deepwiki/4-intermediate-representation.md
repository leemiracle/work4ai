<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/glslang · page 4 Intermediate Representation · fetched 2026-11-17 -->

# Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPIRV/GLSL.ext.KHR.h](SPIRV/GLSL.ext.KHR.h)
- [SPIRV/GlslangToSpv.cpp](SPIRV/GlslangToSpv.cpp)
- [SPIRV/SpvBuilder.cpp](SPIRV/SpvBuilder.cpp)
- [SPIRV/SpvBuilder.h](SPIRV/SpvBuilder.h)
- [SPIRV/SpvPostProcess.cpp](SPIRV/SpvPostProcess.cpp)
- [SPIRV/doc.cpp](SPIRV/doc.cpp)
- [SPIRV/spirv.hpp](SPIRV/spirv.hpp)
- [SPIRV/spvIR.h](SPIRV/spvIR.h)
- [Test/baseResults/constErrors.frag.out](Test/baseResults/constErrors.frag.out)
- [Test/baseResults/constFold.frag.out](Test/baseResults/constFold.frag.out)
- [Test/baseResults/hlsl.automap.frag.out](Test/baseResults/hlsl.automap.frag.out)
- [Test/baseResults/hlsl.reflection.binding.frag.out](Test/baseResults/hlsl.reflection.binding.frag.out)
- [Test/baseResults/hlsl.reflection.vert.out](Test/baseResults/hlsl.reflection.vert.out)
- [Test/baseResults/hlsl.shift.per-set.frag.out](Test/baseResults/hlsl.shift.per-set.frag.out)
- [Test/baseResults/numeral.frag.out](Test/baseResults/numeral.frag.out)
- [Test/baseResults/reflection.options.vert.out](Test/baseResults/reflection.options.vert.out)
- [Test/baseResults/reflection.vert.out](Test/baseResults/reflection.vert.out)
- [Test/baseResults/tokenLength.vert.out](Test/baseResults/tokenLength.vert.out)
- [Test/constErrors.frag](Test/constErrors.frag)
- [Test/constFold.frag](Test/constFold.frag)
- [Test/numeral.frag](Test/numeral.frag)
- [Test/reflection.options.vert](Test/reflection.options.vert)
- [Test/reflection.vert](Test/reflection.vert)
- [Test/tokenLength.vert](Test/tokenLength.vert)
- [glslang/Include/Types.h](glslang/Include/Types.h)
- [glslang/Include/intermediate.h](glslang/Include/intermediate.h)
- [glslang/MachineIndependent/Constant.cpp](glslang/MachineIndependent/Constant.cpp)
- [glslang/MachineIndependent/Initialize.cpp](glslang/MachineIndependent/Initialize.cpp)
- [glslang/MachineIndependent/Intermediate.cpp](glslang/MachineIndependent/Intermediate.cpp)
- [glslang/MachineIndependent/ParseHelper.cpp](glslang/MachineIndependent/ParseHelper.cpp)
- [glslang/MachineIndependent/ParseHelper.h](glslang/MachineIndependent/ParseHelper.h)
- [glslang/MachineIndependent/Scan.cpp](glslang/MachineIndependent/Scan.cpp)
- [glslang/MachineIndependent/Versions.cpp](glslang/MachineIndependent/Versions.cpp)
- [glslang/MachineIndependent/Versions.h](glslang/MachineIndependent/Versions.h)
- [glslang/MachineIndependent/glslang.y](glslang/MachineIndependent/glslang.y)
- [glslang/MachineIndependent/glslang_tab.cpp](glslang/MachineIndependent/glslang_tab.cpp)
- [glslang/MachineIndependent/glslang_tab.cpp.h](glslang/MachineIndependent/glslang_tab.cpp.h)
- [glslang/MachineIndependent/intermOut.cpp](glslang/MachineIndependent/intermOut.cpp)
- [glslang/MachineIndependent/linkValidate.cpp](glslang/MachineIndependent/linkValidate.cpp)
- [glslang/MachineIndependent/localintermediate.h](glslang/MachineIndependent/localintermediate.h)
- [glslang/MachineIndependent/parseConst.cpp](glslang/MachineIndependent/parseConst.cpp)
- [glslang/MachineIndependent/reflection.cpp](glslang/MachineIndependent/reflection.cpp)
- [glslang/MachineIndependent/reflection.h](glslang/MachineIndependent/reflection.h)
- [gtests/Spv.FromFile.cpp](gtests/Spv.FromFile.cpp)

</details>



The Intermediate Representation (IR) is a core component in the glslang compiler architecture. It serves as the bridge between front-end language parsing (GLSL/HLSL) and back-end SPIR-V code generation. This document describes the structure, purpose, and capabilities of the IR system within glslang.

For information about the SPIR-V generation from the IR, see [SPIR-V Generation](#5).

## Purpose of the Intermediate Representation

The IR provides several critical functions in the shader compilation process:

1. Serves as a language-agnostic representation of shader programs after parsing
2. Provides a structure that facilitates shader optimization and transformation
3. Enables linking of multiple shader compilation units
4. Serves as the source for generating SPIR-V code

Unlike a traditional compiler's IR, glslang's IR retains its tree-based structure throughout compilation, rather than being lowered to a linear representation. This tree structure mirrors the original shader's syntax while providing a platform to perform analysis, optimizations, and transformations.

Sources: [glslang/MachineIndependent/localintermediate.h:63-367](glslang/MachineIndependent/localintermediate.h:63-367), [glslang/Include/intermediate.h:39-47](glslang/Include/intermediate.h:39-47)

## IR in the Compilation Pipeline

The IR is positioned at the center of the glslang compilation process:

```mermaid
flowchart TB
    subgraph "Front End"
        GLSL["GLSL Source Code"]
        HLSL["HLSL Source Code"]
        Parser[/"Parser & Scanner"/]
        SymTable["Symbol Table"]
    end
    
    subgraph "Intermediate Processing"
        IR[("Intermediate Representation\n(TIntermediate)")]
        Validate["Validation"]
        Optimize["Optimization"]
        Link["Linking"]
    end
    
    subgraph "Back End"
        SpvGen["SPIR-V Generator\n(TGlslangToSpvTraverser)"]
        SpvOpt["SPIR-V Optimizer"]
        SpvOut["SPIR-V Binary"]
    end
    
    GLSL --> Parser
    HLSL --> Parser
    Parser <--> SymTable
    Parser --> IR
    
    IR <--> Validate
    IR <--> Optimize
    IR <--> Link
    
    IR --> SpvGen
    SpvGen --> SpvOpt
    SpvOpt --> SpvOut
```

Sources: [SPIRV/GlslangToSpv.cpp:39-41](SPIRV/GlslangToSpv.cpp:39-41), [glslang/MachineIndependent/ParseHelper.cpp:187-203](glslang/MachineIndependent/ParseHelper.cpp:187-203), [glslang/MachineIndependent/Intermediate.cpp:56-60](glslang/MachineIndependent/Intermediate.cpp:56-60)

## IR Structure

The Intermediate Representation is structured as a hierarchical tree of nodes, with each node representing a program element.

```mermaid
classDiagram
    class TIntermNode {
        +getAsOperator()
        +getAsSymbolNode()
        +getAsConstantUnion()
        +getAsUnaryNode()
        +getAsBinaryNode()
        +getAsAggregate()
        +getAsSelectionNode()
        +getAsSwitchNode()
        +getAsBranchNode()
        +getAsLoopNode()
        +getLine()
        +traverse()
    }
    
    class TIntermOperator {
        +getOp()
        +setOp()
        +getIsMuliplieEntrypoint()
    }
    
    class TIntermSymbol {
        +getId()
        +getName()
        +getType()
        +getQualifier()
        +getConstArray()
    }
    
    class TIntermConstantUnion {
        +getConstArray()
        +getConstSubtree()
        +fold()
    }
    
    class TIntermUnary {
        +getOperand()
        +setOperand()
    }
    
    class TIntermBinary {
        +getLeft()
        +getRight()
        +setLeft()
        +setRight()
    }
    
    class TIntermAggregate {
        +getOp()
        +setOp()
        +getSequence()
        +setName()
        +getName()
    }
    
    class TIntermSelection {
        +getCondition()
        +getTrueBlock()
        +getFalseBlock()
    }
    
    class TIntermSwitch {
        +getCondition()
        +getBody()
    }
    
    class TIntermBranch {
        +getExpression()
        +getFunctionName()
    }
    
    class TIntermLoop {
        +getTest()
        +getBody()
        +getTerminal()
    }
    
    TIntermNode <|-- TIntermOperator
    TIntermNode <|-- TIntermSymbol
    TIntermNode <|-- TIntermConstantUnion
    TIntermOperator <|-- TIntermUnary
    TIntermOperator <|-- TIntermBinary
    TIntermOperator <|-- TIntermAggregate
    TIntermOperator <|-- TIntermSelection
    TIntermOperator <|-- TIntermSwitch
    TIntermOperator <|-- TIntermBranch
    TIntermOperator <|-- TIntermLoop
```

Each node represents a different element of the shader program:

| Node Type | Description | Example |
|-----------|-------------|---------|
| TIntermSymbol | Variables and identifiers | `position`, `gl_Position` |
| TIntermConstantUnion | Literal constants | `5`, `3.14`, `true` |
| TIntermUnary | Unary operations | `-x`, `!condition` |
| TIntermBinary | Binary operations | `a + b`, `x * y` |
| TIntermAggregate | Function calls, constructors, etc. | `sin(x)`, `vec4(1.0)` |
| TIntermSelection | Conditional statements | `if (condition) {...} else {...}` |
| TIntermSwitch | Switch statements | `switch (value) {...}` |
| TIntermBranch | Control flow changes | `break`, `continue`, `return` |
| TIntermLoop | Loop structures | `for (...)`, `while (...)` |

Sources: [glslang/Include/intermediate.h:62-300](glslang/Include/intermediate.h:62-300), [glslang/MachineIndependent/Intermediate.cpp:68-126](glslang/MachineIndependent/Intermediate.cpp:68-126), [glslang/MachineIndependent/intermOut.cpp:75-137](glslang/MachineIndependent/intermOut.cpp:75-137)

## The TIntermediate Class

The `TIntermediate` class is the container for the entire IR tree and provides methods to build, manipulate, and traverse the IR.

```mermaid
classDiagram
    class TIntermediate {
        -treeRoot: TIntermNode*
        -numErrors: int
        -numPushConstants: int
        -source: EShSource
        -language: EShLanguage
        -version: int
        -profile: EProfile
        -spvVersion: SpvVersion
        +addSymbol(id, name, type, ...)
        +addBinaryMath(op, left, right, loc)
        +addUnaryMath(op, node, loc)
        +addAssign(op, left, right, loc)
        +addBranch(branchType, node, loc)
        +addLoop(test, body, terminal, loc)
        +addSwitch(condition, body, loc)
        +buildFunctionCall(call, returnType, loc)
        +promoteConstantUnion(type, node)
        +setTreeRoot(node)
        +getTreeRoot()
        +removeTree()
    }
```

### Key Operations on the IR

The `TIntermediate` class provides numerous methods to build and manipulate the IR:

#### Node Creation
- `addSymbol`: Create a symbol node representing a variable
- `addBinaryMath`: Create a binary operator node (e.g., addition, multiplication)
- `addUnaryMath`: Create a unary operator node (e.g., negation, not)
- `addAssign`: Create an assignment node
- `addBranch`: Create a branch node (break, continue, return)
- `addLoop`: Create a loop node (for, while, do-while)
- `addSwitch`: Create a switch node

#### IR Manipulation
- `promote`: Determine result type of an operator
- `promoteConstantUnion`: Convert a constant to a different type
- `foldConstantUnion`: Evaluate constant expressions
- `specializationCheck`: Check for valid specialization constants
- `removeTree`: Remove the IR tree

#### IR Traversal and Analysis
- `postProcess`: Perform optimizations on the IR
- `removeUnreferencedFunctions`: Dead function elimination
- `incrLocalArraySize`: Update array sizes for geometry shader inputs

#### IR Optimization
- `optimize`: Apply optimizations to the IR
- `performLinkTimeOptimization`: Optimize across compilation units
- `propagateNoContraction`: Handle precision qualifiers

Sources: [glslang/MachineIndependent/localintermediate.h:300-1099](glslang/MachineIndependent/localintermediate.h:300-1099), [glslang/MachineIndependent/Intermediate.cpp:118-227](glslang/MachineIndependent/Intermediate.cpp:118-227)

## Building the IR

The IR is built during parsing through calls to the appropriate `TIntermediate` methods. The parser calls these methods as it recognizes grammar constructs, creating and connecting the nodes of the IR tree. For example:

1. When a variable is encountered, `addSymbol` is called to create a `TIntermSymbol` node
2. When an expression like `a + b` is encountered, `addBinaryMath` is called with the operator `EOpAdd` and the nodes for `a` and `b`
3. When a function call like `sin(x)` is encountered, `addAggregate` is called to create a `TIntermAggregate` node

```mermaid
sequenceDiagram
    participant Parser as "Parser (glslang.y)"
    participant Helper as "ParseHelper"
    participant IR as "TIntermediate"
    
    Parser->>Helper: handleBinaryMath(loc, "+", left, right)
    Helper->>IR: addBinaryMath(EOpAdd, left, right, loc)
    IR-->>Helper: Return new TIntermBinary node
    Helper-->>Parser: Return node
    
    Parser->>Helper: handleFunction(loc, "sin", args)
    Helper->>IR: addAggregate(EOpSin, args, loc)
    IR-->>Helper: Return new TIntermAggregate node
    Helper-->>Parser: Return node
    
    Parser->>Helper: handleVariable(loc, "x")
    Helper->>IR: addSymbol(x.getId(), "x", x.getType(), loc)
    IR-->>Helper: Return new TIntermSymbol node
    Helper-->>Parser: Return node
```

Sources: [glslang/MachineIndependent/ParseHelper.cpp:437-538](glslang/MachineIndependent/ParseHelper.cpp:437-538), [glslang/MachineIndependent/glslang.y:1000-2000](glslang/MachineIndependent/glslang.y:1000-2000), [glslang/MachineIndependent/Intermediate.cpp:68-126](glslang/MachineIndependent/Intermediate.cpp:68-126)

## Type System in the IR

The IR maintains a rich type system that captures all the type information from the original shader code:

```mermaid
classDiagram
    class TType {
        -basicType: TBasicType
        -qualifier: TQualifier
        -arraySizes: TArraySizes*
        -structure: TTypeList*
        +getBasicType()
        +getQualifier()
        +isArray()
        +isMatrix()
        +isVector()
        +isStruct()
        +getSampler()
        +getVectorSize()
        +getMatrixCols()
        +getMatrixRows()
        +isOpaque()
    }
    
    class TQualifier {
        -storage: TStorageQualifier
        -precision: TPrecisionQualifier
        -layoutQualifier: TLayoutQualifier
        -invariant: bool
        -centroid: bool
        -smooth: bool
        -flat: bool
        -nopersp: bool
        -patch: bool
        -sample: bool
        -readonly: bool
        -writeonly: bool
        -specConstant: bool
    }
    
    class TBasicType {
        <<enumeration>>
        EbtVoid
        EbtFloat
        EbtDouble
        EbtInt
        EbtUint
        EbtBool
        EbtSampler
        EbtStruct
        EbtBlock
        EbtReference
    }
    
    class TSampler {
        -type: TBasicType
        -dim: TSamplerDim
        -arrayed: bool
        -shadow: bool
        -ms: bool
        -image: bool
        -combined: bool
    }
    
    TType --> TQualifier
    TType --> TBasicType
    TType --> TSampler
```

Type information is tracked at each node in the IR. For example:
- A `TIntermSymbol` node for a variable has a `TType` that describes the variable's type
- A `TIntermBinary` node for an addition operation has a `TType` that describes the result type

Sources: [glslang/Include/Types.h:66-286](glslang/Include/Types.h:66-286), [glslang/Include/Types.h:500-1200](glslang/Include/Types.h:500-1200)

## IR Analysis and Optimization

The IR supports various forms of analysis and optimization:

### Constant Folding

Expressions with constant operands are evaluated at compile-time:

```
// Original code
float a = 3.0 + 4.0 * 2.0;

// After constant folding in IR
float a = 11.0;
```

The `TIntermConstantUnion::fold()` method handles constant folding for various operators.

### Dead Code Elimination

Code that has no effect on outputs is removed:

```
// Original code
if (false) {
    doSomething();  // This will never execute
}

// After dead code elimination in IR
// The entire if statement is removed
```

### Function Inlining

Small functions can be inlined at their call sites to reduce function call overhead.

### Type Checking and Conversion

The IR verifies type compatibility and inserts necessary conversions:

```
// Original code
int a = 5;
float b = a;  // Implicit conversion

// In IR
// A conversion node is inserted between variable 'a' and assignment to 'b'
```

Sources: [glslang/MachineIndependent/Constant.cpp:117-236](glslang/MachineIndependent/Constant.cpp:117-236), [glslang/MachineIndependent/Intermediate.cpp:250-350](glslang/MachineIndependent/Intermediate.cpp:250-350)

## IR Traversal

The IR can be traversed using visitor patterns through the `TIntermTraverser` class and its derivatives:

```mermaid
classDiagram
    class TIntermTraverser {
        +visitSymbol()
        +visitConstantUnion()
        +visitBinary()
        +visitUnary()
        +visitSelection()
        +visitSwitch()
        +visitLoop()
        +visitBranch()
        +visitAggregate()
    }
    
    class TGlslangToSpvTraverser {
        +visitAggregate()
        +visitBinary()
        +visitConstantUnion()
        +visitSelection() 
        +visitSwitch()
        +visitSymbol()
        +visitUnary()
        +visitLoop()
        +visitBranch()
        +dumpSpv()
    }
    
    TIntermTraverser <|-- TGlslangToSpvTraverser
```

Traversers can:
1. Perform depth-first traversal of the IR tree
2. Visit each node type with a specific handler
3. Pre-visit and post-visit nodes to handle parent-child relationships
4. Transform the tree by replacing or modifying nodes

The most important traverser is `TGlslangToSpvTraverser`, which converts the IR to SPIR-V.

Sources: [SPIRV/GlslangToSpv.cpp:120-141](SPIRV/GlslangToSpv.cpp:120-141), [glslang/Include/intermediate.h:302-325](glslang/Include/intermediate.h:302-325)

## Linking with the IR

When multiple shaders are linked together, their individual IRs are merged into a single IR:

1. Global variables with the same name are verified to have compatible types
2. Function declarations are matched with their definitions
3. Interface variables between stages are verified to be compatible
4. A call graph is built to detect recursive function calls

The IR provides methods to validate linkage:
- `validateVariables`: Check that variables with the same name have compatible types
- `validateLinkage`: Verify interface compatibility between stages
- `buildCallGraph`: Build the function call graph for recursion detection

Sources: [glslang/MachineIndependent/linkValidate.cpp:59-74](glslang/MachineIndependent/linkValidate.cpp:59-74), [glslang/MachineIndependent/linkValidate.cpp:200-300](glslang/MachineIndependent/linkValidate.cpp:200-300)

## From IR to SPIR-V

The final step in the compilation process is converting the IR to SPIR-V. This is performed by the `TGlslangToSpvTraverser` class, which traverses the IR tree and emits SPIR-V instructions:

```mermaid
flowchart LR
    IR["IR Tree"]
    Traverse["TGlslangToSpvTraverser"]
    Builder["spv::Builder"]
    SPIRV["SPIR-V Binary"]
    
    IR --> Traverse
    Traverse --> Builder
    Builder --> SPIRV
    
    subgraph "Translation Steps"
        Types["1. Translate Types"]
        Functions["2. Translate Functions"]
        Globals["3. Translate Globals"]
        Variables["4. Translate Variables"]
        Instructions["5. Translate Instructions"]
    end
    
    Traverse -.-> Types
    Types -.-> Functions
    Functions -.-> Globals
    Globals -.-> Variables
    Variables -.-> Instructions
```

For each node type in the IR, the traverser has a specific visit method:
- `visitSymbol`: Translates variables to SPIR-V IDs
- `visitConstantUnion`: Translates constants to SPIR-V constant instructions
- `visitBinary`: Translates binary operations to SPIR-V arithmetic or logical instructions
- `visitUnary`: Translates unary operations
- `visitAggregate`: Translates function calls, constructors, etc.
- `visitSelection`: Translates if-else constructs to SPIR-V branch instructions
- `visitLoop`: Translates loops to SPIR-V branch and merge instructions

Sources: [SPIRV/GlslangToSpv.cpp:125-141](SPIRV/GlslangToSpv.cpp:125-141), [SPIRV/GlslangToSpv.cpp:1000-3000](SPIRV/GlslangToSpv.cpp:1000-3000)

## Reflection Through the IR

The IR supports shader reflection, which extracts metadata about shader inputs, outputs, and uniforms:

```mermaid
flowchart TB
    IR["IR Tree"]
    Reflection["Reflection System"]
    Uniforms["Uniform Variables"]
    UBOs["Uniform Blocks"]
    Inputs["Input Variables"]
    Outputs["Output Variables"]
    
    IR --> Reflection
    Reflection --> Uniforms
    Reflection --> UBOs
    Reflection --> Inputs
    Reflection --> Outputs
```

The reflection system traverses the IR to collect information about:
- Shader uniform variables and their types, sizes, and offsets
- Uniform blocks (UBOs) and shader storage blocks (SSBOs)
- Shader input and output variables
- Resource bindings (samplers, images, etc.)

This information can be used by applications to:
- Set up descriptor sets and bindings
- Allocate uniform buffer memory
- Map application data to shader inputs and outputs

Sources: [glslang/MachineIndependent/reflection.cpp:10-17](glslang/MachineIndependent/reflection.cpp:10-17), [glslang/MachineIndependent/reflection.h:10-15](glslang/MachineIndependent/reflection.h:10-15)

## Extensions and the IR

The IR supports various extensions to GLSL and SPIR-V through specialized nodes and attributes. Extension functionality is integrated into the IR through:

1. Additional type information (e.g., 16-bit floats, 8-bit integers)
2. New operators for extension-specific functionality
3. Specialized qualifier and decoration handling

When an extension is enabled, the IR generates appropriate SPIR-V capabilities and extensions when translated to SPIR-V.

Sources: [glslang/MachineIndependent/Versions.cpp:154-159](glslang/MachineIndependent/Versions.cpp:154-159), [SPIRV/GlslangToSpv.cpp:534-552](SPIRV/GlslangToSpv.cpp:534-552)

## Conclusion

The Intermediate Representation in glslang is a comprehensive, tree-based structure that:

1. Represents the entire shader program in a language-independent form
2. Provides facilities for type checking, optimization, and transformation
3. Serves as the foundation for SPIR-V code generation
4. Supports shader linking and reflection

As the central component in the glslang compiler pipeline, the IR bridges the gap between high-level shader languages like GLSL/HLSL and the low-level SPIR-V representation required by modern graphics APIs like Vulkan.

---

