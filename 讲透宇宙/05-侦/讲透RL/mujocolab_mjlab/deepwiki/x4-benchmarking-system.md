<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Benchmarking System · fetched 2026-12-07 -->

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/benchmarks/README.md](scripts/benchmarks/README.md)
- [scripts/benchmarks/generate_report.py](scripts/benchmarks/generate_report.py)
- [scripts/benchmarks/measure_throughput.py](scripts/benchmarks/measure_throughput.py)
- [scripts/benchmarks/nightly_images/lift_cube_yam.png](scripts/benchmarks/nightly_images/lift_cube_yam.png)
- [scripts/benchmarks/nightly_images/tracking_g1.png](scripts/benchmarks/nightly_images/tracking_g1.png)
- [scripts/benchmarks/nightly_images/velocity_go1.png](scripts/benchmarks/nightly_images/velocity_go1.png)
- [scripts/benchmarks/nightly_train.sh](scripts/benchmarks/nightly_train.sh)
- [scripts/benchmarks/systemd/README.md](scripts/benchmarks/systemd/README.md)
- [scripts/benchmarks/systemd/mjlab-nightly.service](scripts/benchmarks/systemd/mjlab-nightly.service)
- [scripts/benchmarks/systemd/mjlab-nightly.timer](scripts/benchmarks/systemd/mjlab-nightly.timer)
- [src/mjlab/utils/wandb.py](src/mjlab/utils/wandb.py)

</details>



The benchmarking system provides automated infrastructure for tracking training performance and simulation throughput over time. It runs nightly training jobs, evaluates trained policies, measures system performance, and generates static HTML dashboards to detect regressions.

For information about running training manually, see [Training Workflows](4.1). For CI testing infrastructure, see [Testing](5.3).

## Purpose and Scope

The benchmarking system serves two primary functions:

1.  **Training Quality Benchmarks**: Evaluate tracking task policies nightly to detect performance regressions in learned behavior [scripts/benchmarks/generate_report.py:1-5]().
2.  **Throughput Benchmarks**: Measure simulation and environment stepping performance to detect computational regressions [scripts/benchmarks/measure_throughput.py:1-5]().

Results are published to GitHub Pages as interactive HTML dashboards with historical trends [scripts/benchmarks/nightly_train.sh:141-150]().

**Sources:** [scripts/benchmarks/generate_report.py:1-5](), [scripts/benchmarks/nightly_train.sh:1-15](), [scripts/benchmarks/measure_throughput.py:1-5]()

## System Architecture

The benchmarking system consists of four main components that work together to produce regression tracking dashboards.

### Architecture Overview
```mermaid
graph TB
    subgraph "Nightly_Pipeline"
        [mjlab-nightly.timer] -- "triggers" --> [mjlab-nightly.service]
        [mjlab-nightly.service] -- "calls" --> [nightly_train.sh]
        [nightly_train.sh] -- "git clone" --> [Clone_Fresh_Repo]
        [Clone_Fresh_Repo] -- "uv run train" --> [Train_Policy]
        [Clone_Fresh_Repo] -- "measure_throughput.py" --> [Throughput_Measurement]
        [Clone_Fresh_Repo] -- "generate_report.py" --> [Generate_Report]
    end
    
    subgraph "Training_Evaluation"
        [wandb.Api.run] -- "tag: nightly" --> [evaluate_run]
        [evaluate_run] -- "EvaluateConfig" --> [run_evaluate]
        [run_evaluate] -- "compute_metrics" --> [METRICS_List]
    end
    
    subgraph "Throughput_Space"
        [ManagerBasedRlEnv] -- "measure_physics_sps" --> [Physics_SPS]
        [ManagerBasedRlEnv] -- "measure_env_sps" --> [Env_SPS]
        [Physics_SPS] & [Env_SPS] -- "calc" --> [overhead_pct]
    end
    
    subgraph "Dashboard_Output"
        [data.json] & [throughput_data.json] -- "generate_dashboard_html" --> [index.html]
        [index.html] -- "git push" --> [gh-pages_branch]
    end
    
    [Train_Policy] --> [wandb.Api.run]
    [Generate_Report] --> [evaluate_run]
    [Throughput_Measurement] --> [ManagerBasedRlEnv]
    [overhead_pct] --> [Generate_Report]
```

**Sources:** [scripts/benchmarks/nightly_train.sh:35-142](), [scripts/benchmarks/generate_report.py:29-77](), [scripts/benchmarks/measure_throughput.py:122-168](), [scripts/benchmarks/systemd/mjlab-nightly.timer:1-29]()

## Nightly Training Pipeline

The nightly training pipeline is orchestrated by a bash script `nightly_train.sh` designed to run via systemd timer or cron job [scripts/benchmarks/nightly_train.sh:1-5]().

### Pipeline Configuration

| Configuration | Default | Purpose |
|--------------|---------|---------|
| `CUDA_DEVICE` | 0 | GPU device for training |
| `WANDB_TAGS` | nightly | Tags to identify benchmark runs |
| `SKIP_TRAINING` | 0 | Skip training, only generate report |
| `SKIP_THROUGHPUT` | 0 | Skip throughput measurement |
| `TASK` | Mjlab-Tracking-Flat-Unitree-G1 | Task to benchmark |
| `NUM_ENVS` | 4096 | Parallel environments |
| `MAX_ITERATIONS` | 6000 | Training iterations |

