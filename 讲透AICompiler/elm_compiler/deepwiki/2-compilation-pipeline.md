<!-- source: DeepWiki mcp.deepwiki.com · repo elm/compiler · page 2 Compilation Pipeline · fetched 2026-11-17 -->

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/Generate/JavaScript.hs](compiler/src/Generate/JavaScript.hs)
- [compiler/src/Generate/JavaScript/Builder.hs](compiler/src/Generate/JavaScript/Builder.hs)
- [compiler/src/Generate/JavaScript/Expression.hs](compiler/src/Generate/JavaScript/Expression.hs)
- [compiler/src/Generate/JavaScript/Name.hs](compiler/src/Generate/JavaScript/Name.hs)
- [compiler/src/Parse/Declaration.hs](compiler/src/Parse/Declaration.hs)
- [compiler/src/Parse/Expression.hs](compiler/src/Parse/Expression.hs)
- [compiler/src/Parse/Keyword.hs](compiler/src/Parse/Keyword.hs)
- [compiler/src/Parse/Module.hs](compiler/src/Parse/Module.hs)
- [compiler/src/Parse/Number.hs](compiler/src/Parse/Number.hs)
- [compiler/src/Parse/Shader.hs](compiler/src/Parse/Shader.hs)
- [compiler/src/Parse/Space.hs](compiler/src/Parse/Space.hs)
- [compiler/src/Parse/Symbol.hs](compiler/src/Parse/Symbol.hs)
- [compiler/src/Parse/Type.hs](compiler/src/Parse/Type.hs)
- [compiler/src/Reporting/Doc.hs](compiler/src/Reporting/Doc.hs)
- [compiler/src/Reporting/Error/Canonicalize.hs](compiler/src/Reporting/Error/Canonicalize.hs)
- [compiler/src/Reporting/Error/Docs.hs](compiler/src/Reporting/Error/Docs.hs)
- [compiler/src/Reporting/Error/Main.hs](compiler/src/Reporting/Error/Main.hs)
- [compiler/src/Reporting/Error/Pattern.hs](compiler/src/Reporting/Error/Pattern.hs)
- [compiler/src/Reporting/Error/Syntax.hs](compiler/src/Reporting/Error/Syntax.hs)
- [compiler/src/Reporting/Error/Type.hs](compiler/src/Reporting/Error/Type.hs)
- [compiler/src/Reporting/Render/Code.hs](compiler/src/Reporting/Render/Code.hs)
- [compiler/src/Reporting/Render/Type.hs](compiler/src/Reporting/Render/Type.hs)
- [compiler/src/Reporting/Warning.hs](compiler/src/Reporting/Warning.hs)
- [hints/comparing-custom-types.md](hints/comparing-custom-types.md)
- [hints/comparing-records.md](hints/comparing-records.md)

</details>



This document provides a comprehensive overview of the Elm compiler's compilation pipeline, explaining how Elm source code is transformed into JavaScript. The compilation pipeline represents the core transformation process that occurs when running `elm make`, converting your Elm code into optimized JavaScript that runs in the browser.

