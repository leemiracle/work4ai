<!-- source: DeepWiki mcp.deepwiki.com · repo thephpleague/omnipay · page 5 Development and Testing · fetched 2026-11-17 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [composer.json](composer.json)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/OmnipayTest.php](tests/OmnipayTest.php)

</details>



This page provides comprehensive guidance for developers who want to contribute to or extend the Omnipay payment processing library. If you're looking for information on how to use Omnipay in your projects, see [Getting Started](#2) or [Core Concepts](#3). For specific information about the testing framework, see [Testing Framework](#5.1).

## Development Environment Setup

To set up your development environment for working with Omnipay, you'll need to configure your local environment and install the necessary dependencies.

### Prerequisites

- PHP 7.2 or higher (PHP 8.x recommended)
- Composer 2.x
- Git

### Installation for Development

1. Clone the repository
```bash
git clone https://github.com/thephpleague/omnipay.git
cd omnipay
```

2. Install dependencies
```bash
composer install
```

The development setup will install additional dependencies that are not required for normal usage but are necessary for development and testing.

Sources: [composer.json:23-31]()

## Project Structure

The Omnipay project is organized as a metapackage with several dependencies and a standardized directory structure for testing.

```mermaid
graph TD
    A["omnipay/omnipay<br>(Metapackage)"] --> B["Development Files"]
    A --> C["Dependencies"]
    
    B --> B1[".github/workflows<br>CI Configuration"]
    B --> B2["tests/<br>Test Cases"]
    B --> B3["phpunit.xml.dist<br>Test Configuration"]
    
    C --> C1["omnipay/common<br>Core Library"]
    C --> C2["omnipay/tests<br>Test Utilities"]
    C --> C3["HTTP Client<br>Dependencies"]
    
    C3 --> C31["php-http/discovery"]
    C3 --> C32["php-http/guzzle7-adapter"]
```

Key files and directories:
- `tests/`: Contains PHPUnit test cases
- `.github/workflows/`: Contains CI configuration
- `phpunit.xml.dist`: PHPUnit configuration template
- `composer.json`: Package definition and dependencies

Sources: [composer.json:1-45](), [.github/workflows/run-tests.yml:1-44](), [phpunit.xml.dist:1-24]()

## Testing Infrastructure

Omnipay uses PHPUnit for testing and GitHub Actions for continuous integration. The testing infrastructure is designed to ensure compatibility across multiple PHP versions and dependency configurations.

### PHPUnit Configuration

The PHPUnit configuration is defined in `phpunit.xml.dist` and includes:
- Test suite definition pointing to the `tests/` directory
- Code coverage configuration for the `src/` directory
- Error handling settings

```mermaid
graph LR
    A["phpunit.xml.dist"] --> B["Test Suite Configuration"]
    A --> C["Code Coverage Settings"]
    A --> D["Error Handling Options"]
    
    B --> B1["Test Directory: ./tests/"]
    C --> C1["Coverage Source: ./src/"]
    D --> D1["Convert Errors to Exceptions"]
    D --> D2["Convert Notices to Exceptions"]
    D --> D3["Convert Warnings to Exceptions"]
```

Sources: [phpunit.xml.dist:1-24]()

### Running Tests

You can run the test suite using Composer:

```bash
composer test
```

This command is configured in `composer.json` and executes PHPUnit with the configuration from `phpunit.xml.dist`.

Sources: [composer.json:40-42]()

### Continuous Integration

Omnipay uses GitHub Actions for continuous integration testing. The workflow is defined in `.github/workflows/run-tests.yml` and runs tests against multiple PHP versions and dependency configurations.

