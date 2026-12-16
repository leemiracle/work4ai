<!-- source: DeepWiki mcp.deepwiki.com · repo scala/scala3 · page 7 Tooling · fetched 2026-11-17 -->

# Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/dotty/tools/dotc/ast/MainProxies.scala](compiler/src/dotty/tools/dotc/ast/MainProxies.scala)
- [compiler/src/dotty/tools/dotc/ast/NavigateAST.scala](compiler/src/dotty/tools/dotc/ast/NavigateAST.scala)
- [compiler/src/dotty/tools/dotc/interactive/Interactive.scala](compiler/src/dotty/tools/dotc/interactive/Interactive.scala)
- [compiler/src/dotty/tools/dotc/interactive/InteractiveDriver.scala](compiler/src/dotty/tools/dotc/interactive/InteractiveDriver.scala)
- [compiler/src/dotty/tools/dotc/interactive/SourceTree.scala](compiler/src/dotty/tools/dotc/interactive/SourceTree.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/ConstantOps.scala](compiler/src/dotty/tools/dotc/semanticdb/ConstantOps.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/Descriptor.scala](compiler/src/dotty/tools/dotc/semanticdb/Descriptor.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/DiagnosticOps.scala](compiler/src/dotty/tools/dotc/semanticdb/DiagnosticOps.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/ExtractSemanticDB.scala](compiler/src/dotty/tools/dotc/semanticdb/ExtractSemanticDB.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/LinkMode.scala](compiler/src/dotty/tools/dotc/semanticdb/LinkMode.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/PPrint.scala](compiler/src/dotty/tools/dotc/semanticdb/PPrint.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/Scala3.scala](compiler/src/dotty/tools/dotc/semanticdb/Scala3.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/SemanticSymbolBuilder.scala](compiler/src/dotty/tools/dotc/semanticdb/SemanticSymbolBuilder.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/SyntheticsExtractor.scala](compiler/src/dotty/tools/dotc/semanticdb/SyntheticsExtractor.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/Tools.scala](compiler/src/dotty/tools/dotc/semanticdb/Tools.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/TypeOps.scala](compiler/src/dotty/tools/dotc/semanticdb/TypeOps.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/generated/Tree.scala](compiler/src/dotty/tools/dotc/semanticdb/generated/Tree.scala)
- [compiler/src/dotty/tools/dotc/semanticdb/generated/Type.scala](compiler/src/dotty/tools/dotc/semanticdb/generated/Type.scala)
- [compiler/src/dotty/tools/dotc/util/ParsedComment.scala](compiler/src/dotty/tools/dotc/util/ParsedComment.scala)
- [compiler/test/dotty/tools/dotc/semanticdb/SemanticdbTests.scala](compiler/test/dotty/tools/dotc/semanticdb/SemanticdbTests.scala)
- [language-server/src/dotty/tools/languageserver/DottyLanguageServer.scala](language-server/src/dotty/tools/languageserver/DottyLanguageServer.scala)
- [language-server/src/dotty/tools/languageserver/config/ProjectConfig.java](language-server/src/dotty/tools/languageserver/config/ProjectConfig.java)
- [language-server/test/dotty/tools/languageserver/DefinitionTest.scala](language-server/test/dotty/tools/languageserver/DefinitionTest.scala)
- [language-server/test/dotty/tools/languageserver/DocumentSymbolTest.scala](language-server/test/dotty/tools/languageserver/DocumentSymbolTest.scala)
- [language-server/test/dotty/tools/languageserver/HighlightTest.scala](language-server/test/dotty/tools/languageserver/HighlightTest.scala)
- [language-server/test/dotty/tools/languageserver/HoverTest.scala](language-server/test/dotty/tools/languageserver/HoverTest.scala)
- [language-server/test/dotty/tools/languageserver/ReferencesTest.scala](language-server/test/dotty/tools/languageserver/ReferencesTest.scala)
- [language-server/test/dotty/tools/languageserver/RenameTest.scala](language-server/test/dotty/tools/languageserver/RenameTest.scala)
- [language-server/test/dotty/tools/languageserver/SymbolTest.scala](language-server/test/dotty/tools/languageserver/SymbolTest.scala)
- [language-server/test/dotty/tools/languageserver/WorksheetTest.scala](language-server/test/dotty/tools/languageserver/WorksheetTest.scala)
- [language-server/test/dotty/tools/languageserver/util/Code.scala](language-server/test/dotty/tools/languageserver/util/Code.scala)
- [language-server/test/dotty/tools/languageserver/util/CodeRange.scala](language-server/test/dotty/tools/languageserver/util/CodeRange.scala)
- [language-server/test/dotty/tools/languageserver/util/CodeTester.scala](language-server/test/dotty/tools/languageserver/util/CodeTester.scala)
- [language-server/test/dotty/tools/languageserver/util/PositionContext.scala](language-server/test/dotty/tools/languageserver/util/PositionContext.scala)
- [language-server/test/dotty/tools/languageserver/util/SymInfo.scala](language-server/test/dotty/tools/languageserver/util/SymInfo.scala)
- [language-server/test/dotty/tools/languageserver/util/actions/Action.scala](language-server/test/dotty/tools/languageserver/util/actions/Action.scala)
- [language-server/test/dotty/tools/languageserver/util/actions/CodeCompletion.scala](language-server/test/dotty/tools/languageserver/util/actions/CodeCompletion.scala)
- [language-server/test/dotty/tools/languageserver/util/actions/CodeDefinition.scala](language-server/test/dotty/tools/languageserver/util/actions/CodeDefinition.scala)
- [language-server/test/dotty/tools/languageserver/util/actions/CodeDocumentHighlight.scala](language-server/test/dotty/tools/languageserver/util/actions/CodeDocumentHighlight.scala)
- [language-server/test/dotty/tools/languageserver/util/actions/CodeDocumentSymbol.scala](language-server/test/dotty/tools/languageserver/util/actions/CodeDocumentSymbol.scala)
- [language-server/test/dotty/tools/languageserver/util/actions/CodeHover.scala](language-server/test/dotty/tools/languageserver/util/actions/CodeHover.scala)
- [language-server/test/dotty/tools/languageserver/util/actions/CodeReferences.scala](language-server/test/dotty/tools/languageserver/util/actions/CodeReferences.scala)
- [language-server/test/dotty/tools/languageserver/util/actions/CodeRename.scala](language-server/test/dotty/tools/languageserver/util/actions/CodeRename.scala)
- [language-server/test/dotty/tools/languageserver/util/actions/CodeSymbol.scala](language-server/test/dotty/tools/languageserver/util/actions/CodeSymbol.scala)
- [language-server/test/dotty/tools/languageserver/util/actions/Implementation.scala](language-server/test/dotty/tools/languageserver/util/actions/Implementation.scala)
- [language-server/test/dotty/tools/languageserver/util/actions/SignatureHelp.scala](language-server/test/dotty/tools/languageserver/util/actions/SignatureHelp.scala)
- [language-server/test/dotty/tools/languageserver/util/embedded/CodeMarker.scala](language-server/test/dotty/tools/languageserver/util/embedded/CodeMarker.scala)
- [language-server/test/dotty/tools/languageserver/util/server/TestFile.scala](language-server/test/dotty/tools/languageserver/util/server/TestFile.scala)
- [language-server/test/dotty/tools/languageserver/util/server/TestServer.scala](language-server/test/dotty/tools/languageserver/util/server/TestServer.scala)
- [presentation-compiler/src/main/dotty/tools/pc/MetalsInteractive.scala](presentation-compiler/src/main/dotty/tools/pc/MetalsInteractive.scala)
- [presentation-compiler/src/main/dotty/tools/pc/SemanticdbSymbols.scala](presentation-compiler/src/main/dotty/tools/pc/SemanticdbSymbols.scala)
- [presentation-compiler/test/dotty/tools/pc/tests/definition/PcDefinitionSuite.scala](presentation-compiler/test/dotty/tools/pc/tests/definition/PcDefinitionSuite.scala)
- [presentation-compiler/test/dotty/tools/pc/tests/hover/HoverTermSuite.scala](presentation-compiler/test/dotty/tools/pc/tests/hover/HoverTermSuite.scala)
- [sbt-test/compilerReporter/i14576/Test.scala](sbt-test/compilerReporter/i14576/Test.scala)
- [sbt-test/compilerReporter/i14576/build.sbt](sbt-test/compilerReporter/i14576/build.sbt)
- [tests/disabled/partest/run/t6240-universe-code-gen.scala](tests/disabled/partest/run/t6240-universe-code-gen.scala)
- [tests/disabled/reflect/run/inferred-type-constructors.scala](tests/disabled/reflect/run/inferred-type-constructors.scala)
- [tests/disabled/reflect/run/t8549.scala](tests/disabled/reflect/run/t8549.scala)
- [tests/patmat/i12805-fallout.scala](tests/patmat/i12805-fallout.scala)
- [tests/semanticdb/expect/Advanced.expect.scala](tests/semanticdb/expect/Advanced.expect.scala)
- [tests/semanticdb/expect/Advanced.scala](tests/semanticdb/expect/Advanced.scala)
- [tests/semanticdb/expect/Annotations.expect.scala](tests/semanticdb/expect/Annotations.expect.scala)
- [tests/semanticdb/expect/Anonymous.expect.scala](tests/semanticdb/expect/Anonymous.expect.scala)
- [tests/semanticdb/expect/AnonymousGiven.expect.scala](tests/semanticdb/expect/AnonymousGiven.expect.scala)
- [tests/semanticdb/expect/AnonymousGiven.scala](tests/semanticdb/expect/AnonymousGiven.scala)
- [tests/semanticdb/expect/Classes.expect.scala](tests/semanticdb/expect/Classes.expect.scala)
- [tests/semanticdb/expect/EndMarkers.expect.scala](tests/semanticdb/expect/EndMarkers.expect.scala)
- [tests/semanticdb/expect/EndMarkers.scala](tests/semanticdb/expect/EndMarkers.scala)
- [tests/semanticdb/expect/EndMarkers2.expect.scala](tests/semanticdb/expect/EndMarkers2.expect.scala)
- [tests/semanticdb/expect/EndMarkers2.scala](tests/semanticdb/expect/EndMarkers2.scala)
- [tests/semanticdb/expect/Enums.expect.scala](tests/semanticdb/expect/Enums.expect.scala)
- [tests/semanticdb/expect/Extension.expect.scala](tests/semanticdb/expect/Extension.expect.scala)
- [tests/semanticdb/expect/Extension.scala](tests/semanticdb/expect/Extension.scala)
- [tests/semanticdb/expect/Givens.expect.scala](tests/semanticdb/expect/Givens.expect.scala)
- [tests/semanticdb/expect/ImplicitConversion.expect.scala](tests/semanticdb/expect/ImplicitConversion.expect.scala)
- [tests/semanticdb/expect/InventedNames.expect.scala](tests/semanticdb/expect/InventedNames.expect.scala)
- [tests/semanticdb/expect/InventedNames.scala](tests/semanticdb/expect/InventedNames.scala)
- [tests/semanticdb/expect/MethodUsages.expect.scala](tests/semanticdb/expect/MethodUsages.expect.scala)
- [tests/semanticdb/expect/MethodUsages.scala](tests/semanticdb/expect/MethodUsages.scala)
- [tests/semanticdb/expect/Methods.expect.scala](tests/semanticdb/expect/Methods.expect.scala)
- [tests/semanticdb/expect/Methods.scala](tests/semanticdb/expect/Methods.scala)
- [tests/semanticdb/expect/Prefixes.expect.scala](tests/semanticdb/expect/Prefixes.expect.scala)
- [tests/semanticdb/expect/RecOrRefined.expect.scala](tests/semanticdb/expect/RecOrRefined.expect.scala)
- [tests/semanticdb/expect/RecOrRefined.scala](tests/semanticdb/expect/RecOrRefined.scala)
- [tests/semanticdb/expect/RightAssociativeExtension.expect.scala](tests/semanticdb/expect/RightAssociativeExtension.expect.scala)
- [tests/semanticdb/expect/Selfs.expect.scala](tests/semanticdb/expect/Selfs.expect.scala)
- [tests/semanticdb/expect/StructuralTypes.expect.scala](tests/semanticdb/expect/StructuralTypes.expect.scala)
- [tests/semanticdb/expect/StructuralTypes.scala](tests/semanticdb/expect/StructuralTypes.scala)
- [tests/semanticdb/expect/StructuralTypesParams.expect.scala](tests/semanticdb/expect/StructuralTypesParams.expect.scala)
- [tests/semanticdb/expect/StructuralTypesParams.scala](tests/semanticdb/expect/StructuralTypesParams.scala)
- [tests/semanticdb/expect/Synthetic.expect.scala](tests/semanticdb/expect/Synthetic.expect.scala)
- [tests/semanticdb/expect/Synthetic.scala](tests/semanticdb/expect/Synthetic.scala)
- [tests/semanticdb/expect/Traits.expect.scala](tests/semanticdb/expect/Traits.expect.scala)
- [tests/semanticdb/expect/dep-match.expect.scala](tests/semanticdb/expect/dep-match.expect.scala)
- [tests/semanticdb/expect/dep-match.scala](tests/semanticdb/expect/dep-match.scala)
- [tests/semanticdb/expect/exports-package.expect.scala](tests/semanticdb/expect/exports-package.expect.scala)
- [tests/semanticdb/expect/i9727.expect.scala](tests/semanticdb/expect/i9727.expect.scala)
- [tests/semanticdb/expect/i9727.scala](tests/semanticdb/expect/i9727.scala)
- [tests/semanticdb/expect/semanticdb-Flags.expect.scala](tests/semanticdb/expect/semanticdb-Flags.expect.scala)
- [tests/semanticdb/expect/semanticdb-Types.expect.scala](tests/semanticdb/expect/semanticdb-Types.expect.scala)
- [tests/semanticdb/expect/toplevel.expect.scala](tests/semanticdb/expect/toplevel.expect.scala)
- [tests/semanticdb/expect/toplevel.scala](tests/semanticdb/expect/toplevel.scala)
- [tests/semanticdb/metac.expect](tests/semanticdb/metac.expect)

