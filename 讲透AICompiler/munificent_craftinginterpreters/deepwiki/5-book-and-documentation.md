<!-- source: DeepWiki mcp.deepwiki.com · repo munificent/craftinginterpreters · page 5 Book and Documentation · fetched 2026-11-17 -->

# Book and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [asset/sass/chapter.scss](asset/sass/chapter.scss)
- [asset/sass/print.scss](asset/sass/print.scss)
- [asset/sass/shared.scss](asset/sass/shared.scss)
- [asset/style.scss](asset/style.scss)
- [site/index.css](site/index.css)
- [site/index.css.map](site/index.css.map)
- [site/style.css](site/style.css)
- [site/style.css.map](site/style.css.map)
- [tool/bin/build.dart](tool/bin/build.dart)
- [tool/bin/test.dart](tool/bin/test.dart)
- [tool/lib/src/book.dart](tool/lib/src/book.dart)
- [tool/lib/src/location.dart](tool/lib/src/location.dart)
- [tool/lib/src/mustache.dart](tool/lib/src/mustache.dart)
- [tool/lib/src/page.dart](tool/lib/src/page.dart)
- [tool/lib/src/page_parser.dart](tool/lib/src/page_parser.dart)
- [tool/lib/src/snippet.dart](tool/lib/src/snippet.dart)
- [tool/lib/src/source_file_parser.dart](tool/lib/src/source_file_parser.dart)
- [tool/lib/src/term.dart](tool/lib/src/term.dart)
- [tool/lib/src/text.dart](tool/lib/src/text.dart)
- [tool/pubspec.lock](tool/pubspec.lock)
- [tool/pubspec.yaml](tool/pubspec.yaml)

</details>



This document describes the book building system and documentation infrastructure of the Crafting Interpreters repository. It explains how the Markdown content, source code snippets, templates, and styles come together to produce the book's website at [craftinginterpreters.com](https://craftinginterpreters.com).

## Overview

The Crafting Interpreters book is built using a custom static site generator written in Dart. The system combines Markdown files containing the prose with code snippets extracted directly from the working Java and C interpreter implementations. This ensures the code shown in the book is actually functional and up-to-date.

```mermaid
graph TD
    subgraph "Content Sources"
        MD["Markdown Files"]
        JAVA["Java Source Code"]
        C["C Source Code"]
        SASS["SASS Stylesheets"]
        MUSTACHE["Mustache Templates"]
    end
    
    subgraph "Build System"
        BUILD["Build Script"]
        BOOK["Book Model"]
        PAGES["Page Processing"]
        SNIPPETS["Code Extraction"]
        TEMPLATES["Template Rendering"]
        STYLING["CSS Generation"]
    end
    
    subgraph "Output"
        SITE["Static Website"]
    end
    
    MD --> BOOK
    JAVA --> SNIPPETS
    C --> SNIPPETS
    SNIPPETS --> PAGES
    BOOK --> PAGES
    SASS --> STYLING
    MUSTACHE --> TEMPLATES
    
    PAGES --> TEMPLATES
    STYLING --> SITE
    TEMPLATES --> SITE
```

Sources: [tool/bin/build.dart:33-71](), [README.md:77-97]()

## Book Structure

The book is organized into parts and chapters, defined in the `_tableOfContents` structure within the Book class. The book's content is structured as follows:

- Frontmatter
  - Dedication
  - Acknowledgements
  - Table of Contents
- Welcome
  - Introduction
  - A Map of the Territory
  - The Lox Language
- A Tree-Walk Interpreter (Part I)
  - Scanning
  - Representing Code
  - ... (more chapters)
- A Bytecode Virtual Machine (Part II)
  - Chunks of Bytecode
  - A Virtual Machine
  - ... (more chapters)
- Backmatter
  - Appendix I
  - Appendix II

Each chapter is represented as a Page object, containing metadata such as its title, number, part, and content. The book's structure is loaded during initialization of the Book class.

```mermaid
classDiagram
    class Book {
        List~Page~ parts
        List~Page~ frontmatter
        List~Page~ pages
        Map~CodeTag, Snippet~ snippets
        findChapter(String)
        findNumber(String)
        adjacentPage(Page, int)
        findSnippet(CodeTag)
    }
    
    class Page {
        String title
        String numberString
        int ordinal
        List~Page~ chapters
        Page part
        String fileName
        String markdownPath
        String htmlPath
        List~String~ lines
        Map~String, Header~ headers
        Iterable~CodeTag~ codeTags
        findCodeTag(String)
    }
    
    class Snippet {
        SourceFile file
        CodeTag tag
        List~String~ added
        List~String~ removed
        List~String~ contextBefore
        List~String~ contextAfter
        calculateContext()
    }
    
    Book "1" --> "*" Page: contains
    Book "1" --> "*" Snippet: contains
    Page "1" --> "*" CodeTag: references
    Snippet --> "1" CodeTag: identified by
```