**Sources:** [scripts/benchmarks/nightly_train.sh:18-28]()

### Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant Timer as mjlab-nightly.timer
    participant Script as nightly_train.sh
    participant Git as git-repo
    participant Train as uv run train
    participant Benchmark as measure_throughput.py
    participant Report as generate_report.py
    participant GH as GitHub Pages
    
    Timer->>Script: Execute nightly via systemd
    Script->>Git: Clone fresh copy to /tmp
    
    alt SKIP_TRAINING != 1
        Script->>Train: Execute training for Mjlab-Tracking-Flat-Unitree-G1
        Train-->>Script: Checkpoint saved to WandB
    end
    
    Script->>Git: Clone gh-pages branch
    
    alt SKIP_THROUGHPUT != 1
        Script->>Script: clear_gpu()
        Script->>Benchmark: Execute measure_throughput.py
        Benchmark-->>Script: throughput_data.json
    end
    
    Script->>Report: Execute generate_report.py
    Report->>Report: evaluate_run() for new runs
    Report-->>Script: index.html + data.json
    
    Script->>GH: git push origin gh-pages
```

**Sources:** [scripts/benchmarks/nightly_train.sh:56-142](), [scripts/benchmarks/generate_report.py:31-51]()

## Throughput Benchmarking

Throughput benchmarks measure simulation performance to detect computational regressions in the physics engine and manager-based API.

### Measurement Methodology

The script `measure_throughput.py` performs measurements in two stages:
1.  **Physics SPS**: Measures `sim.step()` calls exclusively, scaled by decimation to represent environment-equivalent steps per second [scripts/benchmarks/measure_throughput.py:83-103]().
2.  **Env SPS**: Measures the full `env.step()` call, which includes manager processing (observations, rewards, terminations, events) [scripts/benchmarks/measure_throughput.py:105-119]().

### Key Metrics

The `BenchmarkResult` dataclass captures performance data [scripts/benchmarks/measure_throughput.py:27-37]():

| Field | Type | Description |
|-------|------|-------------|
| `task` | str | Task ID being benchmarked |
| `num_envs` | int | Number of parallel environments |
| `num_steps` | int | Steps measured (after warmup) |
| `decimation` | int | Physics substeps per env step |
| `physics_sps` | float | Raw physics throughput (env steps/sec) |
| `env_sps` | float | Full environment throughput (env steps/sec) |
| `overhead_pct` | float | Percentage overhead from managers |

**Sources:** [scripts/benchmarks/measure_throughput.py:27-48]()

### Benchmarked Tasks

Default tasks represent different workload profiles (Locomotion vs Manipulation) [scripts/benchmarks/measure_throughput.py:67-73]():
- `Mjlab-Velocity-Flat-Unitree-Go1`
- `Mjlab-Tracking-Flat-Unitree-G1`
- `Mjlab-Lift-Cube-Yam`

**Sources:** [scripts/benchmarks/measure_throughput.py:67-73]()

## Policy Evaluation and Reporting

The `generate_report.py` script identifies recent runs on WandB with the `nightly` tag and performs a standardized evaluation to track policy quality [scripts/benchmarks/generate_report.py:31-51]().

### Evaluation Metrics
The system tracks the following metrics defined in `METRICS` [scripts/benchmarks/generate_report.py:20-28]():
- **Success Rate**: Percentage of successful episodes.
- **MPKPE**: Mean Per-Keybody Position Error (m).
- **R-MPKPE**: Root-relative MPKPE (m).
- **EE Position/Orientation Error**: Error for end-effectors.
- **Joint Velocity Error**: Error in joint space velocities.

**Sources:** [scripts/benchmarks/generate_report.py:20-28]()

### Dashboard Generation
The report is a single static HTML file `index.html` that uses Chart.js to visualize historical trends [scripts/benchmarks/generate_report.py:63-86](). It includes:
- **Time-series charts** for every metric in `METRICS` [scripts/benchmarks/generate_report.py:91-94]().
- **Throughput comparison** across different commits [scripts/benchmarks/generate_report.py:79-82]().
- **Commit SHA metadata** to link performance to specific code changes [scripts/benchmarks/generate_report.py:41-49]().

### Automated Deployment via Systemd
The repository provides systemd user service and timer files to automate the nightly run:
- `mjlab-nightly.service`: Defines the execution environment, including `CUDA_DEVICE` and `WANDB_API_KEY`, and calls `nightly_train.sh` [scripts/benchmarks/systemd/mjlab-nightly.service:12-39]().
- `mjlab-nightly.timer`: Schedules the run for 2:00 AM daily with a `RandomizedDelaySec` of 1800s to prevent resource contention [scripts/benchmarks/systemd/mjlab-nightly.timer:14-29]().

**Sources:** [scripts/benchmarks/systemd/README.md:1-29](), [scripts/benchmarks/systemd/mjlab-nightly.service:20-27]()

## Usage Examples

### Running Throughput Benchmark Manually
```bash
uv run python scripts/benchmarks/measure_throughput.py \
    --num-envs 4096 \
    --output-dir benchmark_results
```
**Sources:** [scripts/benchmarks/README.md:43-49]()

### Regenerating Report Directly
```bash
uv run python scripts/benchmarks/generate_report.py \
  --entity gcbc_researchers \
  --tag nightly \
  --output-dir benchmark_results
```
**Sources:** [scripts/benchmarks/README.md:34-41]()

---

