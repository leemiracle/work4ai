<!-- source: DeepWiki mcp.deepwiki.com · repo portfolio-performance/portfolio · page 2 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.bootstrap/Application.e4xmi](name.abuchen.portfolio.bootstrap/Application.e4xmi)
- [name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF](name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF)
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
- [name.abuchen.portfolio.bootstrap/pom.xml](name.abuchen.portfolio.bootstrap/pom.xml)
- [name.abuchen.portfolio.feature/feature.xml](name.abuchen.portfolio.feature/feature.xml)
- [name.abuchen.portfolio.feature/pom.xml](name.abuchen.portfolio.feature/pom.xml)
- [name.abuchen.portfolio.tests/META-INF/MANIFEST.MF](name.abuchen.portfolio.tests/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.tests/pom.xml](name.abuchen.portfolio.tests/pom.xml)
- [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF](name.abuchen.portfolio.ui/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.ui/pom.xml](name.abuchen.portfolio.ui/pom.xml)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java)
- [name.abuchen.portfolio/META-INF/MANIFEST.MF](name.abuchen.portfolio/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio/pom.xml](name.abuchen.portfolio/pom.xml)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java)
- [portfolio-app/pom.xml](portfolio-app/pom.xml)
- [portfolio-product/name.abuchen.portfolio.product](portfolio-product/name.abuchen.portfolio.product)
- [portfolio-product/pom.xml](portfolio-product/pom.xml)

</details>



This page provides an overview of the Portfolio Performance application's architecture, including its module structure, build system, core components, and key subsystems. The architecture documentation helps developers understand how the various parts of the system work together to provide portfolio tracking and analysis functionality.

