<!-- source: DeepWiki mcp.deepwiki.com · repo FLEXTool/FLEX · page 7 Core Utilities · fetched 2026-11-16 -->

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/Utility/FLEXUtility.h](Classes/Utility/FLEXUtility.h)
- [Classes/Utility/FLEXUtility.m](Classes/Utility/FLEXUtility.m)

</details>



This document covers the essential utility functions and helper classes that provide common operations used throughout the FLEX framework. These utilities handle low-level operations such as UI inspection, data formatting, network processing, and runtime manipulation that form the foundation for FLEX's debugging capabilities.

For runtime introspection and object examination utilities, see [Runtime Utilities](#5.1). For persistent configuration management, see [Configuration and Settings](#7.2).

## FLEXUtility Class Overview

The `FLEXUtility` class serves as the central collection of utility methods used across FLEX components. It provides static methods organized into several functional categories:

```mermaid
graph TB
    subgraph "FLEXUtility Categories"
        WM["Window Management<br/>appKeyWindow, activeScene"]
        VI["View Inspection<br/>descriptionForView, previewImageForView"]
        DF["Data Formatting<br/>stringForCGRect, prettyJSONStringFromData"]
        NU["Network Utilities<br/>statusCodeStringFromURLResponse"]
        RU["Runtime Utilities<br/>swizzledSelectorForSelector"]
        DU["Drawing Utilities<br/>circularImageWithColor"]
    end
    
    subgraph "FLEX Components Using Utilities"
        NM["Network Monitoring"]
        OE["Object Exploration"]  
        VH["View Hierarchy"]
        GSE["Global State Explorers"]
    end
    
    WM --> VH
    VI --> OE
    VI --> VH
    DF --> OE
    DF --> GSE
    NU --> NM
    RU --> NM
    RU --> OE
    DU --> VH
```

Sources: [Classes/Utility/FLEXUtility.h:20-63](), [Classes/Utility/FLEXUtility.m:35-533]()

## Window and UI Management Utilities

These utilities handle window hierarchy navigation and UI controller discovery, essential for FLEX's overlay interface management.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `appKeyWindow` | Gets the application's key window, excluding FLEXWindow | `UIWindow *` |
| `activeScene` | Finds the active UIWindowScene (iOS 13+) | `UIWindowScene *` |
| `allWindows` | Returns all application windows using private API | `NSArray<UIWindow *> *` |
| `topViewControllerInWindow:` | Finds the topmost view controller in a window | `UIViewController *` |

```mermaid
graph TD
    FU["FLEXUtility"]
    AKW["appKeyWindow"]
    AS["activeScene"] 
    AW["allWindows"]
    TVCW["topViewControllerInWindow:"]
    
    FU --> AKW
    FU --> AS
    FU --> AW
    FU --> TVCW
    
    AKW --> FW["FLEXWindow<br/>previousKeyWindow"]
    AS --> USS["UIApplication<br/>connectedScenes"]
    AW --> PWA["Private API<br/>allWindowsIncludingInternalWindows:onlyVisibleWindows:"]
    TVCW --> PVC["presentedViewController<br/>traversal"]
```

The `appKeyWindow` method implements special logic to handle `FLEXWindow` instances by returning their `previousKeyWindow` property, ensuring FLEX's overlay doesn't interfere with window detection.

Sources: [Classes/Utility/FLEXUtility.m:37-76](), [Classes/Utility/FLEXUtility.m:421-443]()

## View Inspection and Description Utilities

These methods provide detailed information about views and view controllers, supporting FLEX's view hierarchy exploration features.

```mermaid
graph LR
    subgraph "View Description Pipeline"
        V["UIView"] --> DFV["descriptionForView:includingFrame:"]
        DFV --> VCD["viewControllerForView:"]
        DFV --> AX["Accessibility Info"]
        DFV --> FR["Frame String"]
    end
    
    subgraph "Image Generation"
        V2["UIView/CALayer"] --> PIV["previewImageForView:"]
        V2 --> PIL["previewImageForLayer:"]
        PIV --> CTX["Graphics Context"]
        PIL --> RC["renderInContext:"]
    end
    
    subgraph "String Formatting"
        CGR["CGRect"] --> SFCR["stringForCGRect:"]
        PTR["void*"] --> PTS["pointerToString:"]
        OBJ["id"] --> AOO["addressOfObject:"]
    end
```

Key view inspection methods:

- `descriptionForView:includingFrame:` - Creates comprehensive view descriptions including class, view controller, frame, and accessibility information
- `viewControllerForView:` - Uses private `_viewDelegate` property to find associated view controller
- `viewControllerForAncestralView:` - Uses private `_viewControllerForAncestor` method for hierarchical lookup
- `previewImageForView:` / `previewImageForLayer:` - Generate preview images using graphics contexts

Sources: [Classes/Utility/FLEXUtility.m:91-163](), [Classes/Utility/FLEXUtility.h:32-43]()

## Data Formatting and Processing Utilities

These utilities handle various data formatting tasks, from basic type conversion to complex data processing.

| Category | Methods | Purpose |
|----------|---------|---------|
| **String Formatting** | `stringForCGRect:`, `pointerToString:`, `addressOfObject:` | Convert objects to string representations |
| **HTML Processing** | `stringByEscapingHTMLEntitiesInString:` | Escape HTML entities for display |
| **JSON Processing** | `prettyJSONStringFromData:`, `isValidJSONData:` | Format and validate JSON data |
| **Image Processing** | `thumbnailedImageWithMaxPixelDimension:fromImageData:` | Generate thumbnails from image data |
| **Compression** | `inflatedDataFromCompressedData:` | Decompress gzip/deflate data |

The JSON formatting implementation handles pretty-printing with forward slash unescaping:

```mermaid
graph TD
    JD["JSON Data"] --> JSS["NSJSONSerialization"]
    JSS --> JO["JSON Object"]
    JO --> VJO{"Valid JSON?"}
    VJO -->|Yes| PP["Pretty Print"]
    VJO -->|No| UTF8["UTF8 String"]
    PP --> US["Unescape Slashes"]
    US --> FS["Final String"]
    UTF8 --> FS
```

Sources: [Classes/Utility/FLEXUtility.m:214-414](), [Classes/Utility/FLEXUtility.h:42-54]()

## Network Utilities

Specialized utilities for processing network requests and responses, supporting FLEX's network monitoring features.

```mermaid
graph TB
    subgraph "Network Response Processing"
        UR["NSURLResponse"] --> SCR["statusCodeStringFromURLResponse:"]
        UR --> ESC["isErrorStatusCodeFromURLResponse:"]
        SCR --> HSR["NSHTTPURLResponse"]
        ESC --> SC["statusCode >= 400"]
    end
    
    subgraph "Request Processing"  
        REQ["NSURLRequest"] --> HCE["hasCompressedContentEncoding:"]
        REQ --> QS["Query String"]
        QS --> IFQS["itemsFromQueryString:"]
        IFQS --> QI["NSURLQueryItem[]"]
    end
    
    subgraph "Duration Formatting"
        TI["NSTimeInterval"] --> SRD["stringFromRequestDuration:"]
        SRD --> MS["< 1s: Xms"]
        SRD --> SEC1["< 10s: X.XXs"] 
        SRD --> SEC2[">= 10s: X.Xs"]
    end
```

Key network processing features:
- Duration formatting with appropriate precision based on time ranges
- Status code formatting with localized descriptions  
- Query string parsing into `NSURLQueryItem` arrays
- Compression detection for gzip/deflate content

Sources: [Classes/Utility/FLEXUtility.m:295-419](), [Classes/Utility/FLEXUtility.h:47-54]()

## Runtime and Swizzling Utilities

Advanced utilities for runtime manipulation and method swizzling, enabling FLEX's dynamic inspection capabilities.

```mermaid
graph TD
    subgraph "Method Swizzling Pipeline"
        OS["Original Selector"] --> SSS["swizzledSelectorForSelector:"]
        SSS --> RS["Random Swizzled Selector"]
        OS --> RIKS["replaceImplementationOfKnownSelector:onClass:withBlock:swizzledSelector:"]
        RIKS --> IMP["imp_implementationWithBlock"]
        IMP --> ME["method_exchangeImplementations"]
    end
    
    subgraph "Method Introspection"
        CLS["Class"] --> SEL["Selector"]
        SEL --> IRBDNIS["instanceRespondsButDoesNotImplementSelector:class:"]
        IRBDNIS --> CML["class_copyMethodList"]
        CML --> MN["method_getName"]
    end
    
    subgraph "Complex Swizzling"
        RIS["replaceImplementationOfSelector:withSelector:forClass:withMethodDescription:implementationBlock:undefinedBlock:"]
        RIS --> IB["implementationBlock"]
        RIS --> UB["undefinedBlock"]
        RIS --> OM["oldMethod exists?"]
        OM -->|Yes| EX["Exchange implementations"]
        OM -->|No| ADD["Add method"]
    end
```

The swizzling utilities provide:
- **Safe swizzling**: Check method existence before swizzling
- **Unique selector generation**: Use random numbers to avoid conflicts
- **Flexible implementation**: Support both known and unknown methods
- **Block-based implementations**: Convert blocks to method implementations

Sources: [Classes/Utility/FLEXUtility.m:453-533](), [Classes/Utility/FLEXUtility.h:56-62]()

## Constructor Control Mechanism

FLEX provides a global mechanism to control whether its constructors should run, allowing applications to disable FLEX initialization in certain environments.

```mermaid
graph TD
    FCSR["FLEXConstructorsShouldRun()"]
    FCSR --> DIS{"FLEX_DISABLE_CTORS?"}
    DIS -->|Yes| NO["return NO"]
    DIS -->|No| ENV["Check Environment"]
    
    ENV --> GETENV["getenv('FLEX_SKIP_INIT')"]
    ENV --> USD["NSUserDefaults 'FLEX_SKIP_INIT'"]
    GETENV --> SET["Set to NO"]
    USD --> SET
    SET --> CACHE["Cache Result"]
    CACHE --> RET["Return Cached Value"]
```

The constructor control mechanism:
- Checks compile-time `FLEX_DISABLE_CTORS` flag
- Examines `FLEX_SKIP_INIT` environment variable  
- Checks `FLEX_SKIP_INIT` in `NSUserDefaults`
- Caches the result using `dispatch_once` for performance

Sources: [Classes/Utility/FLEXUtility.m:17-33]()

## Drawing and Visual Utilities

Specialized utilities for creating visual elements used in FLEX's interface.

| Method | Purpose | Usage |
|--------|---------|-------|
| `consistentRandomColorForObject:` | Generate consistent colors based on object address | View hierarchy visualization |
| `circularImageWithColor:radius:` | Create circular colored images | UI indicators and badges |
| `hierarchyIndentPatternColor` | Pattern color for hierarchy indentation | View hierarchy display with dark mode support |

The hierarchy indent pattern includes sophisticated dark mode support using dynamic color providers on iOS 13+.

Sources: [Classes/Utility/FLEXUtility.m:86-204](), [Classes/Utility/FLEXUtility.h:32-41]()

---

