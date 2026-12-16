<!-- source: DeepWiki mcp.deepwiki.com · repo scala/scala3 · page 4 Transformations · fetched 2026-11-17 -->

# Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/dotty/tools/dotc/Compiler.scala](compiler/src/dotty/tools/dotc/Compiler.scala)
- [compiler/src/dotty/tools/dotc/Run.scala](compiler/src/dotty/tools/dotc/Run.scala)
- [compiler/src/dotty/tools/dotc/ast/TreeMapWithImplicits.scala](compiler/src/dotty/tools/dotc/ast/TreeMapWithImplicits.scala)
- [compiler/src/dotty/tools/dotc/core/CompilationUnitInfo.scala](compiler/src/dotty/tools/dotc/core/CompilationUnitInfo.scala)
- [compiler/src/dotty/tools/dotc/core/NameKinds.scala](compiler/src/dotty/tools/dotc/core/NameKinds.scala)
- [compiler/src/dotty/tools/dotc/core/NameOps.scala](compiler/src/dotty/tools/dotc/core/NameOps.scala)
- [compiler/src/dotty/tools/dotc/core/NameTags.scala](compiler/src/dotty/tools/dotc/core/NameTags.scala)
- [compiler/src/dotty/tools/dotc/core/Names.scala](compiler/src/dotty/tools/dotc/core/Names.scala)
- [compiler/src/dotty/tools/dotc/core/Phases.scala](compiler/src/dotty/tools/dotc/core/Phases.scala)
- [compiler/src/dotty/tools/dotc/core/Scopes.scala](compiler/src/dotty/tools/dotc/core/Scopes.scala)
- [compiler/src/dotty/tools/dotc/core/Signature.scala](compiler/src/dotty/tools/dotc/core/Signature.scala)
- [compiler/src/dotty/tools/dotc/core/SymbolLoaders.scala](compiler/src/dotty/tools/dotc/core/SymbolLoaders.scala)
- [compiler/src/dotty/tools/dotc/core/TastyInfo.scala](compiler/src/dotty/tools/dotc/core/TastyInfo.scala)
- [compiler/src/dotty/tools/dotc/core/TypeErasure.scala](compiler/src/dotty/tools/dotc/core/TypeErasure.scala)
- [compiler/src/dotty/tools/dotc/core/classfile/ClassfileParser.scala](compiler/src/dotty/tools/dotc/core/classfile/ClassfileParser.scala)
- [compiler/src/dotty/tools/dotc/core/tasty/NameBuffer.scala](compiler/src/dotty/tools/dotc/core/tasty/NameBuffer.scala)
- [compiler/src/dotty/tools/dotc/core/tasty/TastyUnpickler.scala](compiler/src/dotty/tools/dotc/core/tasty/TastyUnpickler.scala)
- [compiler/src/dotty/tools/dotc/transform/CapturedVars.scala](compiler/src/dotty/tools/dotc/transform/CapturedVars.scala)
- [compiler/src/dotty/tools/dotc/transform/CheckUnused.scala](compiler/src/dotty/tools/dotc/transform/CheckUnused.scala)
- [compiler/src/dotty/tools/dotc/transform/CollectNullableFields.scala](compiler/src/dotty/tools/dotc/transform/CollectNullableFields.scala)
- [compiler/src/dotty/tools/dotc/transform/Dependencies.scala](compiler/src/dotty/tools/dotc/transform/Dependencies.scala)
- [compiler/src/dotty/tools/dotc/transform/Erasure.scala](compiler/src/dotty/tools/dotc/transform/Erasure.scala)
- [compiler/src/dotty/tools/dotc/transform/ExtensionMethods.scala](compiler/src/dotty/tools/dotc/transform/ExtensionMethods.scala)
- [compiler/src/dotty/tools/dotc/transform/FirstTransform.scala](compiler/src/dotty/tools/dotc/transform/FirstTransform.scala)
- [compiler/src/dotty/tools/dotc/transform/Flatten.scala](compiler/src/dotty/tools/dotc/transform/Flatten.scala)
- [compiler/src/dotty/tools/dotc/transform/Getters.scala](compiler/src/dotty/tools/dotc/transform/Getters.scala)
- [compiler/src/dotty/tools/dotc/transform/LambdaLift.scala](compiler/src/dotty/tools/dotc/transform/LambdaLift.scala)
- [compiler/src/dotty/tools/dotc/transform/LazyVals.scala](compiler/src/dotty/tools/dotc/transform/LazyVals.scala)
- [compiler/src/dotty/tools/dotc/transform/MacroTransform.scala](compiler/src/dotty/tools/dotc/transform/MacroTransform.scala)
- [compiler/src/dotty/tools/dotc/transform/MegaPhase.scala](compiler/src/dotty/tools/dotc/transform/MegaPhase.scala)
- [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala](compiler/src/dotty/tools/dotc/transform/TreeChecker.scala)
- [compiler/src/dotty/tools/dotc/transform/ValueClasses.scala](compiler/src/dotty/tools/dotc/transform/ValueClasses.scala)
- [compiler/test/dotty/tools/dotc/core/tasty/TastyHeaderUnpicklerTest.scala](compiler/test/dotty/tools/dotc/core/tasty/TastyHeaderUnpicklerTest.scala)
- [docs/_docs/internals/overall-structure.md](docs/_docs/internals/overall-structure.md)
- [library/src/scala/runtime/LazyVals.scala](library/src/scala/runtime/LazyVals.scala)
- [tasty/src/dotty/tools/tasty/TastyHeaderUnpickler.scala](tasty/src/dotty/tools/tasty/TastyHeaderUnpickler.scala)
- [tasty/test/dotty/tools/tasty/TastyVersionFormatTest.scala](tasty/test/dotty/tools/tasty/TastyVersionFormatTest.scala)
- [tests/neg-macros/i23008.check](tests/neg-macros/i23008.check)
- [tests/neg-macros/i23008/Macro_1.scala](tests/neg-macros/i23008/Macro_1.scala)
- [tests/neg-macros/i23008/Test_2.scala](tests/neg-macros/i23008/Test_2.scala)
- [tests/neg/t1672b.scala](tests/neg/t1672b.scala)
- [tests/pos/i14707.scala](tests/pos/i14707.scala)
- [tests/pos/i21931.scala](tests/pos/i21931.scala)
- [tests/pos/i22470.scala](tests/pos/i22470.scala)
- [tests/pos/i25943.scala](tests/pos/i25943.scala)
- [tests/pos/i3000.scala](tests/pos/i3000.scala)
- [tests/printing/transformed/lazy-vals-legacy.check](tests/printing/transformed/lazy-vals-legacy.check)
- [tests/printing/transformed/lazy-vals-new.check](tests/printing/transformed/lazy-vals-new.check)
- [tests/run-macros/i24006/Eval.scala](tests/run-macros/i24006/Eval.scala)
- [tests/run-macros/i24006/Test.scala](tests/run-macros/i24006/Test.scala)
- [tests/run/i13862.scala](tests/run/i13862.scala)
- [tests/run/i16806.check](tests/run/i16806.check)
- [tests/run/i16806.scala](tests/run/i16806.scala)
- [tests/run/i1692.scala](tests/run/i1692.scala)
- [tests/run/i1692b.scala](tests/run/i1692b.scala)
- [tests/run/i19224.scala](tests/run/i19224.scala)
- [tests/run/i20856.check](tests/run/i20856.check)
- [tests/run/i20856.scala](tests/run/i20856.scala)
- [tests/run/i23305.scala](tests/run/i23305.scala)
- [tests/run/i25943.scala](tests/run/i25943.scala)
- [tests/warn/i15503e.scala](tests/warn/i15503e.scala)
- [tests/warn/i15503f.scala](tests/warn/i15503f.scala)
- [tests/warn/i22742.scala](tests/warn/i22742.scala)
- [tests/warn/i22969.scala](tests/warn/i22969.scala)
- [tests/warn/i23349.scala](tests/warn/i23349.scala)
- [tests/warn/i23494.scala](tests/warn/i23494.scala)
- [tests/warn/unused-params.scala](tests/warn/unused-params.scala)

