<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/self-organising-systems · page 3 Evolution Experiments · fetched 2026-11-24 -->

# Evolution Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb](self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb)
- [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb](self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb)
- [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb](self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb)
- [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb](self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb)

</details>



This page documents the experimental frameworks for evolving agent programs in the Biomaker CA system. These experiments implement meta-evolution—optimization of the initial agent program parameters (DNA) that define organism behavior before within-simulation evolution begins.

For information about the core simulation engine that these experiments use, see [Simulation Engine and Step Execution](#2.3). For details about the mutation systems that operate during evolution, see [Mutation and Evolution](#2.4). For details about DNA file handling, see [DNA Persistence and Transfer](#2.5).

## Purpose and Scope

Evolution experiments in Biomaker CA optimize agent programs through three primary approaches:

1. **Automated Meta-Evolution**: Using PGPE (Parameter-exploring Policy Gradients) to optimize DNA parameters
2. **Interactive Evolution**: Human-in-the-loop selection of promising organisms
3. **Configuration Testing**: Statistical evaluation of DNA performance across environments

These experiments operate at a different level than within-simulation evolution. They optimize the *starting conditions* (initial DNA) for entire simulation runs, while within-simulation evolution modifies organism DNA through reproduction and mutation.

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:9-13](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:9-13](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:9-15]()

## Evolution Approaches Overview

```mermaid
graph TB
    subgraph "Meta-Evolution Objectives"
        OBJ1["Population Sustainability<br/>(total agents over time)"]
        OBJ2["Extinction Avoidance<br/>(survival penalty)"]
        OBJ3["Reproduction Success<br/>(successful spawns)"]
        OBJ4["Human Preference<br/>(aesthetic/behavioral)"]
    end
    
    subgraph "Automated Evolution"
        PGPE["PGPE Solver<br/>evojax.algo.PGPE"]
        EVAL["evaluate_biome()<br/>Fitness evaluation function"]
        FITNESS["Fitness Calculation<br/>tot_agents - death_penalty"]
    end
    
    subgraph "Interactive Evolution"
        PARALLEL["Parallel Candidate<br/>Evaluation (N=8)"]
        USER["Human Selection<br/>ipywidgets buttons"]
        MUTATE["Mutation of Selected<br/>mutator.mutate()"]
    end
    
    subgraph "Configuration Testing"
        VMAP["Vectorized Evaluation<br/>vmap(evaluate_biome)"]
        STATS["Statistical Analysis<br/>mean/std of metrics"]
        VIDEO["Video Generation<br/>mediapy.VideoWriter"]
    end
    
    OBJ1 --> EVAL
    OBJ2 --> EVAL
    OBJ3 --> EVAL
    OBJ4 --> USER
    
    PGPE --> EVAL
    EVAL --> FITNESS
    FITNESS --> PGPE
    
    PARALLEL --> USER
    USER --> MUTATE
    MUTATE --> PARALLEL
    
    VMAP --> STATS
    VMAP --> VIDEO
```

**Diagram: Evolution Experiment Architecture**

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:140-236](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:144-307](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:409-522]()

## Core Evaluation Function

All evolution experiments rely on `evaluate_biome()`, a JIT-compiled function that simulates a complete biome lifecycle and returns fitness metrics.

### Function Signature and Implementation

```python
@partial(jit, static_argnames=["config", "agent_logic", "mutator", "n_steps", "n_max_programs"])
def evaluate_biome(key, st_env, config, agent_logic, mutator, n_steps,
                   init_program=None, n_max_programs=128)
```

**Key characteristics:**
- **JIT-compiled** for performance: all arguments except `key`, `st_env`, and `init_program` are static
- **Accumulates population metrics** over the entire simulation duration
- **Returns two values**: `(tot_agents_n, is_extinct)`
- Uses `jax.lax.fori_loop` for efficient iteration

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:150-181](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:436-467]()

### Evaluation Loop Structure

```mermaid
graph LR
    subgraph "evaluate_biome Body Loop"
        INIT["Initialize Programs<br/>agent_logic.initialize<br/>or use init_program"]
        LOOP["fori_loop(0, n_steps)"]
        BODY["body_f(i, carry)"]
        STEP["step_env()<br/>Simulate one step"]
        COUNT["count_agents_f()<br/>Sum agent population"]
        ACCUM["Accumulate tot_agents_n"]
        CHECK["Check extinction<br/>count == 0"]
    end
    
    INIT --> LOOP
    LOOP --> BODY
    BODY --> STEP
    STEP --> COUNT
    COUNT --> ACCUM
    ACCUM --> BODY
    LOOP --> CHECK
```

