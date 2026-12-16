<!-- source: DeepWiki mcp.deepwiki.com · repo portfolio-performance/portfolio · page 10 Testing · fetched 2026-11-12 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/TestCoinSearchProvider.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/TestCoinSearchProvider.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto03.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto03.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Buy02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Buy02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/CryptoKauf08.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/CryptoKauf08.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf15.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf15.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf16.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf16.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug06.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug06.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug07.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug07.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug08.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug08.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug11.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug11.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug14.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug14.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug27.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug27.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug28.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug28.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug32.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug32.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Ueberweisungsdetails01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Ueberweisungsdetails01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf10.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf10.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf11.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf11.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale04.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale04.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale05.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale05.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung07.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung07.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung08.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung08.txt)
- [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF](name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.ui.tests/pom.xml](name.abuchen.portfolio.ui.tests/pom.xml)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java)

</details>



This page provides an overview of the testing framework and methodology used in Portfolio Performance. It covers the organization of test modules, testing approaches, and key tools used for ensuring the quality of the application.

## Testing Architecture

Portfolio Performance employs a multi-layered testing strategy with dedicated test modules for different components of the application.

```mermaid
flowchart TD
    A["Test Architecture"] --> B["Core Model Testing"]
    A --> C["UI Testing"]
    A --> D["PDF Extraction Testing"]
    
    B --> B1["name.abuchen.portfolio.tests"]
    B --> B2["name.abuchen.portfolio.junit"]
    
    C --> C1["name.abuchen.portfolio.ui.tests"]
    
    D --> D1["PDF Extractor Tests"]
    D --> D2["Sample PDF Documents"]
    
    B1 --> E["JUnit Tests"]
    C1 --> E
    
    E --> F["Assertions/Matchers"]
    F --> F1["Hamcrest Matchers"]
    F --> F2["Custom Matchers"]
    
    D2 --> G["Test Utility Classes"]
    G --> G1["MockProviders"]
    G --> G2["TestHelpers"]
```

Sources: 
- [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF:1-21]()
- [name.abuchen.portfolio.ui.tests/pom.xml:1-57]()

## Test Modules

Portfolio Performance's tests are organized in dedicated modules:

| Module | Purpose | Dependencies |
|--------|---------|-------------|
| `name.abuchen.portfolio.junit` | Contains testing utilities and base test classes | JUnit, Hamcrest |
| `name.abuchen.portfolio.tests` | Tests for the core business logic and data model | Core module, JUnit module |
| `name.abuchen.portfolio.ui.tests` | Tests for the UI components | UI module, JUnit, Mockito |

The test modules are structured as Eclipse test plugins, which allows them to be integrated into the Eclipse-based build system.

Sources:
- [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF:1-21]()
- [name.abuchen.portfolio.ui.tests/pom.xml:1-57]()

## Testing Tools and Libraries

Portfolio Performance uses several testing frameworks and libraries:

1. **JUnit**: The primary testing framework
2. **Hamcrest**: For enhanced test assertions and matchers
3. **Mockito**: For creating mock objects in tests
4. **JaCoCo**: For test coverage reporting
5. **PDFBox**: For testing PDF document processing

```mermaid
graph TD
    A["Testing Infrastructure"] --> B["Test Frameworks"]
    A --> C["Test Utilities"]
    A --> D["Coverage Tools"]
    
    B --> B1["JUnit"]
    B --> B2["Hamcrest Core/Library"]
    B --> B3["Mockito"]
    
    C --> C1["Custom Matchers"]
    C --> C2["Test Providers"]
    
    D --> D1["JaCoCo"]
    
    C2 --> E["TestCoinSearchProvider"]
```

Sources:
- [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF:1-21]()
- [name.abuchen.portfolio.ui.tests/pom.xml:1-57]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/TestCoinSearchProvider.java:1-34]()

## PDF Extraction Testing

A significant part of the testing effort is devoted to PDF document extraction, which is crucial for importing financial statements from various financial institutions.

### PDF Extractor Test Pattern

PDF extractor tests follow a consistent pattern:

```mermaid
sequenceDiagram
    participant Test as "PDFExtractorTest"
    participant Extractor as "PDFExtractor"
    participant PDFParser as "PDFParser"
    participant File as "TestCase PDF"
    participant Matcher as "ExtractorMatchers"
    
    Test->>File: loadTestCase()
    File-->>Test: PDF content as text
    Test->>Extractor: extract(PDFFile, errors)
    Extractor->>PDFParser: parse document
    PDFParser->>PDFParser: identify document type
    PDFParser->>PDFParser: extract transactions
    PDFParser-->>Extractor: extracted items
    Extractor-->>Test: results (transactions, securities)
    Test->>Matcher: assert results
    Matcher-->>Test: verification result
```