</details>



Transformations are a series of compiler phases that progressively lower high-level Scala constructs into simpler, JVM-compatible forms. This process occurs after type checking and before bytecode generation, effectively bridging the gap between Scala's rich type system and the flatter execution model of the target platform.

## Transformation Architecture

The Scala 3 compiler utilizes a modular architecture designed to minimize tree traversals and maximize performance through phase fusion.

```mermaid
graph TD
  subgraph "Phase Composition"
    [Compiler] -- "phases" --> [MegaPhase]
    [MegaPhase] -- "fuses" --> [MiniPhase_1]
    [MegaPhase] -- "fuses" --> [MiniPhase_2]
    [MegaPhase] -- "fuses" --> [MiniPhase_N]
  end

  subgraph "Code Entities"
    [Compiler.scala] --> [Phases.scala]
    [Phases.scala] --> [MegaPhase.scala]
    [MegaPhase.scala] --> [MiniPhase]
  end

  style [Compiler.scala] stroke-dasharray: 5 5
  style [Phases.scala] stroke-dasharray: 5 5
  style [MegaPhase.scala] stroke-dasharray: 5 5
```
Sources: [compiler/src/dotty/tools/dotc/Compiler.scala:29-30](), [compiler/src/dotty/tools/dotc/core/Phases.scala:74-131](), [compiler/src/dotty/tools/dotc/transform/MegaPhase.scala:1-20]()

