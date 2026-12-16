<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/self-organising-systems · page 9 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/growing_ca/planaria2_48.png](assets/growing_ca/planaria2_48.png)
- [notebooks/growing_ca.ipynb](notebooks/growing_ca.ipynb)
- [opensource/CONTRIBUTING.md](opensource/CONTRIBUTING.md)
- [self_organising_systems/biomakerca/display_utils.py](self_organising_systems/biomakerca/display_utils.py)
- [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb](self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb)
- [self_organising_systems/biomakerca/extensions/eruption.py](self_organising_systems/biomakerca/extensions/eruption.py)
- [setup.py](setup.py)

</details>



This page provides practical instructions for new users to install the repository, run their first experiments, and understand the output artifacts. It covers the initial setup process and provides pointers to key notebooks organized by research interest.

For detailed documentation of specific systems after getting started, see:
- Biomaker CA core concepts: [Environment System](#2.1), [Agent Logic](#2.2), [Simulation Engine](#2.3)
- Neural CA systems: [Growing CA](#6.1), [Texture CA](#6.2), [MNIST CA](#6.3)
- Evolution experiments: [Small Worlds Evolution](#3.1), [End-to-End Meta-Evolution](#3.2)

---

## Installation and Setup

### System Requirements

The repository contains multiple independent research systems with different framework dependencies:

| System | Framework | Hardware | GPU Required |
|--------|-----------|----------|--------------|
| Biomaker CA | JAX, Haiku, EvoJAX | CPU/GPU | Recommended for evolution |
| Growing CA | TensorFlow 2.x | CPU/GPU | Recommended for training |
| Texture CA | PyTorch | CPU/GPU | Recommended for training |
| MNIST CA | TensorFlow 2.x | CPU/GPU | Recommended for training |
| Transformer ICL | JAX | CPU/GPU | Recommended |
| μNCA | JAX or PyTorch | CPU/GPU | Optional |

Sources: [setup.py:1-24]()

### Installation Methods

**Method 1: Install from GitHub (Biomaker CA - Stable Version)**

For the Biomaker CA system with version pinning:

```bash
pip install --upgrade -e git+https://github.com/google-research/self-organising-systems.git@biomaker-v1.0.0#egg=self_organising_systems&subdirectory=biomakerca
```

This installs the tagged version `biomaker-v1.0.0` which is consistent with the original paper.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:49-54]()

**Method 2: Clone and Install (Development)**

For development or accessing all systems:

```bash
git clone https://github.com/google-research/self-organising-systems.git
cd self-organising-systems
pip install -e .
```

This installs the base package with core dependencies (`evojax`, `mediapy`).

Sources: [setup.py:6-24]()

**Method 3: Notebook-Specific Installation**

Individual notebooks (especially Neural CA systems) include their own installation cells with specific version requirements. Run the installation cell at the top of each notebook.

Sources: [notebooks/growing_ca.ipynb:44-73]()

### Verify Installation

After installation, verify by importing core modules:

```python
# For Biomaker CA
from self_organising_systems.biomakerca import environments as evm
from self_organising_systems.biomakerca.agent_logic import BasicAgentLogic
from self_organising_systems.biomakerca.step_maker import step_env

# Check JAX availability
import jax
print(f"JAX devices: {jax.devices()}")
```

---

## Entry Points by Research Interest

The repository provides different starting notebooks depending on your research focus:

### Research Interest Decision Tree

```mermaid
graph TD
    START["New User:<br/>What interests you?"]
    
    START --> BIO["Evolutionary Biology<br/>Self-Organization"]
    START --> PATTERN["Pattern Generation<br/>Neural CA"]
    START --> ML["Meta-Learning<br/>In-Context Learning"]
    
    BIO --> BIO_Q["What aspect?"]
    BIO_Q --> BIO_RUN["Quick Demo<br/>→ run_configuration.ipynb"]
    BIO_Q --> BIO_EVO["Automated Evolution<br/>→ e2e_evolution.ipynb"]
    BIO_Q --> BIO_INT["Interactive Selection<br/>→ interactive_evolution.ipynb"]
    BIO_Q --> BIO_EXT["Environment Extensions<br/>→ eruption.py"]
    
    PATTERN --> PAT_Q["What task?"]
    PAT_Q --> PAT_GROW["Growing Patterns<br/>→ growing_ca.ipynb"]
    PAT_Q --> PAT_TEX["Texture Synthesis<br/>→ texture_nca_pytorch.ipynb"]
    PAT_Q --> PAT_CLASS["Classification<br/>→ mnist_ca.ipynb"]
    
    ML --> TRANS["Transformer ICL<br/>→ transformers_learn_icl_by_gd/"]
```

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:1-402](), [notebooks/growing_ca.ipynb:1-150]()

### Notebook Quick Reference

| Research Goal | Notebook Path | Key Concepts | Estimated Runtime |
|--------------|---------------|--------------|-------------------|
| **Basic Biomaker CA** | `biomakerca/examples/notebooks/run_configuration.ipynb` | Configuration, simulation, evaluation | 5-10 min |
| **PGPE Meta-Evolution** | `biomakerca/examples/notebooks/e2e_evolution.ipynb` | Fitness functions, automated evolution | 30-60 min |
| **Small Worlds Evolution** | `biomakerca/examples/notebooks/evolving_in_small_worlds.ipynb` | Cross-environment adaptation | 30-60 min |
| **Petri Dish Evolution** | `biomakerca/examples/notebooks/petri_evolution.ipynb` | Constrained environments | 30-60 min |
| **Interactive Evolution** | `biomakerca/examples/notebooks/interactive_evolution.ipynb` | Human-in-the-loop selection | 20-40 min |
| **Growing Neural CA** | `notebooks/growing_ca.ipynb` | Pattern self-assembly, damage recovery | 60-120 min training |
| **Texture Neural CA** | `notebooks/texture_nca_pytorch.ipynb` | Style transfer, VGG loss | 60-120 min training |
| **MNIST Neural CA** | `notebooks/mnist_ca.ipynb` | Self-classifying CA | 60-120 min training |

---

## Running Your First Experiment: Biomaker CA

This walkthrough uses `run_configuration.ipynb` as it demonstrates core Biomaker CA concepts with minimal setup.

### Step 1: Import Core Modules

```python
from self_organising_systems.biomakerca import environments as evm
from self_organising_systems.biomakerca.agent_logic import BasicAgentLogic
from self_organising_systems.biomakerca.mutators import BasicMutator
from self_organising_systems.biomakerca.step_maker import step_env
from self_organising_systems.biomakerca.display_utils import zoom

import jax.random as jr
import jax.numpy as jp
from jax import vmap, jit
import mediapy as media
```

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:64-86]()

