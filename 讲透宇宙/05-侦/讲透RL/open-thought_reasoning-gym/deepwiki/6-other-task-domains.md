<!-- source: DeepWiki mcp.deepwiki.com · repo open-thought/reasoning-gym · page 6 Other Task Domains · fetched 2026-12-07 -->

# Other Task Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/codeio/.gitignore](notebooks/codeio/.gitignore)
- [notebooks/codeio/PreprocessCode.ipynb](notebooks/codeio/PreprocessCode.ipynb)
- [notebooks/codeio/ReformatAndFilter.ipynb](notebooks/codeio/ReformatAndFilter.ipynb)
- [reasoning_gym/algebra/__init__.py](reasoning_gym/algebra/__init__.py)
- [reasoning_gym/algebra/complex_arithmetic.py](reasoning_gym/algebra/complex_arithmetic.py)
- [reasoning_gym/algebra/simple_equations.py](reasoning_gym/algebra/simple_equations.py)
- [reasoning_gym/arc/__init__.py](reasoning_gym/arc/__init__.py)
- [reasoning_gym/arc/arc_1d.py](reasoning_gym/arc/arc_1d.py)
- [reasoning_gym/arc/arc_1d_tasks.py](reasoning_gym/arc/arc_1d_tasks.py)
- [reasoning_gym/arc/arc_agi.py](reasoning_gym/arc/arc_agi.py)
- [reasoning_gym/code/__init__.py](reasoning_gym/code/__init__.py)
- [reasoning_gym/code/codeio.py](reasoning_gym/code/codeio.py)
- [reasoning_gym/cognition/__init__.py](reasoning_gym/cognition/__init__.py)
- [reasoning_gym/cognition/color_cube_rotation.py](reasoning_gym/cognition/color_cube_rotation.py)
- [reasoning_gym/cognition/needle_data.py](reasoning_gym/cognition/needle_data.py)
- [reasoning_gym/cognition/needle_haystack.py](reasoning_gym/cognition/needle_haystack.py)
- [reasoning_gym/cognition/number_sequences.py](reasoning_gym/cognition/number_sequences.py)
- [reasoning_gym/cognition/rectangle_count.py](reasoning_gym/cognition/rectangle_count.py)
- [reasoning_gym/data/codeio.jsonl.gz](reasoning_gym/data/codeio.jsonl.gz)
- [reasoning_gym/logic/__init__.py](reasoning_gym/logic/__init__.py)
- [reasoning_gym/logic/circuit_logic.py](reasoning_gym/logic/circuit_logic.py)
- [reasoning_gym/logic/propositional_logic.py](reasoning_gym/logic/propositional_logic.py)
- [tests/test_arc_1d.py](tests/test_arc_1d.py)
- [tests/test_arc_1d_tasks.py](tests/test_arc_1d_tasks.py)
- [tests/test_arc_agi.py](tests/test_arc_agi.py)
- [tests/test_circuit_logic.py](tests/test_circuit_logic.py)
- [tests/test_codeio.py](tests/test_codeio.py)
- [tests/test_color_cube_rotation.py](tests/test_color_cube_rotation.py)
- [tests/test_complex_arithmetic.py](tests/test_complex_arithmetic.py)
- [tests/test_needle_haystack.py](tests/test_needle_haystack.py)
- [tests/test_number_sequences.py](tests/test_number_sequences.py)
- [tests/test_propositional_logic.py](tests/test_propositional_logic.py)
- [tests/test_rectangle_count.py](tests/test_rectangle_count.py)
- [tests/test_simple_equations.py](tests/test_simple_equations.py)

</details>