### MegaPhase and MiniPhase
The `MegaPhase` system allows multiple `MiniPhase` instances to be grouped together into a single tree traversal. Each `MiniPhase` provides specialized `transformXxx` methods (e.g., `transformIdent`, `transformApply`) to handle specific AST nodes.

- **MiniPhase**: A granular transformation targeting specific constructs. For example, `CheckUnused` is a `MiniPhase` that identifies unused imports and definitions [compiler/src/dotty/tools/dotc/transform/CheckUnused.scala:33-35]().
- **MegaPhase**: An orchestrator that fuses compatible `MiniPhase` instances. Compatibility is determined by requirements like `runsAfter` [compiler/src/dotty/tools/dotc/core/Phases.scala:103-111]().

## Transformation Pipeline Overview

The transformation process is divided into several logical groups, defined in the `Compiler` class.

```mermaid
flowchart LR
  subgraph "Pipeline Stages"
    direction LR
    Pickler["Pickler Phases"] --> Trans["Transform Phases"] --> Backend["Backend Phases"]
  end

  subgraph "Logic Groups"
    Trans --> Inlining["4.1 Inlining & Staging"]
    Trans --> PatMat["4.2 Pattern Matching"]
    Trans --> Erasure["4.3 Type Erasure"]
    Trans --> Lifting["4.4 Lambda Lifting"]
    Trans --> Control["4.5 Control Flow"]
    Trans --> Others["4.6 Other Transforms"]
  end
```
Sources: [compiler/src/dotty/tools/dotc/Compiler.scala:29-30](), [compiler/src/dotty/tools/dotc/Compiler.scala:60-110]()

### [Inlining and Staging](#4.1)
Handles the expansion of `@inline` methods and the infrastructure for multi-level compilation (macros). This includes `Inliner`, `BetaReduce` for closure applications, and `PickleQuotes` for runtime data structures.
For details, see [Inlining and Staging](#4.1).
Sources: [compiler/src/dotty/tools/dotc/Compiler.scala:52-56](), [compiler/src/dotty/tools/dotc/Compiler.scala:68-69]()

### [Pattern Match Transformation](#4.2)
The `PatternMatcher` phase converts high-level `match` expressions into optimized decision trees, utilizing `if` or `switch` statements. This stage also handles `ExpandSAMs` (Single Abstract Method closures) and `ElimRepeated` (varargs).
For details, see [Pattern Match Transformation](#4.2).
Sources: [compiler/src/dotty/tools/dotc/Compiler.scala:70-71](), [compiler/src/dotty/tools/dotc/Compiler.scala:84-84]()

### [Erasure](#4.3)
The `Erasure` phase maps Scala's type system to the JVM model. It erases generics, handles value class boxing via `ErasedValueType`, and generates bridge methods to maintain binary compatibility.
For details, see [Erasure](#4.3).
Sources: [compiler/src/dotty/tools/dotc/transform/Erasure.scala:41-52](), [compiler/src/dotty/tools/dotc/core/TypeErasure.scala:77-112]()

### [Lambda Lifting](#4.4)
Closure conversion is performed here. Nested functions are lifted to class scope, and free variables are captured as proxy parameters. This group also includes `ExplicitOuter` for managing inner class access to outer instances.
For details, see [Lambda Lifting](#4.4).
Sources: [compiler/src/dotty/tools/dotc/Compiler.scala:93-93](), [compiler/src/dotty/tools/dotc/Compiler.scala:114-114]()

### [Lazy Vals and Control Flow](#4.5)
Implements thread-safe and thread-unsafe `LazyVals`. It also optimizes control flow constructs, such as `DropBreaks` for `boundary/break` and `TailRec` for tail-recursive functions.
For details, see [Lazy Vals and Control Flow](#4.5).
Sources: [compiler/src/dotty/tools/dotc/Compiler.scala:96-96](), [compiler/src/dotty/tools/dotc/Compiler.scala:106-106]()

### [Other Transformations](#4.6)
Covers a wide range of cleanup and optimization phases including `ExtensionMethods`, `Getters` (replacing fields with accessors), `InterceptedMethods` (special handling for `==`), and initialization checking via `init.Checker`.
For details, see [Other Transformations](#4.6).
Sources: [compiler/src/dotty/tools/dotc/Compiler.scala:74-76](), [compiler/src/dotty/tools/dotc/Compiler.scala:102-103]()

## Verification and Checking
To ensure the integrity of transformations, the `TreeChecker` phase (enabled via `-Ycheck`) re-types the AST after specified phases to verify that invariants are maintained and that symbols remain consistent.
Sources: [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:29-38](), [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:89-98]()

---

