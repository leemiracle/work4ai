<!-- source: DeepWiki mcp.deepwiki.com · repo sensepost/objection · page 10 Extending Objection · fetched 2026-11-16 -->

# Extending Objection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objection/commands/plugin_manager.py](objection/commands/plugin_manager.py)
- [objection/console/helpfiles/plugin.load.txt](objection/console/helpfiles/plugin.load.txt)
- [objection/console/helpfiles/plugin.txt](objection/console/helpfiles/plugin.txt)
- [objection/state/api.py](objection/state/api.py)
- [objection/utils/plugin.py](objection/utils/plugin.py)
- [plugins/api/__init__.py](plugins/api/__init__.py)
- [plugins/api/index.js](plugins/api/index.js)
- [tests/commands/test_plugin_manager.py](tests/commands/test_plugin_manager.py)
- [tests/data/plugin/__init__.py](tests/data/plugin/__init__.py)

</details>



This document provides technical guidance on how to extend the Objection framework with custom commands and functionality. Objection's modular architecture allows developers to add new capabilities by extending the command system, implementing additional agent functionality, or creating plugins.

## Command System Architecture

Objection has a hierarchical command system where commands are organized by platform (Android/iOS) and functionality. Understanding this structure is essential before extending the framework.

### Command Structure Overview

```mermaid
graph TD
    CLI["CLI Entry Point<br>objection.console.cli"] -->|dispatches to| CommandSystem["Command System<br>objection/console/commands.py"]
    CommandSystem -->|defines| CommandCategories["Command Categories"]
    CommandCategories -->|includes| Android["Android Commands"]
    CommandCategories -->|includes| iOS["iOS Commands"]
    CommandCategories -->|includes| Generic["Generic Commands"]
    CommandSystem -->|executes via| RPC["RPC Layer"]
    RPC -->|calls into| Agent["Frida Agent<br>agent/src/index.ts"]
    Agent -->|platform specific| AndroidAgent["Android Modules<br>agent/src/android/*.ts"]
    Agent -->|platform specific| iOSAgent["iOS Modules<br>agent/src/ios/*.ts"]
```

Sources: [objection/console/commands.py:1-772](). The command system includes platform-specific commands for Android and iOS as well as generic commands that work on both platforms. Each command ultimately calls into the Frida agent via RPC.

### Command Definition Anatomy

Commands in Objection are defined in a Python dictionary structure with the following elements:

| Element | Description | Required |
|---------|-------------|----------|
| `meta` | Description of the command | Yes |
| `exec` | Function to execute when command is run | Yes, except for command groups |
| `dynamic` | Function returning command completion suggestions | No |
| `flags` | List of command-line flags | No |
| `commands` | Nested subcommands dictionary | Only for command groups |

Sources: [objection/console/commands.py:39-47]()

## Adding New Commands

To extend Objection with new commands, you need to:
1. Create a command handler function
2. Register the command in the command system
3. Implement the corresponding RPC method in the Frida agent if needed

### Command Handler Implementation

Command handlers are Python functions that handle user input, communicate with the Frida agent via RPC, and display results. They typically follow this pattern:

```mermaid
sequenceDiagram
    participant User
    participant CommandHandler as "Command Handler<br>(Python)"
    participant State as "state.connection<br>(Frida RPC)"
    participant Agent as "Frida Agent<br>(JavaScript)"
    
    User->>CommandHandler: Run command with arguments
    CommandHandler->>CommandHandler: Parse arguments
    CommandHandler->>State: Call RPC method
    State->>Agent: Execute in target app
    Agent-->>State: Return results
    State-->>CommandHandler: Process results
    CommandHandler-->>User: Display formatted output
```

Sources: [objection/console/commands.py:48-772]()

### Registering Commands

To add a new command, you need to add an entry to the `COMMANDS` dictionary in `objection/console/commands.py`. Commands can be added to existing categories or as new top-level commands.

For example, to add a new Android-specific command, you would:

1. Create a command handler function in an appropriate module
2. Import the function in `commands.py`
3. Add an entry to the `android` section of the `COMMANDS` dictionary

The command hierarchy can be nested to create logical groupings of related functionality.

Sources: [objection/console/commands.py:288-513]()

## Implementing Frida Agent Functionality

When adding commands that need to execute code within the target application, you'll need to implement corresponding functionality in the Frida agent.

### RPC Method Implementation

```mermaid
graph TD
    CommandHandler["Command Handler<br>(Python)"] -->|calls| StateConnection["state.connection<br>(Frida RPC Bridge)"]
    StateConnection -->|invokes| RPCExport["RPC Export<br>(JavaScript)"]
    RPCExport -->|defined in| AndroidRPC["Android RPC<br>agent/src/rpc/android.ts"]
    RPCExport -->|defined in| iOSRPC["iOS RPC<br>agent/src/rpc/ios.ts"]
    RPCExport -->|defined in| GenericRPC["Generic RPC<br>agent/src/rpc/generic.ts"]
    AndroidRPC -->|calls| Implementation["Implementation<br>agent/src/android/*.ts"]
    iOSRPC -->|calls| iOSImplementation["Implementation<br>agent/src/ios/*.ts"]
    GenericRPC -->|calls| GenericImplementation["Implementation<br>agent/src/generic/*.ts"]
```