The above flow illustrates how PDF extractor tests work:
1. Load a test PDF file
2. Pass it to the appropriate extractor
3. Verify the extracted results using custom matchers

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java:1-766]()

### PDF Test Data

The test data for PDF extraction includes:
- Sample bank statements
- Purchase confirmations
- Sale confirmations
- Dividend statements
- Interest statements
- Account statements

These samples cover various institutions and document formats, ensuring the robustness of the PDF extraction system.

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf16.txt:1-31]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug28.txt:1-35]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung07.txt:1-20]()

### Custom Test Matchers

Portfolio Performance uses a comprehensive set of custom matchers to simplify test assertions. These are implemented in the `ExtractorMatchers` class and provide a fluent API for verifying extracted financial data.

Example matchers include:
- `hasIsin()`, `hasWkn()`, `hasTicker()` for security identification
- `hasAmount()`, `hasShares()`, `hasDate()` for transaction details
- `hasTaxes()`, `hasFees()` for cost components
- `hasGrossValue()` for value verification

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java:1-33]()

## Test Implementation

### PDF Extractor Tests

Tests for the PDF extractors verify the correct extraction of various financial documents. The test classes typically follow this structure:

1. Initialize the extractor with a test client
2. Load a test PDF file
3. Extract data using the extractor
4. Verify that no errors occurred during extraction
5. Assert that the expected securities and transactions were correctly extracted

Each test method focuses on a specific document type or scenario, such as security purchases, sales, or dividend payments.

```mermaid
classDiagram
    class PDFExtractorTest {
        +extractor
        +testDocument1()
        +testDocument2()
        +testDocument3()
    }
    
    class AbstractPDFExtractor {
        +extract(PDFInputFile, List~Exception~)
        #addDocumentType()
    }
    
    class PDFInputFile {
        +loadTestCase(Class, String)
    }
    
    class ExtractorMatchers {
        +security()
        +purchase()
        +sale()
        +dividend()
        +hasIsin()
        +hasAmount()
    }
    
    PDFExtractorTest --> AbstractPDFExtractor: uses
    PDFExtractorTest --> PDFInputFile: loads test cases
    PDFExtractorTest --> ExtractorMatchers: verifies with
```

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java:72-170]()
- [name.abuchen.portfolio.datatransfer.pdf.TradeRepublicPDFExtractor:26-56]()

### Test Utilities

Portfolio Performance includes various test utilities to simplify test implementation:

1. **Mock Providers**: Classes like `TestCoinSearchProvider` provide predefined mock implementations for use in tests.
2. **Test Helpers**: Utility classes that provide common test operations.
3. **Assertion Helpers**: Classes like `AssertImportActions` that provide specialized assertions for common verification patterns.

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/TestCoinSearchProvider.java:1-34]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java:53-54]()

## Test Coverage

Test coverage is an important aspect of the testing strategy. The project uses JaCoCo for measuring and reporting test coverage. This is configured in the Maven build system through the `jacoco-maven-plugin`.

The JaCoCo configuration includes:
- Preparing the agent for coverage data collection
- Generating aggregate reports during the verification phase

Sources:
- [name.abuchen.portfolio.ui.tests/pom.xml:32-50]()

## UI Testing

The UI tests are implemented as Eclipse fragment tests that validate the user interface components. These tests use:

1. JUnit as the test framework
2. The Eclipse testing infrastructure
3. Mockito for mocking dependencies

The UI tests are built using the `eclipse-test-plugin` packaging type, which integrates with the Eclipse Tycho build system.

Sources:
- [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF:1-21]()
- [name.abuchen.portfolio.ui.tests/pom.xml:14-15]()

## Best Practices for Testing

Based on the code review, several testing best practices are apparent in the Portfolio Performance project:

1. **Comprehensive Test Data**: Maintaining a wide variety of test documents to cover different scenarios
2. **Readable Assertions**: Using fluent assertion APIs (via Hamcrest matchers) to make test assertions clear and maintainable
3. **Modular Test Structure**: Organizing tests by component and functionality
4. **Isolated Test Environment**: Creating isolated test environments with mock dependencies
5. **Consistent Testing Patterns**: Following consistent patterns across test classes

These practices contribute to a robust testing framework that ensures the quality and correctness of the Portfolio Performance application.

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java:72-766]()