<!-- source: DeepWiki mcp.deepwiki.com · repo Datalux/Osintgram · page 8 Utility Components · fetched 2026-11-19 -->

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/artwork.py](src/artwork.py)
- [src/printcolors.py](src/printcolors.py)

</details>



## Purpose and Scope

This document describes the utility components of Osintgram that provide supporting functionality to the main application. These components enhance the user experience through visual elements and formatting, but are not central to the core data collection functionality. For information about the core components that handle Instagram data retrieval and processing, see [Core Components](#4).

## Overview

Osintgram includes several utility components that provide auxiliary functionality to improve user experience and presentation. These components are modular, focused on specific tasks, and are used throughout the application to maintain consistent visual styling and output formatting.

```mermaid
graph TD
    subgraph "Utility Components"
        PC["PrintColors Module"]
        AW["Artwork Module"]
    end
    
    subgraph "Core System"
        MC["Main CLI<br>(main.py)"]
        OG["Osintgram Core<br>(src/Osintgram.py)"]
    end
    
    MC -->|"Uses for colored output"| PC
    MC -->|"Uses for logo display"| AW
    OG -->|"Uses for colored output"| PC
```

Sources: [src/printcolors.py](), [src/artwork.py]()

## PrintColors Module

The `PrintColors` module provides functionality for displaying colored text in terminal output, enhancing readability and user experience by visually differentiating different types of information.

### Features

- Color constants for 8 standard terminal colors
- Environment detection to determine if color output is supported
- Formatted text output with specified colors

### Implementation Details

The module defines color constants and provides functions to detect terminal color support and print colored text:

```mermaid
classDiagram
    class PrintColors {
        +BLACK: int
        +RED: int
        +GREEN: int
        +YELLOW: int
        +BLUE: int
        +MAGENTA: int
        +CYAN: int
        +WHITE: int
        +has_colours(stream): bool
        +printout(text, colour): void
    }
```

Sources: [src/printcolors.py:3-25]()

### Color Support Detection

The `has_colours` function checks if the terminal supports colored output by:
1. Verifying the output stream has an `isatty` attribute and is a TTY
2. Using the `curses` library to detect color support

```mermaid
flowchart TD
    A["has_colours(stream)"] --> B{"Has isatty<br>attribute?"}
    B -->|"No"| C["Return False"]
    B -->|"Yes"| D{"Is TTY?"}
    D -->|"No"| C
    D -->|"Yes"| E["Check curses<br>for color support"]
    E --> F{"Colors > 2?"}
    F -->|"Yes"| G["Return True"]
    F -->|"No"| C
    E -->|"Exception"| C
```

Sources: [src/printcolors.py:6-14]()

### Text Output Function

The `printout` function displays text with the specified color if the terminal supports colors:

- Takes parameters for the text and desired color (defaulting to WHITE)
- Uses ANSI escape sequences for coloring when supported
- Falls back to plain text when color is not supported

Sources: [src/printcolors.py:20-25]()

## Artwork Module

The `Artwork` module contains ASCII art used for branding and visual identity in the application. It provides a recognizable logo that is displayed when the application starts.

### Implementation

The module consists of a single string variable containing the ASCII art representation of the "Osintgram" logo:

```mermaid
classDiagram
    class Artwork {
        +ascii_art: string
    }
```

The ASCII art logo is a stylized text representation of "Osintgram" stored as a raw string.

Sources: [src/artwork.py:1-8]()

## Integration with Core Components

These utility components are integrated with the core application to provide consistent styling and branding.

```mermaid
sequenceDiagram
    participant User
    participant MainCLI as "Main CLI (main.py)"
    participant Artwork
    participant PrintColors
    participant Osintgram as "Osintgram Core"
    
    User->>MainCLI: Start application
    MainCLI->>Artwork: Get ASCII logo
    Artwork-->>MainCLI: Return logo
    MainCLI->>PrintColors: Print logo with color
    PrintColors-->>User: Display colored logo
    
    User->>MainCLI: Execute command
    MainCLI->>Osintgram: Process command
    Osintgram->>PrintColors: Format output
    PrintColors-->>User: Display colored results
```

Sources: [src/printcolors.py](), [src/artwork.py]()

### Usage in Application

| Component | Primary Usage | Implementation |
|-----------|---------------|----------------|
| PrintColors | Format console output with colors to enhance readability | Used by both main.py and Osintgram.py to highlight different types of information |
| Artwork | Display application logo at startup | Used by main.py in the printlogo() function to show the ASCII art logo |

## Code Usage Examples

### PrintColors Usage

The PrintColors module is typically used in the following way:

1. Import the module
2. Use the color constants and printout function to display colored text
3. Different colors can be used for different types of information (errors, warnings, success messages, etc.)

For example, to print an error message in red:
```python
from src.printcolors import printout, RED
printout("Error: Unable to connect to Instagram", RED)
```

### Artwork Usage

The ASCII art from the Artwork module is typically displayed when the application starts:

```python
from src.artwork import ascii_art
print(ascii_art)
```

Or with color:
```python
from src.artwork import ascii_art
from src.printcolors import printout, CYAN
printout(ascii_art, CYAN)
```

## Summary

The utility components in Osintgram provide important supporting functionality:

1. **PrintColors**: Enhances user experience by providing colored terminal output
2. **Artwork**: Establishes visual identity through ASCII art logo

While not central to the core functionality of data retrieval and analysis, these components contribute significantly to the usability and aesthetic quality of the application. They represent common patterns in command-line applications where visual feedback and branding help create a more polished user interface.

---