For information about the build system and package management, see [Build and Package Management](#3).

## Pipeline Overview

The Elm compiler follows a traditional compilation pipeline architecture with several distinct phases that transform the source code incrementally.

```mermaid
flowchart LR
    subgraph "Compilation Pipeline"
        A["Parsing"] --> B["Canonicalization"]
        B --> C["Type Checking"]
        C --> D["Optimization"]
        D --> E["JavaScript Generation"]
    end
    
    F["Elm Source Code (.elm)"] --> A
    E --> G["JavaScript Output (.js)"]
    
    H["Error Reporting"] -.-> A
    H -.-> B
    H -.-> C
    H -.-> D
    H -.-> E
```

Sources: [compiler/src/Parse/Module.hs:34-38](). [compiler/src/Generate/JavaScript.hs:43-53]().

Each phase of the pipeline has a specific responsibility:

1. **Parsing**: Converts Elm source code text into an abstract syntax tree (AST)
2. **Canonicalization**: Resolves imports, variable references, and module names
3. **Type Checking**: Verifies types and builds a typed AST
4. **Optimization**: Performs various optimizations on the typed AST
5. **JavaScript Generation**: Converts the optimized AST into JavaScript code

## Parsing

The parsing phase is responsible for converting Elm source code text into an abstract syntax tree (AST) that represents the structure of the program.

```mermaid
flowchart TD
    A["elm source code"] --> B["Parse.Module.fromByteString"]
    B --> C["chompModule"]
    C --> D["chompHeader"]
    C --> E["chompImports"]
    C --> F["chompInfixes"]
    C --> G["chompDecls"]
    
    H["Parse.Expression.expression"] --> I["term"]
    I --> J["variable/string/number/list/etc."]
    
    K["Parse/Pattern/Type"] -.-> C
    
    C --> L["AST.Source.Module"]
```

Sources: [compiler/src/Parse/Module.hs:34-106](). [compiler/src/Parse/Expression.hs:31-45]().

The parsing process begins with `Parse.Module.fromByteString`, which takes raw source code and applies `chompModule` to parse the entire module. This includes:

- Module header (module name, exposing list)
- Imports
- Infix operators (for kernel modules)
- Declarations (types, type aliases, values, ports)

Expressions are parsed using `Parse.Expression.expression`, which handles:

- Let expressions
- If expressions
- Case expressions
- Functions
- Lists, records, and tuples
- Operators and function application

The parser uses a custom monad defined in `Parse.Primitives` that provides error reporting and context tracking capabilities.

### Handling Special Syntax

The parser has specialized components for different language constructs:

| Construct | Handler Module | Responsibilities |
|-----------|---------------|------------------|
| Types | Parse.Type | Type expressions, type variables |
| Patterns | Parse.Pattern | Pattern matching syntax |
| Strings | Parse.String | String literals, character literals |
| Shaders | Parse.Shader | WebGL shader syntax |
| Spaces/Comments | Parse.Space | Whitespace, comments, layout |

Sources: [compiler/src/Parse/Declaration.hs:40-48](). [compiler/src/Parse/Shader.hs:31-38](). [compiler/src/Parse/Space.hs:40-110]().

## Canonicalization

Canonicalization is the process of resolving names and references across modules, ensuring that all identifiers are fully qualified.

```mermaid
flowchart LR
    A["AST.Source.Module"] --> B["Canonicalizer"]
    B --> C["Resolve Imports"]
    C --> D["Resolve Variables"]
    D --> E["Resolve Types"]
    E --> F["Check Completeness"]
    F --> G["AST.Canonical.Module"]
    
    H["Reporting.Error.Canonicalize"] -.-> B
```

Sources: [compiler/src/Reporting/Error/Canonicalize.hs:40-78]().

During canonicalization, the compiler:

1. Resolves imported module names
2. Links variable references to their definitions
3. Resolves type references 
4. Verifies that all exported names exist
5. Checks for name conflicts and other issues

Canonicalization errors include:

- Ambiguous references to names imported from multiple modules
- Missing variable or type references
- Bad arity in constructors or type declarations
- Duplicate declarations
- Recursive definitions

The output is a `Canonical` version of the AST where all references are fully resolved and qualified with their module path.

## Type Checking

Type checking verifies that the program follows Elm's type system rules and annotates the AST with type information.

```mermaid
flowchart TD
    A["AST.Canonical.Module"] --> B["Type Checker"]
    B --> C["Infer Types"]
    C --> D["Unify Types"]
    D --> E["Check Annotations"]
    E --> F["Typed AST"]
    
    G["Reporting.Error.Type"] -.-> B
    H["Type.Error"] -.-> B
```

Sources: [compiler/src/Reporting/Error/Type.hs:43-164](). [compiler/src/Reporting/Error/Type.hs:169-812]().

Type checking involves:

1. **Type Inference**: Determining types for expressions without explicit annotations
2. **Type Unification**: Ensuring that types are compatible when combined
3. **Annotation Checking**: Verifying that explicit type annotations match inferred types

Type checking errors include:

- Type mismatches (expecting one type but got another)
- Infinite types (recursive type definitions)
- Missing field access
- Incorrect function application
- Bad pattern matches

The type checker uses a constraint-based approach to infer types and can provide detailed error messages when types don't match.

## JavaScript Generation

The final phase converts the optimized Elm AST into JavaScript code that can run in browsers.

```mermaid
flowchart LR
    A["Optimized AST"] --> B["Generate.JavaScript.generate"]
    B --> C["Add Main Functions"]
    C --> D["Process Global Graph"]
    D --> E["Generate JS Expressions"]
    E --> F["JavaScript Output"]
    
    G["Generate.JavaScript.Expression"] -.-> E
    H["Generate.JavaScript.Functions"] -.-> D
    I["Generate.JavaScript.Builder"] -.-> F
```

Sources: [compiler/src/Generate/JavaScript.hs:43-53](). [compiler/src/Generate/JavaScript/Expression.hs:44-197]().

JavaScript generation includes:

1. **Graph Processing**: Walking through the optimized dependency graph
2. **Expression Generation**: Converting Elm expressions to JavaScript 
3. **Function Generation**: Handling function definitions and applications
4. **Module Export**: Creating the module exports structure

### Key JavaScript Generation Functions

| Function | Purpose |
|----------|---------|
| `generate` | Main entry point, generates complete JavaScript output |
| `generateForRepl` | Special generator for REPL environments |
| `generateCtor` | Generates JavaScript for type constructors |
| `generateTailDef` | Handles tail-call optimization |
| `generateMain` | Creates the main entry point for an Elm application |

Sources: [compiler/src/Generate/JavaScript.hs:43-53](). [compiler/src/Generate/JavaScript/Expression.hs:264-326]().

The JavaScript generation process can run in two modes:

1. **Dev Mode**: Includes more debugging information and extra runtime checks
2. **Production Mode**: Generates more optimized and compact code

### JavaScript Expression Generation

```mermaid
flowchart TD
    A["Opt.Expr"] --> B["Generate.JavaScript.Expression.generate"]
    B --> C{Expression Type}
    
    C -->|"Literal"| D["Generate JS Literal"]
    C -->|"Variable"| E["Generate JS Reference"]
    C -->|"List/Record/Tuple"| F["Generate JS Data Structure"]
    C -->|"Function"| G["Generate JS Function"]
    C -->|"Call"| H["Generate JS Function Call"]
    C -->|"If/Case"| I["Generate JS Control Flow"]
    
    J["Generate.JavaScript.Builder"] -.-> D & E & F & G & H & I
    K["JS Output"] <-- L["JS.Builder"] --- D & E & F & G & H & I
```

Sources: [compiler/src/Generate/JavaScript/Expression.hs:50-198](). [compiler/src/Generate/JavaScript/Builder.hs:133-342]().

The `Generate.JavaScript.Expression` module is responsible for converting Elm expressions into equivalent JavaScript. It handles:

- Literals (strings, numbers, booleans)
- Data structures (lists, records, tuples)
- Functions and function calls
- Control flow (if/else, case expressions)
- Special cases for core libraries and built-in operations

The `Generate.JavaScript.Builder` module then takes these representations and produces the final JavaScript code as a ByteString.

## UTF-8 Handling

The Elm compiler carefully handles UTF-8 throughout the compilation pipeline to ensure proper character encoding.

```mermaid
flowchart LR
    A["Elm Source (UTF-8)"] --> B["Parse.Primitives"]
    B --> C["UTF-8 Decoding"]
    C --> D["Internal AST"]
    D --> E["Generate.JavaScript"]
    E --> F["UTF-8 Encoding"]
    F --> G["JavaScript (UTF-8)"]
```

Sources: [compiler/src/Generate/JavaScript/Expression.hs:65-66](). [compiler/src/Parse/Primitives.hs]().

The compiler handles UTF-8 in several key areas:

1. **Parsing**: UTF-8 byte sequences are properly decoded during parsing
2. **Names**: Identifiers are stored and manipulated as UTF-8
3. **String Literals**: String content is preserved in UTF-8
4. **JavaScript Generation**: Proper escaping of non-ASCII characters in generated JavaScript

## Error Reporting System Integration

The compilation pipeline integrates with a sophisticated error reporting system that provides detailed, context-aware error messages at each stage.

```mermaid
flowchart TD
    A["Compilation Pipeline"] --> B{Error Type}
    
    B -->|"Syntax Error"| C["Reporting.Error.Syntax"]
    B -->|"Type Error"| D["Reporting.Error.Type"]
    B -->|"Canonicalize Error"| E["Reporting.Error.Canonicalize"]
    B -->|"Pattern Error"| F["Reporting.Error.Pattern"]
    
    C & D & E & F --> G["Reporting.Render.Code"]
    G --> H["Code Snippets"]
    
    I["Reporting.Doc"] -.-> C & D & E & F
    J["Reporting.Report"] -.-> C & D & E & F
```

Sources: [compiler/src/Reporting/Error/Syntax.hs:66-622](). [compiler/src/Reporting/Error/Type.hs:169-186](). [compiler/src/Reporting/Render/Code.hs:50-62]().

Error reporting features include:

1. **Contextualized Errors**: Errors include the relevant source code context
2. **Helpful Suggestions**: Many errors suggest fixes or alternative approaches
3. **Color-Coded Output**: Terminal output uses colors to highlight important parts
4. **Location Information**: Precise file, line, and column information

Each stage of the pipeline generates its own specialized error types, but they all feed into the common reporting infrastructure to provide a consistent user experience.

## Performance Considerations

The compilation pipeline includes several optimizations to ensure good performance:

1. **Incremental Compilation**: Only recompiles what's necessary
2. **Caching**: Caches intermediate results where possible
3. **Optimized Data Structures**: Uses efficient internal representations
4. **Parallel Processing**: Some operations can be performed in parallel

Sources: [compiler/src/Generate/JavaScript.hs:61-75]().

In development mode, the compiler includes warnings about performance:

```
console.warn('Compiled in DEV mode. Follow the advice at https://elm-lang.org/optimize for better performance and smaller assets.');
```

In production mode (`elm make --optimize`), additional optimizations are applied to generate smaller and faster JavaScript code.

---

