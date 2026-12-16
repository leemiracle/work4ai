<!-- source: DeepWiki mcp.deepwiki.com · repo portfolio-performance/portfolio · page 4 User Interface · fetched 2026-11-12 -->

# User Interface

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
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_cs.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_cs.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_es.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_es.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_fr.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_fr.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_it.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_it.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_nl.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_nl.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pl.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pl.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pt.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pt.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_ru.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_ru.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_sk.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_sk.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java)

</details>



This section documents the user interface architecture and components of Portfolio Performance. The UI system is built on the Eclipse RCP platform and provides views for portfolio management, performance analysis, and data visualization. It also includes dialogs and wizards for importing and exporting data, configuring settings, and managing portfolio components.

For information about the underlying data structures that the UI displays, see [Core Data Model](#3).

## Eclipse E4 Architecture

Portfolio Performance uses the Eclipse E4 (Eclipse 4) application model for its UI architecture. The application structure is defined in the Application.e4xmi file.

```mermaid
graph TD
    App["Application (name.abuchen.portfolio.ui.application)"] --> AppModel["Application Model (Application.e4xmi)"]
    AppModel --> MainWindow["Main Window (name.abuchen.portfolio.ui.window.mainwindow)"]
    MainWindow --> PartStack["Part Stack (name.abuchen.portfolio.ui.partstack.main)"]
    PartStack --> WelcomePart["Welcome Part (name.abuchen.portfolio.ui.part.welcome)"]
    PartStack --> ClientEditorPart["Client Editor Part"]
    PartStack --> ErrorLogPart["Error Log Part (name.abuchen.portfolio.ui.part.errorlog)"]
    App --> UIServices["UI Services"]
    UIServices --> CommandService["Command Service"]
    UIServices --> EventService["Event Service"]
    UIServices --> ContextService["Context Service"]
```

Sources:
- [name.abuchen.portfolio.bootstrap/Application.e4xmi]()

The E4 model defines:
- The main application window
- The part stack containing various views
- Parts for Welcome, Client Editor, and Error Log
- Main menu structure with File, Edit, Online, Window, and Help menus
- Commands, handlers, and bindings for user interactions

## Main UI Components

The main window contains various views organized into tabs that provide different perspectives on portfolio data.

```mermaid
graph TD
    MainWindow["Main Window"] --> PartStack["Part Stack"]
    PartStack --> WelcomePart["Welcome Part"]
    PartStack --> ClientEditor["Client Editor"]
    ClientEditor --> GeneralData["General Data Tab (ClientEditorLabelGeneralData)"]
    ClientEditor --> Holdings["Holdings Tab (ClientEditorLabelHoldings)"]
    ClientEditor --> Performance["Performance Tab (ClientEditorLabelPerformance)"]
    ClientEditor --> Chart["Chart Tab (ClientEditorLabelChart)"]
    ClientEditor --> Reports["Reports Tab (ClientEditorLabelReports)"]
    ClientEditor --> ReturnsVolatility["Returns/Volatility Tab (ClientEditorLabelReturnsVolatility)"]
```

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties:80-87]()
- [name.abuchen.portfolio.bootstrap/Application.e4xmi]()

### Welcome Part

The `WelcomePart` is displayed when the application starts or when no files are open. It provides options to:
- Create a new portfolio file
- Open an existing file
- Access recently used files
- View help resources and samples
- Configure application settings

### Client Editor

The Client Editor is the main interface for viewing and managing portfolio data. It's organized into tabs:

| Tab | Message Key | Description |
|-----|-------------|-------------|
| General Data | ClientEditorLabelGeneralData | Portfolio overview and master data |
| Holdings | ClientEditorLabelHoldings | Current portfolio positions |
| Performance | ClientEditorLabelPerformance | Performance metrics and calculations |
| Chart | ClientEditorLabelChart | Data visualization via charts |
| Reports | ClientEditorLabelReports | Standardized reports and analyses |
| Returns/Volatility | ClientEditorLabelReturnsVolatility | Risk-return analysis |

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties:80-87]()

