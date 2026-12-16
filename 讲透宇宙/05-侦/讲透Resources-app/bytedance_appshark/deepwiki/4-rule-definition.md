<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/appshark · page 4 Rule Definition · fetched 2026-11-16 -->

# Rule Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/how_to_write_rules.md](doc/en/how_to_write_rules.md)
- [doc/zh/how_to_write_rules.md](doc/zh/how_to_write_rules.md)
- [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt](src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt)
- [src/main/kotlin/net/bytedance/security/app/RuleData.kt](src/main/kotlin/net/bytedance/security/app/RuleData.kt)
- [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt](src/main/kotlin/net/bytedance/security/app/rules/Rules.kt)
- [src/test/kotlin/net/bytedance/security/app/rules/RulesTest.kt](src/test/kotlin/net/bytedance/security/app/rules/RulesTest.kt)

</details>



This page documents the specification and structure of vulnerability detection rules in AppShark. Rules are JSON files that define how AppShark should identify security vulnerabilities in Android applications through taint analysis. Each rule specifies sources (where sensitive data originates), sinks (where data might be used insecurely), and optionally sanitizers (conditions that prevent vulnerability reports). For information about using these rules for analysis, see [Usage and Configuration](#5).

## Rule Structure Overview

AppShark rules are defined in JSON format and consist of several key components:

```mermaid
classDiagram
    class Rule {
        name: String
        mode: String
        desc: RuleDescription
        source: SourceBody
        sink: Map<String, SinkBody>
        sanitizer: Map<String, Map>
        traceDepth: Int
        ...additional options
    }

    class RuleDescription {
        name: String
        category: String
        detail: String
        possibility: String
        wiki: String
        complianceCategory: String
    }

    class SourceBody {
        Return: List<String>
        Field: List<String>
        Param: Map<String, List<String>>
        ConstString: List<String>
        NewInstance: List<String>
    }

    class SinkBody {
        TaintCheck: List<String>
        NotTaint: List<String>
        LibraryOnly: Boolean
    }

    Rule *-- RuleDescription
    Rule *-- SourceBody
    Rule *-- SinkBody
```

Sources: [src/main/kotlin/net/bytedance/security/app/RuleData.kt:34-46](), [src/main/kotlin/net/bytedance/security/app/RuleData.kt:134-166](), [src/main/kotlin/net/bytedance/security/app/RuleData.kt:175-259]()

### Required Fields

| Field | Description |
|-------|-------------|
| `name` | Unique identifier for the rule |
| `desc` | Rule metadata (category, detail, name, possibility, wiki) |
| `mode` | Analysis mode (DirectMode, SliceMode, ConstStringMode, ConstNumberMode, or APIMode) |
| `source` | Definition of where sensitive data originates |
| `sink` | Definition of where data might be used insecurely |

### Optional Fields

| Field | Description |
|-------|-------------|
| `sanitizer` | Conditions that prevent vulnerability reports |
| `traceDepth` | Maximum call depth to analyze from entry points |
| `TaintTweak` | Custom taint propagation rules for this specific rule |
| `targetSdk` | SDK version that this rule applies to |
| `runtimeSdk` | Runtime SDK version that this rule applies to |

Sources: [src/main/kotlin/net/bytedance/security/app/RuleData.kt:71-130]()

## Analysis Modes

AppShark supports several analysis modes, each determining how entry points for analysis are selected:

```mermaid
flowchart TD
    R["Rule"] --> M{"Analysis Mode"}
    
    M -->|"DirectMode"| D["Explicit Entry Points"]
    D --> D1["Specified methods"]
    D --> D2["Exported components"]
    
    M -->|"SliceMode"| S["Source-Sink Determined Entry"]
    S --> S1["Source param mode: Start from source method"]
    S --> S2["Other source mode: Find closest method containing source and sink"]
    
    M -->|"ConstStringMode"| C["String Constant Location"]
    C --> C1["Methods containing\ntarget string constants"]
    
    M -->|"ConstNumberMode"| N["Number Constant Location"]
    N --> N1["Methods containing\ntarget number constants"]
    
    M -->|"APIMode"| A["API Usage Detection"]
    A --> A1["Find all calls to\nspecified APIs"]
```

Sources: [doc/zh/how_to_write_rules.md:359-444](), [doc/en/how_to_write_rules.md:338-421]()

### DirectMode

In DirectMode, the analysis starts from explicitly defined entry points. This is useful when you know exactly which parts of the code should be analyzed.

```json
{
  "ruleName": {
    "DirectMode": true,
    "entry": {
      "methods": [
        "<com.example.App: void vulnerable(java.lang.String)>"
      ]
    },
    "source": { ... },
    "sink": { ... }
  }
}
```

Alternatively, you can use predefined entry points like exported Android components:

```json
{
  "entry": {
    "ExportedCompos": true
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:362-380](), [doc/en/how_to_write_rules.md:340-358]()

### SliceMode

SliceMode automatically determines entry points based on the defined sources and sinks. This is useful when you don't know exactly where to start the analysis, but you know what sources and sinks to focus on.

```json
{
  "ruleName": {
    "SliceMode": true,
    "traceDepth": 8,
    "source": { ... },
    "sink": { ... }
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:382-416](), [doc/en/how_to_write_rules.md:360-391]()

### ConstStringMode

ConstStringMode focuses on methods containing specific string constants. This is useful for finding vulnerabilities related to sensitive strings like cryptographic algorithms or hardcoded credentials.

```json
{
  "ruleName": {
    "ConstStringMode": true,
    "constLen": 4,
    "minLen": 8,
    "targetStringArr": ["AES", "DES", "*ECB*"],
    "source": { ... },
    "sink": { ... }
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:418-432](), [doc/en/how_to_write_rules.md:395-409]()

### ConstNumberMode

Similar to ConstStringMode, but focuses on specific numeric constants:

```json
{
  "ruleName": {
    "ConstNumberMode": true,
    "targetNumberArr": [16],
    "source": { ... },
    "sink": { ... }
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:434-445](), [doc/en/how_to_write_rules.md:411-421]()

### APIMode

APIMode is a simple mode that just checks for the presence of specific API calls, without performing taint analysis:

```json
{
  "ruleName": {
    "APIMode": true,
    "desc": { ... },
    "sink": {
      "<android.bluetooth.BluetoothAdapter: * getName(*)>": {}
    }
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:484-511]()

## Source Definition

Sources define where sensitive data originates in the application. AppShark supports several types of sources:

```mermaid
classDiagram
    class SourceBody {
        Return: Map<String, SourceReturn>
        Field: List<String>
        Param: Map<String, List<String>>
        ConstString: List<String>
        NewInstance: List<String>
    }
    
    class SourceReturn {
        EntryInvoke: Boolean
        LibraryOnly: Boolean
    }
    
    SourceBody -- SourceReturn
    
    note for SourceBody "All source definitions\nresolve to specific variables\nin the application code"
```

Sources: [src/main/kotlin/net/bytedance/security/app/RuleData.kt:135-166]()

### Method Return Values

The most common source type is a method return value:

```json
"source": {
  "Return": [
    "<java.util.zip.ZipEntry: java.lang.String getName()>"
  ]
}
```

This defines variables assigned from the return value of `getName()` as sources.

### Method Parameters

Method parameters can be sources when analyzing overridden methods:

```json
"source": {
  "Param": {
    "<android.webkit.WebViewClient: android.webkit.WebResourceResponse shouldInterceptRequest(android.webkit.WebView,android.webkit.WebResourceRequest)>": [
      "p1"
    ]
  }
}
```

Here, the second parameter (`p1`) of `shouldInterceptRequest` is defined as a source.

### Fields

Object fields can be sources:

```json
"source": {
  "Field": [
    "<android.provider.CalendarContract: android.net.Uri CONTENT_URI>"
  ]
}
```

### Constant Strings

String literals can be sources:

```json
"source": {
  "ConstString": ["path1"]
}
```

### Object Instantiation

Newly created objects can be sources:

```json
"source": {
  "NewInstance": ["android.content.Intent"]
}
```

Sources: [doc/zh/how_to_write_rules.md:57-150](), [doc/en/how_to_write_rules.md:44-135]()

## Sink Definition

Sinks define locations where data might be used insecurely. In AppShark, sinks are associated with method calls and are specified by indicating which part of the method call should be checked for taint:

```mermaid
flowchart TD
    subgraph "Method Call"
        B["Base object (@this)"]
        P0["Parameter 0 (p0)"]
        P1["Parameter 1 (p1)"]
        R["Return value (return)"]
    end
    
    subgraph "Sink Definition Options"
        T["TaintCheck: List of elements to check for taint"]
        N["NotTaint: List of elements that must not be tainted"]
        L["LibraryOnly: Whether to only match methods in libraries"]
    end
    
    T --> |"can specify"| B
    T --> |"can specify"| P0
    T --> |"can specify"| P1
    T --> |"can specify"| R
    
    N --> |"can specify"| B
    N --> |"can specify"| P0
    N --> |"can specify"| P1
    N --> |"can specify"| R
```

Sources: [src/main/kotlin/net/bytedance/security/app/RuleData.kt:175-259]()

### Basic Sink Definition

```json
"sink": {
  "<java.io.FileOutputStream: * <init>(*)>": {
    "TaintCheck": [
      "p*",
      "@this"
    ]
  }
}
```

This defines a sink at the `FileOutputStream` constructor, checking both all parameters (`p*`) and the base object (`@this`) for taint.

### Sink with Library Restriction

```json
"sink": {
  "<com.security.FileWrapper: * <init>(*)>": {
    "LibraryOnly": true,
    "TaintCheck": [
      "p*"
    ]
  }
}
```

This sink only applies if `com.security.FileWrapper` is in a library defined in `EngineConfig.json5`.

### NotTaint Option

The `NotTaint` option specifies which elements must not be tainted for the sink to be reported:

```json
"sink": {
  "<java.lang.String: boolean equals(java.lang.Object)>": {
    "TaintCheck": [
      "@this"
    ],
    "NotTaint": [
      "p0"
    ]
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:152-193](), [doc/en/how_to_write_rules.md:137-173]()

## Sanitizer Definition

Sanitizers help reduce false positives by defining conditions where taint flows should be ignored. A sanitizer is triggered when an already tainted variable passes through specific methods with specific parameters:

```mermaid
flowchart LR
    subgraph "Sanitizer Structure"
        direction TB
        S["sanitizer"] --> K1["key1 (OR)"]
        S --> K2["key2 (OR)"]
        
        K1 --> M11["Method1 (AND)"]
        K1 --> M12["Method2 (AND)"]
        
        M11 --> C111["TaintCheck condition"]
        M11 --> C112["Parameter condition"]
        
        C111 --> |"must be satisfied"| C112
    end
    
    subgraph "Path Filtering Logic"
        P["Source → Sink Path"]
        S2["Sanitizer conditions"]
        F["Filtered path"]
        
        P --> |"checked against"| S2
        S2 --> |"if satisfied,\npath is removed"| F
    end
```

### Sanitizer Example

```json
"sanitizer": {
  "containsDotdot": {
    "<java.lang.String: boolean contains(java.lang.CharSequence)>": {
      "TaintCheck": [
        "@this"
      ],
      "p0": [
        "..*"
      ]
    }
  }
}
```

This sanitizer removes paths where:
1. A tainted variable is used as the `this` object of the `contains` method
2. The parameter `p0` is a string containing ".." (to check for path traversal attempts)

### Sanitizer Logic

- Top-level sanitizer keys (like "containsDotdot") have an OR relationship
- Methods within each top-level key have an AND relationship
- Conditions within each method (TaintCheck, parameter values) have an AND relationship

Sources: [doc/zh/how_to_write_rules.md:194-338](), [doc/en/how_to_write_rules.md:174-336]()

## Advanced Rule Features

AppShark provides several advanced features for fine-tuning rules:

### TaintTweak

For non-whole program analysis, `TaintTweak` customizes taint propagation for specific methods:

```json
"TaintTweak": {
  "MethodSignature": {
    "<android.content.Intent: void <init>(java.lang.String,android.net.Uri,android.content.Context,java.lang.Class)>": {}
  },
  "MethodName": {
    "putCharSequenceArrayListExtra": {}
  }
}
```

This prevents taint propagation through the specified Intent constructor and any method named `putCharSequenceArrayListExtra`.

Sources: [doc/zh/how_to_write_rules.md:450-481](), [doc/en/how_to_write_rules.md:425-451](), [src/main/kotlin/net/bytedance/security/app/RuleData.kt:50-67]()

### SDK Version Targeting

Rules can be targeted to specific SDK versions:

```json
{
  "ruleName": {
    "targetSdk": "21:28",
    "runtimeSdk": "19:25",
    ...
  }
}
```

This rule only applies to apps with a target SDK between 21 and 28, running on a device with SDK version 19 to 25.

Sources: [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt:34-52](), [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt:98-130]()

### PrimTypeAsTaint and PolymorphismBackTrace

These options control taint analysis behavior:

```json
{
  "ruleName": {
    "PrimTypeAsTaint": true,
    "PolymorphismBackTrace": true,
    ...
  }
}
```

- `PrimTypeAsTaint`: When true, primitive types can propagate taint (default is false)
- `PolymorphismBackTrace`: When true, consider polymorphic method calls in path finding

Sources: [doc/zh/how_to_write_rules.md:517-569]()

### Complete Rule Example

Here's a complete example of the unZipSlip rule:

```json
{
  "unZipSlip": {
    "SliceMode": true,
    "traceDepth": 8,
    "desc": {
      "name": "unZipSlip",
      "category": "FileRisk",
      "detail": "ZIP Slip is a highly critical security vulnerability...",
      "wiki": "",
      "possibility": "4",
      "model": "middle"
    },
    "source": {
      "Return": [
        "<java.util.zip.ZipEntry: java.lang.String getName()>"
      ]
    },
    "sanitizer": {
      "getCanonicalPath": {
        "<java.io.File: java.lang.String getCanonicalPath()>": {
          "TaintCheck": [
            "@this"
          ]
        }
      },
      "containsDotdot": {
        "<java.lang.String: boolean contains(java.lang.CharSequence)>": {
          "TaintCheck": [
            "@this"
          ],
          "p0": [
            "..*"
          ]
        }
      }
    },
    "sink": {
      "<java.io.FileOutputStream: * <init>(*)>": {
        "TaintCheck": [
          "p*",
          "@this"
        ]
      }
    }
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:200-262](), [doc/en/how_to_write_rules.md:181-242]()

---

