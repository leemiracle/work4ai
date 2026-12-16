<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-course · page 5 Exercise System · fetched 2026-11-19 -->

# Exercise System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [exercises/es/exc_01_09.py](exercises/es/exc_01_09.py)
- [exercises/es/exc_01_11.py](exercises/es/exc_01_11.py)
- [exercises/es/exc_01_12_01.py](exercises/es/exc_01_12_01.py)
- [exercises/es/exc_01_12_02.py](exercises/es/exc_01_12_02.py)
- [exercises/es/exc_01_12_03.py](exercises/es/exc_01_12_03.py)
- [exercises/es/solution_01_09.py](exercises/es/solution_01_09.py)
- [exercises/es/solution_01_11.py](exercises/es/solution_01_11.py)
- [exercises/es/solution_01_12_01.py](exercises/es/solution_01_12_01.py)
- [exercises/es/solution_01_12_02.py](exercises/es/solution_01_12_02.py)
- [exercises/es/solution_01_12_03.py](exercises/es/solution_01_12_03.py)
- [exercises/es/test_01_09.py](exercises/es/test_01_09.py)
- [exercises/es/test_01_11.py](exercises/es/test_01_11.py)
- [exercises/es/test_general.py](exercises/es/test_general.py)
- [exercises/fr/exc_01_09.py](exercises/fr/exc_01_09.py)
- [exercises/fr/exc_01_11.py](exercises/fr/exc_01_11.py)
- [exercises/fr/solution_01_09.py](exercises/fr/solution_01_09.py)
- [exercises/fr/solution_01_11.py](exercises/fr/solution_01_11.py)
- [exercises/fr/test_01_09.py](exercises/fr/test_01_09.py)
- [exercises/fr/test_01_11.py](exercises/fr/test_01_11.py)
- [exercises/fr/test_general.py](exercises/fr/test_general.py)
- [meta.json](meta.json)
- [netlify.toml](netlify.toml)
- [static/social.jpg](static/social.jpg)

</details>



This document explains the Exercise System used by the spaCy course platform, which enables interactive code exercises where learners write, run, and validate Python code directly in the browser. The system consists of structured exercise, solution, and test files, processed through a templating mechanism and executed within a Jupyter environment.

## File Organization

Exercise files are organized by language in the `/exercises` directory:

```mermaid
flowchart TD
    Root["exercises/"] --> Languages["Language Directories"]
    Languages --> EN["en/"]
    Languages --> ES["es/"]
    Languages --> FR["fr/"]
    Languages --> Other["de/, ja/, zh/, pt/"]
    
    EN --> ExcFiles["exc_XX_YY_ZZ.py"]
    EN --> SolFiles["solution_XX_YY_ZZ.py"]
    EN --> TestFiles["test_XX_YY_ZZ.py"]
    
    TestFiles --> TestFunction["test() function"]
    TestFunction --> WasabiMsgs["__msg__ messages"]
```

Each exercise consists of three files with matching identifiers:

| File Type | Naming Pattern | Purpose |
|-----------|----------------|---------|
| Exercise | `exc_XX_YY_ZZ.py` | Contains code with `____` placeholders for users to complete |
| Solution | `solution_XX_YY_ZZ.py` | Contains the complete solution code |
| Test | `test_XX_YY_ZZ.py` | Contains a `test()` function with assertions to validate solutions |

Sources: [exercises/es/exc_01_09.py](), [exercises/es/solution_01_09.py](), [exercises/es/test_01_09.py]()

## Code Execution Flow

When a user submits their code solution, the system processes it as follows:

```mermaid
sequenceDiagram
    participant User
    participant CodeBlock as "CodeBlock Component"
    participant Template as "testTemplate (meta.json)"
    participant Juniper as "Juniper.js"
    participant Binder as "Binder Service"
    participant Jupyter as "Jupyter Kernel"
    
    User->>CodeBlock: Submits solution code
    CodeBlock->>Template: Passes user code
    Template->>Template: Combines user code with test
    Note over Template: Replaces ${solution} and ${test}
    Template->>Juniper: Sends combined code
    Juniper->>Binder: Sends to execution environment
    Binder->>Jupyter: Executes Python code
    
    Jupyter-->>Binder: Returns execution result
    Binder-->>Juniper: Returns result
    Juniper-->>CodeBlock: Returns success/error message
    CodeBlock-->>User: Displays feedback
```

The `testTemplate` in `meta.json` defines how user code is combined with test code:

```python
testTemplate = """
from wasabi import msg
import warnings
from black import format_str, FileMode

warnings.filterwarnings('ignore', message=r'\\[W033\\]', category=UserWarning)
file_mode = FileMode()

def blacken(code):
    try:
        return format_str(code, mode=file_mode)
    except:
        return code

__msg__ = msg
__solution__ = blacken(\"\"\"${solution}\"\"\")

${solution}

${test}

try:
    test()
except AssertionError as e:
    __msg__.fail(e)
"""
```

Sources: [meta.json:6-16]()

## Test Validation System

Tests use assertions to validate user solutions and provide feedback:

