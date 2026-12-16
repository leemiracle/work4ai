<!-- source: DeepWiki mcp.deepwiki.com · repo artesaos/seotools · page 6 Development & Testing · fetched 2026-11-17 -->

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.travis.yml](.travis.yml)
- [composer.json](composer.json)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/SEOTools/BaseTest.php](tests/SEOTools/BaseTest.php)
- [tests/SEOTools/JsonLdMultiTest.php](tests/SEOTools/JsonLdMultiTest.php)
- [tests/SEOTools/JsonLdTest.php](tests/SEOTools/JsonLdTest.php)
- [tests/SEOTools/OpenGraphTest.php](tests/SEOTools/OpenGraphTest.php)
- [tests/SEOTools/SEOMetaTest.php](tests/SEOTools/SEOMetaTest.php)
- [tests/SEOTools/SEOToolsServiceProviderTest.php](tests/SEOTools/SEOToolsServiceProviderTest.php)
- [tests/SEOTools/TwitterCardsTest.php](tests/SEOTools/TwitterCardsTest.php)

</details>



This page covers the development environment requirements, test suite structure, and CI pipeline for the `artesaos/seotools` package. It is focused on contributors and maintainers who need to run or extend the test suite. For documentation on the package's API or architecture, see the [Usage Guide](#3) and [Architecture & Internals](#5).

---

## Requirements

The package separates runtime dependencies from development dependencies in [composer.json]().

| Dependency | Runtime | Dev |
|---|---|---|
| PHP | `^8.1` | — |
| `ext-json` | ✓ | — |
| `illuminate/config` | `^10.0 \|\| ^11.0 \|\| ^12.0` | — |
| `illuminate/support` | `^10.0 \|\| ^11.0 \|\| ^12.0` | — |
| `orchestra/testbench` | — | `^8.0 \|\| ^9.0 \|\| ^10.0` |
| `phpunit/phpunit` | — | `^9.0 \|\| ^10.0 \|\| ^11.5.3` |

Sources: [composer.json:25-34]()

---

## Local Setup

```bash
# Install all dependencies including dev
composer install

# Run the full test suite
vendor/bin/phpunit
```

PHPUnit reads its configuration from [phpunit.xml.dist]() automatically when no other config file is present. The bootstrap entry point is `vendor/autoload.php`.

Sources: [phpunit.xml.dist:1-14]()

---

## PHPUnit Configuration

[phpunit.xml.dist]() defines a single test suite named `SEOTools Test Suite`.

| Option | Value |
|---|---|
| Bootstrap | `vendor/autoload.php` |
| Colors | `true` |
| `processIsolation` | `false` |
| `stopOnFailure` | `false` |
| Suite directory | `tests/` |
| File suffix | `Test.php` |
| Excluded file | `tests/SEOTools/BaseTest.php` |

`BaseTest` is explicitly excluded from the suite because it is a shared base class, not a runnable test case on its own.

Sources: [phpunit.xml.dist:1-14]()

---

## Test Suite Structure

**Test suite layout:**

```
tests/
└── SEOTools/
    ├── BaseTest.php                      ← shared base, excluded from suite
    ├── SEOToolsServiceProviderTest.php   ← container binding verification
    ├── SEOMetaTest.php                   ← SEOMeta component tests
    ├── OpenGraphTest.php                 ← OpenGraph component tests
    ├── TwitterCardsTest.php              ← TwitterCards component tests
    ├── JsonLdTest.php                    ← JsonLd component tests
    └── JsonLdMultiTest.php               ← JsonLdMulti component tests
```

### `BaseTest` — Shared Test Infrastructure

All test classes extend `BaseTest`, which itself extends `Orchestra\Testbench\TestCase`. This provides a full Laravel application instance during each test.

**Test infrastructure diagram:**

```mermaid
graph TD
    OT["Orchestra\\Testbench\\TestCase"]
    BT["BaseTest\ntests/SEOTools/BaseTest.php"]
    SP["SEOToolsServiceProvider\n(registered via getPackageProviders)"]
    MD["makeDomDocument(string)\nreturns DOMDocument"]
    MK["Mockery::close()\ncalled in tearDown"]

    OT --> BT
    BT -->|"getPackageProviders()"| SP
    BT -->|"helper method"| MD
    BT -->|"tearDown()"| MK

    BT --> SMT["SEOMetaTest"]
    BT --> OGT["OpenGraphTest"]
    BT --> TCT["TwitterCardsTest"]
    BT --> JLT["JsonLdTest"]
    BT --> JLMT["JsonLdMultiTest"]
    BT --> SSPT["SEOToolsServiceProviderTest"]
```

