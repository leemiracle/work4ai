<!-- source: DeepWiki mcp.deepwiki.com · repo ARM-software/ComputeLibrary · page 8 Documentation System · fetched 2026-11-17 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Doxyfile](docs/Doxyfile)

</details>



The Arm Compute Library uses a comprehensive documentation system based on Doxygen to generate API references, user guides, and developer documentation from source code comments and dedicated documentation files. This page describes how documentation is organized, generated, and maintained within the project.

## Documentation Sources and Structure

The documentation for the Arm Compute Library comes from several sources:

1. Source code comments in Doxygen format
2. Dedicated documentation files in the `docs/` directory
3. Examples and their descriptions

```mermaid
flowchart TD
    subgraph "Documentation Sources"
        SourceComments["Source Code Comments"]
        UserGuides["User Guide Files (.dox)"]
        ContribGuides["Contributor Guide Files (.dox)"]
        Examples["Example Code"]
    end
    
    subgraph "Documentation Processing"
        Doxyfile["Doxyfile Configuration"]
        DoxygenTool["Doxygen Tool"]
    end
    
    subgraph "Documentation Output"
        HTML["HTML Documentation"]
        SearchIndex["Search Index"]
    end
    
    SourceComments --> DoxygenTool
    UserGuides --> DoxygenTool
    ContribGuides --> DoxygenTool
    Examples --> DoxygenTool
    Doxyfile --> DoxygenTool
    DoxygenTool --> HTML
    DoxygenTool --> SearchIndex
```

Sources: [docs/Doxyfile:794-814]()

## Documentation Organization

The documentation is organized into several key sections:

```mermaid
graph TD
    ComputeLibraryDocs["Compute Library Documentation"]
    
    ComputeLibraryDocs --> UserGuide["User Guide"]
    ComputeLibraryDocs --> API["API Reference"]
    ComputeLibraryDocs --> ContribGuide["Contributor Guide"]
    
    UserGuide --> Introduction["Introduction"]
    UserGuide --> HowToBuild["Building the Library"]
    UserGuide --> DatatypesLayouts["Data Types & Layouts"]
    UserGuide --> OperatorList["Operator List"]
    UserGuide --> ReleaseNotes["Release Notes"]
    
    API --> Namespaces["Namespaces"]
    API --> Classes["Classes and Functions"]
    API --> Files["File References"]
    
    ContribGuide --> Guidelines["Contribution Guidelines"]
    ContribGuide --> AddingOperators["Adding New Operators"]
    ContribGuide --> Implementation["Implementation Topics"]
```

Sources: [docs/Doxyfile:713](), [docs/Doxyfile:794-806]()

## Documentation Generation Configuration

Documentation is generated using Doxygen with a configuration file located at `docs/Doxyfile`. Key configuration settings include:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `PROJECT_NAME` | "Compute Library" | Identifies the project in documentation |
| `PROJECT_NUMBER` | 25.04 | Shows the library version |
| `OUTPUT_DIRECTORY` | build/docs/ | Where documentation is generated |
| `EXTRACT_ALL` | YES | Documents all entities in the codebase |
| `JAVADOC_AUTOBRIEF` | YES | Uses first sentence as brief description |
| `MARKDOWN_SUPPORT` | YES | Enables Markdown in documentation comments |
| `GENERATE_HTML` | YES | Produces HTML documentation |
| `DOT_IMAGE_FORMAT` | svg | Format for generated diagrams |

Sources: [docs/Doxyfile:57-63](), [docs/Doxyfile:83](), [docs/Doxyfile:445](), [docs/Doxyfile:1147](), [docs/Doxyfile:2394]()

## Documentation Input Sources

The documentation system processes inputs from multiple sources to create the complete documentation:

