<!-- source: DeepWiki mcp.deepwiki.com · repo NaturalNode/natural · page 14 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/node.js.yml](.github/workflows/node.js.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [lib/natural/analyzers/SenType.ts](lib/natural/analyzers/SenType.ts)
- [lib/natural/util/storage/docker-compose.yml](lib/natural/util/storage/docker-compose.yml)

</details>



This document provides comprehensive guidance for developers who want to contribute to the natural.js library. It covers the development environment setup, coding standards, testing requirements, and the pull request process. For information about using the library in your own projects, see [Installation and Usage](#1.1).

## Development Environment Setup

Setting up your development environment for natural.js involves a few straightforward steps:

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/YOUR-USERNAME/natural.git
   cd natural
   ```

2. **Install dependencies**
   ```bash
   npm ci
   ```

3. **Build the project**
   ```bash
   npm run build
   ```

4. **Run tests to verify your setup**
   ```bash
   npm test
   ```

The repository uses TypeScript, with source files in the `lib` directory and compiled output going to the `dist` directory.

### Prerequisites

- Node.js (supported versions: 16.x, 18.x, 20.x)
- Git
- Docker and Docker Compose (optional, for running storage backends)

### Docker Services for Testing

The project uses Docker Compose for providing test services. You can start these services with:

```bash
docker-compose -f lib/natural/util/storage/docker-compose.yml up -d
```

This will start the following services:
- PostgreSQL (port 5432)
- MongoDB (port 27017)
- Redis (port 6379)
- Memcached (port 11211)

Sources: [lib/natural/util/storage/docker-compose.yml:1-29](), [.github/workflows/node.js.yml:20-44]()

## Contribution Workflow

### Contribution Process Diagram

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Push to Fork"]
    F --> G["Create Pull Request"]
    G --> H["CI Pipeline Runs"]
    H -- "Tests Pass" --> I["Code Review"]
    I -- "Approved" --> J["Merged to Master"]
    H -- "Tests Fail" --> D
    I -- "Changes Requested" --> D
```

Sources: [.github/workflows/node.js.yml:9-13]()

### Pull Request Guidelines

1. **Branch naming**: Use descriptive names that reflect the purpose of your changes (e.g., `fix-stemmer-bug`, `add-italian-support`)
2. **Commits**: Write clear, concise commit messages
3. **Testing**: Ensure all tests pass, and add new tests for new functionality
4. **Documentation**: Update relevant documentation for your changes
5. **Code style**: Follow the existing code style of the project

## Project Structure

Understanding the project structure is essential for making contributions in the right places.

### Codebase Organization

```mermaid
flowchart TD
    subgraph "Source Code"
        lib["lib/natural/"]
        tokenizers["tokenizers/"]
        stemmers["stemmers/"]
        classifiers["classifiers/"]
        distance["distance/"]
        tfidf["tfidf/"]
        ngrams["ngrams/"]
        pos["pos/"]
        phonetics["phonetics/"]
        inflectors["inflectors/"]
        sentiment["sentiment/"]
        util["util/"]
        analyzers["analyzers/"]
    end

    subgraph "Tests"
        spec["spec/"]
        unit["unit tests"]
        integration["integration tests"]
    end
    
    subgraph "Build Output"
        dist["dist/"]
    end
    
    subgraph "Documentation"
        docs["docs/"]
    end
    
    lib --> tokenizers & stemmers & classifiers & distance & tfidf & ngrams & pos & phonetics & inflectors & sentiment & util & analyzers
    
    spec --> unit
    spec --> integration
```

Sources: [.gitignore:15-16](), [.npmignore:1-5]()

### Adding New Features

When adding new features or algorithms:

1. Create new files in the appropriate subdirectory of `lib/natural/`
2. Follow the existing patterns for exporting functionality
3. Add comprehensive tests in the `spec/` directory
4. Update the main index file to expose your new functionality
5. Add documentation for your feature

## Testing

Testing is a critical part of the contribution process. All new code should have associated tests.

### Running Tests

```bash
# Run all tests
npm test

# Generate test coverage report
npm run coverage
```

### Test Structure

Tests are organized in the `spec/` directory, mirroring the structure of the `lib/` directory.

### CI/CD Pipeline

```mermaid
flowchart TD
    A["Pull Request Created"] --> B["GitHub Actions CI Triggered"]
    B --> C["Run on Multiple Node Versions"]
    C --> D["Install Dependencies"]
    D --> E["Build Project"]
    E --> F["Run Tests"]
    F --> G["Generate Coverage Report"]
    G --> H["Submit to Coveralls"]
    
    subgraph "Node Versions"
        N16["Node 16.x"]
        N18["Node 18.x"]
        N20["Node 20.x"]
    end
    
    C --> N16 & N18 & N20
```

Sources: [.github/workflows/node.js.yml:45-73]()

## Code Style and Guidelines

### TypeScript Guidelines

The project is written in TypeScript and follows these conventions:

1. Use explicit typing where possible
2. Prefer interfaces over type aliases for object types
3. Use enums for defining related constants
4. Add proper JSDoc comments for public APIs

Example of proper TypeScript usage:

```typescript
// Example from SenType.ts
export const enum SenType {
  Unknown = 'UNKNOWN',
  Command = 'COMMAND',
  Interrogative = 'INTERROGATIVE',
  Exclamatory = 'EXCLAMATORY',
  Declarative = 'DECLARATIVE'
}
```

Sources: [lib/natural/analyzers/SenType.ts:24-30]()

### License Headers

All new files should include the MIT license header as shown in the existing files:

```typescript
/*
Copyright (c) YEAR,
YOUR NAME <YOUR GITHUB URL>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
*/
```

Sources: [lib/natural/analyzers/SenType.ts:1-22]()

## Build and Release Process

The project uses GitHub Actions for building, testing, and releasing to NPM.

### Build Process

```mermaid
flowchart LR
    A["Source Code"] --> B["TypeScript Compiler"]
    B --> C["Output to dist/"]
    C --> D["Package for NPM"]
```

### Release Process

When a new release is created on GitHub, the npm-publish workflow automatically:

1. Builds the project
2. Runs tests to ensure everything works
3. Publishes the package to NPM

```mermaid
flowchart TD
    A["Create GitHub Release"] --> B["Trigger npm-publish Workflow"]
    B --> C["Build Project"]
    C --> D["Run Tests"]
    D --> E["Publish to NPM"]
```

Sources: [.github/workflows/npm-publish.yml:1-37]()

## Common Development Tasks

This table summarizes common development tasks and their associated commands:

| Task | Command | Description |
|------|---------|-------------|
| Install dependencies | `npm ci` | Clean install of dependencies |
| Build | `npm run build` | Compile TypeScript to JavaScript |
| Test | `npm test` | Run all tests |
| Coverage | `npm run coverage` | Generate test coverage report |
| Start test services | `docker-compose -f lib/natural/util/storage/docker-compose.yml up -d` | Start storage services for testing |

## Debugging Tips

When working on natural.js, these debugging techniques may be helpful:

1. Use console.log for basic debugging (but remove before committing)
2. Leverage TypeScript's type checking to catch errors early
3. Use the Node.js debugger or VS Code's debugger for stepping through code
4. Add comprehensive unit tests to isolate issues

## Conclusion

Contributing to natural.js is a rewarding way to improve an important NLP toolkit for the JavaScript ecosystem. By following these guidelines, you'll help maintain the high quality of the codebase and ensure that your contributions are accepted smoothly.

If you have any questions about contributing that aren't covered in this guide, please open an issue on the GitHub repository for clarification.