### Step 2: Select Configuration and Agent Type

```python
# Choose a predefined environment configuration
ec_id = "persistence"  # Options: 'persistence', 'pestilence', 'collaboration', 'sideways'
env_width_type = "landscape"  # Options: 'wide', 'landscape', 'square', 'petri'

# Get environment and configuration
env_and_config = evm.get_env_and_config(ec_id, width_type=env_width_type)
st_env, config = env_and_config

# Choose agent model complexity
agent_model = "extended"  # Options: 'minimal', 'extended'
agent_logic = BasicAgentLogic(config, minimal_net=agent_model=="minimal")

# Choose mutation strategy
mutator = BasicMutator(sd=1e-3, change_perc=0.2)
```

The `ec_id` parameter selects one of four predefined challenge environments:
- `persistence`: Agents must maintain population over time
- `pestilence`: Rapid environmental changes test adaptability
- `collaboration`: Rewards cooperative behaviors
- `sideways`: Gravity acts sideways, testing spatial adaptation

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:122-136]()

### Step 3: Initialize Agent Programs

```python
key = jr.PRNGKey(42)
N_MAX_PROGRAMS = 128  # Maximum number of unique organisms

# Initialize programs (agent "DNA")
ku, key = jr.split(key)
programs = vmap(agent_logic.initialize)(jr.split(ku, N_MAX_PROGRAMS))

# Initialize mutator state for each program
ku, key = jr.split(key)
programs = vmap(mutator.initialize)(jr.split(ku, programs.shape[0]), programs)
```

