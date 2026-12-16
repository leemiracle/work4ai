<!-- source: DeepWiki mcp.deepwiki.com · repo alangpierce/sucrase · page 5 Development · fetched 2026-11-17 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [.eslintrc.js](.eslintrc.js)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [package.json](package.json)
- [script/build.ts](script/build.ts)
- [script/lint.ts](script/lint.ts)
- [tsconfig.json](tsconfig.json)
- [website/package.json](website/package.json)
- [website/yarn.lock](website/yarn.lock)
- [yarn.lock](yarn.lock)

</details>



This guide provides comprehensive instructions for developers who want to contribute to or modify Sucrase. It covers the development environment setup, build process, testing, and benchmarking procedures specific to the Sucrase codebase. For information about using Sucrase in your own projects, see [Installation & Usage](#1.1).

## Setting Up the Development Environment

To begin developing Sucrase, you'll need to set up your environment with the following prerequisites:

1. **Node.js**: Version 16+ recommended (minimum supported version is 14.17+)
2. **Yarn**: Used for dependency management

Start by cloning the repository and installing dependencies:

```bash
git clone https://github.com/alangpierce/sucrase.git
cd sucrase
yarn
```

Sources: [package.json:82-84]()

## Build System

Sucrase uses a self-bootstrapping build system where it compiles itself.

### Building Sucrase

There are two main build modes:

1. **Fast build** (for development): Builds components in parallel and skips type generation
2. **Full build** (for releases): Builds everything sequentially with type generation

```bash
# Fast build for development
yarn fast-build

# Full build for release
yarn build
```

### Build Process Visualization

```mermaid
flowchart TD
    subgraph "Build Process"
        build["yarn build"]
        fastBuild["yarn fast-build"]
        
        build --> removeDist["Remove ./dist"]
        fastBuild --> removeDist
        
        removeDist --> initialBuild["Build with installed Sucrase version"]
        initialBuild --> selfBuild1["First self-build"]
        selfBuild1 --> selfBuild2["Second self-build"]
        selfBuild2 --> validateBuild["Validate builds match"]
        validateBuild --> typeGen["Generate .d.ts files"]
        
        fastBuild -..-> |"Skips"| selfBuild1
        fastBuild -..-> |"Skips"| typeGen
    end
    
    subgraph "Components Built"
        buildSucrase["Build Sucrase Core"]
        buildIntegrations["Build Integrations"]
        buildBenchmark["Build Benchmark"]
        buildWebsite["Build Website"]
    end
    
    build --> buildSucrase
    build --> buildIntegrations
    build --> buildBenchmark
    build --> buildWebsite
    
    fastBuild --> |"Parallel"| buildSucrase
    fastBuild --> |"Parallel"| buildIntegrations
    fastBuild --> |"Parallel"| buildBenchmark
    fastBuild --> |"Parallel"| buildWebsite
```

The full build process performs a multi-stage self-compilation to ensure consistency:

1. First builds Sucrase with the installed version (previous release)
2. Then builds itself with the newly compiled version
3. Builds itself again and compares outputs to ensure they match
4. Generates TypeScript declaration files

Sources: [script/build.ts:14-31](), [script/build.ts:43-68]()

## Project Structure

```mermaid
flowchart TD
    root["Sucrase Repository"] --> src["src/ - Core source code"]
    root --> test["test/ - Unit tests"]
    root --> integrations["integrations/ - Build tool plugins"]
    root --> benchmark["benchmark/ - Performance tests"]
    root --> example-runner["example-runner/ - Tests against real projects"]
    root --> spec-compliance-tests["spec-compliance-tests/ - Compatibility tests"]
    root --> website["website/ - Project website and demo"]
    root --> script["script/ - Build and dev scripts"]
    
    src --> parser["Parser system"]
    src --> transformers["Transformers"]
    src --> tokenProcessor["Token processing"]
    src --> utils["Utility functions"]
    
    integrations --> gulp["gulp-plugin"]
    integrations --> jest["jest-plugin"]
    integrations --> webpack["webpack-loader"]
    integrations --> webpack-plugin["webpack-object-rest-spread-plugin"]
```

The project uses TypeScript throughout, with strict type checking enabled.

Sources: [tsconfig.json:3-13](), [tsconfig.json:15-24]()

## Testing

Sucrase has several types of tests to ensure code quality and compatibility.

### Running Tests

```bash
# Run all tests and linting
yarn test

# Run only the unit tests
yarn test-only

# Run tests with coverage
yarn test-with-coverage
```

### Test Types

| Test Type | Command | Purpose |
|-----------|---------|---------|
| Unit Tests | `yarn test-only` | Test individual components with Mocha |
| Integration Tests | `yarn integration-test` | Test integration with build systems |
| Spec Compliance | `yarn test262` | Test compatibility with ECMAScript spec |
| Babel Tests | `yarn check-babel-tests` | Verify compatibility with Babel |
| Example Projects | `yarn run-examples <project>` | Test against real-world codebases |

The test suite is run automatically on GitHub Actions for all pull requests.

Sources: [package.json:29-35](), [.github/workflows/build.yml:10-62]()

## Linting and Code Style

Sucrase uses ESLint with TypeScript support for code quality and formatting.

```bash
# Run linting
yarn lint

# Fix automatic lint issues
yarn lint-fix
```

The linting configuration enforces consistent code style across the codebase, with special handling for TypeScript-specific rules.

Sources: [script/lint.ts:10-62](), [.eslintrc.js:1-115]()

## Benchmarking

Performance is critical for Sucrase, so there's a comprehensive benchmarking system.

```mermaid
flowchart TD
    subgraph "Benchmarking System"
        benchmark["yarn benchmark"] --> benchmarkProject["Run benchmark on a project"]
        benchmarkCompare["yarn benchmark-compare"] --> compareVersions["Compare with previous version"]
        microBenchmark["yarn microbenchmark"] --> specificFeatures["Test specific features"]
    end
    
    subgraph "CI Integration"
        pr["Pull Request"] --> runBenchmark["Run benchmark"]
        runBenchmark --> comparePerfArtifact["Generate performance comparison"]
        comparePerfArtifact --> reportInPR["Report in PR comment"]
    end
```

### Running Benchmarks

```bash
# Run basic benchmark
yarn benchmark

# Compare with previous version
yarn benchmark-compare

# Run micro-benchmarks for specific features
yarn microbenchmark

# Profile using Node.js inspector
yarn profile
```

The CI pipeline automatically compares performance with the main branch for each pull request.

Sources: [package.json:19-21](), [.github/workflows/build.yml:63-88]()

## Example Runner

Sucrase includes an example runner system to test against real-world projects like React, Babel, and others. This helps ensure compatibility with complex codebases.

```bash
# Run examples for specific projects
yarn run-examples babel react
```

This feature is particularly useful for testing changes that might affect real-world code patterns.

Sources: [package.json:28](), [.github/workflows/build.yml:45-62]()

## Debugging and Profiling

For performance investigation, Sucrase provides profiling tools:

```bash
# Profile Sucrase execution
yarn profile

# Profile on a specific project
yarn profile-project
```

Sources: [package.json:24-25]()

## Release Process

When preparing a release:

1. Make sure all tests pass: `yarn test`
2. Run the full build: `yarn build`
3. Use the release script: `yarn release`

The release script handles version bumping, tagging, and publishing to npm.

Sources: [package.json:27]()

## Continuous Integration

Sucrase uses GitHub Actions for continuous integration, running:

1. Linting and unit tests
2. Integration tests
3. Spec compliance tests
4. Tests on different Node.js versions
5. Example project tests
6. Performance benchmarking

Pull requests are checked against all these tests before merging.

```mermaid
flowchart TD
    pr["Pull Request"] --> mainTests["Lint and Core Tests"]
    pr --> nodeVersions["Test on Different Node.js Versions"]
    pr --> exampleTests["Test Example Projects"]
    pr --> perfBenchmark["Performance Benchmark"]
    
    mainTests --> lint["Linting"]
    mainTests --> unitTests["Unit Tests"]
    mainTests --> integrationTests["Integration Tests"]
    mainTests --> specTests["Spec Compliance Tests"]
    
    perfBenchmark --> comparePerf["Compare Performance"]
    comparePerf --> reportPerf["Report Results"]
```

Sources: [.github/workflows/build.yml:1-89]()

---

