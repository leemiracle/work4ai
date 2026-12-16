<!-- source: DeepWiki mcp.deepwiki.com · repo YiiGuxing/TranslationPlugin · page 4 WordBook System · fetched 2026-11-19 -->

# WordBook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt)

</details>



The WordBook System provides a centralized storage and management functionality for saving, organizing, and retrieving translations within the Translation Plugin. It allows users to bookmark important translations, organize them with tags, view details, and manage their collection via a dedicated tool window.

For information about the overall translation process, see [Translation System](#2).

## System Overview

The WordBook System consists of several core components that handle data persistence, user interface, and integration with the translation engine. It relies on an SQLite-backed service for storage and a message bus for event propagation.

```mermaid
flowchart TD
    subgraph "WordBook System (Code Entities)"
        WBS["WordBookService"]
        WBV["WordBookView"]
        WBI["WordBookItem"]
        WBL["WordBookListener (Topic)"]
        WBTWF["WordBookToolWindowFactoryImpl"]
        
        WBS --> WBI
        WBV --> WBS
        WBS -- "syncPublisher" --> WBL
        WBV -- "subscribe" --> WBL
        WBTWF --> WBV
    end
    
    subgraph "External Components"
        TS["TranslateService"]
        TUM["TranslationUIManager"]
        Settings["Settings"]
    end
    
    TS -- "getWordId / canAddToWordbook" --> WBS
    TUM -- "showWordOfTheDayDialog" --> WBV
    Settings -- "wordbookStoragePath" --> WBS
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:42-57](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:34-54](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:112-121](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt:29-33]()

## WordBook Service Architecture

The `WordBookService` is an application-level service responsible for managing the persistence and retrieval of saved translations. It manages the lifecycle of the SQLite driver and database connection.

For details, see [WordBook Service](#4.1).

### State Management
The service maintains an `observableState` to track initialization status, ensuring that database operations only occur when the service is in the `RUNNING` state.

```mermaid
stateDiagram-v2
    [*] --> UNINITIALIZED: Default
    UNINITIALIZED --> INITIALIZING: asyncInitialize()
    INITIALIZING --> RUNNING: createRunner() success
    INITIALIZING --> NO_DRIVER: findDriverClassLoader() fails
    INITIALIZING --> INITIALIZATION_ERROR: SQLException / IO Error
    NO_DRIVER --> INITIALIZING: downloadDriverAndInitService()
    INITIALIZATION_ERROR --> INITIALIZING: retry
    RUNNING --> RUNNING: onStoragePathChanged()
```
Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:56-82](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:148-169]()

### Persistence Layer
The service uses `QueryRunner` from Apache Commons DBUtils to interact with an SQLite database. It handles table creation, indexing, and data migration. The default storage location is managed by `TranslationStorages.DATA_DIRECTORY`, but can be customized via plugin settings.

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:171-185](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:187-195]()

## WordBook UI System

The UI system provides multiple entry points for interacting with saved words, including a tool window, detail dialogs, and a "Word of the Day" feature.

For details, see [WordBook UI](#4.2).

### Components and Windows
*   **WordBookView**: A singleton that manages the tool window state and coordinates data between the service and UI components [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:34-54]().
*   **WordBookWindowComponent**: The main UI container for the tool window, supporting loading states and error handling [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookWindowComponent.kt]().
*   **WordDetailsDialog**: Allows editing word metadata such as phonetics, explanations, and tags [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:36-62]().
*   **WordOfTheDayDialog**: A non-modal dialog that cycles through a list of saved words to aid memorization [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:27-54]().

### UI Association Diagram

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        W1["Word List"]
        W2["Word Details"]
        W3["Memorization Card"]
    end

    subgraph "Code Entity Space"
        C1["WordBookWindowComponent"]
        C2["WordDetailsDialog"]
        C3["WordOfTheDayDialog"]
        C4["WordBookView"]
    end

    W1 <--> C1
    W2 <--> C2
    W3 <--> C3
    C4 -- "setup()" --> C1
    C4 -- "openWordDetails()" --> C2
    C4 -- "showWordOfTheDay()" --> C3
```
Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:55-121](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:147-180](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:101-110]()

## Integration with Translation System

The WordBook system integrates deeply with `TranslateService` to provide seamless bookmarking.

*   **Favorite Status**: When a translation is performed, `TranslateService` queries `WordBookService` to check if the word already exists in the database [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:112-121]().
*   **Cache Synchronization**: `TranslateService` listens to `WordBookListener.TOPIC`. When words are added or removed, it updates the memory cache snapshot to reflect the current "favorite" status in the UI [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:180-205]().
*   **Data Conversion**: The `Translation` object can be converted to a `WordBookItem` using the `toWordBookItem()` extension, which aggregates the main translation and dictionary explanations [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt:41-62]().

## Import and Export

The system supports importing and exporting word collections in multiple formats (JSON, XML, TXT). This is handled by the `WordBookView` gear actions which delegate to specialized exporter implementations.

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:63-69](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:132-147]()

---

