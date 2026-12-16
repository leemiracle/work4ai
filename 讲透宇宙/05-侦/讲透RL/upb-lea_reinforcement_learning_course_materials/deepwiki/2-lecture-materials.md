<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/reinforcement_learning_course_materials · page 2 Lecture Materials · fetched 2026-12-07 -->

# Lecture Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lecture/main.tex](lecture/main.tex)
- [paper/paper.bib](paper/paper.bib)
- [paper/paper.md](paper/paper.md)

</details>



This page describes the LaTeX-based lecture slide system: the 14 topic areas covered, the modular file organization, the custom document class, and how the compiled output is distributed. For information about the automated build pipeline that compiles these sources into a PDF and publishes it, see [Lecture Slide Build System](#2.1). For the exercise materials that pair with each lecture, see [Exercises](#3).

---

## Overview

The course delivers 14 lectures as a single compiled Beamer presentation. All source files live under the `lecture/` directory. The entry point is `lecture/main.tex`, which pulls in individual per-lecture `.tex` files and two interstitial summary files. The compiled output (`lecture.pdf`) is published via GitHub Pages.

The slides follow Sutton & Barto's *Reinforcement Learning: An Introduction* and take structural inspiration from David Silver's UCL lecture series.

Sources: [lecture/main.tex:1-62](), [paper/paper.md:62-70]()

---

## File Structure

**Diagram: lecture/ directory structure and file relationships**

```mermaid
graph TD
    main["lecture/main.tex"]
    class_["course_template/lectureClass"]
    L01["lecture/tex/Lecture01.tex"]
    L02["lecture/tex/Lecture02.tex"]
    L03["lecture/tex/Lecture03.tex"]
    L04["lecture/tex/Lecture04.tex"]
    L05["lecture/tex/Lecture05.tex"]
    L06["lecture/tex/Lecture06.tex"]
    L07["lecture/tex/Lecture07.tex"]
    S1["lecture/tex/Summary_Part_One.tex"]
    L08["lecture/tex/Lecture08.tex"]
    L09["lecture/tex/Lecture09.tex"]
    L10["lecture/tex/Lecture10.tex"]
    L11["lecture/tex/Lecture11.tex"]
    L12["lecture/tex/Lecture12.tex"]
    L13["lecture/tex/Lecture13.tex"]
    L14["lecture/tex/Lecture14.tex"]
    S2["lecture/tex/Summary_Part_Two.tex"]

    main -->|"\\documentclass"| class_
    main -->|"\\include"| L01
    main -->|"\\include"| L02
    main -->|"\\include"| L03
    main -->|"\\include"| L04
    main -->|"\\include"| L05
    main -->|"\\include"| L06
    main -->|"\\include"| L07
    main -->|"\\include"| S1
    main -->|"\\include"| L08
    main -->|"\\include"| L09
    main -->|"\\include"| L10
    main -->|"\\include"| L11
    main -->|"\\include"| L12
    main -->|"\\include"| L13
    main -->|"\\include"| L14
    main -->|"\\include"| S2
```

Sources: [lecture/main.tex:1-62]()

---

## Document Class

`main.tex` declares:

```latex
\documentclass[CC-BY-NC-SA, unipaderborn]{../course_template/lectureClass}
```

| Element | Value |
|---|---|
| Document class | `lectureClass` (relative path: `../course_template/lectureClass`) |
| License option | `CC-BY-NC-SA` |
| Branding option | `unipaderborn` |
| Title | `Reinforcement learning` |
| Author | `Oliver Wallscheid` |

The class file resides in a `course_template/` sibling directory, keeping it reusable across other course materials independently of the `lecture/` tree.

A custom shorthand command is defined in `main.tex` for attributing figures sourced from David Silver's lecture series:

```latex
\newcommand{\SilverLectureSource}{...}
```

This command is referenced inline wherever a slide reproduces or adapts a Silver-sourced figure.

Sources: [lecture/main.tex:1-11]()

---

## Lecture Content

The 14 lectures are divided into two parts, with a summary slide set inserted between them.

**Diagram: Three-phase curriculum progression (file names mapped to topics)**

```mermaid
flowchart LR
    subgraph "Part One: Tabular Methods"
        L01["Lecture01\nIntroduction to RL"]
        L02["Lecture02\nMarkov Decision Processes"]
        L03["Lecture03\nDynamic Programming"]
        L04["Lecture04\nMonte Carlo Methods"]
        L05["Lecture05\nTemporal-Difference Learning"]
        L06["Lecture06\nMulti-Step Bootstrapping"]
        L07["Lecture07\nPlanning and Learning\nwith Tabular Methods"]
        S1["Summary_Part_One"]
    end
    subgraph "Part Two: Function Approximation and Deep RL"
        L08["Lecture08\nFunction Approximation\nwith Supervised Learning"]
        L09["Lecture09\nOn-Policy Prediction\nwith Function Approximation"]
        L10["Lecture10\nValue-Based Control\nwith Function Approximation"]
        L11["Lecture11\nStochastic Policy\nGradient Methods"]
        L12["Lecture12\nDeterministic Policy\nGradient Methods"]
        L13["Lecture13\nFurther Contemporary\nRL Algorithms (TRPO, PPO)"]
        L14["Lecture14\nOutlook and\nResearch Insights"]
        S2["Summary_Part_Two"]
    end

    L01 --> L02 --> L03 --> L04 --> L05 --> L06 --> L07 --> S1
    S1 --> L08 --> L09 --> L10 --> L11 --> L12 --> L13 --> L14 --> S2
```

Sources: [lecture/main.tex:44-60](), [paper/paper.md:95-113]()

### Lecture Index

| File | Lecture | Topic |
|---|---|---|
| `tex/Lecture01.tex` | 01 | Introduction to Reinforcement Learning |
| `tex/Lecture02.tex` | 02 | Markov Decision Processes |
| `tex/Lecture03.tex` | 03 | Dynamic Programming |
| `tex/Lecture04.tex` | 04 | Monte Carlo Methods |
| `tex/Lecture05.tex` | 05 | Temporal-Difference Learning |
| `tex/Lecture06.tex` | 06 | Multi-Step Bootstrapping |
| `tex/Lecture07.tex` | 07 | Planning and Learning with Tabular Methods |
| `tex/Summary_Part_One.tex` | — | Summary: Part One |
| `tex/Lecture08.tex` | 08 | Function Approximation with Supervised Learning |
| `tex/Lecture09.tex` | 09 | On-Policy Prediction with Function Approximation |
| `tex/Lecture10.tex` | 10 | Value-Based Control with Function Approximation |
| `tex/Lecture11.tex` | 11 | Stochastic Policy Gradient Methods |
| `tex/Lecture12.tex` | 12 | Deterministic Policy Gradient Methods |
| `tex/Lecture13.tex` | 13 | Further Contemporary RL Algorithms (TRPO, PPO) |
| `tex/Lecture14.tex` | 14 | Outlook and Research Insights |
| `tex/Summary_Part_Two.tex` | — | Summary: Part Two |

Sources: [lecture/main.tex:44-60](), [paper/paper.md:95-113]()

---

## Selective Compilation

`main.tex` includes a commented-out `\includeonly` directive [lecture/main.tex:15]():

```latex
%\includeonly{tex/Lecture02}
```

Uncommenting this line and substituting a target file name causes `pdflatex` to compile only that lecture while preserving correct cross-references and page numbers from the full document. This is useful when iterating on a single lecture without waiting for a full 14-lecture build.

Sources: [lecture/main.tex:14-16]()

---

## Lecture–Exercise Pairing

Each lecture number maps directly to the same-numbered exercise. Lectures 01–07 (tabular methods) correspond to Exercises 01–07; Lectures 08–14 (function approximation and deep RL) correspond to Exercises 08–12/13. The lecture can be studied independently of the exercises.

For the complete exercise structure and Jupyter notebook format, see [Exercises](#3).

Sources: [paper/paper.md:132-134]()

---

## Output and Distribution

The full deck is compiled into a single `lecture.pdf`. This artifact is published to GitHub Pages so that students and self-learners can access it without a local LaTeX toolchain. The build and deployment mechanics—including the `build.py` script, double `pdflatex` pass, auxiliary file cleanup, and the GitHub Actions workflow—are described in [Lecture Slide Build System](#2.1).

Sources: [paper/paper.md:134-135](), [lecture/main.tex:1-62]()

---

