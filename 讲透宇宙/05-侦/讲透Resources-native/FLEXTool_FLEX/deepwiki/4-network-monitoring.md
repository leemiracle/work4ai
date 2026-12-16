<!-- source: DeepWiki mcp.deepwiki.com · repo FLEXTool/FLEX · page 4 Network Monitoring · fetched 2026-11-16 -->

# Network Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Network/FLEXMITMDataSource.h](Classes/Network/FLEXMITMDataSource.h)
- [Classes/Network/FLEXMITMDataSource.m](Classes/Network/FLEXMITMDataSource.m)
- [Classes/Network/FLEXNetworkMITMViewController.h](Classes/Network/FLEXNetworkMITMViewController.h)
- [Classes/Network/FLEXNetworkMITMViewController.m](Classes/Network/FLEXNetworkMITMViewController.m)
- [Classes/Network/FLEXNetworkRecorder.h](Classes/Network/FLEXNetworkRecorder.h)
- [Classes/Network/FLEXNetworkRecorder.m](Classes/Network/FLEXNetworkRecorder.m)
- [Classes/Network/FLEXNetworkTransaction.h](Classes/Network/FLEXNetworkTransaction.h)
- [Classes/Network/FLEXNetworkTransaction.m](Classes/Network/FLEXNetworkTransaction.m)
- [Classes/Network/PonyDebugger/FLEXNetworkObserver.m](Classes/Network/PonyDebugger/FLEXNetworkObserver.m)

</details>



The Network Monitoring system provides comprehensive interception, recording, and visualization of network activity within iOS applications. It captures HTTP/HTTPS requests, WebSocket messages, and Firebase operations, presenting them in a debugging interface for inspection and analysis.

