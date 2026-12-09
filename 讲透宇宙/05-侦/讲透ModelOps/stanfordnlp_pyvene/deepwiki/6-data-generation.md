<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/pyvene · page 6 Data Generation · fetched 2026-11-28 -->

# Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyvene/data_generators/causal_model.py](pyvene/data_generators/causal_model.py)
- [tests/unit_tests/CausalModelTestCase.py](tests/unit_tests/CausalModelTestCase.py)

</details>



The Data Generation system provides tools for creating synthetic datasets based on causal graphical models. The primary component is the `CausalModel` class, which enables generation of both factual and counterfactual datasets for training and evaluating causal interventions on neural networks.

This page documents the technical implementation of causal model simulation and dataset generation. For practical tutorials on using these utilities in intervention experiments, see [Tutorials and Examples](#5). For the MQNLI task implementation which uses `CausalModel`, see [Advanced Research Applications](#5.5).

---

## Core Architecture

The `CausalModel` class [pyvene/data_generators/causal_model.py:11-79]() represents a directed acyclic graph (DAG) where nodes are random variables and edges represent causal dependencies. The class supports forward simulation through the causal graph, interventions on variables, and automated generation of datasets for intervention training.

### Class Structure

```mermaid
classDiagram
    class CausalModel {
        +list variables
        +dict values
        +dict parents
        +dict children
        +dict functions
        +dict timesteps
        +list inputs
        +list outputs
        +dict equiv_classes
        +dict pos
        +__init__(variables, values, parents, functions, timesteps, equiv_classes, pos)
        +run_forward(intervention) dict
        +run_interchange(input, source_interventions) dict
        +sample_input(mandatory) dict
        +sample_input_tree_balanced(output_var, output_var_value) dict
        +sample_intervention(mandatory) dict
        +generate_factual_dataset(size, sampler, filter, device, ...) list
        +generate_counterfactual_dataset(size, intervention_id, batch_size, ...) list
        +find_live_paths(intervention) dict
        +generate_timesteps() tuple
        +generate_equiv_classes() void
        +input_to_tensor(setting) Tensor
        +output_to_tensor(setting) Tensor
        +print_structure(pos, font, node_size) void
        +print_setting(total_setting, font, node_size) void
    }
```

**Sources:** [pyvene/data_generators/causal_model.py:11-79]()

---

## Causal Graph Definition

A causal model is defined by specifying four core components that together describe the structure and behavior of the causal DAG.

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `variables` | `list[str]` | List of variable names in the causal graph |
| `values` | `dict[str, list]` | Possible values for each variable |
| `parents` | `dict[str, list[str]]` | Parent variables for each variable (defines graph structure) |
| `functions` | `dict[str, callable]` | Functions that compute each variable from its parents |
| `timesteps` | `dict[str, int]` (optional) | Explicit timestep ordering; auto-computed if not provided |
| `equiv_classes` | `dict` (optional) | Equivalence classes for tree-balanced sampling |
| `pos` | `dict` (optional) | Node positions for visualization |

**Sources:** [pyvene/data_generators/causal_model.py:12-78]()

### Structural Validation

During initialization, the `CausalModel` performs several validation checks [pyvene/data_generators/causal_model.py:27-50]():

```mermaid
graph TB
    Init["__init__ called"]
    Sort["Sort variables alphabetically"]
    BuildChildren["Build children dict from parents"]
    Validate["Validate structure:<br/>- All variables in values/parents/functions<br/>- Parent-child consistency<br/>- Timestep ordering if provided"]
    ComputeInputs["Identify input variables<br/>(no parents)"]
    ComputeOutputs["Identify output variables<br/>(no children)"]
    GenTimesteps["Generate timesteps if not provided"]
    RunForward["Execute run_forward() to validate"]
    
    Init --> Sort
    Sort --> BuildChildren
    BuildChildren --> Validate
    Validate --> ComputeInputs
    ComputeInputs --> ComputeOutputs
    ComputeOutputs --> GenTimesteps
    GenTimesteps --> RunForward
```

**Sources:** [pyvene/data_generators/causal_model.py:12-65]()

### Example: Simple AND Gate

```python
variables = ["A", "B", "C"]
values = {"A": [True, False], "B": [True, False], "C": [True, False]}
parents = {"A": [], "B": [], "C": ["A", "B"]}
functions = {
    "A": lambda: True,
    "B": lambda: False,
    "C": lambda a, b: a and b
}
model = CausalModel(variables, values, parents, functions)
```

This example from [pyvene/data_generators/causal_model.py:416-432]() creates a simple causal graph where:
- `A` and `B` are input variables with no parents
- `C` is an output variable computed as the logical AND of `A` and `B`
- The `functions` dict defines the causal mechanisms

**Sources:** [pyvene/data_generators/causal_model.py:416-443](), [tests/unit_tests/CausalModelTestCase.py:10-38]()

---

## Execution and Inference

### Forward Simulation

The `run_forward(intervention=None)` method [pyvene/data_generators/causal_model.py:172-188]() executes a forward pass through the causal graph, computing all variables in topological order.

```mermaid
graph TB
    Start["run_forward(intervention)"]
    InitSetting["Initialize empty total_setting dict"]
    Loop["Iterate over variables"]
    CheckParents["Check if all parents computed"]
    UseIntervention{"Variable in<br/>intervention?"}
    SetIntervened["Set to intervention value"]
    ComputeFunc["Compute from function:<br/>functions[var](*parent_values)"]
    UpdateSetting["Add to total_setting"]
    CheckComplete{"All variables<br/>computed?"}
    Return["Return total_setting"]
    
    Start --> InitSetting
    InitSetting --> Loop
    Loop --> CheckParents
    CheckParents --> UseIntervention
    UseIntervention -->|Yes| SetIntervened
    UseIntervention -->|No| ComputeFunc
    SetIntervened --> UpdateSetting
    ComputeFunc --> UpdateSetting
    UpdateSetting --> CheckComplete
    CheckComplete -->|No| Loop
    CheckComplete -->|Yes| Return
```

**Key behaviors:**
- Variables are computed when all parents are available
- If `intervention` dict is provided, intervened variables use the specified values instead of computing from parents
- Returns complete setting with all variable values

**Sources:** [pyvene/data_generators/causal_model.py:172-188]()

### Timestep Generation

If timesteps are not provided during initialization, they are automatically computed [pyvene/data_generators/causal_model.py:93-110]() using a breadth-first approach:

1. Assign timestep 0 to all input variables (no parents)
2. For each timestep, assign timestep+1 to children of current timestep variables
3. Continue until all variables have timesteps
4. Return timesteps dict and maximum timestep value

This ensures proper topological ordering for forward execution.

**Sources:** [pyvene/data_generators/causal_model.py:93-110]()

---

## Interventions and Counterfactuals

The `CausalModel` supports two types of interventions for generating counterfactual examples.

### Direct Interventions

Direct interventions via `run_forward(intervention)` set specific variables to fixed values, overriding their causal functions:

```python
# No intervention: A=True, B=False → C=False
base_setting = model.run_forward()

# Intervene on B: A=True, B=True → C=True
intervened_setting = model.run_forward({"B": True})
```

**Sources:** [pyvene/data_generators/causal_model.py:172-188](), [tests/unit_tests/CausalModelTestCase.py:65-88]()

### Interchange Interventions

The `run_interchange(input, source_interventions)` method [pyvene/data_generators/causal_model.py:190-195]() implements interchange interventions, which are fundamental to causal abstraction research:

```mermaid
sequenceDiagram
    participant User
    participant run_interchange
    participant run_forward as "run_forward()"
    
    User->>run_interchange: "base_input, source_interventions"
    Note over run_interchange: "Copy base_input"
    loop "For each var in source_interventions"
        run_interchange->>run_forward: "Execute source_interventions[var]"
        run_forward-->>run_interchange: "source_setting"
        Note over run_interchange: "Set interchange[var] = source_setting[var]"
    end
    run_interchange->>run_forward: "Execute interchange intervention"
    run_forward-->>run_interchange: "counterfactual_setting"
    run_interchange-->>User: "counterfactual_setting"
```

The interchange mechanism:
1. Start with a base input setting
2. For each source intervention dict, run forward to get the value of the target variable
3. Replace the base setting's variable with the source's value
4. Run forward with this modified setting to get counterfactual outputs

**Example from tests** [tests/unit_tests/CausalModelTestCase.py:90-112]():
```python
base = {'A': True, 'B': False}  # C = False
source = {'A': False, 'B': True}  # C = False
# Interchange B from source into base
result = model.run_interchange(base, {'B': source})
# Result: A=True (from base), B=True (from source) → C=True
```

**Sources:** [pyvene/data_generators/causal_model.py:190-195](), [tests/unit_tests/CausalModelTestCase.py:90-112]()

---

## Dataset Generation

The `CausalModel` provides methods to generate both factual and counterfactual datasets suitable for training intervention models.

### Factual Dataset Generation

The `generate_factual_dataset(size, sampler, filter, device, input_function, output_function, return_tensors)` method [pyvene/data_generators/causal_model.py:305-337]() generates standard supervised learning datasets:

```mermaid
graph LR
    subgraph "Input Parameters"
        Size["size: int"]
        Sampler["sampler: callable<br/>(default: sample_input)"]
        Filter["filter: callable<br/>(optional)"]
        Device["device: str"]
        InputFunc["input_function<br/>(default: input_to_tensor)"]
        OutputFunc["output_function<br/>(default: output_to_tensor)"]
        ReturnTensors["return_tensors: bool"]
    end
    
    subgraph "Generation Loop"
        SampleInput["Sample input<br/>using sampler()"]
        ApplyFilter{"filter(input)<br/>passes?"}
        RunFwd["run_forward(input)"]
        ConvertInput["input_function(input)"]
        ConvertOutput["output_function(output)"]
        CreateExample["Create example dict:<br/>input_ids, labels"]
    end
    
    subgraph "Output"
        Examples["List of examples"]
    end
    
    Size --> SampleInput
    Sampler --> SampleInput
    SampleInput --> ApplyFilter
    Filter --> ApplyFilter
    ApplyFilter -->|No| SampleInput
    ApplyFilter -->|Yes| RunFwd
    RunFwd --> ConvertInput
    ConvertInput --> ConvertOutput
    InputFunc --> ConvertInput
    OutputFunc --> ConvertOutput
    ConvertOutput --> CreateExample
    ReturnTensors --> CreateExample
    Device --> CreateExample
    CreateExample --> Examples
```

**Output format when `return_tensors=True`:**
```python
{
    'input_ids': torch.Tensor,  # Shape: [num_inputs]
    'labels': torch.Tensor      # Shape: [num_outputs]
}
```

**Output format when `return_tensors=False`:**
```python
{
    'input_ids': dict,  # Input variable settings
    'labels': dict      # Full variable settings (including outputs)
}
```

**Sources:** [pyvene/data_generators/causal_model.py:305-337](), [tests/unit_tests/CausalModelTestCase.py:137-163]()

### Counterfactual Dataset Generation

The `generate_counterfactual_dataset(size, intervention_id, batch_size, sampler, intervention_sampler, filter, device, input_function, output_function, return_tensors)` method [pyvene/data_generators/causal_model.py:339-413]() generates datasets for training interventions:

```mermaid
graph TB
    Start["generate_counterfactual_dataset"]
    SampleIntervention["Sample intervention:<br/>intervention_sampler()"]
    ApplyFilter{"filter(intervention)<br/>passes?"}
    BatchLoop["For batch_size examples"]
    SampleBase["Sample base input:<br/>sampler()"]
    SourceLoop["For each var in intervention"]
    SampleSource["Sample source matching<br/>intervention value:<br/>sampler(output_var=var,<br/>output_var_value=intervention[var])"]
    ConvertSource["Convert source to tensor<br/>or keep as dict"]
    PadSources["Pad sources list<br/>with zeros/empty dicts"]
    RunInterchange["Compute counterfactual:<br/>run_interchange(base, sources)"]
    RunBase["Compute base output:<br/>run_forward(base)"]
    CreateExample["Create example:<br/>input_ids, source_input_ids,<br/>labels, base_labels,<br/>intervention_id"]
    AddExample["Add to examples list"]
    CheckSize{"len(examples)<br/>< size?"}
    Return["Return examples"]
    
    Start --> SampleIntervention
    SampleIntervention --> ApplyFilter
    ApplyFilter -->|No| SampleIntervention
    ApplyFilter -->|Yes| BatchLoop
    BatchLoop --> SampleBase
    SampleBase --> SourceLoop
    SourceLoop --> SampleSource
    SampleSource --> ConvertSource
    ConvertSource --> SourceLoop
    SourceLoop -->|Done| PadSources
    PadSources --> RunInterchange
    RunInterchange --> RunBase
    RunBase --> CreateExample
    CreateExample --> AddExample
    AddExample --> CheckSize
    CheckSize -->|No| BatchLoop
    CheckSize -->|Yes| Return
```

**Output format when `return_tensors=True`:**
```python
{
    'input_ids': torch.Tensor,           # Base input, shape: [num_inputs]
    'source_input_ids': torch.Tensor,    # Sources, shape: [max_vars, num_inputs]
    'labels': torch.Tensor,              # Counterfactual output
    'base_labels': torch.Tensor,         # Factual output
    'intervention_id': torch.Tensor      # Intervention identifier
}
```

**Key features:**
- `batch_size` parameter allows generating multiple examples per sampled intervention
- Sources are padded to `maxlength` (number of non-input/output variables)
- `intervention_id` function maps interventions to integer identifiers for training

**Sources:** [pyvene/data_generators/causal_model.py:339-413](), [tests/unit_tests/CausalModelTestCase.py:165-193]()

---

## Sampling Strategies

The `CausalModel` provides two primary sampling strategies for generating input settings.

### Random Sampling

The `sample_input(mandatory=None)` method [pyvene/data_generators/causal_model.py:222-228]() randomly samples values for all input variables:

```python
def sample_input(self, mandatory=None):
    input = {var: random.sample(self.values[var], 1)[0] for var in self.inputs}
    total = self.run_forward(intervention=input)
    while mandatory is not None and not mandatory(total):
        input = {var: random.sample(self.values[var], 1)[0] for var in self.inputs}
        total = self.run_forward(intervention=input)
    return input
```

**Features:**
- Samples uniformly from possible values for each input variable
- Optional `mandatory` filter function to enforce constraints
- Re-samples until constraint is satisfied

**Sources:** [pyvene/data_generators/causal_model.py:222-228]()

### Tree-Balanced Sampling

The `sample_input_tree_balanced(output_var=None, output_var_value=None)` method [pyvene/data_generators/causal_model.py:230-253]() samples inputs that lead to a specific output value, ensuring balanced coverage of the causal paths:

```mermaid
graph TD
    Start["sample_input_tree_balanced"]
    GenEquiv["Generate equivalence classes<br/>if not exists"]
    SelectOutput["Select output variable<br/>(default: first output)"]
    SelectValue["Select output value<br/>(random if not specified)"]
    CreateInput["create_input(var, value, input)"]
    ChooseParents["Randomly choose parent values<br/>from equiv_classes[var][value]"]
    CheckParent{"Parent is<br/>input var?"}
    SetParent["Add to input dict"]
    RecurseParent["Recursively create_input<br/>for parent"]
    AllParents{"All parents<br/>processed?"}
    FillRemaining["Fill unspecified inputs<br/>with random values"]
    Return["Return input_setting"]
    
    Start --> GenEquiv
    GenEquiv --> SelectOutput
    SelectOutput --> SelectValue
    SelectValue --> CreateInput
    CreateInput --> ChooseParents
    ChooseParents --> CheckParent
    CheckParent -->|Yes| SetParent
    CheckParent -->|No| RecurseParent
    SetParent --> AllParents
    RecurseParent --> AllParents
    AllParents -->|No| CheckParent
    AllParents -->|Yes| FillRemaining
    FillRemaining --> Return
```

**Equivalence classes** [pyvene/data_generators/causal_model.py:80-91]() group parent value combinations that produce the same output:
```python
equiv_classes[var][value] = [
    {parent1: val1, parent2: val2, ...},  # Combination 1 → value
    {parent1: val3, parent2: val4, ...},  # Combination 2 → value
    ...
]
```

This enables balanced sampling across different causal mechanisms that produce the same output.

**Sources:** [pyvene/data_generators/causal_model.py:230-253](), [pyvene/data_generators/causal_model.py:80-91](), [tests/unit_tests/CausalModelTestCase.py:114-135]()

---

## Tensor Conversion

The `CausalModel` provides utilities for converting variable settings to PyTorch tensors.

### Input Conversion

The `input_to_tensor(setting)` method [pyvene/data_generators/causal_model.py:287-294]() converts input variable settings to a single concatenated tensor:

```python
def input_to_tensor(self, setting):
    result = []
    for input in self.inputs:
        temp = torch.tensor(setting[input]).float()
        if len(temp.size()) == 0:
            temp = torch.reshape(temp, (1,))
        result.append(temp)
    return torch.cat(result)
```

**Behavior:**
- Iterates through input variables in order
- Converts each to float tensor
- Reshapes scalars to 1D
- Concatenates into single tensor

### Output Conversion

The `output_to_tensor(setting)` method [pyvene/data_generators/causal_model.py:296-303]() converts output variable settings to a concatenated tensor:

```python
def output_to_tensor(self, setting):
    result = []
    for output in self.outputs:
        temp = torch.tensor(float(setting[output]))
        if len(temp.size()) == 0:
            temp = torch.reshape(temp, (1,))
        result.append(temp)
    return torch.cat(result)
```

Both functions can be overridden by passing custom `input_function` and `output_function` parameters to dataset generation methods.

**Sources:** [pyvene/data_generators/causal_model.py:287-303]()

---

## Utility Features

### Causal Path Analysis

The `find_live_paths(intervention)` method [pyvene/data_generators/causal_model.py:128-149]() identifies all causal paths from inputs to outputs that are active under a given intervention:

```mermaid
graph TB
    Start["find_live_paths(intervention)"]
    ActualSetting["Run forward with intervention:<br/>actual_setting = run_forward(intervention)"]
    InitPaths["Initialize paths[1] with<br/>single-node paths"]
    StepLoop["For each path length step"]
    PathLoop["For each path in paths[step-1]"]
    ChildLoop["For each child of path[-1]"]
    ValueLoop["For each possible value of path[-1]"]
    CreateCounterfact["Create counterfactual:<br/>intervention + {path[-1]: value}"]
    RunCounterfact["counterfactual_setting =<br/>run_forward(counterfactual)"]
    CheckCause{"counterfactual[child]<br/>≠ actual[child]?"}
    MarkCause["Mark as actual cause"]
    AddPath["Add extended path if<br/>actual cause found"]
    CheckEmpty{"paths[step]<br/>empty?"}
    Return["Return paths dict"]
    
    Start --> ActualSetting
    ActualSetting --> InitPaths
    InitPaths --> StepLoop
    StepLoop --> PathLoop
    PathLoop --> ChildLoop
    ChildLoop --> ValueLoop
    ValueLoop --> CreateCounterfact
    CreateCounterfact --> RunCounterfact
    RunCounterfact --> CheckCause
    CheckCause -->|Yes| MarkCause
    MarkCause --> AddPath
    CheckCause -->|No| ValueLoop
    AddPath --> ChildLoop
    ChildLoop --> PathLoop
    PathLoop --> CheckEmpty
    CheckEmpty -->|No| StepLoop
    CheckEmpty -->|Yes| Return
```

**Returns:** Dictionary mapping path lengths to lists of active causal paths.

**Sources:** [pyvene/data_generators/causal_model.py:128-149]()

### Filtering Functions

The `CausalModel` provides factory methods for creating common filter functions:

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_path_maxlen_filter(lengths)` | Filter inputs by maximum causal path length | Filter function |
| `get_partial_filter(partial_setting)` | Filter settings matching partial specification | Filter function |
| `get_specific_path_filter(start, end)` | Filter inputs with specific start→end path | Filter function |

These filters can be passed to `sample_input()` or `generate_factual_dataset()` to enforce constraints.

**Sources:** [pyvene/data_generators/causal_model.py:255-285]()

### Visualization

The `CausalModel` provides NetworkX-based visualization:

- `print_structure(pos, font, node_size)` [pyvene/data_generators/causal_model.py:115-126](): Displays the causal DAG structure
- `print_setting(total_setting, font, node_size)` [pyvene/data_generators/causal_model.py:151-170](): Displays the DAG with variable values

Both methods use Matplotlib and NetworkX for rendering directed graphs with customizable positioning and styling.

**Sources:** [pyvene/data_generators/causal_model.py:115-126](), [pyvene/data_generators/causal_model.py:151-170]()

---

## Integration with Intervention Training

The datasets generated by `CausalModel` are designed to integrate directly with pyvene's intervention training pipeline:

```mermaid
graph LR
    subgraph "Data Generation"
        CM["CausalModel"]
        GenCounterfact["generate_counterfactual_dataset()"]
    end
    
    subgraph "Intervention Training"
        IntervenableModel["IntervenableModel"]
        TrainAlign["train_alignment()"]
        EvalAlign["eval_alignment()"]
    end
    
    subgraph "Neural Network"
        BaseModel["Base PyTorch Model"]
        Forward["Forward Pass"]
    end
    
    CM --> GenCounterfact
    GenCounterfact -->|"source_input_ids,<br/>input_ids,<br/>labels"| IntervenableModel
    IntervenableModel --> TrainAlign
    IntervenableModel --> BaseModel
    BaseModel --> Forward
    Forward --> TrainAlign
    TrainAlign --> EvalAlign
```

The counterfactual dataset format directly matches the input requirements for intervention training:
- `source_input_ids`: Source examples for gathering activations
- `input_ids`: Base examples to intervene on
- `labels`: Target counterfactual outputs
- `base_labels`: Original factual outputs (for computing interchange success)
- `intervention_id`: Integer identifier for multi-intervention training

**Sources:** [pyvene/data_generators/causal_model.py:339-413]()

---

## Usage Example

Complete workflow for generating and using a synthetic dataset:

```python
from pyvene import CausalModel

# 1. Define causal structure
variables = ["X1", "X2", "Y", "Z"]
values = {v: [0, 1] for v in variables}
parents = {
    "X1": [],
    "X2": [],
    "Y": ["X1", "X2"],
    "Z": ["Y"]
}
functions = {
    "X1": lambda: 0,
    "X2": lambda: 1,
    "Y": lambda x1, x2: x1 or x2,
    "Z": lambda y: not y
}

# 2. Initialize model
model = CausalModel(variables, values, parents, functions)

# 3. Generate factual dataset
factual_data = model.generate_factual_dataset(
    size=100,
    device="cuda",
    return_tensors=True
)

# 4. Generate counterfactual dataset
def intervention_id(intervention):
    # Map intervention to integer
    if "Y" in intervention:
        return 0
    return 1

counterfactual_data = model.generate_counterfactual_dataset(
    size=100,
    batch_size=4,
    intervention_id=intervention_id,
    device="cuda",
    return_tensors=True
)

# 5. Use with IntervenableModel (see page 2.1)
# intervenable.train_alignment(counterfactual_data, ...)
```

**Sources:** [pyvene/data_generators/causal_model.py:416-443](), [tests/unit_tests/CausalModelTestCase.py:1-210]()

---