The `programs` array contains the neural network parameters for each agent type. The shape is `[N_MAX_PROGRAMS, program_size]` where `program_size` depends on `agent_logic.config`.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:236-238]()

### Step 4: Run Simulation and Generate Video

```python
n_frames = 500
steps_per_frame = 2
when_to_double_speed = [100, 200, 300, 400, 500]
fps = 20
zoom_sz = 4

env = st_env
step = 0

out_file = "video.mp4"
with media.VideoWriter(out_file, shape=(env[0].shape[0]*zoom_sz, env[0].shape[1]*zoom_sz), fps=fps, crf=18) as video:
    for i in range(n_frames):
        if i in when_to_double_speed:
            steps_per_frame *= 2
        
        for j in range(steps_per_frame):
            step += 1
            key, ku = jr.split(key)
            env, programs = step_env(
                ku, env, config, agent_logic, programs, 
                do_reproduction=True,
                mutate_programs=True, 
                mutator=mutator)
        
        # Capture frame
        frame_img = zoom(evm.grab_image_from_env(env, config), zoom_sz)
        video.add_image(frame_img)

media.show_video(media.read_video(out_file))
```

The simulation accelerates by doubling `steps_per_frame` at specified intervals, allowing long evolutionary timescales to be visualized efficiently.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:256-273]()

### Simulation Flow Diagram

```mermaid
graph LR
    INIT["Initialize:<br/>st_env, programs,<br/>config, agent_logic,<br/>mutator"]
    
    LOOP_START["For each frame"]
    
    STEP["step_env()<br/>Execute agents,<br/>physics, reproduction"]
    
    MUTATE["Mutate offspring<br/>using mutator"]
    
    UPDATE["Update env<br/>and programs"]
    
    CAPTURE["Capture frame:<br/>evm.grab_image_from_env()"]
    
    ZOOM["zoom() for<br/>visualization"]
    
    VIDEO["Add to<br/>media.VideoWriter"]
    
    INIT --> LOOP_START
    LOOP_START --> STEP
    STEP --> MUTATE
    MUTATE --> UPDATE
    UPDATE --> CAPTURE
    CAPTURE --> ZOOM
    ZOOM --> VIDEO
    VIDEO --> LOOP_START
```

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:242-273](), [self_organising_systems/biomakerca/step_maker.py]()

---

## Understanding Output Artifacts

### Video Output Structure

The simulation generates MP4 videos with the following characteristics:

| Property | Value | Controlled By |
|----------|-------|---------------|
| Format | MP4 (H.264) | `media.VideoWriter` |
| Frame Rate | 20 fps (typical) | `fps` parameter |
| Resolution | `(h*zoom_sz, w*zoom_sz)` | `zoom_sz` parameter |
| Compression | CRF 18 (high quality) | `crf` parameter |
| Color Encoding | RGB, material-type dependent | `config.etd.type_to_rgb_fn` |

**Frame Content:**
- Each pixel represents one grid cell
- Color indicates material type (AIR, EARTH, AGENT types)
- Brightness encodes cell state (energy, age, structural integrity)

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:256-258](), [self_organising_systems/biomakerca/display_utils.py:70-73]()

### Environment State Components

After running `step_env()`, the environment tuple contains:

```python
env = (type_grid, state_grid, agent_id_grid)

# type_grid: shape (h, w), dtype int32
# Each value maps to a material type (VOID=0, EARTH, AIR, AGENT_*, etc.)

# state_grid: shape (h, w, env_state_size), dtype float32
# Channels: [energy_0, energy_1, ..., age, integrity, specialization_progress, ...]

# agent_id_grid: shape (h, w), dtype uint32
# Maps each agent cell to its program index in the programs array
```

Sources: [self_organising_systems/biomakerca/environments.py]()

### Program (DNA) Structure

The `programs` array stores agent genotypes:

