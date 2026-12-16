<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/arxiv-latex-cleaner · page 6 Examples · fetched 2026-11-24 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tex/main.tex](tex/main.tex)
- [tex_arXiv_true/main.tex](tex_arXiv_true/main.tex)

</details>



This page provides practical examples of how to use the arxiv-latex-cleaner tool and demonstrates the transformations it makes to LaTeX files. Through before/after comparisons, you'll see how the tool prepares your LaTeX project for arXiv submission. For installation instructions, see [Installation](#2), and for detailed usage options, see [Usage Guide](#3).

## Basic Usage Example

The simplest way to use arxiv-latex-cleaner is with a command like:

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 500
```

This command takes your LaTeX project in `/path/to/latex/` and creates a new, cleaned version in `/path/to/latex_arXiv/`.

Alternatively, you can use a configuration file:

```bash
arxiv_latex_cleaner /path/to/latex --config cleaner_config.yaml
```

Sources: [README.md:8-18]()

## Transformation Examples

Let's examine specific transformations with before/after examples.

### Comment Removal

Comments in LaTeX are visible when uploaded to arXiv, so the tool removes them.

**Before:**
```tex
Text
% Whole line comment

Text% Inline comment
\begin{comment}
This is an environment comment.
\end{comment}
```

**After:**
```tex
Text

Text%