**Diagram: evaluate_biome Execution Flow**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `key` | `PRNGKey` | Random number generation seed |
| `st_env` | `EnvState` | Starting environment state |
| `config` | `EnvConfig` | Environment configuration |
| `agent_logic` | `AgentLogic` | Neural network architecture |
| `mutator` | `Mutator` | Mutation strategy |
| `n_steps` | `int` | Number of simulation steps |
| `init_program` | `Array` | Initial DNA (optional) |
| `n_max_programs` | `int` | Maximum unique organisms |

**Returns:**
- `tot_agents_n`: Cumulative agent count across all steps
- `is_extinct`: Binary flag indicating population extinction

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:154-181](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:358-385]()

## Automated Meta-Evolution with PGPE

PGPE (Parameter-exploring Policy Gradients) is an evolutionary strategy from the EvoJAX library that optimizes DNA parameters by sampling from a Gaussian distribution and updating based on fitness.

### PGPE Solver Configuration

```python
from evojax.algo import PGPE

solver = PGPE(
    pop_size=32,                      # Population size per generation
    param_size=init_program.shape[0], # DNA dimensionality
    optimizer='adam',                 # Gradient optimizer
    center_learning_rate=0.001,       # Mean update rate
    stdev_learning_rate=0.001,        # Variance update rate
    stdev_max_change=0.002,           # Maximum variance change
    seed=ku[0],                       # Random seed
    init_params=init_program,         # Initial DNA mean
    init_stdev=0.001,                 # Initial variance
)
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:192-219](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:478-505]()

### Fitness Function Design

The fitness function combines multiple objectives:

```python
death_penalty = 1e6 * n_steps // 1000

def v_fitness_f(key, v_params):
    tot_agents_n, num_deaths = vmap(partial(
        evaluate_biome, st_env=st_env, config=config, agent_logic=agent_logic,
        mutator=mutator, n_steps=n_steps, n_max_programs=n_max_programs))(
            jr.split(key, pop_size), init_program=v_params)
    fitness = tot_agents_n - num_deaths * death_penalty
    return fitness
```

**Fitness components:**
1. **Population size**: Total agent count across all timesteps (`tot_agents_n`)
2. **Extinction penalty**: Large negative value if population dies out (`death_penalty`)
3. **Scale**: Death penalty is scaled by simulation length to maintain consistent pressure

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:221-232](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:507-518]()

### Evolution Training Loop

```mermaid
graph TD
    START["Initialize PGPE solver<br/>with random DNA"]
    ASK["solver.ask()<br/>Sample pop_size candidates"]
    EVAL["v_fitness_f()<br/>Evaluate all candidates<br/>in parallel (vmap)"]
    TELL["solver.tell(fitness)<br/>Update distribution"]
    LOG["Log mean/max fitness<br/>Plot progress"]
    CHECK{Converged?}
    EXTRACT["solver.best_params<br/>Extract best DNA"]
    
    START --> ASK
    ASK --> EVAL
    EVAL --> TELL
    TELL --> LOG
    LOG --> CHECK
    CHECK -->|No| ASK
    CHECK -->|Yes| EXTRACT
```

**Diagram: PGPE Training Loop**

**Training parameters commonly used:**
- **Generations**: 30-100 iterations
- **Population size**: 32-64 candidates per generation
- **Evaluation steps**: 1,000-15,000 simulation steps
- **Reduced program count**: 64 programs during evaluation (vs 128 during final runs) for speed

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:239-266](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:532-552]()

### Result Evaluation and Visualization

After training, the best DNA is evaluated statistically:

```python
n_reps = 16
b_tot_agents_n, b_is_extinct = jit(vmap(partial(
    evaluate_biome, st_env=st_env, config=config, agent_logic=agent_logic,
    mutator=mutator, n_steps=n_steps, init_program=solver.best_params)))(
        jr.split(ku, n_reps))