Sources: [tool/lib/src/book.dart:11-58](), [tool/lib/src/page.dart:1-46]()

## Documentation Build System

The build process is orchestrated by the `build.dart` script, which coordinates the transformation of Markdown content and source code into a complete website.

### Build Process Flow

```mermaid
sequenceDiagram
    participant BuildScript as "build.dart"
    participant BookClass as "Book class"
    participant PageProcessor as "Page processor"
    participant SnippetExtractor as "Snippet extractor"
    participant Markdown as "Markdown renderer"
    participant Mustache as "Mustache renderer"
    participant SassCompiler as "Sass compiler"
    
    BuildScript->>BookClass: Initialize book structure
    BookClass->>SnippetExtractor: Parse source files for snippets
    SnippetExtractor-->>BookClass: Return code snippets
    
    BuildScript->>SassCompiler: Build SASS files
    SassCompiler-->>BuildScript: Generate CSS
    
    BuildScript->>BookClass: Get pages
    
    loop For each page
        BuildScript->>PageProcessor: Process page
        PageProcessor->>BookClass: Get snippets for page
        PageProcessor->>Markdown: Render Markdown with snippets
        Markdown-->>PageProcessor: Return HTML body
        PageProcessor->>Mustache: Apply template
        Mustache-->>PageProcessor: Return complete HTML
        PageProcessor-->>BuildScript: Return rendered page
        BuildScript->>BuildScript: Write HTML file
    end
    
    opt Development mode
        BuildScript->>BuildScript: Start HTTP server
    end
```

Sources: [tool/bin/build.dart:33-71](), [tool/bin/build.dart:73-135](), [tool/bin/build.dart:157-186]()

### Main Components

1. **Book Class**: Represents the book's structure and content organization
2. **Page Class**: Represents individual chapters or parts
3. **Snippet Class**: Manages code snippets extracted from source files
4. **Mustache**: Handles template rendering
5. **SASS Compiler**: Processes stylesheets
6. **Development Server**: Serves content during development

Sources: [tool/lib/src/book.dart:60-188](), [tool/lib/src/page.dart:10-97](), [tool/lib/src/snippet.dart:7-156](), [tool/lib/src/mustache.dart:12-132]()

## Code Snippet Integration

A key feature of the build system is its ability to extract code snippets from the source files and integrate them into the book. This ensures that the code examples shown in the book are correct and functional.

### Snippet Extraction Process

```mermaid
graph TD
    subgraph "Source Code Files"
        SRC["Java/C Source Files"]
        MARKER1["//> tag-name"]
        CODE["Source Code"]
        MARKER2["//< tag-name"]
    end
    
    subgraph "Markdown Content"
        MD["Markdown File"]
        TAG["^code tag-name (options)"]
    end
    
    subgraph "Processing"
        PARSER["SourceFileParser"]
        EXTRACT["Extract code between markers"]
        MAP["Map tags to snippets"]
        REPLACE["Replace tags with code"]
    end
    
    SRC --> PARSER
    MARKER1 --> PARSER
    MARKER2 --> PARSER
    PARSER --> EXTRACT
    EXTRACT --> MAP
    
    MD --> REPLACE
    TAG --> REPLACE
    MAP --> REPLACE
    
    REPLACE --> HTML["HTML with code snippets"]
```

Sources: [tool/lib/src/source_file_parser.dart:8-31](), [tool/lib/src/snippet.dart:7-96](), [tool/lib/src/page_parser.dart:7-11]()

### Snippet Configuration

Code snippets can be configured with various options:
- `before` and `after`: Show context lines before/after the snippet
- `no location`: Hide source file location information
- Specify specific source lines to display

In Markdown files, snippets are included using the syntax:

```
^code tag-name (options)
```

In source files, snippets are marked with special comments:

```
//> tag-name
code here
//< tag-name
```

Sources: [tool/lib/src/page_parser.dart:76-106](), [tool/lib/src/snippet.dart:96-155]()

## Website Generation

### Page Rendering Process

The build system converts Markdown content and code snippets into HTML pages using the following process:

1. Parse Markdown files to extract content, headers, and code tags
2. Process code tags by replacing them with the corresponding snippets
3. Render Markdown to HTML
4. Apply Mustache templates to create the complete page
5. Write the output HTML file

Each page is rendered with navigation links to previous/next chapters and the table of contents.

```mermaid
graph TD
    subgraph "Input"
        MD["Markdown File"]
        SNIPPETS["Code Snippets"]
        TEMPLATE["Mustache Template"]
    end
    
    subgraph "Processing"
        PARSE["Parse Markdown"]
        EXTRACT["Extract Headers & Tags"]
        PROCESS["Process Code Tags"]
        RENDER_MD["Render Markdown to HTML"]
        APPLY["Apply Template"]
    end
    
    subgraph "Output"
        HTML["HTML Page"]
        TOC["Table of Contents"]
        NAV["Navigation Links"]
    end
    
    MD --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> PROCESS
    SNIPPETS --> PROCESS
    PROCESS --> RENDER_MD
    RENDER_MD --> APPLY
    TEMPLATE --> APPLY
    
    APPLY --> HTML
    APPLY --> TOC
    APPLY --> NAV
```

Sources: [tool/bin/build.dart:73-135](), [tool/lib/src/mustache.dart:21-85]()

### Styling and Layout

The website's styling is implemented using SASS, which is compiled to CSS during the build process. The style system includes:

1. Responsive layouts with breakpoints for different screen sizes
2. Typography using custom fonts
3. Code syntax highlighting
4. Special styling for challenges and design notes

The SASS files are organized into modules:
- `shared.scss`: Common variables and styles
- `chapter.scss`: Chapter-specific layouts
- `contents.scss`: Table of contents styling
- `sign-up.scss`: Email signup form
- `print.scss`: Print-specific styles

Sources: [asset/style.scss:1-6](), [site/style.css:1-47](), [asset/sass/chapter.scss:1-240](), [asset/sass/shared.scss:1-100]()

## Development Workflow

The build system includes a development server that allows for incremental building and testing changes locally.

### Local Development Server

```mermaid
sequenceDiagram
    participant Developer
    participant Server as "Development Server"
    participant Builder as "Build System"
    participant Browser
    
    Developer->>Server: Start server ("make serve")
    activate Server
    
    Browser->>Server: Request page
    Server->>Builder: Check if file needs rebuilding
    
    alt File needs rebuilding
        Builder->>Builder: Rebuild page
    end
    
    Builder-->>Server: Return page
    Server-->>Browser: Serve page
    
    Developer->>Developer: Edit Markdown or source
    Browser->>Server: Request page again
    Server->>Builder: Check if file needs rebuilding
    Builder->>Builder: Rebuild page
    Builder-->>Server: Return updated page
    Server-->>Browser: Serve updated page
    
    Developer->>Server: Stop server
    deactivate Server
```

Sources: [tool/bin/build.dart:157-186](), [README.md:98-110]()

### Building the Book

To build the book locally:

1. Install Dart and other prerequisites
2. Run `make get` to download dependencies
3. Use the following commands:
   - `make book`: Build the entire book at once
   - `make serve`: Start the development server
   - `make`: Build both the book and compilers

The build system is smart about rebuilding only what's necessary, checking modification times to avoid redundant work.

Sources: [README.md:36-55](), [README.md:59-74](), [tool/bin/build.dart:187-211]()

## Testing Framework

The repository also includes a comprehensive test framework for validating the Lox implementations. The test system runs Lox programs against both implementations to ensure they behave correctly.

For more details on the testing framework, see [Testing Framework](#5.3).

Sources: [tool/bin/test.dart:10-429]()

## Tools and Dependencies

The build system relies on several Dart packages:

| Package | Purpose |
|---------|---------|
| `args` | Command-line argument parsing |
| `glob` | File pattern matching |
| `markdown` | Markdown processing |
| `mustache_template` | Template rendering |
| `path` | File path manipulation |
| `sass` | SASS compilation |
| `shelf` | HTTP server for development |

Sources: [tool/pubspec.yaml:5-17](), [tool/pubspec.lock:1-286]()

## Conclusion

The book and documentation system of Crafting Interpreters represents a sophisticated approach to technical authoring, where code and prose are tightly integrated. The build system ensures that code examples are always in sync with the actual implementations, providing readers with accurate and working code samples. This tight integration of code and documentation exemplifies the project's goal of creating a comprehensive and educational guide to interpreter implementation.

---

