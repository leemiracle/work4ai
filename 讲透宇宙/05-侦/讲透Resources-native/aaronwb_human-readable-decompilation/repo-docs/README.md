# Human-Readable Decompilation

[![Status](https://img.shields.io/badge/status-active%20development-orange)](https://shields.io/)

A static analysis tool designed to refactor decompiled C code (specifically from Ghidra) into a format that is readable and logically structured. It parses decompiled binaries to find consistent messy patterns and rewrites it to match more human like coding standards.

## The Problem
Decompilers prioritize functional correctness over readability, often resulting in:
* Deeply nested `if/else` structures.
* Convoluted logic for simple state checks.
* Redundant or unreachable code artifacts.
* Complex compound conditions that are hard to parse mentally.

## The Solution
This tool parses decompiled C output and applies AST-level transformations to restore "human" logic to the code.

### Key Transformations
* **Switch Recovery:** Converts linear `if-else` chains checking a single variable into clean `switch` statements.
* **Guard Clauses:** Inverts deeply nested `if` logic to return early, reducing indentation levels.
* **Control Flow Flattening:** Collapses `else { if ... }` chains (`FLATTEN_ELSE_IF`) and removes redundant `else` blocks after jumps (`REDUNDANT_ELSE`).
* **Side Effect Extraction:** Pulls assignment expressions out of `if` conditions (e.g., `if ((x = y) > 0)` becomes `x = y; if (x > 0)`).
* **Logic Simplification:**
    * Merges split equality checks.
    * Inlines boolean assignments.
    * Normalizes comparison operators.
    * Splits overly complex combined guards.
* **Inlining:** Inlines small function calls and boolean assignments where appropriate for clarity.

---

## Core Principles
1.  **Structural Simplicity:** Reduce nesting levels and visual complexity.
2.  **Logical Clarity:** Eliminate redundant conditions and inverted logic.
3.  **Intent Preservation:** Ensure transformations strictly maintain the original execution flow.

## Installation

### Prerequisites
* **Java Runtime Environment (JRE)** (Required for ANTLR)
* **Ghidra** (v11.4.2+)
* **Python 3.x**

### Setup
1.  **Install Python Dependencies:**
    ```bash
    pip install antlr4-python3-runtime antlr4-tools
    ```

2.  **Generate Parser Files:**
    Build the Python parser from the grammar file:
    ```bash
    antlr4 -Dlanguage=Python3 src/parser/grammar/C.g4 -o src/parser/grammar
    ```

## Usage

The project includes a comprehensive GUI that manages the entire workflow, from running Ghidra's headless analyzer to applying readability transformations.

### 1. Launch the Analyzer
Run the included GUI script:
```bash
python -m src.decompiler.main_decom
```

### 2. Configure Paths
* **Ghidra Directory:** Point this to your local Ghidra installation folder (the directory containing `support/analyzeHeadless`).
* **Binary File/Dir:** Select the target binary you wish to decompile, or a folder containing binaries.
    * *Note:* You can also select an existing `.c` file if you only want to run transformations.

### 3. Select Action
The GUI provides two modes of operation:

#### A. Decompile & Transform
**Best for:** Raw binaries.
1.  Runs Ghidra in headless mode to decompile the binary.
2.  Automatically saves the raw C output to `output/decompiled/`.
3.  Parses the C code and applies all readability transformations.
4.  Saves the clean result to `output/transformed/`.

#### B. Transform Only (Skip Ghidra)
**Best for:** Existing C files or previously decompiled code.
1.  Skips the Ghidra analysis step.
2.  Takes the file specified in "Binary File/Dir" and treats it as the source.
3.  Applies transformations and saves the result to `output/transformed/`.

### Output
All results are automatically organized in the project root:
* `output/decompiled/`: Contains the raw output from Ghidra.
* `output/transformed/`: Contains the final, human-readable C code.

## CLI Usage (Parser Only)
For users who prefer the command line or want to integrate the parser into other scripts, you can run the transformation engine directly on any C file.

```bash
python -m src.parser.main <input_file.c> [output_directory]
```

* **`<input_file.c>`**: Path to the raw C file you want to transform.
* **`[output_directory]`**: (Optional) Destination directory for the transformed file. If omitted, the output is saved to the same directory as the input file.

**Example:**
```bash
python -m src.parser.main ./Kaprica_Go_decompiled.c
```

## Roadmap
* [x] Basic AST parsing with ANTLR.
* [x] Selection statement analysis (`if`, `switch`).
* [x] Implementation of selection statement transformations.
* [x] Integrated GUI for Decompilation + Transformation pipeline.
* [ ] Furthern Expansion of Transformations, such as iteration statements and the like.