```

Video generation with adaptive frame rates:

```python
programs = jp.repeat(solver.best_params[None,:], N_MAX_PROGRAMS, axis=0)

when_to_double_speed = [100, 200, 300, 400, 500]  # Frame numbers
steps_per_frame = 2  # Initial speed

# Video loop dynamically adjusts steps_per_frame
for i in tqdm.trange(n_frames):
    if i in when_to_double_speed:
        steps_per_frame *= 2
    for j in range(steps_per_frame):
        env, programs = step_env(...)
    video.add_image(make_frame(env, step, steps_per_frame))
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:279-296](), [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:312-373]()

## Interactive Evolution

Interactive evolution replaces automated fitness functions with human aesthetic or behavioral preferences.

### Candidate Generation and Display

```mermaid
graph TB
    subgraph "Initialization"
        INIT["Initialize N_CANDIDATES<br/>random programs<br/>N=8 typical"]
        VENV["Create vectorized<br/>environment states<br/>tree_map with repeat"]
    end
    
    subgraph "Evaluation Phase"
        VSTEP["v_step_env()<br/>Parallel simulation<br/>vmap over candidates"]
        VGRAB["v_grab_images()<br/>Extract video frames<br/>for all candidates"]
        MOSAIC["compose_mosaic()<br/>Tile images in grid<br/>with reproduction counts"]
        SHOW["media.show_video()<br/>Display candidate grid"]
    end
    
    subgraph "Selection Phase"
        BUTTONS["ipywidgets buttons<br/>One per candidate"]
        WAIT["yield_for_change()<br/>Wait for user click"]
        SELECT["Extract chosen_idx<br/>from button.description"]
    end
    
    subgraph "Mutation Phase"
        EXTRACT["Get chosen_program<br/>programs[chosen_idx]"]
        VMUTATE["vmap(mutator.mutate)<br/>Create N new variants"]
        REPEAT["Repeat from<br/>Evaluation Phase"]
    end
    
    INIT --> VENV
    VENV --> VSTEP
    VSTEP --> VGRAB
    VGRAB --> MOSAIC
    MOSAIC --> SHOW
    SHOW --> BUTTONS
    BUTTONS --> WAIT
    WAIT --> SELECT
    SELECT --> EXTRACT
    EXTRACT --> VMUTATE
    VMUTATE --> VSTEP
```

**Diagram: Interactive Evolution Workflow**

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:149-307]()

### Vectorized Environment Execution

The interactive system evaluates multiple candidates in parallel:

```python
# Create vectorized starting environments
v_st_env = tree_map(lambda x: jp.repeat(x[None,:], N_CANDIDATES, axis=0), st_env)

# Vectorized step function
@jit
def v_step_env(key, v_env, programs):
    return vmap(partial(
        step_env, config=config, agent_logic=agent_logic, do_reproduction=True,
        mutate_programs=False, intercept_reproduction=True,
        min_repr_energy_requirement=min_repr_energy_requirement))(
            jr.split(key, N_CANDIDATES), v_env, programs=programs[:,None])
```

**Key features:**
- Uses `tree_map` to replicate environment state for each candidate
- Programs have shape `[N_CANDIDATES, param_size]`
- Returns `[N_CANDIDATES]` reproduction counts for fitness display

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:196-218]()

### User Interface Implementation

```python
# Create UI buttons
button_list = []
for i in range(0, N_CANDIDATES):
    button = widgets.Button(description="agent %d" % (i+1))
    button_list.append(button)

buttons = widgets.VBox([
    widgets.HBox(button_list[:N_CANDIDATES//2]),
    widgets.HBox(button_list[N_CANDIDATES//2:])])

# Generator-based event handling
@yield_for_change(button_list, 'description')
def f():
    while True:
        # Run simulation and display video
        # ...
        x = yield  # Wait for button click
        chosen_idx = int(x.description.split(" ")[-1])-1
        chosen_program = programs[chosen_idx]
        # Mutate and continue
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:245-307]()

### Mosaic Visualization

Candidates are displayed in a grid with metadata:

```python
def compose_mosaic(v_imgs, v_tot_n_successful_repr, selected_idx=None):
    v_pad_imgs = np.pad(v_imgs, ((0,0), (1,1), (1,1), (0,0)), 
                        mode="constant", constant_values=1.)
    wrt_imgs = []
    for i,(pad_img, n_repr) in enumerate(zip(v_pad_imgs, v_tot_n_successful_repr)):
        if i == selected_idx:
            # Green border for selected candidate
            clr = np.array([0., 1., 0.])
            pad_img[0,:] = clr
            pad_img[-1,:] = clr
            pad_img[:,0] = clr
            pad_img[:,-1] = clr
        wrt_imgs.append(pad_text(zoom(pad_img, 3), "N repr: %d" % n_repr))
    return tile2d(wrt_imgs, w=N_CANDIDATES//2)
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:220-235]()