## Internationalization

Portfolio Performance supports multiple languages through Eclipse's Native Language Support (NLS) system. The `Messages` class provides access to localized strings based on the user's locale.

```mermaid
graph TD
    UIComponent["UI Component"] --> MessageField["Messages.fieldName"]
    MessageField --> NLS["NLS.initializeMessages()"]
    NLS --> LocaleDetection["Locale Detection"]
    LocaleDetection --> MessageProperties["messages_*.properties"]
    MessageProperties --> English["messages.properties (English)"]
    MessageProperties --> German["messages_de.properties (German)"]
    MessageProperties --> French["messages_fr.properties (French)"]
    MessageProperties --> Other["Other languages..."]
```

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java:1-8]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties]()

The application currently supports multiple languages including:

| Language | File |
|----------|------|
| English (default) | messages.properties |
| German | messages_de.properties |
| French | messages_fr.properties |
| Spanish | messages_es.properties |
| Dutch | messages_nl.properties |
| Italian | messages_it.properties |
| Portuguese | messages_pt.properties |
| Russian | messages_ru.properties |
| Czech | messages_cs.properties |
| Slovak | messages_sk.properties |
| Polish | messages_pl.properties |

The `Messages` class is automatically generated with static fields for all UI strings:

```java
public class Messages extends NLS
{
    private static final String BUNDLE_NAME = "name.abuchen.portfolio.ui.messages";
    public static String AboutText;
    public static String AboutTextDeveloped;
    // ... more string fields
    
    static {
        NLS.initializeMessages(BUNDLE_NAME, Messages.class);
    }
}
```

## Table and Column Management

Tables are a fundamental UI component for displaying portfolio data. JFace's `TableViewer` is used extensively throughout the application to display:

- Securities listings
- Account transactions
- Performance metrics
- Holdings
- Import/export data

```mermaid
graph TD
    TableViewer["TableViewer"] --> TableViewerColumn["TableViewerColumn"]
    TableViewerColumn --> ColumnLabelProvider["ColumnLabelProvider"]
    ColumnLabelProvider --> getText["getText()"]
    ColumnLabelProvider --> getImage["getImage()"]
    TableViewer --> ColumnViewerToolTipSupport["ColumnViewerToolTipSupport"]
    TableViewer --> TableColumnLayout["TableColumnLayout"]
    TableColumnLayout --> ColumnPixelData["ColumnPixelData/ColumnWeightData"]
```

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java:15-37]()

Each table column is defined with:
- A unique identifier
- A translatable label (from Messages)
- A tooltip description
- A label provider for rendering content
- Sorting behavior
- Width constraints

The application provides over 100 different column types for different views, with configurable visibility:

| Column Type | Message Key | Description |
|-------------|-------------|-------------|
| Security | ColumnSecurity | Security name |
| ISIN | ColumnISIN | International Securities ID |
| Quote | ColumnQuote | Current price |
| Shares | ColumnShares | Number of shares |
| Market Value | ColumnMarketValue | Current value |
| Purchase Value | ColumnPurchaseValue | Acquisition cost |
| Performance | ColumnAbsolutePerformance | Performance metrics |
| Dividends | ColumnDividendPayment | Dividend information |

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties:90-760]()

## Data Import/Export

One of the key UI features is the ability to import and export data. The application provides specialized wizards for different import sources.

