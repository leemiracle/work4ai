<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · extra page SDSL Parsing and AST · fetched 2026-11-12 -->

# SDSL Parsing and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/shaders/Stride.Shaders.Compilers/FileShaderCache.cs
- sources/shaders/Stride.Shaders.Compilers/FileShaderLoader.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/SDSLC.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.IntegerMatrices.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.SampleOffsets.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.ShaderInfo.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.ShaderSourceEvaluator.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.Switch.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs
- sources/shaders/Stride.Shaders.Compilers/ShaderLoaderBase.cs
- sources/shaders/Stride.Shaders.Effects/ShaderCompilerVersion.cs
- sources/shaders/Stride.Shaders.Generators.Internal/IntrinsicGenerator.cs
- sources/shaders/Stride.Shaders.Generators.Internal/Intrinsics/Parser.cs
- sources/shaders/Stride.Shaders.Generators.Internal/Stride.Shaders.Generators.Internal.csproj
- sources/shaders/Stride.Shaders.Parsers/Core/ConstantEvaluator.cs
- sources/shaders/Stride.Shaders.Parsers/Core/ConstantExpression.cs
- sources/shaders/Stride.Shaders.Parsers/Core/SymbolTypes.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/Analysis/SymbolTable.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDFX/Parsers/EffectStatementParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDFX/ShaderWriter.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/AppendStructuredBufferMethodsImplementations.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/BufferMethodsImplementations.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/IntrinsicCall.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/IntrinsicImplementations.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/IntrinsicTemplateExpander.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Literals.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/LocalStructs.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Shader.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderElements.MethodOrMember.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderElements.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderMember.IntegerMatrices.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Statements.Control.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Statements.Flow.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Statements.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/TextureMethodsImplementations.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/Common/CommonParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ExpressionParsers/BinaryParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ExpressionParsers/UnaryParsers.Postfix.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ExpressionParsers/UnaryParsers.Prefix.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/LiteralParsers/LiteralParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/LiteralParsers/NumberParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ShaderParsers/ShaderBufferParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ShaderParsers/ShaderClassParser.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ShaderParsers/ShaderDataParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ShaderParsers/ShaderFileParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/ShaderParsers/ShaderMethodParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/StatementParsers/StatementParsers.Control.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/StatementParsers/StatementParsers.Flow.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/Parsers/StatementParsers/StatementParsers.cs
- sources/shaders/Stride.Shaders.Parsers/Parsing/SDSLERR.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.Class.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.Expressions.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.Flow.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.Constants.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.ExtractBuffers.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/ExpressionExtensions.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/SpirvContext.Types.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Analysis/ReadWriteAnalyzer.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Analysis/SemanticAnalyzer.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/BuiltinProcessor.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/EntryPointWrapperGenerator.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Models/StageStreamLayout.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Models/StreamVariableInfo.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/Dis.cs
- sources/shaders/Stride.Shaders.Spirv.Generators/Program.cs
- sources/shaders/Stride.Shaders.Spirv.Generators/SPVGenerator.Helpers.Preprocessing.cs
- sources/shaders/Stride.Shaders.Spirv.Generators/SPVGenerator.cs
- sources/shaders/Stride.Shaders.Spirv.Generators/SpvIO.cs
- sources/shaders/Stride.Shaders.Spirv.Generators/Stride.Shaders.Spirv.Generators.csproj
- sources/shaders/Stride.Shaders.Spirv/Extensions/spirv.sdsl.grammar-ext.json
- sources/shaders/Stride.Shaders.Spirv/Generated/InstructionInfo.gen.cs
- sources/shaders/Stride.Shaders.Spirv/Generated/Instructions.gen.cs
- sources/shaders/Stride.Shaders.Spirv/Generated/SpecificationOp.gen.cs
- sources/shaders/Stride.Shaders.Tests/CodedErrorTests.cs
- sources/shaders/Stride.Shaders.Tests/CompileMessageTests.cs
- sources/shaders/Stride.Shaders.Tests/ComposeAsValueTests.cs
- sources/shaders/Stride.Shaders.Tests/ComposeInBufferTests.cs
- sources/shaders/Stride.Shaders.Tests/ConstantEvaluatorTests.cs
- sources/shaders/Stride.Shaders.Tests/IgnoredHlslAnnotationTests.cs
- sources/shaders/Stride.Shaders.Tests/IntegerLiteralSuffixTests.cs
- sources/shaders/Stride.Shaders.Tests/IntegerMatrixTests.cs
- sources/shaders/Stride.Shaders.Tests/KeywordPrefixNameTests.cs
- sources/shaders/Stride.Shaders.Tests/NumberLiteralParsingTests.cs
- sources/shaders/Stride.Shaders.Tests/OneComponentTypeTests.cs
- sources/shaders/Stride.Shaders.Tests/ParseErrorMessageTests.cs
- sources/shaders/Stride.Shaders.Tests/ParsingTests.cs
- sources/shaders/Stride.Shaders.Tests/SampleOffsetTests.cs
- sources/shaders/Stride.Shaders.Tests/SemanticErrorFileTests.cs
- sources/shaders/Stride.Shaders.Tests/ShaderDiskCacheTests.cs
- sources/shaders/Stride.Shaders.Tests/ShaderLoader.cs
- sources/shaders/Stride.Shaders.Tests/StrideShaderTests.cs
- sources/shaders/Stride.Shaders.Tests/Texture1DTests.cs
- sources/shaders/assets/SDSL/CompilerTests/ConstInherited.sdsl
- sources/shaders/assets/SDSL/CompilerTests/EffectDoWhile.sdfx
- sources/shaders/assets/SDSL/CompilerTests/IgnoredRegisterMembers.sdsl
- sources/shaders/assets/SDSL/CompilerTests/LoopControlRoot.sdsl
- sources/shaders/assets/SDSL/CompilerTests/OneRowMatrix.sdsl
- sources/shaders/assets/SDSL/CompilerTests/PSCoverage.sdsl
- sources/shaders/assets/SDSL/CompilerTests/QualifiedNonStageBase.sdsl
- sources/shaders/assets/SDSL/CompilerTests/QualifiedNonStageRoot.sdsl
- sources/shaders/assets/SDSL/CompilerTests/StaticCallRoot.sdsl
- sources/shaders/assets/SDSL/CompilerTests/StaticCallUtils.sdsl
- sources/shaders/assets/SDSL/CompilerTests/SwitchContinueOutsideLoop.sdsl
- sources/shaders/assets/SDSL/CompilerTests/TextureConstantOffset.sdsl
- sources/shaders/assets/SDSL/CompilerTests/VectorExtension.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSBufferLoad.sdsl
- sources/shaders/assets/SDSL/ParserTests/AssignmentWithSpaces.sdsl
- sources/shaders/assets/SDSL/ParserTests/MatrixLiteralArgumentWithBinaryExpression.sdsl
- sources/shaders/assets/SDSL/ParserTests/ShaderWithAttributes.sdsl
- sources/shaders/assets/SDSL/ParserTests/ShaderWithAttributesNamespace.sdsl
- sources/shaders/assets/SDSL/ParserTests/TrailingDotFloatLiteral.sdsl
- sources/shaders/assets/SDSL/RenderTests/AnyAllScalar.sdsl
- sources/shaders/assets/SDSL/RenderTests/ConstVectorMath.sdsl
- sources/shaders/assets/SDSL/RenderTests/ContinueInSwitch.sdsl
- sources/shaders/assets/SDSL/RenderTests/DoWhile.sdsl
- sources/shaders/assets/SDSL/RenderTests/EmptyStatements.sdsl
- sources/shaders/assets/SDSL/RenderTests/IgnoredHlslAnnotations.sdsl
- sources/shaders/assets/SDSL/RenderTests/IntegerLiteralSuffixes.sdsl
- sources/shaders/assets/SDSL/RenderTests/Lit.sdsl
- sources/shaders/assets/SDSL/RenderTests/LocalStruct.sdsl
- sources/shaders/assets/SDSL/RenderTests/OneComponentTypes.sdsl
- sources/shaders/assets/SDSL/RenderTests/StaticFromMember.sdsl
- sources/shaders/assets/SDSL/RenderTests/SwitchEveryCaseReturns.sdsl
- sources/shaders/assets/SDSL/RenderTests/TextureOffsetAfterUnroll.sdsl
- sources/shaders/assets/SDSL/RenderTests/TextureSampleLevelOffset.sdsl
- sources/shaders/assets/SDSL/RenderTests/UnsignedInt.sdsl

