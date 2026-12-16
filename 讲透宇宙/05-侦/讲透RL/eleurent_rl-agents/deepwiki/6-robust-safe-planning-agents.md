<!-- source: DeepWiki mcp.deepwiki.com · repo eleurent/rl-agents · page 6 Robust & Safe Planning Agents · fetched 2026-12-07 -->

# Robust & Safe Planning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl_agents/agents/common/graphics.py](rl_agents/agents/common/graphics.py)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/graphics/__init__.py](rl_agents/agents/robust/graphics/__init__.py)
- [rl_agents/agents/robust/graphics/contrained_epc_graphics.py](rl_agents/agents/robust/graphics/contrained_epc_graphics.py)
- [rl_agents/agents/robust/graphics/robust_epc_graphics.py](rl_agents/agents/robust/graphics/robust_epc_graphics.py)
- [rl_agents/agents/robust/graphics/robust_graphics.py](rl_agents/agents/robust/graphics/robust_graphics.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [rl_agents/agents/robust/robust_epc.py](rl_agents/agents/robust/robust_epc.py)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)

</details>



The robust planning subsystem in `rl-agents` provides a suite of algorithms designed to handle model uncertainty. Instead of assuming a single perfect transition model, these agents consider a set of possible models (ambiguity sets) or state intervals to ensure safety and performance under worst-case scenarios.

The framework supports three primary paradigms for robust decision-making:
1.  **Discrete Robust Planning**: Min-max optimization over a finite set of environment models.
2.  **Interval-Based Planning**: Propagating state intervals through uncertain dynamics to compute pessimistic value bounds.
3.  **Robust Estimation, Prediction, and Control (EPC)**: Combining online parameter estimation with Linear Parameter-Varying (LPV) dynamics and control synthesis.

### Core Architecture

Robust agents typically wrap a standard planning agent (the `sub_agent`) and modify the environment representation or the value backup mechanism to account for uncertainty.

#### Robust Planning Logic Flow
The following diagram illustrates how the `RobustEPCAgent` and `IntervalRobustPlannerAgent` bridge the gap between high-level planning and low-level interval analysis.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Estimate Model Uncertainty"]
        B["Robustify Environment"]
        C["Perform Pessimistic Planning"]
    end

    subgraph "Code Entity Space"
        A1["RobustEPCAgent.ellipsoid()"]
        A2["RobustEPCAgent.polytope()"]
        B1["RobustEPCAgent.robustify_env()"]
        B2["preprocess_env()"]
        C1["sub_agent.plan()"]
        C2["DiscreteRobustPlanner.run()"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2

    A1 --> B1
    B1 --> C1
    B2 --> C1
```
**Sources:** [rl_agents/agents/robust/robust_epc.py:78-85](), [rl_agents/agents/robust/robust.py:88-90]()

---

### Sub-Modules

#### 6.1 Discrete Robust Planning (DROP)
The `DiscreteRobustPlannerAgent` handles uncertainty by considering a discrete set of models provided in the configuration. It utilizes a `JointEnv` to simulate transitions across all models simultaneously. The value of a node in the search tree is determined by the worst-case performance across the model ensemble.

*   **Key Classes**: `DiscreteRobustPlannerAgent`, `JointEnv`, `RobustNode`.
*   **Mechanism**: Min-over-models value backup during tree expansion.
*   **For details, see [Discrete Robust Planning (DROP)](#6.1)**.

**Sources:** [rl_agents/agents/robust/robust.py:9-26](), [rl_agents/agents/robust/robust.py:53-71]()

#### 6.2 Interval-Based Robust Planning (IRP)
`IntervalRobustPlannerAgent` focuses on environments that can propagate state intervals. It uses environment preprocessors to inject interval dynamics into the planning process, allowing the agent to visualize and account for trajectory uncertainty.

*   **Key Classes**: `IntervalRobustPlannerAgent`, `RobustEPCAgent`.
*   **Mechanism**: LPV model injection and confidence ellipsoid estimation.
*   **For details, see [Interval-Based Robust Planning (IRP)](#6.2)**.

**Sources:** [rl_agents/agents/robust/robust.py:74-90](), [rl_agents/agents/robust/robust_epc.py:8-25]()

#### 6.3 Constrained EPC & Linear Control
The `ConstrainedEPCAgent` extends the robust framework to continuous control tasks, specifically targeting stability and constraint satisfaction. It uses LMI-based controller synthesis (via `cvxpy`) to ensure the system remains within safe attraction basins.

*   **Key Classes**: `ConstrainedEPCAgent`, `LinearFeedbackAgent`, `IntervalFeedback`.
*   **Mechanism**: LPV/LMI stability analysis and pole placement fallback.
*   **For details, see [Constrained EPC & Linear Control](#6.3)**.

**Sources:** [rl_agents/agents/common/graphics.py:9-10](), [rl_agents/agents/robust/graphics/contrained_epc_graphics.py:12-33]()

---

### Visualization and Monitoring

Robust agents include specialized graphics classes to visualize uncertainty. For instance, `RobustEPCGraphics` can render confidence ellipses for parameter estimation and shaded intervals for predicted trajectories.

#### Graphics Dispatcher Hierarchy
```mermaid
graph TD
    subgraph "Graphics Dispatcher"
        AG["AgentGraphics.display()"]
    end

    subgraph "Robust Visualizers"
        DRPG["DiscreteRobustPlannerGraphics"]
        IRPG["IntervalRobustPlannerGraphics"]
        REPCG["RobustEPCGraphics"]
        CEPCG["ConstrainedEPCGraphics"]
    end

    AG --> DRPG
    AG --> IRPG
    AG --> REPCG
    AG --> CEPCG

    REPCG -- "Inherits" --> IRPG
    CEPCG -- "Inherits" --> REPCG
```
**Sources:** [rl_agents/agents/common/graphics.py:42-49](), [rl_agents/agents/robust/graphics/robust_epc_graphics.py:15-19](), [rl_agents/agents/robust/graphics/contrained_epc_graphics.py:12-16]()

| Visualizer | Purpose | Code Reference |
| :--- | :--- | :--- |
| `DiscreteRobustPlannerGraphics` | Displays trees with multi-model value nodes | [rl_agents/agents/robust/graphics/robust_graphics.py:9-29]() |
| `IntervalRobustPlannerGraphics` | Renders trajectory uncertainty boxes | [rl_agents/agents/robust/graphics/robust_graphics.py:43-57]() |
| `RobustEPCGraphics` | Plots parameter confidence ellipsoids | [rl_agents/agents/robust/graphics/robust_epc_graphics.py:60-100]() |
| `ConstrainedEPCGraphics` | Visualizes attraction basins and safe sets | [rl_agents/agents/robust/graphics/contrained_epc_graphics.py:35-49]() |

**Sources:** [rl_agents/agents/common/graphics.py:20-52](), [rl_agents/agents/robust/graphics/robust_graphics.py:1-130]()

---

