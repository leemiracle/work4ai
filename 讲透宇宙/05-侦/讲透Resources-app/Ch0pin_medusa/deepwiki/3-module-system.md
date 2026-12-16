<!-- source: DeepWiki mcp.deepwiki.com · repo Ch0pin/medusa · page 3 Module System · fetched 2026-11-16 -->

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libraries/js/android_core.js](libraries/js/android_core.js)
- [libraries/js/beautifiers.js](libraries/js/beautifiers.js)
- [libraries/js/globals.js](libraries/js/globals.js)
- [libraries/js/ios_core.js](libraries/js/ios_core.js)
- [libraries/js/memops.js](libraries/js/memops.js)
- [libraries/js/native.js](libraries/js/native.js)
- [libraries/js/strace.js](libraries/js/strace.js)
- [libraries/js/utils.js](libraries/js/utils.js)
- [libraries/soc_server.py](libraries/soc_server.py)
- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)

</details>



The Module System is the core extensibility framework of Medusa, enabling dynamic analysis capabilities through organized, reusable code components. It allows users to select, combine, and execute specific analysis modules against target applications, providing a modular approach to application monitoring and analysis. This page explains the overall architecture and workflow of the Module System, how modules are organized, and how they are processed for execution.

For information about creating your own custom modules, see [Creating Custom Modules](#3.2).

## Module System Architecture

The Module System uses a structured approach to manage analysis modules, with the ModuleManager as its central component.

```mermaid
graph TB
    subgraph "Module System Architecture"
        ModuleManager["ModuleManager"] --- ModuleCompiler["Module Compiler"]
        ModuleManager --- StagedModules["Staged Modules"]
        ModuleManager --- ModuleLoader["Module Loader"]
        StagedModules --- Scratchpad["Scratchpad Module"]
    end
    
    subgraph "Module Categories"
        Encryption["Encryption Modules"]
        WebView["WebView Modules"]
        FileSystem["File System Modules"]
        HTTP["HTTP Communication Modules"]
        IPC["IPC/Intent Modules"]
        Spyware["Spyware Detection Modules"]
        Memory["Memory Operation Modules"]
        Fragments["Fragment Modules"]
        Helpers["Helper Modules"]
        Native["Native Code Modules"]
    end
    
    ModuleLoader --> Encryption
    ModuleLoader --> WebView
    ModuleLoader --> FileSystem
    ModuleLoader --> HTTP
    ModuleLoader --> IPC
    ModuleLoader --> Spyware
    ModuleLoader --> Memory
    ModuleLoader --> Fragments
    ModuleLoader --> Helpers
    ModuleLoader --> Native
    
    subgraph "Execution Flow"
        Compilation["Agent Script Compilation"]
        Injection["Frida Injection"]
        Monitoring["Runtime Monitoring"]
    end
    
    ModuleCompiler --> Compilation
    Compilation --> Injection
    Injection --> Monitoring
```

Sources: [medusa.py:74-75](), [medusa.py:203-269]()

## Core Components

### ModuleManager

The ModuleManager is the central class that handles all aspects of module management, including:

- Loading modules from the filesystem
- Staging modules for compilation
- Compiling modules into a single JavaScript file
- Managing the scratchpad module

In the Medusa framework, an instance of ModuleManager is initialized as `modManager` in the main Parser class.

### Module Loader

The Module Loader component reads module files (typically with .med extension) from the modules directory and makes them available to the system. During initialization or when the `reload` command is executed, Medusa loads all available modules.

### Staged Modules

Staged modules are those that have been selected for compilation and execution. The staging system allows users to:

- Select which modules to include in the current analysis
- Arrange the order of module execution
- Remove modules from the execution list

### Module Compiler

The Module Compiler combines all staged modules into a single JavaScript file that Frida can inject into the target application. The compilation process:

1. Adds necessary JavaScript headers (globals.js, beautifiers.js, utils.js, android_core.js)
2. Wraps module code in a Java.perform() call
3. Adds error handling
4. Writes the combined script to `agent.js`

### Scratchpad Module

The Scratchpad is a special module that allows users to add temporary code without creating a full module file. It's defined at [medusa.py:44]() as:

```
scratchpad_module = 'modules/scratchpad.med'
```

It's particularly useful for quick tests or one-off analyses.

Sources: [medusa.py:74-75](), [medusa.py:44](), [medusa.py:306-317](), [medusa.py:573-584]()

## Module Workflow

The typical workflow for using modules in Medusa follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Medusa
    participant ModuleManager
    participant Frida
    participant App
    participant Console
    
    User->>Medusa: Execute medusa.py
    Medusa->>ModuleManager: Load modules
    User->>Medusa: Add module
    Medusa->>ModuleManager: Stage module
    User->>Medusa: Compile modules
    Medusa->>ModuleManager: Compile staged modules
    ModuleManager->>Medusa: Return JavaScript code
    User->>Medusa: Run script against app
    Medusa->>Frida: Create session
    Frida->>App: Attach to process
    Medusa->>Frida: Load compiled script
    Frida->>App: Inject script
    App->>Frida: Events/hook callbacks
    Frida->>Medusa: Forward data
    Medusa->>Console: Display results
    Medusa->>User: Interactive session
```

Sources: [medusa.py:132-167](), [medusa.py:173-184](), [medusa.py:203-269](), [medusa.py:369-424]()

## Module Structure

Modules in Medusa follow a standardized format, typically stored as `.med` files. Each module contains:

1. Metadata (name, description, category)
2. JavaScript code that will be executed in the target application
3. Optional configuration parameters

This structured approach allows Medusa to manage and combine modules efficiently.

## Module Categories

Modules are organized into categories based on their functionality:

| Category | Description | Example Functionality |
|----------|-------------|----------------------|
| Encryption | Modules for monitoring and analyzing encryption operations | Monitoring cryptographic API calls, key extraction |
| WebView | Modules for analyzing WebView components | JavaScript bridge monitoring, SSL pinning bypass |
| File System | Modules for monitoring file system operations | File access monitoring, data persistence analysis |
| HTTP Communications | Modules for intercepting network traffic | HTTPS interception, request/response analysis |
| IPC/Intents | Modules for monitoring inter-process communication | Intent monitoring, URI handling analysis |
| Spyware Detection | Modules for detecting potential spyware behavior | Camera/microphone access detection, location tracking |
| Memory Operations | Modules for memory-related operations | Memory dumping, pointer analysis |
| Fragments | Modules for analyzing Fragment components | Fragment lifecycle monitoring |
| Helper Modules | Utility modules for various tasks | Logging enhancements, debugging aids |
| Native Code | Modules for analyzing native code | JNI call monitoring, native library analysis |

Sources: [medusa.py:132-134](), [medusa.py:63]()

## Using Modules

### Adding and Staging Modules

To use modules in Medusa, you need to add them to the staging area. This is done with the `use` command:

```
use module_name
```

You can also add modules that aren't in the standard directories with the `add` command:

```
add /full/path/to/module
```

### Viewing Staged Modules

To view currently staged modules, use the `show mods` command:

```
show mods
```

To view available modules by category, use:

```
show mods category_name
```

### Removing Staged Modules

To remove a module from the staging area:

```
rem module_name
```

To clear all staged modules:

```
reset
```

### Compiling Modules

Once modules are staged, compile them into a single Frida script:

```
compile
```

You can add a delay to the execution with:

```
compile -t 1000  # 1000ms delay
```

Sources: [medusa.py:173-184](), [medusa.py:203-269](), [medusa.py:336-356](), [medusa.py:360-367](), [medusa.py:490-501]()

## Scratchpad Usage

The Scratchpad allows adding temporary code without creating a full module:

1. Use the `pad` command to open an editor
2. Add your JavaScript code
3. Save and close
4. Compile with other modules

Alternatively, you can add code directly to the scratchpad using other commands:

```
describe_java_class full.class.path  # Adds class inspection code
jtrace full.method.path              # Adds method tracing code
hook -f                              # Interactive method hooking
import snippet_name                  # Import a predefined snippet
```

Sources: [medusa.py:306-317](), [medusa.py:573-584](), [medusa.py:584-701]()

## Module Compilation Process

The module compilation process transforms the selected modules into a single Frida JavaScript file that will be injected into the target application. The compilation process:

1. Loads JavaScript utility files:
   - globals.js (global variables and constants)
   - beautifiers.js (output formatting utilities)
   - utils.js (general utility functions)
   - android_core.js (Android-specific functions)

2. Adds a delay if specified with the `-t` parameter

3. Wraps module code in a Java.perform() call

4. Compiles all staged modules in order

5. Adds error handling to catch and display exceptions

6. Writes the combined script to `agent.js`

This process creates a comprehensive script that encompasses all the functionality of the selected modules while maintaining proper initialization, error handling, and cleanup.

```mermaid
graph TD
    subgraph "Compilation Process"
        LoadUtils["Load Utility JS Files"]
        AddDelay["Add Optional Delay"]
        AddHeader["Add Java.perform() Wrapper"]
        CompileModules["Compile Staged Modules"]
        AddErrorHandling["Add Error Handling"]
        WriteScript["Write to agent.js"]
    end
    
    LoadUtils --> AddDelay
    AddDelay --> AddHeader
    AddHeader --> CompileModules
    CompileModules --> AddErrorHandling
    AddErrorHandling --> WriteScript
    
    subgraph "Utility Files"
        Globals["globals.js"]
        Beautifiers["beautifiers.js"]
        Utils["utils.js"] 
        Core["android_core.js"]
    end
    
    Globals --> LoadUtils
    Beautifiers --> LoadUtils
    Utils --> LoadUtils
    Core --> LoadUtils
```

Sources: [medusa.py:203-269](), [libraries/js/globals.js:1-48](), [libraries/js/beautifiers.js:1-35](), [libraries/js/utils.js:1-258](), [libraries/js/android_core.js:1-416]()

## Module Execution and Data Flow

After compilation, modules are executed through Frida injection into the target application. The data flow is as follows:

1. User initiates script execution with the `run` command
2. Medusa creates a Frida session with the target application
3. The compiled script is loaded into the session
4. Frida injects the script into the target application process
5. The script hooks APIs and monitors application behavior
6. Results are sent back to Medusa via Frida messaging
7. Medusa displays the results to the user

This execution model allows for real-time monitoring and interaction with the target application.

## Recipe/Session Management

Medusa allows saving and loading module configurations through recipes or sessions:

### Exporting

To save the current set of staged modules and their configurations:

```
export filename.session
```

### Importing

To load a previously saved configuration:

```
reload -r filename.session
```

Or when starting Medusa:

```
medusa -r filename.session
```

This feature enables sharing analysis configurations and creating standardized testing procedures.

Sources: [medusa.py:356-376](), [medusa.py:319-335]()

## Non-Interactive Mode

For automated testing, Medusa supports non-interactive mode with recipes:

```
medusa --not-interactive -r recipe.session -t 60 -p com.example.app -d device_id -s output.log
```

This runs the specified recipe against the target application for a set time period and saves the output to a log file.

Sources: [medusa.py:138-163]()

## Integration with iOS

The Module System for iOS follows the same architecture but uses different core JavaScript files and compilation process. The iOS version uses:

- `agent_ios.js` instead of `agent.js`
- `ios_core.js` instead of `android_core.js`
- `.imed` file extension instead of `.med`

Sources: [medusa_ios.py:41](), [medusa_ios.py:130-182](), [libraries/js/ios_core.js:1-96]()

## Conclusion

The Module System is the core of Medusa's extensibility, allowing users to combine various analysis techniques in a flexible, modular way. By understanding and leveraging this system, users can create powerful, tailored analysis solutions for mobile applications.

---

