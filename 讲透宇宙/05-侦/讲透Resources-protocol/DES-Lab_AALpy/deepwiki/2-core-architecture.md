<!-- source: DeepWiki mcp.deepwiki.com · repo DES-Lab/AALpy · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/SULs/AutomataSUL.py](aalpy/SULs/AutomataSUL.py)
- [aalpy/automata/Dfa.py](aalpy/automata/Dfa.py)
- [aalpy/automata/MarkovChain.py](aalpy/automata/MarkovChain.py)
- [aalpy/automata/MealyMachine.py](aalpy/automata/MealyMachine.py)
- [aalpy/automata/MooreMachine.py](aalpy/automata/MooreMachine.py)
- [aalpy/automata/Onfsm.py](aalpy/automata/Onfsm.py)
- [aalpy/automata/__init__.py](aalpy/automata/__init__.py)
- [aalpy/base/Automaton.py](aalpy/base/Automaton.py)
- [aalpy/utils/BenchmarkSULs.py](aalpy/utils/BenchmarkSULs.py)
- [aalpy/utils/FileHandler.py](aalpy/utils/FileHandler.py)

</details>



## Purpose and Scope

This document describes AALpy's foundational architecture, focusing on the core abstractions, class hierarchies, and design patterns that enable the library's extensibility and modularity. The architecture supports multiple automaton types, learning algorithms, and target system interfaces through a well-defined set of base classes and abstractions.