For information about the main UI controller that hosts the network monitoring interface, see [Explorer View Controller](#2.2). For details about the underlying runtime inspection capabilities that enable method swizzling, see [Runtime Utilities](#5.1).

## System Architecture

The Network Monitoring system operates through a layered architecture consisting of interception, data management, and presentation layers:

```mermaid
graph TB
    subgraph "Interception Layer"
        NO["`FLEXNetworkObserver`<br/>Method Swizzling"]
        HOOKS["`Runtime Hooks`<br/>NSURLSession/NSURLConnection/Firebase"]
    end
    
    subgraph "Data Management Layer"
        NR["`FLEXNetworkRecorder`<br/>Transaction Storage"]
        CACHE["`OSCache`<br/>Response Cache"]
        HTTP["`FLEXHTTPTransaction`"]
        WS["`FLEXWebsocketTransaction`"]
        FB["`FLEXFirebaseTransaction`"]
    end
    
    subgraph "Presentation Layer"
        MITM["`FLEXNetworkMITMViewController`<br/>Main Interface"]
        DS["`FLEXMITMDataSource`<br/>Data Source"]
        DETAIL["`FLEXHTTPTransactionDetailController`<br/>Transaction Details"]
    end
    
    subgraph "Configuration Layer"
        SETTINGS["`FLEXNetworkSettingsController`<br/>User Settings"]
        DEFAULTS["`NSUserDefaults+FLEX`<br/>Persistence"]
    end
    
    NO --> HOOKS
    HOOKS --> NR
    NR --> HTTP
    NR --> WS
    NR --> FB
    NR --> CACHE
    
    NR --> DS
    DS --> MITM
    MITM --> DETAIL
    
    SETTINGS --> NO
    SETTINGS --> NR
    SETTINGS --> DEFAULTS
    
    NO --> DEFAULTS
```

**Sources:** [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:18-31](), [Classes/Network/FLEXNetworkRecorder.m:31-41](), [Classes/Network/FLEXNetworkMITMViewController.m:35-46]()

## Core Components

### FLEXNetworkObserver

The `FLEXNetworkObserver` class serves as the central interception mechanism, using runtime method swizzling to hook into various networking APIs. It operates as a singleton and manages the global state of network monitoring.

```mermaid
graph LR
    subgraph "Target APIs"
        NSURL["`NSURLSession`<br/>NSURLConnection"]
        FIREBASE["`Firebase APIs`<br/>FIRDocumentReference<br/>FIRQuery"]
        WS["`WebSocket APIs`<br/>NSURLSessionWebSocketTask"]
    end
    
    subgraph "FLEXNetworkObserver"
        ENABLE["`setEnabled:`<br/>Global Toggle"]
        HOOKS["`setNetworkMonitorHooks`<br/>Swizzling Setup"]
        DELEGATE["`Delegate Method Hooks`<br/>Connection Callbacks"]
    end
    
    ENABLE --> HOOKS
    HOOKS --> NSURL
    HOOKS --> FIREBASE
    HOOKS --> WS
    NSURL --> DELEGATE
    FIREBASE --> DELEGATE
    WS --> DELEGATE
```

Key responsibilities include:
- **Global Enable/Disable**: Controls network monitoring via `setEnabled:` [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:98-112]()
- **Method Swizzling**: Injects hooks into networking delegate methods [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:468-557]()
- **Firebase Integration**: Specifically handles Firebase Firestore operations [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:410-466]()
- **Callback Delegation**: Routes intercepted data to `FLEXNetworkRecorder`

**Sources:** [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:94-140](), [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:402-408]()

### FLEXNetworkRecorder

The `FLEXNetworkRecorder` manages the storage and retrieval of network transactions. It maintains separate collections for different transaction types and provides a caching mechanism for response data.

```mermaid
graph TB
    subgraph "Transaction Storage"
        HTTP_ARRAY["`orderedHTTPTransactions`<br/>NSMutableArray<FLEXHTTPTransaction>"]
        WS_ARRAY["`orderedWSTransactions`<br/>NSMutableArray<FLEXWebsocketTransaction>"]
        FB_ARRAY["`orderedFirebaseTransactions`<br/>NSMutableArray<FLEXFirebaseTransaction>"]
        REQUEST_MAP["`requestIDsToTransactions`<br/>NSMutableDictionary"]
    end
    
    subgraph "Data Management"
        CACHE["`restCache`<br/>OSCache"]
        QUEUE["`queue`<br/>Serial Dispatch Queue"]
        DENYLIST["`hostDenylist`<br/>NSMutableArray"]
    end
    
    HTTP_ARRAY --> REQUEST_MAP
    WS_ARRAY --> REQUEST_MAP
    FB_ARRAY --> REQUEST_MAP
    
    REQUEST_MAP --> QUEUE
    CACHE --> QUEUE
    DENYLIST --> QUEUE
```

Key features:
- **Transaction Collections**: Separate arrays for HTTP, WebSocket, and Firebase transactions [Classes/Network/FLEXNetworkRecorder.m:34-36]()
- **Response Caching**: Configurable cache with memory pressure handling [Classes/Network/FLEXNetworkRecorder.m:47-54]()
- **Thread Safety**: All operations performed on a serial queue [Classes/Network/FLEXNetworkRecorder.m:62-63]()
- **Host Filtering**: Denylist functionality to exclude specific hosts [Classes/Network/FLEXNetworkRecorder.m:60]()

**Sources:** [Classes/Network/FLEXNetworkRecorder.m:31-67](), [Classes/Network/FLEXNetworkRecorder.h:26-44]()

## Network Interception Flow

The network interception process follows a consistent pattern across different networking APIs:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Hook as "Swizzled Method"
    participant Observer as "FLEXNetworkObserver"
    participant Recorder as "FLEXNetworkRecorder"
    participant Original as "Original Method"
    
    App->>Hook: Network API Call
    Hook->>Observer: Extract Request Data
    Observer->>Recorder: Record Transaction Start
    Hook->>Original: Forward to Original Implementation
    Original-->>Hook: Network Response/Error
    Hook->>Observer: Extract Response Data
    Observer->>Recorder: Update Transaction
    Hook-->>App: Return Result
```

### HTTP Request Lifecycle

1. **Request Initiation**: When `NSURLSession` or `NSURLConnection` methods are called, swizzled implementations intercept the call [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:696-763]()

2. **Transaction Creation**: A new `FLEXHTTPTransaction` is created with a unique request ID [Classes/Network/FLEXNetworkRecorder.m:181-205]()

3. **Response Handling**: Delegate callbacks update the transaction with response data, timing information, and completion status [Classes/Network/FLEXNetworkRecorder.m:207-296]()

4. **Data Caching**: Response bodies are cached based on configurable size limits and content type filtering [Classes/Network/FLEXNetworkRecorder.m:249-260]()

**Sources:** [Classes/Network/FLEXNetworkRecorder.m:179-323](), [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:147-172]()

### WebSocket Message Handling

WebSocket messages are captured at both send and receive points:

```mermaid
graph LR
    subgraph "WebSocket Interception"
        SEND["`sendMessage`<br/>Outgoing Hook"]
        RECEIVE["`receiveMessage`<br/>Incoming Hook"]
        COMPLETION["`sendCompletion`<br/>Result Hook"]
    end
    
    subgraph "Transaction Creation"
        OUT_TX["`FLEXWebsocketTransaction`<br/>Outgoing"]
        IN_TX["`FLEXWebsocketTransaction`<br/>Incoming"]
    end
    
    SEND --> OUT_TX
    RECEIVE --> IN_TX
    COMPLETION --> OUT_TX
```

**Sources:** [Classes/Network/FLEXNetworkRecorder.m:325-359](), [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:548-556]()

## Transaction Data Models

The system uses a hierarchy of transaction classes to represent different types of network activity:

```mermaid
classDiagram
    class FLEXNetworkTransaction {
        +NSDate startTime
        +FLEXNetworkTransactionState state
        +NSError error
        +int64_t receivedDataLength
        +UIImage thumbnail
        +matchesQuery(NSString) bool
    }
    
    class FLEXURLTransaction {
        +NSURLRequest request
        +NSArray details
        +NSString copyString
    }
    
    class FLEXHTTPTransaction {
        +NSString requestID
        +NSURLResponse response
        +NSTimeInterval latency
        +NSTimeInterval duration
        +NSData cachedRequestBody
    }
    
    class FLEXWebsocketTransaction {
        +NSURLSessionWebSocketMessage message
        +FLEXWebsocketMessageDirection direction
        +int64_t dataLength
    }
    
    class FLEXFirebaseTransaction {
        +FLEXFIRRequestType requestType
        +id initiator
        +NSArray documents
        +NSString path
    }
    
    FLEXNetworkTransaction <|-- FLEXURLTransaction
    FLEXNetworkTransaction <|-- FLEXFirebaseTransaction
    FLEXURLTransaction <|-- FLEXHTTPTransaction
    FLEXURLTransaction <|-- FLEXWebsocketTransaction
```

Each transaction type provides specialized properties and display logic:

- **FLEXHTTPTransaction**: Includes timing data, response caching, and HTTP-specific details [Classes/Network/FLEXNetworkTransaction.h:82-96]()
- **FLEXWebsocketTransaction**: Tracks message direction and data length [Classes/Network/FLEXNetworkTransaction.h:99-116]()
- **FLEXFirebaseTransaction**: Handles Firebase-specific operations and document data [Classes/Network/FLEXNetworkTransaction.h:144-178]()

**Sources:** [Classes/Network/FLEXNetworkTransaction.h:26-67](), [Classes/Network/FLEXNetworkTransaction.m:14-70]()

## User Interface Components

### FLEXNetworkMITMViewController

The main interface provides a tabbed view for different transaction types with search and filtering capabilities:

```mermaid
graph TB
    subgraph "UI Components"
        SEARCH["`UISearchController`<br/>Search & Filter"]
        SCOPE["`Scope Bar`<br/>REST/WebSocket/Firebase"]
        TABLE["`UITableView`<br/>Transaction List"]
        TOOLBAR["`Toolbar`<br/>Settings & Clear"]
    end
    
    subgraph "Data Sources"
        HTTP_DS["`HTTPDataSource`<br/>FLEXMITMDataSource"]
        WS_DS["`websocketDataSource`<br/>FLEXMITMDataSource"]
        FB_DS["`firebaseDataSource`<br/>FLEXMITMDataSource"]
    end
    
    SCOPE --> HTTP_DS
    SCOPE --> WS_DS
    SCOPE --> FB_DS
    
    HTTP_DS --> TABLE
    WS_DS --> TABLE
    FB_DS --> TABLE
    
    SEARCH --> HTTP_DS
    SEARCH --> WS_DS
    SEARCH --> FB_DS
```

Key features:
- **Multi-Mode Display**: Supports REST, WebSocket, and Firebase transaction types [Classes/Network/FLEXNetworkMITMViewController.m:29-33]()
- **Real-time Updates**: Automatically refreshes as new transactions are recorded [Classes/Network/FLEXNetworkMITMViewController.m:356-426]()
- **Search and Filtering**: Full-text search across transaction data [Classes/Network/FLEXNetworkMITMViewController.m:610-620]()
- **Context Actions**: Copy URLs and host exclusion via context menus [Classes/Network/FLEXNetworkMITMViewController.m:548-590]()

**Sources:** [Classes/Network/FLEXNetworkMITMViewController.m:57-110](), [Classes/Network/FLEXNetworkMITMViewController.m:261-282]()

### FLEXMITMDataSource

The `FLEXMITMDataSource` manages data presentation for the table view, including filtering and background processing:

```mermaid
graph LR
    subgraph "Data Provider"
        PROVIDER["`dataProvider`<br/>Block returning transactions"]
    end
    
    subgraph "Data Processing"
        ALL["`allTransactions`<br/>Complete Dataset"]
        FILTERED["`filteredTransactions`<br/>Search Results"]
        BYTES["`bytesReceived`<br/>Computed Totals"]
    end
    
    subgraph "Background Processing"
        BG_QUEUE["`Background Queue`<br/>Filter Processing"]
        MAIN_QUEUE["`Main Queue`<br/>UI Updates"]
    end
    
    PROVIDER --> ALL
    ALL --> BG_QUEUE
    BG_QUEUE --> FILTERED
    FILTERED --> MAIN_QUEUE
    FILTERED --> BYTES
```

**Sources:** [Classes/Network/FLEXMITMDataSource.h:12-31](), [Classes/Network/FLEXMITMDataSource.m:36-60]()

## Configuration and Settings

Network monitoring behavior can be configured through `FLEXNetworkSettingsController` and persisted via `NSUserDefaults+FLEX` extensions:

- **Global Enable/Disable**: Toggle network monitoring on/off [Classes/Network/PonyDebugger/FLEXNetworkObserver.m:98-116]()
- **Response Cache Limits**: Configure maximum cache size for response data [Classes/Network/FLEXNetworkRecorder.m:81-91]()
- **Host Filtering**: Exclude specific hosts from monitoring [Classes/Network/FLEXNetworkRecorder.m:158-177]()
- **Media Response Caching**: Control caching of image/video/audio responses [Classes/Network/FLEXNetworkRecorder.h:34-36]()

**Sources:** [Classes/Network/FLEXNetworkRecorder.h:31-44](), [Classes/Network/FLEXNetworkMITMViewController.m:150-160]()

---

