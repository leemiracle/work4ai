# Page: Overview of Apache Groovy

# Overview of Apache Groovy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/groovy-build/SKILL.md](.agents/skills/groovy-build/SKILL.md)
- [.agents/skills/groovy-fix-workflow/SKILL.md](.agents/skills/groovy-fix-workflow/SKILL.md)
- [.agents/skills/groovy-internals/SKILL.md](.agents/skills/groovy-internals/SKILL.md)
- [.agents/skills/groovy-jira/SKILL.md](.agents/skills/groovy-jira/SKILL.md)
- [.agents/skills/groovy-jira/jira-issue.sh](.agents/skills/groovy-jira/jira-issue.sh)
- [.agents/skills/groovy-jira/jira-search.sh](.agents/skills/groovy-jira/jira-search.sh)
- [.agents/skills/groovy-reassess/SKILL.md](.agents/skills/groovy-reassess/SKILL.md)
- [.agents/skills/groovy-reassess/dashboard.groovy](.agents/skills/groovy-reassess/dashboard.groovy)
- [.agents/skills/groovy-reproducer/SKILL.md](.agents/skills/groovy-reproducer/SKILL.md)
- [.agents/skills/groovy-reproducer/safety-prescreen.sh](.agents/skills/groovy-reproducer/safety-prescreen.sh)
- [.agents/skills/groovy-skills/SKILL.md](.agents/skills/groovy-skills/SKILL.md)
- [.agents/skills/groovy-tests/SKILL.md](.agents/skills/groovy-tests/SKILL.md)
- [.agents/skills/groovy-triage/SKILL.md](.agents/skills/groovy-triage/SKILL.md)
- [.agents/skills/groovysh/SKILL.md](.agents/skills/groovysh/SKILL.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.adoc](README.adoc)
- [config/codenarc/codenarc.groovy](config/codenarc/codenarc.groovy)
- [settings.gradle](settings.gradle)
- [src/main/java/groovy/transform/DefaultsMode.java](src/main/java/groovy/transform/DefaultsMode.java)
- [src/main/java/groovy/transform/Monadic.java](src/main/java/groovy/transform/Monadic.java)
- [src/main/java/groovy/transform/TupleConstructor.java](src/main/java/groovy/transform/TupleConstructor.java)
- [src/main/java/org/apache/groovy/runtime/Comprehensions.java](src/main/java/org/apache/groovy/runtime/Comprehensions.java)
- [src/main/java/org/apache/groovy/runtime/MonadicCarrierRegistry.java](src/main/java/org/apache/groovy/runtime/MonadicCarrierRegistry.java)
- [src/spec/doc/core-async-await.adoc](src/spec/doc/core-async-await.adoc)
- [src/spec/doc/core-closures.adoc](src/spec/doc/core-closures.adoc)
- [src/spec/doc/core-differences-java.adoc](src/spec/doc/core-differences-java.adoc)
- [src/spec/doc/core-object-orientation.adoc](src/spec/doc/core-object-orientation.adoc)
- [src/spec/doc/core-operators.adoc](src/spec/doc/core-operators.adoc)
- [src/spec/doc/core-parallel-collections.adoc](src/spec/doc/core-parallel-collections.adoc)
- [src/spec/doc/core-semantics.adoc](src/spec/doc/core-semantics.adoc)
- [src/spec/doc/core-syntax.adoc](src/spec/doc/core-syntax.adoc)
- [src/spec/test/ClassTest.groovy](src/spec/test/ClassTest.groovy)
- [src/spec/test/ClosuresSpecTest.groovy](src/spec/test/ClosuresSpecTest.groovy)
- [src/spec/test/DifferencesFromJavaTest.groovy](src/spec/test/DifferencesFromJavaTest.groovy)
- [src/spec/test/OperatorsTest.groovy](src/spec/test/OperatorsTest.groovy)
- [src/spec/test/PrimitiveTest.groovy](src/spec/test/PrimitiveTest.groovy)
- [src/spec/test/SaferScriptingASTTransformsTest.groovy](src/spec/test/SaferScriptingASTTransformsTest.groovy)
- [src/spec/test/SemanticsTest.groovy](src/spec/test/SemanticsTest.groovy)
- [src/spec/test/SyntaxTest.groovy](src/spec/test/SyntaxTest.groovy)
- [src/spec/test/objectorientation/MethodsTest.groovy](src/spec/test/objectorientation/MethodsTest.groovy)
- [src/spec/test/typing/TypeCheckingHintsTest.groovy](src/spec/test/typing/TypeCheckingHintsTest.groovy)
- [src/spec/test/typing/TypeCheckingJavaTest.java](src/spec/test/typing/TypeCheckingJavaTest.java)
- [src/spec/test/typing/TypeCheckingTest.groovy](src/spec/test/typing/TypeCheckingTest.groovy)
- [src/test-resources/META-INF/groovy/org.codehaus.groovy.runtime.ExtensionModule](src/test-resources/META-INF/groovy/org.codehaus.groovy.runtime.ExtensionModule)
- [src/test-resources/core/SafeChainOperator.groovy](src/test-resources/core/SafeChainOperator.groovy)
- [src/test/groovy/bugs/Groovy8002.groovy](src/test/groovy/bugs/Groovy8002.groovy)
- [subprojects/groovy-binary/src/spec/doc/index.adoc](subprojects/groovy-binary/src/spec/doc/index.adoc)
- [subprojects/groovy-datetime/build.gradle](subprojects/groovy-datetime/build.gradle)
- [subprojects/groovy-dateutil/build.gradle](subprojects/groovy-dateutil/build.gradle)
- [subprojects/groovy-groovysh/AGENTS.md](subprojects/groovy-groovysh/AGENTS.md)
- [subprojects/groovy-macro-library/build.gradle](subprojects/groovy-macro-library/build.gradle)
- [subprojects/groovy-macro-library/src/spec/test/MonadicComprehensionsSpecTest.groovy](subprojects/groovy-macro-library/src/spec/test/MonadicComprehensionsSpecTest.groovy)
- [subprojects/groovy-macro-library/src/test/groovy/fj/F.groovy](subprojects/groovy-macro-library/src/test/groovy/fj/F.groovy)
- [subprojects/groovy-macro-library/src/test/groovy/fj/data/Option.groovy](subprojects/groovy-macro-library/src/test/groovy/fj/data/Option.groovy)
- [subprojects/groovy-macro/build.gradle](subprojects/groovy-macro/build.gradle)

</details>



Apache Groovy is a powerful, optionally typed, and dynamic programming language for the Java Virtual Machine (JVM). It combines features inspired from dynamic languages such as Python, Ruby, and Smalltalk while maintaining seamless Java compatibility. Groovy aims to boost developer productivity through concise, expressive syntax, advanced meta-programming capabilities, and flexible typing options.

This page provides a technical introduction to Groovy’s core features, design philosophy, general architecture, and repository layout. More detailed documentation on individual components can be found in dedicated child pages.

---

## Core Architecture

Groovy is architected around a compilation pipeline that transforms Groovy source code into JVM bytecode, integrating features that cover both dynamic and static typing, meta-programming, and domain-specific language (DSL) support.

```mermaid
flowchart TB
    subgraph "Language Core"
        direction TB
        Syntax["Syntax & Semantics"]
        Parsing["Parsing\n(ANTLR4 Lexer and Parser)"]
        AST["AST (Abstract Syntax Tree)\n(ClassNode, MethodNode, etc.)"]
        TypeChecking["Static Type Checking\n(StaticTypeCheckingVisitor)"]
        ASTTransformations["AST Transformations\n(e.g. @Immutable, @ToString)"]
        BytecodeGen["Bytecode Generation\n(AsmClassGenerator)"]
        MetaProgramming["Meta-Programming\n(MetaClassImpl, DefaultGroovyMethods)"]
    end

    Syntax --> Parsing
    Parsing --> AST
    AST --> ASTTransformations
    ASTTransformations --> TypeChecking
    TypeChecking --> BytecodeGen
    AST --> MetaProgramming
```

- **Syntax & Semantics**: Groovy's syntax extends Java with optional typing, closures, and syntactic sugar to reduce boilerplate.
- **Parsing**: The language uses ANTLR4 generated lexers and parsers to parse source code into an Abstract Syntax Tree (AST).
- **AST**: This tree represents code constructs as objects such as `ClassNode`, `MethodNode`, and `Expression` nodes.
- **Static Type Checking**: An optional compile-time phase implemented by `StaticTypeCheckingVisitor` that verifies type correctness.
- **AST Transformations**: Compilation phases that modify the AST to generate code at compile time, such as for immutable classes or traits.
- **Bytecode Generation**: Using ASM (AsmClassGenerator), Groovy generates JVM bytecode from the transformed and checked AST.
- **Meta-Programming**: Groovy supports runtime meta-class manipulation to enable dynamic method dispatch and property handling.

Sources: [src/spec/doc/core-syntax.adoc:28-33](), [src/spec/doc/core-semantics.adoc:34-36]().

---

## Compilation Pipeline

Groovy source code is processed through a multi-stage compilation pipeline from text to JVM class files:

```mermaid
flowchart LR
    SourceCode["Source Code (.groovy)"] --> Parser["ANTLR4 Lexer and Parser"]
    Parser --> AstBuilder["AST Builder"]
    AstBuilder --> AST["Abstract Syntax Tree (AST)"]
    AST --> AstTransforms["AST Transformations (@Immutable, @Trait, etc.)"]
    AstTransforms --> TypeChecker["Static Type Checking (@TypeChecked)"]
    TypeChecker --> Verifier["Compilation Verifier"]
    Verifier --> BytecodeGenerator["ASM Bytecode Generation"]
    BytecodeGenerator --> ClassFiles["Class files (.class)"]
```

- The **Parser** converts Groovy text into an AST.
- **AST Transformations** apply compile-time code modifications based on annotations or language features.
- The **Static Type Checker** enforces types if enabled.
- The **Verifier** ensures code correctness and prepares AST for bytecode.
- The **Bytecode Generator** produces optimized JVM bytecode files.

This pipeline supports both the dynamic execution model and optional static compilation modes of Groovy.

Sources: [src/main/java/org/codehaus/groovy/classgen/ClassCompletionVerifier.java:83-91](), [settings.gradle:19-107]().

---

## Key Language Features

### Flexible and Optional Typing

Groovy supports both dynamic and static typing, empowering developers to choose their preferred style.

| Typing Mode               | Description                                           | Example                                           |
|---------------------------|-------------------------------------------------------|-------------------------------------------------|
| **Dynamic Typing**        | Use `def` to declare variables; type checked at runtime | `def x = 5`                                      |
| **Static Typing**         | Use explicit types and `@TypeChecked` annotation for compile-time checks | `@TypeChecked class Calc { int sum(int a, int b) { a + b } }` |

- Supports all Java primitive and reference types.
- Works with Java generics for compile-time type safety.
- Allows type coercion and duck typing patterns.

Sources: [src/spec/doc/core-object-orientation.adoc:28-43](), [src/spec/test/typing/TypeCheckingTest.groovy:46-65]().

---

### Syntax and Semantics

Groovy's syntax builds on Java with many conveniences:

| Feature                    | Description                                                    |
|----------------------------|----------------------------------------------------------------|
| Optional semicolons        | Semicolons are optional to terminate statements                 |
| Optional parentheses       | Parentheses can be omitted in method calls with arguments       |
| Optional return keyword    | The last expression in a method is returned automatically       |
| Default public visibility  | Classes & methods without a modifier are `public` by default    |
| Power assertions           | Detailed assertion failures with expression evaluation          |
| Multiple string literal forms | Single, double, triple quotes, slashy, dollar slashy strings with interpolation |
| Shebang lines support      | Scripts can start with a `#!` for shell integration             |

This expressive syntax reduces boilerplate and increases readability while preserving Java familiarity.

Sources: [src/spec/doc/core-syntax.adoc:105-116](), [src/spec/doc/core-semantics.adoc:885-958]().

---

### String Handling

Groovy provides multiple ways to handle strings with interpolation and multiline support:

| String Form          | Syntax Examples             | Interpolation | Multi-line |
|----------------------|----------------------------|---------------|------------|
| Single-quoted        | `'hello'`                  | No            | No         |
| Double-quoted        | `"hello $name"`            | Yes           | No         |
| Triple single-quoted | `'''multi\nline'''`         | No            | Yes        |
| Triple double-quoted | `"""multi\nline $name"""`   | Yes           | Yes        |
| Slashy               | `/regex or string/`         | Yes           | Yes        |
| Dollar Slashy        | `$/complex string/$`        | Yes           | Yes        |

String interpolation uses `${...}` syntax to embed expressions evaluated at runtime.

Sources: [src/spec/doc/core-syntax.adoc:256-672](), [src/spec/test/SyntaxTest.groovy:257-272]().

---

### Operators

Groovy supports an extensive set of operators that are internally implemented as method calls to enable operator overloading.

| Category      | Operators                                                |
|---------------|----------------------------------------------------------|
| Arithmetic    | `+`, `-`, `*`, `/`, `%`, `**`                            |
| Relational   | `==`, `!=`, `<`, `<=`, `>`, `>=`, `===`, `!==`           |
| Logical       | `&&`, `||`, `!`                                          |
| Bitwise      | `&`, `|`, `^`, `~`, `<<`, `>>`, `>>>`                   |
| Assignment   | `=`, `+=`, `-=`, `*=`, `/=`, `%=`, `**=`                 |
| Special      | `?.` (safe navigation), `?:` (Elvis operator), `*.` (spread), etc.|

Operator precedence and short-circuiting behavior closely mimic Java.

Sources: [src/spec/doc/core-operators.adoc:28-33](), [src/spec/test/OperatorsTest.groovy:30-102]().

---

### Object-Oriented Programming

Groovy extends Java's OOP model with ease-of-use improvements and dynamic capabilities:

- Fields automatically gain getter/setter properties if no modifiers are supplied.
- Supports traditional classes, inner classes, anonymous classes, and traits for multiple inheritance-like behavior.
- Constructors can use named parameters via maps.
- A powerful trait system supports code reuse beyond classical inheritance.
- Runtime meta-programming enables dynamic method/property injection at the object level.

Example class snippet:

```groovy
class Person {
    String name    // generates getter/setter automatically
    int age

    String greet() {
        "Hello, $name!"
    }
}
```

Sources: [src/spec/doc/core-object-orientation.adoc:127-142](), [src/spec/test/ClassTest.groovy:64-82]().

---

### Closures

Closures in Groovy are first-class code blocks with lexical scoping and delegation capabilities:

- Defined with `{ parameters -> statements }`
- Support implicit parameter `it` when only one parameter exists
- Can be coerced into functional interfaces or SAM types
- Widely used for iteration, callbacks, and DSL authoring

Example:

```groovy
def square = { x -> x * x }
assert square(5) == 25
```

Closures underpin many language features and APIs.

Sources: [src/spec/doc/core-closures.adoc:22-45](), [src/spec/test/ClosuresSpecTest.groovy:24-28]().

---

### Meta-Programming

Groovy enables extensive meta-programming both at runtime and compile time:

- **MetaClass System**: Each Groovy object has a `MetaClass` (`MetaClassImpl`) which intercepts calls dynamically.
- **ExpandoMetaClass**: Allows adding methods/properties dynamically to classes.
- **DefaultGroovyMethods (DGM)**: A collection of extension methods added to Java classes at runtime to enrich them.
- **AST Transformations**: Modify code structure and generate methods at compile time.

The dynamic dispatch mechanism allows methods and properties to be added, intercepted, or changed transparently.

Sources: [src/spec/doc/core-semantics.adoc:638-843]().

---

### AST Transformations

Groovy uses compile-time AST transformations to automatically generate or alter code:

| Transformation   | Purpose                                  |
|------------------|------------------------------------------|
| `@ToString`      | Generates a `toString()` method          |
| `@EqualsAndHashCode` | Adds `equals()` and `hashCode()`      |
| `@Immutable`     | Makes objects immutable                   |
| `@Canonical`     | Combines common transforms                |
| `@Delegate`      | Implements delegation                      |
| `@Trait`         | Implements trait-based multiple inheritance |

These are internally implemented as visitors on the AST during compilation phases.

Sources: [build.gradle:68-74]().

---

## Module Structure and Repository Layout

The Groovy repository consists of multiple subprojects, each responsible for a module or functional area:

```mermaid
flowchart TB
    Core["groovy-core\n(Core Language)"]
    XML["groovy-xml\n(XML Processing)"]
    JSON["groovy-json\n(JSON Handling)"]
    SQL["groovy-sql\n(Database Access)"]
    GINQ["groovy-ginq\n(Query Language)"]
    Templates["groovy-templates\n(Template Engines)"]
    CLI["groovy-cli-picocli\n(Command-line Tools)"]
    Console["groovy-console\n(Swing Console)"]
    Test["groovy-test\n(Testing Infrastructure)"]
    Macro["groovy-macro\n(AST Macro System)"]
    MacroLib["groovy-macro-library\n(Macro Utilities)"]
    Other["Various Other Modules\n(Logging, Date Utils, Grape, etc.)"]

    Core --> XML
    Core --> JSON
    Core --> SQL
    Core --> GINQ
    Core --> Templates
    Core --> CLI
    Core --> Console
    Core --> Test
    Core --> Macro
    Core --> MacroLib
    Core --> Other
```

Each subproject is located under `subprojects/<module-name>`, facilitating independent builds and clear separation of concerns within the ecosystem.

Sources: [settings.gradle:45-101]().

---

## Build System

Apache Groovy uses Gradle as its primary build tool, with a multi-project setup:

- The root `settings.gradle` includes over 40 subprojects covering all language modules and tools.
- Build scripts are configured to ensure compatibility with JDK 17+.
- Dependency management includes strict verification of artifacts and secure signing.
- The build produces distributions, runs comprehensive testing suites, and enforces binary compatibility.

The Gradle wrapper (`gradlew`) ensures consistent build environments across platforms.

Sources: [settings.gradle:19-107](), [CONTRIBUTING.md:17-113]().

---

## The Groovy Truth

A core concept in Groovy is the "Groovy Truth," enabling implicit boolean evaluation:

- Non-null references and non-empty collections evaluate to `true`
- Numbers are `true` if non-zero
- Empty strings evaluate to `false`
- Custom classes can define `asBoolean()` for truthiness behavior

This approach simplifies conditionals by allowing flexible expression evaluations without explicit boolean conversions.

Sources: [src/spec/doc/core-semantics.adoc:960-1034]().

---

## Summary

Apache Groovy enriches the JVM ecosystem by adding dynamic features, modern language constructs, and powerful meta-programming on top of Java's solid foundation. It allows gradual migration between dynamic and static paradigms, supports concise and expressive syntax, and provides rich DSL and scripting capabilities.

The language's architecture reflects modular, extensible design with a robust compilation pipeline and meta-object protocol. Its ecosystem includes tooling, libraries, and frameworks leveraged in many domains including build automation (Gradle), testing, and web applications.

Groovy remains a highly productive language choice for both scripting and large-scale JVM development projects.

---

Sources: [README.adoc:22-144](), [settings.gradle:19-107](), [src/spec/doc/core-syntax.adoc:28-116](), [src/spec/doc/core-semantics.adoc:34-36,638-843,960-1034](), [src/spec/doc/core-operators.adoc:28-33](), [src/spec/doc/core-object-orientation.adoc:28-142](), [src/spec/test/OperatorsTest.groovy:30-102](), [src/spec/test/SyntaxTest.groovy:28-272](), [src/spec/test/typing/TypeCheckingTest.groovy:46-65](), [CONTRIBUTING.md:17-113]()

---

# Page: Core Language Processing

# Core Language Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/antlr/GroovyLexer.g4](src/antlr/GroovyLexer.g4)
- [src/antlr/GroovyParser.g4](src/antlr/GroovyParser.g4)
- [src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java](src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java)
- [src/main/java/org/codehaus/groovy/ast/MultipleAssignmentMetadata.java](src/main/java/org/codehaus/groovy/ast/MultipleAssignmentMetadata.java)
- [src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java](src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java)
- [src/main/java/org/codehaus/groovy/classgen/ExtendedVerifier.java](src/main/java/org/codehaus/groovy/classgen/ExtendedVerifier.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/AssertionWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/AssertionWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionHelper.java](src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionHelper.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionMultiTypeDispatcher.java](src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionMultiTypeDispatcher.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/BytecodeVariable.java](src/main/java/org/codehaus/groovy/classgen/asm/BytecodeVariable.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/CompileStack.java](src/main/java/org/codehaus/groovy/classgen/asm/CompileStack.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/InvocationWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/InvocationWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/StatementWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/StatementWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/WriterController.java](src/main/java/org/codehaus/groovy/classgen/asm/WriterController.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticInvocationWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticInvocationWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesBinaryExpressionMultiTypeDispatcher.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesBinaryExpressionMultiTypeDispatcher.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesStatementWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesStatementWriter.java)
- [src/main/java/org/codehaus/groovy/control/CompilationUnit.java](src/main/java/org/codehaus/groovy/control/CompilationUnit.java)
- [src/main/java/org/codehaus/groovy/control/CompilerConfiguration.java](src/main/java/org/codehaus/groovy/control/CompilerConfiguration.java)
- [src/main/java/org/codehaus/groovy/control/ResolveVisitor.java](src/main/java/org/codehaus/groovy/control/ResolveVisitor.java)
- [src/main/java/org/codehaus/groovy/runtime/MultipleAssignmentSupport.java](src/main/java/org/codehaus/groovy/runtime/MultipleAssignmentSupport.java)
- [src/main/java/org/codehaus/groovy/tools/javac/JavaAwareCompilationUnit.java](src/main/java/org/codehaus/groovy/tools/javac/JavaAwareCompilationUnit.java)
- [src/main/java/org/codehaus/groovy/tools/javac/JavacJavaCompiler.java](src/main/java/org/codehaus/groovy/tools/javac/JavacJavaCompiler.java)
- [src/main/java/org/codehaus/groovy/tools/javac/MemJavaFileObject.java](src/main/java/org/codehaus/groovy/tools/javac/MemJavaFileObject.java)
- [src/main/java/org/codehaus/groovy/tools/javac/RawJavaFileObject.java](src/main/java/org/codehaus/groovy/tools/javac/RawJavaFileObject.java)
- [src/test/groovy/bugs/Groovy11046.groovy](src/test/groovy/bugs/Groovy11046.groovy)
- [src/test/groovy/bugs/Groovy12062.groovy](src/test/groovy/bugs/Groovy12062.groovy)
- [src/test/groovy/bugs/Groovy7721Bug.groovy](src/test/groovy/bugs/Groovy7721Bug.groovy)
- [src/test/groovy/bugs/Groovy9556.groovy](src/test/groovy/bugs/Groovy9556.groovy)
- [src/test/groovy/bugs/groovy8531/Groovy8531.groovy](src/test/groovy/bugs/groovy8531/Groovy8531.groovy)
- [src/test/groovy/bugs/groovy8531/Reducer.java](src/test/groovy/bugs/groovy8531/Reducer.java)
- [src/test/groovy/gls/statements/MultipleAssignmentDeclarationTest.groovy](src/test/groovy/gls/statements/MultipleAssignmentDeclarationTest.groovy)
- [src/test/groovy/groovy/lang/GroovyClassLoaderTest.groovy](src/test/groovy/groovy/lang/GroovyClassLoaderTest.groovy)
- [src/test/groovy/groovy/transform/stc/STCAssignmentTest.groovy](src/test/groovy/groovy/transform/stc/STCAssignmentTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/CompilerConfigurationTest.java](src/test/groovy/org/codehaus/groovy/control/CompilerConfigurationTest.java)

</details>



This page provides a comprehensive overview of how Apache Groovy processes source code from parsing through to bytecode generation. It outlines the core components and compilation phases that transform Groovy source code into executable JVM bytecode. This high-level summary bridges foundational parsing mechanisms, AST representation, type resolution, static type checking, and bytecode emission.

For in-depth coverage of specific areas, see the child pages:
- [Static Type Checking System](#2.1)
- [AST (Abstract Syntax Tree) Processing](#2.2)
- [Bytecode Generation](#2.3)

---

## Compilation Pipeline Overview

Groovy processes source code through a structured compilation pipeline with multiple sequential phases. Each phase transforms the program representation closer to executable format:

```mermaid
flowchart TB
  subgraph "Compilation Pipeline"
    direction LR
    Source["Source Code (.groovy)"]
    Lexer["Lexical Analysis\n(`GroovyLexer`)"]
    Parser["Syntactic Analysis\n(`GroovyParser`)"]
    ASTBuilder["AST Construction\n(`AstBuilder`)"]
    Resolver["Type Resolution\n(`ResolveVisitor`)"]
    TypeChecker["Static Type Checking\n(if @TypeChecked)"]
    Transformations["AST Transformations"]
    Verifier["Semantic Verification"]
    BytecodeGen["Bytecode Generation\n(`AsmClassGenerator`)"]
    ClassFile["Class Files (.class)"]

    Source --> Lexer --> Parser --> ASTBuilder --> Resolver --> TypeChecker --> Transformations --> Verifier --> BytecodeGen --> ClassFile
  end
```

Central orchestration is managed by the `CompilationUnit` class, which collects source units and applies appropriate compiler phases in sequence. Phase operations (e.g., AST transformations) can be dynamically added during compilation.

Sources: [src/main/java/org/codehaus/groovy/control/CompilationUnit.java:187-232](), [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java:342-445]()

---

## Parsing

Groovy's parser converts raw source code text into structured representations by performing lexical and syntactic analysis, leveraging ANTLR4 technology.

### Lexical Analysis

The lexical phase uses the `GroovyLexer` defined in `GroovyLexer.g4`. It converts characters into tokens, recognizing elements such as keywords, identifiers, operators, and literals. 

Key lexer features include support for:
- GStrings (interpolated string literals)
- Multi-line and slashy strings
- Groovy-specific operators (`?.`, `?:`, `**`)
- Annotation and modifier tokens

The lexer is responsible for preparing token streams that reflect Groovy's dynamic and expressive syntax.

Sources: [src/antlr/GroovyLexer.g4:30-170]()

### Syntactic Analysis

The parser (`GroovyParser.g4`) processes token streams into a parse tree representing the program’s grammatical structure.

Highlights of grammar handling:
- Class, interface, trait, and record declarations
- Method and constructor declarations
- Statement and expression structures including closures and lambdas
- Control flow constructs (if, loops, switch)
- Compatibility with Java syntax and extensions for Groovy language features

Sources: [src/antlr/GroovyParser.g4:97-112](), [src/antlr/GroovyParser.g4:220-236]()

---

## Abstract Syntax Tree (AST)

After parsing, the internal representation is transformed into the Groovy AST by the `AstBuilder` class. The AST forms the backbone for subsequent processing steps.

```mermaid
classDiagram
    class ASTNode {
        +int lineNumber
        +int columnNumber
        +getNodeMetaData()
        +putNodeMetaData()
    }
    
    ASTNode <|-- ClassNode
    ASTNode <|-- MethodNode
    ASTNode <|-- FieldNode
    ASTNode <|-- Expression
    ASTNode <|-- Statement
    
    class ClassNode {
        +String name
        +int modifiers
        +ClassNode superClass
        +ClassNode[] interfaces
        +List~MethodNode~ methods
        +List~FieldNode~ fields
    }
    
    class MethodNode {
        +String name
        +int modifiers
        +ClassNode returnType
        +Parameter[] parameters
        +Statement code
    }
    
    class Expression {
        +ClassNode type
        +transformExpression()
    }
    
    Expression <|-- BinaryExpression
    Expression <|-- MethodCallExpression
    Expression <|-- VariableExpression
    
    class Statement {
        +visit(Visitor)
    }
    
    Statement <|-- BlockStatement
    Statement <|-- IfStatement
    Statement <|-- ForStatement
```

The AST hierarchy represents:
- Declarations: `ClassNode` (classes, traits, interfaces, enums), `MethodNode` (methods, constructors, closures), `FieldNode` (fields and properties)
- Expressions: binary, method call, variable access, etc.
- Statements: blocks, conditionals, loops, try/catch, etc.

Sources: [src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:176-183](), [src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:275-311]()

---

## Type Resolution

Groovy resolves all names and types in the AST using the `ResolveVisitor`. This visitor navigates the AST, resolving class references, variable declarations, generics, imports, and method signatures.

```mermaid
flowchart TB
  subgraph "Type Resolution Process"
    ImportResolver["Import Resolution"] --> ClassResolver["Class Resolution"]
    ClassResolver --> GenericsResolver["Generics Resolution"]
    GenericsResolver --> MethodResolver["Method Resolution"]
    MethodResolver --> FieldResolver["Field Resolution"]
  end
  
  subgraph "Resolution Strategies"
    direction LR
    CurrentScope["Current Scope"] --> OuterScopes["Outer Scopes"]
    OuterScopes --> DefaultImports["Default Imports"]
    DefaultImports --> StarImports["Star Imports"]
    StarImports --> ExplicitImports["Explicit Imports"]
  end
```

This process occurs mainly in two phases:
1. Head resolution — resolving names of classes, interfaces, superclass, and interfaces.
2. Body resolution — resolving members such as fields, methods, annotations, and bodies of methods and closures.

The resolution order favors local declarations, then imports, followed by the classpath.

Sources: [src/main/java/org/codehaus/groovy/control/ResolveVisitor.java:258-261](), [src/main/java/org/codehaus/groovy/control/ResolveVisitor.java:388-436]()

### Generics Handling

Generics resolution is handled using utility classes governing type parameters and placeholders. Groovy supports generic type declarations, bounds, and wildcard parameterization.

```mermaid
flowchart LR
  type["Generic ClassNode"] --> extract["Extract Type Parameters"]
  extract --> resolve["Resolve Type Bounds"]
  resolve --> parameterize["Parameterize Types"]
```

Sources: [src/main/java/org/codehaus/groovy/ast/tools/GenericsUtils.java:159-230](), [src/main/java/org/codehaus/groovy/ast/GenericsType.java:39-188]()

---

## Static Type Checking

Groovy optionally performs static type checking via the `@TypeChecked` annotation, enabling compile-time type verification and improved IDE support.

```mermaid
flowchart TB
  code["@TypeChecked Code"] --> visitor["StaticTypeCheckingVisitor"]
  visitor --> expressions["Expression Type Inference"]
  visitor --> assignments["Assignment Type Checks"]
  visitor --> methods["Method Call Resolution"]
  visitor --> returns["Return Type Verification"]
  
  extensions["Custom Extensions"] -- customize --> visitor
```

The visitor annotates AST nodes with inferred types, checks type compatibility, resolves method signatures statically, and enforces return type correctness.

Sources: [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java:346-445](), [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingSupport.java:180-240]()

---

## Bytecode Generation

The final compilation phase generates JVM bytecode from the processed AST. This is managed by `AsmClassGenerator` with support from many helper classes coordinated through `WriterController`.

```mermaid
flowchart TB
  AST["Processed AST"] --> ClassGen["AsmClassGenerator"]
  ClassGen --> ClassVisitor["ASM ClassVisitor"]
  ClassVisitor --> WriterController
  WriterController --> CallSiteWriter
  WriterController --> InvocationWriter
  WriterController --> BinaryExpressionHelper
  WriterController --> StatementWriter
  WriterController --> OperandStack
  
  ClassVisitor --> Bytecode["JVM Bytecode"]
```

- `CallSiteWriter` generates code for Groovy dynamic call sites.
- `InvocationWriter` manages method and constructor calls.
- `StatementWriter` emits bytecode for language statements.
- `BinaryExpressionHelper` handles binary operator bytecode generation.
- `OperandStack` tracks JVM operand stack state during generation.

Specialized writers exist to optimize bytecode for statically compiled Groovy (`@CompileStatic`), eliminating dynamic dispatch overhead.

Sources: [src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java:234-401](), [src/main/java/org/codehaus/groovy/classgen/asm/WriterController.java:45-147]()

### Static Compilation Optimizations

Specialized classes optimize static compilation bytecode:

- `StaticTypesCallSiteWriter`: Replaces dynamic call sites with direct JVM calls.
- `StaticInvocationWriter`: Optimizes method and constructor calls for direct invocation.
- `StaticTypesBinaryExpressionMultiTypeDispatcher`: Efficient dispatch of binary operations.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java:117-147](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticInvocationWriter.java:106-163]()

---

## Verification

Before bytecode is emitted, the AST undergoes verification to ensure structural and semantic correctness.

- `ClassCompletionVerifier` checks overall class structure.
- `ExtendedVerifier` performs advanced semantic checks.
- `InnerClassCompletionVisitor` verifies completeness of inner classes.

These visitors help catch errors early and guarantee consistency in the generated bytecode.

Sources: [src/main/java/org/codehaus/groovy/classgen/ExtendedVerifier.java:52-169]()

---

## Summary Diagrams Bridging Natural Language Concepts to Code Entities

```mermaid
graph TD
  SourceCode["Groovy Source Code (text)"]
  LexicalAnalysis["Lexical Analysis (`GroovyLexer`)"]
  Parsing["Parsing (`GroovyParser`)"]
  ParseTree["Parse Tree (ANTLR)"]
  ASTBuilding["AST Construction (`AstBuilder`)"]
  AST["Groovy AST (`ASTNode` hierarchy)"]
  TypeResolution["Type Resolution (`ResolveVisitor`)"]
  StaticTypeChecking["Static Type Checking (`StaticTypeCheckingVisitor`)"]
  ASTTransforms["AST Transformations"]
  Verification["AST Verification (`Verifier` classes)"]
  Bytecode["Bytecode Generation (`AsmClassGenerator`)"]
  ClassFile[".class files (JVM Bytecode)"]

  SourceCode --> LexicalAnalysis --> Parsing --> ParseTree --> ASTBuilding --> AST --> TypeResolution --> StaticTypeChecking --> ASTTransforms --> Verification --> Bytecode --> ClassFile
```

```mermaid
graph LR
  AstBuilder["AstBuilder.java (AST construction)"]
  ResolveVisitor["ResolveVisitor.java (Type resolution)"]
  StaticTypeCheckingVisitor["StaticTypeCheckingVisitor.java"]
  AsmClassGenerator["AsmClassGenerator.java (Bytecode generation)"]
  WriterController["WriterController.java"]
  CallSiteWriter["CallSiteWriter.java"]
  InvocationWriter["InvocationWriter.java"]
  StatementWriter["StatementWriter.java"]

  AstBuilder --> ResolveVisitor --> StaticTypeCheckingVisitor --> AsmClassGenerator
  AsmClassGenerator --> WriterController
  WriterController --> CallSiteWriter
  WriterController --> InvocationWriter
  WriterController --> StatementWriter
```

---

## Conclusion

Groovy's core language processing pipeline transforms source code through lexical and syntactic analysis into a rich AST, then resolves types and optionally performs static type checking. Subsequent AST transformations and verification prepare the AST for emission as efficient JVM bytecode, integrating dynamic language features with static compilation where requested.

Understanding this pipeline clarifies how Groovy balances dynamic flexibility and static safety, setting the foundation for extensibility through compile-time code transformations and optimizations.

---

# References to source files

- `src/main/java/org/codehaus/groovy/control/CompilationUnit.java:187-232`  
- `src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java:342-445`  
- `src/antlr/GroovyLexer.g4:30-170`  
- `src/antlr/GroovyParser.g4:97-112`  
- `src/antlr/GroovyParser.g4:220-236`  
- `src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:176-183`  
- `src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:275-311`  
- `src/main/java/org/codehaus/groovy/control/ResolveVisitor.java:258-261`  
- `src/main/java/org/codehaus/groovy/control/ResolveVisitor.java:388-436`  
- `src/main/java/org/codehaus/groovy/ast/tools/GenericsUtils.java:159-230`  
- `src/main/java/org/codehaus/groovy/ast/GenericsType.java:39-188`  
- `src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java:346-445`  
- `src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingSupport.java:180-240`  
- `src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java:234-401`  
- `src/main/java/org/codehaus/groovy/classgen/asm/WriterController.java:45-147`  
- `src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java:117-147`  
- `src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticInvocationWriter.java:106-163`  
- `src/main/java/org/codehaus/groovy/classgen/ExtendedVerifier.java:52-169`

---

# Page: Static Type Checking System

# Static Type Checking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/codehaus/groovy/ast/GenericsType.java](src/main/java/org/codehaus/groovy/ast/GenericsType.java)
- [src/main/java/org/codehaus/groovy/ast/tools/GenericsUtils.java](src/main/java/org/codehaus/groovy/ast/tools/GenericsUtils.java)
- [src/main/java/org/codehaus/groovy/ast/tools/WideningCategories.java](src/main/java/org/codehaus/groovy/ast/tools/WideningCategories.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaClassRegistryImpl.java](src/main/java/org/codehaus/groovy/runtime/metaclass/MetaClassRegistryImpl.java)
- [src/main/java/org/codehaus/groovy/transform/stc/AbstractExtensionMethodCache.java](src/main/java/org/codehaus/groovy/transform/stc/AbstractExtensionMethodCache.java)
- [src/main/java/org/codehaus/groovy/transform/stc/AbstractTypeCheckingExtension.java](src/main/java/org/codehaus/groovy/transform/stc/AbstractTypeCheckingExtension.java)
- [src/main/java/org/codehaus/groovy/transform/stc/DefaultTypeCheckingExtension.java](src/main/java/org/codehaus/groovy/transform/stc/DefaultTypeCheckingExtension.java)
- [src/main/java/org/codehaus/groovy/transform/stc/DelegationMetadata.java](src/main/java/org/codehaus/groovy/transform/stc/DelegationMetadata.java)
- [src/main/java/org/codehaus/groovy/transform/stc/EnumTypeCheckingExtension.java](src/main/java/org/codehaus/groovy/transform/stc/EnumTypeCheckingExtension.java)
- [src/main/java/org/codehaus/groovy/transform/stc/ExtensionMethodCache.java](src/main/java/org/codehaus/groovy/transform/stc/ExtensionMethodCache.java)
- [src/main/java/org/codehaus/groovy/transform/stc/ExtensionMethodNode.java](src/main/java/org/codehaus/groovy/transform/stc/ExtensionMethodNode.java)
- [src/main/java/org/codehaus/groovy/transform/stc/GroovyTypeCheckingExtensionSupport.java](src/main/java/org/codehaus/groovy/transform/stc/GroovyTypeCheckingExtensionSupport.java)
- [src/main/java/org/codehaus/groovy/transform/stc/Receiver.java](src/main/java/org/codehaus/groovy/transform/stc/Receiver.java)
- [src/main/java/org/codehaus/groovy/transform/stc/SecondPassExpression.java](src/main/java/org/codehaus/groovy/transform/stc/SecondPassExpression.java)
- [src/main/java/org/codehaus/groovy/transform/stc/SharedVariableCollector.java](src/main/java/org/codehaus/groovy/transform/stc/SharedVariableCollector.java)
- [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingSupport.java](src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingSupport.java)
- [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java](src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java)
- [src/main/java/org/codehaus/groovy/transform/stc/TraitTypeCheckingExtension.java](src/main/java/org/codehaus/groovy/transform/stc/TraitTypeCheckingExtension.java)
- [src/main/java/org/codehaus/groovy/transform/stc/TypeCheckingContext.java](src/main/java/org/codehaus/groovy/transform/stc/TypeCheckingContext.java)
- [src/main/java/org/codehaus/groovy/transform/stc/TypeCheckingExtension.java](src/main/java/org/codehaus/groovy/transform/stc/TypeCheckingExtension.java)
- [src/main/java/org/codehaus/groovy/transform/stc/UnionTypeClassNode.java](src/main/java/org/codehaus/groovy/transform/stc/UnionTypeClassNode.java)
- [src/spec/doc/_type-checking-extensions.adoc](src/spec/doc/_type-checking-extensions.adoc)
- [src/test/groovy/bugs/Groovy7951Bug.groovy](src/test/groovy/bugs/Groovy7951Bug.groovy)
- [src/test/groovy/bugs/Groovy8444.groovy](src/test/groovy/bugs/Groovy8444.groovy)
- [src/test/groovy/groovy/transform/stc/FieldsAndPropertiesSTCTest.groovy](src/test/groovy/groovy/transform/stc/FieldsAndPropertiesSTCTest.groovy)
- [src/test/groovy/groovy/transform/stc/GenericsSTCTest.groovy](src/test/groovy/groovy/transform/stc/GenericsSTCTest.groovy)
- [src/test/groovy/groovy/transform/stc/LoopsSTCTest.groovy](src/test/groovy/groovy/transform/stc/LoopsSTCTest.groovy)
- [src/test/groovy/groovy/transform/stc/MethodCallsSTCTest.groovy](src/test/groovy/groovy/transform/stc/MethodCallsSTCTest.groovy)
- [src/test/groovy/groovy/transform/stc/ReturnsSTCTest.groovy](src/test/groovy/groovy/transform/stc/ReturnsSTCTest.groovy)
- [src/test/groovy/groovy/transform/stc/TypeInferenceSTCTest.groovy](src/test/groovy/groovy/transform/stc/TypeInferenceSTCTest.groovy)
- [src/test/groovy/org/codehaus/groovy/ast/GenericsTestCase.groovy](src/test/groovy/org/codehaus/groovy/ast/GenericsTestCase.groovy)
- [src/test/groovy/org/codehaus/groovy/transform/stc/SignatureCodecTest.groovy](src/test/groovy/org/codehaus/groovy/transform/stc/SignatureCodecTest.groovy)
- [src/test/groovy/org/codehaus/groovy/transform/stc/UnionTypeClassNodeTest.groovy](src/test/groovy/org/codehaus/groovy/transform/stc/UnionTypeClassNodeTest.groovy)
- [subprojects/groovy-cli-commons/src/main/groovy/groovy/cli/commons/package-info.groovy](subprojects/groovy-cli-commons/src/main/groovy/groovy/cli/commons/package-info.groovy)
- [subprojects/groovy-cli-picocli/src/main/groovy/groovy/cli/picocli/package-info.groovy](subprojects/groovy-cli-picocli/src/main/groovy/groovy/cli/picocli/package-info.groovy)
- [subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/Dates.java](subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/Dates.java)
- [subprojects/groovy-macro-library/src/spec/doc/_monadic-comprehensions.adoc](subprojects/groovy-macro-library/src/spec/doc/_monadic-comprehensions.adoc)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroMethodsCache.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroMethodsCache.java)
- [subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/FormatMethod.groovy](subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/FormatMethod.groovy)
- [subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/FormatStringChecker.groovy](subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/FormatStringChecker.groovy)
- [subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/MonadicChecker.groovy](subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/MonadicChecker.groovy)
- [subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/NullChecker.groovy](subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/NullChecker.groovy)
- [subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/RegexChecker.groovy](subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/RegexChecker.groovy)
- [subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/package-info.groovy](subprojects/groovy-typecheckers/src/main/groovy/groovy/typecheckers/package-info.groovy)
- [subprojects/groovy-typecheckers/src/main/groovy/org/apache/groovy/typecheckers/CheckingVisitor.groovy](subprojects/groovy-typecheckers/src/main/groovy/org/apache/groovy/typecheckers/CheckingVisitor.groovy)
- [subprojects/groovy-typecheckers/src/spec/doc/typecheckers.adoc](subprojects/groovy-typecheckers/src/spec/doc/typecheckers.adoc)
- [subprojects/groovy-typecheckers/src/spec/test/FormatStringCheckerTest.groovy](subprojects/groovy-typecheckers/src/spec/test/FormatStringCheckerTest.groovy)
- [subprojects/groovy-typecheckers/src/spec/test/NullCheckerTest.groovy](subprojects/groovy-typecheckers/src/spec/test/NullCheckerTest.groovy)
- [subprojects/groovy-typecheckers/src/spec/test/RegexCheckerTest.groovy](subprojects/groovy-typecheckers/src/spec/test/RegexCheckerTest.groovy)
- [subprojects/groovy-typecheckers/src/test/groovy/groovy/typecheckers/FormatStringCheckerTest.groovy](subprojects/groovy-typecheckers/src/test/groovy/groovy/typecheckers/FormatStringCheckerTest.groovy)
- [subprojects/groovy-typecheckers/src/test/groovy/groovy/typecheckers/NullCheckerTest.groovy](subprojects/groovy-typecheckers/src/test/groovy/groovy/typecheckers/NullCheckerTest.groovy)
- [subprojects/groovy-typecheckers/src/test/groovy/groovy/typecheckers/RegexCheckerTest.groovy](subprojects/groovy-typecheckers/src/test/groovy/groovy/typecheckers/RegexCheckerTest.groovy)

</details>



This document describes Groovy's static type checking system, which provides compile-time type verification. This feature enables Groovy code to be checked for type correctness during compilation instead of at runtime, catching errors early and improving performance. The system is mainly activated through the `@TypeChecked` and `@CompileStatic` annotations.

For details on AST representation and manipulation before static type checking, see the [AST (Abstract Syntax Tree) Processing](#2.2) page.

---

## Overview

Groovy's static type checking system enables optional compile-time type checks by analyzing the Abstract Syntax Tree (AST) during the semantic analysis phase of the compilation pipeline. It verifies that expressions, method calls, assignments, and control structures respect type consistency rules. The system supports generics, type inference, and advanced type compatibility checks.

The system is structured mainly around:

- `StaticTypeCheckingVisitor`: traverses the Groovy AST to check types.
- `StaticTypeCheckingSupport`: utility methods for type compatibility, generics, and method resolution.
- `GenericsUtils` and `GenericsType`: handle generic type parameterization and compatibility.
- `WideningCategories`: determine type compatibility wrt numeric widening and primitive wrapping.

The static type checking process is extensible via an extension mechanism to support additional type-checking rules or domain-specific logic.

```mermaid
flowchart TB
    subgraph "Static Type Checking System"
        direction TB
        STC["StaticTypeCheckingVisitor"]
        STCS["StaticTypeCheckingSupport"]
        GU["GenericsUtils"]
        WC["WideningCategories"]
        STC --> STCS
        STCS --> GU
        STCS --> WC
    end

    subgraph "Extensions"
        direction TB
        STCE["TypeCheckingExtension"]
        DSTCE["DefaultTypeCheckingExtension"]
        ETCE["EnumTypeCheckingExtension"]
        TTCE["TraitTypeCheckingExtension"]
        DSTCE --> STCE
        ETCE --> DSTCE
        TTCE --> DSTCE
    end

    subgraph "AST Structure"
        direction TB
        CN["ClassNode"]
        MN["MethodNode"]
        GT["GenericsType"]
        Expr["Expressions"]
    end

    STC --> STCE
    STC --> CN
    STC --> MN
    STC --> Expr
    STCS --> GT
```

Sources: [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java:1-430](), [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingSupport.java:19-183]().

---

## Core Components

| Component           | Description                                                                                  | Main Class                            |
|---------------------|----------------------------------------------------------------------------------------------|-------------------------------------|
| Visitor             | Traverses class, method, and statement AST nodes to check types                              | `StaticTypeCheckingVisitor`          |
| Support             | Provides helper methods for type compatibility, method resolution, and generics handling     | `StaticTypeCheckingSupport`          |
| Generics Handler    | Manages generic type parameterization, alignment, and compatibility checking                | `GenericsUtils` and `GenericsType`  |
| Numeric Compatibility| Determines type category and widening for primitive and boxed numeric types                 | `WideningCategories`                 |

### StaticTypeCheckingVisitor

The `StaticTypeCheckingVisitor` is the main driver class, extending `ClassCodeVisitorSupport` to recursively visit the AST nodes. It holds a `TypeCheckingContext` that maintains mutable state during traversal, e.g., current enclosing method or class, type inference info, and delegation metadata.  
The visitor performs type checking for:

- Variable expressions  
- Method call expressions  
- Binary/casting expressions  
- Return statements  
- Control flow constructs (if, loops, switch)

It also dispatches events to registered type checking extensions.

```mermaid
classDiagram
    class StaticTypeCheckingVisitor {
        +TypeCheckingContext context
        +DefaultTypeCheckingExtension extension
        +visit(ClassNode)
        +visitMethod(MethodNode)
        +visitField(FieldNode)
        +visitVariableExpression(VariableExpression)
        +visitBinaryExpression(BinaryExpression)
        +visitMethodCallExpression(MethodCallExpression)
        +checkReturnType(ReturnStatement)
    }

    class TypeCheckingContext {
        +EnclosingClosure enclosingClosure
        +ClassNode enclosingClassNode
        +MethodNode enclosingMethod
        +pushTemporaryTypeInfo()
        +popTemporaryTypeInfo()
    }

    StaticTypeCheckingVisitor --> TypeCheckingContext: uses
```

Sources: [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java:340-430]().

### StaticTypeCheckingSupport

This utility class provides numerous static methods and instance helpers used by `StaticTypeCheckingVisitor` for:

- Checking assignability between types, including primitive wrappers  
- Resolving DGM (DefaultGroovyMethods) and extension methods for a class node  
- Verifying method argument types against parameter types  
- Handling coercion between compatible types  
- Support functions for matching parameterized types and generics checking  

```mermaid
classDiagram
    class StaticTypeCheckingSupport {
        +isAssignableTo(ClassNode, ClassNode)
        +checkCompatibleAssignmentTypes(ClassNode, ClassNode)
        +findDGMMethodsForClassNode(ClassLoader, ClassNode, String)
        +allParametersAndArgumentsMatch(Parameter[], ClassNode[])
        +isOperationInGroup(int)
    }
```

Sources: [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingSupport.java:180-300]().

---

## Type Checking Process

Static type checking is performed by visiting the AST nodes corresponding to the source code and verifying type correctness at each stage. The visitor applies rules for assignments, method calls, binary expressions, branching, and returns.

```mermaid
flowchart TB
    Start["Class annotated with @TypeChecked"] --> ClassVisit["Visit Class Node"]
    ClassVisit --> MethodVisit["Visit Methods"]
    ClassVisit --> FieldVisit["Visit Fields"]
    
    MethodVisit --> StmtVisit["Visit Statements"]
    StmtVisit --> ExprVisit["Visit Expressions"]
    
    ExprVisit --> Variable["Check Variable Types"]
    ExprVisit --> Method["Check Method Calls"]
    ExprVisit --> Binary["Check Binary Operations"]
    ExprVisit --> Return["Check Return Types"]
    
    Method --> MethodSelection["Method Selection"]
    Method --> ArgumentTypes["Check Argument Types"]
    
    Binary --> OperatorResolution["Operator Resolution"]
    Binary --> OperandTypes["Check Operand Types"]
    
    Variable --> Assignment["Check Assignment Types"]
    
    subgraph "Type Checking Logic"
        TypeCompatibility["Type Compatibility"]
        TypeInference["Type Inference"]
        Generics["Generics Handling"]
    end
    
    Assignment --> TypeCompatibility
    ArgumentTypes --> TypeCompatibility
    OperandTypes --> TypeCompatibility
    Return --> TypeCompatibility
    
    TypeCompatibility --> TypeInference
    TypeCompatibility --> Generics
```

---

### Activation Process

Static type checking is activated by applying the `@TypeChecked` annotation on classes or methods:

1. The Groovy compiler during the semantic analysis phase detects the `@TypeChecked` annotation on source elements.

2. A new `StaticTypeCheckingVisitor` instance is created.

3. The system invokes `visit` on the annotated class, recursively processing members and statements.

4. Type errors (e.g., incompatible assignments, method call errors) are collected and reported before bytecode generation.

Users can selectively skip type checking on parts of code using `@TypeChecked(TypeCheckingMode.SKIP)` or disable it globally.

Sources: [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java:430-450](), [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java:525-556]().

---

### Compilation Phases Integration

Groovy's static type checking occurs mainly in the **Semantic Analysis** phase.

```mermaid
flowchart LR
    subgraph "Groovy Compilation Pipeline"
        Parse["1. Parsing\nANTLR Parser"] --> Convert["2. Conversion\nCST to AST"]
        Convert --> Semantic["3. Semantic Analysis\nStatic Type Checking"]
        Semantic --> Canon["4. Canonicalization\nAST Completion"]
        Canon --> Instruction["5. Instruction Selection"]
        Instruction --> ClassGen["6. Class Generation"]
        ClassGen --> Output["7. Output"]
    end
```

Sources: [src/main/java/org/codehaus/groovy/control/Phases.java:24-35]().

---

## Type Compatibility Checking

The static type checker uses robust type compatibility rules to determine if one type can be assigned to another.

### Type Assignment Compatibility

The method `isAssignableTo` from `StaticTypeCheckingSupport` performs core type assignment compatibility checks:

- Checks for same types (including generics)
- Handles primitive wrappers and primitive widening rules
- Supports array covariance with type checks on component types
- Special treatment for `String` and `GString` types
- Checks if types implement interfaces or subtypes
- Considers SAM (Single Abstract Method) types

The process flow for `isAssignableTo` can be summarized:

```mermaid
flowchart TD
    Start["isAssignableTo(type, toBeAssignedTo)"] --> CheckSame{"Same type?"}
    CheckSame -->|Yes| Compatible["Return true"]
    CheckSame -->|No| CheckPrimitive{"Primitive type?"}
    
    CheckPrimitive -->|Yes| WrapType["Get wrapper type"]
    CheckPrimitive -->|No| CheckNumber{"Number type?"}
    
    WrapType --> CheckNumber
    
    CheckNumber -->|Yes| NumberCompat{"Compatible number?"}
    CheckNumber -->|No| CheckArray{"Array type?"}
    
    NumberCompat -->|Yes| Compatible
    NumberCompat -->|No| CheckArray
    
    CheckArray -->|Yes| RecurseComponent["Check component types"]
    CheckArray -->|No| CheckString{"String/GString?"}
    
    RecurseComponent --> Compatible
    RecurseComponent --> NotCompatible["Return false"]
    
    CheckString -->|Yes| Compatible
    CheckString -->|No| CheckImplements{"Implements interface?"}
    
    CheckImplements -->|Yes| CheckGenerics{"Check generics"}
    CheckImplements -->|No| CheckSAM{"Is SAM type?"}
    
    CheckGenerics --> Compatible
    CheckGenerics --> NotCompatible
    
    CheckSAM -->|Yes| Compatible
    CheckSAM -->|No| NotCompatible
```

Sources: [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingSupport.java:435-468]().

### Widening Categories

The `WideningCategories` utility class defines primitive type categories and provides helper methods for numeric compatibility and determining the lowest upper bounds (common supertypes).

```mermaid
classDiagram
    class WideningCategories {
        +isIntCategory(ClassNode)
        +isLongCategory(ClassNode)
        +isBigIntCategory(ClassNode)
        +isDoubleCategory(ClassNode)
        +isBigDecCategory(ClassNode)
        +isFloatingCategory(ClassNode)
        +lowestUpperBound(ClassNode, ClassNode)
    }
```

The numeric type widening hierarchy:

```mermaid
flowchart TB
    subgraph "Number Type Hierarchy"
        byte --> short
        short --> int
        int --> long
        long --> float
        float --> double
        double --> "BigDecimal"
        int --> "BigInteger"
        "BigInteger" --> "BigDecimal"
    end
```

Sources: [src/main/java/org/codehaus/groovy/ast/tools/WideningCategories.java:79-190]().

---

## Generics Handling

Generics are an important and complex feature in Groovy's static type checking. The system supports generic type parameterization, alignment, and compatibility checks, especially important when assigning generic collections or invoking generic methods.

Key classes are:

- `GenericsType`: represents generic argument types including wildcards, bounds, and placeholders.
- `GenericsUtils`: utility methods for manipulating and resolving generic types.

### GenericsType Structure

```mermaid
classDiagram
    class GenericsType {
        -String name
        -ClassNode type
        -ClassNode lowerBound
        -ClassNode[] upperBounds
        -boolean wildcard
        -boolean placeholder
        +isCompatibleWith(ClassNode)
        +toString()
    }
    
    class GenericsTypeName {
        -String name
        +getName()
    }
    
    GenericsType --> GenericsTypeName
```

- A `GenericsType` instance may represent concrete types, wildcards (`? extends T` or `? super T`), or placeholders (`T`).
- It tracks resolution state used during multi-phase compilation.
- Compatibility checking supports covariance and contravariance logic.

Sources: [src/main/java/org/codehaus/groovy/ast/GenericsType.java:39-80](), [src/main/java/org/codehaus/groovy/ast/GenericsType.java:453-481]().

### Generics Compatibility Checking

The `isCompatibleWith(ClassNode)` method in `GenericsType` implements compatibility rules for generic types, taking into account placeholders, wildcards, and bounds.

Key checking steps:

- If the compared type is a placeholder, check if the names match or bounds compatible.  
- If this type is a wildcard, check lower or upper bounds constraints.  
- Otherwise, ensure type equivalence and generics parameters match recursively.

```mermaid
flowchart TD
    Start["isCompatibleWith(classNode)"] --> CheckPlaceholder{"Is classNode a placeholder?"}
    
    CheckPlaceholder -->|Yes| CheckNames{"Check names match"}
    CheckPlaceholder -->|No| CheckWildcard{"Is this wildcard?"}
    
    CheckNames -->|Yes| Compatible["Return true"]
    CheckNames -->|No| CheckBounds{"Check bounds"}
    
    CheckWildcard -->|Yes| CheckLowerBound{"Has lower bound?"}
    CheckWildcard -->|No| CheckPlaceholder2{"Is this placeholder?"}
    
    CheckLowerBound -->|Yes| CheckLBType{"Check type vs lower bound"}
    CheckLowerBound -->|No| CheckUpperBound{"Has upper bounds?"}
    
    CheckLBType -->|Compatible| CheckGenerics["Check generics"]
    CheckLBType -->|Incompatible| NotCompatible["Return false"]
    
    CheckUpperBound -->|Yes| CheckUBType{"Check upper bounds vs type"}
    CheckUpperBound -->|No| Compatible
    
    CheckUBType -->|All Compatible| CheckGenerics
    CheckUBType -->|Any Incompatible| NotCompatible
    
    CheckPlaceholder2 -->|Yes| CheckBounds
    CheckPlaceholder2 -->|No| CheckExactType{"Check exact type match"}
    
    CheckExactType -->|Match| CheckGenericsMatch{"Check generics match"}
    CheckExactType -->|No Match| NotCompatible
    
    CheckGenericsMatch -->|Match| Compatible
    CheckGenericsMatch -->|No Match| NotCompatible
    
    CheckBounds --> CheckGenerics
    CheckGenerics --> Compatible
    CheckGenerics --> NotCompatible
```

Sources: [src/main/java/org/codehaus/groovy/ast/GenericsType.java:197-255]().

### Generics Utils

`GenericsUtils` provides utility methods to:

- Extract generic placeholders from classes/interfaces.  
- Parameterize raw types based on generic parameters.  
- Create wildcard types with extends/super bounds.  
- Recursively align generic types to create compatible signatures.

```mermaid
classDiagram
    class GenericsUtils {
        +extractPlaceholders(ClassNode)
        +parameterizeType(ClassNode, ClassNode)
        +buildWildcardType(ClassNode...)
        +correctToGenericsSpecRecurse(Map<String,ClassNode>, ClassNode)
        +createGenericsSpec(ClassNode)
    }
```

These utilities facilitate comprehensive support for generics in the static type checker, including resolving generics across inheritance and method invocations.

Sources: [src/main/java/org/codehaus/groovy/ast/tools/GenericsUtils.java:67-140](), [src/main/java/org/codehaus/groovy/ast/tools/GenericsUtils.java:274-310]().

---

## Extension Mechanism

Groovy's static type checking system is extensible via `TypeCheckingExtension` interface, enabling external scripts or Java classes to plug into type checking phases. This mechanism allows adding domain-specific validation rules or special type inference knowledge.

### Extension Architecture

```mermaid
classDiagram
    class StaticTypeCheckingVisitor {
        +addTypeCheckingExtension(TypeCheckingExtension)
    }
    
    class TypeCheckingExtension {
        <<interface>>
        +setup()
        +finish()
        +beforeVisitClass(ClassNode)
        +afterVisitClass(ClassNode)
        +beforeMethodCall(MethodCall)
        +afterMethodCall(MethodCall)
        +handleUnresolvedVariableExpression(VariableExpression)
    }
    
    class DefaultTypeCheckingExtension {
        +addHandler(TypeCheckingExtension)
        +removeHandler(TypeCheckingExtension)
    }
    
    class EnumTypeCheckingExtension {
    }
    
    class TraitTypeCheckingExtension {
    }
    
    StaticTypeCheckingVisitor --> DefaultTypeCheckingExtension: uses
    DefaultTypeCheckingExtension --|> TypeCheckingExtension
    EnumTypeCheckingExtension --|> DefaultTypeCheckingExtension
    TraitTypeCheckingExtension --|> DefaultTypeCheckingExtension
```

- `StaticTypeCheckingVisitor` holds a reference to `DefaultTypeCheckingExtension` (composition).
- Extensions can intercept various points of type checking, including class/method entry and exit, method call processing, and unresolved variables.
- Specialized extensions exist, e.g., for enum handling and Groovy traits.

Sources: [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java:390-410](), [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java:444-487]().

---

## Static Compilation Integration

Groovy's static type checking integrates with the static compilation system (`@CompileStatic`) to produce optimized JVM bytecode. The type checker provides type information used by static compilation phase transformers to generate bytecode with less runtime overhead.

```mermaid
flowchart TB
    subgraph "Static Type Checking"
        STC["@TypeChecked"] --> STCV["StaticTypeCheckingVisitor"]
        STCV --> |infers types| TypeInfo["Type Information"]
    end
    
    subgraph "Static Compilation"
        SC["@CompileStatic"] --> STC
        TypeInfo --> Transformers["SC Transformers"]
        Transformers --> VET["VariableExpressionTransformer"]
        Transformers --> PET["PropertyExpressionTransformer"]
        VET --> JVMBytecode["JVM Bytecode"]
        PET --> JVMBytecode
    end
```

- Annotating code with `@CompileStatic` implies static type checking as part of compilation.
- The type information gathered by the visitor guides bytecode generation, inlining, and method calls resolution.
- Transformers such as `VariableExpressionTransformer` and `PropertyExpressionTransformer` leverage type info for static invocation.

Sources: [src/main/java/org/codehaus/groovy/transform/sc/transformers/VariableExpressionTransformer.java:36-58](), [src/main/java/org/codehaus/groovy/transform/sc/transformers/PropertyExpressionTransformer.java:34-58](), [src/main/java/org/codehaus/groovy/transform/sc/StaticCompilationMetadataKeys.java:24-44]().

---

## Examples and Usage

### Activating static type checking

Annotate a class or method to enable static type checking:

```groovy
import groovy.transform.TypeChecked

@TypeChecked
class TypeCheckedExample {
    String greet(String name) {
        return "Hello, $name!"
    }
    
    void invalidCode() {
        Integer x = "string" // Compile-time error: Cannot assign String to Integer
        greet(42)            // Compile-time error: No matching method for greet(Integer)
    }
}
```

### Skipping type checking on methods

```groovy
import groovy.transform.TypeChecked
import groovy.transform.TypeCheckingMode

@TypeChecked
class MixedTypeChecking {
    void checkedMethod() {
        // Type-checked code
    }
    
    @TypeChecked(TypeCheckingMode.SKIP)
    void dynamicMethod() {
        // Disable static type checking, allow dynamic Groovy code
    }
}
```

### Adding custom type checking extensions

You can customize type checking by specifying extensions:

```groovy
import groovy.transform.TypeChecked

@TypeChecked(extensions = "CustomTypeCheckingExtension.groovy")
class ExtendedChecking {
    // User code with custom type checking rules
}
```

Sources: [src/test/groovy/bugs/Groovy7753.groovy:29-40]().

---

## Summary

Groovy's static type checking system:

- Provides optional, annotation-driven compile-time type verification.
- Uses `StaticTypeCheckingVisitor` to traverse and check AST nodes.
- Supports rich type compatibility rules including generics and numeric widening.
- Offers extensibility through the `TypeCheckingExtension` SPI.
- Integrates tightly with `@CompileStatic` for static compilation and optimized bytecode.
- Balances Groovy's dynamic nature with powerful compile-time guarantees.

By using `@TypeChecked` or `@CompileStatic`, Groovy developers can gain early error detection, better IDE support, and performance improvements without sacrificing the language's dynamic flexibility.

---

Sources:

- [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingVisitor.java:1-430]()  
- [src/main/java/org/codehaus/groovy/transform/stc/StaticTypeCheckingSupport.java:19-300]()  
- [src/main/java/org/codehaus/groovy/ast/tools/GenericsUtils.java:60-140,270-310]()  
- [src/main/java/org/codehaus/groovy/ast/GenericsType.java:39-80,197-255,453-481]()  
- [src/main/java/org/codehaus/groovy/ast/tools/WideningCategories.java:79-190]()  
- [src/main/java/org/codehaus/groovy/control/Phases.java:24-35]()  
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/VariableExpressionTransformer.java:36-58]()  
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/PropertyExpressionTransformer.java:34-58]()  
- [src/main/java/org/codehaus/groovy/transform/sc/StaticCompilationMetadataKeys.java:24-44]()  
- [src/test/groovy/bugs/Groovy7753.groovy:29-40]()

---

# Page: AST (Abstract Syntax Tree) Processing

# AST (Abstract Syntax Tree) Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/antlr/GroovyLexer.g4](src/antlr/GroovyLexer.g4)
- [src/antlr/GroovyParser.g4](src/antlr/GroovyParser.g4)
- [src/main/java/org/apache/groovy/ast/tools/MethodNodeUtils.java](src/main/java/org/apache/groovy/ast/tools/MethodNodeUtils.java)
- [src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java](src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java)
- [src/main/java/org/apache/groovy/plugin/GroovyRunnerRegistry.java](src/main/java/org/apache/groovy/plugin/GroovyRunnerRegistry.java)
- [src/main/java/org/codehaus/groovy/antlr/PrimitiveHelper.java](src/main/java/org/codehaus/groovy/antlr/PrimitiveHelper.java)
- [src/main/java/org/codehaus/groovy/ast/ASTNode.java](src/main/java/org/codehaus/groovy/ast/ASTNode.java)
- [src/main/java/org/codehaus/groovy/ast/AnnotatedNode.java](src/main/java/org/codehaus/groovy/ast/AnnotatedNode.java)
- [src/main/java/org/codehaus/groovy/ast/ClassHelper.java](src/main/java/org/codehaus/groovy/ast/ClassHelper.java)
- [src/main/java/org/codehaus/groovy/ast/ClassNode.java](src/main/java/org/codehaus/groovy/ast/ClassNode.java)
- [src/main/java/org/codehaus/groovy/ast/CompileUnit.java](src/main/java/org/codehaus/groovy/ast/CompileUnit.java)
- [src/main/java/org/codehaus/groovy/ast/FieldNode.java](src/main/java/org/codehaus/groovy/ast/FieldNode.java)
- [src/main/java/org/codehaus/groovy/ast/GroovyCodeVisitorAdapter.java](src/main/java/org/codehaus/groovy/ast/GroovyCodeVisitorAdapter.java)
- [src/main/java/org/codehaus/groovy/ast/MethodNode.java](src/main/java/org/codehaus/groovy/ast/MethodNode.java)
- [src/main/java/org/codehaus/groovy/ast/MultipleAssignmentMetadata.java](src/main/java/org/codehaus/groovy/ast/MultipleAssignmentMetadata.java)
- [src/main/java/org/codehaus/groovy/ast/NodeMetaDataHandler.java](src/main/java/org/codehaus/groovy/ast/NodeMetaDataHandler.java)
- [src/main/java/org/codehaus/groovy/ast/PropertyNode.java](src/main/java/org/codehaus/groovy/ast/PropertyNode.java)
- [src/main/java/org/codehaus/groovy/ast/VariableScope.java](src/main/java/org/codehaus/groovy/ast/VariableScope.java)
- [src/main/java/org/codehaus/groovy/ast/expr/AnnotationConstantExpression.java](src/main/java/org/codehaus/groovy/ast/expr/AnnotationConstantExpression.java)
- [src/main/java/org/codehaus/groovy/ast/expr/BinaryExpression.java](src/main/java/org/codehaus/groovy/ast/expr/BinaryExpression.java)
- [src/main/java/org/codehaus/groovy/ast/expr/ClosureExpression.java](src/main/java/org/codehaus/groovy/ast/expr/ClosureExpression.java)
- [src/main/java/org/codehaus/groovy/ast/expr/ConstantExpression.java](src/main/java/org/codehaus/groovy/ast/expr/ConstantExpression.java)
- [src/main/java/org/codehaus/groovy/ast/expr/GStringExpression.java](src/main/java/org/codehaus/groovy/ast/expr/GStringExpression.java)
- [src/main/java/org/codehaus/groovy/ast/expr/MethodCallExpression.java](src/main/java/org/codehaus/groovy/ast/expr/MethodCallExpression.java)
- [src/main/java/org/codehaus/groovy/ast/expr/MethodPointerExpression.java](src/main/java/org/codehaus/groovy/ast/expr/MethodPointerExpression.java)
- [src/main/java/org/codehaus/groovy/ast/expr/RangeExpression.java](src/main/java/org/codehaus/groovy/ast/expr/RangeExpression.java)
- [src/main/java/org/codehaus/groovy/ast/expr/VariableExpression.java](src/main/java/org/codehaus/groovy/ast/expr/VariableExpression.java)
- [src/main/java/org/codehaus/groovy/ast/stmt/BlockStatement.java](src/main/java/org/codehaus/groovy/ast/stmt/BlockStatement.java)
- [src/main/java/org/codehaus/groovy/ast/stmt/IfStatement.java](src/main/java/org/codehaus/groovy/ast/stmt/IfStatement.java)
- [src/main/java/org/codehaus/groovy/classgen/ClassCompletionVerifier.java](src/main/java/org/codehaus/groovy/classgen/ClassCompletionVerifier.java)
- [src/main/java/org/codehaus/groovy/classgen/ExtendedVerifier.java](src/main/java/org/codehaus/groovy/classgen/ExtendedVerifier.java)
- [src/main/java/org/codehaus/groovy/classgen/ReturnAdder.java](src/main/java/org/codehaus/groovy/classgen/ReturnAdder.java)
- [src/main/java/org/codehaus/groovy/classgen/VariableScopeVisitor.java](src/main/java/org/codehaus/groovy/classgen/VariableScopeVisitor.java)
- [src/main/java/org/codehaus/groovy/classgen/Verifier.java](src/main/java/org/codehaus/groovy/classgen/Verifier.java)
- [src/main/java/org/codehaus/groovy/control/CompilationUnit.java](src/main/java/org/codehaus/groovy/control/CompilationUnit.java)
- [src/main/java/org/codehaus/groovy/control/CompilerConfiguration.java](src/main/java/org/codehaus/groovy/control/CompilerConfiguration.java)
- [src/main/java/org/codehaus/groovy/control/ResolveVisitor.java](src/main/java/org/codehaus/groovy/control/ResolveVisitor.java)
- [src/main/java/org/codehaus/groovy/control/StaticImportVisitor.java](src/main/java/org/codehaus/groovy/control/StaticImportVisitor.java)
- [src/main/java/org/codehaus/groovy/control/messages/ExceptionMessage.java](src/main/java/org/codehaus/groovy/control/messages/ExceptionMessage.java)
- [src/main/java/org/codehaus/groovy/runtime/MultipleAssignmentSupport.java](src/main/java/org/codehaus/groovy/runtime/MultipleAssignmentSupport.java)
- [src/main/java/org/codehaus/groovy/tools/javac/JavaAwareCompilationUnit.java](src/main/java/org/codehaus/groovy/tools/javac/JavaAwareCompilationUnit.java)
- [src/main/java/org/codehaus/groovy/tools/javac/JavaAwareResolveVisitor.java](src/main/java/org/codehaus/groovy/tools/javac/JavaAwareResolveVisitor.java)
- [src/main/java/org/codehaus/groovy/tools/javac/JavaStubGenerator.java](src/main/java/org/codehaus/groovy/tools/javac/JavaStubGenerator.java)
- [src/main/java/org/codehaus/groovy/tools/javac/JavacJavaCompiler.java](src/main/java/org/codehaus/groovy/tools/javac/JavacJavaCompiler.java)
- [src/main/java/org/codehaus/groovy/tools/javac/MemJavaFileObject.java](src/main/java/org/codehaus/groovy/tools/javac/MemJavaFileObject.java)
- [src/main/java/org/codehaus/groovy/tools/javac/RawJavaFileObject.java](src/main/java/org/codehaus/groovy/tools/javac/RawJavaFileObject.java)
- [src/main/java/org/codehaus/groovy/transform/AutoImplementASTTransformation.java](src/main/java/org/codehaus/groovy/transform/AutoImplementASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/trait/NAryOperationRewriter.java](src/main/java/org/codehaus/groovy/transform/trait/NAryOperationRewriter.java)
- [src/main/java/org/codehaus/groovy/transform/trait/SuperCallTraitTransformer.java](src/main/java/org/codehaus/groovy/transform/trait/SuperCallTraitTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/trait/TraitASTTransformation.java](src/main/java/org/codehaus/groovy/transform/trait/TraitASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/trait/TraitComposer.java](src/main/java/org/codehaus/groovy/transform/trait/TraitComposer.java)
- [src/main/java/org/codehaus/groovy/transform/trait/TraitHelpersTuple.java](src/main/java/org/codehaus/groovy/transform/trait/TraitHelpersTuple.java)
- [src/main/java/org/codehaus/groovy/transform/trait/TraitReceiverTransformer.java](src/main/java/org/codehaus/groovy/transform/trait/TraitReceiverTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/trait/Traits.java](src/main/java/org/codehaus/groovy/transform/trait/Traits.java)
- [src/main/java/org/codehaus/groovy/util/ListHashMap.java](src/main/java/org/codehaus/groovy/util/ListHashMap.java)
- [src/test-resources/stubgenerator/traitStaticPropertiesStub/GroovyXImpl.groovy](src/test-resources/stubgenerator/traitStaticPropertiesStub/GroovyXImpl.groovy)
- [src/test-resources/stubgenerator/traitStaticPropertiesStub/GroovyXTrait.groovy](src/test-resources/stubgenerator/traitStaticPropertiesStub/GroovyXTrait.groovy)
- [src/test-resources/stubgenerator/traitStaticPropertiesStub/JavaXImpl.java](src/test-resources/stubgenerator/traitStaticPropertiesStub/JavaXImpl.java)
- [src/test/groovy/bugs/Groovy10314.groovy](src/test/groovy/bugs/Groovy10314.groovy)
- [src/test/groovy/bugs/Groovy10565.groovy](src/test/groovy/bugs/Groovy10565.groovy)
- [src/test/groovy/bugs/Groovy10617.groovy](src/test/groovy/bugs/Groovy10617.groovy)
- [src/test/groovy/bugs/Groovy11046.groovy](src/test/groovy/bugs/Groovy11046.groovy)
- [src/test/groovy/bugs/Groovy11362.groovy](src/test/groovy/bugs/Groovy11362.groovy)
- [src/test/groovy/bugs/Groovy5193.groovy](src/test/groovy/bugs/Groovy5193.groovy)
- [src/test/groovy/bugs/Groovy5364.groovy](src/test/groovy/bugs/Groovy5364.groovy)
- [src/test/groovy/bugs/Groovy7721Bug.groovy](src/test/groovy/bugs/Groovy7721Bug.groovy)
- [src/test/groovy/bugs/Groovy8144.groovy](src/test/groovy/bugs/Groovy8144.groovy)
- [src/test/groovy/bugs/Groovy8289.groovy](src/test/groovy/bugs/Groovy8289.groovy)
- [src/test/groovy/bugs/Groovy8614.groovy](src/test/groovy/bugs/Groovy8614.groovy)
- [src/test/groovy/bugs/Groovy9556.groovy](src/test/groovy/bugs/Groovy9556.groovy)
- [src/test/groovy/bugs/groovy8531/Groovy8531.groovy](src/test/groovy/bugs/groovy8531/Groovy8531.groovy)
- [src/test/groovy/bugs/groovy8531/Reducer.java](src/test/groovy/bugs/groovy8531/Reducer.java)
- [src/test/groovy/gls/statements/MultipleAssignmentDeclarationTest.groovy](src/test/groovy/gls/statements/MultipleAssignmentDeclarationTest.groovy)
- [src/test/groovy/groovy/lang/GroovyClassLoaderTest.groovy](src/test/groovy/groovy/lang/GroovyClassLoaderTest.groovy)
- [src/test/groovy/groovy/transform/stc/STCAssignmentTest.groovy](src/test/groovy/groovy/transform/stc/STCAssignmentTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/CompilerConfigurationTest.java](src/test/groovy/org/codehaus/groovy/control/CompilerConfigurationTest.java)
- [src/test/groovy/org/codehaus/groovy/tools/stubgenerator/Groovy11806.groovy](src/test/groovy/org/codehaus/groovy/tools/stubgenerator/Groovy11806.groovy)
- [src/test/groovy/org/codehaus/groovy/tools/stubgenerator/StubTestCase.groovy](src/test/groovy/org/codehaus/groovy/tools/stubgenerator/StubTestCase.groovy)
- [src/test/groovy/org/codehaus/groovy/transform/traitx/TraitASTTransformationTest.groovy](src/test/groovy/org/codehaus/groovy/transform/traitx/TraitASTTransformationTest.groovy)
- [subprojects/stress/src/stressTest/java/org/codehaus/groovy/ast/NodeMetaDataHandlerStressTest.java](subprojects/stress/src/stressTest/java/org/codehaus/groovy/ast/NodeMetaDataHandlerStressTest.java)

</details>



This page explains how Groovy parses source code using ANTLR4 grammars and builds an Abstract Syntax Tree (AST) representation. It covers the key AST node types, visitors involved in semantic analysis, and the compilation phases from **PARSING** through **CANONICALIZATION** leading up to bytecode generation.

---

## Overview

Groovy source code compilation begins with parsing the textual program source into a structured **Abstract Syntax Tree (AST)**. This AST captures the syntactic and semantic structure of the program in a hierarchical form amenable to analysis and transformation.

The front-end uses ANTLR4-generated lexer and parser to generate a Concrete Syntax Tree (CST), which the `AstBuilder` class converts into a Groovy AST, rooted at a `ModuleNode`. Subsequent compilation phases operate on this AST, performing resolution, transformation, verification, and finally code generation.

```mermaid
flowchart TB
    subgraph "Groovy AST Processing Pipeline"
        STYLE_PAR["PARSING: GroovyLexer + GroovyParser"]
        STYLE_CONV["CONVERSION: AstBuilder converts CST to AST"]
        STYLE_RES["SEMANTIC ANALYSIS: ResolveVisitor"]
        STYLE_CANON["CANONICALIZATION: TraitComposer, ASTTransformations"]
        STYLE_VERIFY["VERIFICATION: Verifier"]
        STYLE_CLASSGEN["CLASS GENERATION: Bytecode"]
        
        source("Source Code (.groovy)") --> lexer("GroovyLexer (Tokenization)")
        lexer --> parser("GroovyParser (Parse Tree/CST)")
        parser --> astBuilder("AstBuilder (CST to AST)")
        astBuilder --> ast(ModuleNode and subordinate nodes)
        
        ast --> resolveVisitor("ResolveVisitor (Type Resolution)")
        resolveVisitor --> otherVisitors("StaticImportVisitor, InnerClassVisitor, GenericsVisitor, ...")
        otherVisitors --> traitComposer("TraitComposer (Trait Composition)")
        traitComposer --> verifier("Verifier (Final AST Checks + Enhancements)")
        verifier --> classGen("Bytecode Generation (AsmClassGenerator)")
    end
```

Sources:  
[src/antlr/GroovyLexer.g4:34-95](src/antlr/GroovyLexer.g4:34-95)  
[src/antlr/GroovyParser.g4:99-101](src/antlr/GroovyParser.g4:99-101)  
[src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:20-450](src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:20-450)  
[src/main/java/org/codehaus/groovy/control/CompilationUnit.java:176-313](src/main/java/org/codehaus/groovy/control/CompilationUnit.java:176-313)  

---

## AST Structure

Groovy's AST is a rich hierarchy of nodes organized as follows:

- **ModuleNode**: Represents a source file or module containing package, imports, classes, and statements.
- **ClassNode**: Represents a class, interface, enum, trait, or record. Contains methods, fields, properties, inner classes.
- **MethodNode**: Represents methods and constructors with parameters and method code.
- **FieldNode**: Represents class fields with type and initializer.
- **PropertyNode**: Represents properties (fields with accessor methods).
- **Statement / Expression**: Base classes for code blocks, conditionals, assignments, method calls, literals, etc.

The relationships between these primary AST entities are shown below:

```mermaid
classDiagram
    direction TB

    class ModuleNode {
        +PackageNode package
        +List~ImportNode~ imports
        +List~ClassNode~ classes
        +List~Statement~ statements
    }

    class ClassNode {
        +String name
        +int modifiers
        +ClassNode superClass
        +ClassNode[] interfaces
        +List~MethodNode~ methods
        +List~FieldNode~ fields
        +List~PropertyNode~ properties
    }

    class MethodNode {
        +String name
        +int modifiers
        +ClassNode returnType
        +Parameter[] parameters
        +Statement code
    }

    class FieldNode {
        +String name
        +int modifiers
        +ClassNode type
        +Expression initialExpression
    }

    class Statement {
        <<abstract>>
    }

    class Expression {
        <<abstract>>
        +ClassNode type
    }

    ModuleNode --> "many" ClassNode: contains
    ModuleNode --> "many" Statement: contains
    ClassNode --> "many" MethodNode: contains
    ClassNode --> "many" FieldNode: contains
    ClassNode --> "many" PropertyNode: contains
    MethodNode --> Statement: code
    FieldNode --> Expression: initialValue
```

Sources:  
[src/main/java/org/codehaus/groovy/ast/ClassNode.java:124-850](src/main/java/org/codehaus/groovy/ast/ClassNode.java:124-850)  
[src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:176-270](src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:176-270)  

---

## AST Creation Process

1. **Lexical Analysis**: The `GroovyLexer` tokenizes the source into tokens.
2. **Parsing**: The `GroovyParser` (ANTLR-generated) consumes tokens according to the grammar rules to build a Concrete Syntax Tree (CST).
3. **AST Conversion**: The `AstBuilder` visits the CST and constructs the Groovy AST.

```mermaid
flowchart LR
    SourceCode["Source Code (.groovy)"]
    Lexer["GroovyLexer\n(Tokenization)"]
    Parser["GroovyParser\n(CST Parse Tree)"]
    AstBuilder["AstBuilder\n(Visits CST, produces AST)"]
    AST["AST (ModuleNode, ClassNode, etc)"]

    SourceCode --> Lexer
    Lexer --> Parser
    Parser --> AstBuilder
    AstBuilder --> AST

    subgraph "Parsing & AST construction"
        Lexer & Parser & AstBuilder
    end
```

Notable points:  
- The `GroovyLexer` and `GroovyParser` use ANTLR4-generated classes to tokenize and parse Groovy source.
- `AstBuilder` builds AST nodes by interpreting parser rule contexts, mapping them to corresponding AST node types.
- The root AST node is a `ModuleNode` representing the entire script or source file.

Sources:  
[src/antlr/GroovyParser.g4:99-101](src/antlr/GroovyParser.g4:99-101)  
[src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:268-313](src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:268-313)  

---

## Compilation Phases: Parsing to Canonicalization

Groovy's compilation processes the AST through these main phases:

| Phase               | Description                                             | Key Classes / Methods                           |
|---------------------|---------------------------------------------------------|------------------------------------------------|
| **PARSING**         | Converts source code into initial AST                    | Lexer, Parser, `AstBuilder.visit()`            |
| **CONVERSION**      | Converts CST to AST, performs enum and placeholders handling | `CompilationUnit.convert()`, `EnumVisitor`, `PlaceholderVisitor` |
| **SEMANTIC ANALYSIS** | Performs type resolution, variable binding, imports resolution | `ResolveVisitor.startResolving()`, `StaticImportVisitor`, `InnerClassVisitor`, `GenericsVisitor` |
| **CANONICALIZATION**| Applies trait composition and further AST transformations | `TraitComposer.doExtendTraits()`               |

Phases occur sequentially with hooks for extension via AST transformations.

### Parsing and Conversion

Initial source parsing builds the AST:

```java
source.parse();           // Parsing phase: source -> AST
source.convert();         // Conversion phase: AST improvements
```

During conversion:
- Enums are handled by `EnumVisitor`.
- Placeholder variables are processed by `PlaceholderVisitor`.

### Semantic Analysis

Semantic analysis resolves types and declarations:

```java
resolveVisitor.startResolving(classNode, source); // Resolving type references
```

Key steps include:
- Two-phase resolving: header (class declaration) and body (methods/fields).
- Static import handling.
- Inner class processing.
- Generic type resolution.
- Annotation Collector transforms.

### Canonicalization

The canonicalization phase performs trait composition:

```java
TraitComposer.doExtendTraits(classNode, source, this);
```

This step fully composes traits into implementing classes, including method and field injection.

---

### Diagram: Compilation Phase Sequence

```mermaid
sequenceDiagram
    participant Source as SourceUnit
    participant Lexer as GroovyLexer
    participant Parser as GroovyParser
    participant Builder as AstBuilder
    participant Resolve as ResolveVisitor
    participant Transform as TraitComposer / ASTTransformations
    participant Verify as Verifier

    Source->>Lexer: tokenize()
    Lexer->>Parser: tokens
    Parser->>Builder: parse tree
    Builder->>Source: AST (ModuleNode)

    Source->>Source: parse()
    Source->>Source: convert()
    Source->>Resolve: startResolving()
    Resolve->>Source: resolve class and body
    Source->>Transform: doExtendTraits()
    Source->>Verify: verify()
```

Sources:  
[src/main/java/org/codehaus/groovy/control/CompilationUnit.java:184-315](src/main/java/org/codehaus/groovy/control/CompilationUnit.java:184-315)  
[src/main/java/org/codehaus/groovy/control/ResolveVisitor.java:97-165](src/main/java/org/codehaus/groovy/control/ResolveVisitor.java:97-165)  
[src/main/java/org/codehaus/groovy/transform/trait/TraitComposer.java:33-135](src/main/java/org/codehaus/groovy/transform/trait/TraitComposer.java:33-135)  

---

## Key AST Visitor: ResolveVisitor (Type Resolution)

`ResolveVisitor` is critical for semantic analysis, resolving types and variable references throughout the AST.

It operates in two phases:

1. **Header Resolution**  
   Resolves the class name, superclass, interfaces, and generic parameters.

2. **Body Resolution**  
   Resolves fields, methods, closures, annotations, and generics in the class body.

### Resolve Process Highlights

- Attempts to resolve unknown class names via:
  - Current compilation unit classes
  - Imports (including static imports)
  - Default imports (`java.lang.*`, `java.util.*`, etc.)
  - Inner classes via nested names

- Converts `VariableExpression`s representing types into `ClassExpression`s when appropriate.

- Supports generics resolution through metadata attached to `GenericsTypeName`.

---

### ResolveVisitor Resolution Flowchart

```mermaid
flowchart TB
    subgraph "ResolveVisitor startResolving()"
        Start["Start (classNode, source)"]
        Phase1["Phase 1: resolveClassHead()"]
        Phase1 --> ResolveClass["resolve()"]
        ResolveClass --> FromModule["resolveFromModule()"]
        FromModule --> FromCompileUnit["resolveFromCompileUnit()"]
        FromCompileUnit --> FromDefaultImports["resolveFromDefaultImports()"]
        FromDefaultImports --> ToInner["resolveToInner()"]

        Phase2["Phase 2: resolveClassBody()"]
        Phase2 --> ResolveFields["visitField()"]
        Phase2 --> ResolveMethods["visitConstructorOrMethod()"]

        Start --> Phase1 --> Phase2

    end
```

Sources:  
[src/main/java/org/codehaus/groovy/control/ResolveVisitor.java:208-460](src/main/java/org/codehaus/groovy/control/ResolveVisitor.java:208-460)  

---

## Variable Scope Analysis

The `VariableScopeVisitor` traverses the AST to initialize and track variable scopes, including:

- Class scopes
- Method scopes
- Closure scopes
- Block scopes (e.g., loops, conditionals)

It declares variables and parameters, associates them with their scope, and resolves references to the correct declarations. This setup is crucial for type resolution and correctness checking.

```mermaid
flowchart TB
    VisitClass["visitClass()"] --> ClassScope["Create class scope"]
    ClassScope --> VisitMethods["Visit methods"]
    VisitMethods --> MethodScope["Create method scope"]
    MethodScope --> DeclareParams["Declare parameters"]
    MethodScope --> VisitCode["Visit method body"]
    VisitCode --> StatementScope["Create statement scope"]
    StatementScope --> DeclareVars["Declare local variables"]
    DeclareVars --> ReferenceCheck["Resolve variable references"]
```

Sources:  
[src/main/java/org/codehaus/groovy/classgen/VariableScopeVisitor.java:82-250](src/main/java/org/codehaus/groovy/classgen/VariableScopeVisitor.java:82-250)  

---

## AST Transformations and Canonicalization

Groovy supports AST transformations both built-in and via user annotation processors. The canonicalization phase incorporates many such transforms.

### Trait Composition Example

The `TraitComposer` class rewrites trait declarations by generating:

- Interfaces with the trait's contract.
- Helper inner classes implementing trait methods.
- Calls to trait implementations inside classes using the trait.

This transformation ensures trait methods function correctly at runtime.

```java
TraitComposer.doExtendTraits(classNode, source, compilationUnit);
```

### Verifier Stage

After transformations, the `Verifier` visits the AST to:

- Add methods needed for Groovy semantics (`GroovyObject`, property accessors).
- Add constructors for default parameters.
- Check for duplicate method signatures.
- Verify class invariants, modifiers, and finalize the AST.

This readies the AST for bytecode generation.

Sources:  
[src/main/java/org/codehaus/groovy/transform/trait/TraitASTTransformation.java:105-140](src/main/java/org/codehaus/groovy/transform/trait/TraitASTTransformation.java:105-140)  
[src/main/java/org/codehaus/groovy/classgen/Verifier.java:220-280](src/main/java/org/codehaus/groovy/classgen/Verifier.java:220-280)  

---

## Conclusion

Groovy's AST processing pipeline begins with source code lexing/parsing into a CST, followed by conversion into an AST and successive phases of semantic analysis, numerous AST transformations, verification, and finally bytecode generation.

The central data model — the AST comprising nodes like `ModuleNode`, `ClassNode`, `MethodNode` — is extensively manipulated and enhanced by visitors such as `ResolveVisitor`, `VariableScopeVisitor`, and AST transformations like trait composition.

Understanding this pipeline is vital for advanced Groovy compiler features such as custom AST transformations, static compilation, and meta-programming.

For detailed coverage of the bytecode generation phase, see [Bytecode Generation](#2.3).

---

# Summary Table of Main Components in AST Processing

| Component            | Role/Function                           | Key Methods/Classes                          |
|----------------------|----------------------------------------|---------------------------------------------|
| **Lexer/Parser**     | Tokenize and parse source into CST     | `GroovyLexer`, `GroovyParser`               |
| **AstBuilder**       | Constructs AST from CST                 | `AstBuilder.visit()`                         |
| **AST Root**         | Root node holding entire compilation module | `ModuleNode`                           |
| **ClassNode**        | Represents classes/interfaces/traits   | holds methods, fields, properties           |
| **ResolveVisitor**   | Resolves types, variables, imports     | `startResolving()`, `resolve()`              |
| **VariableScopeVisitor** | Tracks and declares variable scopes  | `visitClass()`, `declare()`                   |
| **TraitComposer**    | Composes traits into classes            | `doExtendTraits()`                           |
| **Verifier**         | Final AST validation and augmentation  | `visitClass()`, adds GroovyObject methods   |

---

# Reference Citations

- Parsing and AST construction:  
  `[src/antlr/GroovyLexer.g4:34-95]()`  
  `[src/antlr/GroovyParser.g4:99-101]()`  
  `[src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:20-450]()`  
- Compilation phases and overall structure: `[src/main/java/org/codehaus/groovy/control/CompilationUnit.java:176-315]()`  
- ResolveVisitor for type resolution: `[src/main/java/org/codehaus/groovy/control/ResolveVisitor.java:97-460]()`  
- VariableScopeVisitor for variable scopes: `[src/main/java/org/codehaus/groovy/classgen/VariableScopeVisitor.java:82-250]()`  
- Trait Composer transformations: `[src/main/java/org/codehaus/groovy/transform/trait/TraitASTTransformation.java:105-140]()`  
- AST verification: `[src/main/java/org/codehaus/groovy/classgen/Verifier.java:220-280]()`  
- AST Nodes (`ClassNode`, `ModuleNode`): `[src/main/java/org/codehaus/groovy/ast/ClassNode.java:124-850]()` and `[src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java:176-270]()`

---

# Page: Bytecode Generation

# Bytecode Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/codehaus/groovy/ast/IntersectionTypeClassNode.java](src/main/java/org/codehaus/groovy/ast/IntersectionTypeClassNode.java)
- [src/main/java/org/codehaus/groovy/ast/tools/ParameterUtils.java](src/main/java/org/codehaus/groovy/ast/tools/ParameterUtils.java)
- [src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java](src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/AssertionWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/AssertionWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionHelper.java](src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionHelper.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionMultiTypeDispatcher.java](src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionMultiTypeDispatcher.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/BytecodeHelper.java](src/main/java/org/codehaus/groovy/classgen/asm/BytecodeHelper.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/BytecodeVariable.java](src/main/java/org/codehaus/groovy/classgen/asm/BytecodeVariable.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/CompileStack.java](src/main/java/org/codehaus/groovy/classgen/asm/CompileStack.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/InvocationWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/InvocationWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/LambdaWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/LambdaWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/OperandStack.java](src/main/java/org/codehaus/groovy/classgen/asm/OperandStack.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/StatementWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/StatementWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/WriterController.java](src/main/java/org/codehaus/groovy/classgen/asm/WriterController.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/indy/InvokeDynamicWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/indy/InvokeDynamicWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/AbstractFunctionalInterfaceWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/AbstractFunctionalInterfaceWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticInvocationWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticInvocationWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticPropertyAccessHelper.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticPropertyAccessHelper.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesBinaryExpressionMultiTypeDispatcher.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesBinaryExpressionMultiTypeDispatcher.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesClosureWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesClosureWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesFunctionalInterfaceMetadataKey.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesFunctionalInterfaceMetadataKey.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaAnalyzer.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaAnalyzer.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesStatementWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesStatementWriter.java)
- [src/main/java/org/codehaus/groovy/runtime/ArrayTypeUtils.java](src/main/java/org/codehaus/groovy/runtime/ArrayTypeUtils.java)
- [src/main/java/org/codehaus/groovy/runtime/IntersectionCastSupport.java](src/main/java/org/codehaus/groovy/runtime/IntersectionCastSupport.java)
- [src/main/java/org/codehaus/groovy/transform/InheritConstructorsASTTransformation.java](src/main/java/org/codehaus/groovy/transform/InheritConstructorsASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/RecordBaseASTStubber.java](src/main/java/org/codehaus/groovy/transform/RecordBaseASTStubber.java)
- [src/main/java/org/codehaus/groovy/transform/sc/ListOfExpressionsExpression.java](src/main/java/org/codehaus/groovy/transform/sc/ListOfExpressionsExpression.java)
- [src/main/java/org/codehaus/groovy/transform/sc/StaticCompilationVisitor.java](src/main/java/org/codehaus/groovy/transform/sc/StaticCompilationVisitor.java)
- [src/main/java/org/codehaus/groovy/transform/sc/StaticCompileTransformation.java](src/main/java/org/codehaus/groovy/transform/sc/StaticCompileTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/sc/TemporaryVariableExpression.java](src/main/java/org/codehaus/groovy/transform/sc/TemporaryVariableExpression.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/BinaryExpressionTransformer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/BinaryExpressionTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/BooleanExpressionTransformer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/BooleanExpressionTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/CastExpressionOptimizer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/CastExpressionOptimizer.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/ClosureExpressionTransformer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/ClosureExpressionTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/CompareIdentityExpression.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/CompareIdentityExpression.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/CompareToNullExpression.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/CompareToNullExpression.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/ConstructorCallTransformer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/ConstructorCallTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/MapExpressionTransformer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/MapExpressionTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/MethodCallExpressionTransformer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/MethodCallExpressionTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/PropertyExpressionTransformer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/PropertyExpressionTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/RangeExpressionTransformer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/RangeExpressionTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/StaticCompilationTransformer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/StaticCompilationTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/StaticMethodCallExpressionTransformer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/StaticMethodCallExpressionTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/sc/transformers/VariableExpressionTransformer.java](src/main/java/org/codehaus/groovy/transform/sc/transformers/VariableExpressionTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/stc/StaticTypesMarker.java](src/main/java/org/codehaus/groovy/transform/stc/StaticTypesMarker.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v7/IndyInterface.java](src/main/java/org/codehaus/groovy/vmplugin/v7/IndyInterface.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v8/CacheableCallSite.java](src/main/java/org/codehaus/groovy/vmplugin/v8/CacheableCallSite.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v8/IndyArrayAccess.java](src/main/java/org/codehaus/groovy/vmplugin/v8/IndyArrayAccess.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v8/IndyInterface.java](src/main/java/org/codehaus/groovy/vmplugin/v8/IndyInterface.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v8/IndyMath.java](src/main/java/org/codehaus/groovy/vmplugin/v8/IndyMath.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v8/MethodHandleWrapper.java](src/main/java/org/codehaus/groovy/vmplugin/v8/MethodHandleWrapper.java)
- [src/test/groovy/bugs/Groovy10034.groovy](src/test/groovy/bugs/Groovy10034.groovy)
- [src/test/groovy/bugs/Groovy11955.groovy](src/test/groovy/bugs/Groovy11955.groovy)
- [src/test/groovy/bugs/Groovy12062.groovy](src/test/groovy/bugs/Groovy12062.groovy)
- [src/test/groovy/bugs/Groovy7785.groovy](src/test/groovy/bugs/Groovy7785.groovy)
- [src/test/groovy/bugs/Groovy9126.groovy](src/test/groovy/bugs/Groovy9126.groovy)
- [src/test/groovy/bugs/Groovy9244.groovy](src/test/groovy/bugs/Groovy9244.groovy)
- [src/test/groovy/bugs/Groovy9805.groovy](src/test/groovy/bugs/Groovy9805.groovy)
- [src/test/groovy/bugs/groovy9890/Face.java](src/test/groovy/bugs/groovy9890/Face.java)
- [src/test/groovy/groovy/lang/IntersectionCoercionTest.groovy](src/test/groovy/groovy/lang/IntersectionCoercionTest.groovy)
- [src/test/groovy/groovy/lang/MetaClassTest.java](src/test/groovy/groovy/lang/MetaClassTest.java)
- [src/test/groovy/groovy/transform/stc/ConstructorsSTCTest.groovy](src/test/groovy/groovy/transform/stc/ConstructorsSTCTest.groovy)
- [src/test/groovy/groovy/transform/stc/IntersectionCastSTCTest.groovy](src/test/groovy/groovy/transform/stc/IntersectionCastSTCTest.groovy)
- [src/test/groovy/groovy/transform/stc/LambdaTest.groovy](src/test/groovy/groovy/transform/stc/LambdaTest.groovy)
- [src/test/groovy/groovy/transform/stc/MethodReferenceTest.groovy](src/test/groovy/groovy/transform/stc/MethodReferenceTest.groovy)
- [src/test/groovy/groovy/transform/stc/Pojo11956.java](src/test/groovy/groovy/transform/stc/Pojo11956.java)
- [src/test/groovy/org/apache/groovy/parser/antlr4/IntersectionCastParserTest.groovy](src/test/groovy/org/apache/groovy/parser/antlr4/IntersectionCastParserTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/TypeAnnotationsTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/TypeAnnotationsTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/ArraysAndCollectionsStaticCompileTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/ArraysAndCollectionsStaticCompileTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompileConstructorsTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompileConstructorsTest.groovy)
- [src/test/groovy/org/codehaus/groovy/vmplugin/v8/IndyInterfaceCallSiteTargetTest.groovy](src/test/groovy/org/codehaus/groovy/vmplugin/v8/IndyInterfaceCallSiteTargetTest.groovy)
- [src/test/groovy/org/codehaus/groovy/vmplugin/v8/IndyInterfaceDeprecatedTest.groovy](src/test/groovy/org/codehaus/groovy/vmplugin/v8/IndyInterfaceDeprecatedTest.groovy)
- [subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/NonCapturingLambda.groovy](subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/NonCapturingLambda.groovy)
- [subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/NonCapturingLambdaBench.java](subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/NonCapturingLambdaBench.java)
- [subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/StaticMethodCallIndy.groovy](subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/StaticMethodCallIndy.groovy)
- [subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/StaticMethodCallIndyBench.java](subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/StaticMethodCallIndyBench.java)

</details>



## Purpose and Scope

This document describes the bytecode generation phase in Apache Groovy, which is the final step in compilation where the Abstract Syntax Tree (AST) is transformed into JVM bytecode suitable for execution on the Java Virtual Machine. This phase follows parsing, AST construction, and static type checking (if enabled). The section focuses on classes and mechanisms responsible for generating bytecode, with an emphasis on the `AsmClassGenerator`, `WriterController`, static compilation optimizations, and support for the `invokedynamic` JVM instruction.

## Bytecode Generation Architecture

Groovy's bytecode generation is organized as a set of cooperating components that traverse the AST and emit JVM bytecode instructions. The central class coordinating this process is `AsmClassGenerator`, which delegates detailed bytecode emission to specialized "writers" coordinated by a `WriterController`. The architecture supports both dynamic invocation (default Groovy semantics) and optimized static compilation modes.

```mermaid
flowchart TB
    subgraph "Bytecode Generation System"
        AsmClassGenerator["AsmClassGenerator\n(Main Coordinator)"]
        WriterController["WriterController\n(Central State & Coordinator)"]
        
        subgraph "Specialized Bytecode Writers"
            InvocationWriter["InvocationWriter\n(Method calls, constructor calls)"]
            StatementWriter["StatementWriter\n(Control flow, loops, conditionals)"]
            BinaryExpressionHelper["BinaryExpressionHelper\n(Binary/operator expressions)"]
            CallSiteWriter["CallSiteWriter\n(Dynamic call site management)"]
            ClosureWriter["ClosureWriter\n(Closure classes & bodies)"]
            LambdaWriter["LambdaWriter\n(Lambda expressions)"]
        end
        
        subgraph "Stacks & Helpers"
            OperandStack["OperandStack\n(JVM operand stack tracking)"]
            CompileStack["CompileStack\n(Local variables, control flow labels)"]
        end

        subgraph "Static Compilation Variants"
            StaticInvocationWriter["StaticInvocationWriter\n(Replaces InvocationWriter)"]
            StaticTypesCallSiteWriter["StaticTypesCallSiteWriter\n(Replaces CallSiteWriter)"]
            StaticTypesBinaryExpressionMultiTypeDispatcher["StaticTypesBinaryExpressionMultiTypeDispatcher\n(Replaces BinaryExpressionHelper)"]
            StaticTypesStatementWriter["StaticTypesStatementWriter\n(Enhanced StatementWriter)"]
            StaticTypesLambdaWriter["StaticTypesLambdaWriter\n(Generate native lambdas)"]
            StaticTypesMethodReferenceExpressionWriter["StaticTypesMethodReferenceExpressionWriter\n(Method reference bytecode)"]
        end
    end
    
    AST["Groovy AST (ClassNode)"] --> AsmClassGenerator
    AsmClassGenerator --> WriterController
    WriterController --> InvocationWriter
    WriterController --> StatementWriter
    WriterController --> BinaryExpressionHelper
    WriterController --> CallSiteWriter
    WriterController --> ClosureWriter
    WriterController --> LambdaWriter
    WriterController --> OperandStack
    WriterController --> CompileStack

    StaticInvocationWriter -.overrides.-> InvocationWriter
    StaticTypesCallSiteWriter -.overrides.-> CallSiteWriter
    StaticTypesBinaryExpressionMultiTypeDispatcher -.overrides.-> BinaryExpressionHelper
    StaticTypesStatementWriter -.enhances.-> StatementWriter
    StaticTypesLambdaWriter -.replaces.-> LambdaWriter
    StaticTypesMethodReferenceExpressionWriter -.enhances.-> WriterController
```

### Explanation

- **AsmClassGenerator** is the entry point that accepts the root `ClassNode` AST, sets up ASM's `ClassVisitor`, and orchestrates bytecode writing for the entire class.
- **WriterController** acts as a central orchestrator and shared state holder. It manages the current compilation unit, stacks (operand and compile), method visitor, and delegates to specialized writers.
- **InvocationWriter** and **CallSiteWriter** generate bytecode for method calls and property accesses, supporting both dynamic invocation and static.
- **BinaryExpressionHelper** emits bytecode for binary operators (e.g., arithmetic, comparison).
- **StatementWriter** generates bytecode for all statements like loops, conditionals, try/catch, and returns.
- **ClosureWriter** creates classes for Groovy closures.
- Static compilation uses specialized writers (`StaticInvocationWriter`, `StaticTypesCallSiteWriter`, etc.) to generate more efficient, direct bytecode avoiding dynamic dispatch and call site caching.
- The system maintains JVM stack and variable state using `OperandStack` and `CompileStack`.

Sources: [src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java:1-232](), [src/main/java/org/codehaus/groovy/classgen/asm/WriterController.java:1-179]()

## The Bytecode Generation Process

The key process follows a visitor pattern over the AST, with the class generator delegating node handling to writers that emit JVM instructions using ASM.

```mermaid
sequenceDiagram
    participant AST as AST Nodes (ClassNode, MethodNode, Statement)
    participant ACG as AsmClassGenerator
    participant WC as WriterController
    participant Writers as Various Writers
    participant MV as ASM MethodVisitor

    AST->>ACG: visitClass(ClassNode)
    ACG->>WC: init(AsmClassGenerator, Context, ClassVisitor, ClassNode)
    ACG->>MV: visit(version, access, className, signature, superName, interfaces)
    
    loop For each method/constructor in class
        AST->>ACG: visitMethod(MethodNode) / visitConstructor(ConstructorNode)
        ACG->>MV: visitMethod(access, name, descriptor, signature, exceptions)
        ACG->>WC: setMethodVisitor(MethodVisitor)
        
        loop For each statement/expression in method body
            AST->>Writers: visit(statement/expression)
            Writers->>MV: emit bytecode instructions
        end
        ACG->>MV: visitEnd() for method
    end

    ACG->>MV: visitEnd() (class)
```

### Class Generation Workflow

- `AsmClassGenerator` initializes the `WriterController` and ASM `ClassVisitor`.
- Generates class header (name, version, access flags, superclass, interfaces).
- Processes annotations and generics signatures.
- For interface classes, creates helper classes to facilitate callsites.
- Visits fields, constructors, methods in the class.
- Adds methods required by Groovy's MOP (Meta-Object Protocol).
- Finalizes and flushes call site arrays used for dynamic method dispatch.

Sources: [src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java:299-410]()

### Method and Constructor Generation

- Processes each method or constructor AST node.
- Creates method headers with access flags, method descriptor, and exceptions.
- Visits method code: emits bytecode for statements, expressions via writers.
- Properly handles verify and map variable scopes.
- Ensures bytecode flow includes correct return instructions.

Sources: [src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java:548-696]()

## Expression and Statement Handling

### Expression Handling

Groovy expressions are compiled to bytecode via specialized writers invoked by the `AsmClassGenerator`. The `WriterController` acts as intermediary.

```mermaid
flowchart TD
    ExpressionAST["Expression AST"] --> AsmClassGenerator
    
    AsmClassGenerator --> InvocationWriter["InvocationWriter\n(method/constructor calls)"]
    AsmClassGenerator --> BinaryExpressionHelper["BinaryExpressionHelper\n(binary ops)"]
    AsmClassGenerator --> CallSiteWriter["CallSiteWriter\n(property access, call sites)"]
    AsmClassGenerator --> ClosureWriter["ClosureWriter\n(closure classes)"]
    AsmClassGenerator --> LambdaWriter["LambdaWriter\n(lambda expressions)"]

    subgraph "Static Compilation Optimizations"
        InvocationWriter --> StaticInvocationWriter["StaticInvocationWriter"]
        CallSiteWriter --> StaticTypesCallSiteWriter["StaticTypesCallSiteWriter"]
        BinaryExpressionHelper --> StaticTypesBinaryExpressionMultiTypeDispatcher["StaticTypesBinaryExpressionMultiTypeDispatcher"]
        LambdaWriter --> StaticTypesLambdaWriter["StaticTypesLambdaWriter"]
    end

    StaticTypesBinaryExpressionMultiTypeDispatcher --> "Generated JVM Instructions (optimized primitives, direct calls)"
    StaticInvocationWriter --> "Direct JVM invocation instructions"
    StaticTypesCallSiteWriter --> "Optimized property access bytecode"
```

Key points:

- Dynamic mode uses `InvocationWriter` and `CallSiteWriter` to generate call site caching and runtime support.
- Static compilation replaces these with specialized writers generating direct method calls and JVM instructions.
- Binary expressions are handled by `BinaryExpressionHelper` or its static mode variant, optimizing arithmetic, logical, and comparison operations.
- Lambdas and method references have dedicated writers (`StaticTypesLambdaWriter`, `StaticTypesMethodReferenceExpressionWriter`) generating native JVM lambda bytecode with invokedynamic.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionHelper.java:130-170](), [src/main/java/org/codehaus/groovy/classgen/asm/InvocationWriter.java:90-146](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java:117-187]()

### Statement Handling

Statements are compiled using `StatementWriter`, which implements proper control flow, labels, and exception handling.

```mermaid
flowchart TD
    StatementAST["Statement AST"] --> StatementWriter
    
    StatementWriter --> IfStatement["If Statement\n(conditional branch)"]
    StatementWriter --> ForStatement["For Loop\n(iterations)"]
    StatementWriter --> WhileStatement["While Loop\n(conditional loops)"]
    StatementWriter --> TryCatchStatement["Try-Catch\n(exception handling)"]
    StatementWriter --> ReturnStatement["Return\n(method exit)"]
    
    IfStatement --> BytecodeLabelsJumps["Bytecode labels and jumps"]
    ForStatement --> BytecodeLabelsJumps
    WhileStatement --> BytecodeLabelsJumps
    TryCatchStatement --> ExceptionTable["Exception table entries"]
    ReturnStatement --> ReturnInstruction["Return instructions"]

    subgraph "Static Compilation Enhancements"
        StatementWriter --> StaticTypesStatementWriter["StaticTypesStatementWriter\n(Optimized loops)"]
    end
```

- `StatementWriter` manages variable scopes, pushes/pops stack frames, and emits JVM jumps and labels for flow control.
- Static compilation uses `StaticTypesStatementWriter` which optimizes loops and other patterns like for-in loops over arrays and collections.
- The enhanced static statement writer generates efficient iteration bytecode, reducing overhead.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/StatementWriter.java:64-244](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesStatementWriter.java:66-194]()

## Stack Management

Groovy manages JVM bytecode stack and variables through two specialized components coordinated by `WriterController`:

### OperandStack

- Tracks the current JVM operand stack height and types.
- Performs boxing/unboxing operations based on Groovy semantics.
- Supports implicit type coercion and casting.
- Helps with stack manipulations like dup, swap, and pop.

### CompileStack

- Maintains local variable scopes, supports pushes/pops for nested blocks.
- Manages labels for loops, breaks, continues and exception handlers.
- Handles synthetic variables and closure context variables.
- Ensures proper local variable indexing during compilation.

Together, these abstractions maintain correctness of JVM stack and local variable usage in generated bytecode.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/CompileStack.java:83-206]()

## Static Compilation Optimizations

Groovy's static compilation (`@CompileStatic`) optimizes bytecode generation aggressively by replacing dynamic calls and call site caching with direct JVM bytecode instructions and inlined method/field access.

### Direct Method Calls via StaticInvocationWriter

- Replaces dynamic invocation mechanisms with direct `INVOKEVIRTUAL`, `INVOKESTATIC`, or `INVOKESPECIAL` bytecode instructions.
- Handles constructor calls with resolved `ConstructorNode`.
- Uses bridge methods when accessing private members across classes.
- Avoids runtime resolution overhead during method invocation.

Source excerpt: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticInvocationWriter.java:106-334]()

### Optimized Property Access in StaticTypesCallSiteWriter

- Emits `GETFIELD` or `PUTFIELD` instructions directly when possible.
- Inlines getter and setter calls instead of dynamic dispatch.
- Special handling of map-based property access optimized as direct calls.
- Eliminates call site caching for better performance in static mode.

Source excerpt: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java:145-210](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java:425-487]()

### Primitive Operation Optimization

- `StaticTypesBinaryExpressionMultiTypeDispatcher` generates direct arithmetic instructions like `IADD`, `ISUB`.
- Reduces boxing/unboxing overhead by generating JVM-level instructions.
- Optimized bytecode for equality and comparison operators.
- Provides fast-path execution for common primitive types.

Source excerpt: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesBinaryExpressionMultiTypeDispatcher.java:94-129]()

### Enhanced Loop Generation

- `StaticTypesStatementWriter` generates optimized bytecode for for-in loops based on collection type.
- Array loops use indexed element access with efficient JVM instructions.
- Iteration over collections uses the `Iterator` interface directly.
- Supports Enumeration iteration as a special case.

Source excerpt: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesStatementWriter.java:85-114](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesStatementWriter.java:110-193]()

## Invokedynamic Support

Groovy supports JVM `invokedynamic` instruction to improve dynamic method invocation performance:

- When enabled, `WriterController` selects specialized writers:
    - `InvokeDynamicWriter` replaces `InvocationWriter`.
    - `IndyCallSiteWriter` replaces `CallSiteWriter`.
    - `IndyBinHelper` replaces `BinaryExpressionHelper`.

- This mode disables the static compilation fast-path optimizations for primitives to let JVM JIT optimize dynamic dispatch.

- `StaticTypesLambdaWriter` and `StaticTypesMethodReferenceExpressionWriter` generate bytecode for lambdas and method references using native `invokedynamic`-based constructs.

Source excerpt: [src/main/java/org/codehaus/groovy/classgen/asm/WriterController.java:100-142](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:78-144](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:87-135]()

## Example Bytecode Generation: Reference Comparison `a === b`

Groovy dynamically compiles a reference identity comparison `a === b` via a call to `ScriptBytecodeAdapter.compareIdentical()`. Static compilation replaces this call with a direct JVM `IF_ACMPEQ` bytecode instruction, allowing faster, native JVM bytecode execution.

| Compilation Mode     | Bytecode Strategy                                   |
|---------------------|----------------------------------------------------|
| Dynamic (default)    | Call to `ScriptBytecodeAdapter.compareIdentical()` |
| Static (`@CompileStatic`) | Direct JVM reference comparison (`IF_ACMPEQ`)       |
| Primitives           | Optimized instructions tailored to primitive types  |

This example illustrates how static compilation leverages JVM bytecode instructions to produce more efficient code by avoiding runtime dynamic dispatch.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionHelper.java:359-366]()

## Summary

Groovy's bytecode generation phase transforms the AST into executable JVM bytecode using the ASM library. The system revolves around `AsmClassGenerator` and `WriterController` coordinating modular writers dedicated to statements, expressions, method calls, closures, and lambdas.

Dynamic Groovy uses call site caching and runtime dispatch, while static compilation replaces these with direct JVM instructions, inlining, and optimized bytecode for primitive operations, property access and method invocations.

The architecture cleanly supports toggling between dynamic and static modes, as well as leveraging JVM features like `invokedynamic` for improved performance. Through these mechanisms, the Groovy compiler balances dynamic language flexibility with static performance when desired.

---

**Sources:**  
- src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java:1-232, 299-410, 548-696  
- src/main/java/org/codehaus/groovy/classgen/asm/WriterController.java:1-179, 100-142  
- src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionHelper.java:130-170, 359-366  
- src/main/java/org/codehaus/groovy/classgen/asm/InvocationWriter.java:90-146  
- src/main/java/org/codehaus/groovy/classgen/asm/StatementWriter.java:64-244  
- src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticInvocationWriter.java:106-334  
- src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java:117-187, 145-210, 425-487  
- src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesBinaryExpressionMultiTypeDispatcher.java:94-129  
- src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesStatementWriter.java:66-194  
- src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:78-144  
- src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:87-135

---

# Page: Meta-Programming

# Meta-Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/groovy/lang/Closure.java](src/main/java/groovy/lang/Closure.java)
- [src/main/java/groovy/lang/ExpandoMetaClass.java](src/main/java/groovy/lang/ExpandoMetaClass.java)
- [src/main/java/groovy/lang/MetaClassImpl.java](src/main/java/groovy/lang/MetaClassImpl.java)
- [src/main/java/groovy/lang/MetaMethod.java](src/main/java/groovy/lang/MetaMethod.java)
- [src/main/java/groovy/transform/stc/POJO.java](src/main/java/groovy/transform/stc/POJO.java)
- [src/main/java/org/codehaus/groovy/ast/ImportNode.java](src/main/java/org/codehaus/groovy/ast/ImportNode.java)
- [src/main/java/org/codehaus/groovy/ast/ModuleNode.java](src/main/java/org/codehaus/groovy/ast/ModuleNode.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/MopWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/MopWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/indy/sc/IndyStaticTypesMultiTypeDispatcher.java](src/main/java/org/codehaus/groovy/classgen/asm/indy/sc/IndyStaticTypesMultiTypeDispatcher.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesWriterController.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesWriterController.java)
- [src/main/java/org/codehaus/groovy/control/ModuleImportHelper.java](src/main/java/org/codehaus/groovy/control/ModuleImportHelper.java)
- [src/main/java/org/codehaus/groovy/control/customizers/ImportCustomizer.java](src/main/java/org/codehaus/groovy/control/customizers/ImportCustomizer.java)
- [src/main/java/org/codehaus/groovy/control/customizers/builder/ImportCustomizerFactory.java](src/main/java/org/codehaus/groovy/control/customizers/builder/ImportCustomizerFactory.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java](src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaMethod.java](src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaMethod.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java](src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/TransformMetaMethod.java](src/main/java/org/codehaus/groovy/runtime/metaclass/TransformMetaMethod.java)
- [src/spec/doc/core-domain-specific-languages.adoc](src/spec/doc/core-domain-specific-languages.adoc)
- [src/spec/doc/core-getting-started.adoc](src/spec/doc/core-getting-started.adoc)
- [src/spec/doc/core-metaprogramming.adoc](src/spec/doc/core-metaprogramming.adoc)
- [src/spec/doc/core-program-structure.adoc](src/spec/doc/core-program-structure.adoc)
- [src/spec/doc/design-patterns-in-groovy.adoc](src/spec/doc/design-patterns-in-groovy.adoc)
- [src/spec/doc/grape.adoc](src/spec/doc/grape.adoc)
- [src/spec/test/ClassDesignASTTransformsTest.groovy](src/spec/test/ClassDesignASTTransformsTest.groovy)
- [src/spec/test/CodeGenerationASTTransformsTest.groovy](src/spec/test/CodeGenerationASTTransformsTest.groovy)
- [src/spec/test/CustomizersTest.groovy](src/spec/test/CustomizersTest.groovy)
- [src/spec/test/DelegatesToSpecTest.groovy](src/spec/test/DelegatesToSpecTest.groovy)
- [src/spec/test/DesignPatternsTest.groovy](src/spec/test/DesignPatternsTest.groovy)
- [src/spec/test/PackageTest.groovy](src/spec/test/PackageTest.groovy)
- [src/spec/test/ScriptsAndClassesSpecTest.groovy](src/spec/test/ScriptsAndClassesSpecTest.groovy)
- [src/spec/test/gdk/ConfigSlurperTest.groovy](src/spec/test/gdk/ConfigSlurperTest.groovy)
- [src/spec/test/gdk/ExpandoTest.groovy](src/spec/test/gdk/ExpandoTest.groovy)
- [src/spec/test/gdk/ObservableTest.groovy](src/spec/test/gdk/ObservableTest.groovy)
- [src/spec/test/metaprogramming/ASTXFormSpecTest.groovy](src/spec/test/metaprogramming/ASTXFormSpecTest.groovy)
- [src/spec/test/metaprogramming/MyTransformToDebug.groovy](src/spec/test/metaprogramming/MyTransformToDebug.groovy)
- [src/test/groovy/bugs/Groovy11929.groovy](src/test/groovy/bugs/Groovy11929.groovy)
- [src/test/groovy/bugs/Groovy4193.groovy](src/test/groovy/bugs/Groovy4193.groovy)
- [src/test/groovy/bugs/Groovy6567.groovy](src/test/groovy/bugs/Groovy6567.groovy)
- [src/test/groovy/bugs/JavaClosureSubclassCallOverrideBug.java](src/test/groovy/bugs/JavaClosureSubclassCallOverrideBug.java)
- [src/test/groovy/gls/invocation/ClosureDelegationTest.groovy](src/test/groovy/gls/invocation/ClosureDelegationTest.groovy)
- [src/test/groovy/gls/invocation/MethodSelectionTest.groovy](src/test/groovy/gls/invocation/MethodSelectionTest.groovy)
- [src/test/groovy/groovy/ImportTest.groovy](src/test/groovy/groovy/ImportTest.groovy)
- [src/test/groovy/groovy/lang/MixinTest.groovy](src/test/groovy/groovy/lang/MixinTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/CombinedIndyAndStaticCompilationTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/CombinedIndyAndStaticCompilationTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompilationTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompilationTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/customizers/ImportCustomizerTest.groovy](src/test/groovy/org/codehaus/groovy/control/customizers/ImportCustomizerTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/customizers/builder/CompilerCustomizationBuilderTest.groovy](src/test/groovy/org/codehaus/groovy/control/customizers/builder/CompilerCustomizationBuilderTest.groovy)
- [src/test/groovy/org/codehaus/groovy/transform/traitx/Groovy11968.groovy](src/test/groovy/org/codehaus/groovy/transform/traitx/Groovy11968.groovy)

</details>



## Purpose and Scope

This document introduces Apache Groovy's meta-programming capabilities, which enable both runtime and compile-time modifications of classes and objects. Meta-programming is one of Groovy's hallmark features, allowing dynamic method interception, addition, and behavioral changes of classes or instances at runtime, as well as code generation during compilation.

We provide a high-level overview of core meta-programming concepts in Groovy here. Detailed coverage of the meta-class implementation, extension methods, and AST transformations is available on the child pages:

- [MetaClass Implementation](#3.1) — See for details on the MetaClass system for dynamic method dispatch and property/properties interception.
- [Extension Methods (DefaultGroovyMethods)](#3.2) — Explore how Groovy enriches standard Java classes dynamically via the Groovy Development Kit (GDK).
- [AST Transformations](#6.1) — (Linked from parent page table of contents) For compile-time meta-programming via source code transformations.

## Core Concepts of Groovy Meta-Programming

Groovy supports two main flavors of meta-programming:

- **Runtime Meta-Programming**: Alters class behavior dynamically as the program runs, enabling method and property interception, dynamic method addition, and fallbacks for missing methods/properties.
- **Compile-Time Meta-Programming**: Uses AST transformations to modify or generate code during compilation, offering static code generation and domain-specific language (DSL) support.

The primary mechanism for runtime meta-programming is the **MetaClass** system, which overlays each Groovy object and intercepts all method calls and property access. Together with hooks like `methodMissing()` and `propertyMissing()`, this machinery supports powerful dynamic language features.

### Runtime Meta-Programming Flavors

- **MetaClass-based method dispatch**: Groovy intercepts all method calls via the `MetaClass` and enables overriding the dispatch logic.
- **Dynamic method/property addition**: New methods or properties can be injected into classes or instances at runtime.
- **Missing method/property hooks**: Methods named `methodMissing()` and `propertyMissing()` provide fallback invocation when calls/properties don't exist formally.
- **Extension methods via GDK**: Groovy dynamically extends existing Java classes with rich APIs through default extension method classes.
- **Category classes**: Scoped runtime extensions using the `use` keyword allow temporary injection of methods into classes.

Sources: [src/spec/doc/core-metaprogramming.adoc:36-86](), [src/main/java/groovy/lang/MetaClassImpl.java:119-160]()

## Meta-Programming Architecture

### High-level Architecture Diagram

```mermaid
classDiagram
    class GroovyObject {
        <<interface>>
        +invokeMethod(String, Object[]): Object
        +getProperty(String): Object
        +setProperty(String, Object)
        +getMetaClass(): MetaClass
        +setMetaClass(MetaClass)
    }
    class MetaClass {
        <<interface>>
        +invokeMethod(Object, String, Object[]): Object
        +getProperty(Object, String): Object
        +setProperty(Object, String, Object)
        +getMetaMethods(): List~MetaMethod~
        +pickMethod(String, Class~[]~): MetaMethod
    }
    class MetaClassImpl {
        -MetaMethodIndex methodIndex
        +invokeMethod(Object, String, Object[]): Object
        +getProperty(Object, String): Object
        +setProperty(Object, String, Object)
        +registerInstanceMethod(String, Closure)
        +handleMissingMethod(...)
    }
    class ExpandoMetaClass {
        +registerInstanceMethod(String, Closure)
        +registerStaticMethod(String, Closure)
        +registerProperty(String, Closure getter, Closure setter)
        +enableGlobally()
        +disableGlobally()
    }
    class MetaMethod {
        +invoke(Object, Object[]): Object
        +isStatic(): boolean
        +getModifiers(): int
        +getReturnType(): Class
        +getParameterTypes(): Class~[]~
    }
    
    GroovyObject <|-- GroovyObjectSupport
    GroovyObject <.. MetaClass
    MetaClassImpl --|> MetaClass
    ExpandoMetaClass --|> MetaClassImpl
    MetaClassImpl "1" *-- "*" MetaMethod : contains
```

This architecture shows:

- `GroovyObject`: The interface implemented by Groovy objects, mediating method and property access.
- `MetaClass`: The abstraction over method dispatch and property access handlers.
- `MetaClassImpl`: The default runtime meta-class implementing dynamic dispatch with method indices and hooks for missing methods.
- `ExpandoMetaClass`: A flexible MetaClass subclass enabling easy dynamic addition of methods and properties.
- `MetaMethod`: Representations of meta-level methods used during dispatch.

Sources: [src/spec/doc/core-metaprogramming.adoc:40-85](), [src/main/java/groovy/lang/MetaClassImpl.java:123-160](), [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java:31-156]()

### Method Dispatch Flowchart

```mermaid
flowchart TD
    A["Groovy Method Call\n(obj.method(args))"] --> B["Get obj.metaClass"]
    B --> C{"Method Exists?"}
    C -->|Yes| D["Invoke metaClass.invokeMethod(obj, methodName, args)"]
    C -->|No| E{"methodMissing() defined?"}
    E -->|Yes| F["Invoke metaClass.invokeMissingMethod(obj, methodName, args)"]
    E -->|No| G["Throw MissingMethodException"]

    H["Property Access\n(obj.prop)"] --> I["Get obj.metaClass"]
    I --> J{"Property Exists?"}
    J -->|Yes| K["Invoke metaClass.getProperty(obj, prop)"]
    J -->|No| L{"propertyMissing() defined?"}
    L -->|Yes| M["Invoke metaClass.invokeMissingProperty(obj, prop)"]
    L -->|No| N["Throw MissingPropertyException"]
```

This illustrates Groovy's interception mechanism at runtime using the `MetaClass`. Method and property calls are first checked for existence; if not found, fallback hooks `methodMissing` or `propertyMissing` are invoked.

Sources: [src/spec/doc/core-metaprogramming.adoc:49-86]()

## Key Meta-Programming Features

### MetaClass

The `MetaClass` interface is the core API representing the meta-object for Groovy classes and instances. Every Groovy object delegates method calls and property access to its `MetaClass`.

You can get or set the meta-class of an object via:

```groovy
def obj = new MyClass()
obj.metaClass.newMethod = { -> "Hello from newMethod" }
```

The `MetaClass` typically provides:

- `invokeMethod(Object, String, Object[])` — core method invocation.
- `getProperty(Object, String)` and `setProperty(Object, String, Object)` — property interception.
- Methods for meta-method discovery like `respondsTo()`.

For the default `MetaClass` implementation details, including the method indexing and caching strategies for dispatch, see [MetaClass Implementation](#3.1).

Sources: [src/main/java/groovy/lang/MetaClassImpl.java:119-160](), [src/spec/doc/core-metaprogramming.adoc:88-158]()

### ExpandoMetaClass

Groovy provides `ExpandoMetaClass`, a more flexible variant that eases runtime modification by allowing registration of new methods and properties dynamically:

```mermaid
flowchart LR
    subgraph "ExpandoMetaClass Usage"
        A["Enable Globally via ExpandoMetaClass.enableGlobally()"]
        B["Modify Classes by registering new methods or properties"]
        C["Disable Globally via ExpandoMetaClass.disableGlobally()"]
        A --> B --> C
    end
    
    subgraph "Modification Methods"
        D["registerInstanceMethod(String, Closure)"]
        E["registerStaticMethod(String, Closure)"]
        F["registerProperty(String, Closure getter, Closure setter)"]
    end
    
    B --> D
    B --> E
    B --> F
```

`ExpandoMetaClass` supports global activation/deactivation and fine-grained method/property injection.

Sources: [src/test/groovy/bugs/Groovy5272Bug.groovy:82-123](), [src/main/java/groovy/lang/ExpandoMetaClass.java]()

### Method & Property Missing Hooks

Groovy supports fallback hooks that are invoked when a method or property is missing:

- `methodMissing(String name, Object args)` — called when no method matches.
- `propertyMissing(String name)` — called when a property gets accessed but does not exist for reading.
- `propertyMissing(String name, Object value)` — called when a property is assigned but does not exist.

These hooks facilitate dynamic delegation and dynamic proxies, enhancing Groovy's metaprogramming abilities.

### Category Classes and `use` Blocks

Groovy also supports scoped extension methods called *category classes*. Using the `use` keyword with category classes, methods can be temporarily added to classes within a limited scope:

```groovy
class StringCategory {
    static String shout(String self) {
        self.toUpperCase() + "!"
    }
}

use(StringCategory) {
    assert "hello".shout() == "HELLO!"
}
```

Category methods only apply within the `use` block, avoiding global pollution.

Sources: [src/spec/doc/core-metaprogramming.adoc:40-86]()

## Extension Methods and the Groovy Development Kit (GDK)

Groovy extends many standard Java classes at runtime with a rich set of additional methods, collectively called *extension methods*, through the Groovy Development Kit (GDK).

Key pattern:

- Extension methods are implemented as static methods in classes such as:
  - `DefaultGroovyMethods`
  - `ArrayGroovyMethods`
  - `StringGroovyMethods`
  - and others

- Groovy dynamically adds these as instance methods to the extended classes via the meta-class system, enabling idiomatic Groovy syntax on Java core types.

### Extension Method Classes and Target Types Diagram

```mermaid
flowchart TB
    subgraph "Extension Method Classes (GDK)"
        DGM["DefaultGroovyMethods"]
        AGM["ArrayGroovyMethods"]
        SGM["StringGroovyMethods"]
        NGM["NumberGroovyMethods"]
        Other["Other Extension Classes"]
    end
    
    subgraph "Target Classes Extended"
        Object["java.lang.Object"]
        String["java.lang.String"]
        Number["java.lang.Number"]
        Collection["java.util.Collection"]
        Map["java.util.Map"]
        Array["Array types"]
        File["java.io.File"]
    end
    
    DGM --> Object
    DGM --> Collection
    DGM --> Map
    AGM --> Array
    SGM --> String
    NGM --> Number
```

These runtime extensions provide numerous utilities, enhancing Java types with Groovy idioms like GString support, collection methods, file handling, and functional programming constructs.

For comprehensive details, see [Extension Methods (DefaultGroovyMethods)](#3.2).

Sources: [src/test/groovy/bugs/Groovy3818Bug.groovy:24-49](), [src/test/groovy/bugs/Groovy8026Bug.groovy:24-36]()

## Meta-Programming Use Cases

Groovy's meta-programming enables various powerful programming techniques:

1. **Runtime Method Addition:**

   Add new methods to existing classes or objects at runtime.

   ```groovy
   String.metaClass.shout = { -> delegate.toUpperCase() + "!" }
   assert "hello".shout() == "HELLO!"
   ```

2. **Method Interception:**

   Intercept method calls to add logging, validation, or alter behavior.

   ```groovy
   String.metaClass.invokeMethod = { String name, args ->
       println "Calling method: $name"
       def result = String.metaClass.getMetaMethod(name, args).invoke(delegate, args)
       println "Result: $result"
       return result
   }
   ```

3. **Testing and Mocking:**

   Create test mocks and stubs by overriding methods dynamically.

   ```groovy
   def stub = new StubFor(SomeClass)
   stub.demand.someMethod(1..3) { arg -> "Stubbed result for $arg" }
   stub.use {
       def instance = new SomeClass()
       assert instance.someMethod("test") == "Stubbed result for test"
   }
   ```

4. **Domain-Specific Languages (DSLs):**

   Build expressive DSLs by intercepting method calls and properties for dynamic behavior.

   ```groovy
   class DSLBuilder {
       def methodMissing(String name, args) {
           println "Processing $name with args: $args"
       }
   }

   def dsl = new DSLBuilder()
   dsl.create(name: "Task", priority: "high")
   ```

Sources: [src/spec/doc/core-metaprogramming.adoc:36-86](), [src/test/groovy/bugs/Groovy2271Bug.groovy:27-40]()

## Performance Considerations

Meta-programming adds flexibility but comes with runtime costs:

- Dynamic method dispatch through the meta-class system is slower than static dispatch.
- Fallbacks like `methodMissing` incur extra overhead.
- Modifying the meta-class dynamically affects JVM optimizations like inlining.

For high-performance scenarios, consider:

- Limiting meta-programming to non-critical code
- Using static compilation (`@CompileStatic`) where possible
- Caching meta-method lookups to minimize repeated cost

## Integration with Static Compilation

Groovy's meta-programming is primarily dynamic, but static compilation provides options to customize or restrict meta-programming usage:

- Type checking extensions can integrate compile-time checks
- Static extension methods can be added for compile-time usage
- Compile-time AST transformations effectively generate or rewrite code before runtime resolution

Static compilation sometimes disables features like runtime methodMissing interception for safety and performance.

See the [Static Type Checking System](#2.1) for details on the static compilation and type checking interplay.

## Summary

Groovy's meta-programming system is foundational for its dynamic capabilities, enabling runtime modifications and extensions to classes and objects. The key pillars are:

- **MetaClass system** for method dispatch and property interception
- **ExpandoMetaClass** for easy runtime method/property addition
- **Missing method/property hooks** providing fallback dynamic behavior
- **Category classes and `use` blocks** for scoped behavior injection
- **Extension methods (GDK)** enriching Java types dynamically

Together, these features empower dynamic languages constructs, DSLs, testing utilities, and flexible application design.

For deep dives, follow the child pages:

- [MetaClass Implementation](#3.1)
- [Extension Methods (DefaultGroovyMethods)](#3.2)
- [AST Transformations](#6.1)

---

Sources:  
[src/spec/doc/core-metaprogramming.adoc:36-86](),  
[src/main/java/groovy/lang/MetaClassImpl.java:119-160](),  
[src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java:31-156](),  
[src/test/groovy/bugs/Groovy2271Bug.groovy:27-40](),  
[src/test/groovy/bugs/Groovy3818Bug.groovy:24-49](),  
[src/test/groovy/bugs/Groovy8026Bug.groovy:24-36](),  
[src/test/groovy/bugs/Groovy5272Bug.groovy:82-123](),  
[src/main/java/groovy/lang/ExpandoMetaClass.java](),  
[src/spec/doc/core-getting-started.adoc:25-100]()

---

# Page: MetaClass Implementation

# MetaClass Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/groovy/lang/Closure.java](src/main/java/groovy/lang/Closure.java)
- [src/main/java/groovy/lang/ExpandoMetaClass.java](src/main/java/groovy/lang/ExpandoMetaClass.java)
- [src/main/java/groovy/lang/MetaClassImpl.java](src/main/java/groovy/lang/MetaClassImpl.java)
- [src/main/java/groovy/lang/MetaMethod.java](src/main/java/groovy/lang/MetaMethod.java)
- [src/main/java/groovy/transform/stc/POJO.java](src/main/java/groovy/transform/stc/POJO.java)
- [src/main/java/org/codehaus/groovy/GroovyException.java](src/main/java/org/codehaus/groovy/GroovyException.java)
- [src/main/java/org/codehaus/groovy/GroovyExceptionInterface.java](src/main/java/org/codehaus/groovy/GroovyExceptionInterface.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/MopWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/MopWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/indy/sc/IndyStaticTypesMultiTypeDispatcher.java](src/main/java/org/codehaus/groovy/classgen/asm/indy/sc/IndyStaticTypesMultiTypeDispatcher.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesWriterController.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesWriterController.java)
- [src/main/java/org/codehaus/groovy/reflection/CacheAccessControlException.java](src/main/java/org/codehaus/groovy/reflection/CacheAccessControlException.java)
- [src/main/java/org/codehaus/groovy/reflection/CachedClass.java](src/main/java/org/codehaus/groovy/reflection/CachedClass.java)
- [src/main/java/org/codehaus/groovy/reflection/CachedConstructor.java](src/main/java/org/codehaus/groovy/reflection/CachedConstructor.java)
- [src/main/java/org/codehaus/groovy/reflection/CachedField.java](src/main/java/org/codehaus/groovy/reflection/CachedField.java)
- [src/main/java/org/codehaus/groovy/reflection/CachedMethod.java](src/main/java/org/codehaus/groovy/reflection/CachedMethod.java)
- [src/main/java/org/codehaus/groovy/reflection/ClassInfo.java](src/main/java/org/codehaus/groovy/reflection/ClassInfo.java)
- [src/main/java/org/codehaus/groovy/reflection/MixinInMetaClass.java](src/main/java/org/codehaus/groovy/reflection/MixinInMetaClass.java)
- [src/main/java/org/codehaus/groovy/reflection/ParameterTypes.java](src/main/java/org/codehaus/groovy/reflection/ParameterTypes.java)
- [src/main/java/org/codehaus/groovy/reflection/ReflectionCache.java](src/main/java/org/codehaus/groovy/reflection/ReflectionCache.java)
- [src/main/java/org/codehaus/groovy/reflection/ReflectionUtils.java](src/main/java/org/codehaus/groovy/reflection/ReflectionUtils.java)
- [src/main/java/org/codehaus/groovy/runtime/ArrayUtil.java](src/main/java/org/codehaus/groovy/runtime/ArrayUtil.java)
- [src/main/java/org/codehaus/groovy/runtime/InvokerHelper.java](src/main/java/org/codehaus/groovy/runtime/InvokerHelper.java)
- [src/main/java/org/codehaus/groovy/runtime/ScriptBytecodeAdapter.java](src/main/java/org/codehaus/groovy/runtime/ScriptBytecodeAdapter.java)
- [src/main/java/org/codehaus/groovy/runtime/callsite/PlainObjectMetaMethodSite.java](src/main/java/org/codehaus/groovy/runtime/callsite/PlainObjectMetaMethodSite.java)
- [src/main/java/org/codehaus/groovy/runtime/callsite/PogoMetaMethodSite.java](src/main/java/org/codehaus/groovy/runtime/callsite/PogoMetaMethodSite.java)
- [src/main/java/org/codehaus/groovy/runtime/callsite/PojoMetaMethodSite.java](src/main/java/org/codehaus/groovy/runtime/callsite/PojoMetaMethodSite.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java](src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaMethod.java](src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaMethod.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaClassRegistryImpl.java](src/main/java/org/codehaus/groovy/runtime/metaclass/MetaClassRegistryImpl.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java](src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/TransformMetaMethod.java](src/main/java/org/codehaus/groovy/runtime/metaclass/TransformMetaMethod.java)
- [src/main/java/org/codehaus/groovy/transform/stc/AbstractExtensionMethodCache.java](src/main/java/org/codehaus/groovy/transform/stc/AbstractExtensionMethodCache.java)
- [src/main/java/org/codehaus/groovy/transform/stc/AbstractTypeCheckingExtension.java](src/main/java/org/codehaus/groovy/transform/stc/AbstractTypeCheckingExtension.java)
- [src/main/java/org/codehaus/groovy/transform/stc/DefaultTypeCheckingExtension.java](src/main/java/org/codehaus/groovy/transform/stc/DefaultTypeCheckingExtension.java)
- [src/main/java/org/codehaus/groovy/transform/stc/DelegationMetadata.java](src/main/java/org/codehaus/groovy/transform/stc/DelegationMetadata.java)
- [src/main/java/org/codehaus/groovy/transform/stc/EnumTypeCheckingExtension.java](src/main/java/org/codehaus/groovy/transform/stc/EnumTypeCheckingExtension.java)
- [src/main/java/org/codehaus/groovy/transform/stc/ExtensionMethodCache.java](src/main/java/org/codehaus/groovy/transform/stc/ExtensionMethodCache.java)
- [src/main/java/org/codehaus/groovy/transform/stc/ExtensionMethodNode.java](src/main/java/org/codehaus/groovy/transform/stc/ExtensionMethodNode.java)
- [src/main/java/org/codehaus/groovy/transform/stc/GroovyTypeCheckingExtensionSupport.java](src/main/java/org/codehaus/groovy/transform/stc/GroovyTypeCheckingExtensionSupport.java)
- [src/main/java/org/codehaus/groovy/transform/stc/Receiver.java](src/main/java/org/codehaus/groovy/transform/stc/Receiver.java)
- [src/main/java/org/codehaus/groovy/transform/stc/SecondPassExpression.java](src/main/java/org/codehaus/groovy/transform/stc/SecondPassExpression.java)
- [src/main/java/org/codehaus/groovy/transform/stc/SharedVariableCollector.java](src/main/java/org/codehaus/groovy/transform/stc/SharedVariableCollector.java)
- [src/main/java/org/codehaus/groovy/transform/stc/TraitTypeCheckingExtension.java](src/main/java/org/codehaus/groovy/transform/stc/TraitTypeCheckingExtension.java)
- [src/main/java/org/codehaus/groovy/transform/stc/TypeCheckingContext.java](src/main/java/org/codehaus/groovy/transform/stc/TypeCheckingContext.java)
- [src/main/java/org/codehaus/groovy/transform/stc/TypeCheckingExtension.java](src/main/java/org/codehaus/groovy/transform/stc/TypeCheckingExtension.java)
- [src/main/java/org/codehaus/groovy/transform/stc/UnionTypeClassNode.java](src/main/java/org/codehaus/groovy/transform/stc/UnionTypeClassNode.java)
- [src/main/java/org/codehaus/groovy/vmplugin/VMPlugin.java](src/main/java/org/codehaus/groovy/vmplugin/VMPlugin.java)
- [src/main/java/org/codehaus/groovy/vmplugin/VMPluginFactory.java](src/main/java/org/codehaus/groovy/vmplugin/VMPluginFactory.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v10/Java10.java](src/main/java/org/codehaus/groovy/vmplugin/v10/Java10.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v16/Java16.java](src/main/java/org/codehaus/groovy/vmplugin/v16/Java16.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v16/ProxyDefaultMethodHandle.java](src/main/java/org/codehaus/groovy/vmplugin/v16/ProxyDefaultMethodHandle.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v17/Java17.java](src/main/java/org/codehaus/groovy/vmplugin/v17/Java17.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v8/IndyGuardsFiltersAndSignatures.java](src/main/java/org/codehaus/groovy/vmplugin/v8/IndyGuardsFiltersAndSignatures.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v8/Java8.java](src/main/java/org/codehaus/groovy/vmplugin/v8/Java8.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v8/Selector.java](src/main/java/org/codehaus/groovy/vmplugin/v8/Selector.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v8/TypeHelper.java](src/main/java/org/codehaus/groovy/vmplugin/v8/TypeHelper.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v9/Java9.java](src/main/java/org/codehaus/groovy/vmplugin/v9/Java9.java)
- [src/spec/test/builder/NodeBuilderTest.groovy](src/spec/test/builder/NodeBuilderTest.groovy)
- [src/test/groovy/bugs/Groovy10535.groovy](src/test/groovy/bugs/Groovy10535.groovy)
- [src/test/groovy/bugs/Groovy11126.groovy](src/test/groovy/bugs/Groovy11126.groovy)
- [src/test/groovy/bugs/Groovy11568.groovy](src/test/groovy/bugs/Groovy11568.groovy)
- [src/test/groovy/bugs/Groovy11782.groovy](src/test/groovy/bugs/Groovy11782.groovy)
- [src/test/groovy/bugs/Groovy11929.groovy](src/test/groovy/bugs/Groovy11929.groovy)
- [src/test/groovy/bugs/Groovy11930.groovy](src/test/groovy/bugs/Groovy11930.groovy)
- [src/test/groovy/bugs/Groovy6567.groovy](src/test/groovy/bugs/Groovy6567.groovy)
- [src/test/groovy/bugs/Groovy8283.groovy](src/test/groovy/bugs/Groovy8283.groovy)
- [src/test/groovy/bugs/Groovy8444.groovy](src/test/groovy/bugs/Groovy8444.groovy)
- [src/test/groovy/bugs/JavaClosureSubclassCallOverrideBug.java](src/test/groovy/bugs/JavaClosureSubclassCallOverrideBug.java)
- [src/test/groovy/gls/invocation/ClosureDelegationTest.groovy](src/test/groovy/gls/invocation/ClosureDelegationTest.groovy)
- [src/test/groovy/gls/invocation/MethodSelectionTest.groovy](src/test/groovy/gls/invocation/MethodSelectionTest.groovy)
- [src/test/groovy/groovy/lang/MixinTest.groovy](src/test/groovy/groovy/lang/MixinTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/CombinedIndyAndStaticCompilationTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/CombinedIndyAndStaticCompilationTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompilationTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompilationTest.groovy)
- [src/test/groovy/org/codehaus/groovy/runtime/InvokeMethodTest.java](src/test/groovy/org/codehaus/groovy/runtime/InvokeMethodTest.java)
- [src/test/groovy/org/codehaus/groovy/transform/stc/SignatureCodecTest.groovy](src/test/groovy/org/codehaus/groovy/transform/stc/SignatureCodecTest.groovy)
- [src/test/groovy/org/codehaus/groovy/transform/stc/UnionTypeClassNodeTest.groovy](src/test/groovy/org/codehaus/groovy/transform/stc/UnionTypeClassNodeTest.groovy)
- [src/test/groovy/org/codehaus/groovy/transform/traitx/Groovy11968.groovy](src/test/groovy/org/codehaus/groovy/transform/traitx/Groovy11968.groovy)
- [subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/Dates.java](subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/Dates.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroMethodsCache.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroMethodsCache.java)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/MarkupBuilderTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/MarkupBuilderTest.groovy)

</details>



## Purpose and Scope

This document details the implementation of Groovy's MetaClass system, which forms the foundation of Groovy's meta-programming capabilities. It explains how the MetaClass infrastructure supports dynamic method dispatch and property access, and how the key components - `MetaClassImpl`, `ExpandoMetaClass`, `MetaClassRegistry`, and the reflection-based layers - collaborate to enable runtime flexibility.

## Overview of the MetaClass System

In Groovy, every class (including Java classes) is associated with a `MetaClass` instance that governs its runtime behavior: method calls, property access, constructor invocation, and dynamic metaprogramming such as adding methods at runtime.

The key interfaces and classes:

- **MetaClass**: Interface defining the behavior for calling methods, getting and setting properties, and querying method existence.
- **MetaClassImpl**: The core default implementation of `MetaClass` that relies on reflection caches for method/property lookup.
- **ExpandoMetaClass**: A subclass of `MetaClassImpl` that allows modification at runtime by adding/removing methods and properties dynamically.
- **MetaClassRegistry**: Manages the association from Java `Class` to `MetaClass` instances, caching and serving them on demand.

```mermaid
classDiagram
    class MetaClass {
        <<interface>>
        +invokeMethod(Object object, String methodName, Object[] arguments)
        +getProperty(Object object, String property)
        +setProperty(Object object, String property, Object newValue)
        +getStaticMetaMethod(String name, Object[] args)
        +respondsTo(Object obj, String name, Object[] args)
    }
    
    class MetaClassImpl {
        -Class theClass
        -CachedClass theCachedClass
        -MetaMethodIndex methodIndex
        +invokeMethod(Object object, String methodName, Object[] arguments)
        +getProperty(Object object, String property)
        +setProperty(Object object, String property, Object newValue)
        +initialize()
    }
    
    class ExpandoMetaClass {
        -boolean initialized
        +registerInstanceMethod(String name, Closure closure)
        +registerStaticMethod(String name, Closure closure)
        +registerProperty(String name, GetterAndSetter getterAndSetter)
        +initialize()
    }
    
    class MetaMethod {
        <<abstract>>
        +invoke(Object object, Object[] arguments)
        +isStatic()
        +getModifiers()
        +getName()
    }
    
    MetaClass <|.. MetaClassImpl : implements
    MetaClassImpl <|-- ExpandoMetaClass : extends
    MetaClassImpl o-- "many" MetaMethod : contains
```

Sources: [src/main/java/groovy/lang/MetaClassImpl.java:19-235](), [src/main/java/groovy/lang/ExpandoMetaClass.java:1-250](), [src/main/java/groovy/lang/MetaClass.java:1-150]()

---

## Core Components

### MetaClassImpl

`MetaClassImpl` is the standard implementation of the `MetaClass` interface and the main runtime dispatcher for Groovy method and property access. It encapsulates:

- A reference to the actual `Class<?>` it manages (`theClass`)
- A `CachedClass` wrapper around theClass, which caches Java reflection data
- A `MetaMethodIndex` for fast method retrieval
- Caching layers for constructors, getters, and setters
- Special handling for `methodMissing`, `propertyMissing`, and `invokeMethod` hooks for Groovy's dynamic dispatch fallbacks
- Ability to handle static method dispatch as well as instance dispatch

On method invocation, `invokeMethod` follows this sequence:

1. Attempts to find the method in cache or reflective data.
2. If method not found, looks for dynamic methods, `methodMissing` handlers.
3. Handles special cases such as calling of Groovy categories or expansion methods.
4. Throws `MissingMethodException` if no suitable method is found.

```mermaid
flowchart TD
    subgraph "MetaClassImpl Method Resolution"
        A["Method Call: obj.method(args)"] --> B["invokeMethod(obj, 'method', args)"]
        B --> C{"Is method\nin cache?"}
        C -->|"Yes"| D["Invoke cached method"]
        C -->|"No"| E["Search for method"]
        E --> F{"Method\nfound?"}
        F -->|"Yes"| G["Cache method"]
        G --> D
        F -->|"No"| H{"methodMissing\nexists?"}
        H -->|"Yes"| I["Invoke methodMissing"]
        H -->|"No"| J["Throw MissingMethodException"]
    end
```

Besides methods, `MetaClassImpl` also manages property access similarly by looking for fields, getter/setter methods, dynamic properties, and `propertyMissing` hooks.

Sources: [src/main/java/groovy/lang/MetaClassImpl.java:124-500](), [src/main/java/groovy/lang/MetaClassImpl.java:1800-1950]()

---

### ExpandoMetaClass

`ExpandoMetaClass` extends `MetaClassImpl` to support runtime modification of types. It allows adding/removing instance and static methods, properties, and replacing existing methods dynamically.

Key behaviors:

- Internally keeps maps of added methods and properties.
- When method/property lookup occurs, checks these dynamic maps first before falling back.
- Can be globally enabled to affect all classes or applied to specific classes or objects.
- Once initialized, it optimizes dispatch by generating optimizer classes for faster calls.

Typical usage involves registering closures as methods or property getters/setters:

```groovy
def emc = new ExpandoMetaClass(SomeClass, false, true)
emc.registerInstanceMethod("greet", { name -> "Hello, $name!" })
emc.initialize()
GroovySystem.metaClassRegistry.setMetaClass(SomeClass, emc)
```

```mermaid
sequenceDiagram
    participant App as "Application"
    participant EMC as "ExpandoMetaClass"
    participant Class as "Target Class"
    participant Obj as "Object Instance"
    
    App->>EMC: enableGlobally()
    App->>Class: metaClass.newMethod = { ... }
    App->>Obj: object.newMethod()
    Obj->>EMC: invokeMethod("newMethod", args)
    EMC->>Obj: execute closure
    Obj-->>App: return result
    App->>EMC: disableGlobally()
```

Sources: [src/main/java/groovy/lang/ExpandoMetaClass.java:10-200](), [src/test/groovy/bugs/Groovy5272Bug.groovy:80-130]()

---

## Method Dispatch Mechanism

When a method is invoked on a Groovy object, the system dispatches through the object's `MetaClass` as follows:

1. Retrieve the `MetaClass` for the object's runtime class from `MetaClassRegistry`.
2. Call `MetaClass.invokeMethod(receiver, methodName, args)`
3. The `MetaClassImpl` attempts to find the method:
   - Caches results in a `MetaMethodIndex` keyed by method name and parameter types.
   - Checks instance methods, methods added dynamically, and DefaultGroovyMethods.
   - For static dispatch, similar caching and search happen in the static method map.
4. If unsuccessful, calls Groovy's fallback `methodMissing`
5. If still unresolved, throws appropriate exceptions

This layered lookup allows method dynamicity without sacrificing performance due to extensive caching at multiple levels, including call-site caching and inline caching.

```mermaid
flowchart LR
    subgraph "Method Dispatch Process"
        A["Method call on object"] --> B["Get MetaClass from Registry"]
        B --> C["invokeMethod(object, methodName, args)"]
        C --> D["Lookup method in MetaMethodIndex"]
        D --> E{"Method found?"}
        E -->|"Yes"| F["Invoke cached method"]
        E -->|"No"| G["Invoke methodMissing or throw"]
        F --> H["Return result"]
        G --> H
    end
```

Sources: [src/main/java/groovy/lang/MetaClassImpl.java:124-400](), [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java:30-160]()

---

## Property Access Mechanism

Property access in Groovy is similarly dispatched through the MetaClass, supporting field access, property getter/setters, dynamic properties, and the `propertyMissing` hooks.

1. Call `MetaClass.getProperty(object, propertyName)` or `setProperty(...)`
2. Lookup procedure:
   - Check bean-style getter/setter methods (`getProperty()`, `setProperty()`)
   - Check fields directly
   - Check ExpandoMetaClass dynamic properties
   - Fallback to `propertyMissing` if defined in the class
3. If none found, throw `MissingPropertyException`

This uniform property system allows seamless Groovy-style property access on Java objects and dynamic Groovy objects.

```mermaid
flowchart TD
    subgraph "Property Access Flow"
        A["Access obj.property"] --> B["getProperty(obj, 'property')"]
        B --> C{"Field exists?"}
        C -->|"Yes"| D["Return field value"]
        C -->|"No"| E{"Getter method exists?"}
        E -->|"Yes"| F["Call getter method"]
        E -->|"No"| G{"Dynamic property exists?"}
        G -->|"Yes"| H["Return dynamic property"]
        G -->|"No"| I{"propertyMissing exists?"}
        I -->|"Yes"| J["Call propertyMissing"]
        I -->|"No"| K["Throw MissingPropertyException"]
    end
```

Sources: [src/main/java/groovy/lang/MetaClassImpl.java:124-400](), [src/main/java/groovy/lang/ExpandoMetaClass.java:150-240]()

---

## MetaClass Registry

`MetaClassRegistryImpl` is the default implementation of the `MetaClassRegistry` interface responsible for managing and caching MetaClass instances associated with Java classes. It:

- Maintains maps from `Class<?>` to `MetaClass` instances.
- Lazily constructs default `MetaClassImpl` instances on demand.
- Supports removing and replacing MetaClass entries.
- Supports registration of global extension modules (e.g., DefaultGroovyMethods).
- Handles global enabling/disabling of expando meta-programming.

```mermaid
classDiagram
    class MetaClassRegistry {
        <<interface>>
        +getMetaClass(Class)
        +setMetaClass(Class, MetaClass)
        +removeMetaClass(Class)
    }
    
    class MetaClassRegistryImpl {
        -Map~Class, MetaClass~ metaClassMap
        +getMetaClass(Class theClass)
        +setMetaClass(Class theClass, MetaClass metaClass)
        +removeMetaClass(Class theClass)
        +createMetaClass(Class theClass)
    }
    
    class GroovySystem {
        +getMetaClassRegistry() : MetaClassRegistry
    }
    
    MetaClassRegistry <|.. MetaClassRegistryImpl : implements
    GroovySystem --> MetaClassRegistry : provides
```

The registry serves as the entry point for Groovy's meta-programming dispatch system.

Sources: [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaClassRegistryImpl.java:50-180](), [src/main/java/groovy/lang/GroovySystem.java:30-70]()

---

## Reflection Layer and Caching

To optimize reflection performance, Groovy uses reflection caching classes:

- `CachedClass`: Caches reflection data about a Java class's fields, methods, and constructors.
- `CachedMethod` and `CachedConstructor`: Wrap Java reflection `Method` and `Constructor` objects with extra metadata and lookup optimizations.
- `MetaMethodIndex`: Organizes methods by name/class for O(1) method cache retrieval.

The reflection caches are lazily initialized on first access and leverage `LazyReference` pools with soft references for caching and GC friendliness.

```mermaid
flowchart LR
    CachedClass["CachedClass"] -->|Contains| CachedMethod["CachedMethod[]"]
    CachedClass -->|Contains| CachedConstructor["CachedConstructor[]"]
    MetaMethodIndex["MetaMethodIndex"] -->|Caches methods by name| CachedMethod
    MetaClassImpl -->|Uses| CachedClass
    MetaClassImpl -->|Uses| MetaMethodIndex
```

Sources: [src/main/java/org/codehaus/groovy/reflection/CachedClass.java:50-180](), [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java:30-130]()

---

## Handling Closures

Closures have specialized MetaClass implementations via `ClosureMetaClass`, which inherits from `MetaClassImpl`. Groovy:

- Provides meta-methods specialized for calling closures (`doCall` and `call` methods)
- Supports method resolution that considers closure delegation strategies (`OWNER_FIRST`, `DELEGATE_FIRST`, etc.)
- Caches closure-related methods for quick invocation
- Closures are first-class objects with their own meta-class reflecting their dynamic nature

```mermaid
classDiagram
    class Closure {
        +doCall(...)
        +call(...)
        +setDelegate(Object)
        +setResolveStrategy(int)
    }
    
    class ClosureMetaClass {
        +invokeMethod(...)
        +getProperty(...)
        +setProperty(...)
    }
    
    ClosureMetaClass <|-- MetaClassImpl
    Closure ..> ClosureMetaClass : uses
```

Sources: [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java:20-150](), [src/main/java/groovy/lang/Closure.java:50-200]()

---

## Static Fields and Interface Constants Resolution

Groovy's MetaClass supports special logic for static fields and constants declared in interfaces. When accessing static properties:

- If a field constant is defined on an interface, it is resolved directly even if the field is inherited from a parent interface.
- The MetaClass implementation ensures correct resolution of interface constants along the inheritance chain.
- This is important for Groovy scripts accessing constants defined on Java interface types.

```mermaid
flowchart TD
    A["Access InterfaceX.CONSTANT"] --> B["Get MetaClass for InterfaceX"]
    B --> C{"Constant declared?"}
    C -->|"Yes"| D["Return constant value"]
    C -->|"No"| E{"Parent interface?"}
    E -->|"Yes"| B
    E -->|"No"| F["Throw MissingPropertyException"]
```

Sources: [src/main/java/groovy/lang/MetaClassImpl.java:1575-1650]()

---

## Implementation Optimizations

Groovy's MetaClass implementation includes several important optimizations:

- **Fast method cache:** Caches resolved methods keyed by name and parameter types maintaining high performance lookups.
- **Call site caching:** The invokedynamic based call sites link directly to resolved methods for subsequent fast calls.
- **Lazy initialization:** Reflection and method caches are lazily computed to reduce startup overhead.
- **ExpandoMetaClass optimizations:** After initialization, expando meta-classes optimize dynamic method dispatch paths.
- **Use of `CachedClass` and `MetaMethodIndex`:** Reflection data caching to avoid repeated costly reflection calls.

These techniques ensure Groovy can deliver dynamic flexibility with acceptable runtime performance.

---

## Summary

The MetaClass implementation is the cornerstone of Groovy's dynamic dispatch and meta-programming system. `MetaClassImpl` provides the core reflective behavior enriched with caching and fallback handlers. `ExpandoMetaClass` allows dynamic additions to class behavior at runtime. `MetaClassRegistry` manages these MetaClass instances efficiently and consistently. Together with reflection caching layers, Groovy achieves a powerful yet performant dynamic method and property dispatch system.

Understanding this MetaClass infrastructure is essential for harnessing Groovy's runtime meta-programming features and for debugging runtime dispatch issues.

---

Sources:  
- [src/main/java/groovy/lang/MetaClassImpl.java:19-550,1350-1650]  
- [src/main/java/groovy/lang/ExpandoMetaClass.java:10-250]  
- [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java:30-130]  
- [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaClassRegistryImpl.java:50-180]  
- [src/main/java/org/codehaus/groovy/reflection/CachedClass.java:50-180]  
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java:20-150]  
- [src/main/java/groovy/lang/Closure.java:50-200]

---

# Page: Extension Methods (DefaultGroovyMethods)

# Extension Methods (DefaultGroovyMethods)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/bench.groovy](benchmark/bench.groovy)
- [benchmark/bench/ary.groovy](benchmark/bench/ary.groovy)
- [benchmark/bench/fibo.groovy](benchmark/bench/fibo.groovy)
- [src/main/java/groovy/util/CharsetToolkit.java](src/main/java/groovy/util/CharsetToolkit.java)
- [src/main/java/org/codehaus/groovy/ast/expr/ArrayExpression.java](src/main/java/org/codehaus/groovy/ast/expr/ArrayExpression.java)
- [src/main/java/org/codehaus/groovy/control/SourceExtensionHandler.java](src/main/java/org/codehaus/groovy/control/SourceExtensionHandler.java)
- [src/main/java/org/codehaus/groovy/control/io/FileReaderSource.java](src/main/java/org/codehaus/groovy/control/io/FileReaderSource.java)
- [src/main/java/org/codehaus/groovy/control/messages/Message.java](src/main/java/org/codehaus/groovy/control/messages/Message.java)
- [src/main/java/org/codehaus/groovy/control/messages/SimpleMessage.java](src/main/java/org/codehaus/groovy/control/messages/SimpleMessage.java)
- [src/main/java/org/codehaus/groovy/control/messages/WarningMessage.java](src/main/java/org/codehaus/groovy/control/messages/WarningMessage.java)
- [src/main/java/org/codehaus/groovy/reflection/GeneratedMetaMethod.java](src/main/java/org/codehaus/groovy/reflection/GeneratedMetaMethod.java)
- [src/main/java/org/codehaus/groovy/runtime/ArrayGroovyMethods.java](src/main/java/org/codehaus/groovy/runtime/ArrayGroovyMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/BooleanClosureForMapPredicate.java](src/main/java/org/codehaus/groovy/runtime/BooleanClosureForMapPredicate.java)
- [src/main/java/org/codehaus/groovy/runtime/BooleanClosurePredicate.java](src/main/java/org/codehaus/groovy/runtime/BooleanClosurePredicate.java)
- [src/main/java/org/codehaus/groovy/runtime/BooleanClosureWrapper.java](src/main/java/org/codehaus/groovy/runtime/BooleanClosureWrapper.java)
- [src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java](src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/DefaultGroovyStaticMethods.java](src/main/java/org/codehaus/groovy/runtime/DefaultGroovyStaticMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/EncodingGroovyMethods.java](src/main/java/org/codehaus/groovy/runtime/EncodingGroovyMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/IOGroovyMethods.java](src/main/java/org/codehaus/groovy/runtime/IOGroovyMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/NullObject.java](src/main/java/org/codehaus/groovy/runtime/NullObject.java)
- [src/main/java/org/codehaus/groovy/runtime/ParallelCollectionExtensions.java](src/main/java/org/codehaus/groovy/runtime/ParallelCollectionExtensions.java)
- [src/main/java/org/codehaus/groovy/runtime/ResourceGroovyMethods.java](src/main/java/org/codehaus/groovy/runtime/ResourceGroovyMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/StreamGroovyMethods.java](src/main/java/org/codehaus/groovy/runtime/StreamGroovyMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/StringGroovyMethods.java](src/main/java/org/codehaus/groovy/runtime/StringGroovyMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/callsite/BooleanClosureForMapPredicate.java](src/main/java/org/codehaus/groovy/runtime/callsite/BooleanClosureForMapPredicate.java)
- [src/main/java/org/codehaus/groovy/runtime/callsite/BooleanClosurePredicate.java](src/main/java/org/codehaus/groovy/runtime/callsite/BooleanClosurePredicate.java)
- [src/main/java/org/codehaus/groovy/runtime/callsite/BooleanClosureWrapper.java](src/main/java/org/codehaus/groovy/runtime/callsite/BooleanClosureWrapper.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleRegistry.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleRegistry.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleScanner.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleScanner.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/MetaInfExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/MetaInfExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/PropertiesModuleFactory.java](src/main/java/org/codehaus/groovy/runtime/m12n/PropertiesModuleFactory.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/SimpleExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/SimpleExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/StandardPropertiesModuleFactory.java](src/main/java/org/codehaus/groovy/runtime/m12n/StandardPropertiesModuleFactory.java)
- [src/main/java/org/codehaus/groovy/tools/GroovyStarter.java](src/main/java/org/codehaus/groovy/tools/GroovyStarter.java)
- [src/main/java/org/codehaus/groovy/transform/ASTTransformationCollectorCodeVisitor.java](src/main/java/org/codehaus/groovy/transform/ASTTransformationCollectorCodeVisitor.java)
- [src/main/java/org/codehaus/groovy/transform/ASTTransformationVisitor.java](src/main/java/org/codehaus/groovy/transform/ASTTransformationVisitor.java)
- [src/main/java/org/codehaus/groovy/util/FloatArrayIterable.java](src/main/java/org/codehaus/groovy/util/FloatArrayIterable.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v8/PluginDefaultGroovyMethods.java](src/main/java/org/codehaus/groovy/vmplugin/v8/PluginDefaultGroovyMethods.java)
- [src/resources/META-INF/groovy/org.codehaus.groovy.source.Extensions](src/resources/META-INF/groovy/org.codehaus.groovy.source.Extensions)
- [src/spec/doc/_working-with-arrays.adoc](src/spec/doc/_working-with-arrays.adoc)
- [src/spec/doc/core-gdk.adoc](src/spec/doc/core-gdk.adoc)
- [src/spec/test/gdk/WorkingWithArraysTest.groovy](src/spec/test/gdk/WorkingWithArraysTest.groovy)
- [src/test-resources/core/Array_01x.groovy](src/test-resources/core/Array_01x.groovy)
- [src/test/groovy/bugs/Groovy11196.groovy](src/test/groovy/bugs/Groovy11196.groovy)
- [src/test/groovy/bugs/Groovy3839.groovy](src/test/groovy/bugs/Groovy3839.groovy)
- [src/test/groovy/bugs/Groovy5030Bug.groovy](src/test/groovy/bugs/Groovy5030Bug.groovy)
- [src/test/groovy/bugs/Groovy5033Bug.groovy](src/test/groovy/bugs/Groovy5033Bug.groovy)
- [src/test/groovy/bugs/Groovy5056Bug.groovy](src/test/groovy/bugs/Groovy5056Bug.groovy)
- [src/test/groovy/bugs/Groovy6360.groovy](src/test/groovy/bugs/Groovy6360.groovy)
- [src/test/groovy/bugs/Groovy9238.groovy](src/test/groovy/bugs/Groovy9238.groovy)
- [src/test/groovy/groovy/RegularExpressionsTest.groovy](src/test/groovy/groovy/RegularExpressionsTest.groovy)
- [src/test/groovy/groovy/lang/SequenceTest.java](src/test/groovy/groovy/lang/SequenceTest.java)
- [src/test/groovy/groovy/transform/stc/ClosureParamTypeInferenceSTCTest.groovy](src/test/groovy/groovy/transform/stc/ClosureParamTypeInferenceSTCTest.groovy)
- [subprojects/groovy-datetime/src/main/java/org/apache/groovy/datetime/extensions/DateTimeExtensions.java](subprojects/groovy-datetime/src/main/java/org/apache/groovy/datetime/extensions/DateTimeExtensions.java)
- [subprojects/groovy-datetime/src/main/java/org/apache/groovy/datetime/extensions/DateTimeStaticExtensions.java](subprojects/groovy-datetime/src/main/java/org/apache/groovy/datetime/extensions/DateTimeStaticExtensions.java)
- [subprojects/groovy-datetime/src/spec/test/gdk/WorkingWithDateTimeTypesTest.groovy](subprojects/groovy-datetime/src/spec/test/gdk/WorkingWithDateTimeTypesTest.groovy)
- [subprojects/groovy-datetime/src/test/groovy/DateTimeJavadocAssertionTest.groovy](subprojects/groovy-datetime/src/test/groovy/DateTimeJavadocAssertionTest.groovy)
- [subprojects/groovy-dateutil/src/main/java/org/apache/groovy/dateutil/extensions/DateUtilExtensions.java](subprojects/groovy-dateutil/src/main/java/org/apache/groovy/dateutil/extensions/DateUtilExtensions.java)
- [subprojects/groovy-dateutil/src/main/java/org/apache/groovy/dateutil/extensions/DateUtilStaticExtensions.java](subprojects/groovy-dateutil/src/main/java/org/apache/groovy/dateutil/extensions/DateUtilStaticExtensions.java)
- [subprojects/groovy-dateutil/src/spec/test/gdk/WorkingWithDateUtilTypesTest.groovy](subprojects/groovy-dateutil/src/spec/test/gdk/WorkingWithDateUtilTypesTest.groovy)
- [subprojects/groovy-nio/src/main/java/org/apache/groovy/nio/extensions/NioExtensions.java](subprojects/groovy-nio/src/main/java/org/apache/groovy/nio/extensions/NioExtensions.java)
- [subprojects/groovy-nio/src/test/groovy/org/apache/groovy/nio/extensions/NioExtensionsTest.groovy](subprojects/groovy-nio/src/test/groovy/org/apache/groovy/nio/extensions/NioExtensionsTest.groovy)

</details>



Groovy extends standard Java classes through extension methods, a powerful runtime mechanism that enriches existing classes with hundreds of additional utility methods without modifying their source code. This is primarily realized through the Groovy Development Kit (GDK), with the backbone implemented by the class `DefaultGroovyMethods` along with specialized related classes such as `ArrayGroovyMethods` and `StringGroovyMethods`.

This page details how these extension methods are organized, implemented, and integrated at runtime, explaining the core classes, method dispatch flow, and the extension module system.

---

## Overview of Extension Methods

Extension methods in Groovy are implemented as static methods where the **first parameter** is the receiver (the class or object being extended). At runtime, Groovy's method dispatch machinery treats these static methods as if they were instance methods, enabling a seamless natural syntax:

```groovy
// Groovy code using extension method 'reverse' on a String
def reversed = "hello".reverse()
```

This call resolves to a static method in `DefaultGroovyMethods`:

```java
public static String reverse(String self) { ... }
```

The general runtime resolution steps are:

1. **Normal method lookup** on the target class (e.g., `String`).
2. If not found, **MetaClass lookup** occurs to check for dynamically added methods.
3. If still not found, Groovy searches registered **extension method classes** such as `DefaultGroovyMethods`.

The following diagram illustrates this method resolution path:

```mermaid
flowchart TD
    GroovyCode["Groovy Code: str.reverse()"]
    MethodResolution["Method Resolution"]
    NormalLookup["Normal Method Lookup"]
    MetaClassLookup["MetaClass Lookup"]
    DGMLookup["DefaultGroovyMethods Lookup"]

    DGMMethodImpl["DefaultGroovyMethods.reverse(String)"]

    GroovyCode --> MethodResolution
    MethodResolution --> NormalLookup
    NormalLookup -- "Not Found" --> MetaClassLookup
    MetaClassLookup -- "Not Found" --> DGMLookup
    DGMLookup --> DGMMethodImpl
    DGMMethodImpl --> GroovyCode
```

The first parameter of static methods in `DefaultGroovyMethods` represents the instance `self` that Groovy picks automatically; thus, these methods extend the capabilities of core Java classes at runtime.

Sources: [src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java:159-173]()

---

## Architecture of Extension Methods

Extension methods are systematically organized across several key classes, all subclassing `DefaultGroovyMethodsSupport` for supported base functionality. These classes register with Groovy's metaclass system at startup, making their static methods available as instance methods on targeted types.

The major classes include:

- **DefaultGroovyMethods (DGM):** The largest core class for general-purpose extension methods applicable to many JDK types.
- **ArrayGroovyMethods:** Specialized methods for both primitive and object arrays.
- **StringGroovyMethods:** Extension methods for `String`, `CharSequence`, and regex-related classes.
- **IOGroovyMethods:** Methods related to I/O operations on streams, readers, writers, files, and URLs.
- **PluginDefaultGroovyMethods:** Extensions designed for Java 8+ standard library classes such as streams, enums, and concurrency utilities.
- **ResourceGroovyMethods:** Utilities for resource-related classes such as `File`, `URL`, and file metadata.
- **NioExtensions:** Extensions built on `java.nio` classes (`Path`, `AsynchronousFileChannel`, etc.).

The class hierarchy overview:

```mermaid
classDiagram
    class DefaultGroovyMethodsSupport {
        <<abstract>>
    }

    class DefaultGroovyMethods {
        +many static extension methods...
    }

    class ArrayGroovyMethods {
        +static methods for arrays
    }

    class StringGroovyMethods {
        +static methods for String/CharSequence
    }

    class IOGroovyMethods {
        +static IO-related extension methods
    }

    DefaultGroovyMethodsSupport <|-- DefaultGroovyMethods
    DefaultGroovyMethodsSupport <|-- ArrayGroovyMethods
    DefaultGroovyMethodsSupport <|-- StringGroovyMethods
    DefaultGroovyMethodsSupport <|-- IOGroovyMethods
```

At startup, Groovy loads these extension classes and registers their static methods with the `MetaClassRegistry`, thus making them callable as if they were instance methods.

Sources: [src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java:199-218](), [src/main/java/org/codehaus/groovy/runtime/ArrayGroovyMethods.java:91-104]()

---

## Categories of Extension Methods

The GDK extension methods cover a wide range of categories to enhance usual Java classes:

| Category            | Examples                                  | Description                                         |
|---------------------|-------------------------------------------|-----------------------------------------------------|
| **Object Methods**   | `asBoolean()`, `with()`, `tap()`          | General-purpose methods extending all objects       |
| **Collection APIs**  | `each()`, `collect()`, `find()`, `any()`  | Iteration, transformation, and predicate operations |
| **Map Operations**   | `each()`, `collectEntries()`, `findAll()` | Functional map utilities                             |
| **Number & Ranges**  | `abs()`, `times()`, `upto()`, `step()`    | Numeric calculations and range operations            |
| **Text/String**      | `capitalize()`, `center()`, `padLeft()`   | Enhanced string support                              |
| **I/O Operations**   | `eachLine()`, `getText()`, `withWriter()` | Reading, writing, and resource handling              |
| **Type Conversions** | `asType()`, `toList()`, `toSet()`, `toBoolean()` | Dynamic and seamless type conversions           |
| **Boolean Logic**    | `and()`, `or()`, `xor()`                   | Logical operations                                   |

Sources: [src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java:276-811]()

---

## Key Extension Method Examples

### Object Methods

These methods are available on every object:

- `asBoolean()` — Converts according to Groovy truth semantics.
- `with(Closure)` — Executes a closure using the object as delegate.
- `tap(Closure)` — Runs a closure with the object as argument, returning the object itself.

Example snippet from `DefaultGroovyMethods`:

```java
public static boolean asBoolean(Object obj) {
    if (obj == null) return false;
    if (obj instanceof Boolean) return (Boolean) obj;
    // Other rules omitted for brevity
    return true;
}
```

Sources: [src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java:674-811]()

### Collection Methods

Collections gain many functional utilities:

- `each(Closure)` — Iterates elements.
- `collect(Closure)` — Transforms elements.
- `find(Closure)` — Finds first matching element.
- `any(Closure)` — Tests if any element matches condition.
- `every(Closure)` — Tests if all elements match condition.
- `groupBy(Closure)` — Groups elements by classification.

Example:

```groovy
[1,2,3].find { it > 1 } // returns 2
[1,2,3].collect { it * 2 } // returns [2,4,6]
```

Sources: [src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java:570-617]()

### Type Conversion Methods

Conversions between types are facilitated:

- `asType(Class)` — Converts an instance to the requested class, delegating based on source and target types.
- `asBoolean()` — Converts values to boolean following Groovy truth.
- `asImmutable()`, `asUnmodifiable()` — Returns respective collection wrappers.

Example from `StringGroovyMethods` illustrating some conversions:

```java
public static <T> T asType(final String self, final Class<T> c) {
    if (c == List.class) return (T) toList(self);
    else if (c == BigDecimal.class) return (T) toBigDecimal(self);
    // many other checks omitted
}
```

Sources: [src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java:674-811](), [src/main/java/org/codehaus/groovy/runtime/StringGroovyMethods.java:125-198]()

---

## Array Extensions

Arrays in Groovy benefit from specialized extension methods in `ArrayGroovyMethods`. These cover both primitive arrays and object arrays with similar sets of utilities.

Feature categories include:

- **Iteration:** `each()`, `eachWithIndex()`
- **Transformation:** `collect()`, `collectMany()`
- **Filtering:** `find()`, `findAll()`, `any()`
- **Conversion:** `toList()`, `toSet()`
- **Mathematical operations:** `sum()`, `average()`

Visualizing array extension method organization:

```mermaid
flowchart LR
    PrimitiveArrays["Primitive Arrays"]
    ObjectArrays["Object Arrays"]
    Iteration["Iteration Methods:\neach(), eachWithIndex()"]
    Transformation["Transformation Methods:\ncollect(), collectMany()"]
    Filtering["Filtering Methods:\nfind(), findAll(), any()"]
    Conversion["Conversion Methods:\ntoList(), toSet()"]
    Math["Math Operations:\nsum(), average()"]

    PrimitiveArrays --> Iteration
    PrimitiveArrays --> Transformation
    PrimitiveArrays --> Filtering
    PrimitiveArrays --> Conversion
    PrimitiveArrays --> Math

    ObjectArrays --> Iteration
    ObjectArrays --> Transformation
    ObjectArrays --> Filtering
    ObjectArrays --> Conversion
    ObjectArrays --> Math
```

Sources: [src/main/java/org/codehaus/groovy/runtime/ArrayGroovyMethods.java:107-603]()

---

## Implementation Details

### Extension Method Registration and Dispatch

Groovy registers extension methods at runtime with the metaclass system through a process roughly analogous to:

```mermaid
sequenceDiagram
    participant GroovyRuntime
    participant MetaClassRegistry
    participant DefaultGroovyMethods
    participant MetaClass
    participant GroovyObject

    GroovyRuntime->>MetaClassRegistry: Initialize extension methods
    MetaClassRegistry->>DefaultGroovyMethods: Load extension classes
    DefaultGroovyMethods-->>MetaClassRegistry: Register static extension methods
    MetaClassRegistry->>MetaClass: Attach extension methods
    GroovyObject->>MetaClass: Invoke method
    MetaClass->>DefaultGroovyMethods: Delegate call to static method
    DefaultGroovyMethods-->>GroovyObject: Return result
```

Here, calls to methods on instances are routed through their meta-classes, which invoke suitable static extension methods if normal or dynamic methods are not found.

Sources: [src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java:175-223]()

### Helper Utilities

To support common patterns in extension method implementations, `DefaultGroovyMethods` uses several helpers:

- `callClosureForLine()` — Processes lines of text with a closure, used in I/O methods.
- `callClosureForMapEntry()` — Calls closure treating input as map entries.
- `callWithDelegateAndParameter()` — Adapts closure invocation with delegate and argument handling.

These utilities centralize closure calling patterns simplifying extension method code.

Sources: [src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java:237-273]()

### Null Handling

Groovy treats `null` using a special class `NullObject` which implements common extension methods in a safe manner. For example, null version of `asBoolean()` returns `false`.

This approach allows extension methods to deal with `null` receivers gracefully.

Sources: [src/main/java/org/codehaus/groovy/runtime/NullObject.java:19-190]()

---

## Extension Module Mechanism

In addition to core extension classes like `DefaultGroovyMethods`, Groovy supports modular extension methods via **Extension Modules**, registered via the `META-INF` service loader mechanism.

These modules (`MetaInfExtensionModule` and related support classes) allow external libraries or future Groovy versions to contribute additional extension methods without modifying core classes.

At runtime, Groovy scans these modules and merges their registered extension methods into the overall lookup, extending the `MetaClass` behavior dynamically.

This modular mechanism enhances Groovy's extensibility beyond its base GDK.

---

## Summary Diagram: Natural Language to Core Extension Classes

```mermaid
flowchart TB
    subgraph "Groovy Extension Methods - Key Entities"
        user["User calls extension method, e.g. 'list.each { ... }'"]
        call["Call: list.each(Closure)"]
        meta["MetaClass lookup"]
        extMods["Extension Modules (META-INF)"]
        dgm["DefaultGroovyMethods"]
        arrayGM["ArrayGroovyMethods"]
        stringGM["StringGroovyMethods"]
        pluginDGM["PluginDefaultGroovyMethods"]
        iom["IOGroovyMethods"]
        resourceGM["ResourceGroovyMethods"]
    end

    user --> call --> meta
    meta --> dgm
    meta --> arrayGM
    meta --> stringGM
    meta --> iom
    meta --> resourceGM
    meta --> extMods
    extMods --> dgm
    extMods --> arrayGM
    extMods --> stringGM
    extMods --> pluginDGM
```

---

## Summary

Groovy’s extension method facility—primarily implemented by the `DefaultGroovyMethods` class family—significantly enhances the standard JDK classes with rich utility methods at runtime. Through static methods with the receiver as the first argument, these appear dynamically as instance methods on core Java classes. The metaclass and extension module systems orchestrate this behavior transparently.

The GDK covers a vast scope including collections, arrays, strings, I/O, concurrency, and more, enabling Groovy to provide a concise, expressive syntax and powerful APIs directly available on existing Java types without invasive changes.

---

# References

- `DefaultGroovyMethods.java` (lines 159-173, 199-218, 237-273, 276-811)
- `ArrayGroovyMethods.java` (lines 91-104, 107-603)
- `StringGroovyMethods.java` (lines 125-198)
- `PluginDefaultGroovyMethods.java`
- `ResourceGroovyMethods.java`
- `NullObject.java`
- Groovy MetaClass system

Sources:  
[src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java:159-173,199-218,237-273,276-811]()  
[src/main/java/org/codehaus/groovy/runtime/ArrayGroovyMethods.java:91-104,107-603]()  
[src/main/java/org/codehaus/groovy/runtime/StringGroovyMethods.java:125-198]()  
[src/main/java/org/codehaus/groovy/runtime/PluginDefaultGroovyMethods.java:76-190]()  
[src/main/java/org/codehaus/groovy/runtime/ResourceGroovyMethods.java:90-180]()  
[src/main/java/org/codehaus/groovy/runtime/NullObject.java:19-190]()

---

# Page: Special Language Features

# Special Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/codenarc/codenarc.groovy](config/codenarc/codenarc.groovy)
- [settings.gradle](settings.gradle)
- [src/main/java/groovy/transform/DefaultsMode.java](src/main/java/groovy/transform/DefaultsMode.java)
- [src/main/java/groovy/transform/Monadic.java](src/main/java/groovy/transform/Monadic.java)
- [src/main/java/groovy/transform/TupleConstructor.java](src/main/java/groovy/transform/TupleConstructor.java)
- [src/main/java/org/apache/groovy/runtime/Comprehensions.java](src/main/java/org/apache/groovy/runtime/Comprehensions.java)
- [src/main/java/org/apache/groovy/runtime/MonadicCarrierRegistry.java](src/main/java/org/apache/groovy/runtime/MonadicCarrierRegistry.java)
- [src/spec/doc/core-async-await.adoc](src/spec/doc/core-async-await.adoc)
- [src/spec/doc/core-closures.adoc](src/spec/doc/core-closures.adoc)
- [src/spec/doc/core-differences-java.adoc](src/spec/doc/core-differences-java.adoc)
- [src/spec/doc/core-object-orientation.adoc](src/spec/doc/core-object-orientation.adoc)
- [src/spec/doc/core-operators.adoc](src/spec/doc/core-operators.adoc)
- [src/spec/doc/core-parallel-collections.adoc](src/spec/doc/core-parallel-collections.adoc)
- [src/spec/doc/core-semantics.adoc](src/spec/doc/core-semantics.adoc)
- [src/spec/doc/core-syntax.adoc](src/spec/doc/core-syntax.adoc)
- [src/spec/test/ClassTest.groovy](src/spec/test/ClassTest.groovy)
- [src/spec/test/ClosuresSpecTest.groovy](src/spec/test/ClosuresSpecTest.groovy)
- [src/spec/test/DifferencesFromJavaTest.groovy](src/spec/test/DifferencesFromJavaTest.groovy)
- [src/spec/test/OperatorsTest.groovy](src/spec/test/OperatorsTest.groovy)
- [src/spec/test/PrimitiveTest.groovy](src/spec/test/PrimitiveTest.groovy)
- [src/spec/test/SaferScriptingASTTransformsTest.groovy](src/spec/test/SaferScriptingASTTransformsTest.groovy)
- [src/spec/test/SemanticsTest.groovy](src/spec/test/SemanticsTest.groovy)
- [src/spec/test/SyntaxTest.groovy](src/spec/test/SyntaxTest.groovy)
- [src/spec/test/objectorientation/MethodsTest.groovy](src/spec/test/objectorientation/MethodsTest.groovy)
- [src/spec/test/typing/TypeCheckingHintsTest.groovy](src/spec/test/typing/TypeCheckingHintsTest.groovy)
- [src/spec/test/typing/TypeCheckingJavaTest.java](src/spec/test/typing/TypeCheckingJavaTest.java)
- [src/spec/test/typing/TypeCheckingTest.groovy](src/spec/test/typing/TypeCheckingTest.groovy)
- [src/test-resources/META-INF/groovy/org.codehaus.groovy.runtime.ExtensionModule](src/test-resources/META-INF/groovy/org.codehaus.groovy.runtime.ExtensionModule)
- [src/test-resources/core/SafeChainOperator.groovy](src/test-resources/core/SafeChainOperator.groovy)
- [src/test/groovy/bugs/Groovy8002.groovy](src/test/groovy/bugs/Groovy8002.groovy)
- [subprojects/groovy-binary/src/spec/doc/index.adoc](subprojects/groovy-binary/src/spec/doc/index.adoc)
- [subprojects/groovy-datetime/build.gradle](subprojects/groovy-datetime/build.gradle)
- [subprojects/groovy-dateutil/build.gradle](subprojects/groovy-dateutil/build.gradle)
- [subprojects/groovy-macro-library/build.gradle](subprojects/groovy-macro-library/build.gradle)
- [subprojects/groovy-macro-library/src/spec/test/MonadicComprehensionsSpecTest.groovy](subprojects/groovy-macro-library/src/spec/test/MonadicComprehensionsSpecTest.groovy)
- [subprojects/groovy-macro-library/src/test/groovy/fj/F.groovy](subprojects/groovy-macro-library/src/test/groovy/fj/F.groovy)
- [subprojects/groovy-macro-library/src/test/groovy/fj/data/Option.groovy](subprojects/groovy-macro-library/src/test/groovy/fj/data/Option.groovy)
- [subprojects/groovy-macro/build.gradle](subprojects/groovy-macro/build.gradle)

</details>



This document provides an overview of the distinctive language features that set Groovy apart from standard Java. These special features enhance code expressiveness and developer productivity, enabling more concise and readable code.

The focus is on five major language features:
- Traits
- GINQ (Groovy Integrated Query)
- Closures, Lambdas & Method References
- Records and Sealed Classes
- Async/Await and Concurrency

For details about Groovy's meta-programming capabilities, see [Meta-Programming](#3).

## Traits

Groovy's traits provide a powerful mechanism for code reuse, offering capabilities similar to multiple inheritance but without the associated complexities. Traits allow you to define reusable bundles of behavior that can be composed into classes.

For details, see [Traits](#4.1).

## GINQ (Groovy Integrated Query)

GINQ is a DSL (Domain Specific Language) that allows querying collections in a SQL-like syntax. It provides a higher-level abstraction over Java collections, enabling powerful querying capabilities that would otherwise require complex nested loops or stream operations.

```mermaid
flowchart TB
    subgraph "GINQ Architecture"
        GinqExpr["GinqExpression\n(AST)"]
        GinqCode["GINQ Code\n(In GQ {...} block)"]
        GinqAstBuilder["GinqAstBuilder"]
        GinqAstWalker["GinqAstWalker"]
        GinqAstOptimizer["GinqAstOptimizer"]
        QueryableCollection["QueryableCollection"]
        QueryableResult["Queryable Result\n(Lazy)"]
        
        GinqCode --> GinqAstBuilder
        GinqAstBuilder --> GinqExpr
        GinqExpr --> GinqAstOptimizer
        GinqAstOptimizer --> GinqExpr
        GinqExpr --> GinqAstWalker
        GinqAstWalker --> QueryableCollection
        QueryableCollection --> QueryableResult
    end
```

Sources:
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqGroovyMethods.groovy:58-64]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBuilder.java:80-135]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy:119-226]()

### GINQ Syntax and Structure

GINQ has a SQL-like syntax that should be familiar to developers who have worked with SQL databases. A GINQ query must be enclosed in a `GQ {...}` block.

The basic GINQ structure consists of:

```
GQ {
    from <alias> in <data_source>
    [join/innerjoin/leftjoin/rightjoin/fulljoin/crossjoin...]
    [where ...]
    [groupby ... [having ...]]
    [orderby ...]
    [limit ...]
    select ...
}
```

The simplest GINQ query consists of a `from` clause and a `select` clause:

```groovy
GQ {
    from n in [0, 1, 2]
    select n
}
```

Sources:
- [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:32-54]()
- [subprojects/groovy-ginq/src/spec/test/org/apache/groovy/ginq/GinqTest.groovy:47-54]()

### Key GINQ Operations

#### 1. Data Sources

GINQ can query various data sources:
- Collections (`List`, `Set`, etc.)
- Arrays
- Streams
- Nested GINQ query results

#### 2. Filtering

The `where` clause filters rows based on specified conditions:

```groovy
GQ {
    from n in [0, 1, 2, 3, 4, 5]
    where n > 0 && n <= 3
    select n * 2
}
```

#### 3. Joining

GINQ supports various join operations similar to SQL:

```groovy
GQ {
    from n1 in [1, 2, 3]
    join n2 in [1, 3] on n1 == n2
    select n1, n2
}
```

Available join types:
- `join`/`innerjoin` (inner join)
- `leftjoin` (left outer join)
- `rightjoin` (right outer join)
- `fulljoin` (full outer join)
- `crossjoin` (cartesian product)

#### 4. Grouping and Aggregation

The `groupby` clause groups rows by specified expressions:

```groovy
GQ {
    from n in [1, 2, 3, 4]
    groupby n % 2 as x
    select x, count(x)
}
```

GINQ provides numerous aggregate functions:
- `count()` - Number of rows
- `sum()` - Sum of values
- `avg()` - Average of values
- `min()` - Minimum value
- `max()` - Maximum value
- `list()` - List of values
- `median()` - Median value
- `stdev()` - Standard deviation
- `var()` - Variance

#### 5. Sorting

The `orderby` clause sorts the result:

```groovy
GQ {
    from n in [3, 1, 2]
    orderby n in asc
    select n
}
```

#### 6. Pagination

The `limit` clause restricts the number of returned rows:

```groovy
GQ {
    from n in [1, 2, 3, 4, 5]
    limit 2, 3  // offset, size
    select n
}
```

Sources:
- [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:123-553]()
- [subprojects/groovy-ginq/src/spec/test/org/apache/groovy/ginq/GinqTest.groovy:347-379]()
- [subprojects/groovy-ginq/src/spec/test/org/apache/groovy/ginq/GinqTest.groovy:409-417]()

### Window Functions

GINQ supports window functions for analytics operations:

```mermaid
flowchart LR
    subgraph "Window Function System"
        WindowDef["WindowDefinition"]
        WindowImpl["WindowImpl"]
        Queryable["Queryable"]
        AggFunctions["Aggregate Functions"]
        RankFunctions["Ranking Functions"]
        ValueFunctions["Value Functions"]
        
        WindowDef --> WindowImpl
        WindowImpl --> Queryable
        WindowImpl --> AggFunctions
        WindowImpl --> RankFunctions
        WindowImpl --> ValueFunctions
        
        subgraph "Aggregate Functions"
            Sum["sum()"]
            Avg["avg()"]
            Min["min()"]
            Max["max()"]
            Count["count()"]
        end
        
        subgraph "Ranking Functions"
            RowNumber["rowNumber()"]
            Rank["rank()"]
            DenseRank["denseRank()"]
            PercentRank["percentRank()"]
            CumeDist["cumeDist()"]
            NTile["ntile()"]
        end
        
        subgraph "Value Functions"
            Lead["lead()"]
            Lag["lag()"]
            FirstValue["firstValue()"]
            LastValue["lastValue()"]
            NthValue["nthValue()"]
        end
    end
```

Window functions allow performing calculations across a set of rows related to the current row. They are used with the `over()` clause, which can include `partitionby`, `orderby`, and window frame specifications like `rows` or `range`.

Example:

```groovy
GQ {
    from n in [1, 1, 2, 2, 3, 3]
    select n, rowNumber().over(partitionby n)
}
```

Sources:
- [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:586-693]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Window.java:39-147]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowImpl.java:42-164]()

### GINQ Execution

GINQ queries are executed lazily. The result of a GINQ query is a `Queryable` instance, which is only evaluated when needed:

```groovy
def result = GQ {
    from n in [0, 1, 2]
    select n
}
def list = result.toList() // triggers execution
```

Under the hood, GINQ transforms the query into a series of method calls on the `Queryable` interface, leveraging Java streams for efficient evaluation.

For details, see [GINQ (Groovy Integrated Query)](#4.2).

Sources:
- [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:64-86]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollection.java:81-156]()

## Closures, Lambdas & Method References

Groovy supports Java 8+ lambda expressions and method references, allowing for more concise functional code. These features are particularly useful when working with collections and streams.

```mermaid
flowchart TB
    subgraph "Lambda & Method Reference Processing"
        LambdaExpr["LambdaExpression"]
        MethodRefExpr["MethodReferenceExpression"]
        SAM["Single Abstract Method\nInterface"]
        LambdaClass["Generated Lambda Class"]
        InvokeDynamic["invokedynamic\nInstruction"]
        BootstrapMethod["LambdaMetafactory"]
        
        LambdaExpr --> SAM
        MethodRefExpr --> SAM
        
        LambdaExpr --> LambdaClass
        LambdaClass --> InvokeDynamic
        MethodRefExpr --> InvokeDynamic
        
        InvokeDynamic --> BootstrapMethod
        BootstrapMethod --> SAM
    end
```

Sources:
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:99-137]()
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:82-205]()

### Lambda Expressions

Groovy supports Java-style lambda expressions using the `->` operator. These are used when working with interfaces that have a single abstract method (functional interfaces):

```groovy
// Lambda expression with explicit parameter type
Runnable r1 = (Runnable) -> { println "Hello" }

// Lambda expression with inferred parameter type
Comparator<String> c = (a, b) -> a.length() - b.length()

// Lambda expression with single expression body
Predicate<Integer> p = n -> n > 0
```

When compiling lambda expressions, Groovy generates bytecode that uses the `invokedynamic` instruction to create instances of the target functional interface at runtime. This allows for efficient implementation without creating unnecessary anonymous inner classes.

Sources:
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:233-290]()
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/AbstractFunctionalInterfaceWriter.java:61-120]()

### Method References

Method references provide a shorthand way to refer to methods as lambda expressions. Groovy supports the Java syntax for method references using the `::` operator:

```groovy
// Static method reference
Function<String, Integer> f1 = Integer::parseInt

// Instance method reference of a particular object
Consumer<String> c1 = System.out::println

// Instance method reference of an arbitrary object of a particular type
Function<String, Integer> f2 = String::length

// Constructor reference
Supplier<List<String>> s = ArrayList::new
```

Method references are particularly useful when the method already exists and you just want to pass it as a function. Groovy compiles method references to bytecode that uses the `invokedynamic` instruction, similar to lambda expressions.

Sources:
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:82-205]()

### Special Handling of Variadic Methods

One of the complexities in implementing method references is handling variadic methods (methods with variable arguments). Groovy provides special support for referencing these methods, generating adapter methods when necessary to handle the array conversion:

```groovy
// Method with varargs parameter
void process(String... args) { ... }

// Method reference
Consumer<String[]> consumer = this::process
```

Sources:
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:143-160]()
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:244-285]()

### Closures

Closures are one of Groovy's most powerful features, providing a way to define reusable code blocks. While closures share some similarities with lambda expressions, they are more feature-rich and deeply integrated into the Groovy language.

```mermaid
flowchart TB
    subgraph "Closure Structure"
        ClosureExpr["ClosureExpression"]
        ClosureClass["InnerClassNode\n(extends Closure)"]
        DoCallMethod["doCall() Method"]
        OuterInstance["_outerInstance Field"]
        ThisObject["_thisObject Field"]
        Parameters["Parameters"]
        SharedVariables["Shared Variable Fields"]
        
        ClosureExpr --> ClosureClass
        ClosureClass --> DoCallMethod
        ClosureClass --> OuterInstance
        ClosureClass --> ThisObject
        ClosureClass --> Parameters
        ClosureClass --> SharedVariables
    end
```

Sources:
- [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:90-222]()
- [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:233-355]()

### Closure Syntax

Closures are defined using curly braces `{}` and can be assigned to variables, passed as arguments, or returned from methods:

```groovy
// Basic closure
def hello = { println "Hello" }

// Closure with parameters
def greet = { name -> println "Hello, $name" }

// Closure with explicit parameter types
def add = { int a, int b -> a + b }

// Closure with implicit it parameter
def square = { it * it }
```

Closures can also capture variables from their surrounding scope, making them true closures in the computer science sense.

### Implementing Closures

When a closure is defined, Groovy creates an anonymous inner class that extends `groovy.lang.Closure`. The closure's body is implemented as a `doCall` method in this class.

The generated closure class contains:
- Fields for captured variables (shared variables)
- An `_outerInstance` field referring to the enclosing class instance
- A `_thisObject` field that can be used to delegate method calls
- A `doCall` method containing the closure's body

Sources:
- [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:77-85]()
- [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:233-251]()

### Closure Delegation

One of the most powerful features of Groovy closures is delegation. Every closure has three properties related to its execution context:
- `this` - The enclosing class instance
- `owner` - The enclosing object (could be another closure)
- `delegate` - A configurable object to which method calls and property access can be delegated

The `delegate` property can be changed at runtime, allowing closures to execute in different contexts:

```groovy
def closure = {
    println name  // This will use the delegate's 'name' property
}

class Person {
    String name = "John"
}

closure.delegate = new Person()
closure.resolveStrategy = Closure.DELEGATE_FIRST
closure()  // Prints "John"
```

Sources:
- [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:233-251]()

### Closure Parameters

Groovy closures can have explicitly typed parameters, and they can also use a special implicit parameter called `it` when no parameters are explicitly declared:

```groovy
// Explicitly typed parameters
def add = { int a, int b -> a + b }
assert add(1, 2) == 3

// Implicit it parameter
def increment = { it + 1 }
assert increment(1) == 2
```

For details, see [Closures, Lambdas & Method References](#4.3).

Sources:
- [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:251-283]()

## Records and Sealed Classes

Groovy provides full support for Java records and sealed classes, introduced in recent Java versions. These features help in defining immutable data carriers and restricting class hierarchies, respectively. Groovy integrates these seamlessly, often enhancing them with Groovy's own syntactic sugar and AST transformations.

For details, see [Records and Sealed Classes](#4.4).

## Async/Await and Concurrency

Groovy offers built-in support for asynchronous programming patterns through `async`/`await` keywords, along with other concurrency utilities like dataflow variables and channels. This allows for writing non-blocking code in a more sequential and readable style. Groovy also integrates with modern JDK features like virtual threads.

For details, see [Async/Await and Concurrency](#4.5).

## Summary

Groovy's special language features provide powerful tools for expressing complex operations in a concise and readable manner:

1.  **Traits** offer flexible code reuse and composition.
2.  **GINQ** offers SQL-like querying for collections, making it easy to filter, join, group, and process data.
3.  **Lambda Expressions and Method References** provide concise syntax for functional programming patterns, with full Java 8+ compatibility.
4.  **Closures** offer a flexible and powerful way to create reusable code blocks with features like delegation and dynamic scoping.
5.  **Records and Sealed Classes** provide modern Java data structuring and hierarchy control.
6.  **Async/Await** simplifies asynchronous programming, improving readability and maintainability of concurrent code.

These features showcase Groovy's emphasis on developer productivity and code expressiveness, allowing programmers to write less code while accomplishing more.

---

# Page: Traits

# Traits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/codehaus/groovy/antlr/EnumHelper.java](src/main/java/org/codehaus/groovy/antlr/EnumHelper.java)
- [src/main/java/org/codehaus/groovy/ast/ClassHelper.java](src/main/java/org/codehaus/groovy/ast/ClassHelper.java)
- [src/main/java/org/codehaus/groovy/ast/ClassNode.java](src/main/java/org/codehaus/groovy/ast/ClassNode.java)
- [src/main/java/org/codehaus/groovy/ast/EnumConstantClassNode.java](src/main/java/org/codehaus/groovy/ast/EnumConstantClassNode.java)
- [src/main/java/org/codehaus/groovy/ast/InnerClassNode.java](src/main/java/org/codehaus/groovy/ast/InnerClassNode.java)
- [src/main/java/org/codehaus/groovy/ast/InterfaceHelperClassNode.java](src/main/java/org/codehaus/groovy/ast/InterfaceHelperClassNode.java)
- [src/main/java/org/codehaus/groovy/classgen/ClassCompletionVerifier.java](src/main/java/org/codehaus/groovy/classgen/ClassCompletionVerifier.java)
- [src/main/java/org/codehaus/groovy/classgen/InnerClassCompletionVisitor.java](src/main/java/org/codehaus/groovy/classgen/InnerClassCompletionVisitor.java)
- [src/main/java/org/codehaus/groovy/classgen/InnerClassVisitor.java](src/main/java/org/codehaus/groovy/classgen/InnerClassVisitor.java)
- [src/main/java/org/codehaus/groovy/classgen/Verifier.java](src/main/java/org/codehaus/groovy/classgen/Verifier.java)
- [src/main/java/org/codehaus/groovy/control/StaticImportVisitor.java](src/main/java/org/codehaus/groovy/control/StaticImportVisitor.java)
- [src/main/java/org/codehaus/groovy/tools/javac/JavaAwareResolveVisitor.java](src/main/java/org/codehaus/groovy/tools/javac/JavaAwareResolveVisitor.java)
- [src/main/java/org/codehaus/groovy/tools/javac/JavaStubGenerator.java](src/main/java/org/codehaus/groovy/tools/javac/JavaStubGenerator.java)
- [src/main/java/org/codehaus/groovy/transform/MemoizedASTTransformation.java](src/main/java/org/codehaus/groovy/transform/MemoizedASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/PackageScopeASTTransformation.java](src/main/java/org/codehaus/groovy/transform/PackageScopeASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/trait/NAryOperationRewriter.java](src/main/java/org/codehaus/groovy/transform/trait/NAryOperationRewriter.java)
- [src/main/java/org/codehaus/groovy/transform/trait/SuperCallTraitTransformer.java](src/main/java/org/codehaus/groovy/transform/trait/SuperCallTraitTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/trait/TraitASTTransformation.java](src/main/java/org/codehaus/groovy/transform/trait/TraitASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/trait/TraitComposer.java](src/main/java/org/codehaus/groovy/transform/trait/TraitComposer.java)
- [src/main/java/org/codehaus/groovy/transform/trait/TraitHelpersTuple.java](src/main/java/org/codehaus/groovy/transform/trait/TraitHelpersTuple.java)
- [src/main/java/org/codehaus/groovy/transform/trait/TraitReceiverTransformer.java](src/main/java/org/codehaus/groovy/transform/trait/TraitReceiverTransformer.java)
- [src/main/java/org/codehaus/groovy/transform/trait/Traits.java](src/main/java/org/codehaus/groovy/transform/trait/Traits.java)
- [src/spec/test/TraitsSpecificationTest.groovy](src/spec/test/TraitsSpecificationTest.groovy)
- [src/spec/test/metaprogramming/CategoryTest.groovy](src/spec/test/metaprogramming/CategoryTest.groovy)
- [src/test-resources/stubgenerator/traitStaticPropertiesStub/GroovyXImpl.groovy](src/test-resources/stubgenerator/traitStaticPropertiesStub/GroovyXImpl.groovy)
- [src/test-resources/stubgenerator/traitStaticPropertiesStub/GroovyXTrait.groovy](src/test-resources/stubgenerator/traitStaticPropertiesStub/GroovyXTrait.groovy)
- [src/test-resources/stubgenerator/traitStaticPropertiesStub/JavaXImpl.java](src/test-resources/stubgenerator/traitStaticPropertiesStub/JavaXImpl.java)
- [src/test/groovy/bugs/Groovy10840.groovy](src/test/groovy/bugs/Groovy10840.groovy)
- [src/test/groovy/bugs/Groovy5193.groovy](src/test/groovy/bugs/Groovy5193.groovy)
- [src/test/groovy/bugs/GroovyInnerEnumBug.groovy](src/test/groovy/bugs/GroovyInnerEnumBug.groovy)
- [src/test/groovy/gls/innerClass/InnerClassTest.groovy](src/test/groovy/gls/innerClass/InnerClassTest.groovy)
- [src/test/groovy/groovy/CategoryTest.groovy](src/test/groovy/groovy/CategoryTest.groovy)
- [src/test/groovy/groovy/MetaClassCreator.java](src/test/groovy/groovy/MetaClassCreator.java)
- [src/test/groovy/groovy/transform/stc/ClosuresSTCTest.groovy](src/test/groovy/groovy/transform/stc/ClosuresSTCTest.groovy)
- [src/test/groovy/org/codehaus/groovy/tools/stubgenerator/Groovy11806.groovy](src/test/groovy/org/codehaus/groovy/tools/stubgenerator/Groovy11806.groovy)
- [src/test/groovy/org/codehaus/groovy/tools/stubgenerator/StubTestCase.groovy](src/test/groovy/org/codehaus/groovy/tools/stubgenerator/StubTestCase.groovy)
- [src/test/groovy/org/codehaus/groovy/transform/traitx/TraitASTTransformationTest.groovy](src/test/groovy/org/codehaus/groovy/transform/traitx/TraitASTTransformationTest.groovy)
- [subprojects/groovy-astbuilder/src/test/groovy/org/codehaus/groovy/ast/builder/AstBuilderFromSpecificationTest.groovy](subprojects/groovy-astbuilder/src/test/groovy/org/codehaus/groovy/ast/builder/AstBuilderFromSpecificationTest.groovy)
- [subprojects/groovy-astbuilder/src/test/groovy/org/codehaus/groovy/control/customizers/ASTTransformationCustomizerTest.groovy](subprojects/groovy-astbuilder/src/test/groovy/org/codehaus/groovy/control/customizers/ASTTransformationCustomizerTest.groovy)

</details>



## Purpose and Scope

This document details Groovy's trait implementation, a language feature enabling multiple inheritance capabilities in a flexible, composition-oriented way. It covers the core classes and transformations involved—especially `TraitASTTransformation` and `TraitComposer`—and explains how traits are compiled internally into interfaces and helper classes. These mechanisms provide method implementations, fields, and super call resolution beyond what Java interfaces alone support.

For broader context on Groovy language features, see [Special Language Features](#4). For AST transformation details, see [AST Transformations](#6.1).

---

## What Are Traits?

Traits in Groovy are reusable behavioral units similar to interfaces with concrete method implementations, but with enhanced capabilities such as supporting fields, private methods, and super calls. Unlike Java interfaces, traits allow multiple inheritance of behavior and state and are compiled into a JVM-compatible form using AST transformations.

Traits offer a solution to the traditional multiple inheritance diamond problem by composing behavior through delegation rather than class inheritance.

```mermaid
classDiagram
    class Trait {
        <<trait>>
        +method()
        +field
        -privateMethod()
    }
    
    class Interface {
        <<interface>>
        +method()
        +defaultMethod()
    }
    
    class AbstractClass {
        <<abstract>>
        +method()
        #field
        -privateMethod()
    }
    
    class ConcreteClass {
        +implementedMethod()
    }
    
    ConcreteClass --|> AbstractClass: extends
    ConcreteClass ..|> Interface: implements
    ConcreteClass ..|> Trait: implements
    
    note for Trait "Groovy-specific construct"
    note for Interface "Java 8+ supports default methods"
```

**Sources:**  
[src/test/groovy/bugs/Groovy7909Bug.groovy:25-38]()

---

## Basic Usage

### Declaring and Implementing Traits

Traits are declared with the `trait` keyword. Classes implement them similarly to interfaces:

```mermaid
flowchart LR
    subgraph "Trait Declaration"
        A["trait MyTrait {
    def method() {
        // implementation
    }
}"]
    end
    
    subgraph "Trait Implementation"
        B["class MyClass implements MyTrait {
    // class can override trait methods or add new ones
}"]
    end
    
    A --> B
```

Classes that implement traits automatically receive all concrete methods and fields from those traits.

**Sources:**  
[src/test/groovy/bugs/Groovy7909Bug.groovy:33-38]()

### Method Implementation and Fields

Traits can include:

- Concrete methods with implementations
- Abstract methods that implementing classes must define
- Fields (with automatic name remapping for conflict avoidance)
- Private methods

Implementing classes inherit these members and can override methods as needed.

---

## Multiple Trait Inheritance

Groovy supports implementing multiple traits in a single class, effectively enabling multiple inheritance of behavior.

```mermaid
classDiagram
    class One {
        <<trait>>
        +postMake() : def
    }
    
    class Two {
        <<trait>>
        +postMake() : def
    }
    
    class Three {
        <<trait>>
        +postMake() : def
    }
    
    class Four {
        +make() : def
    }
    
    Three ..|> One : implements
    Three ..|> Two : implements
    Four ..|> Three : implements
    
    note for Three "Implements multiple traits"
    note for Four "Inherits behaviors from all traits"
```

**Sources:**  
[src/test/groovy/bugs/Groovy7909Bug.groovy:25-44]()

### Trait Method Resolution

When multiple traits define methods with the same signature, the last trait in the `implements` clause overrides those earlier. Traits also allow explicit calls to super-methods from a specific trait using `Trait.super.method()` syntax.

Example runtime dispatch sequence when calling an overridden method:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Four as "Four Class"
    participant Three as "Three Trait"
    participant One as "One Trait"
    participant Two as "Two Trait"
    
    Client->>Four: make()
    Four->>Three: super.postMake()
    Three->>One: super.postMake()
    One-->>Three: return (prints "One")
    Three->>Two: super.postMake()
    Two-->>Three: return (prints "Two")
    Three-->>Four: return (prints "Three")
    Four-->>Client: return (prints "All done?")
```

This treatment allows careful management of method resolution order, avoiding conflicts typical in multiple inheritance.

**Sources:**  
[src/test/groovy/bugs/Groovy7909Bug.groovy:25-47]()

---

## Traits and Compilation Modes

Groovy traits work under both dynamic and static compilation with compatible behavior.

### Dynamic Compilation

Compiled dynamically, traits behave like other Groovy dynamic features, offering flexible dispatch and runtime method resolution.

### Static Compilation

Groovy supports using traits with `@CompileStatic`, enabling performance benefits and type safety while preserving trait capabilities.

```groovy
@groovy.transform.CompileStatic
trait StaticallyCompiledTrait {
    void method() {
        // implementation with static type checking
    }
}
```

**Sources:**  
[src/test/groovy/bugs/Groovy7909Bug.groovy:24-74]()

---

## Implementation Details

Groovy implements traits through a series of compile-time AST transformations, converting source code written using traits into a combination of interfaces and helper classes compatible with JVM bytecode.

### Transformation Pipeline

The key transformation class is `TraitASTTransformation`, responsible for processing classes annotated with `@Trait` (or declared as `trait`), splitting trait code into:

1. An interface containing the abstract method declarations and default method signatures.  
2. A static helper class containing the concrete method implementations.  
3. Optional field helper classes for managing trait fields.

This separation enables multiple inheritance behavior through delegation and static dispatch, avoiding JVM limitations.

```mermaid
flowchart TD
    A["Groovy Source Code with Traits"] --> B["Groovy Parser"]
    B --> C["Abstract Syntax Tree (AST)"]
    C --> D["TraitASTTransformation"]
    D --> E["Generated Helper Classes (interfaces & static helpers)"]
    E --> F["Standard JVM Classes"]
    F --> G["Class Loading & Execution"]
    
    subgraph "Compile Time"
        B
        C
        D
        E
    end
    
    subgraph "Runtime"
        F
        G
    end
```

**Sources:**  
[src/main/java/org/codehaus/groovy/transform/trait/TraitASTTransformation.java:19-245]()

### TraitASTTransformation (`TraitASTTransformation`)

- Annotated with `@GroovyASTTransformation`, it applies during the SEMANTIC_ANALYSIS phase.
- It identifies classes declared as traits and rewrites their definitions.
- Generates:
  - An interface for the trait.
  - A trait helper class with static implementations of trait methods.
  - Field helper classes for trait fields (to manage per-instance state safely).
- It also rewrites method calls on `this` inside traits to static method calls on the helper class using the `TraitReceiverTransformer`.
- Registers generated helper classes with the compilation unit for later compilation.
- Verifies trait limitations such as disallowed constructors.

### TraitComposer (`TraitComposer`)

- Contains static utility methods, primarily `doExtendTraits()`, invoked by the compiler on classes implementing traits.
- For each trait implemented by a class:
  - It applies the trait by adding delegation methods that call the corresponding static helper methods.
  - Transfers trait fields and resolves conflicts.
  - Verifies correct trait inheritance.
- Uses helper classes produced by `TraitASTTransformation` to weave trait behavior into the implementing class.

### TraitReceiverTransformer

- Used by `TraitASTTransformation` to transform expressions with `this` or trait field references inside trait methods.
- Converts instance method calls to static helper method calls with `this` as an explicit first argument.
- Handles special cases like `super` calls to generate static calls to trait super helper methods.
- Transforms field accesses to access corresponding generated fields with remapped names.

---

### Compilation Result

From a source trait such as:

```groovy
trait MyTrait {
    String greet() { "Hello" }
    private String secret() { "secret" }
}
```

Groovy generates:

- `MyTrait` interface with abstract or default methods.
- `MyTrait$Helper` static class with implementations of methods (`greet(TraitSelf this)`).
- Possibly `MyTrait$FieldHelper` classes for managing fields.
- Implementing classes contain synthesized methods delegating to the static helper methods, passing the instance as a parameter.

This approach allows multiple traits to be implemented simultaneously by a class and coordinate method inheritance and super calls, without JVM multiple inheritance conflicts.

---

## Limitations and Restrictions

### Final Classes and Map-to-Type Coercion

- A `final` class cannot implement traits if it uses map-to-type coercion because this requires generating a subclass at runtime, which is disallowed by `final`.  
- This practical limitation is documented and enforced during compilation.

**Sources:**  
[src/test/groovy/bugs/Groovy6374Bug.groovy:24-34]()

### Constructors in Traits

- Traits cannot declare constructors. Attempting to do so results in compilation errors because traits produce interfaces and static helper classes, which cannot have constructors in the usual sense.

### Static Members in Traits

- Static methods are supported in traits via the helper classes, but static fields are managed differently and have restrictions.

---

## Best Practices

| Scenario                   | Recommendation                                     |
|----------------------------|--------------------------------------------------|
| Need multiple inheritance  | Prefer traits over multiple abstract classes     |
| Share reusable behavior    | Use traits                                         |
| Need stateful composition  | Use trait fields; helper classes handle state     |
| Simple interface default   | Java 8+ interfaces with default methods may suffice |
| Avoid diamond problem       | Traits handle super calls explicitly              |
| Prefer composition over inheritance | Traits provide clean composability          |

---

## Trait Composition Comparison Table

| Feature              | Traits                                     | Interfaces                         | Abstract Classes                   |
|----------------------|--------------------------------------------|----------------------------------|----------------------------------|
| Multiple inheritance  | Yes                                        | Yes (default methods only)       | No                               |
| Method implementation| Yes (including private methods)             | Yes (default methods, no private) | Yes                              |
| Fields               | Yes (with helper class management)           | No (only static final constants) | Yes                              |
| Explicit super calls | Yes (`Trait.super.method()`)                  | Limited                          | Yes                              |
| Instantiable         | No                                          | No                               | No                               |
| Compatibility (JVM)  | Compiled into interfaces + helpers           | Java 8 interfaces                | Classes                          |
| Static compilation   | Supported                                    | Supported                       | Supported                       |

**Sources:**  
[src/test/groovy/bugs/Groovy7909Bug.groovy:25-74]()

---

## Summary

Groovy's trait implementation offers powerful composition-based multiple inheritance, surpassing Java interfaces by providing stateful behavior, private methods, and explicit super call composability. This is achieved through `TraitASTTransformation`, which breaks a trait declaration into an interface plus helper classes, and `TraitComposer`, which weaves trait behavior into implementing classes.

Through this compile-time mechanism, traits deliver flexible, reusable components within Groovy, fully compatible with both dynamic and static compilation modes, without JVM multiple inheritance conflicts.

---

# Class and Module Associations for Traits

```mermaid
classDiagram
    direction TB
    class TraitASTTransformation {
        +visit(ASTNode[], SourceUnit)
        -compilationUnit: CompilationUnit
    }
    class TraitComposer {
        +doExtendTraits(ClassNode, SourceUnit, CompilationUnit)
        -applyTrait(ClassNode, ClassNode, TraitHelpersTuple, SourceUnit)
    }
    class TraitReceiverTransformer {
        +transform(Expression): Expression
    }
    class Traits {
        +isTrait(ClassNode): boolean
        +findTraits(ClassNode): List
        +findHelpers(ClassNode): TraitHelpersTuple
    }
    class ClassNode {
        +getMethods(): List
        +getFields(): List
        +getInterfaces(): List
    }
    class CompilationUnit
    class SourceUnit
    
    TraitASTTransformation --|> ASTTransformationVisitor
    TraitASTTransformation --> CompilationUnit
    TraitASTTransformation --> SourceUnit
    TraitASTTransformation --> TraitReceiverTransformer
    TraitComposer --> Traits
    TraitComposer --> ClassNode
    TraitComposer --> SourceUnit
    TraitComposer --> CompilationUnit
    
    Traits --> TraitHelpersTuple
    TraitHelpersTuple --> ClassNode
    
    TraitReceiverTransformer --> ClassNode
    TraitReceiverTransformer --> SourceUnit
    
    ClassNode <|-- Trait (trait declaration)
    ClassNode <|-- Class (implementing class)
    ClassNode <|-- Interface (generated trait interface)
```

---

### Data Flow in Trait Transformation and Composition

```mermaid
flowchart TD
    source["Groovy Trait Source Code"] --> parser["Groovy Parser"]
    parser --> ast["AST Representation (ClassNode)"]
    ast --> transformation["TraitASTTransformation"]
    transformation --> generated["Generated Interface & Helper Classes"]
    generated --> compilation["Bytecode Generation"]
    compilation --> jvm["JVM Class Files"]
    jvm --> runtime["Runtime Execution"]
    
    implementingClass["ClassNode of Implementing Class"] --> TraitComposer["TraitComposer.doExtendTraits()"]
    TraitComposer --> delegation["Add Delegation Methods"]
    delegation --> implementingClass
    
    traitHelper["Trait Helper Classes"] -. used by .-> TraitReceiverTransformer["TraitReceiverTransformer: Rewrite 'this' calls"]
    TraitASTTransformation --> TraitReceiverTransformer
```

**Sources:**  
[src/main/java/org/codehaus/groovy/transform/trait/TraitASTTransformation.java:19-245]()  
[src/main/java/org/codehaus/groovy/transform/trait/TraitComposer.java:19-278]()  
[src/main/java/org/codehaus/groovy/transform/trait/TraitReceiverTransformer.java:19-157]()  
[src/main/java/org/codehaus/groovy/transform/trait/Traits.java:21-71]()  
[src/main/java/org/codehaus/groovy/ast/ClassNode.java:19-1237]()

---

# References

- `TraitASTTransformation` class: [src/main/java/org/codehaus/groovy/transform/trait/TraitASTTransformation.java:19-245]()
- `TraitComposer` class: [src/main/java/org/codehaus/groovy/transform/trait/TraitComposer.java:19-278]()
- `TraitReceiverTransformer` class: [src/main/java/org/codehaus/groovy/transform/trait/TraitReceiverTransformer.java:19-157]()
- `Traits` utility class: [src/main/java/org/codehaus/groovy/transform/trait/Traits.java:21-71]()
- `ClassNode` core AST representation: [src/main/java/org/codehaus/groovy/ast/ClassNode.java:19-1237]()
- Trait specification tests: [src/spec/test/TraitsSpecificationTest.groovy:19-235]()

---

This page is a leaf node (4.1) in the documentation tree under Special Language Features and covers Groovy's trait feature comprehensively from concept to technical implementation detail.

---

# Page: GINQ (Groovy Integrated Query)

# GINQ (Groovy Integrated Query)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/groovy/org/codehaus/groovy/ast/builder/AstSpecificationCompiler.groovy](src/main/groovy/org/codehaus/groovy/ast/builder/AstSpecificationCompiler.groovy)
- [src/main/java/groovy/transform/stc/ClosureSignatureHint.java](src/main/java/groovy/transform/stc/ClosureSignatureHint.java)
- [src/main/java/groovy/transform/stc/SimpleType.java](src/main/java/groovy/transform/stc/SimpleType.java)
- [src/main/java/org/codehaus/groovy/ast/expr/CastExpression.java](src/main/java/org/codehaus/groovy/ast/expr/CastExpression.java)
- [src/test/groovy/groovy/transform/stc/BugsSTCTest.groovy](src/test/groovy/groovy/transform/stc/BugsSTCTest.groovy)
- [subprojects/groovy-ginq/build.gradle](subprojects/groovy-ginq/build.gradle)
- [subprojects/groovy-ginq/src/main/groovy/groovy/ginq/transform/GQ.java](subprojects/groovy-ginq/src/main/groovy/groovy/ginq/transform/GQ.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqGroovyMethods.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqGroovyMethods.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/InvalidOptionException.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/InvalidOptionException.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBaseVisitor.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBaseVisitor.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBuilder.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBuilder.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstOptimizer.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstOptimizer.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstVisitor.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstVisitor.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/JoinExpression.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/JoinExpression.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/SetOperationExpression.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/SetOperationExpression.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/ShutdownExpression.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/ShutdownExpression.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/AbstractBound.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/AbstractBound.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/AsciiTableMaker.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/AsciiTableMaker.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/GroupResultImpl.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/GroupResultImpl.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/NamedRecord.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/NamedRecord.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/NamedTuple.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/NamedTuple.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Partition.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Partition.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/PartitionImpl.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/PartitionImpl.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Queryable.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Queryable.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollection.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollection.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableHelper.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableHelper.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/RowBound.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/RowBound.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/SourceRecord.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/SourceRecord.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/TooManyValuesException.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/TooManyValuesException.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/ValueBound.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/ValueBound.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Window.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Window.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowDefinition.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowDefinition.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowDefinitionImpl.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowDefinitionImpl.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowImpl.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowImpl.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/transform/GinqASTTransformation.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/transform/GinqASTTransformation.java)
- [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc](subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc)
- [subprojects/groovy-ginq/src/spec/test/org/apache/groovy/ginq/GinqTest.groovy](subprojects/groovy-ginq/src/spec/test/org/apache/groovy/ginq/GinqTest.groovy)
- [subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/GinqErrorTest.groovy](subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/GinqErrorTest.groovy)
- [subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/provider/collection/runtime/AsciiTableMakerTest.groovy](subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/provider/collection/runtime/AsciiTableMakerTest.groovy)
- [subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/provider/collection/runtime/NamedTupleTest.groovy](subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/provider/collection/runtime/NamedTupleTest.groovy)
- [subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollectionTest.groovy](subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollectionTest.groovy)

</details>



GINQ is a powerful DSL (Domain-Specific Language) feature in Apache Groovy that enables SQL-like querying of in-memory collections. GINQ allows developers to express complex collection processing operations using a familiar syntax resembling SQL, making data manipulation more readable and maintainable.

## Overview and Purpose

GINQ provides a higher-level abstraction over Groovy collections, allowing you to query and transform data using SQL-like syntax rather than chaining method calls or using complex loops. It supports operations such as filtering, projection, sorting, grouping, aggregation, joining, and window functions—similar to what you would expect in a database query language, but applied to in-memory objects.

The primary benefits of GINQ include:

- Declarative syntax for collection operations
- Support for complex collection transformations
- Improved code readability for data processing tasks
- Unified querying model across different collection types
- Optimization of collection operations

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:22-28]()

## Architecture

GINQ consists of several key components that work together to parse, optimize, and execute queries against in-memory collections.

```mermaid
flowchart TB
    subgraph "GINQ Architecture"
        GQ["GQ Macro/Annotation"]
        AST["GinqAstBuilder"]
        Optimizer["GinqAstOptimizer"]
        Walker["GinqAstWalker"]
        Runtime["QueryableCollection"]
        
        GQ --> AST
        AST --> |"builds AST"| Expr["GinqExpression"]
        Expr --> Optimizer
        Optimizer --> |"optimizes AST"| OptExpr["Optimized GinqExpression"]
        OptExpr --> Walker
        Walker --> |"generates method calls"| Runtime
        Runtime --> |"executes query"| Result["Query Result"]
    end
```

### Key Components:

1. **GQ Macro/Annotation**: Entry point for GINQ queries in Groovy code; transforms GINQ syntax to runtime calls.
2. **GinqAstBuilder**: Parses GINQ syntax and builds an Abstract Syntax Tree (AST) representing the GINQ query.
3. **GinqAstOptimizer**: Applies optimizations to the query AST to create a more efficient execution plan.
4. **GinqAstWalker**: Visits the optimized AST and generates chained method calls on `Queryable` runtime API.
5. **QueryableCollection**: Implements the runtime fluent API performing query logic on collections.

Sources: 
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBuilder.java:65-69]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstOptimizer.groovy:69-71]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy:109-114]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollection.java:81-90]()

## GINQ Syntax and Structure

GINQ uses a SQL-like syntax that must follow a specific clause order. The basic structure of a GINQ query is:

```mermaid
flowchart TD
    from["from (required)"] --> join["join (optional)"]
    join --> where["where (optional)"]
    where --> groupby["groupby (optional)"]
    groupby --> having["having (optional)"]
    groupby --> orderby["orderby (optional)"]
    having --> orderby
    orderby --> limit["limit (optional)"]
    limit --> select["select (required)"]
```

A representative query block looks like this:

```groovy
GQ {
    from <alias> in <data_source>
    [join/innerjoin/leftjoin/rightjoin/fulljoin/crossjoin <alias> in <data_source> on <condition>]
    [where <condition>]
    [groupby <expression> [as <alias>] [having <condition>]]
    [orderby <expression> [in (asc|desc)]]
    [limit [<offset>,] <size>]
    select <expression> [as <alias>]
}
```

The simplest query has just `from` and `select`:

```groovy
GQ {
    from n in [0, 1, 2]
    select n
}
```

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:31-55]()

## Query Execution Pipeline

The lifecycle of a GINQ query execution involves several phases from source code to runtime evaluation:

```mermaid
sequenceDiagram
    participant User
    participant GQMacro as "GQ Macro"
    participant AST as "GinqAstBuilder"
    participant Optimizer as "GinqAstOptimizer"
    participant Walker as "GinqAstWalker"
    participant Queryable as "QueryableCollection"
    
    User->>GQMacro: GQ { from n in [1,2,3] select n }
    GQMacro->>AST: buildAST(code)
    AST->>GQMacro: GinqExpression
    
    alt optimize=true
        GQMacro->>Optimizer: optimize(expression)
        Optimizer->>GQMacro: optimizedExpression
    end
    
    GQMacro->>Walker: visit(expression)
    Walker->>Queryable: convert to method calls
    Queryable->>User: return Queryable result
    
    Note right of User: Result is lazy evaluated
    User->>Queryable: toList()/stream()
    Queryable->>User: materialized results
```

- **Parsing**: The `GinqAstBuilder` parses the query code block into an AST representation.
- **Optimization**: `GinqAstOptimizer` optionally rewrites the AST to optimize execution.
- **Code Generation**: `GinqAstWalker` traverses the AST, generating method calls on the runtime API (`Queryable`).
- **Runtime Execution**: The resulting `Queryable` object lazily executes the query when enumerated or materialized.

Sources:
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqGroovyMethods.groovy:104-119]()
- [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:77-86]()

## GINQ Expression Model

GINQ internally represents queries as a nested hierarchy of expression objects reflecting the SQL-like clauses:

```mermaid
classDiagram
    AbstractGinqExpression <|-- GinqExpression
    AbstractGinqExpression <|-- DataSourceExpression
    AbstractGinqExpression <|-- FilterExpression
    AbstractGinqExpression <|-- GroupExpression
    AbstractGinqExpression <|-- OrderExpression
    AbstractGinqExpression <|-- LimitExpression
    AbstractGinqExpression <|-- SelectExpression
    
    DataSourceExpression <|-- FromExpression
    DataSourceExpression <|-- JoinExpression
    FilterExpression <|-- WhereExpression
    FilterExpression <|-- OnExpression
    FilterExpression <|-- HavingExpression
    
    GinqExpression --> "1" FromExpression: has
    GinqExpression --> "*" JoinExpression: has
    GinqExpression --> "0..1" WhereExpression: has
    GinqExpression --> "0..1" GroupExpression: has
    GinqExpression --> "0..1" OrderExpression: has
    GinqExpression --> "0..1" LimitExpression: has
    GinqExpression --> "1" SelectExpression: has
    
    JoinExpression --> "0..1" OnExpression: has
    GroupExpression --> "0..1" HavingExpression: has
```

- `GinqExpression` is the root representing an entire query.
- `FromExpression`, `JoinExpression` represent sources.
- `WhereExpression`, `OnExpression`, and `HavingExpression` represent filters.
- `GroupExpression`, `OrderExpression`, `LimitExpression` represent grouping, sorting, and pagination.
- `SelectExpression` represents the projection (the output columns).

Sources:
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/GinqExpression.java]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/JoinExpression.java:31-103]()

## Data Sources

GINQ supports a variety of data sources for queries. These can be combined seamlessly:

| Data Source Type | Description | Example |
|------------------|-------------|---------|
| Iterable         | Any Groovy/Java collection implementing Iterable | `from n in [1, 2, 3]` |
| Stream           | Java Stream API objects | `from n in [1, 2, 3].stream()` |
| Array            | Java arrays | `from n in (1..3).toArray()` |
| GINQ Result      | Nested GINQ query results | `from n in (GQ { from m in [1, 2, 3] select m })` |

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:127-149]()

## Key Features

### Selection and Projection

The `select` clause defines the output of the query. Capabilities include:

- Single item selection: `select n`
- Expression projection: `select n * 2`
- Multiple columns: `select n.name, n.age`
- Column aliasing: `select n.name as personName`
- Object construction within `select`: `select new Person(n.name)`
- `distinct` modifier (e.g., `select distinct(n)`)

Example:

```groovy
def result = GQ {
    from n in [1, 2, 3]
    select n * 2
}.toList()
// result = [2, 4, 6]

def persons = GQ {
    from name in ['Daniel', 'Paul', 'Eric']
    select new Person(name)
}.toList()
```

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:151-174]()

### Filtering

The `where` clause filters input rows by conditions:

```groovy
def filtered = GQ {
    from n in [0, 1, 2, 3, 4, 5]
    where n > 0 && n <= 3
    select n * 2
}.toList()
// filtered = [2, 4, 6]
```

Supported filter operators include:
- Comparisons: `==`, `!=`, `>`, `<`, `>=`, `<=`
- Logical operators: `&&`, `||`, `!`
- Collection membership: `in`, `!in`
- Existential checks: `exists`, `!exists`

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:188-237]()

### Joining

GINQ supports various joins between collections:

| Join Type    | Syntax                                         | Description                                        |
|--------------|------------------------------------------------|--------------------------------------------------|
| Smart Join   | `join n2 in ds2 on n1 == n2`                   | Chooses optimal join type based on data           |
| Inner Join   | `innerjoin n2 in ds2 on n1 == n2`              | Returns matching pairs from both sides            |
| Left Join    | `leftjoin n2 in ds2 on n1 == n2`               | Returns all left, matched right or null           |
| Right Join   | `rightjoin n2 in ds2 on n1 == n2`              | Returns all right, matched left or null           |
| Full Join    | `fulljoin n2 in ds2 on n1 == n2`               | Returns all matched and unmatched rows            |
| Cross Join   | `crossjoin n2 in ds2`                           | Cartesian product (no `on` clause needed)         |
| Hash Join    | `innerhashjoin n2 in ds2 on n1 == n2`          | Uses hash table for equi-join (efficient)          |

Example:

```groovy
def joined = GQ {
    from n1 in [1, 2, 3]
    join n2 in [1, 3] on n1 == n2
    select n1, n2
}.toList()
// joined = [[1, 1], [3, 3]]
```

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:239-299]()

### Grouping and Aggregation

The `groupby` clause groups data and enables aggregation:

```groovy
def groups = GQ {
    from n in [1, 2, 3, 4]
    groupby n % 2 as x
    orderby x
    select x, count(x)
}.toList()
// groups = [[0, 2], [1, 2]]
```

Supported aggregate functions:

| Function      | Description                                    |
|---------------|------------------------------------------------|
| count()       | Count of rows (SQL COUNT(*))                   |
| count(expr)   | Count of non-null values of expression          |
| min(expr)     | Minimum value                                   |
| max(expr)     | Maximum value                                   |
| sum(expr)     | Sum of values                                  |
| avg(expr)     | Average (arithmetic mean)                       |
| list(expr)    | List aggregation                               |
| median(expr)  | Median value                                   |
| stdev(expr)   | Sample standard deviation                       |
| stdevp(expr)  | Population standard deviation                   |
| var(expr)     | Sample variance                                |
| varp(expr)    | Population variance                            |
| agg(expr)     | Custom aggregation                             |

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:301-454]()

### Sorting

The `orderby` clause sorts the results:

```groovy
def sorted = GQ {
    from n in [3, 1, 2]
    orderby n in desc
    select n
}.toList()
// sorted = [3, 2, 1]
```

Supports:
- Ascending (default): `orderby n`
- Descending: `orderby n in desc`
- Multiple columns: `orderby x, y`
- Null handling: `nullsfirst`, `nullslast` modifiers

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:487-538]()

### Pagination

The `limit` clause restricts the result set size:

```groovy
def limited = GQ {
    from n in [1, 2, 3, 4, 5]
    limit 3
    select n
}.toList()
// limited = [1, 2, 3]

def limitedOffset = GQ {
    from n in [1, 2, 3, 4, 5]
    limit 2, 2
    select n
}.toList()
// limitedOffset = [3, 4]
```

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:539-551]()

### Window Functions

GINQ supports comprehensive window functions, which calculate values over groups of rows relative to the current row:

```groovy
def windowResult = GQ {
    from n in [1, 1, 2, 2]
    select n, (rowNumber() over())
}.toList()
```

Window function categories:

| Type          | Examples                           | Description                            |
|---------------|----------------------------------|--------------------------------------|
| Numbering     | rowNumber(), rank(), denseRank() | Row position numbering                |
| Distribution  | percentRank(), cumeDist(), ntile() | Rank/statistical functions            |
| Navigation    | lead(), lag(), firstValue(), lastValue() | Access rows around current row       |
| Aggregation   | count(), sum(), avg(), min(), max() | Aggregate summaries over windows    |

Window frames can be defined by partitioning, ordering, and row/range bounds.

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:552-858]()

## Nested Queries

GINQ supports nested subqueries in different clauses.

### Nested Query in FROM:

```groovy
def result = GQ {
    from v in (
        from n in [1, 2, 3]
        select n
    )
    select v
}.toList()
assert [1, 2, 3] == result
```

### Nested Query in WHERE:

```groovy
def result = GQ {
    from n in [0, 1, 2]
    where n in (
        from m in [1, 2]
        select m
    )
    select n
}.toList()
assert [1, 2] == result
```

### Nested Query in SELECT (correlated subquery):

```groovy
def result = GQ {
    from n in [2, 3]
    select n, (
        from m in [2, 3, 4]
        where m == n
        limit 1
        select m
    ) as sameNumber
}.toList()
```

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:552-585]()

## Query Optimization

GINQ optionally optimizes queries by rewriting the AST before execution. Typical optimizations include:

- **Filter pushdown**: Moving `where` conditions closer to data sources, reducing processed data.
- **Join optimization**: Choosing efficient join strategies (e.g., hash joins).
- **Subquery optimization**: Flattening or reordering nested queries.

Example transformation:

Before:
```groovy
GQ {
    from n1 in nums1
    innerjoin n2 in nums2 on n1 == n2
    where n1 > 1 && n2 <= 3
    select n1, n2
}
```

After optimization:
```groovy
GQ {
    from n1 in (
        from alias1 in nums1
        where alias1 > 1
        select alias1
    )
    innerjoin n2 in (
        from alias2 in nums2
        where alias2 <= 3
        select alias2
    ) on n1 == n2
    select n1, n2
}
```

Sources: [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstOptimizer.groovy:41-67]()

## Integration with Groovy

GINQ is tightly integrated into Groovy’s language via macros, annotations, and runtime APIs.

### GQ Macro

The `GQ` macro serves as the entry point, transforming the contained DSL code into runtime calls:

```groovy
def result = GQ {
    from n in [1, 2, 3]
    select n * 2
}
assert [2, 4, 6] == result.toList()
```

### GQL Macro

`GQL` is a shorthand for `GQ` with `toList()` call:

```groovy
def result = GQL {
    from n in [1, 2, 3]
    select n * 2
}
assert [2, 4, 6] == result
```

### @GQ Annotation

Annotate methods with `@GQ` to transform their bodies into GINQ queries:

```groovy
@GQ
List<Integer> getDoubles() {
    from n in [1, 2, 3]
    select n * 2
}
assert [2, 4, 6] == getDoubles()
```

Sources: 
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqGroovyMethods.groovy:57-102]()
- [subprojects/groovy-ginq/src/main/groovy/groovy/ginq/transform/GQ.java:32-40]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/transform/GinqASTTransformation.java]()

## Parallel Querying

GINQ supports parallel execution for queries to improve performance on multicore architectures.

Enable parallelism via macro configuration:

```groovy
def result = GQ(parallel: true) {
    from n in [1, 2, 3]
    select n * 2
}
```

Or via annotation attribute:

```groovy
@GQ(parallel = true)
def getDoubles() {
    from n in [1, 2, 3]
    select n * 2
}
```

The parallel execution leverages thread pools managed internally (`ThreadPoolHolder`).

Sources: [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableHelper.groovy:100-102, 144-179]()

## Runtime Implementation

The core runtime abstraction is the `Queryable` interface, implemented primarily by `QueryableCollection`, which processes data via method chaining implementing query operators.

```mermaid
classDiagram
    class Queryable {
        <<interface>>
        +from(Iterable) : Queryable
        +from(Stream) : Queryable
        +from(Array) : Queryable
        +innerJoin() : Queryable
        +leftJoin() : Queryable
        +rightJoin() : Queryable
        +fullJoin() : Queryable
        +where() : Queryable
        +groupBy() : Queryable
        +orderBy() : Queryable
        +limit() : Queryable
        +select() : Queryable
        +toList() : List
        +stream() : Stream
    }
    
    Queryable <|-- QueryableCollection
    Queryable <|-- GroupResultImpl
    Queryable <|-- WindowImpl
    
    class QueryableCollection {
        -sourceIterable : Iterable
        -sourceStream : Stream
        +innerJoin() : Queryable
        +leftJoin() : Queryable
        +rightJoin() : Queryable
        +fullJoin() : Queryable
        +where() : Queryable
        +groupBy() : Queryable
        +orderBy() : Queryable
        +limit() : Queryable
        +select() : Queryable
        +count() : Long
        +sum() : BigDecimal
        +avg() : BigDecimal
    }
    
    class Window {
        <<interface>>
        +rowNumber() : long
        +rank() : Long
        +denseRank() : Long
        +percentRank() : BigDecimal
        +cumeDist() : BigDecimal
        +ntile() : long
        +lead() : Object
        +lag() : Object
        +firstValue() : Object
        +lastValue() : Object
        +nthValue() : Object
    }
    
    class WindowDefinition {
        +partitionBy() : Function
        +orderBy() : List
        +rows() : RowBound
        +range() : ValueBound
    }
    
    Window --> WindowDefinition
```

- `QueryableCollection` holds a source dataset (`Iterable` or `Stream`) and implements query operators as stream transformations.
- Joins are implemented with nested iterations or hash join strategies.
- Window functions are provided via `Window` interface implemented by `WindowImpl`.
- `GroupResultImpl` supports grouping and aggregation.

Sources:
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Queryable.java:40-104]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollection.java:81-195]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Window.java:39-77]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowImpl.java:43-211]()

## Limitations

- GINQ is currently not well-supported with Groovy’s Static Type Checking (STC) enabled; it is often used with dynamic typing.
- Some advanced SQL features like pivot tables are not implemented.
- Performance may degrade with extremely large data sets, although the optimizer and parallelism mitigate some issues.

Sources: [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc:87-89]()

## Conclusion

GINQ expands Groovy with a powerful, expressive SQL-like query syntax for in-memory data sources. It unifies querying across collections and enables complex data processing with declarative semantics. By bridging user-friendly syntax, AST transformations, and a robust runtime API, GINQ offers a performant and maintainable solution for collection queries and data manipulations in Groovy.

---

# Associations: Natural Language Concepts to Code Entities

### Mapping DSL Entry Points and Visitors

```mermaid
graph LR
  DSL["GINQ DSL\n 'GQ' macro/block"] --> GinqGroovyMethods["class GinqGroovyMethods (subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqGroovyMethods.groovy)"]
  GinqGroovyMethods --> GinqAstBuilder["class GinqAstBuilder"]
  GinqAstBuilder --> GinqExpression["GinqExpression AST model"]
  GinqExpression --> GinqAstOptimizer["class GinqAstOptimizer"]
  GinqAstOptimizer --> GinqAstWalker["class GinqAstWalker\n(Visitor to generate method calls)"]
  GinqAstWalker --> QueryableRuntime["Queryable/QueryableCollection runtime classes"]
```

- User writes DSL block via `GQ` macro (`GinqGroovyMethods`)
- `GinqAstBuilder` builds AST from DSL source code
- AST modeled as `GinqExpression` and subtypes
- `GinqAstOptimizer` applies AST transformations
- `GinqAstWalker` visits optimized AST to generate runtime calls
- `QueryableCollection` executes query logic on collections

Sources:
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqGroovyMethods.groovy]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBuilder.java]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollection.java]()

### Mapping Queryable Interface and Implementations

```mermaid
graph TD
  QueryableInterface["Queryable<T> interface"]
  QueryableCollectionImpl["QueryableCollection<T> (implements Queryable)"]
  GroupResultImpl["GroupResultImpl<T> (implements Queryable)"]
  WindowImplClass["WindowImpl<T, U> (implements Window & Queryable)"]
  
  QueryableInterface <|-- QueryableCollectionImpl
  QueryableInterface <|-- GroupResultImpl
  QueryableInterface <|-- WindowImplClass
  
  QueryableCollectionImpl --> Stream/IterableData["Backed by Stream / Iterable"]
  WindowImplClass --> WindowDefinitionEntity["WindowDefinition info"]
```

- `Queryable` is the central interface representing queryable collections
- `QueryableCollection` is the main runtime engine executing queries on collections/streams
- `GroupResultImpl` models grouped query outputs
- `WindowImpl` provides window functions with partitioning and ordering context

Sources:
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Queryable.java]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollection.java]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowImpl.java]()

---

# Summary Table of Macro-to-Runtime Flow

| DSL Element          | AST Class / Visitor        | Runtime Class / Method                          |
|----------------------|---------------------------|------------------------------------------------|
| GQ/GQL Macro          | `GinqGroovyMethods.GQ()`  | entry, calls `GinqAstBuilder.buildAST()`       |
| SQL-like DSL          | `Ginq Expression` Classes | built by `GinqAstBuilder` & optimized by `GinqAstOptimizer`                   |
| AST Walking/CodeGen   | `GinqAstWalker`           | generates method calls on `Queryable` interface|
| Collection Queries    | -                         | `QueryableCollection` implements all query operators|
| Joins                | `JoinExpression`          | `innerJoin()`, `leftJoin()`, `rightJoin()` etc. in `QueryableCollection`      |
| Window Functions      | `WindowDefinition` & `Window` | `WindowImpl` implementing window APIs                |

Sources:
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqGroovyMethods.groovy]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBuilder.java]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollection.java]()
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowImpl.java]()

---

# References

- `subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc`
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqGroovyMethods.groovy`
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBuilder.java`
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstOptimizer.groovy`
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy`
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Queryable.java`
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollection.java`
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Window.java`
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowImpl.java`
- `subprojects/groovy-ginq/src/main/groovy/groovy/ginq/transform/GQ.java`
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/transform/GinqASTTransformation.java`

---

# Page: Closures, Lambdas & Method References

# Closures, Lambdas & Method References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/codenarc/codenarc.groovy](config/codenarc/codenarc.groovy)
- [src/main/java/groovy/lang/Closure.java](src/main/java/groovy/lang/Closure.java)
- [src/main/java/groovy/lang/ExpandoMetaClass.java](src/main/java/groovy/lang/ExpandoMetaClass.java)
- [src/main/java/groovy/lang/MetaClassImpl.java](src/main/java/groovy/lang/MetaClassImpl.java)
- [src/main/java/groovy/lang/MetaMethod.java](src/main/java/groovy/lang/MetaMethod.java)
- [src/main/java/groovy/transform/DefaultsMode.java](src/main/java/groovy/transform/DefaultsMode.java)
- [src/main/java/groovy/transform/TupleConstructor.java](src/main/java/groovy/transform/TupleConstructor.java)
- [src/main/java/groovy/transform/stc/POJO.java](src/main/java/groovy/transform/stc/POJO.java)
- [src/main/java/org/codehaus/groovy/ast/IntersectionTypeClassNode.java](src/main/java/org/codehaus/groovy/ast/IntersectionTypeClassNode.java)
- [src/main/java/org/codehaus/groovy/ast/tools/ParameterUtils.java](src/main/java/org/codehaus/groovy/ast/tools/ParameterUtils.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/LambdaWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/LambdaWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/MopWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/MopWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/indy/sc/IndyStaticTypesMultiTypeDispatcher.java](src/main/java/org/codehaus/groovy/classgen/asm/indy/sc/IndyStaticTypesMultiTypeDispatcher.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/AbstractFunctionalInterfaceWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/AbstractFunctionalInterfaceWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesClosureWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesClosureWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesFunctionalInterfaceMetadataKey.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesFunctionalInterfaceMetadataKey.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaAnalyzer.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaAnalyzer.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesWriterController.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesWriterController.java)
- [src/main/java/org/codehaus/groovy/runtime/IntersectionCastSupport.java](src/main/java/org/codehaus/groovy/runtime/IntersectionCastSupport.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java](src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaMethod.java](src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaMethod.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java](src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/TransformMetaMethod.java](src/main/java/org/codehaus/groovy/runtime/metaclass/TransformMetaMethod.java)
- [src/main/java/org/codehaus/groovy/transform/InheritConstructorsASTTransformation.java](src/main/java/org/codehaus/groovy/transform/InheritConstructorsASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/RecordBaseASTStubber.java](src/main/java/org/codehaus/groovy/transform/RecordBaseASTStubber.java)
- [src/main/java/org/codehaus/groovy/transform/stc/StaticTypesMarker.java](src/main/java/org/codehaus/groovy/transform/stc/StaticTypesMarker.java)
- [src/spec/doc/core-closures.adoc](src/spec/doc/core-closures.adoc)
- [src/spec/doc/core-differences-java.adoc](src/spec/doc/core-differences-java.adoc)
- [src/spec/doc/core-object-orientation.adoc](src/spec/doc/core-object-orientation.adoc)
- [src/spec/doc/core-operators.adoc](src/spec/doc/core-operators.adoc)
- [src/spec/doc/core-semantics.adoc](src/spec/doc/core-semantics.adoc)
- [src/spec/doc/core-syntax.adoc](src/spec/doc/core-syntax.adoc)
- [src/spec/test/ClassTest.groovy](src/spec/test/ClassTest.groovy)
- [src/spec/test/ClosuresSpecTest.groovy](src/spec/test/ClosuresSpecTest.groovy)
- [src/spec/test/DifferencesFromJavaTest.groovy](src/spec/test/DifferencesFromJavaTest.groovy)
- [src/spec/test/OperatorsTest.groovy](src/spec/test/OperatorsTest.groovy)
- [src/spec/test/PrimitiveTest.groovy](src/spec/test/PrimitiveTest.groovy)
- [src/spec/test/SaferScriptingASTTransformsTest.groovy](src/spec/test/SaferScriptingASTTransformsTest.groovy)
- [src/spec/test/SemanticsTest.groovy](src/spec/test/SemanticsTest.groovy)
- [src/spec/test/SyntaxTest.groovy](src/spec/test/SyntaxTest.groovy)
- [src/spec/test/objectorientation/MethodsTest.groovy](src/spec/test/objectorientation/MethodsTest.groovy)
- [src/spec/test/typing/TypeCheckingHintsTest.groovy](src/spec/test/typing/TypeCheckingHintsTest.groovy)
- [src/spec/test/typing/TypeCheckingJavaTest.java](src/spec/test/typing/TypeCheckingJavaTest.java)
- [src/spec/test/typing/TypeCheckingTest.groovy](src/spec/test/typing/TypeCheckingTest.groovy)
- [src/test-resources/META-INF/groovy/org.codehaus.groovy.runtime.ExtensionModule](src/test-resources/META-INF/groovy/org.codehaus.groovy.runtime.ExtensionModule)
- [src/test-resources/core/SafeChainOperator.groovy](src/test-resources/core/SafeChainOperator.groovy)
- [src/test/groovy/bugs/Groovy11929.groovy](src/test/groovy/bugs/Groovy11929.groovy)
- [src/test/groovy/bugs/Groovy6567.groovy](src/test/groovy/bugs/Groovy6567.groovy)
- [src/test/groovy/bugs/Groovy8002.groovy](src/test/groovy/bugs/Groovy8002.groovy)
- [src/test/groovy/bugs/Groovy9244.groovy](src/test/groovy/bugs/Groovy9244.groovy)
- [src/test/groovy/bugs/JavaClosureSubclassCallOverrideBug.java](src/test/groovy/bugs/JavaClosureSubclassCallOverrideBug.java)
- [src/test/groovy/gls/invocation/ClosureDelegationTest.groovy](src/test/groovy/gls/invocation/ClosureDelegationTest.groovy)
- [src/test/groovy/gls/invocation/MethodSelectionTest.groovy](src/test/groovy/gls/invocation/MethodSelectionTest.groovy)
- [src/test/groovy/groovy/lang/IntersectionCoercionTest.groovy](src/test/groovy/groovy/lang/IntersectionCoercionTest.groovy)
- [src/test/groovy/groovy/lang/MetaClassTest.java](src/test/groovy/groovy/lang/MetaClassTest.java)
- [src/test/groovy/groovy/lang/MixinTest.groovy](src/test/groovy/groovy/lang/MixinTest.groovy)
- [src/test/groovy/groovy/transform/stc/IntersectionCastSTCTest.groovy](src/test/groovy/groovy/transform/stc/IntersectionCastSTCTest.groovy)
- [src/test/groovy/groovy/transform/stc/LambdaTest.groovy](src/test/groovy/groovy/transform/stc/LambdaTest.groovy)
- [src/test/groovy/groovy/transform/stc/MethodReferenceTest.groovy](src/test/groovy/groovy/transform/stc/MethodReferenceTest.groovy)
- [src/test/groovy/org/apache/groovy/parser/antlr4/IntersectionCastParserTest.groovy](src/test/groovy/org/apache/groovy/parser/antlr4/IntersectionCastParserTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/TypeAnnotationsTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/TypeAnnotationsTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/CombinedIndyAndStaticCompilationTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/CombinedIndyAndStaticCompilationTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompilationTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompilationTest.groovy)
- [src/test/groovy/org/codehaus/groovy/transform/traitx/Groovy11968.groovy](src/test/groovy/org/codehaus/groovy/transform/traitx/Groovy11968.groovy)
- [subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/NonCapturingLambda.groovy](subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/NonCapturingLambda.groovy)
- [subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/NonCapturingLambdaBench.java](subprojects/performance/src/jmh/groovy/org/apache/groovy/bench/NonCapturingLambdaBench.java)

</details>



This document describes how Apache Groovy implements functional programming constructs: closures (Groovy's native function objects), Java 8+ lambda expressions, and method references. It explains the internal mechanisms, bytecode generation strategies, and optimizations supporting these features.

## 1. Overview and Purpose

Groovy provides three primary functional programming constructs:

1. **Closures**: Groovy's original function objects, written as `{ param -> body }`
2. **Lambdas**: Java 8+ compatible lambda expressions, written as `param -> body`
3. **Method References**: Java 8+ compatible method references, e.g., `String::length`

These features are implemented differently based on whether code is compiled dynamically (normal Groovy) or statically (using `@CompileStatic`).

### Relationship Between Constructs

```mermaid
flowchart TD
    subgraph "Groovy Code Constructs"
        Closure["Closure\n{ param -> body }"]
        Lambda["Lambda\nparam -> body"]
        MethodRef["Method Reference\nString::length"]
    end
    
    subgraph "Implementation Strategy"
        DynamicImpl["Dynamic Implementation\n(Regular Groovy)"]
        StaticImpl["Static Implementation\n(@CompileStatic)"]
    end
    
    subgraph "Runtime Representation"
        ClosureClass["Inner class extending\ngroovy.lang.Closure"]
        InvokeDynamic["JVM invokedynamic\ninstruction"]
    end
    
    Closure --> DynamicImpl
    Closure --> StaticImpl
    Lambda --> DynamicImpl
    Lambda --> StaticImpl
    MethodRef --> DynamicImpl
    MethodRef --> StaticImpl
    
    DynamicImpl --> ClosureClass
    StaticImpl --> ClosureClass
    StaticImpl -.->|For functional interfaces| InvokeDynamic
```

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:75-432](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:84-362](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:76-468]()

---

## 2. Closures Implementation

Groovy closures are fundamental function objects implemented as instances of `groovy.lang.Closure`. The Groovy compiler generates an anonymous inner class for each closure expression.

### Bytecode Generation Process

The class `ClosureWriter` is responsible for generating bytecode of closure expressions, synthesizing a subclass of `Closure` that contains the closure body logic.

```mermaid
flowchart TD
    ClosureExpr["Closure Expression\n{ param -> body }"] --> CreateClass["Create inner class\nextending Closure"]
    
    CreateClass --> AddFields["Add fields for\nshared variables"]
    AddFields --> AddConstructor["Add constructor\ncapturing context"]
    AddConstructor --> AddDoCall["Add doCall method\nwith closure body"]
    AddDoCall --> AddCallMethods["Add convenience\ncall methods"]
    
    AddCallMethods --> CompileInnerClass["Compile inner class"]
    CompileInnerClass --> InstantiateAtCallSite["Generate code to\ninstantiate at call site"]
```

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:90-137](), [src/main/java/org/codehau...
See more at [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:194-262]()

### Generated Closure Structure

The generated closure class typically has the following structure:

```mermaid
classDiagram
    class Closure {
        +call(Object... args)
        +doCall(Object arg)
        #getThisObject()
        #getOwner()
        #getDelegate()
    }
    
    class GeneratedClosure {
        -Object _outerInstance
        -Object _thisObject
        -Type1 sharedVar1
        -Type2 sharedVar2
        +GeneratedClosure(Object owner, Object thisObject, Type1 var1, Type2 var2)
        +doCall(ParamType param)
        +call(ParamType param)
    }
    
    Closure <|-- GeneratedClosure
```

This generated closure class captures references to relevant outer variables (shared variables). It has an overriding `doCall` method containing the closure's body code and delegates `call` methods for flexible invocation.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:221-231](), [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:300-318]()

### Shared Variables Handling

Closures support accessing and modifying variables from their surrounding scope.

This is implemented by:

- Detecting shared variables (variables used both inside and outside the closure)
- Adding corresponding fields in the generated closure class for each shared variable
- Passing these as constructor parameters when instantiating the closure class
- Managing special "shared variable" types if variables are mutated inside closures to maintain consistency

```groovy
def x = 1
def closure = { x++ }
closure()
println x  // Outputs 2
```

The compiler captures such variables explicitly to preserve semantics.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:403-419](), [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:124-131]()

### Static Compilation Enhancements

In statically compiled Groovy (`@CompileStatic`), the `StaticTypesClosureWriter` class improves performance by:

- Using direct calls instead of dynamic calls
- Resolving method targets at compile time
- Generating specific `call` methods with concrete parameter types

This reduces runtime overhead of dynamic dispatch observed in normal Groovy closures.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesClosureWriter.java:59-77](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesClosureWriter.java:110-121]()

---

## 3. Lambdas Implementation

Groovy supports Java 8+ lambda expressions, matching the syntax and semantics of the Java language as closely as possible.

### Lambda vs Closure

Though Groovy closures and lambda expressions look similar, they have distinct implementations and semantics under static compilation.

Example:

```groovy
// Closure
def closure = { String s -> s.toUpperCase() }

// Lambda targeting a Java functional interface
java.util.function.Function<String, String> lambda = s -> s.toUpperCase()
```

While closures are always subclasses of `groovy.lang.Closure`, lambdas targeting functional interfaces are compiled to invoke dynamic instructions or specialized classes under static compilation.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/LambdaWriter.java:24-37](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:84-96]()

### Implementation Strategy

```mermaid
flowchart TD
    Lambda["Lambda Expression\nparam -> body"] --> StaticCheck{"@CompileStatic?"}
    
    StaticCheck -->|No| ClosureImpl["Implement as\nClosure Subclass"]
    StaticCheck -->|Yes| FunctionalCheck{"Targets Functional\nInterface?"}
    
    FunctionalCheck -->|No| ClosureImpl
    FunctionalCheck -->|Yes| CreateLambdaClass["Create lambda class\nwith doCall method"]
    
    CreateLambdaClass --> GenerateInvokeDynamic["Generate invokedynamic\ninstruction"]
    
    GenerateInvokeDynamic --> JVMOptimize["JVM optimizes\nlambda at runtime"]
```

- In dynamic Groovy, lambdas descend into closures for implementation.
- In static mode, if the target is a functional interface (SAM type), Groovy generates an invoke dynamic call and a lambda class implementing the interface.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:99-106](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:126-136]()

### InvokeDynamic Implementation

For statically compiled lambdas targeting functional interfaces, Groovy uses the JVM's `invokedynamic` instruction:

- It creates a synthetic lambda class implementing the functional interface.
- Creates a bootstrap method handle to describe how to instantiate the lambda.
- Passes the implementation method handle, method name, and signature to the bootstrap.
- JVM generates a high-performance lambda object at runtime.

This leverages JVM optimizations including inlining and method handle caching.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:126-136](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/AbstractFunctionalInterfaceWriter.java:50-59]()

### Serializable Lambdas

If the target functional interface extends `Serializable`, Groovy adds serialization support to the generated lambda:

- Marks the lambda expression serializable internally.
- Generates special `$deserializeLambda$` methods to support deserialization.
- Passes serialization flags and generates additional bytecode to maintain consistency.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:109-111](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:303-361]()

---

## 4. Method References Implementation

Groovy supports method references in the form `ClassName::methodName` compatible with Java 8+ syntax.

### Types of Method References

Groovy supports all four Java method reference forms:

1. Static method references: `ClassName::staticMethod`
2. Instance method references of a particular object: `object::instanceMethod`
3. Instance method references of an arbitrary object of a particular type: `ClassName::instanceMethod`
4. Constructor references: `ClassName::new`

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:107-168]()

### Implementation Process

For statically compiled method references, `StaticTypesMethodReferenceExpressionWriter` generates bytecode, including:

```mermaid
flowchart TD
    MethodRef["Method Reference\nString::length"] --> CheckTarget{"Targets Functional\nInterface?"}
    
    CheckTarget -->|No| FallbackImpl["Use Closure-based fallback"]
    CheckTarget -->|Yes| ResolveMethod["Resolve target method"]
    
    ResolveMethod --> HandleType{"Determine Reference Type"}
    
    HandleType -->|"Constructor"| CreateConstructorMethod["Create synthetic\nconstructor method"]
    HandleType -->|"Static Method"| UseStaticMethod["Use static method\ndirectly"]
    HandleType -->|"Instance Method"| CreateAdapterMethod["Create adapter method\nif needed"]
    HandleType -->|"Extension Method"| CreateExtensionAdapter["Create extension\nmethod adapter"]
    
    CreateConstructorMethod --> GenerateInvokeDynamic["Generate invokedynamic\nfor lambda"]
    UseStaticMethod --> GenerateInvokeDynamic
    CreateAdapterMethod --> GenerateInvokeDynamic
    CreateExtensionAdapter --> GenerateInvokeDynamic
```

- For native method handle compatibility, synthetic bridge methods or adapters might be created.
- Constructor references get special synthetic method wrappers.
- Method references can be serializable if the interface mandates.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:83-204]()

### Special Case Handling

- Adapter methods for extension methods are synthesized to adjust invocation signatures ([lines 228-243]).
- Variadic target methods receive adapter methods for fixed arity compatibility ([lines 245-285]).
- Private member access requires bridge methods ([lines 124-128]).
- Constructor references use synthetic factory methods ([lines 287-305]).

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:228-305]()

---

## 5. Common Infrastructure and Runtime Behavior

Both lambda and method reference writers share an interface `AbstractFunctionalInterfaceWriter` which provides:

- Creation of invoke dynamic bootstrap methods handling serialization and marker interfaces.
- Utility methods for method descriptors and parameter type conversions.
- Facilities for generating invokedynamic instruction operands.

```mermaid
classDiagram
    class AbstractFunctionalInterfaceWriter {
        +createMethodDescriptor(MethodNode)
        +createBootstrapMethod(boolean, boolean)
        +createBootstrapMethodArguments(...)
        +convertParameterType(ClassNode, ClassNode)
    }
    
    class StaticTypesLambdaWriter {
        +writeLambda(LambdaExpression)
        -createLambdaClass(LambdaExpression, int, MethodNode)
        -addSyntheticLambdaMethodNode(...)
    }
    
    class StaticTypesMethodReferenceExpressionWriter {
        +writeMethodReferenceExpression(MethodReferenceExpression)
        -findMethodRefMethod(...)
        -addSyntheticMethodForConstructorReference(...)
    }
    
    AbstractFunctionalInterfaceWriter <|.. StaticTypesLambdaWriter
    AbstractFunctionalInterfaceWriter <|.. StaticTypesMethodReferenceExpressionWriter
```

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/AbstractFunctionalInterfaceWriter.java:44-159]()

### Bootstrap Methods for InvokeDynamic

The `AbstractFunctionalInterfaceWriter` provides:

- `createBootstrapMethod()`: creates a handle to the JVM bootstrap method for lambdas, selecting regular or alternate method based on runtime serialization and markers.
- `createBootstrapMethodArguments()`: composes the bootstrap method parameters, including SAM descriptors, method handles for implementation, serialization flags, and optional marker interfaces.

This enables efficient JVM-level lambda construction without Groovy's dynamic dispatch overhead.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/AbstractFunctionalInterfaceWriter.java:50-106]()

### Parameter Type Handling

To ensure type compatibility in functional interface invocations, Groovy handles parameter type conversions:

- Converts between boxed and primitive types based on expected and actual parameter types.
- Uses unwrapping/wrapping utility methods `getUnwrapper()` and `getWrapper()`.
- Adjusts types appropriately for method signature bridging or varargs adaptation.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/AbstractFunctionalInterfaceWriter.java:108-151]()

### Runtime Performance Implications

| Compilation Mode | Implementation           | Performance Characteristics                          |
|------------------|--------------------------|-----------------------------------------------------|
| Dynamic Groovy   | Closure-based            | Uses Groovy Meta-Object Protocol (MOP) with dynamic dispatch overhead |
| Static Groovy    | `invokedynamic`-based    | Direct method handle calls, JVM can inline and optimize     |

Static compilation (`@CompileStatic`) allows Groovy to use JVM's lambda infrastructure directly, making lambdas and method references as performant as Java equivalents.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:189-204](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:126-136]()

---

# Summary Diagram: Natural Language Concepts to Code Entities

```mermaid
flowchart TD
    A["Groovy Closure Syntax"] --> CG[ClosureWriter]
    B["Java Lambda Syntax"] --> LSW[StaticTypesLambdaWriter]
    C["Method Reference Syntax"] --> MRW[StaticTypesMethodReferenceExpressionWriter]
    
    CG --> JVMClosureClass["Generated Class Extending\n`groovy.lang.Closure`"]
    
    LSW --> LambdaClass["Synthetic Lambda Class\nwith doCall method"]
    LSW --> InvokeDynamicInsn["`invokedynamic` Instruction\nfor Functional Interfaces"]
    
    MRW --> MethodRefResolve["Method Resolution\nand Adapter Generation"]
    MRW --> InvokeDynamicInsn
    
    JVMClosureClass -. Runtime .-> GroovyClosureObject["Groovy Closure Instance"]
    LambdaClass -. Runtime .-> JVMLambdaObject["JVM Lambda Instance"]
```

This diagram shows how the natural language syntax constructs of Groovy map to specific classes and bytecode generation strategies in the codebase.

Sources: Entire page citations.

---

# Summary Diagram: Invocation Lifecycle for Lambdas and Method References

```mermaid
sequenceDiagram
    participant SourceCode as Groovy Source Code
    participant Compiler as Groovy Compiler
    participant Bytecode as JVM Bytecode
    participant JVM as JVM Runtime
    
    SourceCode->>Compiler: Parses closure/lambda/method reference AST
    Compiler->>Bytecode: Generates Closure/Lambda class or invokedynamic instruction
    Bytecode->>JVM: Loads classes and invokedynamic bootstrap
    JVM-->>Bytecode: Resolves method handles for lambda/method ref
    JVM->>Runtime: Instantiates closure or lambda instance
    Runtime->>Runtime: Executes closure/lambda/method invoked
```

This sequence diagram reflects the flow from source code to runtime execution through the Groovy compiler, bytecode generation, and JVM runtime resolution.

Sources: [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java](), [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java]()

---

# References

- `ClosureWriter.java` — bytecode generation for closures  [src/main/java/org/codehaus/groovy/classgen/asm/ClosureWriter.java:75-432]()
- `StaticTypesLambdaWriter.java` — static compilation support for lambdas [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesLambdaWriter.java:84-362]()
- `StaticTypesMethodReferenceExpressionWriter.java` — static compilation support for method references [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesMethodReferenceExpressionWriter.java:76-468]()
- `AbstractFunctionalInterfaceWriter.java` — shared infrastructure for lambdas and method references [src/main/java/org/codehaus/groovy/classgen/asm/sc/AbstractFunctionalInterfaceWriter.java:44-159]()
  
---

This page is a leaf node; no child pages exist under this topic.

---

# Page: Records and Sealed Classes

# 4.4 Records and Sealed Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/groovy/groovy/transform/AutoExternalize.groovy](src/main/groovy/groovy/transform/AutoExternalize.groovy)
- [src/main/groovy/groovy/transform/ImmutableProperties.groovy](src/main/groovy/groovy/transform/ImmutableProperties.groovy)
- [src/main/groovy/groovy/transform/RecordType.groovy](src/main/groovy/groovy/transform/RecordType.groovy)
- [src/main/java/groovy/transform/RecordBase.java](src/main/java/groovy/transform/RecordBase.java)
- [src/main/java/groovy/transform/RecordTypeMode.java](src/main/java/groovy/transform/RecordTypeMode.java)
- [src/main/java/groovy/util/FactoryBuilderSupport.java](src/main/java/groovy/util/FactoryBuilderSupport.java)
- [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java](src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java)
- [src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java](src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java)
- [src/main/java/org/codehaus/groovy/classgen/EnumVisitor.java](src/main/java/org/codehaus/groovy/classgen/EnumVisitor.java)
- [src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java](src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/BuilderASTTransformation.java](src/main/java/org/codehaus/groovy/transform/BuilderASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java](src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java](src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java](src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/LazyASTTransformation.java](src/main/java/org/codehaus/groovy/transform/LazyASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/LogASTTransformation.java](src/main/java/org/codehaus/groovy/transform/LogASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java](src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/NamedVariantASTTransformation.java](src/main/java/org/codehaus/groovy/transform/NamedVariantASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/RecordTypeASTTransformation.java](src/main/java/org/codehaus/groovy/transform/RecordTypeASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/SortableASTTransformation.java](src/main/java/org/codehaus/groovy/transform/SortableASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java](src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java](src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java)
- [src/spec/doc/_records.adoc](src/spec/doc/_records.adoc)
- [src/spec/test/RecordSpecificationTest.groovy](src/spec/test/RecordSpecificationTest.groovy)
- [src/test-resources/core/RecordDeclaration_03x.groovy](src/test-resources/core/RecordDeclaration_03x.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/RecordTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/RecordTest.groovy)

</details>



This page details Groovy's support for Java-compatible *records* and *sealed classes*, focusing on the core implementation of the `@RecordType` annotation via `RecordTypeASTTransformation`. It covers how Groovy transforms record declarations, how it extends Java's record semantics with additional features like default values and named arguments, and explains sealed class handling as part of this ecosystem. The page also touches on interoperability with Java records and how Groovy bridges natural language record declarations into rich runtime types.

---

## Introduction

Records and sealed classes are modern Java language features introduced in Java 14+ (records became standard in Java 16). Groovy supports these constructs to maintain compatibility with Java as well as to provide Groovy developers a first-class syntax and utility.

Groovy’s record support centers around the `@RecordType` annotation and its corresponding AST transformation `RecordTypeASTTransformation`. This transformation implements the structural semantics of records: 

- Generating final, immutable properties with component-wise getters,
- Creating canonical constructors,
- Implementing `equals()`, `hashCode()`, and `toString()` according to record semantics,
- Supporting component annotations and generics,
- Allowing default values and named argument construction (extending beyond Java's capabilities),
- Optional features such as `copyWith()` methods for convenient immutable copies,
- Handling sealed class modifiers and permitted subclasses.

Groovy records compile to Java-compatible class files that conform to JVM record requirements, where possible.

---

## Core Classes and Annotations

| Name                         | Type              | Description                                                     |
|------------------------------|-------------------|-----------------------------------------------------------------|
| `RecordTypeASTTransformation`| AST Transformation| Implements transformation logic for classes annotated with `@RecordType`. |
| `@RecordType` (Groovy script) | Annotation       | Marks a class as a record; triggers the corresponding AST transformation.|
| `RecordBase`                  | Base class (Java) | Groovy's abstract base for records, to support record-like behavior on older JVMs or for some added functionality. |
| `RecordComponentNode`         | AST Node          | Represents a component (field) in a record declaration.        |
| `RecordOptions`               | Annotation        | Supports additional record configuration (e.g., enabling `copyWith`). |
| `RecordTypeMode`              | Enumeration       | Mode settings controlling how record components are handled.  |

---

## RecordTypeASTTransformation: Responsibilities and Workflow

`RecordTypeASTTransformation` is the main class implementing the transformation logic for Groovy records. It is annotated with `@GroovyASTTransformation(phase = CompilePhase.SEMANTIC_ANALYSIS)` indicating it operates during semantic analysis.

### Transformation Entry Point

- The transformation is triggered when Groovy compiler encounters `@RecordType`.
- The `visit(ASTNode[], SourceUnit)` method is invoked with the relevant annotation node and the annotated class node.
- It validates the annotated node is a class and not an interface.
- It resolves record components from constructor parameters and class declaration.

### Key Transformation Tasks:

1. **Mark class as final and immutable**: The class is made final to enforce immutability like Java records.

2. **Record Component Management**:
   - Extract record components declared in the class header.
   - Each component results in a **private final** field added to the class.
   - Generate corresponding **component accessor methods** (component getters named by the component).

3. **Constructor Generation**:
   - Generate canonical constructors accepting all components.
   - Support for **default argument values** (Groovy extension beyond Java, e.g., default values for components).
   - Support for named argument style construction (`new Person(name:'foo')`), implemented via integration with Groovy's `@TupleConstructor` or named argument AST fragments.

4. **Equals, HashCode, and ToString**:
   - Auto-generate these methods based on all record components according to Java record semantics.
   - Methods are marked final to conform to record rules.
   - If custom overrides are detected, the generation is skipped.

5. **Serialization Support**:
   - Add a private static serialVersionUID as a field initialized to zero.
   - Support canonicalization of record serialization semantics.

6. **Copy Methods (`copyWith`)**:
   - When enabled with `@RecordOptions(copyWith=true)`, generate a `copyWith(Map)` method allowing easy creation of a new record by overwriting selected fields.
   - This method respects immutability by creating a new record instance.

7. **Generic and Annotations Handling**:
   - Support components with generics including bounded type parameters.
   - Copy annotations from components to respective fields and accessor methods, maintaining metadata.

8. **Sealed Classes Support**:
   - Recognizes and applies sealed class semantics if declared with `sealed` modifiers or relevant annotations.
   - Handles permitted subclasses for sealing via Eclipse OpenJDK or JDK 17+ compatible JVM bytecode semantics.

---

### Transformation Phase and Integration Details

- Runs in the **SEMANTIC_ANALYSIS** phase, after parsing and initial semantic checks.
- Works in concert with other AST transformations like `TupleConstructorASTTransformation` and `ImmutableASTTransformation`.
- Utilizes utility methods from `GeneralUtils` and `ClassNodeUtils` for AST node creation and method injection.
- Uses ASM bytecode-level handling for signatures and annotations as needed.

---

## Groovy Extensions Beyond Java Records

Groovy extends the Java record concept in several ways:

| Feature                        | Java Record Semantics             | Groovy Extension                    |
|-------------------------------|----------------------------------|-----------------------------------|
| Default Values                 | Not supported                    | Supported via constructor default arguments. |
| Named Arguments Construction   | Not supported                    | Supported out-of-the-box through map-style constructor. |
| `copyWith` Method              | No                               | Optional generated for immutable convenience. |
| Component Annotations          | Supported                       | Supports copying of component and type-use annotations precisely (runtime and compile-time). |
| Sealed Classes (combined)      | Supported (Java 17+)             | Supports sealed semantics with permitted subclasses integration. |
| `toList()` and `toMap()`       | No                               | Provided to convert record components into lists/maps, aiding Groovy idioms. |

---

## Data Flow and Key Method Calls in the Transformation

```mermaid
flowchart TD
    A[Source Code with @RecordType] --> B[AST Parsing & Basic Checks]
    B --> C[RecordTypeASTTransformation.visit()]
    C --> D[Resolve Record Components from Class Definition]
    D --> E[Generate private final fields for components]
    E --> F[Generate canonical constructor(s)]
    F --> G[Generate component accessor methods]
    G --> H[Generate equals(), hashCode(), toString() (if not overridden)]
    H --> I[Add serialVersionUID field]
    H --> J[Optionally generate copyWith(Map) method]
    I & J --> K[Integrate with bytecode generation]
    K --> L[Groovy class file generation]
```

**Explanation:**

- The transformation starts by receiving the AST nodes of the annotated class.
- Extracts the record components from the record header.
- Adds immutable private fields matching components.
- Generates constructor(s) including default arguments support.
- Adds read-only accessor methods named as the record components.
- Adds methods `equals()`, `hashCode()`, and `toString()` in line with record contracts.
- Optionally injects a `copyWith` method for copying with modifications.
- Ensures the class has the necessary synthetic `serialVersionUID`.
- The transformed AST proceeds to code generation phases, compiling into JVM bytecode compatible with Java record standards.

Sources: `src/main/java/org/codehaus/groovy/transform/RecordTypeASTTransformation.java:139-29653`()

---

## Class and Interface Relationships Diagram

```mermaid
classDiagram
    class RecordTypeASTTransformation {
        +visit(ASTNode[] nodes, SourceUnit source)
        -generateFields(ClassNode classNode, List<RecordComponentNode> components)
        -generateConstructor(...)
        -generateEqualsHashCodeToString(...)
        -generateCopyWithMethod(...)
    }
    class RecordComponentNode
    class ClassNode
    class AnnotationNode
    class AbstractASTTransformation
    class TupleConstructorASTTransformation
    AbstractASTTransformation <|-- RecordTypeASTTransformation
    AbstractASTTransformation <|-- TupleConstructorASTTransformation
    RecordTypeASTTransformation "1" *-- "*" RecordComponentNode : uses
    RecordTypeASTTransformation ..> ClassNode : manipulates
    RecordTypeASTTransformation ..> AnnotationNode : reads
```

*This diagram shows key relationships: The transformation extends `AbstractASTTransformation`, uses `RecordComponentNode` to represent components, and manipulates `ClassNode` and `AnnotationNode` nodes during transformation.*  
Sources: `src/main/java/org/codehaus/groovy/transform/RecordTypeASTTransformation.java:139-29653`(), `src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java:98-21317`(), `src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java:62-30282`() 

---

## Supported Record Features Illustrated by Tests

Tests in `RecordTest.groovy` demonstrate Groovy record features:

- **Native Java record interoperability:** Groovy tests verify that Java records compiled on JDK16+ integrate seamlessly with Groovy's record model. Component annotations and type annotations are preserved for reflection at runtime.
- **Default argument support and named args:** Records may be constructed using positional or named arguments, while default values are automatically applied to missing fields.
- **`copyWith` method support:** Enables immutability-friendly copying of records with changes.
- **Generics support:** Record components can be generic with bounded type parameters.
- **Component methods:** Optionally, Groovy provides additional component methods.
- **ToList and ToMap:** Convert record components easily to list or map representations compatible with Groovy idioms.

```groovy
record Point(int x, int y, String color) { }

def p = new Point(100, 200, 'green')
def (x, y, c) = p.toList()
assert x == 100
assert y == 200
assert c == 'green'

assert p.toMap() == [x: 100, y: 200, color: 'green']

assert p.size() == 3

assert p[1] == 200

record ColoredPoint(int x, int y = 0, String color = 'white') {}

assert new ColoredPoint(x: 5).toString() == 'ColoredPoint[x=5, y=0, color=white]'
```

This test coverage shows the extended flexibility Groovy offers beyond the bare Java record, including components with annotations and type-use annotations.

Sources: `src/test/groovy/org/codehaus/groovy/classgen/RecordTest.groovy:19-240`()

---

## Sealed Classes in Groovy

While this page is focused on records, sealed class support is closely related and often handled in combination with record declarations for restricting subclassing. Groovy supports the `sealed` modifier and enforces permitted subclass relationships with compiler-level AST checks.

- Sealed classes declare permitted subclasses to restrict inheritance.
- Permitted subclasses can be compiled in the same module or referenced externally.
- The transformation tracks the sealed modifier and generates sealed-compatible class files.
- Supports sealed records as a combined concept.

Sealed class implementation is integrated with Groovy's AST transformation framework but detailed coverage lies beyond the record type transformation, with some support in the `RecordTypeASTTransformation`.

---

## Code Entity Space: Mapping Groovy Features to Codebase Classes

```mermaid
graph TD
    subgraph GroovyRecordFeatures
        IR1["@RecordType annotation"]
        IR2["Record class declaration"]
        IR3["Record component declaration"]
        IR4["Named args and defaults"]
        IR5["copyWith(Map) method"]
    end

    subgraph SourceCodeEntities
        C1["RecordTypeASTTransformation.java"]
        C2["RecordComponentNode (AST)"]
        C3["Generated class methods: toString, equals, hashCode"]
        C4["Generated constructor(s) with defaults"]
        C5["copyWith method generation logic"]
    end

    IR1 --> C1
    IR2 --> C1
    IR3 --> C2
    IR4 --> C4
    IR5 --> C5
    C1 --> C2
    C1 --> C3
    C1 --> C4
    C1 --> C5
```

*This diagram visually links natural Groovy record language features to concrete source code artifacts involved in implementing those features.*  
Sources: `src/main/java/org/codehaus/groovy/transform/RecordTypeASTTransformation.java:139-29653`(), `src/main/java/org/codehaus/groovy/ast/RecordComponentNode.java` (implicit knowledge) 

---

## Summary

Groovy's support for records and sealed classes provides:

- Seamless interoperability with Java records (post-JDK16),
- Expanded Groovy-friendly features like default parameter values and named argument support,
- A robust transformation pipeline hosted in `RecordTypeASTTransformation`,
- Automatically generated immutable fields and record methods,
- Optional utility methods such as `copyWith` for immutable record copying,
- Preservation and propagation of annotations at the record component level,
- Support for sealed classes enabling controlled inheritance.

By performing AST transformations early in the compilation pipeline, Groovy synthesizes record-compatible classes that can be consumed naturally in Groovy or interoperably in Java environments, making modern JVM record and class hierarchy features fully accessible. 

---

## References

- `src/main/java/org/codehaus/groovy/transform/RecordTypeASTTransformation.java:139-29653`  
- `src/test/groovy/org/codehaus/groovy/classgen/RecordTest.groovy:19-240`  
- `src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java:98-21317`  
- `src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java:62-30282`  

---

End of section 4.4.

---

# Page: Async/Await and Concurrency

# Async/Await and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COMPATIBILITY.md](COMPATIBILITY.md)
- [settings.gradle](settings.gradle)
- [src/main/java/groovy/concurrent/Agent.java](src/main/java/groovy/concurrent/Agent.java)
- [src/main/java/groovy/concurrent/AsyncChannel.java](src/main/java/groovy/concurrent/AsyncChannel.java)
- [src/main/java/groovy/concurrent/AsyncScope.java](src/main/java/groovy/concurrent/AsyncScope.java)
- [src/main/java/groovy/concurrent/Awaitable.java](src/main/java/groovy/concurrent/Awaitable.java)
- [src/main/java/groovy/concurrent/AwaitableAdapter.java](src/main/java/groovy/concurrent/AwaitableAdapter.java)
- [src/main/java/groovy/concurrent/AwaitableAdapterRegistry.java](src/main/java/groovy/concurrent/AwaitableAdapterRegistry.java)
- [src/main/java/groovy/concurrent/BroadcastChannel.java](src/main/java/groovy/concurrent/BroadcastChannel.java)
- [src/main/java/groovy/concurrent/DataflowVariable.java](src/main/java/groovy/concurrent/DataflowVariable.java)
- [src/main/java/groovy/concurrent/Pool.java](src/main/java/groovy/concurrent/Pool.java)
- [src/main/java/groovy/transform/ActiveObject.java](src/main/java/groovy/transform/ActiveObject.java)
- [src/main/java/groovy/transform/Monadic.java](src/main/java/groovy/transform/Monadic.java)
- [src/main/java/org/apache/groovy/runtime/Comprehensions.java](src/main/java/org/apache/groovy/runtime/Comprehensions.java)
- [src/main/java/org/apache/groovy/runtime/MonadicCarrierRegistry.java](src/main/java/org/apache/groovy/runtime/MonadicCarrierRegistry.java)
- [src/main/java/org/apache/groovy/runtime/async/AsyncClosureUtils.java](src/main/java/org/apache/groovy/runtime/async/AsyncClosureUtils.java)
- [src/main/java/org/apache/groovy/runtime/async/AsyncSupport.java](src/main/java/org/apache/groovy/runtime/async/AsyncSupport.java)
- [src/main/java/org/apache/groovy/runtime/async/DefaultAsyncScope.java](src/main/java/org/apache/groovy/runtime/async/DefaultAsyncScope.java)
- [src/main/java/org/apache/groovy/runtime/async/DefaultPool.java](src/main/java/org/apache/groovy/runtime/async/DefaultPool.java)
- [src/main/java/org/apache/groovy/runtime/async/FlowPublisherAdapter.java](src/main/java/org/apache/groovy/runtime/async/FlowPublisherAdapter.java)
- [src/main/java/org/apache/groovy/runtime/async/ScopedLocal.java](src/main/java/org/apache/groovy/runtime/async/ScopedLocal.java)
- [src/main/java/org/codehaus/groovy/transform/ActiveObjectASTTransformation.java](src/main/java/org/codehaus/groovy/transform/ActiveObjectASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/AsyncTransformHelper.java](src/main/java/org/codehaus/groovy/transform/AsyncTransformHelper.java)
- [src/spec/doc/_core-async-channels.adoc](src/spec/doc/_core-async-channels.adoc)
- [src/spec/doc/core-async-await.adoc](src/spec/doc/core-async-await.adoc)
- [src/spec/doc/core-concurrent-dataflow.adoc](src/spec/doc/core-concurrent-dataflow.adoc)
- [src/spec/doc/core-parallel-collections.adoc](src/spec/doc/core-parallel-collections.adoc)
- [src/test/groovy/groovy/AsyncAwaitTest.groovy](src/test/groovy/groovy/AsyncAwaitTest.groovy)
- [src/test/groovy/groovy/concurrent/BroadcastChannelAsPublisherTest.groovy](src/test/groovy/groovy/concurrent/BroadcastChannelAsPublisherTest.groovy)
- [src/test/groovy/groovy/concurrent/FlowPublisherAdapterTest.groovy](src/test/groovy/groovy/concurrent/FlowPublisherAdapterTest.groovy)
- [src/test/groovy/groovy/concurrent/PoolTest.groovy](src/test/groovy/groovy/concurrent/PoolTest.groovy)
- [src/test/groovy/org/apache/groovy/runtime/async/ScopedLocalTest.groovy](src/test/groovy/org/apache/groovy/runtime/async/ScopedLocalTest.groovy)
- [subprojects/groovy-binary/src/spec/doc/index.adoc](subprojects/groovy-binary/src/spec/doc/index.adoc)
- [subprojects/groovy-datetime/build.gradle](subprojects/groovy-datetime/build.gradle)
- [subprojects/groovy-dateutil/build.gradle](subprojects/groovy-dateutil/build.gradle)
- [subprojects/groovy-http-builder/src/test/groovy/groovy/http/MultiExchangeTickerEndToEndTest.groovy](subprojects/groovy-http-builder/src/test/groovy/groovy/http/MultiExchangeTickerEndToEndTest.groovy)
- [subprojects/groovy-macro-library/build.gradle](subprojects/groovy-macro-library/build.gradle)
- [subprojects/groovy-macro-library/src/spec/test/MonadicComprehensionsSpecTest.groovy](subprojects/groovy-macro-library/src/spec/test/MonadicComprehensionsSpecTest.groovy)
- [subprojects/groovy-macro-library/src/test/groovy/fj/F.groovy](subprojects/groovy-macro-library/src/test/groovy/fj/F.groovy)
- [subprojects/groovy-macro-library/src/test/groovy/fj/data/Option.groovy](subprojects/groovy-macro-library/src/test/groovy/fj/data/Option.groovy)
- [subprojects/groovy-macro/build.gradle](subprojects/groovy-macro/build.gradle)
- [subprojects/groovy-reactor/src/main/java/org/apache/groovy/reactor/ReactorAwaitableAdapter.java](subprojects/groovy-reactor/src/main/java/org/apache/groovy/reactor/ReactorAwaitableAdapter.java)
- [subprojects/groovy-reactor/src/test/groovy/org/apache/groovy/reactor/ReactorAwaitableAdapterTest.groovy](subprojects/groovy-reactor/src/test/groovy/org/apache/groovy/reactor/ReactorAwaitableAdapterTest.groovy)
- [subprojects/groovy-rxjava/src/main/java/org/apache/groovy/rxjava/RxJavaAwaitableAdapter.java](subprojects/groovy-rxjava/src/main/java/org/apache/groovy/rxjava/RxJavaAwaitableAdapter.java)
- [subprojects/groovy-rxjava/src/test/groovy/org/apache/groovy/rxjava/RxJavaAwaitableAdapterTest.groovy](subprojects/groovy-rxjava/src/test/groovy/org/apache/groovy/rxjava/RxJavaAwaitableAdapterTest.groovy)

</details>



This section details Apache Groovy's asynchronous programming and concurrency utilities, focusing on its native `async`/`await` syntax support, concurrent data structures, integration with JDK 21+ virtual threads, and abstractions such as `Agent` and `Pool`. The concurrency model provides composable, structured, and scalable approaches to asynchronous code, enabling developers to write readable concurrent logic without manual thread or callback management.

---

## 1. Introduction to Async/Await in Groovy

Groovy introduces first-class asynchronous programming via the `async` and `await` constructs, which dramatically simplify concurrency. Instead of managing threads or callback chains manually, developers encapsulate asynchronous work in `async` blocks and retrieve results using `await`.

- `async { ... }` initiates a concurrent task executing on a background thread (or virtual thread on JDK 21+).
- `await expr` suspends the current execution until the asynchronous result of `expr` is available.

This design allows sequential-style code to express asynchronous logic safely and intuitively.

### Virtual Thread Integration on JDK 21+

Groovy automatically detects availability of JDK 21's virtual threads and uses them as the underlying executor for async tasks. Virtual threads enable blocking operations (like `await`) to be scheduled extremely efficiently without consuming OS threads, improving scalability of asynchronous workloads.

When virtual threads are not available (JDK 17–20), Groovy falls back to a custom cached thread pool with a configurable maximum parallelism (default 256 threads)[src/main/java/org/apache/groovy/runtime/async/AsyncSupport.java:83-123]().

### Supported Awaitable Types and Interop

Groovy's `await` supports a broad range of asynchronous types by converting them to its internal abstraction `Awaitable`. Adaptation mechanisms exist for:

- native `Awaitable` instances
- Java `CompletableFuture` and `CompletionStage`
- legacy `Future`
- Reactive Streams `Flow.Publisher` (single and multi-item consumption)
  
The adapter system is extensible via `AwaitableAdapterRegistry` for custom async types[src/main/java/groovy/concurrent/AwaitableAdapterRegistry.java:50-157]().

---

## 2. Core Classes and Interfaces

### 2.1 Awaitable

`groovy.concurrent.Awaitable<T>` represents an asynchronous computation result. It exposes combinators like `all()`, `any()`, `first()`, and `allSettled()` for coordinating multiple concurrent tasks.

- Returned by `async { ... }` to represent the running asynchronous task.
- Supports `await awaitable` to block until completion.

### 2.2 AsyncSupport

The internal runtime (`org.apache.groovy.runtime.async.AsyncSupport`) implements the core mechanisms behind `async` and `await`.

- Maintains the default executor, using virtual threads if available.
- Provides `await()` static methods to synchronously wait on various async constructs, unwrapping exceptions transparently.
- Offers a shared scheduled executor service (`getScheduler()`) for delays, timeouts, and task deadlines.
- Configurable via properties such as `groovy.async.parallelism` to limit thread pool size on fallback executors.

This class underpins the language-level async features by providing low-level support[see src/main/java/org/apache/groovy/runtime/async/AsyncSupport.java:83-23138]().

### 2.3 AsyncScope and DefaultAsyncScope

`AsyncScope` defines a scope that manages lifetimes of asynchronous child tasks, ensuring structured concurrency with bounded lifetimes and failure handling.

`DefaultAsyncScope` is the primary implementation:

- Tracks and manages spawned child tasks (`CompletableFuture`s).
- Supports "fail-fast" behavior to cancel remaining children on the first failure.
- Ensures proper joining of all child tasks on `close()`.
- Supports nested scopes with parent-child relationships.
- Utilizes a lock to avoid concurrency races when launching or closing tasks.
- Provides `async(Supplier)` for launching new scoped async tasks.

This allows grouping async tasks with clear ownership, preventing dangling background work[see src/main/java/org/apache/groovy/runtime/async/DefaultAsyncScope.java:52-244]().

---

## 3. Concurrent Data Structures: Agent and Pool

Groovy supplies concurrency primitives to simplify safe, asynchronous state mutation.

### 3.1 Agent

An `Agent<T>` represents a thread-safe encapsulated mutable value that is updateable only through serialized state transformations.

- Inspired by Clojure's Agents and GPars' abstractions.
- Internally uses a single-threaded executor or a configurable `Pool` for sequential updates.
- Read access via `get()` returns a non-blocking snapshot.
- Updates are applied asynchronously and serialized via `send(Function<T,T>)`.
- Supports `sendAndGet(Function<T,T>)` returning an `Awaitable` completed upon update application.
- Notifies subscribers of changes via a `SubmissionPublisher<T>` supporting reactive streams.
- Guarantees no concurrent modifications corrupt the value.
- Example usage:
  ```groovy
  def counter = Agent.create(0)
  counter.send { it + 1 }
  def result = await counter.sendAndGet { n -> n * 2 }
  ```
The `Agent` ensures consistency and asynchronous update coordination[see src/main/java/groovy/concurrent/Agent.java:19-1303]().

### 3.2 Pool

`Pool` is an executor abstraction that generalizes thread pools or virtual thread dispatchers.

- Provides `submit(Callable)` or `submit(Runnable)` methods.
- Can back an Agent or other concurrency utilities.
- Groovy ships with `DefaultPool` as a default pool implementation.
- Supports integration with Project Loom virtual thread executors on compatible JDKs.

Together, `Agent` and `Pool` form building blocks for asynchronous state management and task dispatching.

---

## 4. Dataflow Variables and Channels

Groovy supports powerful concurrency abstractions inspired by dataflow and actors:

### 4.1 DataflowVariable

- Variables that are write-once and block readers until bound.
- Used to synchronize threads without explicit locks.
- Support composing asynchronous workflows naturally.

### 4.2 Channels and BroadcastChannels

- Asynchronous communication queues for passing values between tasks.
- Support backpressure and streaming concurrency models (`for await` iteration).
- BroadcastChannel allows multicasting updates to many subscribers.

These primitives enable building complex asynchronous pipelines and actor-like concurrency patterns in Groovy.

---

## 5. Programming Model: Combining Async/Await with Structured Concurrency

Using `AsyncScope` and `Awaitable` combinators, Groovy enables:

- Launching multiple concurrent jobs within a scope.
- Waiting for all (`Awaitable.all()`), any (`Awaitable.any()`), or first success (`Awaitable.first()`) results.
- Inspecting all outcomes without failing (`Awaitable.allSettled()`).
- Defining generators with `yield return` inside async blocks for asynchronous streams.
- Using `defer` blocks for deferred (finally-like) execution to clean up async resources.

This structured concurrency approach guarantees no orphaned async tasks leak outside their defined scope, making error handling clearer and resource management simpler.

---

## 6. Control Flow Visualizations

### 6.1 Natural Language to Core Async API Entities

```mermaid
flowchart TD
    NLAsync["`async { ... }` (Natural Language)"] -->|starts| Awaitable["`Awaitable<T>`"]
    NLAwait["`await expr` (Natural Language)"] -->|blocks on| Awaitable
    Awaitable -->|created by| AsyncSupport["`AsyncSupport` Runtime"]
    AsyncSupport -->|runs on| Executor["`Executor` Service (Virtual Thread / ThreadPool)"]
    Awaitable -->|combined by| AwaitableUtils["`Awaitable.all()`, `any()`, `first()`, `allSettled()`"]
```

This diagram clarifies how natural language async constructs map to code entities forming the Groovy async runtime.

### 6.2 Key Concurrency Abstractions to Classes/Interfaces

```mermaid
flowchart TD
    Agent["`Agent<T>` (mutable state container)"] -->|backs on| Pool["`Pool` Interface"]
    Agent -- updates serialized on --> ExecutorService["ExecutorService"]
    Pool --> DefaultPool["`DefaultPool` (default executor)"]
    AsyncScope["`AsyncScope`/`DefaultAsyncScope` (structured concurrency)"] -->|manages| AwaitableChildTasks["`CompletableFuture` children"]
    AsyncScope -->|spawns| AsyncTasks["`async(Supplier<T>)`"]
```

This diagram connects Groovy concurrency primitives and their runtime implementations.

---

## 7. Summary Table of Common Awaitable Combinators

| Combinator           | Completes When         | Failure Handling                         | Use Case                            |
|---------------------|-----------------------|---------------------------------------|-----------------------------------|
| `Awaitable.all`     | All succeed           | Fail fast on first failure             | Gather results from parallel tasks|
| `Awaitable.allSettled` | All complete            | Never throws; captures failures        | Inspect every task outcome         |
| `Awaitable.any`     | First completes       | Propagates first completion's result   | Fastest response wins              |
| `Awaitable.first`   | First successful      | Errors ignored unless all fail          | Hedged requests, fallback          |

---

## 8. Code Examples (from tests)

Basic async and await usage:

```groovy
def task = async { 21 * 2 }
def result = await task
assert result == 42
```

Parallel execution:

```groovy
def a = async { 1 }
def b = async { 2 }
def results = await(a, b)
assert results == [1, 2]
```

Using an Agent:

```groovy
def counter = Agent.create(0)
counter.send { it + 1 }
def value = await counter.getAsync()
assert value == 1
```

---

## 9. File Citations

- Async/await core implementation and structured concurrency scope:  
  `src/main/java/org/apache/groovy/runtime/async/DefaultAsyncScope.java:52-244`,  
  `src/main/java/org/apache/groovy/runtime/async/AsyncSupport.java:83-23138`,  
  `src/spec/doc/core-async-await.adoc:22-215`  
- Concurrent primitives `Agent` and `Pool`:  
  `src/main/java/groovy/concurrent/Agent.java:19-1303`,  
  `src/main/java/groovy/concurrent/Pool.java` (not fully shown)  
- Awaitable adaptor service and interoperability:  
  `src/main/java/groovy/concurrent/AwaitableAdapterRegistry.java:50-157`  
- Tests illustrating async/await usage, including combinators and exception handling:  
  `src/test/groovy/groovy/AsyncAwaitTest.groovy:26-244`  
- Flow API integration and reactive streams support:  
  `src/test/groovy/groovy/concurrent/FlowPublisherAdapterTest.groovy:34-190`  

---

# Summary

Groovy's async/await and concurrency libraries comprehensively cover modern asynchronous programming needs by providing native language support, seamless JDK integration (including virtual threads on recent JDKs), and advanced concurrency utilities such as Agents and structured scopes. This approach simplifies writing concurrent, reactive, and stateful programs with well-defined lifecycles and backpressure-aware streaming capabilities.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build-logic/build.gradle](build-logic/build.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-asciidoctor.gradle](build-logic/src/main/groovy/org.apache.groovy-asciidoctor.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-bad-practices-detection.gradle](build-logic/src/main/groovy/org.apache.groovy-bad-practices-detection.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-base.gradle](build-logic/src/main/groovy/org.apache.groovy-base.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-core.gradle](build-logic/src/main/groovy/org.apache.groovy-core.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-dep-updates.gradle](build-logic/src/main/groovy/org.apache.groovy-dep-updates.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-distribution.gradle](build-logic/src/main/groovy/org.apache.groovy-distribution.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-library.gradle](build-logic/src/main/groovy/org.apache.groovy-library.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-published-library.gradle](build-logic/src/main/groovy/org.apache.groovy-published-library.gradle)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/GroovyLibraryExtension.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/GroovyLibraryExtension.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/JarJarTask.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/JarJarTask.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/PerformanceTestsExtension.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/PerformanceTestsExtension.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/ReleaseInfoGenerator.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/ReleaseInfoGenerator.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/SharedConfiguration.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/SharedConfiguration.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/SwingBuilderWidgetDocTask.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/SwingBuilderWidgetDocTask.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/Versions.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/Versions.groovy)
- [build-logic/src/main/resources/org/apache/groovy/gradle/GenerateSwingBuilderWidgetDocs.groovy](build-logic/src/main/resources/org/apache/groovy/gradle/GenerateSwingBuilderWidgetDocs.groovy)
- [build.gradle](build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/eclipse.gradle](gradle/eclipse.gradle)
- [gradle/verification-keyring.keys](gradle/verification-keyring.keys)
- [gradle/verification-metadata.xml](gradle/verification-metadata.xml)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [src/spec/doc/assets/css/theme.css](src/spec/doc/assets/css/theme.css)
- [src/spec/doc/assets/js/theme-switcher.js](src/spec/doc/assets/js/theme-switcher.js)
- [src/test/groovy/bugs/Groovy10461.groovy](src/test/groovy/bugs/Groovy10461.groovy)
- [subprojects/binary-compatibility/build.gradle](subprojects/binary-compatibility/build.gradle)
- [subprojects/groovy-all/build.gradle](subprojects/groovy-all/build.gradle)
- [subprojects/groovy-binary/build.gradle](subprojects/groovy-binary/build.gradle)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/c/DescendantF.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/c/DescendantF.groovy)
- [subprojects/groovy-jsr223/src/spec/doc/_integrating-jsr223.adoc](subprojects/groovy-jsr223/src/spec/doc/_integrating-jsr223.adoc)
- [subprojects/groovy-servlet/src/spec/doc/servlet-userguide.adoc](subprojects/groovy-servlet/src/spec/doc/servlet-userguide.adoc)
- [subprojects/groovy-servlet/src/spec/test/servlet/GroovyServletTest.groovy](subprojects/groovy-servlet/src/spec/test/servlet/GroovyServletTest.groovy)
- [subprojects/groovy-swing/src/spec/doc/_swing-builder-widgets.adoc](subprojects/groovy-swing/src/spec/doc/_swing-builder-widgets.adoc)
- [subprojects/groovy-swing/src/spec/doc/_swing-builder.adoc](subprojects/groovy-swing/src/spec/doc/_swing-builder.adoc)
- [subprojects/groovy-test-junit5/src/test/groovy/JQwikTest.groovy](subprojects/groovy-test-junit5/src/test/groovy/JQwikTest.groovy)
- [subprojects/performance/build.gradle](subprojects/performance/build.gradle)
- [subprojects/tests-preview/build.gradle](subprojects/tests-preview/build.gradle)
- [subprojects/tests-preview/src/test/groovy/groovy/bugs/vm14/Groovy9505.groovy](subprojects/tests-preview/src/test/groovy/groovy/bugs/vm14/Groovy9505.groovy)
- [versions.properties](versions.properties)

</details>



The Apache Groovy build system is based on Gradle and provides the foundation for building, testing, and distributing the Groovy language and its modules. This page describes the structure and key components of the build system, how dependencies are managed, and the main build workflows.

## Overview

Apache Groovy uses a Gradle-based build system with a multi-project structure. The build system manages a complex set of interdependent modules, handles dependency management, and provides various tasks for building, testing, and releasing the Groovy language.

```mermaid
flowchart TB
    subgraph "Main Build Configuration"
        direction LR
        BuildGradle["build.gradle"]
        SettingsGradle["settings.gradle"]
        GradleProperties["gradle.properties"]
        Versions["versions.properties"]
    end

    subgraph "Build Logic (Code Entity Space)"
        direction LR
        BuildLogic["build-logic/"]
        CustomPlugins["org.apache.groovy-core\norg.apache.groovy-library\norg.apache.groovy-base"]
    end

    subgraph "Project Structure"
        direction LR
        RootProject["Root Project (groovy-core)"]
        Subprojects["Subprojects (groovy-json, groovy-xml, etc.)"]
    end

    subgraph "Gradle Wrapper"
        direction LR
        GradleW["gradlew/gradlew.bat"]
        WrapperJar["gradle-wrapper.jar"]
        WrapperProps["gradle-wrapper.properties"]
    end

    BuildGradle --> RootProject
    SettingsGradle --> Subprojects
    Versions --> BuildGradle
    GradleProperties --> BuildGradle
    BuildLogic --> CustomPlugins
    CustomPlugins --> BuildGradle
    GradleW --> WrapperJar
    WrapperJar --> WrapperProps
```

Sources: [build.gradle:1-28](), [gradle.properties:1-55](), [versions.properties:1-73](), [gradle/wrapper/gradle-wrapper.properties:1-8]()

For deep technical details on the Gradle setup, see [Gradle Configuration](#5.1).

## Project Structure

Apache Groovy is organized as a multi-project Gradle build. The root project represents the core Groovy language (`groovy-core`), while specialized features are moved into subprojects.

```mermaid
flowchart TB
    Root["Root Project (groovy)"] --> Core["Core (groovy-core)"]
    Root --> Modules["Submodules (subprojects/)"]
    
    Modules --> JSON["groovy-json"]
    Modules --> XML["groovy-xml"]
    Modules --> SQL["groovy-sql"]
    Modules --> Test["groovy-test"]
    Modules --> GINQ["groovy-ginq"]
    Modules --> Macro["groovy-macro"]
    Modules --> Others["..."]
    
    Root -.-> BuildLogic["build-logic/ (Convention Plugins)"]
```

Sources: [build.gradle:154-161](), [build-logic/build.gradle:1-22](), [subprojects/performance/build.gradle:19-21]()

The build logic is encapsulated in the `build-logic` subproject, which defines custom convention plugins like `org.apache.groovy-core` and `org.apache.groovy-library` [build-logic/build.gradle:20-22]().

## Gradle Configuration

The project uses the Gradle Wrapper to ensure build reproducibility [gradle/wrapper/gradle-wrapper.properties:3-3](). Key build parameters are tuned in `gradle.properties`, including:
* **Target Bytecode**: Set to JDK 17 [gradle.properties:20-21]().
* **Memory Settings**: Specific allocations for `groovyc` and `javac` [gradle.properties:31-33]().
* **Performance**: Parallel execution and build caching are enabled by default [gradle.properties:41-45]().

For details on convention plugins and specific build tasks, see [Gradle Configuration](#5.1).

## Dependency Management

Groovy centralizes its third-party library versions in `versions.properties` [versions.properties:1-73]().

### Repackaging (JarJar)
To prevent classpath conflicts (shadowing), Groovy repackages several critical dependencies using `JarJarTask`. This includes `asm`, `antlr4`, and `picocli` [build.gradle:39-42](). These are relocated to the `groovyjarjar` namespace.

### Verification
The build enforces dependency integrity via `verification-metadata.xml`, which stores PGP keys and checksums for all external artifacts [gradle/verification-metadata.xml:45-101]().

For details on versioning and the jarjar process, see [Dependency Management](#5.2).

## CI/CD and Quality Workflows

The project utilizes GitHub Actions for its continuous integration pipeline. This includes:
* **Multi-JDK Testing**: Validation across different Java versions.
* **Binary Compatibility**: Using `japicmp` to ensure the current build doesn't break APIs relative to a baseline version (e.g., `latest5`) [subprojects/binary-compatibility/build.gradle:40-45]().
* **Performance Benchmarking**: JMH-based tests for core language features [subprojects/performance/build.gradle:23-30]().
* **Code Quality**: Integration with SonarQube and SpotBugs [build.gradle:23-28]().

For details on CI/CD pipelines and quality checks, see [CI/CD and Quality Workflows](#5.3).

## Distribution and Documentation

The `groovy-binary` subproject aggregates all modules into a cohesive distribution [subprojects/groovy-binary/build.gradle:21-25]().

| Output Type | Source Task/Entity | Description |
| :--- | :--- | :--- |
| **Binary ZIP** | `distSpec` | Includes `lib/`, `bin/`, and `conf/` [subprojects/groovy-binary/build.gradle:80-118]() |
| **Javadoc** | `javadocAll` | Aggregated Java API docs [subprojects/groovy-binary/build.gradle:135-136]() |
| **Groovydoc** | `groovydocAll` | Aggregated Groovy API docs [subprojects/groovy-binary/build.gradle:137-139]() |
| **User Guide** | `asciidoctor` | Documentation generated from Asciidoc [subprojects/groovy-binary/build.gradle:42-48]() |

```mermaid
flowchart LR
    subgraph "Aggregation (Code Entity Space)"
        DocAgg["docAggregation"]
        Dist["distribution"]
    end

    Core["Core JAR"] --> Dist
    Submodules["Submodule JARs"] --> Dist
    GDK["DefaultGroovyMethods"] --> DocAgg
    
    Dist --> Zip["groovy-bin.zip"]
    DocAgg --> Site["Documentation Site"]
```

Sources: [subprojects/groovy-binary/build.gradle:33-40](), [subprojects/groovy-binary/build.gradle:50-73]()

For information on the documentation generation tools, see [Developer Tools](#8).

---

# Page: Gradle Configuration

# Gradle Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build-logic/src/main/groovy/org.apache.groovy-bad-practices-detection.gradle](build-logic/src/main/groovy/org.apache.groovy-bad-practices-detection.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-base.gradle](build-logic/src/main/groovy/org.apache.groovy-base.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-core.gradle](build-logic/src/main/groovy/org.apache.groovy-core.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-dep-updates.gradle](build-logic/src/main/groovy/org.apache.groovy-dep-updates.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-library.gradle](build-logic/src/main/groovy/org.apache.groovy-library.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-published-library.gradle](build-logic/src/main/groovy/org.apache.groovy-published-library.gradle)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/GroovyLibraryExtension.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/GroovyLibraryExtension.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/JarJarTask.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/JarJarTask.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/PerformanceTestsExtension.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/PerformanceTestsExtension.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/ReleaseInfoGenerator.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/ReleaseInfoGenerator.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/SharedConfiguration.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/SharedConfiguration.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/Versions.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/Versions.groovy)
- [build.gradle](build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/eclipse.gradle](gradle/eclipse.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [settings.gradle](settings.gradle)
- [src/main/java/groovy/transform/Monadic.java](src/main/java/groovy/transform/Monadic.java)
- [src/main/java/org/apache/groovy/runtime/Comprehensions.java](src/main/java/org/apache/groovy/runtime/Comprehensions.java)
- [src/main/java/org/apache/groovy/runtime/MonadicCarrierRegistry.java](src/main/java/org/apache/groovy/runtime/MonadicCarrierRegistry.java)
- [src/spec/doc/core-async-await.adoc](src/spec/doc/core-async-await.adoc)
- [src/spec/doc/core-parallel-collections.adoc](src/spec/doc/core-parallel-collections.adoc)
- [subprojects/binary-compatibility/build.gradle](subprojects/binary-compatibility/build.gradle)
- [subprojects/groovy-all/build.gradle](subprojects/groovy-all/build.gradle)
- [subprojects/groovy-ant/build.gradle](subprojects/groovy-ant/build.gradle)
- [subprojects/groovy-astbuilder/build.gradle](subprojects/groovy-astbuilder/build.gradle)
- [subprojects/groovy-binary/build.gradle](subprojects/groovy-binary/build.gradle)
- [subprojects/groovy-binary/src/spec/doc/index.adoc](subprojects/groovy-binary/src/spec/doc/index.adoc)
- [subprojects/groovy-cli-commons/build.gradle](subprojects/groovy-cli-commons/build.gradle)
- [subprojects/groovy-cli-picocli/build.gradle](subprojects/groovy-cli-picocli/build.gradle)
- [subprojects/groovy-console/build.gradle](subprojects/groovy-console/build.gradle)
- [subprojects/groovy-contracts/build.gradle](subprojects/groovy-contracts/build.gradle)
- [subprojects/groovy-datetime/build.gradle](subprojects/groovy-datetime/build.gradle)
- [subprojects/groovy-dateutil/build.gradle](subprojects/groovy-dateutil/build.gradle)
- [subprojects/groovy-docgenerator/build.gradle](subprojects/groovy-docgenerator/build.gradle)
- [subprojects/groovy-groovydoc/build.gradle](subprojects/groovy-groovydoc/build.gradle)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/c/DescendantF.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/c/DescendantF.groovy)
- [subprojects/groovy-groovysh/build.gradle](subprojects/groovy-groovysh/build.gradle)
- [subprojects/groovy-jmx/build.gradle](subprojects/groovy-jmx/build.gradle)
- [subprojects/groovy-json/build.gradle](subprojects/groovy-json/build.gradle)
- [subprojects/groovy-jsr223/build.gradle](subprojects/groovy-jsr223/build.gradle)
- [subprojects/groovy-macro-library/build.gradle](subprojects/groovy-macro-library/build.gradle)
- [subprojects/groovy-macro-library/src/spec/test/MonadicComprehensionsSpecTest.groovy](subprojects/groovy-macro-library/src/spec/test/MonadicComprehensionsSpecTest.groovy)
- [subprojects/groovy-macro-library/src/test/groovy/fj/F.groovy](subprojects/groovy-macro-library/src/test/groovy/fj/F.groovy)
- [subprojects/groovy-macro-library/src/test/groovy/fj/data/Option.groovy](subprojects/groovy-macro-library/src/test/groovy/fj/data/Option.groovy)
- [subprojects/groovy-macro/build.gradle](subprojects/groovy-macro/build.gradle)
- [subprojects/groovy-nio/build.gradle](subprojects/groovy-nio/build.gradle)
- [subprojects/groovy-servlet/build.gradle](subprojects/groovy-servlet/build.gradle)
- [subprojects/groovy-sql/build.gradle](subprojects/groovy-sql/build.gradle)
- [subprojects/groovy-swing/build.gradle](subprojects/groovy-swing/build.gradle)
- [subprojects/groovy-templates/build.gradle](subprojects/groovy-templates/build.gradle)
- [subprojects/groovy-test-junit5/src/test/groovy/JQwikTest.groovy](subprojects/groovy-test-junit5/src/test/groovy/JQwikTest.groovy)
- [subprojects/groovy-test/build.gradle](subprojects/groovy-test/build.gradle)
- [subprojects/groovy-testng/build.gradle](subprojects/groovy-testng/build.gradle)
- [subprojects/groovy-typecheckers/build.gradle](subprojects/groovy-typecheckers/build.gradle)
- [subprojects/groovy-xml/build.gradle](subprojects/groovy-xml/build.gradle)
- [subprojects/performance/build.gradle](subprojects/performance/build.gradle)
- [subprojects/tests-preview/build.gradle](subprojects/tests-preview/build.gradle)
- [subprojects/tests-preview/src/test/groovy/groovy/bugs/vm14/Groovy9505.groovy](subprojects/tests-preview/src/test/groovy/groovy/bugs/vm14/Groovy9505.groovy)

</details>



This document describes the Gradle build system configuration used to build, test, and distribute Apache Groovy. It covers the core build files, project structure, and key build configurations that enable Groovy's modular architecture. For information about dependency management specifically, see [Dependency Management](5.2).

## Build Configuration Files

The Groovy project's Gradle configuration is distributed across several key files, utilizing the `build-logic` subproject to encapsulate build conventions.

```mermaid
graph TD
    subgraph "Root Configuration"
        buildGradle["build.gradle<br>Main build script"]
        gradleProps["gradle.properties<br>Build properties"]
        settingsGradle["settings.gradle<br>Project structure"]
    end
    
    subgraph "Build Logic (Convention Plugins)"
        includeBuild["settings.gradle: includeBuild('build-logic')"]
        basePlugin["org.apache.groovy-base.gradle"]
        corePlugin["org.apache.groovy-core.gradle"]
        libPlugin["org.apache.groovy-library.gradle"]
    end
    
    subgraph "Wrapper"
        wrapperProps["gradle-wrapper.properties<br>Wrapper version config"]
        wrapperJar["gradle-wrapper.jar<br>Wrapper implementation"]
        gradlew["gradlew/gradlew.bat<br>Launcher scripts"]
    end
    
    settingsGradle -->|"includes"| includeBuild
    buildGradle -->|"applies"| corePlugin
    wrapperProps -->|"configures"| wrapperJar
    wrapperJar -->|"used by"| gradlew
```

Sources: [settings.gradle:26-26](), [build.gradle:24-24](), [gradle/wrapper/gradle-wrapper.properties:1-7]()

## Project Structure

Apache Groovy is organized as a multi-module project with a root project named `groovy` and multiple subprojects for different features. The module organization is defined in `settings.gradle`, which explicitly maps subproject names to their physical locations in the `subprojects/` directory.

```mermaid
graph TB
    root["rootProject (groovy)"]
    
    subgraph "Core & Aggregates"
        core["groovy (core language)"]
        all["groovy-all (aggregate)"]
        binary["groovy-binary (distribution)"]
        bom["groovy-bom (bill of materials)"]
    end
    
    subgraph "Feature Modules"
        json["groovy-json"]
        xml["groovy-xml"]
        sql["groovy-sql"]
        ginq["groovy-ginq"]
        macro["groovy-macro"]
        templates["groovy-templates"]
        csv["groovy-csv"]
        yaml["groovy-yaml"]
    end
    
    subgraph "Tooling & Tests"
        console["groovy-console"]
        groovysh["groovy-groovysh"]
        groovydoc["groovy-groovydoc"]
        perf["performance"]
        bincompat["binary-compatibility"]
    end
    
    root --> core
    root --> all
    root --> binary
    root --> bom
    root --> json
    root --> xml
    root --> sql
    root --> ginq
    root --> macro
    root --> templates
    root --> console
    root --> groovysh
    root --> groovydoc
    root --> perf
    root --> bincompat
```

Sources: [settings.gradle:45-95](), [settings.gradle:99-101]()

## Gradle Wrapper

Groovy uses the Gradle wrapper to ensure consistent builds. The current configuration uses Gradle 9.5.1.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GradleW as "gradlew"
    participant WrapperJar as "gradle-wrapper.jar"
    participant Cache as "~/.gradle/wrapper/dists"
    participant Gradle as "services.gradle.org"
    
    Dev->>GradleW: Execute "./gradlew build"
    GradleW->>WrapperJar: Run main class
    WrapperJar->>Cache: Check for Gradle 9.5.1
    
    alt Not in cache
        WrapperJar->>Gradle: Download gradle-9.5.1-bin.zip
        Gradle-->>WrapperJar: Distribution
        WrapperJar->>Cache: Unpack
    end
    
    WrapperJar->>WrapperJar: Launch Gradle Daemon
    WrapperJar-->>Dev: Build Results
```

Sources: [gradle/wrapper/gradle-wrapper.properties:3-3](), [gradle.properties:24-24]()

## Convention Plugins and Build Logic

The project uses an included build `build-logic` to define custom plugins that standardize configurations across subprojects.

### Groovy Library Extension
The `groovyLibrary` extension (defined in `GroovyLibraryExtension.groovy`) allows subprojects to register features and configure repackaging.

```mermaid
classDiagram
    class GroovyLibraryExtension {
        +Property~Boolean~ checkBinaryCompatibility
        +ListProperty~String~ repackagedDependencies
        +registerOptionalFeature(String name)
        +withGrooid(String coords, Set excludes, Map relocations, ...)
    }
    note for GroovyLibraryExtension "Defined in build-logic"
```

Sources: [build-logic/src/main/groovy/org/apache/groovy/gradle/GroovyLibraryExtension.groovy:1-1](), [build.gradle:34-60]()

### Core Language Configuration
The `groovyCore` block in the root `build.gradle` defines classes that require special bridging or exclusion from Javadoc, specifically targeting the core compiler and runtime support classes.

Sources: [build.gradle:62-77]()

## Dependencies and Shading

Groovy manages internal dependencies by "shading" or repackaging them using the `JarJarTask` to avoid classpath conflicts for users.

| Configuration | Dependency | Purpose | Repackaging |
| :--- | :--- | :--- | :--- |
| `api` | `picocli` | CLI parsing | Repackaged via `jarjar` |
| `api` | `asm` | Bytecode generation | Repackaged via `jarjar` |
| `implementation` | `antlr4-runtime` | Parser runtime | Repackaged via `jarjar` |
| `grapesImplementation` | `ivy` | Runtime dependency resolution | Optional feature |

Sources: [build.gradle:39-42](), [build.gradle:94-103](), [build.gradle:107-109]()

## Build Properties and Optimization

Build behavior is tuned in `gradle.properties` for performance and compatibility.

| Property | Value | Purpose |
| :--- | :--- | :--- |
| `groovyTargetBytecodeVersion` | 17 | Minimum JVM version for generated bytecode |
| `targetJavaVersion` | 17 | Minimum JVM version for building Groovy |
| `org.gradle.parallel` | true | Parallelize task execution across modules |
| `org.gradle.caching` | true | Enable the Gradle Build Cache |
| `GROOVY_COMPILATION_AVOIDANCE` | enabled | Skip compilation if API has not changed |

Sources: [gradle.properties:20-21](), [gradle.properties:42-45](), [settings.gradle:105-105]()

## Key Build Tasks

Beyond standard Gradle tasks, the Groovy build defines specialized tasks for distribution and quality.

### Binary Compatibility
The `checkBinaryCompatibility` task uses `japicmp` to compare the current build against a baseline version (defined by `binaryCompatibilityBaseline`).

```mermaid
graph LR
    japicmp["japicmpTask"]
    baseline["Baseline JAR (e.g. 5.0.0)"]
    current["Current jarjar output"]
    report["HTML Report"]
    
    baseline --> japicmp
    current --> japicmp
    japicmp --> report
```

Sources: [subprojects/binary-compatibility/build.gradle:27-73](), [gradle.properties:23-23]()

### Distribution and Documentation
The `groovy-binary` subproject aggregates all other modules into a distribution ZIP, including:
* **Binary JARs**: Core and module JARs (with shaded dependencies).
* **Documentation**: Aggregated Javadoc (`javadocAll`) and Groovydoc (`groovydocAll`).
* **Source**: Full project source for the distribution.

Sources: [subprojects/groovy-binary/build.gradle:50-160]()

### Performance Benchmarking
The `performance` subproject defines a `performanceTests` extension to run benchmarks against multiple Groovy versions.

Sources: [subprojects/performance/build.gradle:23-30](), [build-logic/src/main/groovy/org/apache/groovy/gradle/PerformanceTestsExtension.groovy:1-1]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [bootstrap/build.gradle](bootstrap/build.gradle)
- [bootstrap/settings.gradle](bootstrap/settings.gradle)
- [build-logic/build.gradle](build-logic/build.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-asciidoctor.gradle](build-logic/src/main/groovy/org.apache.groovy-asciidoctor.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-dep-updates.gradle](build-logic/src/main/groovy/org.apache.groovy-dep-updates.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-distribution.gradle](build-logic/src/main/groovy/org.apache.groovy-distribution.gradle)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/PerformanceTestsExtension.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/PerformanceTestsExtension.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/SwingBuilderWidgetDocTask.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/SwingBuilderWidgetDocTask.groovy)
- [build-logic/src/main/resources/org/apache/groovy/gradle/GenerateSwingBuilderWidgetDocs.groovy](build-logic/src/main/resources/org/apache/groovy/gradle/GenerateSwingBuilderWidgetDocs.groovy)
- [build.gradle](build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/eclipse.gradle](gradle/eclipse.gradle)
- [gradle/licenses.gradle](gradle/licenses.gradle)
- [gradle/verification-keyring.keys](gradle/verification-keyring.keys)
- [gradle/verification-metadata.xml](gradle/verification-metadata.xml)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [licenses/LICENSE-BINZIP](licenses/LICENSE-BINZIP)
- [licenses/LICENSE-DOC](licenses/LICENSE-DOC)
- [licenses/LICENSE-JARJAR](licenses/LICENSE-JARJAR)
- [licenses/LICENSE-SDK](licenses/LICENSE-SDK)
- [licenses/normalize-stylesheet-BINZIP-DOC-SRC.txt](licenses/normalize-stylesheet-BINZIP-DOC-SRC.txt)
- [src/spec/doc/assets/css/theme.css](src/spec/doc/assets/css/theme.css)
- [src/spec/doc/assets/js/theme-switcher.js](src/spec/doc/assets/js/theme-switcher.js)
- [src/test/groovy/bugs/Groovy10461.groovy](src/test/groovy/bugs/Groovy10461.groovy)
- [subprojects/binary-compatibility/build.gradle](subprojects/binary-compatibility/build.gradle)
- [subprojects/groovy-groovydoc/LICENSE](subprojects/groovy-groovydoc/LICENSE)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/c/DescendantF.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/c/DescendantF.groovy)
- [subprojects/groovy-groovysh/LICENSE](subprojects/groovy-groovysh/LICENSE)
- [subprojects/groovy-jsr223/LICENSE](subprojects/groovy-jsr223/LICENSE)
- [subprojects/groovy-jsr223/src/spec/doc/_integrating-jsr223.adoc](subprojects/groovy-jsr223/src/spec/doc/_integrating-jsr223.adoc)
- [subprojects/groovy-servlet/src/spec/doc/servlet-userguide.adoc](subprojects/groovy-servlet/src/spec/doc/servlet-userguide.adoc)
- [subprojects/groovy-servlet/src/spec/test/servlet/GroovyServletTest.groovy](subprojects/groovy-servlet/src/spec/test/servlet/GroovyServletTest.groovy)
- [subprojects/groovy-swing/src/spec/doc/_swing-builder-widgets.adoc](subprojects/groovy-swing/src/spec/doc/_swing-builder-widgets.adoc)
- [subprojects/groovy-swing/src/spec/doc/_swing-builder.adoc](subprojects/groovy-swing/src/spec/doc/_swing-builder.adoc)
- [subprojects/groovy-test-junit5/src/test/groovy/JQwikTest.groovy](subprojects/groovy-test-junit5/src/test/groovy/JQwikTest.groovy)
- [subprojects/performance/build.gradle](subprojects/performance/build.gradle)
- [subprojects/tests-preview/build.gradle](subprojects/tests-preview/build.gradle)
- [subprojects/tests-preview/src/test/groovy/groovy/bugs/vm14/Groovy9505.groovy](subprojects/tests-preview/src/test/groovy/groovy/bugs/vm14/Groovy9505.groovy)
- [versions.properties](versions.properties)

</details>



This document explains how dependency versions are managed and maintained in the Apache Groovy project. It covers the centralized version management system, dependency verification mechanisms, and the repackaging (shading) of critical dependencies like ASM, ANTLR, and picocli.

For information about the overall build system configuration, see [Gradle Configuration](5.1).

## Central Version Management

Apache Groovy uses a centralized approach to dependency management, with all dependency versions defined in a single `versions.properties` file at the root of the project. This ensures consistent dependency versions across all subprojects and simplifies version updates.

```mermaid
flowchart TD
    subgraph "Dependency Management"
        versions["versions.properties"]
        verification["verification-metadata.xml"]
    end
    
    subgraph "Build System"
        build["build.gradle (root)"]
        gradle_props["gradle.properties"]
        subprojects["Subproject build.gradle files"]
    end
    
    versions -->|"provides versions via\nversions.propertyName"| build
    versions -->|"provides versions"| subprojects
    gradle_props -->|"provides core\ngroovyVersion"| build
    verification -->|"verifies dependencies"| build
```

Sources: [versions.properties:1-73](), [gradle/verification-metadata.xml:1-101](), [gradle.properties:16-24]()

### The versions.properties File

The `versions.properties` file serves as a single source of truth for all external dependency versions. It follows a simple key-value format.

Key entries include:
* **ASM**: `asm=9.10.1` [versions.properties:23]()
* **ANTLR**: `antlr4=4.13.2.7` [versions.properties:17]()
* **JUnit**: `junit5=5.14.4` [versions.properties:49]()
* **Picocli**: `picocli=4.7.7` [versions.properties:63]()

Sources: [versions.properties:16-73]()

## Dependency Verification

Apache Groovy implements rigorous dependency verification to ensure the security and integrity of artifacts. This is configured in `gradle/verification-metadata.xml`.

### Verification Mechanisms

The project uses two primary verification mechanisms:
1. **PGP Verification**: Validates signatures against trusted keys. `verify-signatures` is set to `true` [gradle/verification-metadata.xml:48]().
2. **Checksum Verification**: Uses SHA512 checksums for unsigned artifacts [gradle/verification-metadata.xml:30-32]().

The build is configured as `lenient` in `gradle.properties` to allow local development while still providing warnings/errors on mismatch [gradle.properties:51]().

```mermaid
flowchart TB
    subgraph "Verification Process"
        direction TB
        Dependency["External Dependency"]
        PGP["PGP Verification"]
        SHA["SHA512 Checksum"]
        TrustedKeys["Trusted Keys Registry"]
        IgnoredKeys["Ignored Keys Registry"]
    end
    
    Dependency -->|"Signed artifact"| PGP
    Dependency -->|"Unsigned artifact"| SHA
    PGP -->|"Verify against"| TrustedKeys
    PGP -->|"Skip verification for"| IgnoredKeys
    
    TrustedKeys -.->|"Configured in"| XML["verification-metadata.xml"]
    IgnoredKeys -.->|"Configured in"| XML
```

Sources: [gradle/verification-metadata.xml:45-60](), [gradle/verification-metadata.xml:102-106](), [gradle.properties:51]()

## Repackaged Dependencies (JarJar)

To avoid classpath conflicts for users, Groovy repackages several of its own internal dependencies. This process uses the **JarJar** tool to relocate packages into the `groovyjarjar` namespace.

### Repackaged Libraries

The root `build.gradle` defines the `repackagedDependencies` list within the `groovyLibrary` extension:
* **ASM**: Repackaged for bytecode generation [build.gradle:41]().
* **ANTLR**: Repackaged for parsing [build.gradle:40]().
* **Picocli**: Repackaged for CLI tools [build.gradle:41]().

### Grooid (Android) Support

For Android compatibility, Groovy provides a "grooid" variant that relocates `java.beans` and other classes to `groovyjarjaropenbeans` or `groovyjarjarharmonybeans` to circumvent limitations in the Android runtime [build.gradle:44-59]().

```mermaid
flowchart LR
    subgraph "Original Artifacts"
        ASM["org.ow2.asm:asm"]
        ANTLR["me.sunlan:antlr4-runtime"]
        PICO["info.picocli:picocli"]
    end

    subgraph "Repackaging (JarJarTask)"
        RELOC["Relocation Logic"]
    end

    subgraph "Groovy Core Jar"
        G_ASM["groovyjarjarasm.asm.**"]
        G_ANTLR["groovyjarjarantlr4.**"]
        G_PICO["groovyjarjarpicocli.**"]
    end

    ASM --> RELOC
    ANTLR --> RELOC
    PICO --> RELOC
    RELOC --> G_ASM
    RELOC --> G_ANTLR
    RELOC --> G_PICO
```

Sources: [build.gradle:39-42](), [build.gradle:44-51](), [build.gradle:93-103]()

## Dependency Declaration Patterns

### API vs Implementation

Groovy distinguishes between dependencies needed at compile-time by consumers and those used only internally:

* **API**: Dependencies like `asm` and `picocli` are marked as `api` in the root project but are manually excluded during final assembly so that consumers use the shaded versions [build.gradle:94-96]().
* **Implementation**: Libraries like `openbeans` and `antlr4-runtime` are internal implementation details [build.gradle:102-103]().

### Optional Features

Groovy defines optional features (capabilities) for specific functionalities:
* `grapes`: For the Grape dependency manager [build.gradle:35]().
* `logging`: For JLine/JAnsi support [build.gradle:36]().
* `xstreamAst`: For XStream-based AST processing [build.gradle:37]().

Sources: [build.gradle:34-38](), [build.gradle:92-118]()

## Build-Time Dependencies

Dependencies for the Gradle build logic itself (plugins and build tasks) are managed in `build-logic/build.gradle`.

| Dependency | Purpose | Version |
| :--- | :--- | :--- |
| `asciidoctor-gradle-jvm` | Documentation generation | 4.0.5 |
| `spotbugs-gradle-plugin` | Static analysis | 6.4.2 |
| `cyclonedx-gradle-plugin` | SBOM generation | 3.0.2 |
| `jmh-gradle-plugin` | Micro-benchmarking | 0.7.2 |

Sources: [build-logic/build.gradle:29-41]()

## Summary of Key Files

| File | Role |
| :--- | :--- |
| `versions.properties` | Central registry for all external library versions. |
| `gradle/verification-metadata.xml` | Security configuration for PGP/Checksum validation. |
| `build.gradle` | Defines repackaging (JarJar) and core project dependencies. |
| `gradle.properties` | Defines the project version and Gradle-specific environment settings. |

Sources: [versions.properties:1-73](), [gradle/verification-metadata.xml:1-101](), [build.gradle:34-60](), [gradle.properties:16-55]()

---

# Page: CI/CD and Quality Workflows

# CI/CD and Quality Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/gradle-wrapper-validation.yml](.github/workflows/gradle-wrapper-validation.yml)
- [.github/workflows/grails-joint-validation.yml](.github/workflows/grails-joint-validation.yml)
- [.github/workflows/groovy-build-artifacts.yml](.github/workflows/groovy-build-artifacts.yml)
- [.github/workflows/groovy-build-coverage.yml](.github/workflows/groovy-build-coverage.yml)
- [.github/workflows/groovy-build-dist.yml](.github/workflows/groovy-build-dist.yml)
- [.github/workflows/groovy-build-performance.yml](.github/workflows/groovy-build-performance.yml)
- [.github/workflows/groovy-build-test.yml](.github/workflows/groovy-build-test.yml)
- [.github/workflows/groovy-jmh-classic.yml](.github/workflows/groovy-jmh-classic.yml)
- [.github/workflows/groovy-jmh-daily.yml](.github/workflows/groovy-jmh-daily.yml)
- [.github/workflows/groovy-jmh.yml](.github/workflows/groovy-jmh.yml)
- [.github/workflows/groovy-perf-daily.yml](.github/workflows/groovy-perf-daily.yml)
- [.github/workflows/groovy-purge-grape-cache.yml](.github/workflows/groovy-purge-grape-cache.yml)
- [.github/workflows/groovy-rat-check.yml](.github/workflows/groovy-rat-check.yml)
- [.github/workflows/micronaut-joint-validation.yml](.github/workflows/micronaut-joint-validation.yml)
- [benchmark/bench/chameneos.java](benchmark/bench/chameneos.java)
- [benchmark/bench/mandelbrot.java](benchmark/bench/mandelbrot.java)
- [benchmark/bench/message.java](benchmark/bench/message.java)
- [benchmark/bench/wordfreq.groovy](benchmark/bench/wordfreq.groovy)
- [build-logic/src/main/groovy/org.apache.groovy-performance.gradle](build-logic/src/main/groovy/org.apache.groovy-performance.gradle)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/PerformanceTestSummary.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/PerformanceTestSummary.groovy)
- [src/main/java/org/apache/groovy/util/Closures.java](src/main/java/org/apache/groovy/util/Closures.java)
- [src/main/java/org/apache/groovy/util/Lambdas.java](src/main/java/org/apache/groovy/util/Lambdas.java)
- [src/test/groovy/org/apache/groovy/util/ClosuresTest.groovy](src/test/groovy/org/apache/groovy/util/ClosuresTest.groovy)
- [src/test/groovy/org/apache/groovy/util/LambdasTest.groovy](src/test/groovy/org/apache/groovy/util/LambdasTest.groovy)
- [subprojects/performance/README.adoc](subprojects/performance/README.adoc)
- [subprojects/performance/dashboard/index.html](subprojects/performance/dashboard/index.html)
- [subprojects/performance/dashboard/jmh-adhoc-alloc.py](subprojects/performance/dashboard/jmh-adhoc-alloc.py)
- [subprojects/performance/dashboard/jmh-adhoc-summary.html](subprojects/performance/dashboard/jmh-adhoc-summary.html)
- [subprojects/performance/dashboard/vendor/README.md](subprojects/performance/dashboard/vendor/README.md)
- [subprojects/performance/dashboard/vendor/chart.umd.min.js](subprojects/performance/dashboard/vendor/chart.umd.min.js)
- [subprojects/performance/dashboard/vendor/chartjs-adapter-date-fns.bundle.min.js](subprojects/performance/dashboard/vendor/chartjs-adapter-date-fns.bundle.min.js)
- [subprojects/performance/src/jmh/groovy/org/apache/groovy/adhoc/FatFreeLambda.groovy](subprojects/performance/src/jmh/groovy/org/apache/groovy/adhoc/FatFreeLambda.groovy)
- [subprojects/performance/src/jmh/groovy/org/apache/groovy/adhoc/FatFreeLambdaBench.java](subprojects/performance/src/jmh/groovy/org/apache/groovy/adhoc/FatFreeLambdaBench.java)
- [subprojects/performance/src/test/java/org/apache/groovy/perf/CompilerPerformanceTest.java](subprojects/performance/src/test/java/org/apache/groovy/perf/CompilerPerformanceTest.java)
- [subprojects/performance/src/test/java/org/apache/groovy/perf/ScriptCompilationExecuter.java](subprojects/performance/src/test/java/org/apache/groovy/perf/ScriptCompilationExecuter.java)

</details>



Apache Groovy utilizes a comprehensive CI/CD infrastructure powered by GitHub Actions to ensure language stability across diverse JVM versions, operating systems, and integrated ecosystems. The workflows cover standard builds, performance regression testing, code coverage, and joint validation with downstream projects like Grails and Micronaut.

## Build and Test Matrix

The primary verification mechanism is the `Build and test` workflow, which executes the Gradle test suite across a matrix of environments.

### Matrix Configuration
The workflow distinguishes between Long-Term Support (LTS) JDKs and intermediate releases:
*   **LTS Job**: Tests on JDK 17, 21, and 25 across Ubuntu, Windows, and macOS `[.github/workflows/groovy-build-test.yml:31-46]()`.
*   **Additional Job**: Tests on intermediate JDK versions (18, 19, 20, 22, 23, 24, 26) on Ubuntu `[.github/workflows/groovy-build-test.yml:134-139]()`.

### Grape Cache Management
A unique challenge in Groovy's testing is the use of `@Grab` in test files (e.g., `GenericsSTCTest`, `MethodReferenceTest`). To prevent CI failures from Maven Central outages or rate-limiting, the workflow implements a "Pre-warm" strategy:
1.  **Extraction**: Scans `src/test` for `@Grab` coordinates using `grep` `[.github/workflows/groovy-build-test.yml:101-104]()`.
2.  **Pre-warm**: Uses `mvn dependency:get` to fetch artifacts into `~/.m2/repository` `[.github/workflows/groovy-build-test.yml:113-119]()`.
3.  **Caching**: Persists `~/.groovy/grapes` and `~/.m2/repository` across runs `[.github/workflows/groovy-build-test.yml:71-83]()`.

Title: Test Execution and Dependency Flow
```mermaid
graph TD
    subgraph "GitHub_Actions_Runner"
        [Checkout] --> [Setup_JDK]
        [Setup_JDK] --> [Cache_Restore]
        [Cache_Restore] --> [Pre_warm_Step]
        
        subgraph "Pre_warm_Logic"
            [Pre_warm_Step] -- "grep @Grab" --> [Coords_List]
            [Coords_List] -- "mvn dependency:get" --> [Local_M2_Repo]
        end
        
        [Local_M2_Repo] --> [Gradle_Test_Task]
        [Gradle_Test_Task] -- "-Pgroovy.grape.bridge-cache=true" --> [Grape_Ivy_Bridge]
        [Grape_Ivy_Bridge] -- "Copy" --> [Isolated_Test_m2]
    end
```
Sources: `[.github/workflows/groovy-build-test.yml:71-124]()`

## Performance Benchmarking (JMH)

Groovy monitors performance regressions using the Java Microbenchmark Harness (JMH). Benchmarks are categorized into suites based on the component being tested (e.g., `core-ag`, `grails-ad`).

### Benchmark Execution
Benchmarks are run for both "Indy" (invokedynamic) and "Classic" (call site caching) compilation modes:
*   **indy**: Controlled via `-Pindy=true` (default) `[build-logic/src/main/groovy/org.apache.groovy-performance.gradle:77-83]()`.
*   **classic**: Controlled via `-Pindy=false` `[.github/workflows/groovy-jmh-classic.yml:60]()`.

### Automated Regression Analysis
The `github-action-benchmark` action compares current results against a historical baseline fetched from `apache.github.io` `[.github/workflows/groovy-jmh.yml:67-88]()`.
*   **Alert Threshold**: Set to 150% (or 120% in daily runs) to trigger warnings on significant performance drops `[.github/workflows/groovy-jmh.yml:86]()`, `[.github/workflows/groovy-jmh-daily.yml:109]()`.
*   **Dashboards**: Daily results are pushed to the `gh-pages` branch to update the performance dashboard `[.github/workflows/groovy-jmh-daily.yml:100-111]()`.

Sources: `[.github/workflows/groovy-jmh.yml:30-95]()`, `[.github/workflows/groovy-jmh-daily.yml:16-118]()`, `[build-logic/src/main/groovy/org.apache.groovy-performance.gradle:23-66]()`

## Quality and Coverage

### Code Coverage
The `Build and test for coverage` workflow triggers when a commit or PR title contains a Jira reference (`GROOVY-`) `[.github/workflows/groovy-build-coverage.yml:28-33]()`.
*   **Tooling**: Uses JaCoCo via the `jacocoAllReport` Gradle task `[.github/workflows/groovy-build-coverage.yml:90]()`.
*   **Reporting**: Results are uploaded to **Codecov** and **SonarCloud** `[.github/workflows/groovy-build-coverage.yml:96-110]()`.

### Static Analysis
*   **CodeQL**: Performs semantic analysis of the Java source code to identify security vulnerabilities `[.github/workflows/codeql-analysis.yml:16-82]()`.
*   **License Check**: Uses Apache Rat (`./gradlew rat`) to ensure all source files contain appropriate headers `[.github/workflows/groovy-rat-check.yml:44-46]()`.

Sources: `[.github/workflows/groovy-build-coverage.yml:1-112]()`, `[.github/workflows/codeql-analysis.yml:1-82]()`, `[.github/workflows/groovy-rat-check.yml:1-47]()`

## Joint Validation Workflows

To prevent breaking changes in the ecosystem, Groovy runs "Joint Validation" builds against major downstream consumers.

### Micronaut Joint Validation
This workflow validates that the current Groovy `HEAD` does not break Micronaut Core or Micronaut Groovy.
1.  **Install Groovy**: Builds and installs the current Groovy version to `mavenLocal()` `[.github/workflows/micronaut-joint-validation.yml:62-63]()`.
2.  **Clone Downstream**: Clones `micronaut-core` and `micronaut-groovy` `[.github/workflows/micronaut-joint-validation.yml:56-61]()`.
3.  **Test**: Executes downstream tests using the local Groovy version via an init script that enables `mavenLocal()` `[.github/workflows/micronaut-joint-validation.yml:52-54, 71-78]()`.

### Grails Joint Validation
Similar to Micronaut, this workflow validates Grails Core against `GROOVY_2_5_X` and `GROOVY_3_0_X` branches `[.github/workflows/grails-joint-validation.yml:20-30, 72-74]()`.

Title: Joint Validation Data Flow
```mermaid
graph LR
    subgraph "Apache_Groovy_Repo"
        [gradlew_install] -- "Publishes" --> [Maven_Local]
    end
    
    subgraph "Downstream_Repo_Micronaut"
        [git_clone] --> [gradlew_test]
        [maven-local-init.gradle] -- "Injected via --init-script" --> [gradlew_test]
        [Maven_Local] -- "Provides CI_GROOVY_VERSION" --> [gradlew_test]
    end
```
Sources: `[.github/workflows/micronaut-joint-validation.yml:52-78]()`, `[.github/workflows/grails-joint-validation.yml:57-74]()`

## Distribution and Artifacts

The `Generate SNAPSHOT distributions` workflow packages the project into various formats:
*   **Binary**: Compiled binaries and libraries `[.github/workflows/groovy-build-dist.yml:46, 53-57]()`.
*   **Source**: Full source code for the release `[.github/workflows/groovy-build-dist.yml:48, 58-62]()`.
*   **Documentation**: Aggregated JavaDocs and GroovyDocs `[.github/workflows/groovy-build-dist.yml:50, 63-67]()`.
*   **SDK**: The full SDK bundle `[.github/workflows/groovy-build-dist.yml:52, 68-72]()`.

Sources: `[.github/workflows/groovy-build-dist.yml:16-78]()`

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/groovy/util/FactoryBuilderSupport.java](src/main/java/groovy/util/FactoryBuilderSupport.java)
- [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java](src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java)
- [src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java](src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java)
- [src/main/java/org/codehaus/groovy/classgen/EnumVisitor.java](src/main/java/org/codehaus/groovy/classgen/EnumVisitor.java)
- [src/main/java/org/codehaus/groovy/control/SourceExtensionHandler.java](src/main/java/org/codehaus/groovy/control/SourceExtensionHandler.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleRegistry.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleRegistry.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleScanner.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleScanner.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/MetaInfExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/MetaInfExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/PropertiesModuleFactory.java](src/main/java/org/codehaus/groovy/runtime/m12n/PropertiesModuleFactory.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/SimpleExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/SimpleExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/StandardPropertiesModuleFactory.java](src/main/java/org/codehaus/groovy/runtime/m12n/StandardPropertiesModuleFactory.java)
- [src/main/java/org/codehaus/groovy/transform/ASTTransformationCollectorCodeVisitor.java](src/main/java/org/codehaus/groovy/transform/ASTTransformationCollectorCodeVisitor.java)
- [src/main/java/org/codehaus/groovy/transform/ASTTransformationVisitor.java](src/main/java/org/codehaus/groovy/transform/ASTTransformationVisitor.java)
- [src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java](src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/BuilderASTTransformation.java](src/main/java/org/codehaus/groovy/transform/BuilderASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java](src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java](src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java](src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/LazyASTTransformation.java](src/main/java/org/codehaus/groovy/transform/LazyASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/LogASTTransformation.java](src/main/java/org/codehaus/groovy/transform/LogASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java](src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/NamedVariantASTTransformation.java](src/main/java/org/codehaus/groovy/transform/NamedVariantASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/SortableASTTransformation.java](src/main/java/org/codehaus/groovy/transform/SortableASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java](src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java](src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java)
- [src/resources/META-INF/groovy/org.codehaus.groovy.source.Extensions](src/resources/META-INF/groovy/org.codehaus.groovy.source.Extensions)
- [src/test/groovy/bugs/Groovy3839.groovy](src/test/groovy/bugs/Groovy3839.groovy)
- [src/test/groovy/bugs/Groovy9238.groovy](src/test/groovy/bugs/Groovy9238.groovy)

</details>



This page describes Apache Groovy's compile-time code generation capabilities, which are primarily implemented through Abstract Syntax Tree (AST) transformations. Code generation in Groovy allows developers to reduce boilerplate by automatically generating commonly needed code patterns such as constructors, equals/hashCode implementations, and property change support.

For information about AST processing and structure, see [AST (Abstract Syntax Tree) Processing](#2.2). For information about bytecode generation from AST, see [Bytecode Generation](#2.3).

## Overview of Code Generation in Groovy

Groovy's code generation system transforms source code during compilation by manipulating the Abstract Syntax Tree (AST). This is primarily achieved through annotations that trigger AST transformations, which inject methods, fields, and other code elements into classes.

```mermaid
flowchart TB
    subgraph "Code Generation Process"
        direction TB
        Source["Source Code\nwith Annotations"] --> Parser["Groovy Parser"]
        Parser --> ASTBuilding["AST Building"]
        ASTBuilding --> AST["Abstract Syntax Tree"]
        AST --> ASTTransform["AST Transformations"]
        ASTTransform --> ModifiedAST["Modified AST\nwith Generated Code"]
        ModifiedAST --> BytecodeGen["Bytecode Generation"]
        BytecodeGen --> ClassFile["Class Files (.class)"]
    end
```

Sources: [src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java:62-125](), [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java:127-147]()

## AST Transformation Framework

AST transformations are the backbone of Groovy's code generation. They intercept the compilation process after the AST is built but before bytecode is generated, allowing for programmatic modifications to the code structure. The `ASTTransformationVisitor` manages the invocation of these transformations during specific `CompilePhase` steps.

```mermaid
classDiagram
    class ASTTransformation {
        <<interface>>
        +visit(ASTNode[] nodes, SourceUnit source)
    }
    class AbstractASTTransformation {
        #SourceUnit sourceUnit
        +visit(ASTNode[] nodes, SourceUnit source)
        #init(ASTNode[] nodes, SourceUnit source)
        #addError(String msg, ASTNode node)
    }
    class SpecificTransformation {
        +visit(ASTNode[] nodes, SourceUnit source)
    }
    
    ASTTransformation <|-- AbstractASTTransformation
    AbstractASTTransformation <|-- SpecificTransformation
    SpecificTransformation <|-- ToStringASTTransformation
    SpecificTransformation <|-- EqualsAndHashCodeASTTransformation
    SpecificTransformation <|-- TupleConstructorASTTransformation
    SpecificTransformation <|-- ImmutableASTTransformation
    SpecificTransformation <|-- MapConstructorASTTransformation

    class ASTTransformationVisitor {
        -CompilePhase phase
        +visitClass(ClassNode classNode)
        +invokeTransformsForClass(CompilePhase phase, ASTTransformationsContext context, SourceUnit source, ClassNode classNode)$
    }
```

For details, see [AST Transformations](#6.1).

Sources: [src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java:62-125](), [src/main/java/org/codehaus/groovy/transform/ASTTransformationVisitor.java:82-109](), [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:82-98](), [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java:100-122]()

## GeneralUtils: The Code Generation Toolkit

The `GeneralUtils` class provides utility methods that make generating AST nodes easier. It offers factory methods for creating various AST elements, which are used extensively by AST transformations to build code structures.

```mermaid
flowchart TB
    subgraph "GeneralUtils [org.codehaus.groovy.ast.tools.GeneralUtils]"
        direction TB
        ExpressionMethods["Expression Factory Methods\n- constX(value)\n- varX(name)\n- propX(owner, property)\n- callX(receiver, method, args)\n- binX(left, operator, right)"]
        
        StatementMethods["Statement Factory Methods\n- stmt(expression)\n- returnS(expression)\n- ifS(condition, trueStmt)\n- ifElseS(condition, trueStmt, falseStmt)\n- block(statements...)"]
        
        ClassElements["Class Element Methods\n- param(type, name)\n- params(parameters...)\n- declS(target, init)"]
        
        ExpressionMethods --- StatementMethods
        StatementMethods --- ClassElements
    end
```

Sources: [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java:102-128](), [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java:132-156]()

## Common Code-Generating Annotations

Groovy provides several annotations that trigger code generation for common patterns. Most of these transformations are applied during the `CANONICALIZATION` phase.

| Annotation | Purpose | Implementation Class |
|------------|---------|-------------------|
| `@ToString` | Generate string representation | `ToStringASTTransformation` |
| `@EqualsAndHashCode` | Generate equality methods | `EqualsAndHashCodeASTTransformation` |
| `@TupleConstructor` | Generate positional constructors | `TupleConstructorASTTransformation` |
| `@MapConstructor` | Generate map-based constructors | `MapConstructorASTTransformation` |
| `@Immutable` | Create immutable classes | `ImmutableASTTransformation` |
| `@Delegate` | Delegate method calls to a field/method | `DelegateASTTransformation` |
| `@NamedVariant` | Generate Map-based method overloads | `NamedVariantASTTransformation` |

Sources: [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:81-86](), [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java:99-103](), [src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java:93-99](), [src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java:88-93]()

## Constructor Generation

Groovy can automatically generate various constructor types based on annotations:

### Tuple Constructors
`@TupleConstructor` generates constructors that accept arguments in the same order as the properties are defined in the class. It uses `GeneralUtils` methods like `assignS` and `params` to construct the logic.

Sources: [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java:98-147](), [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java:73-89]()

### Map Constructors
`@MapConstructor` generates a constructor that accepts a `Map` of property name/value pairs. It often utilizes a `PropertyHandler` to validate and process attributes.

Sources: [src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java:68-117](), [src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java:130-138]()

## Property Access and Lifecycle

### Equals and HashCode
The `EqualsAndHashCodeASTTransformation` generates `equals()` and `hashCode()` methods. It can optionally include a `canEqual()` method for better inheritance support and supports caching the hash code in a private field.

Sources: [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java:124-140](), [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java:109-116]()

### Immutable Classes
The `@Immutable` transformation (implemented by `ImmutableASTTransformation`) enforces finality on fields and adjusts properties for immutability, often delegating parts of the generation to `TupleConstructorASTTransformation`.

Sources: [src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java:129-153](), [src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java:93-94]()

## Specialized Code Generation

### Enum Handling
Groovy provides specialized visitors for enums. `EnumVisitor` adds standard fields like `$VALUES` and methods like `values()`. `EnumCompletionVisitor` ensures that enum constructors properly call the super constructor with `String` and `int` arguments required by `java.lang.Enum`.

Sources: [src/main/java/org/codehaus/groovy/classgen/EnumVisitor.java:88-121](), [src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java:54-89](), [src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java:122-161]()

## Macro System

In addition to standard AST transformations, Groovy provides a Macro system that allows developers to write AST manipulations using Groovy code rather than manually constructing AST nodes.

For details, see [Macro System](#6.2).

Sources: [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java:103-114]() (Utility context)

---

# Page: AST Transformations

# AST Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/groovy/groovy/beans/ListenerList.groovy](src/main/groovy/groovy/beans/ListenerList.groovy)
- [src/main/groovy/groovy/beans/ListenerListASTTransformation.groovy](src/main/groovy/groovy/beans/ListenerListASTTransformation.groovy)
- [src/main/groovy/groovy/cli/internal/CliBuilderInternal.groovy](src/main/groovy/groovy/cli/internal/CliBuilderInternal.groovy)
- [src/main/groovy/groovy/concurrent/Dataflows.groovy](src/main/groovy/groovy/concurrent/Dataflows.groovy)
- [src/main/groovy/groovy/grape/GrapeUtil.groovy](src/main/groovy/groovy/grape/GrapeUtil.groovy)
- [src/main/groovy/groovy/transform/ConditionalInterrupt.groovy](src/main/groovy/groovy/transform/ConditionalInterrupt.groovy)
- [src/main/groovy/groovy/transform/Immutable.groovy](src/main/groovy/groovy/transform/Immutable.groovy)
- [src/main/groovy/groovy/transform/ThreadInterrupt.groovy](src/main/groovy/groovy/transform/ThreadInterrupt.groovy)
- [src/main/groovy/groovy/transform/TimedInterrupt.groovy](src/main/groovy/groovy/transform/TimedInterrupt.groovy)
- [src/main/groovy/groovy/util/ConfigSlurper.groovy](src/main/groovy/groovy/util/ConfigSlurper.groovy)
- [src/main/groovy/groovy/util/FileTreeBuilder.groovy](src/main/groovy/groovy/util/FileTreeBuilder.groovy)
- [src/main/groovy/org/codehaus/groovy/classgen/genArrayAccess.groovy](src/main/groovy/org/codehaus/groovy/classgen/genArrayAccess.groovy)
- [src/main/groovy/org/codehaus/groovy/classgen/genArrayUtil.groovy](src/main/groovy/org/codehaus/groovy/classgen/genArrayUtil.groovy)
- [src/main/groovy/org/codehaus/groovy/classgen/genDgmMath.groovy](src/main/groovy/org/codehaus/groovy/classgen/genDgmMath.groovy)
- [src/main/groovy/org/codehaus/groovy/classgen/genMathModification.groovy](src/main/groovy/org/codehaus/groovy/classgen/genMathModification.groovy)
- [src/main/groovy/org/codehaus/groovy/control/customizers/ASTTransformationCustomizer.groovy](src/main/groovy/org/codehaus/groovy/control/customizers/ASTTransformationCustomizer.groovy)
- [src/main/groovy/org/codehaus/groovy/control/customizers/builder/ASTTransformationCustomizerFactory.groovy](src/main/groovy/org/codehaus/groovy/control/customizers/builder/ASTTransformationCustomizerFactory.groovy)
- [src/main/groovy/org/codehaus/groovy/control/customizers/builder/CompilerCustomizationBuilder.groovy](src/main/groovy/org/codehaus/groovy/control/customizers/builder/CompilerCustomizationBuilder.groovy)
- [src/main/groovy/org/codehaus/groovy/tools/ast/TransformTestHelper.groovy](src/main/groovy/org/codehaus/groovy/tools/ast/TransformTestHelper.groovy)
- [src/main/groovy/org/codehaus/groovy/transform/ASTTestTransformation.groovy](src/main/groovy/org/codehaus/groovy/transform/ASTTestTransformation.groovy)
- [src/main/groovy/org/codehaus/groovy/transform/ConditionalInterruptibleASTTransformation.groovy](src/main/groovy/org/codehaus/groovy/transform/ConditionalInterruptibleASTTransformation.groovy)
- [src/main/groovy/org/codehaus/groovy/transform/ThreadInterruptibleASTTransformation.groovy](src/main/groovy/org/codehaus/groovy/transform/ThreadInterruptibleASTTransformation.groovy)
- [src/main/groovy/org/codehaus/groovy/transform/TimedInterruptibleASTTransformation.groovy](src/main/groovy/org/codehaus/groovy/transform/TimedInterruptibleASTTransformation.groovy)
- [src/main/java/groovy/util/FactoryBuilderSupport.java](src/main/java/groovy/util/FactoryBuilderSupport.java)
- [src/main/java/org/codehaus/groovy/ast/ImportNode.java](src/main/java/org/codehaus/groovy/ast/ImportNode.java)
- [src/main/java/org/codehaus/groovy/ast/ModuleNode.java](src/main/java/org/codehaus/groovy/ast/ModuleNode.java)
- [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java](src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java)
- [src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java](src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java)
- [src/main/java/org/codehaus/groovy/classgen/EnumVisitor.java](src/main/java/org/codehaus/groovy/classgen/EnumVisitor.java)
- [src/main/java/org/codehaus/groovy/control/ModuleImportHelper.java](src/main/java/org/codehaus/groovy/control/ModuleImportHelper.java)
- [src/main/java/org/codehaus/groovy/control/SourceExtensionHandler.java](src/main/java/org/codehaus/groovy/control/SourceExtensionHandler.java)
- [src/main/java/org/codehaus/groovy/control/customizers/ImportCustomizer.java](src/main/java/org/codehaus/groovy/control/customizers/ImportCustomizer.java)
- [src/main/java/org/codehaus/groovy/control/customizers/builder/ImportCustomizerFactory.java](src/main/java/org/codehaus/groovy/control/customizers/builder/ImportCustomizerFactory.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleRegistry.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleRegistry.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleScanner.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleScanner.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/MetaInfExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/MetaInfExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/PropertiesModuleFactory.java](src/main/java/org/codehaus/groovy/runtime/m12n/PropertiesModuleFactory.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/SimpleExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/SimpleExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/StandardPropertiesModuleFactory.java](src/main/java/org/codehaus/groovy/runtime/m12n/StandardPropertiesModuleFactory.java)
- [src/main/java/org/codehaus/groovy/transform/ASTTransformationCollectorCodeVisitor.java](src/main/java/org/codehaus/groovy/transform/ASTTransformationCollectorCodeVisitor.java)
- [src/main/java/org/codehaus/groovy/transform/ASTTransformationVisitor.java](src/main/java/org/codehaus/groovy/transform/ASTTransformationVisitor.java)
- [src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java](src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/BuilderASTTransformation.java](src/main/java/org/codehaus/groovy/transform/BuilderASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java](src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java](src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java](src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/LazyASTTransformation.java](src/main/java/org/codehaus/groovy/transform/LazyASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/LogASTTransformation.java](src/main/java/org/codehaus/groovy/transform/LogASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java](src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/NamedVariantASTTransformation.java](src/main/java/org/codehaus/groovy/transform/NamedVariantASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/SealedCompletionASTTransformation.java](src/main/java/org/codehaus/groovy/transform/SealedCompletionASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/SortableASTTransformation.java](src/main/java/org/codehaus/groovy/transform/SortableASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java](src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java](src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java)
- [src/resources/META-INF/groovy/org.codehaus.groovy.source.Extensions](src/resources/META-INF/groovy/org.codehaus.groovy.source.Extensions)
- [src/spec/doc/core-domain-specific-languages.adoc](src/spec/doc/core-domain-specific-languages.adoc)
- [src/spec/doc/core-getting-started.adoc](src/spec/doc/core-getting-started.adoc)
- [src/spec/doc/core-metaprogramming.adoc](src/spec/doc/core-metaprogramming.adoc)
- [src/spec/doc/core-program-structure.adoc](src/spec/doc/core-program-structure.adoc)
- [src/spec/doc/design-patterns-in-groovy.adoc](src/spec/doc/design-patterns-in-groovy.adoc)
- [src/spec/doc/grape.adoc](src/spec/doc/grape.adoc)
- [src/spec/test/ClassDesignASTTransformsTest.groovy](src/spec/test/ClassDesignASTTransformsTest.groovy)
- [src/spec/test/CodeGenerationASTTransformsTest.groovy](src/spec/test/CodeGenerationASTTransformsTest.groovy)
- [src/spec/test/CustomizersTest.groovy](src/spec/test/CustomizersTest.groovy)
- [src/spec/test/DelegatesToSpecTest.groovy](src/spec/test/DelegatesToSpecTest.groovy)
- [src/spec/test/DesignPatternsTest.groovy](src/spec/test/DesignPatternsTest.groovy)
- [src/spec/test/PackageTest.groovy](src/spec/test/PackageTest.groovy)
- [src/spec/test/ScriptsAndClassesSpecTest.groovy](src/spec/test/ScriptsAndClassesSpecTest.groovy)
- [src/spec/test/gdk/ConfigSlurperTest.groovy](src/spec/test/gdk/ConfigSlurperTest.groovy)
- [src/spec/test/gdk/ExpandoTest.groovy](src/spec/test/gdk/ExpandoTest.groovy)
- [src/spec/test/gdk/ObservableTest.groovy](src/spec/test/gdk/ObservableTest.groovy)
- [src/spec/test/metaprogramming/ASTXFormSpecTest.groovy](src/spec/test/metaprogramming/ASTXFormSpecTest.groovy)
- [src/spec/test/metaprogramming/MyTransformToDebug.groovy](src/spec/test/metaprogramming/MyTransformToDebug.groovy)
- [src/test/groovy/bugs/Groovy3839.groovy](src/test/groovy/bugs/Groovy3839.groovy)
- [src/test/groovy/bugs/Groovy4193.groovy](src/test/groovy/bugs/Groovy4193.groovy)
- [src/test/groovy/bugs/Groovy9238.groovy](src/test/groovy/bugs/Groovy9238.groovy)
- [src/test/groovy/groovy/ImportTest.groovy](src/test/groovy/groovy/ImportTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/customizers/ASTTransformationCustomizerTest.groovy](src/test/groovy/org/codehaus/groovy/control/customizers/ASTTransformationCustomizerTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/customizers/ImportCustomizerTest.groovy](src/test/groovy/org/codehaus/groovy/control/customizers/ImportCustomizerTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/customizers/builder/CompilerCustomizationBuilderTest.groovy](src/test/groovy/org/codehaus/groovy/control/customizers/builder/CompilerCustomizationBuilderTest.groovy)

</details>



AST (Abstract Syntax Tree) Transformations in Apache Groovy are a powerful mechanism for modifying the code structure during compilation. These transformations enable code generation, behavior enforcement, and design pattern implementation with minimal boilerplate code. This document explains how AST transformations work, their internal architecture, and common transformation annotations like `@ToString`, `@EqualsAndHashCode`, and `@Immutable`.

For information about the AST build process itself, see [AST (Abstract Syntax Tree) Processing](#2.2).

## Overview of AST Transformations

AST transformations work by modifying Groovy's Abstract Syntax Tree during compilation. They are typically implemented as annotations that trigger code generation or modification. The AST is the internal representation of your source code that the compiler creates and manipulates [src/main/java/org/codehaus/groovy/ast/ModuleNode.java:67-125]().

### Compilation Data Flow

The following diagram illustrates how source code is transformed into bytecode, highlighting the intervention of AST transformations.

```mermaid
flowchart TD
    A["Source Code\nwith Annotations"] --> B["Groovy Parser\n(ANTLR4)"]
    B --> C["Abstract Syntax Tree\n(ModuleNode)"]
    C --> D["AST Transformation\nPhase"]
    D --> E["Modified AST\n(Generated Nodes)"]
    E --> F["Bytecode Generation\n(AsmClassGenerator)"]
    F --> G["Compiled .class files"]

    D --> |"@ToString"| D1["ToStringASTTransformation\nAdds toString()"]
    D --> |"@EqualsAndHashCode"| D2["EqualsAndHashCodeASTTransformation\nAdds equals/hashCode"]
    D --> |"@Immutable"| D3["ImmutableASTTransformation\nApplies Immutability"]
    D --> |"@TupleConstructor"| D4["TupleConstructorASTTransformation\nAdds constructors"]
```

Sources: [src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java:19-127](), [src/main/java/org/codehaus/groovy/ast/ModuleNode.java:115-125]().

## Transformation Architecture

AST transformations in Groovy are built on a well-defined architecture. Transformations can be **Global** (applied to every source unit) or **Local** (triggered by an annotation).

### Key Code Entities

The relationship between the transformation interfaces and concrete implementations is shown below:

```mermaid
classDiagram
    class ASTTransformation {
        <<interface>>
        +visit(ASTNode[] nodes, SourceUnit source)
    }
    
    class AbstractASTTransformation {
        #SourceUnit sourceUnit
        +init(ASTNode[] nodes, SourceUnit source)
        #getMemberValue(AnnotationNode, String)
        #checkPropertyList(ClassNode, List, String, AnnotationNode, String, boolean, boolean, boolean)
    }
    
    class GroovyASTTransformation {
        <<annotation>>
        +CompilePhase phase()
    }
    
    class ToStringASTTransformation {
        +visit(ASTNode[] nodes, SourceUnit source)
    }

    class GeneralUtils {
        <<utility>>
        +assignS(Expression, Expression)
        +block(Statement)
        +varX(String)
        +callX(Expression, String, Expression)
    }
    
    ASTTransformation <|-- AbstractASTTransformation
    AbstractASTTransformation <|-- ToStringASTTransformation
    ToStringASTTransformation .. GroovyASTTransformation : "@GroovyASTTransformation(phase=CANONICALIZATION)"
    ToStringASTTransformation .. GeneralUtils : "Uses for AST building"
```

Sources: [src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java:84-127](), [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java:102-128](), [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:81-98]().

### Implementation Mechanics
- **`ASTTransformation`**: The core interface. The `visit` method provides access to the `ASTNode` array (usually the annotation and the annotated element) [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:94-98]().
- **`AbstractASTTransformation`**: Provides helper methods for error reporting and attribute parsing [src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java:129-200]().
- **`GeneralUtils`**: A critical utility class providing factory methods like `blockS()`, `varX()`, `declS()`, and `assignS()` to simplify manual AST construction [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java:105-118]().

## Built-in AST Transformations

### Data and Logic Generation

| Annotation | Implementation Class | Phase | Description |
|------------|----------------------|-------|-------------|
| `@ToString` | `ToStringASTTransformation` | `CANONICALIZATION` | Generates a `toString()` method. Supports caching and including/excluding fields [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:81-135](). |
| `@EqualsAndHashCode` | `EqualsAndHashCodeASTTransformation` | `CANONICALIZATION` | Generates `equals()` and `hashCode()`. Handles `canEqual` for inheritance [src/spec/test/CodeGenerationASTTransformsTest.groovy:261-277](). |
| `@TupleConstructor` | `TupleConstructorASTTransformation` | `CANONICALIZATION` | Creates a constructor with arguments matching properties [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java:98-147](). |
| `@MapConstructor` | `MapConstructorASTTransformation` | `CANONICALIZATION` | Creates a constructor taking a `Map` of property names to values [src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java:19-50](). |
| `@Immutable` | `ImmutableASTTransformation` | `CANONICALIZATION` | Meta-annotation that applies `@Final`, `@ToString`, `@EqualsAndHashCode`, and more to create a thread-safe object [src/main/groovy/groovy/transform/Immutable.groovy:19-100](), [src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java:129-143](). |

### Delegation and Pattern Support

#### @Delegate
The `@Delegate` transformation automatically implements methods of a delegate field or method return type in the owner class [src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java:88-141]().

```mermaid
flowchart TD
    A["Class Owner {\n  @Delegate List list = []\n}"] --> B["DelegateASTTransformation"]
    B --> C["Class Owner {\n  List list = []\n  boolean add(Object o) { list.add(o) }\n  int size() { list.size() }\n  ...\n}"]
```

Sources: [src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java:107-141]().

#### @NamedVariant
Generates a version of a method or constructor that accepts a `Map` of named arguments, delegating to the original positional method [src/main/java/org/codehaus/groovy/transform/NamedVariantASTTransformation.java:85-133]().

## Writing Custom Transformations

To create a custom transformation:
1.  **Define an Annotation**: Create a `java.lang.annotation.Annotation` to trigger the transform.
2.  **Implement `ASTTransformation`**: Write the logic to modify the tree.
3.  **Link them**: Use `@GroovyASTTransformationClass` on the annotation to point to the implementation.

### The Visit Method Pattern
Implementations typically follow this flow:
1.  **Initialize**: Call `init(nodes, source)` [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:95]().
2.  **Validate**: Ensure the annotated node is of the correct type (e.g., `ClassNode` or `MethodNode`) [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:100-101]().
3.  **Extract Attributes**: Use `memberHasValue` or `getMemberStringList` to read annotation parameters [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:102-111]().
4.  **Modify AST**: Use `GeneralUtils` and `ClassNodeUtils` to add methods or fields [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:135-150]().

## AST Transformation Lifecycle

AST transformations are processed during specific compilation phases, controlled by the `CompilePhase` specified in the `@GroovyASTTransformation` annotation.

```mermaid
flowchart LR
    A["Source Code"] --> B["PARSING"]
    B --> C["CONVERSION"]
    C --> D["SEMANTIC_ANALYSIS"]
    D --> E["CANONICALIZATION"]
    E --> F["INSTRUCTION_SELECTION"]
    F --> G["CLASS_GENERATION"]
    G --> H["OUTPUT"]
    
    D -.-> |"Local Transforms\n(e.g. @NamedVariant)"| D_X["SEMANTIC_ANALYSIS"]
    E -.-> |"Most Built-in\nTransforms"| E_X["CANONICALIZATION"]
```

Sources: [src/main/java/org/codehaus/groovy/transform/NamedVariantASTTransformation.java:85](), [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:81](), [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java:98]().

### Special Cases: Enums and Traits
Groovy applies internal visitors like `EnumCompletionVisitor` to handle language-level features that act like AST transformations, ensuring enum constructors are properly initialized with name and ordinal parameters [src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java:19-50]().

Sources:
- `src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java`
- `src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java`
- `src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java`
- `src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java`
- `src/main/java/org/codehaus/groovy/transform/NamedVariantASTTransformation.java`
- `src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java`
- `src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java`

---

# Page: Macro System

# Macro System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [subprojects/groovy-macro-library/src/main/groovy/org/apache/groovy/macrolib/MacroLibGroovyMethods.java](subprojects/groovy-macro-library/src/main/groovy/org/apache/groovy/macrolib/MacroLibGroovyMethods.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ASTFinder.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ASTFinder.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ASTMatcher.groovy](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ASTMatcher.groovy)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ASTNodePredicate.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ASTNodePredicate.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ContextualClassCodeVisitor.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ContextualClassCodeVisitor.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/MatcherUtils.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/MatcherUtils.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/MatchingConstraints.groovy](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/MatchingConstraints.groovy)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/NodeComparator.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/NodeComparator.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/TreeContext.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/TreeContext.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/TreeContextAction.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/TreeContextAction.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/internal/AnyTokenMatch.groovy](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/internal/AnyTokenMatch.groovy)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/internal/ConstraintPredicate.groovy](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/internal/ConstraintPredicate.groovy)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/internal/MatchingConstraintsBuilder.groovy](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/internal/MatchingConstraintsBuilder.groovy)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/methods/MacroGroovyMethods.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/methods/MacroGroovyMethods.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/Macro.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/Macro.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/MacroBuilder.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/MacroBuilder.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/MacroContext.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/MacroContext.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/MacroStub.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/MacroStub.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroCallTransformingVisitor.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroCallTransformingVisitor.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroClass.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroClass.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroClassTransformation.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroClassTransformation.java)
- [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroTransformation.java](subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroTransformation.java)
- [subprojects/groovy-macro/src/test/groovy/org/codehaus/groovy/macro/ExampleMacroMethods.java](subprojects/groovy-macro/src/test/groovy/org/codehaus/groovy/macro/ExampleMacroMethods.java)
- [subprojects/groovy-macro/src/test/groovy/org/codehaus/groovy/macro/MacroTest.groovy](subprojects/groovy-macro/src/test/groovy/org/codehaus/groovy/macro/MacroTest.groovy)
- [subprojects/groovy-macro/src/test/groovy/org/codehaus/groovy/macro/matcher/ASTMatcherTest.groovy](subprojects/groovy-macro/src/test/groovy/org/codehaus/groovy/macro/matcher/ASTMatcherTest.groovy)

</details>



The Groovy Macro System provides a mechanism for compile-time AST (Abstract Syntax Tree) manipulation, allowing developers to generate and match AST nodes using a syntax that closely resembles standard Groovy code. It simplifies the creation of custom AST transformations by abstracting the complexities of manual `ASTNode` construction and pattern matching.

## Core Macro Mechanism

The system revolves around the `macro()` method, which allows capturing code blocks as AST nodes at compile time. This is implemented via a combination of extension methods and AST transformations.

### Macro Expansion Process

When the compiler encounters a macro call, it is intercepted and transformed into a call to `MacroBuilder`.

1.  **Detection**: The `MacroCallTransformingVisitor` identifies method calls annotated with `@Macro` [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/Macro.java:35-35]().
2.  **Transformation**: The original call is replaced with a call to `MacroStub.INSTANCE.macroMethod` [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroCallTransformingVisitor.java:48-49]().
3.  **Expansion**: At runtime (during the compilation of the code using the macro), the `MacroBuilder` uses `AstBuilder` to parse the source string of the macro body back into AST nodes [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/MacroBuilder.java:113-113]().

### The macro() Method

The `macro()` method is defined in `MacroGroovyMethods` [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/methods/MacroGroovyMethods.java:89-89](). It supports several signatures:
*   `macro(Closure cl)`: Basic AST capture.
*   `macro(boolean asIs, Closure cl)`: If `asIs` is true, it preserves the `BlockStatement` of the closure instead of returning the expression inside [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/methods/MacroGroovyMethods.java:127-129]().
*   `macro(CompilePhase phase, Closure cl)`: Specifies the compilation phase at which the AST should be captured [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/methods/MacroGroovyMethods.java:153-155]().

### Value Substitution ($v)

Inside a macro block, the `$v{...}` syntax allows for "unquoting" or substituting existing AST nodes into the macro-generated tree [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/methods/MacroGroovyMethods.java:63-63](). The `MacroBuilder` performs these substitutions by iterating through the context and replacing `MethodCallExpression` nodes named `$v` with the provided expressions [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/MacroBuilder.java:145-154]().

### Macro System Data Flow

The following diagram illustrates how a macro call in source code is processed by the compiler and expanded into AST nodes.

**Macro Expansion Flow**
```mermaid
graph TD
    subgraph "Compilation Phase: CONVERSION"
        Source["Source Code with macro{...}"] --> MCTVisitor["MacroCallTransformingVisitor"]
        MCTVisitor -->|findMacroMethods| Cache["MacroMethodsCache"]
        MCTVisitor -->|Transform| StubCall["MacroStub.macroMethod()"]
    end

    subgraph "Macro Execution"
        StubCall -->|Invoke| MGMethods["MacroGroovyMethods.macro()"]
        MGMethods -->|Build Substitutions| Substitutions["List of Closure<Expression>"]
        MGMethods -->|Call| MBuilder["MacroBuilder.INSTANCE.macro()"]
        MBuilder -->|Parse Source| ABuilder["AstBuilder.buildFromString()"]
        ABuilder -->|Raw AST| SubProc["performSubstitutions()"]
        Substitutions --> SubProc
        SubProc --> Result["Final ASTNode"]
    end
```
Sources: [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroCallTransformingVisitor.java:53-128](), [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/runtime/MacroBuilder.java:104-133](), [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/methods/MacroGroovyMethods.java:101-129]()

## MacroClass

`@MacroClass` is a specialized transformation that allows creating `ClassNode` instances using a class-like syntax [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroClassTransformation.java:56-56]().

*   **Implementation**: It uses `MacroClassTransformation` which acts during the `CONVERSION` phase [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroClassTransformation.java:55-55]().
*   **Behavior**: It converts an anonymous inner class definition into a `MacroBuilder` call that returns a `ClassNode` [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroClassTransformation.java:135-143]().
*   **Source Conversion**: The transformation extracts the source code of the inner class and strips the surrounding braces to pass the body to the builder [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroClassTransformation.java:161-166]().

Sources: [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/transform/MacroClassTransformation.java:112-167]()

## AST Matching and Pattern Matching

The `ASTMatcher` class provides a powerful way to compare AST nodes against patterns, supporting wildcards and constraints.

### ASTMatcher Components

| Class | Role |
| :--- | :--- |
| `ASTMatcher` | The main entry point for matching. Extends `ContextualClassCodeVisitor` [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ASTMatcher.groovy:82-82](). |
| `TreeContext` | Maintains the state of the traversal, including parent nodes and user data [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/TreeContext.java:40-40](). |
| `MatchingConstraints` | Defines placeholders and predicates that modify matching behavior [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/MatchingConstraints.groovy:34-34](). |
| `MatchingConstraintsBuilder` | DSL for creating constraints, such as defining `placeholder` or `varargPlaceholder` [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/internal/MatchingConstraintsBuilder.groovy:30-30](). |

### Matching Logic

Matching is performed by calling `ASTMatcher.matches(node, pattern)` [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ASTMatcher.groovy:107-107]().
*   **Wildcards**: The underscore `_` acts as a wildcard that matches any name or value [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ASTMatcher.groovy:87-87]().
*   **Placeholders**: Specific variable names can be designated as placeholders in `MatchingConstraints`. When the matcher encounters these, it treats them as successful matches for any node of that type [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/internal/MatchingConstraintsBuilder.groovy:87-90]().
*   **Varargs**: `varargPlaceholder` allows a single pattern element to match multiple arguments in a method call [subprojects/groovy-macro/src/test/groovy/org/codehaus/groovy/macro/matcher/ASTMatcherTest.groovy:92-101]().

### ASTMatcher Architecture

This diagram shows the relationship between the matcher classes and the AST entities they process.

**ASTMatcher Entity Map**
```mermaid
graph LR
    subgraph "Logic Layer"
        AM["ASTMatcher"]
        AF["ASTFinder"]
    end

    subgraph "Context & Constraints"
        TC["TreeContext"]
        MC["MatchingConstraints"]
        MCB["MatchingConstraintsBuilder"]
    end

    subgraph "Groovy AST Entities"
        Node["ASTNode"]
        Expr["Expression"]
        Stmt["Statement"]
    end

    AM -->|uses| TC
    AM -->|evaluates| MC
    MCB -->|produces| MC
    AF -->|visits| Node
    Node --> Expr
    Node --> Stmt
    AM -->|matches| Node
```
Sources: [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/ASTMatcher.groovy:82-117](), [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/TreeContext.java:45-51](), [subprojects/groovy-macro/src/main/groovy/org/codehaus/groovy/macro/matcher/internal/MatchingConstraintsBuilder.groovy:57-69]()

## Macro Library Utilities

The `MacroLibGroovyMethods` class provides pre-built macros for common tasks, primarily focused on debugging and string expansion.

*   **SV (Source Value)**: Generates a `GStringExpression` where each expression is labeled with its source text (e.g., `SV(a, b)` becomes `"a=$a, b=$b"`) [subprojects/groovy-macro-library/src/main/groovy/org/apache/groovy/macrolib/MacroLibGroovyMethods.java:75-78]().
*   **SVI (Source Value Inspected)**: Similar to `SV`, but calls `.inspect()` on each value [subprojects/groovy-macro-library/src/main/groovy/org/apache/groovy/macrolib/MacroLibGroovyMethods.java:98-103]().
*   **SVD (Source Value Dumped)**: Calls `.dump()` on each value [subprojects/groovy-macro-library/src/main/groovy/org/apache/groovy/macrolib/MacroLibGroovyMethods.java:123-128]().
*   **NV (Named Value)**: Wraps an expression in a `NamedValue` object, capturing both the name (source text) and the value [subprojects/groovy-macro-library/src/main/groovy/org/apache/groovy/macrolib/MacroLibGroovyMethods.java:155-158]().

These methods are implemented as `@Macro` methods, meaning they operate on the `Expression` nodes during compilation to produce the expanded `GStringExpression` or `ConstructorCallExpression` [subprojects/groovy-macro-library/src/main/groovy/org/apache/groovy/macrolib/MacroLibGroovyMethods.java:76-77]().

Sources: [subprojects/groovy-macro-library/src/main/groovy/org/apache/groovy/macrolib/MacroLibGroovyMethods.java:62-173]()

---

# Page: Standard Library Modules

# Standard Library Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/codehaus/groovy/runtime/GroovyCategorySupport.java](src/main/java/org/codehaus/groovy/runtime/GroovyCategorySupport.java)
- [subprojects/groovy-ant/build.gradle](subprojects/groovy-ant/build.gradle)
- [subprojects/groovy-astbuilder/build.gradle](subprojects/groovy-astbuilder/build.gradle)
- [subprojects/groovy-cli-commons/build.gradle](subprojects/groovy-cli-commons/build.gradle)
- [subprojects/groovy-cli-picocli/build.gradle](subprojects/groovy-cli-picocli/build.gradle)
- [subprojects/groovy-console/build.gradle](subprojects/groovy-console/build.gradle)
- [subprojects/groovy-contracts/build.gradle](subprojects/groovy-contracts/build.gradle)
- [subprojects/groovy-docgenerator/build.gradle](subprojects/groovy-docgenerator/build.gradle)
- [subprojects/groovy-groovydoc/build.gradle](subprojects/groovy-groovydoc/build.gradle)
- [subprojects/groovy-groovysh/build.gradle](subprojects/groovy-groovysh/build.gradle)
- [subprojects/groovy-jmx/build.gradle](subprojects/groovy-jmx/build.gradle)
- [subprojects/groovy-json/build.gradle](subprojects/groovy-json/build.gradle)
- [subprojects/groovy-jsr223/build.gradle](subprojects/groovy-jsr223/build.gradle)
- [subprojects/groovy-nio/build.gradle](subprojects/groovy-nio/build.gradle)
- [subprojects/groovy-servlet/build.gradle](subprojects/groovy-servlet/build.gradle)
- [subprojects/groovy-sql/build.gradle](subprojects/groovy-sql/build.gradle)
- [subprojects/groovy-sql/src/main/java/groovy/sql/snippet-files/QuickStart.groovy](subprojects/groovy-sql/src/main/java/groovy/sql/snippet-files/QuickStart.groovy)
- [subprojects/groovy-swing/build.gradle](subprojects/groovy-swing/build.gradle)
- [subprojects/groovy-templates/build.gradle](subprojects/groovy-templates/build.gradle)
- [subprojects/groovy-test/build.gradle](subprojects/groovy-test/build.gradle)
- [subprojects/groovy-testng/build.gradle](subprojects/groovy-testng/build.gradle)
- [subprojects/groovy-typecheckers/build.gradle](subprojects/groovy-typecheckers/build.gradle)
- [subprojects/groovy-xml/build.gradle](subprojects/groovy-xml/build.gradle)
- [subprojects/groovy-xml/src/main/java/groovy/xml/DOMBuilder.java](subprojects/groovy-xml/src/main/java/groovy/xml/DOMBuilder.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilder.java](subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilder.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilderHelper.java](subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilderHelper.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/SerializeOptions.java](subprojects/groovy-xml/src/main/java/groovy/xml/SerializeOptions.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/XmlParser.java](subprojects/groovy-xml/src/main/java/groovy/xml/XmlParser.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java](subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/XmlUtil.java](subprojects/groovy-xml/src/main/java/groovy/xml/XmlUtil.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java](subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java)
- [subprojects/groovy-xml/src/main/java/org/apache/groovy/xml/tools/DomToGroovy.java](subprojects/groovy-xml/src/main/java/org/apache/groovy/xml/tools/DomToGroovy.java)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/BuilderTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/BuilderTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/GpathSyntaxTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/GpathSyntaxTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/MarkupBuilderIllegalCharactersSpec.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/MarkupBuilderIllegalCharactersSpec.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/MixedMarkupTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/MixedMarkupTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/TraversalTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/TraversalTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlSecurityTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlSecurityTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/dom/DOMCategoryTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/dom/DOMCategoryTest.groovy)

</details>



The Groovy standard library is organized into a modular architecture where specific functionalities (JSON, XML, SQL, etc.) are isolated into subprojects. This design allows users to include only the necessary components in their runtime environment, reducing the footprint of the application. These modules leverage Groovy's dynamic and static features to provide idiomatic APIs, such as builders for generation and "slurpers" for parsing.

### Modular Architecture

Groovy's build system defines these modules as separate Gradle subprojects [subprojects/groovy-json/build.gradle:19-21](). Most modules depend on the `rootProject` (the Groovy core) to utilize fundamental types like `Closure`, `Writable`, and `GroovyObjectSupport` [subprojects/groovy-sql/build.gradle:24-24](), [subprojects/groovy-templates/build.gradle:24-24]().

#### Module Relationships and Dependencies
The following diagram illustrates how standard library modules relate to the core and to each other.

**Standard Library Dependency Map**
```mermaid
graph TD
    subgraph "Core Space"
        CORE["groovy-core (rootProject)"]
    end

    subgraph "Data Format Modules"
        JSON["groovy-json"]
        XML["groovy-xml"]
        DATA_OTHER["groovy-yaml / groovy-toml / groovy-csv"]
    end

    subgraph "Infrastructure Modules"
        SQL["groovy-sql"]
        TEMPLATES["groovy-templates"]
        SERVLET["groovy-servlet"]
        NIO["groovy-nio"]
    end

    JSON --> CORE
    XML --> CORE
    SQL --> CORE
    TEMPLATES --> XML
    SERVLET --> XML
    SERVLET --> TEMPLATES
    NIO --> CORE
```
**Sources:** [subprojects/groovy-json/build.gradle:24-24](), [subprojects/groovy-xml/build.gradle:24-24](), [subprojects/groovy-templates/build.gradle:25-25](), [subprojects/groovy-servlet/build.gradle:31-34](), [subprojects/groovy-sql/build.gradle:24-24]().

---

### JSON Support (groovy-json)
The `groovy-json` module provides high-performance JSON parsing and generation. It features `JsonSlurper` for converting JSON strings into Groovy object maps and `JsonBuilder` for creating JSON using a DSL.
*   **Key Entities:** `JsonSlurper`, `JsonBuilder`, `JsonOutput`.
*   **Details:** For details, see [JSON Support (groovy-json)](#7.1).

**Sources:** [subprojects/groovy-json/build.gradle:24-24]().

### XML Support (groovy-xml)
The `groovy-xml` module enables processing of XML documents. It includes `XmlSlurper` for lazy GPath-based navigation and `XmlParser` for eager DOM-like tree processing. Writing XML is handled via `MarkupBuilder`.
*   **Key Entities:** `XmlSlurper` [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java:114-114](), `MarkupBuilder`, `DOMCategory`.
*   **Details:** For details, see [XML Support (groovy-xml)](#7.2).

**Sources:** [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java:55-113](), [subprojects/groovy-xml/build.gradle:54-58]().

### SQL Support (groovy-sql)
The `groovy-sql` module provides a higher-level abstraction over JDBC. The primary entry point is the `Sql` class, which simplifies resource management and provides closure-based iteration over result sets.
*   **Key Entities:** `groovy.sql.Sql`, `DataSet`, `GroovyRowResult`.
*   **Details:** For details, see [SQL Support (groovy-sql)](#7.3).

**Sources:** [subprojects/groovy-sql/build.gradle:48-52](), [subprojects/groovy-sql/src/main/java/groovy/sql/snippet-files/QuickStart.groovy:1-5]().

### Template Engines (groovy-templates)
Groovy provides several template engines for generating text-based formats (HTML, source code, etc.). These range from simple `GString` based templates to the `MarkupTemplateEngine`, which supports static type checking and high-performance rendering.
*   **Key Entities:** `SimpleTemplateEngine`, `MarkupTemplateEngine`, `Template`.
*   **Details:** For details, see [Template Engines (groovy-templates)](#7.4).

**Sources:** [subprojects/groovy-templates/build.gradle:24-25](), [subprojects/groovy-servlet/build.gradle:34-34]().

### Data Format Modules (YAML, TOML, CSV)
Beyond JSON and XML, Groovy supports modern data formats through dedicated modules. These follow the "Slurper/Builder" pattern consistent with the rest of the library.
*   **Key Entities:** `YamlSlurper`, `TomlBuilder`, `CsvSlurper`.
*   **Details:** For details, see [Data Format Modules (YAML, TOML, CSV)](#7.5).

**Sources:** [subprojects/groovy-groovysh/build.gradle:37-38]().

---

### Module Implementation Pattern

Most standard library modules extend the Groovy runtime via **Extension Modules**. This allows the library to add methods to existing classes (like `java.nio.file.Path` or `java.sql.ResultSet`) without modifying their source.

**Extension Registration Logic**
```mermaid
classDiagram
    class "ExtensionModule" {
        +String moduleName
        +String moduleVersion
        +List extensionClasses
    }
    class "SqlExtensions" {
        <<Extension>>
        +execute(Connection, String)
        +eachRow(DataSource, String, Closure)
    }
    class "NioExtensions" {
        <<Extension>>
        +size(Path)
        +eachLine(Path, Closure)
    }
    class "XmlExtensions" {
        <<Extension>>
        +serialize(Element)
    }

    ExtensionModule <|-- "groovy-sql"
    ExtensionModule <|-- "groovy-nio"
    ExtensionModule <|-- "groovy-xml"

    "groovy-sql" ..> "SqlExtensions" : registers
    "groovy-nio" ..> "NioExtensions" : registers
    "groovy-xml" ..> "XmlExtensions" : registers
```
**Sources:** [subprojects/groovy-sql/build.gradle:49-51](), [subprojects/groovy-nio/build.gradle:33-35](), [subprojects/groovy-xml/build.gradle:55-57]().

### Other Notable Modules
*   **groovy-ant:** Integration with Apache Ant, providing the `AntBuilder` for executing Ant tasks within scripts [subprojects/groovy-ant/build.gradle:38-40]().
*   **groovy-swing:** DSL for building Java Swing GUIs using `SwingBuilder` [subprojects/groovy-console/build.gradle:25-25]().
*   **groovy-servlet:** Utilities for writing web servlets using Groovy, including `TemplateServlet` [subprojects/groovy-servlet/build.gradle:34-34]().
*   **groovy-nio:** Extension methods for Java's NIO.2 Path API [subprojects/groovy-nio/build.gradle:34-34]().

**Sources:** [subprojects/groovy-ant/build.gradle:37-50](), [subprojects/groovy-console/build.gradle:25-25](), [subprojects/groovy-servlet/build.gradle:26-34](), [subprojects/groovy-nio/build.gradle:24-36]().

---

# Page: JSON Support (groovy-json)

# JSON Support (groovy-json)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/groovy/bugs/BadLineNumberOnExceptionBugTest.groovy](src/test/groovy/bugs/BadLineNumberOnExceptionBugTest.groovy)
- [subprojects/groovy-json/src/main/java/groovy/json/DefaultJsonGenerator.java](subprojects/groovy-json/src/main/java/groovy/json/DefaultJsonGenerator.java)
- [subprojects/groovy-json/src/main/java/groovy/json/JsonBuilder.java](subprojects/groovy-json/src/main/java/groovy/json/JsonBuilder.java)
- [subprojects/groovy-json/src/main/java/groovy/json/JsonDelegate.java](subprojects/groovy-json/src/main/java/groovy/json/JsonDelegate.java)
- [subprojects/groovy-json/src/main/java/groovy/json/JsonException.java](subprojects/groovy-json/src/main/java/groovy/json/JsonException.java)
- [subprojects/groovy-json/src/main/java/groovy/json/JsonGenerator.java](subprojects/groovy-json/src/main/java/groovy/json/JsonGenerator.java)
- [subprojects/groovy-json/src/main/java/groovy/json/JsonOutput.java](subprojects/groovy-json/src/main/java/groovy/json/JsonOutput.java)
- [subprojects/groovy-json/src/main/java/groovy/json/JsonSlurper.java](subprojects/groovy-json/src/main/java/groovy/json/JsonSlurper.java)
- [subprojects/groovy-json/src/main/java/groovy/json/JsonSlurperClassic.java](subprojects/groovy-json/src/main/java/groovy/json/JsonSlurperClassic.java)
- [subprojects/groovy-json/src/main/java/groovy/json/JsonTokenType.java](subprojects/groovy-json/src/main/java/groovy/json/JsonTokenType.java)
- [subprojects/groovy-json/src/main/java/groovy/json/StreamingJsonBuilder.java](subprojects/groovy-json/src/main/java/groovy/json/StreamingJsonBuilder.java)
- [subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/BaseJsonParser.java](subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/BaseJsonParser.java)
- [subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/JsonFastParser.java](subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/JsonFastParser.java)
- [subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/JsonParserCharArray.java](subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/JsonParserCharArray.java)
- [subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/JsonParserLax.java](subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/JsonParserLax.java)
- [subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/JsonParserUsingCharacterSource.java](subprojects/groovy-json/src/main/java/org/apache/groovy/json/internal/JsonParserUsingCharacterSource.java)
- [subprojects/groovy-json/src/spec/doc/json-userguide.adoc](subprojects/groovy-json/src/spec/doc/json-userguide.adoc)
- [subprojects/groovy-json/src/spec/test/json/JsonBuilderTest.groovy](subprojects/groovy-json/src/spec/test/json/JsonBuilderTest.groovy)
- [subprojects/groovy-json/src/spec/test/json/JsonTest.groovy](subprojects/groovy-json/src/spec/test/json/JsonTest.groovy)
- [subprojects/groovy-json/src/spec/test/json/StreamingJsonBuilderTest.groovy](subprojects/groovy-json/src/spec/test/json/StreamingJsonBuilderTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/CharBufTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/CharBufTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/CustomJsonGeneratorTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/CustomJsonGeneratorTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/DefaultJsonGeneratorTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/DefaultJsonGeneratorTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/IOTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/IOTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/JsonBuilderTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/JsonBuilderTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/JsonOutputTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/JsonOutputTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperCharSourceTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperCharSourceTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperIndexOverlayTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperIndexOverlayTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperLaxTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperLaxTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperNestingDepthTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperNestingDepthTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperStackOverflowTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperStackOverflowTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperTest.groovy)
- [subprojects/groovy-json/src/test/groovy/groovy/json/StreamingJsonBuilderTest.groovy](subprojects/groovy-json/src/test/groovy/groovy/json/StreamingJsonBuilderTest.groovy)

</details>



The `groovy-json` module provides integrated support for serializing Groovy objects into JSON and parsing JSON text into Groovy data structures. It resides in the `groovy.json` package and includes high-performance parsers, flexible builders for generation, and a customization API for fine-grained control over output formatting.

## Data Flow Overview

The following diagram illustrates the relationship between JSON text and Groovy entities through the core classes of the `groovy-json` module.

**JSON Processing Data Flow**
```mermaid
graph LR
    subgraph "JSON Space (Text/Stream)"
        JSON_TEXT["JSON String/Reader"]
    end

    subgraph "groovy-json Entities"
        SLURPER["JsonSlurper"]
        OUTPUT["JsonOutput"]
        BUILDER["JsonBuilder / StreamingJsonBuilder"]
        GEN["JsonGenerator / DefaultJsonGenerator"]
    end

    subgraph "Groovy Object Space"
        MAP["java.util.Map (LinkedHashMap)"]
        LIST["java.util.List (ArrayList)"]
        POJO["POGOs / Expando"]
        PRIM["Primitives / Dates / UUIDs"]
    end

    JSON_TEXT -- "parse()" --> SLURPER
    SLURPER -- "returns" --> MAP
    SLURPER -- "returns" --> LIST
    
    MAP -- "toJson()" --> OUTPUT
    POJO -- "toJson()" --> OUTPUT
    OUTPUT -- "produces" --> JSON_TEXT
    
    BUILDER -- "uses" --> GEN
    GEN -- "produces" --> JSON_TEXT
    POJO -- "input to" --> BUILDER
```
Sources: [subprojects/groovy-json/src/spec/doc/json-userguide.adoc:30-42](), [subprojects/groovy-json/src/main/java/groovy/json/JsonSlurper.java:44-56](), [subprojects/groovy-json/src/main/java/groovy/json/JsonOutput.java:159-170]()

---

## Parsing with JsonSlurper

`JsonSlurper` is the primary entry point for parsing. It converts JSON into standard Java/Groovy collections (Maps and Lists) and primitives. It supports several parser implementations tailored for different performance and memory requirements.

### Parser Implementations
`JsonSlurper` delegates to internal implementations based on the `JsonParserType` [subprojects/groovy-json/src/main/java/groovy/json/JsonSlurper.java:100-138]().

| Type | Class | Description |
| :--- | :--- | :--- |
| `CHAR_BUFFER` | `JsonParserCharArray` | **Default**. Operates on character arrays by copying sub-arrays ("chopping") [subprojects/groovy-json/src/spec/doc/json-userguide.adoc:116-117](). |
| `INDEX_OVERLAY` | `JsonFastParser` | **Fastest**. Avoids string creation by using pointers (indexes) into the original buffer [subprojects/groovy-json/src/main/java/groovy/json/JsonSlurper.java:64-69](). |
| `LAX` | `JsonParserLax` | Allows non-standard JSON (comments, unquoted keys, single quotes) [subprojects/groovy-json/src/test/groovy/groovy/json/JsonSlurperLaxTest.groovy:88-111](). |
| `CHARACTER_SOURCE` | `JsonParserUsingCharacterSource` | Uses "character windowing" for files larger than 2MB to maintain constant performance [subprojects/groovy-json/src/spec/doc/json-userguide.adoc:131-133](). |

### Configuration Options
*   **Chop/Lazy Chop**: Used with `INDEX_OVERLAY` to manage memory when caching parsed results. `setChop(true)` eagerly copies buffer segments to allow the original large buffer to be GC'd [subprojects/groovy-json/src/main/java/groovy/json/JsonSlurper.java:69-75]().
*   **Max Nesting Depth**: Prevents StackOverflowErrors on malicious payloads. Default is 255 [subprojects/groovy-json/src/main/java/groovy/json/JsonSlurper.java:98-199]().

Sources: [subprojects/groovy-json/src/main/java/groovy/json/JsonSlurper.java:92-138](), [subprojects/groovy-json/src/spec/doc/json-userguide.adoc:113-153]()

---

## JSON Generation

Groovy provides three main ways to generate JSON: `JsonOutput` for simple conversion, `JsonBuilder` for in-memory structure building, and `StreamingJsonBuilder` for memory-efficient writing.

### JsonOutput
`JsonOutput` contains static `toJson` methods. It handles standard types, POGOs, and even `Expando` objects [subprojects/groovy-json/src/test/groovy/groovy/json/JsonOutputTest.groovy:35-38]().
*   **Pretty Printing**: `prettyPrint(String)` reformats a minified JSON string using a `JsonLexer` to identify tokens like `OPEN_CURLY` and `COLON` [subprojects/groovy-json/src/main/java/groovy/json/JsonOutput.java:176-204]().

### Builders
Both builders use a DSL where method names become keys and arguments/closures become values.

*   **JsonBuilder**: Builds a `content` object (Map/List) in memory first [subprojects/groovy-json/src/main/java/groovy/json/JsonBuilder.java:74-121](). This allows programmatically modifying the structure before calling `toString()`.
*   **StreamingJsonBuilder**: Writes directly to a `java.io.Writer` without building an intermediate object [subprojects/groovy-json/src/main/java/groovy/json/StreamingJsonBuilder.java:43-47](). It is significantly more memory-efficient for large payloads.

**Builder Entity Mapping**
```mermaid
graph TD
    subgraph "DSL Layer"
        CLOSURE["Groovy Closure"]
        DSL_CALL["methodMissing / call()"]
    end

    subgraph "Builder Implementation"
        SJB["StreamingJsonBuilder"]
        JB["JsonBuilder"]
        JD["JsonDelegate"]
        SJD["StreamingJsonDelegate"]
    end

    subgraph "Output Target"
        WRITER["java.io.Writer"]
        CONTENT["Object content (Maps/Lists)"]
    end

    CLOSURE -- "delegates to" --> SJD
    SJD -- "writes to" --> WRITER
    SJB -- "manages" --> WRITER

    CLOSURE -- "delegates to" --> JD
    JD -- "populates" --> CONTENT
    JB -- "holds" --> CONTENT
```
Sources: [subprojects/groovy-json/src/main/java/groovy/json/JsonBuilder.java:46-67](), [subprojects/groovy-json/src/main/java/groovy/json/StreamingJsonBuilder.java:49-70](), [subprojects/groovy-json/src/main/java/groovy/json/JsonDelegate.java:211-216]()

---

## Customization with JsonGenerator

The `JsonGenerator` interface allows developers to override default serialization behavior. The `DefaultJsonGenerator` is the standard implementation, configured via `JsonGenerator.Options`.

### Key Customization Features
*   **Converters**: Register a `Converter` to handle specific types (e.g., formatting a `URL` as a specific string) [subprojects/groovy-json/src/main/java/groovy/json/JsonGenerator.java:74-95]().
*   **Exclusions**: Exclude fields by name or by class type [subprojects/groovy-json/src/main/java/groovy/json/DefaultJsonGenerator.java:82-85]().
*   **Null Handling**: `excludeNulls()` prevents keys with null values from appearing in the output [subprojects/groovy-json/src/main/java/groovy/json/DefaultJsonGenerator.java:132-137]().
*   **Date Formatting**: Define a custom `SimpleDateFormat` pattern for `java.util.Date` and `Calendar` [subprojects/groovy-json/src/main/java/groovy/json/JsonGenerator.java:133-138]().

### Implementation Detail: DefaultJsonGenerator
The `DefaultJsonGenerator` uses a `CharBuf` for efficient string accumulation. When `toJson(Object)` is called, it recursively traverses the object graph in `writeObject(Object, CharBuf)`, checking against registered converters and exclusion rules at each step [subprojects/groovy-json/src/main/java/groovy/json/DefaultJsonGenerator.java:113-117]().

Sources: [subprojects/groovy-json/src/main/java/groovy/json/JsonGenerator.java:41-145](), [subprojects/groovy-json/src/main/java/groovy/json/DefaultJsonGenerator.java:68-107]()

---

# Page: XML Support (groovy-xml)

# XML Support (groovy-xml)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/codehaus/groovy/runtime/GroovyCategorySupport.java](src/main/java/org/codehaus/groovy/runtime/GroovyCategorySupport.java)
- [src/spec/doc/contributors.adoc](src/spec/doc/contributors.adoc)
- [subprojects/groovy-jmx/src/spec/doc/jmx.adoc](subprojects/groovy-jmx/src/spec/doc/jmx.adoc)
- [subprojects/groovy-sql/src/main/java/groovy/sql/snippet-files/QuickStart.groovy](subprojects/groovy-sql/src/main/java/groovy/sql/snippet-files/QuickStart.groovy)
- [subprojects/groovy-templates/src/spec/doc/template-engines.adoc](subprojects/groovy-templates/src/spec/doc/template-engines.adoc)
- [subprojects/groovy-templates/src/spec/test/TemplateEnginesTest.groovy](subprojects/groovy-templates/src/spec/test/TemplateEnginesTest.groovy)
- [subprojects/groovy-xml/src/main/groovy/groovy/xml/Entity.groovy](subprojects/groovy-xml/src/main/groovy/groovy/xml/Entity.groovy)
- [subprojects/groovy-xml/src/main/groovy/groovy/xml/StaxBuilder.groovy](subprojects/groovy-xml/src/main/groovy/groovy/xml/StaxBuilder.groovy)
- [subprojects/groovy-xml/src/main/groovy/groovy/xml/StreamingDOMBuilder.groovy](subprojects/groovy-xml/src/main/groovy/groovy/xml/StreamingDOMBuilder.groovy)
- [subprojects/groovy-xml/src/main/groovy/groovy/xml/StreamingMarkupBuilder.groovy](subprojects/groovy-xml/src/main/groovy/groovy/xml/StreamingMarkupBuilder.groovy)
- [subprojects/groovy-xml/src/main/groovy/groovy/xml/StreamingSAXBuilder.groovy](subprojects/groovy-xml/src/main/groovy/groovy/xml/StreamingSAXBuilder.groovy)
- [subprojects/groovy-xml/src/main/groovy/groovy/xml/streamingmarkupsupport/AbstractStreamingBuilder.groovy](subprojects/groovy-xml/src/main/groovy/groovy/xml/streamingmarkupsupport/AbstractStreamingBuilder.groovy)
- [subprojects/groovy-xml/src/main/java/groovy/xml/DOMBuilder.java](subprojects/groovy-xml/src/main/java/groovy/xml/DOMBuilder.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/FactorySupport.java](subprojects/groovy-xml/src/main/java/groovy/xml/FactorySupport.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilder.java](subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilder.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilderHelper.java](subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilderHelper.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/SerializeOptions.java](subprojects/groovy-xml/src/main/java/groovy/xml/SerializeOptions.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/XmlParser.java](subprojects/groovy-xml/src/main/java/groovy/xml/XmlParser.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java](subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/XmlUtil.java](subprojects/groovy-xml/src/main/java/groovy/xml/XmlUtil.java)
- [subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java](subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java)
- [subprojects/groovy-xml/src/main/java/org/apache/groovy/xml/tools/DomToGroovy.java](subprojects/groovy-xml/src/main/java/org/apache/groovy/xml/tools/DomToGroovy.java)
- [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc](subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc)
- [subprojects/groovy-xml/src/spec/test/DOMBuilderTest.groovy](subprojects/groovy-xml/src/spec/test/DOMBuilderTest.groovy)
- [subprojects/groovy-xml/src/spec/test/SaxBuilderTest.groovy](subprojects/groovy-xml/src/spec/test/SaxBuilderTest.groovy)
- [subprojects/groovy-xml/src/spec/test/StaxBuilderTest.groovy](subprojects/groovy-xml/src/spec/test/StaxBuilderTest.groovy)
- [subprojects/groovy-xml/src/spec/test/UserGuideDOMCategoryTest.groovy](subprojects/groovy-xml/src/spec/test/UserGuideDOMCategoryTest.groovy)
- [subprojects/groovy-xml/src/spec/test/UserGuideMarkupBuilderTest.groovy](subprojects/groovy-xml/src/spec/test/UserGuideMarkupBuilderTest.groovy)
- [subprojects/groovy-xml/src/spec/test/UserGuideStreamingMarkupBuilderTest.groovy](subprojects/groovy-xml/src/spec/test/UserGuideStreamingMarkupBuilderTest.groovy)
- [subprojects/groovy-xml/src/spec/test/UserGuideXmlParserTest.groovy](subprojects/groovy-xml/src/spec/test/UserGuideXmlParserTest.groovy)
- [subprojects/groovy-xml/src/spec/test/UserGuideXmlSlurperTest.groovy](subprojects/groovy-xml/src/spec/test/UserGuideXmlSlurperTest.groovy)
- [subprojects/groovy-xml/src/spec/test/UserGuideXmlUtilTest.groovy](subprojects/groovy-xml/src/spec/test/UserGuideXmlUtilTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/BuilderTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/BuilderTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/FactorySupportTest.java](subprojects/groovy-xml/src/test/groovy/groovy/xml/FactorySupportTest.java)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/GpathSyntaxTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/GpathSyntaxTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/MarkupBuilderIllegalCharactersSpec.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/MarkupBuilderIllegalCharactersSpec.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/MixedMarkupTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/MixedMarkupTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/NavigationXmlTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/NavigationXmlTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/SafeNumberXmlParserTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/SafeNumberXmlParserTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/SafeNumberXmlSlurperTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/SafeNumberXmlSlurperTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/StaxBuilderTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/StaxBuilderTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/StreamingMarkupBuilderTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/StreamingMarkupBuilderTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/StreamingSAXBuilderTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/StreamingSAXBuilderTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/TraversalTestSupport.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/TraversalTestSupport.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/UseMarkupWithWriterScript.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/UseMarkupWithWriterScript.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlJavadocAssertionTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlJavadocAssertionTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlNodePrinterTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlNodePrinterTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlParserTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlParserTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlSecurityTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/XmlSecurityTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/benchmark/BuilderPerfTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/benchmark/BuilderPerfTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/dom/DOMCategoryTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/dom/DOMCategoryTest.groovy)
- [subprojects/groovy-xml/src/test/groovy/groovy/xml/dom/DOMTest.groovy](subprojects/groovy-xml/src/test/groovy/groovy/xml/dom/DOMTest.groovy)

</details>



The `groovy-xml` module provides a set of high-level abstractions for reading, navigating, and writing XML documents. It simplifies the verbose Java SAX and DOM APIs through the use of **GPath** expressions, builders, and categories.

## Reading XML: XmlSlurper and XmlParser

Groovy provides two primary classes for parsing XML, both of which are based on the SAX (Simple API for XML) standard to maintain a low memory footprint [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc:63-63]().

### XmlSlurper
`XmlSlurper` is designed for **lazy evaluation** and efficient memory usage [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java:109-111](). It returns a `GPathResult` object, which evaluates path expressions on-demand [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc:68-71]().

*   **Best Use Case**: Reading specific nodes from large documents or transforming a document into another format [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc:79-81]().
*   **Data Flow**: It implements `org.xml.sax.helpers.DefaultHandler` [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java:114-114](). As it receives SAX events, it builds a lightweight internal `Node` structure used for navigation [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java:116-117]().

### XmlParser
`XmlParser` performs **eager parsing**, building a complete tree of `groovy.util.Node` objects in memory before returning [subprojects/groovy-xml/src/main/java/groovy/xml/XmlParser.java:60-61]().

*   **Best Use Case**: Scenarios where you need to update and read the XML structure simultaneously [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc:82-83]().
*   **Data Flow**: It implements `org.xml.sax.ContentHandler` [subprojects/groovy-xml/src/main/java/groovy/xml/XmlParser.java:74-74](). It uses an internal `stack` of `Node` objects to track the current element during the SAX stream [subprojects/groovy-xml/src/main/java/groovy/xml/XmlParser.java:77-80]().

### Configuration Comparison
Both parsers support named parameters for security and behavior configuration [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc:99-113]().

| Option | Description | Default |
| :--- | :--- | :--- |
| `namespaceAware` | Enable XML namespace handling | `true` |
| `validating` | Validate against DTD | `false` |
| `allowDocTypeDeclaration` | Allow DOCTYPE (Security risk) | `false` |
| `keepIgnorableWhitespace` | Preserve whitespace between elements | `false` |

**Sources:** [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java:114-123](), [subprojects/groovy-xml/src/main/java/groovy/xml/XmlParser.java:74-87](), [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc:29-136]()

## GPath Navigation

GPath is a path expression language integrated into Groovy that allows for identifying parts of nested structured data, similar to XPath [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc:183-189]().

### Navigation Syntax
*   **Child Access**: `root.child` retrieves child elements [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc:196-196]().
*   **Attribute Access**: `@attrName` or `['@attrName']` retrieves attribute values [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc:200-205]().
*   **Depth-First**: The `**` operator (or `.depthFirst()`) searches the entire tree [subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java:138-140]().
*   **Breadth-First**: The `*` operator (or `.breadthFirst()`) searches immediate children [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc:93-94]().

**Sources:** [subprojects/groovy-xml/src/spec/doc/xml-userguide.adoc:181-210](), [subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java:134-145]()

## Writing XML: Builders

Groovy provides several builders to generate XML markup programmatically using a Domain Specific Language (DSL).

### MarkupBuilder
`MarkupBuilder` is the standard tool for generating pretty-printed XML or HTML [subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilder.java:41-43](). It writes directly to a `PrintWriter`, `Writer`, or `IndentPrinter` [subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilder.java:145-181]().

### StreamingMarkupBuilder
Unlike `MarkupBuilder`, `StreamingMarkupBuilder` is designed for high performance and complex namespace handling [subprojects/groovy-xml/src/main/groovy/groovy/xml/StreamingMarkupBuilder.groovy:25-27](). It uses a `bind` method to return a `Writable` object [subprojects/groovy-xml/src/main/groovy/groovy/xml/StreamingMarkupBuilder.groovy:30-37]().

### StaxBuilder
`StaxBuilder` leverages the Java StAX (Streaming API for XML) `XMLStreamWriter` to emit XML events, providing an efficient bridge between Groovy DSLs and standard Java streaming infrastructure [subprojects/groovy-xml/src/main/groovy/groovy/xml/StaxBuilder.groovy:22-29]().

### Writing Logic Diagram
The following diagram illustrates the relationship between the Builder DSL and the underlying output mechanisms.

**Title: XML Writing Architecture**
```mermaid
graph TD
    "DSL_Closure"["User DSL Closure"] --> "MarkupBuilder"["groovy.xml.MarkupBuilder"]
    "DSL_Closure" --> "StreamingMarkupBuilder"["groovy.xml.StreamingMarkupBuilder"]
    "DSL_Closure" --> "StaxBuilder"["groovy.xml.StaxBuilder"]

    "MarkupBuilder" --> "IndentPrinter"["groovy.util.IndentPrinter"]
    "IndentPrinter" --> "Writer"["java.io.Writer"]

    "StreamingMarkupBuilder" --> "StreamingMarkupWriter"["groovy.xml.streamingmarkupsupport.StreamingMarkupWriter"]
    "StreamingMarkupWriter" --> "Output"["Output Stream / Writer"]

    "StaxBuilder" --> "XMLStreamWriter"["javax.xml.stream.XMLStreamWriter"]
    "XMLStreamWriter" --> "StAX_Output"["StAX Event Stream"]
```
**Sources:** [subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilder.java:72-181](), [subprojects/groovy-xml/src/main/groovy/groovy/xml/StreamingMarkupBuilder.groovy:25-56](), [subprojects/groovy-xml/src/main/groovy/groovy/xml/StaxBuilder.groovy:42-55]()

## DOMCategory and DOMBuilder

For developers working with standard W3C DOM objects (`org.w3c.dom.Node`, `Element`), Groovy provides `DOMCategory` to enable GPath-style navigation on those native Java objects [subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java:47-50]().

### DOMCategory Mapping
When used within a `use(DOMCategory)` block, standard DOM classes are enhanced with the following logic:

| Groovy Operation | DOM Mapping | Implementation |
| :--- | :--- | :--- |
| `element.name` | `element.getTagName()` | `xgetAt(Element, String)` [subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java:134-145]() |
| `element.'@attr'` | `element.getAttribute("attr")` | `xgetAt(Element, String)` [subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java:141-143]() |
| `element.'..'` | `element.getParentNode()` | `parent(Element)` [subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java:135-137]() |
| `element.'**'` | Recursive traversal | `depthFirst(Element)` [subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java:138-140]() |

### Code Entity Association
This diagram maps the high-level Groovy concepts to the specific implementation classes in the `groovy-xml` module.

**Title: XML Module Entity Mapping**
```mermaid
graph LR
    subgraph "Parsing Entities"
        "XmlSlurper_Class"["groovy.xml.XmlSlurper"] -- returns --> "GPathResult_Class"["groovy.xml.slurpersupport.GPathResult"]
        "XmlParser_Class"["groovy.xml.XmlParser"] -- returns --> "Node_Class"["groovy.util.Node"]
    end

    subgraph "Writing Entities"
        "MarkupBuilder_Class"["groovy.xml.MarkupBuilder"] -- uses --> "IndentPrinter_Class"["groovy.util.IndentPrinter"]
        "StreamingMarkupBuilder_Class"["groovy.xml.StreamingMarkupBuilder"] -- uses --> "StreamingMarkupWriter_Class"["groovy.xml.streamingmarkupsupport.StreamingMarkupWriter"]
    end

    subgraph "DOM Support"
        "DOMBuilder_Class"["groovy.xml.DOMBuilder"] -- builds --> "W3C_Document"["org.w3c.dom.Document"]
        "DOMCategory_Class"["groovy.xml.dom.DOMCategory"] -- enhances --> "W3C_Document"
    end
```
**Sources:** [subprojects/groovy-xml/src/main/java/groovy/xml/XmlSlurper.java:114](), [subprojects/groovy-xml/src/main/java/groovy/xml/XmlParser.java:74](), [subprojects/groovy-xml/src/main/java/groovy/xml/MarkupBuilder.java:72](), [subprojects/groovy-xml/src/main/java/groovy/xml/dom/DOMCategory.java:51](), [subprojects/groovy-xml/src/main/java/groovy/xml/DOMBuilder.java:1-50]()

## Utility Methods: XmlUtil

The `XmlUtil` class provides static helper methods for common XML tasks, specifically **serialization** (pretty-printing) and **validation** [subprojects/groovy-xml/src/main/java/groovy/xml/XmlUtil.java:59-63]().

*   **Serialization**: Supports `Element`, `Node`, `GPathResult`, `Writable`, and `String` inputs [subprojects/groovy-xml/src/main/java/groovy/xml/XmlUtil.java:71-200]().
*   **Implementation**: It internally uses `javax.xml.transform.Transformer` to perform the formatting and output [subprojects/groovy-xml/src/main/java/groovy/xml/XmlUtil.java:41-47]().

**Sources:** [subprojects/groovy-xml/src/main/java/groovy/xml/XmlUtil.java:59-200]()

---

# Page: SQL Support (groovy-sql)

# SQL Support (groovy-sql)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/groovy/bugs/Groovy11829.groovy](src/test/groovy/bugs/Groovy11829.groovy)
- [src/test/groovy/bugs/Groovy3871.groovy](src/test/groovy/bugs/Groovy3871.groovy)
- [src/test/groovy/bugs/Groovy6954.groovy](src/test/groovy/bugs/Groovy6954.groovy)
- [src/test/groovy/bugs/Groovy8065.groovy](src/test/groovy/bugs/Groovy8065.groovy)
- [src/test/groovy/groovy/IfPropertyTest.groovy](src/test/groovy/groovy/IfPropertyTest.groovy)
- [subprojects/groovy-sql/src/main/java/groovy/sql/BatchingPreparedStatementWrapper.java](subprojects/groovy-sql/src/main/java/groovy/sql/BatchingPreparedStatementWrapper.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/BatchingStatementWrapper.java](subprojects/groovy-sql/src/main/java/groovy/sql/BatchingStatementWrapper.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/CallResultSet.java](subprojects/groovy-sql/src/main/java/groovy/sql/CallResultSet.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/DataSet.java](subprojects/groovy-sql/src/main/java/groovy/sql/DataSet.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/ExpandedVariable.java](subprojects/groovy-sql/src/main/java/groovy/sql/ExpandedVariable.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/ExtractIndexAndSql.java](subprojects/groovy-sql/src/main/java/groovy/sql/ExtractIndexAndSql.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/GroovyResultSetExtension.java](subprojects/groovy-sql/src/main/java/groovy/sql/GroovyResultSetExtension.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/GroovyResultSetProxy.java](subprojects/groovy-sql/src/main/java/groovy/sql/GroovyResultSetProxy.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/GroovyRowResult.java](subprojects/groovy-sql/src/main/java/groovy/sql/GroovyRowResult.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/InListExpander.java](subprojects/groovy-sql/src/main/java/groovy/sql/InListExpander.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/InListParameter.java](subprojects/groovy-sql/src/main/java/groovy/sql/InListParameter.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/Sql.java](subprojects/groovy-sql/src/main/java/groovy/sql/Sql.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/SqlOrderByVisitor.java](subprojects/groovy-sql/src/main/java/groovy/sql/SqlOrderByVisitor.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/SqlWhereVisitor.java](subprojects/groovy-sql/src/main/java/groovy/sql/SqlWhereVisitor.java)
- [subprojects/groovy-sql/src/main/java/groovy/sql/SqlWithParams.java](subprojects/groovy-sql/src/main/java/groovy/sql/SqlWithParams.java)
- [subprojects/groovy-sql/src/spec/doc/sql-userguide.adoc](subprojects/groovy-sql/src/spec/doc/sql-userguide.adoc)
- [subprojects/groovy-sql/src/spec/test/SqlTest.groovy](subprojects/groovy-sql/src/spec/test/SqlTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/ExtractIndexAndSqlTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/ExtractIndexAndSqlTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/GroovyRowResultTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/GroovyRowResultTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/InListExpanderTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/InListExpanderTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/PersonTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/PersonTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlBatchTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlBatchTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlCacheTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlCacheTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlCallTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlCallTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlCompleteTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlCompleteTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlInListTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlInListTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlSTCTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlSTCTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlTest.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlTestConstants.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlTestConstants.groovy)
- [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlWithTypedResultsTest.groovy](subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlWithTypedResultsTest.groovy)

</details>



The `groovy-sql` module provides a high-level Groovy abstraction over Java's JDBC (Java Database Connectivity) technology [subprojects/groovy-sql/src/spec/doc/sql-userguide.adoc:25-29](). It simplifies resource management, eliminates boilerplate code for connection handling, and integrates Groovy's idiomatic features like Closures and GStrings into database interactions [subprojects/groovy-sql/src/main/java/groovy/sql/Sql.java:57-66]().

## Core Architecture and Data Flow

The primary entry point for the module is the `groovy.sql.Sql` class, which acts as a facade over standard JDBC APIs [subprojects/groovy-sql/src/main/java/groovy/sql/Sql.java:57-58]().

### Connection Management
Connections can be established via `DriverManager` using factory methods or by wrapping an existing `DataSource` [subprojects/groovy-sql/src/main/java/groovy/sql/Sql.java:70-82]().

*   **`newInstance`**: Creates a new connection for every operation or maintains one depending on the configuration [subprojects/groovy-sql/src/main/java/groovy/sql/Sql.java:76-77]().
*   **`withInstance`**: A lifecycle-managed method that automatically closes the connection after the provided closure executes [subprojects/groovy-sql/src/spec/test/SqlTest.groovy:60-65]().
*   **`DataSource` Integration**: Preferred for connection pooling environments (e.g., Apache Commons DBCP) [subprojects/groovy-sql/src/spec/test/SqlTest.groovy:81-111]().

### Component Relationship Diagram
This diagram shows how the `Sql` facade interacts with JDBC entities and Groovy-specific results.

**SQL Component Interaction**
```mermaid
graph TD
    UserCode["User Script/POGO"] --> SqlFacade["groovy.sql.Sql"]
    SqlFacade --> JDBC_Conn["java.sql.Connection"]
    SqlFacade --> Extract["ExtractIndexAndSql"]
    
    subgraph "Query Execution"
        SqlFacade --> PS["java.sql.PreparedStatement"]
        PS --> RS["java.sql.ResultSet"]
    end
    
    subgraph "Result Mapping"
        RS --> GRR["groovy.sql.GroovyRowResult"]
        RS --> GRS["groovy.sql.GroovyResultSet"]
    end
    
    GRR -- "Map Access" --> UserCode
    GRS -- "GPath/Property Access" --> UserCode
```
Sources: [subprojects/groovy-sql/src/main/java/groovy/sql/Sql.java:57-66](), [subprojects/groovy-sql/src/main/java/groovy/sql/GroovyRowResult.java:31-34](), [subprojects/groovy-sql/src/main/java/groovy/sql/ExtractIndexAndSql.java:35-37]()

## SQL Execution and Parameter Handling

Groovy SQL supports three primary ways to handle parameters, primarily to prevent SQL injection [subprojects/groovy-sql/src/main/java/groovy/sql/Sql.java:170-181]().

1.  **Positional Parameters**: Using `?` placeholders with a list of values [subprojects/groovy-sql/src/spec/test/SqlTest.groovy:169-171]().
2.  **Named Parameters**: Using `:name` or `?.name` syntax [subprojects/groovy-sql/src/main/java/groovy/sql/ExtractIndexAndSql.java:37-40]().
3.  **GStrings**: Variables embedded in double-quoted strings are automatically converted into `PreparedStatement` parameters [subprojects/groovy-sql/src/main/java/groovy/sql/Sql.java:107-111]().

### Internal Parameter Extraction
The `ExtractIndexAndSql` class is used internally to parse SQL strings containing named parameters and convert them into standard JDBC positional `?` placeholders [subprojects/groovy-sql/src/main/java/groovy/sql/ExtractIndexAndSql.java:35-59]().

**SQL Parsing Logic**
```mermaid
sequenceDiagram
    participant S as Sql Class
    participant E as ExtractIndexAndSql
    participant P as NAMED_QUERY_PATTERN
    
    S->>E: from(sqlString)
    E->>P: matcher(sql).find()
    Note over E,P: Identifies :name or ?.property
    E-->>S: return newSql (with ?) and indexPropList
```
Sources: [subprojects/groovy-sql/src/main/java/groovy/sql/ExtractIndexAndSql.java:37-68]()

## Working with Result Sets

### GroovyRowResult
Methods like `rows()` return a `List<GroovyRowResult>`. This class implements `java.util.Map` and extends `GroovyObjectSupport`, allowing both map-style access and property-style access to columns [subprojects/groovy-sql/src/main/java/groovy/sql/GroovyRowResult.java:31-34]().

*   **Case Insensitivity**: Property lookups ignore case [subprojects/groovy-sql/src/main/java/groovy/sql/GroovyRowResult.java:48-54]().
*   **Index Access**: Supports `getAt(int)` for positional column retrieval, including negative indices (e.g., `row[-1]` for the last column) [subprojects/groovy-sql/src/main/java/groovy/sql/GroovyRowResult.java:88-92]().

### Result Set Navigation (GPath)
The `eachRow` method provides a closure-based iterator over the result set. Inside the closure, the row behaves like a dynamic object where column names are accessible as properties [subprojects/groovy-sql/src/spec/test/SqlTest.groovy:222-225]().

Sources: [subprojects/groovy-sql/src/main/java/groovy/sql/GroovyRowResult.java:48-92](), [subprojects/groovy-sql/src/spec/test/SqlTest.groovy:55-73]()

## DataSet: Type-Safe Querying

The `DataSet` class extends `Sql` to provide a higher-level, POGO-centric view of a database table [subprojects/groovy-sql/src/main/java/groovy/sql/DataSet.java:39-42]().

*   **Closure-based Filtering**: Instead of writing SQL strings, users can use `findAll { it.column > value }` [subprojects/groovy-sql/src/main/java/groovy/sql/DataSet.java:55-69]().
*   **Implementation**: It uses AST visitors (`SqlWhereVisitor`, `SqlOrderByVisitor`) to translate Groovy closures into SQL `WHERE` and `ORDER BY` clauses at runtime [subprojects/groovy-sql/src/main/java/groovy/sql/DataSet.java:80-86]().

Sources: [subprojects/groovy-sql/src/main/java/groovy/sql/DataSet.java:39-86]()

## Batch Operations

Groovy SQL provides optimized batch processing via `withBatch` [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlBatchTest.groovy:80-83]().

| Feature | Class / Method | Description |
| :--- | :--- | :--- |
| **Statement Batching** | `BatchingStatementWrapper` | Wraps a `Statement` to execute batches automatically when a threshold (`batchSize`) is reached [subprojects/groovy-sql/src/main/java/groovy/sql/BatchingStatementWrapper.java:32-36](). |
| **Prepared Batching** | `BatchingPreparedStatementWrapper` | Specialized wrapper for `PreparedStatement` batching [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlBatchTest.groovy:110-114](). |
| **Manual Batching** | `addBatch(sql)` | Standard JDBC-style batching within a `cacheConnection` block [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlBatchTest.groovy:59-70](). |

Sources: [subprojects/groovy-sql/src/main/java/groovy/sql/BatchingStatementWrapper.java:32-45](), [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlBatchTest.groovy:59-125]()

## Stored Procedures

Stored procedures are handled via the `call` method, which utilizes JDBC `CallableStatement` [subprojects/groovy-sql/src/main/java/groovy/sql/Sql.java:32]().

*   **OUT Parameters**: Supported by passing `Sql.VARCHAR` (or other types) in the parameter list and providing a closure to process the results [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlCallTest.groovy:152-158]().
*   **GString Support**: Procedures can be called using GString syntax with embedded placeholders [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlCallTest.groovy:160-167]().

Sources: [subprojects/groovy-sql/src/test/groovy/groovy/sql/SqlCallTest.groovy:152-167]()

---

# Page: Template Engines (groovy-templates)

# Template Engines (groovy-templates)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/codehaus/groovy/control/ParserPlugin.java](src/main/java/org/codehaus/groovy/control/ParserPlugin.java)
- [subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/spock/SpockIntegrationTests.groovy](subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/spock/SpockIntegrationTests.groovy)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/GStringTemplateEngine.java](subprojects/groovy-templates/src/main/groovy/groovy/text/GStringTemplateEngine.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/SimpleTemplateEngine.java](subprojects/groovy-templates/src/main/groovy/groovy/text/SimpleTemplateEngine.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/StreamingTemplateEngine.java](subprojects/groovy-templates/src/main/groovy/groovy/text/StreamingTemplateEngine.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/Template.java](subprojects/groovy-templates/src/main/groovy/groovy/text/Template.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/TemplateExecutionException.java](subprojects/groovy-templates/src/main/groovy/groovy/text/TemplateExecutionException.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/TemplateParseException.java](subprojects/groovy-templates/src/main/groovy/groovy/text/TemplateParseException.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/XmlTemplateEngine.java](subprojects/groovy-templates/src/main/groovy/groovy/text/XmlTemplateEngine.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/markup/AutoNewLineTransformer.java](subprojects/groovy-templates/src/main/groovy/groovy/text/markup/AutoNewLineTransformer.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/markup/BaseTemplate.java](subprojects/groovy-templates/src/main/groovy/groovy/text/markup/BaseTemplate.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/markup/DelegatingIndentWriter.java](subprojects/groovy-templates/src/main/groovy/groovy/text/markup/DelegatingIndentWriter.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/markup/IncludeType.java](subprojects/groovy-templates/src/main/groovy/groovy/text/markup/IncludeType.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupBuilderCodeTransformer.java](subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupBuilderCodeTransformer.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupTemplateEngine.java](subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupTemplateEngine.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupTemplateTypeCheckingExtension.groovy](subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupTemplateTypeCheckingExtension.groovy)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/markup/TagLibAdapter.groovy](subprojects/groovy-templates/src/main/groovy/groovy/text/markup/TagLibAdapter.groovy)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/markup/TemplateASTTransformer.java](subprojects/groovy-templates/src/main/groovy/groovy/text/markup/TemplateASTTransformer.java)
- [subprojects/groovy-templates/src/main/groovy/groovy/text/markup/TemplateConfiguration.java](subprojects/groovy-templates/src/main/groovy/groovy/text/markup/TemplateConfiguration.java)
- [subprojects/groovy-templates/src/spec/test/MarkupTemplateEngineSpecTest.groovy](subprojects/groovy-templates/src/spec/test/MarkupTemplateEngineSpecTest.groovy)
- [subprojects/groovy-templates/src/test/groovy/groovy/text/GroovyXmlTemplateEngineTest.groovy](subprojects/groovy-templates/src/test/groovy/groovy/text/GroovyXmlTemplateEngineTest.groovy)
- [subprojects/groovy-templates/src/test/groovy/groovy/text/MarkupTemplateEngineTest.groovy](subprojects/groovy-templates/src/test/groovy/groovy/text/MarkupTemplateEngineTest.groovy)
- [subprojects/groovy-templates/src/test/groovy/groovy/text/StreamingTemplateEngineSpecification.groovy](subprojects/groovy-templates/src/test/groovy/groovy/text/StreamingTemplateEngineSpecification.groovy)
- [subprojects/groovy-templates/src/test/groovy/groovy/text/StreamingTemplateEngineTest.groovy](subprojects/groovy-templates/src/test/groovy/groovy/text/StreamingTemplateEngineTest.groovy)
- [subprojects/groovy-xml/src/main/java/groovy/xml/XmlNodePrinter.java](subprojects/groovy-xml/src/main/java/groovy/xml/XmlNodePrinter.java)

</details>



The `groovy-templates` module provides a suite of template engines designed to generate text, XML, or HTML by substituting variables and executing logic within placeholders. These engines vary in their implementation strategies, ranging from simple string manipulation to sophisticated AST transformations and static type checking.

### Core Architecture

All template engines in Groovy extend the abstract `groovy.text.TemplateEngine` class and produce instances of `groovy.text.Template`.

| Engine | Primary Use Case | Implementation Strategy |
| :--- | :--- | :--- |
| `SimpleTemplateEngine` | Basic text/JSP-style templates | Generates a Groovy script string and parses it via `GroovyShell`. |
| `GStringTemplateEngine` | Streaming text templates | Compiles source into a writable `Closure` that produces a `GString`. |
| `StreamingTemplateEngine` | Large templates (>64k) | Uses a closure-based approach to avoid JVM string size limits. |
| `MarkupTemplateEngine` | XML/HTML/XHTML | Uses AST transformations and supports static type checking. |
| `XmlTemplateEngine` | XML-to-XML transformations | Uses `XmlParser` and `XmlNodePrinter` to generate a template script. |

Sources: `[subprojects/groovy-templates/src/main/groovy/groovy/text/SimpleTemplateEngine.java:93-93]()`, `[subprojects/groovy-templates/src/main/groovy/groovy/text/GStringTemplateEngine.java:95-95]()`, `[subprojects/groovy-templates/src/main/groovy/groovy/text/StreamingTemplateEngine.java:149-149]()`, `[subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupTemplateEngine.java:58-58]()`, `[subprojects/groovy-templates/src/main/groovy/groovy/text/XmlTemplateEngine.java:108-108]()`.

---

### MarkupTemplateEngine

The `MarkupTemplateEngine` is the most advanced engine, specifically optimized for generating XML-like structures. It leverages a DSL similar to `StreamingMarkupBuilder` and supports optional static type checking of the model.

#### Template Compilation Pipeline
When `createTemplate` is called, the engine goes through a specialized compilation process:

1.  **AST Transformation**: `TemplateASTTransformer` modifies the template's AST to resolve dynamic variables and handle nested tags.
2.  **Type Checking**: If configured, `MarkupTemplateTypeCheckingExtension` is applied to verify model access at compile time.
3.  **Base Class Injection**: The template is compiled into a subclass of `BaseTemplate`.

**MarkupTemplateEngine Implementation Overview**
```mermaid
graph TD
    MTE["MarkupTemplateEngine"] -->|uses| TC["TemplateConfiguration"]
    MTE -->|compiles to| BT["BaseTemplate subclass"]
    
    subgraph CompilationPhase ["Compilation Pipeline"]
        TAT["TemplateASTTransformer"]
        ANT["AutoNewLineTransformer"]
        MTCE["MarkupTemplateTypeCheckingExtension"]
    end
    
    MTE --> CompilationPhase
    TAT -->|resolves| MV["Model Variables"]
    MTCE -->|verifies| MType["MODELTYPES_ASTKEY"]
```
Sources: `[subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupTemplateEngine.java:115-141]()`, `[subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupBuilderCodeTransformer.java:63-85]()`, `[subprojects/groovy-templates/src/main/groovy/groovy/text/markup/BaseTemplate.java:54-54]()`.

#### Key Components
*   **`BaseTemplate`**: The abstract base class for all compiled markup templates. It provides methods like `yield`, `yieldUnescaped`, and `xmlDeclaration`. `[subprojects/groovy-templates/src/main/groovy/groovy/text/markup/BaseTemplate.java:54-106]()`.
*   **`TemplateConfiguration`**: Controls features like `autoEscape`, `autoIndent`, and `declarationEncoding`. `[subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupTemplateEngine.java:116-120]()`.
*   **`MarkupBuilderCodeTransformer`**: An `ASTTransformer` that replaces dynamic variables with `getModel().get(varName)` and wraps them in `tryEscape` if `autoEscape` is enabled. `[subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupBuilderCodeTransformer.java:110-139]()`.

---

### Text-Based Template Engines

#### SimpleTemplateEngine
This engine parses template source containing `<% %>` (scriptlets), `<%= %>` (expressions), or `$variable` (GString style) and converts it into a single Groovy script string. This script is then compiled by a `GroovyShell`.
*   **Limitation**: It can fail for very large templates if the resulting script exceeds the JVM method size limit (64KB).
*   **Source**: `[subprojects/groovy-templates/src/main/groovy/groovy/text/SimpleTemplateEngine.java:143-157]()`.

#### StreamingTemplateEngine
Designed to handle templates larger than 64KB. Instead of one large script, it creates a series of closures that are executed sequentially to write to the output stream.
*   **Mechanism**: It uses an `AtomicInteger` (COUNTER) to generate unique script names and provides a `scriptSource` property for debugging the generated Groovy code.
*   **Source**: `[subprojects/groovy-templates/src/main/groovy/groovy/text/StreamingTemplateEngine.java:150-153]()`, `[subprojects/groovy-templates/src/main/groovy/groovy/text/StreamingTemplateEngine.java:176-180]()`.

#### GStringTemplateEngine
Similar to `StreamingTemplateEngine`, but it specifically focuses on compiling the template into a `Writable` closure that returns a `GString`.
*   **Implementation**: The `GStringTemplate` inner class parses the source into a `StringBuilder` containing a Groovy package and a `getTemplate()` method.
*   **Source**: `[subprojects/groovy-templates/src/main/groovy/groovy/text/GStringTemplateEngine.java:130-159]()`.

---

### XmlTemplateEngine

The `XmlTemplateEngine` is unique because it parses the template source as XML first using an `XmlParser`.

**XmlTemplateEngine Data Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant XTE as XmlTemplateEngine
    participant XP as XmlParser
    participant GSP as GspPrinter
    participant GS as GroovyShell

    U->>XTE: createTemplate(reader)
    XTE->>XP: parse(reader)
    XP-->>XTE: Node Tree
    XTE->>GSP: print(Node Tree)
    GSP-->>XTE: Groovy Script String
    XTE->>GS: parse(script)
    GS-->>U: Template Instance
```

The engine uses a specialized `GspPrinter` (extending `XmlNodePrinter`) to translate XML nodes back into a Groovy script. It specifically looks for the `gsp:` namespace to identify `scriptlet` and `expression` tags.
*   **`printGroovyTag`**: Handles `<gsp:scriptlet>` by printing the text directly into the script and `<gsp:expression>` by wrapping text in `${...}`.
*   **Source**: `[subprojects/groovy-templates/src/main/groovy/groovy/text/XmlTemplateEngine.java:125-168]()`.

---

### Static Type Checking in Templates

The `MarkupTemplateEngine` supports static type checking via `MarkupTemplateTypeCheckingExtension`. This allows developers to define the types of the model variables, enabling the compiler to catch errors before the template is even executed.

*   **`MODELTYPES_ASTKEY`**: Used to store model type declarations extracted during template compilation. `[subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupTemplateEngine.java:68-68]()`.
*   **`methodNotFound`**: In the type-checking extension, this hook handles the DSL's dynamic method calls (like `html { ... }`) by marking them as dynamic so the type checker doesn't fail on them. `[subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupTemplateTypeCheckingExtension.groovy:97-135]()`.
*   **`buildNodeFromString`**: Converts string-based type declarations into `ClassNode` instances for the type checker. `[subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupTemplateTypeCheckingExtension.groovy:74-74]()`.

Sources: `[subprojects/groovy-templates/src/main/groovy/groovy/text/markup/MarkupTemplateTypeCheckingExtension.groovy:58-89]()`.

---

# Page: Data Format Modules (YAML, TOML, CSV)

# Data Format Modules (YAML, TOML, CSV)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [subprojects/groovy-csv/build.gradle](subprojects/groovy-csv/build.gradle)
- [subprojects/groovy-csv/src/main/java/groovy/csv/CsvBuilder.java](subprojects/groovy-csv/src/main/java/groovy/csv/CsvBuilder.java)
- [subprojects/groovy-csv/src/main/java/groovy/csv/CsvRuntimeException.java](subprojects/groovy-csv/src/main/java/groovy/csv/CsvRuntimeException.java)
- [subprojects/groovy-csv/src/main/java/groovy/csv/CsvSlurper.java](subprojects/groovy-csv/src/main/java/groovy/csv/CsvSlurper.java)
- [subprojects/groovy-csv/src/main/java/groovy/csv/package-info.java](subprojects/groovy-csv/src/main/java/groovy/csv/package-info.java)
- [subprojects/groovy-csv/src/spec/doc/csv-userguide.adoc](subprojects/groovy-csv/src/spec/doc/csv-userguide.adoc)
- [subprojects/groovy-csv/src/spec/test/groovy/csv/CsvBuilderTest.groovy](subprojects/groovy-csv/src/spec/test/groovy/csv/CsvBuilderTest.groovy)
- [subprojects/groovy-csv/src/spec/test/groovy/csv/CsvSlurperTest.groovy](subprojects/groovy-csv/src/spec/test/groovy/csv/CsvSlurperTest.groovy)
- [subprojects/groovy-markdown/build.gradle](subprojects/groovy-markdown/build.gradle)
- [subprojects/groovy-markdown/src/main/java/groovy/markdown/MarkdownDocument.java](subprojects/groovy-markdown/src/main/java/groovy/markdown/MarkdownDocument.java)
- [subprojects/groovy-markdown/src/main/java/groovy/markdown/MarkdownRuntimeException.java](subprojects/groovy-markdown/src/main/java/groovy/markdown/MarkdownRuntimeException.java)
- [subprojects/groovy-markdown/src/main/java/groovy/markdown/MarkdownSlurper.java](subprojects/groovy-markdown/src/main/java/groovy/markdown/MarkdownSlurper.java)
- [subprojects/groovy-markdown/src/main/java/groovy/markdown/TableSupport.java](subprojects/groovy-markdown/src/main/java/groovy/markdown/TableSupport.java)
- [subprojects/groovy-markdown/src/main/java/groovy/markdown/package-info.java](subprojects/groovy-markdown/src/main/java/groovy/markdown/package-info.java)
- [subprojects/groovy-markdown/src/spec/doc/markdown-userguide.adoc](subprojects/groovy-markdown/src/spec/doc/markdown-userguide.adoc)
- [subprojects/groovy-markdown/src/spec/test/groovy/markdown/MarkdownSlurperTest.groovy](subprojects/groovy-markdown/src/spec/test/groovy/markdown/MarkdownSlurperTest.groovy)
- [subprojects/groovy-toml/build.gradle](subprojects/groovy-toml/build.gradle)
- [subprojects/groovy-toml/src/main/java/groovy/toml/TomlBuilder.java](subprojects/groovy-toml/src/main/java/groovy/toml/TomlBuilder.java)
- [subprojects/groovy-toml/src/main/java/groovy/toml/TomlRuntimeException.java](subprojects/groovy-toml/src/main/java/groovy/toml/TomlRuntimeException.java)
- [subprojects/groovy-toml/src/main/java/groovy/toml/TomlSlurper.java](subprojects/groovy-toml/src/main/java/groovy/toml/TomlSlurper.java)
- [subprojects/groovy-toml/src/main/java/groovy/toml/package-info.java](subprojects/groovy-toml/src/main/java/groovy/toml/package-info.java)
- [subprojects/groovy-toml/src/main/java/org/apache/groovy/toml/util/TomlConverter.java](subprojects/groovy-toml/src/main/java/org/apache/groovy/toml/util/TomlConverter.java)
- [subprojects/groovy-toml/src/main/java/org/apache/groovy/toml/util/package-info.java](subprojects/groovy-toml/src/main/java/org/apache/groovy/toml/util/package-info.java)
- [subprojects/groovy-toml/src/spec/doc/toml-userguide.adoc](subprojects/groovy-toml/src/spec/doc/toml-userguide.adoc)
- [subprojects/groovy-toml/src/spec/test/groovy/toml/TomlBuilderTest.groovy](subprojects/groovy-toml/src/spec/test/groovy/toml/TomlBuilderTest.groovy)
- [subprojects/groovy-toml/src/spec/test/groovy/toml/TomlParserTest.groovy](subprojects/groovy-toml/src/spec/test/groovy/toml/TomlParserTest.groovy)
- [subprojects/groovy-toml/src/test/groovy/groovy/toml/TomlJavadocAssertionTest.groovy](subprojects/groovy-toml/src/test/groovy/groovy/toml/TomlJavadocAssertionTest.groovy)
- [subprojects/groovy-yaml/build.gradle](subprojects/groovy-yaml/build.gradle)
- [subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlBuilder.java](subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlBuilder.java)
- [subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlRuntimeException.java](subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlRuntimeException.java)
- [subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlSlurper.java](subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlSlurper.java)
- [subprojects/groovy-yaml/src/main/java/groovy/yaml/package-info.java](subprojects/groovy-yaml/src/main/java/groovy/yaml/package-info.java)
- [subprojects/groovy-yaml/src/main/java/org/apache/groovy/yaml/util/YamlConverter.java](subprojects/groovy-yaml/src/main/java/org/apache/groovy/yaml/util/YamlConverter.java)
- [subprojects/groovy-yaml/src/main/java/org/apache/groovy/yaml/util/package-info.java](subprojects/groovy-yaml/src/main/java/org/apache/groovy/yaml/util/package-info.java)
- [subprojects/groovy-yaml/src/spec/doc/yaml-userguide.adoc](subprojects/groovy-yaml/src/spec/doc/yaml-userguide.adoc)
- [subprojects/groovy-yaml/src/spec/test/groovy/yaml/YamlBuilderTest.groovy](subprojects/groovy-yaml/src/spec/test/groovy/yaml/YamlBuilderTest.groovy)
- [subprojects/groovy-yaml/src/spec/test/groovy/yaml/YamlParserTest.groovy](subprojects/groovy-yaml/src/spec/test/groovy/yaml/YamlParserTest.groovy)

</details>



Apache Groovy provides specialized submodules for processing popular data formats including YAML, TOML, and CSV. These modules follow a consistent "Slurper/Builder" pattern, allowing developers to either parse external data into standard Groovy data structures (Maps and Lists) or generate formatted output using a Domain Specific Language (DSL).

## YAML Processing (`groovy-yaml`)

The `groovy-yaml` module provides support for the YAML (YAML Ain't Markup Language) format. It relies on the Jackson dataformat library for low-level parsing and generation [subprojects/groovy-yaml/build.gradle:25-27]().

### YamlSlurper
`YamlSlurper` is the primary class for parsing YAML. It supports two main modes of operation:
1.  **Untyped Parsing**: Converts YAML into a tree of standard Groovy collections (`java.util.LinkedHashMap` and `java.util.ArrayList`) [subprojects/groovy-yaml/src/spec/doc/yaml-userguide.adoc:60-87](). This mode internally converts YAML to JSON and uses `JsonSlurper` for final processing [subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlSlurper.java:70-72]().
2.  **Typed Parsing**: Uses Jackson databinding to parse YAML directly into POJOs or Groovy classes via `parseAs` and `parseTextAs` [subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlSlurper.java:117-136](). This supports Jackson annotations like `@JsonProperty` [subprojects/groovy-yaml/src/spec/doc/yaml-userguide.adoc:104-106]().

### YamlBuilder
`YamlBuilder` allows for the programmatic creation of YAML documents. It extends `GroovyObjectSupport` and implements `Writable` [subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlBuilder.java:41](). It wraps a `JsonBuilder` to manage the internal object graph and converts the final structure to YAML via `YamlConverter` or Jackson's `YAMLMapper` [subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlBuilder.java:48, 59-67]().

**YAML Data Flow**
The following diagram illustrates the flow of data through the YAML module:

Title: YAML Data Processing Flow
```mermaid
graph TD
    subgraph "Input Space"
        A["YAML String/File"]
        B["Groovy DSL/POJO"]
    end

    subgraph "Code Entity Space (groovy-yaml)"
        C["YamlSlurper"]
        D["YamlBuilder"]
        E["YamlConverter"]
        F["JsonSlurper (Internal)"]
        G["JsonBuilder (Internal)"]
    end

    subgraph "External Dependencies"
        H["Jackson YAMLFactory"]
        I["Jackson ObjectMapper"]
    end

    A --> C
    C -- "untyped" --> E
    E --> F
    F --> J["Groovy Map/List"]
    
    C -- "typed" --> H
    H --> I
    I --> K["Target POJO"]

    B --> D
    D --> G
    G --> L["Internal Graph"]
    L --> M["Jackson YAMLGenerator"]
    M --> N["YAML Output"]
```
Sources: [subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlSlurper.java:44-72](), [subprojects/groovy-yaml/src/main/java/groovy/yaml/YamlBuilder.java:41-67](), [subprojects/groovy-yaml/src/main/java/org/apache/groovy/yaml/util/YamlConverter.java:35-52]()

## TOML Processing (`groovy-toml`)

The `groovy-toml` module handles TOML (Tom's Obvious, Minimal Language). Like the YAML module, it is an incubating feature that leverages Jackson's TOML support [subprojects/groovy-toml/src/main/java/groovy/toml/TomlSlurper.java:44-45]().

### TomlSlurper
`TomlSlurper` provides methods to parse TOML from `String`, `Reader`, `File`, or `Path` [subprojects/groovy-toml/src/main/java/groovy/toml/TomlSlurper.java:61-105](). 
*   **Temporal Types**: While untyped parsing returns dates as Strings, the typed `parseAs` API supports `java.time` types (e.g., `OffsetDateTime`, `LocalDate`) with full fidelity by registering a `JavaTimeModule` in the underlying `TomlMapper` [subprojects/groovy-toml/src/main/java/groovy/toml/TomlSlurper.java:139-144]().

### TomlBuilder
`TomlBuilder` provides a DSL for creating TOML documents. It supports named arguments for TOML tables and lists/varargs for TOML arrays [subprojects/groovy-toml/src/main/java/groovy/toml/TomlBuilder.java:77-137]().

**TOML Entity Mapping**
Title: TOML Logic to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        T1["TOML Table"]
        T2["TOML Array"]
        T3["Temporal Data"]
    end

    subgraph "Code Entity Space (groovy.toml)"
        E1["TomlBuilder.call(Map)"]
        E2["TomlBuilder.call(List)"]
        E3["TomlSlurper.parseAs(Class, ...)"]
        E4["TomlConverter.convertTomlToJson(Reader)"]
    end

    T1 --> E1
    T2 --> E2
    T3 --> E3
    T1 -. "Internal Conversion" .-> E4
```
Sources: [subprojects/groovy-toml/src/main/java/groovy/toml/TomlBuilder.java:77-117](), [subprojects/groovy-toml/src/main/java/groovy/toml/TomlSlurper.java:118-144](), [subprojects/groovy-toml/src/main/java/org/apache/groovy/toml/util/TomlConverter.java:37-52]()

## CSV Processing (`groovy-csv`)

The `groovy-csv` module provides a specialized slurper and builder for Comma-Separated Values, introduced in Groovy 6.0.0 [subprojects/groovy-csv/src/main/java/groovy/csv/CsvSlurper.java:52]().

### CsvSlurper
`CsvSlurper` parses CSV content into a `List<Map<String, String>>`, where each map represents a row keyed by column headers [subprojects/groovy-csv/src/main/java/groovy/csv/CsvSlurper.java:114-118]().
*   **Configuration**: Users can configure the `separator` (default `,`), `quoteChar` (default `"`), and whether to `useHeader` (default `true`) [subprojects/groovy-csv/src/main/java/groovy/csv/CsvSlurper.java:57-59]().
*   **Implementation**: It utilizes Jackson's `CsvMapper` and `CsvSchema` to iterate through records [subprojects/groovy-csv/src/main/java/groovy/csv/CsvSlurper.java:136-142]().

### CsvBuilder
`CsvBuilder` (and its associated classes) provides a way to generate CSV content from Groovy data structures.

Sources: [subprojects/groovy-csv/src/main/java/groovy/csv/CsvSlurper.java:55-151]()

## Markdown Support (`groovy-markdown`)

While not a traditional data format like YAML or TOML, `MarkdownSlurper` provides a way to parse CommonMark Markdown into a `MarkdownDocument` [subprojects/groovy-markdown/src/main/java/groovy/markdown/MarkdownSlurper.java:60-61]().

### MarkdownSlurper Implementation
*   **Structure**: It parses Markdown into a tree of nested Lists and Maps, where each node contains a `type` (e.g., "heading", "paragraph", "code_block") and its associated properties [subprojects/groovy-markdown/src/main/java/groovy/markdown/MarkdownSlurper.java:182-200]().
*   **Extensions**: It supports GFM-style tables if `org.commonmark:commonmark-ext-gfm-tables` is present on the classpath, enabled via `enableTables(true)` [subprojects/groovy-markdown/src/main/java/groovy/markdown/MarkdownSlurper.java:89-101]().

Sources: [subprojects/groovy-markdown/src/main/java/groovy/markdown/MarkdownSlurper.java:76-200]()

---

# Page: Developer Tools

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [notices/NOTICE-BASE](notices/NOTICE-BASE)
- [notices/NOTICE-BINZIP](notices/NOTICE-BINZIP)
- [notices/NOTICE-GROOID](notices/NOTICE-GROOID)
- [notices/NOTICE-GROOIDJARJAR](notices/NOTICE-GROOIDJARJAR)
- [notices/NOTICE-JARJAR](notices/NOTICE-JARJAR)
- [notices/NOTICE-SDK](notices/NOTICE-SDK)
- [src/bin/grape](src/bin/grape)
- [src/bin/grape.bat](src/bin/grape.bat)
- [src/bin/groovy](src/bin/groovy)
- [src/bin/groovy.bat](src/bin/groovy.bat)
- [src/bin/groovyConsole](src/bin/groovyConsole)
- [src/bin/groovyConsole.bat](src/bin/groovyConsole.bat)
- [src/bin/groovyc](src/bin/groovyc)
- [src/bin/groovyc.bat](src/bin/groovyc.bat)
- [src/bin/groovydoc](src/bin/groovydoc)
- [src/bin/groovydoc.bat](src/bin/groovydoc.bat)
- [src/bin/groovysh](src/bin/groovysh)
- [src/bin/groovysh.bat](src/bin/groovysh.bat)
- [src/bin/java2groovy](src/bin/java2groovy)
- [src/bin/startGroovy](src/bin/startGroovy)
- [src/bin/startGroovy.bat](src/bin/startGroovy.bat)
- [src/conf/groovy-starter.conf](src/conf/groovy-starter.conf)
- [src/main/java/groovy/ui/GroovyMain.java](src/main/java/groovy/ui/GroovyMain.java)
- [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java](src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java)
- [subprojects/groovy-console/NOTICE](subprojects/groovy-console/NOTICE)

</details>



The Apache Groovy ecosystem provides a comprehensive suite of tools designed to facilitate script execution, interactive development, documentation generation, and build system integration. These tools are primarily exposed via shell scripts and batch files in the `src/bin` directory, which bootstrap the JVM with the necessary Groovy environment.

### Tool Orchestration Architecture

Most Groovy developer tools follow a common bootstrap pattern using `startGroovy` (UNIX) or `startGroovy.bat` (Windows). These scripts handle `JAVA_HOME` detection, classpath construction, and environment-specific configurations like Cygwin or MSYS path conversion [src/bin/startGroovy:96-158]().

The following diagram illustrates how the various entry points interact with the core bootstrap logic to launch specific tool implementations.

**Groovy Tool Entry Point Mapping**
```mermaid
graph TD
    subgraph "Shell Entry Points (src/bin)"
        bin_groovy["groovy"]
        bin_groovyc["groovyc"]
        bin_groovysh["groovysh"]
        bin_console["groovyConsole"]
        bin_doc["groovydoc"]
    end

    subgraph "Bootstrap Layer"
        START["startGroovy / startGroovy.bat"]
        CONF["groovy-starter.conf"]
    end

    subgraph "Code Entity Space"
        Main["groovy.ui.GroovyMain"]
        FSC["org.codehaus.groovy.tools.FileSystemCompiler"]
        GSH["org.apache.groovy.groovysh.Main"]
        GCon["groovy.console.ui.Console"]
        GDoc["org.codehaus.groovy.tools.groovydoc.Main"]
    end

    bin_groovy --> START
    bin_groovyc --> START
    bin_groovysh --> START
    bin_console --> START
    bin_doc --> START

    START --> Main
    START --> FSC
    START --> GSH
    START --> GCon
    START --> GDoc
    
    Main -.->|Uses| CONF
```
Sources: [src/bin/startGroovy:28-164](), [src/bin/startGroovy.bat:110-145](), [src/main/java/groovy/ui/GroovyMain.java:69-119](), [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:57-91]()

---

### Groovy Shell (`groovysh`)
The Groovy Shell is an interactive command-line application (REPL) that allows for evaluating Groovy expressions, defining classes, and running scripts in a persistent session. It leverages JLine for advanced terminal features like tab completion and command history.

For details, see [Groovy Shell (groovysh)](#8.1).

### Groovy Console (`groovy-console`)
The Groovy Console is a Swing-based graphical interface. It provides a specialized editor for writing and executing Groovy scripts. Key features include an Abstract Syntax Tree (AST) browser for inspecting the compilation process and an Object Browser for runtime inspection of variables.

For details, see [Groovy Console (groovy-console)](#8.2).

### GroovyDoc (`groovy-groovydoc`)
GroovyDoc is the documentation generator for Groovy, analogous to Java's Javadoc. It is capable of parsing both Groovy and Java source files to produce HTML documentation. It utilizes a visitor pattern to traverse the AST and GString-based templates for output generation.

For details, see [GroovyDoc (groovy-groovydoc)](#8.3).

### Compiler Tools and Ant Integration
The Groovy compiler (`groovyc`) is the primary tool for translating Groovy source code into JVM bytecode. It supports "joint compilation," allowing Groovy and Java files to be compiled in a single pass where they can mutually reference each other.

**Compiler Logic Association**
```mermaid
graph LR
    subgraph "CLI Layer"
        FSCCLI["FileSystemCompiler.main()"]
    end

    subgraph "Logic Layer"
        CU["CompilationUnit"]
        JACU["JavaAwareCompilationUnit"]
        CO["CompilationOptions"]
    end

    subgraph "Configuration"
        CC["CompilerConfiguration"]
    end

    FSCCLI --> CO
    CO --> CC
    CC --> JACU
    JACU --|> CU
```
Sources: [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:178-198](), [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:83-91]()

Key components include:
*   **FileSystemCompiler**: The command-line driver for `groovyc` [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:57-62]().
*   **GroovyMain**: The entry point for the `groovy` command, which executes scripts directly from the command line or files [src/main/java/groovy/ui/GroovyMain.java:69-71]().
*   **Ant Integration**: Tasks that allow `groovyc` to be embedded within Apache Ant build pipelines.

For details, see [Compiler Tools and Ant Integration](#8.4).

---

### Summary Table of Developer Tools

| Tool | CLI Command | Primary Class | Purpose |
| :--- | :--- | :--- | :--- |
| **Interpreter** | `groovy` | `groovy.ui.GroovyMain` | Executes scripts and simple one-liners [src/main/java/groovy/ui/GroovyMain.java:190-195]() |
| **Compiler** | `groovyc` | `org.codehaus.groovy.tools.FileSystemCompiler` | Compiles Groovy source to `.class` files [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:55-57]() |
| **REPL** | `groovysh` | `org.apache.groovy.groovysh.Main` | Interactive shell for Groovy experimentation |
| **GUI Console** | `groovyConsole` | `groovy.console.ui.Console` | Swing-based editor and AST inspector |
| **Doc Gen** | `groovydoc` | `org.codehaus.groovy.tools.groovydoc.Main` | Generates API documentation from source |
| **Dependency** | `grape` | `groovy.ui.GroovyMain` | CLI for the Grape dependency manager |

Sources: [src/main/java/groovy/ui/GroovyMain.java:69-195](), [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:55-130](), [src/bin/startGroovy:160-164]()

---

# Page: Groovy Shell (groovysh)

# Groovy Shell (groovysh)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/Main.groovy](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/Main.groovy)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyBuiltins.groovy](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyBuiltins.groovy)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyCommands.groovy](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyCommands.groovy)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyConsoleEngine.groovy](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyConsoleEngine.groovy)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyEngine.java](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyEngine.java)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyPosixCommands.java](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyPosixCommands.java)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyPosixContext.groovy](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyPosixContext.groovy)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovySystemRegistry.groovy](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovySystemRegistry.groovy)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/JrtJavaBasePackages.java](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/JrtJavaBasePackages.java)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/MavenCoordinateCompleter.groovy](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/MavenCoordinateCompleter.groovy)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/ObjectInspector.groovy](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/ObjectInspector.groovy)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/Snippet.groovy](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/Snippet.groovy)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/SnippetType.groovy](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/SnippetType.groovy)
- [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/util/DocFinder.groovy](subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/util/DocFinder.groovy)
- [subprojects/groovy-groovysh/src/main/resources/org/apache/groovy/groovysh/Main.properties](subprojects/groovy-groovysh/src/main/resources/org/apache/groovy/groovysh/Main.properties)
- [subprojects/groovy-groovysh/src/spec/doc/assets/img/repl_evaluate.png](subprojects/groovy-groovysh/src/spec/doc/assets/img/repl_evaluate.png)
- [subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc](subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/AliasTest.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/AliasTest.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/ClassLoaderTest.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/ClassLoaderTest.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/ConsoleTestSupport.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/ConsoleTestSupport.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/DelTest.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/DelTest.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/HelpCommandTest.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/HelpCommandTest.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/HelpCompactCommandTest.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/HelpCompactCommandTest.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/InspectTest.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/InspectTest.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/MethodsTest.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/MethodsTest.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/PrntTest.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/PrntTest.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/ShowTest.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/ShowTest.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/SystemTestSupport.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/SystemTestSupport.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/TypesTest.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/commands/TypesTest.groovy)
- [subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/jline/GroovyPosixContextTest.groovy](subprojects/groovy-groovysh/src/test/groovy/org/apache/groovy/groovysh/jline/GroovyPosixContextTest.groovy)

</details>



The Groovy Shell, known as `groovysh`, is an interactive command-line application (REPL) that allows for evaluating Groovy expressions, defining classes, and executing scripts in a persistent session [subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc:25-31](). It is built upon the JLine3 library to provide advanced line editing, history, and tab completion [subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc:36-37]().

## Architecture and Execution Model

The shell operates as a Read-Eval-Print Loop. It collects user input into a "current buffer" until a complete Groovy expression or statement is detected, at which point it compiles and executes the code [subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc:81-89]().

### Component Interaction
The `Main` class initializes the shell environment, setting up the `Terminal`, `LineReader`, and various command registries [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/Main.groovy:83-111](). The core execution logic is delegated to the `GroovyEngine`.

#### Groovysh Architecture Diagram
This diagram shows the relationship between the JLine infrastructure and the Groovy-specific execution components.

```mermaid
graph TD
    subgraph "JLine Infrastructure"
        A["LineReader (JLine3)"] --> B["SystemRegistryImpl"]
        B --> C["Parser"]
    end

    subgraph "Groovy Shell Core"
        D["Main"] -- "Initializes" --> E["GroovySystemRegistry"]
        E -- "Extends" --> B
        E -- "Evaluates via" --> F["GroovyEngine"]
        F -- "Uses" --> G["GroovyShell (Core)"]
    end

    subgraph "Command Registries"
        E -- "Delegates to" --> H["GroovyCommands"]
        E -- "Delegates to" --> I["ExtraConsoleCommands"]
        E -- "Delegates to" --> J["GroovyBuiltins"]
    end

    F -- "Manages" --> K["Binding"]
    F -- "Maintains" --> L["Buffer"]
```
**Sources:** [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/Main.groovy:83-146](), [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyEngine.java:89-102](), [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovySystemRegistry.groovy:32-47]()

### Interpreter Mode
Groovysh supports an "interpreter mode" (controlled via `interpreterMode` preference).
*   **Off (Default):** Local variables defined with `def` or types are forgotten after the snippet executes; shared variables must be untyped [subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc:110-116]().
*   **On:** Typed local variables and methods are remembered across sessions by wrapping them in the persistent buffer [subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc:110-116]().

## GroovyEngine Implementation

The `GroovyEngine` implements the JLine `ScriptEngine` interface and acts as the bridge to the `groovy.lang.GroovyShell` [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyEngine.java:89-102]().

### Key Responsibilities
*   **Snippet Detection:** Uses regex patterns like `PATTERN_METHOD_DEF`, `PATTERN_VAR_DEF`, and `PATTERN_TYPE_DEF` to identify what kind of Groovy construct is being entered [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyEngine.java:141-145]().
*   **State Management:** Maintains a `Binding` instance to share variables across evaluations [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyEngine.java:85-87]().
*   **Syntax Highlighting:** Integrates with JLine's `SyntaxHighlighter` using nanorc files to provide real-time feedback [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyEngine.java:106-109]().

**Sources:** [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyEngine.java:89-152]()

## Command System

Groovysh uses a slash-prefixed command system (e.g., `/help`, `/vars`). Commands are partitioned into several registries.

### Command Registries
| Registry | Purpose | Key Commands |
| :--- | :--- | :--- |
| `GroovyCommands` | Groovy-specific inspection and management. | `/inspect`, `/grab`, `/vars`, `/imports`, `/types` [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyCommands.groovy:83-98]() |
| `ExtraConsoleCommands` | Basic shell utilities and POSIX-like commands. | `/pwd`, `/cd`, `/date`, `/echo`, `/ls`, `/cat` [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/Main.groovy:121-134]() |
| `GroovyBuiltins` | JLine built-ins adapted for the Groovy buffer. | `/nano`, `/less` [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyBuiltins.groovy:59-68]() |

### POSIX Command Integration
The shell provides Groovy-aware implementations of standard POSIX tools via `GroovyPosixCommands`. For example, `/cat` can concatenate both files and Groovy variables from the shell binding [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyPosixCommands.java:104-110]().

#### POSIX Command Data Flow
```mermaid
sequenceDiagram
    participant U as User
    participant SR as GroovySystemRegistry
    participant EC as ExtraConsoleCommands
    participant PC as PosixCommandsRegistry
    participant GPC as GroovyPosixCommands

    U->>SR: execute("/cat myVar")
    SR->>EC: posixCommand(input)
    EC->>PC: execute("cat", args)
    PC->>GPC: cat(context, argv)
    GPC->>GPC: getSources(context, argv, args)
    Note over GPC: Resolves "myVar" from GroovyEngine Binding
    GPC-->>U: Output content of myVar
```
**Sources:** [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovySystemRegistry.groovy:57-69](), [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/Main.groovy:129-134](), [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyPosixCommands.java:104-122]()

## Tab Completion

Groovysh provides rich completion for Groovy code and shell commands.

*   **Maven Coordinates:** The `MavenCoordinateCompleter` provides suggestions for `@Grab` statements by searching local `.m2/repository` and `.groovy/grapes` directories [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/MavenCoordinateCompleter.groovy:29-33]().
*   **Reflection-based Completion:** The `GroovyEngine` supports completing class names, methods, and properties using reflection. It can be configured to show non-public members via options like `allMethodsCompletion` [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyEngine.java:116-123]().
*   **Import Completion:** Suggestions for classes within imported packages are managed by tracking `import` statements in the session [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyEngine.java:150-152]().

**Sources:** [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/MavenCoordinateCompleter.groovy:42-57](), [subprojects/groovy-groovysh/src/main/groovy/org/apache/groovy/groovysh/jline/GroovyEngine.java:112-130]()

## Configuration Options

Groovysh can be configured via command-line arguments or system properties.

| Option | Description |
| :--- | :--- |
| `-e, --evaluate` | Evaluate specific code before starting the interactive session [subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc:61-62](). |
| `-C, --color` | Enable/disable ANSI color output [subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc:55](). |
| `-cp, --classpath` | Specify additional classpath entries [subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc:56-58](). |
| `-pa, --parameters` | Generate metadata for reflection on method parameter names [subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc:64-65](). |

**Sources:** [subprojects/groovy-groovysh/src/spec/doc/groovysh.adoc:43-72]()

---

# Page: Groovy Console (groovy-console)

# Groovy Console (groovy-console)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/groovy/inspect/Inspector.java](src/main/java/groovy/inspect/Inspector.java)
- [src/main/java/groovy/transform/builder/BuilderASTStubber.java](src/main/java/groovy/transform/builder/BuilderASTStubber.java)
- [src/main/java/org/apache/groovy/parser/antlr4/SemanticPredicates.java](src/main/java/org/apache/groovy/parser/antlr4/SemanticPredicates.java)
- [src/test/groovy/org/apache/groovy/parser/antlr4/SemanticPredicatesTest.groovy](src/test/groovy/org/apache/groovy/parser/antlr4/SemanticPredicatesTest.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/TextNode.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/TextNode.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/TextTreeNodeMaker.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/TextTreeNodeMaker.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/AstBrowser.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/AstBrowser.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/AstNodeToScriptAdapter.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/AstNodeToScriptAdapter.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ButtonOrDefaultRenderer.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/ButtonOrDefaultRenderer.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ButtonOrTextEditor.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/ButtonOrTextEditor.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/CellValueToolTipJTable.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/CellValueToolTipJTable.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/Console.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/Console.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ConsoleActions.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/ConsoleActions.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ConsolePreferences.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/ConsolePreferences.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ConsoleView.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/ConsoleView.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/Icons.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/Icons.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ObjectBrowser.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/ObjectBrowser.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ScriptToTreeNodeAdapter.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/ScriptToTreeNodeAdapter.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ThemeManager.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/ThemeManager.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/AutoIndentAction.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/AutoIndentAction.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/GroovyFilter.java](subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/GroovyFilter.java)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/SmartDocumentFilter.java](subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/SmartDocumentFilter.java)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/TextUndoManager.java](subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/TextUndoManager.java)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/BasicContentPane.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/BasicContentPane.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/BasicMenuBar.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/BasicMenuBar.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/BasicToolBar.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/BasicToolBar.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/Defaults.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/Defaults.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/MacOSXDefaults.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/MacOSXDefaults.groovy)
- [subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/MacOSXMenuBar.groovy](subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/MacOSXMenuBar.groovy)
- [subprojects/groovy-console/src/main/resources/groovy/console/ui/AstBrowserProperties.groovy](subprojects/groovy-console/src/main/resources/groovy/console/ui/AstBrowserProperties.groovy)
- [subprojects/groovy-console/src/main/resources/groovy/console/ui/Console.properties](subprojects/groovy-console/src/main/resources/groovy/console/ui/Console.properties)
- [subprojects/groovy-console/src/main/resources/groovy/console/ui/themes/dark.theme](subprojects/groovy-console/src/main/resources/groovy/console/ui/themes/dark.theme)
- [subprojects/groovy-console/src/main/resources/groovy/console/ui/themes/light.theme](subprojects/groovy-console/src/main/resources/groovy/console/ui/themes/light.theme)
- [subprojects/groovy-console/src/test/groovy/groovy/console/ui/AstNodeToScriptAdapterTest.groovy](subprojects/groovy-console/src/test/groovy/groovy/console/ui/AstNodeToScriptAdapterTest.groovy)
- [subprojects/groovy-console/src/test/groovy/groovy/console/ui/ScriptToTreeNodeAdapterTest.groovy](subprojects/groovy-console/src/test/groovy/groovy/console/ui/ScriptToTreeNodeAdapterTest.groovy)
- [subprojects/groovy-console/src/test/groovy/groovy/console/ui/text/GroovyFilterTests.groovy](subprojects/groovy-console/src/test/groovy/groovy/console/ui/text/GroovyFilterTests.groovy)

</details>



The Groovy Console is a Swing-based graphical application that allows users to interactively enter, execute, and inspect Groovy code [subprojects/groovy-console/src/main/groovy/groovy/console/ui/Console.groovy:104-108](). It serves as a powerful developer tool for prototyping scripts, exploring the Groovy Abstract Syntax Tree (AST), and inspecting live objects at runtime [subprojects/groovy-console/src/main/groovy/groovy/console/ui/Console.groovy:136-144]().

## UI Architecture

The application is built using `groovy.swing.SwingBuilder` to declaratively define its layout and actions [subprojects/groovy-console/src/main/groovy/groovy/console/ui/Console.groovy:31](). The architecture follows a Model-View-Controller (MVC) pattern where `Console.groovy` acts as the primary controller [subprojects/groovy-console/src/main/groovy/groovy/console/ui/Console.groovy:109]().

### Component Structure
The UI is composed of several key views and actions:
*   **ConsoleView**: Orchestrates the assembly of the main window [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ConsoleView.groovy]().
*   **BasicMenuBar / MacOSXMenuBar**: Defines the menu structure, with specific adaptations for macOS integration such as `About` and `Quit` handlers [subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/BasicMenuBar.groovy:21](), [subprojects/groovy-console/src/main/groovy/groovy/console/ui/view/MacOSXMenuBar.groovy:25-32]().
*   **ConsoleActions**: Encapsulates discrete operations like `runAction`, `inspectAstAction`, and `clearOutputAction` [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ConsoleActions.groovy:201-209](), [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ConsoleActions.groovy:192-199]().

### Execution Data Flow
The following diagram illustrates the data flow when a user executes a script:

**Script Execution Flow**
```mermaid
graph TD
    User["User Interface"] -- "runAction" --> Controller["Console.groovy"]
    Controller -- "get script text" --> Editor["JTextPane (inputArea)"]
    Controller -- "compile & execute" --> Shell["GroovyShell / JavaShell"]
    Shell -- "intercept stdout/stderr" --> Interceptor["Stream Interceptors"]
    Interceptor -- "append" --> Output["JTextPane (outputArea)"]
    Shell -- "return result" --> Visualizer["Result Visualizer"]
    Visualizer -- "render" --> Output
```
Sources: [subprojects/groovy-console/src/main/groovy/groovy/console/ui/Console.groovy:118-123](), [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ConsoleActions.groovy:201-209](), [subprojects/groovy-console/src/main/groovy/groovy/console/ui/Console.groovy:141-144]()

## AST Browser

The AST Browser is a specialized tool within the console for visualizing the internal representation of Groovy code during different stages of compilation [subprojects/groovy-console/src/main/groovy/groovy/console/ui/AstBrowser.groovy:64-69]().

### Key Components
*   **AstBrowser**: The top-level GUI class that manages the tree view and auxiliary panes for bytecode and ASMifier output [subprojects/groovy-console/src/main/groovy/groovy/console/ui/AstBrowser.groovy:75-76]().
*   **ScriptToTreeNodeAdapter**: Converts Groovy source code into a Swing `TreeNode` hierarchy by visiting the AST nodes [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ScriptToTreeNodeAdapter.groovy:117-128]().
*   **AstNodeToScriptAdapter**: A "decompilation" utility that takes AST nodes and generates a Groovy script representation, allowing users to see how code looks after specific transformations (e.g., after `@CompileStatic`) [subprojects/groovy-console/src/main/groovy/groovy/console/ui/AstNodeToScriptAdapter.groovy:108-113]().

### Compilation Phase Inspection
The browser allows users to select a `CompilePhase` (e.g., `PARSING`, `SEMANTIC_ANALYSIS`, `CANONICALIZATION`, `CLASS_GENERATION`) to observe how the AST evolves [subprojects/groovy-console/src/main/groovy/groovy/console/ui/AstBrowser.groovy:153-168]().

**AST Visualization Logic**
```mermaid
classDiagram
    class AstBrowser {
        +run(Closure script)
        -jTree
        -bytecodeView
        -asmifierView
    }
    class ScriptToTreeNodeAdapter {
        +compile(String script, int phase) TreeNode
        -nodeMaker: AstBrowserNodeMaker
    }
    class AstNodeToScriptAdapter {
        +compileToScript(String script, int phase) String
    }
    class GeneratedBytecodeAwareGroovyClassLoader {
        +getBytecode(String className) byte[]
    }

    AstBrowser --> ScriptToTreeNodeAdapter : uses to build tree
    AstBrowser --> AstNodeToScriptAdapter : uses for source view
    AstBrowser --> GeneratedBytecodeAwareGroovyClassLoader : captures class bytes
```
Sources: [subprojects/groovy-console/src/main/groovy/groovy/console/ui/AstBrowser.groovy:75-79](), [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ScriptToTreeNodeAdapter.groovy:117-128](), [subprojects/groovy-console/src/main/groovy/groovy/console/ui/AstNodeToScriptAdapter.groovy:112-113]()

## Object Browser

The Object Browser provides a runtime inspection GUI for Java and Groovy objects [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ObjectBrowser.groovy:47-53](). It uses the `groovy.inspect.Inspector` class to extract information about an object's fields, properties, and methods [subprojects/groovy-console/src/main/groovy/groovy/inspect/Inspector.java]().

*   **Inspection Tables**: Displays data in categorized tables: Fields, Methods, Meta Methods, and Collection/Map contents [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ObjectBrowser.groovy:68-77]().
*   **Navigation**: Supports a "breadcrumb" path and a card layout to drill down into object properties (e.g., inspecting a field of an object opens a new view) [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ObjectBrowser.groovy:58-63]().

Sources: [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ObjectBrowser.groovy:54-84](), [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ObjectBrowser.groovy:157-180]()

## Syntax Highlighting and Theme Management

The console supports sophisticated syntax highlighting and a flexible theme system that adapts to light, dark, and system appearances [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ThemeManager.groovy:37-51]().

### Smart Highlighting
Syntax highlighting is implemented via two mechanisms:
1.  **GroovyFilter**: A regex-based highlighter for legacy support [subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/GroovyFilter.java]().
2.  **SmartDocumentFilter**: An ANTLR4-based highlighter that uses the `GroovyLangLexer` to provide precise token-based coloring [subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/SmartDocumentFilter.java:132-136](). It maps ANTLR tokens (like `CLASS`, `DEF`, `GStringBegin`) to theme styles [subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/SmartDocumentFilter.java:52-128]().

### Theme Manager
The `ThemeManager` handles the application of `FlatLaf` (Flat Light/Dark) look-and-feel and manages user preferences for colors and fonts [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ThemeManager.groovy:94-102]().

| Feature | Implementation |
| :--- | :--- |
| **Themes** | `LIGHT`, `DARK`, `SYSTEM` [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ThemeManager.groovy:44-51]() |
| **Persistence** | `java.util.prefs.Preferences` [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ThemeManager.groovy:53]() |
| **OS Integration** | Probes macOS for dark mode to match system appearance [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ThemeManager.groovy:124-127]() |
| **Styling** | Maps style keys to `StyleConstants` for `JTextPane` [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ThemeManager.groovy:172-186]() |

Sources: [subprojects/groovy-console/src/main/groovy/groovy/console/ui/ThemeManager.groovy:37-160](), [subprojects/groovy-console/src/main/groovy/groovy/console/ui/text/SmartDocumentFilter.java:136-140]()

---

# Page: GroovyDoc (groovy-groovydoc)

# GroovyDoc (groovy-groovydoc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-logic/src/main/groovy/org.apache.groovy-common.gradle](build-logic/src/main/groovy/org.apache.groovy-common.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-doc-aggregator.gradle](build-logic/src/main/groovy/org.apache.groovy-doc-aggregator.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-documented.gradle](build-logic/src/main/groovy/org.apache.groovy-documented.gradle)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/DistributionExtension.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/DistributionExtension.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/DocGDK.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/DocGDK.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/GenerateGDKMocks.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/GenerateGDKMocks.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/GroovydocAntExtension.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/GroovydocAntExtension.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/GroovydocAntPlugin.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/GroovydocAntPlugin.groovy)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovydoc.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovydoc.java)
- [subprojects/groovy-ant/src/test/groovy/org/codehaus/groovy/ant/GroovydocExcludeTest.groovy](subprojects/groovy-ant/src/test/groovy/org/codehaus/groovy/ant/GroovydocExcludeTest.groovy)
- [subprojects/groovy-groovydoc/src/main/groovy/org/codehaus/groovy/tools/groovydoc/Main.groovy](subprojects/groovy-groovydoc/src/main/groovy/org/codehaus/groovy/tools/groovydoc/Main.groovy)
- [subprojects/groovy-groovydoc/src/main/java/org/apache/groovy/antlr/GroovydocVisitor.java](subprojects/groovy-groovydoc/src/main/java/org/apache/groovy/antlr/GroovydocVisitor.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/groovydoc/GroovyClassDoc.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/groovydoc/GroovyClassDoc.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/groovydoc/GroovyRootDoc.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/groovydoc/GroovyRootDoc.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/ClassTree.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/ClassTree.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/FileOutputTool.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/FileOutputTool.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyDocTool.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyDocTool.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyDocWriter.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyDocWriter.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyRootDocBuilder.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyRootDocBuilder.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/MarkdownRenderer.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/MarkdownRenderer.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/MockOutputTool.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/MockOutputTool.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/OutputTool.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/OutputTool.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/SimpleGroovyClassDoc.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/SimpleGroovyClassDoc.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/SimpleGroovyDoc.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/SimpleGroovyDoc.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/SimpleGroovyRootDoc.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/SimpleGroovyRootDoc.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/TagRenderer.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/TagRenderer.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/antlr4/GroovyDocParser.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/antlr4/GroovyDocParser.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/antlr4/GroovydocJavaVisitor.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/antlr4/GroovydocJavaVisitor.java)
- [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/gstringTemplates/GroovyDocTemplateInfo.java](subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/gstringTemplates/GroovyDocTemplateInfo.java)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/Main.properties](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/Main.properties)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/classLevel/classDocName.html](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/classLevel/classDocName.html)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/packageLevel/package-frame.html](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/packageLevel/package-frame.html)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/packageLevel/package-summary.html](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/packageLevel/package-summary.html)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/packageLevel/package-tree.html](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/packageLevel/package-tree.html)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/allclasses-frame.html](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/allclasses-frame.html)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/deprecated-list.html](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/deprecated-list.html)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/help-doc.html](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/help-doc.html)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/index-all.html](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/index-all.html)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/overview-frame.html](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/overview-frame.html)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/overview-summary.html](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/overview-summary.html)
- [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/overview-tree.html](subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/overview-tree.html)
- [subprojects/groovy-groovydoc/src/spec/doc/groovydoc.adoc](subprojects/groovy-groovydoc/src/spec/doc/groovydoc.adoc)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/GroovyDocTest.java](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/GroovyDocTest.java)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/GroovyDocToolTest.java](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/GroovyDocToolTest.java)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/SimpleGroovyClassDocTests.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/SimpleGroovyClassDocTests.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/ClassWithMarkdownCodeFence.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/ClassWithMarkdownCodeFence.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/ClassWithMarkdownDoc.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/ClassWithMarkdownDoc.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/ClassWithValueTag.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/ClassWithValueTag.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/GroovyInterface1.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/GroovyInterface1.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/GroovyInterfaceWithMultipleInterfaces.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/GroovyInterfaceWithMultipleInterfaces.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/JavaClassWithDiamond.java](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/JavaClassWithDiamond.java)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/a/Base.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/a/Base.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/a/DescendantA.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/a/DescendantA.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/a/DescendantC.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/a/DescendantC.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/a/DescendantD.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/a/DescendantD.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/b/Base.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/b/Base.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/b/DescendantB.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/b/DescendantB.groovy)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/records/Record.java](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/records/Record.java)
- [subprojects/groovy-groovydoc/src/test/resources/groovydoc/groovyDocTests.xml](subprojects/groovy-groovydoc/src/test/resources/groovydoc/groovyDocTests.xml)
- [subprojects/groovy-test/src/main/groovy/groovy/test/GroovyShellTestCase.groovy](subprojects/groovy-test/src/main/groovy/groovy/test/GroovyShellTestCase.groovy)
- [subprojects/groovy-test/src/main/groovy/groovy/test/JavadocAssertionTestBuilder.groovy](subprojects/groovy-test/src/main/groovy/groovy/test/JavadocAssertionTestBuilder.groovy)
- [subprojects/groovy-test/src/main/groovy/groovy/test/StringTestUtil.groovy](subprojects/groovy-test/src/main/groovy/groovy/test/StringTestUtil.groovy)
- [subprojects/groovy-test/src/test/groovy/groovy/test/JavadocAssertionTestBuilderTest.groovy](subprojects/groovy-test/src/test/groovy/groovy/test/JavadocAssertionTestBuilderTest.groovy)

</details>



GroovyDoc is the documentation generation tool for the Groovy ecosystem. It functions similarly to Javadoc but is designed to handle both Groovy and Java source files, supporting Groovy-specific features like properties, traits, and GString-based HTML templates [subprojects/groovy-groovydoc/src/spec/doc/groovydoc.adoc:24-26]().

## System Architecture

The GroovyDoc generation process follows a pipeline: source files are parsed into an internal documentation model, which is then processed by a tag renderer and finally merged with HTML templates.

### Data Flow and Pipeline

Documentation generation is orchestrated by the `GroovyDocTool` [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyDocTool.java:1](). It manages the lifecycle from parsing source directories to rendering the final output.

1.  **Discovery**: Source files are identified based on provided source paths and package exclusions [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/Main.groovy:112-153]().
2.  **Parsing**: The `GroovyRootDocBuilder` uses specialized visitors to extract metadata from source files [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyRootDocBuilder.java:1]().
3.  **Model Building**: Metadata is stored in a tree of `SimpleGroovyDoc` implementations (e.g., `SimpleGroovyClassDoc`, `SimpleGroovyPackageDoc`) [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/SimpleGroovyClassDoc.java:53]().
4.  **Tag Rendering**: The `TagRenderer` processes Javadoc-style tags (like `{@link}` or `@param`) and handles Markdown conversion for JEP 467-style comments [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/TagRenderer.java:46-59]().
5.  **Output Generation**: `GroovyDocWriter` uses `GStringTemplateEngine` to apply HTML templates to the documentation model [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyDocWriter.java:1]().

### GroovyDoc Component Mapping

The following diagram maps high-level documentation concepts to the specific classes responsible for their implementation.

**GroovyDoc Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        DocComment["Documentation Comment"]
        ClassDoc["API Documentation"]
        Link["Cross Reference"]
        Template["HTML Layout"]
    end

    subgraph "Code Entity Space"
        DocComment --> GDV["GroovydocVisitor"]
        DocComment --> GJV["GroovydocJavaVisitor"]
        ClassDoc --> SGCD["SimpleGroovyClassDoc"]
        Link --> LA["LinkArgument"]
        Template --> GDTI["GroovyDocTemplateInfo"]
        
        GDV -- "extracts" --> SGCD
        GJV -- "extracts" --> SGCD
        SGCD -- "uses" --> TR["TagRenderer"]
        TR -- "resolves" --> LA
    end
```
Sources: [org/apache/groovy/antlr/GroovydocVisitor.java:78](), [org/codehaus/groovy/tools/groovydoc/antlr4/GroovydocJavaVisitor.java:75](), [org/codehaus/groovy/tools/groovydoc/SimpleGroovyClassDoc.java:53](), [org/codehaus/groovy/tools/groovydoc/TagRenderer.java:91](), [org/codehaus/groovy/tools/groovydoc/LinkArgument.java:1](), [org/codehaus/groovy/tools/groovydoc/gstringTemplates/GroovyDocTemplateInfo.java:1]().

## Parsing and Metadata Extraction

GroovyDoc supports two distinct parsing paths depending on the source file type:

*   **Groovy Sources**: Handled by `GroovydocVisitor`, which extends `ClassCodeVisitorSupport`. It traverses the Groovy AST and captures documentation strings associated with `AnnotatedNode` entities [org/apache/groovy/antlr/GroovydocVisitor.java:78-82]().
*   **Java Sources**: Handled by `GroovydocJavaVisitor`, which utilizes the `JavaParser` library to traverse Java source code and extract Javadoc comments [org/codehaus/groovy/tools/groovydoc/antlr4/GroovydocJavaVisitor.java:75-76]().

### Documented Model

The internal model is rooted at `GroovyRootDoc` [org/codehaus/groovy/groovydoc/GroovyRootDoc.java:1](). Key classes include:
*   `SimpleGroovyClassDoc`: Represents a class, interface, enum, or trait. It tracks constructors, fields, properties, and methods [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/SimpleGroovyClassDoc.java:89-93]().
*   `SimpleGroovyDoc`: The base class that handles raw comment text and tag calculation via `calculateTags` [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/SimpleGroovyDoc.java:35-205]().

## Rendering and Templates

GroovyDoc uses GString-based HTML templates located in `org.codehaus.groovy.tools.groovydoc.gstringTemplates` [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/gstringTemplates/GroovyDocTemplateInfo.java:1]().

### Template Categories
| Level | Template Files | Purpose |
| :--- | :--- | :--- |
| **Top Level** | `index-all.html`, `overview-summary.html` | Global index and package overview [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/topLevel/index-all.html:22-38]() |
| **Package Level** | `package-summary.html`, `package-tree.html` | Package-specific class lists and hierarchies |
| **Class Level** | `classDocName.html` | Individual API pages for classes/interfaces [subprojects/groovy-groovydoc/src/main/resources/org/codehaus/groovy/tools/groovydoc/gstringTemplates/classLevel/classDocName.html:26-87]() |

### Tag Processing
The `TagRenderer` class performs a single-pass tokenization of doc comments. It handles:
*   **Inline Tags**: `{@link}`, `{@code}`, `{@literal}`, `{@value}`, and `{@inheritDoc}` [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/TagRenderer.java:51-59]().
*   **Block Tags**: `@param`, `@return`, `@throws`, `@since`, and custom tags like `@apiNote` or `@implSpec` [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/TagRenderer.java:61-65]().
*   **Markdown**: Detection of `///` comments and routing them through `MarkdownRenderer` [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/SimpleGroovyDoc.java:74-78]().

## Tool Integration

GroovyDoc is exposed through multiple interfaces for different build environments.

### Ant Task
The `org.codehaus.groovy.ant.Groovydoc` class provides the Ant task implementation. It allows configuration of source paths, destination directories, and documentation scope (public, protected, etc.) [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovydoc.java:48-63]().

### Command Line Interface (CLI)
The `Main` class provides a CLI entry point using `CliBuilderInternal` to parse options such as `-destdir`, `-author`, and `-windowtitle` [subprojects/groovy-groovydoc/src/main/groovy/org/codehaus/groovy/tools/groovydoc/Main.groovy:32-115]().

### GroovyDoc Execution Flow
The following diagram illustrates the execution flow when running GroovyDoc via the Ant task or CLI.

**GroovyDoc Execution Flow**
```mermaid
sequenceDiagram
    participant User as BuildTool/CLI
    participant GT as GroovyDocTool
    participant RB as GroovyRootDocBuilder
    participant V as Visitor (GDV/GJV)
    participant W as GroovyDocWriter

    User->>GT: execute(sources, dest)
    GT->>RB: buildRoot(sources)
    loop For each source file
        RB->>V: visit(file)
        V-->>RB: return SimpleGroovyClassDoc
    end
    RB-->>GT: return GroovyRootDoc
    GT->>W: writeToOutput(rootDoc, outputTool)
    loop For each template
        W->>W: applyTemplate(template, model)
    end
    W-->>User: Generation Complete
```
Sources: [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyDocTool.java:1](), [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyRootDocBuilder.java:1](), [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyDocWriter.java:1]().

## Advanced Features

*   **Syntax Highlighting**: GroovyDoc supports Prism.js for syntax highlighting in code blocks. This can be configured via the `syntaxHighlighter` property [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovydoc.java:75]().
*   **External Links**: `LinkArgument` allows linking to external API documentation (e.g., JDK Javadoc). It supports JPMS-style module URLs [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/GroovyDocToolTest.java:117-129]().
*   **Internal Members**: Members annotated with `groovy.transform.Internal` can be excluded from the generated documentation unless `showInternal` is set to true [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovydoc.java:197-200]().
*   **Markdown Support**: Per JEP 467, comments starting with `///` are treated as CommonMark Markdown [subprojects/groovy-groovydoc/src/spec/doc/groovydoc.adoc:67-72]().

Sources:
* [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/GroovyDocTool.java:1]()
* [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/SimpleGroovyClassDoc.java:53-132]()
* [subprojects/groovy-groovydoc/src/main/java/org/apache/groovy/antlr/GroovydocVisitor.java:78-160]()
* [subprojects/groovy-groovydoc/src/main/java/org/codehaus/groovy/tools/groovydoc/TagRenderer.java:46-115]()
* [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovydoc.java:48-117]()
* [subprojects/groovy-groovydoc/src/main/groovy/org/codehaus/groovy/tools/groovydoc/Main.groovy:32-115]()
* [subprojects/groovy-groovydoc/src/spec/doc/groovydoc.adoc:24-190]()

---

# Page: Compiler Tools and Ant Integration

# Compiler Tools and Ant Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [notices/NOTICE-BASE](notices/NOTICE-BASE)
- [notices/NOTICE-BINZIP](notices/NOTICE-BINZIP)
- [notices/NOTICE-GROOID](notices/NOTICE-GROOID)
- [notices/NOTICE-GROOIDJARJAR](notices/NOTICE-GROOIDJARJAR)
- [notices/NOTICE-JARJAR](notices/NOTICE-JARJAR)
- [notices/NOTICE-SDK](notices/NOTICE-SDK)
- [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy](src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy)
- [src/main/java/groovy/grape/Grape.java](src/main/java/groovy/grape/Grape.java)
- [src/main/java/groovy/ui/GroovyMain.java](src/main/java/groovy/ui/GroovyMain.java)
- [src/main/java/org/codehaus/groovy/control/customizers/builder/CustomizersFactory.java](src/main/java/org/codehaus/groovy/control/customizers/builder/CustomizersFactory.java)
- [src/main/java/org/codehaus/groovy/tools/Compiler.java](src/main/java/org/codehaus/groovy/tools/Compiler.java)
- [src/main/java/org/codehaus/groovy/tools/ErrorReporter.java](src/main/java/org/codehaus/groovy/tools/ErrorReporter.java)
- [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java](src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java)
- [src/main/java/org/codehaus/groovy/tools/GrapeUtil.java](src/main/java/org/codehaus/groovy/tools/GrapeUtil.java)
- [src/main/java/org/codehaus/groovy/tools/StringHelper.java](src/main/java/org/codehaus/groovy/tools/StringHelper.java)
- [src/main/java/org/codehaus/groovy/tools/gse/DependencyTracker.java](src/main/java/org/codehaus/groovy/tools/gse/DependencyTracker.java)
- [src/main/java/org/codehaus/groovy/tools/shell/util/MessageSource.java](src/main/java/org/codehaus/groovy/tools/shell/util/MessageSource.java)
- [src/spec/doc/tools-groovy.adoc](src/spec/doc/tools-groovy.adoc)
- [src/spec/doc/tools-groovyc.adoc](src/spec/doc/tools-groovyc.adoc)
- [src/test/groovy/bugs/DirectMethodCallWithVargsTest.groovy](src/test/groovy/bugs/DirectMethodCallWithVargsTest.groovy)
- [src/test/groovy/org/codehaus/groovy/tools/GrapeUtilTest.java](src/test/groovy/org/codehaus/groovy/tools/GrapeUtilTest.java)
- [subprojects/groovy-ant/src/main/groovy/groovy/ant/FileNameFinder.groovy](subprojects/groovy-ant/src/main/groovy/groovy/ant/FileNameFinder.groovy)
- [subprojects/groovy-ant/src/main/java/groovy/ant/AntBuilder.java](subprojects/groovy-ant/src/main/java/groovy/ant/AntBuilder.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/AntProjectPropertiesDelegate.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/AntProjectPropertiesDelegate.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/CompileTaskSupport.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/CompileTaskSupport.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/FileIterator.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/FileIterator.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/FileScanner.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/FileScanner.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/FileSystemCompilerFacade.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/FileSystemCompilerFacade.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/GenerateStubsTask.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/GenerateStubsTask.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovy.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovy.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovyc.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovyc.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/GroovycTask.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/GroovycTask.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/LoggingHelper.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/LoggingHelper.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/RootLoaderRef.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/RootLoaderRef.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/UberCompileTask.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/UberCompileTask.java)
- [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/VerifyClass.java](subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/VerifyClass.java)
- [subprojects/groovy-ant/src/spec/doc/groovy-ant-task.adoc](subprojects/groovy-ant/src/spec/doc/groovy-ant-task.adoc)
- [subprojects/groovy-ant/src/spec/doc/groovyc-ant-task.adoc](subprojects/groovy-ant/src/spec/doc/groovyc-ant-task.adoc)
- [subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/GroovyTest.xml](subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/GroovyTest.xml)
- [subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/GroovycTest.xml](subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/GroovycTest.xml)
- [subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/GroovycTest1.groovy](subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/GroovycTest1.groovy)
- [subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/GroovycTest2.java](subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/GroovycTest2.java)
- [subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/ParameterMetadataCheck.java](subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/ParameterMetadataCheck.java)
- [subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/params.groovy](subprojects/groovy-ant/src/test-resources/org/codehaus/groovy/ant/params.groovy)
- [subprojects/groovy-ant/src/test/groovy/org/codehaus/groovy/ant/GroovyTest.java](subprojects/groovy-ant/src/test/groovy/org/codehaus/groovy/ant/GroovyTest.java)
- [subprojects/groovy-ant/src/test/groovy/org/codehaus/groovy/ant/GroovycTest.java](subprojects/groovy-ant/src/test/groovy/org/codehaus/groovy/ant/GroovycTest.java)
- [subprojects/groovy-console/NOTICE](subprojects/groovy-console/NOTICE)

</details>



This page details the command-line interfaces and build tool integrations provided by the Groovy ecosystem for compiling and executing Groovy code. It covers the primary compiler entry point, the Ant task infrastructure, joint compilation with Java, and the Grape dependency management CLI.

## Command-Line Compiler (groovyc)

The `groovyc` tool is the command-line equivalent of `javac`. It is implemented primarily by the `FileSystemCompiler` class, which handles argument parsing, configuration of the compilation environment, and execution of the compilation phases.

### Implementation and Data Flow

`FileSystemCompiler` utilizes the `picocli` library to parse command-line options into a `CompilationOptions` object [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:178-180](). These options are then converted into a `CompilerConfiguration` [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:185]().

The compiler supports several key operational modes:
*   **Standard Compilation**: Uses `CompilationUnit` to process `.groovy` files.
*   **Joint Compilation**: Uses `JavaAwareCompilationUnit` to handle mixed Groovy and Java sources [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:86-87]().
*   **Configuration Scripts**: Supports advanced compiler setup via a Groovy DSL script provided via `--configscript` [src/spec/doc/tools-groovyc.adoc:53]().

### Compilation Process Diagram

This diagram illustrates how the `FileSystemCompiler` bridges the CLI input to the core `CompilationUnit`.

```mermaid
graph TD
    subgraph "CLI Space"
        ARGS["String[] args"]
        OPTS["FileSystemCompiler.CompilationOptions"]
    end

    subgraph "Code Entity Space"
        FSC["org.codehaus.groovy.tools.FileSystemCompiler"]
        CC["org.codehaus.groovy.control.CompilerConfiguration"]
        CU["org.codehaus.groovy.control.CompilationUnit"]
        JACU["org.codehaus.groovy.tools.javac.JavaAwareCompilationUnit"]
    end

    ARGS -->|"parsed by picocli"| FSC
    FSC -->|"populates"| OPTS
    OPTS -->|"toCompilerConfiguration()"| CC
    CC --> FSC
    FSC -->|"if jointCompilationOptions != null"| JACU
    FSC -->|"else"| CU
    JACU -.->|"extends"| CU
```
**Sources:** [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:57-91](), [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:178-185]()

## Ant Integration

Groovy provides a comprehensive suite of Ant tasks within the `groovy-ant` module. The two primary tasks are `<groovyc>` for compilation and `<groovy>` for script execution.

### The groovyc Task

The `Groovyc` task (class `org.codehaus.groovy.ant.Groovyc`) extends Ant's `MatchingTask` and provides a wrapper around `FileSystemCompiler` [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovyc.java:181](). It supports features like:
*   **Dependency Tracking**: 결정s which files need recompilation based on timestamps [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovyc.java:137-139]().
*   **Forking**: Can execute the compiler in a separate JVM process [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovyc.java:116]().
*   **Joint Compilation**: Supports a nested `<javac>` element to configure the Java compiler for mixed-source projects [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovyc.java:133-134]().

### The groovy Task

The `<groovy>` task (class `org.codehaus.groovy.ant.Groovy`) allows executing Groovy code directly within an Ant build file [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovy.java:78]().

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Bindings** | Automatically provides `ant`, `project`, and `properties` to the script | `org.codehaus.groovy.ant.Groovy` [subprojects/groovy-ant/src/spec/doc/groovy-ant-task.adoc:162-171]() |
| **Forking** | Executes the script in a new JVM | `setFork(boolean)` [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovy.java:147-149]() |
| **Classpath** | Supports nested `<classpath>` or `classpathref` | `setClasspath(Path)` [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovy.java:120]() |

**Sources:** [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovyc.java:181](), [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovy.java:78](), [subprojects/groovy-ant/src/spec/doc/groovy-ant-task.adoc:114-133]()

## Joint Compilation

Joint compilation allows Groovy and Java files to coexist and reference each other in a single build step. This is handled by `JavaAwareCompilationUnit`.

1.  **Stub Generation**: The compiler first generates Java "stubs" (skeleton Java files) from Groovy sources.
2.  **Java Compilation**: The Java compiler (`javac`) is invoked to compile the stubs and actual Java source files together.
3.  **Groovy Compilation**: The Groovy compiler completes the compilation of Groovy sources, now able to resolve references to the compiled Java classes.

In Ant, this is configured by nesting a `<javac>` tag inside `<groovyc>`:
[subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovyc.java:169-172]()

**Sources:** [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:86-87](), [subprojects/groovy-ant/src/main/java/org/codehaus/groovy/ant/Groovyc.java:122]()

## Groovy Script Runner (groovy CLI)

The `groovy` command (implemented in `groovy.ui.GroovyMain`) is used to run Groovy scripts. It handles CLI arguments like `-e` (execute inline script), `-p` (process files line-by-line), and `-l` (listen on a socket) [src/main/java/groovy/ui/GroovyMain.java:82-101]().

Internally, it uses `GroovyShell` to execute the code and `picocli` to manage its extensive command-line interface [src/main/java/groovy/ui/GroovyMain.java:143-150]().

**Sources:** [src/main/java/groovy/ui/GroovyMain.java:69-110]()

## Grape Dependency Manager CLI

Grape is Groovy's infrastructure for managing runtime dependencies. While often used via the `@Grab` annotation, it also provides a command-line tool `grape` implemented in `org.codehaus.groovy.tools.GrapeMain` [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:35]().

### Grape CLI Architecture

The CLI is structured as a series of subcommands managed by `picocli`:

```mermaid
graph TD
    subgraph "Code Entity Space: GrapeMain"
        GM["org.codehaus.groovy.tools.GrapeMain"]
        INST["org.codehaus.groovy.tools.GrapeMain$Install"]
        UNINST["org.codehaus.groovy.tools.GrapeMain$Uninstall"]
        LIST["org.codehaus.groovy.tools.GrapeMain$ListCommand"]
        RESOLVE["org.codehaus.groovy.tools.GrapeMain$Resolve"]
    end

    subgraph "External Logic"
        G_API["groovy.grape.Grape"]
    end

    GM -->|"subcommand"| INST
    GM -->|"subcommand"| UNINST
    GM -->|"subcommand"| LIST
    GM -->|"subcommand"| RESOLVE

    INST -->|"calls"| G_API
    UNINST -->|"calls"| G_API
    LIST -->|"calls"| G_API
    RESOLVE -->|"calls"| G_API
```

### Key Subcommands
*   **install**: Downloads and installs a module into the local Grape cache [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:152-155]().
*   **uninstall**: Removes a specific version of a module from the cache [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:33-34]().
*   **list**: Displays currently installed grapes [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:33-34]().
*   **resolve**: Resolves a set of dependencies and prints the resulting classpath [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:33-34]().

**Sources:** [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:33-35](), [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:152-166]()

---

# Page: Integration and Embedding

# Integration and Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/groovy/lang/GroovyClassLoader.java](src/main/java/groovy/lang/GroovyClassLoader.java)
- [src/main/java/groovy/lang/GroovyCodeSource.java](src/main/java/groovy/lang/GroovyCodeSource.java)
- [src/main/java/groovy/lang/GroovyShell.java](src/main/java/groovy/lang/GroovyShell.java)
- [src/main/java/groovy/lang/groovydoc/Groovydoc.java](src/main/java/groovy/lang/groovydoc/Groovydoc.java)
- [src/main/java/groovy/lang/groovydoc/GroovydocTag.java](src/main/java/groovy/lang/groovydoc/GroovydocTag.java)
- [src/main/java/groovy/ui/GroovySocketServer.java](src/main/java/groovy/ui/GroovySocketServer.java)
- [src/main/java/groovy/util/GroovyScriptEngine.java](src/main/java/groovy/util/GroovyScriptEngine.java)
- [src/main/java/groovy/util/ObservableList.java](src/main/java/groovy/util/ObservableList.java)
- [src/main/java/groovy/util/ObservableMap.java](src/main/java/groovy/util/ObservableMap.java)
- [src/main/java/groovy/util/ObservableSet.java](src/main/java/groovy/util/ObservableSet.java)
- [src/main/java/org/apache/groovy/internal/util/ReevaluatingReference.java](src/main/java/org/apache/groovy/internal/util/ReevaluatingReference.java)
- [src/spec/test/AsyncAwaitSpecTest.groovy](src/spec/test/AsyncAwaitSpecTest.groovy)
- [src/test/groovy/bugs/groovy9742/Bar.groovy](src/test/groovy/bugs/groovy9742/Bar.groovy)
- [src/test/groovy/bugs/groovy9742/CustomGroovyClassLoader.java](src/test/groovy/bugs/groovy9742/CustomGroovyClassLoader.java)
- [src/test/groovy/bugs/groovy9742/DelegatingGroovyClassLoader.java](src/test/groovy/bugs/groovy9742/DelegatingGroovyClassLoader.java)
- [src/test/groovy/bugs/groovy9742/Foo.groovy](src/test/groovy/bugs/groovy9742/Foo.groovy)
- [src/test/groovy/bugs/groovy9742/Groovy9742.groovy](src/test/groovy/bugs/groovy9742/Groovy9742.groovy)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptExtensions.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptExtensions.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptStaticExtensions.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptStaticExtensions.java)
- [subprojects/groovy-jsr223/src/test/groovy/org/codehaus/groovy/jsr223/JSR223Test.groovy](subprojects/groovy-jsr223/src/test/groovy/org/codehaus/groovy/jsr223/JSR223Test.groovy)
- [subprojects/groovy-jsr223/src/test/java/org/codehaus/groovy/jsr223/JSR223SecurityTest.java](subprojects/groovy-jsr223/src/test/java/org/codehaus/groovy/jsr223/JSR223SecurityTest.java)

</details>



This section provides a high-level overview of how Groovy can be embedded and integrated into Java applications. Groovy is designed with interoperability and dynamic embedding in mind, offering multiple APIs and mechanisms for invoking Groovy code, compiling scripts on the fly, integrating with Java's scripting frameworks, and managing runtime dependencies. Key components include the `GroovyClassLoader` and `GroovyShell` for dynamic code loading and execution, Java's standardized JSR-223 scripting engine interfaces, compilation customization options, and the Grape system for automatic dependency resolution.

For detailed technical information, consult the child pages dedicated to each topic:
- [GroovyClassLoader and GroovyShell](#9.1)
- [JSR-223 Scripting Engine](#9.2)
- [Grape Dependency Manager](#9.3)

---

## 9.1 GroovyClassLoader and GroovyShell: Dynamic Class Loading and Script Execution

### Overview
At the core of Groovy's integration capabilities are the `GroovyClassLoader` and `GroovyShell` classes which facilitate dynamic Groovy code compilation, class loading, and script execution from within Java applications.

- **GroovyClassLoader** is a specialized class loader that compiles Groovy source code into Java bytecode and loads the resulting classes dynamically at runtime. It maintains internal caches of compiled classes to optimize reuse and provides fine control over the compilation environment and classpath. It supports recompilation of scripts and classes if needed, making it suitable for dynamic scripting environments. Typical usage involves loading Groovy source, compiling it, and then instantiating or invoking methods reflectively.

- **GroovyShell** offers an easy-to-use interface wrapping around `GroovyClassLoader`. It manages script bindings (variables accessible to the script), compiler configurations, and class loading. The shell can evaluate arbitrary Groovy scripts either from strings, readers, or files. It supports creating nested shells (child shells) that inherit contexts or have customized loaders/configurations, enabling sandboxing or different class loading policies.

- **GroovyScriptEngine** focuses on file/resource-based script execution with dependency tracking. It detects changes in scripts and dependent scripts, recompiling them as necessary. This engine is useful for scenarios where Groovy scripts form a modular set with complex dependencies.

- **Compilation Customizers** are mechanisms that allow embedding applications to modify the Groovy compilation process programmatically. They can inject imports, restrict certain language features for sandboxing, or add bytecode instrumentation. These customizers can be attached to the compiler configuration used by `GroovyClassLoader` or `GroovyShell` to customize behavior globally or per script.

### Key Interactions

```mermaid
flowchart TD
  A[Java Application] -->|Uses| B[GroovyShell]
  B -->|Wraps| C[GroovyClassLoader]
  C -->|Compiles source| D[Groovy Compiler]
  D -->|Generates bytecode| E[Groovy Classes]
  B -->|Executes scripts| F[Groovy Script Instances]
  C -->|Supports| G[Compilation Customizers]
  H[GroovyScriptEngine] -->|Monitors and recompiles| E
  H -->|Delegates loading to| C
```

This diagram depicts how a Java application uses `GroovyShell` to execute scripting commands, which internally uses `GroovyClassLoader` to compile and load Groovy classes dynamically. The `GroovyScriptEngine` provides file-based script execution capabilities with dependency tracking and recompilation. Compilation customizers mediate the compilation process by adding constraints, imports, or instrumentation.

For implementation details and advanced usage examples, see [GroovyClassLoader and GroovyShell](#9.1).

---

## 9.2 JSR-223 Scripting Engine: Standardized Java Scripting API Integration

### Overview
Groovy integrates seamlessly with the Java Scripting API (JSR-223), enabling Groovy scripts to be executed in any Java environment that supports scripting engines. This integration exposes Groovy as a `ScriptEngine` implementation via classes:

- **GroovyScriptEngineImpl**: The core implementation of the `javax.script.ScriptEngine` interface for Groovy. It supports both evaluation and compilation of Groovy scripts, script caching, and invocation of methods/functions within scripts. It maintains an internal `GroovyClassLoader` and leverages the Groovy runtime to execute script code adhering to JSR-223 contracts.

- **GroovyScriptEngineFactory**: Provides metadata and factory logic for creating `GroovyScriptEngineImpl` instances. This includes language name, version, supported file extensions, and MIME types. It allows discovery and automatic integration of Groovy scripting engines through the standard `ScriptEngineManager`.

- **GroovyCompiledScript**: Represents a compiled Groovy script that can be executed multiple times efficiently without recompilation, conforming to the `CompiledScript` abstraction in JSR-223.

### Features and Benefits

* **Script Evaluation:** Arbitrary Groovy code can be submitted as strings or readers and executed within a script context.

* **Compilation:** Scripts can be compiled once and executed multiple times, improving performance in repeated execution scenarios.

* **Invocable Interface:** Methods and functions defined in Groovy scripts can be invoked dynamically through the `Invocable` interface.

* **Context Integration:** Script variables and output writers can be controlled via the `ScriptContext`, supporting fine control over execution environments and result handling.

* **Script Caching:** Groovy caches compiled classes of scripts internally to avoid unnecessary recompilation when the same script source is reused.

### JSR-223 Groovy Engine in Architectural Context

```mermaid
flowchart TD
  subgraph JSR223 API
    A[ScriptEngineManager] --> B[GroovyScriptEngineFactory]
    B --> C[GroovyScriptEngineImpl]
    C --> D[GroovyClassLoader]
    C -->|Evaluate/Compile scripts| E[Groovy Runtime]
  end

  F[Java Application] -->|Obtain ScriptEngine| A
  F -->|Invoke eval()/invokeFunction()| C
  C -->|Executes compiled bytecode| E
```

Here, the Java application obtains and interacts with Groovy via the standard `ScriptEngineManager`. The `GroovyScriptEngineFactory` creates Groovy engine instances wrapped in `GroovyScriptEngineImpl`. This engine manages compilation, caching, and script execution by utilizing `GroovyClassLoader` and the Groovy runtime.

For further technical exposition and API usage, refer to [JSR-223 Scripting Engine](#9.2).

---

## 9.3 Grape Dependency Manager: Runtime Dependency Resolution

### Overview
Groovy's Grape (Groovy Adaptable Packaging Engine) is a runtime dependency management system that enables Groovy scripts and applications to declaratively specify and resolve external libraries as dependencies. Grape automates downloading and adding required JAR files to the runtime classpath, simplifying development and deployment of Groovy scripts that use external libraries.

### Core Components

- **@Grab Annotation:** Groovy scripts may declare dependencies using the `@Grab` annotation, specifying group, module, and version identifiers. This instructs Grape to resolve and download dependencies before script execution.

- **GrapeIvy and GrapeMaven Backends:** Internally, Grape integrates with Ivy and Maven repository systems to locate, cache, and download artifacts.

- **grape CLI Tool:** A command-line interface is provided to manage dependencies separately from scripts, allowing pre-fetching or manual interaction with the dependency system.

- **Configuration and Repository Management:** Grape supports configuration files and options to specify repositories, proxies, and caching behaviors.

### Integration Workflow

1. At runtime, upon detecting `@Grab` dependencies, Grape invokes the appropriate backend to resolve and download missing artifacts.

2. Dependencies are cached in a local repository directory for reuse.

3. The downloaded libraries are added to the running classloader, making their classes available to the executing Groovy script.

### Conceptual Flow

```mermaid
flowchart TD
  A[Groovy Script with @Grab] -->|Dependency declaration| B[Grape Dependency Manager]
  B -->|Resolve| C[Remote Ivy/Maven Repositories]
  C -->|Download| D[Local Cache]
  D -->|Add to Classpath| E[GroovyClassLoader]
  E -->|Enables| F[Script Execution with Dependencies]
```

This diagram shows how Grape captures dependency declarations from Groovy scripts, performs runtime resolution and caching, and dynamically updates the classloader to include necessary libraries.

For comprehensive guidance on Grape usage and internals, see [Grape Dependency Manager](#9.3).

---

# Summary and Relationships

Groovy's embedding and integration offer a comprehensive toolkit for Java developers to dynamically compile, execute, and manage Groovy scripts and classes. The fundamental `GroovyClassLoader` and `GroovyShell` provide flexible mechanisms to load and run Groovy code programmatically, supported by compilation customization for advanced use cases. Groovy extends Java's scripting infrastructure through JSR-223, providing a standardized API compatible with any Java scripting-aware platform or tool. Runtime dependency management is simplified via Grape, enabling automatic inclusion of external libraries.

Collectively, these components enable Groovy to serve as a powerful, embeddable dynamic language atop the JVM, seamlessly integrating with Java applications, build systems, and tools.

```mermaid
graph TD
  subgraph "Groovy Integration and Embedding"
    A[Java Application]

    subgraph "Dynamic Compilation & Execution"
      B[GroovyClassLoader]
      C[GroovyShell]
      D[Compilation Customizers]
      E[GroovyScriptEngine]
    end

    subgraph "Standard Java Scripting API"
      F[GroovyScriptEngineFactory] --> G[GroovyScriptEngineImpl] --> B
      G --> H[GroovyCompiledScript]
    end

    subgraph "Runtime Dependency Management"
      I[Grape Dependency Manager] --> J[Dependency Resolvers (Ivy/Maven)]
      J --> K[Local Cache & Classpath Update] --> B
    end

    A --> C
    A --> G
    A --> I

    C --> B
    E --> B
  end

  style A fill:none,stroke:none
  style B fill:none,stroke:none
  style C fill:none,stroke:none
  style D fill:none,stroke:none
  style E fill:none,stroke:none
  style F fill:none,stroke:none
  style G fill:none,stroke:none
  style H fill:none,stroke:none
  style I fill:none,stroke:none
  style J fill:none,stroke:none
  style K fill:none,stroke:none
```

---

# References

- `GroovyClassLoader` - dynamic Groovy class compilation and loading with caching and recompilation support [src/main/java/groovy/lang/GroovyClassLoader.java:81-312]().
- `GroovyShell` - Groovy scripting shell managing bindings, compilation configuration, and execution of Groovy scripts [src/main/java/groovy/lang/GroovyShell.java:48-207]().
- `GroovyScriptEngine` - resource based script execution with dependency tracking and dynamic recompilation [src/main/java/groovy/util/GroovyScriptEngine.java:58-347]().
- `GroovyScriptEngineImpl` - JSR-223 ScriptEngine implementation for Groovy integrating with Java scripting framework [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java:47-228]().
- `GroovyScriptEngineFactory` - factory for creating JSR-223 Groovy script engines and exposing metadata [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java:47-186]().
- `GroovyCompiledScript` - compiled Groovy script wrapper supporting repeated evaluation in JSR-223 [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java:48-97]().

For detailed discussion and usage patterns, please visit the child pages:
- [GroovyClassLoader and GroovyShell](#9.1)
- [JSR-223 Scripting Engine](#9.2)
- [Grape Dependency Manager](#9.3)

---

Sources:  
[src/main/java/groovy/lang/GroovyClassLoader.java:81-312](),  
[src/main/java/groovy/lang/GroovyShell.java:48-207](),  
[src/main/java/groovy/util/GroovyScriptEngine.java:58-347](),  
[subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java:47-228](),  
[subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java:47-186](),  
[subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java:48-97]()

---

# Page: GroovyClassLoader and GroovyShell

# GroovyClassLoader and GroovyShell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [THREAT_MODEL.md](THREAT_MODEL.md)
- [notices/concurrentreferencehashmap-SRC.txt](notices/concurrentreferencehashmap-SRC.txt)
- [src/main/java/groovy/lang/Grab.java](src/main/java/groovy/lang/Grab.java)
- [src/main/java/groovy/lang/GrabConfig.java](src/main/java/groovy/lang/GrabConfig.java)
- [src/main/java/groovy/lang/GrabExclude.java](src/main/java/groovy/lang/GrabExclude.java)
- [src/main/java/groovy/lang/GrabResolver.java](src/main/java/groovy/lang/GrabResolver.java)
- [src/main/java/groovy/lang/Grapes.java](src/main/java/groovy/lang/Grapes.java)
- [src/main/java/groovy/lang/GroovyClassLoader.java](src/main/java/groovy/lang/GroovyClassLoader.java)
- [src/main/java/groovy/lang/GroovyCodeSource.java](src/main/java/groovy/lang/GroovyCodeSource.java)
- [src/main/java/groovy/lang/GroovyShell.java](src/main/java/groovy/lang/GroovyShell.java)
- [src/main/java/groovy/lang/Newify.java](src/main/java/groovy/lang/Newify.java)
- [src/main/java/groovy/lang/annotation/ExtendedElementType.java](src/main/java/groovy/lang/annotation/ExtendedElementType.java)
- [src/main/java/groovy/lang/annotation/ExtendedTarget.java](src/main/java/groovy/lang/annotation/ExtendedTarget.java)
- [src/main/java/groovy/lang/groovydoc/Groovydoc.java](src/main/java/groovy/lang/groovydoc/Groovydoc.java)
- [src/main/java/groovy/lang/groovydoc/GroovydocTag.java](src/main/java/groovy/lang/groovydoc/GroovydocTag.java)
- [src/main/java/groovy/transform/ASTTest.java](src/main/java/groovy/transform/ASTTest.java)
- [src/main/java/groovy/transform/BaseScript.java](src/main/java/groovy/transform/BaseScript.java)
- [src/main/java/groovy/ui/GroovySocketServer.java](src/main/java/groovy/ui/GroovySocketServer.java)
- [src/main/java/groovy/util/GroovyScriptEngine.java](src/main/java/groovy/util/GroovyScriptEngine.java)
- [src/main/java/groovy/util/ObservableList.java](src/main/java/groovy/util/ObservableList.java)
- [src/main/java/groovy/util/ObservableMap.java](src/main/java/groovy/util/ObservableMap.java)
- [src/main/java/groovy/util/ObservableSet.java](src/main/java/groovy/util/ObservableSet.java)
- [src/main/java/org/apache/groovy/internal/util/ReevaluatingReference.java](src/main/java/org/apache/groovy/internal/util/ReevaluatingReference.java)
- [src/main/java/org/apache/groovy/util/concurrent/ConcurrentReferenceHashMap.java](src/main/java/org/apache/groovy/util/concurrent/ConcurrentReferenceHashMap.java)
- [src/main/java/org/apache/groovy/util/concurrent/ManagedIdentityConcurrentMap.java](src/main/java/org/apache/groovy/util/concurrent/ManagedIdentityConcurrentMap.java)
- [src/main/java/org/codehaus/groovy/ast/ClassCodeExpressionTransformer.java](src/main/java/org/codehaus/groovy/ast/ClassCodeExpressionTransformer.java)
- [src/main/java/org/codehaus/groovy/ast/ClassCodeVisitorSupport.java](src/main/java/org/codehaus/groovy/ast/ClassCodeVisitorSupport.java)
- [src/main/java/org/codehaus/groovy/ast/CodeVisitorSupport.java](src/main/java/org/codehaus/groovy/ast/CodeVisitorSupport.java)
- [src/main/java/org/codehaus/groovy/ast/GroovyCodeVisitor.java](src/main/java/org/codehaus/groovy/ast/GroovyCodeVisitor.java)
- [src/main/java/org/codehaus/groovy/ast/ImportNode.java](src/main/java/org/codehaus/groovy/ast/ImportNode.java)
- [src/main/java/org/codehaus/groovy/ast/ModuleNode.java](src/main/java/org/codehaus/groovy/ast/ModuleNode.java)
- [src/main/java/org/codehaus/groovy/ast/expr/ExpressionTransformer.java](src/main/java/org/codehaus/groovy/ast/expr/ExpressionTransformer.java)
- [src/main/java/org/codehaus/groovy/ast/stmt/ExpressionStatement.java](src/main/java/org/codehaus/groovy/ast/stmt/ExpressionStatement.java)
- [src/main/java/org/codehaus/groovy/control/ModuleImportHelper.java](src/main/java/org/codehaus/groovy/control/ModuleImportHelper.java)
- [src/main/java/org/codehaus/groovy/control/customizers/ImportCustomizer.java](src/main/java/org/codehaus/groovy/control/customizers/ImportCustomizer.java)
- [src/main/java/org/codehaus/groovy/control/customizers/SecureASTCustomizer.java](src/main/java/org/codehaus/groovy/control/customizers/SecureASTCustomizer.java)
- [src/main/java/org/codehaus/groovy/control/customizers/builder/ImportCustomizerFactory.java](src/main/java/org/codehaus/groovy/control/customizers/builder/ImportCustomizerFactory.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ThreadManagedMetaBeanProperty.java](src/main/java/org/codehaus/groovy/runtime/metaclass/ThreadManagedMetaBeanProperty.java)
- [src/main/java/org/codehaus/groovy/tools/LoaderConfiguration.java](src/main/java/org/codehaus/groovy/tools/LoaderConfiguration.java)
- [src/main/java/org/codehaus/groovy/tools/RootLoader.java](src/main/java/org/codehaus/groovy/tools/RootLoader.java)
- [src/main/java/org/codehaus/groovy/transform/BaseScriptASTTransformation.java](src/main/java/org/codehaus/groovy/transform/BaseScriptASTTransformation.java)
- [src/spec/doc/core-domain-specific-languages.adoc](src/spec/doc/core-domain-specific-languages.adoc)
- [src/spec/doc/core-getting-started.adoc](src/spec/doc/core-getting-started.adoc)
- [src/spec/doc/core-metaprogramming.adoc](src/spec/doc/core-metaprogramming.adoc)
- [src/spec/doc/core-program-structure.adoc](src/spec/doc/core-program-structure.adoc)
- [src/spec/doc/design-patterns-in-groovy.adoc](src/spec/doc/design-patterns-in-groovy.adoc)
- [src/spec/doc/grape.adoc](src/spec/doc/grape.adoc)
- [src/spec/test/AsyncAwaitSpecTest.groovy](src/spec/test/AsyncAwaitSpecTest.groovy)
- [src/spec/test/ClassDesignASTTransformsTest.groovy](src/spec/test/ClassDesignASTTransformsTest.groovy)
- [src/spec/test/CodeGenerationASTTransformsTest.groovy](src/spec/test/CodeGenerationASTTransformsTest.groovy)
- [src/spec/test/CustomizersTest.groovy](src/spec/test/CustomizersTest.groovy)
- [src/spec/test/DelegatesToSpecTest.groovy](src/spec/test/DelegatesToSpecTest.groovy)
- [src/spec/test/DesignPatternsTest.groovy](src/spec/test/DesignPatternsTest.groovy)
- [src/spec/test/PackageTest.groovy](src/spec/test/PackageTest.groovy)
- [src/spec/test/ScriptsAndClassesSpecTest.groovy](src/spec/test/ScriptsAndClassesSpecTest.groovy)
- [src/spec/test/TestingASTTransformsTest.groovy](src/spec/test/TestingASTTransformsTest.groovy)
- [src/spec/test/gdk/ConfigSlurperTest.groovy](src/spec/test/gdk/ConfigSlurperTest.groovy)
- [src/spec/test/gdk/ExpandoTest.groovy](src/spec/test/gdk/ExpandoTest.groovy)
- [src/spec/test/gdk/ObservableTest.groovy](src/spec/test/gdk/ObservableTest.groovy)
- [src/spec/test/metaprogramming/ASTXFormSpecTest.groovy](src/spec/test/metaprogramming/ASTXFormSpecTest.groovy)
- [src/spec/test/metaprogramming/MyTransformToDebug.groovy](src/spec/test/metaprogramming/MyTransformToDebug.groovy)
- [src/test/groovy/bugs/Groovy4193.groovy](src/test/groovy/bugs/Groovy4193.groovy)
- [src/test/groovy/bugs/Groovy9691.groovy](src/test/groovy/bugs/Groovy9691.groovy)
- [src/test/groovy/bugs/ImportNodeLineNumberTest.groovy](src/test/groovy/bugs/ImportNodeLineNumberTest.groovy)
- [src/test/groovy/bugs/groovy9742/Bar.groovy](src/test/groovy/bugs/groovy9742/Bar.groovy)
- [src/test/groovy/bugs/groovy9742/CustomGroovyClassLoader.java](src/test/groovy/bugs/groovy9742/CustomGroovyClassLoader.java)
- [src/test/groovy/bugs/groovy9742/DelegatingGroovyClassLoader.java](src/test/groovy/bugs/groovy9742/DelegatingGroovyClassLoader.java)
- [src/test/groovy/bugs/groovy9742/Foo.groovy](src/test/groovy/bugs/groovy9742/Foo.groovy)
- [src/test/groovy/bugs/groovy9742/Groovy9742.groovy](src/test/groovy/bugs/groovy9742/Groovy9742.groovy)
- [src/test/groovy/groovy/ImportTest.groovy](src/test/groovy/groovy/ImportTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/customizers/ImportCustomizerTest.groovy](src/test/groovy/org/codehaus/groovy/control/customizers/ImportCustomizerTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/customizers/builder/CompilerCustomizationBuilderTest.groovy](src/test/groovy/org/codehaus/groovy/control/customizers/builder/CompilerCustomizationBuilderTest.groovy)
- [src/test/groovy/org/codehaus/groovy/tools/RootLoaderTest.groovy](src/test/groovy/org/codehaus/groovy/tools/RootLoaderTest.groovy)
- [threat-model.yaml](threat-model.yaml)

</details>



Apache Groovy provides a powerful infrastructure for dynamic compilation, script execution, and application embedding. The core of this infrastructure resides in `GroovyClassLoader`, which handles the lifecycle of generated classes, and `GroovyShell`, which provides a high-level API for evaluating expressions and scripts.

## GroovyClassLoader

`GroovyClassLoader` is a specialized `URLClassLoader` designed to compile Groovy source code into Java classes at runtime. It maintains internal caches to optimize performance and manage the relationship between source files and generated bytecode.

### Key Implementation Details
- **Caching Mechanism**: It utilizes an `EvictableCache` called `classCache` to store loaded classes and a `FlexibleCache` called `sourceCache` to map filenames to classes, bypassing recompilation when possible [src/main/java/groovy/lang/GroovyClassLoader.java:98-103]().
- **Compilation Integration**: When `parseClass` is called, it creates a `CompilationUnit` to drive the Groovy compiler through its various phases [src/main/java/groovy/lang/GroovyClassLoader.java:301-310]().
- **Parent Delegation**: It follows standard ClassLoader delegation but allows for a custom `CompilerConfiguration` to influence how scripts are compiled [src/main/java/groovy/lang/GroovyClassLoader.java:161-173]().

### Class Loading Data Flow
The following diagram illustrates how `GroovyClassLoader` resolves a request for a class from a source file.

**Figure 1: GroovyClassLoader Resolution Flow**
```mermaid
graph TD
    A["loadClass(name)"] --> B{"In classCache?"}
    B -- "Yes" --> C["Return Cached Class"]
    B -- "No" --> D["Parent.loadClass(name)"]
    D -- "Success" --> E["Return Class"]
    D -- "NotFound" --> F["parseClass(source)"]
    F --> G["CompilationUnit.compile()"]
    G --> H["Define Class in JVM"]
    H --> I["Update classCache & sourceCache"]
    I --> J["Return New Class"]
```
Sources: [src/main/java/groovy/lang/GroovyClassLoader.java:81-88](), [src/main/java/groovy/lang/GroovyClassLoader.java:248-270]().

## GroovyShell

`GroovyShell` acts as a facade for running arbitrary Groovy scripts. It encapsulates a `GroovyClassLoader`, a `Binding` (for variable management), and a `CompilerConfiguration`.

### Core Components
- **Binding**: A `groovy.lang.Binding` object that stores variables shared between the host application and the script [src/main/java/groovy/lang/GroovyShell.java:56]().
- **Evaluation**: The `evaluate()` methods parse source code into a `Script` object and then execute its `run()` method [src/main/java/groovy/lang/GroovyShell.java:417-430]().
- **Script Base Class**: Scripts are compiled into classes extending `groovy.lang.Script` by default, though this can be changed via `CompilerConfiguration` [src/spec/doc/core-domain-specific-languages.adoc:168-170]().

### Code Entity Mapping
The following diagram bridges the high-level shell concepts to the specific Java classes and methods in the codebase.

**Figure 2: GroovyShell Entity Mapping**
```mermaid
classDiagram
    class GroovyShell {
        +evaluate(String) Object
        +parse(String) Script
        -loader GroovyClassLoader
        -context Binding
    }
    class Binding {
        +getVariable(String)
        +setVariable(String, Object)
    }
    class Script {
        +run() Object
        +binding Binding
    }
    class CompilerConfiguration {
        +scriptBaseClass String
        +optimizationOptions Map
    }
    GroovyShell --> Binding : "uses context"
    GroovyShell --> GroovyClassLoader : "uses loader"
    GroovyShell ..> Script : "produces"
    GroovyShell --> CompilerConfiguration : "configured by"
```
Sources: [src/main/java/groovy/lang/GroovyShell.java:48-60](), [src/main/java/groovy/lang/GroovyShell.java:159-176](), [src/spec/doc/core-domain-specific-languages.adoc:168-170]().

## GroovyScriptEngine

For applications requiring file-based script management with automatic reloading, `GroovyScriptEngine` provides a more robust solution than `GroovyShell`. It tracks dependencies between scripts and recompiles them if the source files change.

### Features
- **URL-based Loading**: Can load scripts from various sources (filesystem, network) via an array of URLs.
- **Dependency Tracking**: It maintains a graph of script dependencies to ensure that if a library script changes, the main script is reloaded.

## Compilation Customizers

Compilation Customizers allow developers to hook into the compilation process to modify the AST or enforce security constraints. This is critical for sandboxing and creating DSLs.

### Common Customizers
| Customizer | Purpose |
| :--- | :--- |
| `ImportCustomizer` | Automatically adds imports (simple, star, static) to scripts [src/main/java/org/codehaus/groovy/control/customizers/ImportCustomizer.java:31-35](). |
| `SecureASTCustomizer` | Restricts language features (e.g., disallowing closures, specific method calls, or tokens) [src/main/java/org/codehaus/groovy/control/customizers/SecureASTCustomizer.java:97-112](). |
| `ASTTransformationCustomizer` | Applies specific AST transformations (like `@CompileStatic`) to all compiled scripts. |

### Security with SecureASTCustomizer
The `SecureASTCustomizer` is often used to sandbox Groovy execution. It works by visiting the AST during the `CANONICALIZATION` phase and throwing a `CompilationFailedException` if disallowed constructs are found [src/main/java/org/codehaus/groovy/control/customizers/SecureASTCustomizer.java:107-112]().

**Example Security Configuration:**
```java
SecureASTCustomizer secure = new SecureASTCustomizer();
secure.setClosuresAllowed(false); // Disallow closure definitions
secure.setMethodDefinitionAllowed(false); // Disallow new method definitions
```
Sources: [src/main/java/org/codehaus/groovy/control/customizers/SecureASTCustomizer.java:131-135]().

## Summary of Data Flow
1. **Configuration**: A `CompilerConfiguration` is defined, potentially with `CompilationCustomizer` instances added.
2. **Initialization**: A `GroovyClassLoader` or `GroovyShell` is instantiated with the configuration.
3. **Compilation**: Source code is passed to the loader/shell. The `CompilationUnit` processes the source through phases (Initalization, Parsing, Conversion, Semantic Analysis, Canonicalization, Instruction Selection, Class Generation, Output, Finalization).
4. **Customization**: During `CANONICALIZATION`, customizers like `SecureASTCustomizer` validate or modify the AST [src/main/java/org/codehaus/groovy/control/customizers/SecureASTCustomizer.java:85-86]().
5. **Execution**: The resulting `Class` is loaded into the JVM, and in the case of `GroovyShell`, an instance is created and executed.

Sources:
- [src/main/java/groovy/lang/GroovyClassLoader.java:1-173]()
- [src/main/java/groovy/lang/GroovyShell.java:1-176]()
- [src/main/java/org/codehaus/groovy/control/customizers/SecureASTCustomizer.java:1-135]()
- [src/spec/doc/core-domain-specific-languages.adoc:168-170]()
- [src/main/java/org/codehaus/groovy/control/customizers/ImportCustomizer.java:31-35]()

---

# Page: JSR-223 Scripting Engine

# 9.2 JSR-223 Scripting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptExtensions.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptExtensions.java)
- [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptStaticExtensions.java](subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/ScriptStaticExtensions.java)
- [subprojects/groovy-jsr223/src/test/groovy/org/codehaus/groovy/jsr223/JSR223Test.groovy](subprojects/groovy-jsr223/src/test/groovy/org/codehaus/groovy/jsr223/JSR223Test.groovy)
- [subprojects/groovy-jsr223/src/test/java/org/codehaus/groovy/jsr223/JSR223SecurityTest.java](subprojects/groovy-jsr223/src/test/java/org/codehaus/groovy/jsr223/JSR223SecurityTest.java)

</details>



This page details the implementation and integration of the JSR-223 (javax.script) scripting engine for Groovy. Groovy supports the standard Java scripting API through the classes `GroovyScriptEngineImpl` and `GroovyScriptEngineFactory`. This integration allows Groovy scripts to be executed, compiled, and invoked using the common Java scripting interface, enabling seamless embedding within Java applications and other scripting environments that support JSR-223.

---

## Overview

JSR-223 defines a standard way to integrate scripting languages into the Java platform via the `javax.script` API. Groovy implements this API to provide:

- **Script evaluation**: running Groovy code dynamically.
- **Script compilation and caching**: compiling scripts once and reusing them to improve performance.
- **Function invocation**: invoking script functions and methods from Java.
- **Script engine metadata**: describing the Groovy engine, versions, extensions, and MIME types.

The primary classes involved are:

- `GroovyScriptEngineImpl`: the core engine implementing script evaluation, compilation (`Compilable`), and function invocation (`Invocable`).
- `GroovyScriptEngineFactory`: factory to create instances of the scripting engine and provide metadata.

---

## GroovyScriptEngineImpl

### Role and Core Functionality

`GroovyScriptEngineImpl` is the main implementation of `javax.script.ScriptEngine`. It extends `AbstractScriptEngine` and implements `Compilable` and `Invocable`. The class handles:

- Parsing and compiling Groovy source code into JVM classes.
- Caching compiled classes for reuse.
- Evaluating scripts and returning results.
- Invoking functions and methods defined in scripts.
- Managing script bindings and redirection of input/output streams.

### Key Fields

- `classMap`: a cache (soft-reference map) for script source strings to compiled script classes. This avoids recompilation for the same script source code.
  
- `globalClosures`: maintains global closures (script functions) with hard references to simulate global function namespaces visible across scripts.

- `loader`: a `GroovyClassLoader` used to parse and load generated script classes.

- `factory`: a reference to the associated `GroovyScriptEngineFactory`.

- `counter`: a static int for generating unique script class names.

### Script Evaluation

The engine provides several `eval` methods to execute Groovy scripts from strings or readers, optionally with a `ScriptContext` or `Bindings`.

- Scripts are compiled into classes and then executed.
- If a script source defines a Groovy class, the class itself is returned instead of running it. Otherwise, script evaluation returns the last expression's value.
- When evaluating, bindings are synchronized between the `ScriptContext` and the Groovy `Binding` (which the `Script` class uses internally).
- Output streams (`Writer` and `PrintWriter`) in the `ScriptContext` are redirected to support `print` and `println` in Groovy scripts.
- Compilation failures and script execution errors are wrapped into `ScriptException`.

### Script Compilation and Caching

- The `compile` method compiles Groovy source into a Class and wraps it as a `GroovyCompiledScript` for later use.
- Compiled classes are cached for reuse keyed by the script source string.
- Caching improves performance especially for repeated evaluations of the same script.

### Function Invocation

- The engine implements `Invocable` allowing Java code to invoke functions and methods defined in Groovy scripts.
- Global closures registered in `globalClosures` simulate global script functions enabled by Groovy's dynamic method system.
- Methods `invokeFunction`, `invokeMethod`, and `getInterface` support invocation and interface-based proxying to Groovy scripts.

### ClassLoader Customization

- The engine allows setting and getting the underlying `GroovyClassLoader`.
- Custom class loaders can be provided to control compilation and loading.

### Thread Safety and Concurrency

- `classMap` uses `ManagedConcurrentValueMap` with soft references to manage cache concurrency safely.
- The engine is designed to be thread-safe for concurrent script compilations and evaluation.

---

## GroovyScriptEngineFactory

`GroovyScriptEngineFactory` implements `ScriptEngineFactory`, providing metadata and factory methods for creating Groovy scripting engine instances.

### Metadata Provided

- Engine name: `"Groovy Scripting Engine"`
- Engine version: `"2.0"` (engine implementation version)
- Language name: `"Groovy"`
- Language version: obtained dynamically from `GroovySystem.getVersion()`
- Supported file extensions: typically `"groovy"`
- Supported MIME types: e.g., `"application/x-groovy"`
- Recognized engine short names: e.g., `"groovy"`

### Factory Methods

- `getScriptEngine()`: creates and returns a new `GroovyScriptEngineImpl` instance.

### Utility Methods

- `getMethodCallSyntax(obj, method, args...)`: formats a Groovy method call String.
- `getProgram(...)`: converts multiple statements into a single Groovy script program.

---

## Script Execution Data Flow

```mermaid
sequenceDiagram
    participant Client
    participant ScriptEngineFactory as GroovyScriptEngineFactory
    participant ScriptEngine as GroovyScriptEngineImpl
    participant ClassLoader as GroovyClassLoader
    participant JVM

    Client->>ScriptEngineFactory: requestScriptEngine()
    ScriptEngineFactory->>ScriptEngine: new GroovyScriptEngineImpl(this)
    Client->>ScriptEngine: eval(scriptSource, context)
    ScriptEngine->>ClassLoader: compile(scriptSource) (cache lookup)
    alt cache hit
        ClassLoader-->>ScriptEngine: compiledClass (cached)
    else cache miss
        ClassLoader->>JVM: parse and compile Groovy source code
        JVM-->>ClassLoader: compiledClass
        ScriptEngine->>classMap: store scriptSource->compiledClass cache
    end
    ScriptEngine->>JVM: instantiate compiledClass
    ScriptEngine->>JVM: execute instance with bindings from context
    JVM-->>ScriptEngine: scriptResult
    ScriptEngine-->>Client: scriptResult
```

---

## Core Classes and Interfaces

```mermaid
classDiagram
    class GroovyScriptEngineImpl {
        - ManagedConcurrentValueMap<String, Class<?>> classMap
        - ManagedConcurrentValueMap<String, Closure<?>> globalClosures
        - GroovyClassLoader loader
        - GroovyScriptEngineFactory factory
        + Object eval(String script, ScriptContext ctx)
        + CompiledScript compile(String script)
        + void invokeFunction(String name, Object... args)
        + void setClassLoader(GroovyClassLoader loader)
        + GroovyClassLoader getClassLoader()
    }

    class GroovyScriptEngineFactory {
        + ScriptEngine getScriptEngine()
        + String getEngineName()
        + List<String> getExtensions()
        + List<String> getMimeTypes()
        + String getLanguageVersion()
        + String getEngineVersion()
        + Object getParameter(String key)
    }

    class GroovyCompiledScript {
        - GroovyScriptEngineImpl engine
        - Class<?> clasz
        + Object eval(ScriptContext ctx)
        + ScriptEngine getEngine()
    }

    GroovyScriptEngineImpl --|> javax.script.ScriptEngine
    GroovyScriptEngineFactory ..> GroovyScriptEngineImpl : creates >
    GroovyCompiledScript --> GroovyScriptEngineImpl : uses for eval >
```

---

## Usage Example from Java

```java
import javax.script.ScriptEngine;
import javax.script.ScriptEngineManager;
import javax.script.ScriptException;

public class GroovyJSR223Example {
    public static void main(String[] args) throws ScriptException {
        ScriptEngineManager manager = new ScriptEngineManager();
        ScriptEngine engine = manager.getEngineByName("groovy");

        // Evaluate a simple Groovy expression
        Object result = engine.eval("def square(x) { x * x }; square(5)");
        System.out.println("Result: " + result);  // Output: Result: 25

        // Invoking functions via Invocable
        if (engine instanceof javax.script.Invocable) {
            javax.script.Invocable inv = (javax.script.Invocable) engine;
            inv.invokeFunction("square", 8);  // result: 64
        }
    }
}
```

---

## Handling of Bindings and Globals

- Script variables and globals are managed between the `ScriptContext` and a Groovy `Binding` object to maintain synchronization.
- Engine scope variables reside in `ScriptContext.ENGINE_SCOPE`.
- `globalClosures` map stores closure objects globally to enable function reuse across script evaluations.

---

## Benefits of Groovy's JSR-223 Integration

- **Standardized interface**: Use Groovy in any Java environment supporting JSR-223.
- **Script caching**: Decreases startup latency by reusing compiled scripts.
- **Function invocation**: Call Groovy closures from Java cleanly.
- **Custom class loader support**: Enable customized compilation behavior.
- **Integration with Java's tooling**: Works seamlessly with IDEs and build tools supporting scripting.

---

## Summary Diagram: Natural Language to Code Entities

```mermaid
graph TD
    "Java Application" -->|Uses| "javax.script API"
    "javax.script API" -->|Implemented By| "GroovyScriptEngineImpl"
    "GroovyScriptEngineImpl" -->|Uses| "GroovyClassLoader"
    "GroovyClassLoader" -->|Loads| "Compiled Groovy Classes"
    "GroovyScriptEngineImpl" -->|Caches| "classMap (Script Source -> Class)"
    "GroovyScriptEngineImpl" -->|Stores| "globalClosures (Global Functions)"
    "GroovyScriptEngineImpl" -->|Created By| "GroovyScriptEngineFactory"
    "GroovyScriptEngineFactory" -->|Provides Metadata| "Engine Name, Language Version, Extensions"
```

---

## References

- `GroovyScriptEngineImpl.java` implemented at [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java:47-538]()
- `GroovyScriptEngineFactory.java` implemented at [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java:47-310]()
- `GroovyCompiledScript.java` implemented at [subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java:47-99]()
- JSR-223 usage and tests at [subprojects/groovy-jsr223/src/test/groovy/org/codehaus/groovy/jsr223/JSR223Test.groovy:19-298]()

---

# End of 9.2 JSR-223 Scripting Engine Page

Sources:  
- subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineImpl.java  
- subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyScriptEngineFactory.java  
- subprojects/groovy-jsr223/src/main/java/org/codehaus/groovy/jsr223/GroovyCompiledScript.java  
- subprojects/groovy-jsr223/src/test/groovy/org/codehaus/groovy/jsr223/JSR223Test.groovy

---

# Page: Grape Dependency Manager

# Grape Dependency Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-logic/src/main/groovy/org.apache.groovy-tested.gradle](build-logic/src/main/groovy/org.apache.groovy-tested.gradle)
- [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy](src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy)
- [src/main/java/groovy/grape/GrabAnnotationTransformation.java](src/main/java/groovy/grape/GrabAnnotationTransformation.java)
- [src/main/java/groovy/grape/Grape.java](src/main/java/groovy/grape/Grape.java)
- [src/main/java/groovy/namespace/QName.java](src/main/java/groovy/namespace/QName.java)
- [src/main/java/org/codehaus/groovy/ast/stmt/ThrowStatement.java](src/main/java/org/codehaus/groovy/ast/stmt/ThrowStatement.java)
- [src/main/java/org/codehaus/groovy/classgen/AnnotationVisitor.java](src/main/java/org/codehaus/groovy/classgen/AnnotationVisitor.java)
- [src/main/java/org/codehaus/groovy/control/AnnotationConstantsVisitor.java](src/main/java/org/codehaus/groovy/control/AnnotationConstantsVisitor.java)
- [src/main/java/org/codehaus/groovy/control/LabelVerifier.java](src/main/java/org/codehaus/groovy/control/LabelVerifier.java)
- [src/main/java/org/codehaus/groovy/control/customizers/builder/CustomizersFactory.java](src/main/java/org/codehaus/groovy/control/customizers/builder/CustomizersFactory.java)
- [src/main/java/org/codehaus/groovy/runtime/powerassert/AssertionRenderer.java](src/main/java/org/codehaus/groovy/runtime/powerassert/AssertionRenderer.java)
- [src/main/java/org/codehaus/groovy/tools/Compiler.java](src/main/java/org/codehaus/groovy/tools/Compiler.java)
- [src/main/java/org/codehaus/groovy/tools/ErrorReporter.java](src/main/java/org/codehaus/groovy/tools/ErrorReporter.java)
- [src/main/java/org/codehaus/groovy/tools/GrapeUtil.java](src/main/java/org/codehaus/groovy/tools/GrapeUtil.java)
- [src/main/java/org/codehaus/groovy/tools/StringHelper.java](src/main/java/org/codehaus/groovy/tools/StringHelper.java)
- [src/main/java/org/codehaus/groovy/tools/gse/DependencyTracker.java](src/main/java/org/codehaus/groovy/tools/gse/DependencyTracker.java)
- [src/main/java/org/codehaus/groovy/tools/shell/util/MessageSource.java](src/main/java/org/codehaus/groovy/tools/shell/util/MessageSource.java)
- [src/main/java/org/codehaus/groovy/transform/NewifyASTTransformation.java](src/main/java/org/codehaus/groovy/transform/NewifyASTTransformation.java)
- [src/spec/test/semantics/LabelsTest.groovy](src/spec/test/semantics/LabelsTest.groovy)
- [src/test-resources/core/AnnotationDeclaration_01.groovy](src/test-resources/core/AnnotationDeclaration_01.groovy)
- [src/test/groovy/bugs/DirectMethodCallWithVargsTest.groovy](src/test/groovy/bugs/DirectMethodCallWithVargsTest.groovy)
- [src/test/groovy/gls/annotations/AnnotationTest.groovy](src/test/groovy/gls/annotations/AnnotationTest.groovy)
- [src/test/groovy/groovy/BreakContinueLabelTest.groovy](src/test/groovy/groovy/BreakContinueLabelTest.groovy)
- [src/test/groovy/groovy/grape/GrabResolverTest.groovy](src/test/groovy/groovy/grape/GrabResolverTest.groovy)
- [src/test/groovy/org/codehaus/groovy/tools/GrapeUtilTest.java](src/test/groovy/org/codehaus/groovy/tools/GrapeUtilTest.java)
- [subprojects/groovy-grape-ivy/build.gradle](subprojects/groovy-grape-ivy/build.gradle)
- [subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/GrapeIvy.groovy](subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/GrapeIvy.groovy)
- [subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/StrictCachedGrapesResolver.groovy](subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/StrictCachedGrapesResolver.groovy)
- [subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/StrictLocalM2Resolver.groovy](subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/StrictLocalM2Resolver.groovy)
- [subprojects/groovy-grape-ivy/src/main/resources/groovy/grape/ivy/defaultGrapeConfig.xml](subprojects/groovy-grape-ivy/src/main/resources/groovy/grape/ivy/defaultGrapeConfig.xml)
- [subprojects/groovy-grape-ivy/src/main/resources/groovy/grape/ivy/relaxedGrapeConfig.xml](subprojects/groovy-grape-ivy/src/main/resources/groovy/grape/ivy/relaxedGrapeConfig.xml)
- [subprojects/groovy-grape-ivy/src/test/groovy/groovy/grape/ivy/GrapeConfigResolutionTest.groovy](subprojects/groovy-grape-ivy/src/test/groovy/groovy/grape/ivy/GrapeConfigResolutionTest.groovy)
- [subprojects/groovy-grape-ivy/src/test/groovy/groovy/grape/ivy/GrapeIvyTest.groovy](subprojects/groovy-grape-ivy/src/test/groovy/groovy/grape/ivy/GrapeIvyTest.groovy)
- [subprojects/groovy-grape-ivy/src/test/groovy/groovy/grape/ivy/StrictCachedGrapesResolverTest.groovy](subprojects/groovy-grape-ivy/src/test/groovy/groovy/grape/ivy/StrictCachedGrapesResolverTest.groovy)
- [subprojects/groovy-grape-ivy/src/test/groovy/groovy/grape/ivy/StrictLocalM2ResolverTest.groovy](subprojects/groovy-grape-ivy/src/test/groovy/groovy/grape/ivy/StrictLocalM2ResolverTest.groovy)
- [subprojects/groovy-grape-maven/build.gradle](subprojects/groovy-grape-maven/build.gradle)
- [subprojects/groovy-grape-maven/src/main/groovy/groovy/grape/maven/GrapeMaven.groovy](subprojects/groovy-grape-maven/src/main/groovy/groovy/grape/maven/GrapeMaven.groovy)
- [subprojects/groovy-grape-maven/src/test/groovy/groovy/grape/maven/GrapeMavenTest.groovy](subprojects/groovy-grape-maven/src/test/groovy/groovy/grape/maven/GrapeMavenTest.groovy)
- [subprojects/groovy-grape-test/build.gradle](subprojects/groovy-grape-test/build.gradle)
- [subprojects/groovy-grape-test/src/test/groovy/groovy/grape/GrapeConfiguredMavenSelectionTest.groovy](subprojects/groovy-grape-test/src/test/groovy/groovy/grape/GrapeConfiguredMavenSelectionTest.groovy)
- [subprojects/groovy-grape-test/src/test/groovy/groovy/grape/GrapeImplementationSelectionTest.groovy](subprojects/groovy-grape-test/src/test/groovy/groovy/grape/GrapeImplementationSelectionTest.groovy)

</details>



Grape is Groovy's built-in infrastructure for declarative dependency management. It allows developers to add external libraries to the classpath at runtime or compile-time without requiring external build tools like Maven or Gradle for execution. Grape is primarily used via the `@Grab` annotation in scripts or through the `grape` command-line interface.

## System Architecture

Grape operates as a facade pattern where the `groovy.grape.Grape` class provides a static entry point to a `GrapeEngine` implementation [src/main/java/groovy/grape/Grape.java:38-40](). By default, Groovy uses an Apache Ivy-based implementation, but the system is designed to be pluggable via `ServiceLoader` [src/main/java/groovy/grape/Grape.java:148-160]().

### Data Flow: Dependency Resolution
The following diagram illustrates how a `@Grab` annotation in a script is processed and resolved into a classpath addition.

**Grape Resolution Pipeline**
```mermaid
graph TD
    subgraph "Compilation Phase: CONVERSION"
        A["Source Script"] --> B["GrabAnnotationTransformation"]
    end

    subgraph "Grape Facade"
        B -- "grab(args)" --> C["groovy.grape.Grape"]
        C -- "delegates to" --> D["GrapeEngine (GrapeIvy)"]
    end

    subgraph "Backend Resolution"
        D --> E["IvySettings / defaultGrapeConfig.xml"]
        E --> F["StrictCachedGrapesResolver"]
        E --> G["StrictLocalM2Resolver"]
        E --> H["IBiblioResolver (Maven Central)"]
        F -- "Check ~/.groovy/grapes" --> I{"Found?"}
        G -- "Check ~/.m2/repository" --> I
        H -- "Download from Web" --> I
    end

    subgraph "Classpath Integration"
        I -- "Yes" --> J["GroovyClassLoader.addURL()"]
        J --> K["Script Execution"]
    end
```
**Sources:** [src/main/java/groovy/grape/GrabAnnotationTransformation.java:80-81](), [src/main/java/groovy/grape/Grape.java:148-160](), [subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/GrapeIvy.groovy:135-153](), [subprojects/groovy-grape-ivy/src/main/resources/groovy/grape/ivy/defaultGrapeConfig.xml:21-36]()

## Core Components

### 1. The @Grab Annotation and AST Transformation
The primary interface for Grape is the `@Grab` annotation. During the `CONVERSION` compilation phase, `GrabAnnotationTransformation` scans the AST for annotations such as `@Grab`, `@GrabConfig`, `@GrabExclude`, and `@GrabResolver` [src/main/java/groovy/grape/GrabAnnotationTransformation.java:80-102]().

- **Transformation Logic**: It converts these annotations into static method calls to `Grape.grab()` [src/main/java/groovy/grape/GrabAnnotationTransformation.java:68-75]().
- **Validation**: The transformation ensures required attributes like `group`, `module`, and `version` are present [src/main/java/groovy/grape/GrabAnnotationTransformation.java:106-108]().

### 2. Grape Engines
Grape supports different backends for resolving artifacts.

| Backend | Class Name | Description |
| :--- | :--- | :--- |
| **Ivy (Default)** | `groovy.grape.ivy.GrapeIvy` | Uses Apache Ivy for complex dependency graphs and conflict resolution [subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/GrapeIvy.groovy:70](). |
| **Maven** | `groovy.grape.maven.GrapeMaven` | Uses Maven Resolver (Aether) for native Maven dependency handling [subprojects/groovy-grape-maven/build.gradle:25-26](). |

### 3. Resolvers and Configuration
The default Ivy configuration is defined in `defaultGrapeConfig.xml` [subprojects/groovy-grape-ivy/src/main/resources/groovy/grape/ivy/defaultGrapeConfig.xml:21](). It defines a chain of resolvers:
1. **cachedGrapes**: Local Grape cache located at `~/.groovy/grapes` [subprojects/groovy-grape-ivy/src/main/resources/groovy/grape/ivy/defaultGrapeConfig.xml:28-31]().
2. **localm2**: The local Maven repository at `~/.m2/repository/` [subprojects/groovy-grape-ivy/src/main/resources/groovy/grape/ivy/defaultGrapeConfig.xml:32]().
3. **ibiblio**: Maven Central [subprojects/groovy-grape-ivy/src/main/resources/groovy/grape/ivy/defaultGrapeConfig.xml:33]().

#### Strict Resolvers
To prevent "cache poisoning" (where a missing JAR with a present POM stops resolution), Groovy implements:
- `StrictLocalM2Resolver`: Validates that the primary artifact (JAR/WAR) exists alongside the POM in the local `.m2` before claiming success [subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/StrictLocalM2Resolver.groovy:50-73]().
- `StrictCachedGrapesResolver`: Ensures integrity of the local Grape cache.

**Sources:** [subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/GrapeIvy.groovy:138-153](), [subprojects/groovy-grape-ivy/src/main/resources/groovy/grape/ivy/defaultGrapeConfig.xml:21-36]()

## Code Entity Map

The following diagram maps high-level Grape concepts to their specific implementation classes and file locations.

**Entity Space Mapping**
```mermaid
classDiagram
    class Grape {
        <<Facade>>
        +getInstance() GrapeEngine
        +grab(Map args)
        +resolve(Map args)
    }
    class GrapeEngine {
        <<Interface>>
        +grab(Map args)
        +resolve(Map args)
    }
    class GrapeIvy {
        <<Implementation>>
        -Ivy ivyInstance
        -IvySettings settings
        +grab(Map args)
    }
    class GrabAnnotationTransformation {
        <<ASTTransformation>>
        +visit(ASTNode[] nodes, SourceUnit source)
    }
    class GrapeMain {
        <<CLI>>
        +main(String[] args)
    }

    Grape ..> GrapeEngine : manages
    GrapeIvy --|> GrapeEngine : implements
    GrabAnnotationTransformation ..> Grape : generates calls to
    GrapeMain ..> Grape : uses for CLI actions
```
**Sources:** [src/main/java/groovy/grape/Grape.java:38](), [subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/GrapeIvy.groovy:70](), [src/main/java/groovy/grape/GrabAnnotationTransformation.java:81](), [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:35]()

## Grape CLI Tool

The `grape` command-line tool is the entry point for manual cache management, implemented in `GrapeMain` using the `picocli` library [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:22-35]().

### Supported Commands
- **install**: Downloads and installs a specific artifact into the local cache [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:152-166]().
- **uninstall**: Removes an artifact from the cache [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:223]().
- **list**: Lists currently installed grapes [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:257]().
- **resolve**: Resolves a set of dependencies and prints the resulting classpath [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:279]().

**Sources:** [src/main/groovy/org/codehaus/groovy/tools/GrapeMain.groovy:33-35]()

## Configuration Options

Grape behavior can be tuned via System Properties or the `@GrabConfig` annotation.

| Property / Key | Default | Description |
| :--- | :--- | :--- |
| `groovy.grape.enable` | `true` | Global kill-switch for Grape [src/main/java/groovy/grape/Grape.java:59](). |
| `groovy.grape.autoDownload` | `true` | If false, Grape will not attempt to download missing jars [src/main/java/groovy/grape/Grape.java:60](). |
| `groovy.grape.report.downloads` | `false` | Enables verbose logging of download progress [build-logic/src/main/groovy/org.apache.groovy-tested.gradle:115](). |
| `http.agent` | Maven-shaped | Sets the User-Agent to avoid HTTP 403/404 from CDNs like Fastly [subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/GrapeIvy.groovy:73-97](). |

**Sources:** [src/main/java/groovy/grape/Grape.java:45-61](), [subprojects/groovy-grape-ivy/src/main/groovy/groovy/grape/ivy/GrapeIvy.groovy:92-97]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/apache/groovy/util/JavaShell.java](src/main/java/org/apache/groovy/util/JavaShell.java)
- [src/main/java/org/codehaus/groovy/control/ASTTransformationsContext.java](src/main/java/org/codehaus/groovy/control/ASTTransformationsContext.java)
- [src/main/java/org/codehaus/groovy/control/BytecodeProcessor.java](src/main/java/org/codehaus/groovy/control/BytecodeProcessor.java)
- [src/main/java/org/codehaus/groovy/control/Janitor.java](src/main/java/org/codehaus/groovy/control/Janitor.java)
- [src/spec/doc/core-testing-guide.adoc](src/spec/doc/core-testing-guide.adoc)
- [src/spec/doc/guide-integrating.adoc](src/spec/doc/guide-integrating.adoc)
- [src/spec/test/IntegrationTest.groovy](src/spec/test/IntegrationTest.groovy)
- [src/spec/test/testingguide/JavaShellExampleTests.groovy](src/spec/test/testingguide/JavaShellExampleTests.groovy)
- [src/test/groovy/groovy/ValDisabledTest.groovy](src/test/groovy/groovy/ValDisabledTest.groovy)
- [src/test/groovy/groovy/transform/stc/STCExtensionMethodsTest.groovy](src/test/groovy/groovy/transform/stc/STCExtensionMethodsTest.groovy)
- [src/test/groovy/org/apache/groovy/util/JavaShellTest.groovy](src/test/groovy/org/apache/groovy/util/JavaShellTest.groovy)
- [src/test/groovy/org/codehaus/groovy/runtime/m12n/ExtensionModuleTest.groovy](src/test/groovy/org/codehaus/groovy/runtime/m12n/ExtensionModuleTest.groovy)
- [subprojects/asciidoc-extensions/build.gradle](subprojects/asciidoc-extensions/build.gradle)
- [subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkExtensionRegistry.java](subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkExtensionRegistry.java)
- [subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkMacroProcessor.java](subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkMacroProcessor.java)
- [subprojects/asciidoc-extensions/src/main/resources/META-INF/services/org.asciidoctor.jruby.extension.spi.ExtensionRegistry](subprojects/asciidoc-extensions/src/main/resources/META-INF/services/org.asciidoctor.jruby.extension.spi.ExtensionRegistry)
- [subprojects/groovy-console/src/spec/doc/groovy-console.adoc](subprojects/groovy-console/src/spec/doc/groovy-console.adoc)
- [subprojects/groovy-test-junit5/build.gradle](subprojects/groovy-test-junit5/build.gradle)
- [subprojects/groovy-test-junit6/build.gradle](subprojects/groovy-test-junit6/build.gradle)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFail.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFail.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailContext.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailContext.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailExtension.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailExtension.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmTestRunner.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmTestRunner.java)
- [subprojects/groovy-test-junit6/src/test/groovy/ExpectedToFailTest.groovy](subprojects/groovy-test-junit6/src/test/groovy/ExpectedToFailTest.groovy)
- [subprojects/groovy-test-junit6/src/test/groovy/ForkedJvmTest.groovy](subprojects/groovy-test-junit6/src/test/groovy/ForkedJvmTest.groovy)
- [subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java](subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java)
- [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java](subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java)
- [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java](subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java)
- [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestSuite.java](subprojects/groovy-test/src/main/java/groovy/test/GroovyTestSuite.java)
- [subprojects/groovy-test/src/test/groovy/groovy/test/AllTestSuiteTest.groovy](subprojects/groovy-test/src/test/groovy/groovy/test/AllTestSuiteTest.groovy)
- [subprojects/groovy-test/src/test/groovy/groovy/test/GroovyAssertTest.groovy](subprojects/groovy-test/src/test/groovy/groovy/test/GroovyAssertTest.groovy)
- [subprojects/groovy-test/src/test/groovy/groovy/test/GroovyTestCaseTest.groovy](subprojects/groovy-test/src/test/groovy/groovy/test/GroovyTestCaseTest.groovy)

</details>



Apache Groovy provides a robust testing ecosystem that extends standard Java testing frameworks with dynamic capabilities. This infrastructure ranges from enhanced assertion libraries to specialized JUnit extensions for isolation and contract-based testing.

## Core Testing Utilities

Groovy enhances the developer's testing experience through "Power Assertions" and helper classes that bridge the gap between static Java tests and dynamic Groovy scripts.

### Power Assertions
Groovy's `assert` statement is significantly more descriptive than the standard Java version. When an assertion fails, it provides a visual trace of all variables and expressions involved in the failure [src/spec/doc/core-testing-guide.adoc:52-86](). Unlike Java, Groovy assertions are enabled by default and cannot be disabled via JVM flags [src/spec/doc/core-testing-guide.adoc:88-91]().

### GroovyAssert
`GroovyAssert` is the primary entry point for functional testing in JUnit 4+ environments [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:36-40](). It provides static methods to handle common Groovy testing patterns:

| Method | Description |
| :--- | :--- |
| `assertScript(String)` | Compiles and executes a string as a Groovy script, asserting it completes without exception [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:95-97](). |
| `shouldFail(Closure)` | Asserts that a code block throws an exception and returns the caught `Throwable` [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:189-191](). |
| `shouldFail(Class, Closure)` | Asserts that a specific type of exception is thrown [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:214-216](). |

### Mocking and Coercion
Groovy allows for "lightweight" mocking without heavy frameworks by leveraging language features:
* **Map Coercion**: Using the `as` operator to turn a `Map` of closures into an interface implementation [src/spec/doc/core-testing-guide.adoc:127-137]().
* **Closure Coercion**: Coerces a single closure to a Single Abstract Method (SAM) type [src/spec/doc/core-testing-guide.adoc:143-159]().

**Sources:** [src/spec/doc/core-testing-guide.adoc:43-159](), [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:35-216]().

---

## Test Framework Support

Groovy maintains deep integration with major JVM testing frameworks, providing base classes and runners that simplify test execution.

### JUnit Integration
* **GroovyTestCase**: A base class for JUnit 3/4 tests providing `shouldFail`, `assertArrayEquals`, and other helper methods [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java:1-30]().
* **JUnit 5 (Jupiter)**: The `groovy-test-junit5` module provides the `JUnit5Runner` and supports property-based testing via `jqwik` [subprojects/groovy-test-junit5/build.gradle:28-45]().
* **AllTestSuite**: A utility to collect and run all Groovy scripts/test cases in a directory matching a specific pattern [subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java:48-65]().

### Forked JVM Testing
For tests that require clean JVM state (e.g., testing `static final` fields initialized from system properties), the `@ForkedJvm` annotation triggers a fresh process via `ForkedJvmExtension` [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java:31-38]().

**Framework Integration Architecture**
```mermaid
graph TD
    subgraph "JUnit_Support"
        A["GroovyTestCase (JUnit 3/4)"]
        B["GroovyAssert (JUnit 4+)"]
        C["JUnit5Runner"]
    end

    subgraph "Execution_Logic"
        D["ForkedJvmExtension"]
        E["ForkedJvmTestRunner"]
        F["ScriptTestAdapter"]
    end

    A --> B
    D --> E
    F -->|"Wraps Scripts as Tests"| A
    C -->|"Uses"| B
```

For details, see [Test Framework Support](#10.1).

**Sources:** [subprojects/groovy-test-junit5/build.gradle:28-45](), [subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java:48-65](), [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java:31-54]().

---

## Spec-Test Pattern and Executable Documentation

Groovy uses the "spec-test" pattern to ensure that documentation remains accurate. Code snippets in `.adoc` (AsciiDoc) files are often pulled from actual test files using tag markers.

### Integration Testing via Shells
The infrastructure supports running pure Java or Groovy code in-memory to validate integration:
* **JavaShell**: Compiles and runs Java code in-memory using the platform's `JavaCompiler`, allowing tests to verify Java-Groovy joint behavior [src/main/java/org/apache/groovy/util/JavaShell.java:51-83]().
* **GroovyShell**: Used extensively in tests to evaluate dynamic scripts with specific `Binding` configurations [src/spec/doc/guide-integrating.adoc:61-80]().

**Documentation-to-Code Mapping**
```mermaid
graph LR
    subgraph "Documentation_Space"
        DOC["core-testing-guide.adoc"]
        SNIP["[source,groovy] tags"]
    end

    subgraph "Code_Entity_Space"
        G_ASSERT["groovy.test.GroovyAssert"]
        G_SHELL["groovy.lang.GroovyShell"]
        INT_TEST["IntegrationTest.groovy"]
    end

    DOC --> SNIP
    SNIP -.->|"References"| INT_TEST
    INT_TEST -->|"Uses"| G_ASSERT
    INT_TEST -->|"Evaluates via"| G_SHELL
```

**Sources:** [src/main/java/org/apache/groovy/util/JavaShell.java:51-127](), [src/spec/doc/guide-integrating.adoc:61-100](), [src/spec/test/IntegrationTest.groovy:24-155]().

---

## Design by Contract (groovy-contracts)

Groovy supports Design by Contract (DbC) through the `groovy-contracts` module. This allows developers to specify formal requirements for their code using annotations that are enforced at runtime via AST transformations.

* **@Requires**: Defines preconditions that must be true before a method is executed.
* **@Ensures**: Defines postconditions that must be true after a method completes.
* **@Invariant**: Defines class-level constraints that must always hold true.

For details, see [Design by Contract (groovy-contracts)](#10.2).

**Sources:** [Wiki Table of Contents: Section 10.2]().

---

# Page: Test Framework Support

# Test Framework Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/codehaus/groovy/control/ASTTransformationsContext.java](src/main/java/org/codehaus/groovy/control/ASTTransformationsContext.java)
- [src/main/java/org/codehaus/groovy/control/BytecodeProcessor.java](src/main/java/org/codehaus/groovy/control/BytecodeProcessor.java)
- [src/main/java/org/codehaus/groovy/control/Janitor.java](src/main/java/org/codehaus/groovy/control/Janitor.java)
- [src/test/groovy/groovy/ValDisabledTest.groovy](src/test/groovy/groovy/ValDisabledTest.groovy)
- [src/test/groovy/groovy/transform/stc/STCExtensionMethodsTest.groovy](src/test/groovy/groovy/transform/stc/STCExtensionMethodsTest.groovy)
- [src/test/groovy/org/codehaus/groovy/runtime/m12n/ExtensionModuleTest.groovy](src/test/groovy/org/codehaus/groovy/runtime/m12n/ExtensionModuleTest.groovy)
- [subprojects/asciidoc-extensions/build.gradle](subprojects/asciidoc-extensions/build.gradle)
- [subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkExtensionRegistry.java](subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkExtensionRegistry.java)
- [subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkMacroProcessor.java](subprojects/asciidoc-extensions/src/main/java/org/apache/groovy/asciidoctor/DocLinkMacroProcessor.java)
- [subprojects/asciidoc-extensions/src/main/resources/META-INF/services/org.asciidoctor.jruby.extension.spi.ExtensionRegistry](subprojects/asciidoc-extensions/src/main/resources/META-INF/services/org.asciidoctor.jruby.extension.spi.ExtensionRegistry)
- [subprojects/groovy-test-junit5/build.gradle](subprojects/groovy-test-junit5/build.gradle)
- [subprojects/groovy-test-junit6/build.gradle](subprojects/groovy-test-junit6/build.gradle)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFail.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFail.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailContext.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailContext.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailExtension.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFailExtension.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java)
- [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmTestRunner.java](subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmTestRunner.java)
- [subprojects/groovy-test-junit6/src/test/groovy/ExpectedToFailTest.groovy](subprojects/groovy-test-junit6/src/test/groovy/ExpectedToFailTest.groovy)
- [subprojects/groovy-test-junit6/src/test/groovy/ForkedJvmTest.groovy](subprojects/groovy-test-junit6/src/test/groovy/ForkedJvmTest.groovy)
- [subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java](subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java)
- [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java](subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java)
- [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java](subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java)
- [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestSuite.java](subprojects/groovy-test/src/main/java/groovy/test/GroovyTestSuite.java)
- [subprojects/groovy-test/src/test/groovy/groovy/test/AllTestSuiteTest.groovy](subprojects/groovy-test/src/test/groovy/groovy/test/AllTestSuiteTest.groovy)
- [subprojects/groovy-test/src/test/groovy/groovy/test/GroovyAssertTest.groovy](subprojects/groovy-test/src/test/groovy/groovy/test/GroovyAssertTest.groovy)
- [subprojects/groovy-test/src/test/groovy/groovy/test/GroovyTestCaseTest.groovy](subprojects/groovy-test/src/test/groovy/groovy/test/GroovyTestCaseTest.groovy)

</details>



Apache Groovy provides a robust testing infrastructure that integrates with major Java testing frameworks while adding Groovy-specific enhancements. This support ranges from legacy JUnit 3/4 base classes to modern JUnit 5 extensions for advanced scenarios like JVM forking and expected failure inversion.

## GroovyTestCase (JUnit 3/4)

`GroovyTestCase` is the traditional base class for Groovy tests, extending `junit.framework.TestCase` [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java:37](). It provides a variety of "Groovy-friendly" assertion methods that simplify common testing patterns.

### Key Features
*   **AgileDox Naming**: If enabled, test names like `testFooBar` are transformed into "foo bar" for more readable reports [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java:58-64]().
*   **Script Assertions**: Allows asserting that a string of Groovy code executes successfully [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java:209-211]().
*   **Enhanced Assertions**: Includes methods like `assertArrayEquals`, `assertLength`, `assertContains`, `assertToString`, and `assertInspect` [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java:81-204]().

### Test Suites
Groovy provides two specialized suite classes for aggregating tests:
*   **GroovyTestSuite**: A suite that can run a Groovy unit test from any Java IDE or as a standalone application by compiling the script via `GroovyClassLoader` [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestSuite.java:49-61]().
*   **AllTestSuite**: Collects all files matching a pattern (default `**/*Test.groovy`) below a directory and constructs a `TestSuite` [subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java:48-65](). It uses a `FileNameFinder` to locate sources [subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java:82-91]().

**Sources:** [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestCase.java](), [subprojects/groovy-test/src/main/java/groovy/test/GroovyTestSuite.java](), [subprojects/groovy-test/src/main/java/groovy/test/AllTestSuite.java]()

---

## GroovyAssert

`GroovyAssert` is the modern alternative to `GroovyTestCase`, designed for JUnit 4+ and static import usage [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:36-54](). It contains static helper methods that augment standard JUnit assertions.

### Core Functions
| Function | Description |
| :--- | :--- |
| `assertScript(script)` | Evaluates a string using `GroovyShell` and fails if an exception is thrown [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:95-107](). |
| `shouldFail(closure)` | Asserts that the provided closure throws an exception and returns the `Throwable` [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:132-159](). |
| `shouldFail(class, closure)` | Asserts that a specific type of exception is thrown [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java:170-192](). |
| `notYetImplemented(caller)` | Marks a test as "not yet implemented". It will fail if the test passes, reminding the developer to remove the marker [subprojects/groovy-test/src/test/groovy/groovy/test/GroovyAssertTest.groovy:39-43](). |

**Sources:** [subprojects/groovy-test/src/main/java/groovy/test/GroovyAssert.java](), [subprojects/groovy-test/src/test/groovy/groovy/test/GroovyAssertTest.groovy]()

---

## JUnit 5 Extensions (groovy-test-junit6)

The `groovy-test-junit6` module (despite the name, targeting JUnit 5/6 features) introduces advanced extensions for complex integration testing scenarios.

### Forked JVM Support
The `@ForkedJvm` annotation allows running a test method in a completely fresh JVM process [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java:108](). This is critical for testing features gated by JVM startup state (e.g., `static final` fields initialized from system properties) [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java:35-38]().

#### Implementation Data Flow
1.  **Intercept**: `ForkedJvmExtension` intercepts the test method [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java:65]().
2.  **Command Build**: It constructs a command line using `java.home`, inheriting specified system properties and JVM arguments [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java:112-153]().
3.  **Classpath Filtering**: It can filter the parent classpath using regex patterns to exclude specific jars [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java:155]().
4.  **Execution**: `ProcessBuilder` starts the child JVM [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java:104]().
5.  **Reporting**: The child JVM runs `ForkedJvmTestRunner`, which serializes the test result to a binary file. The parent reads this file to propagate success or failure [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java:101-106]().

### Expected Failure Inversion
The `@ExpectedToFail` annotation inverts the test outcome [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFail.java:82](). A test that throws an exception is reported as passing, and a test that completes normally is reported as failing.

#### Association of Code Entities
The following diagram illustrates the relationship between the JUnit 5 extension classes and the annotation attributes.

Title: JUnit 5 Extension Code Entity Map
```mermaid
classDiagram
    class ExpectedToFail {
        <<annotation>>
        +Class value
        +Class exception
        +String reason
    }
    class ExpectedToFailExtension {
        +interceptTestMethod()
        +evaluatePredicate()
    }
    class ForkedJvm {
        <<annotation>>
        +String[] systemProperties
        +String[] jvmArgs
        +String[] inheritProperties
    }
    class ForkedJvmExtension {
        +interceptTestMethod()
        +runInForkedJvm()
        +buildCommand()
    }
    
    ExpectedToFailExtension ..> ExpectedToFail : "Processes"
    ForkedJvmExtension ..> ForkedJvm : "Processes"
    ForkedJvmExtension ..> ForkedJvmTestRunner : "Spawns"
```
**Sources:** [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java](), [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java](), [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ExpectedToFail.java]()

---

## Integration and Lifecycle

Groovy's test framework support handles complex interactions between the parent and child JVMs during forked execution.

### Forked JVM Lifecycle
Because the child JVM re-runs the class lifecycle for the targeted method, JUnit lifecycle hooks (`@BeforeAll`, etc.) fire in **both** JVMs [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java:85-91](). Developers must use a "forked flag" check to prevent redundant setup:

```groovy
@BeforeAll
static void setUp() {
    if (Boolean.parseBoolean(System.getProperty("groovy.junit6.forked"))) return
    // Parent-only setup
}
```
[subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java:94-98]()

### Execution Logic
The following diagram shows the sequence of events when a `@ForkedJvm` test is executed.

Title: Forked Execution Sequence
```mermaid
sequenceDiagram
    participant P as Parent JVM
    participant E as ForkedJvmExtension
    participant C as Child JVM (ForkedJvmTestRunner)
    
    P->>E: interceptTestMethod()
    E->>E: check "groovy.junit6.forked" property
    Note over E: Property is null/false in Parent
    E->>E: buildCommand()
    E->>C: ProcessBuilder.start()
    Note over C: "groovy.junit6.forked" set to true
    C->>C: Run test method
    C->>P: Write result to temp file
    C->>E: Exit process
    E->>P: propagateOutcome(exitCode, resultFile)
```
**Sources:** [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvmExtension.java:65-106](), [subprojects/groovy-test-junit6/src/main/java/groovy/junit6/plugin/ForkedJvm.java:119-121]()

---

## Module Dependencies

Groovy's testing support is modularized to prevent unnecessary dependencies in production code.

| Subproject | Primary Dependencies | Purpose |
| :--- | :--- | :--- |
| `groovy-test` | `junit:junit` (JUnit 4) | Legacy `GroovyTestCase` and `GroovyAssert`. |
| `groovy-test-junit5` | `junit-jupiter-api`, `junit-platform-launcher` | JUnit 5 runner support [subprojects/groovy-test-junit5/build.gradle:31-40](). |
| `groovy-test-junit6` | `junit-jupiter-api`, `junit-platform-launcher` | Advanced extensions like `@ForkedJvm` [subprojects/groovy-test-junit6/build.gradle:27-36](). |

**Sources:** [subprojects/groovy-test-junit5/build.gradle](), [subprojects/groovy-test-junit6/build.gradle]()

---

# Page: Design by Contract (groovy-contracts)

# Design by Contract (groovy-contracts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [subprojects/groovy-contracts/src/main/java/groovy/contracts/Decreases.java](subprojects/groovy-contracts/src/main/java/groovy/contracts/Decreases.java)
- [subprojects/groovy-contracts/src/main/java/groovy/contracts/Modifies.java](subprojects/groovy-contracts/src/main/java/groovy/contracts/Modifies.java)
- [subprojects/groovy-contracts/src/main/java/groovy/contracts/ModifiesConditions.java](subprojects/groovy-contracts/src/main/java/groovy/contracts/ModifiesConditions.java)
- [subprojects/groovy-contracts/src/main/java/groovy/contracts/package-info.java](subprojects/groovy-contracts/src/main/java/groovy/contracts/package-info.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/LoopInvariantViolation.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/LoopInvariantViolation.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/LoopVariantViolation.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/LoopVariantViolation.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/MethodVariantSupport.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/MethodVariantSupport.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/RecursionVariantViolation.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/RecursionVariantViolation.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/VariantSupport.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/VariantSupport.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/ClosureExpressionEvaluationASTTransformation.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/ClosureExpressionEvaluationASTTransformation.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopContractSupport.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopContractSupport.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopInvariantASTTransformation.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopInvariantASTTransformation.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopVariantASTTransformation.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopVariantASTTransformation.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/MethodVariantASTTransformation.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/MethodVariantASTTransformation.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/MethodVariantInheritanceASTTransformation.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/MethodVariantInheritanceASTTransformation.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/ModifiesASTTransformation.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/ModifiesASTTransformation.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/ModifiesEnsuresValidationTransformation.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/ModifiesEnsuresValidationTransformation.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/visitor/AnnotationClosureVisitor.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/visitor/AnnotationClosureVisitor.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/domain/LoopInvariant.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/domain/LoopInvariant.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/generation/CandidateChecks.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/generation/CandidateChecks.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/generation/OldVariableGenerationUtility.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/generation/OldVariableGenerationUtility.java)
- [subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/generation/PostconditionGenerator.java](subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/generation/PostconditionGenerator.java)
- [subprojects/groovy-contracts/src/main/resources/META-INF/services/org.codehaus.groovy.transform.ASTTransformation](subprojects/groovy-contracts/src/main/resources/META-INF/services/org.codehaus.groovy.transform.ASTTransformation)
- [subprojects/groovy-contracts/src/spec/doc/contracts-userguide.adoc](subprojects/groovy-contracts/src/spec/doc/contracts-userguide.adoc)
- [subprojects/groovy-contracts/src/spec/test/ContractsTest.groovy](subprojects/groovy-contracts/src/spec/test/ContractsTest.groovy)
- [subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/inv/LoopDecreasesTests.groovy](subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/inv/LoopDecreasesTests.groovy)
- [subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/inv/LoopInvariantTests.groovy](subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/inv/LoopInvariantTests.groovy)
- [subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/inv/NestedClosureClassInvariantTests.groovy](subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/inv/NestedClosureClassInvariantTests.groovy)
- [subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/other/ClosureExpressionValidationTests.groovy](subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/other/ClosureExpressionValidationTests.groovy)
- [subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/post/ModifiesTests.groovy](subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/post/ModifiesTests.groovy)
- [subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/post/OldParameterPostconditionTests.groovy](subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/post/OldParameterPostconditionTests.groovy)
- [subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/post/SimplePostconditionTests.groovy](subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/post/SimplePostconditionTests.groovy)
- [subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/pre/NestedClosurePreconditionTests.groovy](subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/pre/NestedClosurePreconditionTests.groovy)

</details>



Groovy offers powerful support for Design by Contract (DbC) through the `groovy-contracts` module. This facility allows developers to specify program correctness requirements directly in the code as contracts. These contracts express class invariants, method preconditions and postconditions, loop invariants and termination measures, and frame conditions. The DbC annotations are processed at compile time by Groovy's AST transformation pipeline to generate runtime assertion checks. This page provides an in-depth technical explanation of the implementation, including key annotations such as `@Requires`, `@Ensures`, and `@Invariant`, support for loop variants and invariants, and the internal mechanics of AST transformations and contract checking infrastructure.

---

## 1. Purpose and Scope

This document explains the Groovy Design by Contract support as provided by the `groovy-contracts` subproject. It covers:

- Contract annotations: `@Requires` (preconditions), `@Ensures` (postconditions), and `@Invariant` (class and loop invariants),
- Loop termination support via `@Decreases` (variant annotations),
- The core contract AST transformation and analysis pipeline,
- Runtime enforcement mechanisms,
- The handling of closure expressions in contract annotations,
- Integration with Groovy compilation phases.

It aims at developers and engineers who want to understand the internal working of Groovy's contract system or extend/customize it.

---

## 2. Contract Annotations Overview

Groovy's DbC annotations are stable and live in the package `groovy.contracts`. The main contract annotations are:

| Annotation    | Usage                             | Description                                                                                              |
|--------------|---------------------------------|----------------------------------------------------------------------------------------------------------|
| `@Requires`  | Method or Constructor            | Specifies a precondition closure that must evaluate to `true` before method execution.                   |
| `@Ensures`   | Method or Constructor            | Specifies a postcondition closure that must hold after method execution. Supports special variables `old` and `result`. |
| `@Invariant` | Class or Loop (`for`, `while`, `do-while`) | Specifies class invariants or loop invariants evaluated at appropriate points.                           |
| `@Contracted`| Package or Class                | Marker to opt-in contract processing explicitly, enabling DbC for target packages or classes.             |
| `@Decreases` | Loop or Recursive Method        | Declares a variant (termination measure) strictly decreasing on each loop iteration or recursive call.   |
| `@Modifies`  | Method                         | Declares which fields or parameters the method is allowed to modify (frame condition).                   |

These annotations accept Groovy closures to express contracts, giving full access to language features for predicates and state description.

Sources: `groovy/contracts/package-info.java:20-45`(), `subprojects/groovy-contracts/src/spec/doc/contracts-userguide.adoc:22-89`()

---

## 3. Contract Closure Expressions

Contract conditions are closures passed as annotation members. These closures are analyzed and compiled into generated closure classes during the compilation phase. 

- **Preconditions (`@Requires`)** closures must only reference method parameters and class fields.
- **Postconditions (`@Ensures`)** closures can reference method parameters, class fields, AND may access:
  - `result` — the method return value.
  - `old` — a snapshot of the instance state before method execution.
- **Invariants (`@Invariant`)** closures reference class fields. When applied on loops, they act as loop invariants checked before each iteration.

Closure expressions undergo validation to ensure they conform to expected usage, do not have unsupported parameters, and avoid state-changing operations (like increment or assignment).

### Key validation rules include:
- Disallowing closure parameters except `old` and `result` in postconditions,
- Rejecting explicit parameter types in postconditions,
- Disallowing implicit `it` parameter usage,
- Prohibiting state-changing postfix and prefix operators inside contract closures.

This validation is implemented in the `ClosureExpressionValidator` class used during annotation processing.

Sources: `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/visitor/AnnotationClosureVisitor.java:86-178`(),  
`subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/other/ClosureExpressionValidationTests.groovy:19-248`()

---

## 4. Core AST Transformations Pipeline

The core of `groovy-contracts` contracts support relies on compile-time AST transformations that transform annotated code into runtime assertion checks. The pipeline consists of these phases:

### 4.1. AnnotationClosureVisitor

- **Role**: The key AST visitor which visits classes, interfaces, and method nodes to locate and process contract annotations (`@Requires`, `@Ensures`, `@Invariant`).
- **Work**:
  - Examines annotations with contract meta-annotations,
  - Extracts their closures,
  - Performs validation,
  - Converts contract closures into generated closure classes for runtime evaluation,
  - Stores metadata on class and method nodes to guide later code generation.

It generates synthetic classes that represent the contract predicates and later injects calls to these closures at enforcement points.

### 4.2. Contract Assertion Code Generators

Specific generators inject assertion statements corresponding to preconditions, postconditions, and invariants:

- **PreconditionGenerator** - injects assertions at method entry to check `@Requires`,
- **PostconditionGenerator** - injects assertions at method exit to check `@Ensures`, managing `old` and `result` variables,
- **ClassInvariantGenerator** - injects checks to validate `@Invariant` on class states before and after methods,
- Additional support for **old value preservation** (copies instance state to track old values),

These generators build detailed AST fragments representing assertion throw statements using the Groovy AST tools.

### 4.3. Loop-Level Contract Transformations

Separate AST transformations handle contracts attached to loops:

- `LoopInvariantASTTransformation` for `@Invariant` on loops,
- `LoopVariantASTTransformation` for `@Decreases` on loops,

which inject assertions checking loop invariants at the start of each iteration and verify strict decrease of variant values at each loop iteration.

---

### Mermaid Diagram: Contract Annotations to AST Transformations Mapping

```mermaid
graph LR
  subgraph NaturalLanguageAnnotations
    REQUIRES[@Requires (Preconditions)]
    ENSURES[@Ensures (Postconditions)]
    INVARIANT_CLASS[@Invariant (Class Invariant)]
    INVARIANT_LOOP[@Invariant (Loop Invariant)]
    DECREASES[@Decreases (Loop Variant)]
  end

  subgraph CodeEntitySpace
    AnnotationClosureVisitor["AnnotationClosureVisitor (extracts closures)"]
    PreconditionGenerator["PreconditionGenerator (injects method entry assertions)"]
    PostconditionGenerator["PostconditionGenerator (injects method exit assertions)"]
    ClassInvariantGenerator["ClassInvariantGenerator (injects class invariant assertions)"]
    LoopInvariantAST["LoopInvariantASTTransformation (loop invariant on for/while/do-while)"]
    LoopVariantAST["LoopVariantASTTransformation (loop decreases/termination measure)"]
  end

  REQUIRES --> AnnotationClosureVisitor --> PreconditionGenerator
  ENSURES --> AnnotationClosureVisitor --> PostconditionGenerator
  INVARIANT_CLASS --> AnnotationClosureVisitor --> ClassInvariantGenerator
  INVARIANT_LOOP --> LoopInvariantAST
  DECREASES --> LoopVariantAST
```

Sources:  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/visitor/AnnotationClosureVisitor.java:86-178`(),  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/generation/PostconditionGenerator.java:64-145`(),  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopInvariantASTTransformation.java:19-129`(),  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopVariantASTTransformation.java:19-161`()

---

## 5. @Requires (Preconditions)

The `@Requires` annotation declares method preconditions. Preconditions are closures evaluated at the start of the method invocation and must return `true` or the method call fails with a `PreconditionViolation`.

- The precondition closure captures method parameters and instance fields.
- The closure is rewritten into a generated closure class by the `AnnotationClosureVisitor`.
- The `PreconditionGenerator` inserts an assertion statement at the start of the method, dynamically invoking the closure.
- If the precondition fails, a formal `PreconditionViolation` (AssertionError subtype) is thrown with a clear message.

The infrastructure supports inheritance of preconditions along class hierarchies and interface implementations, combining them with logical AND semantics.

Sources: `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/visitor/AnnotationClosureVisitor.java:86-178`(),  
`subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/visitor/BaseVisitor.java`() (visiting support reference, not detailed here)

---

## 6. @Ensures (Postconditions)

`@Ensures` declares method postconditions.

- Postcondition closures execute after the method completes, receiving access to:
  - `result` — the return value,
  - `old` — a snapshot of the instance state prior to method execution.
  
- The postcondition closure is compiled into a generated closure class.
- The `PostconditionGenerator` inserts assertion code at every method exit (including return and exception paths).
- Automatic snapshot generation of `old` variables for cloneable or primitive types is handled via an added synthetic method that captures the old state.
- Postconditions support inheritance and composition similar to preconditions.

Additionally, `ModifiesEnsuresValidationTransformation` validates references to `old` values in postconditions correspond only to fields declared as modifiable by `@Modifies`, helping enforce frame conditions.

Sources:  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/generation/PostconditionGenerator.java:64-145`(),  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/ModifiesEnsuresValidationTransformation.java:35-89`(),  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/visitor/AnnotationClosureVisitor.java:86-178`()

---

## 7. @Invariant (Class and Loop Invariants)

The `@Invariant` annotation serves dual purposes:

### 7.1. Class Invariants

- Contracts specifying conditions on class fields that must hold before and after any public method invocation.
- Collected by the `AnnotationClosureVisitor` and processed by the class invariant generator phase.
- Enforced by injection of assertion calls before and after method bodies.
- Violation results in `ClassInvariantViolation` exceptions.

### 7.2. Loop Invariants

- `@Invariant` can be applied directly on loops (`for`, `while`, `do-while`).
- Loop invariants are boolean conditions checked at the start of each loop iteration.
- If violated, an assertion error of type `LoopInvariantViolation` is thrown.
- The `LoopInvariantASTTransformation` performs the rewriting:
  - Extracts the invariant closure,
  - Converts it to boolean expressions,
  - Injects assertion code at the start of the loop body,
  - Uses a try-catch block to wrap assertion errors with enhanced message context.
- After injection, it reruns compiler resolution passes over the inlined contract code to fix variable scopes and types lost during annotation closure lifting.

Execution respects JVM `-ea/-da` flags to enable/disable runtime assertion execution.

Sources:  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/visitor/AnnotationClosureVisitor.java:86-178`(),  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopInvariantASTTransformation.java:19-129`(),  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/LoopInvariantViolation.java` (for exception class reference),  
- `subprojects/groovy-contracts/src/spec/doc/contracts-userguide.adoc:134-173`()

---

## 8. Loop Variants and Termination Measures (`@Decreases`)

Termination of loops and recursion is ensured via variants that strictly decrease on each iteration or call. Groovy's `@Decreases` annotation supports this concept:

- Can be applied on loops (`for`, `while`, `do-while`) or recursive methods.
- Takes a closure returning a value that must strictly decrease and remain non-negative on each iteration.
- The `LoopVariantASTTransformation` handles loops with `@Decreases` annotation:
  - Extracts the variant expression from the closure.
  - Injects local variable assignments to store the previous and current variant values at the start and end of loop iteration.
  - Calls runtime method `VariantSupport.checkLoopVariant(prev, curr, className)` to check strict decrease and non-negativity.
  - If violated, throws a `LoopVariantViolation` with detailed context.
  - After the transformation, it re-runs resolution passes on the inlined code to fix variable scopes.
- Supports lexicographic variants when closure returns a list of values.

This termination mechanism gives strong guarantees about program progress and prevents infinite loops or recursions.

Sources:  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopVariantASTTransformation.java:19-161`(),  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/VariantSupport.java` (logic reference),  
- `subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/inv/LoopDecreasesTests.groovy:19-260`()

---

## 9. Supporting Utility: LoopContractSupport

Both `LoopInvariantASTTransformation` and `LoopVariantASTTransformation` share common helper methods in `LoopContractSupport`:

- This utility assists with re-running standard Groovy compiler visitors (`ResolveVisitor`, `StaticImportVisitor`, `VariableScopeVisitor`) over the inlined contract code, which originates from annotation closures.
- The three visitors must reprocess the contract code because annotation closures originally sit in annotation nodes, which are skipped by Groovy compiler passes for resolution and variable bindings.
- The helper identifies the enclosing class of a loop statement and re-runs semantic analysis to:
  - Resolve type references (class expressions),
  - Resolve statically imported members,
  - Bind variables to their declarations,
  ensuring the transformed code is valid with proper static typing support under `@TypeChecked` and `@CompileStatic`.

Sources: `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopContractSupport.java:19-130`()

---

## 10. AST Transformation Pipeline Summary

The DbC processing is implemented as a series of Groovy AST transformations that operate primarily during the semantic analysis phase (`CompilePhase.SEMANTIC_ANALYSIS`) and instruction selection phase (`CompilePhase.INSTRUCTION_SELECTION`):

| Transformation Class                         | Phase                      | Responsibility                                    |
|---------------------------------------------|----------------------------|-------------------------------------------------|
| `AnnotationClosureVisitor`                   | SEMANTIC_ANALYSIS          | Extracts and rewrites contract annotation closures into closure classes. |
| `PreconditionGenerator` / `PostconditionGenerator` | SEMANTIC_ANALYSIS          | Inject assertion code for pre- and postconditions in methods. |
| `ClassInvariantGenerator`                    | SEMANTIC_ANALYSIS          | Injects class invariant checks around methods.  |
| `LoopInvariantASTTransformation`             | SEMANTIC_ANALYSIS          | Injects loop invariant assertions at loop start.|
| `LoopVariantASTTransformation`               | SEMANTIC_ANALYSIS          | Injects variant bookkeeping and checks in loops.|
| `ModifiesASTTransformation`                   | SEMANTIC_ANALYSIS          | Gathers frame conditions (@Modifies) metadata.  |
| `ModifiesEnsuresValidationTransformation`    | INSTRUCTION_SELECTION      | Validates @Ensures' `old` references against @Modifies. |

Each transformation plays a part in weaving the contract assertions into the compiled bytecode with clear mapping between annotation closures and injected code.

Sources: `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopInvariantASTTransformation.java:19-129`(),  
`subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopVariantASTTransformation.java:19-161`(),  
`subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/ModifiesEnsuresValidationTransformation.java:35-89`(),  
`subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/visitor/AnnotationClosureVisitor.java:86-178`()

---

## 11. Data Flow: From Annotations to Runtime Assertion Checks

1. **Compile-time Parsing:**
   - Source code is parsed into Groovy AST.
   - Contract annotations with closure values appear as members.

2. **AnnotationClosureVisitor:**
   - Visits classes and methods.
   - Finds contract annotations.
   - Extracts and rewrites closures as separate generated closure classes.

3. **Injection of Checks:**
   - Precondition checks inserted at method entry.
   - Postcondition checks inserted at method exit, including snapshots for `old`.
   - Class invariants checked before and after methods.
   - Loop invariants checked at each loop iteration start.
   - Loop variant checks performed at loop iteration end.

4. **Compiler Passes Resolution:**
   - Inlined contract code re-resolved for static typing, imports, and variable scopes.

5. **Bytecode Generation:**
   - Transformed AST generates bytecode with contract assertions.

6. **Runtime Enforcement:**
   - Assertions execute honoring JVM `-ea`/`-da` flags.
   - Violations throw typed errors (`PreconditionViolation`, `PostconditionViolation`, `ClassInvariantViolation`, `LoopInvariantViolation`, `LoopVariantViolation`).

```mermaid
sequenceDiagram
    participant SourceCode as Groovy Source Code
    participant GroovyAST as Groovy Abstract Syntax Tree
    participant AnnotationVisitor as AnnotationClosureVisitor
    participant ASTTransforms as Contract AST Transformations
    participant BytecodeGen as Bytecode Generator
    participant Runtime as Runtime System

    SourceCode->>GroovyAST: Parse Source with contract annotations
    GroovyAST->>AnnotationVisitor: Visit contract annotations
    AnnotationVisitor->>GroovyAST: Replace closures with closure classes
    AnnotationVisitor->>ASTTransforms: Mark contract points for assertion injection
    ASTTransforms->>GroovyAST: Inject assertion AST nodes for pre, post, invariants
    ASTTransforms->>GroovyAST: Inject loop invariant and decreases checks
    GroovyAST->>BytecodeGen: Generate bytecode with assertions
    BytecodeGen->>Runtime: Execute bytecode with contract assertions

    Runtime-->>AnnotationVisitor: Throw violation exceptions on failures
```

Sources:  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/visitor/AnnotationClosureVisitor.java:86-178`(),  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/generation/PostconditionGenerator.java:64-145`(),  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopInvariantASTTransformation.java:19-129`(),  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopVariantASTTransformation.java:19-161`()

---

## 12. Error Handling

The contract system throws specialized exceptions to indicate contract violations at runtime:

| Exception Class                | Contract Type Violation       | Description                                           |
|-------------------------------|------------------------------|-------------------------------------------------------|
| `PreconditionViolation`       | Precondition (@Requires)      | Thrown when precondition evaluates to false.         |
| `PostconditionViolation`      | Postcondition (@Ensures)       | Thrown when postcondition evaluates to false.        |
| `ClassInvariantViolation`     | Class invariant (@Invariant)   | Thrown for class invariant violations before/after methods. |
| `LoopInvariantViolation`      | Loop invariant (@Invariant on loops) | Violations at iteration start of loop contracts.      |
| `LoopVariantViolation`        | Loop variant (@Decreases)       | Thrown when variant value does not strictly decrease. |

Try-catch wrappers are injected on loop invariants to convert power assertion errors into meaningful violation exceptions.

Sources: Exception classes in `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/` namespace,  
`subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopInvariantASTTransformation.java:19-129`()

---

## 13. Example Contract Usage in Groovy

The following minimal example expresses a class invariant, a precondition, and a postcondition:

```groovy
@Invariant({ speed >= 0 })
class Rocket {
    int speed = 0
    boolean started = true

    @Requires({ started })
    @Ensures({ old.speed < speed })
    def accelerate(int inc) {
        speed += inc
    }
}
```

- `@Invariant` ensures speed is always non-negative.
- `@Requires` checks the rocket must be started to accelerate.
- `@Ensures` guarantees that speed strictly increases after acceleration.

This example contract is processed and injected into class methods during compilation to generate runtime checks.

Sources:  
- `subprojects/groovy-contracts/src/spec/test/ContractsTest.groovy:21-46` (testBasicExample),  
- `subprojects/groovy-contracts/src/spec/doc/contracts-userguide.adoc:90-100`()

---

## 14. Conclusion

Groovy's `groovy-contracts` module provides comprehensive design by contract facilities built atop the language's compile-time AST transformation infrastructure. It enables declarative specification of expected program behavior using expressive Groovy closures in annotations. The system carefully rewrites closures into execution-efficient assertion checks while integrating tightly with the Groovy compilation pipeline to maintain static typing soundness. This design supports preconditions, postconditions, invariants at both class and loop levels, and termination variants, all guarded by specialized runtime exceptions and configurable via JVM assertion flags. The architecture supports contract inheritance, frame conditions, and static compilation.

Developers can employ this framework to improve program reliability, document specifications formally, and catch violations early through automated assertions.

---

# References

- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/visitor/AnnotationClosureVisitor.java:86-178`  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopVariantASTTransformation.java:19-161`  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopInvariantASTTransformation.java:19-129`  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/LoopContractSupport.java:19-130`  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/generation/PostconditionGenerator.java:64-145`  
- `subprojects/groovy-contracts/src/main/java/org/apache/groovy/contracts/ast/ModifiesEnsuresValidationTransformation.java:35-89`  
- `subprojects/groovy-contracts/src/spec/doc/contracts-userguide.adoc:22-173`  
- `subprojects/groovy-contracts/src/spec/test/ContractsTest.groovy:21-246`  
- `subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/inv/LoopDecreasesTests.groovy:19-260`  
- `subprojects/groovy-contracts/src/test/groovy/org/apache/groovy/contracts/tests/other/ClosureExpressionValidationTests.groovy:19-248`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/groovy-build/SKILL.md](.agents/skills/groovy-build/SKILL.md)
- [.agents/skills/groovy-fix-workflow/SKILL.md](.agents/skills/groovy-fix-workflow/SKILL.md)
- [.agents/skills/groovy-internals/SKILL.md](.agents/skills/groovy-internals/SKILL.md)
- [.agents/skills/groovy-jira/SKILL.md](.agents/skills/groovy-jira/SKILL.md)
- [.agents/skills/groovy-jira/jira-issue.sh](.agents/skills/groovy-jira/jira-issue.sh)
- [.agents/skills/groovy-jira/jira-search.sh](.agents/skills/groovy-jira/jira-search.sh)
- [.agents/skills/groovy-reassess/SKILL.md](.agents/skills/groovy-reassess/SKILL.md)
- [.agents/skills/groovy-reassess/dashboard.groovy](.agents/skills/groovy-reassess/dashboard.groovy)
- [.agents/skills/groovy-reproducer/SKILL.md](.agents/skills/groovy-reproducer/SKILL.md)
- [.agents/skills/groovy-reproducer/safety-prescreen.sh](.agents/skills/groovy-reproducer/safety-prescreen.sh)
- [.agents/skills/groovy-skills/SKILL.md](.agents/skills/groovy-skills/SKILL.md)
- [.agents/skills/groovy-tests/SKILL.md](.agents/skills/groovy-tests/SKILL.md)
- [.agents/skills/groovy-triage/SKILL.md](.agents/skills/groovy-triage/SKILL.md)
- [.agents/skills/groovysh/SKILL.md](.agents/skills/groovysh/SKILL.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.adoc](README.adoc)
- [config/codenarc/codenarc.groovy](config/codenarc/codenarc.groovy)
- [src/antlr/GroovyLexer.g4](src/antlr/GroovyLexer.g4)
- [src/antlr/GroovyParser.g4](src/antlr/GroovyParser.g4)
- [src/main/java/groovy/lang/Closure.java](src/main/java/groovy/lang/Closure.java)
- [src/main/java/groovy/lang/ExpandoMetaClass.java](src/main/java/groovy/lang/ExpandoMetaClass.java)
- [src/main/java/groovy/lang/MetaClassImpl.java](src/main/java/groovy/lang/MetaClassImpl.java)
- [src/main/java/groovy/lang/MetaMethod.java](src/main/java/groovy/lang/MetaMethod.java)
- [src/main/java/groovy/transform/DefaultsMode.java](src/main/java/groovy/transform/DefaultsMode.java)
- [src/main/java/groovy/transform/TupleConstructor.java](src/main/java/groovy/transform/TupleConstructor.java)
- [src/main/java/groovy/transform/stc/POJO.java](src/main/java/groovy/transform/stc/POJO.java)
- [src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java](src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java)
- [src/main/java/org/codehaus/groovy/ast/MultipleAssignmentMetadata.java](src/main/java/org/codehaus/groovy/ast/MultipleAssignmentMetadata.java)
- [src/main/java/org/codehaus/groovy/ast/expr/ArrayExpression.java](src/main/java/org/codehaus/groovy/ast/expr/ArrayExpression.java)
- [src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java](src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java)
- [src/main/java/org/codehaus/groovy/classgen/ExtendedVerifier.java](src/main/java/org/codehaus/groovy/classgen/ExtendedVerifier.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/AssertionWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/AssertionWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionHelper.java](src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionHelper.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionMultiTypeDispatcher.java](src/main/java/org/codehaus/groovy/classgen/asm/BinaryExpressionMultiTypeDispatcher.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/BytecodeVariable.java](src/main/java/org/codehaus/groovy/classgen/asm/BytecodeVariable.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/CompileStack.java](src/main/java/org/codehaus/groovy/classgen/asm/CompileStack.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/InvocationWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/InvocationWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/MopWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/MopWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/StatementWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/StatementWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/WriterController.java](src/main/java/org/codehaus/groovy/classgen/asm/WriterController.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/indy/sc/IndyStaticTypesMultiTypeDispatcher.java](src/main/java/org/codehaus/groovy/classgen/asm/indy/sc/IndyStaticTypesMultiTypeDispatcher.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticInvocationWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticInvocationWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesBinaryExpressionMultiTypeDispatcher.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesBinaryExpressionMultiTypeDispatcher.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesCallSiteWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesStatementWriter.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesStatementWriter.java)
- [src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesWriterController.java](src/main/java/org/codehaus/groovy/classgen/asm/sc/StaticTypesWriterController.java)
- [src/main/java/org/codehaus/groovy/control/CompilationUnit.java](src/main/java/org/codehaus/groovy/control/CompilationUnit.java)
- [src/main/java/org/codehaus/groovy/control/CompilerConfiguration.java](src/main/java/org/codehaus/groovy/control/CompilerConfiguration.java)
- [src/main/java/org/codehaus/groovy/control/ResolveVisitor.java](src/main/java/org/codehaus/groovy/control/ResolveVisitor.java)
- [src/main/java/org/codehaus/groovy/control/messages/Message.java](src/main/java/org/codehaus/groovy/control/messages/Message.java)
- [src/main/java/org/codehaus/groovy/control/messages/SimpleMessage.java](src/main/java/org/codehaus/groovy/control/messages/SimpleMessage.java)
- [src/main/java/org/codehaus/groovy/control/messages/WarningMessage.java](src/main/java/org/codehaus/groovy/control/messages/WarningMessage.java)
- [src/main/java/org/codehaus/groovy/runtime/ArrayGroovyMethods.java](src/main/java/org/codehaus/groovy/runtime/ArrayGroovyMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java](src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/MultipleAssignmentSupport.java](src/main/java/org/codehaus/groovy/runtime/MultipleAssignmentSupport.java)
- [src/main/java/org/codehaus/groovy/runtime/NullObject.java](src/main/java/org/codehaus/groovy/runtime/NullObject.java)
- [src/main/java/org/codehaus/groovy/runtime/ParallelCollectionExtensions.java](src/main/java/org/codehaus/groovy/runtime/ParallelCollectionExtensions.java)
- [src/main/java/org/codehaus/groovy/runtime/StreamGroovyMethods.java](src/main/java/org/codehaus/groovy/runtime/StreamGroovyMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/StringGroovyMethods.java](src/main/java/org/codehaus/groovy/runtime/StringGroovyMethods.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java](src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaClass.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaMethod.java](src/main/java/org/codehaus/groovy/runtime/metaclass/ClosureMetaMethod.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java](src/main/java/org/codehaus/groovy/runtime/metaclass/MetaMethodIndex.java)
- [src/main/java/org/codehaus/groovy/runtime/metaclass/TransformMetaMethod.java](src/main/java/org/codehaus/groovy/runtime/metaclass/TransformMetaMethod.java)
- [src/main/java/org/codehaus/groovy/tools/javac/JavaAwareCompilationUnit.java](src/main/java/org/codehaus/groovy/tools/javac/JavaAwareCompilationUnit.java)
- [src/main/java/org/codehaus/groovy/tools/javac/JavacJavaCompiler.java](src/main/java/org/codehaus/groovy/tools/javac/JavacJavaCompiler.java)
- [src/main/java/org/codehaus/groovy/tools/javac/MemJavaFileObject.java](src/main/java/org/codehaus/groovy/tools/javac/MemJavaFileObject.java)
- [src/main/java/org/codehaus/groovy/tools/javac/RawJavaFileObject.java](src/main/java/org/codehaus/groovy/tools/javac/RawJavaFileObject.java)
- [src/main/java/org/codehaus/groovy/util/FloatArrayIterable.java](src/main/java/org/codehaus/groovy/util/FloatArrayIterable.java)
- [src/main/java/org/codehaus/groovy/vmplugin/v8/PluginDefaultGroovyMethods.java](src/main/java/org/codehaus/groovy/vmplugin/v8/PluginDefaultGroovyMethods.java)
- [src/spec/doc/_working-with-arrays.adoc](src/spec/doc/_working-with-arrays.adoc)
- [src/spec/doc/core-closures.adoc](src/spec/doc/core-closures.adoc)
- [src/spec/doc/core-differences-java.adoc](src/spec/doc/core-differences-java.adoc)
- [src/spec/doc/core-gdk.adoc](src/spec/doc/core-gdk.adoc)
- [src/spec/doc/core-object-orientation.adoc](src/spec/doc/core-object-orientation.adoc)
- [src/spec/doc/core-operators.adoc](src/spec/doc/core-operators.adoc)
- [src/spec/doc/core-semantics.adoc](src/spec/doc/core-semantics.adoc)
- [src/spec/doc/core-syntax.adoc](src/spec/doc/core-syntax.adoc)
- [src/spec/test/ClassTest.groovy](src/spec/test/ClassTest.groovy)
- [src/spec/test/ClosuresSpecTest.groovy](src/spec/test/ClosuresSpecTest.groovy)
- [src/spec/test/DifferencesFromJavaTest.groovy](src/spec/test/DifferencesFromJavaTest.groovy)
- [src/spec/test/OperatorsTest.groovy](src/spec/test/OperatorsTest.groovy)
- [src/spec/test/PrimitiveTest.groovy](src/spec/test/PrimitiveTest.groovy)
- [src/spec/test/SaferScriptingASTTransformsTest.groovy](src/spec/test/SaferScriptingASTTransformsTest.groovy)
- [src/spec/test/SemanticsTest.groovy](src/spec/test/SemanticsTest.groovy)
- [src/spec/test/SyntaxTest.groovy](src/spec/test/SyntaxTest.groovy)
- [src/spec/test/gdk/WorkingWithArraysTest.groovy](src/spec/test/gdk/WorkingWithArraysTest.groovy)
- [src/spec/test/objectorientation/MethodsTest.groovy](src/spec/test/objectorientation/MethodsTest.groovy)
- [src/spec/test/typing/TypeCheckingHintsTest.groovy](src/spec/test/typing/TypeCheckingHintsTest.groovy)
- [src/spec/test/typing/TypeCheckingJavaTest.java](src/spec/test/typing/TypeCheckingJavaTest.java)
- [src/spec/test/typing/TypeCheckingTest.groovy](src/spec/test/typing/TypeCheckingTest.groovy)
- [src/test-resources/META-INF/groovy/org.codehaus.groovy.runtime.ExtensionModule](src/test-resources/META-INF/groovy/org.codehaus.groovy.runtime.ExtensionModule)
- [src/test-resources/core/Array_01x.groovy](src/test-resources/core/Array_01x.groovy)
- [src/test-resources/core/SafeChainOperator.groovy](src/test-resources/core/SafeChainOperator.groovy)
- [src/test/groovy/bugs/Groovy11046.groovy](src/test/groovy/bugs/Groovy11046.groovy)
- [src/test/groovy/bugs/Groovy11196.groovy](src/test/groovy/bugs/Groovy11196.groovy)
- [src/test/groovy/bugs/Groovy11929.groovy](src/test/groovy/bugs/Groovy11929.groovy)
- [src/test/groovy/bugs/Groovy12062.groovy](src/test/groovy/bugs/Groovy12062.groovy)
- [src/test/groovy/bugs/Groovy6360.groovy](src/test/groovy/bugs/Groovy6360.groovy)
- [src/test/groovy/bugs/Groovy6567.groovy](src/test/groovy/bugs/Groovy6567.groovy)
- [src/test/groovy/bugs/Groovy7721Bug.groovy](src/test/groovy/bugs/Groovy7721Bug.groovy)
- [src/test/groovy/bugs/Groovy8002.groovy](src/test/groovy/bugs/Groovy8002.groovy)
- [src/test/groovy/bugs/Groovy9556.groovy](src/test/groovy/bugs/Groovy9556.groovy)
- [src/test/groovy/bugs/JavaClosureSubclassCallOverrideBug.java](src/test/groovy/bugs/JavaClosureSubclassCallOverrideBug.java)
- [src/test/groovy/bugs/groovy8531/Groovy8531.groovy](src/test/groovy/bugs/groovy8531/Groovy8531.groovy)
- [src/test/groovy/bugs/groovy8531/Reducer.java](src/test/groovy/bugs/groovy8531/Reducer.java)
- [src/test/groovy/gls/invocation/ClosureDelegationTest.groovy](src/test/groovy/gls/invocation/ClosureDelegationTest.groovy)
- [src/test/groovy/gls/invocation/MethodSelectionTest.groovy](src/test/groovy/gls/invocation/MethodSelectionTest.groovy)
- [src/test/groovy/gls/statements/MultipleAssignmentDeclarationTest.groovy](src/test/groovy/gls/statements/MultipleAssignmentDeclarationTest.groovy)
- [src/test/groovy/groovy/RegularExpressionsTest.groovy](src/test/groovy/groovy/RegularExpressionsTest.groovy)
- [src/test/groovy/groovy/lang/GroovyClassLoaderTest.groovy](src/test/groovy/groovy/lang/GroovyClassLoaderTest.groovy)
- [src/test/groovy/groovy/lang/MixinTest.groovy](src/test/groovy/groovy/lang/MixinTest.groovy)
- [src/test/groovy/groovy/transform/stc/ClosureParamTypeInferenceSTCTest.groovy](src/test/groovy/groovy/transform/stc/ClosureParamTypeInferenceSTCTest.groovy)
- [src/test/groovy/groovy/transform/stc/STCAssignmentTest.groovy](src/test/groovy/groovy/transform/stc/STCAssignmentTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/CombinedIndyAndStaticCompilationTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/CombinedIndyAndStaticCompilationTest.groovy)
- [src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompilationTest.groovy](src/test/groovy/org/codehaus/groovy/classgen/asm/sc/StaticCompilationTest.groovy)
- [src/test/groovy/org/codehaus/groovy/control/CompilerConfigurationTest.java](src/test/groovy/org/codehaus/groovy/control/CompilerConfigurationTest.java)
- [src/test/groovy/org/codehaus/groovy/transform/traitx/Groovy11968.groovy](src/test/groovy/org/codehaus/groovy/transform/traitx/Groovy11968.groovy)
- [subprojects/groovy-ginq/build.gradle](subprojects/groovy-ginq/build.gradle)
- [subprojects/groovy-ginq/src/main/groovy/groovy/ginq/transform/GQ.java](subprojects/groovy-ginq/src/main/groovy/groovy/ginq/transform/GQ.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqGroovyMethods.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqGroovyMethods.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBaseVisitor.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBaseVisitor.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBuilder.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstBuilder.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstOptimizer.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstOptimizer.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstVisitor.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/GinqAstVisitor.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/JoinExpression.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/JoinExpression.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/SetOperationExpression.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/SetOperationExpression.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/ShutdownExpression.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/dsl/expression/ShutdownExpression.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/AbstractBound.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/AbstractBound.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Partition.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Partition.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/PartitionImpl.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/PartitionImpl.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Queryable.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Queryable.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollection.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollection.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableHelper.groovy](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableHelper.groovy)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/RowBound.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/RowBound.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/ValueBound.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/ValueBound.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Window.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Window.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowDefinition.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowDefinition.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowDefinitionImpl.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowDefinitionImpl.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowImpl.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/WindowImpl.java)
- [subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/transform/GinqASTTransformation.java](subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/transform/GinqASTTransformation.java)
- [subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc](subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc)
- [subprojects/groovy-ginq/src/spec/test/org/apache/groovy/ginq/GinqTest.groovy](subprojects/groovy-ginq/src/spec/test/org/apache/groovy/ginq/GinqTest.groovy)
- [subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/GinqErrorTest.groovy](subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/GinqErrorTest.groovy)
- [subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollectionTest.groovy](subprojects/groovy-ginq/src/test/groovy/org/apache/groovy/ginq/provider/collection/runtime/QueryableCollectionTest.groovy)
- [subprojects/groovy-groovysh/AGENTS.md](subprojects/groovy-groovysh/AGENTS.md)

</details>



This glossary provides definitions and detailed explanations of important codebase-specific terms, jargon, abbreviations, and domain concepts relevant to the Apache Groovy project. It is intended for onboarding engineers and developers who want to understand the Groovy source code deeply. For each term, references to concrete classes, files, and line ranges are provided for further exploration.

---

## Abstract Syntax Tree (AST)

Groovy's source code is represented internally as an **Abstract Syntax Tree (AST)**. The AST is a hierarchical structure of nodes, each representing syntactic constructs like classes, methods, expressions, statements, etc. The tree is manipulated during Groovy compilation phases.

- **ASTNode**: Base class for all AST nodes, located in `org.codehaus.groovy.ast.ASTNode` (not given here but a core class).
- Common subclasses include `ClassNode`, `MethodNode`, `Expression`, `Statement`.
- The AST is built from the Groovy source code by **`AstBuilder`** (`src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java`), which uses ANTLR4 to parse Groovy grammar (file: `src/antlr/GroovyParser.g4`).

The AST is key to most compile-time operations: transformation, analysis, static type checking, bytecode generation, and meta-programming.

Sources: `src/antlr/GroovyParser.g4`, `src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java`[19-500]()

---

## Bytecode Generation

Groovy compiles its AST into JVM bytecode usable by the Java Virtual Machine.

- The main class driving bytecode emission is **`AsmClassGenerator`** (`src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java`), which visits the AST nodes and emits Java bytecode instructions using ASM library.
- **WriterController** is a component coordinating writing of bytecode instructions.
- It handles conversion of methods, fields, closures, properties, and Groovy's dynamic call sites.
- Supports bytecode target versions via `CompilerConfiguration` (e.g., JDK17, JDK18, see below).

This compilation step replaces dynamic Groovy constructs into actual JVM instructions, with optimizations like invokedynamic support.

Sources: `src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java`[19-1500]()

---

## CompilerConfiguration

The class **`CompilerConfiguration`** (`src/main/java/org/codehaus/groovy/control/CompilerConfiguration.java`) defines configuration options controlling the Groovy compilation process, including optimization flags and bytecode target levels.

- Contains constants for target JDK versions (e.g., `JDK17` = "17", `JDK21` = "21").
- Supports enabling features such as `invokedynamic` for dynamic call optimizations.
- Also handles source encoding, customizers, and parallel parsing options.

This class serves as the central point to influence compilation behavior.

Sources: `src/main/java/org/codehaus/groovy/control/CompilerConfiguration.java`[53-600]()

---

## DefaultGroovyMethods (DGM)

The **DefaultGroovyMethods** class (`src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java`) provides the core extension methods ("Groovy JDK" or GDK) that add dynamic and utility methods to standard Java classes at runtime.

- Defines many static methods that behave like instance methods on target classes by convention (first parameter is the receiver).
- Includes common utility methods for collections, strings, files, numbers, and more.
- Examples: `reverse()`, `each()`, `collect()`, `findAll()`.
- DGM methods enable Groovy's expressive syntax by enhancing base Java types without modifying the classes' actual bytecode.

They are registered into Groovy's meta-class system enabling dynamic method dispatch.

Sources: `src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java`[19-5000]()

---

## GINQ (Groovy Integrated Query)

**GINQ** is Groovy's feature for querying collections and streams using SQL-like syntax embedded in Groovy code.

- Query syntax uses keywords like `from`, `select`, `where`, `groupby`, etc.
- The queries are written inside special blocks (`GQ { }` or `GQL { }`).
- GINQ calls are transformed from this syntax into a fluent **Queryable** API that performs the operations lazily.
- The **`GinqAstWalker`** (`subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy`) traverses the parsed AST of GINQ expressions and rewrites them into method calls compatible with Groovy's runtime.
- Supports data sources: `Iterable`, `Stream`, arrays, and previous GINQ results.
- Can express joins, filtering, grouping, aggregation, set operations (union, intersect, minus), limits, offsets, ordering, and window functions.

An example query:
```groovy
def result = GQ {
    from p in persons
    where p.age > 30
    select p.name, p.age
}.toList()
```

Defines the `Queryable` interface and its implementation to process query pipelines efficiently.

Sources:  
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy`[19-700](),  
- `subprojects/groovy-ginq/src/spec/test/org/apache/groovy/ginq/GinqTest.groovy`[19-221](),  
- `subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc`[22-172]()

---

## MetaClass

Groovy implements dynamic method dispatch using the **Meta-Class Protocol (MOP)**.

- The core class for this is **`MetaClassImpl`** (`src/main/java/groovy/lang/MetaClassImpl.java`), implementing `groovy.lang.MetaClass`.
- It intercepts property reads/writes, method calls, propertyMissing, and methodMissing hooks.
- Supports runtime adding/removing methods and properties.
- Delegates to `MetaMethod` and `MetaProperty` abstractions that encapsulate method and property details respectively.
- Has synthetic method names for special Groovy hooks:  
  - instance methodMissing: `"methodMissing"`  
  - instance propertyMissing: `"propertyMissing"`  
  - static methodMissing: `"$static_methodMissing"`  
  - static propertyMissing: `"$static_propertyMissing"`
- Works together with `MetaClassRegistry` and `ExpandoMetaClass` for dynamic enhancements.
- Supports call site caching optimizations.

MetaClass is fundamental to Groovy's dynamic behavior and meta-programming facilities.

Sources: `src/main/java/groovy/lang/MetaClassImpl.java`[19-4000]()

---

## MetaMethod and MetaProperty

- **MetaMethod** represents a method in the MOP, managing dynamic dispatch of a method call on an object.
- **MetaProperty** represents a property accessor or mutator.

Both interfaces have multiple implementations supporting regular Java reflection methods, dynamically added methods, or generated methods at runtime.

They are heavily used by `MetaClassImpl` to manage method/property lookup and invocation efficiently.

Sources: `src/main/java/groovy/lang/MetaClassImpl.java` (calls and imports) [19-4000]()

---

## Queryable and NamedRecord (GINQ runtime)

- **Queryable** is an interface defining a lazy, composable query pipeline result for GINQ queries.
- Implementations provide methods like `toList()`, `stream()`.
- **NamedRecord** is a data structure representing a result row with named fields allowing property-style access to selected columns.

They appear in `org.apache.groovy.ginq.provider.collection.runtime` and support runtime evaluation of GINQ.

Sources: `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/runtime/Queryable.groovy` (not shown in provided files but referenced),  
`subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy`[19-600]()

---

## Range Types

Groovy supports various range types used for index ranges, loops, and intervals:

- `IntRange` for integer ranges.
- `ObjectRange` for object comparisons.
- `EmptyRange` for empty ranges.
- Common interface: `Range`.
- These classes support expressions like `1..10`, used extensively in Groovy programming.

They appear in `groovy.lang` package and are referenced widely by GDK methods.

Sources: `src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java` imports `[1-150]()` references, e.g., `groovy.lang.IntRange`, `groovy.lang.ObjectRange`.

---

## Static Compilation (Static Types)

Groovy supports static compilation through annotations `@CompileStatic` and type checking with `@TypeChecked`.

- The compiler transforms Groovy code into statically typed bytecode, enabling better performance and type safety.
- Uses call site caching and specialized bytecode generation in `AsmClassGenerator`.
- Has specialized call site writers like `StaticTypesCallSiteWriter` (not shown here).
- Also involves `ResolveVisitor` (`src/main/java/org/codehaus/groovy/control/ResolveVisitor.java`), which resolves types and converts variable expressions to class expressions during compile phases.

Static compilation converts dynamic Groovy code into efficient JVM bytecode with Java-like semantics while preserving Groovy features when possible.

Sources:  
- `src/main/java/org/codehaus/groovy/control/ResolveVisitor.java`[19-300](),  
- `src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java`[19-1500](),  
- overall context from `DefaultGroovyMethods.java`

---

## ANTLR Grammar

Groovy source code parsing is powered by ANTLR4 grammar:

- `GroovyParser.g4` (`src/antlr/GroovyParser.g4`) defines the top-level parsing rules.
- Supports Groovy language constructs including all statement types, expressions, class declarations, annotations, identifiers, etc.
- Extended with Groovy-specific constructs like traits, records, and sealed classes.
- The grammar is adapted from Java ANTLR grammar with additions for Groovy syntax.

GroovyParser produces a parse tree, which `AstBuilder` converts into the AST.

Sources: `src/antlr/GroovyParser.g4`[1-441]()

---

## Data Flow: Natural Language Query to GINQ Code Entity

```mermaid
flowchart TD
    NLQuery["Natural Language: SQL-like Query"]
    GQBlock["Groovy GQ Block (GQ {...})"]
    GinqAstBuilder["GinqAstBuilder (Builds GINQ AST)"]
    GinqAstWalker["GinqAstWalker (Transforms AST)"]
    QueryableAPI["Queryable API (runtime)"]
    ListResult["List / Stream Result"]

    NLQuery --> GQBlock --> GinqAstBuilder --> GinqAstWalker --> QueryableAPI --> ListResult

    classDef codeNode fill:#fff,stroke:#000,stroke-width:1px;
    class GQBlock,GinqAstBuilder,GinqAstWalker,QueryableAPI codeNode;
```

This diagram shows how a natural language-like SQL query embedded within a `GQ { ... }` block gets parsed into an AST by `GinqAstBuilder`, transformed into chainable method calls by `GinqAstWalker`, and finally, at runtime, executed via the `Queryable` API producing query results.

Sources:  
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/GinqAstWalker.groovy`[19-300](),  
- `subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc`[22-100]()

---

## Data Flow: Java Classes to MetaClass Dynamic Dispatch

```mermaid
flowchart TD
    JavaClass["Standard Java Class"]
    MetaClassImpl["MetaClassImpl"]
    MetaMethod["MetaMethod"]
    MethodCall["Groovy Method Call"]
    MethodMissing["methodMissing / propertyMissing hooks"]

    JavaClass --> MetaClassImpl
    MethodCall --> MetaClassImpl
    MetaClassImpl -->|dispatches| MetaMethod
    MetaMethod --> JavaClass
    MetaClassImpl -->|fallback| MethodMissing

    classDef codeNode fill:#fff,stroke:#000,stroke-width:1px;
    class MetaClassImpl,MetaMethod codeNode;
```

This diagram illustrates the dynamic method dispatch process at runtime:

- Normal Groovy calls on Java (or Groovy) objects are dispatched via `MetaClassImpl`.
- `MetaClassImpl` resolves methods using `MetaMethod` instances representing underlying reflection or generated methods.
- If no method is found, hooks like `methodMissing` or `propertyMissing` are called dynamically.

This underpins Groovy's dynamic behavior and meta-programming hooks.

Sources: `src/main/java/groovy/lang/MetaClassImpl.java`[124-500]()

---

## Important Concepts and Classes Summary Table

| Term                  | Description                                                                                  | Key Class/File                             |
|-----------------------|----------------------------------------------------------------------------------------------|--------------------------------------------|
| Abstract Syntax Tree   | The hierarchical tree representation of Groovy source code during compilation                | `AstBuilder.java`, `GroovyParser.g4`      |
| Bytecode Generation   | Conversion of AST to JVM bytecode via ASM instrumentation                                     | `AsmClassGenerator.java`                    |
| Compiler Configuration| Compilation flags and bytecode target versions                                               | `CompilerConfiguration.java`                |
| DefaultGroovyMethods   | Dynamic added utility methods to standard Java classes (Groovy JDK)                          | `DefaultGroovyMethods.java`                  |
| GINQ                  | Groovy Integrated Query: SQL-like querying syntax over collections                            | `GinqAstWalker.groovy`, `GinqTest.groovy`  |
| MetaClass Protocol     | Dynamic method dispatch mechanism, with hooks for missing methods/properties                 | `MetaClassImpl.java`                         |
| Static Compilation     | Annotation-driven static type checking and compilation to performant bytecode                | `ResolveVisitor.java`, `AsmClassGenerator.java` |
| ANTLR Grammar          | The grammar file specifying Groovy language syntax for parsing                              | `GroovyParser.g4`                           |
| Range Types            | Classes supporting range operations (e.g. `1..10`)                                          | `DefaultGroovyMethods.java` (references)   |
| Queryable / NamedRecord| Runtime interfaces and classes representing GINQ query results                              | `GinqAstWalker.groovy` references           |

---

This glossary captures core terms in Groovy's internals helping new contributors navigate the complex codebase efficiently. For a deeper dive into any topic, follow the source code references provided and explore linked wiki chapters on language processing, meta-programming, and querying.

Sources:  
- `src/main/java/org/codehaus/groovy/runtime/DefaultGroovyMethods.java`[19-400](),  
- `src/main/java/groovy/lang/MetaClassImpl.java`[124-400](),  
- `src/main/java/org/codehaus/groovy/classgen/AsmClassGenerator.java`[19-80](),  
- `src/main/java/org/codehaus/groovy/control/CompilerConfiguration.java`[53-200](),  
- `src/main/java/org/codehaus/groovy/control/ResolveVisitor.java`[97-400](),  
- `src/antlr/GroovyParser.g4`[1-441](),  
- `src/main/java/org/apache/groovy/parser/antlr4/AstBuilder.java`[19-500](),  
- `subprojects/groovy-ginq/src/main/groovy/org/apache/groovy/ginq/provider/collection/GinqAstWalker.groovy`[19-400](),  
- `subprojects/groovy-ginq/src/spec/test/org/apache/groovy/ginq/GinqTest.groovy`[19-221](),  
- `subprojects/groovy-ginq/src/spec/doc/ginq-userguide.adoc`[22-172]()