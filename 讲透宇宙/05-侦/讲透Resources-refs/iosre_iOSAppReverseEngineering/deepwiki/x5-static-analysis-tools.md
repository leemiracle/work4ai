<!-- source: DeepWiki mcp.deepwiki.com · repo iosre/iOSAppReverseEngineering · extra page Static Analysis Tools · fetched 2026-11-16 -->

# Static Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iOSAppReverseEngineering.pdf](iOSAppReverseEngineering.pdf)

</details>



This document covers tools used for static analysis in iOS application reverse engineering. Static analysis examines an iOS app's binary or source code without executing it, allowing researchers to understand an application's structure, logic, and security mechanisms. For tools that analyze app behavior during runtime, see [Dynamic Analysis Tools](#2.2.2).

## Static Analysis Workflow

Static analysis is a foundational technique in iOS app reverse engineering that provides insights into app architecture, security mechanisms, and potential vulnerabilities without running the code.

```mermaid
flowchart TD
    A["Mach-O Binary (.app/executable)"] --> B["Binary Analysis Pipeline"]
    B --> C["@interface/@property Declarations"]
    B --> D["_objc_msgSend Calls and ARM Instructions"]
    B --> E["Control Flow Graphs"]
    
    C --> F["Class Hierarchy Analysis"]
    D --> G["Assembly-Level Function Analysis"]
    E --> H["Algorithm Recognition"]
    
    F --> I["Complete Binary Understanding"]
    G --> I
    H --> I
```

The typical static analysis workflow begins with examining the Mach-O binary structure, extracting class interfaces and method signatures, analyzing assembly instructions, and reconstructing the application's logic through control flow analysis.

## Core Static Analysis Tools

### class-dump

class-dump extracts Objective-C class interfaces from compiled binaries by examining the Objective-C runtime information stored in Mach-O files.

#### Features:
- Extracts complete Objective-C class interfaces, including method signatures
- Reveals property declarations and their attributes
- Exposes inheritance relationships between classes
- Identifies protocols implemented by classes

#### Basic Usage:
```bash
class-dump -H /path/to/application.app/application -o /output/directory
```

Example output shows the structure of Objective-C classes:
```objc
@interface AppDelegate : UIResponder <UIApplicationDelegate>
{
}

@property(nonatomic) UIWindow *window;
- (BOOL)application:(UIApplication *)application didFinishLaunchingWithOptions:(NSDictionary *)launchOptions;
- (void)applicationWillResignActive:(UIApplication *)application;
// ...additional methods
@end
```

### IDA Pro

IDA Pro is a professional-grade interactive disassembler and debugger that excels at analyzing iOS binaries.

#### Features:
- Comprehensive disassembly of ARM and ARM64 architectures
- Advanced code navigation and cross-referencing
- Function recognition and naming
- Graph view for visualizing code flow
- Powerful IDAPython scripting for automation

#### Key Capabilities for iOS Analysis:
- Identifying and analyzing Objective-C method implementations
- Tracking cross-references between functions and data
- Annotating disassembly with comments and meaningful names
- Detecting common code patterns and algorithms
- Analyzing security implementations like encryption routines

### Hopper Disassembler

Hopper provides disassembly, decompilation, and debugging capabilities specifically optimized for macOS and iOS binaries.

#### Features:
- ARM, ARM64, and x86 binary disassembly
- Pseudo-code generation for easier analysis
- Built-in Objective-C analysis capabilities
- Python scripting for extending functionality
- More affordable alternative to IDA Pro

#### Strengths:
- Excellent Swift and Objective-C method recognition
- Intuitive navigation between related code sections
- Quick identification of strings and references
- Useful pseudo-code generation for complex functions

## Specialized Static Analysis Tools

### Ghidra

Ghidra is a free, open-source software reverse engineering suite developed by the NSA that has gained popularity in iOS analysis.

#### Features:
- Comprehensive disassembly capabilities
- Powerful decompiler for multiple architectures
- Extensible plugin architecture
- Collaborative analysis features
- Cross-platform compatibility

### MachOView

MachOView provides detailed visualization of the internal structure of Mach-O binaries, making it invaluable for low-level analysis.

#### Features:
- Header information inspection
- Load commands visualization
- Symbol table analysis
- Segment and section details viewing
- Objective-C runtime section examination

### Radare2

Radare2 is a powerful open-source command-line framework for reverse engineering that supports iOS binaries.

#### Features:
- Extensive command set for binary analysis
- Support for multiple architectures and file formats
- Highly scriptable interface
- Integrated debugger
- Web interface option via WebUI

## Tool Selection Guide

```mermaid
flowchart LR
    A["Reverse Engineering Task"] --> B["Tool Selection Criteria"]
    B -->|"Commercial License"| C["IDA Pro (idapro)"]
    B -->|"Commercial License"| D["Hopper (hopperapp)"]
    B -->|"Open Source"| E["Ghidra (NSA/ghidra)"]
    B -->|"Open Source"| F["Radare2 (r2)"]
    
    C --> G["Analysis Target"]
    D --> G
    E --> G
    F --> G
    
    G -->|"@interface Extraction"| H["class-dump"]
    G -->|"_objc_msgSend Tracking"| I["IDA Pro/Ghidra"]
    G -->|"Swift/ObjC Decompilation"| J["Hopper"]
    G -->|"__TEXT/__DATA Sections"| K["MachOView"]
```

## Comparative Analysis

| Tool | Primary Use Case | License Type | Platform | Learning Curve |
|------|------------------|--------------|----------|----------------|
| class-dump | Objective-C class extraction | Free | macOS | Low |
| IDA Pro | Advanced disassembly/decompilation | Commercial | Windows/macOS/Linux | High |
| Hopper | Mid-level disassembly/decompilation | Commercial | macOS/Linux | Medium |
| Ghidra | Advanced disassembly/decompilation | Free/Open Source | Cross-platform | High |
| MachOView | Mach-O binary structure viewing | Free | macOS | Low |
| Radare2 | Command-line binary analysis | Free/Open Source | Cross-platform | High |

## Integration with Reverse Engineering Workflow

Static analysis tools integrate with other tools in a comprehensive iOS app reverse engineering workflow:

```mermaid
flowchart TD
    A["AppName.app/AppName (executable)"] --> B["class-dump -H AppName"]
    A --> C["IDA Pro/Hopper/Ghidra disassembly"]
    A --> D["MachOView binary inspection"]
    
    B --> E["AppDelegate/ViewController Mapping"]
    C --> F["[AppDelegate application:didFinishLaunchingWithOptions:] Analysis"]
    D --> G["__LINKEDIT/__objc_methname Analysis"]
    
    E --> H["Method Trace Planning"]
    F --> H
    G --> H
    
    H --> I["LLDB/Frida Runtime Hooking"]
    H --> J["MobileSubstrate Tweak Development"]
```

## Best Practices

1. **Progressive Analysis**: Begin with broad tools like class-dump to understand structure before deep disassembly
2. **Tool Complementarity**: Use multiple tools to leverage their respective strengths
3. **Systematic Documentation**: Create maps of key functions and classes as you discover them
4. **Iterative Approach**: Move between static and dynamic analysis in a cyclical manner
5. **Targeted Investigation**: Focus on specific areas of interest rather than analyzing everything

## Related Pages
- For runtime analysis tools, see [Dynamic Analysis Tools](#2.2.2)
- For specialized tools like UI analyzers and network proxies, see [Specialized Tools](#2.2.3)
- For theoretical background on Objective-C runtime analysis, see [Objective-C Runtime Analysis](#2.3.1)
- For practical techniques, see [Binary Analysis Techniques](#3.2)

---