```

Sources: [tex/main.tex:2-8](), [tex_arXiv_true/main.tex:2-6]()

### Command Deletion

Custom commands like `\todo{}` can be removed with the `--commands_to_delete` option:

**Before:**
```tex
This line should\mytodo{Do this later} not be separated
\mytodo{This is a todo command with a nested \textit{command}.
Please remember that up to \texttt{2 levels} of \textit{nesting} are supported.}
from this one.
```

**After:**
```tex
This line should not be separated
%
from this one.
```

Sources: [tex/main.tex:29-32](), [tex_arXiv_true/main.tex:18-20]()

### Command-Only Deletion

Commands that format text can be removed while keeping their content using `--commands_only_to_delete`:

**Before:**
```tex
\newcommand{\red}[1]{{\color{red} #1}}
hello test \red{hello
test \red{hello}}
test
```

**After:**
```tex
\newcommand{\red}[1]{{\color{red} #1}}
hello test hello
test hello
test
```

Sources: [tex/main.tex:65-68](), [tex_arXiv_true/main.tex:35-38]()

### Environment Deletion

Custom environments can be removed with `--environments_to_delete`:

**Before:**
```tex
\begin{mynote}
  This is a custom environment that could be excluded.
\end{mynote}
```

**After:**
The environment is completely removed.

Sources: [tex/main.tex:34-36]()

### Conditional Simplification

TeX conditional constructs are simplified:

**Before:**
```tex
\iffalse I shall be gone (iffalse block)!\else Expect me (else block of iffalse)!\fi

\iftrue Expect me (iftrue block)!\else I shall be gone (else block of iftrue)!\fi
```

**After:**
```tex
Expect me (else block of iffalse)!
Expect me (iftrue block)!
```

Sources: [tex/main.tex:57-59](), [tex_arXiv_true/main.tex:32-33]()

## Cleaning Process Overview

The following diagram illustrates the overall cleaning process:

```mermaid
flowchart TD
    subgraph "Input"
        A["Input LaTeX Project"]
        B["Original .tex Files"]
        C["Original Images"]
        D["Original PDFs"]
    end
    
    subgraph "run_arxiv_cleaner()"
        E["Text Processing"]
        F["Image Processing"]
        G["File Management"]
    end
    
    subgraph "Text Processing"
        E1["Remove Comments"]
        E2["Remove Commands"]
        E3["Remove Environments"]
        E4["Simplify Conditionals"]
        E5["Replace Patterns"]
    end
    
    subgraph "Image Processing"
        F1["Resize Images (--im_size)"]
        F2["Compress PDFs (--compress_pdf)"]
    end
    
    subgraph "File Management"
        G1["Copy Referenced Files"]
        G2["Skip Unused Files"]
    end
    
    subgraph "Output"
        H["Cleaned LaTeX Project"]
        I["Cleaned .tex Files"]
        J["Processed Images"]
        K["Processed PDFs"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    E --> E1
    E --> E2
    E --> E3
    E --> E4
    E --> E5
    
    C --> F
    D --> F
    F --> F1
    F --> F2
    
    E --> G
    F --> G
    G --> G1
    G --> G2
    
    G --> H
    G1 --> I
    G1 --> J
    G1 --> K
    G2 --> H
```

Sources: [README.md:49-76]()

## Advanced Examples

### TikZ Picture Handling

The tool can replace TikZ pictures with pre-compiled PDFs, which helps conceal your TikZ source code and may reduce file size:

**Before:**
```tex
\tikzsetnextfilename{test1}
\begin{tikzpicture}
    \node (test) at (0,0) {Test1};
\end{tikzpicture}
```

**After:**
```tex
\includegraphics{ext_tikz/test1.pdf}
```

Sources: [tex/main.tex:77-80](), [tex_arXiv_true/main.tex:43](), [README.md:77-94]()

### TikZ Replacement Process

```mermaid
sequenceDiagram
    participant "Original .tex" as tex
    participant "run_arxiv_cleaner()" as cleaner
    participant "TikZ Processor" as tikz
    participant "External PDFs" as pdfs
    participant "Cleaned .tex" as clean
    
    tex->>cleaner: Process file
    cleaner->>tikz: Find TikZ environments
    tikz->>tex: Locate "\tikzsetnextfilename{name}"
    tikz->>pdfs: Check if "name.pdf" exists in external folder
    pdfs-->>tikz: Confirm PDF exists
    tikz->>clean: Replace with "\includegraphics{path/to/name.pdf}"
    
    Note over tex,clean: Only replaces TikZ environments with matching external PDFs
```

Sources: [README.md:77-94]()

### Custom Pattern Replacements

You can define custom regex replacements in a configuration file to transform complex LaTeX commands into simpler ones:

**Example configuration:**
```yaml
replacements:
- {
    "pattern": '(?:\\figcomp{\s*)(?P<first>.*?)\s*}\s*{\s*(?P<second>.*?)\s*}\s*{\s*(?P<third>.*?)\s*}',
    "insertion": '\parbox[c]{{ {second} \linewidth}} {{ \includegraphics[width= {third} \linewidth]{{figures/{first} }} }}',
    "description": "Replace figcomp"
}
```

**Before:**
```tex
\figcomp{image.png}{0.5}{0.8}
```

**After:**
```tex
\parbox[c]{ 0.5 \linewidth} { \includegraphics[width= 0.8 \linewidth]{figures/image.png } }
```

Sources: [README.md:95-118]()

### Custom Replacement Process

```mermaid
flowchart TD
    A["Original .tex Files"] --> B["run_arxiv_cleaner()"]
    B --> C["load_pattern_replacements()"]
    
    C --> D["Parse YAML Configuration"]
    D --> E["Extract Pattern, Insertion, Description"]
    
    E --> F["clean_latex_file()"]
    F --> G["Apply Pattern Replacements"]
    
    G --> H1["Find Pattern Matches"]
    H1 --> H2["Extract Named Groups"]
    H2 --> H3["Format Insertion Template"]
    H3 --> H4["Replace Match with Formatted Insertion"]
    
    H4 --> I["Cleaned .tex Files"]
    
    Note over G,I: "Replacements happen before \includegraphics processing"
```

Sources: [README.md:95-118]()

## Image Handling Examples

### Image Resizing

The tool can resize images to reduce the overall size of your submission, which is important given arXiv's 50MB limit:

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 500
```

This resizes all images to a maximum dimension of 500 pixels.

### Image Allowlist

You can specify certain images to use different resolutions:

```bash
arxiv_latex_cleaner /path/to/latex --resize_images --im_size 500 --images_allowlist='{"images/im.png":2000}'
```

This resizes all images to 500 pixels except for `images/im.png`, which will be resized to 2000 pixels.

Sources: [README.md:62-75](), [README.md:10-12]()

## Combined Configuration Example

For complex projects, you can use a configuration file with multiple settings:

**cleaner_config.yaml:**
```yaml
resize_images: true
im_size: 500
compress_pdf: true
pdf_im_resolution: 150
images_allowlist: {"figures/important_plot.png": 1200, "figures/diagram.pdf": 300}
commands_to_delete: [todo, fixme]
environments_to_delete: [comment, draft]
use_external_tikz: "tikz_figures"
```

Then run:
```bash
arxiv_latex_cleaner /path/to/latex --config cleaner_config.yaml
```

This combines multiple cleaning operations in a single command.

Sources: [README.md:14-17](), [README.md:119-215]()

## File Selection Logic

The tool intelligently determines which files to include in the output:

```mermaid
flowchart TD
    A["Identify Root .tex File"] --> B["Parse File for References"]
    B --> C["Find \\input, \\include, \\includegraphics"]
    C --> D{"Is File Referenced?"}
    D -- "Yes" --> E["Copy to Output"]
    D -- "No" --> F["Skip File"]
    
    E --> G["Parse Referenced File"]
    G --> C
    
    H["Image Files"] --> I{"Referenced by \\includegraphics?"}
    I -- "Yes" --> J{"Resize/Compress Needed?"}
    J -- "Yes" --> K["Process Image"]
    J -- "No" --> L["Copy Original"]
    I -- "No" --> M["Skip Image"]
    
    K --> N["Output Directory"]
    L --> N
```

Sources: [README.md:65-69]()

This comprehensive set of examples demonstrates how arxiv-latex-cleaner transforms your LaTeX project to make it ready for arXiv submission.

---