Sources: [tests/SEOTools/BaseTest.php:1-43]()

Key members of `BaseTest`:

| Member | Purpose |
|---|---|
| `getPackageProviders($app)` | Registers `SEOToolsServiceProvider` into the test app |
| `makeDomDocument($string)` | Parses an HTML string into a `DOMDocument` for normalized comparison |
| `tearDown()` | Calls `Mockery::close()` to clean up any mock expectations |

Sources: [tests/SEOTools/BaseTest.php:27-42]()

---

### Component Test Classes

Each component test class resolves its subject from the Laravel service container in `setUp()`, then tests its methods directly. The container bindings used in tests are the same named bindings registered by `SEOToolsServiceProvider`.

**Test class to container binding mapping:**

```mermaid
graph LR
    subgraph "Test Classes (tests/SEOTools/)"
        SMT["SEOMetaTest"]
        OGT["OpenGraphTest"]
        TCT["TwitterCardsTest"]
        JLT["JsonLdTest"]
        JLMT["JsonLdMultiTest"]
    end

    subgraph "Service Container Bindings"
        B1["seotools.metatags → SEOMeta"]
        B2["seotools.opengraph → OpenGraph"]
        B3["seotools.twitter → TwitterCards"]
        B4["seotools.json-ld → JsonLd"]
        B5["seotools.json-ld-multi → JsonLdMulti"]
    end

    SMT -->|"app->make('seotools.metatags')"| B1
    OGT -->|"app->make('seotools.opengraph')"| B2
    TCT -->|"app->make('seotools.twitter')"| B3
    JLT -->|"app->make('seotools.json-ld')"| B4
    JLMT -->|"app->make('seotools.json-ld-multi')"| B5
```

Sources: [tests/SEOTools/SEOMetaTest.php:20-25](), [tests/SEOTools/OpenGraphTest.php:20-25](), [tests/SEOTools/TwitterCardsTest.php:20-25](), [tests/SEOTools/JsonLdTest.php:20-26](), [tests/SEOTools/JsonLdMultiTest.php:20-26]()

---

### Assertion Pattern: DOM Normalization

All component tests use a consistent DOM-based assertion approach rather than raw string comparison. This avoids failures caused by attribute ordering or whitespace differences in HTML output.

The pattern used in every test file:

1. Pass an expected HTML string and the actual `generate()` output both through `makeDomDocument()`.
2. Call `C14N()` (Canonical XML serialization) on both `DOMDocument` instances.
3. Strip newlines/carriage returns from the actual output.
4. Compare the two canonical strings with `assertEquals`.

```mermaid
sequenceDiagram
    participant T as "Test method"
    participant G as "component->generate(true)"
    participant D as "makeDomDocument()"
    participant C as "DOMDocument::C14N()"

    T->>G: "call generate()"
    G-->>T: "HTML string"
    T->>D: "parse expected HTML"
    D-->>T: "DOMDocument (expected)"
    T->>D: "parse actual HTML"
    D-->>T: "DOMDocument (actual)"
    T->>C: "expectedDom->C14N()"
    C-->>T: "canonical string"
    T->>C: "actualDom->C14N()"
    C-->>T: "canonical string"
    T->>T: "assertEquals(expected, actual)"
```

This pattern is encapsulated in the `setRightAssertion($expectedString)` helper present in each test class.

Sources: [tests/SEOTools/SEOMetaTest.php:358-364](), [tests/SEOTools/OpenGraphTest.php:65-71](), [tests/SEOTools/TwitterCardsTest.php:105-111](), [tests/SEOTools/JsonLdTest.php:190-196](), [tests/SEOTools/JsonLdMultiTest.php:195-201]()

---

### `SEOToolsServiceProviderTest`

This test verifies that all six contract-to-concrete bindings are correctly wired by `SEOToolsServiceProvider`. It uses a `@dataProvider` to assert that each concrete class is an instance of its corresponding contract interface.

| Contract | Concrete Class |
|---|---|
| `Contracts\MetaTags` | `SEOMeta` |
| `Contracts\OpenGraph` | `OpenGraph` |
| `Contracts\SEOTools` | `SEOTools` |
| `Contracts\TwitterCards` | `TwitterCards` |
| `Contracts\JsonLd` | `JsonLd` |
| `Contracts\JsonLdMulti` | `JsonLdMulti` |

