<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorboard · page 8 Legacy Components · fetched 2026-11-28 -->

# Legacy Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/components/tf_globals/globals.ts](tensorboard/components/tf_globals/globals.ts)
- [tensorboard/components/tf_paginated_view/paginatedViewStore.ts](tensorboard/components/tf_paginated_view/paginatedViewStore.ts)
- [tensorboard/components/tf_storage/listeners.ts](tensorboard/components/tf_storage/listeners.ts)
- [tensorboard/components/tf_storage/storage.ts](tensorboard/components/tf_storage/storage.ts)
- [tensorboard/components/tf_storage/storage_utils.ts](tensorboard/components/tf_storage/storage_utils.ts)

</details>



## Purpose and Scope

This document covers TensorBoard's legacy Polymer-based components and the supporting infrastructure that enables them to function alongside the modern Angular application. The legacy components primarily use the `tf_storage` system for state management and URI synchronization, which differs significantly from the NgRx-based state management used in the modern Angular frontend.

For information about the modern Angular frontend architecture, see [Web Frontend Architecture](#5). For details about the transition from Polymer to Angular, see [Angular App Structure](#5.1).

## Overview of Legacy Components

TensorBoard's legacy components are built using the Polymer framework and rely heavily on the `tf_storage` system for state persistence and URL synchronization. These components were the original frontend implementation before the migration to Angular began.

The legacy system provides:
- URL hash-based state persistence
- Local storage integration
- Property binding for Polymer components
- Cross-tab synchronization
- Backwards compatibility with existing URLs

```mermaid
graph TB
    subgraph "Legacy Polymer System"
        PolymerComponents["Polymer Components"]
        tf_storage["tf_storage System"]
        URIStorage["URI Storage"]
        LocalStorage["Local Storage"]
        Disambiguator["Component Disambiguator"]
    end
    
    subgraph "Modern Angular System"
        AngularComponents["Angular Components"]
        NgRxStore["NgRx Store"]
        RouterState["Router State"]
    end
    
    subgraph "Shared Infrastructure"
        URLHash["URL Hash"]
        BrowserStorage["Browser Storage"]
        tf_globals["tf_globals"]
    end
    
    PolymerComponents --> tf_storage
    tf_storage --> URIStorage
    tf_storage --> LocalStorage
    tf_storage --> Disambiguator
    
    URIStorage --> URLHash
    LocalStorage --> BrowserStorage
    tf_storage --> tf_globals
    
    AngularComponents --> NgRxStore
    NgRxStore --> RouterState
    RouterState --> URLHash
    
    tf_globals --> URLHash
    tf_globals --> BrowserStorage
```

Sources: [tensorboard/components/tf_storage/storage.ts:1-265](), [tensorboard/components/tf_globals/globals.ts:1-38]()

## tf_storage System Architecture

The `tf_storage` system provides a unified interface for Polymer components to store and retrieve state from both URL hash parameters and browser local storage. It implements type-safe bindings for different data types and manages the synchronization between components and persistent storage.

### Core Storage Interface

The storage system provides bindings for multiple data types through the `makeBindings` function:

| Data Type | Get Function | Set Function | Conversion |
|-----------|-------------|-------------|------------|
| String | `getString` | `setString` | Identity |
| Boolean | `getBoolean` | `setBoolean` | `"true"/"false"` parsing |
| Number | `getNumber` | `setNumber` | Numeric conversion |
| Object | `getObject` | `setObject` | Base64 encoded JSON |

Each binding type supports:
- Default values
- Local storage vs. URL hash storage
- Automatic Polymer property synchronization
- Change observers and initializers

```mermaid
graph TB
    subgraph "Storage Bindings"
        makeBindings["makeBindings<T>"]
        StringBinding["String Binding"]
        BooleanBinding["Boolean Binding"]
        NumberBinding["Number Binding"]
        ObjectBinding["Object Binding"]
    end
    
    subgraph "Storage Operations"
        get["get(key, options)"]
        set["set(key, value, options)"]
        getInitializer["getInitializer(key, options)"]
        getObserver["getObserver(key, options)"]
    end
    
    subgraph "Storage Targets"
        URLHash["URL Hash State"]
        LocalStorage["Browser LocalStorage"]
        ComponentProperty["Polymer Property"]
    end
    
    subgraph "Event System"
        HashListeners["Hash Change Listeners"]
        StorageListeners["Storage Change Listeners"]
        PropertyObservers["Property Change Observers"]
    end
    
    makeBindings --> StringBinding
    makeBindings --> BooleanBinding
    makeBindings --> NumberBinding
    makeBindings --> ObjectBinding
    
    StringBinding --> get
    StringBinding --> set
    StringBinding --> getInitializer
    StringBinding --> getObserver
    
    get --> URLHash
    get --> LocalStorage
    set --> URLHash
    set --> LocalStorage
    
    getInitializer --> ComponentProperty
    getObserver --> ComponentProperty
    
    getInitializer --> HashListeners
    getInitializer --> StorageListeners
    getObserver --> PropertyObservers
```

Sources: [tensorboard/components/tf_storage/storage.ts:106-208](), [tensorboard/components/tf_storage/storage.ts:54-93]()

## URI State Management

The URI state management system handles the conversion between URL hash components and structured data, providing backwards compatibility and support for tab-based navigation.

### Component-Dictionary Conversion

The system converts between URI components (like `"events&runPrefix=train*"`) and dictionary representations:

```mermaid
graph LR
    subgraph "URI Component Processing"
        URIComponent["URI Component<br/>e.g., 'events&runPrefix=train*'"]
        componentToDict["componentToDict()"]
        StringDict["StringDict<br/>{__tab__: 'events', runPrefix: 'train*'}"]
        dictToComponent["dictToComponent()"]
    end
    
    subgraph "Storage Operations"
        readComponent["readComponent()"]
        writeComponent["writeComponent()"]
        URLHash["window.location.hash"]
        FakeHash["getFakeHash()"]
    end
    
    subgraph "Global State"
        useHash["useHash()"]
        tf_globals["tf_globals"]
    end
    
    URIComponent --> componentToDict
    componentToDict --> StringDict
    StringDict --> dictToComponent
    dictToComponent --> URIComponent
    
    readComponent --> URLHash
    readComponent --> FakeHash
    useHash --> readComponent
    tf_globals --> useHash
    
    writeComponent --> URLHash
    writeComponent --> FakeHash
```

Sources: [tensorboard/components/tf_storage/storage_utils.ts:43-112](), [tensorboard/components/tf_storage/storage_utils.ts:17-37]()

### TAB_KEY and Backwards Compatibility

The system maintains backwards compatibility with legacy URL schemes using the `TAB_KEY` constant:

- `TAB_KEY = '__tab__'` represents the active tab
- URI components like `#scalars` are converted to `{__tab__: 'scalars'}`
- The tab name is prepended to the URI component for compatibility

Sources: [tensorboard/components/tf_storage/storage_utils.ts:22](), [tensorboard/components/tf_storage/storage_utils.ts:62-64]()

## Polymer Component Integration

The storage system integrates with Polymer components through property bindings that automatically synchronize component state with persistent storage.

### Component Disambiguator System

To support multiple instances of the same component type, the system uses a disambiguator mechanism:

```mermaid
graph TB
    subgraph "Component Instances"
        Component1["Component Instance 1<br/>disambiguator='0'"]
        Component2["Component Instance 2<br/>disambiguator='1'"]
        Component3["Component Instance 3<br/>disambiguator='dashboard'"]
    end
    
    subgraph "Storage Keys"
        StorageKey1["Storage Key: '0.propertyName'"]
        StorageKey2["Storage Key: '1.propertyName'"]
        StorageKey3["Storage Key: 'dashboard.propertyName'"]
    end
    
    subgraph "URI Storage"
        URIStorage["URI Storage System"]
        getURIStorageName["getURIStorageName()"]
        DISAMBIGUATOR["DISAMBIGUATOR constant"]
    end
    
    Component1 --> StorageKey1
    Component2 --> StorageKey2
    Component3 --> StorageKey3
    
    StorageKey1 --> URIStorage
    StorageKey2 --> URIStorage
    StorageKey3 --> URIStorage
    
    getURIStorageName --> DISAMBIGUATOR
    DISAMBIGUATOR --> URIStorage
```

Sources: [tensorboard/components/tf_storage/storage.ts:52](), [tensorboard/components/tf_storage/storage.ts:254-264]()

### Property Binding Lifecycle

The storage system provides initializers and observers for Polymer properties:

1. **Initializers**: Set up property values from storage when component loads
2. **Observers**: Update storage when property values change
3. **Listeners**: React to storage changes from other components/tabs

```mermaid
graph TB
    subgraph "Component Lifecycle"
        ComponentInit["Component Initialization"]
        PropertyInit["Property Initialization"]
        PropertyChange["Property Change"]
        ComponentDestroy["Component Destruction"]
    end
    
    subgraph "Storage Binding"
        getInitializer["getInitializer()"]
        getObserver["getObserver()"]
        disposeBinding["disposeBinding()"]
    end
    
    subgraph "Event Management"
        addHashListener["addHashListener()"]
        addStorageListener["addStorageListener()"]
        removeListeners["removeListeners()"]
    end
    
    subgraph "Storage Updates"
        setComponentValue["setComponentValue()"]
        StorageChange["Storage Change"]
        PropertyUpdate["Property Update"]
    end
    
    ComponentInit --> getInitializer
    getInitializer --> PropertyInit
    getInitializer --> addHashListener
    getInitializer --> addStorageListener
    
    PropertyChange --> getObserver
    getObserver --> StorageChange
    
    StorageChange --> setComponentValue
    setComponentValue --> PropertyUpdate
    
    ComponentDestroy --> disposeBinding
    disposeBinding --> removeListeners
```

Sources: [tensorboard/components/tf_storage/storage.ts:147-189](), [tensorboard/components/tf_storage/storage.ts:190-207]()

## Event System and Cross-Tab Synchronization

The event system manages synchronization between components and across browser tabs using hash change and storage events.

### Event Listener Management

```mermaid
graph TB
    subgraph "Event Sources"
        HashChange["window.hashchange"]
        StorageEvent["window.storage"]
        ManualFire["fireStorageChanged()"]
    end
    
    subgraph "Listener Management"
        ListenKey["ListenKey Class"]
        hashListeners["hashListeners Set"]
        storageListeners["storageListeners Set"]
    end
    
    subgraph "Registration Functions"
        addHashListener["addHashListener()"]
        addStorageListener["addStorageListener()"]
        removeHashListenerByKey["removeHashListenerByKey()"]
        removeStorageListenerByKey["removeStorageListenerByKey()"]
    end
    
    subgraph "Component Updates"
        ComponentCallbacks["Component Callbacks"]
        PropertyUpdates["Property Updates"]
    end
    
    HashChange --> hashListeners
    StorageEvent --> storageListeners
    ManualFire --> storageListeners
    
    addHashListener --> ListenKey
    addStorageListener --> ListenKey
    ListenKey --> hashListeners
    ListenKey --> storageListeners
    
    hashListeners --> ComponentCallbacks
    storageListeners --> ComponentCallbacks
    ComponentCallbacks --> PropertyUpdates
    
    removeHashListenerByKey --> hashListeners
    removeStorageListenerByKey --> storageListeners
```

Sources: [tensorboard/components/tf_storage/listeners.ts:15-49](), [tensorboard/components/tf_storage/listeners.ts:23-30]()

## Legacy URL Compatibility and Migration

The system includes migration support for legacy URL schemes, particularly for the What-If Tool (WIT) plugin integration.

### WIT URL Compatibility

The `migrateLegacyURLScheme` function handles migration from old WIT URL parameters to the new plugin-based scheme:

```mermaid
graph TB
    subgraph "Legacy URL Scheme"
        LegacyParams["Legacy WIT Parameters<br/>examplesPath, hideModelPane2, etc."]
        LegacyURL["Legacy URL Format"]
    end
    
    subgraph "Migration Process"
        migrateLegacyURLScheme["migrateLegacyURLScheme()"]
        witUrlCompatibilitySet["witUrlCompatibilitySet"]
        TabCheck["Check __tab__ === 'whatif'"]
    end
    
    subgraph "New URL Scheme"
        NewParams["New Plugin Parameters<br/>p.whatif.examplesPath, etc."]
        NewURL["New URL Format"]
    end
    
    subgraph "Parameter Mapping"
        ParamList["Parameter List:<br/>• examplesPath<br/>• hideModelPane2<br/>• modelName1<br/>• modelName2<br/>• inferenceAddress1<br/>• maxExamples<br/>• etc."]
    end
    
    LegacyURL --> migrateLegacyURLScheme
    migrateLegacyURLScheme --> witUrlCompatibilitySet
    migrateLegacyURLScheme --> TabCheck
    
    witUrlCompatibilitySet --> ParamList
    TabCheck --> NewParams
    NewParams --> NewURL
    
    LegacyParams --> ParamList
```

Sources: [tensorboard/components/tf_storage/storage.ts:209-253](), [tensorboard/components/tf_storage/storage.ts:220-241]()

## Transition Strategy to Angular

The legacy components coexist with the modern Angular application through a hybrid approach that maintains the `tf_storage` system while gradually migrating functionality to NgRx-based state management.

### Coexistence Architecture

The legacy and modern systems share certain global state mechanisms while maintaining separate component architectures:

```mermaid
graph TB
    subgraph "Legacy System"
        PolymerComponents["Polymer Components"]
        tf_storage["tf_storage System"]
        URIStorage["URI Storage"]
        PropertyBindings["Property Bindings"]
    end
    
    subgraph "Modern System"
        AngularComponents["Angular Components"]
        NgRxStore["NgRx Store"]
        RouterState["Router State"]
        Effects["NgRx Effects"]
    end
    
    subgraph "Shared Infrastructure"
        URLHash["URL Hash State"]
        tf_globals["tf_globals System"]
        BrowserStorage["Browser Storage"]
        EventListeners["Event Listeners"]
    end
    
    subgraph "Migration Path"
        StateSync["State Synchronization"]
        GradualMigration["Gradual Component Migration"]
        CompatibilityLayer["Compatibility Layer"]
    end
    
    PolymerComponents --> tf_storage
    tf_storage --> URIStorage
    tf_storage --> PropertyBindings
    
    AngularComponents --> NgRxStore
    NgRxStore --> RouterState
    RouterState --> Effects
    
    URIStorage --> URLHash
    RouterState --> URLHash
    tf_storage --> tf_globals
    NgRxStore --> tf_globals
    
    URLHash --> EventListeners
    EventListeners --> StateSync
    StateSync --> GradualMigration
    GradualMigration --> CompatibilityLayer
```

Sources: [tensorboard/components/tf_storage/storage.ts:1-265](), [tensorboard/components/tf_globals/globals.ts:16-27]()

The legacy components system provides a foundation for gradual migration to the modern Angular architecture while maintaining backwards compatibility and existing functionality. The `tf_storage` system continues to operate alongside NgRx state management, allowing for incremental modernization of the TensorBoard frontend.