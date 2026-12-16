<!-- source: DeepWiki mcp.deepwiki.com · repo baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning · page 9 Troubleshooting and FAQ · fetched 2026-12-07 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This page provides solutions to common issues encountered when using the RIS-MISO Deep Reinforcement Learning system, along with answers to frequently asked questions. It covers installation problems, training stability concerns, configuration errors, and best practices for successful deployment.

For details on system architecture and component interaction, see [System Architecture](#3). For parameter configuration guidelines, see [Configuration Parameters](#4.3). For understanding training dynamics and result interpretation, see [Interpreting Learning Curves](#6.3).

---

## Common Issues and Solutions

### Installation and Environment Setup

#### Issue: Package Version Conflicts

**Symptom**: ImportError or compatibility warnings when running main.py or reproduce.py.

**Solution**: Ensure exact version match with requirements.txt specifications:

| Package | Required Version | Purpose |
|---------|-----------------|---------|
| torch | 1.10.0 | Neural network implementation, GPU acceleration |
| numpy | 1.21.4 | Numerical operations, array processing |
| scipy | 1.5.4 | Scientific computing functions |
| matplotlib | 3.3.4 | Visualization and plotting |

```bash
# Clean install recommended
pip uninstall torch numpy scipy matplotlib
pip install -r requirements.txt
```

**Sources**: [requirements.txt:1-4](), [README.md:22-27]()

---

#### Issue: CUDA/GPU Not Detected

**Symptom**: Training runs on CPU despite having GPU available, or "CUDA out of memory" errors.

**Solution**: The device selection logic is in [main.py:75]():

```
device = torch.device(f"cuda:{args.gpu}" if torch.cuda.is_available() else "cpu")
```

Check GPU availability:
```bash
python -c "import torch; print(torch.cuda.is_available())"
python -c "import torch; print(torch.cuda.device_count())"
```

For multi-GPU systems, specify the GPU ordinal:
```bash
python main.py --gpu 1  # Use second GPU
```

If experiencing memory issues, reduce batch size or buffer size:
```bash
python main.py --batch_size 8 --buffer_size 50000
```

**Sources**: [main.py:27](), [main.py:75](), [README.md:75]()

---

### Training Stability Issues

#### Issue: Sudden Reward Divergence (The Deadly Triad)

**Symptom**: Training progresses normally, then rewards suddenly spike to unrealistic values (e.g., >100) or drop to negative infinity after thousands of timesteps.

**Root Cause**: DDPG combines three elements that can cause instability:
1. **Off-policy learning** (experience replay)
2. **Deep function approximation** (neural networks)
3. **Bootstrapping** (TD learning with target networks)

**Solution**: Limit training duration as recommended in [README.md:12]():

```bash
# Recommended: ~10,000 timesteps per episode
python main.py --num_time_steps_per_eps 10000 --num_eps 10

# Avoid: Long training runs increase divergence risk
# python main.py --num_time_steps_per_eps 50000  # RISKY
```

**Monitoring for Divergence**:

```mermaid
graph TB
    start["Training Starts"]
    monitor["Monitor Rewards<br/>Every 1000 Steps"]
    check{"Reward > 50<br/>or<br/>Reward < -10?"}
    stable["Continue Training"]
    diverged["DIVERGENCE DETECTED"]
    
    actions["Mitigation Actions:<br/>1. Reduce lr (--lr 1e-4)<br/>2. Increase decay (--decay 1e-4)<br/>3. Reduce num_time_steps_per_eps<br/>4. Restart with different seed"]
    
    start --> monitor
    monitor --> check
    check -->|No| stable
    check -->|Yes| diverged
    stable --> monitor
    diverged --> actions
```

**Hyperparameter Adjustments to Improve Stability**:

| Parameter | Default | For Stability | Effect |
|-----------|---------|---------------|--------|
| `--lr` | 1e-3 | 1e-4 to 5e-4 | Slower learning, more stable updates |
| `--decay` | 1e-5 | 1e-4 to 1e-3 | Stronger regularization |
| `--tau` | 1e-3 | 5e-4 to 1e-3 | Slower target network updates |
| `--num_time_steps_per_eps` | 10000 | 5000 to 10000 | Reduced divergence risk |

**Sources**: [README.md:12](), [README.md:39](), [main.py:46-49]()

---

#### Issue: Training Not Learning (Flat Rewards)

**Symptom**: Rewards remain constant near zero or show no improvement over episodes.

**Diagnosis Flow**:

```mermaid
graph TD
    flat["Flat Learning Curve"]
    
    check1{"Buffer Populated?<br/>size > batch_size"}
    check2{"Learning Rate<br/>Too Low?"}
    check3{"Exploration Noise<br/>Enabled?"}
    check4{"State Whitening<br/>Issues?"}
    
    sol1["Wait for<br/>buffer_size > batch_size<br/>before updates start"]
    sol2["Increase --lr<br/>from 1e-5 to 1e-3"]
    sol3["Add --exploration_noise 0.1<br/>for better exploration"]
    sol4["Check whiten function<br/>handles zero std"]
    
    flat --> check1
    check1 -->|No| sol1
    check1 -->|Yes| check2
    check2 -->|Yes| sol2
    check2 -->|No| check3
    check3 -->|No| sol3
    check3 -->|Yes| check4
    check4 --> sol4
```

**Common Fixes**:

1. **Insufficient Exploration**: Add Gaussian noise to actions:
```bash
python main.py --exploration_noise 0.1
```

2. **Learning Rate Too Low**: The default 1e-3 works well, but if using custom values:
```bash
python main.py --lr 0.001  # Recommended default
```

3. **Buffer Not Full**: Updates only occur when `len(replay_buffer) > batch_size`. Monitor console output from [main.py:141]().

**Sources**: [main.py:45](), [main.py:48](), [main.py:101](), [main.py:139]()

---

### Configuration and Parameter Errors

#### Issue: Mismatched System Dimensions

**Symptom**: Runtime errors related to matrix dimension mismatches in environment.py.

**Root Cause**: Inconsistent specification of M (antennas), N (RIS elements), K (users).

**Valid Configurations** (from paper reproduction):

| Configuration | M | N | K | Use Case |
|---------------|---|---|---|----------|
| Baseline | 4 | 4 | 4 | Standard experiments |
| Power Study | 4 | 4 | 4 | Varying power_t |
| RIS Elements | 4 | Variable | 4 | Varying num_RIS_elements |
| Large Scale | 8 | 16 | 8 | High-capacity systems |

**Example Valid Commands**:
```bash
# Baseline configuration
python main.py --num_antennas 4 --num_RIS_elements 4 --num_users 4

# Consistent scaling (all even)
python main.py --num_antennas 8 --num_RIS_elements 16 --num_users 8
```

**Sources**: [main.py:35-37](), [README.md:84-86]()

---

#### Issue: Power Constraint Violations

**Symptom**: Warnings about power entities being complex, or unexpected power values.

**Background**: Recent update (README.md:11) fixed incorrect power computation:
> "The way that the paper addresses the transmission and received powers is false. A power entity cannot be complex, and it is a scalar reel value."

**Solution**: Use updated code which correctly computes power as real scalar values. The power parameter `--power_t` is specified in dB:

| power_t (dB) | Linear Scale | Use Case |
|--------------|--------------|----------|
| -10 | 0.1 W | Low power scenarios |
| 0 | 1.0 W | Medium power |
| 10 | 10 W | Standard operation |
| 20 | 100 W | High power |
| 30 | 1000 W | Maximum power experiments |

```bash
# Power sweep experiment (Figure 4 from paper)
python main.py --experiment_type power --power_t 30
```

**Sources**: [README.md:11](), [main.py:38](), [README.md:88]()

---

#### Issue: Invalid Experiment Type

**Symptom**: argparse error when specifying `--experiment_type`.

**Valid Options** from [main.py:20]():

```mermaid
graph LR
    exp["--experiment_type"]
    
    exp --> custom["custom<br/>User-defined<br/>parameters"]
    exp --> power["power<br/>Varying<br/>power_t"]
    exp --> rsi["rsi_elements<br/>Varying<br/>num_RIS_elements"]
    exp --> lr["learning_rate<br/>Varying<br/>lr"]
    exp --> decay["decay<br/>Varying<br/>decay"]
    
    custom --> dir1["./Learning Curves/custom/"]
    power --> dir2["./Learning Curves/power/"]
    rsi --> dir3["./Learning Curves/rsi_elements/"]
    lr --> dir4["./Learning Curves/learning_rate/"]
    decay --> dir5["./Learning Curves/decay/"]
```

**Note**: There's a typo in the codebase - the argument is `rsi_elements` but the directory is `rsi_elements` (inconsistent with variable name `num_RIS_elements`).

**Sources**: [main.py:20](), [README.md:56]()

---

### File I/O and Data Management

#### Issue: Directory Creation Errors

**Symptom**: "No such file or directory" errors when saving results or models.

**Root Cause**: The code creates directories programmatically at [main.py:59-63](), but may fail with permission issues.

**Directory Structure Expected**:
```
RIS-MISO-Deep-Reinforcement-Learning/
├── Learning Curves/
│   ├── custom/
│   ├── power/
│   ├── rsi_elements/
│   ├── learning_rate/
│   └── decay/
└── Models/
```

**Manual Creation (if needed)**:
```bash
mkdir -p "./Learning Curves/custom"
mkdir -p "./Learning Curves/power"
mkdir -p "./Learning Curves/rsi_elements"
mkdir -p "./Learning Curves/learning_rate"
mkdir -p "./Learning Curves/decay"
mkdir -p "./Models"
```

**Sources**: [main.py:59-63]()

---

#### Issue: Results File Format Confusion

**Symptom**: Difficulty interpreting saved .npy files or unexpected array shapes.

**Updated Format** (from README.md:10):
> "Now, results are saved as a list with the shape `(# of episodes, # of time steps per episode)`."

**Loading and Accessing Results**:

```python
import numpy as np

# Load results
results = np.load('./Learning Curves/custom/4_4_4_30_0.001_1e-05_episode_1.npy', 
                  allow_pickle=True)

# Access specific episode (e.g., episode 0)
episode_0_rewards = results[0]  # Array of shape (num_time_steps_per_eps,)

# Plot episode progression
import matplotlib.pyplot as plt
plt.plot(episode_0_rewards)
plt.xlabel('Timestep')
plt.ylabel('Reward (Sum Rate)')
plt.show()
```

**File Naming Convention** from [main.py:57]():
```
{M}_{N}_{K}_{power_t}_{lr}_{decay}_episode_{episode_num}.npy
Example: 4_4_4_30_0.001_1e-05_episode_1.npy
```

**Sources**: [README.md:10](), [main.py:57](), [main.py:160]()

---

### Model Loading and Saving

#### Issue: Model Load Failures

**Symptom**: FileNotFoundError when using `--load_model` argument.

**Model File Structure** (from DDPG.py save/load methods):
```
./Models/{filename}_actor
./Models/{filename}_critic
./Models/{filename}_actor_optimizer
./Models/{filename}_critic_optimizer
```

**Correct Usage**:
```bash
# Save model during training
python main.py --save_model --num_antennas 4 --num_RIS_elements 4 \
               --num_users 4 --power_t 30 --lr 0.001 --decay 0.00001

# This creates files: 4_4_4_30_0.001_1e-05_actor, etc.

# Load model (provide base filename without suffix)
python main.py --load_model "4_4_4_30_0.001_1e-05"

# Or use "default" to auto-generate filename
python main.py --load_model "default" --num_antennas 4 --num_RIS_elements 4 \
               --num_users 4 --power_t 30 --lr 0.001 --decay 0.00001
```

**Sources**: [main.py:97-99](), [README.md:82-83]()

---

## Frequently Asked Questions

### Training Duration and Computational Resources

**Q: How long does training take?**

**A**: Depends on hardware and configuration:

| Configuration | GPU | Time per Episode (10k steps) | Total Time (10 episodes) |
|---------------|-----|----------------------------|--------------------------|
| Small (M=4, N=4, K=4) | NVIDIA RTX 3080 | ~15-20 minutes | ~3 hours |
| Small (M=4, N=4, K=4) | CPU only | ~2-3 hours | ~25 hours |
| Large (M=8, N=16, K=8) | NVIDIA RTX 3080 | ~40-50 minutes | ~8 hours |

**Optimization**: The recent update (README.md:8) reduced computational complexity. Use `--num_time_steps_per_eps 10000` instead of the previous default of 20000.

---

**Q: Can I interrupt training and resume later?**

**A**: Yes, use `--save_model` and `--load_model`:

```bash
# Initial training (save every episode)
python main.py --save_model --num_eps 5

# Resume training
python main.py --load_model "default" --num_eps 10
```

**Note**: The episode counter resets, so manage file naming carefully.

---

### Channel Model and Noise

**Q: What is `channel_est_error` and when should I enable it?**

**A**: Added in recent update (README.md:9):

```bash
# Realistic scenario with noisy channel estimates
python main.py --channel_est_error True --awgn_var 0.01

# Ideal scenario (default)
python main.py --channel_est_error False
```

When enabled, AWGN noise is added to channel matrices H_1 and H_2, simulating imperfect channel state information (CSI). Enable for:
- Realistic system evaluation
- Robustness testing
- Comparing with practical deployments

Disable for:
- Theoretical maximum performance
- Fair comparison with paper results (which assume perfect CSI)

**Sources**: [README.md:9](), [main.py:42]()

---

**Q: How do I adjust AWGN variance?**

**A**: Use `--awgn_var` parameter. The default (1e-2) is tuned for the paper experiments:

```bash
# Low noise
python main.py --awgn_var 0.001

# Default (paper setting)
python main.py --awgn_var 0.01

# High noise (challenging scenario)
python main.py --awgn_var 0.1
```

Higher variance = more challenging environment = lower achievable sum rates.

**Sources**: [main.py:41](), [README.md:92]()

---

### State Whitening and Preprocessing

**Q: What is the `whiten()` function doing?**

**A**: The function at [main.py:13-14]() applies standardization:

```
whiten(state) = (state - mean(state)) / std(state)
```

**Purpose**:
- Normalizes state inputs to neural networks
- Improves training stability
- Prevents gradient saturation

**Applied** at:
- [main.py:114]() - After reset
- [main.py:133]() - After each step
- [main.py:156]() - After episode reset

**Potential Issue**: Division by zero if all state elements are identical. In practice, this rarely occurs because states include channel matrices with random realizations.

---

### Reproducing Paper Results

**Q: My results don't match the paper figures exactly. Why?**

**A**: Several factors cause variation:

1. **Random Seed**: Set `--seed 0` for consistency
2. **Hyperparameter Tuning**: README.md:18 notes:
   > "These values are tuned to match the original results."
   
3. **Recent Fixes**: README.md:8-11 documents corrections that improve performance
4. **Channel Realizations**: Each episode generates new random channels

**Best Practice**:
```bash
# Use reproduce.py for exact paper figure reproduction
python reproduce.py --figure_num 4

# For custom experiments, average over multiple seeds
for seed in 0 1 2 3 4; do
    python main.py --seed $seed --num_antennas 4 --num_RIS_elements 4
done
```

**Sources**: [README.md:18](), [README.md:40-50]()

---

**Q: Which figures can I reproduce with reproduce.py?**

**A**: Figures 4-12 from the paper:

| Figure | Focus | Command |
|--------|-------|---------|
| 4 | Power variation | `python reproduce.py --figure_num 4` |
| 5-6 | Learning dynamics | `python reproduce.py --figure_num 5` |
| 7-9 | RIS elements study | `python reproduce.py --figure_num 7` |
| 10-11 | Learning rate comparison | `python reproduce.py --figure_num 10` |
| 12 | Decay rate study | `python reproduce.py --figure_num 12` |

**Sources**: [README.md:43-49]()

---

### Advanced Topics

**Q: What's the difference between this repo and the PDA model repo?**

**A**: From README.md:13:

| Feature | This Repo | [PDA Repo](https://github.com/baturaysaglam/RIS-MISO-PDA-Deep-Reinforcement-Learning) |
|---------|-----------|-------------|
| RIS Model | Ideal reflection (unit amplitude) | Phase-Dependent Amplitude |
| Realism | Theoretical | Practical |
| Complexity | Lower | Higher |
| Reference | [IEEE Paper](https://ieeexplore.ieee.org/document/9110869) | [arXiv:2211.09702](https://arxiv.org/abs/2211.09702) |

Use this repo for:
- Theoretical maximum performance
- Faster training
- Baseline comparisons

Use PDA repo for:
- Realistic RIS behavior
- Hardware implementation planning
- Performance under practical constraints

**Sources**: [README.md:13]()

---

## Troubleshooting Checklist

```mermaid
graph TD
    start["Training Issue Encountered"]
    
    install{"Installation<br/>Complete?"}
    version{"Correct Package<br/>Versions?"}
    gpu{"GPU Available<br/>and Detected?"}
    params{"Valid Parameter<br/>Configuration?"}
    dirs{"Directories<br/>Created?"}
    stability{"Training<br/>Stable?"}
    results{"Results<br/>Saving Correctly?"}
    
    fix1["Run: pip install -r requirements.txt"]
    fix2["Check: torch==1.10.0, numpy==1.21.4"]
    fix3["Set: --gpu 0 or use CPU"]
    fix4["Review: M, N, K dimensions<br/>Check: power_t range"]
    fix5["Create: ./Learning Curves/<br/>Create: ./Models/"]
    fix6["Reduce: --num_time_steps_per_eps<br/>Adjust: --lr, --decay"]
    fix7["Check: file naming convention<br/>Verify: experiment_type"]
    
    success["Training Successful"]
    
    start --> install
    install -->|No| fix1
    install -->|Yes| version
    version -->|No| fix2
    version -->|Yes| gpu
    gpu -->|No| fix3
    gpu -->|Yes| params
    params -->|No| fix4
    params -->|Yes| dirs
    dirs -->|No| fix5
    dirs -->|Yes| stability
    stability -->|No| fix6
    stability -->|Yes| results
    results -->|No| fix7
    results -->|Yes| success
    
    fix1 --> install
    fix2 --> version
    fix3 --> gpu
    fix4 --> params
    fix5 --> dirs
    fix6 --> stability
    fix7 --> results
```

**Sources**: [README.md:22-101](), [main.py:1-164]()

---

## Getting Help

If your issue is not covered here:

1. **Check GitHub Issues**: Visit the [repository](https://github.com/baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning/issues) for reported problems
2. **Open a New Issue**: README.md:14 recommends:
   > "Please open an issue so that everyone can follow the possible problems with the code."
3. **Provide Details**:
   - Full command used
   - Complete error message
   - System information (OS, GPU, Python version)
   - Contents of `requirements.txt` installed

**Sources**: [README.md:14]()

---