For specific automaton type implementations, see [Automaton Types Reference](#5). For learning algorithm implementations, see [Active Learning Algorithms](#3) and [Passive Learning Algorithms](#4). For system integration patterns, see [System Under Learning Interface](#2.2).

## Foundational Class Hierarchy

AALpy's architecture is built on a hierarchical class system with generic programming support that enables type-safe implementation of diverse automaton models.

### Core Base Classes

The foundation consists of two primary abstract base classes defined in [aalpy/base/Automaton.py:8-174]():

```mermaid
graph TD
    AutomatonState["AutomatonState<br/>Abstract base for all states"]
    Automaton["Automaton[AutomatonStateType]<br/>Abstract base for all automata"]
    DeterministicAutomaton["DeterministicAutomaton[AutomatonStateType]<br/>Extended capabilities for deterministic models"]
    
    AutomatonState --> Automaton
    Automaton --> DeterministicAutomaton
```

**AutomatonState Base Class**

[aalpy/base/Automaton.py:8-42]() defines `AutomatonState` as the foundation for all state implementations:

| Property | Purpose | Type |
|----------|---------|------|
| `state_id` | Unique identifier for visualization and reference | `Any` |
| `transitions` | State-specific transition mapping | Defined in subclasses |
| `prefix` | Shortest path from initial state | `list` or `None` |

Key methods include `get_diff_state_transitions()` and `get_same_state_transitions()` for analyzing state connectivity patterns.

**Automaton Base Class**

[aalpy/base/Automaton.py:50-174]() defines `Automaton` as a generic container with core automaton operations:

| Property | Purpose | Type |
|----------|---------|------|
| `initial_state` | Entry point for execution | `AutomatonStateType` |
| `states` | Complete state collection | `List[AutomatonStateType]` |
| `current_state` | Runtime execution state | `AutomatonStateType` |
| `characterization_set` | Distinguishing sequences | `list` |

The abstract `step()` method [aalpy/base/Automaton.py:78-92]() defines the core execution interface that all concrete automata must implement.

**DeterministicAutomaton Extensions**

[aalpy/base/Automaton.py:176-451]() extends the base with deterministic-specific capabilities:

- Path finding with `get_shortest_path()` [aalpy/base/Automaton.py:182-229]()
- Connectivity analysis with `is_strongly_connected()` [aalpy/base/Automaton.py:231-247]()
- State distinguishability with `find_distinguishing_seq()` [aalpy/base/Automaton.py:265-295]()
- Characterization set computation [aalpy/base/Automaton.py:318-406]()
- Minimization support [aalpy/base/Automaton.py:433-447]()

Sources: [aalpy/base/Automaton.py:1-451]()

### Generic Type System

The architecture uses TypeVars to ensure type safety across different automaton implementations:

```mermaid
graph LR
    AutomatonStateType["AutomatonStateType<br/>Bound to AutomatonState"]
    InputType["InputType<br/>Input alphabet element type"]
    OutputType["OutputType<br/>Output value type"]
    
    AutomatonStateType -.-> |"Generic[AutomatonStateType]"| Automaton
    InputType -.-> |"Generic[InputType]"| States
    OutputType -.-> |"Generic[OutputType]"| States
```

Sources: [aalpy/base/Automaton.py:44-48]()

## Concrete Automaton Type Implementations

The base classes are specialized into concrete automaton types, each implementing domain-specific semantics while maintaining architectural consistency.

### Deterministic Automaton Family

```mermaid
graph TD
    DeterministicAutomaton["DeterministicAutomaton"]
    Dfa["Dfa<br/>Accepts/rejects strings"]
    MealyMachine["MealyMachine<br/>Input-dependent outputs"]
    MooreMachine["MooreMachine<br/>State-dependent outputs"]
    
    DfaState["DfaState<br/>is_accepting: bool"]
    MealyState["MealyState<br/>output_fun: Dict"]
    MooreState["MooreState<br/>output: OutputType"]
    
    DeterministicAutomaton --> Dfa
    DeterministicAutomaton --> MealyMachine
    DeterministicAutomaton --> MooreMachine
    
    DfaState -.-> Dfa
    MealyState -.-> MealyMachine
    MooreState -.-> MooreMachine
```

**DFA Implementation**

[aalpy/automata/Dfa.py:21-113]() implements deterministic finite automata with acceptance semantics:
- `DfaState.is_accepting` determines string acceptance [aalpy/automata/Dfa.py:12-19]()
- `step()` returns current state's acceptance value [aalpy/automata/Dfa.py:29-41]()

**Mealy Machine Implementation**

[aalpy/automata/MealyMachine.py:18-95]() implements input-dependent output semantics:
- `MealyState.output_fun` maps inputs to outputs [aalpy/automata/MealyMachine.py:12-15]()
- `step()` produces output before state transition [aalpy/automata/MealyMachine.py:23-37]()

**Moore Machine Implementation**

[aalpy/automata/MooreMachine.py:18-108]() implements state-dependent output semantics:
- `MooreState.output` defines state-intrinsic output [aalpy/automata/MooreMachine.py:12-15]()
- `step()` produces output of reached state [aalpy/automata/MooreMachine.py:23-38]()

Sources: [aalpy/automata/Dfa.py:1-113](), [aalpy/automata/MealyMachine.py:1-95](), [aalpy/automata/MooreMachine.py:1-108]()

### Non-Deterministic and Stochastic Extensions

```mermaid
graph TD
    Automaton["Automaton"]
    Onfsm["Onfsm<br/>Observable non-determinism"]
    MarkovChain["MarkovChain<br/>Probabilistic transitions"]
    
    OnfsmState["OnfsmState<br/>transitions: Dict[Input, List[Tuple]]"]
    McState["McState<br/>transitions: List[Tuple[State, float]]"]
    
    Automaton --> Onfsm
    Automaton --> MarkovChain
    
    OnfsmState -.-> Onfsm
    McState -.-> MarkovChain
```

**ONFSM Implementation**

[aalpy/automata/Onfsm.py:47-109]() supports observable non-deterministic execution:
- `OnfsmState.transitions` maps inputs to lists of `(output, next_state)` tuples [aalpy/automata/Onfsm.py:9-15]()
- `step()` randomly selects from available transitions [aalpy/automata/Onfsm.py:54-69]()

**Markov Chain Implementation**

[aalpy/automata/MarkovChain.py:16-71]() implements probabilistic state transitions:
- `McState.transitions` contains `(next_state, probability)` pairs [aalpy/automata/MarkovChain.py:8-13]()
- `step()` uses weighted random selection [aalpy/automata/MarkovChain.py:25-46]()

Sources: [aalpy/automata/Onfsm.py:1-109](), [aalpy/automata/MarkovChain.py:1-71]()

## System Under Learning (SUL) Abstraction

The SUL interface decouples learning algorithms from target system implementations, enabling algorithm reuse across different domains.

### Core SUL Interface

```mermaid
graph LR
    SUL["SUL Interface<br/>Abstract system interface"]
    AutomatonSUL["AutomatonSUL<br/>Wraps automaton instances"]
    CustomSUL["Custom SUL<br/>Domain-specific implementations"]
    
    LearningAlgorithm["Learning Algorithm"] 
    
    SUL --> AutomatonSUL
    SUL --> CustomSUL
    LearningAlgorithm --> SUL
    
    AutomatonSUL --> |"wraps"| AutomatonInstance["Automaton Instance"]
```

**AutomatonSUL Implementation**

[aalpy/SULs/AutomataSUL.py:5-20]() provides a universal adapter for automaton instances:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `pre()` | Reset to initial state | `automaton.reset_to_initial()` |
| `step()` | Execute single input | `automaton.step(letter)` |
| `post()` | Cleanup operations | No-op |

The type aliases [aalpy/SULs/AutomataSUL.py:20]() demonstrate the uniform interface across automaton types:
`MealySUL = OnfsmSUL = StochasticMealySUL = DfaSUL = MooreSUL = MdpSUL = McSUL = SevpaSUL = AutomatonSUL`

Sources: [aalpy/SULs/AutomataSUL.py:1-21]()

## Architectural Design Patterns

### Template Method Pattern

The base `Automaton` class implements common operations while delegating automaton-specific behavior to subclasses:

```mermaid
graph TD
    BaseMethod["Base Automaton Methods"]
    AbstractStep["step() - Abstract"]
    ConcreteImplementation["Concrete Automaton"]
    
    BaseMethod --> |"calls"| AbstractStep
    BaseMethod --> |"provides"| CommonOperations["Common Operations<br/>execute_sequence()<br/>get_input_alphabet()<br/>is_input_complete()"]
    AbstractStep --> |"implemented by"| ConcreteImplementation
```

For example, `execute_sequence()` [aalpy/base/Automaton.py:145-150]() uses the abstract `step()` method to implement sequence execution uniformly across all automaton types.

### Factory Method Pattern

State setup methods enable programmatic automaton construction with validation:

```mermaid
graph LR
    StateSetup["State Setup Dict<br/>Declarative specification"]
    FromStateSetup["from_state_setup()<br/>Factory method"]
    ValidatedAutomaton["Validated Automaton<br/>With computed prefixes"]
    
    StateSetup --> FromStateSetup
    FromStateSetup --> ValidatedAutomaton
```

Each automaton type implements `from_state_setup()` with type-specific validation and initialization, as shown in [aalpy/automata/Dfa.py:72-113]().

### Serialization Support

The architecture provides consistent serialization through `to_state_setup()` and `from_state_setup()` pairs, with pickle support via `__reduce__()` [aalpy/base/Automaton.py:172-173]().

Sources: [aalpy/base/Automaton.py:145-173](), [aalpy/automata/Dfa.py:72-113]()

## File I/O and Visualization Integration

The architecture integrates with external tools through standardized file formats and visualization capabilities.

### File Handler Integration

[aalpy/utils/FileHandler.py:12-15]() defines the type registry linking automaton classes to file format identifiers:

```python
automaton_types = {Dfa: 'dfa', MealyMachine: 'mealy', MooreMachine: 'moore', 
                   Mdp: 'mdp', StochasticMealyMachine: 'smm', Onfsm: 'onfsm', 
                   NDMooreMachine: 'ndmoore', MarkovChain: 'mc', 
                   Sevpa: 'sevpa', Vpa: 'vpa'}
```

The `save_automaton_to_file()` function [aalpy/utils/FileHandler.py:157-220]() uses this registry for format-specific serialization, while `visualize_automaton()` [aalpy/utils/FileHandler.py:129-154]() provides graphical output.

### Built-in Methods

Base automaton classes provide convenience methods for common operations:
- `save()` [aalpy/base/Automaton.py:152-154]() for file output
- `visualize()` [aalpy/base/Automaton.py:156-158]() for graphical representation
- `__str__()` [aalpy/base/Automaton.py:129-134]() for string representation

Sources: [aalpy/utils/FileHandler.py:12-220](), [aalpy/base/Automaton.py:129-158]()

## Package Organization and Module Structure

The architecture follows a clear separation of concerns across the package structure:

| Package/Module | Purpose | Key Components |
|----------------|---------|----------------|
| `aalpy.base` | Foundation abstractions | `Automaton`, `AutomatonState`, `SUL` |
| `aalpy.automata` | Concrete automaton types | `Dfa`, `MealyMachine`, `MooreMachine`, etc. |
| `aalpy.SULs` | System interfaces | `AutomatonSUL`, domain-specific SULs |
| `aalpy.utils` | Support utilities | File I/O, visualization, helpers |
| `aalpy.learning_algs` | Learning algorithms | Active and passive learning implementations |

The `__init__.py` files [aalpy/automata/__init__.py:1-11]() provide clean public APIs by exposing both state and automaton classes for each type, enabling import patterns like:

```python
from aalpy.automata import Dfa, DfaState
from aalpy.automata import MealyMachine, MealyState
```

Sources: [aalpy/automata/__init__.py:1-11]()

This architecture provides a robust foundation for extending AALpy with new automaton types, learning algorithms, and system interfaces while maintaining type safety and consistent behavior across the library.

---

