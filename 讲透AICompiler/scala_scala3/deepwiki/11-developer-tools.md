<!-- source: DeepWiki mcp.deepwiki.com · repo scala/scala3 · page 11 Developer Tools · fetched 2026-11-17 -->

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/dotty/tools/dotc/Compiler.scala](compiler/src/dotty/tools/dotc/Compiler.scala)
- [compiler/src/dotty/tools/dotc/Run.scala](compiler/src/dotty/tools/dotc/Run.scala)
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
- [compiler/src/dotty/tools/dotc/transform/CheckUnused.scala](compiler/src/dotty/tools/dotc/transform/CheckUnused.scala)
- [compiler/src/dotty/tools/dotc/transform/Erasure.scala](compiler/src/dotty/tools/dotc/transform/Erasure.scala)
- [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala](compiler/src/dotty/tools/dotc/transform/TreeChecker.scala)
- [compiler/test/dotty/tools/dotc/core/tasty/TastyHeaderUnpicklerTest.scala](compiler/test/dotty/tools/dotc/core/tasty/TastyHeaderUnpicklerTest.scala)
- [docs/_assets/css/frontpage.css](docs/_assets/css/frontpage.css)
- [docs/_layouts/main.html](docs/_layouts/main.html)
- [docs/_layouts/static-site-main.html](docs/_layouts/static-site-main.html)
- [project/DocumentationWebsite.scala](project/DocumentationWebsite.scala)
- [scaladoc-js/common/src/code-snippets/CodeSnippets.scala](scaladoc-js/common/src/code-snippets/CodeSnippets.scala)
- [scaladoc-js/contributors/css/content-contributors.css](scaladoc-js/contributors/css/content-contributors.css)
- [scaladoc-js/contributors/src/Main.scala](scaladoc-js/contributors/src/Main.scala)
- [scaladoc-js/main/src/Main.scala](scaladoc-js/main/src/Main.scala)
- [scaladoc-js/main/src/versions-dropdown/DropdownHandler.scala](scaladoc-js/main/src/versions-dropdown/DropdownHandler.scala)
- [scaladoc-testcases/docs/_layouts/static-site-main.html](scaladoc-testcases/docs/_layouts/static-site-main.html)
- [scaladoc-testcases/src/tests/hugetype.scala](scaladoc-testcases/src/tests/hugetype.scala)
- [scaladoc/resources/dotty_res/images/inkuire.svg](scaladoc/resources/dotty_res/images/inkuire.svg)
- [scaladoc/resources/dotty_res/scripts/common/utils.js](scaladoc/resources/dotty_res/scripts/common/utils.js)
- [scaladoc/resources/dotty_res/scripts/components/FilterGroup.js](scaladoc/resources/dotty_res/scripts/components/FilterGroup.js)
- [scaladoc/resources/dotty_res/scripts/components/Input.js](scaladoc/resources/dotty_res/scripts/components/Input.js)
- [scaladoc/resources/dotty_res/scripts/ux.js](scaladoc/resources/dotty_res/scripts/ux.js)
- [scaladoc/resources/dotty_res/styles/scalastyle.css](scaladoc/resources/dotty_res/styles/scalastyle.css)
- [scaladoc/resources/dotty_res/styles/theme/color-tokens.css](scaladoc/resources/dotty_res/styles/theme/color-tokens.css)
- [scaladoc/resources/dotty_res/styles/theme/colors.css](scaladoc/resources/dotty_res/styles/theme/colors.css)
- [scaladoc/resources/dotty_res/styles/theme/components/api-filters.css](scaladoc/resources/dotty_res/styles/theme/components/api-filters.css)
- [scaladoc/resources/dotty_res/styles/theme/components/api-member.css](scaladoc/resources/dotty_res/styles/theme/components/api-member.css)
- [scaladoc/resources/dotty_res/styles/theme/components/attributes.css](scaladoc/resources/dotty_res/styles/theme/components/attributes.css)
- [scaladoc/resources/dotty_res/styles/theme/components/button/icon-button.css](scaladoc/resources/dotty_res/styles/theme/components/button/icon-button.css)
- [scaladoc/resources/dotty_res/styles/theme/components/button/label-only-button.css](scaladoc/resources/dotty_res/styles/theme/components/button/label-only-button.css)
- [scaladoc/resources/dotty_res/styles/theme/components/button/text-button.css](scaladoc/resources/dotty_res/styles/theme/components/button/text-button.css)
- [scaladoc/resources/dotty_res/styles/theme/components/code-snippet.css](scaladoc/resources/dotty_res/styles/theme/components/code-snippet.css)
- [scaladoc/resources/dotty_res/styles/theme/components/diagram.css](scaladoc/resources/dotty_res/styles/theme/components/diagram.css)
- [scaladoc/resources/dotty_res/styles/theme/components/dropdown-menu.css](scaladoc/resources/dotty_res/styles/theme/components/dropdown-menu.css)
- [scaladoc/resources/dotty_res/styles/theme/components/navigation-item.css](scaladoc/resources/dotty_res/styles/theme/components/navigation-item.css)
- [scaladoc/resources/dotty_res/styles/theme/components/pill.css](scaladoc/resources/dotty_res/styles/theme/components/pill.css)
- [scaladoc/resources/dotty_res/styles/theme/components/subtypes.css](scaladoc/resources/dotty_res/styles/theme/components/subtypes.css)
- [scaladoc/resources/dotty_res/styles/theme/components/supertypes.css](scaladoc/resources/dotty_res/styles/theme/components/supertypes.css)
- [scaladoc/resources/dotty_res/styles/theme/components/switcher.css](scaladoc/resources/dotty_res/styles/theme/components/switcher.css)
- [scaladoc/resources/dotty_res/styles/theme/components/table-of-content.css](scaladoc/resources/dotty_res/styles/theme/components/table-of-content.css)
- [scaladoc/resources/dotty_res/styles/theme/layout/arrowNavigation.css](scaladoc/resources/dotty_res/styles/theme/layout/arrowNavigation.css)
- [scaladoc/resources/dotty_res/styles/theme/layout/container.css](scaladoc/resources/dotty_res/styles/theme/layout/container.css)
- [scaladoc/resources/dotty_res/styles/theme/layout/content.css](scaladoc/resources/dotty_res/styles/theme/layout/content.css)
- [scaladoc/resources/dotty_res/styles/theme/layout/floatingButton.css](scaladoc/resources/dotty_res/styles/theme/layout/floatingButton.css)
- [scaladoc/resources/dotty_res/styles/theme/layout/footer.css](scaladoc/resources/dotty_res/styles/theme/layout/footer.css)
- [scaladoc/resources/dotty_res/styles/theme/layout/header.css](scaladoc/resources/dotty_res/styles/theme/layout/header.css)
- [scaladoc/resources/dotty_res/styles/theme/layout/leftMenu.css](scaladoc/resources/dotty_res/styles/theme/layout/leftMenu.css)
- [scaladoc/resources/dotty_res/styles/theme/layout/mobileMenu.css](scaladoc/resources/dotty_res/styles/theme/layout/mobileMenu.css)
- [scaladoc/resources/dotty_res/styles/theme/layout/sideMenu.css](scaladoc/resources/dotty_res/styles/theme/layout/sideMenu.css)
- [scaladoc/resources/dotty_res/styles/theme/typography.css](scaladoc/resources/dotty_res/styles/theme/typography.css)
- [scaladoc/src/dotty/tools/scaladoc/renderers/DotDiagramBuilder.scala](scaladoc/src/dotty/tools/scaladoc/renderers/DotDiagramBuilder.scala)
- [scaladoc/src/dotty/tools/scaladoc/renderers/HtmlRenderer.scala](scaladoc/src/dotty/tools/scaladoc/renderers/HtmlRenderer.scala)
- [scaladoc/src/dotty/tools/scaladoc/renderers/MemberRenderer.scala](scaladoc/src/dotty/tools/scaladoc/renderers/MemberRenderer.scala)
- [scaladoc/src/dotty/tools/scaladoc/renderers/Resources.scala](scaladoc/src/dotty/tools/scaladoc/renderers/Resources.scala)
- [scaladoc/src/dotty/tools/scaladoc/tasty/comments/markdown/SnippetRenderer.scala](scaladoc/src/dotty/tools/scaladoc/tasty/comments/markdown/SnippetRenderer.scala)
- [scaladoc/src/dotty/tools/scaladoc/tasty/comments/markdown/SnippetRenderingExtension.scala](scaladoc/src/dotty/tools/scaladoc/tasty/comments/markdown/SnippetRenderingExtension.scala)
- [scaladoc/src/dotty/tools/scaladoc/transformers/InheritanceInformationTransformer.scala](scaladoc/src/dotty/tools/scaladoc/transformers/InheritanceInformationTransformer.scala)
- [tasty/src/dotty/tools/tasty/TastyHeaderUnpickler.scala](tasty/src/dotty/tools/tasty/TastyHeaderUnpickler.scala)
- [tasty/test/dotty/tools/tasty/TastyVersionFormatTest.scala](tasty/test/dotty/tools/tasty/TastyVersionFormatTest.scala)
- [tests/neg-macros/i23008.check](tests/neg-macros/i23008.check)
- [tests/neg-macros/i23008/Macro_1.scala](tests/neg-macros/i23008/Macro_1.scala)
- [tests/neg-macros/i23008/Test_2.scala](tests/neg-macros/i23008/Test_2.scala)
- [tests/run-macros/i24006/Eval.scala](tests/run-macros/i24006/Eval.scala)
- [tests/run-macros/i24006/Test.scala](tests/run-macros/i24006/Test.scala)
- [tests/run/i13862.scala](tests/run/i13862.scala)
- [tests/warn/i15503e.scala](tests/warn/i15503e.scala)
- [tests/warn/i15503f.scala](tests/warn/i15503f.scala)
- [tests/warn/i19913.check](tests/warn/i19913.check)
- [tests/warn/i19913.scala](tests/warn/i19913.scala)
- [tests/warn/i22742.scala](tests/warn/i22742.scala)
- [tests/warn/i22969.scala](tests/warn/i22969.scala)
- [tests/warn/i23349.scala](tests/warn/i23349.scala)
- [tests/warn/i23494.scala](tests/warn/i23494.scala)
- [tests/warn/unused-params.scala](tests/warn/unused-params.scala)