```mermaid
flowchart TD
    A["GitHub Actions Workflow"] --> B["Matrix Configuration"]
    A --> C["Set Up Steps"]
    A --> D["Test Execution"]
    
    B --> B1["PHP Versions: 7.3-8.3"]
    B --> B2["Dependency Versions:<br>prefer-lowest, prefer-stable"]
    
    C --> C1["Checkout Code"]
    C --> C2["Setup PHP"]
    C --> C3["Install Dependencies"]
    
    D --> D1["Run: composer test"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The CI workflow triggers on:
- Pushes to the master branch
- Pull requests to any branch
- Daily scheduled runs

This ensures that the codebase remains compatible with all supported PHP versions and dependency combinations.

Sources: [.github/workflows/run-tests.yml:1-44]()

## Writing Tests

When contributing to Omnipay or creating an extension, you should include comprehensive tests. The testing framework provides utilities to facilitate payment gateway testing.

### Test Structure

Tests should be placed in the `tests/` directory and follow the namespace convention `Omnipay\Tests`. Here's an example test from the repository:

```mermaid
classDiagram
    class TestCase {
        <<abstract>>
        +setUp()
        +tearDown()
    }
    
    class OmnipayTest {
        +tearDown()
        +testGetFactory()
        +testNewClient()
    }
    
    TestCase <|-- OmnipayTest : extends
```

This diagram shows the relationship between the base `TestCase` and a specific test class. Test methods typically begin with the word "test" and should focus on testing a single unit of functionality.

Sources: [tests/OmnipayTest.php:1-35]()

### Testing Gateway Implementations

When developing a new gateway implementation, you should test:

1. Proper initialization of gateway parameters
2. Request formatting and validation
3. Response parsing and error handling
4. Gateway-specific functionality

Test cases should cover both successful and error scenarios to ensure robust error handling.

Sources: [tests/OmnipayTest.php:17-34]()

## Contribution Guidelines

### Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

All pull requests are automatically tested using GitHub Actions to ensure they pass tests on all supported PHP versions and dependency configurations.

Sources: [.github/workflows/run-tests.yml:4-9]()

### Coding Standards

While the repository doesn't explicitly define coding standards in the provided files, Omnipay follows PHP-FIG standards including:

- PSR-4 for autoloading (as seen in the `composer.json` autoload configuration)
- Clean, readable code with proper documentation

Sources: [composer.json:32-34]()

## Licensing

Omnipay is released under the MIT License, which allows for:

- Commercial use
- Modification
- Distribution
- Private use

The license requires preservation of copyright and license notices. It also includes a limitation of liability and offers no warranty.

```mermaid
graph TD
    A["MIT License"] --> B["Permissions"]
    A --> C["Limitations"]
    A --> D["Conditions"]
    
    B --> B1["Commercial Use"]
    B --> B2["Modification"]
    B --> B3["Distribution"]
    B --> B4["Private Use"]
    
    C --> C1["Liability"]
    C --> C2["Warranty"]
    
    D --> D1["License and Copyright Notice"]
```

Sources: [LICENSE:1-21]()

## Extending Omnipay

Omnipay is designed to be extensible, allowing developers to create new payment gateway implementations. When creating a new gateway, you should:

1. Create a new repository following the naming convention `omnipay/omnipay-{gateway}`
2. Implement the required interfaces from `omnipay/common`
3. Write comprehensive tests using the testing framework
4. Add appropriate documentation

The structure of a gateway extension should mirror the core Omnipay structure, with separate classes for the gateway, requests, and responses.

Sources: [composer.json:25-27]()

## Backward Compatibility Considerations

When developing for Omnipay, maintain backward compatibility where possible. The project supports PHP versions from 7.2 to the latest, and tests run against both the lowest and highest compatible dependency versions to ensure broad compatibility.

The CI pipeline automatically tests your changes against multiple PHP versions and dependency configurations, helping to catch compatibility issues before they reach production.

```mermaid
graph LR
    A["Backward Compatibility"] --> B["PHP Version<br>Compatibility"]
    A --> C["Dependency<br>Compatibility"]
    A --> D["API<br>Stability"]
    
    B --> B1["PHP 7.2-8.3"]
    C --> C1["prefer-lowest"]
    C --> C2["prefer-stable"]
    D --> D1["Interfaces"]
    D --> D2["Method Signatures"]
```

Sources: [.github/workflows/run-tests.yml:20-23](), [composer.json:24]()

## Conclusion

This page has covered the essentials of development and testing for the Omnipay payment processing library. By following these guidelines, you can effectively contribute to the project or extend it with new gateway implementations.

For more specific information about the testing framework, see [Testing Framework](#5.1). For licensing and contribution details, see [Licensing and Contributing](#5.2).

---

