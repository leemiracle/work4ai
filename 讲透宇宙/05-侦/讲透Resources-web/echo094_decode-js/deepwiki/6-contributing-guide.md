<!-- source: DeepWiki mcp.deepwiki.com · repo echo094/decode-js · page 6 Contributing Guide · fetched 2026-11-16 -->

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [package.json](package.json)

</details>



This guide provides comprehensive instructions for contributing to the decode-js project, a JavaScript deobfuscation framework based on Babel AST. It covers the development environment setup, coding standards, testing procedures, and the pull request process. For information about using the deobfuscation tool, see [Overview](#1) and [Installation and Setup](#2).

## Development Environment Setup

### Prerequisites

- Node.js 18.x or higher
- Git
- Knowledge of JavaScript/ECMAScript
- Familiarity with AST (Abstract Syntax Tree) concepts
- Basic understanding of code obfuscation techniques

### Installation for Development

1. Fork the repository to your GitHub account
2. Clone your fork to your local machine
   ```bash
   git clone https://github.com/YOUR-USERNAME/decode-js.git
   cd decode-js
   ```
3. Install dependencies
   ```bash
   npm install
   ```

Note: The project depends on [isolated-vm](https://github.com/laverdet/isolated-vm), which has specific platform requirements. If you encounter issues during installation, refer to isolated-vm's documentation.

Sources: [package.json:1-27](), [README.md:19-31]()

## Project Structure

The following diagram illustrates the primary components of the decode-js codebase:

```mermaid
flowchart TD
    subgraph "decode-js Repository"
        direction TB
        src["src/"]
        tests["test/"]
        main["src/main.js"]
        plugin["src/plugin/"]
        visitor["src/visitor/"]
        util["src/util/"]

        src --> main
        src --> plugin
        src --> visitor
        src --> util
        
        subgraph "Plugins"
            direction LR
            obfuscator["obfuscator.js"]
            sojson["sojson.js"]
            sojsonv7["sojsonv7.js"]
            common["common.js"]
            jjencode["jjencode.js"]
            awsc["awsc.js"]
        end
        
        subgraph "Visitors"
            direction LR
            astVisitors["AST transformation visitors"]
        end
        
        plugin --> Plugins
        visitor --> Visitors
    end
```

When contributing, focus on the appropriate area of the codebase based on the type of contribution:

- **Plugin development**: Add or modify files in the `src/plugin/` directory
- **AST visitor enhancements**: Work in the `src/visitor/` directory
- **Core functionality**: Modify `src/main.js` or utilities in `src/util/`
- **Testing**: Add test cases to the `test/` directory

Sources: [package.json:1-27](), [README.md:1-17]()

## Coding Standards

The project follows strict coding standards enforced by ESLint and Prettier. These tools ensure consistent code style across the codebase.

### Style Guidelines

- Use ES modules for imports/exports
- Follow the existing coding style of the project
- Write clear, descriptive function and variable names
- Add comments for complex logic
- Keep functions small and focused on a single responsibility

### Linting

Before submitting a pull request, ensure your code passes the linting check:

```bash
npm run lint
```

This will run ESLint with the Prettier plugin to check and automatically fix many style issues.

Sources: [package.json:10](), [package.json:17-21]()

## Testing Framework

The decode-js project uses Vitest for testing. The testing framework is designed to validate the functionality of deobfuscation plugins and AST visitors.

```mermaid
flowchart LR
    ContributorCode["New code contribution"] --> WriteTests["Write tests for new functionality"]
    WriteTests --> RunTests["Run test suite: npm test"]
    RunTests --> |Pass| ReadyForPR["Ready for pull request"]
    RunTests --> |Fail| FixIssues["Fix issues"]
    FixIssues --> RunTests
```

### Writing Tests

When adding new functionality:

1. Create test files in the `test/` directory following the existing pattern
2. Write tests for both positive and negative cases
3. Include tests for edge cases and error handling

### Running Tests

Run the test suite with:

```bash
npm test
```

For testing specific components, you can use Vitest's filtering capabilities.

Sources: [package.json:9](), [package.json:23-26]()

## Pull Request Process

The following diagram illustrates the pull request workflow for contributing to decode-js:

```mermaid
sequenceDiagram
    participant Contributor
    participant Repository
    participant Maintainer
    
    Contributor->>Repository: Fork repository
    Contributor->>Contributor: Create feature branch
    Contributor->>Contributor: Make changes
    Contributor->>Contributor: Run tests (npm test)
    Contributor->>Contributor: Run lint (npm run lint)
    Contributor->>Repository: Submit pull request
    Repository->>Maintainer: Notify of PR
    Maintainer->>Repository: Review code
    alt PR approved
        Maintainer->>Repository: Merge changes
        Repository->>Contributor: Notify merge success
    else PR needs changes
        Maintainer->>Contributor: Request changes
        Contributor->>Repository: Update PR
    end
```

### Steps for Pull Requests

1. **Fork and Clone**: Fork the repository and clone it locally
2. **Create Branch**: Create a branch for your feature or fix
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Develop**: Make your changes, following the coding standards
4. **Test**: Add tests and run the test suite
   ```bash
   npm test
   ```
5. **Lint**: Ensure code passes linting
   ```bash
   npm run lint
   ```
6. **Commit**: Commit your changes with a descriptive message
7. **Push**: Push your branch to your fork
   ```bash
   git push origin feature/your-feature-name
   ```
8. **Pull Request**: Open a pull request against the main repository
9. **Review**: Address any feedback from maintainers

Sources: [package.json:9-10]()

## Plugin Development Guide

Plugins are the core components that handle specific types of obfuscated code. When developing a new plugin, follow these guidelines:

```mermaid
flowchart TD
    start["New Plugin Development"] --> identify["Identify Obfuscation Technique"]
    identify --> analyze["Analyze Patterns in Obfuscated Code"]
    analyze --> design["Design Deobfuscation Strategy"]
    design --> implement["Implement Plugin Function"]
    implement --> test["Test with Sample Obfuscated Code"]
    test --> |Success| doc["Document Plugin Usage"]
    test --> |Issues| refine["Refine Implementation"]
    refine --> test
    doc --> pr["Submit Pull Request"]
```

### Plugin Structure

A typical deobfuscation plugin has the following components:

1. **Entry Function**: The main function that processes the input code
2. **AST Transformations**: Sequence of AST visitor applications
3. **Evaluation Logic**: Safe execution of code parts using isolated-vm
4. **Output Generation**: Final code generation

When developing a new plugin:

1. Study existing plugins (obfuscator.js, sojson.js) to understand the structure
2. Create a new file in the `src/plugin/` directory
3. Implement the plugin logic following the established patterns
4. Add the plugin to the plugin selection logic in main.js
5. Write tests in the test directory

Sources: [README.md:37-61]()

## AST Visitor Development

AST visitors are the transformation components that modify the code's Abstract Syntax Tree. The project includes various visitors for different transformation purposes.

```mermaid
classDiagram
    class BabelVisitor {
        <<interface>>
        +visit(path)
    }
    
    class NewVisitor {
        +TargetNodeType(path)
        +process()
    }
    
    BabelVisitor <|-- NewVisitor
    
    note for NewVisitor "When implementing a new visitor:\n1. Identify the AST node types to target\n2. Define transformation logic\n3. Ensure tree integrity"
```

### Creating a New Visitor

When developing a new AST visitor:

1. **Identify Purpose**: Determine what specific transformation your visitor will perform
2. **Target Nodes**: Identify which AST node types your visitor needs to process
3. **Implementation**: Create a new file in `src/visitor/` following the existing pattern
4. **Testing**: Write tests that verify your visitor's behavior

### Visitor Categories

Consider which category your visitor falls into:

- **Code Cleanup**: Removing unused variables, dead code, etc.
- **Constant Calculation**: Evaluating expressions at compile time
- **Structure Transformation**: Modifying control flow, splitting sequences, etc.
- **AST Node Cleaning**: Simplifying complex AST structures

Each category has established patterns that your implementation should follow.

Sources: [README.md:3-17]()

## Documentation Guidelines

Clear documentation is essential for maintaining and expanding the project. When contributing, follow these guidelines for documentation:

1. **Code Comments**: Add inline comments for complex logic
2. **JSDoc**: Use JSDoc for documenting functions, parameters, and return values
3. **README Updates**: Update the README.md if your contribution adds or changes functionality
4. **Example Code**: Include examples for new features when appropriate

Document both the "what" and the "why" of your code to help others understand it.

## Release Process

The project follows semantic versioning. The release process is managed by the project maintainers, but contributors should be aware of the versioning system:

- **Patch (0.0.x)**: Bug fixes and minor improvements
- **Minor (0.x.0)**: New features, backward compatible
- **Major (x.0.0)**: Breaking changes

## Additional Resources

- [Overview](#1) - General overview of decode-js
- [AST Visitors](#4) - Detailed documentation on AST visitors
- [Testing Framework](#5) - Information on the testing system

## Community Guidelines

- Be respectful and professional in all interactions
- Provide constructive feedback on pull requests
- Help new contributors get started
- Report issues with clear, reproducible steps

By contributing to decode-js, you agree to abide by the terms of the MIT License.

Sources: [LICENSE:1-22]()