```mermaid
graph LR
    User["User"] --> ImportAction["Import Action"]
    ImportAction --> SelectSource["Select Source (PDF/CSV)"]
    SelectSource --> Extractor["Extractor (Extractor.java)"]
    Extractor --> Items["Extracted Items"]
    Items --> ReviewPage["Review Page (ReviewExtractedItemsPage)"]
    ReviewPage --> Validation["Data Validation"]
    Validation --> ClientModel["Client Model Update"]
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java]()

The import workflow includes:

1. Selection of import type (PDF, CSV, etc.)
2. File selection
3. Data extraction with appropriate extractor
4. Review of extracted items in a wizard page
5. Validation and modification of items
6. Import into the client model

The `ReviewExtractedItemsPage` provides a table to review extracted items with columns for:
- Item type (security, transaction, etc.)
- Date
- Amount
- Security
- Error messages

It allows users to:
- Fix validation errors
- Exclude specific items
- Add missing data
- Match securities to existing database entries

## Chart Components

The application provides rich visualization capabilities through its chart components.

```mermaid
graph TD
    ChartTab["Chart Tab"] --> ChartConfigurator["Chart Configurator"]
    ChartConfigurator --> AddSeries["Add Series (ChartSeriesPickerAddItem)"]
    ChartConfigurator --> AddBenchmark["Add Benchmark (ChartSeriesPickerAddBenchmark)"]
    ChartConfigurator --> StyleOptions["Style Options"]
    StyleOptions --> LineStyle["Line Style (ChartSeriesPickerLineStyle)"]
    StyleOptions --> LineWidth["Line Width (ChartSeriesPickerLineWidth)"]
    StyleOptions --> ShowArea["Show Area (ChartSeriesPickerShowArea)"]
    StyleOptions --> Color["Color (ChartSeriesPickerColor)"]
    ChartConfigurator --> PositionOptions["Position Options"]
    PositionOptions --> BringToFront["Bring to Front (ChartBringToFront)"]
    PositionOptions --> SendToBack["Send to Back (ChartSendToBack)"]
```

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties:59-79]()

The chart system provides:

- Multiple chart types (line, bar, pie, stacked)
- Customizable series
- Benchmark comparisons
- Color and style options
- Layer ordering
- Interactive tooltips
- Zoom and pan capabilities
- Export options

When configuring charts, users can:
- Add and remove data series
- Add benchmark data for comparison
- Modify line styles, widths, and colors
- Show filled areas under lines
- Bring important series to the front
- Sort elements alphabetically

## Dialog and Wizard System

The UI uses JFace's dialog and wizard framework for complex user interactions. Important wizards include:

1. **Import Wizards**: For CSV, PDF, and other data sources
2. **Export Wizards**: For exporting data to various formats
3. **Edit Wizards**: For securities, accounts, and other entities
4. **Configuration Wizards**: For settings and preferences

```mermaid
graph TD
    Wizard["Wizard"] --> WizardPages["Wizard Pages"]
    WizardPages --> Page1["First Page"]
    WizardPages --> Page2["Second Page"]
    WizardPages --> PageN["Additional Pages"]
    Wizard --> WizardDialog["WizardDialog"]
    WizardDialog --> ValidateInput["Input Validation"]
    WizardDialog --> NavigationButtons["Navigation Buttons"]
    NavigationButtons --> Back["Back"]
    NavigationButtons --> Next["Next"]
    NavigationButtons --> Finish["Finish"]
    NavigationButtons --> Cancel["Cancel"]
```

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java]()

Each wizard typically consists of:
- An introduction page explaining the process
- One or more data input/selection pages
- Review and confirmation pages
- Completion summary

The wizards provide validation, error messages, and help text to guide users through complex workflows.

## Menu and Command Structure

The application uses Eclipse's command framework to implement user actions. Commands have:

- A unique ID
- A handler implementation
- Keyboard shortcuts (optional)
- Menu and toolbar placements

Main menu categories include:

| Menu | Description |
|------|-------------|
| File | File operations (new, open, save, import, export) |
| Edit | Editing operations (copy, paste, preferences) |
| Online | Web-based operations (updates, quote feeds) |
| Window | Window management |
| Help | Help resources, about dialog |

Sources:
- [name.abuchen.portfolio.bootstrap/Application.e4xmi]()
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties]()

## Conclusion

The Portfolio Performance UI is built on Eclipse E4 to provide a feature-rich and extensible user interface. Through a combination of views, tables, charts, and wizards, it offers comprehensive portfolio management capabilities while maintaining flexibility and customization options. The internationalization support makes the application accessible to users in multiple languages, and the component-based architecture allows for ongoing enhancement and expansion.

---