## Configuration Testing and Statistical Analysis

Configuration testing evaluates evolved or pre-existing DNA across multiple random seeds to measure robustness.

### Vectorized Batch Evaluation

```python
n_reps = 16
key = jr.PRNGKey(123)

b_tot_agents_n, b_is_extinct = jit(vmap(partial(
    evaluate_biome, st_env=st_env, config=config, agent_logic=agent_logic,
    mutator=mutator, n_steps=n_steps, init_program=solver.best_params)))(
        jr.split(key, n_reps))

print("Total number of agents", b_tot_agents_n.mean(), b_tot_agents_n.std())
print("Extinction events", b_is_extinct.mean(), b_is_extinct.std())
```

**Metrics collected:**
- **Mean population**: Average `tot_agents_n` across replicates
- **Population variance**: Standard deviation of `tot_agents_n`
- **Extinction rate**: Proportion of runs that go extinct
- **Runtime**: Time required for batch evaluation

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:286-296](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:396-412]()

### Video Generation with Adaptive Speed

All experiment notebooks include video generation utilities:

```python
def visualize_run(key, programs, agent_logic, mutator, st_env, config, n_steps,
                  init_steps_per_frame=2,
                  when_to_double_speed=[100, 500, 1000, 2000, 5000],
                  fps=20,
                  zoom_sz=40):
    env = st_env
    steps_per_frame = init_steps_per_frame
    
    with media.VideoWriter(out_file, shape=frame.shape[:2], fps=fps, crf=18) as video:
        for i in tqdm.trange(n_steps):
            if i in when_to_double_speed:
                steps_per_frame *= 2
            
            key, ku = jr.split(key)
            env, programs = step_env(ku, env, config, agent_logic, programs, 
                                     do_reproduction=True, mutate_programs=True, 
                                     mutator=mutator)
            
            if i % steps_per_frame == 0:
                video.add_image(make_frame(env))
```

**Video parameters:**

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `init_steps_per_frame` | 2-4 | Initial simulation speed |
| `when_to_double_speed` | `[100, 500, 1000, ...]` | Frame numbers to double speed |
| `fps` | 20 | Video playback rate |
| `zoom_sz` | 4-40 | Pixel replication factor |
| `crf` | 18 | Video compression quality |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:109-137](), [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:312-373]()

## Cross-Environment DNA Transfer

Evolved DNA can be adapted to different environment configurations:

```python
from self_organising_systems.biomakerca.agent_logic import adapt_dna_to_different_basic_logic

# Original environment
old_env_and_config = evm.get_env_and_config("persistence", width_type="landscape", h=16)
old_config = old_env_and_config[1]
old_logic = BasicAgentLogic(old_config, minimal_net=False)

# New environment (e.g., with eruption extension)
new_config = get_eruption_config()
new_logic = BasicAgentLogic(new_config, minimal_net=False)

# Adapt DNA to new environment
updated_dna = adapt_dna_to_different_basic_logic(tiny_dna, old_logic, new_logic)
```

This function handles:
- **Environment type changes**: Adding/removing material types (e.g., LAVA, FIRE)
- **Perception size differences**: Different state vector dimensionality
- **Network architecture**: Adjusting weight matrices for new input/output sizes

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:146-172]()

## Small Worlds Evolution

The Small Worlds experiment evolves organisms in constrained environments (h=16) and tests generalization:

### Environment Scaling

```python
ec_id = "persistence"
env_width_type = "landscape"
h = 16  # Small world height (vs standard 72)

env_and_config = evm.get_env_and_config(ec_id, width_type=env_width_type, h=h)
st_env, config = env_and_config
```

