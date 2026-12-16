<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/reinforcement_learning_course_materials · page 4 Infrastructure and Development · fetched 2026-12-07 -->

# Infrastructure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/buildPDFs.yml](.github/workflows/buildPDFs.yml)
- [.gitignore](.gitignore)
- [lecture/README.md](lecture/README.md)
- [lecture/build.py](lecture/build.py)
- [requirements.txt](requirements.txt)

</details>



This page covers the operational tooling that supports the repository: the Python dependency specification, the LaTeX build script, the GitHub Actions CI/CD pipeline, and the `.gitignore` configuration. It serves as an entry point to the two subsystems described in detail on child pages.

- For the full breakdown of each Python package and its role in the exercises, see [Python Dependencies](#4.1).
- For the full GitHub Actions workflow, artifact upload, and GitHub Pages deployment process, see [CI/CD Pipeline and Deployment](#4.2).
- For the lecture slide content and LaTeX source structure, see [Lecture Materials](#2).

---

## Repository Tooling Overview

The repository has three distinct support layers:

| Layer | Artifact / File | Purpose |
|---|---|---|
| Dependency management | `requirements.txt` | Pin all Python library versions |
| Build automation | `lecture/build.py` | Compile LaTeX slides to PDF |
| CI/CD | `.github/workflows/buildPDFs.yml` | Automate build and publish on push |
| Version control | `.gitignore` | Exclude generated files from Git |

**Repository tooling flow diagram:**

```mermaid
flowchart TD
    dev["Developer pushes .tex changes"]
    gha["GitHub Actions: buildPDFs.yml"]
    build["lecture/build.py"]
    tex["pdflatex (TeXLive full)"]
    pdf["lecture/built/lecture.pdf"]
    pages["GitHub Pages"]
    reqs["requirements.txt"]
    nb["Jupyter Notebooks (exercises)"]

    dev -->|"triggers"| gha
    gha -->|"runs"| build
    build -->|"calls"| tex
    tex -->|"outputs"| pdf
    pdf -->|"uploaded via upload-pages-artifact"| pages
    reqs -->|"installed by learner"| nb
```

Sources: [.github/workflows/buildPDFs.yml:1-52](), [lecture/build.py:1-40](), [requirements.txt:1-14]()

---

## Python Dependencies

All Python packages are pinned in `requirements.txt` with exact version numbers. This guarantees that exercises run identically across different machines.

```
numpy==2.1.0
matplotlib==3.10.1
scipy==1.15.2
pandas==2.2.3
openpyxl==3.1.5
seaborn==0.13.2
tqdm==4.67.1
jupyter==1.1.1
gymnasium==1.1.1
pygame==2.6.1
scikit-learn==1.6.1
torch==2.6.0
stable-baselines3 == 2.6.0
Box2D==2.3.10
```

**Package role diagram:**

```mermaid
flowchart LR
    reqs["requirements.txt"]

    subgraph RL_Environments["RL Environments"]
        gymnasium["gymnasium==1.1.1"]
        Box2D["Box2D==2.3.10"]
        pygame["pygame==2.6.1"]
    end

    subgraph Deep_RL["Deep RL / Reference"]
        torch["torch==2.6.0"]
        sb3["stable-baselines3==2.6.0"]
    end

    subgraph Supervised_Learning["Supervised Learning"]
        sklearn["scikit-learn==1.6.1"]
        pandas["pandas==2.2.3"]
        openpyxl["openpyxl==3.1.5"]
    end

    subgraph Numerical["Numerical / Visualisation"]
        numpy["numpy==2.1.0"]
        matplotlib["matplotlib==3.10.1"]
        scipy["scipy==1.15.2"]
        seaborn["seaborn==0.13.2"]
        tqdm["tqdm==4.67.1"]
    end

    subgraph Notebook["Notebook Runtime"]
        jupyter["jupyter==1.1.1"]
    end

    reqs --> RL_Environments
    reqs --> Deep_RL
    reqs --> Supervised_Learning
    reqs --> Numerical
    reqs --> Notebook
```

Sources: [requirements.txt:1-14]()

Notable dependency relationships:
- `stable-baselines3` depends on both `torch` and `gymnasium` at matching versions.
- `Box2D` and `pygame` are required by `gymnasium` environments that use physics rendering (e.g., `LunarLander-v3`).
- `openpyxl` is a backend for `pandas` Excel I/O, used in the electric motor dataset exercise.

For the per-package narrative, see [Python Dependencies](#4.1).

---

## LaTeX Build Script

`lecture/build.py` automates the PDF compilation steps that would otherwise require manual intervention.

**Steps performed by `build.py`:**

```mermaid
flowchart TD
    start["Start: cd lecture/"]
    mkdir["os.makedirs('built', exist_ok=True)"]
    patch1["fileinput: comment out includeonly lines in main.tex"]
    patch2["fileinput: add 'handout' option to beamer documentclass"]
    pass1["call pdflatex -interaction=nonstopmode main.tex (pass 1)"]
    pass2["call pdflatex -interaction=nonstopmode main.tex (pass 2)"]
    clean["clear_tex_binaries(): remove main.* except .tex and .pdf"]
    move["os.replace('main.pdf', 'built/lecture.pdf')"]

    start --> mkdir --> patch1 --> patch2 --> pass1 --> pass2 --> clean --> move
```

Sources: [lecture/build.py:1-40]()

Key implementation details:

| Function / Line | Action |
|---|---|
| `clear_tex_binaries()` [lecture/build.py:10-15]() | Removes all `main.*` files except `.tex` and `.pdf` |
| `fileinput.input('main.tex', inplace=True)` [lecture/build.py:20-32]() | Patches `main.tex` in-place: comments out `includeonly`, injects `handout` into the `beamer` document class |
| Two `call(call_pdflatex_l)` calls [lecture/build.py:34-35]() | Runs `pdflatex` twice to resolve cross-references |
| `os.replace(...)` [lecture/build.py:40]() | Moves `main.pdf` to `lecture/built/lecture.pdf` |

The `handout` injection [lecture/build.py:27-28]() strips animation overlays from the Beamer slides, producing a clean printable PDF.

---

## CI/CD Pipeline

The workflow file `.github/workflows/buildPDFs.yml` defines two sequential jobs.

**Job dependency diagram:**

```mermaid
flowchart TD
    trigger["on: push paths '**.tex' OR workflow_dispatch"]
    
    subgraph build_latex["Job: build_latex (ubuntu-latest)"]
        checkout["actions/checkout@v4"]
        submod["git submodule init && git submodule update"]
        copy_cls["cp ../course_template/lectureClass.cls ./"]
        texlive["xu-cheng/texlive-action@v2 (scheme: full)"]
        run_build["python3 build.py"]
        upload["actions/upload-pages-artifact@v3 path: lecture/built/"]
    end

    subgraph deploy["Job: deploy (ubuntu-latest, needs: build_latex)"]
        perm["permissions: pages write, id-token write"]
        deploy_step["actions/deploy-pages@v4"]
    end

    trigger --> build_latex
    checkout --> submod --> copy_cls --> texlive --> run_build --> upload
    build_latex --> deploy
    deploy_step
```

Sources: [.github/workflows/buildPDFs.yml:1-52]()

**Trigger conditions:**

| Trigger | Condition |
|---|---|
| `push` | Any `.tex` file anywhere in the repository (`**.tex`) |
| `workflow_dispatch` | Manual trigger from the GitHub Actions UI |

**Job summary:**

| Job | Runner | Key steps |
|---|---|---|
| `build_latex` | `ubuntu-latest` | Checkout → submodule init → copy `lectureClass.cls` → compile with full TeXLive → upload artifact |
| `deploy` | `ubuntu-latest` | Consume artifact → deploy to `github-pages` environment |

The `lectureClass.cls` file lives in the `course_template` submodule and must be copied into `lecture/` before `build.py` runs [.github/workflows/buildPDFs.yml:22-25]().

For a full narrative of these steps, see [CI/CD Pipeline and Deployment](#4.2).

---

## Version Control Configuration

`.gitignore` is organized into three groups of exclusion patterns.

**Python / notebook exclusions:**

| Pattern | What it excludes |
|---|---|
| `*.pyc` | Python bytecode files |
| `.idea/` | PyCharm project metadata |
| `.ipynb_checkpoints/` | Jupyter autosave checkpoints |
| `**/__pycache__/` | Python package cache directories |

**LaTeX auxiliary exclusions:**

Common intermediate files produced during `pdflatex` compilation — `.aux`, `.log`, `.toc`, `.nav`, `.snm`, `.synctex.gz`, `.bbl`, `.blg`, `.out`, `.fls`, `.fdb_latexmk`, and others — are excluded to keep the repository clean.

A notable pair of rules manages PDF files for the lecture directory [.gitignore:24-25]():

```
lecture/*.pdf
!lecture/built/*.pdf
```

This excludes all PDFs inside `lecture/` but re-includes anything under `lecture/built/`, which is where `build.py` writes the final `lecture.pdf`. This means the built artifact can be committed and served via GitHub Pages without tracking intermediate PDFs.

**Other exclusions:**

| Pattern | What it excludes |
|---|---|
| `**/fig/**/*-eps-converted-to.pdf` | Auto-converted EPS figure PDFs |
| `*.db` | Miscellaneous database files |
| `!.gitkeep` | Keeps empty placeholder files tracked |

Sources: [.gitignore:1-42]()

---

