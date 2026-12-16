# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [README.rst](README.rst)
- [docs/index.rst](docs/index.rst)
- [docs/pages/getting_started.rst](docs/pages/getting_started.rst)
- [docs/pages/related_projects.rst](docs/pages/related_projects.rst)
- [docs/pages/tutorials/repl.rst](docs/pages/tutorials/repl.rst)
- [examples/prompts/multiline-autosuggest.py](examples/prompts/multiline-autosuggest.py)
- [pyproject.toml](pyproject.toml)
- [tox.ini](tox.ini)

</details>



This page details how to install the prompt_toolkit library and set up your environment for prompt-based and full-screen terminal applications. For information about the general architecture and key concepts, see [Overview](#1).

## Purpose and Scope

This guide covers:
- System requirements for running prompt_toolkit
- Installation methods
- Dependencies
- Basic verification of installation
- Common setup configurations

Sources: [README.rst:56-67](), [docs/pages/getting_started.rst:6-17]()

## System Requirements

### Supported Python Versions

prompt_toolkit requires **Python 3.8 or newer**. 

Note: If you need to work with Python 2.6-3.x, use prompt_toolkit version 2.0 instead of the current version 3.0.

### Supported Operating Systems

prompt_toolkit is cross-platform and runs on:
- Linux
- macOS (OS X)
- FreeBSD
- OpenBSD
- Windows

Windows support is optimized for Windows 10 or newer, which supports VT100 escape sequences. On older Windows versions, the library falls back to Win32 APIs for color and cursor movements, providing a best-effort experience.

Sources: [README.rst:71-81](), [docs/index.rst:30-38](), [pyproject.toml:23-26](), [.github/workflows/test.yaml:16-17]()

## Installation Process

```mermaid
flowchart TB
    subgraph "Installation Methods"
        pip["pip install\nprompt_toolkit"]
        conda["conda install -c conda-forge\nprompt_toolkit"]
    end

    subgraph "Dependencies"
        required["Required:\nwcwidth"]
        optional["Optional:\nPygments (for syntax highlighting)"]
    end

    pip --> required
    conda --> required
    pip -.-> optional
    conda -.-> optional

    required --> verify["Verify Installation:\nSimple prompt example"]
    optional --> verify
```

Sources: [README.rst:56-67](), [docs/pages/getting_started.rst:6-17]()

## Installation Methods

### Using pip (recommended)

The simplest way to install prompt_toolkit is using pip:

```
pip install prompt_toolkit
```

### Using conda

For Anaconda/Miniconda environments:

```
conda install -c conda-forge prompt_toolkit
```

Sources: [README.rst:56-67](), [docs/pages/getting_started.rst:6-17]()

## Dependencies

### Required Dependencies

- **wcwidth**: Determines the display width of Unicode characters, enabling proper handling of wide characters (e.g., Chinese, Japanese, Korean).

### Optional Dependencies

- **Pygments**: Provides syntax highlighting capabilities. Required if you want to use syntax highlighting in your prompts or applications.

Install Pygments with:
```
pip install pygments
```

Sources: [README.rst:125-127](), [pyproject.toml:24-26]()

## Environment Configuration Relationships

```mermaid
graph TD
    subgraph "Installation Components"
        prompt_toolkit["prompt_toolkit Package"]
        wcwidth["wcwidth Library"]
        pygments["Pygments Library"]
    end

    subgraph "Core Components"
        Application["Application Class"]
        PromptSession["PromptSession Class"]
        KeyBindings["KeyBindings System"]
    end

    subgraph "UI Components"
        Layout["Layout System"]
        Terminal["Terminal Interface"]
        FormattedText["Formatted Text"]
    end

    prompt_toolkit --> Application
    prompt_toolkit --> PromptSession
    prompt_toolkit --> KeyBindings
    prompt_toolkit --> Layout
    prompt_toolkit --> Terminal
    prompt_toolkit --> FormattedText
    
    wcwidth --> Terminal
    wcwidth --> Layout
    
    pygments --> FormattedText
```

Sources: [README.rst:32-50](), [docs/index.rst:14-29]()

## Verifying Installation

After installation, you can verify that prompt_toolkit is working correctly by running a simple example:

```python
from prompt_toolkit import prompt

if __name__ == '__main__':
    answer = prompt('Give me some input: ')
    print('You said: {}'.format(answer))
```

This example creates a simple prompt that accepts user input and displays it.

Sources: [README.rst:86-96](), [docs/pages/getting_started.rst:51-60]()

## Basic Usage Scenarios

prompt_toolkit can be used in various ways, from simple input prompts to full-screen applications:

| Usage Scenario | Description | Entry Point |
|----------------|-------------|-------------|
| Simple prompt | Read input from user with minimal customization | `prompt()` function |
| Interactive prompt | Input with history, completion, syntax highlighting | `PromptSession` class |
| Full-screen app | Complex terminal UIs with multiple windows | `Application` class |
| Remote access | Applications accessible via SSH/Telnet | `Application` class with server component |

```mermaid
graph LR
    subgraph "Usage Complexity"
        direction TB
        Simple["Simple Prompt"] --> Interactive["Interactive Prompt"]
        Interactive --> FullScreen["Full-Screen Application"]
        FullScreen --> Remote["Remote Access Application"]
    end

    subgraph "Code Entry Points"
        prompt_func["prompt() Function"]
        PromptSession["PromptSession Class"]
        Application["Application Class"]
        SSHApp["SSHServer Class"]
    end

    Simple --> prompt_func
    Interactive --> PromptSession
    FullScreen --> Application
    Remote --> SSHApp
```

Sources: [docs/pages/getting_started.rst:20-46](), [docs/pages/tutorials/repl.rst:16-70]()

## Next Steps

After installation and basic setup, you may want to explore:

- [Key Concepts and Terminology](#1.2) to understand the fundamental concepts of prompt_toolkit
- [Core Components](#2) to learn about the architectural components
- [Basic Usage](#3) for common everyday use cases

A good way to learn is by examining the examples in the repository and gradually incorporating features into your applications.

Sources: [docs/pages/getting_started.rst:63-84]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CHANGELOG](CHANGELOG)
- [README.rst](README.rst)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/pages/asking_for_input.rst](docs/pages/asking_for_input.rst)
- [docs/pages/full_screen_apps.rst](docs/pages/full_screen_apps.rst)
- [docs/pages/getting_started.rst](docs/pages/getting_started.rst)
- [docs/pages/printing_text.rst](docs/pages/printing_text.rst)
- [docs/pages/reference.rst](docs/pages/reference.rst)
- [docs/pages/related_projects.rst](docs/pages/related_projects.rst)
- [docs/pages/tutorials/repl.rst](docs/pages/tutorials/repl.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/print-text/pygments-tokens.py](examples/print-text/pygments-tokens.py)
- [src/prompt_toolkit/__init__.py](src/prompt_toolkit/__init__.py)

</details>



This page explains the fundamental concepts and specialized terminology used throughout the prompt_toolkit library. Understanding these core concepts will help you work with the library more effectively, whether you're building simple prompts or complex full-screen applications.

For installation instructions, see [Installation and Setup](#1.1). For detailed component explanations, see [Core Components](#2).

## Architectural Overview

prompt_toolkit is organized around a layered architecture that provides flexibility in building terminal applications. At its core, the library consists of several key components that work together to create interactive terminal interfaces.

```mermaid
flowchart TD
    subgraph "Core Components"
        Application["Application<br>Central Controller"]
        PromptSession["PromptSession<br>High-level Interface"]
        KeyBindings["KeyBindings<br>User Input Handling"]
        Style["Style<br>Visual Appearance"]
    end

    subgraph "Text Management"
        Buffer["Buffer<br>Editable Text"]
        Document["Document<br>Text State"]
        Clipboard["Clipboard<br>Copy/Paste"]
    end

    subgraph "Input/Output"
        Input["Input<br>Key Events"]
        Output["Output<br>Terminal Display"]
        FormattedText["FormattedText<br>Styled Content"]
    end

    subgraph "UI Components"
        Layout["Layout<br>Container Structure"]
        Window["Window<br>Viewport"]
        Container["Container<br>UI Organization"]
        UIControl["UIControl<br>Content Generation"]
    end

    Application --> Layout
    Application --> KeyBindings
    Application --> Input
    Application --> Output
    PromptSession --> Application
    Buffer --> Document
    Layout --> Container
    Container --> Window
    Window --> UIControl
    UIControl --> Buffer
    Output --> FormattedText
```

Sources:
- [python-prompt-toolkit Architecture Overview diagram from provided info]()
- [src/prompt_toolkit/__init__.py:27-53]()
- [docs/pages/full_screen_apps.rst:32-62]()

## Application and Sessions

### Application

The `Application` class is the central controller for any prompt_toolkit interface. It brings together all the components needed for a functioning terminal application:

- Layout management
- Key binding handling
- Input and output processing
- Focus management
- Event handling

```python
from prompt_toolkit import Application

app = Application(
    layout=my_layout,
    key_bindings=my_key_bindings,
    full_screen=True
)
app.run()
```

An application instance can be accessed globally through the `get_app()` function, which returns the active application.

### PromptSession

The `PromptSession` class provides a higher-level, more user-friendly interface for common input scenarios. It wraps an `Application` with sensible defaults for creating input prompts.

```python
from prompt_toolkit import PromptSession

session = PromptSession()
text = session.prompt('> ')
```

Using a `PromptSession` is beneficial when you need to collect multiple inputs because it:
- Maintains input history between calls
- Preserves completion, validation, and styling settings
- Provides a simpler API than directly using `Application`

Sources:
- [docs/pages/asking_for_input.rst:38-70]()
- [docs/pages/full_screen_apps.rst:32-45]()
- [docs/pages/tutorials/repl.rst:38-54]()

## Input and Output Flow

The input and output processing in prompt_toolkit follows a specific flow that transforms user keystrokes into application actions and renders the user interface.

```mermaid
sequenceDiagram
    participant User
    participant Input as "Input System"
    participant KeyProcessor as "Key Processor"
    participant KeyBindings as "Key Bindings"
    participant Buffer as "Buffer"
    participant Application as "Application"
    participant Renderer as "Renderer"
    participant Output as "Output System"
    participant Terminal as "Terminal"

    User->>Input: Types key
    Input->>KeyProcessor: Process keystroke
    KeyProcessor->>KeyBindings: Check for binding
    
    alt Has matching binding
        KeyBindings->>Buffer: Execute action
    else Default handling
        KeyProcessor->>Buffer: Default action
    end
    
    Buffer->>Application: Buffer changed
    Application->>Renderer: Request render
    Renderer->>Output: Formatted content
    Output->>Terminal: VT100 sequences
    Terminal->>User: Visual feedback
```

This diagram illustrates how:
1. User input is captured by the `Input` system
2. The `KeyProcessor` checks for matching key bindings
3. Actions modify the `Buffer` content
4. The `Application` triggers a rendering cycle
5. The `Renderer` generates formatted output
6. The `Output` system sends terminal sequences

Sources:
- [User Input and Data Flow diagram from provided info]()
- [docs/pages/full_screen_apps.rst:65-89]()

## Document and Buffer

### Document

A `Document` represents immutable text content with a cursor position. It provides methods for text analysis and manipulation without changing the original text, such as:

- Finding word boundaries
- Getting current line
- Analyzing text before/after cursor
- Text selection operations

### Buffer

A `Buffer` is an editable container for text that wraps a `Document`. It manages:

- Text content and editing operations
- Cursor position
- Selection state
- Undo/redo history
- Read-only status

The difference between `Document` and `Buffer` is that `Document` is immutable, while `Buffer` is mutable and maintains state across edits.

```mermaid
classDiagram
    class Document {
        +text: str
        +cursor_position: int
        +current_line()
        +text_before_cursor()
        +text_after_cursor()
        +lines: List[str]
    }
    
    class Buffer {
        +text: str
        +cursor_position: int
        +document: Document
        +history: History
        +completer: Completer
        +insert_text()
        +delete_before_cursor()
        +delete_after_cursor()
        +accept_handler
    }
    
    Buffer o-- Document : contains
```

Sources:
- [docs/pages/reference.rst:20-31]()
- [docs/pages/full_screen_apps.rst:377-424]()

## Formatted Text

prompt_toolkit uses "formatted text" as a central concept for displaying styled text. There are multiple ways to represent formatted text:

1. **HTML-like markup**:
   ```python
   from prompt_toolkit.formatted_text import HTML
   HTML("<b>Bold</b> <i>italic</i> <u>underlined</u>")
   ```

2. **ANSI escape sequences**:
   ```python
   from prompt_toolkit.formatted_text import ANSI
   ANSI("\x1b[31mRed text\x1b[0m")
   ```

3. **Style/text tuples**:
   ```python
   from prompt_toolkit.formatted_text import FormattedText
   FormattedText([
       ('class:header', 'Header'),
       ('class:body', ' Body text')
   ])
   ```

4. **Pygments tokens**:
   ```python
   from prompt_toolkit.formatted_text import PygmentsTokens
   from pygments.token import Token
   PygmentsTokens([(Token.Keyword, 'print'), (Token.Text, '("Hello")')])
   ```

```mermaid
flowchart LR
    subgraph "Input Formats"
        String["Plain String"]
        HTML["HTML Markup"]
        ANSI["ANSI Sequences"]
        Tuples["Style/Text Tuples"]
        Pygments["Pygments Tokens"]
    end
    
    subgraph "Core Representation"
        FormattedText["FormattedText<br>List of (style, text) tuples"]
    end
    
    subgraph "Output Processing"
        Renderer["Renderer"]
        VT100["VT100 Output"]
    end
    
    String --> FormattedText
    HTML --> FormattedText
    ANSI --> FormattedText
    Tuples --> FormattedText
    Pygments --> FormattedText
    
    FormattedText --> Renderer
    Renderer --> VT100
```

Sources:
- [docs/pages/printing_text.rst:22-226]()
- [Text Formatting System diagram from provided info]()
- [examples/print-text/pygments-tokens.py:1-46]()

## Styling

Styles define how text appears in the terminal (colors, bold, italic, etc.). The `Style` class is used to create styles:

```python
from prompt_toolkit.styles import Style

style = Style.from_dict({
    'header': 'bold #ff0000',
    'body': 'italic #00ff00',
    'footer': 'underline #0000ff'
})
```

Style strings can include:
- Colors (named colors, ANSI colors, or hex values)
- Text attributes (bold, italic, underline)
- Background colors (with `bg:` prefix)

Style can be applied to UI components or formatted text:

```python
print_formatted_text(
    HTML("<header>Title</header>"),
    style=style
)
```

Style strings follow a specific syntax:
- `bold italic #ff0000 bg:#00ff00` - Bold italic red text on green background
- `bg:blue fg:white underline` - White underlined text on blue background

Sources:
- [docs/pages/asking_for_input.rst:119-158]()
- [docs/pages/reference.rst:79-89]()

## Layout System

The layout system defines the visual structure of an application. It consists of a hierarchical arrangement of containers and controls.

```mermaid
classDiagram
    class Container {
        +preferred_width()
        +preferred_height()
        +write_to_screen()
        +children
    }
    
    class Layout {
        +container: Container
        +focused_element
        +focus(element)
    }
    
    class Window {
        +content: UIControl
        +width: Dimension
        +height: Dimension
        +wrap_lines: bool
    }
    
    class HSplit {
        +children: List[Container]
    }
    
    class VSplit {
        +children: List[Container]
    }
    
    class FloatContainer {
        +content: Container
        +floats: List[Float]
    }
    
    class UIControl {
        +get_content()
        +get_key_bindings()
    }
    
    class BufferControl {
        +buffer: Buffer
    }
    
    class FormattedTextControl {
        +text: FormattedText
    }
    
    Layout o-- Container : contains
    Container <|-- Window : is-a
    Container <|-- HSplit : is-a
    Container <|-- VSplit : is-a
    Container <|-- FloatContainer : is-a
    Window o-- UIControl : contains
    UIControl <|-- BufferControl : is-a
    UIControl <|-- FormattedTextControl : is-a
```

### Containers

Containers arrange the layout by defining regions on the screen:

- **HSplit**: Horizontal split, stacks children vertically
- **VSplit**: Vertical split, arranges children horizontally
- **FloatContainer**: A container with floating windows on top
- **Window**: A container that can display a UIControl

### Controls

Controls generate the actual content displayed in a window:

- **BufferControl**: Displays and edits a Buffer's content
- **FormattedTextControl**: Displays formatted text

### Creating Layouts

A basic layout example:

```python
from prompt_toolkit.layout import HSplit, VSplit, Window
from prompt_toolkit.layout.controls import BufferControl, FormattedTextControl

# Create a vertical split with two windows
layout = Layout(
    VSplit([
        Window(content=BufferControl(buffer=my_buffer)),
        Window(width=1, char='|'),  # Separator
        Window(content=FormattedTextControl(text='Info Panel'))
    ])
)

app = Application(layout=layout)
```

Sources:
- [docs/pages/full_screen_apps.rst:91-236]()
- [UI Component Hierarchy diagram from provided info]()

## Key Bindings

Key bindings map keyboard input to actions. They are organized into `KeyBindings` objects.

```python
from prompt_toolkit.key_binding import KeyBindings

kb = KeyBindings()

@kb.add('c-q')  # Ctrl+Q
def exit_(event):
    """Exit the application."""
    event.app.exit()

@kb.add('c-a')  # Ctrl+A
def select_all(event):
    """Select all text."""
    buff = event.current_buffer
    buff.cursor_position = 0
    buff.start_selection()
    buff.cursor_position = len(buff.text)
```

Key bindings can be:
- **Global**: Applied to the entire application
- **Local**: Applied to specific controls when focused

### Key Combinations

Key combinations are specified as strings:
- `'a'` - Lowercase 'a'
- `'A'` - Uppercase 'A' (Shift+A)
- `'c-a'` - Control+A
- `'c-A'` - Control+Shift+A
- `'escape'` - Escape key
- `'f1'` - F1 function key

You can also use key sequences by separating with spaces:
- `'escape a'` - Escape followed by 'a'

Sources:
- [docs/pages/full_screen_apps.rst:265-324]()
- [docs/pages/asking_for_input.rst:737-814]()

## Completion

Completion provides suggestions while typing. The `Completer` interface defines how completions are generated.

```mermaid
flowchart TD
    subgraph "Completer Types"
        Completer["Completer<br>Base Interface"]
        WordCompleter["WordCompleter<br>Simple word completion"]
        FuzzyCompleter["FuzzyCompleter<br>Fuzzy matching"]
        NestedCompleter["NestedCompleter<br>Contextual completion"]
        ThreadedCompleter["ThreadedCompleter<br>Async completion"]
    end
    
    subgraph "Completion Components"
        CompletionState["CompletionState<br>Current completions"]
        Completion["Completion<br>Single completion item"]
        CompletionsMenu["CompletionsMenu<br>UI element"]
    end
    
    Completer --> WordCompleter
    Completer --> FuzzyCompleter
    Completer --> NestedCompleter
    Completer --> ThreadedCompleter
    
    Completer -- "generates" --> Completion
    Completion -- "collected in" --> CompletionState
    CompletionState -- "displayed by" --> CompletionsMenu
```

### Built-in Completers

- **WordCompleter**: Completes from a list of words
  ```python
  WordCompleter(['apple', 'banana', 'cherry'])
  ```

- **NestedCompleter**: Context-aware completions based on previous words
  ```python
  NestedCompleter.from_nested_dict({
      'show': {
          'version': None,
          'ip': {'interface': None}
      },
      'exit': None
  })
  ```

- **FuzzyCompleter**: Matches substrings in any order
  ```python
  FuzzyCompleter(WordCompleter(['django_migrations']))  # 'djm' would match
  ```

### Custom Completers

You can create custom completers by implementing the `Completer` interface:

```python
class MyCompleter(Completer):
    def get_completions(self, document, complete_event):
        word = document.get_word_before_cursor()
        for item in my_data:
            if item.startswith(word):
                yield Completion(item, start_position=-len(word))
```

Sources:
- [docs/pages/asking_for_input.rst:266-467]()
- [docs/pages/tutorials/repl.rst:117-182]()

## Validation

Validation ensures user input meets specific criteria. The `Validator` interface defines how input is validated.

```python
from prompt_toolkit.validation import Validator, ValidationError

class NumberValidator(Validator):
    def validate(self, document):
        text = document.text
        if text and not text.isdigit():
            i = 0
            for i, c in enumerate(text):
                if not c.isdigit():
                    break
            raise ValidationError(
                message="This input contains non-numeric characters",
                cursor_position=i
            )
```

For simpler validators, use the `from_callable` classmethod:

```python
validator = Validator.from_callable(
    lambda text: text.isdigit(),
    error_message="Please enter a valid number"
)
```

Validation can be performed:
- In real-time as the user types (`validate_while_typing=True`)
- Only when the user tries to submit (`validate_while_typing=False`)

Sources:
- [docs/pages/asking_for_input.rst:470-556]()
- [docs/pages/reference.rst:105-109]()

## History

History tracks previously entered input to allow browsing with arrow keys. Various history implementations are available:

- **InMemoryHistory**: Stores history in memory only
- **FileHistory**: Persists history to a file
- **ThreadedHistory**: Loads history in a background thread

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory

# Create a session with persistent history
session = PromptSession(history=FileHistory('~/.my_app_history'))

# Later inputs will be saved and available in future sessions
while True:
    text = session.prompt('> ')
    # ...
```

Sources:
- [docs/pages/asking_for_input.rst:559-595]()
- [docs/pages/reference.rst:65-69]()

## Filters

Filters are boolean expressions used to enable/disable components conditionally. They provide a way to change the behavior of an application based on its state.

```python
from prompt_toolkit.filters import Condition, has_focus

# Create a condition based on application state
@Condition
def is_searching():
    return get_app().current_search_state is not None

# Use built-in filters
is_editing = has_focus('edit-buffer')

# Combine filters with logical operators
active_filter = is_searching & ~is_editing | has_focus('search-field')
```

Common built-in filters:
- **has_focus**: True when a specific buffer or UI element has focus
- **is_done**: True when the application is exiting
- **app.editing_mode == EditingMode.VI**: True when in Vi editing mode

Filters can be used to conditionally:
- Enable/disable key bindings
- Show/hide UI elements
- Apply styles conditionally
- Change behavior of components

Sources:
- [docs/pages/reference.rst:296-315]()
- [docs/pages/asking_for_input.rst:780-812]()

## Auto-suggestion

Auto-suggestion provides inline completion suggestions as you type, similar to the fish shell. The suggestion appears as grayed-out text that can be accepted with the right arrow key.

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory

session = PromptSession()
text = session.prompt('> ', auto_suggest=AutoSuggestFromHistory())
```

Built-in auto-suggesters:
- **AutoSuggestFromHistory**: Suggests based on history entries
- **AutoSuggest**: Base class for custom implementations

```mermaid
sequenceDiagram
    participant User
    participant Buffer
    participant AutoSuggest
    participant History
    participant Display
    
    User->>Buffer: Types input
    Buffer->>AutoSuggest: Request suggestion
    AutoSuggest->>History: Query matching entries
    History->>AutoSuggest: Return matching entry
    AutoSuggest->>Buffer: Provide suggestion
    Buffer->>Display: Show suggestion in gray
    
    User->>Buffer: Press right arrow
    Buffer->>Buffer: Accept suggestion
    Buffer->>Display: Update display
```

Sources:
- [docs/pages/asking_for_input.rst:597-633]()
- [docs/pages/reference.rst:112-116]()

## Widgets

Widgets are reusable UI components that can be combined to build complex interfaces. They implement the `__pt_container__` protocol which returns a `Container` object.

Common widgets include:
- **TextArea**: Multiline editable text area
- **Button**: Clickable button
- **Label**: Read-only text display
- **Frame**: Container with a border and title
- **Dialog**: Modal window with buttons
- **RadioList**: Set of radio buttons
- **Checkbox**: Toggleable checkbox

Example usage:
```python
from prompt_toolkit.widgets import TextArea, Button, Frame, Dialog
from prompt_toolkit.layout import HSplit, VSplit

# Create widgets
text_area = TextArea(text="Edit this text...")
ok_button = Button("OK", handler=lambda: app.exit(result=True))
cancel_button = Button("Cancel", handler=lambda: app.exit(result=False))

# Combine widgets
dialog = Dialog(
    title="Edit Text",
    body=Frame(text_area),
    buttons=[ok_button, cancel_button]
)

# Use in application
app = Application(layout=Layout(dialog))
result = app.run()
```

Sources:
- [docs/pages/full_screen_apps.rst:132-140]()
- [docs/pages/reference.rst:286-294]()

## Remote Access

prompt_toolkit applications can be exposed over a network using remote access servers:

- **TelnetServer**: Exposes applications via the Telnet protocol
- **SSHServer**: Exposes applications via the SSH protocol

This allows multiple users to connect to a prompt_toolkit application remotely:

```python
from prompt_toolkit.contrib.telnet.server import TelnetServer

def interact(connection):
    # Create a prompt_toolkit application
    session = PromptSession()
    
    while True:
        try:
            text = session.prompt('> ')
            connection.send_text(f'You typed: {text}\n')
        except KeyboardInterrupt:
            pass
        except EOFError:
            break

server = TelnetServer(interact=interact, port=2323)
server.run()
```

Sources:
- [RemoteAccess section in the Architecture Overview diagram]()
- [Application Types and Entry Points diagram]()

## Programming Model

The programming model in prompt_toolkit revolves around these key patterns:

1. **Event-Driven Architecture**: Applications respond to events like key presses, focus changes, or buffer modifications.

2. **Composition over Inheritance**: Building applications by composing small, specialized components rather than through complex inheritance hierarchies.

3. **Immutable UI Components**: Many components (like `Document`) are immutable, preventing unexpected side effects.

4. **Declarative UI Definition**: Layouts are defined declaratively, specifying what should appear rather than how to draw it.

5. **Reactive Updates**: Changes to the application state automatically trigger UI updates without manual refresh calls.

```mermaid
flowchart TD
    subgraph "Application Lifecycle"
        Initialize["1. Initialize Components"]
        BuildLayout["2. Build Layout"]
        SetupBindings["3. Setup Key Bindings"]
        RunEventLoop["4. Run Event Loop"]
        RespondEvents["5. Respond to Events"]
        Render["6. Render UI"]
    end
    
    Initialize --> BuildLayout
    BuildLayout --> SetupBindings
    SetupBindings --> RunEventLoop
    RunEventLoop --> RespondEvents
    RespondEvents --> Render
    Render --> RespondEvents
```

This programming model enables building complex, interactive terminal applications with clean, maintainable code by focusing on small, composable components that work together.

Sources:
- [README.rst:102-117]()
- [docs/index.rst:5-39]()

---

# Page: Related Projects

# Related Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.rst](AUTHORS.rst)
- [PROJECTS.rst](PROJECTS.rst)
- [README.rst](README.rst)
- [docs/index.rst](docs/index.rst)
- [docs/pages/advanced_topics/styling.rst](docs/pages/advanced_topics/styling.rst)
- [docs/pages/advanced_topics/unit_testing.rst](docs/pages/advanced_topics/unit_testing.rst)
- [docs/pages/getting_started.rst](docs/pages/getting_started.rst)
- [docs/pages/related_projects.rst](docs/pages/related_projects.rst)
- [docs/pages/tutorials/repl.rst](docs/pages/tutorials/repl.rst)
- [docs/pages/upgrading/2.0.rst](docs/pages/upgrading/2.0.rst)
- [examples/prompts/placeholder-text.py](examples/prompts/placeholder-text.py)
- [src/prompt_toolkit/filters/app.py](src/prompt_toolkit/filters/app.py)
- [tests/test_async_generator.py](tests/test_async_generator.py)
- [tests/test_memory_leaks.py](tests/test_memory_leaks.py)
- [tests/test_widgets.py](tests/test_widgets.py)

</details>



## Purpose and Scope

This document provides an overview of projects that build upon or integrate with `prompt_toolkit`, showcasing how the library serves as a foundation for various terminal applications and CLI tools. This page helps developers understand the broader ecosystem surrounding `prompt_toolkit` and discover applications that demonstrate its capabilities in real-world contexts.

For information about core components of `prompt_toolkit` itself, see [Core Components](#2).

Sources: [PROJECTS.rst:1-3](), [README.rst:7-11]()

## Ecosystem of Projects

`prompt_toolkit` has been adopted by numerous projects across different categories, demonstrating its flexibility and versatility for building terminal interfaces.

### Project Categories Diagram

```mermaid
flowchart TD
    pt["prompt_toolkit"]
    
    subgraph "Project Categories"
        shells["Interactive Shells/REPLs"]
        fullscreen["Full-screen Applications"]
        libraries["Extension Libraries"]
        otherlangs["Implementations in Other Languages"]
    end
    
    pt --> shells
    pt --> fullscreen
    pt --> libraries
    pt --> otherlangs
    
    shells --> ptpython["ptpython"]
    shells --> ipython["IPython"]
    shells --> dbcli["Database CLIs\n(pgcli, mycli, etc)"]
    shells --> xonsh["xonsh"]
    shells --> http["HTTP tools"]
    
    fullscreen --> pymux["pymux"]
    fullscreen --> pyvim["pyvim"]
    fullscreen --> pypager["pypager"]
    fullscreen --> htb["Hummingbot"]
    
    libraries --> ptterm["ptterm"]
    libraries --> pyinq["PyInquirer"]
    
    otherlangs --> goprompt["go-prompt"]
```

Sources: [PROJECTS.rst:4-68]()

### Interactive Shells and REPLs

These projects use `prompt_toolkit` to create enhanced interactive shells and Read-Eval-Print Loops (REPLs) with features like syntax highlighting, autocompletion, and history navigation:

| Project | Description | Notable Features |
|---------|-------------|-----------------|
| [ptpython](https://github.com/prompt-toolkit/ptpython/) | Python REPL | Syntax highlighting, multiline editing, code completion |
| [ptpdb](https://github.com/jonathanslenders/ptpdb/) | Python debugger | pdb replacement with syntax highlighting |
| [IPython](https://github.com/ipython/ipython/) | Popular Python REPL | Integration since version 5.0 |
| [pgcli](https://www.pgcli.com/) | PostgreSQL client | SQL completion, syntax highlighting |
| [mycli](https://www.mycli.net/) | MySQL client | Smart completions, syntax highlighting |
| [litecli](https://litecli.com/) | SQLite client | Similar to pgcli/mycli for SQLite |
| [xonsh](http://xon.sh/) | Python-compatible shell | Combines Python with bash-like syntax |
| [http-prompt](https://github.com/eliangcs/http-prompt) | Interactive HTTP client | HTTP command completion |

Sources: [PROJECTS.rst:4-42](), [README.rst:17-21]()

### Full-screen Applications

These projects leverage `prompt_toolkit`'s layout system to build complex terminal UIs with multiple interactive components:

| Project | Description | Notable Features |
|---------|-------------|-----------------|
| [pymux](https://github.com/prompt-toolkit/pymux/) | Terminal multiplexer | tmux-like functionality in pure Python |
| [pyvim](https://github.com/prompt-toolkit/pyvim/) | Vim clone | Text editing, syntax highlighting, Vim modes |
| [pypager](https://github.com/prompt-toolkit/pypager) | Terminal pager | Alternative to "less" in pure Python |
| [Hummingbot](https://github.com/CoinAlpha/hummingbot) | Crypto trading platform | Complex UI with forms, tables, status bars |

Sources: [PROJECTS.rst:44-56]()

### Extension Libraries

These libraries extend `prompt_toolkit` or provide additional reusable components:

| Project | Description |
|---------|-------------|
| [ptterm](https://github.com/prompt-toolkit/ptterm) | Terminal emulator widget for prompt_toolkit |
| [PyInquirer](https://github.com/CITGuru/PyInquirer/) | Interactive command-line forms (inspired by Inquirer.js) |
| [clintermission](https://github.com/sebageek/clintermission) | Non-fullscreen selection menu |

Sources: [PROJECTS.rst:57-62]()

### Implementations in Other Languages

`prompt_toolkit` has inspired similar libraries in other programming languages:

- [go-prompt](https://github.com/c-bata/go-prompt): Library for building interactive prompts in Go, inspired by python-prompt-toolkit

Sources: [PROJECTS.rst:64-68]()

## Integration with prompt_toolkit Architecture

The following diagram illustrates how different types of related projects typically integrate with `prompt_toolkit`'s component architecture:

```mermaid
graph TD
    subgraph "Related Projects"
        direction TB
        Shells["Shells/REPLs"]
        FullScreenApps["Full-screen Applications"]
        Libraries["Extension Libraries"]
    end

    subgraph "prompt_toolkit Core"
        direction TB
        PromptSession["PromptSession"]
        Application["Application"]
        KeyBindings["Key Bindings"]
        Layout["Layout System"]
        Style["Style"]
    end

    subgraph "Input/Output"
        direction TB
        Input["Input Processing"]
        PygmentsLexer["PygmentsLexer"]
        WordCompleter["WordCompleter"]
        FormattedText["Formatted Text"]
    end

    Shells --> PromptSession
    Shells --> PygmentsLexer
    Shells --> WordCompleter
    
    FullScreenApps --> Application
    FullScreenApps --> Layout
    FullScreenApps --> KeyBindings
    FullScreenApps --> Style
    
    Libraries --> PromptSession
    Libraries --> Layout
    Libraries --> Application
    
    PromptSession --> Application
    Application --> Input
    Application --> KeyBindings
    Application --> Layout
    
    PygmentsLexer --> FormattedText
```

Sources: [docs/pages/tutorials/repl.rst:18-333](), [docs/pages/advanced_topics/styling.rst:1-321]()

## Example: Building an SQLite REPL

The `prompt_toolkit` documentation includes a tutorial that demonstrates how to build an SQLite REPL, showing how various components can be combined to create a useful tool. This example showcases:

1. Creating a basic prompt loop
2. Adding syntax highlighting with Pygments
3. Implementing autocompletion for SQL keywords
4. Styling UI elements
5. Connecting to an SQLite database

```mermaid
graph TD
    subgraph "SQLite REPL Example"
        SqlPrompt["PromptSession"]
        SqlCompleter["SQL WordCompleter"]
        CustomStyle["Style Definition"]
        DbConnection["SQLite Connection"]
    end

    subgraph "prompt_toolkit Components"
        PygmentsLexer["PygmentsLexer"]
        SqlLexer["SqlLexer (Pygments)"]
        WordCompleter["WordCompleter"]
        Style["Style"]
        PromptSession["PromptSession"]
    end

    SqlPrompt --> PromptSession
    SqlCompleter --> WordCompleter
    CustomStyle --> Style
    
    PygmentsLexer --> SqlLexer
    SqlPrompt --> PygmentsLexer
    SqlPrompt --> SqlCompleter
    SqlPrompt --> CustomStyle
    
    SqlPrompt --> DbConnection
```

Sources: [docs/pages/tutorials/repl.rst:3-339]()

## Comparison with Similar Libraries

`prompt_toolkit` exists within an ecosystem of terminal UI libraries in Python:

| Library | Primary Focus | Comparison to prompt_toolkit |
|---------|---------------|-------------------------------|
| [Urwid](http://urwid.org/) | Widget-based console UIs | Focus on widget composition rather than prompt interaction |
| [Textual](https://textual.textualize.io/) | Modern TUI framework | Newer alternative with CSS-like styling and more declarative approach |
| [Rich](https://rich.readthedocs.io/) | Rich text output | Primarily focused on output formatting rather than interactive input |

These libraries provide alternative approaches to terminal UI development, each with different strengths and focus areas.

Sources: [docs/pages/related_projects.rst:1-11]()

## Integration Benefits

Projects that build on `prompt_toolkit` benefit from several key features:

1. **Cross-platform compatibility** - Works on Linux, macOS, Windows with consistent behavior
2. **Rich input capabilities** - Syntax highlighting, completion, validation, and history
3. **Flexible layout system** - For building complex terminal UIs
4. **Key binding system** - Supporting both Emacs and Vi key bindings
5. **No global state** - Allowing for multiple independent instances

Sources: [README.rst:24-50](), [docs/index.rst:15-39]()

## Contributing Your Project

If you've built a project using `prompt_toolkit` and would like to have it listed in the official documentation, you can create a GitHub issue in the prompt_toolkit repository.

Sources: [PROJECTS.rst:70-71]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CHANGELOG](CHANGELOG)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.txt](docs/requirements.txt)
- [src/prompt_toolkit/__init__.py](src/prompt_toolkit/__init__.py)
- [src/prompt_toolkit/application/application.py](src/prompt_toolkit/application/application.py)
- [src/prompt_toolkit/application/current.py](src/prompt_toolkit/application/current.py)
- [src/prompt_toolkit/application/dummy.py](src/prompt_toolkit/application/dummy.py)
- [src/prompt_toolkit/eventloop/inputhook.py](src/prompt_toolkit/eventloop/inputhook.py)

</details>



This page provides a comprehensive overview of the core architectural components in prompt_toolkit. These components form the foundation upon which all prompt_toolkit applications are built, managing the terminal interaction, handling user input, rendering the UI, and coordinating application flow. For specific implementations like creating simple prompts, see [Basic Usage](#3).

## Architecture Overview

The core components of prompt_toolkit function together to provide a robust framework for building terminal applications. The following diagram illustrates the main components and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        Application["Application"]
        PromptSession["PromptSession"]
        AppSession["AppSession"]
        KeyBindings["KeyBindings"]
        Layout["Layout"]
        Style["Style"]
    end

    subgraph "Input/Output"
        Input["Input"]
        Output["Output"]
        Renderer["Renderer"]
    end

    subgraph "Event Management"
        KeyProcessor["KeyProcessor"]
        EventLoop["Event Loop"]
    end

    Application --> Layout
    Application --> KeyBindings
    Application --> Style
    Application --> KeyProcessor
    Application --> Renderer
    Application --> EventLoop
    
    PromptSession --> Application
    
    AppSession --> Input
    AppSession --> Output
    
    Application -.-> AppSession
    
    KeyProcessor --> Input
    Renderer --> Output
```

Sources: [src/prompt_toolkit/application/application.py:97-108](), [src/prompt_toolkit/__init__.py:39-53]()

## Application Class

The `Application` class is the central controller in prompt_toolkit. It manages the application lifecycle, coordinates UI updates, handles user input, and controls rendering. It's the glue that binds all other components together.

### Key Responsibilities

1. **Managing the event loop**: Coordinates asyncio-based event processing
2. **Input processing**: Handles keyboard input through the key processor
3. **UI rendering**: Controls when and how the UI is refreshed
4. **Style management**: Applies styling to the interface
5. **Layout management**: Coordinates the arrangement of UI elements
6. **Focus tracking**: Manages which UI element has focus

### Lifecycle and State Management

```mermaid
sequenceDiagram
    participant User
    participant App as "Application"
    participant Loop as "Event Loop"
    participant Input
    participant Renderer
    
    User->>App: create Application()
    App->>App: initialize components
    User->>App: run() or run_async()
    App->>Loop: register input handlers
    App->>App: reset()
    App->>App: _redraw()
    
    loop Application Running
        Input->>App: read_keys()
        App->>App: key_processor.process_keys()
        alt Key binding found
            App->>App: execute key handler
            App->>App: invalidate()
            App->>Renderer: render()
        end
        App->>Loop: wait for next event
    end
    
    User->>App: exit(result)
    App->>App: clean up
    App->>User: return result
```

Sources: [src/prompt_toolkit/application/application.py:105-588]()

### Application Context Management

Application instances are managed through the context system, which allows the active application to be accessed from anywhere in the code without passing it as an argument through every function call.

```mermaid
graph TD
    subgraph "Context Management"
        get_app["get_app()"]
        AppSession["AppSession"]
        set_app["set_app()"]
        create_app_session["create_app_session()"]
        
        ContextVar["_current_app_session\nContextVar"]
    end
    
    subgraph "Application Types"
        NormalApp["Normal Application"]
        DummyApp["DummyApplication"]
    end
    
    get_app --> ContextVar
    ContextVar --> AppSession
    AppSession --> NormalApp
    
    set_app --> ContextVar
    create_app_session --> ContextVar
    
    get_app -- "if no app is running" --> DummyApp
```

Sources: [src/prompt_toolkit/application/current.py:24-69](), [src/prompt_toolkit/application/dummy.py:17-56]()

## PromptSession

The `PromptSession` class provides a high-level interface for creating interactive prompts. It wraps the `Application` class, simplifying the creation and management of single-prompt interactions.

### Key Features

- **History management**: Tracks and allows navigation through previous inputs
- **Auto-completion**: Provides completions as the user types
- **Validation**: Validates user input against defined criteria
- **Auto-suggestion**: Suggests completions based on input and history
- **Styling**: Applies custom styling to the prompt and input

### Relationship to Application

`PromptSession` creates and configures an `Application` instance with appropriate components for a text-based prompt. It manages the application lifecycle, returning the entered text when complete.

```mermaid
graph TD
    subgraph "PromptSession Usage"
        prompt["prompt()"]
        PromptSession["PromptSession"]
        Application["Application"]
        Buffer["Buffer"]
        Layout["Layout"]
        KeyBindings["KeyBindings"]
    end

    prompt --> PromptSession
    PromptSession --> Application
    PromptSession --> Buffer
    PromptSession --> Layout
    PromptSession --> KeyBindings
    
    Application --> "run()/run_async()"
    "run()/run_async()" --> "Returns user input"
```

Sources: [src/prompt_toolkit/__init__.py:43-46]()

## Input/Output Handling

The input/output system in prompt_toolkit handles the interaction with the terminal, processing keystrokes, and rendering the UI.

### Input System

The `Input` classes are responsible for reading keystrokes from the terminal and converting them into events that can be processed by the application.

### Output System

The `Output` classes handle rendering to the terminal, translating the application's internal representation into terminal-specific escape sequences.

### Renderer

The `Renderer` class coordinates the rendering process, determining what needs to be redrawn and how to efficiently update the terminal display.

```mermaid
graph TD
    subgraph "I/O System"
        Input["Input"]
        Output["Output"]
        Renderer["Renderer"]
        
        KeyProcessor["KeyProcessor"]
        FormattedText["FormattedText"]
    end
    
    Input --> KeyProcessor
    KeyProcessor --> Application
    
    Application --> Renderer
    Renderer --> FormattedText
    FormattedText --> Output
    Output --> "Terminal Display"
    
    subgraph "Platform-specific I/O"
        VT100Input["Vt100Input"]
        Win32Input["Win32Input"]
        DummyInput["DummyInput"]
        
        VT100Output["Vt100Output"]
        Win32Output["Win32Output"]
        DummyOutput["DummyOutput"]
    end
    
    Input --> VT100Input
    Input --> Win32Input
    Input --> DummyInput
    
    Output --> VT100Output
    Output --> Win32Output
    Output --> DummyOutput
```

Sources: [src/prompt_toolkit/application/application.py:262-313]()

## Layout System

The layout system in prompt_toolkit allows the structuring of UI elements in a hierarchical manner. It defines how elements are arranged, sized, and displayed.

### Key Components

- **Layout**: The top-level container managing the overall layout structure
- **Container**: Base class for all layout elements that contain other elements
- **Window**: Terminal area displaying a UI control
- **UIControl**: Component that generates content for a window
- **BufferControl**: Specialized control for displaying and editing text buffers

For more detailed information about the layout system, see [Layout System](#2.3).

```mermaid
graph TD
    subgraph "Layout Hierarchy"
        Layout["Layout"]
        Container["Container"]
        Window["Window"]
        UIControl["UIControl"]
        
        HSplit["HSplit"]
        VSplit["VSplit"]
        FloatContainer["FloatContainer"]
    end
    
    Layout --> Container
    Container --> HSplit
    Container --> VSplit
    Container --> FloatContainer
    Container --> Window
    
    Window --> UIControl
    
    subgraph "Controls"
        BufferControl["BufferControl"]
        FormattedTextControl["FormattedTextControl"]
    end
    
    UIControl --> BufferControl
    UIControl --> FormattedTextControl
    
    BufferControl --> Buffer
    Buffer --> Document
```

Sources: [src/prompt_toolkit/application/application.py:186-263]()

## Styles and Formatting

The styling system allows customization of the visual appearance of UI elements.

### Key Components

- **Style**: Defines the visual appearance of UI elements
- **StyleTransformation**: Transforms styles dynamically
- **FormattedText**: Text with associated styling information

For more detailed information about styles and formatting, see [Styles and Formatting](#2.4).

## Key Bindings

The key binding system handles keyboard input and maps key combinations to actions.

### Key Components

- **KeyBindings**: Collection of key bindings
- **KeyProcessor**: Processes input keys and triggers appropriate handlers
- **KeyPressEvent**: Represents a key press event

For more detailed information about key bindings, see [Key Bindings](#2.5).

## Event Loop Integration

prompt_toolkit integrates with asyncio to handle events and enable asynchronous operation.

### InputHook System

The `InputHook` system allows integration with other event loops, making it possible to use prompt_toolkit within applications that have their own event loop, such as GUI frameworks.

```mermaid
graph TD
    subgraph "Event Loop Integration"
        AsyncioLoop["asyncio Event Loop"]
        ApplicationRun["Application.run()"]
        ApplicationRunAsync["Application.run_async()"]
        InputHook["InputHook"]
        InputHookSelector["InputHookSelector"]
    end
    
    ApplicationRun --> AsyncioLoop
    ApplicationRunAsync --> AsyncioLoop
    
    InputHook --> InputHookSelector
    InputHookSelector --> AsyncioLoop
    
    subgraph "External Integration"
        ExternalEventLoop["External Event Loop\n(e.g., GUI framework)"]
    end
    
    InputHook --> ExternalEventLoop
```

Sources: [src/prompt_toolkit/eventloop/inputhook.py:1-192]()

## Component Communication

Components in prompt_toolkit communicate through several mechanisms:

1. **Direct method calls**: Components expose methods that can be called by other components
2. **Events**: Components can fire events that other components can listen for
3. **Filters**: Conditional expressions that determine component behavior based on application state
4. **Context variables**: State shared across the application

```mermaid
graph TD
    subgraph "Communication Patterns"
        Event["Event System"]
        Filters["Filters"]
        ContextVars["Context Variables"]
        DirectCalls["Direct Method Calls"]
    end
    
    subgraph "Components Using Communication"
        Application["Application"]
        KeyProcessor["KeyProcessor"]
        Renderer["Renderer"]
        Layout["Layout"]
        UIControl["UIControl"]
    end
    
    Application -- "fire events" --> Event
    UIControl -- "register listeners" --> Event
    
    Application -- "maintain context" --> ContextVars
    KeyProcessor -- "access context" --> ContextVars
    
    Layout -- "call methods" --> UIControl
    Application -- "call methods" --> Renderer
    
    UIControl -- "evaluate conditions" --> Filters
    Layout -- "evaluate conditions" --> Filters
```

Sources: [src/prompt_toolkit/application/application.py:259-264]()

## Summary

The core components of prompt_toolkit provide a solid foundation for building terminal-based user interfaces. The `Application` class serves as the central controller, coordinating the interaction between the user input, the layout system, and the rendering process. The `PromptSession` class provides a higher-level interface for creating interactive prompts.

Understanding these core components is essential for building more complex applications with prompt_toolkit. The following sections of the documentation will delve deeper into specific components and features.

---

# Page: Application

# Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CHANGELOG](CHANGELOG)
- [docs/conf.py](docs/conf.py)
- [docs/pages/asking_for_input.rst](docs/pages/asking_for_input.rst)
- [docs/pages/full_screen_apps.rst](docs/pages/full_screen_apps.rst)
- [docs/pages/printing_text.rst](docs/pages/printing_text.rst)
- [docs/pages/reference.rst](docs/pages/reference.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/print-text/pygments-tokens.py](examples/print-text/pygments-tokens.py)
- [src/prompt_toolkit/__init__.py](src/prompt_toolkit/__init__.py)
- [src/prompt_toolkit/application/application.py](src/prompt_toolkit/application/application.py)
- [src/prompt_toolkit/application/current.py](src/prompt_toolkit/application/current.py)
- [src/prompt_toolkit/application/dummy.py](src/prompt_toolkit/application/dummy.py)
- [src/prompt_toolkit/eventloop/inputhook.py](src/prompt_toolkit/eventloop/inputhook.py)

</details>



The Application class is the central controller of the prompt_toolkit library, acting as the foundation for all interactive terminal applications. It coordinates various components like input/output handling, layout rendering, event processing, and key bindings to create responsive terminal user interfaces.

This document explains how to create, configure, and use an Application object to build terminal applications. For information about creating simple prompts without managing an Application directly, see [PromptSession](#2.2).

## Overview

The `Application` class serves as the core controller that connects and coordinates all other components in prompt_toolkit. It manages the overall application lifecycle, from initialization to termination, handles user input, renders the user interface, and maintains the application state.

```mermaid
flowchart TD
    subgraph "Application Architecture"
        App["Application"]
        Layout["Layout System"]
        KeyBindings["Key Bindings"]
        Style["Style"]
        IO["Input/Output"]
        Renderer["Renderer"]
        EventLoop["Event Loop"]
        
        App --> Layout
        App --> KeyBindings
        App --> Style
        App --> IO
        App --> Renderer
        App --> EventLoop
        
        Layout --> Containers["Containers (HSplit, VSplit, Window)"]
        Containers --> Controls["Controls (BufferControl, FormattedTextControl)"]
        Controls --> Buffer["Buffer"]
        Buffer --> Document["Document"]
    end
```

Sources: [src/prompt_toolkit/application/application.py:104-337](). [src/prompt_toolkit/__init__.py:27-40]()

## Application Lifecycle

### Creating an Application

Creating an Application involves specifying its components like layout, key bindings, and style. At minimum, you need to create an Application object and call its `run()` method:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant App as "Application"
    participant Layout as "Layout"
    participant IO as "I/O"
    participant EventLoop as "Event Loop"
    
    Client->>App: create(layout, key_bindings, style, ...)
    Client->>App: run()
    App->>EventLoop: create and start
    App->>Layout: initialize
    App->>IO: setup input/output
    
    loop Event Processing
        EventLoop->>App: process events
        App->>Layout: update
        App->>IO: render
    end
    
    Client->>App: exit()
    App->>EventLoop: stop
    App-->>Client: return result
```

Sources: [src/prompt_toolkit/application/application.py:186-337](). [docs/pages/full_screen_apps.rst:32-45]()

### Running an Application

There are two ways to run an Application:

1. **Synchronous**: using the `run()` method, which blocks until the application terminates
2. **Asynchronous**: using the `run_async()` method, which works with asyncio

Example of a simple application:

```python
from prompt_toolkit import Application

app = Application(full_screen=True)
app.run()
```

When an application runs, it:
1. Sets up the terminal (possibly switching to alternate screen buffer)
2. Starts an event loop
3. Processes user input
4. Renders the interface
5. Continues until `exit()` is called

Sources: [docs/pages/full_screen_apps.rst:32-45](). [src/prompt_toolkit/application/application.py:186-337]()

## Core Components

### Layout System

The Layout defines the visual structure of the application. It organizes UI elements in a hierarchical structure.

```mermaid
classDiagram
    class Application {
        +layout: Layout
        +key_bindings: KeyBindings
        +style: BaseStyle
        +input: Input
        +output: Output
        +renderer: Renderer
        +run()
        +run_async()
        +exit()
    }
    
    class Layout {
        +container: Container
        +find_all_windows()
        +focus(component)
    }
    
    class Container {
        <<interface>>
        +render()
        +preferred_width()
        +preferred_height()
    }
    
    class Window {
        +content: UIControl
        +render()
    }
    
    class UIControl {
        <<interface>>
        +create_content()
        +get_key_bindings()
    }
    
    class BufferControl {
        +buffer: Buffer
        +create_content()
    }
    
    Application --> "1" Layout
    Layout --> "1" Container
    Container <|-- Window
    Container <|-- HSplit
    Container <|-- VSplit
    Window --> "1" UIControl
    UIControl <|-- BufferControl
    UIControl <|-- FormattedTextControl
```

Sources: [docs/pages/full_screen_apps.rst:92-133](). [src/prompt_toolkit/application/application.py:186-224]()

### Key Bindings

Key bindings define how the application responds to keyboard input. They map key combinations to handler functions.

An Application can have:
- Global key bindings that are always active
- Context-specific key bindings that are only active in certain conditions
- Modal key bindings that depend on application mode (vi mode, emacs mode)

Example:

```python
from prompt_toolkit.key_binding import KeyBindings

kb = KeyBindings()

@kb.add('c-q')
def exit_(event):
    """Quit when Control-Q is pressed."""
    event.app.exit()

app = Application(key_bindings=kb)
```

Sources: [docs/pages/full_screen_apps.rst:265-324](). [src/prompt_toolkit/application/application.py:237-239]()

### Input/Output

The Application uses Input and Output abstractions to interact with the terminal:

- **Input**: Reads keyboard input, mouse events, and other terminal input
- **Output**: Renders text and formatting to the terminal using appropriate escape codes

The Application can use default I/O objects or custom ones provided during initialization:

```python
app = Application(
    input=custom_input,
    output=custom_output
)
```

Sources: [src/prompt_toolkit/application/application.py:266-268](). [docs/pages/full_screen_apps.rst:66-89]()

## Application Context

Every running Application is stored in a context variable, which allows accessing it from anywhere in your code using the `get_app()` function:

```mermaid
flowchart LR
    ClientCode["Client Code"]
    GetApp["get_app()"]
    AppContext["Application Context"]
    ActiveApp["Active Application"]
    
    ClientCode --> GetApp
    GetApp --> AppContext
    AppContext --> ActiveApp
```

This is particularly useful for:
- Responding to events in key bindings
- Accessing application state from widgets
- Manipulating the application from background tasks

Sources: [src/prompt_toolkit/application/current.py:80-105](). [src/prompt_toolkit/application/current.py:17-21]()

### AppSession

Applications run within an `AppSession`, which represents an interactive terminal session. One session can run multiple applications sequentially:

```mermaid
flowchart TD
    subgraph "AppSession"
        Input["Input"]
        Output["Output"]
        App1["Application 1"]
        App2["Application 2"]
        App3["Application 3"]
    end
    
    Input --> App1
    Input --> App2
    Input --> App3
    Output --> App1
    Output --> App2
    Output --> App3
```

You can create a custom AppSession using:

```python
from prompt_toolkit.application import create_app_session

with create_app_session(input=custom_input, output=custom_output):
    # Run applications with these I/O objects
    app.run()
```

Sources: [src/prompt_toolkit/application/current.py:24-68](). [src/prompt_toolkit/application/current.py:139-169]()

## Event Handling

### Key Press Events

Key presses are processed by the `KeyProcessor`, which:
1. Receives raw input from the Input object
2. Translates it into key press events
3. Finds matching key bindings
4. Executes the associated handler functions

```mermaid
sequenceDiagram
    participant Input
    participant KeyProcessor
    participant KeyBindings
    participant Handler
    
    Input->>KeyProcessor: send input event
    KeyProcessor->>KeyBindings: find match
    KeyBindings-->>KeyProcessor: return handler
    KeyProcessor->>Handler: call with KeyPressEvent
    Handler->>Application: perform action
```

Sources: [src/prompt_toolkit/application/application.py:329-330]()

### Application Events

The Application exposes several events that can be used to respond to application lifecycle changes:

- `on_reset`: Called when the application is reset
- `on_invalidate`: Called when the UI should be redrawn
- `before_render`: Called just before rendering
- `after_render`: Called just after rendering

```python
def on_invalidate_handler(app):
    """This is called when the UI needs to be redrawn."""
    print("UI invalidated")

app = Application(on_invalidate=on_invalidate_handler)
```

Sources: [src/prompt_toolkit/application/application.py:260-263]()

## Rendering

The Application uses a `Renderer` to convert the application state to terminal output:

```mermaid
flowchart LR
    App["Application"]
    Renderer["Renderer"]
    Layout["Layout"]
    Style["Style"]
    Output["Output"]
    
    App -->|"invalidate()"| Renderer
    Renderer -->|"get containers"| Layout
    Renderer -->|"apply styles"| Style
    Renderer -->|"render output"| Output
```

The rendering process:
1. The application calls `invalidate()` when the UI needs to be refreshed
2. The renderer calculates the layout dimensions
3. It renders each container's content with appropriate styling
4. It optimizes the output by minimizing terminal updates
5. It sends the output to the terminal via the Output object

Sources: [src/prompt_toolkit/application/application.py:307-313](). [src/prompt_toolkit/application/application.py:443-534]()

## Application Configuration

The Application class accepts numerous parameters for customization:

| Parameter | Description |
|-----------|-------------|
| `layout` | The Layout object defining the UI structure |
| `key_bindings` | KeyBindings for handling keyboard input |
| `full_screen` | Whether to use the alternate screen buffer |
| `color_depth` | Color capability (DEPTH_1_BIT, DEPTH_4_BIT, DEPTH_8_BIT, DEPTH_24_BIT) |
| `mouse_support` | Whether to enable mouse input |
| `style` | Base style for the application |
| `include_default_pygments_style` | Whether to include the default syntax highlighting style |
| `clipboard` | Clipboard implementation to use |
| `erase_when_done` | Whether to clear the screen when the application exits |
| `min_redraw_interval` | Minimum time between screen redraws |
| `refresh_interval` | Automatically invalidate the UI periodically |

Sources: [src/prompt_toolkit/application/application.py:110-177](). [src/prompt_toolkit/application/application.py:186-268]()

## Advanced Features

### Running System Commands

Applications can run external system commands with `run_system_command()`:

```python
await app.run_system_command('ls -la')
```

This temporarily suspends the application, runs the command, and then resumes the application.

Sources: [src/prompt_toolkit/application/dummy.py:45-52]()

### Background Tasks

Applications can run background tasks using `create_background_task()`:

```python
async def background_job():
    # Do work in the background
    await asyncio.sleep(1)
    app.invalidate()  # Refresh the UI when done

app.create_background_task(background_job())
```

Background tasks run concurrently with the main application loop.

Sources: [src/prompt_toolkit/application/application.py:422]()

### Input Hooks

Input hooks allow integration with other event loops (like IPython, Matplotlib, or Qt) by plugging into prompt_toolkit's event loop:

```mermaid
flowchart TD
    EventLoop["prompt_toolkit EventLoop"]
    InputHook["Input Hook"]
    ExternalEventLoop["External Event Loop (e.g., Qt)"]
    
    EventLoop -->|"waiting for input"| InputHook
    InputHook -->|"run while idle"| ExternalEventLoop
    ExternalEventLoop -->|"return when input ready"| InputHook
    InputHook -->|"input available"| EventLoop
```

This enables creating applications that can, for example, display matplotlib figures while still responding to terminal input.

Sources: [src/prompt_toolkit/eventloop/inputhook.py:1-192]()

## Simple Application Example

Here's a complete example of a simple Application that exits when Control-Q is pressed:

```python
from prompt_toolkit import Application
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import Layout
from prompt_toolkit.layout.containers import Window
from prompt_toolkit.layout.controls import FormattedTextControl

# Create key bindings
kb = KeyBindings()

@kb.add('c-q')
def exit_(event):
    """Quit when Control-Q is pressed."""
    event.app.exit()

# Create a layout
layout = Layout(Window(FormattedTextControl('Press Control-Q to quit.')))

# Create and run the application
app = Application(layout=layout, key_bindings=kb, full_screen=True)
app.run()
```

Sources: [docs/pages/full_screen_apps.rst:32-45](). [docs/pages/full_screen_apps.rst:267-321]()

## Summary

The Application class is the central controller in prompt_toolkit applications. It:

1. Manages the application lifecycle (creation, running, termination)
2. Coordinates key components (layout, key bindings, styles)
3. Handles input processing and dispatches events
4. Manages the rendering pipeline
5. Provides a context for accessing the application state globally

By understanding how to create and configure an Application, you can build complex terminal user interfaces beyond simple prompts and command-line utilities.

---

# Page: PromptSession

# PromptSession

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CHANGELOG](CHANGELOG)
- [README.rst](README.rst)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/pages/asking_for_input.rst](docs/pages/asking_for_input.rst)
- [docs/pages/full_screen_apps.rst](docs/pages/full_screen_apps.rst)
- [docs/pages/getting_started.rst](docs/pages/getting_started.rst)
- [docs/pages/printing_text.rst](docs/pages/printing_text.rst)
- [docs/pages/reference.rst](docs/pages/reference.rst)
- [docs/pages/related_projects.rst](docs/pages/related_projects.rst)
- [docs/pages/tutorials/repl.rst](docs/pages/tutorials/repl.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/print-text/pygments-tokens.py](examples/print-text/pygments-tokens.py)
- [src/prompt_toolkit/__init__.py](src/prompt_toolkit/__init__.py)

</details>



The `PromptSession` class provides a high-level interface for creating interactive command-line prompts with advanced features like syntax highlighting, autocompletion, validation, and history. It serves as a main entry point for creating prompt applications in prompt_toolkit.

If you're looking for information about creating full-screen applications, see [Application](#2.1) instead. For information about displaying simple prompts without creating a session object, see [Basic Usage](#3).

## Overview

`PromptSession` is a convenient wrapper around the more low-level `Application` class that specializes in handling text input. It maintains state between calls to its `prompt()` method, such as command history, and provides a simplified interface for creating interactive prompts with rich features.

```mermaid
graph TD
    subgraph "PromptSession Components"
        PS["PromptSession"]
        P["prompt() method"]
        MH["Input History"]
        C["Completer"]
        V["Validator"]
        AS["AutoSuggester"]
        L["Lexer"]
        S["Style"]
        KB["Key Bindings"]
    end

    PS --> P
    PS --> MH
    PS --> C
    PS --> V
    PS --> AS
    PS --> L
    PS --> S
    PS --> KB

    subgraph "Core Infrastructure"
        App["Application"]
        BC["BufferControl"]
        B["Buffer"]
    end

    PS --> App
    App --> BC
    BC --> B

    subgraph "User Interaction"
        UI["User Input"]
        O["Output Display"]
    end

    UI --> P
    P --> O
```

Sources: 
- docs/pages/asking_for_input.rst
- docs/index.rst

## Basic Usage

The most basic way to use a `PromptSession` is to create an instance and call its `prompt()` method to get user input:

```python
from prompt_toolkit import PromptSession

# Create prompt object
session = PromptSession()

# Get user input
text1 = session.prompt("Enter something: ")
text2 = session.prompt("Enter something else: ")

print(f"You entered: {text1} and then {text2}")
```

The key advantage of using `PromptSession` over the simpler `prompt()` function is that it maintains history between calls and allows you to reuse configuration.

```mermaid
sequenceDiagram
    participant User
    participant Session as "PromptSession"
    participant App as "Application"
    participant Buffer
    participant History
    
    User->>Session: Create PromptSession()
    Session->>History: Initialize history
    
    User->>Session: session.prompt("Enter: ")
    Session->>App: Create/configure Application
    App->>Buffer: Create/configure Buffer
    App->>User: Display prompt
    User->>Buffer: Type input
    Buffer->>User: Display input with features
    User->>Buffer: Press Enter
    Buffer->>Session: Return text
    Session->>History: Add to history
    Session->>User: Return text
    
    User->>Session: session.prompt("Again: ")
    Session->>App: Reuse configuration
    App->>User: Display prompt
    User->>Buffer: Press Up arrow
    Buffer->>History: Request previous entry
    History->>Buffer: Return previous entry
    Buffer->>User: Display previous entry
```

Sources:
- docs/pages/asking_for_input.rst:38-71
- docs/pages/tutorials/repl.rst:56-74

## Key Features

### History Retention

The `PromptSession` object automatically maintains command history between calls:

```python
session = PromptSession()

# First prompt
text1 = session.prompt("> ")

# Second prompt - user can press up arrow to see previous input
text2 = session.prompt("> ")
```

By default, history is stored in memory. For persistent history, use `FileHistory`:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory

session = PromptSession(history=FileHistory("~/.my_history_file"))
```

Sources:
- docs/pages/asking_for_input.rst:560-594
- docs/pages/tutorials/repl.rst:56-74

### Syntax Highlighting

You can add syntax highlighting by providing a lexer:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.lexers import PygmentsLexer
from pygments.lexers.html import HtmlLexer

session = PromptSession(lexer=PygmentsLexer(HtmlLexer))
text = session.prompt("Enter HTML: ")
```

Sources:
- docs/pages/asking_for_input.rst:73-117
- docs/pages/tutorials/repl.rst:79-114

### Autocompletion

Autocompletion provides suggestions while typing:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter

completer = WordCompleter(["apple", "banana", "cherry"])
session = PromptSession(completer=completer)
text = session.prompt("Enter a fruit: ")
```

More advanced completers are available, such as `NestedCompleter` for command-like interfaces:

```python
from prompt_toolkit.completion import NestedCompleter

completer = NestedCompleter.from_nested_dict({
    "show": {
        "version": None,
        "clock": None,
        "ip": {
            "interface": {"brief"}
        }
    },
    "exit": None,
})
session = PromptSession(completer=completer)
```

Sources:
- docs/pages/asking_for_input.rst:266-468
- docs/pages/tutorials/repl.rst:117-176

### Input Validation

You can validate user input before accepting it:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.validation import Validator, ValidationError

class NumberValidator(Validator):
    def validate(self, document):
        if not document.text.isdigit():
            raise ValidationError(message="Please enter a number")

session = PromptSession(validator=NumberValidator())
number = session.prompt("Enter a number: ")
```

Sources:
- docs/pages/asking_for_input.rst:470-557

### Auto-suggestion

Auto-suggestions show possible completions based on history:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory

session = PromptSession()
text = session.prompt("> ", auto_suggest=AutoSuggestFromHistory())
```

Sources:
- docs/pages/asking_for_input.rst:597-633

### Styling

You can customize the appearance of the prompt and its elements:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.styles import Style

style = Style.from_dict({
    # Style for the prompt
    "prompt": "bold green",
    # Style for user input
    "": "#ff0066",
    # Style for completion menu
    "completion-menu.completion": "bg:#008888 #ffffff",
    "completion-menu.completion.current": "bg:#00aaaa #000000",
})

session = PromptSession(style=style, message=[("class:prompt", ">>> ")])
```

Sources:
- docs/pages/asking_for_input.rst:119-258
- docs/pages/tutorials/repl.rst:184-241

## Handling Special Input

`PromptSession.prompt()` raises exceptions for certain key combinations that you'll typically want to handle:

```python
session = PromptSession()

while True:
    try:
        text = session.prompt("> ")
    except KeyboardInterrupt:
        # Ctrl+C pressed
        continue
    except EOFError:
        # Ctrl+D pressed
        break
    else:
        print(f"You entered: {text}")
```

Sources:
- docs/pages/tutorials/repl.rst:38-74

## Advanced Configuration

### Custom Key Bindings

You can add custom key bindings to a PromptSession:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.key_binding import KeyBindings

kb = KeyBindings()

@kb.add("c-t")
def _(event):
    """Print 'hello' when ctrl-t is pressed."""
    print("hello world")

session = PromptSession(key_bindings=kb)
```

Sources:
- docs/pages/asking_for_input.rst:737-779

### Bottom Toolbar

Add a bottom toolbar to display additional information:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.formatted_text import HTML

def get_toolbar():
    return HTML("<b>Toolbar</b> example")

session = PromptSession(bottom_toolbar=get_toolbar)
```

Sources:
- docs/pages/asking_for_input.rst:636-686

### Right Prompt

Add content to the right side of the prompt (similar to ZSH's RPROMPT):

```python
from prompt_toolkit import PromptSession

def get_rprompt():
    return "Right side"

session = PromptSession(rprompt=get_rprompt)
```

Sources:
- docs/pages/asking_for_input.rst:687-719

## PromptSession Architecture

The `PromptSession` class serves as a layer between the user and the more complex `Application` class. It provides default configurations that make it easy to create interactive prompts while still allowing for customization.

```mermaid
graph TD
    subgraph "User Code"
        UC["User Code"]
    end
    
    subgraph "PromptSession Layer"
        PS["PromptSession"]
        PM["prompt() Method"]
        PC["Parameter Configuration"]
    end
    
    subgraph "Application Layer"
        App["Application"]
        Lay["Layout"]
        KB["KeyBindings"]
        Buf["Buffer"]
    end
    
    subgraph "Features"
        Hist["History"]
        Comp["Completer"]
        Val["Validator"]
        AS["AutoSuggester"]
        Lex["Lexer"]
    end
    
    subgraph "I/O Layer"
        In["Input"]
        Out["Output"]
        Ren["Renderer"]
    end
    
    UC --> PS
    PS --> PM
    PS --> PC
    
    PM --> App
    PC --> App
    
    App --> Lay
    App --> KB
    App --> Buf
    
    PS --> Hist
    PS --> Comp
    PS --> Val
    PS --> AS
    PS --> Lex
    
    App --> In
    App --> Out
    Out --> Ren
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- docs/pages/asking_for_input.rst
- docs/pages/full_screen_apps.rst

## Comparison to Other Methods

| Approach | Use Case | Maintains History | Customization | Complexity |
|----------|----------|-------------------|---------------|------------|
| `prompt()` function | Quick, one-off prompts | No | Full, but per-call | Low |
| `PromptSession` | Multiple prompts with shared configuration | Yes | Full, can be set once | Medium |
| `Application` | Full-screen interactive applications | Depends on implementation | Maximum | High |

Sources:
- docs/pages/getting_started.rst
- docs/pages/asking_for_input.rst
- docs/pages/full_screen_apps.rst

## Example: Building a REPL

One common use case for `PromptSession` is building a Read-Eval-Print Loop (REPL):

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.lexers import PygmentsLexer
from prompt_toolkit.completion import WordCompleter
from pygments.lexers.sql import SqlLexer

# Create completers, lexers, etc.
sql_completer = WordCompleter(['SELECT', 'FROM', 'WHERE', 'INSERT'])

# Create and configure the session
session = PromptSession(
    lexer=PygmentsLexer(SqlLexer),
    completer=sql_completer
)

# Main REPL loop
while True:
    try:
        text = session.prompt('sql> ')
    except KeyboardInterrupt:
        continue
    except EOFError:
        break
    else:
        # Process the input
        print(f"Executing: {text}")

print("Goodbye!")
```

Sources:
- docs/pages/tutorials/repl.rst

In summary, `PromptSession` provides a powerful yet accessible way to create interactive command-line interfaces with features like syntax highlighting, autocompletion, validation, and history. It balances ease of use with flexibility, making it suitable for a wide range of applications from simple prompts to sophisticated REPLs.

---

# Page: Layout System

# Layout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pages/asking_for_input.rst](docs/pages/asking_for_input.rst)
- [docs/pages/full_screen_apps.rst](docs/pages/full_screen_apps.rst)
- [docs/pages/printing_text.rst](docs/pages/printing_text.rst)
- [docs/pages/reference.rst](docs/pages/reference.rst)
- [examples/full-screen/buttons.py](examples/full-screen/buttons.py)
- [examples/full-screen/calculator.py](examples/full-screen/calculator.py)
- [examples/full-screen/pager.py](examples/full-screen/pager.py)
- [examples/full-screen/split-screen.py](examples/full-screen/split-screen.py)
- [examples/full-screen/text-editor.py](examples/full-screen/text-editor.py)
- [examples/print-text/pygments-tokens.py](examples/print-text/pygments-tokens.py)

</details>



The Layout System in prompt_toolkit organizes UI elements in the terminal, defining how components like text areas, buttons, and other UI elements are arranged and displayed. It provides the foundation for creating complex terminal user interfaces by composing containers and controls in a hierarchical structure. For information about styling these UI elements, see [Styles and Formatting](#2.4).

## Layout Architecture

The prompt_toolkit Layout System follows a tree-based architecture where containers are arranged hierarchically. At the root of this tree is a container that is passed to a `Layout` object, which is then used by the `Application`.

### Abstraction Layers

The Layout System offers different abstraction levels to accommodate various use cases:

```mermaid
graph TD
    subgraph "Layout Abstraction Layers"
        HighLevel["High Level: Shortcuts Module"]
        MidLevel["Mid Level: Widgets with __pt_container__"]
        LowLevel["Low Level: Container and UIControl Objects"]
        
        HighLevel --> MidLevel
        MidLevel --> LowLevel
    end
```

Sources: [docs/pages/full_screen_apps.rst:94-144]()

1. **Low-level**: Directly combining `Container` and `UIControl` objects for maximum flexibility.
2. **Mid-level**: Using "widgets" that implement the `__pt_container__` protocol, providing reusable components.
3. **High-level**: Using the `shortcuts` module, which handles layout creation automatically for specific use cases.

### Container and UIControl Relationship

The key distinction in the layout system is between containers and controls:

```mermaid
graph TD
    subgraph "UI Component Hierarchy"
        Layout["Layout"] --> RootContainer["Root Container"]
        
        RootContainer --> Container["Container"]
        Container --> |"Types"| ContainerTypes["HSplit, VSplit, FloatContainer, Window"]
        
        Window["Window"] --> UIControl["UIControl"]
        UIControl --> |"Types"| ControlTypes["BufferControl, FormattedTextControl"]
        
        BufferControl --> Buffer["Buffer"]
        Buffer --> Document["Document"]
    end
```

Sources: [docs/pages/full_screen_apps.rst:101-130]()

- **Containers**: Arrange the layout by splitting the screen into regions
- **UIControls**: Generate the actual content to be displayed

The `Window` class serves as a special container that can host a `UIControl`, acting as an adapter between the container and control systems.

## Core Layout Components

### Layout Class

The `Layout` class wraps the entire layout tree and manages which window has focus:

```python
# Create a layout with a root container and set initial focus
layout = Layout(root_container, focused_element=some_window)
```

Sources: [docs/pages/full_screen_apps.rst:183-186](), [docs/pages/reference.rst:135-144]()

### Container Types

Prompt_toolkit provides several built-in container classes:

| Container Class | Purpose |
|-----------------|---------|
| `HSplit` | Arranges children horizontally (top to bottom) |
| `VSplit` | Arranges children vertically (left to right) |
| `FloatContainer` | Allows floating containers on top of others |
| `Window` | A container that can contain a UIControl |
| `ScrollablePane` | A container that enables scrolling |
| `ConditionalContainer` | Shows content based on a condition |
| `DynamicContainer` | Container that can change at runtime |

Sources: [docs/pages/full_screen_apps.rst:165-177](), [docs/pages/reference.rst:150-196]()

### Window Class

The `Window` class is both a container and an adapter for UIControls, providing:

- Scrolling of content
- Line wrapping
- Margins (for scrollbars, line numbers, etc.)
- Cursor positioning
- Background filling
- Content alignment (left, right, center)

```python
# Basic window with formatted text content
window = Window(content=FormattedTextControl("Hello World"))

# Window with custom properties
window = Window(
    content=BufferControl(buffer=some_buffer),
    width=30,
    height=10,
    wrap_lines=True,
    allow_scroll_beyond_bottom=True
)
```

Sources: [docs/pages/full_screen_apps.rst:177-182](), [docs/pages/full_screen_apps.rst:351-375]()

### UIControl Classes

UIControls generate the content displayed within windows:

| UIControl Class | Purpose |
|-----------------|---------|
| `BufferControl` | Displays and edits buffer content (editable text) |
| `FormattedTextControl` | Displays formatted text (static content) |
| `SearchBufferControl` | For search functionality |

Sources: [docs/pages/full_screen_apps.rst:121-126](), [docs/pages/reference.rst:203-223]()

## Layout Container Hierarchy

The layout system is organized around a hierarchy of container classes:

```mermaid
graph TD
    Container["Container (Abstract Base Class)"] --> HSplit["HSplit"]
    Container --> VSplit["VSplit"]
    Container --> FloatContainer["FloatContainer"]
    Container --> Window["Window"]
    Container --> ConditionalContainer["ConditionalContainer"]
    Container --> ScrollablePane["ScrollablePane"]
    
    FloatContainer --> |"uses"| Float["Float (For floating dialogs)"]
    
    Window --> |"Contains"| UIControl["UIControl (Abstract Base Class)"]
    UIControl --> BufferControl["BufferControl"]
    UIControl --> FormattedTextControl["FormattedTextControl"]
    UIControl --> SearchBufferControl["SearchBufferControl"]
```

Sources: [docs/pages/reference.rst:150-196](), [docs/pages/reference.rst:203-223]()

## Creating Layouts

### Basic Layout Creation

```python
from prompt_toolkit.layout.containers import VSplit, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.layout.layout import Layout

# Create a simple layout with two columns
root_container = VSplit([
    Window(content=FormattedTextControl("Left side")),
    Window(content=FormattedTextControl("Right side")),
])

# Create the layout with the root container
layout = Layout(root_container)

# Create an application with this layout
from prompt_toolkit.application import Application
app = Application(layout=layout, full_screen=True)
app.run()
```

Sources: [examples/full-screen/split-screen.py:9-144]()

### Combining Containers

You can nest containers to create complex layouts:

```python
from prompt_toolkit.layout.containers import HSplit, VSplit, Window
from prompt_toolkit.layout.controls import FormattedTextControl

# Create a layout with a top bar and split bottom section
root_container = HSplit([
    # Top section
    Window(height=1, content=FormattedTextControl("Top Bar")),
    
    # Bottom section split into two columns
    VSplit([
        Window(content=FormattedTextControl("Bottom Left")),
        Window(width=1, char='|'),  # Separator
        Window(content=FormattedTextControl("Bottom Right")),
    ])
])
```

Sources: [examples/full-screen/split-screen.py:29-69]()

## Focus Management

The layout system manages which UI element has focus. The `Layout` class provides methods for changing focus:

```python
from prompt_toolkit.application import get_app

# Focus a specific window or control
get_app().layout.focus(window_or_control)
```

Sources: [docs/pages/full_screen_apps.rst:238-263]()

### Focus Traversal

Prompt_toolkit provides built-in key bindings for focus traversal:

```python
from prompt_toolkit.key_binding.bindings.focus import focus_next, focus_previous
from prompt_toolkit.key_binding import KeyBindings

kb = KeyBindings()
kb.add("tab")(focus_next)
kb.add("s-tab")(focus_previous)
```

Sources: [examples/full-screen/buttons.py:65-67]()

## Modal Containers

Modal containers don't inherit key bindings from their parent containers, which is useful for dialogs that should capture all input:

```python
from prompt_toolkit.layout.containers import HSplit

# Create a modal container
modal_container = HSplit([
    # Content here
], modal=True)
```

Sources: [docs/pages/full_screen_apps.rst:327-348](), [examples/full-screen/text-editor.py:98-104]()

## Common Layout Patterns

### Dialog Windows

A common pattern for creating dialog windows using `FloatContainer` and `Float`:

```mermaid
graph TD
    RootContainer["Root Container"] --> FloatContainer["FloatContainer"]
    FloatContainer --> |"content"| MainContent["Main Content"]
    FloatContainer --> |"floats"| FloatsArray["Floats Array"]
    FloatsArray --> DialogFloat["Float (Dialog)"]
    DialogFloat --> DialogContent["Dialog Content (HSplit)"]
    DialogContent --> DialogTitle["Dialog Title"]
    DialogContent --> DialogBody["Dialog Body"]
    DialogContent --> DialogButtons["Dialog Buttons"]
```

Sources: [examples/full-screen/text-editor.py:98-128](), [examples/full-screen/text-editor.py:204-219]()

### Split Screen Applications

Using `HSplit` and `VSplit` for multi-pane interfaces:

```mermaid
graph TD
    RootContainer["Root Container (HSplit)"] --> TitleBar["TitleBar (Window)"]
    RootContainer --> Separator["Separator (Window)"]
    RootContainer --> VSplitContainer["Content (VSplit)"]
    
    VSplitContainer --> LeftPane["Left Pane (Window)"]
    VSplitContainer --> Divider["Divider (Window)"]
    VSplitContainer --> RightPane["Right Pane (Window)"]
```

Sources: [examples/full-screen/split-screen.py:29-69]()

### Editor Pattern

A common pattern for text editors with status bars:

```mermaid
graph TD
    HSplitContainer["HSplit Container"] --> EditorWindow["Editor Window (BufferControl)"]
    HSplitContainer --> SearchToolbar["Search Toolbar"]
    HSplitContainer --> StatusBar["Status Bar (ConditionalContainer)"]
    StatusBar --> StatusBarContent["VSplit with status information"]
```

Sources: [examples/full-screen/pager.py:57-69](), [examples/full-screen/text-editor.py:131-153]()

## Dimensions and Sizing

Windows and containers support flexible sizing using the `Dimension` class:

```python
from prompt_toolkit.layout.dimension import Dimension as D

# Fixed width of 30 columns
window = Window(width=D(exact=30))

# Preferred height of 10 lines, but can stretch
window = Window(height=D(preferred=10))

# Width with minimum, preferred, and maximum values
window = Window(width=D(min=10, preferred=40, max=80))
```

Sources: [docs/pages/reference.rst:229-233](), [examples/full-screen/text-editor.py:91-92]()

## Margins

Windows can have margins for displaying additional information:

```python
from prompt_toolkit.layout.margins import NumberedMargin, ScrollbarMargin

# Window with line numbers and scrollbar
window = Window(
    content=BufferControl(buffer=some_buffer),
    left_margins=[NumberedMargin()],
    right_margins=[ScrollbarMargin()]
)
```

Sources: [docs/pages/reference.rst:236-252]()

## Practical Example: Text Editor Layout

Here's a simplified version of the text editor example from the codebase:

```python
from prompt_toolkit.layout.containers import HSplit, VSplit, Window, ConditionalContainer
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.layout.layout import Layout
from prompt_toolkit.widgets import TextArea, SearchToolbar
from prompt_toolkit.filters import Condition

# Create components
search_toolbar = SearchToolbar()
text_area = TextArea(scrollbar=True, line_numbers=True, search_field=search_toolbar)

# Status bar functions
def get_statusbar_text():
    return "Status information"

def get_statusbar_right_text():
    return f"{text_area.document.cursor_position_row}:{text_area.document.cursor_position_col}"

# Assemble the layout
body = HSplit([
    # Main editor area
    text_area,
    # Search toolbar at bottom
    search_toolbar,
    # Status bar
    ConditionalContainer(
        content=VSplit([
            Window(FormattedTextControl(get_statusbar_text)),
            Window(
                FormattedTextControl(get_statusbar_right_text),
                width=9,
                align="right"
            ),
        ], height=1),
        filter=Condition(lambda: show_status_bar)
    )
])

layout = Layout(body, focused_element=text_area)
```

Sources: [examples/full-screen/text-editor.py:131-153]()

## Conclusion

The Layout System in prompt_toolkit provides a flexible framework for organizing terminal UIs. By combining containers and controls in a hierarchical structure, you can create complex, interactive terminal applications with multiple panes, dialogs, and other UI elements.

For more complex implementations, explore the examples in the codebase, particularly those in the `examples/full-screen/` directory.

---

# Page: Styles and Formatting

# Styles and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PROJECTS.rst](PROJECTS.rst)
- [docs/pages/advanced_topics/styling.rst](docs/pages/advanced_topics/styling.rst)
- [docs/pages/advanced_topics/unit_testing.rst](docs/pages/advanced_topics/unit_testing.rst)
- [docs/pages/upgrading/2.0.rst](docs/pages/upgrading/2.0.rst)
- [examples/print-text/ansi-colors.py](examples/print-text/ansi-colors.py)
- [examples/print-text/ansi.py](examples/print-text/ansi.py)
- [examples/print-text/html.py](examples/print-text/html.py)
- [examples/print-text/named-colors.py](examples/print-text/named-colors.py)
- [examples/print-text/print-formatted-text.py](examples/print-text/print-formatted-text.py)
- [examples/prompts/placeholder-text.py](examples/prompts/placeholder-text.py)
- [src/prompt_toolkit/filters/app.py](src/prompt_toolkit/filters/app.py)
- [tests/test_async_generator.py](tests/test_async_generator.py)
- [tests/test_formatted_text.py](tests/test_formatted_text.py)
- [tests/test_memory_leaks.py](tests/test_memory_leaks.py)
- [tests/test_widgets.py](tests/test_widgets.py)

</details>



This page explains prompt_toolkit's text styling and formatting capabilities, which allow you to create visually rich terminal-based user interfaces. The styling system offers features similar to CSS for web development, enabling you to apply colors, text styles, and create reusable style sheets. For details on rendering and layout, see [Layout System](#2.3).

## Overview of Styling and Formatting

prompt_toolkit features a flexible styling system that handles:

1. **Style strings** - Direct styling with colors and attributes
2. **Class-based styling** - Creating reusable style sheets with class names
3. **Formatted text** - Multiple input formats for styled text (HTML, ANSI, etc.)
4. **Style transformations** - Modifying styles at render time

The styling system works with different terminal color capabilities, from basic monochrome to full 24-bit color.

```mermaid
graph TD
    subgraph "Styling Components"
        styleString["Style Strings\nfg:red bg:black bold"]
        classNames["Class Names\nclass:header class:button"]
        styleSheet["Style Sheets\nDefined rules for classes"]
    end

    subgraph "Text Formats"
        plainText["Plain Text"]
        html["HTML Markup"]
        ansi["ANSI Sequences"]
        pygments["Pygments Tokens"]
        fragments["Fragment Lists"]
    end

    subgraph "Processing"
        toFormatted["to_formatted_text()"]
        styleEval["Style Evaluation"]
        transform["Style Transformations"]
    end

    subgraph "Output"
        renderer["Terminal Renderer"]
        printFormatted["print_formatted_text()"]
    end

    styleString --> styleEval
    classNames --> styleEval
    styleSheet --> styleEval

    plainText --> toFormatted
    html --> toFormatted
    ansi --> toFormatted
    pygments --> toFormatted
    fragments --> toFormatted

    toFormatted --> fragments2["Standardized Format\n[(style, text), ...]"]
    fragments2 --> renderer
    fragments2 --> printFormatted

    styleEval --> renderer
    transform --> renderer
```

Sources: [docs/pages/advanced_topics/styling.rst:1-80](), [src/prompt_toolkit/filters/app.py:1-20]()

## Style Strings

Style strings are the most basic way to specify formatting. They support foreground/background colors and various text attributes.

### Color Specification

Colors can be specified in several formats:

| Type | Foreground | Background | Example |
|------|------------|------------|---------|
| ANSI color | `fg:ansicolor` | `bg:ansicolor` | `fg:ansigreen` |
| Hex color | `fg:#RRGGBB` | `bg:#RRGGBB` | `fg:#ff0000` |
| Named color | `fg:colorname` | `bg:colorname` | `fg:darkred` |

### Style Attributes

The following style attributes are available:

| Attribute | Effect | Negative Form |
|-----------|--------|---------------|
| `bold` | Bold text | `nobold` |
| `italic` | Italic text | `noitalic` |
| `underline` | Underlined text | `nounderline` |
| `blink` | Blinking text | `noblink` |
| `reverse` | Swap foreground/background | `noreverse` |
| `hidden` | Hidden text | `nohidden` |

Multiple style elements can be combined in a single string:

```
fg:ansiyellow bg:black bold underline
```

### Available ANSI Colors

prompt_toolkit provides the following ANSI colors:

```
# Dark colors (low intensity)
ansiblack, ansired, ansigreen, ansiyellow, ansiblue, 
ansimagenta, ansicyan, ansigray

# Bright colors (high intensity)
ansibrightblack, ansibrightred, ansibrightgreen, ansibrightyellow, 
ansibrightblue, ansibrightmagenta, ansibrightcyan, ansiwhite
```

Sources: [docs/pages/advanced_topics/styling.rst:13-78](), [examples/print-text/ansi-colors.py:1-102]()

## Class-Based Styling

For more maintainable code, prompt_toolkit allows you to use class names and style sheets, similar to CSS in web development.

### Using Class Names

UI elements can be assigned class names:

```python
Window(BufferControl(...), style='class:header')
```

Multiple classes can be specified using commas or spaces:

```python
Window(BufferControl(...), style='class:header,footer')
Window(BufferControl(...), style='class:header class:footer')
```

Classes can be combined with inline styles:

```python
Window(BufferControl(...), style='class:header bg:red')
```

### Dot Notation

Class names support dot notation for hierarchical styling:

```python
style="class:a.b.c"
```

This expands to:

```python
style="class:a class:a.b class:a.b.c"
```

This is especially useful with Pygments tokens.

### Creating Style Sheets

Style sheets define the actual styling for class names:

```python
from prompt_toolkit.styles import Style

style = Style([
    ('header', 'fg:red bold'),
    ('footer', 'bg:blue'),
])
```

Or using a dictionary:

```python
style = Style.from_dict({
    'header': 'fg:red bold',
    'footer': 'bg:blue',
})
```

You can target combinations of classes:

```python
style = Style([
    ('header footer', 'underline'),  # Applied when both classes are present
])
```

```mermaid
graph LR
    subgraph "UI Components"
        window1["Window\nstyle='class:header'"]
        window2["Window\nstyle='class:body'"]
        window3["Window\nstyle='class:footer'"]
    end

    subgraph "Style Sheet"
        styleSheet["Style([
            ('header', 'bold fg:red'),
            ('body', 'fg:black bg:#eeeeee'),
            ('footer', 'italic fg:blue'),
            ('header body', 'underline')
        ])"]
    end

    subgraph "Application"
        app["Application(style=style)"]
    end

    window1 --> app
    window2 --> app
    window3 --> app
    styleSheet --> app
```

Sources: [docs/pages/advanced_topics/styling.rst:83-172]()

## Style Evaluation Process

Styles are evaluated through a specific process:

1. All style strings from parent to child elements are concatenated
2. The combined style is processed from left to right
3. For class names, all combinations with previous classes are generated
4. Matching style sheet rules are looked up and applied
5. Later rules take precedence over earlier ones

```mermaid
graph TD
    subgraph "Style Inputs"
        parent["Parent Container\nstyle='class:body bg:#aaaaaa'"]
        child["Child Element\nstyle='class:header bold'"]
    end

    subgraph "Processing Steps"
        concatenate["1. Concatenate Styles\n'class:body bg:#aaaaaa class:header bold'"]
        process["2. Process Left to Right"]
        apply_inline["3. Apply Inline Styles\nApply bg:#aaaaaa and bold directly"]
        expand_classes["4. Expand Class Names\nGenerate class:body and class:header"]
        lookup_rules["5. Lookup Style Rules\nFind rules matching classes"]
        apply_rules["6. Apply All Rules\nLater rules override earlier ones"]
    end

    parent --> concatenate
    child --> concatenate
    concatenate --> process
    process --> apply_inline
    process --> expand_classes
    expand_classes --> lookup_rules
    lookup_rules --> apply_rules
    apply_inline --> final["Final Rendered Style"]
    apply_rules --> final
```

Sources: [docs/pages/advanced_topics/styling.rst:175-199]()

## Formatted Text

prompt_toolkit provides several ways to create formatted text, which are all converted to a standard representation internally.

### Formatted Text Types

The library supports multiple input formats:

1. **Plain strings** - Unformatted text
2. **HTML** - HTML-like markup syntax
3. **ANSI** - Text with ANSI escape sequences
4. **PygmentsTokens** - Output from Pygments lexers
5. **FormattedText** - List of (style, text) tuples

All these formats can be converted to the standard internal representation using the `to_formatted_text()` function.

```mermaid
graph TD
    subgraph "Input Formats"
        string["Plain String\n'Hello world'"]
        html["HTML\n'<b>Hello</b> world'"]
        ansi["ANSI\n'\x1b[1mHello\x1b[0m world'"]
        pygments["Pygments Tokens\n[(Token.Name, 'Hello'), (Token, 'world')]"]
        tuples["Style Tuples\n[('bold', 'Hello'), ('', 'world')]"]
    end

    subgraph "Conversion Function"
        to_formatted["to_formatted_text()"]
    end

    subgraph "Standard Format"
        formatted["FormattedText\n[('bold', 'Hello'), ('', ' world')]"]
    end

    string --> to_formatted
    html --> to_formatted
    ansi --> to_formatted
    pygments --> to_formatted
    tuples --> to_formatted
    
    to_formatted --> formatted
```

### HTML Formatting

The `HTML` class allows you to use HTML-like syntax for formatting:

```python
from prompt_toolkit.formatted_text import HTML

# Basic formatting
text = HTML("<b>Bold</b> <i>italic</i> <u>underline</u>")

# With colors
text = HTML("<ansired>Red text</ansired> <ansiblue>Blue text</ansiblue>")

# With explicit style attributes
text = HTML("<style bg='ansired' fg='ansiwhite'>White on red</style>")

# String interpolation
text = HTML("<b>{}</b>").format("Bold text")
```

Sources: [tests/test_formatted_text.py:15-34](), [tests/test_formatted_text.py:36-53](), [examples/print-text/html.py:1-55]()

### ANSI Formatting

The `ANSI` class handles text with ANSI escape sequences:

```python
from prompt_toolkit.formatted_text import ANSI

# Bold text with ANSI sequences
text = ANSI("\x1b[1mBold\x1b[0m")

# Colored text
text = ANSI("\x1b[31mRed\x1b[0m \x1b[34mBlue\x1b[0m")

# 256-color and true color support
text = ANSI("\x1b[38;5;166mOrange\x1b[0m")  # 256-color
text = ANSI("\x1b[38;2;255;165;0mOrange\x1b[0m")  # RGB true color
```

Sources: [tests/test_formatted_text.py:56-89](), [tests/test_formatted_text.py:92-105](), [examples/print-text/ansi.py:1-52]()

### FormattedText and Fragments

The basic building block is a list of (style, text) tuples:

```python
from prompt_toolkit.formatted_text import FormattedText

text = FormattedText([
    ('bold', 'Bold'),
    ('fg:red', 'Red'),
    ('', ' Normal'),
    ('fg:#00aa00', 'Green'),
])
```

You can merge multiple formatted text objects:

```python
from prompt_toolkit.formatted_text import merge_formatted_text

merged = merge_formatted_text([
    HTML("<b>Bold</b>"),
    ANSI("\x1b[31mRed\x1b[0m"),
])
```

Sources: [tests/test_formatted_text.py:215-223](), [examples/print-text/print-formatted-text.py:1-48]()

## Printing Formatted Text

The `print_formatted_text()` function outputs formatted text to the terminal:

```python
from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import HTML

print_formatted_text(HTML("<b>Bold</b> <i>italic</i>"))
```

You can provide a style object:

```python
from prompt_toolkit.styles import Style

style = Style.from_dict({
    'header': 'bold fg:red',
    'footer': 'italic fg:blue',
})

print_formatted_text(HTML("<header>Title</header>"), style=style)
```

Sources: [examples/print-text/print-formatted-text.py:1-48]()

## Color Depths

prompt_toolkit supports four different levels of color depth:

| Color Depth | Description | Constant |
|-------------|-------------|----------|
| 1-bit | Black and white | `ColorDepth.DEPTH_1_BIT` or `ColorDepth.MONOCHROME` |
| 4-bit | 16 ANSI colors | `ColorDepth.DEPTH_4_BIT` or `ColorDepth.ANSI_COLORS_ONLY` |
| 8-bit | 256 colors | `ColorDepth.DEPTH_8_BIT` or `ColorDepth.DEFAULT` |
| 24-bit | 16.7 million colors | `ColorDepth.DEPTH_24_BIT` or `ColorDepth.TRUE_COLOR` |

By default, prompt_toolkit uses 256 colors. The color depth can be configured:

1. Via environment variable:
   ```bash
   export PROMPT_TOOLKIT_COLOR_DEPTH=DEPTH_24_BIT
   ```

2. Via application setting:
   ```python
   from prompt_toolkit.output.color_depth import ColorDepth

   app = Application(
       color_depth=ColorDepth.TRUE_COLOR,
       # ...
   )
   ```

Sources: [docs/pages/advanced_topics/styling.rst:251-295](), [examples/print-text/named-colors.py:1-31]()

## Style Transformations

Style transformations allow you to modify styles before they're rendered. This is useful for adjusting colors for different terminal backgrounds.

```python
from prompt_toolkit.styles import AdjustBrightnessStyleTransformation

app = Application(
    style_transformation=AdjustBrightnessStyleTransformation(
        min_brightness=0.3,  # Make dark colors brighter
        max_brightness=1.0,
    )
    # ...
)
```

Sources: [docs/pages/advanced_topics/styling.rst:297-320]()

## Integration with Pygments

While prompt_toolkit has its own styling system, it can still work with Pygments for syntax highlighting and styling:

### Using Pygments Lexers

```python
from prompt_toolkit.lexers import PygmentsLexer
from pygments.lexers.python import PythonLexer

lexer = PygmentsLexer(PythonLexer)
```

### Using Pygments Styles

```python
from prompt_toolkit.styles.pygments import style_from_pygments_cls
from pygments.styles import get_style_by_name

style = style_from_pygments_cls(get_style_by_name('monokai'))
```

### Using Pygments Tokens

```python
from prompt_toolkit.formatted_text import PygmentsTokens
from pygments import lex
from pygments.lexers.python import PythonLexer

tokens = list(lex("print('Hello')", PythonLexer()))
formatted_text = PygmentsTokens(tokens)
```

Sources: [docs/pages/upgrading/2.0.rst:146-175](), [tests/test_formatted_text.py:226-237]()

## Practical Tips

1. **Reusable UI Components**: Use class names and style sheets for components that will be reused
   
2. **Direct Styling**: Use inline styles for one-off elements where reuse isn't needed
   
3. **Combining Approaches**: Mix class-based and inline styling as needed:
   ```python
   Window(content, style='class:dialog fg:ansired')
   ```
   
4. **Testing Styles**: Use `get_used_style_strings()` on your Application to see which styles are actually used

5. **Styling Containers**: Styles applied to containers propagate to all their children, but can be overridden

Sources: [docs/pages/advanced_topics/styling.rst:52-58]()

## Common Issues

1. **Terminal Support**: Not all terminals support all styling features. For maximum compatibility, stick to basic colors and attributes.

2. **Style Priority**: When styles conflict, the rightmost or more specific style wins.

3. **Color Representation**: Colors may appear differently in different terminals. Test in the target environment.

4. **Performance**: Excessive use of complex styling can impact performance in large applications.

---

# Page: Key Bindings

# Key Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CHANGELOG](CHANGELOG)
- [docs/conf.py](docs/conf.py)
- [docs/pages/asking_for_input.rst](docs/pages/asking_for_input.rst)
- [docs/pages/full_screen_apps.rst](docs/pages/full_screen_apps.rst)
- [docs/pages/printing_text.rst](docs/pages/printing_text.rst)
- [docs/pages/reference.rst](docs/pages/reference.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/print-text/pygments-tokens.py](examples/print-text/pygments-tokens.py)
- [src/prompt_toolkit/__init__.py](src/prompt_toolkit/__init__.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



Key bindings in prompt_toolkit provide the mechanism for capturing and responding to keyboard input in applications. This page documents how key bindings work, how to create them, and how to integrate them with your applications. For information about creating applications, see [Core Components](#2) and [Application](#2.1).

## Overview

The key binding system allows you to map keyboard shortcuts to functions in your application. These functions receive a keyboard event and can modify the application state or perform actions in response to user input. The system supports both Emacs and Vi editing modes, and allows you to create custom key bindings for your application's specific needs.

```mermaid
flowchart TD
    subgraph "Key Binding System"
        KB["KeyBindings"] --> KBBM["Key Binding Backend Machinery"]
        KP["KeyProcessor"] --> KBBM
        KBBI["KeyBindingImplementation"]
    end
    
    subgraph "Input Flow"
        Input["User Input"] --> KP
        KP --> |"match?"| KB
        KB --> |"execute handler"| Handler["Key Handler Function"]
        Handler --> Application
    end
    
    subgraph "Integration"
        Application --> Buffer
        Application --> KP
        KBBI --> |"registers with"| Application
    end
```

Sources: 
- docs/pages/full_screen_apps.rst
- docs/pages/asking_for_input.rst

## Key Binding Components

The key binding system consists of several main components that work together to process key presses and execute the appropriate actions.

```mermaid
classDiagram
    class KeyBindings {
        +add(keys, filter, eager) KeyHandlerFunction
        +remove(key_handler) void
        +get_bindings_for_keys(keys) list
    }
    
    class KeyBindingsBase {
        <<interface>>
        +get_bindings_for_keys(keys) list
        +get_bindings() list
    }
    
    class ConditionalKeyBindings {
        +filter: Filter
        +key_bindings: KeyBindings
    }
    
    class DynamicKeyBindings {
        +get_key_bindings() KeyBindings
    }
    
    class KeyProcessor {
        +process_keys() void
        +feed(key_press) void
        +feed_multiple(key_presses) void
    }
    
    KeyBindingsBase <|-- KeyBindings
    KeyBindingsBase <|-- ConditionalKeyBindings
    KeyBindingsBase <|-- DynamicKeyBindings
    KeyProcessor --> KeyBindingsBase: uses
```

Sources:
- docs/pages/reference.rst

## Creating Key Bindings

To use key bindings in your application, you start by creating a `KeyBindings` object:

```python
from prompt_toolkit.key_binding import KeyBindings

kb = KeyBindings()
```

You then add handlers for specific key combinations using the `add` decorator:

```python
@kb.add('c-q')  # Control-Q
def exit_(event):
    """Exit the application."""
    event.app.exit()
```

This key binding can be passed to the application or prompt:

```python
from prompt_toolkit import Application
app = Application(key_bindings=kb, full_screen=True)
```

Sources:
- docs/pages/full_screen_apps.rst
- docs/pages/asking_for_input.rst

## Key Binding Handlers

A key binding handler is a function that takes an `event` argument. This event object provides access to:

- `event.app`: The running application
- `event.current_buffer`: The currently focused buffer
- `event.cli`: Legacy API, prefer `event.app` instead
- `event.arg`: The argument (used for key bindings with repeat counts)

Within a handler, you can modify the state of the application, execute commands, or perform any other action needed.

## Key Notation

Keys are specified as strings:

| Key Notation | Description |
|--------------|-------------|
| `a`, `b`, `1`, etc. | Regular characters |
| `c-a`, `c-b` | Control + character |
| `s-a`, `s-b` | Shift + character (for special keys) |
| `m-a`, `m-b` | Meta (Alt) + character |
| `c-s-a` | Control + Shift + character |
| `f1`, `f2`, ... | Function keys |
| `up`, `down`, `left`, `right` | Arrow keys |
| `home`, `end` | Home and End keys |
| `insert`, `delete` | Insert and Delete keys |
| `escape` | Escape key |
| `tab` | Tab key |
| `enter` | Enter key (alias for `c-m`) |

Multiple key combinations can be specified with space separation, creating key sequences:

```python
@kb.add('escape', 'c-x')  # Press Escape, then Control-X
def two_key_sequence(event):
    """Execute when Escape is pressed, followed by Control-X."""
    # ...
```

Sources:
- tests/test_cli.py

## Conditional Key Bindings

Key bindings can be made conditional using prompt_toolkit's filter system:

```python
from prompt_toolkit.filters import Condition

@Condition
def is_active():
    """Only activate key binding on the second half of each minute."""
    return datetime.datetime.now().second > 30

@kb.add('c-t', filter=is_active)
def conditional_key_binding(event):
    # This binding is only active when is_active() returns True
    pass
```

You can also wrap an entire set of key bindings in a condition:

```python
from prompt_toolkit.key_binding import ConditionalKeyBindings

conditional_bindings = ConditionalKeyBindings(
    key_bindings=kb,
    filter=is_active
)
```

Sources:
- docs/pages/asking_for_input.rst

## Default Key Bindings

prompt_toolkit comes with pre-defined key bindings for common behaviors:

- Emacs key bindings (default): Navigation and editing inspired by GNU Emacs
- Vi key bindings: Navigation and editing in Vi/Vim style with multiple modes
- Common default key bindings for both Emacs and Vi modes

To use Vi mode in prompts:

```python
from prompt_toolkit import prompt
prompt("> ", vi_mode=True)
```

To switch between Emacs and Vi mode dynamically:

```python
from prompt_toolkit.enums import EditingMode

# In a key binding handler:
if event.app.editing_mode == EditingMode.VI:
    event.app.editing_mode = EditingMode.EMACS
else:
    event.app.editing_mode = EditingMode.VI
```

Sources:
- docs/pages/asking_for_input.rst
- tests/test_cli.py

## Key Processing Flow

Here's a detailed view of how key processing works in prompt_toolkit:

```mermaid
sequenceDiagram
    participant User
    participant Input as Input System
    participant KP as KeyProcessor
    participant KB as KeyBindings
    participant Handler as Key Handler
    participant App as Application

    User->>Input: Press key
    Input->>KP: feed(key_press)
    KP->>KP: process_keys()
    KP->>KB: get_bindings_for_keys(keys)
    
    alt Matching binding found
        KB->>Handler: call handler(event)
        Handler->>App: perform action
    else No match or binding returns NotImplemented
        KP->>App: default handling
    end
    
    App->>User: update interface
```

Sources:
- docs/pages/full_screen_apps.rst

## Combining Key Bindings

Multiple key binding sets can be combined using `merge_key_bindings`:

```python
from prompt_toolkit.key_binding import merge_key_bindings
from prompt_toolkit.key_binding.defaults import load_key_bindings

# Create multiple key binding sets
kb1 = KeyBindings()
kb2 = KeyBindings()

# Add bindings to each set
@kb1.add('c-t')
def _(event): 
    print("Control-T pressed")

@kb2.add('c-x')
def _(event):
    print("Control-X pressed")

# Merge them together
merged_bindings = merge_key_bindings([
    kb1, 
    kb2,
    load_key_bindings()  # Add default key bindings
])
```

Sources:
- docs/pages/reference.rst

## Key Bindings in Different Contexts

Key bindings can be global or specific to a user interface control:

### Global Key Bindings

Global key bindings are always active and are passed to the `Application` object:

```python
app = Application(key_bindings=global_bindings)
```

### Control-specific Key Bindings

UI controls can have their own key bindings that are only active when the control has focus:

```python
from prompt_toolkit.layout.controls import BufferControl, FormattedTextControl

# Create key bindings for a control
control_bindings = KeyBindings()
@control_bindings.add('c-x')
def _(event):
    print("Control-X pressed in this control")

# Pass to a control
buffer_control = BufferControl(key_bindings=control_bindings)
```

Sources:
- docs/pages/full_screen_apps.rst

## Modal Containers

Containers can be modal, which affects how key bindings are processed:

```python
from prompt_toolkit.layout.containers import VSplit

# Create a modal container
modal_container = VSplit([
    # ...children...
], modal=True)
```

When a modal container or one of its children has focus:
- Key bindings from ancestors are not active
- Key bindings from focused children are active
- Global key bindings are always active

This is useful for creating modal dialogs or focused interfaces where you want to limit key binding scope.

Sources:
- docs/pages/full_screen_apps.rst

## Common Key Binding Patterns

### Exiting an Application

```python
@kb.add('c-q')
def exit_(event):
    event.app.exit()
```

### Running Terminal Commands

```python
from prompt_toolkit.application import run_in_terminal

@kb.add('c-t')
def _(event):
    def print_hello():
        print("hello world")
    run_in_terminal(print_hello)
```

The `run_in_terminal` function is important as it ensures the application's UI and the terminal output don't interfere with each other.

### Focusing Different Parts of the Layout

```python
@kb.add('tab')
def focus_next(event):
    event.app.layout.focus_next()

@kb.add('s-tab')
def focus_previous(event):
    event.app.layout.focus_previous()
```

Sources:
- docs/pages/asking_for_input.rst

## Advanced Key Binding Features

### Key Binding Arguments

In Emacs style, you can provide numeric arguments to key bindings:

```python
# Pressing Alt-4 x will input 'xxxx'
# Pressing Alt-4 Alt-4 x will input 44 'x's
```

### Recording and Executing Macros

prompt_toolkit supports recording and replaying key sequences:

```python
# Control-X ( starts recording
# Control-X ) stops recording
# Control-X e executes the recorded macro
```

Sources:
- tests/test_cli.py

## Example: Creating a Custom Key Binding Set

Here's a complete example of creating custom key bindings for a prompt:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.key_binding import KeyBindings

# Create key bindings
kb = KeyBindings()

@kb.add('c-t')
def _(event):
    """Insert the current time when Control-T is pressed."""
    from datetime import datetime
    text = datetime.now().isoformat()
    event.app.current_buffer.insert_text(text)

@kb.add('c-x', 'c-c')
def _(event):
    """Exit when Control-X Control-C is pressed."""
    event.app.exit()

# Create and run a session with these key bindings
session = PromptSession(key_bindings=kb)
result = session.prompt('> ')
```

## Integration with UI Controls and Widgets

Many controls and widgets in prompt_toolkit accept key bindings as parameters:

- `TextArea(key_bindings=kb)`
- `Window(content=FormattedTextControl(key_bindings=kb))`
- `BufferControl(key_bindings=kb)`

This allows for context-specific key handling that responds to the currently focused UI element.

Sources:
- docs/pages/full_screen_apps.rst

## Best Practices

1. **Organize key bindings logically**: Group related key bindings together
2. **Document key bindings**: Include docstrings for handlers explaining what they do
3. **Be consistent with key binding schemes**: Follow Emacs or Vi conventions when appropriate
4. **Use conditionals**: Make key bindings context-aware with filters
5. **Provide help**: Consider implementing a help screen showing available key bindings
6. **Use modifiers consistently**: For example, use Control for commands and Alt for transformations

## Conclusion

prompt_toolkit's key binding system provides a powerful way to handle keyboard input in your applications. By understanding how to create, combine, and apply key bindings appropriately, you can create intuitive and efficient user interfaces for your terminal applications.

For details on building the layout system for your application, see [Layout System](#2.3). For information about styling and formatting text, see [Styles and Formatting](#2.4).

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/index.rst](docs/index.rst)
- [docs/pages/asking_for_input.rst](docs/pages/asking_for_input.rst)
- [docs/pages/full_screen_apps.rst](docs/pages/full_screen_apps.rst)
- [docs/pages/getting_started.rst](docs/pages/getting_started.rst)
- [docs/pages/printing_text.rst](docs/pages/printing_text.rst)
- [docs/pages/reference.rst](docs/pages/reference.rst)
- [docs/pages/related_projects.rst](docs/pages/related_projects.rst)
- [docs/pages/tutorials/repl.rst](docs/pages/tutorials/repl.rst)
- [examples/print-text/pygments-tokens.py](examples/print-text/pygments-tokens.py)

</details>



This document provides a guide to the common, everyday uses of `prompt_toolkit`. It focuses on getting user input through prompts and displaying formatted text in the terminal. For more advanced use cases such as full-screen applications, see [Full Screen Applications](#4.1).

## Simple Prompts

The most basic way to use `prompt_toolkit` is through the `prompt()` function, which asks the user for input and returns the entered text:

```python
from prompt_toolkit import prompt

text = prompt('Give me some input: ')
print(f'You said: {text}')
```

This creates a simple prompt that supports Emacs key bindings (like readline), with no special features.

Sources: [README.rst:87-95](), [docs/pages/asking_for_input.rst:16-37]()

## Using PromptSession for Multiple Inputs

For multiple input calls, it's recommended to use a `PromptSession` instance. This has two main advantages:
1. Input history is preserved between prompt calls
2. Common configuration options can be specified once at session creation

```python
from prompt_toolkit import PromptSession

# Create session
session = PromptSession()

# Multiple input calls with shared history
text1 = session.prompt('> ')
text2 = session.prompt('> ')
```

To handle keyboard interrupts and exit conditions properly:

```python
while True:
    try:
        text = session.prompt('> ')
    except KeyboardInterrupt:
        continue
    except EOFError:
        break
    else:
        print(f'You said: {text}')
print('GoodBye!')
```

Sources: [docs/pages/asking_for_input.rst:38-71](), [docs/pages/tutorials/repl.rst:54-75]()

## Prompt Architecture

The following diagram shows the basic flow of data when using `prompt_toolkit` for user input:

```mermaid
flowchart TD
    subgraph "Core Components"
        prompt["prompt()"]
        PromptSession["PromptSession"]
        Application["Application class"]
        Buffer["Buffer"]
    end
    
    subgraph "Customization Components"
        Lexer["Lexer (syntax highlighting)"]
        Completer["Completer (auto-completion)"]
        Validator["Validator (input validation)"]
        History["History"]
        style["Style (colors)"]
        KeyBindings["KeyBindings"]
    end
    
    subgraph "I/O Components"
        Input["Input (stdin)"]
        Output["Output (stdout)"]
    end
    
    User(["User"]) -- "types" --> Input
    Input --> Application
    Application --> Buffer
    Buffer --> Application
    Application --> Output
    Output --> User

    prompt --> PromptSession
    PromptSession --> Application
    
    Lexer --> PromptSession
    Completer --> PromptSession
    Validator --> PromptSession
    History --> PromptSession
    style --> PromptSession
    KeyBindings --> PromptSession
```

Sources: [docs/pages/asking_for_input.rst](), [docs/pages/full_screen_apps.rst:52-89]()

## Syntax Highlighting

Adding syntax highlighting is done by passing a lexer to the `prompt()` function. You can use any of the Pygments lexers after wrapping them in a `PygmentsLexer`:

```python
from pygments.lexers.html import HtmlLexer
from prompt_toolkit import prompt
from prompt_toolkit.lexers import PygmentsLexer

text = prompt('Enter HTML: ', lexer=PygmentsLexer(HtmlLexer))
```

To use a custom Pygments style:

```python
from pygments.styles import get_style_by_name
from prompt_toolkit.styles.pygments import style_from_pygments_cls

style = style_from_pygments_cls(get_style_by_name('monokai'))
text = prompt(
    'Enter HTML: ',
    lexer=PygmentsLexer(HtmlLexer),
    style=style,
    include_default_pygments_style=False
)
```

Sources: [docs/pages/asking_for_input.rst:73-117]()

## Auto-completion

Auto-completion shows suggestions while the user is typing. The simplest way to add this is with `WordCompleter`:

```python
from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter

html_completer = WordCompleter(['<html>', '<body>', '<head>', '<title>'])
text = prompt('Enter HTML: ', completer=html_completer)
```

For nested command structures, use `NestedCompleter`:

```python
from prompt_toolkit.completion import NestedCompleter

completer = NestedCompleter.from_nested_dict({
    'show': {
        'version': None,
        'clock': None,
        'ip': {
            'interface': {'brief'}
        }
    },
    'exit': None,
})

text = prompt('# ', completer=completer)
```

For custom completion logic, create a class that implements the `Completer` interface:

```python
from prompt_toolkit.completion import Completer, Completion

class MyCustomCompleter(Completer):
    def get_completions(self, document, complete_event):
        yield Completion('completion', start_position=0)

text = prompt('> ', completer=MyCustomCompleter())
```

By default, completions are shown when the tab key is pressed. To show completions while typing, set `complete_while_typing=True`:

```python
text = prompt('> ', completer=my_completer, complete_while_typing=True)
```

Sources: [docs/pages/asking_for_input.rst:266-452]()

## Input Validation

Validators check if input is acceptable and can display error messages if not. Create a validator by implementing the `Validator` abstract base class:

```python
from prompt_toolkit.validation import Validator, ValidationError

class NumberValidator(Validator):
    def validate(self, document):
        text = document.text
        
        if text and not text.isdigit():
            i = 0
            
            # Get index of first non-numeric character
            for i, c in enumerate(text):
                if not c.isdigit():
                    break
                    
            raise ValidationError(
                message='This input contains non-numeric characters',
                cursor_position=i
            )

number = int(prompt('Give a number: ', validator=NumberValidator()))
```

For simpler validators, use `Validator.from_callable`:

```python
from prompt_toolkit.validation import Validator

def is_number(text):
    return text.isdigit()

validator = Validator.from_callable(
    is_number,
    error_message='This input contains non-numeric characters',
    move_cursor_to_end=True
)

number = int(prompt('Give a number: ', validator=validator))
```

To validate only after the user presses Enter (not while typing):

```python
prompt(
    'Give a number: ',
    validator=NumberValidator(),
    validate_while_typing=False
)
```

Sources: [docs/pages/asking_for_input.rst:470-557]()

## History

History allows users to recall previous inputs using arrow keys. When using `PromptSession`, history is managed automatically in memory:

```python
from prompt_toolkit import PromptSession

session = PromptSession()
while True:
    text = session.prompt('> ')
    # Process text...
```

To persist history to disk, use `FileHistory`:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory

session = PromptSession(history=FileHistory('~/.myhistory'))
while True:
    text = session.prompt('> ')
    # Process text...
```

Sources: [docs/pages/asking_for_input.rst:559-595]()

## Auto-suggestion

Auto-suggestion displays a proposed completion in gray text, similar to the fish shell. Usually, suggestions are based on history:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory

session = PromptSession()

while True:
    text = session.prompt('> ', auto_suggest=AutoSuggestFromHistory())
    # Process text...
```

Press the right arrow key or `Ctrl+E` to accept the suggestion, or `Alt+F` to accept just the first word.

Sources: [docs/pages/asking_for_input.rst:597-634]()

## Input and Output Flow

This diagram shows how user input flows through the system and how output is rendered:

```mermaid
sequenceDiagram
    participant User
    participant Input as "Input"
    participant KeyProcessor as "KeyProcessor"
    participant KeyBindings as "KeyBindings"
    participant Buffer as "Buffer"
    participant Application as "Application"
    participant Renderer as "Renderer"
    participant Output as "Output"
    participant Terminal as "Terminal"

    User->>Input: Type keys
    Input->>KeyProcessor: Process key presses
    KeyProcessor->>KeyBindings: Check for bindings
    
    alt Has key binding
        KeyBindings->>Buffer: Modify buffer
    else Default handling
        KeyProcessor->>Buffer: Default action
    end
    
    Buffer->>Application: Buffer changed
    Application->>Renderer: Request render
    Renderer->>Output: Format with styles
    Output->>Terminal: Terminal sequences
    Terminal->>User: Visual feedback
```

Sources: [docs/pages/full_screen_apps.rst:30-42]()

## Styling and Colors

Styles can be applied to prompts and output. Create styles using the `Style.from_dict` method:

```python
from prompt_toolkit import prompt
from prompt_toolkit.styles import Style

style = Style.from_dict({
    # User input (default text)
    '': '#ff0066',
    
    # Prompt
    'username': '#884444',
    'at': '#00aa00',
    'colon': '#0000aa',
    'pound': '#00aa00',
    'host': '#00ffff bg:#444400',
    'path': 'ansicyan underline',
})

message = [
    ('class:username', 'john'),
    ('class:at', '@'),
    ('class:host', 'localhost'),
    ('class:colon', ':'),
    ('class:path', '/user/john'),
    ('class:pound', '# '),
]

text = prompt(message, style=style)
```

For 24-bit true color (instead of the default 256 color palette):

```python
from prompt_toolkit.output import ColorDepth

text = prompt(message, style=style, color_depth=ColorDepth.TRUE_COLOR)
```

Sources: [docs/pages/asking_for_input.rst:118-264]()

## Adding UI Elements

You can add UI elements like bottom toolbars and right prompts:

### Bottom Toolbar

```python
from prompt_toolkit import prompt
from prompt_toolkit.formatted_text import HTML

def bottom_toolbar():
    return HTML('This is a <b><style bg="ansired">Toolbar</style></b>!')

text = prompt('> ', bottom_toolbar=bottom_toolbar)
```

Or using style/text tuples:

```python
from prompt_toolkit.styles import Style

def bottom_toolbar():
    return [('class:bottom-toolbar', ' This is a toolbar. ')]

style = Style.from_dict({
    'bottom-toolbar': '#ffffff bg:#333333',
})

text = prompt('> ', bottom_toolbar=bottom_toolbar, style=style)
```

### Right Prompt

```python
from prompt_toolkit.styles import Style

example_style = Style.from_dict({
    'rprompt': 'bg:#ff0066 #ffffff',
})

def get_rprompt():
    return '<rprompt>'

answer = prompt('> ', rprompt=get_rprompt, style=example_style)
```

Sources: [docs/pages/asking_for_input.rst:636-719]()

## Custom Key Bindings

Add custom key bindings by creating a `KeyBindings` instance:

```python
from prompt_toolkit import prompt
from prompt_toolkit.application import run_in_terminal
from prompt_toolkit.key_binding import KeyBindings

bindings = KeyBindings()

@bindings.add('c-t')
def _(event):
    """Say "hello" when Ctrl-T is pressed."""
    def print_hello():
        print('hello world')
    run_in_terminal(print_hello)

@bindings.add('c-x')
def _(event):
    """Exit when Ctrl-X is pressed."""
    event.app.exit()

text = prompt('> ', key_bindings=bindings)
```

Use a conditional filter to enable/disable key bindings based on conditions:

```python
from prompt_toolkit.filters import Condition
import datetime

@Condition
def is_active():
    """Only activate key binding on the second half of each minute."""
    return datetime.datetime.now().second > 30

@bindings.add('c-t', filter=is_active)
def _(event):
    # ...
    pass
```

Sources: [docs/pages/asking_for_input.rst:721-812]()

## Input Mode Switching

Switch between Emacs and Vi input modes:

```python
from prompt_toolkit import prompt
from prompt_toolkit.application.current import get_app
from prompt_toolkit.enums import EditingMode
from prompt_toolkit.key_binding import KeyBindings

def run():
    bindings = KeyBindings()
    
    @bindings.add('f4')
    def _(event):
        """Toggle between Emacs and Vi mode."""
        app = event.app
        
        if app.editing_mode == EditingMode.VI:
            app.editing_mode = EditingMode.EMACS
        else:
            app.editing_mode = EditingMode.VI
    
    def bottom_toolbar():
        """Display the current input mode."""
        text = "Vi" if get_app().editing_mode == EditingMode.VI else "Emacs"
        return [
            ('class:toolbar', f' [F4] {text} ')
        ]
    
    prompt('> ', key_bindings=bindings, bottom_toolbar=bottom_toolbar)

run()
```

Or simply enable Vi mode at prompt creation:

```python
prompt('> ', vi_mode=True)
```

Sources: [docs/pages/asking_for_input.rst:721-854]()

## Other Prompt Options

### Multiline Input

Enable multiline input with `multiline=True`:

```python
prompt('> ', multiline=True)
```

With a custom continuation prompt:

```python
def prompt_continuation(width, line_number, is_soft_wrap):
    return '.' * width

prompt(
    'multiline input> ',
    multiline=True,
    prompt_continuation=prompt_continuation
)
```

### Default Values

Provide a default value to pre-fill the prompt:

```python
import getpass

prompt('What is your name: ', default=f'{getpass.getuser()}')
```

### Mouse Support

Enable mouse support for cursor positioning and scrolling:

```python
prompt('What is your name: ', mouse_support=True)
```

### Password Input

Hide input by displaying asterisks:

```python
prompt('Enter password: ', is_password=True)
```

Sources: [docs/pages/asking_for_input.rst:878-974]()

## Printing Formatted Text

The `print_formatted_text` function allows printing styled text to the terminal:

```python
from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import HTML

print_formatted_text(HTML('<b>This is bold</b>'))
print_formatted_text(HTML('<i>This is italic</i>'))
print_formatted_text(HTML('<u>This is underlined</u>'))

# Colors
print_formatted_text(HTML('<ansired>This is red</ansired>'))
print_formatted_text(HTML('<skyblue>This is sky blue</skyblue>'))
```

### Formatted Text Types

The following diagram shows the different formatted text types and how they're processed:

```mermaid
flowchart LR
    subgraph "Input Formats"
        string["Plain String"]
        html["HTML"]
        ansi["ANSI Escape Sequences"]
        tuples["(style, text) Tuples"]
        pygments["Pygments Tokens"]
    end
    
    subgraph "Processing"
        to_formatted_text["to_formatted_text()"]
        FormattedText["FormattedText"]
    end
    
    subgraph "Output"
        print_formatted_text["print_formatted_text()"]
        Terminal["Terminal Display"]
    end
    
    string --> to_formatted_text
    html --> to_formatted_text
    ansi --> to_formatted_text
    tuples --> to_formatted_text
    pygments --> to_formatted_text
    
    to_formatted_text --> FormattedText
    FormattedText --> print_formatted_text
    print_formatted_text --> Terminal
```

#### HTML Format

```python
from prompt_toolkit import print_formatted_text, HTML
from prompt_toolkit.styles import Style

style = Style.from_dict({
    'aaa': '#ff0066',
    'bbb': '#44ff00 italic',
})

print_formatted_text(HTML('<aaa>Hello</aaa> <bbb>world</bbb>!'), style=style)
```

#### ANSI Format

```python
from prompt_toolkit import print_formatted_text, ANSI

print_formatted_text(ANSI('\x1b[31mhello \x1b[32mworld'))
```

#### Style-Text Tuples

```python
from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import FormattedText

text = FormattedText([
    ('#ff0066', 'Hello'),
    ('', ' '),
    ('#44ff00 italic', 'World'),
])

print_formatted_text(text)
```

#### Pygments Tokens

```python
from pygments.token import Token
from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import PygmentsTokens

text = [
    (Token.Keyword, 'print'),
    (Token.Punctuation, '('),
    (Token.Literal.String.Double, '"hello"'),
    (Token.Punctuation, ')'),
]

print_formatted_text(PygmentsTokens(text))
```

Sources: [docs/pages/printing_text.rst](), [examples/print-text/pygments-tokens.py]()

## Using in Asyncio Applications

For asyncio applications, use `prompt_async` to avoid blocking the event loop:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout

async def my_coroutine():
    session = PromptSession()
    while True:
        with patch_stdout():
            result = await session.prompt_async('Say something: ')
        print(f'You said: {result}')
```

The `patch_stdout` context manager ensures that output from other coroutines doesn't interfere with the prompt.

Sources: [docs/pages/asking_for_input.rst:1000-1035]()

## Reading Keys Without a Prompt

To read keys one at a time without displaying a prompt:

```python
import asyncio
from prompt_toolkit.input import create_input
from prompt_toolkit.keys import Keys

async def main():
    done = asyncio.Event()
    input = create_input()
    
    def keys_ready():
        for key_press in input.read_keys():
            print(key_press)
            
            if key_press.key == Keys.ControlC:
                done.set()
    
    with input.raw_mode():
        with input.attach(keys_ready):
            await done.wait()

if __name__ == "__main__":
    asyncio.run(main())
```

Sources: [docs/pages/asking_for_input.rst:1037-1070]()

---

# Page: Simple Prompts

# Simple Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/index.rst](docs/index.rst)
- [docs/pages/asking_for_input.rst](docs/pages/asking_for_input.rst)
- [docs/pages/full_screen_apps.rst](docs/pages/full_screen_apps.rst)
- [docs/pages/getting_started.rst](docs/pages/getting_started.rst)
- [docs/pages/printing_text.rst](docs/pages/printing_text.rst)
- [docs/pages/reference.rst](docs/pages/reference.rst)
- [docs/pages/related_projects.rst](docs/pages/related_projects.rst)
- [docs/pages/tutorials/repl.rst](docs/pages/tutorials/repl.rst)
- [examples/print-text/pygments-tokens.py](examples/print-text/pygments-tokens.py)

</details>



This document covers the creation and usage of basic input prompts with prompt_toolkit. Simple prompts allow you to collect user input with features like syntax highlighting, autocompletion, validation, and more, without building full-screen applications. For information about creating more complex full-screen terminal applications, see [Full-Screen Applications](#4.1).

## Basic Prompt Usage

### The `prompt()` Function

The simplest way to get user input with prompt_toolkit is by using the `prompt()` function. This function works similarly to Python's built-in `input()` but provides many additional features.

```python
from prompt_toolkit import prompt

text = prompt('Give me some input: ')
print(f'You said: {text}')
```

This basic example can be found in the README:

Sources: [README.rst:89-95]()

When executed, this displays a prompt where users can type their input, and the entered text is returned when they press Enter.

### Using `PromptSession`

For more sophisticated use cases, particularly when you need to ask for multiple inputs while maintaining state like command history, the `PromptSession` class is more appropriate:

```python
from prompt_toolkit import PromptSession

session = PromptSession()
text1 = session.prompt()
text2 = session.prompt()
```

The `PromptSession` object maintains history between prompts and allows you to set common parameters once instead of repeating them for each prompt call.

Sources: [docs/pages/asking_for_input.rst:48-57]()

## Prompt Architecture

Let's understand the components involved in a simple prompt:

```mermaid
graph TD
    User["User"] --> |"Types input"| PromptFunction["prompt() function"]
    PromptFunction --> |"Creates"| PromptSession["PromptSession"]
    PromptSession --> |"Contains"| Buffer["Buffer object"]
    PromptSession --> |"Uses"| History["History"]
    PromptSession --> |"Uses"| Completer["Completer"]
    PromptSession --> |"Uses"| Validator["Validator"]
    PromptSession --> |"Uses"| Lexer["Lexer"]
    PromptSession --> |"Uses"| Style["Style"]
    PromptSession --> |"Returns"| Result["Text string"]
```

This diagram shows how the `prompt()` function creates a `PromptSession` object, which orchestrates various components to provide the prompt functionality.

Sources: [docs/pages/asking_for_input.rst:35-57](), [docs/index.rst:15-29]()

## Enhancing Prompts

### Syntax Highlighting

You can add syntax highlighting to user input by providing a lexer. Any Pygments lexer can be used after wrapping it in a `PygmentsLexer`:

```python
from pygments.lexers.html import HtmlLexer
from prompt_toolkit.shortcuts import prompt
from prompt_toolkit.lexers import PygmentsLexer

text = prompt("Enter HTML: ", lexer=PygmentsLexer(HtmlLexer))
```

Sources: [docs/pages/asking_for_input.rst:82-89]()

### Colors and Styling

You can customize the colors and styles of the prompt and input text using a `Style` object:

```python
from prompt_toolkit import prompt
from prompt_toolkit.styles import Style

style = Style.from_dict({
    '': '#ff0066',  # Default style
    'prompt': '#00aa00',  # Prompt style
})

text = prompt("> ", style=style)
```

For a colored prompt, you can use formatted text:

```python
message = [
    ("class:username", "john"),
    ("class:at",       "@"),
    ("class:host",     "localhost"),
    ("class:colon",    ":"),
    ("class:path",     "/user/john"),
    ("class:pound",    "# "),
]

text = prompt(message, style=style)
```

Sources: [docs/pages/asking_for_input.rst:220-247]()

### Autocompletion

Add autocompletion to your prompt with a completer object. The simplest is the `WordCompleter`:

```python
from prompt_toolkit.completion import WordCompleter

html_completer = WordCompleter(["<html>", "<body>", "<head>", "<title>"])
text = prompt("Enter HTML: ", completer=html_completer)
```

This will display a menu of completion options as the user types.

Sources: [docs/pages/asking_for_input.rst:275-281]()

For more complex scenarios like nested command structures, use `NestedCompleter`:

```python
from prompt_toolkit.completion import NestedCompleter

completer = NestedCompleter.from_nested_dict({
    "show": {
        "version": None,
        "clock": None,
        "ip": {
            "interface": {"brief"}
        }
    },
    "exit": None,
})
```

Sources: [docs/pages/asking_for_input.rst:310-322]()

### Input Validation

You can validate user input by providing a validator:

```python
from prompt_toolkit.validation import Validator, ValidationError

class NumberValidator(Validator):
    def validate(self, document):
        text = document.text
        if text and not text.isdigit():
            i = 0
            # Find position of first non-numeric character
            for i, c in enumerate(text):
                if not c.isdigit():
                    break
            raise ValidationError(message="This input contains non-numeric characters",
                                 cursor_position=i)
```

Sources: [docs/pages/asking_for_input.rst:485-504]()

A simpler way is to use `Validator.from_callable`:

```python
validator = Validator.from_callable(
    is_number,
    error_message="This input contains non-numeric characters",
    move_cursor_to_end=True
)
```

Sources: [docs/pages/asking_for_input.rst:541-547]()

### History

To maintain command history between prompts, use a `History` object:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory

session = PromptSession(history=FileHistory("~/.myhistory"))
```

This will save the history to a file for persistence between sessions.

Sources: [docs/pages/asking_for_input.rst:588-592]()

### Auto-Suggestions

Auto-suggestions can provide hints based on history:

```python
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory

text = session.prompt("> ", auto_suggest=AutoSuggestFromHistory())
```

This shows suggestions as gray text behind the current input.

Sources: [docs/pages/asking_for_input.rst:624-627]()

## Prompt Input Flow

Let's visualize how user input flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant PromptSession
    participant Buffer
    participant KeyProcessor
    participant Features
    participant Renderer

    User->>PromptSession: "Type key"
    PromptSession->>KeyProcessor: "Process key press"
    KeyProcessor->>Buffer: "Update text"
    Buffer->>Features: "Process updated text"
    Note over Features: "Includes Lexer, Completer, Validator, AutoSuggest"
    Features-->>Buffer: "Apply changes (completions, suggestions)"
    Buffer->>Renderer: "Request render"
    Renderer->>User: "Show updated UI"
    User->>PromptSession: "Press Enter"
    PromptSession->>User: "Return final text"
```

This diagram shows how key presses flow through the system, triggering various components like the lexer for syntax highlighting, completer for suggestions, and validators for input validation.

Sources: [docs/pages/asking_for_input.rst:275-290](), [docs/pages/asking_for_input.rst:467-482]()

## Additional Prompt Customization

### Bottom Toolbar

Add a toolbar at the bottom of the prompt:

```python
def bottom_toolbar():
    return HTML("This is a <b>Toolbar</b>!")

text = prompt("> ", bottom_toolbar=bottom_toolbar)
```

The toolbar can be plain text, formatted text, or a callable that returns either.

Sources: [docs/pages/asking_for_input.rst:648-661]()

### Right Prompt

Add a prompt on the right side (similar to ZSH's RPROMPT):

```python
def get_rprompt():
    return "<rprompt>"

text = prompt("> ", rprompt=get_rprompt)
```

Sources: [docs/pages/asking_for_input.rst:706-710]()

### Input Modes

#### Vi Mode

Enable Vi key bindings:

```python
text = prompt("> ", vi_mode=True)
```

Sources: [docs/pages/asking_for_input.rst:734]()

#### Multiline Input

Enable multiline input:

```python
text = prompt("> ", multiline=True)
```

With multiline input, the user needs to press Meta+Enter to submit.

Sources: [docs/pages/asking_for_input.rst:888-890]()

### Custom Key Bindings

Add custom key bindings:

```python
from prompt_toolkit.key_binding import KeyBindings

kb = KeyBindings()

@kb.add("c-t")
def _(event):
    " Say 'hello' when Control-T is pressed. "
    def print_hello():
        print("hello world")
    run_in_terminal(print_hello)

text = prompt("> ", key_bindings=kb)
```

Sources: [docs/pages/asking_for_input.rst:755-769]()

### Other Options

| Option | Description | Example |
|--------|-------------|---------|
| `is_password` | Hide input as asterisks | `prompt("Password: ", is_password=True)` |
| `mouse_support` | Enable mouse for positioning and scrolling | `prompt("> ", mouse_support=True)` |
| `wrap_lines` | Enable/disable line wrapping | `prompt("> ", wrap_lines=False)` |
| `cursor` | Change cursor shape | `prompt("> ", cursor=CursorShape.BEAM)` |
| `complete_while_typing` | Show completions while typing | `prompt("> ", complete_while_typing=True)` |
| `complete_in_thread` | Generate completions in background thread | `prompt("> ", complete_in_thread=True)` |

Sources: [docs/pages/asking_for_input.rst:963-973](), [docs/pages/asking_for_input.rst:935-947](), [docs/pages/asking_for_input.rst:949-960](), [docs/pages/asking_for_input.rst:996-998](), [docs/pages/asking_for_input.rst:444-449](), [docs/pages/asking_for_input.rst:465-467]()

## Prompt Components Table

| Component | Purpose | Example Class |
|-----------|---------|--------------|
| Lexer | Syntax highlighting | `PygmentsLexer` |
| Completer | Provide completions | `WordCompleter`, `NestedCompleter` |
| Validator | Validate input | `Validator` |
| History | Store command history | `InMemoryHistory`, `FileHistory` |
| AutoSuggest | Suggest completions | `AutoSuggestFromHistory` |
| KeyBindings | Handle keyboard input | `KeyBindings` |
| Style | Define colors and formatting | `Style` |

Sources: [docs/pages/asking_for_input.rst:74-116](), [docs/pages/asking_for_input.rst:266-297](), [docs/pages/asking_for_input.rst:478-509](), [docs/pages/asking_for_input.rst:559-595](), [docs/pages/asking_for_input.rst:597-633](), [docs/pages/asking_for_input.rst:737-779](), [docs/pages/asking_for_input.rst:129-158]()

## Conclusion

Simple prompts in prompt_toolkit provide a powerful way to collect user input with advanced features like syntax highlighting, autocompletion, and validation. By using the various components described in this document, you can create sophisticated command-line interfaces that greatly enhance the user experience.

For more advanced use cases that require a full-screen interface with custom layouts, see [Full-Screen Applications](#4.1).

---

# Page: Printing Formatted Text

# Printing Formatted Text

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/print-text/ansi-colors.py](examples/print-text/ansi-colors.py)
- [examples/print-text/ansi.py](examples/print-text/ansi.py)
- [examples/print-text/html.py](examples/print-text/html.py)
- [examples/print-text/named-colors.py](examples/print-text/named-colors.py)
- [examples/print-text/print-formatted-text.py](examples/print-text/print-formatted-text.py)
- [tests/test_formatted_text.py](tests/test_formatted_text.py)

</details>



## Purpose and Scope

This document explains how to print styled and formatted text to the terminal using prompt_toolkit. The formatting system allows you to add colors, styling (bold, italic, underline), and other visual effects to terminal output in a cross-platform way. Unlike direct use of ANSI escape sequences, prompt_toolkit's formatting system works consistently across different terminals and operating systems, including Windows.

For information about using styles in full-screen applications or prompts, see [Styles and Formatting](#2.4).

Sources: [examples/print-text/print-formatted-text.py:1-6]()

## Overview

The `print_formatted_text` function is the primary tool for outputting formatted text. It takes various text input formats and renders them to the terminal with appropriate styling. The system handles the conversion between different text representation formats and the appropriate terminal control sequences.

```mermaid
graph TD
    subgraph "Text Representation Formats"
        F1["Plain String"]
        F2["FormattedText Tuples"]
        F3["HTML Object"]
        F4["ANSI Object"]
        F5["PygmentsTokens"]
    end
    
    subgraph "Core Processing"
        T["to_formatted_text()"]
        S["Style System"]
        P["print_formatted_text()"]
    end
    
    subgraph "Terminal Output"
        R["Terminal Renderer"]
        V["VT100 Sequences"]
        W["Win32 API Calls"]
    end
    
    F1 --> T
    F2 --> T
    F3 --> T
    F4 --> T
    F5 --> T
    
    T --> P
    S --> P
    P --> R
    R --> V
    R --> W
```

Sources: [examples/print-text/print-formatted-text.py:6-9](), [tests/test_formatted_text.py:3-12]()

## Basic Usage

The simplest way to print formatted text is to use the `print_formatted_text` function with one of the supported text representation formats.

### Using FormattedText

`FormattedText` represents text as a list of (style, text) tuples:

```mermaid
graph LR
    subgraph "FormattedText"
        FT["FormattedText Object"] --- T1["('style1', 'text1')"]
        FT --- T2["('style2', 'text2')"]
        FT --- T3["('style3', 'text3')"]
    end
```

Example usage:

```python
from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import FormattedText

fragments = FormattedText([
    ('class:hello', 'Hello '),
    ('class:world', 'World'),
    ('', '\n')
])

style = Style.from_dict({
    'hello': '#ff0066',
    'world': '#44ff44 italic'
})

print_formatted_text(fragments, style=style)
```

Sources: [examples/print-text/print-formatted-text.py:21-29]()

### Using HTML-like Syntax

The `HTML` class provides an intuitive way to define formatted text using HTML-like tags:

```mermaid
flowchart LR
    subgraph "HTML to FormattedText Conversion"
        H["HTML Object<br>\"&lt;b&gt;Hello&lt;/b&gt; World\""] --> P["Parser"]
        P --> FT["FormattedText<br>[('class:b', 'Hello'), ('', ' World')]"]
    end
```

Example:

```python
from prompt_toolkit import HTML, print_formatted_text

print_formatted_text(HTML('<b>Bold</b> <i>italic</i> <u>underlined</u>'))
```

The HTML formatter supports:
- Tags for styling: `<b>`, `<i>`, `<u>`, `<s>`, `<reverse>`, `<blink>`, `<hidden>`
- ANSI color tags: `<ansired>`, `<ansiblue>`, etc.
- Custom styles: `<style fg="red" bg="blue">text</style>`

Sources: [examples/print-text/html.py:10-23](), [tests/test_formatted_text.py:15-33]()

### Using ANSI Escape Sequences

The `ANSI` class parses ANSI escape sequences and converts them to prompt_toolkit's formatted text:

```python
from prompt_toolkit.formatted_text import ANSI

print_formatted_text(ANSI('\x1b[31mRed text\x1b[0m \x1b[1mBold text\x1b[0m'))
```

This is particularly useful for displaying the output of other programs that produce ANSI-colored output or for migrating existing code that uses ANSI sequences.

Sources: [examples/print-text/ansi.py:9-27](), [tests/test_formatted_text.py:56-89]()

## Styling Options

### Basic Style Strings

Styles can be specified using various formats:

1. **Class-based styles**: `'class:name'` - Define styles in a Style object and reference by class
2. **Direct color styles**: 
   - Foreground: `'fg:color'` 
   - Background: `'bg:color'`
   - Combined: `'fg:red bg:blue'`

### Color Specifications

Colors can be specified in different formats:

1. **Named ANSI colors**: `'ansired'`, `'ansiblue'`, etc.
2. **Named CSS colors**: `'red'`, `'blue'`, `'orange'`, etc.
3. **Hex colors**: `'#ff0000'` (red), `'#00ff00'` (green)
4. **RGB colors**: `'rgb(255,0,0)'` (red)

```mermaid
graph TD
    subgraph "Color Systems in prompt_toolkit"
        A["ANSI 16-Color Names<br>(ansiblack, ansiblue, etc)"]
        N["Named CSS Colors<br>(red, blue, orange, etc)"]
        H["Hex RGB Colors<br>(#ff0000, #00ff00)"]
        R["RGB Function<br>rgb(255,0,0)"]
        
        C["ColorDepth"] --- C1["DEPTH_1_BIT<br>(monochrome)"]
        C --- C2["DEPTH_4_BIT<br>(16 colors)"]
        C --- C3["DEPTH_8_BIT<br>(256 colors)"]
        C --- C4["TRUE_COLOR<br>(16M colors)"]
    end
```

Sources: [examples/print-text/ansi-colors.py:16-96](), [examples/print-text/named-colors.py:14-26]()

### Creating a Style Object

For more structured styling, create a `Style` object:

```python
from prompt_toolkit.styles import Style

style = Style.from_dict({
    'hello': '#ff0066',
    'world': '#44ff44 italic',
    'header': 'bold underline',
})

print_formatted_text(fragments, style=style)
```

Sources: [examples/print-text/print-formatted-text.py:14-19]()

## Formatted Text Types

The following table summarizes the different formatted text types provided by prompt_toolkit:

| Class | Description | Example |
|-------|-------------|---------|
| `FormattedText` | Direct list of (style, text) tuples | `FormattedText([('class:warning', 'Alert')])` |
| `HTML` | HTML-like markup | `HTML("<b>Bold</b> <i>Italic</i>")` |
| `ANSI` | ANSI escape sequences | `ANSI("\x1b[31mRed\x1b[0m")` |
| `PygmentsTokens` | Pygments token tuples | `PygmentsTokens([(Token.Name, 'name')])` |
| `Template` | String template with formatting | `Template("Hello {}").format(HTML("<b>World</b>"))` |

Sources: [tests/test_formatted_text.py:3-11]()

## Advanced Features

### String Interpolation

Both `HTML` and `ANSI` classes support string interpolation:

```python
# Python format-style interpolation
html = HTML("<b>{}</b>").format("Hello")

# %-style interpolation
html = HTML("<b>%s</b>") % "Hello"

# Named formatting
html = HTML("<b>{name}</b>").format(name="Hello")
```

This allows for dynamic construction of formatted text while preserving style information.

Sources: [examples/print-text/html.py:43-48](), [tests/test_formatted_text.py:193-212]()

### Merging Formatted Text

Multiple formatted text objects can be combined using `merge_formatted_text`:

```python
from prompt_toolkit.formatted_text import merge_formatted_text

merged = merge_formatted_text([
    HTML("<u>Underlined</u>"),
    HTML("<b>Bold</b>")
])

print_formatted_text(merged)  # Will print "Underlined Bold"
```

Sources: [tests/test_formatted_text.py:215-223]()

### Handling Line Breaks

The `split_lines` utility function splits formatted text at line breaks while preserving style information:

```python
from prompt_toolkit.formatted_text.utils import split_lines

lines = list(split_lines([("class:a", "line1\nline2\nline3")]))
# Results in: [[("class:a", "line1")], [("class:a", "line2")], [("class:a", "line3")]]
```

This is useful for processing multiline formatted text.

Sources: [tests/test_formatted_text.py:240-298]()

## Processing Flow

The following diagram illustrates how text is processed from different input formats to terminal output:

```mermaid
flowchart TB
    subgraph "Input Formats"
        S["Plain String"]
        FT["FormattedText"]
        H["HTML"]
        A["ANSI"]
        P["PygmentsTokens"]
    end
    
    subgraph "Conversion & Processing"
        T["to_formatted_text()"]
        M["Standardized FormattedText"]
        ST["Style Application"]
    end
    
    subgraph "Output Generation"
        PR["print_formatted_text()"]
        R["Terminal Renderer"]
        O["Terminal Output"]
    end
    
    S --> T
    FT --> T
    H --> T
    A --> T
    P --> T
    
    T --> M
    M --> ST
    ST --> PR
    PR --> R
    R --> O
```

When you call `print_formatted_text()`, the following process occurs:

1. The input (HTML, ANSI, etc.) is converted to a standardized `FormattedText` representation
2. Styles are applied to this representation
3. The terminal renderer converts the styled text to the appropriate terminal control sequences
4. The formatted text is displayed in the terminal

Sources: [tests/test_formatted_text.py:30-33](), [examples/print-text/print-formatted-text.py:22-43]()

## Examples

### Basic Styling

```python
from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import FormattedText

fragments = FormattedText([
    ('fg:red', 'This is red '),
    ('fg:#00ff00', 'This is bright green\n'),
    ('bg:blue fg:white', 'White on blue background')
])

print_formatted_text(fragments)
```

### HTML Formatting

```python
from prompt_toolkit import HTML, print_formatted_text

print_formatted_text(HTML('''
<u><b>Formatting demo</b></u>
<ansired>ANSI Red text</ansired>
<style fg="yellow" bg="black">Yellow on black</style>
'''))
```

Sources: [examples/print-text/html.py:15-40]()

### ANSI Escape Sequences

```python
from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import ANSI

print_formatted_text(ANSI('\x1b[1mBold\x1b[0m \x1b[31mRed\x1b[0m \x1b[3mItalic\x1b[0m'))
```

Sources: [examples/print-text/ansi.py:20-27]()

## Summary

The formatted text printing system in prompt_toolkit provides a powerful and flexible way to output styled text to the terminal. Key features include:

1. Multiple input formats (HTML, ANSI, direct style tuples)
2. Rich styling options (colors, text attributes)
3. String interpolation for dynamic text
4. Cross-platform compatibility

This system is particularly useful for creating visually rich terminal applications where clear visual distinction between different types of information is important.

---

# Page: Input Validation

# Input Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CHANGELOG](CHANGELOG)
- [docs/conf.py](docs/conf.py)
- [docs/pages/asking_for_input.rst](docs/pages/asking_for_input.rst)
- [docs/pages/full_screen_apps.rst](docs/pages/full_screen_apps.rst)
- [docs/pages/printing_text.rst](docs/pages/printing_text.rst)
- [docs/pages/reference.rst](docs/pages/reference.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/print-text/pygments-tokens.py](examples/print-text/pygments-tokens.py)
- [src/prompt_toolkit/__init__.py](src/prompt_toolkit/__init__.py)

</details>



Input validation is a key feature in prompt_toolkit that allows you to verify user input against specific criteria before accepting it. This page documents how to use the validation system to ensure that user input meets your application's requirements.

For information about autocompletion, which is a related but different feature, see [Autocompletion](#3.4).

## Overview

The validation system enables you to define rules that user input must satisfy. When validation fails, the system can display error messages and position the cursor at the problematic part of the input, making it easy for users to fix issues.

```mermaid
flowchart TD
    subgraph "Validation System"
        V["Validator"]
        VE["ValidationError"]
        TV["ThreadedValidator"]
        VC["Validator.from_callable()"]
    end

    subgraph "Integration Points"
        PS["PromptSession"]
        PF["prompt() function"]
        BC["BufferControl"]
    end

    subgraph "UI Components"
        VT["ValidationToolbar"]
    end

    V --> VE
    V --> TV
    V --> VC
    
    PS --> V
    PF --> V
    BC --> V
    
    V --> VT
```

Sources: docs/pages/asking_for_input.rst:470-557, docs/pages/reference.rst:105-110

## Validator API

The validation system is built around the `Validator` abstract base class and the `ValidationError` exception.

### The Validator Class

The `Validator` class is an abstract base class that defines the interface for all validators. To create a validator, you must implement the `validate` method which:

1. Takes a `Document` object as input
2. Examines the text or other properties of the document
3. Raises a `ValidationError` if validation fails

### ValidationError

When validation fails, a `ValidationError` is raised with:

- An error message to display to the user
- An optional cursor position to indicate where the error occurred

This helps users understand what's wrong with their input and where they need to make corrections.

```mermaid
sequenceDiagram
    participant U as "User"
    participant P as "PromptSession"
    participant V as "Validator"
    participant UI as "UI"
    
    U->>P: Enter text
    P->>V: validate(Document)
    
    alt Valid Input
        V->>P: No exception
        P->>U: Accept input
    else Invalid Input
        V->>P: Raise ValidationError
        P->>UI: Display error message
        P->>UI: Position cursor at error
        UI->>U: Show validation feedback
    end
```

Sources: docs/pages/asking_for_input.rst:478-504

### Creating Validators from Callables

For simple validation scenarios, prompt_toolkit provides a convenient way to create validators using the `Validator.from_callable` class method. This accepts:

- A function that takes a string and returns a boolean
- An error message
- An option to move the cursor to the end when validation fails

This approach is simpler than subclassing `Validator` and is suitable for most validation needs.

Sources: docs/pages/asking_for_input.rst:526-556

## Using Validators

### Basic Example

Here's how to use a validator to ensure that input contains only numeric characters:

```python
from prompt_toolkit.validation import Validator, ValidationError
from prompt_toolkit import prompt

class NumberValidator(Validator):
    def validate(self, document):
        text = document.text
        
        if text and not text.isdigit():
            i = 0
            # Get index of first non-numeric character
            for i, c in enumerate(text):
                if not c.isdigit():
                    break
                    
            raise ValidationError(
                message="This input contains non-numeric characters",
                cursor_position=i
            )

number = int(prompt("Give a number: ", validator=NumberValidator()))
```

Sources: docs/pages/asking_for_input.rst:488-507

### Real-time vs. Enter-pressed Validation

By default, validation occurs in real-time as the user types. You can change this behavior with the `validate_while_typing` parameter:

```python
prompt(
    "Give a number: ",
    validator=NumberValidator(),
    validate_while_typing=False  # Only validate when Enter is pressed
)
```

Real-time validation provides immediate feedback but may be distracting for some inputs. Validating only when Enter is pressed can be more appropriate for complex inputs or when validation is computationally expensive.

Sources: docs/pages/asking_for_input.rst:509-520

### Using Validator.from_callable

For simple validation cases, you can use `Validator.from_callable` to create a validator from a function:

```python
from prompt_toolkit.validation import Validator
from prompt_toolkit import prompt

def is_number(text):
    return text.isdigit()

validator = Validator.from_callable(
    is_number,
    error_message="This input contains non-numeric characters",
    move_cursor_to_end=True
)

number = int(prompt("Give a number: ", validator=validator))
```

This approach is more concise for simple validation rules, though it doesn't allow for precise cursor positioning.

Sources: docs/pages/asking_for_input.rst:536-556

## Advanced Validation Techniques

### Threaded Validation

For validation logic that involves heavy computation (like database lookups or complex calculations), you can use a `ThreadedValidator` to prevent blocking the UI:

```python
from prompt_toolkit.validation import ThreadedValidator, Validator

# Create a normal validator
heavy_validator = Validator.from_callable(...)

# Wrap it in a ThreadedValidator to run in a background thread
threaded = ThreadedValidator(heavy_validator)

prompt("Input: ", validator=threaded)
```

This ensures the UI remains responsive while validation is occurring.

Sources: docs/pages/asking_for_input.rst:522-524

### Custom Validator Classes

For complex validation logic, creating a custom `Validator` subclass gives you full control:

```python
class ComplexValidator(Validator):
    def __init__(self, additional_param):
        self.additional_param = additional_param
        
    def validate(self, document):
        # Complex validation logic here
        # Can access self.additional_param and other instance attributes
        if not valid:
            raise ValidationError(message="Custom error", cursor_position=position)
```

This approach is best when validation requires:
- Additional initialization parameters
- State that persists between validation calls
- Complex logic that's hard to express in a single function

Sources: docs/pages/asking_for_input.rst:478-507

## Integration With Application Components

The validation system integrates with several components in prompt_toolkit:

```mermaid
graph TD
    subgraph "User Interface"
        VT["ValidationToolbar"]
        BC["BufferControl"]
    end
    
    subgraph "Data Model"
        B["Buffer"]
        D["Document"]
    end
    
    subgraph "Validation"
        V["Validator"]
        VE["ValidationError"]
    end
    
    subgraph "Application Flow"
        PS["PromptSession"]
        AF["Application.run_async()"]
    end
    
    PS -->|"creates"| B
    B -->|"contains"| D
    B -->|"validates using"| V
    V -->|"may raise"| VE
    VE -->|"displayed in"| VT
    PS -->|"uses"| VT
    BC -->|"displays"| B
    PS -->|"uses"| BC
    PS -->|"runs in"| AF
```

Sources: docs/pages/asking_for_input.rst:470-557, docs/pages/reference.rst:105-110

### ValidationToolbar

The `ValidationToolbar` widget displays validation error messages at the bottom of the prompt. This is automatically added when you use a validator with the `prompt()` function or `PromptSession`.

### Buffer and Document

The validation system works with the `Buffer` and `Document` classes:
- A `Document` represents the current input text and cursor position
- A `Buffer` manages the document and handles validation
- The validator receives the document to validate its content

Sources: docs/pages/reference.rst:22-25, docs/pages/reference.rst:51-56

## Common Validation Patterns

### Number Validation

Ensure input contains only digits:

```python
validator = Validator.from_callable(
    lambda text: text.isdigit(),
    error_message="Please enter a valid number"
)
```

### Required Field Validation

Ensure input is not empty:

```python
validator = Validator.from_callable(
    lambda text: len(text.strip()) > 0,
    error_message="This field is required"
)
```

### Format Validation

Validate input against a regular expression:

```python
import re

email_pattern = re.compile(r'^[\w\.-]+@[\w\.-]+\.\w+$')

def is_valid_email(text):
    return bool(email_pattern.match(text))

validator = Validator.from_callable(
    is_valid_email,
    error_message="Please enter a valid email address"
)
```

### Combined Validators

For more complex validation with multiple rules, you can create a custom validator that checks all conditions:

```python
class FormValidator(Validator):
    def validate(self, document):
        text = document.text
        
        if not text:
            raise ValidationError(message="Input cannot be empty")
            
        if len(text) < 8:
            raise ValidationError(
                message="Input must be at least 8 characters",
                cursor_position=len(text)
            )
            
        if not any(c.isupper() for c in text):
            raise ValidationError(
                message="Input must contain at least one uppercase letter"
            )
```

Sources: docs/pages/asking_for_input.rst:478-507, docs/pages/asking_for_input.rst:536-556

## Validation Process Flow

This diagram illustrates the full validation process flow during user input:

```mermaid
sequenceDiagram
    participant User
    participant Session as "PromptSession"
    participant Buffer
    participant Validator
    participant UI as "UI Components"
    
    User->>Session: Type character
    Session->>Buffer: Update text
    
    alt validate_while_typing=True
        Buffer->>Validator: validate(document)
        
        alt Valid Input
            Validator->>Buffer: No exception
            Buffer->>UI: Clear validation error
        else Invalid Input
            Validator->>Buffer: Raise ValidationError
            Buffer->>UI: Show error message
            Buffer->>UI: Move cursor to error position
        end
    end
    
    User->>Session: Press Enter
    
    alt Not yet validated OR validate_while_typing=False
        Session->>Buffer: Validate before accepting
        Buffer->>Validator: validate(document)
        
        alt Valid Input
            Validator->>Buffer: No exception
            Buffer->>Session: Accept input
            Session->>User: Return result
        else Invalid Input
            Validator->>Buffer: Raise ValidationError
            Buffer->>UI: Show error message
            Buffer->>UI: Move cursor to error position
            Buffer->>Session: Don't accept input yet
        end
    else Already validated and valid
        Buffer->>Session: Accept input
        Session->>User: Return result
    end
```

Sources: docs/pages/asking_for_input.rst:470-557

## Summary

Input validation in prompt_toolkit provides a flexible way to ensure user input meets your application's requirements. By implementing the `Validator` interface or using the `Validator.from_callable` utility, you can create validators that:

- Check input against specific criteria
- Provide clear error messages
- Guide users to fix their input with cursor positioning
- Handle validation in real-time or only when Enter is pressed
- Run validation in a background thread for expensive operations

Validation integrates seamlessly with the rest of the prompt_toolkit framework, particularly with the `PromptSession` and `Buffer` components.

---

# Page: Autocompletion

# Autocompletion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CHANGELOG](CHANGELOG)
- [README.rst](README.rst)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/pages/asking_for_input.rst](docs/pages/asking_for_input.rst)
- [docs/pages/full_screen_apps.rst](docs/pages/full_screen_apps.rst)
- [docs/pages/getting_started.rst](docs/pages/getting_started.rst)
- [docs/pages/printing_text.rst](docs/pages/printing_text.rst)
- [docs/pages/reference.rst](docs/pages/reference.rst)
- [docs/pages/related_projects.rst](docs/pages/related_projects.rst)
- [docs/pages/tutorials/repl.rst](docs/pages/tutorials/repl.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/print-text/pygments-tokens.py](examples/print-text/pygments-tokens.py)
- [src/prompt_toolkit/__init__.py](src/prompt_toolkit/__init__.py)

</details>



Autocompletion is a core feature of prompt_toolkit that allows applications to suggest possible completions to users as they type. This feature is essential for creating intuitive command line interfaces, REPLs, and interactive terminal applications. This document explains the autocompletion architecture, built-in completers, and how to customize the completion experience.

## Overview of Autocompletion

The autocompletion system in prompt_toolkit allows for suggesting input options to users while they type. When triggered (either automatically while typing or by pressing the tab key), the system displays a menu of possible completions based on the current input context.

```mermaid
flowchart TD
    subgraph "Completion Components"
        Completer["Completer (Abstract Base Class)"]
        BufferCompleter["Buffer.completer"]
        CompletionMenu["CompletionsMenu / MultiColumnCompletionsMenu"]
        CompletionState["CompletionState"]
    end
    
    subgraph "Completion Types"
        WordCompleter["WordCompleter"]
        NestedCompleter["NestedCompleter"]
        FuzzyCompleter["FuzzyCompleter"]
        ThreadedCompleter["ThreadedCompleter"]
        CustomCompleter["Custom Completer"]
    end
    
    subgraph "User Interface"
        PromptSession["PromptSession"]
        Buffer["Buffer"]
        Application["Application"]
    end
    
    PromptSession --> Buffer
    Buffer --> BufferCompleter
    Application --> CompletionMenu
    
    Completer --> |"Implementations"| WordCompleter
    Completer --> |"Implementations"| NestedCompleter
    Completer --> |"Implementations"| FuzzyCompleter
    Completer --> |"Implementations"| ThreadedCompleter
    Completer --> |"Implementations"| CustomCompleter
    
    BufferCompleter --> CompletionState
    CompletionState --> CompletionMenu
```

Sources: docs/pages/asking_for_input.rst, docs/pages/reference.rst

## Completer Architecture

At the core of the autocompletion system is the `Completer` abstract base class. All completers must implement this interface, which defines a method `get_completions` that generates `Completion` instances.

```mermaid
classDiagram
    class Completer {
        <<abstract>>
        +get_completions(document, complete_event) Generator
    }
    
    class Completion {
        +text: str
        +start_position: int
        +display: FormattedText
        +display_meta: FormattedText
        +style: str
    }
    
    class WordCompleter {
        +words: Sequence[str]
        +ignore_case: bool
        +meta_dict: dict
        +display_dict: dict
        +get_completions(document, complete_event) Generator
    }
    
    class NestedCompleter {
        +options: dict
        +get_completions(document, complete_event) Generator
        +from_nested_dict(data) NestedCompleter
    }
    
    class FuzzyCompleter {
        +completer: Completer
        +get_completions(document, complete_event) Generator
    }
    
    class ThreadedCompleter {
        +completer: Completer
        +get_completions(document, complete_event) Generator
    }
    
    Completer <|-- WordCompleter
    Completer <|-- NestedCompleter
    Completer <|-- FuzzyCompleter
    Completer <|-- ThreadedCompleter
    Completer ..> Completion
```

Sources: docs/pages/asking_for_input.rst, docs/pages/reference.rst

## Basic Usage

To add autocompletion to a prompt, you need to create a completer and pass it to the `prompt` function or `PromptSession` object.

Here's a basic example using `WordCompleter`:

```python
from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter

html_completer = WordCompleter(["<html>", "<body>", "<head>", "<title>"])
text = prompt("Enter HTML: ", completer=html_completer)
```

The `WordCompleter` will suggest completions that match what the user has typed so far. When the user presses the Tab key, a menu of possible completions will be displayed.

Sources: docs/pages/asking_for_input.rst

## Built-in Completer Types

prompt_toolkit includes several built-in completer types for different scenarios:

### WordCompleter

The simplest completer, `WordCompleter`, suggests completions from a predefined list of words. It supports case sensitivity options and can provide additional metadata for each completion.

```python
from prompt_toolkit.completion import WordCompleter

completer = WordCompleter([
    'python', 'javascript', 'typescript', 'java', 'rust',
], ignore_case=True)
```

Sources: docs/pages/asking_for_input.rst

### NestedCompleter

For command-line interfaces with hierarchical commands, `NestedCompleter` allows defining completions that depend on previous words in the input.

```python
from prompt_toolkit.completion import NestedCompleter

completer = NestedCompleter.from_nested_dict({
    'show': {
        'version': None,
        'clock': None,
        'ip': {
            'interface': {'brief'}
        }
    },
    'exit': None,
})
```

In this example, after typing "show ", the completer would suggest "version", "clock", and "ip". If "ip" is selected, it would then suggest "interface", and so on.

Sources: docs/pages/asking_for_input.rst

### FuzzyCompleter

The `FuzzyCompleter` enables fuzzy matching, allowing users to get completions by typing only a subset of characters from the target word. For example, typing "djm" might suggest "django_migrations".

```python
from prompt_toolkit.completion import FuzzyCompleter, WordCompleter

# Wrap any completer to enable fuzzy matching
fuzzy_completer = FuzzyCompleter(WordCompleter([
    'django_migrations', 'django_admin', 'django_models'
]))

# Or use the dedicated class
from prompt_toolkit.completion import FuzzyWordCompleter
fuzzy_word_completer = FuzzyWordCompleter([
    'django_migrations', 'django_admin', 'django_models'
])
```

Sources: docs/pages/asking_for_input.rst

### ThreadedCompleter

For computationally expensive completion operations, wrap your completer in a `ThreadedCompleter` to run it in a background thread, preventing UI freezes.

```python
from prompt_toolkit.completion import ThreadedCompleter

threaded_completer = ThreadedCompleter(my_expensive_completer)
```

Sources: docs/pages/asking_for_input.rst

## Custom Completers

For complex completion requirements, you can create a custom completer by implementing the `Completer` abstract base class:

```python
from prompt_toolkit.completion import Completer, Completion

class MyCustomCompleter(Completer):
    def get_completions(self, document, complete_event):
        # Get word being completed
        word_before_cursor = document.get_word_before_cursor()
        
        # Generate completions based on your logic
        if word_before_cursor.startswith('a'):
            yield Completion('apple', start_position=-len(word_before_cursor))
            yield Completion('apricot', start_position=-len(word_before_cursor))
```

The `get_completions` method is a generator that yields `Completion` objects. Each `Completion` contains:
- The completion text
- The start position (relative to cursor) for replacing text
- Optional display information and styling

Sources: docs/pages/asking_for_input.rst

## Styling Completions

Completions can be styled individually to highlight different types of suggestions:

```python
from prompt_toolkit.completion import Completer, Completion

class StyledCompleter(Completer):
    def get_completions(self, document, complete_event):
        yield Completion(
            'option1',
            start_position=0,
            style='bg:ansiyellow fg:ansiblack'  # Yellow background, black text
        )
        
        yield Completion(
            'option2',
            start_position=0,
            style='underline'  # Underlined text
        )
        
        yield Completion(
            'option3',
            start_position=0,
            style='class:special-completion'  # Use a named style class
        )
```

You can also provide formatted text for the `display` attribute to have more sophisticated styling:

```python
from prompt_toolkit.formatted_text import HTML

yield Completion(
    'completion1',
    start_position=0,
    display=HTML("<b>completion</b><ansired>1</ansired>"),
    style="bg:ansiyellow"
)
```

Sources: docs/pages/asking_for_input.rst

## Menu Display Options

prompt_toolkit provides two menu styles for displaying completions:

1. `CompletionsMenu`: A simple menu that displays completions in a single column
2. `MultiColumnCompletionsMenu`: A menu that arranges completions in multiple columns

The style can be configured by passing the `complete_style` parameter:

```python
from prompt_toolkit import prompt
from prompt_toolkit.shortcuts import CompleteStyle

# Options: COLUMN, MULTI_COLUMN, READLINE_LIKE
text = prompt('> ', completer=my_completer, 
              complete_style=CompleteStyle.MULTI_COLUMN)
```

Sources: docs/pages/asking_for_input.rst, CHANGELOG

## Advanced Features

### Complete While Typing

By default, completions are shown only when the user presses Tab. You can enable automatic completion as the user types:

```python
from prompt_toolkit import prompt

text = prompt(
    "> ",
    completer=my_completer,
    complete_while_typing=True
)
```

Note that `complete_while_typing=True` is incompatible with `enable_history_search=True` because they would conflict in their use of up/down arrow keys.

Sources: docs/pages/asking_for_input.rst

### Asynchronous Completion

For computationally intensive completers, use asynchronous completion to prevent blocking the UI:

```python
from prompt_toolkit import prompt
from prompt_toolkit.completion import ThreadedCompleter

text = prompt(
    "> ",
    completer=ThreadedCompleter(my_expensive_completer)
)

# Alternatively:
text = prompt(
    "> ",
    completer=my_expensive_completer,
    complete_in_thread=True
)
```

When using threaded completion, results will be displayed as they become available, without waiting for all completions to be generated.

Sources: docs/pages/asking_for_input.rst, CHANGELOG

### Combining Completers

Multiple completers can be combined using the `merge_completers` function:

```python
from prompt_toolkit.completion import merge_completers

combined_completer = merge_completers([
    completer1, 
    completer2,
    completer3
], deduplicate=True)
```

The `deduplicate` parameter (added in version 3.0.16) ensures no duplicate completions are shown.

Sources: CHANGELOG

## Performance Considerations

Starting with version 3.0.44, the number of completions in a buffer is limited to 10,000 by default to maintain performance. This was part of performance improvements to the `GrammarCompleter` and general completion system.

```mermaid
flowchart LR
    subgraph "Completion Generation"
        Input["User Input"] --> Completer
        Completer --> |"Generate Completions"| CompletionList["Completion List\n(Limited to 10k items)"]
    end
    
    subgraph "UI Rendering"
        CompletionList --> Filter["Filter Based on Input"]
        Filter --> Display["Display in Completion Menu"]
    end
    
    subgraph "User Interaction"
        Display --> UserSelection["User Selection"]
        UserSelection --> |"Complete Text"| FinalText["Final Text"]
    end
```

Sources: CHANGELOG

## Integration Example

Here's an example of how autocompletion might be integrated into a more complete application:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.lexers import PygmentsLexer
from pygments.lexers.sql import SqlLexer

# Create a completer with SQL keywords
sql_completer = WordCompleter([
    'SELECT', 'FROM', 'WHERE', 'INSERT', 'UPDATE', 'DELETE',
    'CREATE', 'TABLE', 'DROP', 'ALTER', 'INDEX', 'JOIN'
], ignore_case=True)

# Create a session with syntax highlighting and completion
session = PromptSession(
    lexer=PygmentsLexer(SqlLexer),
    completer=sql_completer,
    complete_while_typing=True
)

# Main loop
while True:
    try:
        query = session.prompt('sql> ')
        # Process the query...
    except KeyboardInterrupt:
        continue
    except EOFError:
        break
```

Sources: docs/pages/tutorials/repl.rst

## Related Topics

For information about validation of input (which complements autocompletion), see [Input Validation](#3.3).

For information about auto-suggestions (which display a suggestion based on history), see [Auto Suggestion](#4.3).

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/full-screen/buttons.py](examples/full-screen/buttons.py)
- [examples/full-screen/calculator.py](examples/full-screen/calculator.py)
- [examples/full-screen/pager.py](examples/full-screen/pager.py)
- [examples/full-screen/split-screen.py](examples/full-screen/split-screen.py)
- [examples/full-screen/text-editor.py](examples/full-screen/text-editor.py)
- [examples/progress-bar/scrolling-task-name.py](examples/progress-bar/scrolling-task-name.py)
- [examples/progress-bar/styled-1.py](examples/progress-bar/styled-1.py)
- [examples/progress-bar/styled-2.py](examples/progress-bar/styled-2.py)

</details>



This document covers the sophisticated capabilities of prompt_toolkit that enable building complex terminal user interfaces (TUIs) beyond basic command-line prompts. Here you'll learn how to create full-screen applications, display progress bars, implement dialogs, and provide remote access to your applications. For basic usage of prompt_toolkit including simple prompts and text formatting, see [Basic Usage](#3).

## Full-Screen Applications

Prompt_toolkit enables creating rich, interactive terminal applications that utilize the entire terminal window. These applications can include multiple UI elements, complex layouts, and keyboard/mouse interactions.

### Application Structure

Full-screen applications in prompt_toolkit are built around the `Application` class with the `full_screen=True` parameter. This creates an alternate screen buffer in the terminal, similar to applications like `vim` or `less`.

```mermaid
graph TD
    subgraph "Application Structure"
        Application["Application(full_screen=True)"]
        Layout["Layout"]
        KeyBindings["KeyBindings"]
        Style["Style"]
        RootContainer["Root Container"]
        FocusedElement["Focused Element"]
        
        Application --> Layout
        Application --> KeyBindings
        Application --> Style
        
        Layout --> RootContainer
        Layout --> FocusedElement
    end
```

Sources: [examples/full-screen/text-editor.py:367-372](), [examples/full-screen/pager.py:93-101](), [examples/full-screen/calculator.py:84-90]()

### Layout System

Full-screen applications use a hierarchical layout system to organize UI elements:

```mermaid
graph TD
    subgraph "Layout Hierarchy"
        HSplit["HSplit Container"]
        VSplit["VSplit Container"]
        Window["Window"]
        Control["Control"]
        
        HSplit --> Window1["Window"]
        HSplit --> VSplit
        VSplit --> Window2["Window"]
        VSplit --> Window3["Window"]
        Window --> Control1["BufferControl"]
        Window1 --> Control2["FormattedTextControl"]
        
        Buffer["Buffer"]
        Control1 --> Buffer
    end
```

Sources: [examples/full-screen/split-screen.py:29-39](), [examples/full-screen/text-editor.py:131-153](), [examples/full-screen/pager.py:57-69]()

### Examples of Full-Screen Applications

Prompt_toolkit can be used to build various types of full-screen applications:

1. **Text Editor**: A Notepad-like editor with menus, dialogs, and text editing capabilities.
   [examples/full-screen/text-editor.py]()

2. **Pager**: A file viewer with scrolling and search functionality.
   [examples/full-screen/pager.py]()

3. **Calculator/REPL**: An interactive calculator or read-eval-print loop.
   [examples/full-screen/calculator.py]()

4. **Split-Screen Applications**: Applications with multiple panels showing different content.
   [examples/full-screen/split-screen.py]()

5. **Button-Based Interfaces**: Applications utilizing clickable buttons and other widgets.
   [examples/full-screen/buttons.py]()

```mermaid
flowchart TD
    subgraph "Full-Screen Application Types"
        TextEditor["Text Editor Application"]
        Pager["Pager Application"]
        Calculator["Calculator/REPL"]
        SplitScreen["Split-Screen Application"]
        ButtonsInterface["Button-Based Interface"]
        
        Application["Application Class"] --> TextEditor
        Application --> Pager
        Application --> Calculator
        Application --> SplitScreen
        Application --> ButtonsInterface
        
        TextEditor --> |"Features"| Menu["MenuContainer"]
        TextEditor --> |"Features"| Dialogs["Dialog Windows"]
        TextEditor --> |"Features"| TextEditing["Text Editing"]
        
        Pager --> |"Features"| FileView["File Viewing"]
        Pager --> |"Features"| Search["SearchToolbar"]
        
        Calculator --> |"Features"| REPL["Input/Output Loop"]
        
        SplitScreen --> |"Features"| MultiPanel["Multiple Panels"]
        
        ButtonsInterface --> |"Features"| Buttons["Interactive Buttons"]
    end
```

Sources: [examples/full-screen/text-editor.py](), [examples/full-screen/pager.py](), [examples/full-screen/calculator.py](), [examples/full-screen/split-screen.py](), [examples/full-screen/buttons.py]()

### Key Bindings

Key bindings define how the application responds to keyboard input:

```mermaid
sequenceDiagram
    participant User as "User"
    participant KB as "KeyBindings"
    participant Handler as "Key Handler"
    participant App as "Application"
    
    User->>KB: "Press Key Combination"
    KB->>KB: "Match Key to Binding"
    KB->>Handler: "Execute Handler Function"
    Handler->>App: "Perform Action (e.g., exit)"
```

Sources: [examples/full-screen/text-editor.py:156-163](), [examples/full-screen/pager.py:73-80](), [examples/full-screen/calculator.py:65-72]()

## Progress Bars

Prompt_toolkit provides a flexible system for displaying progress bars in terminal applications.

### Basic Progress Bar Usage

The `ProgressBar` class allows you to track progress of iterative operations:

```mermaid
graph LR
    subgraph "Progress Bar Basic Flow"
        Iterator["Iterator (e.g., range(100))"]
        ProgressBar["ProgressBar Class"]
        Display["Terminal Display"]
        
        Iterator -->|"Wrapped by"| ProgressBar
        ProgressBar -->|"Renders to"| Display
    end
```

Sources: [examples/progress-bar/styled-1.py:28-33](), [examples/progress-bar/scrolling-task-name.py:12-20]()

### Progress Bar Components

Progress bars can be customized with various formatters and styles:

```mermaid
graph TD
    subgraph "Progress Bar Components"
        ProgressBar["ProgressBar"]
        Formatters["Formatters"]
        Style["Style"]
        
        ProgressBar --> Formatters
        ProgressBar --> Style
        
        Formatters --> Label["Label"]
        Formatters --> Bar["Bar"]
        Formatters --> Percentage["Percentage"]
        Formatters --> TimeLeft["TimeLeft"]
        Formatters --> SpinningWheel["SpinningWheel"]
        
        Style --> TitleStyle["Title Style"]
        Style --> BarStyle["Bar Style"]
        Style --> LabelStyle["Label Style"]
    end
```

Sources: [examples/progress-bar/styled-2.py:30-39](), [examples/progress-bar/styled-1.py:12-24]()

## Dialogs

Dialogs are floating windows that appear on top of the main application interface for temporary interactions like input, messages, or confirmations.

### Dialog Implementation Pattern

```mermaid
graph TD
    subgraph "Dialog System"
        Dialog["Dialog"]
        Float["Float Container"]
        Future["Future (for async)"]
        
        Dialog -->|"Contained in"| Float
        Dialog -->|"Result returned via"| Future
        
        Float -->|"Added to"| RootContainer["Root Container's Floats"]
        Future -->|"Awaited by"| AsyncFunction["Async Function"]
        
        Dialog --> Body["Dialog Body"]
        Dialog --> Buttons["Dialog Buttons"]
        
        Body --> HSplit["HSplit"]
        Body --> Label["Label"]
        Body --> TextArea["TextArea"]
        
        Buttons --> OkButton["OK Button"]
        Buttons --> CancelButton["Cancel Button"]
    end
```

Sources: [examples/full-screen/text-editor.py:73-128](), [examples/full-screen/text-editor.py:196-219]()

### Dialog Types

Prompt_toolkit supports different types of dialogs:

1. **Text Input Dialog**: For collecting text input from the user.
   [examples/full-screen/text-editor.py:73-108]()

2. **Message Dialog**: For displaying information to the user.
   [examples/full-screen/text-editor.py:110-128]()

3. **Custom Dialogs**: You can build custom dialogs by combining container and control components.

```mermaid
sequenceDiagram
    participant MainApp as "Main Application"
    participant DialogFunc as "Dialog Function"
    participant Dialog as "Dialog Object"
    participant User as "User"
    
    MainApp->>DialogFunc: "Call (e.g., show_dialog_as_float)"
    DialogFunc->>Dialog: "Create Dialog"
    DialogFunc->>MainApp: "Add Float to Root Container"
    MainApp->>User: "Display Dialog"
    User->>Dialog: "Interact (OK/Cancel)"
    Dialog->>DialogFunc: "Set Future Result"
    DialogFunc->>MainApp: "Return Result"
    DialogFunc->>MainApp: "Remove Float"
```

Sources: [examples/full-screen/text-editor.py:171-203](), [examples/full-screen/text-editor.py:196-219]()

## Remote Access

Prompt_toolkit applications can be exposed over network protocols, allowing remote access to your terminal applications.

### Remote Access Architecture

```mermaid
graph TD
    subgraph "Remote Access System"
        App["Application"]
        TelnetServer["TelnetServer"]
        SSHServer["SSHServer"]
        Clients["Remote Clients"]
        
        App -->|"Served via"| TelnetServer
        App -->|"Served via"| SSHServer
        
        TelnetServer -->|"Connected to"| Clients
        SSHServer -->|"Connected to"| Clients
    end
```

The SSH and Telnet servers in prompt_toolkit allow you to expose your application over network connections. This enables scenarios such as:

1. Remote administration tools
2. Multi-user terminal applications
3. Accessing applications from systems without required dependencies
4. Centralized terminal interfaces accessible from multiple locations

While the provided example files don't directly demonstrate remote access, this functionality is part of the prompt_toolkit architecture as shown in the overview diagrams provided.

## Integration Between Features

Advanced prompt_toolkit applications often combine multiple features for rich user experiences:

```mermaid
graph TD
    subgraph "Feature Integration"
        App["Application"]
        FullScreen["Full-Screen UI"]
        PBar["Progress Bars"]
        DialogSystem["Dialog System"]
        RemoteAccess["Remote Access"]
        
        App --> FullScreen
        App --> PBar
        App --> DialogSystem
        App --> RemoteAccess
        
        FullScreen -->|"Can contain"| PBar
        FullScreen -->|"Can show"| DialogSystem
        RemoteAccess -->|"Exposes"| FullScreen
    end
```

A complex prompt_toolkit application might use a full-screen interface with a custom layout, display progress bars for long-running operations, show dialogs for user input, and be accessible remotely through SSH or Telnet.

Sources: Combined understanding from all example files

## Summary Table of Advanced Features

| Feature | Main Classes | Key Properties | Example Files |
|---------|--------------|----------------|--------------|
| Full-Screen Applications | `Application` | `full_screen=True` | text-editor.py, pager.py, calculator.py |
| Layout System | `HSplit`, `VSplit`, `Window` | Container hierarchy | split-screen.py, text-editor.py |
| Key Bindings | `KeyBindings` | Handler functions | All full-screen examples |
| Progress Bars | `ProgressBar` | Formatters, styles | styled-1.py, styled-2.py |
| Dialogs | `Dialog`, `Float` | Async/await pattern | text-editor.py (TextInputDialog, MessageDialog) |
| Remote Access | `TelnetServer`, `SSHServer` | Network exposure | Not directly shown in examples |

With these advanced features, prompt_toolkit enables building sophisticated terminal-based applications that rival GUI applications in functionality while maintaining the efficiency and scriptability of command-line tools.

---

# Page: Full-Screen Applications

# Full-Screen Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pages/asking_for_input.rst](docs/pages/asking_for_input.rst)
- [docs/pages/full_screen_apps.rst](docs/pages/full_screen_apps.rst)
- [docs/pages/printing_text.rst](docs/pages/printing_text.rst)
- [docs/pages/reference.rst](docs/pages/reference.rst)
- [examples/full-screen/buttons.py](examples/full-screen/buttons.py)
- [examples/full-screen/calculator.py](examples/full-screen/calculator.py)
- [examples/full-screen/pager.py](examples/full-screen/pager.py)
- [examples/full-screen/split-screen.py](examples/full-screen/split-screen.py)
- [examples/full-screen/text-editor.py](examples/full-screen/text-editor.py)
- [examples/print-text/pygments-tokens.py](examples/print-text/pygments-tokens.py)

</details>



This page explains how to build complex terminal applications with prompt_toolkit that take over the entire terminal screen. While the [Asking for Input](#3.1) page covers creating prompts for user input, full-screen applications provide a more comprehensive UI framework for terminal-based applications with multiple components, layouts, and interactive elements.

## Basic Concepts

A full-screen application in prompt_toolkit takes over the entire terminal screen (using the alternate screen buffer) and provides a complete user interface with multiple windows, controls, and key bindings. Unlike simple prompts, full-screen applications typically have more complex layouts and can include multiple interactive elements.

```mermaid
graph TD
    subgraph "Full-Screen Application"
        App["Application"] -->|contains| Layout["Layout"]
        App -->|handles| KeyBindings["Key Bindings"]
        App -->|uses| Style["Style"]
        App -->|runs in| IO["I/O"]
        
        Layout -->|arranges| Containers["Containers"]
        Containers -->|contain| Controls["UI Controls"]
        
        Controls --> Buffer["Buffer"]
    end
```

Sources: [docs/pages/full_screen_apps.rst:1-51](docs/pages/full_screen_apps.rst:1-51)

### Creating a Simple Application

The most basic full-screen application can be created with just a few lines of code:

```python
from prompt_toolkit import Application

app = Application(full_screen=True)
app.run()
```

This will display a minimal application with a message "No layout specified. Press ENTER to quit." The `full_screen=True` parameter is crucial as it makes the application run in the alternate screen buffer, taking over the entire terminal.

Sources: [docs/pages/full_screen_apps.rst:29-51](docs/pages/full_screen_apps.rst:29-51)

## Application Components

A prompt_toolkit application consists of several key components:

```mermaid
graph TD
    subgraph "Application Architecture"
        App["Application"] -->|contains| Layout["Layout"]
        App -->|processes| Input["Input"]
        App -->|produces| Output["Output"]
        App -->|uses| EventLoop["Event Loop"]
        App -->|handles| KeyBindings["Key Bindings"]
        App -->|applies| Style["Style"]
        
        Layout -->|contains| RootContainer["Root Container"]
        Layout -->|tracks| Focus["Focus"]
        
        RootContainer -->|may contain| Container1["Container (HSplit, VSplit, etc.)"]
        RootContainer -->|may contain| Window["Window"]
        
        Window -->|contains| Control["UI Control"]
        
        Control -->|may be| BufferControl["BufferControl"]
        Control -->|may be| FormattedTextControl["FormattedTextControl"]
        
        BufferControl -->|edits| Buffer["Buffer"]
    end
```

Sources: [docs/pages/full_screen_apps.rst:52-89](docs/pages/full_screen_apps.rst:52-89), [docs/pages/reference.rst:4-11](docs/pages/reference.rst:4-11)

### I/O Objects

Every `Application` instance requires I/O objects:

- **Input**: An abstraction of the input stream (stdin)
- **Output**: An abstraction of the output stream (stdout)
- **Event Loop**: Handles user input and dispatches it to appropriate handlers

The input and output objects are typically created automatically unless you need to customize them. The event loop runs until the application exits (typically when `Application.exit()` is called).

Sources: [docs/pages/full_screen_apps.rst:65-89](docs/pages/full_screen_apps.rst:65-89)

## The Layout System

The layout system is one of the most important parts of a full-screen application, as it defines how the UI is organized.

```mermaid
graph TD
    subgraph "Layout Hierarchy"
        Layout["Layout"] -->|contains| RootContainer["Root Container"]
        
        RootContainer -->|may be| HSplit["HSplit"]
        RootContainer -->|may be| VSplit["VSplit"]
        RootContainer -->|may be| FloatContainer["FloatContainer"]
        
        HSplit -->|contains| Window1["Window"]
        VSplit -->|contains| Window2["Window"]
        FloatContainer -->|contains| Window3["Window"]
        
        Window1 -->|contains| Control1["UIControl"]
        Window2 -->|contains| Control2["UIControl"]
        Window3 -->|contains| Control3["UIControl"]
        
        Control1 -->|may be| BufferControl["BufferControl"]
        Control2 -->|may be| FormattedTextControl["FormattedTextControl"]
        
        BufferControl -->|edits| Buffer["Buffer"]
    end
```

Sources: [docs/pages/full_screen_apps.rst:91-145](docs/pages/full_screen_apps.rst:91-145), [docs/pages/reference.rst:149-195](docs/pages/reference.rst:149-195)

### Containers and Controls

The layout system has multiple layers of abstraction:

1. **Containers**: Arrange the layout by splitting the screen into regions
   - `HSplit`: Horizontal split (top/bottom)
   - `VSplit`: Vertical split (left/right)
   - `FloatContainer`: Shows floating windows on top of other containers
   - `Window`: Special container that can hold a `UIControl`

2. **UI Controls**: Generate the actual content
   - `BufferControl`: Shows editable/scrollable text
   - `FormattedTextControl`: Shows static formatted text

Here's an example of a simple layout with split windows:

```python
buffer1 = Buffer()  # Editable buffer

root_container = VSplit([
    Window(content=BufferControl(buffer=buffer1)),
    Window(width=1, char='|'),
    Window(content=FormattedTextControl(text='Hello world')),
])

layout = Layout(root_container)
app = Application(layout=layout, full_screen=True)
```

Sources: [docs/pages/full_screen_apps.rst:146-228](docs/pages/full_screen_apps.rst:146-228), [examples/full-screen/split-screen.py:9-43](examples/full-screen/split-screen.py:9-43)

### Widgets

Beyond the low-level containers and controls, prompt_toolkit provides higher-level widgets that combine multiple containers and controls:

- `TextArea`: A text area with editing capabilities
- `Button`: A clickable button
- `Frame`: A border around other widgets
- `Label`: Static text display
- `Dialog`: A dialog window with a title and buttons

These widgets all have a `__pt_container__` method that returns the underlying container structure.

Sources: [docs/pages/full_screen_apps.rst:132-144](docs/pages/full_screen_apps.rst:132-144), [docs/pages/reference.rst:286-294](docs/pages/reference.rst:286-294), [examples/full-screen/buttons.py:32-59](examples/full-screen/buttons.py:32-59)

## Focusing Windows

The `Layout` class tracks which window or control has the focus. You can change focus programmatically using the `Layout.focus()` method:

```python
from prompt_toolkit.application import get_app

# Focus a specific window
window = Window(...)
get_app().layout.focus(window)

# You can also focus a buffer, a control, or other elements
buffer = Buffer()
get_app().layout.focus(buffer)
```

Focus management is often handled in key bindings or event handlers.

Sources: [docs/pages/full_screen_apps.rst:238-264](docs/pages/full_screen_apps.rst:238-264), [examples/full-screen/text-editor.py:207-217](examples/full-screen/text-editor.py:207-217)

## Key Bindings

Key bindings define how the application responds to keyboard input. There are two types of key bindings:

1. **Global key bindings**: Active throughout the application
2. **Control-specific key bindings**: Only active when a specific control is focused

```mermaid
graph TD
    subgraph "Key Binding System"
        KB["KeyBindings"] -->|contains| Handler1["Key Handler"]
        KB -->|contains| Handler2["Key Handler"]
        
        Handler1 -->|may have| Filter["Filter/Condition"]
        
        App["Application"] -->|uses| KB
        Control["UIControl"] -->|may have| ControlKB["Control-specific KeyBindings"]
        
        Event["Key Event"] -->|processed by| KeyProcessor["Key Processor"]
        KeyProcessor -->|checks| KB
        KeyProcessor -->|may invoke| Handler1
        KeyProcessor -->|may modify| Buffer["Buffer"]
    end
```

Sources: [docs/pages/full_screen_apps.rst:265-324](docs/pages/full_screen_apps.rst:265-324), [docs/pages/reference.rst:317-332](docs/pages/reference.rst:317-332)

### Creating Key Bindings

Here's how to create and register key bindings:

```python
from prompt_toolkit import Application
from prompt_toolkit.key_binding import KeyBindings

kb = KeyBindings()

@kb.add('c-q')
def exit_(event):
    """
    Pressing Ctrl-Q will exit the user interface.
    """
    event.app.exit()

app = Application(key_bindings=kb, full_screen=True)
```

Key bindings can use conditions to determine when they're active:

```python
from prompt_toolkit.filters import Condition

@Condition
def is_active():
    return True  # Some condition

@kb.add('c-t', filter=is_active)
def handler(event):
    # Only executed when is_active returns True
    pass
```

Sources: [docs/pages/full_screen_apps.rst:286-324](docs/pages/full_screen_apps.rst:286-324), [examples/full-screen/split-screen.py:81-113](examples/full-screen/split-screen.py:81-113)

### Modal Containers

Containers like `VSplit`, `HSplit`, and `FloatContainer` can be made "modal" by setting `modal=True`. This means that key bindings from parent containers won't be active when the modal container has focus:

```python
from prompt_toolkit.layout.containers import HSplit

modal_container = HSplit([
    # Child containers
], modal=True)
```

This is useful for dialogs and other UI components that should capture all keyboard input.

Sources: [docs/pages/full_screen_apps.rst:327-348](docs/pages/full_screen_apps.rst:327-348), [examples/full-screen/text-editor.py:98-104](examples/full-screen/text-editor.py:98-104)

## Common UI Patterns

Several common UI patterns can be implemented with prompt_toolkit:

### Text Editor

A text editor typically includes:
- A `TextArea` for text editing
- Key bindings for text manipulation
- Menus or toolbars for commands
- Search functionality

Example: [examples/full-screen/text-editor.py](examples/full-screen/text-editor.py)

### Pager

A pager displays content (like a file) with scrolling capabilities:
- A `TextArea` with `read_only=True`
- Scrolling key bindings
- Optional features like line numbers and syntax highlighting

Example: [examples/full-screen/pager.py](examples/full-screen/pager.py)

### Split Screens

Split screens divide the terminal into multiple regions:
- `VSplit` for side-by-side views
- `HSplit` for top-bottom views
- Optional divider lines between regions

Example: [examples/full-screen/split-screen.py](examples/full-screen/split-screen.py)

### Interactive REPL

A REPL (Read-Eval-Print Loop) typically has:
- Input field for entering commands
- Output area for displaying results
- History navigation

Example: [examples/full-screen/calculator.py](examples/full-screen/calculator.py)

```mermaid
graph TD
    subgraph "Common UI Patterns"
        Editor["Text Editor"] -->|uses| TextArea1["TextArea with editing"]
        Editor -->|has| Menu["Menu System"]
        Editor -->|has| Search["Search Functionality"]
        
        Pager["Pager"] -->|uses| TextArea2["TextArea (read-only)"]
        Pager -->|has| StatusBar["Status Bar"]
        Pager -->|has| Search
        
        Split["Split Screen"] -->|uses| VSplit["VSplit/HSplit"]
        Split -->|contains| LeftPane["Left Pane"]
        Split -->|contains| RightPane["Right Pane"]
        
        REPL["REPL/Calculator"] -->|has| InputField["Input Field"]
        REPL -->|has| OutputArea["Output Area"]
        REPL -->|has| History["Command History"]
    end
```

Sources: [examples/full-screen/text-editor.py](examples/full-screen/text-editor.py), [examples/full-screen/pager.py](examples/full-screen/pager.py), [examples/full-screen/split-screen.py](examples/full-screen/split-screen.py), [examples/full-screen/calculator.py](examples/full-screen/calculator.py)

## Advanced Features

### Styling

Applications can be styled using a `Style` object:

```python
from prompt_toolkit.styles import Style

style = Style.from_dict({
    'status': 'reverse',
    'status.position': '#aaaa00',
    'status.key': '#ffaa00',
})

app = Application(style=style, full_screen=True)
```

Styles can be applied to UI elements by setting the `style` attribute to a class name:

```python
Window(content=FormattedTextControl(...), style='class:status')
```

Sources: [examples/full-screen/pager.py:83-90](examples/full-screen/pager.py:83-90), [docs/pages/printing_text.rst:125-158](docs/pages/printing_text.rst:125-158)

### Mouse Support

Mouse support can be enabled by setting `mouse_support=True`:

```python
app = Application(mouse_support=True, full_screen=True)
```

This allows users to click on UI elements, select text, and scroll.

Sources: [examples/full-screen/pager.py:94-101](examples/full-screen/pager.py:94-101), [examples/full-screen/text-editor.py:367-373](examples/full-screen/text-editor.py:367-373)

### Input Processors

Input processors modify the content of a `BufferControl` before display:

- `HighlightSearchProcessor`: Highlight search results
- `PasswordProcessor`: Display input as asterisks
- `BracketsMismatchProcessor`: Highlight bracket mismatches
- `TabsProcessor`: Visualize tabs as spaces or symbols

```python
from prompt_toolkit.layout.processors import HighlightSearchProcessor

buffer_control = BufferControl(
    buffer=buffer,
    input_processors=[HighlightSearchProcessor()]
)
```

Sources: [docs/pages/full_screen_apps.rst:382-423](docs/pages/full_screen_apps.rst:382-423), [docs/pages/reference.rst:268-270](docs/pages/reference.rst:268-270)

## Complete Example

Here's a minimal example of a full-screen application with a split layout:

```python
from prompt_toolkit import Application
from prompt_toolkit.buffer import Buffer
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout.containers import VSplit, Window
from prompt_toolkit.layout.controls import BufferControl, FormattedTextControl
from prompt_toolkit.layout.layout import Layout

# Create a buffer for editable text
buffer = Buffer()

# Create a layout with a split screen
root_container = VSplit([
    # Left side: editable buffer
    Window(content=BufferControl(buffer=buffer)),
    # Middle: vertical line
    Window(width=1, char='|'),
    # Right side: static text
    Window(content=FormattedTextControl(text='Hello world')),
])

# Create the layout
layout = Layout(root_container)

# Create key bindings
kb = KeyBindings()
@kb.add('c-c')
def exit_(event):
    event.app.exit()

# Create and run the application
app = Application(
    layout=layout,
    key_bindings=kb,
    full_screen=True,
    mouse_support=True
)
app.run()
```

This creates a simple split-screen application with an editable buffer on the left, a vertical line in the middle, and static text on the right. The application can be exited by pressing Ctrl+C.

Sources: [examples/full-screen/split-screen.py](examples/full-screen/split-screen.py)

## Conclusion

Full-screen applications in prompt_toolkit offer a powerful way to create complex terminal user interfaces. By combining containers, controls, key bindings, and styling, you can build everything from text editors to REPLs, pagers, and custom applications with rich UI elements.

For more complex examples, see the [examples/full-screen/](examples/full-screen/) directory in the prompt_toolkit repository, which includes implementations of various UI patterns that can be used as starting points for your own applications.

---

# Page: Progress Bars

# Progress Bars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CHANGELOG](CHANGELOG)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/progress-bar/scrolling-task-name.py](examples/progress-bar/scrolling-task-name.py)
- [examples/progress-bar/styled-1.py](examples/progress-bar/styled-1.py)
- [examples/progress-bar/styled-2.py](examples/progress-bar/styled-2.py)
- [src/prompt_toolkit/__init__.py](src/prompt_toolkit/__init__.py)

</details>



This document explains how to use and customize progress bars in the Python Prompt Toolkit library. Progress bars provide visual feedback for long-running operations, making it easier for users to track the status of tasks. For information about other types of interactive interfaces like dialogs, see [Dialogs](#4.3).

## Overview

The prompt_toolkit progress bar system offers a user-friendly API for displaying and customizing terminal-based progress indicators. Progress bars in prompt_toolkit:

- Track progress automatically when iterating through sequences
- Support multiple concurrent tasks
- Allow extensive customization of appearance and displayed information
- Work properly in both threaded and non-threaded environments
- Can be styled to match your application's look and feel

```mermaid
graph TD
    subgraph "Progress Bar Architecture"
        ProgressBar["ProgressBar"]
        ProgressBarCounter["ProgressBarCounter"]
        App["Application"]
        Formatters["Formatters"]
        Style["Style"]
        
        ProgressBar --> App
        ProgressBar --> ProgressBarCounter
        ProgressBar --> Formatters
        ProgressBar --> Style
    end
    
    subgraph "Formatter Types"
        Label["Label"]
        Bar["Bar"]
        Percentage["Percentage"] 
        TimeElapsed["TimeElapsed"]
        TimeLeft["TimeLeft"]
        IterationsPerSecond["IterationsPerSecond"]
        SpinningWheel["SpinningWheel"]
        Rainbow["Rainbow"]
        Text["Text"]
    end
    
    Formatters --> Label
    Formatters --> Bar
    Formatters --> Percentage
    Formatters --> TimeElapsed
    Formatters --> TimeLeft
    Formatters --> IterationsPerSecond
    Formatters --> SpinningWheel
    Formatters --> Rainbow
    Formatters --> Text
```

Sources: examples/progress-bar/styled-1.py, examples/progress-bar/styled-2.py

## Basic Usage

The most basic way to use a progress bar is through the `ProgressBar` class from the shortcuts module. It's designed to be used as a context manager that wraps an iterable:

```python
from prompt_toolkit.shortcuts import ProgressBar
import time

with ProgressBar() as pb:
    for i in pb(range(100)):
        time.sleep(0.1)  # Simulate work
```

When you wrap an iterable with the progress bar instance (`pb(range(100))`), it returns a new iterable that, when consumed, automatically updates the progress display.

Sources: examples/progress-bar/styled-1.py

## Progress Bar Components

A progress bar in prompt_toolkit is composed of several components, each responsible for a specific aspect of the display:

```mermaid
graph TD
    subgraph "Progress Bar UI Components"
        Title["Title"]
        Tasks["Tasks List"]
        Task["Individual Task"]
        ProgressIndicator["Progress Indicator"]
        TaskLabel["Task Label"]
        MetricsArea["Metrics Area"]
    end
    
    subgraph "Task Metrics"
        Percentage["Percentage Complete"]
        Counter["Current/Total Counter"]
        ElapsedTime["Elapsed Time"]
        RemainingTime["Remaining Time"]
        Speed["Processing Speed"]
    end
    
    Title --> Tasks
    Tasks --> Task
    Task --> TaskLabel
    Task --> ProgressIndicator
    Task --> MetricsArea
    MetricsArea --> Percentage
    MetricsArea --> Counter
    MetricsArea --> ElapsedTime
    MetricsArea --> RemainingTime
    MetricsArea --> Speed
```

Sources: examples/progress-bar/styled-1.py, examples/progress-bar/styled-2.py

## Customizing Progress Bars

### Styling

Progress bars can be styled using prompt_toolkit's style system. You can customize colors, underlines, and other text attributes for different parts of the progress bar:

```python
from prompt_toolkit.shortcuts import ProgressBar
from prompt_toolkit.styles import Style

style = Style.from_dict({
    "title": "underline",
    "label": "bold",
    "percentage": "",
    "bar-a": "",
    "bar-b": "",
    "bar-c": "underline",
    "current": "",
    "total": "",
    "time-elapsed": "",
    "time-left": "",
})

with ProgressBar(style=style, title="Custom Styled Progress Bar") as pb:
    # Use the progress bar...
```

The style dictionary keys correspond to different elements of the progress bar:

| Style Key | Description |
|-----------|-------------|
| title | The main title of the progress bar |
| label | The label for each individual task |
| percentage | The percentage complete indicator |
| bar-a | The completed portion of the progress bar |
| bar-b | The head of the progress bar |
| bar-c | The incomplete portion of the progress bar |
| current | The current counter |
| total | The total counter |
| time-elapsed | The elapsed time display |
| time-left | The estimated time remaining |

Sources: examples/progress-bar/styled-1.py

### Custom Formatters

For more granular control, you can define custom formatters that determine exactly what information is displayed and how:

```python
from prompt_toolkit.shortcuts import ProgressBar
from prompt_toolkit.shortcuts.progress_bar import formatters
from prompt_toolkit.formatted_text import HTML

custom_formatters = [
    formatters.Label(),
    formatters.Text(" "),
    formatters.SpinningWheel(),
    formatters.Text(" "),
    formatters.Bar(),
    formatters.Text(" "),
    formatters.Percentage(),
    formatters.Text(" ("),
    formatters.TimeLeft(),
    formatters.Text(")"),
]

with ProgressBar(formatters=custom_formatters) as pb:
    # Use the progress bar...
```

The available formatters include:

| Formatter | Description |
|-----------|-------------|
| Label | Shows the task label |
| Bar | The actual progress bar graphic |
| Percentage | Shows completion percentage |
| TimeElapsed | Shows elapsed time |
| TimeLeft | Shows estimated time remaining |
| IterationsPerSecond | Shows processing speed |
| SpinningWheel | Displays an animated spinning wheel |
| Text | Displays static text |
| Rainbow | Applies a rainbow effect to another formatter |

Sources: examples/progress-bar/styled-2.py

## Advanced Features

### Multiple Concurrent Tasks

Progress bars can track multiple tasks simultaneously:

```python
with ProgressBar() as pb:
    task1 = pb(range(100), label="Task 1")
    task2 = pb(range(150), label="Task 2")
    task3 = pb(range(200), label="Task 3")
    
    for i in task1:
        # Work on task 1
        
    for i in task2:
        # Work on task 2
        
    for i in task3:
        # Work on task 3
```

### Thread Safety

The progress bar system in prompt_toolkit has been optimized for thread safety, making it suitable for use in multi-threaded applications. This is particularly important when tracking progress of background operations:

```mermaid
graph TD
    subgraph "Thread Safety Architecture"
        MainThread["Main Thread"]
        ProgressBar["ProgressBar"]
        WorkerThread1["Worker Thread 1"]
        WorkerThread2["Worker Thread 2"]
        SafeUpdate["Thread-safe Update Mechanism"]
        Rendering["UI Rendering"]
    end
    
    MainThread --> ProgressBar
    ProgressBar --> Rendering
    WorkerThread1 --> SafeUpdate
    WorkerThread2 --> SafeUpdate
    SafeUpdate --> ProgressBar
```

Sources: CHANGELOG:447-448

### Cancellation Support

Progress bars support cancellation through the Control-C key binding. You can customize the cancellation behavior by providing a `cancel_callback`:

```python
def custom_cancel(event):
    """Custom cancellation handler."""
    print("Operation cancelled!")
    return False  # Don't propagate KeyboardInterrupt

with ProgressBar(cancel_callback=custom_cancel) as pb:
    # Use the progress bar...
```

Sources: CHANGELOG:219-225

### ProgressBarCounter

For more direct control over progress updates, you can use the `ProgressBarCounter` class:

```python
with ProgressBar() as pb:
    counter = pb.counter(total=100, label="Manual progress")
    
    for i in range(100):
        # Do some work
        counter.item_completed()
```

The `ProgressBarCounter` has properties like `stopped` to check if a task has been stopped or completed.

Sources: CHANGELOG:641-643

## Example Use Cases

### Long Task Names

When task names are too long for the available width, the progress bar will automatically scroll the task name:

```python
with ProgressBar() as pb:
    for i in pb(
        range(100),
        label="This is a very very very long task that requires horizontal scrolling...",
    ):
        # Work on task
```

Sources: examples/progress-bar/scrolling-task-name.py

### Custom Bar Appearance

You can customize the appearance of the progress bar itself by changing the symbols used for different parts:

```python
from prompt_toolkit.shortcuts.progress_bar import formatters

custom_bar = formatters.Bar(sym_a="#", sym_b="#", sym_c=".")
# sym_a: completed portion
# sym_b: head of the bar
# sym_c: incomplete portion
```

Sources: examples/progress-bar/styled-2.py:36

## Performance Considerations

Recent versions of prompt_toolkit have improved the performance of progress bar formatters, especially for applications that display many progress bars simultaneously or update progress very frequently.

Sources: CHANGELOG:87

## Integration with Other prompt_toolkit Components

The progress bar system integrates with the rest of the prompt_toolkit architecture:

```mermaid
graph TD
    subgraph "prompt_toolkit Integration"
        ProgressBar["ProgressBar"]
        Application["Application"]
        KeyBindings["Key Bindings"]
        Formatting["Formatted Text"]
        Styling["Style System"]
        Terminal["Terminal Renderer"]
    end
    
    ProgressBar --> Application
    Application --> Terminal
    ProgressBar --> KeyBindings
    ProgressBar --> Formatting
    ProgressBar --> Styling
    
    subgraph "User Interaction"
        UserCancel["User Cancellation (Ctrl+C)"]
        WindowResize["Terminal Resize"]
        UserInput["Other User Input"]
    end
    
    UserCancel --> KeyBindings
    WindowResize --> Application
    UserInput --> Application
```

Sources: CHANGELOG:219-225, CHANGELOG:444-446

## Summary

The progress bar system in prompt_toolkit provides a flexible and customizable way to display progress information for long-running tasks. With support for styling, custom formatters, and thread-safe operation, it can be adapted to fit a wide range of applications.

---

# Page: Dialogs

# Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dialogs/checkbox_dialog.py](examples/dialogs/checkbox_dialog.py)
- [examples/full-screen/buttons.py](examples/full-screen/buttons.py)
- [examples/full-screen/calculator.py](examples/full-screen/calculator.py)
- [examples/full-screen/pager.py](examples/full-screen/pager.py)
- [examples/full-screen/split-screen.py](examples/full-screen/split-screen.py)
- [examples/full-screen/text-editor.py](examples/full-screen/text-editor.py)

</details>



This page documents the dialog system in prompt_toolkit, which provides a way to create interactive pop-up windows for user input, notifications, and selections. Dialogs are implemented as UI components that can be displayed modally or as floating windows within a full-screen application.

For information about creating full-screen applications, see [Full-Screen Applications](#4.1), and for displaying progress indicators, see [Progress Bars](#4.2).

## Purpose and Types of Dialogs

Prompt_toolkit offers two approaches to creating dialogs:

1. **High-level dialog functions** - Convenient, pre-built dialog functions for common use cases
2. **Custom dialog components** - Flexibility to create custom dialogs using the `Dialog` widget

```mermaid
graph TD
    subgraph "Dialog System"
        subgraph "High-level Functions"
            message["message_dialog()"]
            input["input_dialog()"]
            confirm["confirmation_dialog()"]
            radiolist["radiolist_dialog()"]
            checkbox["checkboxlist_dialog()"]
        end
        
        subgraph "Custom Implementation"
            dialog["Dialog Class"]
            custom["Custom Dialog Classes"]
        end
        
        subgraph "Dialog Components"
            title["Title"]
            body["Body Container"]
            buttons["Button List"]
        end
        
        dialog --> title
        dialog --> body
        dialog --> buttons
        custom --> dialog
        
        highLevel["High-level Dialog Functions"] --> dialog
        message --> highLevel
        input --> highLevel
        confirm --> highLevel
        radiolist --> highLevel
        checkbox --> highLevel
    end
```

Sources: [examples/dialogs/checkbox_dialog.py:10-37](), [examples/full-screen/text-editor.py:73-128]()

## High-level Dialog Functions

Prompt_toolkit provides several built-in dialog functions in the `prompt_toolkit.shortcuts` module for common use cases:

| Function | Purpose |
|----------|---------|
| `message_dialog()` | Displays a message with OK button |
| `input_dialog()` | Prompts for text input |
| `yes_no_dialog()` | Asks a yes/no question |
| `button_dialog()` | Presents custom buttons |
| `radiolist_dialog()` | Lets user select one option from a list |
| `checkboxlist_dialog()` | Lets user select multiple options from a list |

These functions return a value when the dialog is closed (user input or selection).

Example of using a checkbox dialog:

```python
from prompt_toolkit.shortcuts import checkboxlist_dialog

results = checkboxlist_dialog(
    title="CheckboxList dialog",
    text="What would you like in your breakfast?",
    values=[
        ("eggs", "Eggs"),
        ("bacon", "Bacon"),
        ("croissants", "Croissants"),
    ],
).run()
```

Sources: [examples/dialogs/checkbox_dialog.py:10-30]()

## Custom Dialog Implementation

For more complex requirements, you can create custom dialogs using the `Dialog` container class from `prompt_toolkit.widgets`. This approach gives you full control over the dialog's appearance and behavior.

```mermaid
classDiagram
    class Dialog {
        title: str
        body: Container
        buttons: List[Button]
        width: Dimension
        modal: bool
    }
    
    class TextInputDialog {
        dialog: Dialog
        text_area: TextArea
        future: Future
        __pt_container__()
    }
    
    class MessageDialog {
        dialog: Dialog
        future: Future
        __pt_container__()
    }
    
    Dialog <-- TextInputDialog
    Dialog <-- MessageDialog
```

Custom dialogs typically:
1. Create a container for the dialog content
2. Define dialog buttons with handlers
3. Implement the `__pt_container__` protocol to make the class usable as a container
4. Use `future` objects to make dialogs awaitable

Example of a custom text input dialog:

```python
class TextInputDialog:
    def __init__(self, title="", label_text="", completer=None):
        self.future = Future()
        
        # Create text area and buttons
        self.text_area = TextArea(completer=completer, multiline=False)
        ok_button = Button(text="OK", handler=lambda: self.future.set_result(self.text_area.text))
        cancel_button = Button(text="Cancel", handler=lambda: self.future.set_result(None))
        
        # Create dialog container
        self.dialog = Dialog(
            title=title,
            body=HSplit([Label(text=label_text), self.text_area]),
            buttons=[ok_button, cancel_button],
            width=D(preferred=80),
            modal=True,
        )
    
    def __pt_container__(self):
        return self.dialog
```

Sources: [examples/full-screen/text-editor.py:73-108](), [examples/full-screen/text-editor.py:110-128]()

## Displaying Dialogs

There are two main approaches to displaying dialogs in a full-screen application:

### 1. As a Float Container

The most common approach is to display dialogs as floating windows using a `Float` container. This is done by:

1. Creating a `Float` object with the dialog as content
2. Adding the float to the application's floats list
3. Focusing the dialog
4. Awaiting the dialog's future to get the result
5. Removing the float when done

```python
async def show_dialog_as_float(dialog):
    float_ = Float(content=dialog)
    root_container.floats.insert(0, float_)
    
    app = get_app()
    focused_before = app.layout.current_window
    app.layout.focus(dialog)
    
    result = await dialog.future
    
    app.layout.focus(focused_before)
    root_container.floats.remove(float_)
    
    return result
```

Sources: [examples/full-screen/text-editor.py:204-219]()

### 2. Using Modal Containers

Dialogs can also be displayed using a `ModalContainer`, which grays out the background application while the dialog is displayed.

## Dialog Examples and Use Cases

### Text Input Dialog

Used to get text input from the user, optionally with auto-completion.

```python
open_dialog = TextInputDialog(
    title="Open file",
    label_text="Enter the path of a file:",
    completer=PathCompleter(),
)

path = await show_dialog_as_float(open_dialog)
```

Sources: [examples/full-screen/text-editor.py:171-180]()

### Message Dialog

Used to display information to the user with a simple OK button.

```python
def show_message(title, text):
    async def coroutine():
        dialog = MessageDialog(title, text)
        await show_dialog_as_float(dialog)

    ensure_future(coroutine())
```

Sources: [examples/full-screen/text-editor.py:196-201](), [examples/dialogs/checkbox_dialog.py:32-35]()

### "Go to Line" Dialog

Example from the text editor that shows how to validate and process input from a dialog:

```python
async def coroutine():
    dialog = TextInputDialog(title="Go to line", label_text="Line number:")
    line_number = await show_dialog_as_float(dialog)
    
    try:
        line_number = int(line_number)
    except ValueError:
        show_message("Invalid line number")
    else:
        text_field.buffer.cursor_position = (
            text_field.buffer.document.translate_row_col_to_index(
                line_number - 1, 0
            )
        )
```

Sources: [examples/full-screen/text-editor.py:235-252]()

## Dialog Architecture and Components

Dialogs in prompt_toolkit integrate with the application layout system and other UI components.

```mermaid
graph TD
    subgraph "Application Architecture"
        app["Application"]
        layout["Layout"]
        floats["Floats"]
        container["Container Hierarchy"]
        dialog["Dialog"]
        
        app --> layout
        layout --> container
        layout --> floats
        floats --> dialog
        
        subgraph "Dialog Components"
            title["Dialog Title"]
            body["Dialog Body"]
            hsplit["HSplit Container"]
            label["Label Control"]
            textArea["TextArea Control"]
            buttons["Dialog Buttons"]
            
            dialog --> title
            dialog --> body
            dialog --> buttons
            body --> hsplit
            hsplit --> label
            hsplit --> textArea
        end
    end
```

Sources: [examples/full-screen/text-editor.py:98-104](), [examples/full-screen/text-editor.py:119-125]()

## Creating Effective Dialogs

When implementing dialogs in your application, consider these best practices:

1. **Keep dialogs focused** - Each dialog should handle a single task or question
2. **Provide clear titles and labels** - Help users understand what input is expected
3. **Offer sensible defaults** when possible
4. **Handle errors gracefully** - Validate input and display meaningful error messages
5. **Make dialogs keyboard-accessible** - Ensure all dialog functions can be accessed via keyboard
6. **Consider asyncio integration** - Use asyncio-compatible patterns for dialogs that need to wait for user input

## Styling Dialogs

Dialogs can be styled using prompt_toolkit's style system. The main style classes for dialogs are:

| Style Class | Component |
|-------------|-----------|
| `dialog` | The entire dialog |
| `dialog.title` | The dialog title |
| `dialog.body` | The body container |
| `dialog.shadow` | The dialog shadow |
| `button` | Dialog buttons |

Example of styling a dialog:

```python
style = Style.from_dict({
    "dialog": "bg:#cdbbb3",
    "button": "bg:#bf99a4",
    "dialog.body": "bg:#a9cfd0",
    "dialog shadow": "bg:#c98982",
    "frame.label": "#fcaca3",
})
```

Sources: [examples/dialogs/checkbox_dialog.py:19-29]()

## Integration with Full-screen Applications

Dialogs integrate with full-screen applications through the `Float` container system. The example text editor application shows how dialogs can be incorporated into a larger application workflow:

- File operations (open, save)
- Text operations (go to line)
- Informational displays (about dialog)

Sources: [examples/full-screen/text-editor.py:170-252]()

---

# Page: Remote Access (SSH/Telnet)

# Remote Access (SSH/Telnet)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ssh/asyncssh-server.py](examples/ssh/asyncssh-server.py)
- [src/prompt_toolkit/contrib/ssh/server.py](src/prompt_toolkit/contrib/ssh/server.py)
- [src/prompt_toolkit/contrib/telnet/server.py](src/prompt_toolkit/contrib/telnet/server.py)
- [src/prompt_toolkit/layout/utils.py](src/prompt_toolkit/layout/utils.py)
- [src/prompt_toolkit/output/flush_stdout.py](src/prompt_toolkit/output/flush_stdout.py)
- [src/prompt_toolkit/output/plain_text.py](src/prompt_toolkit/output/plain_text.py)
- [src/prompt_toolkit/output/vt100.py](src/prompt_toolkit/output/vt100.py)
- [src/prompt_toolkit/renderer.py](src/prompt_toolkit/renderer.py)
- [tests/test_print_formatted_text.py](tests/test_print_formatted_text.py)

</details>



## Overview

The prompt-toolkit library provides mechanisms for exposing prompt-toolkit applications over network protocols, allowing users to connect remotely using SSH or Telnet clients. This page documents these remote access capabilities, how they work, and how to implement them in your applications.

Both the SSH and Telnet server implementations create a bridge between network protocols and prompt-toolkit's application system, allowing interactive applications to be accessed remotely without modifying the applications themselves.

Sources: [src/prompt_toolkit/contrib/telnet/server.py](), [src/prompt_toolkit/contrib/ssh/server.py]()

## Architecture Overview

### Remote Access in Prompt Toolkit Architecture

```mermaid
graph TD
    subgraph "Network"
        SSH["SSH Client"]
        Telnet["Telnet Client"]
    end
    
    subgraph "Prompt Toolkit Remote Servers"
        TSrv["TelnetServer"]
        SSHSrv["PromptToolkitSSHServer"]
    end
    
    subgraph "Network-to-PT Bridge"
        TConn["TelnetConnection"]
        SSHSess["PromptToolkitSSHSession"]
    end
    
    subgraph "I/O Adaptation"
        VT["Vt100_Output"]
        PI["PipeInput"]
    end
    
    subgraph "PT Core"
        Session["AppSession"]
        App["Application"]
        UI["UI Components"]
        Renderer["Renderer"]
    end
    
    SSH --> SSHSrv
    Telnet --> TSrv
    
    TSrv --> TConn
    SSHSrv --> SSHSess
    
    TConn --> VT
    TConn --> PI
    SSHSess --> VT
    SSHSess --> PI
    
    VT --> Renderer
    PI --> Session
    
    Session --> App
    App --> UI
    UI --> Renderer
    
    classDef external fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef bridge fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class SSH,Telnet external;
    class TConn,SSHSess bridge;
    class App,UI,Session,Renderer core;
```

The diagram illustrates how remote access components integrate with the prompt-toolkit architecture. The servers accept network connections and create appropriate bridge objects (`TelnetConnection` or `PromptToolkitSSHSession`) that translate between network protocols and prompt-toolkit's input/output abstractions. This allows any prompt-toolkit application to be accessed remotely.

Sources: [src/prompt_toolkit/contrib/telnet/server.py:119-266](), [src/prompt_toolkit/contrib/ssh/server.py:22-178]()

### Remote Access Data Flow

```mermaid
sequenceDiagram
    participant Client as "Remote Client"
    participant Server as "Telnet/SSH Server"
    participant Bridge as "Connection Bridge"
    participant IO as "I/O Adapters"
    participant PT as "Prompt Toolkit App"
    participant Render as "Renderer"
    
    Client->>Server: Connect
    Server->>Bridge: Create connection
    Bridge->>IO: Setup input/output
    Bridge->>PT: Create AppSession
    Bridge->>PT: Run interact function
    
    loop Application Interaction
        Client->>Server: Send key input
        Server->>Bridge: Forward input
        Bridge->>IO: Pipe input
        IO->>PT: Process input
        PT->>Render: Update UI
        Render->>IO: Generate VT100 output
        IO->>Bridge: Format output
        Bridge->>Server: Send to network
        Server->>Client: Display on terminal
    end
    
    Client->>Server: Disconnect
    Server->>Bridge: Close connection
    Bridge->>PT: Terminate application
```

This sequence diagram shows the data flow when a remote client connects to a prompt-toolkit application. The key aspect is how user input and screen output are bridged between the network protocol and the prompt-toolkit application.

Sources: [src/prompt_toolkit/contrib/telnet/server.py:179-223](), [src/prompt_toolkit/contrib/ssh/server.py:83-110]()

## Telnet Server Implementation

The Telnet server implementation in prompt-toolkit allows hosting applications over the Telnet protocol. It handles Telnet protocol specifics and provides a clean interface for running prompt-toolkit applications.

### TelnetServer Class

The `TelnetServer` class is the main entry point for serving applications over Telnet:

```mermaid
classDiagram
    class TelnetServer {
        +host: str
        +port: int
        +interact: Callable
        +encoding: str
        +style: BaseStyle
        +enable_cpr: bool
        +run(): Coroutine
        +start(): void
        +stop(): Coroutine
        -_accept(socket): void
    }
    
    class TelnetConnection {
        +conn: socket
        +addr: tuple
        +interact: Callable
        +server: TelnetServer
        +encoding: str
        +style: BaseStyle
        +size: Size
        +vt100_input: PipeInput
        +vt100_output: Vt100_Output
        +run_application(): Coroutine
        +feed(data): void
        +close(): void
        +send(formatted_text): void
        +send_above_prompt(formatted_text): void
    }
    
    TelnetServer --> TelnetConnection : "creates"
```

The `TelnetServer` listens for incoming connections and creates a `TelnetConnection` object for each client. The `TelnetConnection` manages the interaction with the client, setting up appropriate I/O interfaces for prompt-toolkit.

Key components:
- The `interact` parameter is a coroutine function that is called for each connection
- The `run()` method starts the server and runs until cancelled
- For each connection, the server creates a background task to handle that client

Sources: [src/prompt_toolkit/contrib/telnet/server.py:266-428]()

### TelnetConnection Class

The `TelnetConnection` class bridges between the Telnet protocol and prompt-toolkit:

```mermaid
graph TD
    subgraph "TelnetConnection"
        Socket["conn: socket"]
        Parser["parser: TelnetProtocolParser"]
        Input["vt100_input: PipeInput"]
        Output["vt100_output: Vt100_Output"]
        
        Socket --> Parser
        Parser --> Input
        ConnStdout["stdout: _ConnectionStdout"]
        ConnStdout --> Output
    end
    
    subgraph "Application Session"
        AppSession["create_app_session"]
        Interact["interact function"]
        
        AppSession --> Interact
    end
    
    Input --> AppSession
    Output --> AppSession
```

Key responsibilities:
- Initializes the Telnet protocol (options negotiation, terminal type detection)
- Creates a pipe input for handling keyboard input from the client
- Creates a VT100 output for rendering to the client
- Sets up an application session with the appropriate I/O interfaces
- Calls the provided `interact` function to run the application

Sources: [src/prompt_toolkit/contrib/telnet/server.py:119-243]()

## SSH Server Implementation

The SSH server implementation enables hosting prompt-toolkit applications over SSH. It builds on the `asyncssh` library for the SSH protocol and adds prompt-toolkit-specific functionality.

### PromptToolkitSSHServer Class

```mermaid
classDiagram
    class PromptToolkitSSHServer {
        +interact: Callable
        +enable_cpr: bool
        +begin_auth(username): bool
        +session_requested(): PromptToolkitSSHSession
    }
    
    class PromptToolkitSSHSession {
        +interact: Callable
        +enable_cpr: bool
        +stdout: TextIO
        +connection_made(chan): void
        +shell_requested(): bool
        +session_started(): void
        +_interact(): Coroutine
        +data_received(data, datatype): void
    }
    
    PromptToolkitSSHServer --> PromptToolkitSSHSession : "creates"
```

The `PromptToolkitSSHServer` implements the `asyncssh.SSHServer` interface. When a client connects, it creates a `PromptToolkitSSHSession` to handle the interaction.

Sources: [src/prompt_toolkit/contrib/ssh/server.py:126-178]()

### PromptToolkitSSHSession Class

The `PromptToolkitSSHSession` class provides the bridge between SSH and prompt-toolkit:

```mermaid
graph TD
    subgraph "PromptToolkitSSHSession"
        Chan["_chan: SSHChannel"]
        Input["_input: PipeInput"]
        Output["_output: Vt100_Output"]
        Stdout["stdout: TextIO"]
        
        Chan --> Stdout
        Stdout --> Output
        Chan --> Input
    end
    
    subgraph "Application Session"
        AppSession["create_app_session"]
        Interact["interact function"]
        
        AppSession --> Interact
    end
    
    Input --> AppSession
    Output --> AppSession
```

Key responsibilities:
- Captures SSH channel events (connection, data received, terminal size changes)
- Creates input and output interfaces for prompt-toolkit
- Sets up an application session with the appropriate I/O interfaces
- Calls the provided `interact` function to run the application

Sources: [src/prompt_toolkit/contrib/ssh/server.py:22-125]()

## Common I/O Handling

Both SSH and Telnet implementations share similar approaches to handling I/O:

### Input Handling

```mermaid
graph LR
    Network["Network Input"] --> Parser["Protocol Parser"]
    Parser --> PipeInput["PipeInput"]
    PipeInput --> App["Prompt Toolkit Application"]
```

For input:
- Network data is received from the client
- It's processed by the protocol parser to extract the raw input
- The input is sent to a `PipeInput` instance
- The prompt-toolkit application receives the input through this pipe

Sources: [src/prompt_toolkit/contrib/telnet/server.py:206-210](), [src/prompt_toolkit/contrib/ssh/server.py:118-123]()

### Output Handling

```mermaid
graph LR
    App["Prompt Toolkit Application"] --> Renderer["Renderer"]
    Renderer --> VT100["Vt100_Output"]
    VT100 --> CustomStdout["Custom stdout wrapper"]
    CustomStdout --> Network["Network Output"]
```

For output:
- The application generates output through the renderer
- The renderer uses a `Vt100_Output` instance to create terminal escape sequences
- Output is written to a custom stdout wrapper that sends data to the network connection
- Terminal-specific formatting (like carriage returns for Telnet) is applied

Sources: [src/prompt_toolkit/contrib/telnet/server.py:77-117](), [src/prompt_toolkit/renderer.py:772-820](), [src/prompt_toolkit/contrib/ssh/server.py:41-62]()

## Usage Examples

### Basic Telnet Server Example

```python
async def interact(connection: TelnetConnection) -> None:
    # Create a prompt session
    session = PromptSession()
    
    # Display a welcome message
    connection.send("Welcome to the prompt_toolkit Telnet server!\n")
    
    # Prompt for input
    result = await session.prompt_async("Enter something: ")
    connection.send(f"You entered: {result}\n")

async def main():
    # Create and run the server
    server = TelnetServer(interact=interact, port=2323)
    await server.run()

# Run the application
asyncio.run(main())
```

This example creates a simple Telnet server that shows a welcome message, prompts for input, and echoes the input back to the user.

Sources: [src/prompt_toolkit/contrib/telnet/server.py:270-281]()

### SSH Server Example

```python
async def interact(ssh_session: PromptToolkitSSHSession) -> None:
    # Create a prompt session
    session = PromptSession()
    
    # Display a welcome message
    print_formatted_text("Welcome to the prompt_toolkit SSH server!")
    
    # Prompt for input
    result = await session.prompt_async("Enter something: ")
    print_formatted_text(f"You entered: {result}")

# Create the SSH server
server = PromptToolkitSSHServer(interact=interact)

# Set up asyncssh server
asyncio.run(
    asyncssh.create_server(
        lambda: server,
        "",
        8022,
        server_host_keys=["/path/to/ssh_host_key"],
    )
)
```

This example creates an SSH server that provides a similar interactive experience to the Telnet example.

Sources: [src/prompt_toolkit/contrib/ssh/server.py:135-157](), [examples/ssh/asyncssh-server.py:58-103]()

## Advanced Features

Both SSH and Telnet servers support advanced prompt-toolkit features:

### Terminal Size Detection

Both server implementations track terminal size and notify the application when the size changes:

- The Telnet server negotiates the NAWS (Negotiate About Window Size) option and updates the screen size when the client reports changes
- The SSH server captures terminal size change events and forwards them to the application

This allows applications to properly adapt their UI layout to the client's terminal size.

Sources: [src/prompt_toolkit/contrib/telnet/server.py:164-167](), [src/prompt_toolkit/contrib/ssh/server.py:111-116]()

### Cursor Position Reporting (CPR)

Both implementations support Cursor Position Reporting, which allows the application to detect the available space in the terminal:

```python
# Enable CPR in Telnet server
server = TelnetServer(interact=interact, enable_cpr=True)

# Enable CPR in SSH server
server = PromptToolkitSSHServer(interact=interact, enable_cpr=True)
```

CPR can be disabled if clients don't support it or if it causes issues.

Sources: [src/prompt_toolkit/contrib/telnet/server.py:132-145](), [src/prompt_toolkit/contrib/ssh/server.py:158-169]()

## Performance Considerations

When serving applications remotely, keep in mind:

1. **Network Latency**: Remote applications will have higher input/output latency compared to local applications
2. **Terminal Capabilities**: Different terminal clients may have different capabilities or color support
3. **Bandwidth Usage**: Complex UIs with frequent updates will use more bandwidth

To optimize performance:
- Limit unnecessary screen updates
- Consider using simpler UI elements for remote access
- Be aware of terminal compatibility issues across different clients

Sources: [src/prompt_toolkit/renderer.py:39-264](), [src/prompt_toolkit/output/vt100.py:390-496]()

## Security Considerations

For production use, consider these security aspects:

### Telnet Security

The Telnet protocol does not provide encryption. For any sensitive applications:
- Run Telnet servers only on trusted networks
- Consider using SSH instead for sensitive applications
- Implement additional authentication if needed

### SSH Security

While SSH provides encryption and authentication:
- Properly secure SSH host keys
- Implement appropriate authentication (the example server disables authentication)
- Consider restricting network access to the SSH server

Sources: [src/prompt_toolkit/contrib/ssh/server.py:173-175]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [AUTHORS.rst](AUTHORS.rst)
- [examples/prompts/multiline-autosuggest.py](examples/prompts/multiline-autosuggest.py)
- [pyproject.toml](pyproject.toml)
- [tox.ini](tox.ini)

</details>



This page provides resources and guidance for developers who want to contribute to or extend the Python Prompt Toolkit library. It covers setting up a development environment, understanding the testing and quality assurance processes, and working with the codebase.

For specific information about testing and debugging prompt_toolkit applications, see [Testing and Debugging](#5.1). For guidance on extending prompt_toolkit's functionality with custom components, see [Extending prompt_toolkit](#5.2).

## Development Environment Setup

To set up a development environment for prompt_toolkit:

1. Fork and clone the repository
2. Install development dependencies (the project uses the `uv` tool for package management in CI)
3. Install the package in development mode

The project supports Python 3.8 through 3.13 as indicated in the CI configuration:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Setup Environment"]
    B --> C["Install Dependencies"]
    C --> D["Run Tests"]
    D --> E["Make Changes"]
    E --> F["Run Quality Checks"]
    F --> G["Submit PR"]
    
    subgraph "Key Commands"
        H["uvx ruff check ."]
        I["uvx ruff format ."]
        J["uvx typos ."]
        K["pytest tests/"]
        L["mypy --strict src/"]
    end
    
    F --> H
    F --> I
    F --> J
    F --> K
    F --> L
```

Title: Development Setup and Workflow

Sources: `.github/workflows/test.yaml`, `pyproject.toml`

## Code Quality and Testing Framework

The project uses a comprehensive set of tools to ensure code quality:

```mermaid
flowchart LR
    subgraph "CI_Pipeline"
        A["GitHub Actions\ntest.yaml"] --> B["Code Formatting"]
        A --> C["Type Checking"]
        A --> D["Unit Testing"]
        A --> E["Coverage Reporting"]
    end
    
    subgraph "Quality_Tools"
        B --> F["ruff check\nruff format"]
        C --> G["mypy --strict"]
        D --> H["pytest tests/"]
        E --> I["codecov"]
    end
    
    subgraph "Testing_Matrix"
        J["Python Versions:\n3.8, 3.9, 3.10,\n3.11, 3.12, 3.13"]
        K["Platforms:\nwin32, linux, darwin"]
    end
    
    H --> J
    G --> K
```

Title: Testing and Quality Assurance Infrastructure

Sources: `.github/workflows/test.yaml:12-53`

### Linting and Formatting

The project uses `ruff` for linting and code formatting, with configuration in `pyproject.toml`. Key linting rules include:

- E, W: pycodestyle errors and warnings
- F: pyflakes
- C: flake8-comprehensions
- T: print statement checks
- I: isort
- UP: pyupgrade

Certain files have specific exceptions, for example, allowing print statements in examples and debugging code.

Sources: `.github/workflows/test.yaml:24-28`, `pyproject.toml:28-64`

### Type Checking

prompt_toolkit uses `mypy` with `--strict` mode enabled, ensuring comprehensive type safety across the entire codebase:

| Setting | Value |
|---------|-------|
| check_untyped_defs | true |
| disallow_any_generics | true |
| disallow_incomplete_defs | true |
| disallow_untyped_calls | true |
| disallow_untyped_defs | true |
| strict_optional | true |
| strict_equality | true |

Type checking is performed on multiple platforms (Windows, Linux, macOS) to catch platform-specific issues.

Sources: `.github/workflows/test.yaml:36-40`, `pyproject.toml:98-115`

### Unit Testing

Tests are run using `pytest` with coverage reporting via `codecov`. The test suite is executed against all supported Python versions to ensure compatibility:

```mermaid
graph TD
    A["test.yaml CI Workflow"] --> B["Test Matrix"]
    B --> C["Python 3.8"]
    B --> D["Python 3.9"]
    B --> E["Python 3.10"]
    B --> F["Python 3.11"]
    B --> G["Python 3.12"]
    B --> H["Python 3.13"]
    
    C & D & E & F & G & H --> I["uvx --with . --with pytest coverage run -m pytest tests/"]
    I --> J["codecov Report"]
```

Title: Test Execution Across Python Versions

Sources: `.github/workflows/test.yaml:12-53`, `tox.ini:6-14`

## Code Architecture and Organization

The prompt_toolkit codebase follows a modular architecture that makes it easier to understand and contribute to specific components:

```mermaid
graph TD
    A["prompt_toolkit"] --> B["application (Application)"]
    B --> B1["run.py: run_application()"]
    
    A --> C["buffer (Buffer)"]
    C --> C1["buffer.py: Buffer class"]
    
    A --> D["completion (Completer)"]
    D --> D1["base.py: Completer interface"]
    
    A --> E["filters (Filter)"]
    E --> E1["base.py: Filter class"]
    
    A --> F["key_binding (KeyBindings)"]
    F --> F1["key_bindings.py: KeyBindings class"]
    
    A --> G["layout (Layout)"]
    G --> G1["containers.py: Container class"]
    G --> G2["controls.py: UIControl class"]
    
    A --> H["styles (Style)"]
    H --> H1["style.py: Style class"]
    
    A --> I["shortcuts (PromptSession)"]
    I --> I1["prompt.py: PromptSession class"]
    
    A --> J["validation (Validator)"]
    J --> J1["base.py: Validator interface"]
```

Title: Code Organization by Module

Sources: High-level component architecture diagrams provided

## Development Workflow and Best Practices

### Contribution Process

1. **First Contribution**: Start with small fixes or additions to get familiar with the codebase
2. **Create a Feature Branch**: Make changes in a dedicated branch
3. **Run Quality Checks**: Ensure code passes all formatting, type, and unit tests
4. **Submit Pull Request**: Include clear description of changes and their purpose

### Testing Best Practices

1. **Write Unit Tests**: Add tests for all new functionality
2. **Test Edge Cases**: Consider terminal size constraints, key combinations, etc.
3. **Type Annotations**: Maintain strict type safety with comprehensive annotations
4. **Run Full Test Suite**: Ensure changes don't break existing functionality

### Extending Components

The example `multiline-autosuggest.py` demonstrates how to extend prompt_toolkit's core functionality by creating custom components:

```mermaid
graph TD
    A["Custom Component Development"] --> B["Identify Interface to Implement"]
    B --> C["Create Custom Class"]
    C --> D["Override Required Methods"]
    D --> E["Register Component with Application"]
    
    subgraph "Example: Custom AutoSuggest"
        F["Define FakeLLMAutoSuggest class"]
        G["Implement get_suggestion() method"]
        H["Create custom Processor"]
        I["Register with PromptSession"]
    end
    
    C --> F
    D --> G
    D --> H
    E --> I
```

Title: Custom Component Development Pattern

Sources: `examples/prompts/multiline-autosuggest.py:46-65`, `examples/prompts/multiline-autosuggest.py:68-109`

## Project Management

The project is maintained by Jonathan Slenders (original creator) along with numerous contributors. Development follows an open source model with community contributions.

### Supported Python Versions

prompt_toolkit supports Python 3.8 and newer, as specified in `pyproject.toml`:

| Python Version | Status |
|----------------|--------|
| 3.8            | Supported |
| 3.9            | Supported |
| 3.10           | Supported |
| 3.11           | Supported |
| 3.12           | Supported |
| 3.13           | Supported |
| PyPy3          | Supported |

Sources: `.github/workflows/test.yaml:17`, `pyproject.toml:12-18`, `tox.ini:7`

### Dependencies

prompt_toolkit has minimal dependencies, with `wcwidth` being the only required package. This keeps the library lightweight and portable.

Sources: `pyproject.toml:24-26`

## Documentation Practices

When developing for prompt_toolkit, follow these documentation practices:

1. **Code Comments**: Explain complex algorithms and design decisions
2. **Type Hints**: Use comprehensive type hints for all public APIs
3. **Examples**: Include examples demonstrating new features
4. **README Updates**: Document significant changes in the README

Documentation is validated in CI to ensure it renders correctly on PyPI.

Sources: `.github/workflows/test.yaml:41-46`

By following these development guidelines, you can contribute effectively to the prompt_toolkit project and extend its functionality for your own applications.

---

# Page: Testing and Debugging

# Testing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [examples/prompts/multiline-autosuggest.py](examples/prompts/multiline-autosuggest.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_cli.py](tests/test_cli.py)
- [tox.ini](tox.ini)

</details>



This page documents testing strategies and debugging techniques for prompt_toolkit applications and components. It covers the testing infrastructure used within the library itself, as well as approaches you can use for testing and debugging your own applications built with prompt_toolkit.

## Overview

Testing terminal applications presents unique challenges due to their interactive nature and complex user interfaces. The prompt_toolkit library provides specialized tools and techniques to address these challenges, allowing you to simulate user input, verify application behavior, and diagnose issues effectively.

```mermaid
flowchart TD
    subgraph "Testing Layers"
        UnitTests["Unit Tests"]
        FunctionalTests["Functional Tests"]
        EndToEndTests["End-to-End Tests"]
        TypeChecking["Type Checking"]
    end
    
    subgraph "Testing Tools"
        PyTest["pytest"]
        PipeInput["Pipe Input Simulation"]
        MyPy["MyPy Type Checker"]
        CI["GitHub Actions CI"]
    end
    
    UnitTests --> PyTest
    FunctionalTests --> PyTest
    EndToEndTests --> PyTest
    EndToEndTests --> PipeInput
    TypeChecking --> MyPy
    PyTest --> CI
    MyPy --> CI
```

Sources: [.github/workflows/test.yaml:1-53](), [tests/test_cli.py:1-943](), [pyproject.toml:98-115]()

## Testing Infrastructure

prompt_toolkit uses a comprehensive testing infrastructure based on pytest, with additional tools for code quality and type checking:

- **pytest**: Primary testing framework
- **mypy**: Static type checking
- **ruff**: Code linting and formatting
- **GitHub Actions**: Continuous integration

The CI workflow runs tests across multiple Python versions (3.8-3.13) on Ubuntu, ensuring compatibility across Python releases.

### Continuous Integration Setup

The GitHub Actions workflow performs several checks:

1. Code formatting and style checks
2. Unit tests with coverage reporting
3. Type checking with mypy across multiple platforms
4. README validation

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub as "GitHub Actions"
    participant Pytest
    participant Mypy
    participant Codecov
    
    Developer->>GitHub: Push changes
    GitHub->>GitHub: Setup Python environment
    
    GitHub->>GitHub: Run code formatting checks
    Note over GitHub: ruff check & format
    
    GitHub->>Pytest: Run unit tests
    Pytest->>GitHub: Return test results
    
    GitHub->>Mypy: Run type checking
    Note over Mypy: Check on Windows, Linux, macOS
    Mypy->>GitHub: Return type check results
    
    GitHub->>Codecov: Upload coverage data
    Codecov->>GitHub: Coverage analysis
    
    GitHub->>Developer: Workflow success/failure notification
```

Sources: [.github/workflows/test.yaml:12-53](), [pyproject.toml:98-115]()

## Test Types

### Unit Tests

The prompt_toolkit codebase includes comprehensive unit tests focused on individual components. These tests verify that each part of the system works correctly in isolation.

### End-to-End Tests

The `tests/test_cli.py` file contains almost end-to-end tests that create a `Prompt`, feed it with input, and verify the resulting behavior. These tests ensure that the entire application functions correctly with simulated user interaction.

### Type Checking

Static type checking with mypy ensures that the code adheres to proper typing conventions, reducing type-related errors. The project uses strict type checking settings as shown in `pyproject.toml`.

## Testing Prompt Applications

### Simulating User Input

One of the key challenges in testing prompt_toolkit applications is simulating user input. The library provides a `create_pipe_input()` utility that allows you to programmatically send text to an application as if it was typed by a user.

```mermaid
flowchart LR
    subgraph "Test Components"
        TestFunction["Test Function"]
        PipeInput["create_pipe_input()"]
        PromptSession["PromptSession"]
        DummyOutput["DummyOutput"]
        InputSimulation["Input Simulation"]
    end
    
    subgraph "Application Under Test"
        Buffer["Buffer"]
        KeyProcessor["Key Processor"]
        KeyBindings["Key Bindings"]
        Application["Application"]
    end
    
    TestFunction --> PipeInput
    PipeInput --> InputSimulation
    TestFunction --> PromptSession
    PromptSession --> Application
    PromptSession --> DummyOutput
    InputSimulation -- "send_text()" --> Buffer
    Buffer --> KeyProcessor
    KeyProcessor --> KeyBindings
    Application -- "Verify state" --> TestFunction
```

Sources: [tests/test_cli.py:32-64]()

### Helper Function for Testing

The `_feed_cli_with_input` function in `test_cli.py` demonstrates how to create a test helper for feeding input to a prompt and capturing the result:

```python
def _feed_cli_with_input(
    text,
    editing_mode=EditingMode.EMACS,
    clipboard=None,
    history=None,
    multiline=False,
    check_line_ending=True,
    key_bindings=None,
):
    # Create a Prompt, feed it with input, and return the CLI object
    with create_pipe_input() as inp:
        inp.send_text(text)
        session = PromptSession(
            input=inp,
            output=DummyOutput(),
            editing_mode=editing_mode,
            history=history,
            multiline=multiline,
            clipboard=clipboard,
            key_bindings=key_bindings,
        )
        _ = session.prompt()
        return session.default_buffer.document, session.app
```

This function handles:
1. Creating a pipe input
2. Sending the provided text to the prompt
3. Creating a `PromptSession` with various configurations
4. Returning the resulting document and application for verification

Sources: [tests/test_cli.py:32-64]()

### Testing Key Bindings and Input Handling

The `test_cli.py` file contains numerous examples of testing various key bindings and input handling scenarios:

1. Basic text input
2. Cursor movements in Emacs and Vi modes
3. Text editing operations (delete, insert, transform)
4. History navigation
5. Search functionality
6. Key binding arguments
7. Text selection
8. Macros

These tests use ANSI escape sequences to simulate special keys, such as arrow keys, Control combinations, and function keys.

Sources: [tests/test_cli.py:67-928]()

## Testing Components and Features

### Testing Editing Modes

prompt_toolkit supports multiple editing modes (primarily Emacs and Vi). Tests for these modes verify that key bindings work as expected in each mode:

- **Emacs Mode Tests**: [tests/test_cli.py:74-436]()
- **Vi Mode Tests**: [tests/test_cli.py:563-927]()

### Testing Text Manipulation

Tests for text manipulation features include:
- Cursor movement
- Text insertion and deletion
- Copy and paste operations
- Text transformations (capitalize, uppercase, lowercase)
- Search functionality
- History navigation

Sources: [tests/test_cli.py:74-361]()

### Testing Custom Components

When building custom components for prompt_toolkit, you can apply similar testing techniques. For example, the `examples/prompts/multiline-autosuggest.py` file shows a custom auto-suggestion component that could be tested using the same input simulation approach.

Sources: [examples/prompts/multiline-autosuggest.py:1-154]()

## Debugging Techniques

### Using DummyOutput for Inspection

For debugging purposes, you can use `DummyOutput` to capture what would be rendered to the terminal without actually displaying it:

```python
from prompt_toolkit.output import DummyOutput
from prompt_toolkit.shortcuts import PromptSession

session = PromptSession(output=DummyOutput())
result = session.prompt()
```

### Debugging Terminal Input

Terminal input can be difficult to debug due to its complex escape sequences. The library's `input.vt100_parser` module handles the interpretation of these sequences. You can use the `ANSI_SEQUENCES` dictionary to understand the mappings between key combinations and their corresponding escape sequences.

Sources: [tests/test_cli.py:397-410]()

### Common Debugging Scenarios

```mermaid
flowchart LR
    subgraph "Debugging Approaches"
        direction TB
        InputIssues["Input Issues"]
        RenderingIssues["Rendering Issues"]
        LayoutIssues["Layout Issues"]
        KeyBindingIssues["Key Binding Issues"]
    end
    
    subgraph "Solutions"
        direction TB
        PipeInputDebug["Use create_pipe_input()"]
        DummyOutputDebug["Use DummyOutput"]
        LayoutInspection["Container and Window inspection"]
        BindingInspection["Key binding registration inspection"]
    end
    
    InputIssues --> PipeInputDebug
    RenderingIssues --> DummyOutputDebug
    LayoutIssues --> LayoutInspection
    KeyBindingIssues --> BindingInspection
```

Sources: [tests/test_cli.py:1-943]()

## Best Practices

### Test Structure

1. **Isolate components**: Test individual components before integrating them
2. **Simulate minimal input**: Only provide the input necessary for the test
3. **Check state, not implementation**: Verify the application state after input, not how it got there
4. **Use helper functions**: Create reusable test helpers like `_feed_cli_with_input`

### Environment Configuration

When testing prompt_toolkit applications, consider:

1. **Terminal capabilities**: Tests should not depend on specific terminal features
2. **Color support**: Use the `FORCE_COLOR` environment variable to ensure consistent color handling
3. **Input/Output handling**: Always use `create_pipe_input()` and `DummyOutput` for testing

Sources: [.github/workflows/test.yaml:8-9]()

## Extending the Test Suite

When extending the test suite for your own applications built with prompt_toolkit, follow these guidelines:

1. Use pytest as the testing framework
2. Create helper functions to simplify common testing patterns
3. Simulate user input using the `create_pipe_input()` utility
4. Verify the application state using assertions on the document text and cursor position
5. Run tests across multiple Python versions when possible

Sources: [tox.ini:1-14](), [.github/workflows/test.yaml:12-53]()

## Conclusion

Testing and debugging prompt_toolkit applications requires specialized techniques due to the interactive nature of terminal applications. By leveraging the library's built-in testing utilities like `create_pipe_input()` and `DummyOutput`, you can create comprehensive tests that verify your application's behavior with simulated user interaction.

For more information on extending prompt_toolkit functionality, see [Extending prompt_toolkit](#5.2).

---

# Page: Extending prompt_toolkit

# Extending prompt_toolkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [CHANGELOG](CHANGELOG)
- [PROJECTS.rst](PROJECTS.rst)
- [docs/conf.py](docs/conf.py)
- [docs/pages/advanced_topics/styling.rst](docs/pages/advanced_topics/styling.rst)
- [docs/pages/advanced_topics/unit_testing.rst](docs/pages/advanced_topics/unit_testing.rst)
- [docs/pages/upgrading/2.0.rst](docs/pages/upgrading/2.0.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [examples/prompts/placeholder-text.py](examples/prompts/placeholder-text.py)
- [src/prompt_toolkit/__init__.py](src/prompt_toolkit/__init__.py)
- [src/prompt_toolkit/filters/app.py](src/prompt_toolkit/filters/app.py)
- [tests/test_async_generator.py](tests/test_async_generator.py)
- [tests/test_memory_leaks.py](tests/test_memory_leaks.py)
- [tests/test_widgets.py](tests/test_widgets.py)

</details>



This document provides guidance on how to extend prompt_toolkit by creating custom components and extending existing functionality. Prompt_toolkit is designed with modularity and extensibility in mind, allowing developers to customize almost every aspect of the library to fit their specific use cases. For information about testing prompt_toolkit applications, see [Testing and Debugging](#5.1).

## Extension Points Overview

Prompt_toolkit provides several extension points that allow you to customize behavior and appearance:

```mermaid
graph TD
    subgraph "Extension Points"
        UIComponents["UI Components"]
        InputHandling["Input Handling"]
        Features["Features"]
        Styling["Styling"]
        IO["I/O Systems"]
    end
    
    UIComponents --> CustomControl["Custom Controls"]
    UIComponents --> CustomContainer["Custom Containers"]
    UIComponents --> CustomWidget["Custom Widgets"]
    
    InputHandling --> CustomKeyBindings["Custom Key Bindings"]
    InputHandling --> MouseSupport["Mouse Handlers"]
    
    Features --> CustomCompleter["Custom Completers"]
    Features --> CustomValidator["Custom Validators"]
    Features --> CustomFilter["Custom Filters"]
    Features --> CustomHistory["Custom History"]
    Features --> CustomAutoSuggest["Custom Auto-Suggestions"]
    
    Styling --> CustomStyle["Custom Styles"]
    Styling --> StyleTransform["Style Transformations"]
    
    IO --> CustomInput["Custom Input Backends"]
    IO --> CustomOutput["Custom Output Backends"]
    IO --> RemoteAccess["Remote Access Servers (SSH/Telnet)"]
```

Sources: [src/prompt_toolkit/__init__.py:1-54]()

## Custom UI Components

The UI in prompt_toolkit is built from composable components that implement well-defined interfaces, making it easy to create custom UI elements.

### Creating Custom Controls

Controls are UI elements that generate content for display and handle user interaction. To create a custom control, implement the `UIControl` interface:

```mermaid
graph TD
    UIControl["UIControl Interface"] --> Methods["Required Methods"]
    Methods --> GetKeyBindings["get_key_bindings()"]
    Methods --> CreateContent["create_content(width, height)"]
    Methods --> GetCursorPosition["get_cursor_position(width)"]
    Methods --> MouseHandler["mouse_handler(mouse_event)"]
    Methods --> PreferredWidth["preferred_width(max_width)"]
    Methods --> PreferredHeight["preferred_height(width, max_height)"]
    Methods --> IsModalImpl["is_modal()"]
```

The most common controls to extend or implement are:
- `BufferControl`: For editable text
- `FormattedTextControl`: For static formatted text

Sources: [docs/pages/advanced_topics/unit_testing.rst:1-141]()

### Creating Custom Containers

Containers manage layout and organize controls. Implement the `Container` interface to create custom containers:

```mermaid
graph TD
    Container["Container Interface"] --> Methods["Required Methods"]
    Methods --> GetChildren["get_children()"]
    Methods --> WriteToScreen["write_to_screen()"]
    Methods --> PreferredWidth["preferred_width(max_width)"]
    Methods --> PreferredHeight["preferred_height(width, max_height)"]
    Methods --> Reset["reset()"]
```

Common containers to extend:
- `HSplit` and `VSplit`: Horizontal and vertical splits
- `FloatContainer`: Container with floating windows
- `Window`: Wraps a control and provides scrolling, line wrapping, etc.

### Creating Custom Widgets

Widgets are higher-level components that typically combine controls and containers. Create a custom widget by implementing the `__pt_container__` method:

```python
class MyWidget:
    def __pt_container__(self):
        """Return a Container object."""
        return HSplit([
            Window(FormattedTextControl("Title")),
            Window(BufferControl(Buffer()))
        ])
```

This allows your widget to be used anywhere a `Container` is expected.

Sources: [PROJECTS.rst:1-71]()

## Styling Extensions

Prompt_toolkit uses a flexible styling system similar to CSS that you can extend and customize.

### Custom Styles

Create custom styles using the `Style` class:

```python
from prompt_toolkit.styles import Style

style = Style([
    ('header', 'fg:ansired bold'),
    ('body', 'fg:#00aa00'),
    ('footer', 'bg:ansiblue fg:white'),
])
```

You can attach styles to UI components using the `style` parameter:

```python
Window(content, style='class:header')
```

### Style Transformations

Create custom style transformations to modify styles at render time:

```python
from prompt_toolkit.styles import AdjustBrightnessStyleTransformation

app = Application(
    style_transformation=AdjustBrightnessStyleTransformation(
        min_brightness=0.5,
        max_brightness=1.0,
    )
)
```

This is useful for adapting styles to different terminal themes (light/dark).

Sources: [docs/pages/advanced_topics/styling.rst:1-296]()

## Custom Input Handling

### Custom Key Bindings

Create custom key bindings to define keyboard shortcuts:

```python
from prompt_toolkit.key_binding import KeyBindings

kb = KeyBindings()

@kb.add('c-t')
def _(event):
    """Swap the last two characters."""
    buf = event.current_buffer
    pos = buf.cursor_position
    
    if pos >= 2:
        buf.text = buf.text[:pos-2] + buf.text[pos-1] + buf.text[pos-2] + buf.text[pos:]
```

### Conditional Key Bindings

Make key bindings conditional using filters:

```python
from prompt_toolkit.filters import has_selection

@kb.add('c-d', filter=has_selection)
def _(event):
    """Delete selection."""
    event.current_buffer.cut_selection()
```

### Custom Filters

Filters determine when certain behaviors should be active. Create custom filters using the `@Condition` decorator:

```python
from prompt_toolkit.filters import Condition
from prompt_toolkit.application.current import get_app

@Condition
def my_custom_filter():
    """Enable when buffer text starts with 'prefix'."""
    return get_app().current_buffer.text.startswith('prefix')
```

Sources: [src/prompt_toolkit/filters/app.py:1-420]()

## Extending Features

### Custom Completers

Create custom completers by implementing the `Completer` interface:

```mermaid
graph TD
    Completer["Completer Interface"] --> GetCompletions["get_completions(document, complete_event)"]
    GetCompletions --> YieldCompletions["yield Completion objects"]
    
    subgraph "Built-in Completers to Extend"
        WordCompleter["WordCompleter"]
        PathCompleter["PathCompleter"]
        FuzzyCompleter["FuzzyCompleter"]
        NestedCompleter["NestedCompleter"]
    end
```

Example implementation:

```python
from prompt_toolkit.completion import Completer, Completion

class MyCompleter(Completer):
    def get_completions(self, document, complete_event):
        word = document.get_word_before_cursor()
        
        for suggestion in my_data_source:
            if suggestion.startswith(word):
                yield Completion(
                    suggestion,
                    start_position=-len(word),
                    display=suggestion,
                    display_meta="Description"
                )
```

### Custom Validators

Implement custom input validation by subclassing `Validator`:

```python
from prompt_toolkit.validation import Validator, ValidationError

class MyValidator(Validator):
    def validate(self, document):
        if not document.text.isdigit():
            raise ValidationError(
                message="Please enter a number",
                cursor_position=0
            )
```

### Custom History Backends

Create a custom history storage by subclassing `History`:

```python
from prompt_toolkit.history import History

class MyCustomHistory(History):
    def load_history_strings(self):
        """Load history entries."""
        for item in my_storage.get_items():
            yield item
    
    def store_string(self, string):
        """Store new history entry."""
        my_storage.add_item(string)
```

### Custom Auto-Suggestions

Create custom auto-suggestion providers by implementing the `AutoSuggest` interface:

```python
from prompt_toolkit.auto_suggest import AutoSuggest, Suggestion

class MyAutoSuggest(AutoSuggest):
    def get_suggestion(self, buffer, document):
        if document.text.startswith('hello'):
            return Suggestion(' world')
        return None
```

Sources: [CHANGELOG:1-1000]()

## Advanced Extensions

### Custom I/O Backends

Extend input/output capabilities for specialized environments:

```mermaid
graph TD
    subgraph "Input Extensions"
        Input["Input Interface"] --> ReadKeys["read_keys()"]
        Input --> CursorPosition["get_cursor_position()"]
        Input --> RawMode["raw_mode()"]
        Input --> CokedMode["cooked_mode()"]
        
        Input --> PosixInput["PosixInput"]
        Input --> Win32Input["Win32Input"]
        Input --> CustomInput["Custom Input"]
    end
    
    subgraph "Output Extensions"
        Output["Output Interface"] --> Write["write()"]
        Output --> Flush["flush()"]
        Output --> Erase["erase_screen()"]
        Output --> EnterAltBuffer["enter_alternate_screen()"]
        Output --> QuitAltBuffer["quit_alternate_screen()"]
        
        Output --> Vt100Output["Vt100Output"]
        Output --> Win32Output["Win32Output"]
        Output --> CustomOutput["Custom Output"]
    end
    
    CustomInput --> AppInput["Application Input"]
    CustomOutput --> AppOutput["Application Output"]
```

Example custom input implementation:

```python
from prompt_toolkit.input.base import Input

class MyCustomInput(Input):
    def read_keys(self):
        """Read and return list of KeyPress instances."""
        # Implementation that returns key presses from your input source
        
    def raw_mode(self):
        """Context manager that enables raw mode."""
        # Implementation
        
    def cooked_mode(self):
        """Context manager that enables cooked mode."""
        # Implementation
```

### Remote Access Extensions

Extend prompt_toolkit to run over network protocols:

```python
from prompt_toolkit.contrib.ssh import PromptToolkitSSHServer

class MySSHServer(PromptToolkitSSHServer):
    def create_app_session(self, connection):
        """Create application for each SSH connection."""
        # Return application instance
```

## Extension Process

When creating extensions for prompt_toolkit, follow this general process:

```mermaid
graph LR
    Identify["Identify Extension Point"] --> Choose["Choose Interface"]
    Choose --> Implement["Implement Interface"]
    Implement --> Integrate["Integrate with Application"]
    Integrate --> Test["Test Extension"]
```

Sources: [tests/test_async_generator.py:1-29](), [tests/test_widgets.py:1-21](), [tests/test_memory_leaks.py:1-36]()

## Real-world Extension Examples

Many projects successfully extend prompt_toolkit:

1. **Interactive Shells and REPLs**:
   - `ptpython`: A Python REPL built on prompt_toolkit
   - `ipython`: Scientific Python environment with advanced prompt features
   - `xonsh`: Python-powered shell

2. **Database Clients**:
   - `pgcli`: Postgres client with auto-completion and syntax highlighting
   - `mycli`: MySQL client
   - `litecli`: SQLite client

3. **Full-screen Applications**:
   - `pymux`: Terminal multiplexer in Python
   - `pyvim`: Vim clone
   - `Hummingbot`: Cryptocurrency trading platform

These projects demonstrate different approaches to extending prompt_toolkit, from simple customizations to complex applications.

Sources: [PROJECTS.rst:1-71]()

## Testing Extensions

When testing prompt_toolkit extensions, use these specialized tools:

1. **`PipeInput` and `DummyOutput`**: Control input/output during testing
   ```python
   from prompt_toolkit.input import create_pipe_input
   from prompt_toolkit.output import DummyOutput
   
   def test_extension():
       with create_pipe_input() as pipe_input:
           pipe_input.send_text("test input\n")
           app = Application(
               input=pipe_input,
               output=DummyOutput(),
               # Your extension configuration
           )
           result = app.run()
           assert result == "expected result"
   ```

2. **AppSession**: For testing components that don't directly take input/output parameters
   ```python
   from prompt_toolkit.application import create_app_session
   
   def test_with_app_session():
       with create_app_session(output=DummyOutput()):
           # Test code that uses get_app() internally
   ```

3. **Pytest Fixtures**: Create reusable test environments
   ```python
   @pytest.fixture(autouse=True, scope="function")
   def mock_input():
       with create_pipe_input() as pipe_input:
           with create_app_session(input=pipe_input, output=DummyOutput()):
               yield pipe_input
   ```

Sources: [docs/pages/advanced_topics/unit_testing.rst:1-141]()

## Conclusion

Prompt_toolkit's architecture is designed for extensibility at multiple levels. By implementing appropriate interfaces, you can create custom components that integrate seamlessly with the rest of the system. Extensions can range from simple styling customizations to completely new UI controls, input handlers, or even remote access servers.

When extending prompt_toolkit, focus on:
1. Understanding the interface you need to implement
2. Maintaining composability with other components
3. Following the library's design patterns
4. Testing your extensions thoroughly

With these principles in mind, you can create powerful, reusable extensions that enhance the functionality of prompt_toolkit applications.