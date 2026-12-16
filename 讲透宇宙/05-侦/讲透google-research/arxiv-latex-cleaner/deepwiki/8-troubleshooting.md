<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arxiv-latex-cleaner · page 8 Troubleshooting · fetched 2026-11-24 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arxiv_latex_cleaner/arxiv_latex_cleaner.py](arxiv_latex_cleaner/arxiv_latex_cleaner.py)

</details>



This page provides solutions to common issues users may encounter when using arxiv-latex-cleaner. The document covers installation problems, configuration errors, file processing issues, and other challenges that might arise during the cleaning process.

For information about basic usage, see [Usage Guide](#3), and for details on configuration options, see [Configuration File](#3.2).

## Common Installation Issues

### Python Version Compatibility

Error: `SyntaxError` or import errors when running the tool.

Solution:
- Ensure you're using Python 3.9 or higher (`python --version`)
- arxiv-latex-cleaner is not compatible with older Python versions
- Create a virtual environment with a compatible Python version if needed

### Dependency Installation Problems

Error: Missing module errors for PIL, regex, or other dependencies.

Solution:
- Install dependencies manually: `pip install pillow regex`
- For PDF compression, ensure ghostscript is installed on your system:
  - Linux: `apt-get install ghostscript`
  - macOS: `brew install ghostscript`
  - Windows: Install from the ghostscript website

Sources: [README.md:22-33]()

## Troubleshooting the Cleaning Process

```mermaid
flowchart TD
    A["Error During Cleaning"] --> B{"Identify Error Phase"}
    B --> C["Input Processing"]
    B --> D["LaTeX File Cleaning"]
    B --> E["Image Processing"]
    B --> F["Output Generation"]
    
    C --> C1["Check input folder exists"]
    C --> C2["Check file permissions"]
    C --> C3["Check for zip handling"]
    
    D --> D1["LaTeX syntax issues"]
    D --> D2["Conditional blocks problems"]
    D --> D3["Command parsing issues"]
    
    E --> E1["Image resize failures"]
    E --> E2["PDF compression timeout"]
    E --> E3["TikZ/SVG conversion issues"]
    
    F --> F1["Output folder permission denied"]
    F --> F2["Size still exceeds limit"]
    F --> F3["Missing files in output"]
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-863]()

### File Not Found or Permission Issues

Error: "No such file or directory" or "Permission denied" messages.

Solution:
- Verify the input folder exists and is accessible
- Ensure you have write permissions for the output location
- If using a zip file input, verify it's a valid zip archive
- For Windows, avoid paths exceeding 260 characters

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:55-63]()

### LaTeX Command Removal Issues

Error: Commands not being removed correctly, or content removed unintentionally.

Solution:
- Check for nested commands that might not be processed correctly
- Use `--verbose` flag to see detailed processing information
- For complex custom commands, consider manually simplifying them before running the cleaner
- If text is being removed with commands when you want to keep it, use `--commands_only_to_delete` instead of `--commands_to_delete`

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:107-166](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:447-459]()

### Conditional Block Processing Problems

Error: Warning about malformed conditional trees, or content not being processed correctly.

Solution:
- The tool tries to simplify `\if` constructs (keeping true branches, removing false ones)
- For custom commands starting with `\if` that are not conditionals, add them to `--if_exceptions`
- Check your LaTeX files for unmatched `\if`, `\else`, or `\fi` statements
- Consider removing complex conditional structures manually

```mermaid
graph TD
    A["Conditional Block Processing"] --> B{"Is it \iffalse or \iftrue?"}
    B -->|"\iffalse"| C["Remove everything up to \else"]
    B -->|"\iftrue"| D["Remove \iftrue but keep content"]
    B -->|"Other \if..."| E{"Is it in exceptions list?"}
    
    C --> F["Keep content after \else"]
    C --> G["Remove \fi"]
    
    D --> H["Remove \else and everything after"]
    D --> I["Remove \fi"]
    
    E -->|"Yes"| J["Skip processing"]
    E -->|"No"| K["Process as normal conditional"]
    
    L["Error Conditions"] --> M["Unmatched \else"]
    L --> N["Unmatched \fi"]
    L --> O["Duplicate \else"]
    L --> P["Unknown conditional"]
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:180-370]()

### Image Processing Issues

Error: "Failed to resize image" or PDF compression issues.

Solution:
- For image resize failures:
  - Verify the image files are valid and not corrupted
  - Pre-resize problematic images manually
  - Use `--images_allowlist` to specify custom sizes for problematic images
- For PDF compression issues:
  - Ensure ghostscript is installed correctly
  - Check for timeout errors with large PDFs
  - Try manually compressing problem PDFs before running the cleaner

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:512-570]()

### TikZ and SVG Processing Problems

Error: TikZ pictures not replaced correctly or SVG files not processed.

Solution:
- For TikZ externalization:
  - Ensure the external TikZ figures are compiled and available in the specified folder
  - Verify each TikZ picture has a preceding `\tikzsetnextfilename{name}` command
  - Check file paths are correct
- For SVG processing:
  - Ensure the PDF_TEX files generated by Inkscape are in the expected location
  - Verify the SVG file paths in your LaTeX files match the actual files
  - Check that the `svg-inkscape` folder (or your custom path) exists

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:463-509]()

