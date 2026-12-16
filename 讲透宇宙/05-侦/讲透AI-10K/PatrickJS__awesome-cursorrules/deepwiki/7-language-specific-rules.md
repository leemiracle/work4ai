<!-- source: DeepWiki mcp.deepwiki.com · repo PatrickJS/awesome-cursorrules · page 7 Language-Specific Rules · fetched 2026-11-19 -->

# Language-Specific Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules-new/cpp.mdc](rules-new/cpp.mdc)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules](rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules)
- [rules/cpp-programming-guidelines-cursorrules-prompt-file/README.md](rules/cpp-programming-guidelines-cursorrules-prompt-file/README.md)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules](rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules)
- [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md](rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md)

</details>



This page documents the language-specific rules available in the awesome-cursorrules repository. These rules provide tailored guidance for Cursor AI code generation when working with specific programming languages, independent of frameworks or libraries. For framework-specific rules, see [Web Development Rules](#3) or [Backend Development Rules](#5).

## Purpose and Scope

Language-specific rules define coding standards, naming conventions, file organization, and best practices specific to particular programming languages. They help maintain consistent, high-quality code by ensuring that Cursor AI generates code that follows established language idioms and patterns.

Unlike framework-specific rules, which focus on architecture and patterns for specific libraries or platforms, language-specific rules provide foundational guidance that applies across any project using a particular language.

Sources: [README.md:178-212]()

## Core Components of Language-Specific Rules

Language-specific rules typically include the following key components:

| Component | Description | Examples |
|-----------|-------------|----------|
| Naming Conventions | Standards for variable, function, class, and file naming | PascalCase for C++ classes, camelCase for TypeScript variables |
| Code Organization | File structure, module patterns, and code layout | Header/implementation separation in C++, module exports in TypeScript |
| Memory Management | Guidelines for resource handling | Smart pointers in C++, garbage collection considerations in JS |
| Language Idioms | Language-specific patterns and features | Use of `std::optional` in C++, type guards in TypeScript |
| Project Structure | Directory organization and file naming patterns | include/src separation in C++, src/types structure in TypeScript |
| Error Handling | Approaches to managing exceptions and errors | Try/catch patterns, error codes vs exceptions |

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:8-134](), [rules-new/cpp.mdc:8-133]()

## Language-Specific Rule Structure

### Diagram: Language-Specific Rules Architecture

```mermaid
flowchart TD
    A["Language-Specific Rules File<br>(.cursorrules)"] --- B["File Pattern Matching<br>(globs directive)"]
    A --- C["Basic Principles<br>Section"]
    A --- D["Nomenclature<br>Section"]
    A --- E["Code Structure<br>Section"]
    A --- F["Language Idioms<br>Section"]
    A --- G["Project Structure<br>Section"]
    
    C --> C1["Documentation Standards"]
    C --> C2["Style Conventions"]
    
    D --> D1["Naming Conventions<br>(PascalCase, camelCase, etc.)"]
    D --> D2["Reserved Words<br>and Patterns"]
    
    E --> E1["Function Design"]
    E --> E2["Class Organization"]
    E --> E3["Module Patterns"]
    
    F --> F1["Standard Library Usage"]
    F --> F2["Language-Specific Features"]
    
    G --> G1["Directory Structure"]
    G --> G2["File Organization"]
```

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:8-134](), [rules-new/cpp.mdc:8-133]()

## Available Language-Specific Rules

### C++ Programming Guidelines

The C++ guidelines focus on modern C++ practices, memory management, and class design. These rules specify naming conventions (PascalCase for classes, camelCase for methods), project structure (include/src separation), and memory management approaches (RAII, smart pointers).

Key highlights include:
- Rule of Five/Zero for resource management
- SOLID principles for class design
- Smart pointer usage (`std::unique_ptr`, `std::shared_ptr`)
- Standard library utilization
- Concurrency best practices

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:8-134](), [rules/cpp-programming-guidelines-cursorrules-prompt-file/README.md:1-30]()

### Python for LLM and ML Workflows

The Python rules for LLM and ML workflows emphasize code quality, modular design, and performance optimization for AI applications. They include guidance on type annotations, asynchronous programming, and ML-specific practices.

Key aspects include:
- Type hinting with the `typing` module
- Google-style docstrings
- Experiment configuration and tracking
- Asynchronous programming
- Caching and performance optimization

Sources: [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:1-107](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/README.md:1-39]()

### TypeScript and JavaScript

TypeScript and JavaScript rules focus on type safety, modern ECMAScript features, and consistent coding patterns. These guidelines cover everything from type annotations to module organization.

### Diagram: Code Entity to Rule Mapping

