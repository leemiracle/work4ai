<!-- source: DeepWiki mcp.deepwiki.com · repo DES-Lab/AALpy · page 5 Automaton Types Reference · fetched 2026-11-16 -->

# Automaton Types Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aalpy/automata/Dfa.py](aalpy/automata/Dfa.py)
- [aalpy/automata/MarkovChain.py](aalpy/automata/MarkovChain.py)
- [aalpy/automata/Mdp.py](aalpy/automata/Mdp.py)
- [aalpy/automata/MealyMachine.py](aalpy/automata/MealyMachine.py)
- [aalpy/automata/MooreMachine.py](aalpy/automata/MooreMachine.py)
- [aalpy/automata/Onfsm.py](aalpy/automata/Onfsm.py)
- [aalpy/automata/StochasticMealyMachine.py](aalpy/automata/StochasticMealyMachine.py)
- [aalpy/base/Automaton.py](aalpy/base/Automaton.py)
- [aalpy/utils/AutomatonGenerators.py](aalpy/utils/AutomatonGenerators.py)
- [aalpy/utils/ModelChecking.py](aalpy/utils/ModelChecking.py)
- [aalpy/utils/__init__.py](aalpy/utils/__init__.py)

</details>



This reference provides a comprehensive overview of all automaton types supported by AALpy, including their class hierarchies, properties, and relationships. This document covers the foundational automaton classes and their concrete implementations.