**Experiment phases:**
1. **Evolution in small worlds**: Train with h=16 landscapes
2. **Testing at original scale**: Evaluate with h=72
3. **Widening experiments**: Test with w*4 landscape width
4. **Cross-environment transfer**: Adapt to eruption configuration

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:150-173](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1010-1033]()

### Comparison of Multiple Configurations

```python
agent_logics = [
    BasicAgentLogic(config, minimal_net=True),
    BasicAgentLogic(config, minimal_net=False),
    BasicAgentLogic(config, minimal_net=True),
    BasicAgentLogic(config, minimal_net=False)
]

mutators = [
    BasicMutator(sd=1e-2, change_perc=0.2),
    BasicMutator(sd=1e-3, change_perc=0.2),
    RandomlyAdaptiveMutator(init_sd=1e-3, change_perc=0.2),
    RandomlyAdaptiveMutator(init_sd=1e-3, change_perc=0.2),
]

# Run all configurations in parallel, tiled video output
```

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:217-302]()

## Petri Dish Evolution

Petri dish experiments optimize for controlled population sizes:

### Target-Based Fitness

```python
n_agent_target = 50  # Desired population size
min_repr_energy_requirement = (config.dissipation_per_step * 4) + config.specialize_cost * 2

def fitness_f(key, program):
    def body_f(i, carry):
        key, env, fit = carry
        new_env, n_successful_repr = step_env(
            keyused, env, config, agent_logic, program[None,:], 
            do_reproduction=True, mutate_programs=False, 
            intercept_reproduction=True,
            min_repr_energy_requirement=min_repr_energy_requirement)
        
        n_agent_fit = -jp.abs(n_agent_target - count_agents_f(new_env, config.etd))
        repr_fit = n_successful_repr * n_agent_target * 4
        
        fit = fit + n_agent_fit + repr_fit
        return key, new_env, fit
```

**Fitness components:**
1. **Population distance**: Negative absolute difference from target (`-|target - actual|`)
2. **Reproduction bonus**: Reward successful spawns (scaled by target * 4)
3. **No mutation**: Programs remain static (`mutate_programs=False`)

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:1157-1233]()

## Key Code Entities Reference

```mermaid
graph TB
    subgraph "Evolution Loop Functions"
        EVAL["evaluate_biome()<br/>e2e_evolution.ipynb:154"]
        VFIT["v_fitness_f()<br/>e2e_evolution.ipynb:224"]
        COUNT["count_agents_f()<br/>e2e_evolution.ipynb:151"]
    end
    
    subgraph "PGPE Integration"
        PGPE_IMPORT["evojax.algo.PGPE"]
        ASK["solver.ask()"]
        TELL["solver.tell(fitness)"]
        BEST["solver.best_params"]
    end
    
    subgraph "Interactive Evolution"
        VSTEP["v_step_env()<br/>interactive_evolution.ipynb:213"]
        MOSAIC["compose_mosaic()<br/>interactive_evolution.ipynb:220"]
        YIELD["yield_for_change()<br/>interactive_evolution.ipynb:175"]
    end
    
    subgraph "Visualization"
        VIZRUN["visualize_run()<br/>evolving_in_small_worlds.ipynb:109"]
        MAKEFRAME["make_frame()"]
        VIDEOWRITER["mediapy.VideoWriter"]
    end
    
    subgraph "DNA Operations"
        ADAPT["adapt_dna_to_different_basic_logic<br/>agent_logic.py"]
        SAVE["save_dna()<br/>utils.py"]
        LOAD["load_dna()<br/>utils.py"]
    end
    
    EVAL --> VFIT
    COUNT --> EVAL
    
    VFIT --> PGPE_IMPORT
    PGPE_IMPORT --> ASK
    ASK --> TELL
    TELL --> BEST
    
    VSTEP --> MOSAIC
    MOSAIC --> YIELD
    
    VIZRUN --> MAKEFRAME
    MAKEFRAME --> VIDEOWRITER
    
    ADAPT --> SAVE
    LOAD --> ADAPT
```

**Diagram: Key Functions and Their Relationships**

### Function Summary Table