</details>



The Stride Shader Language (SDSL) parsing pipeline transforms high-level shader code into a structured Abstract Syntax Tree (AST) and eventually into SPIR-V intermediate representation. This process involves complex symbol resolution, intrinsic expansion, constant evaluation, and a sophisticated SPIR-V builder that handles hardware-specific alignment and instruction emission.

## Pipeline Overview and Mixin Resolution

The transition from SDSL source code to executable SPIR-V is coordinated by `ShaderMixer` [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs:22-23] and `ShaderLoaderBase` [sources/shaders/Stride.Shaders.Compilers/ShaderLoaderBase.cs:17-19], which handle file loading, macro expansion, inheritance evaluation, and compilation caching.

### Data Flow: Source to SPIR-V Binary

The following diagram bridges natural language concepts to the exact code entities responsible for compilation stages.

**Shader Compilation and Mixing Flow**
```mermaid
graph TD
    A["ShaderSource"] -->|Calls| B["ShaderMixer.MergeSDSL"]
    B -->|Uses| C["ShaderLoaderBase.LoadExternalBuffer"]
    C -->|Compiles via| D["ShaderClassParser"]
    D -->|Builds AST| E["SymbolTable"]
    E -->|Expands Overloads| F["IntrinsicTemplateExpander"]
    F -->|Emits via| G["SpirvBuilder"]
    G -->|Manages Types| H["SpirvContext"]
    H -->|Produces| I["SpirvBuffer"]
    I -->|Post-Processes| J["InterfaceProcessor"]
    J -->|Generates Bytecode| K["EffectReflection"]
```
Sources: [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.cs:35-144](), [sources/shaders/Stride.Shaders.Compilers/ShaderLoaderBase.cs:17-35]()

