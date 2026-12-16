<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arxiv-latex-cleaner · page 7 Development Guide · fetched 2026-11-24 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py](arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py)

</details>



This guide provides information for developers who want to contribute to the arxiv-latex-cleaner project. It covers setting up a development environment, understanding the codebase structure, running tests, and the release process. For information on how to use the tool, please refer to the [Usage Guide](#3).

## Setting Up a Development Environment

To set up a development environment for arxiv-latex-cleaner, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/google-research/arxiv-latex-cleaner
   cd arxiv-latex-cleaner/
   ```

2. Install the development dependencies:
   ```bash
   pip install -e .
   ```

3. Install any additional test dependencies:
   ```bash
   pip install unittest absl-testing parameterized pillow
   ```

This will install the package in development mode, allowing you to make changes to the code and have them immediately reflected in your environment.

## Codebase Structure

The arxiv-latex-cleaner project has a relatively simple structure:

```mermaid
graph TD
    A["arxiv_latex_cleaner/"] --> B["__init__.py"]
    A --> C["__main__.py"]
    A --> D["arxiv_latex_cleaner.py"]
    A --> E["_version.py"]
    A --> F["tests/"]
    F --> G["arxiv_latex_cleaner_test.py"]
    H["setup.py"] --> I["Package Installation"]
```

Sources: [README.md:217-221]()

### Core Components

The system is organized into several logical components:

```mermaid
graph TD
    subgraph "User Interface"
        A["__main__.py"] --> B["Command-line Parser"]
        B --> C["Configuration Management"]
    end
    
    subgraph "Core Processing"
        D["arxiv_latex_cleaner.py"] --> E["run_arxiv_cleaner()"]
        E --> F["Text Processing"]
        E --> G["Image Processing"]
        E --> H["File Management"]
        
        F --> F1["Comment Removal"]
        F --> F2["Command Removal"]
        F --> F3["Environment Removal"]
        F --> F4["Conditional Simplification"]
        F --> F5["Pattern Replacement"]
        
        G --> G1["Image Resizing"]
        G --> G2["PDF Compression"]
        
        H --> H1["Reference Analysis"]
        H --> H2["File Copying"]
    end
    
    C --> E
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:20-21]()

### Key Functions and Components

The main entry point for the cleaning logic is the `run_arxiv_cleaner()` function in [arxiv_latex_cleaner.py](). This function orchestrates the entire cleaning process including:

1. **LaTeX Processing**:
   - Removing comments: `_remove_comments_inline()` 
   - Removing specified commands: `_remove_command()`
   - Removing specified environments: `_remove_environment()`
   - Simplifying conditional blocks: `_simplify_conditional_blocks()`
   - Pattern replacement: `_find_and_replace_patterns()`

2. **Image Processing**:
   - Resizing images
   - Compressing PDFs

3. **Special Features**:
   - TikZ picture replacement: `_replace_tikzpictures()`
   - SVG handling: `_replace_includesvg()`

4. **File Management**:
   - Tracking and copying referenced files: `_search_reference()`

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:317-320](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:410-414](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:434-436](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:516-518](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:614-615](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:676-678](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:683-691]()

## Testing

The arxiv-latex-cleaner project uses Python's unittest framework for testing, with additional support from absl.testing and parameterized. The tests are located in the `arxiv_latex_cleaner/tests/` directory.

### Test Organization

The tests are divided into two main categories:

```mermaid
graph TD
    A["Tests"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    
    B --> D["UnitTests Class"]
    D --> D1["test_merge_args_into_config"]
    D --> D2["test_remove_comments_inline"]
    D --> D3["test_remove_command"]
    D --> D4["test_remove_environment"]
    D --> D5["test_simplify_conditional_blocks"]
    D --> D6["test_keep_pattern"]
    D --> D7["test_remove_pattern"]
    D --> D8["test_find_and_replace_patterns"]
    D --> D9["test_replace_tikzpictures"]
    D --> D10["test_replace_includesvg"]
    D --> D11["test_search_reference_weak"]
    D --> D12["test_search_reference_strong"]
    D --> D13["test_search_reference_filewise"]
    
    C --> E["IntegrationTests Class"]
    E --> E1["test_complete"]
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:228-874](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:876-951]()

### Running Tests

To run the complete test suite, execute:

```bash
python -m unittest arxiv_latex_cleaner.tests.arxiv_latex_cleaner_test
```

This will run both unit tests and integration tests.

Sources: [README.md:217-221]()

### Test Data

The integration tests rely on test data located in the `tex` and `tex_arXiv_true` directories. The first contains input LaTeX files, and the second contains the expected output after running the cleaner.

The unit tests use parameterized inputs to test various aspects of the codebase function by function.

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:910-946]()

## Adding New Features

When adding new features to arxiv-latex-cleaner, follow these steps:

1. **Plan Your Change**:
   - Determine which component(s) need to be modified
   - Consider the impact on existing functionality

2. **Implement Tests First**:
   - Add appropriate unit tests for any new functions
   - Modify integration tests if necessary to verify end-to-end behavior

3. **Implement the Feature**:
   - Add your code to the appropriate file(s)
   - Follow existing code style and patterns

4. **Test Your Changes**:
   - Run the unit tests to verify your implementation
   - Run the integration tests to ensure end-to-end functionality

5. **Document Your Changes**:
   - Add appropriate docstrings to new functions
   - Update the README.md if necessary to document new command-line options or features

```mermaid
graph TD
    A["Feature Development Process"] --> B["1. Plan Your Change"]
    B --> C["2. Implement Tests"]
    C --> D["3. Implement Feature"]
    D --> E["4. Test Changes"]
    E --> F["5. Document Changes"]
    F --> G["6. Submit Pull Request"]
```

## Understanding the Data Flow

Understanding how data flows through the system is crucial for development:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "__main__.py CLI"
    participant Config as "Configuration"
    participant Cleaner as "run_arxiv_cleaner()"
    participant LaTeX as "LaTeX Processing"
    participant Images as "Image Processing"
    participant Files as "File Management"
    
    User->>CLI: Run command
    CLI->>Config: Parse arguments
    Alt Load config file
        CLI->>Config: Load YAML
    end
    Config->>Cleaner: Provide configuration
    Cleaner->>LaTeX: Process LaTeX files
    Cleaner->>Images: Process images
    LaTeX->>Files: Track file references
    Images->>Files: Provide processed images
    Files->>Cleaner: Copy files to output
    Cleaner->>User: Return cleaned project
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:919-935]()

## Extending Pattern Replacements

One of the core features of arxiv-latex-cleaner is its pattern replacement system, which uses regular expressions to transform LaTeX code. When extending this functionality:

1. Design your regex pattern carefully to capture all relevant components
2. Create a template for insertion that uses named group captures
3. Test thoroughly with a variety of inputs

Example pattern structure:

```
{
    "pattern": "(?:\\command{\s*)(?P<parameter>.*?)\s*}",
    "insertion": "\\newcommand{\\parameter}",
    "description": "Replace command with newcommand"
}
```

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:67-83](), [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:574-579]()

## Release Process

While the exact release process is not detailed in the provided files, here are some general steps that are likely followed:

1. **Version Bump**:
   - Update version number in `_version.py`
   - Update version references in documentation

2. **Final Testing**:
   - Run the full test suite to ensure everything is working

3. **Package Creation**:
   - Create distribution packages using `python setup.py sdist bdist_wheel`

4. **Publication**:
   - Upload to PyPI using `twine upload dist/*`
   - For Homebrew, update the formula

5. **Documentation**:
   - Update documentation with new features or changes
   - Create release notes

Sources: This section is based on standard Python package release processes, as the exact process wasn't detailed in the provided files.

## Common Pitfalls

When developing for arxiv-latex-cleaner, be aware of these common issues:

1. **Regular Expression Complexity**: The LaTeX parsing uses complex regular expressions that can be difficult to maintain. Test thoroughly when modifying these.

2. **LaTeX Command/Environment Parsing**: Ensure that when you modify the command or environment handling, you account for nested structures and proper whitespace handling.

3. **File Reference Detection**: The `_search_reference()` function has complex logic for detecting file references in LaTeX code. Changes to this function should be tested with a variety of file paths.

4. **Image Processing Dependencies**: The image processing features depend on external libraries like PIL. Make sure these dependencies are properly handled.

Sources: [arxiv_latex_cleaner/tests/arxiv_latex_cleaner_test.py:680-873]()

## Conclusion

The arxiv-latex-cleaner project has a reasonably straightforward architecture centered around text processing, file management, and image transformation. By understanding the core components and how they interact, you can effectively contribute to the project's development.

For specific questions about testing, refer to the [Testing](#7.1) section. For information about the release process, see the [Release Process](#7.2) section.

---