## Size-Related Troubleshooting

### Output Still Exceeds arXiv's 50MB Limit

Solution:
- Use more aggressive image resizing with a smaller `--im_size` value
- Enable PDF compression with `--compress_pdf`
- Use `--images_allowlist` to specify important figures that should retain higher quality
- Check for large non-image files that might be included
- Consider splitting very large papers into multiple submissions if necessary

Sources: [README.md:62-76]()

### Missing Files in Output

Problem: Some necessary files are not included in the cleaned output.

Solution:
- The cleaner only copies files that are referenced in the TeX documents
- Verify that all necessary files are properly referenced in your LaTeX code
- For files that need to be included but aren't referenced directly, copy them manually to the output folder
- Check for files that might be referenced with different paths or case sensitivity

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:600-651]()

## Pattern Replacement Issues

```mermaid
graph LR
    A["Pattern Replacement Process"] --> B["Load patterns from configuration"]
    B --> C["For each pattern in LaTeX files"]
    C --> D{"Pattern found?"}
    D -->|"Yes"| E["Extract named groups"]
    D -->|"No"| C
    E --> F["Create replacement using template"]
    F --> G["Replace pattern with new content"]
    G --> C
    
    H["Common Issues"] --> I["Regex syntax errors"]
    H --> J["Missing named groups"]
    H --> K["Template references undefined groups"]
    
    I -.-> B
    J -.-> E
    K -.-> F
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:895-928]()

Error: Custom pattern replacements not working as expected.

Solution:
- Verify your pattern regex syntax is correct
- Ensure all named groups used in the insertion template are defined in the pattern
- Use `--verbose` to see detailed logs of pattern matching
- Test complex regex patterns separately before including them in your config
- Remember that replacement is processed before other operations like file copying

## System-Specific Issues

### Windows Path Problems

Error: Issues with file paths on Windows systems.

Solution:
- The tool automatically handles Windows path separators by replacing `\` with `/`
- Avoid paths exceeding Windows' path length limitations
- Use forward slashes in configuration files and command arguments
- If file not found errors persist, try using relative paths instead of absolute paths

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:37-52]()

### Linux/macOS PDF Compression Issues

Error: PDF compression not working on Linux or macOS.

Solution:
- Install ghostscript via your package manager
- Verify ghostscript is in your PATH
- Check if ghostscript has appropriate permissions to read/write files
- Try running ghostscript manually to verify it works: 
  `gs -sDEVICE=pdfwrite -dCompatibilityLevel=1.4 -dNOPAUSE -dQUIET -dBATCH -sOutputFile=output.pdf input.pdf`

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:29-34](), [arxiv_latex_cleaner/arxiv_latex_cleaner.py:553-570]()

## Troubleshooting Process Diagram

```mermaid
flowchart TD
    A["Start Troubleshooting"] --> B["Run with --verbose flag"]
    B --> C{"Error identified?"}
    
    C -->|"Yes"| D["Check error message against known issues"]
    C -->|"No, but output not as expected"| E["Compare input and output manually"]
    
    D --> F{"Installation issue?"}
    F -->|"Yes"| G["Fix Python version/dependencies"]
    F -->|"No"| H{"Configuration issue?"}
    
    H -->|"Yes"| I["Check YAML syntax and arguments"]
    H -->|"No"| J{"File processing issue?"}
    
    J -->|"Yes"| K["Check file permissions and paths"]
    J -->|"No"| L{"LaTeX processing issue?"}
    
    L -->|"Yes"| M["Review custom commands/environments"]
    L -->|"No"| N{"Image processing issue?"}
    
    N -->|"Yes"| O["Check image formats and ghostscript"]
    N -->|"No"| P["Manual inspection of processing steps"]
    
    E --> Q["Check log for warnings"]
    E --> R["Compare file lists in input/output"]
    E --> S["Review LaTeX content transformations"]
    
    G --> T["Issue resolved?"]
    I --> T
    K --> T
    M --> T
    O --> T
    P --> T
    Q --> T
    R --> T
    S --> T
    
    T -->|"No"| U["Report issue on GitHub with complete details"]
    T -->|"Yes"| V["Success!"]
```

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:754-864]()

## Diagnosing Timeout Issues

Problem: The tool seems to hang or takes extremely long to process.

Solution:
- PDF compression has a 10-second timeout for each file; very large PDFs may timeout
- Use `--verbose` to identify which file is causing the hang
- Process problematic PDFs manually before running the cleaner
- For large projects with many files, consider running the cleaner on smaller subsets
- Disable image resizing and PDF compression to identify if they're causing the issue

Sources: [arxiv_latex_cleaner/arxiv_latex_cleaner.py:553-569]()

## Reporting Unresolved Issues

If you encounter an issue not covered in this troubleshooting guide:

1. Run the tool with the `--verbose` flag to get detailed logs
2. Check the GitHub repository for existing issues
3. Report new issues with:
   - Complete error message
   - Your command-line arguments or config file
   - Information about your environment (OS, Python version)
   - A minimal example that reproduces the problem (if possible)

The repository is actively maintained, and the community can help with difficult issues.

Sources: [README.md:217-225]()