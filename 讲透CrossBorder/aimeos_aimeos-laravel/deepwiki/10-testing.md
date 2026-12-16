<!-- source: DeepWiki mcp.deepwiki.com · repo aimeos/aimeos-laravel · page 10 Testing · fetched 2026-11-17 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/Command/JobsCommandTest.php](tests/Command/JobsCommandTest.php)
- [tests/Command/SetupCommandTest.php](tests/Command/SetupCommandTest.php)

</details>



This document provides guidance on testing the Aimeos Laravel e-commerce framework, including setting up test environments, writing unit tests, and running test suites. For information about setting up the application itself, see [Installation and Setup](#2).

## Overview of Testing in Aimeos Laravel

Aimeos Laravel uses PHPUnit as its primary testing framework. The test suite is organized into several distinct categories, allowing for focused testing of specific components of the system.

```mermaid
flowchart TD
    A["Testing in Aimeos Laravel"]
    A --> B["Unit Tests"]
    A --> C["Command Tests"]
    A --> D["Controller Tests"]
    A --> E["Helper Tests"]
    
    B --> F["Base Tests"]
    C --> G["Setup Command"]
    C --> H["Clear Command"]
    C --> I["Jobs Command"]
    C --> J["Account Command"]
    D --> K["Frontend Controller Tests"]
    D --> L["Admin Controller Tests"]
    D --> M["API Controller Tests"]
```

Sources: [phpunit.xml.dist:18-34]()

## Test Environment Setup

### PHPUnit Configuration

Aimeos Laravel includes a default PHPUnit configuration file that defines the testing environment, test suites, and code coverage settings.

```mermaid
graph LR
    A["phpunit.xml.dist"] --> B["Environment Settings"]
    A --> C["Test Suites Definition"]
    A --> D["Coverage Configuration"]
    
    B --> B1["APP_ENV=testing"]
    B --> B2["CACHE_DRIVER=array"]
    B --> B3["SESSION_DRIVER=array"]
    
    C --> C1["command"]
    C --> C2["base"]
    C --> C3["controller"]
    C --> C4["helpers"]
    
    D --> D1["Clover Report"]
```

To set up your testing environment:

1. Copy the default configuration file:
   ```bash
   cp phpunit.xml.dist phpunit.xml
   ```

2. Modify the configuration as needed for your specific testing requirements.

3. Ensure your `.env.testing` file (if used) contains appropriate test database credentials.

Sources: [phpunit.xml.dist:1-35](), [.gitignore:3-4]()

### Testing-Specific Files

The following files are important for testing in Aimeos Laravel:

| File | Purpose |
|------|---------|
| `phpunit.xml.dist` | Default PHPUnit configuration template |
| `phpunit.xml` | Your customized PHPUnit configuration (git-ignored) |
| `.phpunit.result.cache` | Cache of test results (git-ignored) |
| `.phpunit.cache` | PHPUnit cache directory (git-ignored) |
| `tests/` directory | Contains all test files |
| `coverage.xml` | Code coverage report output |

Sources: [.gitignore:1-7](), [.gitattributes:1-6](), [phpunit.xml.dist:9-12]()

## Test Organization

Aimeos organizes tests into several test suites, each focusing on a different aspect of the framework.

### Test Suites

The test suites defined in the PHPUnit configuration include:

1. **command** - Tests for Artisan commands provided by Aimeos
2. **base** - Tests for base functionality and core components
3. **controller** - Tests for frontend, admin, and API controllers
4. **helpers** - Tests for global helper functions

This organization ensures that related tests are grouped together and can be run separately if needed.

```mermaid
graph TD
    subgraph "Test Suite Structure"
        A["tests/"]
        A --> B["Command/"]
        A --> C["Base/"]
        A --> D["Controller/"]
        A --> E["HelpersTest.php"]
        
        B --> B1["SetupCommandTest.php"]
        B --> B2["ClearCommandTest.php"]
        B --> B3["JobsCommandTest.php"]
        B --> B4["AccountCommandTest.php"]
        
        D --> D1["Frontend/"]
        D --> D2["Admin/"]
        D --> D3["Api/"]
    end
```

Sources: [phpunit.xml.dist:18-34](), [tests/Command/SetupCommandTest.php:1-11](), [tests/Command/JobsCommandTest.php:1-10]()

## Writing Tests

### Base Test Class

Most test classes in Aimeos Laravel extend an abstract base test class named `AimeosTestAbstract`, which provides common functionality needed across tests.

```mermaid
classDiagram
    class AimeosTestAbstract {
        +artisan(command, parameters)
    }
    
    class SetupCommandTest {
        +testSetupCommand()
    }
    
    class JobsCommandTest {
        +testJobsCommand()
    }
    
    AimeosTestAbstract <|-- SetupCommandTest
    AimeosTestAbstract <|-- JobsCommandTest
```

Sources: [tests/Command/SetupCommandTest.php:3-10](), [tests/Command/JobsCommandTest.php:3-9]()

### Command Tests

Command tests verify that Artisan commands function correctly. These tests use the `artisan()` method provided by the base test class to execute commands and check their return values.

Example of a command test:

```php
public function testSetupCommand()
{
    $args = array('site' => 'unittest', 'tplsite' => 'unittest', '--option' => 'setup/default/demo:0');
    $this->assertEquals(0, $this->artisan('aimeos:setup', $args));
}
```

Sources: [tests/Command/SetupCommandTest.php:5-9](), [tests/Command/JobsCommandTest.php:5-8]()

### Testing Controllers

Controller tests verify that controllers respond correctly to HTTP requests. Typical controller tests:

1. Create a request with specified parameters
2. Send the request to the controller
3. Assert that the response has the expected status code and content

Each controller test focuses on specific functionality like product listing, checkout process, or admin operations.

### Testing Custom Extensions

When testing custom extensions for Aimeos Laravel:

1. Set up a dedicated test environment with your extension installed
2. Create test classes that extend `AimeosTestAbstract`
3. Test each component of your extension separately
4. Use dependency injection to mock external services where appropriate

## Running Tests

To run all tests:

```bash
./vendor/bin/phpunit
```

To run a specific test suite:

```bash
./vendor/bin/phpunit --testsuite command
```

To run a specific test file:

```bash
./vendor/bin/phpunit tests/Command/SetupCommandTest.php
```

### CI/CD Integration

Aimeos Laravel is set up to work with continuous integration systems. The `.gitattributes` file marks test directories as export-ignore so they don't get included in production packages.

Sources: [.gitattributes:1-6]()

## Testing in a Multi-Site Environment

When testing in a multi-site environment, it's important to specify the site parameter in your tests:

```php
$this->artisan('aimeos:jobs', array('jobs' => 'customer/email/watch', 'site' => 'unittest'));
```

This ensures that tests run against the correct site context.

Sources: [tests/Command/JobsCommandTest.php:7](), [tests/Command/SetupCommandTest.php:7]()

## Test Environment Isolation

Aimeos tests use environment variables to ensure proper isolation:

```xml
<php>
  <env name="APP_ENV" value="testing"/>
  <env name="CACHE_DRIVER" value="array"/>
  <env name="SESSION_DRIVER" value="array"/>
</php>
```

This configuration ensures that:
- The application runs in testing mode
- Cache data is stored in memory rather than persisted
- Sessions are stored in memory rather than persisted

These settings help maintain test isolation and prevent test data from affecting other environments.

Sources: [phpunit.xml.dist:13-17]()

## Conclusion

Testing in Aimeos Laravel follows standard Laravel and PHPUnit practices while providing specific support for e-commerce functionality. By understanding the test organization and available tools, you can effectively test both the core framework and your custom extensions.

For more detailed information on unit testing specifically, see [Unit Testing](#10.1). For more information about setting up a dedicated test environment, see [Test Environment](#10.2).

---