```mermaid
flowchart TD
    Test["test() function"] --> SolutionCheck["Check __solution__ string content"]
    Test --> ObjectCheck["Check objects created by code"]
    Test --> SuccessMsg["Show success message"]
    Test --> FailMsg["Show error message"]
    
    SolutionCheck --> Assertions["assert statements"]
    ObjectCheck --> Assertions
    
    Assertions --"Pass"--> SuccessMsg
    Assertions --"Fail"--> FailMsg
    
    SuccessMsg --> WasabiGood["__msg__.good(...)"]
    FailMsg --> WasabiFail["__msg__.fail(...)"]
```

Example test file content:

```python
def test():
    # Check if solution contains required code patterns
    assert "in doc.ents" in __solution__, "Are you iterating over the entities?"
    
    # Check object properties created by user code
    assert adidas_pro.text == "adidas pro", "Is adidas_pro covering the correct tokens?"
    
    # Success message
    __msg__.good("Perfect! In the next exercise, you'll learn about spaCy's rule-based matcher.")
```

Sources: [exercises/es/test_01_09.py:1-9](), [exercises/fr/test_01_09.py:1-9]()

## UI Components

The Exercise System uses custom React components to render exercises:

```mermaid
flowchart TD
    ChapterMD["Chapter Markdown File"] --> ExerciseComponent["<exercise> Component"]
    ExerciseComponent --> CodeBlockComponent["<codeblock> Component"]
    
    CodeBlockComponent --> JuniperEditor["Juniper Code Editor"]
    CodeBlockComponent --> HintButton["Show Hint Button"]
    CodeBlockComponent --> SolutionButton["Show Solution Button"]
    
    JuniperEditor --> BinderService["Binder Service"]
    BinderService --> JupyterKernel["Jupyter Kernel"]
    
    CodeBlockComponent --"id attribute"--> FileResolver["Resolves file paths:\nexc_${id}.py\nsolution_${id}.py\ntest_${id}.py"]
```

The `<codeblock>` component accepts these attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | string/number | Unique identifier of the code exercise (e.g., "01_09") |
| `source` | string | Optional name of the source file (defaults to `exc_${id}`) |
| `solution` | string | Optional name of the solution file (defaults to `solution_${id}`) |
| `test` | string | Optional name of the test file (defaults to `test_${id}`) |

Example usage in a chapter markdown file:

```html
<exercise id="9" title="Entity Recognition">
  <codeblock id="01_09">
    Hint: Use `doc.ents` to iterate over the entities.
  </codeblock>
</exercise>
```

Sources: [README.md:328-344]()

## Exercise Types

The course includes various types of exercises with increasing complexity:

### Basic Entity Recognition

These exercises focus on exploring document entities:

```python
# From exercises/es/exc_01_09.py
import spacy

nlp = spacy.load("es_core_news_sm")

text = (
    "Los Olímpicos de Tokio 2020 son la inspiración para la nueva "
    "colección de zapatillas adidas pro."
)

# Process the text
doc = ____

# Iterate over the entities
for ____ in ____.____:
    # Print the entity text and label
    print(____.____, ____.____)

# Get the span for "adidas pro"
adidas_pro = ____

# Print the span text
print("Entidad faltante:", adidas_pro.text)
```

Sources: [exercises/es/exc_01_09.py](), [exercises/fr/exc_01_09.py]()

### Pattern Matching

These exercises introduce spaCy's pattern matching capabilities:

```python
# From exercises/es/exc_01_11.py
import spacy

# Import the Matcher
from spacy.____ import ____

nlp = spacy.load("es_core_news_sm")
doc = nlp(
    "Los Olímpicos de Tokio 2020 son la inspiración para la nueva "
    "colección de zapatillas adidas pro."
)

# Initialize the matcher with the shared vocabulary
matcher = ____(____.____)

# Create a pattern that finds two tokens: "adidas" and "pro"
pattern = [____]

# Add the pattern to the matcher
____.____("ADIDAS_PRO_PATTERN", None, ____)

# Use the matcher on the doc
matches = ____
print("Resultados:", [doc[start:end].text for match_id, start, end in matches])
```

Sources: [exercises/es/exc_01_11.py](), [exercises/fr/exc_01_11.py]()

## Test Automation

The repository includes automated testing to ensure exercise solutions are compatible with their test files:

```bash
# Run tests with pytest
python -m pytest __tests__
```

This runs the test suite which:
1. Dynamically generates test files in the `__tests__` directory
2. Combines solution files with their corresponding test files
3. Verifies all solutions pass their respective tests

Sources: [README.md:189-201](), [Makefile:39-45]()

## Exercise Development

To create a new exercise:

1. Create the three required files:
   - Exercise file with placeholders (`____`)
   - Solution file with complete code
   - Test file with assertions

2. In the test file, create a `test()` function that:
   - Checks the solution content using `__solution__`
   - Verifies objects created by the code
   - Provides feedback via `__msg__`

3. Add the exercise to a chapter using the `<codeblock>` component:
   ```html
   <codeblock id="XX_YY_ZZ">
     Optional hint text
   </codeblock>
   ```

4. Test the exercise with the automated test system to ensure it works correctly

Sources: [README.md:157-183](), [conftest.py]()

---