The test method `test_container_are_provided` resolves each concrete class by its fully-qualified class name from `$this->app` and asserts `instanceof` against the corresponding contract.

Sources: [tests/SEOTools/SEOToolsServiceProviderTest.php:1-58]()

---

### Test Coverage by File

The following table summarizes what each test file covers:

| File | Class Under Test | Key Behaviors Tested |
|---|---|---|
| `SEOMetaTest.php` | `SEOMeta` | `setTitle`, `setDescription`, `setKeywords`, `addKeyword`, `addMeta`, `removeMeta`, `setCanonical`, `setAmpHtml`, `setNext`, `setPrev`, `addAlternateLanguage`, `setRobots`, `reset`, canonical modes (`null`/`full`/`current`), UTF-8 handling, `notranslate` class |
| `OpenGraphTest.php` | `OpenGraph` | `setTitle`, `setDescription`, `setUrl`, `setType`, `setArticle` with array tags |
| `TwitterCardsTest.php` | `TwitterCards` | `setTitle`, `setSite`, `setUrl`, `setDescription`, `setType`, `setImage`, `setImages`, HTML entity cleaning |
| `JsonLdTest.php` | `JsonLd` | `setTitle`, `setSite`, `setUrl`, `setDescription`, `setType`, `setImages`, `setImage`, `addValue`, `addValues`, nested `JsonLd` objects in `addValue`, `isEmpty` |
| `JsonLdMultiTest.php` | `JsonLdMulti` | All `JsonLd` operations + `newJsonLd`, `select`, multiple `<script>` block output, `isEmpty` |
| `SEOToolsServiceProviderTest.php` | `SEOToolsServiceProvider` | Container bindings for all six singletons |

Sources: [tests/SEOTools/SEOMetaTest.php:1-414](), [tests/SEOTools/OpenGraphTest.php:1-73](), [tests/SEOTools/TwitterCardsTest.php:1-112](), [tests/SEOTools/JsonLdTest.php:1-197](), [tests/SEOTools/JsonLdMultiTest.php:1-202](), [tests/SEOTools/SEOToolsServiceProviderTest.php:1-58]()

---

## CI Pipeline

The GitHub Actions workflow at [.github/workflows/tests.yml]() runs on every `push` and `pull_request` event.

### Version Matrix

The matrix tests all combinations of supported PHP and Laravel versions, with specific exclusions where compatibility does not hold.

```mermaid
graph TD
    subgraph "PHP Versions"
        P81["PHP 8.1"]
        P82["PHP 8.2"]
        P83["PHP 8.3"]
    end

    subgraph "Laravel + Testbench"
        L10["Laravel 10.*\ntestbench 8.*"]
        L11["Laravel 11.*\ntestbench 9.*"]
        L12["Laravel 12.*\ntestbench 10.*"]
    end

    P81 --> L10
    P82 --> L10
    P82 --> L11
    P82 --> L12
    P83 --> L10
    P83 --> L11
    P83 --> L12

    P81 -. "excluded" .-> L11
    P81 -. "excluded" .-> L12
```

| PHP | Laravel 10 | Laravel 11 | Laravel 12 |
|---|---|---|---|
| 8.1 | ✓ | ✗ | ✗ |
| 8.2 | ✓ | ✓ | ✓ |
| 8.3 | ✓ | ✓ | ✓ |

The `dependency-version` is fixed to `prefer-stable` for all matrix entries.

Sources: [.github/workflows/tests.yml:1-51]()

### Workflow Steps

Each matrix job runs the following steps:

1. **Checkout** — `actions/checkout@v4`
2. **Setup PHP** — `shivammathur/setup-php@v2`, with `error_reporting=E_ALL`, `composer:v2`, no coverage driver
3. **Install dependencies** — Runs `composer require` to pin the correct `laravel/framework` and `orchestra/testbench` versions, then `composer update`
4. **Execute tests** — `vendor/bin/phpunit`

Sources: [.github/workflows/tests.yml:35-50]()

---

## Notes on the `.travis.yml` File

A legacy [.travis.yml]() file exists in the repository targeting PHP 7.4, 8.0, and HHVM. This file is outdated and no longer reflects the active CI configuration. The authoritative CI pipeline is the GitHub Actions workflow described above.

Sources: [.travis.yml:1-20]()