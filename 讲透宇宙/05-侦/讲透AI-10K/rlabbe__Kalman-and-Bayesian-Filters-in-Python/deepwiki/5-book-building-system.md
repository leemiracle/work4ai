<!-- source: DeepWiki mcp.deepwiki.com · repo rlabbe/Kalman-and-Bayesian-Filters-in-Python · page 5 Book Building System · fetched 2026-11-19 -->

# Book Building System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf/book.tplx](pdf/book.tplx)
- [pdf/build_book](pdf/build_book)
- [pdf/build_book.bat](pdf/build_book.bat)
- [pdf/build_book_html.sh](pdf/build_book_html.sh)
- [pdf/clean_book](pdf/clean_book)
- [pdf/clean_book.bat](pdf/clean_book.bat)
- [pdf/html_book](pdf/html_book)
- [pdf/merge_book.py](pdf/merge_book.py)
- [pdf/rm_notebook.py](pdf/rm_notebook.py)
- [pdf/run_notebooks.bat](pdf/run_notebooks.bat)
- [pdf/short_build_book](pdf/short_build_book)
- [pdf/short_merge_book.py](pdf/short_merge_book.py)
- [pdf/to_pdf.py](pdf/to_pdf.py)
- [pdf/update_pdf.sh](pdf/update_pdf.sh)

</details>



## Purpose and Scope

The Book Building System is responsible for converting the Jupyter notebooks that make up the Kalman and Bayesian Filters in Python educational content into publishable formats, primarily PDF and HTML. This system enables readers to consume the content in their preferred format while maintaining the integrity of the educational material across different output formats.