## Parsing, AST Nodes, and Expressions

SDSL code is parsed into an AST rooted around `ShaderClass` [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Shader.cs:62-70] and various `Expression` nodes [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:22-23].

### Expression Evaluation and Compilation
Expressions implement two-phase processing: `ProcessSymbol` for type inference and validation against the `SymbolTable`, and `CompileImpl` for emitting SPIR-V instructions via `CompilerUnit` [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:25-58].
- **`AssignExpression`**: Handles simple and compound assignments (`+=`, `*=`, etc.), applying binary operations and type conversions before storing to l-values [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:99-144].
- **`ParenthesisExpression`**: Preserves grouping structure and forwards symbol processing, compilation, and l-value assignments [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:149-163].
- **Literals (`IntegerLiteral`, `FloatLiteral`, `StringLiteral`)**: Literal expressions compute their types dynamically via `SpirvContext.ComputeLiteralType` or expected type contexts [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Literals.cs:24-170]. `IntegerLiteral.FromUnsuffixed` infers integer widths and signedness based on value ranges [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Literals.cs:106-120].

### Shader Symbol and Type Registration
`ShaderClass.ProcessNameAndTypes` parses emitted SPIR-V instructions to reconstruct `SymbolType` instances (such as `ScalarType`, `VectorType`, `MatrixType`, and structured types) and maps them in `SpirvContext.ReverseTypes` [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Shader.cs:91-173].

Sources: [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Expression.cs:22-163](), [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Literals.cs:24-170](), [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/Shader.cs:91-173]()

## Intrinsic Implementations and Expansion

SDSL provides built-in functions and samplers that map directly to SPIR-V instructions or GLSL extended instructions.

### Intrinsic Template Expander and Implementations
- **`IntrinsicImplementations`**: Implements specialized math, cast, and bit manipulation routines [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/IntrinsicImplementations.cs:9-12]. For instance, `CompileAsdouble` packs component pairs from `uint` or `uint2` vectors into a `uint2` composite and issues an `OpBitcast` to `double` or `double2` [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/IntrinsicImplementations.cs:27-56].
- **`ShaderSamplerState`**: Compiles inline sampler state declarations, encoding fields (filtering, addressing modes, LOD bias, anisotropy, border colors) into `OpDecorate` instructions with `SamplerStateSDSL` [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderElements.MethodOrMember.cs:46-140].