</details>



The Scala 3 compiler generates structured metadata files that enable external tools and IDEs to understand compiled code without re-running type checking. This includes **SemanticDB** files for IDE features like "go to definition" and "find references", and **TASTy** files for separate compilation and reflection. This page documents the compiler phases, data structures, and APIs that produce these outputs.

For TASTy pickling/unpickling during compilation, see [TASTy Format](#6.3). For metaprogramming reflection APIs, see [TASTy Reflection and Inspection](#7.2).

## Overview

The tooling infrastructure produces two primary outputs:

| Output Format | File Extension | Purpose | Generated By |
|---|---|---|---|
| SemanticDB | `.semanticdb` | IDE navigation, semantic analysis | `ExtractSemanticDB` phase |
| TASTy | `.tasty` | Separate compilation, runtime reflection | `Pickler` phase |

The `ExtractSemanticDB` phase runs in two modes:
- **PostTyper**: Extracts symbol definitions, occurrences, types, and synthetics after type checking
- **PostInlining**: Appends diagnostics (warnings/errors) after all compiler checks complete

Sources: [compiler/src/dotty/tools/dotc/semanticdb/ExtractSemanticDB.scala:35-49]()

## SemanticDB Generation Pipeline

```mermaid
graph TB
    subgraph "Compiler Pipeline"
        Typer["Typer Phase<br/>Type Checking"]
        Inlining["Inlining Phase"]
        CheckUnused["CheckUnused Phase<br/>-Wunused warnings"]
    end
    
    subgraph "ExtractSemanticDB.ExtractSemanticInfo"
        Extractor["Extractor<br/>Tree Traversal"]
        SymbolInfos["SymbolInformation<br/>Symbol definitions"]
        Occurrences["SymbolOccurrence<br/>References/definitions"]
        Synthetics["Synthetic<br/>Compiler-generated code"]
    end
    
    subgraph "Support Components"
        TypeOps["TypeOps<br/>Type -> SemanticDB Type"]
        SymbolBuilder["SemanticSymbolBuilder<br/>Symbol naming"]
        SyntheticsExt["SyntheticsExtractor<br/>Implicit/synthetic detection"]
    end
    
    subgraph "ExtractSemanticDB.AppendDiagnostics"
        DiagExtract["Extract Diagnostics<br/>from Reporter"]
    end
    
    subgraph "Output"
        SemanticDBFile[".semanticdb file<br/>TextDocument"]
    end
    
    Typer --> Extractor
    Extractor --> SymbolInfos
    Extractor --> Occurrences
    Extractor --> Synthetics
    
    TypeOps -.converts types.-> Extractor
    SymbolBuilder -.generates names.-> Extractor
    SyntheticsExt -.detects implicits.-> Extractor
    
    SymbolInfos --> SemanticDBFile
    Occurrences --> SemanticDBFile
    Synthetics --> SemanticDBFile
    
    CheckUnused --> DiagExtract
    DiagExtract -.appends.-> SemanticDBFile
    
    Inlining -.after.-> Extractor
```

**Pipeline Phases**

The extraction occurs in two separate compiler phases:

1. **ExtractSemanticInfo** (runs after Typer): Traverses the typed tree once to extract all semantic information
2. **AppendDiagnostics** (runs after CheckUnused): Reads the generated `.semanticdb` files and appends diagnostics

This two-phase design allows `-Wunused` warnings to be included in the SemanticDB output.

Sources: [compiler/src/dotty/tools/dotc/semanticdb/ExtractSemanticDB.scala:50-125]()

## Core Extraction Components

```mermaid
graph TB
    subgraph "Extractor Class"
        traverse["traverse(tree: Tree)<br/>Main traversal method"]
        occurrences["occurrences: ListBuffer<br/>Symbol references"]
        symbolInfos["symbolInfos: ListBuffer<br/>Symbol definitions"]
        synthetics["synthetics: ListBuffer<br/>Compiler-generated"]
        localBodies["localBodies: Map<br/>Synthetic local defs"]
    end
    
    subgraph "Tree Matching"
        PackageDef["PackageDef<br/>Register package symbols"]
        NamedDefTree["NamedDefTree<br/>Classes, methods, vals"]
        Template["Template<br/>Constructor params"]
        Apply["Apply<br/>Function calls + synthetics"]
        Select["Select<br/>Member access"]
        Ident["Ident<br/>Variable references"]
        TypeTree["TypeTree<br/>Type references"]
    end
    
    subgraph "Registration Methods"
        registerDefinition["registerDefinition()<br/>Add symbol definition"]
        registerUse["registerUse()<br/>Add symbol reference"]
        registerOccurrence["registerOccurrence()<br/>Create SymbolOccurrence"]
        registerSymbol["registerSymbol()<br/>Add SymbolInformation"]
    end
    
    traverse --> PackageDef
    traverse --> NamedDefTree
    traverse --> Template
    traverse --> Apply
    traverse --> Select
    traverse --> Ident
    traverse --> TypeTree
    
    PackageDef --> registerDefinition
    NamedDefTree --> registerDefinition
    Template --> registerDefinition
    
    Apply --> registerUse
    Select --> registerUse
    Ident --> registerUse
    TypeTree --> registerUse
    
    registerDefinition --> registerOccurrence
    registerDefinition --> registerSymbol
    registerUse --> registerOccurrence
    
    registerOccurrence --> occurrences
    registerSymbol --> symbolInfos
    
    Apply -.detects synthetics.-> synthetics
```

**Extractor Traversal**

The `Extractor` class extends `TreeTraverser` and implements a single-pass tree walk that:

1.  **Identifies Definitions**: Registers `SymbolOccurrence` with role `DEFINITION` and creates `SymbolInformation`
2.  **Identifies References**: Registers `SymbolOccurrence` with role `REFERENCE` for each symbol use
3.  **Detects Synthetics**: Identifies compiler-generated code like implicit conversions, type applications
4.  **Filters Synthetic Symbols**: Excludes compiler-internal symbols that don't appear in source

Key exclusion logic prevents registering:
- Constructor symbols for modules and anonymous classes
- Default parameter getter methods
- Setter methods (registered separately)
- Wildcard names and phantom symbols
- Old-style implicit conversions (for implicit classes)

Sources: [compiler/src/dotty/tools/dotc/semanticdb/ExtractSemanticDB.scala:217-244](), [compiler/src/dotty/tools/dotc/semanticdb/ExtractSemanticDB.scala:246-287](), [compiler/src/dotty/tools/dotc/semanticdb/ExtractSemanticDB.scala:305-468]()

## Symbol Naming System

```mermaid
graph TB
    subgraph "SemanticSymbolBuilder"
        symbolName["symbolName(sym: Symbol)<br/>Generate semantic name"]
        addSymName["addSymName(b: StringBuilder, sym)<br/>Build name recursively"]
        localIdx["localIdx(sym: Symbol)<br/>Assign local index"]
        funParamSymbol["funParamSymbol(sym)<br/>Generate param names"]
    end
    
    subgraph "Symbol Types"
        GlobalSym["Global Symbol<br/>package/class/method"]
        LocalSym["Local Symbol<br/>local val/var/def"]
        ParamSym["Parameter Symbol<br/>method/type params"]
    end
    
    subgraph "Name Format Examples"
        GlobalFormat["scala/Predef.String#<br/>package/ term. type#"]
        LocalFormat["local0, local1, ...<br/>Sequential indices"]
        ParamFormat["method(param)<br/>method[TypeParam]"]
    end
    
    subgraph "Descriptor Characters"
        Package["/  package"]
        Term[".  term/object"]
        Type["#  type/class"]
        TypeParam["]  type parameter"]
        TermParam[")  term parameter"]
    end
    
    GlobalSym --> GlobalFormat
    LocalSym --> LocalFormat
    ParamSym --> ParamFormat
    
    symbolName --> addSymName
    addSymName -.global.-> GlobalFormat
    addSymName -.local.-> localIdx
    localIdx --> LocalFormat
    funParamSymbol --> ParamFormat
    
    GlobalFormat --> Package
    GlobalFormat --> Term
    GlobalFormat --> Type
    ParamFormat --> TypeParam
    ParamFormat --> TermParam
```

**Semantic Symbol Names**

Every symbol in SemanticDB has a unique string identifier following the [SemanticDB specification](https://scalameta.org/docs/semanticdb/specification.html#symbol-1):

**Global symbols** have hierarchical names like:
- `scala/Predef.` - root package term
- `scala/Int#` - type in package
- `example/Methods#m5(+1).` - overloaded method (second overload)
- `example/Methods#m7().[U]` - type parameter
- `example/Methods#m7().(c)` - term parameter

**Local symbols** use sequential indices:
- `local0`, `local1`, ... - for local definitions not visible outside their scope

The `SemanticSymbolBuilder` maintains state to assign consistent local indices across the compilation unit. Symbols at the same source position with the same name share the same index.

**Overload Disambiguation**

When multiple methods/vals share the same name, overload indices are appended: `name(+1)`, `name(+2)`, etc. The first overload has no suffix. This accounts for synthetic and non-synthetic overloads separately.

Sources: [compiler/src/dotty/tools/dotc/semanticdb/SemanticSymbolBuilder.scala:14-159](), [compiler/src/dotty/tools/dotc/semanticdb/Scala3.scala:182-202]()

## Type Conversion System

```mermaid
graph TB
    subgraph "TypeOps"
        toSemanticType["toSemanticType(sym: Symbol)<br/>Type -> s.Type"]
        toSemanticSig["toSemanticSig(sym: Symbol)<br/>Type -> s.Signature"]
        enterParamRef["enterParamRef(tpe: Type)<br/>Register type params"]
        enterRefined["enterRefined(tpe: Type)<br/>Register refinements"]
    end
    
    subgraph "Compiler Types"
        TypeRef["TypeRef<br/>Named types"]
        TermRef["TermRef<br/>Singleton types"]
        MethodType["MethodType<br/>Method signatures"]
        PolyType["PolyType<br/>Polymorphic types"]
        RefinedType["RefinedType<br/>Structural types"]
        AppliedType["AppliedType<br/>Type applications"]
    end
    
    subgraph "SemanticDB Types"
        sTypeRef["s.TypeRef<br/>prefix, symbol, args"]
        sSingleType["s.SingleType<br/>prefix, symbol"]
        sMethodSig["s.MethodSignature<br/>tparams, paramss, res"]
        sClassSig["s.ClassSignature<br/>tparams, parents, self"]
        sStructuralType["s.StructuralType<br/>tpe, declarations"]
        sExistentialType["s.ExistentialType<br/>for wildcards"]
    end
    
    subgraph "Symbol Tables"
        paramRefSymtab["paramRefSymtab<br/>LambdaType params"]
        refinementSymtab["refinementSymtab<br/>RefinedType members"]
        fakeSymbols["fakeSymbols<br/>Generated symbols"]
    end
    
    TypeRef --> toSemanticType
    TermRef --> toSemanticType
    MethodType --> toSemanticSig
    PolyType --> toSemanticSig
    RefinedType --> toSemanticType
    AppliedType --> toSemanticType
    
    toSemanticType --> sTypeRef
    toSemanticType --> sSingleType
    toSemanticType --> sStructuralType
    toSemanticType --> sExistentialType
    
    toSemanticSig --> sMethodSig
    toSemanticSig --> sClassSig
    
    enterParamRef --> paramRefSymtab
    enterRefined --> refinementSymtab
    
    paramRefSymtab -.lookup.-> toSemanticType
    refinementSymtab -.lookup.-> toSemanticType
    
    toSemanticType -.generates.-> fakeSymbols
    toSemanticSig -.generates.-> fakeSymbols
```

**Type Conversion Process**

The `TypeOps` class converts Dotty's internal `Type` representations to SemanticDB's `Type` protobuf messages. This conversion handles:

**Type References**: `TypeRef` and `TermRef` are converted to `s.TypeRef` and `s.SingleType`, preserving prefix paths and type arguments.

**Method Signatures**: `MethodType` and `PolyType` flatten curried parameter lists and type parameter lists into `s.MethodSignature` with separate scopes for each parameter group.

**Class Signatures**: `ClassInfo` becomes `s.ClassSignature` with type parameters, parent types, self type, and member declarations.

**Structural Types**: `RefinedType` (representing `{ def method: T }` syntax) maps to `s.StructuralType` with a scope of refinement members.

**Wildcard Types**: Type bounds in `AppliedType` (like `List[_]` or `List[_ <: Int]`) are converted to `s.ExistentialType` with generated wildcard symbols.

**Fake Symbol Generation**

The conversion process generates synthetic symbols for entities that don't have real compiler symbols:
- `WildcardTypeSymbol` - for wildcard type arguments `_`
- `TypeParamRefSymbol` - for type parameters in lambda types
- `TermParamRefSymbol` - for term parameters referenced in nested lambdas
- `RefinementSymbol` - for structural type members

These are tracked in `fakeSymbols` and included in the symbol table section of the SemanticDB output.

**Symbol Table Maintenance**

Two mutable maps track symbol bindings:
- `paramRefSymtab: Map[(LambdaType, Name), Symbol]` - maps type/term parameters to their symbols
- `refinementSymtab: Map[(RefinedType, Name), Symbol]` - maps refinement members to their symbols

These are populated during signature conversion and queried during type conversion to resolve references.

Sources: [compiler/src/dotty/tools/dotc/semanticdb/TypeOps.scala:20-545](), [compiler/src/dotty/tools/dotc/semanticdb/Scala3.scala:63-77]()

## Synthetic Code Extraction

```mermaid
graph TB
    subgraph "SyntheticsExtractor"
        tryFindSynthetic["tryFindSynthetic(tree: Tree)<br/>Detect synthetic code"]
        visited["visited: HashSet[Tree]<br/>Prevent duplicates"]
    end
    
    subgraph "Synthetic Patterns"
        TypeApply["TypeApply<br/>Inferred type args"]
        ApplyImplicits["Apply<br/>Implicit params"]
        ApplyConversion["Apply<br/>Implicit conversions"]
        ForSynthetic["Apply/TypeApply<br/>For-comprehension desugaring"]
    end
    
    subgraph "Detection Logic"
        CheckSynthetic["tree.span.isSynthetic<br/>Compiler-generated span"]
        CheckImplicit["arg.symbol.is(GivenOrImplicit)<br/>Implicit argument"]
        CheckName["fun.symbol.name == nme.apply<br/>Synthetic apply"]
    end
    
    subgraph "SemanticDB Output"
        sTypeApplyTree["s.TypeApplyTree<br/>Function[TypeArgs]"]
        sApplyTree["s.ApplyTree<br/>Function(Args)"]
        sOriginalTree["s.OriginalTree<br/>Source range"]
    end
    
    TypeApply --> tryFindSynthetic
    ApplyImplicits --> tryFindSynthetic
    ApplyConversion --> tryFindSynthetic
    ForSynthetic --> tryFindSynthetic
    
    tryFindSynthetic --> CheckSynthetic
    tryFindSynthetic --> CheckImplicit
    tryFindSynthetic --> CheckName
    
    CheckSynthetic -.yes.-> sTypeApplyTree
    CheckImplicit -.yes.-> sApplyTree
    CheckName -.yes.-> sApplyTree
    
    CheckSynthetic -.exclude.-> ForSynthetic
    
    sTypeApplyTree --> visited
    sApplyTree --> visited
    visited -.prevents duplicates.-> tryFindSynthetic
```

**Synthetic Detection Strategy**

The `SyntheticsExtractor` identifies compiler-generated code that doesn't appear literally in source but is important for semantic understanding:

**Type Applications**: When type arguments are inferred, a synthetic `TypeApply` wraps the function call:
```scala
List(1, 2)  // becomes List.apply[Int](1, 2) synthetically
```
Detected by checking `tree.span.isSynthetic && tree.args.forall(!_.symbol.isDefinedInSource)`.

**Implicit Arguments**: When the compiler inserts given/implicit parameters:
```scala
def foo(x: Int)(using Ord: Ordering[Int]) = ...
foo(1)  // becomes foo(1)(using summon[Ordering[Int]])
```
Detected by checking `tree.args.forall(arg => arg.symbol.is(GivenOrImplicit) && arg.span.isSynthetic)`.

**Implicit Conversions**: When applying an implicit conversion function:
```scala
implicit def int2String(x: Int): String = ...
val s: String = 42  // becomes int2String(42)
```
Detected by checking `tree.fun.symbol.is(Implicit)`.

**Apply Insertions**: When the compiler inserts a synthetic `.apply()` call:
```scala
val f = (x: Int) => x + 1
f(2)  // may have synthetic .apply inserted in some contexts
```

**For-Comprehension Exclusion**

For-comprehensions are desugared into `map`, `flatMap`, `withFilter`, and `foreach` calls, but these are excluded from synthetic extraction because they're already well-understood transformations.

The `visited` set prevents extracting the same synthetic tree multiple times during traversal.

Sources: [compiler/src/dotty/tools/dotc/semanticdb/SyntheticsExtractor.scala:11-154]()

## Output Format and Structure

```mermaid
graph TB
    subgraph "TextDocument"
        uri["uri: String<br/>Relative source path"]
        text["text: String<br/>Full source content"]
        md5["md5: String<br/>Content fingerprint"]
        symbols["symbols: List[SymbolInformation]<br/>Symbol definitions"]
        occurrences["occurrences: List[SymbolOccurrence]<br/>Symbol uses"]
        diagnostics["diagnostics: List[Diagnostic]<br/>Warnings/errors"]
        synthetics["synthetics: List[Synthetic]<br/>Compiler-generated"]
    end
    
    subgraph "SymbolInformation"
        symbol["symbol: String<br/>Semantic name"]
        kind["kind: Kind<br/>CLASS/METHOD/VAL..."]
        props["properties: Int<br/>Bitset of flags"]
        signature["signature: Signature<br/>Type signature"]
        access["access: Access<br/>Visibility"]
        annotations["annotations: List[Annotation]<br/>Applied annotations"]
        overridden["overriddenSymbols: List[String]<br/>Inheritance"]
    end
    
    subgraph "SymbolOccurrence"
        range["range: Range<br/>Source position"]
        occSymbol["symbol: String<br/>Reference to SymbolInformation"]
        role["role: Role<br/>DEFINITION or REFERENCE"]
    end
    
    subgraph "Synthetic"
        synRange["range: Range<br/>Source position"]
        tree["tree: Tree<br/>Synthetic operation"]
    end
    
    uri --> TextDocument
    text --> TextDocument
    symbols --> TextDocument
    occurrences --> TextDocument
    diagnostics --> TextDocument
    synthetics --> TextDocument
    
    symbol --> SymbolInformation
    kind --> SymbolInformation
    signature --> SymbolInformation
    
    range --> SymbolOccurrence
    occSymbol --> SymbolInformation
    role --> SymbolOccurrence
    
    synRange --> Synthetic
    tree --> Synthetic
```

**SemanticDB File Structure**

A `.semanticdb` file is a serialized `TextDocuments` protobuf message containing one or more `TextDocument` entries. For Scala 3, each compilation unit produces one document.

**TextDocument Fields**:

- `uri`: Relative path from sourceroot (e.g., `example/Example.scala`)
- `text`: Full source code (empty if `-Xsemanticdb` without `-semanticdbText`)
- `md5`: MD5 hash of source for staleness detection
- `symbols`: All symbol definitions in this file
- `occurrences`: Every identifier reference and definition
- `diagnostics`: Warnings and errors from compilation
- `synthetics`: Compiler-generated code positions

**SymbolInformation Details**:

The `properties` field encodes boolean flags as a bitset:
- `ABSTRACT`, `FINAL`, `SEALED`, `IMPLICIT`, `LAZY`, `CASE`, `COVARIANT`, `CONTRAVARIANT`
- `VAL`, `VAR`, `STATIC`, `PRIMARY`, `ENUM`, `GIVEN`, `INLINE`, `OPEN`, `TRANSPARENT`, `INFIX`, `OPAQUE`

The `signature` field contains:
- `MethodSignature` - type parameters, parameter lists, return type
- `ClassSignature` - type parameters, parent types, self type, declarations
- `TypeSignature` - type parameters, lower bound, upper bound
- `ValueSignature` - simple value type

**File Generation**:

Generated `.semanticdb` files are placed in `META-INF/semanticdb/<source-relative-path>.semanticdb` within the output directory. For example:
```
target/
  META-INF/
    semanticdb/
      example/
        Example.scala.semanticdb
```

The output directory is determined by `-d` or `-semanticdbTarget` compiler flags.

Sources: [compiler/src/dotty/tools/dotc/semanticdb/ExtractSemanticDB.scala:158-186](), [compiler/src/dotty/tools/dotc/semanticdb/Scala3.scala:79-159](), [compiler/src/dotty/tools/dotc/semanticdb/Tools.scala:9-151]()

## Testing and Inspection

```mermaid
graph TB
    subgraph "SemanticdbTests"
        generateSemanticdb["generateSemanticdb()<br/>Compile test sources"]
        inputFiles["inputFiles()<br/>Scan .scala files"]
        loadTextDocument["Tools.loadTextDocument()<br/>Parse .semanticdb"]
        metac["Tools.metac()<br/>Pretty-print document"]
    end
    
    subgraph "Test Files"
        expectScala["expect/*.scala<br/>Source files"]
        expectExpect["expect/*.expect.scala<br/>Expected output"]
        metacExpect["metac.expect<br/>Combined output"]
    end
    
    subgraph "Pretty-Printing"
        printTextDocument["printTextDocument()<br/>Interleave occurrences"]
        SymbolPrinter["SymbolInformationPrinter<br/>Format symbols"]
        SyntheticPrinter["SyntheticPrinter<br/>Format synthetics"]
    end
    
    subgraph "Output Format"
        summary["Summary section<br/>Counts and metadata"]
        symbolsSection["Symbols section<br/>All definitions"]
        occurrencesSection["Occurrences section<br/>All references"]
        syntheticsSection["Synthetics section<br/>Compiler-generated"]
    end
    
    generateSemanticdb --> inputFiles
    inputFiles --> expectScala
    
    generateSemanticdb -.produces.-> loadTextDocument
    loadTextDocument --> metac
    
    metac --> SymbolPrinter
    metac --> SyntheticPrinter
    
    metac --> summary
    metac --> symbolsSection
    metac --> occurrencesSection
    metac --> syntheticsSection
    
    symbolsSection -.compared to.-> expectExpect
    occurrencesSection -.compared to.-> expectExpect
    syntheticsSection -.compared to.-> expectExpect
    
    metac -.appended to.-> metacExpect
```

**Test Infrastructure**

The SemanticDB tests in `tests/semanticdb/` verify correct extraction by:

1.  **Compiling sources** with `-Xsemanticdb` and `-sourceroot` flags
2.  **Loading generated** `.semanticdb` files and parsing them
3.  **Pretty-printing** the contents in a human-readable format
4.  **Comparing** against checked-in `.expect.scala` files

**Pretty-Print Format**

The test output annotates source code with semantic information:
```scala
class Example/*<-example::Example#*/ {
  val field/*<-example::Example#field.*/ = 42
  def method/*<-example::Example#method().*/(x/*<-example::Example#method().(x)*/: Int/*->scala::Int#*/) = 
    x/*->example::Example#method().(x)*/ +/*->scala::Int#`+`(+4).*/ 1
}
```

- `/*<-symbol*/` - definition occurrence
- `/*->symbol*/` - reference occurrence
- Symbol names follow SemanticDB format

**Metac Output**

The `metac` utility produces detailed listings:
```
expect/Example.scala
--------------------

Summary:
Schema => SemanticDB v4
Uri => Example.scala
Text => empty
Language => Scala
Symbols => 10 entries
Occurrences => 25 entries
Diagnostics => 2 entries
Synthetics => 1 entries

Symbols:
example/Example# => class Example extends Object { +3 decls }
example/Example#field. => val method field Int
...

Occurrences:
[0:6..0:13): Example <- example/Example#
[1:6..1:11): field <- example/Example#field.
...
```

**Running Tests**

Tests are executed via:
```bash
sbt "scala3-compiler-bootstrapped/Test/runMain dotty.tools.dotc.semanticdb.SemanticdbTests"
```

To update expect files:
```bash
sbt "scala3-compiler-bootstrapped/Test/runMain dotty.tools.dotc.semanticdb.updateExpect"
```

Sources: [compiler/test/dotty/tools/dotc/semanticdb/SemanticdbTests.scala:54-153](), [tests/semanticdb/metac.expect:1-286]()

## IDE Integration

SemanticDB files enable IDE features without re-running the compiler:

**Navigation**: "Go to definition" and "find references" use symbol occurrences to link identifiers across files. The symbol names provide unique identifiers that work across compilation units. For details, see [Language Server and Presentation Compiler](#7.4).

**Hover Information**: Symbol signatures and documentation are extracted from `SymbolInformation` entries. For details, see [Language Server and Presentation Compiler](#7.4).

**Code Completion**: Type signatures in `ClassSignature` and `MethodSignature` provide member lists and parameter information. For details, see [Language Server and Presentation Compiler](#7.4).

**Workspace Symbols**: The full symbol table enables project-wide symbol search.

**Synthetic Expansion**: The `synthetics` list shows implicit conversions, inferred type arguments, and other compiler insertions.

**Diagnostics Integration**: Warnings and errors are attached to specific source positions and can be displayed inline.

The SemanticDB format is language-agnostic and used by multiple tools:
- **Metals**: Scala language server for VS Code, Vim, Emacs, etc.
- **Scalafix**: Refactoring and linting tool
- **Scalameta**: Metaprogramming toolkit

Sources: [compiler/src/dotty/tools/dotc/semanticdb/ExtractSemanticDB.scala:35-38]()

## TASTy Reflection and Inspection

TASTy files (`.tasty`) are the serialized typed abstract syntax trees of Scala 3 programs. They serve as the primary interchange format for separate compilation and enable powerful reflection and inspection capabilities for external tools.

For details, see [TASTy Reflection and Inspection](#7.2).

## REPL

The Read-Eval-Print Loop (REPL) provides an interactive environment for executing Scala code. It leverages the compiler's internal APIs for parsing, type checking, and code generation to provide immediate feedback.

For details, see [REPL](#7.3).

## Language Server and Presentation Compiler

The Language Server Protocol (LSP) implementation for Scala 3, `DottyLanguageServer`, provides rich IDE features such as code completion, hover information, go-to-definition, and refactoring. It relies on an `InteractiveDriver` (also known as the presentation compiler) for incremental compilation and semantic analysis of source files.

For details, see [Language Server and Presentation Compiler](#7.4).

---