</details>



This page documents internal compiler development tools and debugging capabilities available for Scala 3 compiler developers. These tools assist with compiler development, debugging compilation issues, validating AST correctness, and testing compiler behavior.

For information about the phase system architecture, see [Phase Architecture](#11.1). For tree validation mechanisms, see [Tree Validation](#11.2). For debug testing infrastructure, see [Debug Testing](#11.3). For the Scaladoc documentation generator, see [Scaladoc](#11.4). For benchmarking infrastructure, see [Benchmarking](#11.5).

## Overview

The Scala 3 compiler provides several categories of developer tools:

- **Compiler debug flags**: Command-line options to enable debugging output and validation.
- **Tree validation**: The `TreeChecker` phase validates AST invariants after each phase.
- **Testing infrastructure**: The Vulpix framework for parallel compilation testing.
- **Documentation generation**: Scaladoc for generating documentation from TASTy and source.
- **Benchmarking**: JMH-based infrastructure for performance analysis.

## Compiler Debug Flags

The compiler exposes debug capabilities through three main categories of settings, organized by prefix letter.

### Y Settings (Fork/Private)

Fork settings (prefixed with `-Y`) provide low-level debugging and internal compiler controls. These are defined in `ScalaSettings.scala`.

```mermaid
graph TB
    subgraph "Y Settings Categories"
        Debug["Debug Output<br/>-Ydebug, -Ydebug-trace"]
        Check["Validation<br/>-Ycheck, -YcheckMods"]
        Log["Logging<br/>-Ylog, -YlogClasspath"]
        Phase["Phase Control<br/>-Yskip, -YstopAfter"]
        Stats["Statistics<br/>-YdetailedStats"]
    end
    
    Debug --> Ydebug["-Ydebug: Increase debugging output"]
    Debug --> YdebugTrace["-Ydebug-trace: Trace core operations"]
    
    Check --> Ycheck["-Ycheck: Run TreeChecker after phases"]
    Check --> YcheckMods["-Ycheck-mods: Check symbol/tree modifiers"]
    
    Log --> Ylog["-Ylog: Log operations during phases"]
    
    Phase --> Yskip["-Yskip: Skip specified phases"]
    Phase --> YstopAfter["-Ystop-after: Stop after phase"]
    
    Stats --> YdetailedStats["-Ydetailed-stats: Show internal stats"]
```

**Key Y Settings:**

| Setting | Purpose |
|---------|---------|
| `-Ydebug` | Enable verbose debugging output |
| `-Ydebug-trace` | Trace core operations like subtyping |
| `-Ycheck:<phases>` | Run `TreeChecker` after specified phases [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:29-38]() |
| `-Ylog:<phases>` | Log operations during phases |
| `-Ystop-after:<phase>` | Stop compilation after a specific phase [compiler/src/dotty/tools/dotc/Compiler.scala:29-31]() |

### X Settings (Advanced)

Advanced settings (prefixed with `-X`) provide features for debugging and development that are more stable than Y settings.

**Key X Settings:**

| Setting | Purpose |
|---------|---------|
| `-Xprint-types` | Print tree types in debug output |
| `-Xprint-diff` | Show only changed parts of trees between prints |
| `-Xcheck-macros` | Check macro generated code invariants |
| `-Xdump-classes` | Dump generated bytecode to files |

### V Settings (Verbose)

Verbose settings (prefixed with `-V`) control compiler output verbosity.

| Setting | Purpose |
|---------|---------|
| `-Vprint:<phases>` | Print AST after specified phases |
| `-Vphases` | List all compiler phases and their ordering [compiler/src/dotty/tools/dotc/Compiler.scala:29-115]() |
| `-Vprofile` | Show metrics for sources (lines, tokens, complexity) |

## Tree Validation with TreeChecker

The `TreeChecker` phase validates AST invariants after each compilation phase. It is enabled with the `-Ycheck` flag and runs by re-typing the entire tree to verify correctness.

### TreeChecker Architecture

```mermaid
graph TB
    subgraph "Tree Validation Pipeline"
        Run["TreeChecker.run"]
        Check["TreeChecker.check"]
        Retype["Checker.typedExpr"]
    end

    subgraph "Internal Checks"
        Owner["Check Owner Invariants"]
        Companion["Check Companion Links"]
        Sig["Check Signature Stability"]
        NewWrap["Check New node wrapping"]
    end

    Run --> Check
    Check --> Retype
    Check --> Owner
    Check --> Companion
    Check --> Sig
    Check --> NewWrap

    Owner -- "assert(sym.owner == ctx.owner)" --> [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:31-38]()
    Companion -- "checkCompanion(symd)" --> [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:56-64]()
    Sig -- "assert(sig == initial.sig)" --> [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:89-97]()
    NewWrap -- "assertSelectWrapsNew" --> [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:141-156]()
```

**Key Validation Checks:**

1. **Type Consistency**: Retypes each tree node and compares computed type with the existing type [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:128-136]().
2. **Signature Stability**: Ensures that signatures used to disambiguate overloads stay stable until erasure [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:89-97]().
3. **Companion Integrity**: Verifies that companion links between classes and modules are preserved [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:56-64]().
4. **Structural Rules**: Enforces that `New` nodes must be wrapped in a `Select` of the constructor [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:141-156]().

For details, see [Tree Validation](#11.2).

## Testing Infrastructure

The compiler uses a robust testing framework (Vulpix) to ensure correctness across transformations and backends.

### Compiler Test Categories

Tests are typically organized into directories that imply expected behavior:
- `pos/`: Code that should compile successfully.
- `neg/`: Code that should fail compilation (often validated against `.check` files).
- `run/`: Code that should compile and execute correctly.

### Checkfile Validation
The `CheckUnused` phase and other diagnostic phases use `.check` files to verify that warnings and errors are reported correctly at specific source positions [compiler/src/dotty/tools/dotc/transform/CheckUnused.scala:54-57]().

For details, see [Debug Testing](#11.3).

## Scaladoc

Scaladoc is the documentation generator for Scala 3. It leverages the compiler's frontend and TASTy unpickling to generate comprehensive documentation, including static sites.

### Scaladoc Components

```mermaid
graph LR
    subgraph "Scaladoc Engine"
        Parser["TastyParser"]
        Renderer["HtmlRenderer"]
        MemberR["MemberRenderer"]
    end

    subgraph "Features"
        Search["Inkuire (Type-based search)"]
        Snippets["Snippet Checking"]
        Static["Static Site Generation"]
    end

    Parser -- "Extracts info from TASTy" --> MemberR
    MemberR -- "Renders signatures" --> Renderer
    Renderer -- "Produces HTML" --> [scaladoc/src/dotty/tools/scaladoc/renderers/HtmlRenderer.scala:9-48]()
```

Key files include:
- `HtmlRenderer.scala`: Handles the high-level HTML page structure [scaladoc/src/dotty/tools/scaladoc/renderers/HtmlRenderer.scala:9-48]().
- `MemberRenderer.scala`: Renders individual members, including deprecations and experimental status [scaladoc/src/dotty/tools/scaladoc/renderers/MemberRenderer.scala:75-101]().
- `ux.js`: Provides the frontend interactivity for the generated documentation [scaladoc/resources/dotty_res/scripts/ux.js:180-201]().

For details, see [Scaladoc](#11.4).

## Benchmarking

The compiler includes a JMH-based benchmarking suite to track performance and prevent regressions. This infrastructure supports benchmarking the compiler itself, the standard library, and specific features like implicits or tuples.

For details, see [Benchmarking](#11.5).

## Phase Architecture Overview

The compiler's transformation pipeline is organized into a list of phases [compiler/src/dotty/tools/dotc/Compiler.scala:29-30](). This includes:
- **Frontend Phases**: Parser, Typer, and initial checks [compiler/src/dotty/tools/dotc/Compiler.scala:33-46]().
- **Pickler Phases**: TASTy generation and Inlining [compiler/src/dotty/tools/dotc/Compiler.scala:49-57]().
- **Transform Phases**: Progressive lowering of the AST, including `Erasure`, `PatternMatcher`, and `LambdaLifting` [compiler/src/dotty/tools/dotc/Compiler.scala:60-112]().
- **Backend Phases**: Bytecode generation via `GenBCode` [compiler/src/dotty/tools/dotc/Compiler.scala:114-115]().

For details, see [Phase Architecture](#11.1).

Sources:
- [compiler/src/dotty/tools/dotc/Compiler.scala:29-115]()
- [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:29-156]()
- [compiler/src/dotty/tools/dotc/transform/CheckUnused.scala:31-57]()
- [scaladoc/src/dotty/tools/scaladoc/renderers/HtmlRenderer.scala:9-132]()
- [scaladoc/src/dotty/tools/scaladoc/renderers/MemberRenderer.scala:13-101]()
- [scaladoc/resources/dotty_res/scripts/ux.js:180-201]()

---