```mermaid
graph TD
    subgraph "C++ Rules"
        CPP["cpp-programming-guidelines<br>.cursorrules"] --- CPP1["PascalCase for Classes<br>Example: class MyClass"]
        CPP --- CPP2["camelCase for Methods<br>Example: void doSomething()"]
        CPP --- CPP3["std::unique_ptr<br>Memory Management"]
        CPP --- CPP4["RAII Pattern<br>Resource Management"]
    end
    
    subgraph "Python Rules"
        PY["python-llm-ml-workflow<br>.cursorrules"] --- PY1["Type Annotations<br>def func(x: int) -> str:"]
        PY --- PY2["Async Programming<br>async def fetch_data():"]
        PY --- PY3["ML Experiment Config<br>hydra.compose()"]
        PY --- PY4["LLM Context Management<br>conversation = deque()"]
    end
    
    subgraph "TypeScript Rules"
        TS["typescript-clasp<br>.cursorrules"] --- TS1["Interface Definitions<br>interface UserData {}"]
        TS --- TS2["Type Guards<br>function isUser(obj: any): obj is User"]
        TS --- TS3["Module Exports<br>export const func = ()"]
    end
```

Sources: [README.md:178-212](), [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:18-33](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:33-83]()

## Implementation and Usage

### Applying Language-Specific Rules to Projects

To apply language-specific rules to your project:

1. Choose the appropriate language-specific `.cursorrules` file from the repository
2. Copy the file to your project's root directory
3. Cursor AI will automatically apply these rules when generating code for files matching the specified patterns

For example, to apply C++ programming guidelines:

```bash
# Copy the C++ rules to your project
cp awesome-cursorrules/rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules .
```

Sources: [README.md:234-249]()

### Customizing Language-Specific Rules

You can customize the language-specific rules to match your project's specific requirements by modifying the `.cursorrules` file. This allows you to:

- Adjust naming conventions
- Modify code organization preferences
- Add project-specific idioms and patterns
- Integrate with your team's coding standards

### Diagram: Language Rule Customization Flow

```mermaid
sequenceDiagram
    participant "Developer" as Dev
    participant "awesome-cursorrules<br>Repository" as Repo
    participant "Project<br>Directory" as Project
    participant "Cursor AI" as Cursor
    
    Dev->>Repo: Find appropriate language rules
    Repo-->>Dev: Provide .cursorrules file
    Dev->>Dev: Customize rules as needed
    Dev->>Project: Place .cursorrules in project root
    Dev->>Cursor: Request code generation
    Cursor->>Project: Read .cursorrules configuration
    Cursor->>Cursor: Apply language-specific rules
    Cursor->>Dev: Generate compliant code
```

Sources: [README.md:234-249](), [README.md:250-265]()

## Combining with Other Rule Types

Language-specific rules can be combined with framework-specific or workflow-specific rules to create a comprehensive set of guidelines for Cursor AI. However, when combining rule types, consider:

1. **Rule Precedence**: More specific rules generally take precedence over more general ones
2. **Potential Conflicts**: Ensure there are no contradictory guidelines between different rule sets
3. **Scope Limitations**: Define clear boundaries between language-specific and framework-specific rules

Sources: [README.md:33-49]()

## Benefits of Language-Specific Rules

### Diagram: Value of Language-Specific Rules

```mermaid
graph TD
    A["Language-Specific Rules"] --> B["Code Quality"]
    A --> C["Developer Experience"]
    A --> D["Team Consistency"]
    A --> E["Onboarding"]
    A --> F["Maintenance"]
    
    B --> B1["Reduced Bugs"]
    B --> B2["Best Practice<br>Adherence"]
    
    C --> C1["Reduced Decision<br>Fatigue"]
    C --> C2["Consistent AI<br>Assistance"]
    
    D --> D1["Standardized<br>Code Style"]
    D --> D2["Shared Code<br>Vocabulary"]
    
    E --> E1["Faster Ramp-up"]
    E --> E2["Clear Standards<br>Documentation"]
    
    F --> F1["Predictable<br>Code Structure"]
    F --> F2["Easier<br>Code Reviews"]
```

Sources: [README.md:15-29]()

## Common Language-Specific Rule Patterns

Here's a comparison of common patterns across different language-specific rules:

| Language | Class/Type Naming | Variable Naming | File Structure | Error Handling |
|----------|------------------|----------------|----------------|----------------|
| C++ | PascalCase | camelCase | Separated header/implementation | Exceptions for unexpected errors |
| Python | PascalCase | snake_case | Module-based organization | Mix of exceptions and return types |
| TypeScript | PascalCase | camelCase | Module-based organization | Mix of exceptions and return types |
| JavaScript | PascalCase | camelCase | Module-based organization | Promise rejection and try/catch |
| Solidity | PascalCase | camelCase | Contract-based organization | Require statements and reverts |

Sources: [rules/cpp-programming-guidelines-cursorrules-prompt-file/.cursorrules:18-33](), [rules/python-llm-ml-workflow-cursorrules-prompt-file/.cursorrules:33-83]()

## Conclusion

Language-specific rules provide a foundation for high-quality, consistent code generation with Cursor AI. By following established idioms and patterns for a particular language, these rules help maintain code quality and developer productivity across projects.

To explore specific language rules in more detail, see the child pages:
- [C++ Guidelines](#7.1)
- [TypeScript](#7.2)
- [Python](#7.3)

---

