<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/ghostwriter · page 6 Contributing to ghostwriter · fetched 2026-11-12 -->

# Contributing to ghostwriter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- CONTRIBUTING.md
- README.md
- src/documentmanager.cpp
- src/documentmanager.h
- src/mainwindow.cpp
- src/outlinewidget.h

</details>



This page provides comprehensive guidelines for contributing to ghostwriter, a distraction-free Markdown editor. Whether you want to report bugs, submit code changes, help with translations, or improve documentation, this guide will help you get started.

For information about the application's architecture and components, see [Core Architecture](#2).

## Bug Reports

Found a bug? Please report it on the GitHub issue tracker using the provided template, which requires:

- Description of the issue
- Steps to reproduce
- Expected behavior
- Actual behavior
- Operating system and ghostwriter version
- Screenshots (if applicable)

**Warning:** Failing to provide the requested information will result in your bug report being automatically closed.

Sources: [CONTRIBUTING.md:7-10]()

## Contribution Workflow

The following diagram illustrates the process for contributing code to ghostwriter:

```mermaid
flowchart TD
    A["Identify Bug/Feature"] --> B["Submit Issue on GitHub"]
    B --> C["Discuss Implementation"]
    C --> D["Code Your Changes"]
    D --> E["Follow KDE Coding Style"]
    E --> F["Test Your Changes"]
    F --> G["Squash Commits"]
    G --> H["Submit Pull Request"]
    H --> I["Code Review"]
    I --> J["Address Feedback"]
    J --> K["Testing by Volunteers"]
    K --> L["PR Approval (2+ testers)"]
    L --> M["Merge into Master"]
```

### Step-by-Step Process

1. **Submit an Issue**: Before writing any code, create an issue on the GitHub issue tracker to discuss your feature or bug fix.
2. **Code Your Changes**: After discussion, implement your solution following the KDE Frameworks coding style.
3. **Submit a Pull Request**: Create a PR against the master branch. **Important**: Squash your commits before submission!
4. **Review Process**: Wait for code review and at least two volunteer testers.
5. **Iterate**: Update your code based on feedback.
6. **Merge**: Once approved by at least two volunteer testers, your PR will be merged.

Sources: [CONTRIBUTING.md:13-22]()

## Code Style Guidelines

ghostwriter follows the KDE Frameworks coding style. Key points include:

- Use camelCase for variable and function names
- Class names start with capital letters
- Indent with 4 spaces, not tabs
- Properly parenthesize complex conditions
- Place literals on the left side of comparison operators

```cpp
// Wrong
if (variable == 1);

// Correct - prevents accidental assignment
if (1 == variable);
```

Sources: [CONTRIBUTING.md:37-65]()

## Code Review Contributions

When reviewing pull requests, look for:

- Adherence to KDE coding style
- Code readability with comments for non-obvious code
- Error handling and "pessimistic" programming approach
- Proper parenthesization in conditions
- Literals on the left side of equality checks

Sources: [CONTRIBUTING.md:24-65]()

## Testing Contributions

To test pull requests:

1. Volunteer to test a PR in the GitHub comments
2. Build the PR on your platform
3. Test the feature/fix and try to break it
4. Provide detailed feedback on test results
5. Continue testing until you're confident the code works
6. Approve the PR with a comment

Sources: [CONTRIBUTING.md:67-78]()

## CodeBase Architecture Overview

