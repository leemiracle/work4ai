<!-- source: DeepWiki mcp.deepwiki.com · repo wuchangming/spy-debugger · page 8 Development & Contributing · fetched 2026-11-16 -->

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [LICENSE](LICENSE)
- [package.json](package.json)
- [test/index.js](test/index.js)
- [yarn.lock](yarn.lock)

</details>



This page provides comprehensive information for developers who want to contribute to or extend the spy-debugger project. It covers the development environment setup, build process, testing approach, and contribution guidelines to help you get started as a contributor.

For information about using spy-debugger in your own projects, see [Installation & Setup](#2) and [Command Line Interface](#4).

## Prerequisites

Before you begin contributing to spy-debugger, ensure you have the following installed:

- Node.js (version 6 or higher)
- npm or yarn
- Git

Sources: [package.json:59-61](), [.travis.yml:4-7]()

## Project Structure

The spy-debugger repository is organized with the following structure:

```mermaid
graph TD
    subgraph "Main Directories"
        src["src/"]
        lib["lib/"]
        template["template/"]
        test["test/"]
        buildin_modules["buildin_modules/"]
    end
    
    subgraph "Development Files"
        packageJson["package.json"]
        travisYml[".travis.yml"]
        gitignore[".gitignore"]
        license["LICENSE"]
    end
    
    src -- "babel transpilation" --> lib
    lib -- "exports" --> npm["npm package"]
    template -- "included in" --> npm
    buildin_modules -- "included in" --> npm
    
    packageJson -- "defines" --> scripts["Build Scripts"]
    packageJson -- "defines" --> dependencies["Dependencies"]
    travisYml -- "defines" --> ci["CI Configuration"]
```

Key directories:
- `src/`: Source code written in ES6+
- `lib/`: Transpiled JavaScript (generated from src)
- `template/`: HTML templates for injection
- `buildin_modules/`: Built-in modules used by spy-debugger
- `test/`: Test files

Sources: [package.json:54-58](), [.gitignore:1-31]()

## Development Workflow

The following diagram illustrates the typical development workflow when contributing to spy-debugger:

```mermaid
flowchart TD
    subgraph "Local Development"
        fork["Fork Repository"]
        clone["Clone Locally"]
        branch["Create Feature Branch"]
        install["Install Dependencies"]
        develop["Make Changes"]
        build["Build (babel src to lib)"]
        test["Run Tests"]
    end
    
    subgraph "Contribution Process"
        push["Push to Fork"]
        pr["Create Pull Request"]
        review["Code Review"]
        merge["Merge to Main"]
    end
    
    fork --> clone
    clone --> branch
    branch --> install
    install --> develop
    develop --> build
    build --> test
    test -- "Pass" --> push
    test -- "Fail" --> develop
    push --> pr
    pr --> review
    review -- "Approved" --> merge
    review -- "Changes Requested" --> develop
```

Sources: [package.json:6-10](), [.travis.yml:1-8]()

## Setting Up Development Environment

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/your-username/spy-debugger.git
   cd spy-debugger
   ```
3. Install dependencies:
   ```bash
   npm install
   ```
   or with yarn:
   ```bash
   yarn install
   ```

Sources: [package.json:31-47](), [package.json:49-53]()

## Build Process

Spy-debugger uses Babel to transpile ES6+ code from the `src` directory into ES5-compatible code in the `lib` directory. This ensures compatibility with older Node.js versions.

```mermaid
flowchart LR
    subgraph "Build Process"
        src["Source Code (src/)"]
        babel["Babel Transpiler"]
        lib["Compiled Code (lib/)"]
        npm["npm Package"]
    end
    
    src -- "npm run build" --> babel
    babel -- "transforms ES6+ to ES5" --> lib
    lib -- "npm run prepublish" --> npm
    
    subgraph "Babel Configuration"
        preset["babel-preset-es2015"]
        plugin["babel-plugin-transform-async-to-generator"]
    end
    
    preset -- "configures" --> babel
    plugin -- "configures" --> babel
```

### Build Commands

The following build commands are available:

| Command | Description |
|---------|-------------|
| `npm run build` | Transpiles the source code from `src` to `lib` with watch mode enabled |
| `npm run prepublish` | Transpiles the source code without watch mode (used before publishing) |
| `npm run dev` | Runs the development server for testing |

Sources: [package.json:6-10](), [package.json:31-47](), [package.json:49-53]()

### Development Build

To start development with automatic transpilation on file changes:

```bash
npm run build
```

This command watches for changes in the `src` directory and automatically transpiles modified files to the `lib` directory.

Sources: [package.json:8]()

### Production Build

Before publishing a new version, the following command is run automatically:

```bash
npm run prepublish
```

This command transpiles all source files without watch mode.

Sources: [package.json:10]()

## Testing

Spy-debugger uses Mocha for testing. The tests verify that the built library can be executed correctly.

```mermaid
flowchart LR
    subgraph "Testing Process"
        test["Test Files"]
        mocha["Mocha Test Runner"]
        lib["Compiled Library"]
        result["Test Results"]
    end
    
    test -- "npm test" --> mocha
    lib -- "loaded by" --> mocha
    mocha -- "reports" --> result
```

### Running Tests

To run the tests:

```bash
npm test
```

This executes the test suite in the `test` directory using Mocha with the "landing" reporter.

Sources: [package.json:7](), [test/index.js:1-6]()

### Current Test Coverage

The current test suite is minimal, consisting of a basic check that verifies if the compiled library can be executed without errors. There's room for expanding the test suite with more comprehensive unit and integration tests.

Sources: [test/index.js:1-6]()

## Continuous Integration

Spy-debugger uses Travis CI for continuous integration. The CI process runs on Node.js versions 6, 8, and 10 to ensure compatibility.

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        push["Push to GitHub"]
        install["Install Dependencies"]
        build["Build Project"]
        test["Run Tests"]
        result["Build Status"]
    end
    
    push --> install
    install --> build
    build --> test
    test -- "Success" --> result
    test -- "Failure" --> result
    
    subgraph "Node Versions"
        node6["Node.js 6"]
        node8["Node.js 8"]
        node10["Node.js 10"]
    end
    
    node6 -- "runs on" --> test
    node8 -- "runs on" --> test
    node10 -- "runs on" --> test
```

Sources: [.travis.yml:1-8]()

## Code Architecture for Contributors

Understanding the code architecture is essential for contributors. Here's how the key components interact:

```mermaid
graph TD
    subgraph "Core Components"
        cli["Command Line Interface"]
        weinreDelegate["weinreDelegate.js"]
        spyProxy["spyProxy.js"]
    end
    
    subgraph "External Tools"
        weinre["Weinre Server"]
        mitmproxy["node-mitmproxy"]
        anyproxy["AnyProxy"]
    end
    
    subgraph "Utilities"
        htmlUtil["htmlUtil.js"]
        config["config.js"]
    end
    
    cli -- "initializes" --> weinreDelegate
    weinreDelegate -- "starts" --> weinre
    weinreDelegate -- "configures" --> spyProxy
    spyProxy -- "uses" --> mitmproxy
    spyProxy -- "may use" --> anyproxy
    spyProxy -- "uses" --> htmlUtil
    htmlUtil -- "injects scripts" --> webpage["Web Pages"]
    config -- "configures" --> spyProxy
```

When contributing to spy-debugger, focus on the component you want to improve:

1. **CLI enhancements**: Look at the command-line interface code
2. **Proxy improvements**: Examine the spyProxy component
3. **Script injection**: Check the htmlUtil component
4. **Weinre integration**: Explore the weinreDelegate component

Sources: [package.json:12-14](), [package.json:31-47]()

## Contribution Guidelines

### Pull Request Process

1. Fork the repository and create your branch from `master`
2. Install dependencies and make your changes
3. Ensure your code builds and passes tests (`npm test`)
4. Submit a pull request with a clear description of the changes
5. Wait for code review and address any feedback

### Coding Style

Spy-debugger follows JavaScript ES6+ style with Babel transpilation. Keep these guidelines in mind:

- Use ES6 features where appropriate
- Document new functions and components
- Keep code modular and maintainable
- Follow existing patterns in the codebase

### Issue Reporting

When reporting issues, provide:

1. Description of the issue
2. Steps to reproduce
3. Expected behavior
4. Actual behavior
5. Environment details (OS, Node.js version, etc.)

## License

Spy-debugger is licensed under the MIT License, allowing for free use, modification, and distribution. When contributing, you agree to make your contributions available under the same license.

Sources: [LICENSE:1-21]()

## Releasing New Versions

When releasing a new version:

1. Update the version number in `package.json`
2. Run tests to ensure everything works
3. Document changes in the changelog
4. Tag the release in Git
5. Publish to npm using `npm publish`

Sources: [package.json:2-3]()

The `prepublish` script will automatically run before publishing to ensure the library is properly built.

Sources: [package.json:10]()

## Conclusion

Contributing to spy-debugger is a straightforward process. Start by understanding the codebase structure, setting up your development environment, and making changes. Then run tests and submit a pull request for review.

For any questions or support, open an issue on the GitHub repository.

---