```python
# Shape: (N_MAX_PROGRAMS, program_size)
# For BasicAgentLogic with minimal_net=False:
#   program_size = number of neural network parameters
# For BasicMutator:
#   Each program also contains mutator state (mutation rates)

# Extract a living program after simulation:
aid_flat = env.agent_id_grid.flatten()
is_agent_flat = config.etd.is_agent_fn(env.type_grid).flatten().astype(jp.float32)
n_alive_per_id = jax.ops.segment_sum(is_agent_flat, aid_flat, num_segments=N_MAX_PROGRAMS)
alive_programs = programs[n_alive_per_id > 0]
```

Programs can be saved/loaded for future experiments or cross-environment testing.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:348-356]()

### Evaluation Metrics

The `evaluate_biome()` function computes fitness metrics:

```python
@jit
def evaluate_biome(key, st_env, config, agent_logic, mutator, n_steps, init_program=None):
    # Returns:
    # tot_agents_n: int - Sum of agent count over all steps
    # is_extinct: int - 1 if population died, 0 if survived
    pass
```

**Typical Usage:**
```python
n_steps = 1000
n_reps = 16  # Statistical repetitions

b_tot_agents_n, b_is_extinct = jit(vmap(partial(
    evaluate_biome, st_env=st_env, config=config, agent_logic=agent_logic,
    mutator=mutator, n_steps=n_steps)))(jr.split(key, n_reps), init_program=programs[0:n_reps])

print(f"Average agents: {b_tot_agents_n.mean():.1f}")
print(f"Extinction rate: {b_is_extinct.mean():.2%}")
```

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:300-327](), [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:358-366]()

---

## System-Specific Quick Starts

### Growing Neural CA

For pattern generation experiments:

```python
# Key setup from growing_ca.ipynb
TARGET_EMOJI = "🦎"
CHANNEL_N = 16
EXPERIMENT_TYPE = "Regenerating"  # Options: "Growing", "Persistent", "Regenerating"

# Load target
target_img = load_emoji(TARGET_EMOJI)

# Initialize model
ca = CAModel(channel_n=CHANNEL_N, fire_rate=0.5)

# Training loop with SamplePool
pool = SamplePool(x=np.repeat(seed[None, ...], POOL_SIZE, 0))
for i in range(8000):
    batch = pool.sample(BATCH_SIZE)
    x, loss = train_step(batch.x)
    batch.x[:] = x
    batch.commit()
```

**Output Artifacts:**
- Trained model weights: `train_log/XXXX` (TensorFlow checkpoint)
- Model JSON: `train_log/XXXX.json` (TensorFlow.js export)
- Video: Growing pattern over time

Sources: [notebooks/growing_ca.ipynb:158-176](), [notebooks/growing_ca.ipynb:225-268](), [notebooks/growing_ca.ipynb:430-476]()

### Texture Neural CA (PyTorch)

For texture synthesis:

```python
# Uses PyTorch instead of TensorFlow
import torch

# Load target texture
target_img = load_texture("path/to/texture.jpg")

# Initialize CA with perception
ca_model = CAModel(channel_n=16, fire_rate=0.5)

# VGG-based perceptual loss
style_loss = VGGPerceptualLoss()

# Training with sliced optimal transport
for step in range(training_steps):
    x = ca_model(x)
    loss = style_loss(x, target_img)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
```

**Output Artifacts:**
- PyTorch model: `.pth` checkpoint
- WebGL demo export: Custom format for browser
- Generated textures: PNG images

Sources: [notebooks/texture_nca_pytorch.ipynb]()

### Running Eruption Extension

For testing evolved agents against environmental catastrophes:

```python
from self_organising_systems.biomakerca.extensions import eruption

# Get eruption-specific configuration
config = eruption.get_eruption_config()

# Create eruption environment (includes LAVA and FIRE materials)
env = eruption.create_eruption_env(h=10, config=config)

# Load a pre-evolved program
init_program = jp.load("saved_dna.npy")

# Test with increasing lava frequency
eruption.test_freq_lava(
    key, env, config, init_program, agent_logic, mutator, zoom_sz=8)

# Or test with wave lava pattern
eruption.test_wave_lava(
    key, env, config, init_program, agent_logic, mutator, zoom_sz=8)
```

**Output Artifacts:**
- Video showing survival/extinction under lava stress
- Console output: Maximum survived lava frequency