For detailed usage examples of these automaton types with learning algorithms, see [Active Learning Algorithms](#3) and [Passive Learning Algorithms](#4). For information about visualization and file operations, see [Visualization and File I/O](#6.2).

## Class Hierarchy Overview

AALpy's automaton system is built on a foundation of abstract base classes that provide common functionality, with concrete implementations for specific automaton types.

### Base Class Structure

```mermaid
graph TD
    AutomatonState["AutomatonState<br/>Base state class"]
    Automaton["Automaton[AutomatonStateType]<br/>Generic base automaton"]
    DeterministicAutomaton["DeterministicAutomaton<br/>Extends Automaton"]
    
    AutomatonState --> DfaState["DfaState<br/>Boolean output (accepting)"]
    AutomatonState --> MealyState["MealyState<br/>Input-dependent output"]
    AutomatonState --> MooreState["MooreState<br/>State-dependent output"]
    AutomatonState --> MdpState["MdpState<br/>Stochastic transitions"]
    AutomatonState --> StochasticMealyState["StochasticMealyState<br/>Stochastic transitions + outputs"]
    AutomatonState --> McState["McState<br/>Markov chain state"]
    AutomatonState --> OnfsmState["OnfsmState<br/>Non-deterministic transitions"]
    
    DeterministicAutomaton --> Dfa["Dfa<br/>Language recognition"]
    DeterministicAutomaton --> MealyMachine["MealyMachine<br/>Input/output transducer"]
    DeterministicAutomaton --> MooreMachine["MooreMachine<br/>State output transducer"]
    
    Automaton --> Mdp["Mdp<br/>Markov Decision Process"]
    Automaton --> StochasticMealyMachine["StochasticMealyMachine<br/>Stochastic transducer"]
    Automaton --> MarkovChain["MarkovChain<br/>No input dependencies"]
    Automaton --> Onfsm["Onfsm<br/>Observable non-deterministic"]
```

Sources: [aalpy/base/Automaton.py:8-177](), [aalpy/automata/Dfa.py:7-26](), [aalpy/automata/MealyMachine.py:7-21](), [aalpy/automata/MooreMachine.py:7-21](), [aalpy/automata/Mdp.py:9-24](), [aalpy/automata/StochasticMealyMachine.py:10-21](), [aalpy/automata/MarkovChain.py:8-20](), [aalpy/automata/Onfsm.py:9-52]()

## Automaton Categories

### Deterministic Automata

These automata have deterministic transitions where each input from a state leads to exactly one next state.

| Type | Class | State Class | Output Behavior | Primary Use Case |
|------|-------|-------------|-----------------|------------------|
| **DFA** | `Dfa` | `DfaState` | Boolean (accepting/rejecting) | Language recognition |
| **Mealy Machine** | `MealyMachine` | `MealyState` | Input-dependent | Input/output transduction |
| **Moore Machine** | `MooreMachine` | `MooreState` | State-dependent | State-based output |

All deterministic automata extend `DeterministicAutomaton` and provide additional methods like `get_shortest_path()`, `is_strongly_connected()`, and `find_distinguishing_seq()`.

### Stochastic Automata  

These automata incorporate probabilistic behavior in their transitions or outputs.

| Type | Class | State Class | Stochastic Element | Input Dependency |
|------|-------|-------------|-------------------|------------------|
| **MDP** | `Mdp` | `MdpState` | Transition probabilities | Yes |
| **SMM** | `StochasticMealyMachine` | `StochasticMealyState` | Transition + output probabilities | Yes |
| **Markov Chain** | `MarkovChain` | `McState` | Transition probabilities | No |

### Non-Deterministic Automata

These automata can have multiple possible transitions from a single state-input combination.

| Type | Class | State Class | Non-Determinism Type |
|------|-------|-------------|---------------------|
| **ONFSM** | `Onfsm` | `OnfsmState` | Observable outputs distinguish transitions |

Sources: [aalpy/automata/Dfa.py:21-41](), [aalpy/automata/MealyMachine.py:18-37](), [aalpy/automata/MooreMachine.py:18-38](), [aalpy/automata/Mdp.py:20-49](), [aalpy/automata/StochasticMealyMachine.py:18-49](), [aalpy/automata/MarkovChain.py:16-46](), [aalpy/automata/Onfsm.py:47-69]()

## Common Properties and Methods

### Base Automaton Interface

All automaton types inherit core functionality from the `Automaton` base class:

```mermaid
graph LR
    subgraph "Core Methods"
        step["step(letter)<br/>Execute single input"]
        reset["reset_to_initial()<br/>Return to start state"]
        execute["execute_sequence(state, seq)<br/>Run input sequence"]
    end
    
    subgraph "Analysis Methods"
        alphabet["get_input_alphabet()<br/>Extract input symbols"]
        complete["is_input_complete()<br/>Check completeness"]
        size["size property<br/>Number of states"]
    end
    
    subgraph "Serialization"
        save["save(path, type)<br/>Export to file"]
        visualize["visualize(path)<br/>Generate diagrams"]
        copy["copy()<br/>Deep copy automaton"]
    end
```

### State Interface

All state types extend `AutomatonState` and provide:

- `state_id`: Unique identifier for visualization and reference
- `transitions`: Dictionary mapping inputs to next states (format varies by type)
- `prefix`: Shortest path from initial state (computed on demand)

### Deterministic Extensions

`DeterministicAutomaton` adds specialized methods:

- `get_shortest_path(origin, target)`: Find minimal input sequence between states
- `is_strongly_connected()`: Check if all states are mutually reachable  
- `find_distinguishing_seq(state1, state2)`: Find input sequence that produces different outputs
- `compute_characterization_set()`: Generate distinguishing sequence set for all state pairs
- `minimize()`: Remove equivalent states to create minimal automaton

Sources: [aalpy/base/Automaton.py:55-174](), [aalpy/base/Automaton.py:182-447]()

## State Transition Formats

Different automaton types use distinct transition formats optimized for their semantics:

### Deterministic Transitions
```python
# DFA, Mealy, Moore
state.transitions: Dict[Input, NextState] 

# Example: DfaState transitions
{"a": next_state_1, "b": next_state_2}
```

### Stochastic Transitions  
```python
# MDP: List of (target_state, probability) pairs
state.transitions: Dict[Input, List[Tuple[State, float]]]

# SMM: List of (target_state, output, probability) tuples  
state.transitions: Dict[Input, List[Tuple[State, Output, float]]]

# Markov Chain: List of (target_state, probability) pairs (no input)
state.transitions: List[Tuple[State, float]]
```

### Non-Deterministic Transitions
```python
# ONFSM: List of (output, target_state) pairs
state.transitions: Dict[Input, List[Tuple[Output, State]]]
```

Sources: [aalpy/automata/Dfa.py:14](), [aalpy/automata/MealyMachine.py:14-15](), [aalpy/automata/Mdp.py:17](), [aalpy/automata/StochasticMealyMachine.py:15](), [aalpy/automata/MarkovChain.py:13](), [aalpy/automata/Onfsm.py:15]()

## Output Models

### Output Generation Patterns

```mermaid
graph TD
    Input["Input Symbol"] 
    CurrentState["Current State"]
    
    Input --> DFA_Output["DFA: state.is_accepting<br/>(Boolean)"]
    CurrentState --> Moore_Output["Moore: state.output<br/>(State-based)"]
    
    subgraph "Input-Dependent"
        Input --> Mealy_Check{"Mealy Machine"}
        CurrentState --> Mealy_Check
        Mealy_Check --> Mealy_Output["state.output_fun[input]<br/>(Input+State-based)"]
    end
    
    subgraph "Stochastic"
        Input --> Stoch_Check{"Stochastic Models"}
        CurrentState --> Stoch_Check
        Stoch_Check --> MDP_Output["MDP: reached_state.output<br/>(Probabilistic state)"]
        Stoch_Check --> SMM_Output["SMM: transition_output<br/>(Probabilistic input+state)"]
    end
```

### Output Type Characteristics

| Automaton Type | Output Timing | Output Source | Deterministic |
|----------------|---------------|---------------|---------------|
| **DFA** | After transition | Target state acceptance | Yes |
| **Mealy** | During transition | Current state + input | Yes |  
| **Moore** | Before transition | Current state only | Yes |
| **MDP** | After transition | Target state (probabilistic) | No |
| **SMM** | During transition | Transition (probabilistic) | No |
| **Markov Chain** | Current state | State only | No |
| **ONFSM** | During transition | Chosen transition | No |

Sources: [aalpy/automata/Dfa.py:29-41](), [aalpy/automata/MealyMachine.py:23-37](), [aalpy/automata/MooreMachine.py:23-38](), [aalpy/automata/Mdp.py:29-49](), [aalpy/automata/StochasticMealyMachine.py:26-49](), [aalpy/automata/Onfsm.py:54-69]()

## Model Construction and Serialization

All automaton types support creation from state setup dictionaries and serialization back to the same format:

### Construction Pattern
```python
# Generic pattern for all automaton types
automaton = AutomatonClass.from_state_setup(state_setup_dict)
state_setup_dict = automaton.to_state_setup()
```

### State Setup Formats

Each automaton type defines its own state setup dictionary format optimized for its transition and output structure. The first state in the dictionary becomes the initial state.

Example state setup patterns are available in the implementation files for reference when manually constructing automata.

Sources: [aalpy/automata/Dfa.py:72-112](), [aalpy/automata/MealyMachine.py:51-94](), [aalpy/automata/MooreMachine.py:68-107](), [aalpy/automata/Mdp.py:83-94](), [aalpy/automata/StochasticMealyMachine.py:87-98]()

## Random Model Generation

AALpy provides generators for creating random instances of all automaton types through the `AutomatonGenerators` module. These are useful for testing, benchmarking, and experimentation.

### Generator Functions
- `generate_random_dfa(num_states, alphabet, num_accepting_states)`
- `generate_random_mealy_machine(num_states, input_alphabet, output_alphabet)` 
- `generate_random_moore_machine(num_states, input_alphabet, output_alphabet)`
- `generate_random_mdp(num_states, input_size, output_size, possible_probabilities)`
- `generate_random_smm(num_states, input_size, output_size, possible_probabilities)`
- `generate_random_ONFSM(num_states, num_inputs, num_outputs, multiple_out_prob)`

All generators support options for ensuring minimality and reachability of all states.

Sources: [aalpy/utils/AutomatonGenerators.py:9-143](), [aalpy/utils/AutomatonGenerators.py:236-401](), [aalpy/utils/__init__.py:1-13]()

---