For information about how the PDF is specifically generated, see [PDF Generation](#5.1). For details on HTML generation and deployment, see [HTML and Deployment](#5.2).

## System Overview

The Book Building System takes individual Jupyter notebooks containing the educational content, processes them to ensure compatibility with the output formats, merges them into a single document, and then converts this merged document into the desired output formats (PDF and HTML).

```mermaid
flowchart TD
    subgraph "Input"
        A["Jupyter Notebooks"]
    end
    
    subgraph "Processing"
        B["Run Notebooks"]
        C["Clean Notebooks"]
        D["Merge Notebooks"]
        E["Convert to Target Format"]
    end
    
    subgraph "Output"
        F["PDF Book"]
        G["HTML Book"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
```

Sources: [pdf/merge_book.py](), [pdf/build_book](), [pdf/html_book]()

## Build Pipeline Architecture

The Book Building System consists of several interconnected components that work together to transform the source notebooks into the final book formats.

```mermaid
flowchart TD
    A["Source Notebooks (.ipynb)"] --> B["Temporary Directory"]
    B --> C["run_notebooks.bat/sh"]
    C --> D["rm_notebook.py"]
    D --> E["Executed Notebooks"]
    E --> F["merge_book.py"]
    F --> G["book.ipynb"]
    
    G --> H1["PDF Conversion"]
    G --> H2["HTML Conversion"]
    
    H1 --> I1["nbconvert with book.tplx"]
    I1 --> J1["book.tex"]
    J1 --> K1["to_pdf.py"]
    K1 --> L1["book.pdf"]
    L1 --> M1["Renamed Final PDF"]
    
    H2 --> I2["nbconvert to HTML"]
    I2 --> J2["Final HTML"]
    
    M1 --> N["update_pdf.sh"]
    N --> O["GitHub Pages Deployment"]
    J2 --> O
```

Sources: [pdf/build_book.bat](), [pdf/run_notebooks.bat](), [pdf/merge_book.py](), [pdf/to_pdf.py](), [pdf/update_pdf.sh]()

## Key Components

### Notebook Preparation and Execution

Before merging and converting notebooks, they need to be prepared by removing problematic code that could interfere with the build process.

```mermaid
flowchart LR
    A["Source Notebooks"] --> B["Copy to tmp directory"]
    B --> C["Modify Notebooks"]
    C --> D["Execute Notebooks"]
    
    subgraph "Modifications in rm_notebook.py"
        E["Comment out %matplotlib notebook"]
        F["Comment out additional %matplotlib inline"]
        G["Comment out time.sleep calls"]
        H["Comment out canvas.draw calls"]
    end
    
    C -.-> E & F & G & H
```

Sources: [pdf/run_notebooks.bat](), [pdf/rm_notebook.py:12-27]()

The `rm_notebook.py` script makes the following modifications to each notebook:
- Keeps the first `%matplotlib inline` but comments out subsequent ones
- Comments out all `%matplotlib notebook` commands
- Comments out all `time.sleep()` calls
- Comments out all canvas drawing commands (`fig.canvas.draw`, `plt.gcf().canvas.draw`)

These modifications prevent issues during the notebook execution and PDF generation processes.

### Notebook Merging Process

The notebook merging process combines all individual chapter notebooks into a single notebook file according to the book's structure.

```mermaid
flowchart TD
    A["merge_notebooks function"] --> B["Process each input notebook"]
    B --> C{"Is this an Appendix?"}
    C -->|Yes| D["remove_links_add_appendix"]
    C -->|No| E["remove_links"]
    D & E --> F["Merge cells into master notebook"]
    F --> G["Write combined notebook"]
    G --> H["Clean merged notebook"]
    
    subgraph "Post-Processing"
        I["Remove IPython display objects"]
    end
    
    H --> I
```

Sources: [pdf/merge_book.py:21-39](), [pdf/merge_book.py:42-64]()

The `merge_book.py` script:
1. Takes a list of notebook files in the order they should appear in the book
2. Removes table of contents links from each notebook
3. Adds special LaTeX appendix marker when processing appendix notebooks
4. Merges all notebook cells into a single notebook
5. Performs post-processing to clean up display objects

### PDF Generation

The PDF generation process converts the merged notebook into LaTeX and then to PDF.

| Step | Tool | Purpose |
|------|------|---------|
| 1. Convert to LaTeX | nbconvert with book.tplx template | Transforms Jupyter notebook to LaTeX with book formatting |
| 2. Post-process LaTeX | to_pdf.py | Makes specific adjustments to the LaTeX file |
| 3. Generate PDF | PDFExporter | Runs the LaTeX engine to produce the final PDF |
| 4. Rename and move | build_book script | Positions the final PDF in the repository root |

Sources: [pdf/build_book:6-10](), [pdf/to_pdf.py](), [pdf/book.tplx]()

The `book.tplx` template file is crucial for the PDF output, as it:
- Sets the document class to "book"
- Defines the title and author
- Configures chapter numbering
- Sets up the table of contents structure
- Defines how markdown cells are converted to LaTeX

### HTML Generation

The HTML generation process is more straightforward than PDF generation.

```mermaid
flowchart LR
    A["Merged Notebook"] --> B["nbconvert to HTML"]
    B --> C["HTML Output"]
    C --> D["Move to Repository Root"]
```

Sources: [pdf/html_book]()

## Build Scripts

The repository contains several build scripts for different purposes:

| Script | Platform | Purpose |
|--------|----------|---------|
| build_book | Linux/macOS | Main script to build full PDF book |
| build_book.bat | Windows | Windows version of the main build script |
| html_book | Linux/macOS | Builds HTML version of the book |
| short_build_book | Linux/macOS | Builds shortened version of the book |
| clean_book | Linux/macOS | Removes temporary build files |
| clean_book.bat | Windows | Windows version of clean script |
| update_pdf.sh | Linux/macOS | Updates the PDF on the gh-pages branch |

Sources: [pdf/build_book](), [pdf/build_book.bat](), [pdf/html_book](), [pdf/short_build_book](), [pdf/clean_book](), [pdf/clean_book.bat](), [pdf/update_pdf.sh]()

## Deployment Process

The final step in the Book Building System is deploying the generated files. The PDF is committed to both the master branch and the gh-pages branch for web access.

```mermaid
flowchart TD
    A["Generated PDF"] --> B["update_pdf.sh"]
    B --> C["Checkout gh-pages branch"]
    C --> D["Pull latest changes"]
    D --> E["Copy PDF from master"]
    E --> F["Copy README from master"]
    F --> G["Commit changes"]
    G --> H["Push to GitHub"]
    H --> I["Return to master branch"]
```

Sources: [pdf/update_pdf.sh:1-12]()

The `update_pdf.sh` script ensures that the latest version of the PDF is always available on the project's GitHub Pages site without requiring manual synchronization between branches.

## Book Structure

The structure of the book is defined in the `merge_book.py` file, which specifies the order of the notebooks to be merged:

1. Preface
2. g-h filter
3. Discrete Bayes
4. Gaussians
5. One-Dimensional Kalman Filters
6. Multivariate Gaussians
7. Multivariate Kalman Filters
8. Kalman Filter Math
9. Designing Kalman Filters
10. Nonlinear Filtering
11. Unscented Kalman Filter
12. Extended Kalman Filters
13. Particle Filters
14. Smoothing
15. Adaptive Filtering
16. Appendix A - Installation
17. Appendix B - Symbols and Notations
18. Appendix D - HInfinity Filters
19. Appendix E - Ensemble Kalman Filters

Sources: [pdf/merge_book.py:45-64]()

This structure represents the logical progression of topics in the book, starting with basic concepts and building up to more advanced filtering techniques.

---