| Function | Location | Parameters | Returns | Purpose |
|----------|----------|------------|---------|---------|
| `evaluate_biome` | All notebooks | `key, st_env, config, agent_logic, mutator, n_steps, init_program, n_max_programs` | `(tot_agents_n, is_extinct)` | Simulate and evaluate fitness |
| `v_fitness_f` | PGPE notebooks | `key, v_params` | `fitness` array | Vectorized fitness for population |
| `count_agents_f` | All notebooks | `env, etd` | `int` | Count living agents |
| `v_step_env` | interactive_evolution | `key, v_env, programs` | `(v_env, v_n_repr)` | Parallel candidate simulation |
| `compose_mosaic` | interactive_evolution | `v_imgs, v_tot_n_successful_repr, selected_idx` | `image` | Tile candidate grid |
| `visualize_run` | evolving_in_small_worlds | `key, programs, agent_logic, mutator, st_env, config, n_steps, ...` | None (saves video) | Generate evolution video |
| `adapt_dna_to_different_basic_logic` | agent_logic.py | `dna, old_logic, new_logic` | `adapted_dna` | Transfer DNA between configs |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:150-181](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:204-235](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:109-137](), [self_organising_systems/biomakerca/examples/notebooks/eruption_example.ipynb:169-171]()

## Experimental Parameters

### Common Configuration Values

| Parameter | Typical Range | Purpose | Location |
|-----------|---------------|---------|----------|
| `N_MAX_PROGRAMS` | 64-256 | Maximum unique organisms | All notebooks |
| `pop_size` | 32-64 | PGPE population size | PGPE notebooks |
| `n_steps` | 1000-15000 | Evaluation duration | All notebooks |
| `death_penalty` | `1e6 * n_steps // 1000` | Extinction cost | PGPE notebooks |
| `center_learning_rate` | 0.001 | PGPE mean update rate | PGPE notebooks |
| `stdev_learning_rate` | 0.001 | PGPE variance update rate | PGPE notebooks |
| `init_stdev` | 0.001 | Initial parameter variance | PGPE notebooks |
| `n_reps` | 16 | Statistical evaluation runs | All notebooks |
| `N_CANDIDATES` | 8 | Interactive evolution options | interactive_evolution |
| `fps` | 20 | Video frame rate | All notebooks |
| `zoom_sz` | 4-40 | Pixel magnification | All notebooks |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/e2e_evolution.ipynb:192-235](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:161-173](), [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:478-505]()

### Environment Size Configurations

| Name | Typical Height | Width Calculation | Use Case |
|------|----------------|-------------------|----------|
| `petri` | 72 | Fixed (circular) | Controlled experiments |
| `landscape` | 72 | `h * 16 / 9` | Standard evolution |
| `small_landscape` | 16-36 | `h * 16 / 9` | Fast iteration |
| `wide` | 72 | `h * 2` | Spatial experiments |
| Custom | Variable | Explicit value | Cross-environment tests |

**Sources:** [self_organising_systems/biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb:157-164](), [self_organising_systems/biomakerca/examples/notebooks/interactive_evolution.ipynb:125-127]()

## Workflow Summary

```mermaid
graph LR
    subgraph "Setup"
        CONFIG["Select ec_id<br/>('persistence', 'pestilence', etc)"]
        LOGIC["Initialize BasicAgentLogic<br/>(minimal or extended)"]
        MUT["Initialize Mutator<br/>(BasicMutator or RandomlyAdaptiveMutator)"]
    end
    
    subgraph "Evolution"
        AUTO["Automated PGPE<br/>30-100 generations"]
        INTER["Interactive Selection<br/>User-driven"]
    end
    
    subgraph "Evaluation"
        STAT["Statistical Testing<br/>vmap(evaluate_biome)"]
        VID["Video Generation<br/>visualize_run()"]
        SAVE["Save DNA<br/>save_dna()"]
    end
    
    subgraph "Transfer"
        ADAPT["Adapt to New Config<br/>adapt_dna_to_different_basic_logic"]
        RETEST["Re-evaluate<br/>in new environment"]
    end
    
    CONFIG --> LOGIC
    LOGIC --> MUT
    MUT --> AUTO
    MUT --> INTER
    AUTO --> STAT
    INTER --> STAT
    STAT --> VID
    VID --> SAVE
    SAVE --> ADAPT
    ADAPT --> RETEST
```

**Diagram: Typical Experiment Workflow**

**Sources:** All referenced notebooks demonstrate variations of this workflow

---