For details about the Core Data Model (Client, Securities, Transactions), see [Core Data Model](#3). For information about the User Interface components, see [User Interface](#4).

## Overall Architecture

Portfolio Performance is built as an Eclipse RCP (Rich Client Platform) application using the Eclipse E4 platform. It follows a modular architecture with clear separation of concerns:

```mermaid
flowchart TD
    subgraph "Eclipse RCP Foundation"
        RCP["Eclipse RCP/E4"]
        OSGI["OSGi Framework"]
        SWT["SWT/JFace UI"]
    end
    
    subgraph "Core Application"
        CORE["name.abuchen.portfolio\n(Business Logic)"]
        UI["name.abuchen.portfolio.ui\n(User Interface)"]
        BOOTSTRAP["name.abuchen.portfolio.bootstrap\n(Application Startup)"]
        PDF1["name.abuchen.portfolio.pdfbox1\n(PDF Support)"]
        PDF3["name.abuchen.portfolio.pdfbox3\n(PDF Support)"]
    end
    
    subgraph "Build & Packaging"
        FEATURE["name.abuchen.portfolio.feature"]
        PRODUCT["portfolio-product"]
    end
    
    subgraph "Testing"
        TESTS["name.abuchen.portfolio.tests"]
        UITESTS["name.abuchen.portfolio.ui.tests"]
        JUNIT["name.abuchen.portfolio.junit"]
    end
    
    BOOTSTRAP --> RCP
    BOOTSTRAP --> CORE
    BOOTSTRAP --> UI
    
    UI --> CORE
    UI --> SWT
    
    CORE --> PDF1
    CORE --> PDF3
    
    FEATURE --> CORE
    FEATURE --> UI
    FEATURE --> BOOTSTRAP
    
    PRODUCT --> FEATURE
    
    TESTS --> CORE
    TESTS --> JUNIT
    UITESTS --> UI
    
    RCP --> OSGI
    RCP --> SWT
```

The architecture follows these key principles:
- **Modularity**: Distinct modules with well-defined responsibilities
- **OSGi-based**: Components are OSGi bundles with clear dependencies
- **Eclipse E4**: Modern Eclipse application model with dependency injection
- **Domain-driven design**: Core business entities reflect financial domain concepts

Sources: [portfolio-app/pom.xml:29-41](), [name.abuchen.portfolio/META-INF/MANIFEST.MF:4-29](), [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF:4-8](), [name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF:4-29]()

## Module Structure

Portfolio Performance consists of the following key modules:

| Module | Description | Role |
|--------|-------------|------|
| `name.abuchen.portfolio` | Core module | Contains business logic, data model, and financial calculations |
| `name.abuchen.portfolio.ui` | UI module | Contains UI components, views, and Eclipse E4 integration |
| `name.abuchen.portfolio.bootstrap` | Bootstrap module | Handles application startup and configuration |
| `name.abuchen.portfolio.pdfbox1` | PDFBox 1.x integration | Support for older PDF format handling |
| `name.abuchen.portfolio.pdfbox3` | PDFBox 3.x integration | Support for newer PDF format handling |
| `name.abuchen.portfolio.feature` | Feature definition | Eclipse feature for bundling the application |
| `portfolio-product` | Product definition | Eclipse product configuration and packaging |
| `name.abuchen.portfolio.tests` | Core tests | Unit and integration tests for core module |
| `name.abuchen.portfolio.ui.tests` | UI tests | Tests for UI components |
| `name.abuchen.portfolio.junit` | JUnit utilities | Testing utilities and frameworks |

The modular architecture allows for separation of concerns and independent development of different parts of the application.

Sources: [portfolio-app/pom.xml:29-41](), [portfolio-product/name.abuchen.portfolio.product:41-68](), [name.abuchen.portfolio.feature/feature.xml:22-115]()

## Build System

Portfolio Performance uses Maven with Eclipse Tycho for building. Tycho is a set of Maven plugins that integrate Maven with OSGi and Eclipse RCP development.

```mermaid
flowchart TD
    subgraph "Build System"
        MVN["Maven"]
        TYCHO["Eclipse Tycho"]
        POM["portfolio-app/pom.xml\n(Parent POM)"]
        TARGET["portfolio-target-definition\n(Target Platform)"]
    end
    
    subgraph "Build Artifacts"
        BINARY["Binary Artifacts\n(JAR, OSGi Bundles)"]
        PRODUCT_ARTIFACT["Product Artifacts\n(Installers, Packages)"]
    end
    
    subgraph "Platforms"
        WIN["Windows"]
        MAC["macOS"]
        LINUX["Linux"]
    end
    
    MVN --> TYCHO
    POM --> MVN
    TARGET --> TYCHO
    
    TYCHO --> BINARY
    BINARY --> PRODUCT_ARTIFACT
    
    PRODUCT_ARTIFACT --> WIN
    PRODUCT_ARTIFACT --> MAC
    PRODUCT_ARTIFACT --> LINUX
```

Key build system components:
- **Parent POM**: `portfolio-app/pom.xml` defines common configuration
- **Target Platform**: Defines Eclipse dependencies and versions
- **Tycho Plugins**: Build OSGi bundles and Eclipse applications
- **Product Configuration**: `portfolio-product/name.abuchen.portfolio.product` defines the final application

Maven and Tycho handle dependency management, compilation, testing, and packaging for multiple platforms including Windows, macOS, and Linux, with support for both x86_64 and aarch64 architectures.

Sources: [portfolio-app/pom.xml:51-497](), [portfolio-product/pom.xml:21-196](), [portfolio-product/name.abuchen.portfolio.product:1-94]()

## Application Startup Flow

The application startup process follows the Eclipse E4 lifecycle:

```mermaid
sequenceDiagram
    participant Launcher as "Eclipse Launcher"
    participant OSGi as "OSGi Framework"
    participant Bootstrap as "name.abuchen.portfolio.bootstrap"
    participant E4 as "E4 Application Model"
    participant UI as "name.abuchen.portfolio.ui"
    participant Core as "name.abuchen.portfolio"
    
    Launcher->>OSGi: Start OSGi framework
    OSGi->>Bootstrap: Activate bootstrap bundle
    Bootstrap->>E4: Load Application.e4xmi
    E4->>UI: Create main window
    UI->>Core: Initialize client model
    E4->>UI: Show welcome part
```

The application is defined in `Application.e4xmi`, which contains:
- Main window definition
- Menu structure
- Command handlers
- Initial perspectives and parts

The Bootstrap module bridges the Eclipse E4 application model with the Portfolio Performance specific components. It establishes the main application window and initializes key services.

Sources: [name.abuchen.portfolio.bootstrap/Application.e4xmi:1-20](), [name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF:10-29]()

## PDF Import Architecture

The PDF import system is a sophisticated subsystem for extracting financial data from bank statements and other PDF documents.

```mermaid
flowchart TD
    subgraph "PDF Import System"
        PDF["PDF Document"]
        PDFText["Extracted Text"]
        EXTRACTOR["AbstractPDFExtractor"]
        BANK_EXT["Bank-Specific Extractors"]
        ITEMS["Extracted Items"]
        ACTIONS["Import Actions\n(Validation)"]
        CLIENT["Client Model"]
    end
    
    subgraph "Bank Extractors"
        TRADE_REP["TradeRepublicExtractor"]
        DKB["DKBExtractor"]
        ING["INGExtractor"]
        COMDIRECT["ComdirectExtractor"]
        OTHER["..."]
    end
    
    subgraph "Item Types"
        BUY_SELL["BuySellEntry"]
        ACC_TX["AccountTransaction"]
        PORT_TX["PortfolioTransaction"]
        SECURITY["SecurityItem"]
    end
    
    PDF --> PDFText
    PDFText --> EXTRACTOR
    EXTRACTOR --> BANK_EXT
    
    BANK_EXT --> TRADE_REP
    BANK_EXT --> DKB
    BANK_EXT --> ING
    BANK_EXT --> COMDIRECT
    BANK_EXT --> OTHER
    
    BANK_EXT --> ITEMS
    
    ITEMS --> BUY_SELL
    ITEMS --> ACC_TX
    ITEMS --> PORT_TX
    ITEMS --> SECURITY
    
    ITEMS --> ACTIONS
    ACTIONS --> CLIENT
```

The PDF import process involves:
1. Converting PDF to text
2. Using bank-specific extractors to parse the text
3. Extracting financial transactions and securities
4. Validating the extracted items
5. Importing into the client model

The system is extensible with a plugin architecture for supporting different bank formats and document types. The `name.abuchen.portfolio.datatransfer` package contains the core extraction framework, while bank-specific extractors are implemented in the `name.abuchen.portfolio.datatransfer.pdf` package.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java:1-184](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java:1-150](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java:1-197](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java:1-125]()

