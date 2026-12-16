<!-- source: DeepWiki mcp.deepwiki.com · repo AloneMonkey/MonkeyDev · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frameworks/libsubstrate.dylib](Frameworks/libsubstrate.dylib)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [Tools/pack.sh](Tools/pack.sh)
- [include/substrate.h](include/substrate.h)

</details>



## Purpose and Scope

This guide provides practical instructions for developing with MonkeyDev, a non-jailbreak iOS development toolkit. It covers the process of creating tweaks, debugging techniques, and best practices for effective development. For information about installation and setup, see [Installation and Setup](#2), or for details about the command-line tools, see [Command-Line Tools](#3).

## Development Workflow

The development process with MonkeyDev typically follows these steps:

1. Create a new project using MonkeyDev templates
2. Write code for your tweak or modification
3. Build the project with Xcode
4. MonkeyDev injects your code into the target application
5. Test the modified application
6. Debug and refine the code

### MonkeyDev Development Lifecycle

```mermaid
flowchart TD
    A["Create Project<br>(Xcode Template)"] --> B["Write Tweak Code<br>(Logos/CaptainHook)"]
    B --> C["Build Project"]
    C --> D["pack.sh Processing"]
    D --> D1["Dylib Injection"]
    D --> D2["Info.plist Modification"]
    D --> D3["Code Signing"]
    D1 --> E["Install on Device"]
    D2 --> E
    D3 --> E
    E --> F["Testing"]
    F --> G["Debugging<br>(Reveal/Cycript/Frida)"]
    G --> B
```

Sources: [Tools/pack.sh:1-232]()

## Project Structure

A typical MonkeyDev project follows this structure:

```mermaid
graph TD
    A["ProjectName/"] --> B["ProjectNameDylib/"]
    A --> C["TargetApp/"]
    A --> D["Resources/"]
    B --> E["Tweak.xm (Logos)<br>or<br>Tweak.m (CaptainHook)"]
    B --> F["Tweak.h (Headers)"]
    B --> G["fishhook/ (Optional)"]
    C --> H["Target.app<br>(original application)"]
    D --> I["Additional resources<br>to be injected"]
```

Sources: [Tools/pack.sh:13-22]()

## Creating Tweaks

MonkeyDev supports multiple tweaking methodologies:

### Types of Tweaks

| Type | Description | Use Case |
|------|-------------|----------|
| Logos Tweak | Uses a preprocessor macro language to simplify hooking methods | Simple to medium complexity tweaks |
| CaptainHook Tweak | Direct method swizzling with Objective-C | Complex tweaks with advanced requirements |
| Command-line Tool | Standalone utilities that interact with iOS | Analysis and utility tools |

### Basic Tweak Structure

When you create a new MonkeyDev project, the dylib template includes entry points for your code:

For Logos tweaks:
```
%hook ClassName
   // Override methods here
   - (void)methodName {
       %orig; // Call original implementation
       // Add your code here
   }
%end
```

For CaptainHook tweaks:
```
CHDeclareClass(ClassName);
CHMethod(0, void, ClassName, methodName) {
    CHSuper(0, ClassName, methodName);
    // Add your code here
}
```

### Injection Process

The core of MonkeyDev's functionality is the dynamic library injection process which occurs during the build phase:

```mermaid
flowchart LR
    A["Build Process"] --> B["pack.sh Script"]
    B --> C{"MONKEYDEV_INSERT_DYLIB=YES?"}
    C -->|Yes| D["Insert libTargetNameDylib.dylib"]
    C -->|No| E["Skip Injection"]
    D --> F["Update App Binary"]
    D --> G["Install libsubstrate.dylib"]
    F --> H["Code Signing"]
    G --> H
    E --> H
    H --> I["Modified iOS App"]
```

Sources: [Tools/pack.sh:146-155](), [Tools/pack.sh:174-178]()

## Debugging Techniques

MonkeyDev incorporates several debugging tools that make the development process more efficient:

### Integrated Debugging Tools

| Tool | Purpose | How it's Integrated |
|------|---------|---------------------|
| Reveal | UI inspection and analysis | Automatically injected as RevealServer.framework during non-release builds |
| Cycript | Runtime Objective-C and JavaScript bridge | Injected as libcycript.dylib for runtime exploration |
| FridaGadget | Dynamic instrumentation toolkit | Available as FridaGadget.dylib for advanced hooking |

### Debug Injection Mechanism

```mermaid
flowchart TD
    A["pack.sh"] --> B{"isRelease()?"}
    B -->|No| C["Include Debug Tools"]
    B -->|Yes| D["Skip Debug Tools"]
    C --> E["Insert RevealServer.framework"]
    C --> F["Insert libcycript.dylib"]
    C --> G["Insert FridaGadget.dylib"]
    D --> H["Production Build"]
    E --> I["Debug-Ready Build"]
    F --> I
    G --> I
```

Sources: [Tools/pack.sh:152-155]()

### Logging and Troubleshooting

When debugging your tweaks, you can add the following to your code:

1. NSLog statements for basic logging
2. Remote debugging with Cycript
3. UI inspection with Reveal
4. Runtime manipulation with Frida scripts

## Best Practices

### Code Organization

1. **Separation of Concerns**: Keep hooking logic separate from business logic
2. **Modular Design**: Split large tweaks into multiple files organized by functionality
3. **Resource Management**: Use the Resources directory for additional assets

### Performance Considerations

1. **Minimize Hook Count**: Only hook methods you actually need to modify
2. **Efficient Implementation**: Use direct method access when possible instead of messaging
3. **Cache Results**: Store computed values rather than recalculating repeatedly

### Dylib Injection Configuration

MonkeyDev provides several configuration options in the build settings:

| Setting | Purpose | Default Value |
|---------|---------|---------------|
| MONKEYDEV_INSERT_DYLIB | Controls whether to inject your dylib | YES |
| MONKEYDEV_ADD_SUBSTRATE | Controls whether to add libsubstrate | YES |
| MONKEYDEV_TARGET_APP | Specifies the target app name | Optional |
| MONKEYDEV_DEFAULT_BUNDLEID | Use original app bundle ID | NO |

Sources: [Tools/pack.sh:25-28]()

### Application Modification Workflow

The application modification process is handled primarily by the `pack.sh` script, which performs these operations:

```mermaid
flowchart TD
    A["pack.sh"] --> B["Prepare Environment"]
    B --> C["Locate Target App"]
    C --> D["Verify App"]
    D --> E["Copy App to Build Path"]
    E --> F{"Insert Dylib?"}
    F -->|Yes| G["Insert libTargetNameDylib.dylib"]
    F -->|No| H["Skip Injection"]
    G --> I["Add Frameworks"]
    I --> J["Load Resources"]
    H --> J
    J --> K["Update Info.plist"]
    K --> L["Add CocoaPods Resources"]
    L --> M["Code Signing"]
    M --> N["Finished Modified App"]
```

Sources: [Tools/pack.sh:67-223]()

## Extending MonkeyDev

### Adding Custom Frameworks

You can add custom frameworks to your MonkeyDev project by:

1. Including them in your Xcode project
2. Adding a build phase script to copy them to the Frameworks directory
3. Ensuring proper code signing

### Using CocoaPods with MonkeyDev

MonkeyDev integrates with CocoaPods for dependency management:

```mermaid
flowchart LR
    A["Podfile"] --> B["CocoaPods Process"]
    B --> C["Pods-TargetNameDylib"]
    C --> D["pack.sh CocoaPods Integration"]
    D --> E["Include Pod Frameworks"]
    D --> F["Include Pod Resources"]
    E --> G["Final Application"]
    F --> G
```

Sources: [Tools/pack.sh:208-221]()

The integration happens automatically during the build process as shown in the `pack.sh` script, which sources the CocoaPods scripts to include frameworks and resources.

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| App crashes on launch | Missing dependencies or incompatible hooks | Check logs, verify dylib compatibility |
| Dylib not being loaded | Incorrect injection configuration | Verify MONKEYDEV_INSERT_DYLIB is set to YES |
| Code signing failures | Invalid provisioning profile | Update provisioning profile, check entitlements |
| Method hook not working | Incorrect method signature or class name | Verify class dumping results, check method existence |

Sources: [Tools/pack.sh:58-64]()

## Advanced Techniques

### Objective-C Runtime Manipulation

MonkeyDev leverages libsubstrate.dylib for powerful Objective-C runtime manipulation:

```mermaid
flowchart TD
    A["Your Tweak"] --> B["libsubstrate.dylib"]
    B --> C["Method Swizzling"]
    B --> D["Class Hooking"]
    B --> E["Property Modification"]
    C --> F["Modified App Behavior"]
    D --> F
    E --> F
```

Sources: [Frameworks/libsubstrate.dylib]()

### Custom Resource Injection

The `pack.sh` script also handles custom resource injection:

```mermaid
flowchart LR
    A["Resources Directory"] --> B["pack.sh Processing"]
    B --> C{"File Type"}
    C -->|"Storyboard"| D["Compile with ibtool"]
    C -->|"Other Resources"| E["Direct Copy"]
    D --> F["Include in Application Bundle"]
    E --> F
```

Sources: [Tools/pack.sh:158-168]()

By following this development guide, you should be able to efficiently create, test, and refine your MonkeyDev projects to modify iOS applications without requiring a jailbreak.

---

