<!-- source: DeepWiki mcp.deepwiki.com · repo snare/voltron · page 6 Views · fetched 2026-11-16 -->

# Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/main.py](voltron/main.py)
- [voltron/view.py](voltron/view.py)

</details>



This document provides an overview of the view system in Voltron, which is responsible for displaying debugging information to users. Views are client-side components that request data from the Voltron server and render it in various formats. For information about specific view types like the register view or memory view, see the corresponding subpages ([Register View](#6.1), [Memory View](#6.2), etc.).

## View System Architecture

The view system in Voltron is built around a class hierarchy that provides increasing levels of functionality for displaying debugging information. All views inherit from the base `VoltronView` class, with many specialized views extending the `TerminalView` class for terminal-based display.

```mermaid
classDiagram
    class VoltronView {
        +build_config()
        +render()
        +setup()
        +cleanup()
        +build_requests()
    }
    
    class TerminalView {
        +init_window()
        +clear()
        +render()
        +do_render()
        +handle_key()
        +run()
    }
    
    class RegisterView {
        +build_requests()
        +render()
    }
    
    class MemoryView {
        +build_requests()
        +render()
    }
    
    class DisasmView {
        +build_requests()
        +render()
    }
    
    class StackView {
        +build_requests()
        +render()
    }
    
    class BreakpointsView {
        +build_requests()
        +render()
    }
    
    class BacktraceView {
        +build_requests()
        +render()
    }
    
    VoltronView <|-- TerminalView
    TerminalView <|-- RegisterView
    TerminalView <|-- MemoryView
    MemoryView <|-- StackView
    TerminalView <|-- DisasmView
    TerminalView <|-- BreakpointsView
    TerminalView <|-- BacktraceView
```

Sources: [voltron/view.py:126-241](), [voltron/view.py:243-464]()

## View and Client Communication

Views interact with the debugger through the Voltron client, which communicates with the server to retrieve information. This separation allows views to focus on rendering data without needing to understand the debugger-specific implementation details.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "View (Terminal)" as view
    participant "Client" as client
    participant "Server" as server
    participant "Debugger Adaptor" as adaptor
    
    user->>view: Start view
    view->>client: initialize client
    view->>view: setup()
    view->>client: start(build_requests, render)
    client->>server: send_request()
    server->>adaptor: dispatch_request()
    adaptor-->>server: data
    server-->>client: response
    client-->>view: render(results)
    view-->>user: Display information
    
    user->>view: Key press
    view->>view: handle_key()
    view->>client: update()
    client->>server: send_request()
    server->>adaptor: dispatch_request()
    adaptor-->>server: data
    server-->>client: response
    client-->>view: render(results)
    view-->>user: Display updated information
```

Sources: [voltron/view.py:383-411](), [voltron/view.py:414-464]()

## Base View Class

The `VoltronView` class serves as the foundation for all views in Voltron. It provides the basic structure and functionality that all views share, including:

- Configuration handling
- Basic rendering capabilities
- Client initialization
- Window event handling

```mermaid
classDiagram
    class VoltronView {
        +view_type: String
        +block: Boolean
        +supports_blocking: Boolean
        +client: Client
        +config: Configuration
        
        +add_generic_arguments(sp)
        +configure_subparser(subparsers)
        +build_config()
        +render(results)
        +setup()
        +cleanup()
        +sigwinch_handler(sig, stack)
    }
```

Key aspects of `VoltronView`:

- **Blocking Mode**: Views may or may not support blocking mode, which affects how requests are handled differently between debuggers like LLDB (non-blocking) and GDB (blocking).
- **Configuration**: Views combine global, view-specific, and named configurations, with command-line options taking precedence.
- **Event Handling**: The base view sets up window resize event handling.

Sources: [voltron/view.py:126-242]()

## Terminal View

Most Voltron views extend the `TerminalView` class, which provides terminal-specific rendering capabilities using the `blessed` library:

```mermaid
classDiagram
    class TerminalView {
        +t: Terminal
        +fmt_body: String
        +scroll_offset: Integer
        
        +init_window()
        +clear()
        +render(results)
        +do_render(error)
        +window_size()
        +colour(text, colour, background, attrs)
        +format_header_footer(c)
        +pad_body()
        +truncate_body()
        +run()
        +handle_key(key)
        +exit()
        +page_up()
        +page_down()
        +line_up()
        +line_down()
        +reset()
    }
```

The `TerminalView` adds:

- **Terminal Management**: Handles terminal initialization, cursor visibility, and cleanup.
- **Rendering**: Provides methods for rendering with headers, footers, and body content.
- **Input Handling**: Manages keyboard input for navigation and control.
- **Scrolling**: Supports scrolling through content that's larger than the viewport.

Sources: [voltron/view.py:243-464]()

## View Registration and Initialization

Views are registered as plugins and initialized through the command-line interface. The `main.py` file handles this process:

1. The Plugin Manager discovers and registers all view plugins
2. Each view plugin configures its own subparser for command-line arguments
3. When a view is selected, the appropriate view class is instantiated with arguments and configuration
4. The view's `run()` method is called to start the view

Sources: [voltron/main.py:15-53]()

## View Lifecycle

```mermaid
flowchart TD
    A["main() Entry Point"] --> B["Register View Plugins"]
    B --> C["Parse Command Line Arguments"]
    C --> D["Instantiate Selected View"]
    D --> E["Initialize Client"]
    E --> F["Build Config"]
    F --> G["Setup View"]
    G --> H["Run View Loop"]
    H --> I["Handle Key Input"]
    I --> J{Key?}
    J --> |"Exit Key"| K["Cleanup View"]
    J --> |"Navigation Key"| L["Update View"]
    L --> H
    J --> |"Other Input"| H
```

The view lifecycle consists of:

1. **Initialization**: View objects are created with configuration and command-line arguments
2. **Setup**: The view performs any necessary setup like initializing the terminal
3. **Running**: The view enters its main event loop, handling input and rendering updates
4. **Cleanup**: When the view exits, it performs cleanup like restoring the terminal state

Sources: [voltron/view.py:164-196](), [voltron/view.py:390-439]()

## View Configuration

Views in Voltron have a flexible configuration system that combines multiple sources:

1. **Base configuration**: Common settings for all views
2. **View-specific configuration**: Settings that apply to a specific view type
3. **Named configuration**: Optional configurations that can be selected by name
4. **Command-line overrides**: Arguments that override configuration settings

Configuration controls aspects like headers, footers, key mappings, colors, and display formatting. Views build their effective configuration by starting with the base configuration and applying each layer of overrides.

Sources: [voltron/view.py:198-226]()

## View Rendering

Terminal views in Voltron follow a consistent rendering pattern:

1. Generate content for the body
2. Format the body with padding and truncation to fit the terminal
3. Add headers and footers if configured
4. Apply colors and formatting
5. Display the result

The rendering process handles terminal size constraints, scrolling, and ANSI color sequences. It tries to provide a consistent user experience across different terminal sizes and content types.

Sources: [voltron/view.py:272-381]()

## Input Handling

Terminal views capture and process keyboard input for navigation and control:

```mermaid
flowchart TD
    A["run() Main Loop"] --> B["Capture Key Input"]
    B --> C["handle_key()"]
    C --> D{"Map Key to Function"}
    D --> |"No Mapping"| A
    D --> |"Mapped to Function"| E["Call Function"]
    E --> F{"Function Type"}
    F --> |"exit()"| G["Exit View"]
    F --> |"page_up()/page_down()"| H["Change scroll_offset"]
    F --> |"line_up()/line_down()"| I["Change scroll_offset"]
    F --> |"reset()"| J["Reset scroll_offset"]
    H --> K["client.update()"]
    I --> K
    J --> K
    K --> A
```

Key mappings are defined in the view configuration and can be customized. The default mappings typically include:
- Exit keys (q, Ctrl+C)
- Navigation keys (arrows, Page Up/Down)
- Control keys (r for reset)

Sources: [voltron/view.py:414-464]()

## Adding Custom Views

To create a custom view, developers need to:

1. Create a class that inherits from `VoltronView` or `TerminalView`
2. Implement the required methods:
   - `build_requests()`: Define what data to request from the server
   - `render(results)`: Process the results and display them
3. Register the view as a plugin using the Voltron plugin system

Custom views can access all the functionality of the base view classes while providing specialized rendering for specific types of debugging information.

Sources: [voltron/view.py:126-242](), [voltron/view.py:383-388]()

## View Types

Voltron includes several built-in view types:

| View Type | Description | Details |
|-----------|-------------|---------|
| Register View | Displays CPU registers | [Register View](#6.1) |
| Memory View | Shows memory contents | [Memory View](#6.2) |
| Stack View | Displays stack memory | [Stack View](#6.3) |
| Disassembly View | Shows disassembled code | [Disassembly View](#6.4) |
| Breakpoints View | Lists active breakpoints | [Other Views](#6.5) |
| Backtrace View | Shows call stack | [Other Views](#6.5) |

Each view type specializes in rendering a specific kind of debugging information, with custom formatting and interaction appropriate for that data type.

---