This page covers the additional task domains in the Reasoning Gym repository that complement the primary domains (Algorithmic, Arithmetic, Games, and Graph tasks covered in pages [2](#2), [3](#3), [4](#4), and [5](#5)). These additional domains provide a more comprehensive set of reasoning challenges that target specific cognitive skills beyond the primary task domains.

## Overview of Additional Task Domains

The Reasoning Gym includes several specialized task domains beyond the primary ones. These additional domains include:

1. **Algebra Tasks** - Mathematical reasoning tasks focused on algebraic concepts
2. **Cognition Tasks** - Tasks that test spatial reasoning, pattern recognition, and memory
3. **Logic Tasks** - Tasks focused on formal logic and inference
4. **ARC Tasks** - Tasks based on the Abstraction and Reasoning Corpus
5. **Code Tasks** - Tasks that involve code understanding and reasoning

These domains complement the primary task types by targeting specific reasoning skills, helping to create a more comprehensive evaluation framework for language models.

```mermaid
graph TD
    subgraph "Reasoning Gym Additional Task Domains"
        AlgebraDomain["Algebra Domain"]
        CognitionDomain["Cognition Domain"]
        LogicDomain["Logic Domain"]
        ARCDomain["ARC Domain"]
        CodeDomain["Code Domain"]
    end

    AlgebraDomain --> |"Algebraic reasoning"| AlgTasks["Complex arithmetic
    Simple equations
    Polynomial operations
    Integration"]

    CognitionDomain --> |"Spatial reasoning
    Pattern recognition"| CogTasks["Color cube rotation
    Number sequences
    Rectangle counting
    Needle haystack
    Rubik's cube"]

    LogicDomain --> |"Logical inference"| LogicTasks["Propositional logic
    Knights & Knaves
    Circuit logic
    Syllogisms
    Zebra puzzles"]

    ARCDomain --> |"Abstraction and 
    pattern detection"| ARCTasks["ARC 1D
    ARC AGI
    ReARC"]

    CodeDomain --> |"Code understanding"| CodeTasks["CodeIO
    BF"]

    style AlgebraDomain fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CognitionDomain fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LogicDomain fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ARCDomain fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CodeDomain fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: 
- [reasoning_gym/algebra/__init__.py]()
- [reasoning_gym/cognition/__init__.py]()
- [reasoning_gym/logic/__init__.py]()
- [reasoning_gym/arc/__init__.py]()
- [reasoning_gym/code/__init__.py]()

## Task Domain Integration with Core System

All additional task domains implement the same core interfaces as the primary domains, integrating with the Reasoning Gym's curriculum system and factory pattern.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class AlgebraDatasets {
        ComplexArithmeticDataset
        SimpleEquationsDataset
        PolynomialDatasets
        IntegrationDatasets
    }
    
    class CognitionDatasets {
        ColorCubeRotationDataset
        NumberSequenceDataset
        RectangleCountDataset
        NeedleHaystackDataset
        RubiksCubeDataset
    }
    
    class LogicDatasets {
        PropositionalLogicDataset
        CircuitLogicDataset
        KnightsKnavesDataset
        SyllogismDataset
        ZebraDataset
    }
    
    class ARCDatasets {
        Arc1DDataset
        ArcAgiDataset
        ReArcDataset
    }
    
    class CodeDatasets {
        CodeIODataset
        BFDataset
    }
    
    ProceduralDataset <|-- AlgebraDatasets
    ProceduralDataset <|-- CognitionDatasets
    ProceduralDataset <|-- LogicDatasets
    ProceduralDataset <|-- ARCDatasets
    ProceduralDataset <|-- CodeDatasets
```

Sources:
- [reasoning_gym/algebra/complex_arithmetic.py]()
- [reasoning_gym/algebra/simple_equations.py]()
- [reasoning_gym/cognition/color_cube_rotation.py]()
- [reasoning_gym/cognition/needle_haystack.py]()
- [reasoning_gym/logic/propositional_logic.py]()
- [reasoning_gym/logic/circuit_logic.py]()
- [reasoning_gym/arc/arc_agi.py]()
- [reasoning_gym/arc/arc_1d.py]()
- [reasoning_gym/code/codeio.py]()

## Algebra Tasks

The Algebra domain focuses on mathematical reasoning tasks that specifically target algebraic concepts and manipulations.

| Task Type | Description | Key Classes |
|-----------|-------------|-------------|
| Complex Arithmetic | Operations with complex numbers (addition, subtraction, multiplication, division) | `ComplexArithmeticDataset`, `ComplexArithmeticConfig`, `ComplexArithmeticCurriculum` |
| Simple Equations | Linear equation solving with a single variable | `SimpleEquationsDataset`, `SimpleEquationsConfig`, `SimpleEquationsCurriculum` |
| Polynomial Equations | More complex equations and polynomial operations | `PolynomialEquationsDataset`, `PolynomialMultiplicationDataset` |
| Integration | Calculus tasks for integration | `SimpleIntegrationDataset`, `IntermediateIntegrationDataset` |

### Complex Arithmetic

This task challenges models to perform arithmetic operations with complex numbers. The task supports addition, subtraction, multiplication, and division of complex numbers and provides a curriculum that increases the range of numbers and complexity of operations.

```python
@dataclass
class ComplexArithmeticConfig:
    min_real: int = -10
    max_real: int = 10
    min_imag: int = -10
    max_imag: int = 10
    operations: tuple[str, ...] = ("+", "-", "*", "/")
    operations_weights: list[float] = field(default_factory=lambda: [0.4, 0.4, 0.1, 0.1])
    seed: Optional[int] = None
    size: int = 500
```

The dataset generates questions like "Add the complex numbers: (3 + 2i) + (5 - 7i)" and evaluates answers using a sophisticated parsing system that can handle various formats of complex number representation.

Sources:
- [reasoning_gym/algebra/__init__.py]()
- [reasoning_gym/algebra/complex_arithmetic.py]()
- [tests/test_complex_arithmetic.py]()

### Simple Equations

This task generates simple linear equations that models must solve for a specific variable. It supports various operators including addition, subtraction, and multiplication.

```python
@dataclass
class SimpleEquationsConfig:
    min_terms: int = 2  # Minimum number of terms in expression
    max_terms: int = 4  # Maximum number of terms
    min_value: int = 1  # Minimum value for constants
    max_value: int = 100  # Maximum value for constants
    operators: tuple = ("+", "-", "*")  # Allowed operators
    operators_weights: list[float] = field(default_factory=lambda: [0.4, 0.4, 0.2])
```

The curriculum for simple equations progressively increases the complexity by adding more terms, larger numbers, and higher weights for multiplication operations.

Sources:
- [reasoning_gym/algebra/simple_equations.py]()
- [tests/test_simple_equations.py]()

## Cognition Tasks

The Cognition domain includes tasks that test spatial reasoning, pattern recognition, and attention/memory capabilities.

| Task Type | Description | Key Classes |
|-----------|-------------|-------------|
| Color Cube Rotation | 3D visualization and tracking of a colored cube as it rotates | `ColorCubeRotationDataset`, `ColorCubeRotationConfig`, `ColorCubeRotationCurriculum` |
| Number Sequences | Pattern recognition in number sequences | `NumberSequenceDataset`, `NumberSequenceConfig`, `NumberSequenceCurriculum` |
| Rectangle Count | Visual counting of rectangles in ASCII diagrams | `RectangleCountDataset`, `RectangleCountConfig`, `RectangleCountCurriculum` |
| Needle Haystack | Information retrieval from large amounts of text | `NeedleHaystackDataset`, `NeedleHaystackConfig`, `NeedleHaystackCurriculum` |
| Rubik's Cube | Tracking state changes in a Rubik's cube | `RubiksCubeDataset`, `RubiksCubeConfig`, `RubiksCubeCurriculum` |

### Color Cube Rotation

This task challenges models to visualize and track a colored cube as it rotates in three-dimensional space. Each face of the cube has a different color, and the task requires determining what color is on a specific face after a series of rotations.

```python
class ColorCubeRotationDataset(ProceduralDataset):
    """Generates color cube rotation reasoning tasks"""
    
    def __init__(self, config: ColorCubeRotationConfig):
        super().__init__(config=config, seed=config.seed, size=config.size)
```

The rotation operations are defined as methods on the `Cube` class, such as `rotate_front_to_top()`, `rotate_right_to_top()`, etc., which modify the cube's state according to standard 3D rotation rules.

Sources:
- [reasoning_gym/cognition/color_cube_rotation.py]()
- [tests/test_color_cube_rotation.py]()

### Needle Haystack

This task tests a model's ability to locate specific information within a large amount of text. The model is presented with a series of statements and must answer a question that requires finding a specific piece of information.

```python
@dataclass
class NeedleHaystackConfig:
    """Configuration for NeedleHaystack task generation"""
    min_num_statements: int = 10
    max_num_statements: int = 100
    seed: Optional[int] = None
    size: int = 500
```

The task generates a series of triplets in the form "Name Verb Subject" (e.g., "John likes apples.") and asks questions like "Who likes apples?" The model must find the specific triplet that answers the question.

Sources:
- [reasoning_gym/cognition/needle_haystack.py]()
- [tests/test_needle_haystack.py]()
- [reasoning_gym/cognition/needle_data.py]()

## Logic Tasks

The Logic domain focuses on formal logic and inference tasks that test a model's ability to reason through logical statements and reach valid conclusions.

| Task Type | Description | Key Classes |
|-----------|-------------|-------------|
| Propositional Logic | Formal logic with operators like AND, OR, NOT, IMPLIES | `PropositionalLogicDataset`, `PropositionalLogicConfig`, `PropositionalLogicCurriculum` |
| Circuit Logic | Visual logic circuits with gates | `CircuitLogicDataset`, `CircuitLogicConfig`, `CircuitLogicCurriculum` |
| Knights & Knaves | Logic puzzles where characters either always tell truth or lie | `KnightsKnavesDataset`, `KnightsKnavesConfig`, `KnightsKnavesCurriculum` |
| Syllogisms | Classical logical deduction from premises | `SyllogismDataset`, `SyllogismConfig`, `SyllogismCurriculum` |
| Zebra Puzzles | Complex constraint satisfaction puzzles | `ZebraDataset`, `ZebraConfig`, `ZebraCurriculum` |

### Propositional Logic

This task involves formal propositional logic, where models are given a set of premises using logical operators (AND, OR, NOT, IMPLIES, IFF) and must deduce a valid conclusion.

```python
class Expression:
    """Represents a logical expression that can be evaluated"""

    def __init__(self, operator: Optional[Operator], left: Any, right: Optional[Any] = None):
        self.operator = operator
        self.left = left
        self.right = right

    def evaluate(self, assignments: dict[str, bool]) -> bool:
        """Evaluate expression with given variable assignments"""
```

The task includes a robust mechanism for validating conclusions based on truth tables and can detect if a conclusion logically follows from the premises.

Sources:
- [reasoning_gym/logic/propositional_logic.py]()
- [tests/test_propositional_logic.py]()

### Circuit Logic

This task presents models with visual representations of logic circuits and asks for the output value given specific input values. It includes various logic gates like AND, OR, NOT, XOR, and tests the model's ability to trace signal propagation through a circuit.

```python
@dataclass
class CircuitLogicConfig:
    """
    Configuration for circuit logic task generation.
    """
    min_terms: int = 3
    max_terms: int = 5
    min_inputs: int = 2
    max_inputs: int = 4
    neg_prob: float = 0.3
    allow_reuse: bool = True
    size: int = 100
    seed: Optional[int] = None
```

The circuit is displayed in ASCII art, making it accessible for text-based LLMs, and includes a legend explaining the meaning of different symbols used to represent gates.

Sources:
- [reasoning_gym/logic/circuit_logic.py]()
- [tests/test_circuit_logic.py]()

## ARC Tasks

The ARC (Abstraction and Reasoning Corpus) domain is based on the tasks developed by François Chollet to test a general form of fluid intelligence in AI systems.

| Task Type | Description | Key Classes |
|-----------|-------------|-------------|
| ARC 1D | One-dimensional version of ARC tasks | `Arc1DDataset`, `Arc1DConfig`, `Arc1DCurriculum` |
| ARC AGI | Original ARC tasks with 2D grids | `ArcAgiDataset`, `ArcAgiConfig`, `ArcAgiCurriculum` |
| ReARC | Reimplementation of ARC tasks | `ReArcDataset`, `ReArcConfig`, `ReArcCurriculum` |

### ARC 1D

This is a one-dimensional version of the ARC tasks, where models are given examples of input-output pairs that follow a rule and must infer the rule to transform a new input.

```python
class Arc1DDataset(ProceduralDataset):
    """
    Generates ARC 1D tasks by randomly selecting from available task generators

    This dataset is a procedural variant of the 1D-ARC dataset which is described in the paper:
    `LLMs and the Abstraction and Reasoning Corpus:  Successes, Failures, and the Importance
    of Object-based Representations`
    """
```

The tasks include a wide variety of one-dimensional transformations like moving elements, sorting, reflecting, and pattern recognition.

Sources:
- [reasoning_gym/arc/arc_1d.py]()
- [reasoning_gym/arc/arc_1d_tasks.py]()
- [tests/test_arc_1d.py]()
- [tests/test_arc_1d_tasks.py]()

### ARC AGI

This task implements the original 2D ARC tasks, where models must determine a transformation rule from a set of input-output grid examples and apply it to a new input.

```python
class ArcAgiDataset(ProceduralDataset):
    def __init__(self, config: ArcAgiConfig):
        super().__init__(config=config, seed=config.seed, size=config.size)
        self.board_format_opts = config.board_format_opts
        self._prompt_templates = ARC_PROMPT_TEMPLATE
```

The implementation includes support for various transformations and augmentations of the original ARC tasks, including rotations, mirrors, and color permutations to increase the diversity of challenges.

Sources:
- [reasoning_gym/arc/arc_agi.py]()
- [tests/test_arc_agi.py]()

## Code Tasks

The Code domain focuses on tasks that involve code understanding and reasoning.

| Task Type | Description | Key Classes |
|-----------|-------------|-------------|
| CodeIO | Code input/output prediction | `CodeIODataset`, `CodeIOConfig`, `CodeIOCurriculum` |
| BF | Brainfuck language interpreter | `BFDataset`, `BFConfig`, `BFCurriculum` |

### CodeIO

This task challenges models to reason about code by predicting either the output from a given input or the input that would produce a given output. It's based on the DeepSeek CodeI/O approach.

```python
class CodeIODataset(ProceduralDataset):
    """
    Exercise some caution when using this dataset, as it involves executing arbitrary code snippets.
    These code snippets are transformed by an LLM from raw code files which have been curated from high-quality sources.
    However, there is still a risk that the LLM could have introduced code with bad effects.
    """
```

The task includes real code snippets transformed by an LLM with a reference solution and tests the model's ability to trace code execution and understand programming concepts.

The dataset is created through a preprocessing step where raw code files are transformed by an LLM to generate:
1. A clean reference code with a main function
2. A natural language query
3. Input/output specifications
4. An input generator

Sources:
- [reasoning_gym/code/codeio.py]()
- [tests/test_codeio.py]()
- [notebooks/codeio/PreprocessCode.ipynb]()
- [reasoning_gym/data/codeio.jsonl.gz]()

## Summary and Task Domain Comparison

The additional task domains in Reasoning Gym provide a diverse set of challenges that target specific reasoning skills beyond the primary domains. The following table summarizes the key characteristics of each domain:

| Domain | Primary Skill | Example Tasks | Evaluation Method |
|--------|---------------|---------------|------------------|
| Algebra | Mathematical reasoning | Complex arithmetic, equation solving | Exact match or similarity scoring |
| Cognition | Spatial/pattern reasoning | Cube rotation, sequence completion | Exact match |
| Logic | Logical inference | Propositional logic, circuits | Truth table verification |
| ARC | Abstract pattern recognition | Grid transformations | Exact grid match |
| Code | Code understanding | Input/output prediction | Output similarity |

These additional domains complement the primary task domains to create a comprehensive framework for evaluating language model reasoning capabilities across a wide spectrum of skills.

## Programming Interface Consistency

All task domains in Reasoning Gym follow a consistent pattern:

1. Each task has a `Config` class that defines configuration parameters
2. Each task has a `Dataset` class that implements `ProceduralDataset`
3. Each task has a `Curriculum` class for progressive difficulty adjustment
4. Each task is registered with the factory system

This consistent interface makes it easy to integrate new task types and to use them with the evaluation framework.

```mermaid
flowchart TD
    subgraph "Task Domain Implementation Pattern"
        Config["TaskConfig
        - Configuration parameters
        - validate() method"]
        
        Dataset["TaskDataset
        - __getitem__() method
        - score_answer() method"]
        
        Curriculum["TaskCurriculum
        - Difficulty attributes
        - Level progression"]
        
        Registration["register_dataset()
        - Connects all components"]
        
        Config --> Dataset
        Dataset --> Registration
        Curriculum --> Registration
    end
```

Sources:
- [reasoning_gym/algebra/complex_arithmetic.py]()
- [reasoning_gym/cognition/color_cube_rotation.py]()
- [reasoning_gym/logic/propositional_logic.py]()
- [reasoning_gym/arc/arc_agi.py]()
- [reasoning_gym/code/codeio.py]()

---