Sources: [self_organising_systems/biomakerca/extensions/eruption.py:246-252](), [self_organising_systems/biomakerca/extensions/eruption.py:374-464](), [self_organising_systems/biomakerca/extensions/eruption.py:467-577]()

---

## Common Configuration Patterns

### Adaptive Frame Rate for Long Simulations

```python
# Accelerate video as simulation progresses
when_to_double_speed = [100, 200, 300, 400, 500]  # Frame numbers
steps_per_frame = 2  # Initial speed

for frame_i in range(n_frames):
    if frame_i in when_to_double_speed:
        steps_per_frame *= 2
    
    for _ in range(steps_per_frame):
        env, programs = step_env(...)
```

This keeps video length manageable while capturing both early dynamics (slow) and late-stage evolution (fast).

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:227-229](), [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:260-263]()

### Custom Environment Configurations

```python
import copy

# Start with a base configuration
config = evm.get_env_and_config("persistence", width_type="petri").config

# Create a new copy (required for JIT recompilation)
config = copy.copy(config)

# Modify parameters
config.struct_integrity_cap = 100
config.max_lifetime = 500
config.dissipation_per_step = config.dissipation_per_step * 2

# If changing agent_state_size, also update env_state_size
config.agent_state_size = 4
config.env_state_size = config.agent_state_size + 4
```

**Important:** Creating a new config object triggers recompilation of JIT-compiled functions like `step_env`.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:168-192]()

### Extracting and Reusing Evolved Programs

```python
# After simulation, extract living programs
aid_flat = env.agent_id_grid.flatten()
is_agent_flat = config.etd.is_agent_fn(env.type_grid).flatten().astype(jp.float32)
n_alive_per_id = jax.ops.segment_sum(is_agent_flat, aid_flat, num_segments=N_MAX_PROGRAMS)
alive_programs = programs[n_alive_per_id > 0]

# Save for later use
jp.save("evolved_programs.npy", alive_programs)

# Load and use in new simulation
loaded_programs = jp.load("evolved_programs.npy")
programs = jp.repeat(loaded_programs[0:1], N_MAX_PROGRAMS, axis=0)
```

This enables transfer learning: evolve in one environment, test in another.

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:348-356]()

---

## Troubleshooting Common Issues

### JAX Device Errors

**Problem:** `RuntimeError: No GPU/TPU found`

**Solution:** JAX defaults to CPU. To use GPU:
```bash
pip install --upgrade "jax[cuda]" -f https://storage.googleapis.com/jax-releases/jax_cuda_releases.html
```

Verify with:
```python
import jax
print(jax.devices())  # Should show [cuda(id=0)] or similar
```

### Out of Memory During Evolution

**Problem:** `RuntimeError: RESOURCE_EXHAUSTED: Out of memory`

**Solution:** Reduce parallelism:
```python
# In evolution experiments
n_reps = 8  # Instead of 16
POOL_SIZE = 512  # Instead of 1024 (for Neural CA)
```

Or enable XLA memory fraction:
```python
import os
os.environ['XLA_PYTHON_CLIENT_MEM_FRACTION'] = '0.8'
```

### Video Not Displaying in Notebook

**Problem:** `media.show_video()` shows no output

**Solution:** 
1. Check if file was created: `ls -lh video.mp4`
2. Use explicit display:
   ```python
   from IPython.display import Video
   Video("video.mp4", embed=True)
   ```
3. Verify mediapy installation: `pip install --upgrade mediapy`

### Slow Simulation Speed

**Problem:** Simulation runs slower than expected

**Solution:**
1. Ensure JIT compilation completed (first run is slow)
2. Check if running on GPU:
   ```python
   print(jax.default_backend())  # Should be 'gpu' or 'cuda'
   ```
3. Reduce environment size:
   ```python
   env_width_type = "petri"  # Smaller than "landscape"
   ```
4. Disable video generation for pure simulation:
   ```python
   # Run without video
   for i in range(n_steps):
       env, programs = step_env(...)
   ```

Sources: [self_organising_systems/biomakerca/examples/notebooks/run_configuration.ipynb:256-273]()

---

## Next Steps by Research Track

### For Evolutionary Biology Research

After completing `run_configuration.ipynb`:

1. **Automated Meta-Evolution**: [End-to-End Meta-Evolution](#3.2) - Use PGPE to evolve initial DNA
2. **Cross-Environment Testing**: [Small Worlds Evolution](#3.1) - Evolve in simple environments, test in complex ones
3. **Human-Guided Evolution**: [Interactive Evolution](#3.4) - Select interesting behaviors manually
4. **Understanding Evolution Mechanics**: [Mutation and Evolution](#2.4) - Deep dive into mutation strategies
5. **Custom Extensions**: [Eruption Extension](#4.1) - Add new materials and environmental challenges

### For Pattern Generation Research

After completing `growing_ca.ipynb`:

1. **Texture Synthesis**: [Texture Generation CA](#6.2) - Style transfer with Neural CA
2. **Classification Tasks**: [MNIST Classification CA](#6.3) - Self-organizing classifiers
3. **Minimal Implementation**: [μNCA](#6.4) - Understand core NCA mechanics
4. **Training Strategies**: [Training Pool Strategies](#8.3) - Curriculum learning patterns
5. **Web Deployment**: Export to TensorFlow.js for interactive demos

### For Meta-Learning Research

After completing Transformer ICL notebooks:

1. **Token Construction**: [Token Construction Experiments](#7.1) - Compare tokenization strategies
2. **Non-Linear Tasks**: [Non-Linear Regression Tasks](#7.2) - Test on harder problems
3. **Gradient Analysis**: Examine how transformers simulate gradient descent

### For System Architecture Understanding

To understand the codebase structure:

1. **Core Infrastructure**: [JAX Performance Optimization](#8.1) - Learn JIT, vmap, efficient computation
2. **Visualization Patterns**: [Video Generation and Visualization](#8.2) - Reusable video utilities
3. **Environment Design**: [Environment System](#2.1) - Create custom environments
4. **Agent Behavior**: [Agent Logic and Behavior](#2.2) - Design agent decision-making

---

## Key Code Entry Points Reference

| Component | Primary File | Key Function/Class |
|-----------|--------------|-------------------|
| **Biomaker Simulation** | `step_maker.py` | `step_env()` |
| **Environment Creation** | `environments.py` | `get_env_and_config()`, `EnvConfig` |
| **Agent Intelligence** | `agent_logic.py` | `BasicAgentLogic` |
| **Mutation** | `mutators.py` | `BasicMutator`, `RandomlyAdaptiveMutator` |
| **Fitness Evaluation** | Example notebooks | `evaluate_biome()` (defined in notebooks) |
| **Video Generation** | `display_utils.py` | `zoom()`, `add_text_to_img()` |
| **Growing CA Model** | `growing_ca.ipynb` | `CAModel` class |
| **Texture CA Model** | `texture_nca_pytorch.ipynb` | `CAModel` (PyTorch version) |
| **MNIST CA Model** | `mnist_ca.ipynb` | `CAModel` (classification) |
| **Eruption Extension** | `extensions/eruption.py` | `EruptionTypeDef`, `lava_cell_op()`, `fire_cell_op()` |
| **PGPE Meta-Evolution** | `e2e_evolution.ipynb`, `petri_evolution.ipynb` | Uses EvoJAX PGPE solver |

Sources: [self_organising_systems/biomakerca/step_maker.py](), [self_organising_systems/biomakerca/environments.py](), [self_organising_systems/biomakerca/agent_logic.py](), [self_organising_systems/biomakerca/mutators.py](), [self_organising_systems/biomakerca/display_utils.py](), [self_organising_systems/biomakerca/extensions/eruption.py:1-578](), [notebooks/growing_ca.ipynb:225-268]()

---

## Additional Resources

- **Repository README**: [README.md:1-6]() - Links to published articles
- **Original Biomaker CA Paper**: Referenced in notebook headers (arXiv:2307.09320)
- **Growing Neural CA Article**: http://distill.pub/2020/growing-ca
- **License**: Apache 2.0 - [LICENSE:1-202]()
- **Contributing Guidelines**: [opensource/CONTRIBUTING.md:1-29]()

For detailed technical documentation of each system component, refer to the specific wiki pages linked throughout this guide.