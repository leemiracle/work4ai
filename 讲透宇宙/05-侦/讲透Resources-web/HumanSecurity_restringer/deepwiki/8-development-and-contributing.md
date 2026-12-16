<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSecurity/restringer · page 8 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/node.js.yml](.github/workflows/node.js.yml)
- [eslint.config.js](eslint.config.js)
- [src/modules/safe/unwrapFunctionShells.js](src/modules/safe/unwrapFunctionShells.js)
- [src/modules/utils/getObjType.js](src/modules/utils/getObjType.js)
- [tests/deobfuscation.test.js](tests/deobfuscation.test.js)
- [tests/modules.safe.test.js](tests/modules.safe.test.js)

</details>



This page provides comprehensive guidance for developers who want to contribute to REstringer. It covers development environment setup, testing frameworks, CI/CD pipeline configuration, and the contribution workflow. For information about the overall architecture and module system, see [Core Architecture](#3). For details about specific testing examples and sample deobfuscation cases, see [Testing and Examples](#7).

## Development Environment Setup

REstringer requires Node.js and uses npm for dependency management. The project supports multiple Node.js versions as defined in the CI pipeline.

### Supported Node.js Versions

The project officially supports and tests against the following Node.js versions:

| Version | Status |
|---------|--------|
| 18.x | Supported |
| 20.x | Supported |
| 22.x | Supported |

### Installation and Setup

```bash
# Clone the repository
git clone https://github.com/HumanSecurity/restringer.git
cd restringer

# Install dependencies
npm install

# Run tests to verify setup
npm run test
```

**Sources:** [.github/workflows/node.js.yml:19-20](), [.github/workflows/node.js.yml:29-30]()

## Development Workflow

```mermaid
flowchart TD
    DEV["Developer Environment"] --> LINT["ESLint Validation"]
    DEV --> TEST["Test Execution"]
    
    LINT --> CONFIG["eslint.config.js"]
    TEST --> SAFE_TESTS["tests/modules.safe.test.js"]
    TEST --> DEOB_TESTS["tests/deobfuscation.test.js"]
    
    CONFIG --> RULES["Code Quality Rules"]
    SAFE_TESTS --> MODULE_TESTS["Individual Module Tests"]
    DEOB_TESTS --> E2E_TESTS["End-to-End Tests"]
    
    RULES --> PUSH["Git Push/PR"]
    MODULE_TESTS --> PUSH
    E2E_TESTS --> PUSH
    
    PUSH --> CI["GitHub Actions CI"]
    
    subgraph CI_MATRIX ["CI Test Matrix"]
        NODE18["Node.js 18.x"]
        NODE20["Node.js 20.x"] 
        NODE22["Node.js 22.x"]
    end
    
    CI --> CI_MATRIX
    CI_MATRIX --> DEPLOY["Deployment/Merge"]
```

The development workflow follows a standard Git-based approach with automated testing and code quality checks. All code changes must pass ESLint validation and the complete test suite before being merged.

**Sources:** [.github/workflows/node.js.yml:6-10](), [eslint.config.js:16-52](), [tests/modules.safe.test.js:1-26]()

## CI/CD Pipeline

REstringer uses GitHub Actions for continuous integration, configured to run on every push to the `main` branch and on all pull requests.

### Pipeline Configuration

```mermaid
flowchart LR
    TRIGGER["Push/PR to main"] --> CHECKOUT["actions/checkout@v3"]
    CHECKOUT --> SETUP["actions/setup-node@v3"]
    
    subgraph NODE_MATRIX ["Node.js Version Matrix"]
        V18["18.x"]
        V20["20.x"]
        V22["22.x"]
    end
    
    SETUP --> NODE_MATRIX
    NODE_MATRIX --> CACHE["npm cache"]
    CACHE --> INSTALL["npm install"]
    INSTALL --> TEST_RUN["npm run test"]
    
    TEST_RUN --> SUCCESS["Build Success"]
    TEST_RUN --> FAILURE["Build Failure"]
```

The pipeline performs the following steps:
1. Checks out the code using `actions/checkout@v3`
2. Sets up Node.js environment with caching enabled
3. Installs dependencies via `npm install`
4. Executes the test suite via `npm run test`

**Sources:** [.github/workflows/node.js.yml:1-31]()

### Build Matrix Strategy

The CI system uses a matrix strategy to test against multiple Node.js versions simultaneously:

```yaml
strategy:
  matrix:
    node-version: [18.x, 20.x, 22.x]
```

This ensures compatibility across all supported Node.js versions and catches version-specific issues early in the development process.

**Sources:** [.github/workflows/node.js.yml:17-20]()

## Testing Framework

REstringer employs a comprehensive testing strategy that covers both individual module functionality and end-to-end deobfuscation scenarios.

### Testing Architecture

```mermaid
graph TB
    subgraph TEST_STRUCTURE ["Test Structure"]
        SAFE_TESTS["tests/modules.safe.test.js"]
        DEOB_TESTS["tests/deobfuscation.test.js"]
        UTILS["Test Utilities"]
    end
    
    subgraph TEST_TYPES ["Test Categories"]
        MODULE_TESTS["Module Tests"]
        E2E_TESTS["End-to-End Tests"]
        INTEGRATION["Integration Tests"]
    end
    
    subgraph TESTED_MODULES ["Safe Modules Tested"]
        UNWRAP["unwrapFunctionShells"]
        PROXY["resolveProxyCalls"]
        IIFE["unwrapIIFEs"]
        SEQUENCES["rearrangeSequences"]
        DEAD_NODES["removeDeadNodes"]
    end
    
    SAFE_TESTS --> MODULE_TESTS
    DEOB_TESTS --> E2E_TESTS
    DEOB_TESTS --> INTEGRATION
    
    MODULE_TESTS --> TESTED_MODULES
    
    UTILS --> APPLY_MODULE["applyModuleToCode()"]
    UTILS --> RESTRINGER["REstringer class"]
    
    APPLY_MODULE --> MODULE_TESTS
    RESTRINGER --> E2E_TESTS
```

### Module Testing Pattern

The testing framework uses a standardized pattern for testing individual modules:

```javascript
function applyModuleToCode(code, func, looped = false) {
    // Apply module transformation to code snippet
    // Returns transformed code for assertion
}
```

Each module test follows this structure:
- **TP-N (True Positive)**: Tests that verify expected transformations
- **TN-N (True Negative)**: Tests that verify no transformation occurs when inappropriate

**Sources:** [tests/modules.safe.test.js:8-25](), [tests/modules.safe.test.js:27-53]()

### End-to-End Testing

The `REstringer` class is tested through complete deobfuscation scenarios that verify the integration of multiple modules:

```javascript
function getDeobfuscatedCode(code) {
    const restringer = new REstringer(code);
    restringer.logger.setLogLevelNone();
    restringer.deobfuscate();
    return restringer.script;
}
```

Test cases cover real-world obfuscation patterns including:
- Augmented array replacements
- Function shell unwrapping
- Proxy call resolution
- Binary expression computation
- Template literal parsing

**Sources:** [tests/deobfuscation.test.js:5-10](), [tests/deobfuscation.test.js:12-42]()

## Code Quality and Linting

REstringer uses ESLint with a custom configuration to maintain code quality and consistency across the codebase.

### ESLint Configuration

The project uses a flat configuration format with the following key settings:

| Rule Category | Configuration |
|---------------|---------------|
| Indentation | Tab-based with switch case indentation |
| Line endings | Unix style (LF) |
| Quotes | Single quotes with template literal support |
| Semicolons | Required |
| Parser | Babel ESLint parser |

### Ignored Patterns

The following directories and files are excluded from linting:

- `tests/resources/` - Test resource files
- `**/jquery*.js` - jQuery libraries

- `**/*tmp*.*` and `**/*tmp*/` - Temporary files
- `node_modules/` - Dependencies

**Sources:** [eslint.config.js:16-52](), [eslint.config.js:18-25]()

## Contributing Guidelines

### Code Style Requirements

All contributions must adhere to the established ESLint configuration. The linting rules enforce:

1. **Indentation**: Use tabs with proper switch case indentation
2. **Quotes**: Single quotes for strings, template literals allowed
3. **Semicolons**: Required at statement endings
4. **Line endings**: Unix-style line endings

### Module Development Pattern

When creating new deobfuscation modules, follow the established pattern:

```javascript
/**
 * Module description and purpose
 * @param {Arborist} arb - The AST manipulation object
 * @param {Function} candidateFilter - Optional filter function
 * @return {Arborist} - Modified arborist object
 */
function moduleFunction(arb, candidateFilter = () => true) {
    // Module implementation
    return arb;
}

export default moduleFunction;
```

**Sources:** [src/modules/safe/unwrapFunctionShells.js:1-36]()

### Testing Requirements

Every new module must include:

1. **Unit tests** in `tests/modules.safe.test.js` or appropriate test file
2. **True positive tests** (TP-N) demonstrating expected functionality
3. **True negative tests** (TN-N) showing when transformation should not occur
4. **Integration testing** through end-to-end deobfuscation scenarios

### Pull Request Process

1. Fork the repository and create a feature branch
2. Implement changes following the established patterns
3. Add comprehensive tests for new functionality
4. Ensure all ESLint rules pass
5. Verify all existing tests continue to pass
6. Submit pull request with clear description of changes

The CI pipeline will automatically validate:
- Code quality via ESLint
- Test coverage via the complete test suite
- Compatibility across all supported Node.js versions

**Sources:** [.github/workflows/node.js.yml:6-10](), [tests/modules.safe.test.js:27-53](), [tests/deobfuscation.test.js:1-11]()

---

