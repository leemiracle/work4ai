<!-- source: DeepWiki mcp.deepwiki.com · repo prompt-toolkit/python-prompt-toolkit · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CHANGELOG](CHANGELOG)
- [README.rst](README.rst)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/pages/getting_started.rst](docs/pages/getting_started.rst)
- [docs/pages/related_projects.rst](docs/pages/related_projects.rst)
- [docs/pages/tutorials/repl.rst](docs/pages/tutorials/repl.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [src/prompt_toolkit/__init__.py](src/prompt_toolkit/__init__.py)

</details>



Python prompt_toolkit is a library for building powerful interactive command line and terminal applications in Python. It provides a flexible, feature-rich alternative to the standard GNU readline library, supporting everything from simple input prompts to complex full-screen terminal interfaces.

This overview introduces the core concepts and architecture of prompt_toolkit. For installation instructions, see [Installation and Setup](#1.1). For detailed explanations of terminology used throughout the documentation, see [Key Concepts and Terminology](#1.2).

## Purpose and Scope

Prompt_toolkit serves several key purposes:

- Creating interactive command-line interfaces with advanced features
- Building full-screen text-based applications 
- Handling complex user input with features like syntax highlighting, autocompletion, and validation
- Facilitating cross-platform terminal applications that work on Linux, macOS, Windows, and other systems

The library is designed to be both simple to use for basic applications and highly customizable for complex interfaces.

Sources: [README.rst:8-14](), [README.rst:27-51](), [docs/index.rst:1-39]()

## Key Features

The following features distinguish prompt_toolkit from other terminal interface libraries:

| Feature Category | Capabilities |
|------------------|-------------|
| Text Rendering | Syntax highlighting, formatting, colors, styled text |
| Input Handling | Multi-line editing, Emacs/Vi key bindings, history navigation |
| Advanced UI | Autocompletion menus, validation, tooltips, dialogs |
| Interaction | Mouse support, selection for copy/paste, bracketed paste |
| Architecture | No global state, composable components, event-driven |
| Extensions | Progress bars, dialogs, full-screen applications |
| Platform Support | Works on Linux, macOS, Windows, BSD systems |

The library is pure Python with minimal dependencies (only Pygments for syntax highlighting and wcwidth for character width calculation).

Sources: [README.rst:34-51](), [docs/index.rst:14-38]()

## Architecture Overview

### High-Level Component Architecture

```mermaid
graph TD
    subgraph "Core Components"
        Application["Application"]
        PromptSession["PromptSession"]
        KeyBindings["Key Bindings"]
        Style["Style"]
    end

    subgraph "UI Components"
        Layout["Layout System"]
        Container["Containers"]
        Control["Controls"]
        Window["Windows"]
        Buffer["Buffer"]
        Document["Document"]
    end

    subgraph "Input/Output"
        Input["Input"]
        Output["Output"]
        FormattedText["Formatted Text"]
        TerminalRenderer["Renderer"]
    end

    subgraph "Features"
        Completion["Completion"]
        Validation["Validation"]
        History["History"]
        AutoSuggest["Auto-Suggestion"]
        ProgressBar["Progress Bar"]
    end

    Application --> Layout
    Application --> KeyBindings
    Application --> Style
    Application --> Input
    Application --> Output
    Application --> Buffer

    PromptSession --> Application
    PromptSession --> Completion
    PromptSession --> Validation
    PromptSession --> History
    PromptSession --> AutoSuggest

    Layout --> Container
    Container --> Window
    Container --> Control
    Window --> Control
    Control --> Buffer
    Buffer --> Document

    Output --> FormattedText
    Output --> TerminalRenderer
```

The diagram above illustrates the main architectural components of prompt_toolkit. At the center is the `Application` class, which orchestrates all other components. The `PromptSession` provides a high-level interface built on top of the `Application` with additional features like completion and history.

Sources: [src/prompt_toolkit/__init__.py:1-15](), [README.rst:27-33]()

### Core Components

The foundation of prompt_toolkit consists of these core components:

1. **Application**: The central controller managing all aspects of a prompt_toolkit application
2. **PromptSession**: A higher-level interface for creating interactive prompts
3. **Key Bindings**: Handles keyboard input and mapping to actions
4. **Style**: Controls the visual appearance of text and UI elements

For more details on these components, see [Core Components](#2).

Sources: [src/prompt_toolkit/__init__.py:27-52]()

### User Input and Data Flow

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Input" as Input
    participant "KeyProcessor" as KeyProcessor
    participant "KeyBindings" as KeyBindings
    participant "Buffer" as Buffer
    participant "Application" as Application
    participant "Renderer" as Renderer
    participant "Output" as Output
    participant "Terminal" as Terminal

    User->>Input: Type keys
    Input->>KeyProcessor: Process key presses
    KeyProcessor->>KeyBindings: Check for bindings
    
    alt Has key binding
        KeyBindings->>Buffer: Modify buffer (edit text)
    else Default handling
        KeyProcessor->>Buffer: Default action
    end
    
    Buffer->>Application: Buffer changed
    Application->>Renderer: Request render
    Renderer->>Output: Format with styles
    Output->>Terminal: VT100 escape sequences
    Terminal->>User: Visual feedback
```

This sequence diagram shows how user input flows through the system. When a user types, the `Input` system captures keystrokes, the `KeyProcessor` checks for matching key bindings, and the appropriate action is taken to modify the `Buffer`. The `Application` then triggers a render cycle, where the `Renderer` converts the current state to formatted output, which is sent to the terminal.

Sources: [docs/pages/getting_started.rst:20-46]()

## Usage Patterns

Prompt_toolkit can be used in several ways, depending on your application's complexity:

### Simple Prompts

For simple input collection, use the `prompt()` function:

```python
from prompt_toolkit import prompt

text = prompt("Enter something: ")
print(f"You entered: {text}")
```

This basic example already includes features like history navigation and editing capabilities.

### Formatted Text Output

To print styled text to the terminal:

```python
from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import HTML

print_formatted_text(HTML("<b>Bold text</b> and <i>italic text</i>"))
```

### Full-Screen Applications

For complex interfaces, you'll work with the `Application` class and define a custom layout:

```python
from prompt_toolkit.application import Application
from prompt_toolkit.layout import Layout
# ... more imports

layout = Layout(...)  # Define your UI layout
app = Application(layout=layout, key_bindings=kb)
app.run()
```

For more detailed examples of usage patterns, see the tutorials section, particularly [Build an SQLite REPL](#3).

Sources: [docs/pages/getting_started.rst:48-84](), [docs/pages/tutorials/repl.rst:16-342]()

## UI Component Hierarchy

```mermaid
graph TD
    subgraph "Layout Structure"
        Layout["Layout"] --> Container["Container"]
        Container --> HSplit["HSplit"]
        Container --> VSplit["VSplit"]
        Container --> Float["FloatContainer"]
        Container --> Window["Window"]
        
        HSplit --> Window1["Window"]
        VSplit --> Window2["Window"]
        Float --> Window3["Window"]
        
        Window --> Control["UIControl"]
        Control --> BufferControl["BufferControl"]
        Control --> FormattedTextControl["FormattedTextControl"]
        
        BufferControl --> Buffer["Buffer"]
        Buffer --> Document["Document"]
    end
    
    subgraph "Widgets"
        TextArea["TextArea"] -.-> BufferControl
        Button["Button"] -.-> FormattedTextControl
        Frame["Frame"] -.-> Container
        Dialog["Dialog"] -.-> Float
    end
```

This diagram shows the hierarchy of UI components. The `Layout` manages a tree of `Container` objects that can contain `Window` objects. Each `Window` hosts a `UIControl` that generates content. Higher-level widgets implement the `__pt_container__` protocol to provide reusable UI components.

Sources: [docs/pages/getting_started.rst:33-41]()

## Text Formatting System

Prompt_toolkit provides a flexible system for formatting and styling text. Various input formats (plain strings, ANSI escape sequences, HTML-like markup, Pygments tokens) are converted to a standardized `FormattedText` representation. This, along with styling information, is used by the renderer to produce the final output.

| Input Format | Description | Example |
|--------------|-------------|---------|
| Plain String | Simple text without styling | `"Hello, world"` |
| ANSI String | Text with ANSI escape codes | `"\x1b[31mRed text\x1b[0m"` |
| HTML | HTML-like markup | `"<b>Bold</b> <i>italic</i>"` |
| Style/Text Tuples | Explicit styling | `[("class:red", "Red text")]` |

For detailed information on styling, see [Styles and Formatting](#2.4).

Sources: [docs/pages/tutorials/repl.rst:185-226]()

## System Requirements

Prompt_toolkit is designed to be cross-platform and runs on:

- **Operating Systems**: Linux, macOS, Windows, BSD
- **Python Versions**: Python 3.6 and newer (Python 2.6-3.x is supported in prompt_toolkit 2.0)
- **Dependencies**: 
  - Pygments (optional, for syntax highlighting)
  - wcwidth (for character width calculation)

Sources: [docs/index.rst:30-38](), [README.rst:58-67]()

## Related Projects

Several notable applications are built using prompt_toolkit:

- **ptpython**: An enhanced interactive Python shell
- **pyvim**: A pure Python Vim implementation
- **pymux**: A terminal multiplexer (like tmux) in Python

For more related projects, see [Related Projects](#1.3).

Sources: [docs/index.rst:40-40](), [docs/pages/related_projects.rst:1-12](), [README.rst:17-21]()

## Getting Started

To get started with prompt_toolkit, install it via pip:

```
pip install prompt_toolkit
```

For Conda users:

```
conda install -c conda-forge prompt_toolkit
```

After installation, explore the various components starting with basic prompts and gradually moving to more complex interfaces. The subsequent pages in this documentation provide detailed guidance for each aspect of the library.

Sources: [docs/pages/getting_started.rst:6-18](), [README.rst:56-67]()

---

