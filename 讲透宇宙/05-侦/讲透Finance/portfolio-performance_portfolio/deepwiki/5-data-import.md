<!-- source: DeepWiki mcp.deepwiki.com · repo portfolio-performance/portfolio · page 5 Data Import · fetched 2026-11-12 -->

# Data Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.bootstrap/Application.e4xmi](name.abuchen.portfolio.bootstrap/Application.e4xmi)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_cs.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_cs.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_it.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_it.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_nl.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_nl.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pl.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pl.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pt.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pt.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_ru.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_ru.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_sk.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_sk.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_zh.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_zh.properties)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/CetesDirectoPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/CetesDirectoPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/EdoCta01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/EdoCta01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/Buy01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/Buy01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/ETradePDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/ETradePDFExtractorTest.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/dialogs/DisplayTextDialog.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/dialogs/DisplayTextDialog.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/CreateTextFromPDFHandler.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/CreateTextFromPDFHandler.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/log/ErrorLogPart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/log/ErrorLogPart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/ExtractorUtils.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/ExtractorUtils.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/CetesDirectoPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/CetesDirectoPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ETradePDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ETradePDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFInputFile.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFInputFile.java)

</details>



The Data Import system in Portfolio Performance enables users to import financial transactions, securities, and other data from external sources into their portfolios. This significantly reduces manual data entry by automatically extracting information from PDF bank statements, CSV files, and XML documents.

For quote data retrieval (security price data), see [Quote Data Retrieval](#7).

## System Overview

The import system is designed with a modular architecture that supports over 100 different financial institutions, with an extensible framework to add new importers as needed.

```mermaid
graph TD
    UI["User Interface"] --> Handlers["Import Handlers"]
    Handlers --> Processors["File Processors"]
    Processors --> Extractors["Extractors"]
    Extractors --> Items["Extracted Items"]
    Items --> Model["Client Model"]
    
    subgraph "User Interface Components"
    Wizard["ImportExtractedItemsWizard"]
    ReviewPage["ReviewExtractedItemsPage"]
    end
    
    subgraph "Import Handlers"
    PDFHandler["ImportPDFHandler"]
    CSVHandler["ImportCSVHandler"]
    IBHandler["ImportIBHandler"]
    end
    
    subgraph "File Processors"
    PDFAssistant["PDFImportAssistant"]
    CSVProcessor["CSVImportDefinition"]
    IBProcessor["IBFlexStatementExtractor"]
    end
    
    subgraph "Extractors"
    PDFExtractors["PDF Extractors (100+ banks)"]
    CSVExtractors["CSV Extractors"]
    XMLExtractors["XML Extractors"]
    end
    
    subgraph "Extracted Items"
    TxItem["TransactionItem"]
    SecItem["SecurityItem"]
    BuySellItem["BuySellEntryItem"]
    TransferItems["Transfer Items"]
    PriceItem["SecurityPriceItem"]
    end
    
    UI --> Wizard
    Wizard --> ReviewPage
    PDFHandler --> PDFAssistant
    CSVHandler --> CSVProcessor
    IBHandler --> IBProcessor
    PDFAssistant --> PDFExtractors
    CSVProcessor --> CSVExtractors
    IBProcessor --> XMLExtractors
    PDFExtractors --> Items
    CSVExtractors --> Items
    XMLExtractors --> Items
    Items --> TxItem
    Items --> SecItem
    Items --> BuySellItem
    Items --> TransferItems
    Items --> PriceItem
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java](), [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java]()

## Import Types

Portfolio Performance supports three main types of data import:

### 1. PDF Import
Extracts transaction data from bank and broker statements in PDF format. This is the most extensive import system, supporting over 100 financial institutions.

### 2. CSV Import
Imports data from CSV (Comma-Separated Values) files, with configurable column mapping to accommodate different formats.

### 3. XML Import
Imports data from structured XML files, particularly Interactive Brokers Flex Queries.

## PDF Import System

The PDF import system is the most sophisticated import mechanism, designed to extract financial data from a wide variety of bank and broker statements.

### Import Process

```mermaid
sequenceDiagram
    participant User
    participant ImportHandler as "ImportPDFHandler"
    participant Assistant as "PDFImportAssistant"
    participant PDFInput as "PDFInputFile"
    participant Extractors
    participant Wizard as "ImportExtractedItemsWizard"
    participant Client
    
    User->>ImportHandler: Select PDF files
    ImportHandler->>Assistant: runImportWithFiles()
    loop For each file
        Assistant->>PDFInput: convertPDFtoText()
        PDFInput-->>Assistant: Return extracted text
        loop For each extractor
            Assistant->>Extractors: extract(securityCache, file, warnings)
            Extractors-->>Assistant: Return extracted items
            alt Items extracted
                Assistant->>Assistant: Store results
                Assistant->>Assistant: Break loop
            end
        end
        alt No items extracted
            Assistant->>PDFInput: convertLegacyPDFtoText()
            PDFInput-->>Assistant: Return text (legacy)
            loop For each extractor
                Assistant->>Extractors: extract(securityCache, file, warnings)
                Extractors-->>Assistant: Return extracted items
                alt Items extracted
                    Assistant->>Assistant: Store results
                    Assistant->>Assistant: Break loop
                end
            end
        end
    end
    Assistant-->>ImportHandler: Return extracted items map
    ImportHandler->>Wizard: Show extracted items
    User->>Wizard: Review and confirm items
    Wizard->>Client: Apply selected items
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java:142-218](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java:159-196]()