### Intrinsic Mapping Architecture
```mermaid
graph TD
    A["MethodCall"] -->|Resolves Symbol| B["IntrinsicCallHelper"]
    B -->|Matches Overload| C["IntrinsicTemplateExpander"]
    C -->|Invokes Implementation| D["IntrinsicImplementations"]
    D -->|Emits Opcode| E["SpirvBuilder"]
    E -->|Writes Instruction| F["SpirvBuffer"]
```
Sources: [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/IntrinsicImplementations.cs:9-12](), [sources/shaders/Stride.Shaders.Parsers/Parsing/SDSL/AST/ShaderElements.MethodOrMember.cs:46-140]()

## SPIR-V Builder and Constant Evaluation

The `SpirvBuilder` and `SpirvContext` manage instruction emission, type deduplication, and constant folding.

### Type and Shader Import Registration
`SpirvContext.GetOrRegister` and `SpirvContext.GetOrImportShader` manage type caching and deduplication [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/SpirvContext.Types.cs:35-88]. When importing shaders or generic mixins, `GetOrImportShader` builds string keys (e.g., `Shader<3,true>`) to prevent duplicate `OpImportShaderSDSL` declarations [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/SpirvContext.Types.cs:70-88].

### Constant Evaluation
`SpirvContext.TryGetConstantValue` evaluates constant expressions, composite constants, and specialization constant operations (`OpSpecConstantOp`) at compile time [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.Constants.cs:25-97]. It uses `ConstantEvaluator` to compute unary and binary folding operations when operands are known [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.Constants.cs:81-97].

Sources: [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/SpirvContext.Types.cs:35-88](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Context.Constants.cs:25-97]()

## Interface Processing and Cleanup

The `InterfaceProcessor` is responsible for final shader assembly, including entry point wrapping and dead code elimination.

### Entry Point Wrapping
SDSL uses a "Stream" concept that does not exist natively in SPIR-V. The `EntryPointWrapperGenerator` creates a `_Wrapper` function for entry points (e.g., `VSMain_Wrapper`).

1. **Variable Initialization**: It calls method initializers for SDSL variables [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/EntryPointWrapperGenerator.cs:35-53]().
2. **Semantic Mapping**: It maps user semantics to SPIR-V Built-ins using `BuiltinProcessor` [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/EntryPointWrapperGenerator.cs:61-80]().
3. **Input/Output Handling**: For stages like Geometry Shaders, it handles the conversion of input arrays to the internal stream structures [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/EntryPointWrapperGenerator.cs:115-123]().

### Optimization and Cleanup
- **Dead Code Removal**: The `DeadCodeRemover` traverses the `SpirvBuffer` and replaces unreferenced functions and variables with `OpNop` instructions [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs:40-43]().
- **Resource Group Preservation**: It ensures that if one member of a logical resource group (or `cbuffer`) is used, the entire group is preserved to maintain register layout consistency [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs:46-75]().

**Interface Processing Entity Map**
```mermaid
classDiagram
    class InterfaceProcessor {
        +Process(table, buffer, context)
    }
    class StreamAnalyzer {
        +Analyze(buffer, context)
    }
    class EntryPointWrapperGenerator {
        +GenerateWrapper()
    }
    class DeadCodeRemover {
        +RemoveUnreferencedCode()
    }
    class BuiltinProcessor {
        +ProcessBuiltinsDecoration()
    }

    InterfaceProcessor ..> StreamAnalyzer : "identifies streams"
    InterfaceProcessor ..> EntryPointWrapperGenerator : "creates main()"
    InterfaceProcessor ..> DeadCodeRemover : "cleans output"
    EntryPointWrapperGenerator ..> BuiltinProcessor : "maps SV_ semantics"
```
Sources: [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:25-111](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Generation/EntryPointWrapperGenerator.cs:35-80](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs:40-75]()

---

