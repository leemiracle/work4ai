<!-- source: DeepWiki mcp.deepwiki.com · repo Ch0pin/medusa · page 5 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/helpers/translator.med](modules/helpers/translator.med)
- [modules/ios/URIs/deeplinks.imed](modules/ios/URIs/deeplinks.imed)
- [modules/ipc/bundle_trace_get_methods.med](modules/ipc/bundle_trace_get_methods.med)
- [modules/memory_dump/dump_dex.med](modules/memory_dump/dump_dex.med)
- [modules/memory_dump/dump_dyndex.med](modules/memory_dump/dump_dyndex.med)
- [modules/memory_dump/dump_jiagu.med](modules/memory_dump/dump_jiagu.med)
- [utils/abx_to_xml.py](utils/abx_to_xml.py)
- [utils/google_trans_new.py](utils/google_trans_new.py)
- [utils/process_file_bytes.py](utils/process_file_bytes.py)

</details>



This page documents the advanced capabilities of the Medusa framework that go beyond basic API monitoring. These features enable deeper analysis and manipulation of mobile applications, providing security researchers with powerful tools to investigate sophisticated threats and hidden functionality. For information about the core features of Medusa, see [Core Components](#2).

## Dynamic Code Loading Detection

Dynamic code loading is a technique used by applications to execute code that wasn't part of the original package. While legitimate apps may use this for feature modularization, malware often employs it to hide malicious functionality. Medusa provides robust capabilities to detect and analyze dynamically loaded code.

```mermaid
graph TD
    subgraph "Dynamic Code Loading Detection Flow"
        A["Application"] --> B["ClassLoader Implementations"]
        B --> C1["DexClassLoader"]
        B --> C2["PathClassLoader"] 
        B --> C3["DelegateLastClassLoader"]
        B --> C4["InMemoryDexClassLoader"]
        
        C1 --> D["Medusa Hooks"]
        C2 --> D
        C3 --> D
        C4 --> D
        
        D --> E["Extract DEX Files"]
        D --> F["Log Loading Events"]
        
        E --> G["/data/data/{packageName}/files/dump_*"]
    end
```

The framework intercepts constructor calls to various `ClassLoader` implementations that are commonly used to load DEX files at runtime. When these loaders are invoked, Medusa captures the loaded DEX file and writes it to the application's storage directory for further analysis.

Sources: [modules/memory_dump/dump_dyndex.med:7-106]()

## Memory Dumping

Medusa offers multiple memory dumping mechanisms to extract code and data from running applications, which is particularly valuable when analyzing obfuscated or protected applications.

### Standard DEX Dumping

The standard DEX dumping functionality targets all DEX files loaded in memory by hooking the Android Runtime (ART) `ClassLinker::DefineClass` function.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ART as "Android Runtime"
    participant Medusa as "Medusa Framework"
    participant FS as "File System"
    
    App->>ART: Load DEX file
    ART->>ART: Call DefineClass
    Medusa->>ART: Hook DefineClass
    Medusa->>Medusa: Extract DEX data
    Medusa->>FS: Write to file system
    Note over Medusa,FS: /data/data/[packageName]/files/dump_dex_[packageName]/
```

This method works by intercepting the process of defining classes from DEX files at the ART level, extracting the entire DEX file from memory, and saving it to the application's private storage directory.

Sources: [modules/memory_dump/dump_dex.med:61-117]()

### Protected Application Unpacking

Some applications use protection tools like Jiagu (360) or Legu (Tencent) that employ sophisticated techniques to hide their DEX files. Medusa provides specialized unpacking capabilities for these protection mechanisms.

```mermaid
graph TD
    A["Protected App"] --> B["libdexfile.so"]
    B --> C["_ZN3art13DexFileLoader10OpenCommonE..."]
    C --> D["Medusa Hook"]
    D --> E["Extract Magic Bytes"]
    D --> F["Calculate DEX Size"]
    D --> G["Dump to File System"]
    G --> H["/data/data/[packageName]/files/dump_dex_[packageName]/"]
```

This unpacker works by intercepting low-level DEX loading functions in the Android runtime and extracting the DEX files at the moment they're loaded, before any additional protection layers can be applied.

Sources: [modules/memory_dump/dump_jiagu.med:61-91]()

## Application Translation

Medusa includes a powerful real-time translation system to help analysts work with applications in foreign languages. This feature automatically translates UI text elements into English (or other languages if configured).

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant UI as "UI Components"
    participant Hook as "Frida Hooks"
    participant Medusa as "Medusa Core"
    participant Google as "Google Translate API"
    
    App->>UI: setText(originalText)
    UI->>Hook: Intercepted by Frida
    Hook->>Medusa: Send "trscrpt|" message with text
    Medusa->>Google: Request translation
    Google->>Medusa: Return translated text
    Medusa->>Hook: Send translation via recv()
    Hook->>UI: Apply translated text
    UI->>App: User sees translated UI
```

### Hooked UI Methods

The translation module intercepts the following UI methods:

| Class | Method | Purpose |
|-------|--------|---------|
| `android.widget.TextView` | `setText()` | Text display elements |
| `android.app.AlertDialog` | `setMessage()` | Dialog message content |
| `android.app.AlertDialog` | `setTitle()` | Dialog titles |
| `android.content.Context` | `getString()` | Resource string loading |

When text is passed to these methods, it's intercepted, sent to the Google Translate API, and replaced with the translated version before display.

Sources: [modules/helpers/translator.med:10-93](), [utils/google_trans_new.py:239-366]()

### Translation Engine

The translation functionality is powered by an implementation of the Google Translation API that supports over 100 languages. The translation engine handles the communication with Google's servers and manages language detection when needed.

Sources: [utils/google_trans_new.py:9-118]()

## Additional Advanced Features

### iOS Deep Link Analysis

For iOS applications, Medusa can monitor and analyze deep links and URL handling, which is crucial for understanding application entry points and potential attack vectors.

```mermaid
graph TD
    subgraph "iOS Deep Link Analysis"
        A["iOS App"] --> B["NSURLComponents"]
        B --> C["+ componentsWithString:"]
        B --> D["+ componentsWithURL:resolvingAgainstBaseURL:"]
        C --> E["Medusa Hook"]
        D --> E
        E --> F["Log Standard URLs"]
        E --> G["Flag Custom Schemes"]
        
        H["NSURLQueryItem"] --> I["+ queryItemWithName:value:"]
        H --> J["- initWithName:value:"]
        I --> K["Medusa Hook"]
        J --> K
        K --> L["Log Parameters"]
        K --> M["Highlight Sensitive Data"]
    end
```

This module hooks key URL handling classes and methods in iOS, allowing analysts to:
- Detect custom URI schemes (e.g., `myapp://action`)
- Monitor URL parameters and their values
- Identify potentially sensitive data in URL parameters

Sources: [modules/ios/URIs/deeplinks.imed:13-93]()

### Android IPC Tracing

For Android Inter-Process Communication (IPC) analysis, Medusa can trace the `Bundle` class methods that are commonly used to transmit data between components.

```mermaid
flowchart TD
    A["Android App"] --> B["Bundle Methods"]
    B --> C{"Method Type"}
    C --> D["getString()"]
    C --> E["getInt()"]
    C --> F["getParcelable()"]
    C --> G["Other get*() Methods"]
    
    D --> H["Medusa Hook"]
    E --> H
    F --> H
    G --> H
    
    H --> I["Log Arguments"]
    H --> J["Log Return Values"]
```

This module dynamically identifies and hooks all `get*` methods in the `android.os.Bundle` class using reflection. Each method call is logged with its arguments and return value, providing visibility into data passed between application components.

Sources: [modules/ipc/bundle_trace_get_methods.med:9-46]()

### Binary File Analysis

Medusa includes utilities for analyzing and processing binary files commonly found in mobile applications:

#### Android Binary XML (ABX) Converter

This tool converts Android Binary XML (ABX) files to standard XML format, making them human-readable and amenable to standard XML parsing tools.

```mermaid
graph LR
    subgraph "ABX to XML Conversion"
        A["ABX Binary File"] --> B["AbxReader Class"]
        B --> C["Token Processing"]
        C --> D["Element Construction"]
        D --> E["ElementTree XML"]
    end
```

The converter handles various data types stored in ABX format, including strings, integers, booleans, and binary data, preserving the hierarchical structure of the original XML.

Sources: [utils/abx_to_xml.py:71-275]()

#### Binary File Processing

Medusa includes utilities for manipulating and decoding various binary formats, including capabilities for:
- XOR decryption
- Offset-based extraction
- Binary transformation

These tools can be particularly useful when dealing with obfuscated or encrypted files extracted from applications.

Sources: [utils/process_file_bytes.py:3-24]()

## Integration with Core Framework

All advanced features integrate with Medusa's module system, allowing them to be used individually or in combination with other analysis capabilities. They follow the same pattern of leveraging Frida for runtime instrumentation and providing results back to the user through the main console interface.

```mermaid
graph TD
    subgraph "Advanced Feature Integration"
        A["Medusa Core"] --> B["Module Manager"]
        B --> C1["Dynamic Code Loading Detection"]
        B --> C2["Memory Dumping"]
        B --> C3["Application Translation"]
        B --> C4["iOS Deep Link Analysis"]
        B --> C5["Android IPC Tracing"]
        
        C1 --> D["Frida Script Injection"]
        C2 --> D
        C3 --> D
        C4 --> D
        C5 --> D
        
        D --> E["Target Application"]
        E --> F["Analysis Results"]
        F --> A
    end
```

For more details on Medusa's module system, see [Module System](#3).

---