```mermaid
flowchart LR
    subgraph "Input Sources"
        UserDocs["User Guide
        (docs/user_guide/*.dox)"]
        
        ContribDocs["Contributor Guide
        (docs/contributor_guide/*.dox)"]
        
        SourceCode["Source Code
        (arm_compute/)"]
        
        Utils["Utility Code
        (utils/)"]
        
        Support["Support Code
        (support/)"]
        
        Examples["Examples"]
    end
    
    subgraph "Doxygen Process"
        Config["Doxyfile"]
        DoxygenParser["Doxygen Parser"]
    end
    
    subgraph "Output"
        APIRef["API Reference"]
        Guides["User/Contributor Guides"]
        ExampleDocs["Example Documentation"]
    end
    
    UserDocs --> DoxygenParser
    ContribDocs --> DoxygenParser
    SourceCode --> DoxygenParser
    Utils --> DoxygenParser
    Support --> DoxygenParser
    Examples --> DoxygenParser
    Config --> DoxygenParser
    
    DoxygenParser --> APIRef
    DoxygenParser --> Guides
    DoxygenParser --> ExampleDocs
```

Sources: [docs/Doxyfile:794-814]()

## Documentation Comment Format

The Arm Compute Library uses Doxygen-style comments for documenting code. The documentation system supports both Javadoc-style and single-line style comments:

### Javadoc Style Comments
For detailed documentation of classes, functions, and other code elements:

```cpp
/**
 * @brief Brief description
 *
 * Detailed description with more information
 *
 * @param[in] param1 Description of first parameter
 * @param[out] param2 Description of second parameter
 * @return Description of return value
 */
```

### Single-line Comments
For brief descriptions of simple elements:

```cpp
/// Brief description of a function or variable
```

### Special Tags

The documentation system also supports special tags for enhanced documentation:

| Tag | Purpose |
|-----|---------|
| `@publicapi` | Marks functions as part of the public API (used for semantic versioning) |
| `@note` | Adds a note to the documentation |
| `@warning` | Adds a warning to the documentation |
| `@example` | References an example file |

Sources: [docs/Doxyfile:263-264]()

## Documentation Output and Viewing

The generated documentation is placed in the `build/docs/html` directory and consists of:

1. HTML pages for all documented elements
2. Navigation structure (tree view)
3. Search functionality
4. Diagrams for class relationships

The main entry point is `build/docs/html/index.html`, which can be opened in any web browser.

```mermaid
sequenceDiagram
    participant Developer
    participant BuildSystem as "Build System"
    participant Doxygen
    participant Browser as "Web Browser"
    
    Developer->>BuildSystem: Request documentation generation
    BuildSystem->>Doxygen: Execute with Doxyfile
    Doxygen->>Doxygen: Process source files
    Doxygen->>BuildSystem: Generate HTML in build/docs/
    Developer->>Browser: Open build/docs/html/index.html
    Browser->>Developer: Display documentation
```

Sources: [docs/Doxyfile:83-84](), [docs/Doxyfile:1155]()

## Documentation Features

The documentation system provides several key features:

1. **Markdown Support**: Documentation comments can use Markdown formatting for improved readability
2. **Diagrams**: Class relationships and inheritance hierarchies can be visualized using generated diagrams
3. **Examples**: Code examples are included and linked from relevant API documentation
4. **Searchable**: Full-text search capability is included in the generated documentation
5. **Cross-references**: Automatic linking between related documentation elements

Sources: [docs/Doxyfile:327](), [docs/Doxyfile:2238](), [docs/Doxyfile:1616]()

## Integration with Build Systems

Documentation generation is integrated with the project's build systems:

1. **SCons build system**: Run `scons doc` to generate documentation
2. **CMake build system**: Contains targets for documentation generation

For more information about the build systems, see [Building the Library](#2).

Sources: [docs/Doxyfile:794-814]()

## Best Practices for Documentation Contributors

When contributing to documentation:

1. Document all public APIs with clear descriptions
2. Include parameter descriptions for functions
3. Mark public API with `@publicapi` tag for semantic versioning
4. Use Markdown formatting for improved readability
5. Add examples for complex functionality
6. Ensure documentation is updated when code changes

---