## Internationalization

Portfolio Performance has robust internationalization support with translations for multiple languages:

```mermaid
flowchart TD
    subgraph "Internationalization Framework"
        MSG["Messages Classes"]
        PROP["Properties Files"]
        E4_TRANS["E4 Translation Service"]
    end
    
    subgraph "Language Support"
        EN["English (Default)"]
        DE["German"]
        ES["Spanish"]
        NL["Dutch"]
        FR["French"]
        IT["Italian"]
        RU["Russian"]
        ZH["Chinese"]
        OTHER_LANG["Other Languages"]
    end
    
    PROP --> EN
    PROP --> DE
    PROP --> ES
    PROP --> NL
    PROP --> FR
    PROP --> IT
    PROP --> RU
    PROP --> ZH
    PROP --> OTHER_LANG
    
    MSG --> PROP
    E4_TRANS --> PROP
```

The application uses standard Java resource bundles for internationalization, with language-specific properties files containing translations. The Eclipse E4 platform's translation service is used to manage localization.

Key internationalization files:
- `bundle.properties` - Default (English) strings
- `bundle_de.properties` - German translations
- `bundle_es.properties` - Spanish translations
- And so on for other supported languages

Sources: [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties:1-100](), [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties:1-93](), [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties:1-87](), [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_nl.properties:1-86](), [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties:1-87]()

## Cross-Platform Support

Portfolio Performance provides native support for multiple operating systems and architectures:

```mermaid
flowchart TD
    subgraph "Cross-Platform Architecture"
        CORE["Core Application\n(Java/OSGi)"]
        UI["SWT UI Layer"]
        OS_BRIDGES["OS-Specific Bridges"]
    end
    
    subgraph "Operating Systems"
        WIN["Windows"]
        MAC["macOS"]
        LINUX["Linux"]
    end
    
    subgraph "CPU Architectures"
        X86_64["x86_64"]
        AARCH64["aarch64 (ARM64)"]
    end
    
    CORE --> UI
    UI --> OS_BRIDGES
    
    OS_BRIDGES --> WIN
    OS_BRIDGES --> MAC
    OS_BRIDGES --> LINUX
    
    WIN --> X86_64
    WIN --> AARCH64
    MAC --> X86_64
    MAC --> AARCH64
    LINUX --> X86_64
    LINUX --> AARCH64
```

The application uses:
- Java for cross-platform compatibility
- SWT (Standard Widget Toolkit) for native UI components
- OS-specific packaging (DMG for macOS, EXE for Windows, etc.)
- Platform-specific integrations where needed

The build system produces packages for Windows, macOS, and Linux on both x86_64 and aarch64 architectures.

Sources: [portfolio-app/pom.xml:101-133](), [portfolio-product/pom.xml:130-196]()

## Summary

Portfolio Performance has a well-structured architecture following modern application design principles:

1. **Modular Design**: Clear separation between core business logic, UI, and application bootstrap
2. **Eclipse RCP Foundation**: Built on the Eclipse E4 platform for rich client applications
3. **Extensible Import System**: Sophisticated PDF processing for financial document import
4. **Cross-Platform**: Support for multiple operating systems and architectures
5. **Internationalized**: Translations for multiple languages

This architecture allows for maintainability, extensibility, and a good user experience across different platforms.

---