Sources: [agent/src/rpc/android.ts:1-95]()

RPC methods in the Frida agent are defined in the appropriate RPC export module:
- `agent/src/rpc/android.ts` for Android-specific functionality
- `agent/src/rpc/ios.ts` for iOS-specific functionality
- `agent/src/rpc/generic.ts` for platform-independent functionality

The actual implementation is typically in separate module files, with the RPC export acting as a facade.

## Plugin System

Objection supports plugins to extend functionality without modifying the core codebase. This is the recommended approach for adding complex functionality.

### Creating a Plugin

A plugin is a Python package that:
1. Contains command handlers following Objection's command pattern
2. Registers commands with Objection's plugin system
3. May include Frida agent scripts

When loaded, plugin commands are integrated into Objection's command system and can be used like built-in commands.

Sources: [objection/console/commands.py:50-58]()

## Best Practices for Extending Objection

1. **Follow Existing Patterns**: Study similar commands to understand the conventions used.
2. **Platform Separation**: Keep Android and iOS functionality separate for maintainability.
3. **Error Handling**: Implement robust error handling in both command handlers and agent code.
4. **Documentation**: Add meaningful `meta` descriptions for commands and include command help.
5. **RPC Design**: Keep RPC methods focused and avoid complex data structures when possible.
6. **Testing**: Test commands on both platforms if they're meant to be cross-platform.

## Example: Adding a Simple Command

Here's a conceptual example of adding a new command to display a message:

1. Create a command handler function in an appropriate module
2. Register the command in the `COMMANDS` dictionary
3. The command doesn't need agent functionality in this simple case

This would result in a new command that can be executed from the Objection console.

For more advanced commands that interact with the target application, you would also need to:

1. Add an RPC method to the appropriate RPC export module
2. Implement the functionality in a platform-specific module
3. Connect the command handler to the RPC method

## Example: Adding a Complex Agent-Based Command

For a command that performs complex operations on the target device, such as monitoring a new API:

1. Implement the monitoring functionality in the agent
2. Export an RPC method to control the monitoring
3. Create a command handler that uses the RPC method
4. Register the command in the appropriate category

The command handler would manage starting, stopping, and displaying results from the monitoring process.

## Conclusion

Extending Objection involves understanding its command system architecture and potentially its Frida agent's RPC system. By following the patterns established in the existing codebase, you can add powerful new functionality to the framework, either directly or through the plugin system.

## 10.1. Plugin System

Objection's plugin system allows for dynamic loading of external modules to extend its capabilities. Plugins are Python packages that can define new commands, inject custom Frida scripts, and even register new HTTP API endpoints. This provides a flexible way to add specialized functionality without modifying the core Objection codebase.

The core of the plugin system is the `Plugin` abstract base class [objection/utils/plugin.py:9-10](), which provides the necessary infrastructure for script source resolution, Frida session injection, and HTTP API blueprint registration. Plugins are loaded using the `plugin_manager.load_plugin` function [objection/commands/plugin_manager.py:11-59](), which handles dynamic module import, namespace assignment, and integration into the `COMMANDS` dictionary [objection/console/commands.py:57-58]().

For details, see [Plugin System](#10.1).

Sources:
- [objection/utils/plugin.py:9-10]()
- [objection/commands/plugin_manager.py:11-59]()
- [objection/console/commands.py:57-58]()
- [objection/console/helpfiles/plugin.load.txt:1-16]()
- [objection/console/helpfiles/plugin.txt:1]()
- [objection/state/api.py:11-24]()
- [plugins/api/__init__.py:6-64]()
- [plugins/api/index.js:1-4]()
- [tests/commands/test_plugin_manager.py:10-37]()
- [tests/data/plugin/__init__.py:16-57]()

## 10.2. Custom Scripts and Code Generation

Beyond structured plugins, Objection provides mechanisms for running arbitrary JavaScript code and utilities for generating common hooking patterns. The `evaluate` command allows users to execute custom Frida scripts directly within the attached application's context. This is powered by an agent-side evaluator, `custom.ts`, which handles the execution of user-provided JavaScript.

For scenarios requiring persistent or background execution, the `load_background` command can inject and run Frida scripts in the background. Furthermore, Objection includes code generation utilities, such as `javahookmanager.js` and `objchookmanager.js`, which assist in creating common hooking patterns for Android and iOS applications, respectively.

For details, see [Custom Scripts and Code Generation](#10.2).

Sources:
- [objection/commands/plugin_manager.py:1-59]()
- [objection/utils/plugin.py:1-119]()
- [tests/data/plugin/__init__.py:1-57]()

---