### Key Components

#### 1. Import Handler

The `ImportPDFHandler` class handles the UI interaction for PDF import, allowing users to select files and initiating the import process.

#### 2. PDFImportAssistant

The `PDFImportAssistant` class manages the PDF extraction process by:
- Maintaining a list of all registered PDF extractors
- Converting PDF files to text
- Trying each extractor until one successfully extracts data
- Returning the extracted items

The system includes extractors for over 100 financial institutions, all registered in `PDFImportAssistant.java`.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java:32-139]()

#### 3. PDF Extractors

Each extractor:
- Extends `AbstractPDFExtractor` 
- Implements bank-specific parsing logic
- Uses regular expressions to identify and extract financial data
- Creates appropriate item objects

Example extractors:
- `ComdirectPDFExtractor`
- `DkbPDFExtractor`
- `TradeRepublicPDFExtractor`

#### 4. Extracted Items

All extracted items extend from `Extractor.Item` and represent different types of financial data:

```mermaid
classDiagram
    Item <|-- TransactionItem
    Item <|-- BuySellEntryItem
    Item <|-- AccountTransferItem
    Item <|-- PortfolioTransferItem
    Item <|-- SecurityItem
    Item <|-- SecurityPriceItem
    
    class Item {
        +getSubject(): Annotated
        +getSecurity(): Security
        +getTypeInformation(): String
        +getDate(): LocalDateTime
        +getAmount(): Money
        +getShares(): long
        +apply(action, context): Status
    }
    
    class TransactionItem {
        -transaction: Transaction
    }
    
    class BuySellEntryItem {
        -entry: BuySellEntry
    }
    
    class AccountTransferItem {
        -entry: AccountTransferEntry
        -isOutbound: boolean
    }
    
    class PortfolioTransferItem {
        -entry: PortfolioTransferEntry
    }
    
    class SecurityItem {
        -security: Security
    }
    
    class SecurityPriceItem {
        -security: Security
        -price: SecurityPrice
    }
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java:54-612]()

#### 5. Import Wizard

The `ImportExtractedItemsWizard` displays the extracted items to the user, allows them to review and select which items to import, and handles the actual import process.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java]()

### PDF Debugging Tools

The system includes two debugging tools for PDF extraction:

1. **Create Text from PDF**: Converts a PDF to plain text for analysis
   - Located in `CreateTextFromPDFHandler.java`
   - Useful for developing new extractors

2. **Create Diffs from PDF**: Shows differences between PDF parsing methods
   - Helps identify parsing issues between PDFBox versions

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/CreateTextFromPDFHandler.java]()

## CSV Import System

The CSV import system allows importing transaction data from CSV files. The process follows these steps:

1. User selects a CSV file
2. User configures column mapping (or selects a predefined template)
3. System extracts data according to the mapping
4. User reviews and selects items to import
5. Selected items are added to the portfolio

The system supports saving and loading import templates for frequently used CSV formats.

## XML Import System

The XML import system primarily supports Interactive Brokers Flex Queries, which contain detailed transaction information in a structured XML format:

1. User selects an XML file
2. System parses the XML structure using `IBFlexStatementExtractor`
3. System extracts transactions, securities, and other data
4. User reviews and selects items to import
5. Selected items are added to the portfolio

## Extending the Import System

To add support for a new financial institution's PDF format:

1. Create a new class extending `AbstractPDFExtractor`
2. Implement extraction logic using regular expressions to identify and parse document formats
3. Register the extractor in `PDFImportAssistant`

Example of a newly added extractor:

```java
public class CetesDirectoPDFExtractor extends AbstractPDFExtractor
{
    public CetesDirectoPDFExtractor(Client client)
    {
        super(client);
        addBankIdentifier("Cetesdirecto");
        // Add document types and parsers
    }
    
    // Implement extraction logic
}
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/CetesDirectoPDFExtractor.java](), [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/CetesDirectoPDFExtractorTest.java]()

## Menu Integration

The import functionality is accessible through the main menu:

- **File > Import > PDF Bank Documents**: Launches the PDF import functionality
- **File > Import > CSV files**: Launches the CSV import functionality
- **File > Import > Interactive Brokers: Activity Flex Query**: Launches the IB XML import

Sources: [name.abuchen.portfolio.bootstrap/Application.e4xmi:60-75]()

## Internationalization

All UI elements and messages related to data import are internationalized, with translations available in multiple languages:

- English: [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties]()
- German: [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties]() 
- French: [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties]()
- Spanish: [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties]()
- And more

---