Understanding ghostwriter's architecture helps you contribute more effectively. The following diagram shows the main components and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        MainWindow["MainWindow"] --> DocumentManager["DocumentManager"]
        MainWindow --> MarkdownEditor["MarkdownEditor"]
        MainWindow --> HtmlPreview["HtmlPreview"]
        MainWindow --> Sidebar["Sidebar"]
        MainWindow --> AppSettings["AppSettings"]
        
        DocumentManager --> MarkdownDocument["MarkdownDocument"]
        MarkdownEditor --> SpellCheckDecorator["SpellCheckDecorator"]
        MarkdownEditor --> MarkdownHighlighter["MarkdownHighlighter"]
        MarkdownEditor --> FindReplace["FindReplace"]
        
        Sidebar --> OutlineWidget["OutlineWidget"]
        Sidebar --> Statistics["StatisticsWidgets"]
        Sidebar --> CheatSheet["CheatSheetWidget"]
    end
    
    subgraph "Supporting Systems"
        ThemeSystem["Theme System"] --> ThemeRepository["ThemeRepository"]
        ThemeSystem --> StylesheetBuilder["StylesheetBuilder"]
        
        ExportSystem["Export System"] --> ExportDialog["ExportDialog"]
        ExportSystem --> Exporters["Markdown Processors"]
    end
    
    MainWindow --> ThemeSystem
    MainWindow --> ExportSystem
```

Sources: [src/mainwindow.cpp:75-850](), [src/documentmanager.h:18-233](), [src/outlinewidget.h:16-55]()

## Contribution Entry Points

This diagram shows where different types of contributions typically interface with the codebase:

```mermaid
flowchart LR
    subgraph "Contribution Types"
        BugFixes["Bug Fixes"]
        Features["New Features"]
        Translations["Translations"]
        Documentation["Documentation"]
        Testing["Testing"]
        BuildSystem["Build System"]
    end
    
    subgraph "Code Components"
        MainWindow["MainWindow"]
        DocManager["DocumentManager"]
        Editor["MarkdownEditor"]
        Preview["HtmlPreview"]
        TransFiles["Translation Files"]
        CMakeFiles["CMake Files"]
        Wiki["Wiki Pages"]
    end
    
    BugFixes --> MainWindow
    BugFixes --> DocManager
    BugFixes --> Editor
    BugFixes --> Preview
    
    Features --> MainWindow
    Features --> DocManager
    Features --> Editor
    
    Translations --> TransFiles
    Documentation --> Wiki
    BuildSystem --> CMakeFiles
    Testing --> MainWindow
```

Sources: [src/mainwindow.cpp:75-850](), [src/documentmanager.cpp:172-986]()

## Translation Contributions

You can translate ghostwriter using Qt Linguist:

1. Open the `.ts` files in the `translations/` directory
2. Translate the strings
3. Submit a pull request with your translation changes

Sources: [CONTRIBUTING.md:80-82]()

## Building From Source

Before contributing code, you'll need to build ghostwriter from source:

### Linux

```bash
$ cd ghostwriter
$ mkdir build
$ cd build
$ cmake ..
$ make
```

### Windows

Windows builds require Visual Studio. See the README for detailed instructions.

Sources: [README.md:77-85](), [README.md:53-61]()

## Key Files and Directories

| Directory/File | Description |
|----------------|-------------|
| `src/mainwindow.cpp` | Main application window and central control point |
| `src/documentmanager.cpp` | Handles document loading, saving, and management |
| `src/editor/` | Editor components including syntax highlighting |
| `src/theme/` | Theme system and styling |
| `src/export/` | Export functionality for different formats |
| `translations/` | Translation files for localization |

Sources: [src/mainwindow.cpp:1-12](), [src/documentmanager.cpp:1-12](), [src/outlinewidget.h:1-12]()

## Documentation Contributions

Found a workaround for a common issue? Have useful tips? Document your insights on the project's wiki.

Sources: [CONTRIBUTING.md:86-87]()

## Technical Support

Knowledgeable about Linux or building for MacOS? Your answering of user questions and troubleshooting in the GitHub issue tracker would be appreciated.

Sources: [CONTRIBUTING.md:89-91]()

## Automated Builds

The project uses continuous integration for Windows and Linux builds. Sadly, automated builds for MacOS have not been implemented. If you have experience with MacOS, please consider creating automated builds that provide an installer for the application.

Additionally, help with improving the Windows installer creation would be welcomed.

Sources: [CONTRIBUTING.md:93-99]()

By following these guidelines, you can make meaningful contributions to ghostwriter and help improve this distraction-free Markdown editor for users worldwide.