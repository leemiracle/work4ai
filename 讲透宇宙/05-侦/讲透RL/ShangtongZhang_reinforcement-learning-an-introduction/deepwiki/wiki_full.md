# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an introduction to the "Reinforcement Learning: An Introduction" GitHub repository, which contains Python implementations of algorithms and examples from the 2nd edition of Richard Sutton and Andrew Barto's textbook. This repository serves as a practical companion to the theoretical concepts presented in the book, allowing users to experiment with and visualize reinforcement learning algorithms in action.

For detailed information about setting up and running the implementations, see [Setup and Execution](#1.2).

## Purpose and Scope

The repository implements a comprehensive range of reinforcement learning algorithms that parallel the chapters in Sutton & Barto's book, from fundamental concepts like multi-armed bandits to advanced techniques such as policy gradient methods. Each implementation:

- Reproduces figures and examples from the textbook
- Demonstrates key algorithms with working code
- Provides visualization of algorithm performance
- Runs as a standalone Python script

The code follows the progression of the textbook, with implementations becoming more sophisticated as concepts build upon one another.

Sources: [README.md:1-5](), [README.md:9-86]()

## Repository Structure

The repository is organized by chapters, mirroring the structure of the textbook. Each chapter folder contains implementations of the algorithms and examples described in that specific chapter.

```mermaid
graph TD
    subgraph "Repository Organization"
        Root["Repository Root"]
        Root --> README["README.md"]
        Root --> Env["Environment Files"]
        Root --> Ch1["chapter01/"]
        Root --> Ch2["chapter02/"]
        Root --> Ch3["chapter03/"]
        Root --> Ch4["chapter04/"]
        Root --> Ch5["chapter05/"]
        Root --> Ch6["chapter06/"]
        Root --> Ch7["chapter07/"]
        Root --> Ch8["chapter08/"]
        Root --> Ch9["chapter09/"]
        Root --> Ch10["chapter10/"]
        Root --> Ch11["chapter11/"]
        Root --> Ch12["chapter12/"]
        Root --> Ch13["chapter13/"]
        
        Ch1 --> TicTacToe["TicTacToe Implementation"]
        Ch2 --> Bandits["Multi-armed Bandit Algorithms"]
        Ch3 --> TabularMethods["Dynamic Programming & GridWorld"]
        Ch4 --> PolicyIteration["Policy Iteration & Value Iteration"]
        Ch5 --> MonteCarlo["Monte Carlo Methods"]
        Ch6 --> TD["Temporal Difference Learning"]
        Ch7 --> NStep["n-step Methods"]
        Ch8 --> Planning["Dyna-Q & Planning Methods"]
        Ch9 --> FunctionApprox["Function Approximation"]
        Ch10 --> Control["Semi-gradient Control"]
        Ch11 --> OffPolicy["Off-policy Methods"]
        Ch12 --> EligibilityTraces["Eligibility Traces"]
        Ch13 --> PolicyGradient["Policy Gradient Methods"]
    end
```

Sources: [README.md:9-86]()

## Algorithm Coverage

The repository implements a wide spectrum of reinforcement learning algorithms across multiple categories, from basic tabular methods to sophisticated function approximation techniques.

```mermaid
graph LR
    subgraph "Reinforcement Learning Categories"
        RL["Reinforcement Learning Algorithms"]
        
        RL --> Bandit["Multi-armed Bandits"]
        RL --> DP["Dynamic Programming"]
        RL --> MC["Monte Carlo Methods"]
        RL --> TD["Temporal Difference Learning"]
        RL --> Plan["Planning Methods"]
        RL --> FA["Function Approximation"]
        RL --> PG["Policy Gradient Methods"]
        
        Bandit --> EpsGreedy["ε-Greedy"]
        Bandit --> UCB["Upper Confidence Bound"]
        Bandit --> GradBandit["Gradient Bandit"]
        
        DP --> PolicyEval["Policy Evaluation"]
        DP --> PolicyIter["Policy Iteration"]
        DP --> ValueIter["Value Iteration"]
        
        MC --> MCPrediction["MC Prediction"]
        MC --> MCES["MC Exploring Starts"]
        MC --> MCOffPolicy["Off-policy MC"]
        
        TD --> TDPrediction["TD(0) Prediction"]
        TD --> Sarsa["Sarsa"]
        TD --> QLearning["Q-Learning"]
        TD --> DoubleQ["Double Q-Learning"]
        
        Plan --> DynaQ["Dyna-Q"]
        Plan --> DynaQPlus["Dyna-Q+"]
        Plan --> PriorSweep["Prioritized Sweeping"]
        
        FA --> LinearFA["Linear Approximation"]
        FA --> TileCoding["Tile Coding"]
        FA --> FourierBasis["Fourier Basis"]
        
        PG --> REINFORCE["REINFORCE"]
        PG --> REINFORCEBaseline["REINFORCE with Baseline"]
    end
```

Sources: [README.md:11-86]()

## Environment Implementations

The repository includes multiple reinforcement learning environments that are used to demonstrate the algorithms. Each environment is designed to highlight specific aspects of reinforcement learning problems.

| Environment | Description | Used in Algorithms | Chapter |
|-------------|-------------|-------------------|---------|
| Multi-armed Bandit | Stateless environment with multiple actions | ε-greedy, UCB, Gradient Bandit | 2 |
| GridWorld | Simple grid-based state space | Dynamic Programming, Policy Iteration | 3, 4 |
| Blackjack | Card game environment | Monte Carlo methods | 5 |
| Random Walk | Linear chain of states | TD Learning, n-step TD | 6, 7 |
| Windy GridWorld | Grid with wind effect | Sarsa | 6 |
| Cliff Walking | Grid with terminal cliff states | Sarsa, Q-Learning | 6 |
| Maze | Dynamic obstacles | Dyna-Q, Prioritized Sweeping | 8 |
| 1000-state Random Walk | Large state space | Function Approximation | 9 |
| Mountain Car | Continuous state space | Semi-gradient Sarsa, Tile Coding | 10 |
| Short Corridor | Simple environment with misleading rewards | REINFORCE | 13 |

Sources: [README.md:11-86]()

## Implementation Patterns

Despite the diversity of algorithms, the implementations follow consistent patterns that make the codebase approachable.

```mermaid
graph TD
    subgraph "Common Implementation Pattern"
        Main["Main Function/Script"]
        Env["Environment Class/Functions"]
        Agent["Agent/Algorithm Implementation"]
        VF["Value Function Representation"]
        Policy["Policy Implementation"]
        Viz["Visualization Functions"]
        
        Main --> Env
        Main --> Agent
        Main --> VF
        Main --> Policy
        Main --> Viz
        
        Agent --> Env
        Agent --> VF
        Agent --> Policy
        Env --> Agent
        VF --> Agent
        Policy --> Agent
        Agent --> Viz
    end
```

Each implementation typically follows this structure:
1. Environment setup and configuration
2. Algorithm/agent implementation
3. Value function representation (tabular or approximation)
4. Policy implementation
5. Training loop
6. Visualization of results

Sources: [README.md:96-99]()

## Execution Flow

The following diagram shows the typical execution flow of an algorithm implementation in this repository:

```mermaid
sequenceDiagram
    participant Main as Main Script
    participant Env as Environment
    participant Agent as RL Algorithm
    participant VF as Value Function
    participant Policy as Policy
    participant Viz as Visualization
    
    Main->>Agent: Initialize parameters
    Main->>Env: Initialize environment
    Main->>VF: Initialize value function
    
    loop For each episode
        Env->>Agent: Initial state
        
        loop Until terminal state
            Agent->>Policy: Get action for current state
            Agent->>Env: Take action
            Env->>Agent: Return next state, reward
            Agent->>VF: Update value function
        end
        
        Main->>Viz: Collect performance metrics
    end
    
    Main->>Viz: Generate figures
```

This pattern is consistent across most implementations, with variations based on the specific algorithm requirements.

Sources: [README.md:96-99]()

## Technical Requirements

The repository has relatively minimal dependencies, making it easy to set up and run:

- Python 3.6 or later
- NumPy for numerical operations
- Matplotlib for basic plotting
- Seaborn for enhanced visualizations
- tqdm for progress bars

All files are designed to be self-contained, allowing for simple execution with:
```
python any_file_you_want.py
```

Sources: [README.md:88-99]()

## Relationship to the Textbook

Each implementation directly corresponds to concepts, figures, and algorithms from specific chapters in Sutton & Barto's textbook. The README lists the figures that are reproduced by the implementations, organized by chapter.

For a breakdown of specific algorithms by chapter, see [Repository Organization](#1.1).

Sources: [README.md:5](), [README.md:9-86]()

---

# Page: Repository Organization

# Repository Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document explains how the GitHub repository is structured, organized, and how to navigate between different implementations of reinforcement learning algorithms. The repository follows the chapter structure of the Sutton & Barto textbook "Reinforcement Learning: An Introduction (2nd Edition)" with each chapter's algorithms implemented in their respective directories. For information about setting up and running the examples, see [Setup and Execution](#1.2).

Sources: [README.md:4-5]()

## Overall Structure

The repository is organized into chapter-specific directories that correspond directly to the chapters in the Sutton & Barto textbook. Each chapter directory contains Python implementations of the algorithms, examples, and figures presented in that chapter.

```mermaid
graph TD
    Root["Repository Root"]
    Root --> README["README.md (Table of Contents)"]
    Root --> Images["images/ (Generated Figures)"]
    Root --> Ch1["chapter01/ (Tic-Tac-Toe)"]
    Root --> Ch2["chapter02/ (Multi-armed Bandits)"]
    Root --> Ch3["chapter03/ (Finite MDPs)"]
    Root --> Ch4["chapter04/ (Dynamic Programming)"]
    Root --> Ch5["chapter05/ (Monte Carlo Methods)"]
    Root --> Ch6["chapter06/ (TD Learning)"]
    Root --> Ch7["chapter07/ (n-step Bootstrapping)"]
    Root --> Ch8["chapter08/ (Planning and Learning)"]
    Root --> Ch9["chapter09/ (Function Approximation I)"]
    Root --> Ch10["chapter10/ (Function Approximation II)"]
    Root --> Ch11["chapter11/ (Off-policy Methods)"]
    Root --> Ch12["chapter12/ (Eligibility Traces)"]
    Root --> Ch13["chapter13/ (Policy Gradient Methods)"]
```

Sources: [README.md:11-86]()

## Chapter Directories

Each chapter directory contains Python files implementing the algorithms and examples from the corresponding chapter in the textbook. The implementations are designed to be self-contained, meaning you can run any file individually without dependencies on other files.

| Directory | Content Focus | Key Algorithms & Examples |
|-----------|--------------|----------------------------|
| chapter01/ | Introduction | Tic-Tac-Toe |
| chapter02/ | Multi-armed Bandits | ε-Greedy, UCB, Gradient Bandits |
| chapter03/ | Finite MDPs | Grid World, Policy/Value Evaluation |
| chapter04/ | Dynamic Programming | Policy Iteration, Value Iteration, Car Rental, Gambler's Problem |
| chapter05/ | Monte Carlo Methods | Blackjack, ES, Importance Sampling |
| chapter06/ | Temporal Difference Learning | TD(0), Sarsa, Q-Learning, Windy Grid World, Cliff Walking |
| chapter07/ | n-step Bootstrapping | n-step TD Methods, Random Walk |
| chapter08/ | Planning and Learning | Dyna-Q, Prioritized Sweeping, Maze Tasks |
| chapter09/ | Function Approximation - Part 1 | Gradient MC, Semi-gradient TD, Fourier/Polynomial Basis, Tile Coding |
| chapter10/ | Function Approximation - Part 2 | Mountain Car, Semi-gradient Sarsa, Access Control Queuing |
| chapter11/ | Off-policy Methods | Baird's Counterexample, TDC, ETD |
| chapter12/ | Eligibility Traces | TD(λ), True Online TD(λ), Sarsa(λ) |
| chapter13/ | Policy Gradient Methods | REINFORCE, REINFORCE with Baseline, Short Corridor |

Sources: [README.md:11-86]()

## File Organization Within Chapters

Within each chapter directory, you'll find Python files that implement specific algorithms, examples, or figures from the book. The naming convention follows a consistent pattern that makes it easy to identify the content each file implements.

### Typical File Naming Patterns

```mermaid
graph TD
    subgraph "File Naming Patterns"
        FigureFiles["figure_X_Y.py<br>(Implements Figure X.Y from the book)"]
        AlgoFiles["algorithm_name.py<br>(e.g., q_learning.py, sarsa.py)"]
        EnvFiles["environment_name.py<br>(e.g., blackjack.py, mountain_car.py)"]
        ExampleFiles["example_X_Y.py<br>(Implements Example X.Y from the book)"]
    end
    
    ChapterDir["chapterXX/"] --> FigureFiles
    ChapterDir --> AlgoFiles
    ChapterDir --> EnvFiles
    ChapterDir --> ExampleFiles
```

Sources: [README.md:15-85]()

### Example File Structure

For example, in Chapter 6 (Temporal Difference Learning), you might find files such as:

- `figure_6_3.py` - Implements and visualizes Figure 6.3 showing Sarsa applied to windy grid world
- `figure_6_4.py` - Implements and visualizes Figure 6.4 showing the cliff-walking task
- `sarsa.py` - Core implementation of the Sarsa algorithm
- `q_learning.py` - Core implementation of the Q-learning algorithm
- `double_q_learning.py` - Implementation of Double Q-learning
- `cliff_walking.py` - Environment implementation for the cliff walking task
- `windy_grid_world.py` - Environment implementation for the windy grid world task

Sources: [README.md:39-43]()

## Implementation Architecture

Despite covering a wide range of algorithms, the repository follows consistent implementation patterns. Understanding these patterns can help navigate different implementations more effectively.

### Common Components and Data Flow

```mermaid
graph LR
    Env["Environment Class"] -- "state s, reward r" --> Agent["Algorithm Function"]
    Agent -- "action a" --> Env
    Agent -- "updates" --> ValueFunc["Value Function Representation<br>(Table/Function Approximator)"]
    ValueFunc -- "informs" --> Policy["Policy Function<br>(ε-greedy, softmax, etc.)"]
    Policy -- "selects action" --> Agent
    Agent -- "generates data" --> Viz["Visualization Function"]
    Viz -- "produces" --> Figures["Output Figure<br>(Matches book figure)"]
```

Sources: [README.md:15-85]()

### Value Function Representations

The repository implements various value function representations, progressing from simple to complex:

1. **Tabular Methods** (early chapters)
   - Direct state or state-action value tables
   - Used in simple environments with small, discrete state spaces

2. **Linear Function Approximation** (middle chapters)
   - Feature vectors with linear weights
   - Tile coding, Fourier basis, polynomial basis

3. **Advanced Approximation** (later chapters)
   - Eligibility traces
   - Off-policy methods
   - Policy gradient approaches

Sources: [README.md:57-73]()

## Self-Contained Files Design

A key design principle of this repository is that all implementation files are self-contained. As stated in the README:

```
> All files are self-contained
```

This means:

1. Each Python file can be run independently using:
   ```
   python any_file_you_want.py
   ```

2. Dependencies are limited to standard libraries and common scientific computing packages:
   - Python 3.6
   - numpy
   - matplotlib
   - seaborn
   - tqdm

3. Each file contains all necessary components to execute the complete algorithm and generate the corresponding visualization without requiring imports from other files in the repository.

This self-contained design makes the repository ideal for learning purposes, as you can study each implementation in isolation without worrying about complex dependencies between files.

Sources: [README.md:88-99]()

## Images Directory

The repository includes an `images/` directory that contains pre-generated visualizations of the results from running the various algorithm implementations. These images correspond directly to the figures in the textbook and are referenced in the README.md file.

Examples of images include:
- Generated plots showing learning curves
- Visualizations of value functions
- Policy visualizations
- Performance comparisons between algorithms

The README.md file provides links to all these images, organized by chapter, making it easy to see the expected output of each implementation.

Sources: [README.md:15-85]()

## Navigating Between Related Implementations

As you explore the repository, you might want to compare different algorithms or see how similar concepts are implemented across chapters. Here are some navigation patterns:

```mermaid
graph TD
    subgraph "Learning Progression Through Repository"
        SimpleTab["Tabular Methods<br>(chapters 2-6)"]
        Planning["Planning & Learning<br>(chapter 8)"]
        FuncApprox["Function Approximation<br>(chapters 9-10)"]
        AdvMethods["Advanced Methods<br>(chapters 11-13)"]
        
        SimpleTab --> Planning
        SimpleTab --> FuncApprox
        Planning --> AdvMethods
        FuncApprox --> AdvMethods
        
        EnvSimple["Simple Environments<br>(Grid World, Random Walk)"]
        EnvMed["Medium Environments<br>(Cliff Walking, Blackjack)"]
        EnvComplex["Complex Environments<br>(Mountain Car, Access Control)"]
        
        EnvSimple --> EnvMed --> EnvComplex
    end
```

### Comparative Study Tips:

1. **Related Algorithms**: To compare similar algorithms, look for related files within the same chapter. For example, to compare Q-learning and Sarsa, examine the respective files in chapter06/.

2. **Progressive Complexity**: The repository follows a progression from simple to complex implementations. For instance, tabular TD methods in chapter06/ evolve into TD methods with function approximation in chapter09/.

3. **Environment Implementations**: The same environment may be used across multiple chapters with increasing complexity. For example, Random Walk appears in both basic TD learning and eligibility traces implementations.

Sources: [README.md:11-86]()

---

# Page: Setup and Execution

# Setup and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)

</details>



This document provides detailed instructions for setting up the development environment and executing the reinforcement learning examples from the repository. For information about the overall repository organization, see [Repository Organization](#1.1).

## Environment Requirements

The repository requires a specific Python environment with several dependencies to run properly. The core requirements can be found in the README file.

```mermaid
graph TD
    subgraph "Environment Requirements"
        Python["Python 3.6"] --> NumPy["NumPy"]
        Python --> Matplotlib["Matplotlib"]
        Python --> Seaborn["Seaborn"]
        Python --> TQDM["tqdm"]
    end
```

Sources: [README.md:88-93]()

## Installation Process

Setting up the environment follows a standard Python development workflow, leveraging either pip directly or through a virtual environment for dependency isolation.

```mermaid
flowchart TD
    Clone["Clone Repository"] --> Setup["Set Up Environment"]
    Setup --> VEnv["Create Virtual Environment (Optional)"]
    Setup --> Direct["Direct Installation"]
    
    VEnv --> ActivateVEnv["Activate Virtual Environment"]
    ActivateVEnv --> InstallDeps["Install Dependencies"]
    Direct --> InstallDeps
    
    InstallDeps --> Verify["Verify Installation"]
    Verify --> Run["Run Examples"]
    
    subgraph "Installation Commands"
        direction TB
        cmd1["git clone https://github.com/ShangtongZhang/reinforcement-learning-an-introduction.git"]
        cmd2["cd reinforcement-learning-an-introduction"]
        cmd3["pip install -r requirements.txt"]
    end
```

### Step 1: Clone the Repository

Clone the repository to your local machine using git:

```
git clone https://github.com/ShangtongZhang/reinforcement-learning-an-introduction.git
cd reinforcement-learning-an-introduction
```

### Step 2: Set Up Python Environment

The repository requires Python 3.6. You can either:

1. Use your system's Python 3.6 installation directly
2. Create a virtual environment (recommended for isolation)

To create a virtual environment:

```
python3.6 -m venv rl_env
source rl_env/bin/activate  # On Windows: rl_env\Scripts\activate
```

### Step 3: Install Dependencies

Install the required dependencies using pip:

```
pip install -r requirements.txt
```

This will install all the dependencies listed in the requirements.txt file, which include:
- numpy
- matplotlib
- seaborn
- tqdm

Sources: [README.md:88-93](), [.travis.yml:4-5]()

## Running Examples

The repository is organized by chapters, with each chapter containing implementations of algorithms and examples from the corresponding chapter in the Sutton & Barto textbook. All files are designed to be self-contained, making it easy to run individual examples.

```mermaid
sequenceDiagram
    participant User
    participant Script as Python Script
    participant Algorithm as RL Algorithm
    participant Environment as RL Environment
    participant Visualization as Matplotlib/Seaborn
    
    User->>Script: Execute script (python file_name.py)
    activate Script
    Script->>Algorithm: Initialize algorithm
    activate Algorithm
    Script->>Environment: Initialize environment
    activate Environment
    
    loop Training Process
        Algorithm->>Environment: Take action
        Environment->>Algorithm: Return state and reward
        Algorithm->>Algorithm: Update policy/value function
    end
    
    Algorithm->>Visualization: Send results
    activate Visualization
    Visualization->>Script: Return figures
    deactivate Visualization
    
    Script->>User: Display results/save figures
    deactivate Script
    deactivate Algorithm
    deactivate Environment
```

### Basic Execution

To run any example, simply execute the corresponding Python file:

```
python chapter02/figure2.1.py
```

This will run the code and typically generate a visualization that matches a figure from the textbook.

Sources: [README.md:95-99]()

## Execution Patterns

The repository follows consistent patterns across different implementations, making it easy to understand and run examples from different chapters.

```mermaid
graph TD
    subgraph "Typical Execution Pattern"
        Main["Main Script Execution"] --> Config["Configure Parameters"]
        Config --> Initialize["Initialize Environment & Algorithm"]
        Initialize --> Training["Run Training Loop"]
        Training --> Results["Generate Results"]
        Results --> Visualization["Create Visualization"]
    end
    
    subgraph "Code Components"
        Algorithm["Algorithm Implementation"]
        Environment["Environment Definition"]
        Utils["Utility Functions"]
        Main2["Main Execution Block"]
    end
    
    Algorithm --- Training
    Environment --- Training
    Utils --- Visualization
    Main2 --- Main
```

### Common Execution Patterns

Most examples in the repository follow one of these execution patterns:

1. **Simple experiments**: Run a single algorithm on a specific problem and visualize the results
2. **Comparative experiments**: Run multiple algorithms or parameter configurations and compare their performance
3. **Visualizations of learned policies/values**: Display the learned policy or value function for a specific problem

### Output Types

When running the examples, you can expect the following types of outputs:

1. **Console output**: Progress information, performance metrics
2. **Visualizations**: Matplotlib/Seaborn figures showing learning curves, policies, or value functions
3. **Saved images**: Some scripts save the generated figures to the "images" directory

Sources: [README.md:14-86]()

## Directory Structure and Execution

The repository organizes examples by chapter, with each chapter directory containing implementation files that correspond to specific figures or examples from the book.

```mermaid
graph TD
    Root["Repository Root"] --> Chapters["Chapter Directories"]
    Root --> Images["images/ Directory"]
    Root --> README["README.md"]
    
    Chapters --> Chapter1["chapter01/"]
    Chapters --> Chapter2["chapter02/"]
    Chapters --> ChapterN["chapter03/ ... chapter13/"]
    
    Chapter2 --> Fig21["figure2.1.py"]
    Chapter2 --> Fig22["figure2.2.py"]
    Chapter2 --> OtherFigs["Other Figure Implementations"]
    
    Fig21 --> Run["Execution (python figure2.1.py)"]
    Run --> Output["Generated Output"]
    Output --> Console["Console Output"]
    Output --> Visualization["Visual Output"]
    Visualization --> DisplayFig["Display Figure"]
    Visualization --> SaveFig["Save to images/"]
```

### Example Execution Path

When you run a specific example like `python chapter02/figure2.1.py`:

1. The script sets up the experiment parameters
2. It initializes the reinforcement learning environment and algorithm
3. The algorithm runs for the specified number of steps/episodes
4. Results are gathered and processed
5. A visualization matching Figure 2.1 from the book is generated and displayed

Sources: [README.md:9-86]()

## Continuous Integration

The repository uses Travis CI for continuous integration, which helps ensure that all code examples remain functional. The CI configuration automatically compiles all Python files to verify their syntax.

```
python -m py_compile chapter_file.py
```

This checks that all files can be properly compiled without syntax errors. When contributing to the repository, you can use this method to verify your code before submitting a pull request.

Sources: [.travis.yml:6-7]()

## Troubleshooting Common Issues

### Dependency Issues

If you encounter dependency-related errors, ensure you've installed all required packages:

```
pip install -r requirements.txt
```

For specific version conflicts, you may need to create a fresh virtual environment.

### Display Issues

If you're running the code in a headless environment (e.g., server without a display), you may need to configure Matplotlib to use a non-interactive backend:

```python
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
```

### Memory Issues

Some examples may require significant memory, especially those involving large state spaces or many episodes. If you encounter memory errors, consider:

1. Reducing the number of runs/episodes
2. Reducing the size of the problem
3. Running on a machine with more RAM

## Contributing to the Repository

If you want to contribute additional examples or fix issues, the repository welcomes pull requests. The README provides basic guidance for contribution:

1. Identify missing examples or bugs
2. Open an issue or make a pull request
3. Ensure your code follows the same structure and style as existing examples
4. Verify that your code runs without errors before submitting

Sources: [README.md:101-102]()

---

# Page: Multi-armed Bandits

# Multi-armed Bandits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter01/tic_tac_toe.py](chapter01/tic_tac_toe.py)
- [chapter02/ten_armed_testbed.py](chapter02/ten_armed_testbed.py)
- [chapter03/grid_world.py](chapter03/grid_world.py)
- [images/figure_2_1.png](images/figure_2_1.png)
- [images/figure_2_2.png](images/figure_2_2.png)

</details>



## Purpose and Scope

This document explains the implementation of multi-armed bandit algorithms from Chapter 2 of Sutton & Barto's "Reinforcement Learning: An Introduction". The code provides a framework for experimenting with various bandit strategies including epsilon-greedy, UCB (Upper Confidence Bound), and gradient-based methods. It also includes facilities for simulating these algorithms and reproducing the figures from the textbook.

Sources: [chapter02/ten_armed_testbed.py:1-245]()

## Bandit Environment Implementation

The implementation centers around the `Bandit` class which models a k-armed bandit problem. Each bandit has k actions (arms), each associated with a reward distribution. The agent must learn which actions yield the highest rewards through repeated interaction.

### Bandit Class Structure

```mermaid
classDiagram
    class Bandit {
        +k: int
        +epsilon: float
        +initial: float
        +step_size: float
        +sample_averages: bool
        +UCB_param: float
        +gradient: bool
        +gradient_baseline: bool
        +q_true: array
        +q_estimation: array
        +action_count: array
        +time: int
        +reset()
        +act()
        +step(action)
    }
```

Sources: [chapter02/ten_armed_testbed.py:19-98]()

### Configuration Parameters

The `Bandit` constructor takes several parameters that configure which algorithm will be used:

```python
def __init__(self, k_arm=10, epsilon=0., initial=0., step_size=0.1, sample_averages=False, 
             UCB_param=None, gradient=False, gradient_baseline=False, true_reward=0.):
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `k_arm` | int | Number of arms (default: 10) |
| `epsilon` | float | Probability for exploration in epsilon-greedy algorithm |
| `initial` | float | Initial estimation value for each action |
| `step_size` | float | Constant step size for updating estimates |
| `sample_averages` | bool | Whether to use sample averages instead of constant step size |
| `UCB_param` | float | Parameter for UCB algorithm (None = don't use UCB) |
| `gradient` | bool | Whether to use gradient bandit algorithm |
| `gradient_baseline` | bool | Whether to use average reward as baseline |
| `true_reward` | float | Mean of the true reward distributions |

Sources: [chapter02/ten_armed_testbed.py:28-41]()

### Bandit Initialization

When a bandit is reset, it initializes:
- `q_true`: True action values drawn from N(true_reward, 1)
- `q_estimation`: Initial estimates of action values (typically 0 or optimistic)
- `action_count`: Counters for how many times each action has been selected
- `best_action`: Index of the action with highest true value

Sources: [chapter02/ten_armed_testbed.py:43-55]()

## Action Selection Strategies

The `act()` method implements different strategies for selecting actions based on the current configuration:

```mermaid
flowchart TD
    A["Bandit.act()"] --> B{"rand() < epsilon?"}
    B -->|"Yes"| C["Random Action"]
    B -->|"No"| D{"UCB_param != null?"}
    D -->|"Yes"| E["UCB Selection"]
    D -->|"No"| F{"gradient?"}
    F -->|"Yes"| G["Softmax Selection"]
    F -->|"No"| H["Greedy Selection"]
    C --> I["Return Selected Action"]
    E --> I
    G --> I
    H --> I
```

Sources: [chapter02/ten_armed_testbed.py:58-74]()

### Epsilon-Greedy

With probability ε, selects a random action (exploration); otherwise selects the action with the highest estimated value (exploitation):

```python
if np.random.rand() < self.epsilon:
    return np.random.choice(self.indices)
```

Sources: [chapter02/ten_armed_testbed.py:59-60]()

### Upper Confidence Bound (UCB)

Selects actions based on their estimated values plus an exploration bonus that's proportional to the uncertainty in the estimate:

```python
UCB_estimation = self.q_estimation + \
    self.UCB_param * np.sqrt(np.log(self.time + 1) / (self.action_count + 1e-5))
q_best = np.max(UCB_estimation)
return np.random.choice(np.where(UCB_estimation == q_best)[0])
```

Sources: [chapter02/ten_armed_testbed.py:62-66]()

### Gradient Bandit

Maintains a numerical preference for each action and selects actions with a softmax probability distribution:

```python
exp_est = np.exp(self.q_estimation)
self.action_prob = exp_est / np.sum(exp_est)
return np.random.choice(self.indices, p=self.action_prob)
```

Sources: [chapter02/ten_armed_testbed.py:68-71]()

### Greedy Selection

Always selects the action with the highest estimated value:

```python
q_best = np.max(self.q_estimation)
return np.random.choice(np.where(self.q_estimation == q_best)[0])
```

Sources: [chapter02/ten_armed_testbed.py:73-74]()

## Value Update Methods

After taking an action and receiving a reward, the bandit updates its value estimates using the `step()` method:

```mermaid
flowchart TD
    A["Bandit.step(action)"] --> B["Generate reward ~ N(q_true[action], 1)"]
    B --> C["Increment time and action count"]
    C --> D["Update average_reward"]
    D --> E{"sample_averages?"}
    E -->|"Yes"| F["Update using sample average"]
    E -->|"No"| G{"gradient?"}
    G -->|"Yes"| H["Determine baseline"]
    H --> I["Update preferences using gradient"]
    G -->|"No"| J["Update using constant step size"]
    F --> K["Return reward"]
    I --> K
    J --> K
```

Sources: [chapter02/ten_armed_testbed.py:77-98]()

### Sample Averages

Updates action value estimates using the average of all rewards received for that action:

```python
self.q_estimation[action] += (reward - self.q_estimation[action]) / self.action_count[action]
```

Sources: [chapter02/ten_armed_testbed.py:85-86]()

### Gradient Updates

For gradient bandits, updates the preference values using stochastic gradient ascent:

```python
one_hot = np.zeros(self.k)
one_hot[action] = 1
if self.gradient_baseline:
    baseline = self.average_reward
else:
    baseline = 0
self.q_estimation += self.step_size * (reward - baseline) * (one_hot - self.action_prob)
```

Sources: [chapter02/ten_armed_testbed.py:87-94]()

### Constant Step Size

Updates action value estimates using a constant step size (alpha):

```python
self.q_estimation[action] += self.step_size * (reward - self.q_estimation[action])
```

Sources: [chapter02/ten_armed_testbed.py:96-97]()

## Simulation Framework

The `simulate()` function provides a framework for evaluating and comparing bandit algorithms:

```mermaid
flowchart TD
    A["simulate(runs, time, bandits)"] --> B["Initialize results arrays"]
    B --> C["For each bandit"]
    C --> D["For each run"]
    D --> E["Reset bandit"]
    E --> F["For each time step"]
    F --> G["Select action"]
    G --> H["Get reward"]
    H --> I["Record if optimal action"]
    I --> J{"More time steps?"}
    J -->|"Yes"| F
    J -->|"No"| K{"More runs?"}
    K -->|"Yes"| D
    K -->|"No"| L{"More bandits?"}
    L -->|"Yes"| C
    L -->|"No"| M["Calculate statistics"]
    M --> N["Return results"]
```

Sources: [chapter02/ten_armed_testbed.py:101-115]()

## Reproducing Textbook Figures

The repository includes functions to reproduce the figures from the textbook:

### Figure 2.1: Reward Distributions

Visualizes reward distributions for a 10-armed testbed.

```python
def figure_2_1():
    plt.violinplot(dataset=np.random.randn(200, 10) + np.random.randn(10))
    plt.xlabel("Action")
    plt.ylabel("Reward distribution")
```

Sources: [chapter02/ten_armed_testbed.py:118-123]()

### Figure 2.2: Comparing Epsilon-Greedy Strategies

Compares performance of different ε-greedy strategies (ε = 0, 0.01, 0.1):

```python
def figure_2_2(runs=2000, time=1000):
    epsilons = [0, 0.1, 0.01]
    bandits = [Bandit(epsilon=eps, sample_averages=True) for eps in epsilons]
    best_action_counts, rewards = simulate(runs, time, bandits)
    # Plot results...
```

Sources: [chapter02/ten_armed_testbed.py:126-148]()

### Figure 2.3: Optimistic Initialization vs. Epsilon-Greedy

Compares optimistic initial value (Q = 5, ε = 0) with realistic initial value (Q = 0, ε = 0.1):

```python
def figure_2_3(runs=2000, time=1000):
    bandits = []
    bandits.append(Bandit(epsilon=0, initial=5, step_size=0.1))
    bandits.append(Bandit(epsilon=0.1, initial=0, step_size=0.1))
    best_action_counts, _ = simulate(runs, time, bandits)
    # Plot results...
```

Sources: [chapter02/ten_armed_testbed.py:151-164]()

### Figure 2.4: UCB vs. Epsilon-Greedy

Compares UCB (c = 2) with ε-greedy (ε = 0.1):

```python
def figure_2_4(runs=2000, time=1000):
    bandits = []
    bandits.append(Bandit(epsilon=0, UCB_param=2, sample_averages=True))
    bandits.append(Bandit(epsilon=0.1, sample_averages=True))
    _, average_rewards = simulate(runs, time, bandits)
    # Plot results...
```

Sources: [chapter02/ten_armed_testbed.py:167-180]()

### Figure 2.5: Gradient Bandit with/without Baseline

Compares gradient bandit algorithms with and without baseline, using different step sizes:

```python
def figure_2_5(runs=2000, time=1000):
    bandits = []
    bandits.append(Bandit(gradient=True, step_size=0.1, gradient_baseline=True, true_reward=4))
    bandits.append(Bandit(gradient=True, step_size=0.1, gradient_baseline=False, true_reward=4))
    bandits.append(Bandit(gradient=True, step_size=0.4, gradient_baseline=True, true_reward=4))
    bandits.append(Bandit(gradient=True, step_size=0.4, gradient_baseline=False, true_reward=4))
    best_action_counts, _ = simulate(runs, time, bandits)
    # Plot results...
```

Sources: [chapter02/ten_armed_testbed.py:183-202]()

### Figure 2.6: Parameter Study

Compares performance across different parameter values for each algorithm type:

```python
def figure_2_6(runs=2000, time=1000):
    labels = ['epsilon-greedy', 'gradient bandit', 'UCB', 'optimistic initialization']
    generators = [lambda epsilon: Bandit(epsilon=epsilon, sample_averages=True),
                  lambda alpha: Bandit(gradient=True, step_size=alpha, gradient_baseline=True),
                  lambda coef: Bandit(epsilon=0, UCB_param=coef, sample_averages=True),
                  lambda initial: Bandit(epsilon=0, initial=initial, step_size=0.1)]
    parameters = [np.arange(-7, -1, dtype=np.float),
                  np.arange(-5, 2, dtype=np.float),
                  np.arange(-4, 3, dtype=np.float),
                  np.arange(-2, 3, dtype=np.float)]
    # Create bandits and simulate...
```

Sources: [chapter02/ten_armed_testbed.py:205-236]()

## Running the Experiments

To run all experiments and generate the figures:

```python
if __name__ == '__main__':
    figure_2_1()
    figure_2_2()
    figure_2_3()
    figure_2_4()
    figure_2_5()
    figure_2_6()
```

Sources: [chapter02/ten_armed_testbed.py:238-244]()

## Algorithm Selection Guide

This table summarizes when to use each of the implemented algorithms:

| Algorithm | Configuration | Best For |
|-----------|--------------|----------|
| ε-greedy | `epsilon=0.1` | Simple problems, baseline comparison |
| Optimistic initialization | `epsilon=0, initial=5` | Encouraging early exploration |
| UCB | `epsilon=0, UCB_param=2` | Optimal exploration-exploitation balance |
| Gradient bandit | `gradient=True, step_size=0.1` | Problems where value estimates are not meaningful |
| Gradient w/baseline | `gradient=True, gradient_baseline=True` | High-variance reward environments |

Sources: [chapter02/ten_armed_testbed.py:126-236]()

---

# Page: Bandit Algorithms

# Bandit Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter01/tic_tac_toe.py](chapter01/tic_tac_toe.py)
- [chapter02/ten_armed_testbed.py](chapter02/ten_armed_testbed.py)
- [chapter03/grid_world.py](chapter03/grid_world.py)

</details>



This document provides a detailed explanation of the multi-armed bandit algorithms implemented in the repository. These implementations correspond to Chapter 2 of Sutton and Barto's "Reinforcement Learning: An Introduction." For information about other reinforcement learning methods, see [Tabular Solution Methods](#3).

## Introduction to Multi-armed Bandits

Multi-armed bandits represent the simplest form of the reinforcement learning problem. The agent repeatedly chooses between k different actions (arms) and receives rewards based on the selected action. The goal is to maximize cumulative reward over time by learning which actions yield the highest rewards.

The repository implements several classic bandit algorithms in a modular framework that allows for easy experimentation and comparison of methods.

Sources: [chapter02/ten_armed_testbed.py:19-98]()

## Core Bandit Implementation

The central component is the `Bandit` class, which implements a k-armed bandit testbed with various action selection strategies.

```mermaid
classDiagram
    class Bandit {
        +int k_arm
        +float epsilon
        +float initial
        +float step_size
        +bool sample_averages
        +float UCB_param
        +bool gradient
        +bool gradient_baseline
        +float true_reward
        +float average_reward
        +numpy.ndarray q_true
        +numpy.ndarray q_estimation
        +numpy.ndarray action_count
        +int best_action
        +int time
        +reset()
        +act()
        +step(action)
    }
```

The `Bandit` class accepts multiple parameters to configure different algorithm variants:
- `k_arm`: Number of arms (actions)
- `epsilon`: Exploration parameter for epsilon-greedy selection
- `initial`: Initial value estimates (used for optimistic initialization)
- `step_size`: Learning rate for updating value estimates
- `sample_averages`: Whether to use sample averages or constant step-size updates
- `UCB_param`: Parameter for UCB exploration term
- `gradient`: Whether to use gradient-based bandit algorithm
- `gradient_baseline`: Whether to use baseline in gradient updates
- `true_reward`: Mean of the true reward distribution

Sources: [chapter02/ten_armed_testbed.py:19-42]()

## Action Selection Strategies

The repository implements four main action selection strategies, each with its own approach to the exploration-exploitation tradeoff.

```mermaid
flowchart TD
    subgraph "Bandit Action Selection Strategies"
        A["act() Method"]
        A --> B{"Is random < epsilon?"}
        B -->|"Yes"| C["Random Action\n(Exploration)"]
        B -->|"No"| D{"UCB_param != None?"}
        D -->|"Yes"| E["UCB Selection"]
        D -->|"No"| F{"gradient?"}
        F -->|"Yes"| G["Softmax Selection"]
        F -->|"No"| H["Greedy Selection"]
    end
```

### Epsilon-greedy Algorithm

The epsilon-greedy strategy balances exploration and exploitation by:
- With probability `epsilon`: selecting a random action (exploration)
- With probability `1-epsilon`: selecting the action with highest estimated value (exploitation)

Implementation:
```python
if np.random.rand() < self.epsilon:
    return np.random.choice(self.indices)
```

Sources: [chapter02/ten_armed_testbed.py:58-60]()

### Upper Confidence Bound (UCB)

The UCB algorithm selects actions based on their estimated value plus an exploration term that grows with uncertainty:

```python
UCB_estimation = self.q_estimation + \
    self.UCB_param * np.sqrt(np.log(self.time + 1) / (self.action_count + 1e-5))
```

The exploration term increases for actions that haven't been selected frequently and decreases as more information is gathered.

Sources: [chapter02/ten_armed_testbed.py:62-66]()

### Gradient Bandit Algorithm

The gradient bandit algorithm uses a preference-based approach rather than directly estimating action values:
- It maintains a numeric preference for each action
- Converts preferences to probabilities using a softmax distribution
- Updates preferences based on the reward relative to a baseline

```python
if self.gradient:
    exp_est = np.exp(self.q_estimation)
    self.action_prob = exp_est / np.sum(exp_est)
    return np.random.choice(self.indices, p=self.action_prob)
```

Sources: [chapter02/ten_armed_testbed.py:68-71]()

### Optimistic Initial Values

While not a separate selection strategy, optimistic initialization encourages exploration by setting initial value estimates higher than expected:
- High initial values cause all actions to seem disappointing initially
- This naturally encourages exploring all actions before settling on the best ones

This is implemented through the `initial` parameter in the `Bandit` class constructor.

Sources: [chapter02/ten_armed_testbed.py:28-29](), [chapter02/ten_armed_testbed.py:48]()

## Value Update Mechanisms

After selecting an action and observing a reward, bandits update their value estimates using different methods depending on configuration.

```mermaid
flowchart TD
    subgraph "Value Update Mechanisms"
        A["step(action) Method"]
        A --> B{"sample_averages?"}
        B -->|"Yes"| C["Sample Average Update"]
        B -->|"No"| D{"gradient?"}
        D -->|"Yes"| E["Gradient-based Update"]
        D -->|"No"| F["Constant Step-size Update"]
        
        E --> G{"gradient_baseline?"}
        G -->|"Yes"| H["Use average_reward\nas baseline"]
        G -->|"No"| I["Use 0 as baseline"]
    end
```

### Sample Average
When `sample_averages` is `True`, each action's value is updated using the average of all rewards received for that action:

```python
self.q_estimation[action] += (reward - self.q_estimation[action]) / self.action_count[action]
```

Sources: [chapter02/ten_armed_testbed.py:84-86]()

### Constant Step-size
When using constant step-size updates, a fixed learning rate controls how quickly new rewards influence value estimates:

```python
self.q_estimation[action] += self.step_size * (reward - self.q_estimation[action])
```

Sources: [chapter02/ten_armed_testbed.py:95-97]()

### Gradient-based Updates
When using gradient bandits, preferences are updated proportional to the reward difference from baseline:

```python
self.q_estimation += self.step_size * (reward - baseline) * (one_hot - self.action_prob)
```

Sources: [chapter02/ten_armed_testbed.py:87-94]()

## Experimentation Framework

The code includes a robust experimentation framework to compare different bandit algorithms. The `simulate` function runs multiple bandit configurations for a specified number of runs and time steps:

```python
def simulate(runs, time, bandits):
    rewards = np.zeros((len(bandits), runs, time))
    best_action_counts = np.zeros(rewards.shape)
    # Run experiments for each bandit configuration
    # ...
    return mean_best_action_counts, mean_rewards
```

The framework tracks two key performance metrics:
1. **Average reward** - The mean reward received by each algorithm at each time step
2. **Optimal action percentage** - The percentage of times each algorithm selects the best action

Sources: [chapter02/ten_armed_testbed.py:101-115]()

## Performance Visualization

The code generates several figures to compare the performance of different algorithms:

```mermaid
graph TD
    subgraph "Bandit Performance Visualizations"
        A["figure_2_1() - 
          Reward distributions"]
        B["figure_2_2() - 
          Epsilon-greedy comparison"]
        C["figure_2_3() - 
          Optimistic initialization"]
        D["figure_2_4() - 
          UCB vs Epsilon-greedy"]
        E["figure_2_5() - 
          Gradient bandit comparison"]
        F["figure_2_6() - 
          Parameter study 
          across all algorithms"]
    end
```

### Epsilon-greedy Comparison
The `figure_2_2()` function compares epsilon-greedy with different epsilon values (0, 0.01, 0.1):
- Higher epsilon values lead to more exploration, potentially finding better actions
- Lower epsilon values exploit known good actions more consistently

Sources: [chapter02/ten_armed_testbed.py:126-148]()

### UCB vs Epsilon-greedy
The `figure_2_4()` function compares UCB (`c=2`) with epsilon-greedy (`ε=0.1`):
- UCB provides more systematic exploration focused on uncertain actions
- Epsilon-greedy provides uniformly random exploration

Sources: [chapter02/ten_armed_testbed.py:167-180]()

### Gradient Bandit Analysis
The `figure_2_5()` function examines gradient bandits with different step sizes and with/without baseline:
- Using a baseline typically improves performance
- Step size affects learning speed and stability

Sources: [chapter02/ten_armed_testbed.py:183-202]()

### Algorithm Parameter Study
The `figure_2_6()` function conducts a comprehensive parameter study across all algorithms:
- Epsilon-greedy: Varying epsilon values
- UCB: Varying confidence parameter
- Gradient bandit: Varying step size
- Optimistic initialization: Varying initial values

Sources: [chapter02/ten_armed_testbed.py:205-235]()

## Bandit Environment Configuration

The repository implements bandits with configurable reward distributions. By default, each action's true reward is drawn from a normal distribution:

```python
# real reward for each action
self.q_true = np.random.randn(self.k) + self.true_reward
```

When an action is selected, the observed reward is drawn from a normal distribution centered around that action's true reward:

```python
# generate the reward under N(real reward, 1)
reward = np.random.randn() + self.q_true[action]
```

This models the stochastic nature of real-world rewards and creates the exploration-exploitation dilemma that bandit algorithms aim to solve.

Sources: [chapter02/ten_armed_testbed.py:45-46](), [chapter02/ten_armed_testbed.py:79]()

## Algorithm Execution Flow

The following diagram illustrates the execution flow when running an experiment with bandit algorithms:

```mermaid
sequenceDiagram
    participant Main as Main Function
    participant Sim as simulate()
    participant Bandit as Bandit Class
    participant Act as act() Method
    participant Step as step() Method
    
    Main->>Sim: Call with bandit configurations
    loop For each bandit configuration
        Sim->>Bandit: reset()
        loop For each run
            loop For each time step
                Sim->>Act: Select action
                Act-->>Sim: Return selected action
                Sim->>Step: Take action
                Step-->>Sim: Return reward
                Note over Step: Update value estimates
            end
        end
    end
    Sim-->>Main: Return performance metrics
    Main->>Main: Generate visualizations
```

Sources: [chapter02/ten_armed_testbed.py:101-115](), [chapter02/ten_armed_testbed.py:238-244]()

## Integration with Repository

The bandit algorithms serve as foundational components in the repository's progression of reinforcement learning techniques.

```mermaid
graph TD
    subgraph "Learning Progression"
        A["Multi-armed Bandits
         (Chapter 2)"]
        B["Dynamic Programming
         (Chapter 3)"]
        C["Monte Carlo Methods
         (Chapter 3)"]
        D["Temporal Difference Learning
         (Chapter 3)"]
        E["Function Approximation
         (Chapter 5)"]
        F["Policy Gradient Methods
         (Chapter 6)"]
        
        A --> B
        A --> C
        A --> D
        D --> E
        E --> F
    end
```

The bandit problem introduces key reinforcement learning concepts in a simplified setting:
- Value estimation from experience
- Balancing exploration and exploitation
- Different approaches to action selection
- Comparing algorithm performance

These concepts are foundation for more complex methods in the repository.

Sources: [chapter02/ten_armed_testbed.py]()

---

# Page: Tabular Solution Methods

# Tabular Solution Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the tabular solution methods implemented in the repository, which represent the foundation of reinforcement learning algorithms. These methods use table-based representations for value functions and policies, with separate entries for each state or state-action pair. For more specific information about function approximation approaches that handle larger state spaces, see [Function Approximation](#5).

## Introduction to Tabular Methods

Tabular solution methods form the backbone of reinforcement learning algorithms, implementing the foundational techniques described in chapters 3-7 of Sutton & Barto's book. These methods represent value functions and policies using explicit tables with entries for each state or state-action pair.

The main categories of tabular methods implemented in this repository include:

```mermaid
graph TD
    subgraph "Tabular Solution Methods"
        direction LR
        A["Tabular Methods"] --> B["Dynamic Programming"]
        A --> C["Monte Carlo Methods"]
        A --> D["Temporal Difference Learning"]
        
        B --> B1["Policy Evaluation"]
        B --> B2["Policy Iteration"]
        B --> B3["Value Iteration"]
        
        C --> C1["MC Prediction"]
        C --> C2["MC with Exploring Starts"]
        C --> C3["On-policy MC Control"]
        C --> C4["Off-policy MC Control"]
        
        D --> D1["TD(0) Prediction"]
        D --> D2["SARSA Control"]
        D --> D3["Q-Learning Control"]
        D --> D4["Double Q-Learning"]
        D --> D5["n-step TD Methods"]
    end
```

Sources: README.md

## Implementation Architecture

The repository implements these tabular methods with a common pattern that separates the environment, the learning algorithm, and the visualization components:

```mermaid
graph LR
    subgraph "Tabular Methods Implementation Structure"
        Env["Environment Interface"] --> States["State Representation"]
        Env --> Rewards["Reward Function"]
        
        Algorithm["RL Algorithm"] --> ValFunc["Value Function Table"]
        Algorithm --> Policy["Policy Table"]
        
        ValFunc --> Policy
        
        Env --"state, reward"--> Algorithm
        Algorithm --"action"--> Env
        
        Algorithm --> Visualization["Result Visualization"]
    end
```

Sources: README.md

## Dynamic Programming Methods

Dynamic Programming (DP) methods solve reinforcement learning problems by iteratively improving value functions and policies using the Bellman equations, assuming a perfect model of the environment.

### Implemented DP Methods

The repository includes implementations of:

1. **Policy Evaluation**: Iteratively computes the value function for a given policy.
2. **Policy Iteration**: Iterates between policy evaluation and policy improvement.
3. **Value Iteration**: Directly computes the optimal value function.

### Main Examples

```mermaid
graph TD
    subgraph "Dynamic Programming Examples"
        DP["Dynamic Programming"] --> GW["GridWorld Example"]
        DP --> CR["Car Rental Problem"]
        DP --> GP["Gambler's Problem"]
        
        GW --> PE["chapter03/grid_world.py: Policy Evaluation"]
        GW --> PI["chapter04/grid_world.py: Policy Iteration"]
        
        CR --> CarVI["chapter04/car_rental.py: Value Iteration"]
        
        GP --> GambVI["chapter04/gamblers_problem.py: Value Iteration"]
    end
```

#### GridWorld
- Simple environment to demonstrate basic DP concepts
- States are positions in a grid
- Actions are movements in four directions

#### Car Rental Problem
- Jack's car rental problem from the textbook
- States represent number of cars at two locations
- Actions represent car movements between locations
- Stochastic customer requests and returns

#### Gambler's Problem
- Agent must decide how much to stake at each step
- Goal is to reach a target sum
- Value iteration provides optimal betting strategy

Sources: README.md

## Monte Carlo Methods

Monte Carlo (MC) methods learn from complete episodes of experience, updating value estimates based on the observed returns.

### Implemented MC Methods

The repository implements:

1. **Monte Carlo Prediction**: Estimates the value function for a given policy.
2. **Monte Carlo with Exploring Starts**: Control method ensuring all state-action pairs are visited.
3. **On-policy Monte Carlo Control**: Improves policy while following it (ε-greedy).
4. **Off-policy Monte Carlo Control**: Learns from data generated by a different policy.

### Main Examples

```mermaid
graph TD
    subgraph "Monte Carlo Examples"
        MC["Monte Carlo Methods"] --> BJ["Blackjack Example"]
        
        BJ --> BJPred["chapter05/blackjack.py: MC Prediction"]
        BJ --> BJOnPolicy["chapter05/blackjack.py: On-policy MC Control"]
        BJ --> BJOffPolicy["chapter05/blackjack.py: Off-policy MC Control"]
        
        BJPred --> ValFunc["State-Value Function Approximation"]
        BJOnPolicy --> OptPolicy["Optimal Policy for Blackjack"]
        BJOffPolicy --> WIS["Weighted Importance Sampling"]
    end
```

#### Blackjack
- Card game environment with dealer and player
- States include player's sum, dealer's showing card, and usable ace
- Action space: stick or hit
- Monte Carlo methods learn the optimal policy without prior knowledge of the game dynamics

Sources: README.md

## Temporal Difference Learning

Temporal Difference (TD) methods combine ideas from Monte Carlo and Dynamic Programming, learning from incomplete episodes and bootstrapping.

### Implemented TD Methods

The repository includes:

1. **TD(0) Prediction**: Basic TD learning for value function estimation.
2. **SARSA**: On-policy TD control.
3. **Q-Learning**: Off-policy TD control.
4. **Double Q-Learning**: Variant that reduces maximization bias.
5. **n-step TD Methods**: Generalizations that look n steps ahead.

### Main Examples

```mermaid
graph TD
    subgraph "TD Learning Examples"
        TD["Temporal Difference Learning"] --> RW["Random Walk Example"]
        TD --> WGW["Windy GridWorld Example"]
        TD --> CW["Cliff Walking Example"]
        
        RW --> RWPred["chapter06/random_walk.py: TD(0) Prediction"]
        RW --> RWBatch["chapter06/batch_updating.py: Batch TD"]
        
        WGW --> WGWSarsa["chapter06/windy_grid_world.py: SARSA"]
        
        CW --> CWSarsa["chapter06/cliff_walking.py: SARSA"]
        CW --> CWQ["chapter06/cliff_walking.py: Q-Learning"]
        CW --> CWDQ["chapter06/cliff_walking.py: Double Q-Learning"]
        
        TD --> NS["n-step TD Methods"]
        NS --> NSPred["chapter07/random_walk.py: n-step TD Prediction"]
    end
```

#### Random Walk
- Simple 1D environment to compare prediction methods
- States are positions on a line
- Transitions move left or right with equal probability

#### Windy GridWorld
- Extension of GridWorld with "wind" pushing the agent
- Used to demonstrate SARSA control

#### Cliff Walking
- GridWorld variant with a cliff region
- Used to compare SARSA (safer paths) with Q-learning (optimal but risky paths)
- Also implements Double Q-learning to address maximization bias

Sources: README.md

## Comparison of Tabular Methods

The following table summarizes the key characteristics of the tabular methods implemented in the repository:

| Method | Category | Model Required | Learning Style | Bootstrapping | Example Applications |
|--------|----------|----------------|----------------|---------------|---------------------|
| Policy Evaluation | DP | Yes | Iterative | Yes | GridWorld policy assessment |
| Policy Iteration | DP | Yes | Iterative | Yes | GridWorld optimal policy |
| Value Iteration | DP | Yes | Iterative | Yes | Car Rental, Gambler's Problem |
| MC Prediction | MC | No | Episodic | No | Blackjack value function |
| MC Control | MC | No | Episodic | No | Blackjack optimal strategy |
| TD(0) | TD | No | Incremental | Yes | Random Walk prediction |
| SARSA | TD | No | Incremental | Yes | Windy GridWorld, Cliff Walking |
| Q-Learning | TD | No | Incremental | Yes | Cliff Walking |
| Double Q-Learning | TD | No | Incremental | Yes | Cliff Walking, Maximization Bias |
| n-step TD | TD | No | Incremental | Partial | Random Walk comparison |

Sources: README.md

## Implementation Details

The tabular methods share common implementation patterns while differing in specific update rules and exploration strategies:

```mermaid
graph TD
    subgraph "Tabular Methods Implementation Components"
        State["State Representation"] --> TabularValue["Value Function Table"]
        Action["Action Space"] --> QTable["Action-Value Table"]
        
        TabularValue --> PolicyDeriv["Derived Policy"]
        QTable --> EpsGreedy["Epsilon-Greedy Policy"]
        
        Update["Update Rules"] --> DPUpdate["DP: Full Backup"]
        Update --> MCUpdate["MC: Episode Return"]
        Update --> TDUpdate["TD: Bootstrapped Update"]
        
        Exploration["Exploration Methods"] --> EPSoft["Epsilon-Soft"]
        Exploration --> ExpStart["Exploring Starts"]
        Exploration --> UCB["Upper Confidence Bound"]
    end
```

### Value Function Representation
In tabular methods, value functions are stored as:
- State-value tables (`V(s)`) for prediction and some control algorithms
- Action-value tables (`Q(s,a)`) for most control algorithms

### Policy Derivation
- **Deterministic policies**: Taking the action with maximum value
- **Stochastic policies**: Probability distributions over actions (e.g., ε-greedy)

### Update Mechanisms
- **DP updates**: Based on Bellman equations using all possible next states
- **MC updates**: Based on complete episode returns
- **TD updates**: Based on immediate reward and estimated value of next state

Sources: README.md

## Conclusion

Tabular solution methods provide the foundation for understanding reinforcement learning concepts and algorithms. While limited to problems with small, discrete state spaces, they establish the theoretical principles that extend to more advanced function approximation methods.

For more detailed information on specific categories of tabular methods, refer to:
- [Dynamic Programming](#3.1)
- [Monte Carlo Methods](#3.2)
- [Temporal Difference Learning](#3.3)
- [TD Control Methods](#3.4)

---

# Page: Dynamic Programming

# Dynamic Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter04/car_rental.py](chapter04/car_rental.py)
- [chapter04/gamblers_problem.py](chapter04/gamblers_problem.py)
- [images/figure_4_3.png](images/figure_4_3.png)

</details>



This document explains the Dynamic Programming (DP) implementations in the codebase, which provides model-based solutions to reinforcement learning problems where the environment dynamics are completely known. Dynamic Programming forms the foundation for many reinforcement learning algorithms and serves as a benchmark for comparing other solution methods.

For information about Monte Carlo methods, which are model-free alternatives, see [Monte Carlo Methods](#3.2).

## Dynamic Programming Overview

Dynamic Programming represents a collection of algorithms that compute optimal policies when a perfect model of the environment is available. The repository implements two classic dynamic programming algorithms:

1. **Policy Iteration** - Demonstrated in the Car Rental problem
2. **Value Iteration** - Demonstrated in the Gambler's problem

```mermaid
graph TD
    subgraph "Dynamic Programming Algorithms"
        DP["Dynamic Programming"]
        DP --> PI["Policy Iteration"]
        DP --> VI["Value Iteration"]
        
        PI --> PE["Policy Evaluation"]
        PI --> PImprove["Policy Improvement"]
        
        VI --> Bellman["Bellman Optimality Update"]
        VI --> Greedy["Greedy Policy Extraction"]
    end
```

Sources: [chapter04/car_rental.py](), [chapter04/gamblers_problem.py]()

## Value Iteration: Gambler's Problem

The Gambler's Problem implementation demonstrates value iteration, which directly computes the optimal value function and then extracts an optimal policy.

### Problem Description

In the Gambler's Problem:
- A gambler has a certain amount of capital (state)
- The gambler can bet any amount up to their current capital (action)
- The game is a coin flip with probability `p_h` of heads (winning)
- The gambler wins if they reach a goal capital (G)
- The objective is to find the optimal betting strategy

```mermaid
graph LR
    subgraph "Gambler's Problem Environment"
        State["State: Capital\n(0-100)"] --> Action["Action: Bet Amount\n(0 to current capital)"]
        Action --> Outcome["Outcome:\nWin (p_h = 0.4) or Lose (p_l = 0.6)"]
        Outcome --> NewState["New State:\nCapital + bet (win)\nCapital - bet (lose)"]
        NewState --> Terminal{"Terminal?\nCapital = 0 or Capital = 100"}
    end
```

Sources: [chapter04/gamblers_problem.py:15-22]()

### Implementation Details

The value iteration implementation follows these steps:

1. Initialize value function `V(s)` with zeros for all states except the terminal state
2. Repeatedly update `V(s)` using the Bellman optimality equation
3. Extract the optimal policy once the value function converges

```mermaid
flowchart TD
    subgraph "Value Iteration Implementation"
        Init["Initialize V(s)\nV(GOAL) = 1, V(other) = 0"]
        Update["For each state (capital):\nEvaluate all possible actions (bets)\nV(s) = max_a(expected_return)"]
        Converge{"Converged?\n|V_new - V_old| < ε"}
        Policy["Extract policy:\nπ(s) = argmax_a(expected_return)"]
        
        Init --> Update
        Update --> Converge
        Converge -- "No" --> Update
        Converge -- "Yes" --> Policy
    end
```

Sources: [chapter04/gamblers_problem.py:25-49]()

The core value iteration update happens in the loop that iterates through all states and calculates the expected return for each possible action:

```python
for state in STATES[1:GOAL]:
    # get possilbe actions for current state
    actions = np.arange(min(state, GOAL - state) + 1)
    action_returns = []
    for action in actions:
        action_returns.append(
            HEAD_PROB * state_value[state + action] + (1 - HEAD_PROB) * state_value[state - action])
    new_value = np.max(action_returns)
    state_value[state] = new_value
```

After convergence, the optimal policy is extracted by finding the action that maximizes the expected return at each state:

```python
policy = np.zeros(GOAL + 1)
for state in STATES[1:GOAL]:
    actions = np.arange(min(state, GOAL - state) + 1)
    action_returns = []
    for action in actions:
        action_returns.append(
            HEAD_PROB * state_value[state + action] + (1 - HEAD_PROB) * state_value[state - action])
    policy[state] = actions[np.argmax(np.round(action_returns[1:], 5)) + 1]
```

Sources: [chapter04/gamblers_problem.py:32-62]()

## Policy Iteration: Car Rental Problem

The Car Rental problem demonstrates policy iteration, which alternates between policy evaluation and policy improvement until an optimal policy is found.

### Problem Description

In the Car Rental problem:
- Two locations can each have 0-20 cars
- Cars can be moved between locations overnight (up to 5 cars)
- Rental requests and returns follow Poisson distributions
- Reward: $10 for each car rented
- Cost: $2 for each car moved between locations
- Goal: Maximize expected profit

```mermaid
graph TD
    subgraph "Car Rental Problem Components"
        State["State: [cars_loc1, cars_loc2]"]
        Action["Action: # Cars to Move\n(-5 to +5)"]
        Reward["Reward: 10*rented_cars - 2*|moved_cars|"]
        
        State --> Action
        Action --> Process["Process:\n1. Move cars overnight\n2. Receive rental requests\n3. Earn rewards for rentals\n4. Receive returned cars"]
        Process --> Reward
        Process --> NextState["Next State: [new_cars_loc1, new_cars_loc2]"]
    end
```

Sources: [chapter04/car_rental.py:18-43]()

### Implementation Details

The policy iteration implementation follows these steps:

1. Initialize policy and value function
2. Policy Evaluation: Update the value function for the current policy
3. Policy Improvement: Update the policy based on the new value function
4. Repeat until the policy stabilizes

```mermaid
flowchart TD
    subgraph "Policy Iteration Implementation"
        Init["Initialize policy π(s) and V(s) with zeros"]
        Eval["Policy Evaluation:\nRepeatedly update V(s) for current policy π"]
        Improve["Policy Improvement:\nFor each state, set π(s) = argmax_a(expected_return)"]
        Stable{"Policy stable?"}
        
        Init --> Eval
        Eval --> Improve
        Improve --> Stable
        Stable -- "No" --> Eval
        Stable -- "Yes" --> End["Return optimal policy"]
    end
```

Sources: [chapter04/car_rental.py:124-176]()

The expected return for a state-action pair is calculated by considering all possible rental requests and returns according to their Poisson probabilities:

```python
def expected_return(state, action, state_value, constant_returned_cars):
    # Calculate expected return for taking action in state
    # considering all possible rental requests and returns
```

The policy evaluation step updates the value function for the current policy:

```python
while True:
    old_value = value.copy()
    for i in range(MAX_CARS + 1):
        for j in range(MAX_CARS + 1):
            new_state_value = expected_return([i, j], policy[i, j], value, constant_returned_cars)
            value[i, j] = new_state_value
    max_value_change = abs(old_value - value).max()
    if max_value_change < 1e-4:
        break
```

The policy improvement step updates the policy based on the current value function:

```python
policy_stable = True
for i in range(MAX_CARS + 1):
    for j in range(MAX_CARS + 1):
        old_action = policy[i, j]
        action_returns = []
        for action in actions:
            if (0 <= action <= i) or (-j <= action <= 0):
                action_returns.append(expected_return([i, j], action, value, constant_returned_cars))
            else:
                action_returns.append(-np.inf)
        new_action = actions[np.argmax(action_returns)]
        policy[i, j] = new_action
        if policy_stable and old_action != new_action:
            policy_stable = False
```

Sources: [chapter04/car_rental.py:139-165]()

## Dynamic Programming Components and Patterns

The Dynamic Programming implementations share common components and patterns:

```mermaid
graph TD
    subgraph "Dynamic Programming Components"
        States["States: Problem-specific state space"]
        Actions["Actions: Possible actions at each state"]
        TransFunc["Transition Function: P(s'|s,a)"]
        RewardFunc["Reward Function: R(s,a,s')"]
        DiscountFactor["Discount Factor: γ (GAMMA)"]
        
        States --> ValueFunc["Value Function: V(s)"]
        Actions --> Policy["Policy: π(s)"]
        TransFunc --> BellmanEq["Bellman Equation"]
        RewardFunc --> BellmanEq
        DiscountFactor --> BellmanEq
        
        BellmanEq --> ValueFunc
        ValueFunc --> Policy
        Policy --> OptimalPolicy["Optimal Policy: π*(s)"]
    end
```

Sources: [chapter04/car_rental.py:64-121](), [chapter04/gamblers_problem.py:25-62]()

### Key Implementation Patterns:

1. **State Representation**:
   - States are represented as indices in arrays (Gambler's Problem) or as tuples/lists (Car Rental)
   - Value functions are stored in numpy arrays with dimensions matching the state space

2. **Action Space**:
   - Actions are defined based on problem constraints
   - In Gambler's Problem: actions are possible bet amounts
   - In Car Rental: actions are the number of cars to move (-5 to +5)

3. **Bellman Equations**:
   - Both algorithms implement Bellman equations for updates
   - Value Iteration uses the Bellman optimality equation
   - Policy Iteration uses the Bellman expectation equation for evaluation

4. **Convergence Criteria**:
   - Stop iterating when the maximum change in the value function falls below a threshold
   - For policy iteration, also check if the policy remains unchanged

5. **Visualization**:
   - Both implementations generate plots to visualize the value function and policy

Sources: [chapter04/car_rental.py:124-179](), [chapter04/gamblers_problem.py:64-78]()

## Relation to the Reinforcement Learning Framework

Dynamic Programming fits into the larger reinforcement learning framework as follows:

```mermaid
graph TD
    subgraph "RL Algorithm Classification"
        RL["Reinforcement Learning\nAlgorithms"]
        
        RL --> ModelBased["Model-Based Methods"]
        RL --> ModelFree["Model-Free Methods"]
        
        ModelBased --> DP["Dynamic Programming"]
        DP --> PI["Policy Iteration\n(car_rental.py)"]
        DP --> VI["Value Iteration\n(gamblers_problem.py)"]
        
        ModelFree --> MC["Monte Carlo Methods\n(Chapter 3.2)"]
        ModelFree --> TD["Temporal Difference\n(Chapter 3.3-3.4)"]
    end
```

Sources: [chapter04/car_rental.py](), [chapter04/gamblers_problem.py]()

### Key Characteristics:

1. **Model-Based**: Dynamic Programming requires complete knowledge of the environment dynamics (transition probabilities and rewards)

2. **Computational Requirements**:
   - DP methods require extensive computation for large state spaces
   - Both implementations use optimizations:
     - Caching Poisson probabilities in Car Rental
     - Using in-place updates for efficiency

3. **Limitations**:
   - The "curse of dimensionality": state space grows exponentially with problem dimensions
   - Requires complete model knowledge, which is often unavailable in practical problems

4. **Practical Applications**:
   - Used as a baseline for comparing other algorithms
   - Solutions to simplified problems provide insights for more complex ones
   - Useful for planning when a model is available

Sources: [chapter04/car_rental.py:53-61](), [chapter04/car_rental.py:104-120]()

---

# Page: Monte Carlo Methods

# Monte Carlo Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter05/blackjack.py](chapter05/blackjack.py)
- [images/figure_5_1.png](images/figure_5_1.png)
- [images/figure_5_2.png](images/figure_5_2.png)
- [images/figure_5_3.png](images/figure_5_3.png)

</details>



This page documents the implementation of Monte Carlo methods for reinforcement learning as found in the repository. Monte Carlo methods learn value functions and optimal policies directly from episodes of experience without requiring prior knowledge of environment dynamics. This implementation focuses on the blackjack environment, a classic testbed for Monte Carlo methods in reinforcement learning.

For other tabular solution methods like Dynamic Programming, see [Dynamic Programming](#3.1), and for Temporal Difference Learning, see [Temporal Difference Learning](#3.3).

## Core Concepts

Monte Carlo methods are characterized by:

1. Learning from complete episodes of experience (end-to-end interactions)
2. Estimating values by averaging returns observed from actual experience
3. No bootstrapping (unlike temporal difference methods)
4. Simple, model-free approach that requires only sample episodes

```mermaid
flowchart TD
    subgraph "Monte Carlo Methods Core Process"
        A["Generate Episode"] --> B["Observe Complete Episode"]
        B --> C["Calculate Return for Each State/Action"]
        C --> D["Update Value Estimates"]
        D --> E["Update Policy (for control)"]
        E --> A
    end
```

Sources: [chapter05/blackjack.py:180-276]()

## Blackjack Environment

The implementation uses blackjack as the primary environment, which is particularly well-suited for Monte Carlo methods because:

1. It has episodic interactions with clear terminal states
2. The state space is manageable for tabular methods
3. The optimal policy is non-trivial

The blackjack environment in this implementation has the following components:

```mermaid
classDiagram
    class "Blackjack Environment" {
        +Actions: HIT, STAND
        +State: (usable_ace, player_sum, dealer_card)
        +Reward: Win(+1), Draw(0), Lose(-1)
        +play(policy_player, initial_state, initial_action)
    }
    
    class "Player Policy" {
        +target_policy_player(usable_ace, player_sum, dealer_card)
        +behavior_policy_player(usable_ace, player_sum, dealer_card)
    }
    
    class "Dealer Policy" {
        +POLICY_DEALER[22]
        +Hit if sum < 17
        +Stand if sum >= 17
    }
    
    "Blackjack Environment" --> "Player Policy" : uses
    "Blackjack Environment" --> "Dealer Policy" : uses
```

Sources: [chapter05/blackjack.py:17-178]()

### State Representation

The blackjack state is represented by a tuple of:
- Whether the player has a usable ace (boolean)
- Player's sum (integer)
- Dealer's showing card (integer)

### Action Space

Two possible actions:
- `ACTION_HIT` (0): Take another card
- `ACTION_STAND` (1): End the player's turn

### Policies

The implementation includes predefined policies:
1. `POLICY_PLAYER`: Deterministic policy for the player
2. `POLICY_DEALER`: Fixed dealer policy (hit on sums less than 17)
3. `target_policy_player`: Function form of the target policy
4. `behavior_policy_player`: Random policy (50% hit, 50% stand) for exploration

Sources: [chapter05/blackjack.py:22-44]()

## Implementation Approaches

The repository implements three main Monte Carlo methods:

### 1. On-Policy Monte Carlo Evaluation

The on-policy Monte Carlo method estimates state values by generating episodes following a fixed policy, then averaging the returns observed after visiting each state.

```mermaid
flowchart TD
    subgraph "monte_carlo_on_policy function"
        A["Initialize state value tables"] --> B["Generate episode using target policy"]
        B --> C["For each state in episode"]
        C --> D["Increment state visit count"]
        D --> E["Add observed return to state value"]
        E --> F["Generate more episodes (loop)"]
        F -->|"After all episodes"| G["Compute average returns (divide value sums by counts)"]
    end
```

Key implementation details:
- Maintains separate value tables for states with usable ace and without usable ace
- Uses first-visit counting (only counts first occurrence of state in episode)
- Estimates values by averaging returns over episodes

Sources: [chapter05/blackjack.py:180-199]()

### 2. Monte Carlo with Exploring Starts

This method applies Monte Carlo control with exploring starts to find the optimal policy:

```mermaid
flowchart TD
    subgraph "monte_carlo_es function"
        A["Initialize state-action values"] --> B["Start episode with random state and action"]
        B --> C["Follow behavior policy for remaining steps"]
        C --> D["Observe return for episode"]
        D --> E["Update state-action values for first visits"]
        E --> F["Update behavior policy (greedy w.r.t. current values)"]
        F --> G["Generate more episodes (loop)"]
    end
```

Key implementation details:
- Maintains state-action values `(player_sum, dealer_card, usable_ace, action)`
- Uses exploring starts: starts episodes with random state-action pairs
- Implements first-visit updates
- Policy improvement through greedy action selection

Sources: [chapter05/blackjack.py:202-240]()

### 3. Off-Policy Monte Carlo

The off-policy method estimates values of a target policy while following a different behavior policy:

```mermaid
flowchart TD
    subgraph "monte_carlo_off_policy function"
        A["Initialize return and importance sampling ratio arrays"] --> B["Generate episode using behavior policy"]
        B --> C["Calculate importance sampling ratio"]
        C --> D["Record return and ratio"]
        D --> E["Generate more episodes (loop)"]
        E -->|"After all episodes"| F["Compute estimates using ordinary and weighted sampling"]
    end
```

Key implementation details:
- Uses importance sampling to correct for difference between behavior and target policies
- Implements both ordinary importance sampling and weighted importance sampling
- Focuses on estimating the value of a specific initial state
- Compares convergence properties of the two approaches

Sources: [chapter05/blackjack.py:242-276]()

## Visualization Functions

The implementation includes three visualization functions that produce figures corresponding to those in the Sutton & Barto textbook:

### Figure 5.1: State-Value Estimates

This visualization shows the state-value function estimated by on-policy Monte Carlo after 10,000 and 500,000 episodes:

```mermaid
flowchart LR
    subgraph "figure_5_1 function"
        A["Run monte_carlo_on_policy with 10,000 episodes"] --> C["Create heatmaps for state values"]
        B["Run monte_carlo_on_policy with 500,000 episodes"] --> C
        C --> D["Plot four panels: value functions with/without usable ace"]
    end
```

Sources: [chapter05/blackjack.py:279-305]()

### Figure 5.2: Optimal Policy and State Values

This visualization shows the optimal policy and corresponding state values found by Monte Carlo with exploring starts:

```mermaid
flowchart LR
    subgraph "figure_5_2 function"
        A["Run monte_carlo_es with 500,000 episodes"] --> B["Extract optimal policy (argmax of state-action values)"]
        B --> C["Extract state values (max of state-action values)"]
        C --> D["Plot four panels: policy and value functions with/without usable ace"]
    end
```

Sources: [chapter05/blackjack.py:307-339]()

### Figure 5.3: Ordinary vs. Weighted Importance Sampling

This visualization compares the mean squared error of ordinary and weighted importance sampling over episodes:

```mermaid
flowchart LR
    subgraph "figure_5_3 function"
        A["Run monte_carlo_off_policy multiple times"] --> B["Calculate mean squared error against true value"]
        B --> C["Plot MSE curves for ordinary and weighted sampling"]
    end
```

Sources: [chapter05/blackjack.py:341-364]()

## Key Components in Code

The following table outlines the key functions and their purposes in the Monte Carlo implementation:

| Function | Purpose |
|----------|---------|
| `play(policy_player, initial_state, initial_action)` | Simulates a blackjack game following the provided policy, returns state, reward, and trajectory |
| `monte_carlo_on_policy(episodes)` | Implements on-policy Monte Carlo evaluation |
| `monte_carlo_es(episodes)` | Implements Monte Carlo with exploring starts for control |
| `monte_carlo_off_policy(episodes)` | Implements off-policy Monte Carlo with importance sampling |
| `figure_5_1()`, `figure_5_2()`, `figure_5_3()` | Generate visualizations matching figures from the textbook |

Sources: [chapter05/blackjack.py:57-178](), [chapter05/blackjack.py:180-364]()

## Data Flow and Interactions

The following diagram shows how the components interact during execution:

```mermaid
sequenceDiagram
    participant Main as "Main Entry Point"
    participant GameSim as "play() function"
    participant MC as "Monte Carlo Methods"
    participant Viz as "Visualization Functions"
    
    Main->>MC: Call monte_carlo_on_policy/es/off_policy
    MC->>GameSim: Generate episodes via play()
    GameSim-->>MC: Return state, reward, trajectory
    MC->>MC: Update value estimates
    MC-->>Main: Return value estimates
    Main->>Viz: Call figure_5_1/5_2/5_3
    Viz->>MC: Use value estimates
    Viz-->>Main: Generate figures
```

Sources: [chapter05/blackjack.py:366-370]()

## Execution Process

When the blackjack.py file is executed, it runs all three visualization functions to recreate the figures from the textbook:

1. Runs `figure_5_1()` to generate state-value estimates from on-policy Monte Carlo
2. Runs `figure_5_2()` to generate optimal policy and state values from Monte Carlo ES
3. Runs `figure_5_3()` to compare ordinary and weighted importance sampling

The generated figures are saved to the images directory as PNG files.

Sources: [chapter05/blackjack.py:366-370]()

## Example Results

The implementation generates figures that show:

1. State value functions for blackjack with and without usable ace after different numbers of training episodes
2. The optimal policy for blackjack, showing when to hit vs. stand based on the player's sum and dealer's card
3. Comparison of ordinary and weighted importance sampling, highlighting the lower variance of weighted sampling

These results match Figures 5.1, 5.2, and 5.3 in the Sutton & Barto textbook, demonstrating the effectiveness of the implemented Monte Carlo methods.

Sources: [images/figure_5_3.png]()

---

# Page: Temporal Difference Learning

# Temporal Difference Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter06/random_walk.py](chapter06/random_walk.py)
- [chapter11/counterexample.py](chapter11/counterexample.py)
- [images/example_6_2.png](images/example_6_2.png)
- [images/figure_11_2.png](images/figure_11_2.png)
- [images/figure_11_6.png](images/figure_11_6.png)
- [images/figure_11_7.png](images/figure_11_7.png)
- [images/figure_6_2.png](images/figure_6_2.png)

</details>



Temporal Difference (TD) Learning is a foundational reinforcement learning method that combines elements of Monte Carlo methods and dynamic programming. This page documents the implementation of TD learning algorithms in the codebase, focusing on the basic TD(0) prediction method, batch learning implementations, and comparisons with Monte Carlo methods. For information about TD control methods like Sarsa and Q-learning, see [TD Control Methods](#3.4).

## Core Concepts

Temporal Difference learning is characterized by learning directly from episodes of experience without waiting for the final outcome. It updates estimates based on existing estimates (bootstrapping) - a process called TD update or TD backup.

The key equation in TD learning is:

```
V(St) ← V(St) + α[Rt+1 + γV(St+1) - V(St)]
```

Where:
- `V(St)` is the estimated value for state `St`
- `α` is the step size (learning rate)
- `Rt+1` is the reward received after taking action in state `St`
- `γ` is the discount factor
- `V(St+1)` is the estimated value for the next state `St+1`
- The term `[Rt+1 + γV(St+1) - V(St)]` is called the TD error

TD learning updates estimates during episodes rather than waiting until the end, making it particularly useful for continuous and non-terminating tasks.

Sources: [chapter06/random_walk.py:33-55](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter06/random_walk.py)

## Random Walk Example Implementation

The Random Walk example is a classic testbed for evaluating TD prediction methods.

### Environment Design

The Random Walk environment consists of a line of states with two terminal states at both ends:

```mermaid
graph LR
    T0["Terminal\n(Left)"] --- A --- B --- C --- D --- E --- T1["Terminal\n(Right)"]
    
    style T0 fill:white,stroke:black
    style T1 fill:white,stroke:black
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

In the implementation:
- States are labeled numerically: 0 (left terminal), 1-5 (A-E), and 6 (right terminal)
- The agent starts in the middle state (C, or state 3)
- At each step, the agent moves either left or right with equal probability
- All rewards are 0 except when reaching the right terminal state (value 1)
- The left terminal state has a value of 0

Sources: [chapter06/random_walk.py:15-28](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter06/random_walk.py)

### TD(0) Implementation

The TD(0) method is implemented in the `temporal_difference` function:

```mermaid
flowchart TD
    Start["Begin Episode"] --> InitState["Initialize State (3)"]
    InitState --> Loop["Loop until terminal state"]
    Loop --> Action["Take random action\n(left or right)"]
    Action --> NextState["Get next state"]
    NextState --> TDUpdate["TD Update:\nV(state) += α * (reward + γV(next_state) - V(state))"]
    TDUpdate --> CheckTerminal{"Is terminal\nstate?"}
    CheckTerminal -->|"No"| Loop
    CheckTerminal -->|"Yes"| End["End Episode"]
```

Key implementation details:
- The function updates state values during each step using the TD update rule
- The batch parameter controls whether updates happen immediately or are saved for batch updating
- The step size parameter (alpha) controls how much new information affects existing estimates

Sources: [chapter06/random_walk.py:33-55](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter06/random_walk.py)

## Monte Carlo vs TD Learning

The codebase implements both TD and Monte Carlo methods for the Random Walk problem, allowing direct comparison of their learning characteristics.

### Monte Carlo Implementation

The Monte Carlo method is implemented in the `monte_carlo` function:

```mermaid
flowchart TD
    Start["Begin Episode"] --> InitState["Initialize State (3)"]
    InitState --> Trajectory["Generate complete trajectory\nuntil terminal state"]
    Trajectory --> CheckTerminal{"Terminal State?"}
    CheckTerminal -->|"Right (6)"| SetReturn["Set return = 1.0"]
    CheckTerminal -->|"Left (0)"| SetReturnZero["Set return = 0.0"]
    SetReturn --> Update["For each state in trajectory:\nV(state) += α * (return - V(state))"]
    SetReturnZero --> Update
    Update --> End["End Episode"]
```

Unlike TD, Monte Carlo:
- Waits until the end of an episode to learn
- Updates based on actual returns rather than estimated next state values
- Does not bootstrap (rely on existing estimates)

Sources: [chapter06/random_walk.py:57-83](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter06/random_walk.py)

### Empirical Comparison

The codebase includes functions to compare TD and Monte Carlo methods across different dimensions:

1. **Value Estimation Progress** (`compute_state_value`): Shows how state value estimates evolve over episodes
2. **RMS Error** (`rms_error`): Compares the accuracy of both methods at different learning rates
3. **Batch Training** (`batch_updating`, `figure_6_2`): Examines how both methods perform under batch training conditions

Key findings visualized in the code outputs:
- TD methods typically converge faster for a given amount of experience
- Monte Carlo methods are less sensitive to the initial value estimates
- TD methods make more efficient use of limited experience in batch settings

Sources: 
- [chapter06/random_walk.py:85-97](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter06/random_walk.py)
- [chapter06/random_walk.py:99-128](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter06/random_walk.py)
- [chapter06/random_walk.py:130-197](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter06/random_walk.py)

## Batch TD Learning

Batch TD learning processes multiple experiences repeatedly to extract maximum information.

```mermaid
flowchart TD
    subgraph "Batch TD Learning Process"
        Start["Gather a batch of\nexperiences"] --> Loop["Repeat until convergence"]
        Loop --> Iterate["For each state transition in batch"]
        Iterate --> Compute["Compute TD error for each transition"]
        Compute --> Accumulate["Accumulate TD updates"]
        Accumulate --> Update["Apply accumulated updates\nto value function"]
        Update --> CheckConverge{"Updates\nsmall enough?"}
        CheckConverge -->|"No"| Loop
        CheckConverge -->|"Yes"| End["Return updated\nvalue function"]
    end
```

The implementation in `batch_updating`:
- Collects trajectories over multiple episodes without immediately updating values
- Repeatedly processes these experiences until the value function converges
- Demonstrates that TD converges to a different solution than Monte Carlo in batch settings
- Shows that TD learns the maximum-likelihood model's values, while Monte Carlo learns the actual expected values

Sources: [chapter06/random_walk.py:130-168](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter06/random_walk.py)

## Advanced TD Methods

The codebase also implements several advanced TD learning methods in Chapter 11.

### Semi-Gradient Off-Policy TD

Semi-gradient methods use function approximation for the value function. The off-policy version handles learning from data generated by a different policy than the one being evaluated.

Key components:
- Importance sampling ratio (`rho`) to correct for the difference between behavior and target policies
- Linear function approximation for value representation
- Semi-gradient updates that don't account for the impact of updates on future state values

Sources: [chapter11/counterexample.py:66-84](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter11/counterexample.py)

### TD with Gradient Correction (TDC)

TDC addresses the issue of instability in off-policy TD learning with function approximation.

```mermaid
flowchart TD
    Start["Take action according\nto behavior policy"] --> NextState["Observe next state"]
    NextState --> ComputeDelta["Compute TD error:\nδ = r + γ·V(next_state) - V(state)"]
    ComputeDelta --> UpdateTheta["Update primary weights (θ):\nθ += α·ρ·[δ·x(state) - γ·x(next_state)·(x(state)·w)]"]
    UpdateTheta --> UpdateWeight["Update secondary weights (w):\nw += β·ρ·[δ - x(state)·w]·x(state)"]
    UpdateWeight --> End["Return to Start"]
```

The TDC algorithm:
- Uses two sets of weights: primary (θ) for the value function and secondary (w) for correction
- Performs gradient correction to ensure stability in off-policy learning
- Converges to the TD fixed point even in challenging cases where regular TD diverges

Sources: [chapter11/counterexample.py:104-122](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter11/counterexample.py)

### Emphatic TD Method

Emphatic TD methods provide another solution to the instability problem by emphasizing certain states more than others.

The implementation tracks an "emphasis" value that modifies the update magnitude for each state:
- States that are visited more often under the target policy receive larger updates
- This approach balances the distribution mismatch between behavior and target policies
- Provides stability in cases where regular off-policy TD would diverge

Sources: [chapter11/counterexample.py:150-175](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter11/counterexample.py)

## Code Structure Overview

The TD learning implementations in this codebase are organized by chapter, corresponding to the Sutton & Barto textbook:

```mermaid
graph TD
    subgraph "TD Learning Implementation Structure"
        Basic["Basic TD Learning\n(chapter06/random_walk.py)"] --> Components
        Advanced["Advanced TD Methods\n(chapter11/counterexample.py)"] --> AdvComponents
        
        subgraph "Components"
            TD["temporal_difference()\nBasic TD(0) algorithm"]
            MC["monte_carlo()\nFor comparison"]
            Batch["batch_updating()\nBatch TD learning"]
            RMS["rms_error()\nError measurement"]
            Examples["example_6_2()\nfigure_6_2()\nVisualization"]
        end
        
        subgraph "AdvComponents"
            SemiGrad["semi_gradient_off_policy_TD()\nFunction approximation"]
            TDC["TDC()\nTD with gradient correction"]
            ExpTDC["expected_TDC()\nExpected update version"]
            EmphTD["expected_emphatic_TD()\nEmphatic TD method"]
            RMSVE["compute_RMSVE()\nError measurement"]
            RMSPBE["compute_RMSPBE()\nProjected Bellman Error"]
        end
    end
```

Sources: 
- [chapter06/random_walk.py](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter06/random_walk.py)
- [chapter11/counterexample.py](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter11/counterexample.py)

## Summary

Temporal Difference learning represents a fundamental approach in reinforcement learning that combines the sampling of Monte Carlo with the bootstrapping of dynamic programming. The implementation in this codebase demonstrates:

1. **Basic TD(0)** for state value prediction in the Random Walk environment
2. **Batch TD learning** showing the efficiency of TD methods in data reuse
3. **Comparisons with Monte Carlo methods** highlighting TD's faster convergence
4. **Advanced TD methods** including gradient correction and emphatic TD for stability with function approximation

TD methods form the foundation for many practical reinforcement learning algorithms, balancing the bias-variance tradeoff inherent in learning from experience. The methods implemented in this codebase illustrate both the theoretical properties and practical performance of TD learning across various settings.

Sources: 
- [chapter06/random_walk.py](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter06/random_walk.py)
- [chapter11/counterexample.py](https://github.com/ShangtongZhang/reinforcement-learning-an-introduction/blob/master/chapter11/counterexample.py)

---

# Page: TD Control Methods

# TD Control Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter06/cliff_walking.py](chapter06/cliff_walking.py)
- [images/figure_6_4.png](images/figure_6_4.png)
- [images/figure_6_6.png](images/figure_6_6.png)

</details>



This wiki page explains the implementation of Temporal Difference (TD) Control methods in the codebase, specifically Sarsa, Q-learning, and Expected Sarsa as implemented in the Cliff Walking environment. These methods extend the TD prediction methods to solve control problems where the goal is to find an optimal policy. For information about TD prediction methods, see [Temporal Difference Learning](#3.3).

## Overview of TD Control Methods

TD control methods combine TD learning with policy improvement techniques to find optimal policies. Unlike Dynamic Programming methods, TD control methods learn directly from experience without requiring a model of the environment. They can be classified as on-policy methods (like Sarsa) where the agent learns the value of the policy being followed, or off-policy methods (like Q-learning) where the agent learns about an optimal policy independent of the agent's actions.

```mermaid
graph TD
    subgraph "TD Control Methods Hierarchy"
        TD["Temporal Difference Control"]
        TD --> SARSA["Sarsa (On-policy)"]
        TD --> QL["Q-Learning (Off-policy)"]
        TD --> ES["Expected Sarsa"]
        
        SARSA --> UPDATE_S["Update Rule:
        Q(S,A) ← Q(S,A) + α[R + γQ(S',A') - Q(S,A)]"]
        
        QL --> UPDATE_Q["Update Rule:
        Q(S,A) ← Q(S,A) + α[R + γmax_a Q(S',a) - Q(S,A)]"]
        
        ES --> UPDATE_E["Update Rule:
        Q(S,A) ← Q(S,A) + α[R + γE[Q(S',·)] - Q(S,A)]"]
    end
```

Sources: [chapter06/cliff_walking.py:97-140]()

## Cliff Walking Environment

The repository implements the Cliff Walking environment to demonstrate and compare TD control methods. This is a grid world where an agent must navigate from a start position to a goal while avoiding a cliff.

```mermaid
graph TD
    subgraph "Cliff Walking Environment"
        direction LR
        S["START [3,0]"] --- C1["CLIFF (Reward: -100)"] --- C2["..."] --- C3["..."] --- G["GOAL [3,11]"]
        
        subgraph "Grid Details"
            W["WORLD_HEIGHT = 4"]
            WW["WORLD_WIDTH = 12"]
            R["Regular move: -1 reward"]
            CR["Fall off cliff: -100 reward
            and reset to START"]
        end
    end
```

The environment is defined with:
- A 4×12 grid (WORLD_HEIGHT × WORLD_WIDTH)
- START position at [3, 0]
- GOAL position at [3, 11]
- Cliff along the bottom row (row 2, columns 1-10)
- Falling off the cliff gives a -100 reward and resets the agent to START
- Each regular move gives a -1 reward

Sources: [chapter06/cliff_walking.py:15-20](), [chapter06/cliff_walking.py:38-40](), [chapter06/cliff_walking.py:41-60]()

## SARSA (On-Policy TD Control)

Sarsa (State-Action-Reward-State-Action) is an on-policy TD control method that updates Q-values based on the agent's actual behavior policy.

```mermaid
sequenceDiagram
    participant A as "Agent"
    participant E as "Environment"
    
    Note over A,E: Initialize Q(s,a) for all s,a
    Note over A: Observe initial state S
    Note over A: Choose action A using policy derived from Q
    
    loop For each step of episode
        A->>E: Take action A
        E->>A: Observe reward R, next state S'
        A->>A: Choose next action A' from S' using policy
        A->>A: Update Q(S,A) ← Q(S,A) + α[R + γQ(S',A') - Q(S,A)]
        A->>A: S ← S', A ← A'
    end
```

### Sarsa Implementation

The Sarsa algorithm is implemented in the `sarsa()` function:

1. Start from the initial state and choose an action using ε-greedy policy
2. Take the action, observe the reward and next state
3. Choose the next action from the next state using the same policy
4. Update the Q-value using the Sarsa update rule
5. Transition to the next state and action
6. Repeat until the goal is reached

The key update mechanism is:

```python
q_value[state[0], state[1], action] += step_size * (
        reward + GAMMA * target - q_value[state[0], state[1], action])
```

Where `target` is `q_value[next_state[0], next_state[1], next_action]` for regular Sarsa.

Sources: [chapter06/cliff_walking.py:85-90](), [chapter06/cliff_walking.py:97-122]()

## Q-Learning (Off-Policy TD Control)

Q-learning is an off-policy TD control method that directly approximates the optimal action-value function, independent of the policy being followed.

```mermaid
sequenceDiagram
    participant A as "Agent"
    participant E as "Environment"
    
    Note over A,E: Initialize Q(s,a) for all s,a
    Note over A: Observe initial state S
    
    loop For each step of episode
        A->>A: Choose action A from S using policy derived from Q
        A->>E: Take action A
        E->>A: Observe reward R, next state S'
        A->>A: Update Q(S,A) ← Q(S,A) + α[R + γmax_a Q(S',a) - Q(S,A)]
        A->>A: S ← S'
    end
```

### Q-learning Implementation

The Q-learning algorithm is implemented in the `q_learning()` function:

1. Start from the initial state
2. Choose an action using ε-greedy policy
3. Take the action, observe the reward and next state
4. Update the Q-value using the Q-learning update rule, which considers the maximum Q-value for the next state
5. Transition to the next state
6. Repeat until the goal is reached

The key update mechanism is:

```python
q_value[state[0], state[1], action] += step_size * (
        reward + GAMMA * np.max(q_value[next_state[0], next_state[1], :]) -
        q_value[state[0], state[1], action])
```

Sources: [chapter06/cliff_walking.py:85-90](), [chapter06/cliff_walking.py:128-140]()

## Expected Sarsa

Expected Sarsa is a variation of Sarsa that uses the expected value of the next state-action pair rather than the sampled value.

In Expected Sarsa, the `target` in the update rule is calculated as the expected Q-value over all possible actions from the next state, weighted by their probability under the current policy:

```python
target = 0.0
q_next = q_value[next_state[0], next_state[1], :]
best_actions = np.argwhere(q_next == np.max(q_next))
for action_ in ACTIONS:
    if action_ in best_actions:
        target += ((1.0 - EPSILON) / len(best_actions) + EPSILON / len(ACTIONS)) * q_value[next_state[0], next_state[1], action_]
    else:
        target += EPSILON / len(ACTIONS) * q_value[next_state[0], next_state[1], action_]
```

This implementation combines the ε-greedy policy with the Q-value for each action to compute the expected value.

Sources: [chapter06/cliff_walking.py:97-122](), [chapter06/cliff_walking.py:105-116]()

## Key Components and Implementation Details

```mermaid
graph TD
    subgraph "cliff_walking.py Components"
        ENV["Environment Setup"]
        STEP["step() - State Transition & Reward"]
        CHOOSE["choose_action() - ε-greedy Selection"]
        SARSA_F["sarsa() - On-policy TD Control"]
        QL_F["q_learning() - Off-policy TD Control"]
        PRINT["print_optimal_policy() - Policy Visualization"]
        EXP["Experiments:
        figure_6_4() - Compare algorithms
        figure_6_6() - Study step size impact"]
        
        ENV --> STEP
        ENV --> CHOOSE
        STEP --> SARSA_F
        STEP --> QL_F
        CHOOSE --> SARSA_F
        CHOOSE --> QL_F
        SARSA_F --> PRINT
        QL_F --> PRINT
        SARSA_F --> EXP
        QL_F --> EXP
    end
```

### Major Components

1. **Environment Definition**:
   - Constants for world dimensions: `WORLD_HEIGHT`, `WORLD_WIDTH`
   - Action definitions: `ACTION_UP`, `ACTION_DOWN`, `ACTION_LEFT`, `ACTION_RIGHT`
   - Start and goal positions

2. **State Transition Function**:
   - `step(state, action)` - Returns the next state and reward based on current state and action

3. **Action Selection Function**:
   - `choose_action(state, q_value)` - Selects actions using an ε-greedy policy with `EPSILON = 0.1`

4. **TD Control Algorithms**:
   - `sarsa(q_value, expected=False, step_size=ALPHA)` - Implements both Sarsa and Expected Sarsa
   - `q_learning(q_value, step_size=ALPHA)` - Implements Q-learning

5. **Policy Visualization**:
   - `print_optimal_policy(q_value)` - Prints the optimal policy derived from the Q-values

6. **Experiment Functions**:
   - `figure_6_4()` - Compares Sarsa and Q-learning performances
   - `figure_6_6()` - Studies the effect of step size on different algorithms

Sources: [chapter06/cliff_walking.py:15-40](), [chapter06/cliff_walking.py:41-60](), [chapter06/cliff_walking.py:85-90](), [chapter06/cliff_walking.py:97-122](), [chapter06/cliff_walking.py:128-140](), [chapter06/cliff_walking.py:143-161](), [chapter06/cliff_walking.py:167-205](), [chapter06/cliff_walking.py:210-254]()

## Experimental Results

The implementation includes two key experiments to analyze the algorithms' behavior:

### Comparison of Sarsa and Q-learning (figure_6_4)

This experiment runs multiple independent simulations to compare the performance of Sarsa and Q-learning, measuring the sum of rewards during each episode. The results are plotted in `figure_6_4.png`.

Key observations:
- Q-learning tends to learn a policy that maximizes rewards, taking the shortest path along the cliff
- Sarsa tends to learn a safer policy that avoids the cliff, taking a longer path
- This difference arises because:
  - Sarsa is on-policy and accounts for exploration in its value estimates
  - Q-learning is off-policy and estimates values assuming greedy actions

The function prints the optimal policies found by each algorithm, showing these different behaviors.

### Effect of Step Size on Performance (figure_6_6)

This experiment studies how the step size (α) affects the performance of three algorithms:
- Sarsa
- Expected Sarsa
- Q-learning

It measures both asymptotic performance (after many episodes) and interim performance (first 100 episodes).

Key observations from the generated plot in `figure_6_6.png`:
- There's an optimal step size for each algorithm
- Expected Sarsa generally outperforms the other methods
- Q-learning can be less stable with larger step sizes

Sources: [chapter06/cliff_walking.py:167-205](), [chapter06/cliff_walking.py:210-254](), [images/figure_6_6.png]()

## Table of Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `WORLD_HEIGHT` | 4 | Height of the grid world |
| `WORLD_WIDTH` | 12 | Width of the grid world |
| `EPSILON` | 0.1 | Probability for exploration in ε-greedy policy |
| `ALPHA` | 0.5 | Default step size (learning rate) |
| `GAMMA` | 1 | Discount factor for future rewards |
| `START` | [3, 0] | Starting position |
| `GOAL` | [3, 11] | Goal position |

Sources: [chapter06/cliff_walking.py:15-40]()

## Summary

The TD control methods implemented in the repository demonstrate how to solve reinforcement learning control problems using temporal difference learning. The main algorithms - Sarsa, Q-learning, and Expected Sarsa - offer different approaches to policy improvement. The Cliff Walking environment serves as an excellent testbed for comparing these methods because it highlights their different characteristics, particularly how Sarsa tends to learn safer policies while Q-learning focuses on maximizing rewards regardless of exploratory actions.

These implementations closely follow the algorithms as described in Sutton and Barto's "Reinforcement Learning: An Introduction" and provide clear examples of how on-policy and off-policy TD control methods behave in practice.

---

# Page: Planning and Learning

# Planning and Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter07/random_walk.py](chapter07/random_walk.py)
- [chapter08/maze.py](chapter08/maze.py)
- [images/example_8_4.png](images/example_8_4.png)
- [images/figure_7_2.png](images/figure_7_2.png)
- [images/figure_8_2.png](images/figure_8_2.png)
- [images/figure_8_4.png](images/figure_8_4.png)
- [images/figure_8_5.png](images/figure_8_5.png)

</details>



This document covers the implementation of reinforcement learning algorithms that combine planning and learning approaches, as implemented in Chapter 8 of the codebase. These algorithms use models of the environment to simulate experience, which is then used alongside real experience to improve learning efficiency.

For information on purely model-free learning approaches like Temporal Difference Learning, see [Temporal Difference Learning](#3.3).

## Overview of Planning and Learning

Planning and learning are two fundamental approaches to solving reinforcement learning problems. In this implementation, we focus on methods that integrate both approaches:

- **Planning**: Using a model of the environment to simulate experience and improve value functions or policies without actual environment interaction.
- **Learning**: Updating value functions or policies based on real experience from environment interaction.
- **Integrated Approach**: Combining both to speed up learning by leveraging a model learned from real experience.

The implementation includes three key algorithms:
1. **Dyna-Q**: Basic integration of planning and learning
2. **Dyna-Q+**: An extension that accounts for changing environments
3. **Prioritized Sweeping**: A more efficient planning approach that prioritizes state-action pairs

Sources: [chapter08/maze.py:1-658]()

## Core Components and Architecture

The implementation follows a modular architecture that separates the environment, models, and algorithms.

```mermaid
flowchart TD
    subgraph "Planning and Learning Architecture"
        Env["Maze Environment"]
        Params["DynaParams"]
        
        subgraph "Models"
            TModel["TrivialModel"]
            TModel_plus["TimeModel (Dyna-Q+)"]
            PModel["PriorityModel (PS)"]
        end
        
        subgraph "Algorithms"
            DynaQ["dyna_q()"]
            PS["prioritized_sweeping()"]
        end
        
        subgraph "Experiments"
            Fig82["figure_8_2()"]
            Fig84["figure_8_4()"]
            Fig85["figure_8_5()"]
            Ex84["example_8_4()"]
        end
        
        Env --> DynaQ
        Env --> PS
        Params --> DynaQ
        Params --> PS
        TModel --> DynaQ
        TModel_plus --> DynaQ
        PModel --> PS
        
        DynaQ --> Fig82
        DynaQ --> Fig84
        DynaQ --> Fig85
        DynaQ --> Ex84
        PS --> Ex84
    end
```

Sources: [chapter08/maze.py:47-162](), [chapter08/maze.py:174-290]()

### Maze Environment

The `Maze` class provides the environment for testing planning and learning algorithms. It represents a grid world where the agent must navigate from a start state to a goal state while avoiding obstacles.

Key features:
- Configurable grid dimensions (default: 9×6)
- Four actions (up, down, left, right)
- Obstacles that can be modified during execution (for testing changing environments)
- Capability to extend to higher resolution mazes

```mermaid
classDiagram
    class Maze {
        +WORLD_WIDTH: int
        +WORLD_HEIGHT: int
        +ACTION_UP: int
        +ACTION_DOWN: int
        +ACTION_LEFT: int
        +ACTION_RIGHT: int
        +START_STATE: list
        +GOAL_STATES: list
        +obstacles: list
        +old_obstacles: list
        +new_obstacles: list
        +obstacle_switch_time: int
        +q_size: tuple
        +max_steps: int
        +resolution: int
        +extend_state(state, factor)
        +extend_maze(factor)
        +step(state, action)
    }
```

The maze models navigation problems where state is represented by a 2D position, and actions move the agent in four directions. Obstacles block movement, and the goal is to reach specific target states.

Sources: [chapter08/maze.py:47-136]()

### Parameters

The `DynaParams` class encapsulates the parameters for the planning and learning algorithms:

```mermaid
classDiagram
    class DynaParams {
        +gamma: float
        +epsilon: float
        +alpha: float
        +time_weight: float
        +planning_steps: int
        +runs: int
        +methods: list
        +theta: float
    }
```

Key parameters:
- `gamma`: Discount factor (default: 0.95)
- `epsilon`: Exploration probability (default: 0.1)
- `alpha`: Step size/learning rate (default: 0.1)
- `time_weight`: Weight for elapsed time in Dyna-Q+ (default: 0)
- `planning_steps`: Number of planning steps per real step (default: 5)
- `theta`: Threshold for priority queue in Prioritized Sweeping (default: 0)

Sources: [chapter08/maze.py:138-163]()

## Models for Planning

Three model implementations are provided for different planning approaches:

### Trivial Model (Dyna-Q)

The `TrivialModel` stores and samples from previous experience:

```mermaid
classDiagram
    class TrivialModel {
        +model: dict
        +rand: RandomState
        +feed(state, action, next_state, reward)
        +sample()
    }
```

- Implements a simple tabular model storing state transitions and rewards
- Used by the Dyna-Q algorithm for basic planning
- Samples random previous experiences for planning updates

Sources: [chapter08/maze.py:174-198]()

### Time Model (Dyna-Q+)

The `TimeModel` extends the trivial model by accounting for elapsed time since last visiting a state-action pair:

```mermaid
classDiagram
    class TimeModel {
        +model: dict
        +time: int
        +time_weight: float
        +maze: Maze
        +feed(state, action, next_state, reward)
        +sample()
    }
```

- Tracks the "age" of each state-action experience
- Adjusts rewards based on time since last visit (exploration bonus)
- Critical for handling changing environments (like BlockingMaze and ShortcutMaze)

Sources: [chapter08/maze.py:200-246]()

### Priority Model (Prioritized Sweeping)

The `PriorityModel` extends the trivial model with a priority queue for efficient planning:

```mermaid
classDiagram
    class PriorityModel {
        +model: dict
        +priority_queue: PriorityQueue
        +predecessors: dict
        +insert(priority, state, action)
        +empty()
        +sample()
        +feed(state, action, next_state, reward)
        +predecessor(state)
    }
```

- Maintains a priority queue of state-action pairs based on their expected value change
- Tracks predecessors of states for backward planning updates
- Enables efficient planning by focusing on high-impact state-action pairs

Sources: [chapter08/maze.py:248-290]()

## Algorithm Implementations

The repository implements two key planning algorithms:

### Dyna-Q Algorithm

The `dyna_q` function implements the Dyna-Q algorithm, which integrates direct RL and planning:

```mermaid
flowchart TD
    Start["Start Episode"] --> InitState["Initialize state = START_STATE"]
    InitState --> Loop["While not in GOAL_STATE"]
    Loop --> ChooseAction["Choose action (ε-greedy)"]
    ChooseAction --> TakeAction["Take action, observe next_state, reward"]
    TakeAction --> QUpdate["Update Q-value from real experience"]
    QUpdate --> ModelFeed["Feed experience to model"]
    ModelFeed --> Planning["For n planning steps:"]
    Planning --> SampleModel["Sample from model (state, action, next_state, reward)"]
    SampleModel --> PlanningUpdate["Update Q-value from simulated experience"]
    PlanningUpdate --> CheckLoop["Continue planning or exit?"]
    CheckLoop --> |"Continue planning"| SampleModel
    CheckLoop --> |"Exit planning"| UpdateState["Update state = next_state"]
    UpdateState --> CheckGoal["Check if goal reached"]
    CheckGoal --> |"Goal not reached"| Loop
    CheckGoal --> |"Goal reached"| EndEpisode["End Episode"]
```

Key aspects:
- Takes one step of real experience, then performs n planning steps
- Uses the same Q-learning update for both real and simulated experience
- Simple but effective integration of learning and planning

Sources: [chapter08/maze.py:292-332]()

### Prioritized Sweeping Algorithm

The `prioritized_sweeping` function implements a more efficient planning approach:

```mermaid
flowchart TD
    Start["Start Episode"] --> InitState["Initialize state = START_STATE"]
    InitState --> Loop["While not in GOAL_STATE"]
    Loop --> ChooseAction["Choose action (ε-greedy)"]
    ChooseAction --> TakeAction["Take action, observe next_state, reward"]
    TakeAction --> ModelFeed["Feed experience to model"]
    ModelFeed --> ComputePriority["Compute priority for state-action pair"]
    ComputePriority --> CheckPriority["priority > theta?"]
    CheckPriority --> |"Yes"| AddToPQ["Add to priority queue"]
    CheckPriority --> |"No"| Planning["Start planning phase"]
    AddToPQ --> Planning
    Planning --> CheckPQ["Is priority queue empty?"]
    CheckPQ --> |"No"| PopPQ["Pop highest priority state-action pair"]
    CheckPQ --> |"Yes"| UpdateState["Update state = next_state"]
    PopPQ --> UpdateValue["Update value of popped state-action"]
    UpdateValue --> ProcessPred["Process predecessors"]
    ProcessPred --> ComputePredPriority["Compute priority for predecessor"]
    ComputePredPriority --> CheckPredPriority["priority > theta?"]
    CheckPredPriority --> |"Yes"| AddPredToPQ["Add predecessor to priority queue"]
    CheckPredPriority --> |"No"| CheckPlanSteps["Check planning steps"]
    AddPredToPQ --> CheckPlanSteps
    CheckPlanSteps --> |"More steps"| CheckPQ
    CheckPlanSteps --> |"Steps done"| UpdateState
    UpdateState --> CheckGoal["Check if goal reached"]
    CheckGoal --> |"Goal not reached"| Loop
    CheckGoal --> |"Goal reached"| EndEpisode["End Episode"]
```

Key aspects:
- Prioritizes state-action pairs with large expected value changes
- Processes predecessors through backward planning
- More computationally efficient by focusing planning efforts where most useful

Sources: [chapter08/maze.py:334-395]()

## Experiments and Results

The implementation includes four experiments to evaluate the planning algorithms:

### DynaMaze Experiment (Figure 8.2)

Compares Dyna-Q with different numbers of planning steps (0, 5, 50) in a standard maze.

```mermaid
flowchart TD
    subgraph "DynaMaze Experiment"
        Init["Initialize: runs=10, episodes=50"]
        Init --> ForRuns["For each run (10 runs)"]
        ForRuns --> ForPlanSteps["For each planning_steps (0, 5, 50)"]
        ForPlanSteps --> ForEpisodes["For each episode (50 episodes)"]
        ForEpisodes --> RunDynaQ["Run Dyna-Q, count steps"]
        RunDynaQ --> Track["Track steps per episode"]
        Track --> NextEpisode["Next episode?"]
        NextEpisode --> |"Yes"| ForEpisodes
        NextEpisode --> |"No"| NextPlanStep["Next planning_steps?"]
        NextPlanStep --> |"Yes"| ForPlanSteps
        NextPlanStep --> |"No"| NextRun["Next run?"]
        NextRun --> |"Yes"| ForRuns
        NextRun --> |"No"| Average["Average results across runs"]
        Average --> Plot["Plot results"]
    end
```

Results show that increasing planning steps significantly reduces the number of steps per episode, demonstrating the value of planning.

Sources: [chapter08/maze.py:397-429]()

### Changing Maze Experiments (Figure 8.4 and 8.5)

Two experiments evaluate how Dyna-Q and Dyna-Q+ handle changing environments:

1. **BlockingMaze (Figure 8.4)**: Obstacles are added to block the original optimal path
2. **ShortcutMaze (Figure 8.5)**: Obstacles are removed to create a new, shorter path

```mermaid
flowchart TD
    subgraph "Changing Maze Experiment"
        Init["Initialize maze with old_obstacles"]
        Init --> ForRuns["For each run"]
        ForRuns --> SetupModels["Setup models (TrivialModel and TimeModel)"]
        SetupModels --> ForMethods["For each method (Dyna-Q, Dyna-Q+)"]
        ForMethods --> WhileSteps["While steps < max_steps"]
        WhileSteps --> RunDynaQ["Run Dyna-Q episode"]
        RunDynaQ --> UpdateRewards["Update cumulative rewards"]
        UpdateRewards --> CheckChange["steps > obstacle_switch_time?"]
        CheckChange --> |"Yes"| ChangeObstacles["Change obstacles to new_obstacles"]
        CheckChange --> |"No"| Continue["Continue"]
        ChangeObstacles --> Continue
        Continue --> CheckSteps["Check steps < max_steps"]
        CheckSteps --> |"Yes"| WhileSteps
        CheckSteps --> |"No"| NextMethod["Next method?"]
        NextMethod --> |"Yes"| ForMethods
        NextMethod --> |"No"| NextRun["Next run?"]
        NextRun --> |"Yes"| ForRuns
        NextRun --> |"No"| Average["Average results across runs"]
        Average --> Plot["Plot results"]
    end
```

Results show that Dyna-Q+ adapts faster to environment changes due to its exploration bonus for states not visited recently.

Sources: [chapter08/maze.py:431-473](), [chapter08/maze.py:475-514](), [chapter08/maze.py:516-555]()

### Mazes with Different Resolutions (Example 8.4)

Compares Dyna-Q and Prioritized Sweeping in mazes with increasing resolution:

```mermaid
flowchart TD
    subgraph "Resolution Scaling Experiment"
        InitMazes["Initialize mazes with different resolutions"]
        InitMazes --> ForRuns["For each run"]
        ForRuns --> ForMethods["For each method (PS, Dyna-Q)"]
        ForMethods --> ForMazes["For each maze resolution"]
        ForMazes --> InitQ["Initialize Q-values"]
        InitQ --> WhileNotOpt["While optimal path not found"]
        WhileNotOpt --> RunMethod["Run method (PS or Dyna-Q)"]
        RunMethod --> TrackBackups["Track backups/steps"]
        TrackBackups --> CheckPath["Check if optimal path found"]
        CheckPath --> |"Yes"| NextMaze["Next maze?"]
        CheckPath --> |"No"| WhileNotOpt
        NextMaze --> |"Yes"| ForMazes
        NextMaze --> |"No"| NextMethod["Next method?"]
        NextMethod --> |"Yes"| ForMethods
        NextMethod --> |"No"| NextRun["Next run?"]
        NextRun --> |"Yes"| ForRuns
        NextRun --> |"No"| Average["Average results across runs"]
        Average --> AdjustDynaQ["Adjust Dyna-Q backups × (planning_steps + 1)"]
        AdjustDynaQ --> Plot["Plot results"]
    end
```

Results show that Prioritized Sweeping scales better with maze resolution, requiring fewer backups to find the optimal solution.

Sources: [chapter08/maze.py:557-651]()

## Integration with the Rest of the System

The planning and learning methods build upon the fundamental reinforcement learning concepts and integrate with other components in the codebase:

```mermaid
flowchart TD
    subgraph "System Integration"
        MAB["Multi-armed Bandits (Ch.2)"]
        DP["Dynamic Programming (Ch.3)"]
        MC["Monte Carlo Methods (Ch.3)"]
        TD["Temporal Difference (Ch.4)"]
        Planning["Planning and Learning (Ch.8)"]
        FA["Function Approximation (Ch.9)"]
        PG["Policy Gradient (Ch.13)"]
        
        MAB --> TD
        DP --> TD
        MC --> TD
        TD --> Planning
        Planning --> FA
        FA --> PG
        
        Planning --> |"Uses"| DynaQ["Dyna-Q"]
        Planning --> |"Uses"| DynaQPlus["Dyna-Q+"]
        Planning --> |"Uses"| PS["Prioritized Sweeping"]
        
        DynaQ --> |"Requires"| Model["Environment Model"]
        DynaQPlus --> |"Requires"| Model
        PS --> |"Requires"| Model
        TD --> |"Provides base for"| DynaQ
    end
```

Sources: [chapter08/maze.py:1-658](), [chapter07/random_walk.py:1-139]()

## Performance Considerations

When implementing planning and learning algorithms, several performance considerations are important:

1. **Model Size**: The model can grow large for complex environments, requiring efficient storage
2. **Planning Efficiency**: 
   - Dyna-Q's random sampling is simple but potentially inefficient
   - Prioritized Sweeping focuses computation where it's most useful
3. **Exploration-Exploitation Balance**: 
   - Dyna-Q+ adds exploration bonuses for states not visited recently
   - This is crucial for adapting to changing environments

### Computational Complexity Comparison

| Algorithm | Time per Step | Memory Requirement | Adaptability to Changes |
|-----------|---------------|--------------------|-----------------------|
| Dyna-Q | O(k) where k is planning steps | O(|S|×|A|) | Moderate |
| Dyna-Q+ | O(k) with slight overhead for time tracking | O(|S|×|A|) | Good |
| Prioritized Sweeping | O(k log(n)) where n is queue size | O(|S|×|A|) | Good |

Sources: [chapter08/maze.py:292-395]()

## Dyna-Q vs. Prioritized Sweeping

The implementation provides a direct comparison between these two planning approaches:

### Key Differences

1. **Selection of Experience**:
   - Dyna-Q: Random sampling from the model
   - Prioritized Sweeping: Prioritized by expected value changes

2. **Computational Focus**:
   - Dyna-Q: Uniform distribution of planning effort
   - Prioritized Sweeping: Focus on high-impact state-action pairs

3. **Backward Updates**:
   - Dyna-Q: Only updates the sampled state-action pair
   - Prioritized Sweeping: Updates predecessor state-action pairs as well

The example_8_4 experiment demonstrates that Prioritized Sweeping scales significantly better with increased environment complexity, requiring fewer computational steps to find optimal solutions.

Sources: [chapter08/maze.py:292-395](), [chapter08/maze.py:557-651]()

## Conclusion

The planning and learning implementations provide efficient ways to combine model-based planning with direct reinforcement learning:

1. **Dyna-Q** offers a simple and effective integration of planning and learning
2. **Dyna-Q+** extends this approach to handle changing environments 
3. **Prioritized Sweeping** provides a more computationally efficient planning mechanism

These implementations demonstrate the advantages of integrating planning with learning, particularly in terms of learning speed and adaptability to environment changes. The experiments show that planning can significantly reduce the number of real environment interactions needed to learn optimal policies.

---

# Page: Dyna-Q Implementations

# Dyna-Q Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter07/random_walk.py](chapter07/random_walk.py)
- [chapter08/maze.py](chapter08/maze.py)
- [images/example_8_4.png](images/example_8_4.png)
- [images/figure_7_2.png](images/figure_7_2.png)
- [images/figure_8_2.png](images/figure_8_2.png)
- [images/figure_8_4.png](images/figure_8_4.png)
- [images/figure_8_5.png](images/figure_8_5.png)

</details>



This document provides a technical overview of the Dyna-Q algorithm implementations in the codebase, including Dyna-Q, Dyna-Q+, and Prioritized Sweeping. These algorithms integrate direct reinforcement learning with planning through environment models. For information about other planning and learning methods, see [Planning and Learning](#4).

## Dyna-Q Algorithm Overview

Dyna-Q combines direct reinforcement learning (RL) from real experiences with planning using a learned model of the environment. It performs both policy improvement through real experience and simulated planning through a model.

```mermaid
flowchart TD
    subgraph "Dyna-Q Algorithm Flow"
        Agent["Agent"] --> |"Action"| Environment["Environment"]
        Environment --> |"State, Reward"| DirectRL["Direct RL\n(Q-Learning Update)"]
        DirectRL --> ModelUpdate["Update Model"]
        ModelUpdate --> Planning["Planning\n(Sample from Model)"]
        Planning --> |"Simulated Experiences"| PlanningUpdate["Q-Learning Updates\nfrom Simulated Experiences"]
        PlanningUpdate --> Agent
    end
```

Sources: [chapter08/maze.py:298-332]()

## Core Components

### Environment

The Maze class provides the environment where agents operate:

```mermaid
classDiagram
    class Maze {
        +WORLD_WIDTH : int
        +WORLD_HEIGHT : int
        +actions : list
        +START_STATE : list
        +GOAL_STATES : list
        +obstacles : list
        +old_obstacles : list
        +new_obstacles : list
        +step(state, action) : next_state, reward
    }
```

The Maze environment is configured differently for various experiments:
- Default maze: 6×9 grid with a start at [2,0] and goal at [0,8]
- Blocking maze: Obstacles block the optimal path after a specified time
- Shortcut maze: Obstacles change to create a shortcut after a specified time

Sources: [chapter08/maze.py:47-137]()

### Algorithm Parameters

The `DynaParams` class encapsulates all parameters for Dyna algorithms:

```mermaid
classDiagram
    class DynaParams {
        +gamma : float = 0.95 "Discount factor"
        +epsilon : float = 0.1 "Exploration probability"
        +alpha : float = 0.1 "Step size (learning rate)"
        +time_weight : float = 0 "Weight for elapsed time (Dyna-Q+)"
        +planning_steps : int = 5 "Planning steps per real step"
        +runs : int = 10 "Number of independent runs"
        +methods : list = ['Dyna-Q', 'Dyna-Q+'] "Algorithm names"
        +theta : float = 0 "Threshold for priority queue"
    }
```

Sources: [chapter08/maze.py:139-164]()

### Models

Three model implementations are provided for different planning approaches:

```mermaid
classDiagram
    class TrivialModel {
        +model : dict "State-action to next state-reward mapping"
        +feed(state, action, next_state, reward) "Store experience"
        +sample() "Randomly sample from experiences"
    }
    
    class TimeModel {
        +time : int "Current time step"
        +time_weight : float "Kappa value for exploration bonus"
        +feed(state, action, next_state, reward) "Store experience with timestamp"
        +sample() "Sample with time-based reward bonus"
    }
    
    class PriorityModel {
        +priority_queue : PriorityQueue "Queue of state-action pairs by priority"
        +predecessors : dict "Map of states to predecessor state-actions"
        +insert(priority, state, action) "Add to priority queue"
        +sample() "Get highest priority state-action"
        +predecessor(state) "Get predecessors of a state"
    }
    
    TrivialModel <|-- TimeModel : "extends"
    TrivialModel <|-- PriorityModel : "extends"
```

Sources: [chapter08/maze.py:175-292]()

## Algorithm Implementations

### Basic Dyna-Q

The `dyna_q` function implements the basic Dyna-Q algorithm:

1. Start from the initial state
2. Until a goal state is reached:
   - Choose action using ε-greedy policy
   - Take action, observe reward and next state
   - Update Q-value using standard Q-learning
   - Feed experience to the model
   - Perform `planning_steps` planning updates by:
     - Sampling state, action, next state, reward from model
     - Updating Q-values using this simulated experience

```mermaid
flowchart TD
    Start([Start]) --> InitState["state = maze.START_STATE"]
    InitState --> GoalCheck{"Is state in\nGOAL_STATES?"}
    GoalCheck -- "No" --> ActionSelect["Select action using\nepsilon-greedy policy"]
    ActionSelect --> Take["Take action, observe\nnext_state, reward"]
    Take --> QUpdate["Q-Learning Update\nQ(s,a) += α[r + γ·max(Q(s')) - Q(s,a)]"]
    QUpdate --> ModelUpdate["Feed experience to model\nmodel.feed(state, action, next_state, reward)"]
    ModelUpdate --> PlanInit["Initialize planning loop\np = 0"]
    PlanInit --> PlanCheck{"p < planning_steps?"}
    PlanCheck -- "Yes" --> PlanSample["Sample from model\nstate, action, next_state, reward"]
    PlanSample --> PlanUpdate["Update Q-value\nQ(s,a) += α[r + γ·max(Q(s')) - Q(s,a)]"]
    PlanUpdate --> PlanIncrement["p++"]
    PlanIncrement --> PlanCheck
    PlanCheck -- "No" --> StateUpdate["state = next_state"]
    StateUpdate --> GoalCheck
    GoalCheck -- "Yes" --> End([End])
```

Sources: [chapter08/maze.py:298-332]()

### Dyna-Q+

Dyna-Q+ extends Dyna-Q by adding a time-based exploration bonus to encourage visiting states that haven't been seen recently. The key difference is using `TimeModel` instead of `TrivialModel`:

1. Track total time steps since start
2. For each state-action pair, record when it was last visited
3. When sampling from model, add bonus to reward: `bonus = time_weight * sqrt(current_time - last_visit_time)`

The implementation flow is identical to Dyna-Q, but the model's sampling behavior differs by adding exploration bonuses to rewards.

Sources: [chapter08/maze.py:201-246](), [chapter08/maze.py:476-514]()

### Prioritized Sweeping

Prioritized Sweeping improves planning efficiency by focusing updates on state-action pairs with the highest expected impact:

1. Start from initial state
2. Until goal state is reached:
   - Choose action using ε-greedy policy
   - Take action, observe reward and next state
   - Feed experience to model
   - Compute priority (TD error magnitude)
   - If priority > theta, add to priority queue
   - For planning_steps iterations or until queue is empty:
     - Get highest-priority state-action pair
     - Update its Q-value
     - Find predecessor state-action pairs
     - Compute their priorities and add to queue if > theta

```mermaid
flowchart TD
    Start([Start]) --> InitState["state = maze.START_STATE"]
    InitState --> GoalCheck{"Is state in\nGOAL_STATES?"}
    GoalCheck -- "No" --> ActionSelect["Select action using\nepsilon-greedy policy"]
    ActionSelect --> Take["Take action, observe\nnext_state, reward"]
    Take --> ModelUpdate["Feed experience to model"]
    ModelUpdate --> PriorityCompute["Compute priority =\n|r + γ·max(Q(s')) - Q(s,a)|"]
    PriorityCompute --> PriorityCheck{"priority > theta?"}
    PriorityCheck -- "Yes" --> Insert["Insert (s,a) into\npriority queue"]
    PriorityCheck -- "No" --> PlanInit
    Insert --> PlanInit["Initialize planning loop\np = 0"]
    PlanInit --> PlanCheck{"p < planning_steps\nAND queue not empty?"}
    PlanCheck -- "Yes" --> Sample["Get highest priority\nstate-action from queue"]
    Sample --> QUpdate["Update Q-value"]
    QUpdate --> Predecessors["Get predecessor\nstate-action pairs"]
    Predecessors --> PredLoop["For each predecessor (s',a'):"]
    PredLoop --> PredPriority["Compute priority"]
    PredPriority --> PredCheck{"priority > theta?"}
    PredCheck -- "Yes" --> PredInsert["Insert into priority queue"]
    PredCheck -- "No" --> PredNext["Next predecessor"]
    PredInsert --> PredNext
    PredNext --> PlanIncrement["p++"]
    PlanIncrement --> PlanCheck
    PlanCheck -- "No" --> StateUpdate["state = next_state"]
    StateUpdate --> GoalCheck
    GoalCheck -- "Yes" --> End([End])
```

Sources: [chapter08/maze.py:340-395]()

## Experimental Environments

The codebase implements several experimental environments to demonstrate the algorithms' effectiveness:

### DynaMaze

The default maze environment is a 6×9 grid with a start state at [2,0] and goal state at [0,8]. It's used in Figure 8.2 to compare Dyna-Q with different numbers of planning steps (0, 5, 50).

Sources: [chapter08/maze.py:398-429]()

### Blocking Maze

A maze where obstacles change after a specified number of steps, blocking the optimal path and forcing the agent to find a new route.

```mermaid
flowchart LR
    subgraph "Blocking Maze"
        direction TB
        START(["Start [5,3]"]) --> |"Original Path"| GOAL(["Goal [0,8]"])
        BLOCKED[/"Obstacles block\nafter 1000 steps"/] --> |"Forces Agent to\nFind New Path"| NEWPATH
    end
```

This experiment demonstrates Dyna-Q+'s ability to explore and find alternative paths when the environment changes.

Sources: [chapter08/maze.py:476-514]()

### Shortcut Maze

A maze where obstacles change after a specified number of steps to create a shortcut.

```mermaid
flowchart LR
    subgraph "Shortcut Maze"
        direction TB
        START(["Start [5,3]"]) --> |"Original Path"| LONGPATH
        LONGPATH --> GOAL(["Goal [0,8]"])
        SHORTCUT[/"Obstacle removed\nafter 3000 steps"/] --> |"Creates Shortcut"| NEWPATH
        NEWPATH --> |"Shorter Path"| GOAL
    end
```

This experiment demonstrates Dyna-Q+'s ability to discover and utilize newly available shortcuts.

Sources: [chapter08/maze.py:517-555]()

### Resolution Experiment

This experiment compares Dyna-Q and Prioritized Sweeping in mazes with different resolutions. The original 6×9 maze is extended by a factor of 1 to 5, testing how the algorithms scale with state space size.

| Resolution Factor | State Space Size | Dyna-Q Backups | Prioritized Sweeping Backups |
|-------------------|------------------|----------------|-----------------------------|
| 1                 | 54               | Low            | Low                         |
| 2                 | 216              | Medium         | Low-Medium                  |
| 3                 | 486              | High           | Medium                      |
| 4                 | 864              | Very High      | Medium-High                 |
| 5                 | 1350             | Extremely High | High                        |

This experiment shows that Prioritized Sweeping becomes increasingly efficient compared to standard Dyna-Q as the state space grows.

Sources: [chapter08/maze.py:574-651]()

## Performance Comparison

The experimental results demonstrate key advantages of the different algorithms:

1. **Planning Speed**: Dyna-Q with more planning steps learns faster than with fewer steps
2. **Adaptation to Change**: 
   - In the blocking maze, Dyna-Q+ quickly finds a new path when the original is blocked
   - In the shortcut maze, Dyna-Q+ discovers and utilizes the shortcut faster than standard Dyna-Q
3. **Scaling Efficiency**: Prioritized Sweeping requires significantly fewer backups than Dyna-Q to find optimal solutions in larger state spaces

```mermaid
graph LR
    subgraph "Algorithm Comparison"
        DynaQ["Dyna-Q"] --> |"Add time-based\nexploration"| DynaQPlus["Dyna-Q+"]
        DynaQ --> |"Add priority-based\nupdates"| PrioritizedSweeping["Prioritized Sweeping"]
        
        DynaQ --> |"Strengths"| DynaQStrengths["• Simple implementation\n• Effective in static environments\n• Planning improves learning speed"]
        DynaQPlus --> |"Strengths"| DynaQPlusStrengths["• Adapts to changing environments\n• Discovers new paths/shortcuts\n• Balances exploration/exploitation"]
        PrioritizedSweeping --> |"Strengths"| PSStrengths["• Efficient in large state spaces\n• Focuses updates on important states\n• Reduces computational requirements"]
    end
```

Sources: [chapter08/maze.py:398-651](), [images/figure_8_4.png](), [images/figure_8_5.png](), [images/example_8_4.png]()

## Implementation Notes

- The implementation follows the algorithms as described in Sutton & Barto's "Reinforcement Learning: An Introduction" (2nd edition), Chapter 8.
- All algorithms use epsilon-greedy action selection with configurable exploration rate.
- The various models (Trivial, Time, Priority) demonstrate how the same base algorithm can be extended for different purposes.
- The codebase provides clear visualization of results through the generation of figures showing cumulative rewards and learning speeds.

Sources: [chapter08/maze.py:1-658]()

---

# Page: Prioritized Sweeping

# Prioritized Sweeping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter07/random_walk.py](chapter07/random_walk.py)
- [chapter08/maze.py](chapter08/maze.py)
- [images/example_8_4.png](images/example_8_4.png)
- [images/figure_7_2.png](images/figure_7_2.png)
- [images/figure_8_2.png](images/figure_8_2.png)
- [images/figure_8_4.png](images/figure_8_4.png)
- [images/figure_8_5.png](images/figure_8_5.png)

</details>



Prioritized Sweeping is an efficient planning algorithm in reinforcement learning that extends the Dyna-Q approach by prioritizing state-action updates based on their expected impact on the value function. This page explains how Prioritized Sweeping works, how it's implemented in the codebase, and its advantages over other planning methods like standard Dyna-Q. For information about basic Dyna-Q implementations, see [Dyna-Q Implementations](#4.1).

## Algorithm Overview

Prioritized Sweeping improves upon Dyna-Q by focusing computational resources on the most promising state-action pairs rather than selecting them randomly. The algorithm maintains a priority queue that orders potential updates by their expected magnitude of change to the value function.

```mermaid
flowchart TD
    Start["Start Episode"] --> Observe["Observe transition (s, a, s', r)"]
    Observe --> Update["Update Q(s, a)"]
    Update --> ComputePriority["Compute priority |r + γ max Q(s') - Q(s, a)|"]
    ComputePriority --> CheckThreshold{"Priority > θ?"}
    CheckThreshold -- "Yes" --> AddQueue["Add (s, a) to priority queue"]
    CheckThreshold -- "No" --> NextStep
    AddQueue --> Planning["Start planning phase"]
    Planning --> Loop{"Queue empty or\nreach planning steps?"}
    Loop -- "Yes" --> NextStep["Next environment step"]
    Loop -- "No" --> Sample["Get highest-priority item from queue"]
    Sample --> UpdateQ["Update Q(s, a)"]
    UpdateQ --> UpdatePred["For all predecessors of s:\n1. Compute priority\n2. Add to queue if priority > θ"]
    UpdatePred --> Loop
    NextStep --> EndEpisode{"Episode ended?"}
    EndEpisode -- "Yes" --> End["End Episode"]
    EndEpisode -- "No" --> Observe
```

Sources: [chapter08/maze.py:340-395]()

## Key Components

### PriorityQueue Class

The algorithm uses a priority queue to efficiently retrieve state-action pairs with the highest priority for updates. The implementation uses a min-heap data structure through Python's `heapq` module.

```mermaid
classDiagram
    class PriorityQueue {
        -pq: list
        -entry_finder: dict
        -REMOVED: str
        -counter: int
        +add_item(item, priority)
        +remove_item(item)
        +pop_item()
        +empty()
    }
```

Sources: [chapter08/maze.py:17-45]()

### PriorityModel Class

The `PriorityModel` extends the basic experience model to maintain the priority queue and track predecessor states for backward propagation of updates.

```mermaid
classDiagram
    TrivialModel <|-- PriorityModel
    PriorityModel o-- PriorityQueue
    
    class TrivialModel {
        -model: dict
        -rand: RandomState
        +feed(state, action, next_state, reward)
        +sample()
    }
    
    class PriorityModel {
        -priority_queue: PriorityQueue
        -predecessors: dict
        +insert(priority, state, action)
        +empty()
        +sample()
        +feed(state, action, next_state, reward)
        +predecessor(state)
    }
```

Sources: [chapter08/maze.py:249-290]()

## Algorithm Implementation

The main Prioritized Sweeping algorithm is implemented in the `prioritized_sweeping` function:

1. Initialize the environment, Q-values, and the priority model
2. For each step in the episode:
   - Choose an action using an ε-greedy policy
   - Take the action and observe the next state and reward
   - Update the model with this experience
   - Compute the priority (temporal difference error magnitude)
   - If the priority exceeds the threshold θ, add it to the priority queue
   - Perform planning by iteratively updating high-priority state-action pairs
   - For each updated state, recompute priorities for all its predecessors

Sources: [chapter08/maze.py:340-395]()

## Differences from Dyna-Q

The key distinctions between Prioritized Sweeping and standard Dyna-Q:

```mermaid
flowchart LR
    subgraph "Dyna-Q"
        DQ1["1. Experience transition"] --> DQ2["2. Update Q-value"]
        DQ2 --> DQ3["3. Random sampling\nfrom model"]
        DQ3 --> DQ4["4. Update Q-values\nfor sampled experiences"]
    end
    
    subgraph "Prioritized Sweeping"
        PS1["1. Experience transition"] --> PS2["2. Update Q-value"]
        PS2 --> PS3["3. Compute TD error\npriority"]
        PS3 --> PS4["4. Add to priority queue\nif above threshold"]
        PS4 --> PS5["5. Process highest-priority\nexperiences first"]
        PS5 --> PS6["6. Update predecessors'\npriorities"]
    end
```

| Feature | Dyna-Q | Prioritized Sweeping |
|---------|--------|----------------------|
| Sample Selection | Random | Priority-based |
| Update Propagation | None | Backward to predecessors |
| Memory Requirements | Lower | Higher (stores predecessors) |
| Computational Efficiency | Lower | Higher |
| Parameters | Planning steps, α, γ | Planning steps, α, γ, θ (threshold) |

Sources: [chapter08/maze.py:293-332, 340-395]()

## Performance Comparison

Experimental evidence in the codebase demonstrates the efficiency advantage of Prioritized Sweeping over Dyna-Q, particularly as environments grow in complexity.

### The Example 8.4 Experiment

The `example_8_4` function compares both algorithms on mazes of increasing resolution (and thus state space size). The experiment measures how many backups (Q-value updates) each algorithm needs to find an optimal solution.

```mermaid
graph TD
    subgraph "Experiment Setup"
        direction LR
        Original["Original Maze (6×9)"] --> Extended1["2× Resolution (12×18)"]
        Extended1 --> Extended2["3× Resolution (18×27)"]
        Extended2 --> Extended3["4× Resolution (24×36)"]
        Extended3 --> Extended4["5× Resolution (30×45)"]
    end
    
    subgraph "Results"
        PS["Prioritized Sweeping"] --- LogGrowth["Logarithmic growth\nin backups needed"]
        DQ["Dyna-Q"] --- LinearGrowth["Steeper growth\nin backups needed"]
    end
```

The results show that while both algorithms require more backups as the maze size increases, Prioritized Sweeping's advantage becomes more pronounced in larger environments. This is because it more efficiently directs computational resources toward the most important updates.

Sources: [chapter08/maze.py:574-651](), [images/example_8_4.png]()

## Implementation Parameters

The implementation in the codebase uses several important parameters that control the algorithm's behavior:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `theta` | Priority threshold for queue insertion | 0.0001 |
| `planning_steps` | Maximum number of planning updates per step | 5 |
| `alpha` | Learning rate for Q-value updates | 0.5 |
| `gamma` | Discount factor for future rewards | 0.95 |

These parameters can be configured in a `DynaParams` object before running the algorithm.

Sources: [chapter08/maze.py:139-164]()

## Using Prioritized Sweeping

To use Prioritized Sweeping in the codebase, you need to:

1. Create a `PriorityModel` instance
2. Initialize Q-values for your environment
3. Configure the parameters in a `DynaParams` object
4. Call the `prioritized_sweeping` function

The code already includes examples showing how to compare Prioritized Sweeping against Dyna-Q in the `example_8_4` function.

```python
# Example setup for Prioritized Sweeping (similar to what's in example_8_4)
params = DynaParams()
params.theta = 0.0001
params.planning_steps = 5
params.alpha = 0.5
params.gamma = 0.95

model = PriorityModel()
q_value = np.zeros(maze.q_size)

# Run the algorithm
steps = prioritized_sweeping(q_value, model, maze, params)
```

Sources: [chapter08/maze.py:582-636]()

## How the Priority Queue Works

The `PriorityQueue` implementation in the codebase uses Python's `heapq` module to maintain a min-heap data structure:

```mermaid
flowchart TD
    subgraph "PriorityQueue Operations"
        Add["add_item(item, priority)"] --> CheckExists{"Is item\nalready in queue?"}
        CheckExists -- "Yes" --> Remove["Remove existing item"]
        CheckExists -- "No" --> CreateEntry
        Remove --> CreateEntry["Create entry [priority, counter, item]"]
        CreateEntry --> AddToHeap["Add entry to heap"]
        
        Pop["pop_item()"] --> GetTop["Get top item from heap"]
        GetTop --> CheckRemoved{"Is item marked\nas REMOVED?"}
        CheckRemoved -- "Yes" --> GetTop
        CheckRemoved -- "No" --> ReturnItem["Return (item, priority)"]
    end
```

The key details of the implementation:

- The queue stores entries as tuples of `[priority, counter, item]`
- The counter ensures stable sorting when priorities are equal
- The queue uses negative priorities because `heapq` is a min-heap but we want to retrieve highest-priority items first
- A dictionary (`entry_finder`) maps items to their entries for efficient removal and update

Sources: [chapter08/maze.py:17-45]()

## Tracking Predecessors

A crucial aspect of Prioritized Sweeping is tracking predecessors to allow backward propagation of updates. The `PriorityModel` maintains a dictionary that maps each state to all state-action pairs that can lead to it:

```mermaid
flowchart LR
    subgraph "Predecessor Tracking"
        S1["State 1"] --> SA1["(State A, Action 1)"]
        S1 --> SA2["(State B, Action 2)"]
        S2["State 2"] --> SA3["(State C, Action 1)"]
        S2 --> SA4["(State A, Action 3)"]
    end
```

When a state's value is updated, the algorithm recomputes priorities for all its predecessors and adds them to the queue if their priorities are above the threshold.

Sources: [chapter08/maze.py:249-290]()

## Conclusion

Prioritized Sweeping provides a significant efficiency advantage over standard Dyna-Q, particularly in larger environments, by focusing planning updates on the state-action pairs that are expected to yield the most significant value changes. The implementation in this codebase demonstrates this advantage through comparative experiments on maze environments of different sizes.

By carefully tracking state predecessors and using a priority queue to manage the planning process, Prioritized Sweeping makes more effective use of computational resources, leading to faster convergence to optimal policies.

---

# Page: Function Approximation

# Function Approximation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter09/random_walk.py](chapter09/random_walk.py)
- [chapter10/access_control.py](chapter10/access_control.py)
- [images/figure_10_4.png](images/figure_10_4.png)
- [images/figure_10_5.png](images/figure_10_5.png)
- [images/figure_9_1.png](images/figure_9_1.png)
- [images/figure_9_10.png](images/figure_9_10.png)
- [images/figure_9_2.png](images/figure_9_2.png)

</details>



This document provides an overview of function approximation methods implemented in the codebase for solving reinforcement learning problems. Function approximation is a critical technique that addresses the challenge of large state spaces by generalizing value functions across similar states, enabling reinforcement learning to scale to realistic problems.

For information about planning and learning techniques, see page on Planning and Learning. For policy gradient methods, which are another approach to handling large state spaces, see the Policy Gradient Methods section.

## Introduction to Function Approximation

Function approximation replaces the tabular representation of value functions with parameterized functional forms. Instead of maintaining a separate value for each state or state-action pair, function approximation represents the value function as a parameterized function, significantly reducing memory requirements and enabling generalization.

The codebase implements several function approximation methods, demonstrating their application to reinforcement learning problems through examples from Sutton and Barto's "Reinforcement Learning: An Introduction" textbook.

```mermaid
flowchart TD
    subgraph "Function Approximation Methods"
        direction TB
        FA["Function Approximation"]
        FA --> Aggregation["State Aggregation"]
        FA --> Linear["Linear Methods"]
        FA --> TileCoding["Tile Coding"]
        
        Linear --> PolyBasis["Polynomial Basis"]
        Linear --> FourierBasis["Fourier Basis"]
    end
```

Sources: [chapter09/random_walk.py:81-183]()

## State Aggregation

State aggregation is the simplest form of function approximation implemented in the codebase. It groups states together and assigns them the same value, effectively reducing the state space size.

### Implementation Details

The `ValueFunction` class implements state aggregation by grouping adjacent states:

```mermaid
classDiagram
    class ValueFunction {
        +int num_of_groups
        +int group_size
        +float[] params
        +value(state)
        +update(delta, state)
    }
    note for ValueFunction "State aggregation\ngroups states and assigns\nsame value to each group"
```

State aggregation maps each state to a group index and maintains a parameter vector with one value per group. When queried for a state's value, it returns the parameter value for the corresponding group.

Sources: [chapter09/random_walk.py:81-103]()

## Linear Function Approximation

Linear function approximation represents the value function as a linear combination of features. The codebase implements two types of basis functions for linear approximation:

1. **Polynomial Basis**: Represents states using powers of the state value
2. **Fourier Basis**: Represents states using cosine functions of different frequencies

### Implementation

The `BasesValueFunction` class implements both polynomial and Fourier basis functions:

```mermaid
classDiagram
    class BasesValueFunction {
        +int order
        +float[] weights
        +function[] bases
        +value(state)
        +update(delta, state)
    }
    note for BasesValueFunction "Linear value function\nwith polynomial or\nFourier basis functions"
```

The class initializes a set of basis functions depending on the specified type (polynomial or Fourier), then computes the value as a weighted sum of these basis functions.

Sources: [chapter09/random_walk.py:151-183]()

## Tile Coding

Tile coding is a sophisticated function approximation method that divides the state space into overlapping tilings. Each tiling partitions the state space into tiles, and the representation of a state is the collection of tiles that contain it.

### Implementation Architecture

```mermaid
flowchart TD
    subgraph "Tile Coding Architecture"
        direction TB
        TC["Tile Coding"]
        IHT["IHT\n(Index Hash Table)"]
        HashFunction["hash_coords()"]
        TileFunction["tiles()"]
        
        TC --> IHT
        TC --> HashFunction
        TC --> TileFunction
        
        IHT --> |"manages\ncollisions"| HashIndices["Hash Indices"]
        HashFunction --> |"generates\nhash value"| HashIndices
        TileFunction --> |"creates\nactive tiles"| ActiveTiles["Active Tiles"]
    end
```

The tile coding implementation consists of:

1. **IHT (Index Hash Table)**: Manages collisions in the hash function
2. **hash_coords()**: Generates hash values for tile coordinates
3. **tiles()**: Creates active tiles for a given input

In the codebase, there are two implementations of tile coding:

1. `TilingsValueFunction` in the random walk example
2. `ValueFunction` in the access control example

Sources: [chapter09/random_walk.py:105-149](), [chapter10/access_control.py:25-76](), [chapter10/access_control.py:104-149]()

## Learning Algorithms with Function Approximation

The codebase implements several learning algorithms that work with function approximation:

```mermaid
flowchart LR
    subgraph "Learning Algorithms"
        direction TB
        FuncApprox["Function Approximation"]
        GradMC["Gradient Monte Carlo"]
        SemiTD["Semi-gradient TD"]
        SemiSarsa["Semi-gradient Sarsa"]
        
        FuncApprox --> GradMC
        FuncApprox --> SemiTD
        FuncApprox --> SemiSarsa
    end
    
    subgraph "Applications"
        RandomWalk["Random Walk"]
        AccessControl["Access Control"]
    end
    
    GradMC --> RandomWalk
    SemiTD --> RandomWalk
    SemiSarsa --> AccessControl
```

### Gradient Monte Carlo

The gradient Monte Carlo algorithm updates the value function parameters in the direction that reduces the squared error between the predicted value and the actual return. It is an on-policy learning algorithm.

Implementation in the codebase:

```python
def gradient_monte_carlo(value_function, alpha, distribution=None):
    # Generate trajectory
    # Update value function parameters for each state in trajectory
```

Sources: [chapter09/random_walk.py:185-207]()

### Semi-gradient Temporal Difference

The semi-gradient TD algorithm updates the value function parameters based on the TD error. It doesn't follow the true gradient of the error function (hence "semi-gradient") but still performs well in practice.

Implementation in the codebase:

```python
def semi_gradient_temporal_difference(value_function, n, alpha):
    # Initialize state
    # For each time step
    #   Take action, observe reward and next state
    #   Update value function parameters
```

Sources: [chapter09/random_walk.py:208-259]()

## Example: Random Walk

The random walk example demonstrates different function approximation methods on a 1000-state random walk problem.

```mermaid
flowchart LR
    subgraph "Random Walk Experiment"
        RandomWalk["1000-state\nRandom Walk"]
        ValueFunction["Value Function\nRepresentations"]
        LearningAlgorithms["Learning\nAlgorithms"]
        Results["Experimental\nResults"]
        
        RandomWalk --> ValueFunction
        ValueFunction --> LearningAlgorithms
        LearningAlgorithms --> Results
        
        subgraph "Value Functions"
            Aggregation["State Aggregation"]
            TileCoding["Tile Coding"]
            PolyBasis["Polynomial Basis"]
            FourierBasis["Fourier Basis"]
        end
        
        subgraph "Algorithms"
            GradMC["Gradient Monte Carlo"]
            SemiTD["Semi-gradient TD"]
        end
        
        ValueFunction --- Aggregation
        ValueFunction --- TileCoding
        ValueFunction --- PolyBasis
        ValueFunction --- FourierBasis
        
        LearningAlgorithms --- GradMC
        LearningAlgorithms --- SemiTD
    end
```

The code reproduces several figures from the textbook:
- Figure 9.1: Gradient Monte Carlo with state aggregation
- Figure 9.2: Semi-gradient TD on random walk
- Figure 9.5: Comparing Fourier and polynomial bases
- Figure 9.10: Comparing tile coding and state aggregation

Sources: [chapter09/random_walk.py:260-451]()

## Example: Access Control

The access control example demonstrates tile coding with semi-gradient Sarsa for a resource allocation problem. This example is more complex and demonstrates function approximation in a control setting.

```mermaid
flowchart TD
    subgraph "Access Control Example"
        Problem["Access Control\nProblem"]
        TileCoding["Tile Coding\nValue Function"]
        SarsaLearning["Differential\nSemi-gradient Sarsa"]
        Policy["ε-greedy Policy"]
        
        Problem --> TileCoding
        TileCoding --> SarsaLearning
        SarsaLearning --> Policy
        Policy --> |"selects\nactions"| Problem
    end
```

The access control problem involves managing servers with different priorities of customer requests. The implementation uses:

- Tile coding for state-action value function approximation
- Differential semi-gradient Sarsa algorithm for learning
- ε-greedy policy for action selection

Sources: [chapter10/access_control.py:78-149]()

## Performance Comparison

The codebase includes experiments that compare different function approximation methods. Here are some key findings:

| Method | Advantages | Disadvantages | Best Use Cases |
|--------|------------|---------------|---------------|
| State Aggregation | Simple, easy to implement | Limited generalization capability | Small, structured state spaces |
| Polynomial Basis | Simple, interpretable | Can be unstable with high orders | Low-dimensional continuous spaces |
| Fourier Basis | Better generalization | More complex implementation | Periodic or cyclic state variables |
| Tile Coding | Excellent generalization, scales well | Higher memory requirements | High-dimensional continuous spaces |

The `random_walk.py` file contains experiments that demonstrate these performance characteristics, showing how different methods converge to the true value function at different rates.

Sources: [chapter09/random_walk.py:354-451]()

## Function Approximation Integration

Function approximation methods are integrated with the broader reinforcement learning architecture in the codebase:

```mermaid
flowchart TB
    subgraph "System Integration"
        Environment["Environment"]
        StateRepresentation["State Representation"]
        FunctionApproximation["Function Approximation"]
        LearningAlgorithm["Learning Algorithm"]
        Policy["Policy"]
        
        Environment --> |"state, reward"| StateRepresentation
        StateRepresentation --> |"features"| FunctionApproximation
        FunctionApproximation --> |"value estimates"| LearningAlgorithm
        LearningAlgorithm --> |"parameter updates"| FunctionApproximation
        FunctionApproximation --> |"action values"| Policy
        Policy --> |"actions"| Environment
    end
```

This integration follows a common pattern across the codebase:

1. Environment provides states and rewards
2. States are converted to features through function approximation
3. Learning algorithms update function parameters
4. Policies use approximated values to select actions

Sources: [chapter09/random_walk.py:185-259](), [chapter10/access_control.py:104-149]()

## Summary

Function approximation is a fundamental technique in reinforcement learning that enables scaling to large state spaces. The codebase implements several function approximation methods, including state aggregation, linear methods with different basis functions, and tile coding.

These methods are demonstrated in various examples that showcase their application to different problems, from simple random walks to more complex resource allocation problems. Each method has its strengths and weaknesses, and the choice of method depends on the specific problem characteristics.

---

# Page: Linear Methods

# Linear Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter09/random_walk.py](chapter09/random_walk.py)
- [chapter10/access_control.py](chapter10/access_control.py)
- [images/figure_10_4.png](images/figure_10_4.png)
- [images/figure_10_5.png](images/figure_10_5.png)

</details>



This page documents the linear function approximation methods implemented in the repository for reinforcement learning value function estimation. Linear methods provide a way to handle large state spaces by approximating value functions as a linear combination of features. For non-linear function approximation techniques, refer to other relevant pages in the wiki.

## Overview of Linear Methods

Linear function approximation represents a value function as a linear combination of features:

$$V(s) = w_1 \times x_1(s) + w_2 \times x_2(s) + ... + w_n \times x_n(s) = w^T \times x(s)$$

Where:
- $V(s)$ is the approximated value of state $s$
- $w$ is a weight vector (parameters)
- $x(s)$ is a feature vector extracted from state $s$

The repository implements several types of linear methods, each with different feature extraction approaches:

```mermaid
graph TD
    LinearMethods["Linear Methods"] --> StateAggregation["State Aggregation\n(ValueFunction class)"]
    LinearMethods --> TileCoding["Tile Coding\n(TilingsValueFunction class)"]
    LinearMethods --> BasisFunctions["Basis Functions\n(BasesValueFunction class)"]
    
    BasisFunctions --> PolynomialBases["Polynomial Bases\nPOLYNOMIAL_BASES"]
    BasisFunctions --> FourierBases["Fourier Bases\nFOURIER_BASES"]
    
    StateAggregation --> Aggregation["Groups states into a smaller\nnumber of groups"]
    TileCoding --> Tilings["Multiple overlapping tilings\nof the state space"]
    PolynomialBases --> PolyFeatures["x(s) = [1, s, s^2, ..., s^n]"]
    FourierBases --> FourierFeatures["x(s) = [cos(0πs), cos(1πs), ..., cos(nπs)]"]
```

Sources: [chapter09/random_walk.py:80-182]()

## Value Function Implementations

The repository provides three main classes for linear function approximation, each implementing a different approach:

```mermaid
classDiagram
    class ValueFunction {
        +num_of_groups
        +group_size
        +params
        +__init__(num_of_groups)
        +value(state)
        +update(delta, state)
    }
    
    class TilingsValueFunction {
        +numOfTilings
        +tileWidth
        +tilingOffset
        +tilingSize
        +params
        +tilings
        +__init__(numOfTilings, tileWidth, tilingOffset)
        +value(state)
        +update(delta, state)
    }
    
    class BasesValueFunction {
        +order
        +weights
        +bases
        +__init__(order, type)
        +value(state)
        +update(delta, state)
    }
```

Sources: [chapter09/random_walk.py:80-182]()

### State Aggregation

State aggregation is the simplest form of linear function approximation. It divides the state space into a fixed number of groups, with all states in the same group sharing the same value.

The `ValueFunction` class implements state aggregation:
- It divides the state space (`N_STATES`) into `num_of_groups` groups
- Each group has `group_size` states
- The `params` array stores one weight per group
- The `value(state)` method returns the weight for the group containing the state
- The `update(delta, state)` method updates the weight for the group containing the state

```python
# Example usage: Create a ValueFunction with 10 groups
value_function = ValueFunction(10)
# Get the value of a state
value = value_function.value(state)
# Update the value function
value_function.update(delta, state)
```

Sources: [chapter09/random_walk.py:80-102]()

### Tile Coding

Tile coding is a more sophisticated linear function approximation method that creates multiple overlapping tilings of the state space. Each tiling divides the space into tiles, and the feature vector consists of indicators for which tile the state falls into in each tiling.

The `TilingsValueFunction` class implements tile coding:
- It creates `numOfTilings` tilings, each offset from the others
- Each tiling divides the state space into tiles of width `tileWidth`
- The `tilings` array stores the starting positions of each tiling
- The `value(state)` method sums the weights of the active tiles across all tilings
- The `update(delta, state)` method updates the weights of the active tiles

```python
# Example usage: Create a TilingsValueFunction with 8 tilings
tilings_value_function = TilingsValueFunction(8, 100, 4)
# Get the value of a state
value = tilings_value_function.value(state)
# Update the value function
tilings_value_function.update(delta, state)
```

Sources: [chapter09/random_walk.py:104-148]()

### Basis Functions

Basis functions transform the state into a set of features using mathematical functions. The repository implements both polynomial and Fourier basis functions.

The `BasesValueFunction` class implements basis functions:
- It creates an array of basis functions according to the specified type and order
- For polynomial bases, the functions are powers of the state: 1, s, s², ..., sⁿ
- For Fourier bases, the functions are cosines: cos(0πs), cos(1πs), ..., cos(nπs)
- The `value(state)` method computes the dot product of the features and weights
- The `update(delta, state)` method updates the weights using the gradient

```python
# Example usage: Create a BasesValueFunction with polynomial bases of order 5
polynomial_value_function = BasesValueFunction(5, POLYNOMIAL_BASES)
# Create a BasesValueFunction with Fourier bases of order 5
fourier_value_function = BasesValueFunction(5, FOURIER_BASES)
```

Sources: [chapter09/random_walk.py:150-182]()

## Learning Algorithms

The repository implements several learning algorithms that use these linear function approximation methods:

```mermaid
sequenceDiagram
    participant Environment
    participant Algorithm as "Learning Algorithm"
    participant ValueFunction
    
    Note over Algorithm,ValueFunction: gradient_monte_carlo
    Algorithm->>Environment: state = START_STATE
    
    loop Until state in END_STATES
        Algorithm->>Environment: next_state, reward = step(state, action)
        Algorithm->>Algorithm: Record trajectory
    end
    
    loop For each state in trajectory
        Algorithm->>ValueFunction: value = value_function.value(state)
        Algorithm->>Algorithm: delta = alpha * (reward - value)
        Algorithm->>ValueFunction: value_function.update(delta, state)
    end
    
    Note over Algorithm,ValueFunction: semi_gradient_temporal_difference
    Algorithm->>Environment: state = START_STATE
    
    loop Until episode end
        Algorithm->>Environment: next_state, reward = step(state, action)
        
        Note over Algorithm: n-step update
        Algorithm->>Algorithm: Calculate returns
        Algorithm->>ValueFunction: value = value_function.value(state_to_update)
        Algorithm->>Algorithm: delta = alpha * (returns - value)
        Algorithm->>ValueFunction: value_function.update(delta, state_to_update)
    end
```

Sources: [chapter09/random_walk.py:184-258]()

### Gradient Monte Carlo

The `gradient_monte_carlo` function implements the gradient Monte Carlo algorithm, which updates the value function based on the difference between the actual return and the current value estimate:

```
delta = alpha * (reward - value_function.value(state))
```

The algorithm:
1. Starts from `START_STATE` and builds a trajectory until reaching an `END_STATE`
2. Records the final reward
3. For each state in the trajectory, updates the value function using the gradient

Sources: [chapter09/random_walk.py:184-206]()

### Semi-gradient Temporal Difference

The `semi_gradient_temporal_difference` function implements the n-step semi-gradient TD algorithm, which updates the value function based on the n-step return:

```
delta = alpha * (returns - value_function.value(state_to_update))
```

The algorithm:
1. Starts from `START_STATE` and interacts with the environment
2. For each time step, calculates the n-step return
3. Updates the value function using the semi-gradient approach

Sources: [chapter09/random_walk.py:207-258]()

## Advanced Application: Tile Coding for Access Control

The repository also includes an advanced application of tile coding in the access control queuing task. This implementation uses Sutton's tile coding software for efficient feature representation.

The `ValueFunction` class in `access_control.py`:
- Uses the `IHT` (Index Hash Table) for collision handling
- Scales state features to match the tile coding requirements
- Includes an average reward component for differential semi-gradient Sarsa
- Implements methods for value function evaluation and learning

```python
# Example usage: Create a ValueFunction with 8 tilings
value_function = ValueFunction(8)
# Get the value of a state-action pair
value = value_function.value(free_servers, priority, action)
# Learn from experience
value_function.learn(free_servers, priority, action, 
                    new_free_servers, new_priority, new_action, reward)
```

Sources: [chapter10/access_control.py:104-158]()

## Experimental Results

The repository includes several experiments that demonstrate the effectiveness of these linear function approximation methods:

```mermaid
graph TD
    Experiments["Experiments"] --> Fig9_1["figure_9_1()\nState Aggregation with\nGradient Monte Carlo"]
    Experiments --> Fig9_2["figure_9_2()\nSemi-gradient TD\nwith Different Parameters"]
    Experiments --> Fig9_5["figure_9_5()\nPolynomial vs Fourier Bases"]
    Experiments --> Fig9_10["figure_9_10()\nTile Coding vs\nState Aggregation"]
    
    Fig9_1 --> ValueFunction1["ValueFunction(10)"]
    Fig9_1 --> GMC1["gradient_monte_carlo()"]
    
    Fig9_2 --> ValueFunction2["ValueFunction(20)"]
    Fig9_2 --> SGTD["semi_gradient_temporal_difference()"]
    
    Fig9_5 --> PolyBVF["BasesValueFunction(order, POLYNOMIAL_BASES)"]
    Fig9_5 --> FourierBVF["BasesValueFunction(order, FOURIER_BASES)"]
    Fig9_5 --> GMC2["gradient_monte_carlo()"]
    
    Fig9_10 --> TVF["TilingsValueFunction(50, 200, 4)"]
    Fig9_10 --> VF["ValueFunction(N_STATES // 200)"]
    Fig9_10 --> GMC3["gradient_monte_carlo()"]
```

These experiments explore different aspects of linear function approximation:

1. `figure_9_1`: Evaluates state aggregation with gradient Monte Carlo
2. `figure_9_2`: Compares different step sizes and numbers of steps for semi-gradient TD
3. `figure_9_5`: Compares polynomial and Fourier bases with different orders
4. `figure_9_10`: Compares tile coding with multiple tilings to state aggregation with a single tiling

The results demonstrate how different linear methods perform in approximating the true value function for the random walk problem.

Sources: [chapter09/random_walk.py:260-451]()

## Random Walk Environment

The linear methods are tested on a 1000-state random walk environment defined in `random_walk.py`:

```mermaid
graph LR
    START["START_STATE\n(500)"] --- ACTION_LEFT --> LEFT["Move Left"]
    START --- ACTION_RIGHT --> RIGHT["Move Right"]
    LEFT --> LEFT_END["END_STATE\n(0)\nReward: -1"]
    RIGHT --> RIGHT_END["END_STATE\n(1001)\nReward: 1"]
    
    subgraph "Environment Parameters"
        PARAMS[
            "N_STATES = 1000
            START_STATE = 500
            END_STATES = [0, N_STATES+1]
            ACTIONS = [-1, 1]
            STEP_RANGE = 100"]
    end
```

The environment:
- Has 1000 states plus two terminal states (0 and 1001)
- The agent starts at state 500
- At each step, the agent moves left or right with equal probability
- The step size is a random integer between 1 and 100
- The agent receives a reward of -1 at the left terminal state and 1 at the right terminal state

Sources: [chapter09/random_walk.py:15-72]()

## Summary

Linear methods provide an effective approach to function approximation in reinforcement learning by representing the value function as a linear combination of features. The repository implements three main types of linear methods:

1. State aggregation (`ValueFunction`): Simplest approach, groups states together
2. Tile coding (`TilingsValueFunction`): Creates overlapping tilings for better generalization
3. Basis functions (`BasesValueFunction`): Uses polynomial or Fourier bases for smooth approximation

These methods are used with gradient-based learning algorithms (gradient Monte Carlo and semi-gradient TD) to approximate value functions for the random walk problem and other environments.

---

# Page: Control with Approximation

# Control with Approximation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter10/mountain_car.py](chapter10/mountain_car.py)
- [images/figure_10_1.png](images/figure_10_1.png)
- [images/figure_10_2.png](images/figure_10_2.png)
- [images/figure_10_3.png](images/figure_10_3.png)
- [images/figure_9_5.png](images/figure_9_5.png)

</details>



This page documents the implementation of control methods with function approximation, specifically focusing on the semi-gradient Sarsa algorithm applied to the Mountain Car problem in Chapter 10 of Sutton & Barto's "Reinforcement Learning: An Introduction". This implementation demonstrates how function approximation techniques can be applied to reinforcement learning control problems with continuous state spaces.

For information about general linear function approximation methods, see [Linear Methods](#5.1).

## Mountain Car Problem Overview

The Mountain Car is a classic reinforcement learning control problem where an underpowered car must drive up a steep hill. Since the car doesn't have enough power to accelerate directly up the hill, it must build momentum by moving back and forth.

### State and Action Space

The state space consists of:
- **Position**: Ranges from -1.2 to 0.5
- **Velocity**: Ranges from -0.07 to 0.07

The action space consists of three discrete actions:
- **Reverse (-1)**: Apply force pushing the car left
- **Zero (0)**: Apply no force
- **Forward (1)**: Apply force pushing the car right

The agent receives a reward of -1 for each time step until it reaches the goal at position 0.5.

### Environment Dynamics

The state transition dynamics are defined by:

```
new_velocity = velocity + 0.001 * action - 0.0025 * cos(3 * position)
new_position = position + new_velocity
```

The cosine term simulates the effect of the hill's slope.

Sources: [chapter10/mountain_car.py:94-103]()

## Mountain Car Environment Implementation

The diagram below illustrates the Mountain Car environment implementation, including state and action spaces and transition dynamics:

```mermaid
graph TD
    subgraph "Mountain Car Environment"
        Position["Position
        POSITION_MIN = -1.2
        POSITION_MAX = 0.5"]
        Velocity["Velocity
        VELOCITY_MIN = -0.07
        VELOCITY_MAX = 0.07"]
        
        ActionSpace["Action Space
        ACTION_REVERSE = -1
        ACTION_ZERO = 0
        ACTION_FORWARD = 1"]
        
        Step["step(position, velocity, action)
        Returns: new_position, new_velocity, reward"]
        
        Terminal["Terminal State:
        position == POSITION_MAX"]
    end
    
    Position --> Step
    Velocity --> Step
    ActionSpace --> Step
    Step --> Terminal
```

Sources: [chapter10/mountain_car.py:77-103]()

## Function Approximation with Tile Coding

Since the Mountain Car has a continuous state space, the implementation uses tile coding for function approximation. Tile coding is a form of coarse coding that maps continuous variables to a set of binary features by overlaying multiple tilings on the state space.

### Tile Coding Implementation

The implementation includes:

1. An `IHT` (Index Hash Table) class that handles collisions in the tile coding hash function
2. A `hash_coords` function that converts tile coordinates to indices
3. A `tiles` function that generates tile indices for a given state

```mermaid
graph TD
    subgraph "Tile Coding Components"
        IHT["class IHT
        Handles hash collisions"]
        
        HashCoords["hash_coords(coordinates, m, read_only)
        Hashes tile coordinates"]
        
        TilesFunc["tiles(iht_or_size, num_tilings, floats, ints, read_only)
        Returns active tile indices"]
    end
    
    IHT -->|used by| HashCoords
    HashCoords -->|used by| TilesFunc
```

Sources: [chapter10/mountain_car.py:18-74]()

## Value Function Class

The `ValueFunction` class implements the state-action value function approximation using tile coding. This class maintains a weight vector that is updated during learning.

```mermaid
classDiagram
    class ValueFunction {
        +IHT hash_table
        +numpy.array weights
        +float step_size
        +int num_of_tilings
        +float position_scale
        +float velocity_scale
        +get_active_tiles(position, velocity, action)
        +value(position, velocity, action)
        +learn(position, velocity, action, target)
        +cost_to_go(position, velocity)
    }
```

### Key Components

- **Initialization**: Sets up the hash table, weight vector, and scales for position and velocity
- **get_active_tiles**: Maps a state-action pair to active tile indices using the `tiles` function
- **value**: Estimates the value of a state-action pair by summing the weights of active tiles
- **learn**: Updates weights based on the difference between target and estimated value
- **cost_to_go**: Calculates the negative of the maximum value across all actions for visualization

The following diagram illustrates how the `ValueFunction` class interacts with the tile coding implementation:

```mermaid
graph TD
    subgraph "ValueFunction Class Structure"
        VFInit["__init__(step_size, num_of_tilings, max_size)"]
        GetTiles["get_active_tiles(position, velocity, action)"]
        Value["value(position, velocity, action)"]
        Learn["learn(position, velocity, action, target)"]
        CostToGo["cost_to_go(position, velocity)"]
    end
    
    subgraph "Internal Components"
        HashTable["hash_table = IHT(max_size)"]
        Weights["weights = np.zeros(max_size)"]
        ScalePos["position_scale = num_of_tilings / (POSITION_MAX - POSITION_MIN)"]
        ScaleVel["velocity_scale = num_of_tilings / (VELOCITY_MAX - VELOCITY_MIN)"]
    end
    
    VFInit --> HashTable
    VFInit --> Weights
    VFInit --> ScalePos
    VFInit --> ScaleVel
    
    GetTiles --> HashTable
    Value --> GetTiles
    Value --> Weights
    Learn --> GetTiles
    Learn --> Weights
    CostToGo --> Value
```

Sources: [chapter10/mountain_car.py:106-158]()

## Semi-gradient n-step Sarsa Algorithm

The semi-gradient n-step Sarsa algorithm combines n-step returns with function approximation. It updates the weights of the function approximator based on the n-step return, which considers rewards over multiple time steps.

### Algorithm Implementation

The `semi_gradient_n_step_sarsa` function implements the algorithm:

```mermaid
flowchart TD
    subgraph "semi_gradient_n_step_sarsa(value_function, n)"
        Init["Initialize:
        - current_position (random)
        - current_velocity (0)
        - current_action (ε-greedy)
        - arrays for positions, velocities, actions, rewards"]
        
        Loop["For each time step t:"]
        
        Step["Take action:
        new_position, new_velocity, reward = 
        step(current_position, current_velocity, current_action)"]
        
        Choose["Choose new action:
        new_action = get_action(new_position, new_velocity, value_function)"]
        
        Store["Store:
        - positions.append(new_position)
        - velocities.append(new_velocity)
        - actions.append(new_action)
        - rewards.append(reward)"]
        
        CheckTerm["Check terminal:
        if new_position == POSITION_MAX: T = time"]
        
        Update["Update time = time - n"]
        
        Returns["Calculate returns:
        returns = sum(rewards) + estimated value"]
        
        Learn["Update value function:
        value_function.learn(position, velocity, action, returns)"]
        
        Next["Update current state and action"]
    end
    
    Init --> Loop
    Loop --> Step
    Step --> Choose
    Choose --> Store
    Store --> CheckTerm
    CheckTerm --> Update
    Update --> Returns
    Returns --> Learn
    Learn --> Next
    Next --> Loop
```

The algorithm workflow:

1. Initialize state (position and velocity) and action
2. For each time step:
   - Take action, observe reward and next state
   - Choose next action using an epsilon-greedy policy
   - Store state, action, reward
   - If n steps have passed, calculate the n-step return and update the value function
   - Update current state and action

Sources: [chapter10/mountain_car.py:160-231]()

## Action Selection

The action selection is implemented using an epsilon-greedy policy through the `get_action` function:

```mermaid
graph TD
    subgraph "Action Selection"
        GetAction["get_action(position, velocity, value_function)"]
        EpsilonGreedy["Epsilon-greedy policy with EPSILON = 0"]
        CalculateValues["Calculate values for all actions"]
        MaxValue["Choose action with maximum value"]
    end
    
    GetAction --> EpsilonGreedy
    EpsilonGreedy --> CalculateValues
    CalculateValues --> MaxValue
```

Note that in this implementation, EPSILON is set to 0, which means the policy is greedy. This works because the function approximator uses optimistic initial values, encouraging exploration naturally.

Sources: [chapter10/mountain_car.py:90-93, 160-167]()

## Experiments and Visualizations

The implementation includes several experiments corresponding to figures in the Sutton & Barto book:

```mermaid
graph TD
    subgraph "Experiments in mountain_car.py"
        Fig10_1["figure_10_1():
        Cost to go visualization
        (Episodes 0, 99, 8999)"]
        
        Fig10_2["figure_10_2():
        Performance with different alphas
        (0.1/8, 0.2/8, 0.5/8)"]
        
        Fig10_3["figure_10_3():
        One-step vs Eight-step Sarsa
        (n=1, α=0.5 vs n=8, α=0.3)"]
        
        Fig10_4["figure_10_4():
        Effect of alpha and n on performance"]
    end
    
    subgraph "Visualization Components"
        PrintCost["print_cost(value_function, episode, ax):
        Visualizes the cost-to-go"]
    end
    
    Fig10_1 -->|uses| PrintCost
    Fig10_2 -->|compares| Performance["Steps per episode"]
    Fig10_3 -->|compares| StepSizes["Different n and alpha values"]
    Fig10_4 -->|analyzes| Combined["Combined effect of n and alpha"]
```

### Figure 10.1: Cost to Go Visualization

Visualizes the learned cost-to-go (negative of value function) after different numbers of episodes (0, 99, and 8999). This helps to understand how the value function evolves during learning.

### Figure 10.2: Effect of Step Size

Compares the performance (steps per episode) of semi-gradient Sarsa with different step sizes (α = 0.1/8, 0.2/8, 0.5/8) over 500 episodes.

### Figure 10.3: One-step vs Eight-step Sarsa

Compares the performance of one-step Sarsa (n=1, α=0.5) and eight-step Sarsa (n=8, α=0.3) over 500 episodes.

### Figure 10.4: Effect of Step Size and n

Explores how different combinations of step size (α) and n-step values affect the number of steps per episode.

Sources: [chapter10/mountain_car.py:233-362]()

## System Execution Flow

The following diagram illustrates the overall execution flow of the system:

```mermaid
sequenceDiagram
    participant Main as Main Function
    participant VF as ValueFunction
    participant Sarsa as semi_gradient_n_step_sarsa
    participant Env as Environment (step function)
    
    Main->>VF: Create ValueFunction with parameters
    loop For each episode
        Main->>Sarsa: Run semi_gradient_n_step_sarsa
        Sarsa->>VF: Get action values
        Sarsa->>Env: Execute action
        Env->>Sarsa: Return new state and reward
        Sarsa->>VF: Update value function
    end
    Main->>Main: Visualize results
```

Sources: [chapter10/mountain_car.py:364-368]()

## Implementation Details

The implementation follows these key design principles:

1. **Separation of Concerns**: The code separates the environment dynamics (`step`), value function approximation (`ValueFunction`), algorithm implementation (`semi_gradient_n_step_sarsa`), and visualization.

2. **Function Approximation**: Tile coding is used to convert continuous states to features, enabling the approximation of value functions over continuous spaces.

3. **Hyperparameter Experimentation**: The implementation allows for experimentation with various hyperparameters such as step size (α) and n-step returns to analyze their effects on performance.

4. **Optimistic Initialization**: The weights are initialized to zero, which, combined with the tile coding approach, leads to optimistic initial value estimates that encourage exploration.

Sources: [chapter10/mountain_car.py]()

---

# Page: Policy Gradient Methods

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter13/short_corridor.py](chapter13/short_corridor.py)
- [images/figure_12_10.png](images/figure_12_10.png)
- [images/figure_12_11.png](images/figure_12_11.png)
- [images/figure_13_1.png](images/figure_13_1.png)
- [images/figure_13_2.png](images/figure_13_2.png)

</details>



Policy Gradient Methods are a class of reinforcement learning algorithms that directly optimize the policy without necessarily maintaining a value function. Unlike value-based methods (such as Q-learning, covered in [Temporal Difference Learning](#3.3)), these methods parameterize the policy directly and update the parameters to maximize expected return. This page documents the implementation of policy gradient methods in the repository, specifically the REINFORCE algorithm (with and without baseline) applied to the Short Corridor problem from Sutton & Barto's textbook.

Sources: [chapter13/short_corridor.py]()

## The Short Corridor Environment

The Short Corridor environment is a simple 4-state Markov Decision Process (MDP) designed to demonstrate challenges for reinforcement learning algorithms. Its counterintuitive transition dynamics make it particularly difficult for value-based methods.

```mermaid
graph LR
    subgraph "Short Corridor Environment"
        S0["State 0"]
        S1["State 1"]
        S2["State 2"]
        S3["State 3/Terminal"]
        
        S0 -->|"Right"| S1
        S0 -->|"Left"| S0
        S1 -->|"Right"| S0
        S1 -->|"Left"| S2
        S2 -->|"Right"| S3
        S2 -->|"Left"| S1
    end
```

The environment has the following characteristics:
- 4 states (numbered 0-3), with state 3 being terminal
- 2 possible actions: left and right
- In states 0 and 2, actions behave normally (right moves to the next state, left to the previous)
- In state 1, actions have opposite effects (right moves back to state 0, left moves forward to state 2)
- Reward is -1 for each step until the terminal state is reached

This "switched action" dynamic in state 1 creates a challenge for value-based methods because it introduces local optima in the policy space.

The `ShortCorridor` class implements this environment with methods for resetting the environment and taking steps based on the chosen action.

Sources: [chapter13/short_corridor.py:26-58]()

## REINFORCE Algorithm

The REINFORCE algorithm is a Monte-Carlo Policy Gradient method that updates policy parameters based on complete episodes. It follows the gradient of the expected return with respect to the policy parameters.

```mermaid
flowchart TD
    subgraph "REINFORCE Algorithm Flow"
        Init["Initialize policy parameters θ"]
        GenEp["Generate episode using π_θ"]
        CalcG["Calculate returns G_t"]
        UpdateTheta["Update θ using \n θ ← θ + α·γ^t·G_t·∇ln π_θ(A_t|S_t)"]
        
        Init --> GenEp
        GenEp --> CalcG
        CalcG --> UpdateTheta
        UpdateTheta --> GenEp
    end
```

### Policy Parameterization

In this implementation, the policy is represented using a linear function approximation with a softmax output layer:

```mermaid
graph LR
    subgraph "Policy Parameterization in ReinforceAgent"
        X["Feature vector x"]
        Theta["Parameters θ"]
        Dot["θᵀx"] 
        H["h = θᵀx"]
        Softmax["Softmax"]
        P["π(a|s) = e^h_a / Σ e^h_i"]
        
        X --> Dot
        Theta --> Dot
        Dot --> H
        H --> Softmax
        Softmax --> P
    end
```

### Implementation Components

The `ReinforceAgent` class implements the REINFORCE algorithm with the following key components:

1. **Initialization**:
   - Parameters: `alpha` (learning rate) and `gamma` (discount factor)
   - `theta` initialized to `[-1.47, 1.47]` to correspond to left-epsilon greedy policy
   - Feature vector `x` is a 2×2 matrix representing binary indicators for actions

2. **Policy Computation**:
   - `get_pi()` computes action probabilities using softmax with minimum exploration
   - Ensures probability never falls below epsilon (0.05) to guarantee episode completion

3. **Action Selection**:
   - `choose_action()` samples from the policy distribution
   - Stores rewards and actions for later updates

4. **Parameter Updates**:
   - `episode_end()` performs updates after episode completion
   - Calculates returns (G) for each time step
   - Computes policy gradient and applies the update rule:
     ```
     θ ← θ + α · γ^t · G_t · ∇ln π_θ(A_t|S_t)
     ```

Sources: [chapter13/short_corridor.py:64-131](), [chapter13/short_corridor.py:164-185]()

## REINFORCE with Baseline

REINFORCE with Baseline is an extension that reduces the variance of policy gradient estimates by subtracting a baseline from the returns. The baseline is typically an estimate of the expected return.

```mermaid
flowchart TD
    subgraph "REINFORCE with Baseline Algorithm"
        Init["Initialize policy parameters θ and baseline w"]
        GenEp["Generate episode using π_θ"]
        CalcG["Calculate returns G_t"]
        UpdateW["Update baseline w using \n w ← w + α_w·γ^t·(G_t - w)"]
        UpdateTheta["Update θ using \n θ ← θ + α·γ^t·(G_t - w)·∇ln π_θ(A_t|S_t)"]
        
        Init --> GenEp
        GenEp --> CalcG
        CalcG --> UpdateW
        UpdateW --> UpdateTheta
        UpdateTheta --> GenEp
    end
```

### Implementation Details

The `ReinforceBaselineAgent` class extends `ReinforceAgent` with these key differences:

1. **Additional Parameters**:
   - `alpha_w`: learning rate for the baseline parameter
   - `w`: a scalar baseline parameter initialized to 0

2. **Baseline Updates**:
   - Updates the baseline parameter using:
     ```
     w ← w + α_w · γ^t · (G_t - w)
     ```

3. **Modified Policy Updates**:
   - Uses baseline-adjusted returns for policy updates:
     ```
     θ ← θ + α · γ^t · (G_t - w) · ∇ln π_θ(A_t|S_t)
     ```

The modified update rule in `episode_end()` maintains the same direction in expectation while reducing variance, which leads to more efficient learning.

Sources: [chapter13/short_corridor.py:132-162](), [chapter13/short_corridor.py:243-268]()

## Experimental Setup and Results

The implementation includes helper functions for running experiments and generating figures:

- `trial()`: Runs an agent for a specified number of episodes and records the total reward
- `example_13_1()`: Generates a plot showing the true value function for different policies
- `figure_13_1()`: Compares REINFORCE with different learning rates
- `figure_13_2()`: Compares REINFORCE with and without baseline

### Effect of Learning Rate

Figure 13.1 shows the performance of the REINFORCE algorithm with different learning rates:

```mermaid
graph TD
    subgraph "Learning Rate Comparison (figure_13_1)"
        Alpha2e3["α = 2e-3"]
        Alpha2e4["α = 2e-4"]
        Alpha2e5["α = 2e-5"]
        OptimalVal["Optimal value: -11.6"]
        
        Alpha2e3 -->|"fast but unstable"| Performance
        Alpha2e4 -->|"good balance"| Performance
        Alpha2e5 -->|"slow but stable"| Performance
        OptimalVal -->|"target"| Performance
        
        Performance["Performance over episodes"]
    end
```

The results demonstrate that:
- A high learning rate (α = 2e-3) leads to faster initial learning but more instability
- A medium learning rate (α = 2e-4) provides a good balance of speed and stability
- A low learning rate (α = 2e-5) learns more slowly but more consistently
- All rates eventually approach the theoretical optimal value of -11.6

Sources: [chapter13/short_corridor.py:215-241](), [images/figure_13_1.png]()

### REINFORCE vs REINFORCE with Baseline

Figure 13.2 compares the basic REINFORCE algorithm with the baseline variant:

```mermaid
graph TD
    subgraph "Baseline Comparison (figure_13_2)"
        WithoutBaseline["ReinforceAgent"]
        WithBaseline["ReinforceBaselineAgent"]
        OptimalVal["Optimal value: -11.6"]
        
        WithoutBaseline -->|"higher variance"| Performance
        WithBaseline -->|"lower variance"| Performance
        OptimalVal -->|"target"| Performance
        
        Performance["Performance over episodes"]
    end
```

Key findings from the comparison:
- REINFORCE with baseline (using `alpha = alpha*10` and `alpha_w = alpha*100`) learns faster and more consistently
- Both approaches eventually converge to near-optimal performance
- The baseline effectively reduces the variance of policy gradient estimates, enabling more efficient learning

Sources: [chapter13/short_corridor.py:243-268](), [images/figure_13_2.png]()

## Implementation Walkthrough

This diagram shows the relationships between the key classes and functions in the implementation:

```mermaid
classDiagram
    class ShortCorridor {
        +state
        +reset()
        +step(go_right)
    }
    
    class ReinforceAgent {
        +theta
        +alpha
        +gamma
        +x
        +rewards
        +actions
        +get_pi()
        +get_p_right()
        +choose_action(reward)
        +episode_end(last_reward)
    }
    
    class ReinforceBaselineAgent {
        +alpha_w
        +w
        +episode_end(last_reward)
    }
    
    class ExperimentFunctions {
        +trial(num_episodes, agent_generator)
        +example_13_1()
        +figure_13_1()
        +figure_13_2()
    }
    
    ReinforceBaselineAgent --|> ReinforceAgent : inherits
    ExperimentFunctions --> ShortCorridor : uses
    ExperimentFunctions --> ReinforceAgent : uses
    ExperimentFunctions --> ReinforceBaselineAgent : uses
    ReinforceAgent --> ShortCorridor : interacts with
```

The experiments follow this sequence:
1. Create an environment and agent
2. For each episode:
   - Reset the environment
   - Agent selects actions based on its policy
   - Environment returns rewards and state transitions
   - After episode completion, agent updates its parameters
3. Record the total reward for the episode
4. Plot the average reward across multiple trials

Sources: [chapter13/short_corridor.py:164-273]()

## Key Insights

The Short Corridor implementation demonstrates several important principles of policy gradient methods:

1. **Direct Policy Optimization**: By directly parameterizing and optimizing the policy, these methods can effectively handle environments where value-based methods struggle.

2. **Variance Reduction**: The baseline technique significantly improves learning efficiency by reducing the variance of gradient estimates without changing their expected value.

3. **Learning Rate Sensitivity**: Policy gradient methods are sensitive to the learning rate, requiring careful tuning for optimal performance.

4. **Exploration-Exploitation Balance**: The implementation uses a minimum probability (epsilon) to ensure sufficient exploration while allowing the policy to approach optimality.

The policy gradient approach is particularly valuable for problems with continuous action spaces or where stochastic policies are necessary - areas where value-based methods often face difficulties.

Sources: [chapter13/short_corridor.py]()

---

# Page: REINFORCE Algorithm

# REINFORCE Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter13/short_corridor.py](chapter13/short_corridor.py)
- [images/figure_12_10.png](images/figure_12_10.png)
- [images/figure_12_11.png](images/figure_12_11.png)
- [images/figure_13_1.png](images/figure_13_1.png)
- [images/figure_13_2.png](images/figure_13_2.png)

</details>



This page documents the implementation of the REINFORCE algorithm (REward Increment = Nonnegative Factor × Offset Reinforcement × Characteristic Eligibility), a Monte Carlo policy gradient method that directly optimizes a parameterized policy without using a value function. The focus is on the implementation for the Short Corridor environment from Chapter 13 of Sutton & Barto's "Reinforcement Learning: An Introduction" textbook.

For information about policy gradient methods with baseline functions for variance reduction, see [Baseline Functions](#6.2).

## Algorithm Overview

REINFORCE is a fundamental policy gradient algorithm that updates policy parameters in the direction of the gradient of expected return. It collects complete episodes before making updates, making it a Monte Carlo method.

The following diagram shows the basic REINFORCE workflow as implemented in the code:

```mermaid
graph TD
    Start["Start Episode"] --> Initialize["Initialize state (ShortCorridor.reset)"]
    Initialize --> Action["choose_action(): Select action from policy"]
    Action --> Step["step(): Take action, observe reward, next state"]
    Step --> Terminal{"Is state terminal?"}
    Terminal -- "No" --> Action
    Terminal -- "Yes" --> ComputeG["Compute returns (G)"]
    ComputeG --> UpdateTheta["Update policy parameters (θ)"]
    UpdateTheta --> NewEpisode["Start new episode"]
    NewEpisode --> Initialize
```

The core policy update rule implemented in the `episode_end()` method is:

```
θ ← θ + α × γ^t × G_t × ∇ln(π(A_t|S_t,θ))
```

Where:
- θ: policy parameters (`theta` in the code)
- α: learning rate (`alpha` in the code)
- γ: discount factor (`gamma` in the code)
- G_t: return from time step t
- ∇ln(π(A_t|S_t,θ)): gradient of the log probability of taking action A_t in state S_t

Sources: [chapter13/short_corridor.py:64-131]()

## The Short Corridor Environment

The Short Corridor environment used to demonstrate REINFORCE is a small 4-state environment where the agent must navigate from state 0 to the terminal state 3. The environment has a unique property: in state 1, the actions have the opposite of their usual effect, making the problem challenging.

```mermaid
graph LR
    S0["State 0"] -- "go_right=true" --> S1["State 1"]
    S0 -- "go_right=false" --> S0["State 0"]
    S1 -- "go_right=true" --> S0["State 0"]
    S1 -- "go_right=false" --> S2["State 2"]
    S2 -- "go_right=true" --> S3["State 3 (Terminal)"]
    S2 -- "go_right=false" --> S1["State 1"]
```

The environment returns a reward of -1 for each step until reaching the terminal state (which gives 0). This encourages the agent to reach the goal in as few steps as possible.

Sources: [chapter13/short_corridor.py:26-58]()

## REINFORCE Implementation

The REINFORCE algorithm is implemented in the `ReinforceAgent` class. The class maintains policy parameters, collects experience during episodes, and updates the policy at the end of each episode.

```mermaid
classDiagram
    class ReinforceAgent {
        -theta: np.array
        -alpha: float
        -gamma: float
        -x: np.array
        -rewards: list
        -actions: list
        +__init__(alpha, gamma)
        +get_pi(): Calculate policy distribution
        +get_p_right(): Get probability of going right
        +choose_action(reward): Select action based on policy
        +episode_end(last_reward): Update policy parameters
    }
```

Key components of the implementation:

1. **Policy Parameterization**: The policy is parameterized by a vector `theta` (initialized to `[-1.47, 1.47]`).

2. **State Representation**: States are represented by a feature matrix `x` with two binary features.

3. **Policy Distribution**: The `get_pi()` method converts policy parameters to action probabilities using a softmax function with a minimum exploration probability.

4. **Action Selection**: The `choose_action()` method samples actions from the current policy and records them along with rewards.

5. **Policy Update**: The `episode_end()` method:
   - Calculates returns for each time step
   - Computes the gradient of the log policy
   - Updates the policy parameters

The complete algorithm is structured as follows:

| Step | Implementation |
|------|----------------|
| 1. Initialize | `__init__()` sets initial policy parameters and hyperparameters |
| 2. Generate episode | `choose_action()` and environment's `step()` generate trajectory |
| 3. For each step in episode | `episode_end()` loops through each step |
| 4. Calculate G (return) | `G[-i] = self.gamma * G[-i + 1] + self.rewards[-i]` |
| 5. Calculate gradient | `grad_ln_pi = self.x[:, j] - np.dot(self.x, pmf)` |
| 6. Update parameters | `self.theta += update` where `update = self.alpha * gamma_pow * G[i] * grad_ln_pi` |

Sources: [chapter13/short_corridor.py:64-131]()

## REINFORCE with Baseline

To reduce the variance of policy gradient estimates, REINFORCE can be extended with a baseline function. The implementation includes `ReinforceBaselineAgent` which inherits from `ReinforceAgent`.

```mermaid
classDiagram
    class ReinforceAgent {
        -theta: np.array
        -alpha: float
        -gamma: float
        -x: np.array
        -rewards: list
        -actions: list
        +__init__(alpha, gamma)
        +get_pi()
        +choose_action(reward)
        +episode_end(last_reward)
    }
    
    class ReinforceBaselineAgent {
        -w: float
        -alpha_w: float
        +__init__(alpha, gamma, alpha_w)
        +episode_end(last_reward)
    }
    
    ReinforceBaselineAgent --|> ReinforceAgent
```

The key differences in the baseline implementation are:

1. **Baseline Estimate**: A scalar value `w` that estimates the expected return.

2. **Baseline Update**: The baseline is updated using TD learning: `self.w += self.alpha_w * gamma_pow * (G[i] - self.w)`.

3. **Policy Update**: The update rule now subtracts the baseline from the return: `update = self.alpha * gamma_pow * (G[i] - self.w) * grad_ln_pi`.

This significantly improves learning by reducing variance while maintaining the same expected value of the gradient.

Sources: [chapter13/short_corridor.py:132-162]()

## Experimental Framework

The code includes functions to run experiments and reproduce figures from the textbook:

```mermaid
graph TD
    Main["main()"] --> Example["example_13_1()"]
    Main --> Figure1["figure_13_1()"]
    Main --> Figure2["figure_13_2()"]
    
    Figure1 --> Trial["trial(num_episodes, agent_generator)"]
    Figure2 --> Trial
    
    Trial --> CreateAgent["agent = agent_generator()"]
    Trial --> RunEpisodes["Run episodes"]
    RunEpisodes --> Action["agent.choose_action()"]
    Action --> Step["env.step()"]
    Step --> Terminal{"episode_end?"}
    Terminal -- "No" --> Action
    Terminal -- "Yes" --> Update["agent.episode_end()"]
```

The experimental workflow consists of:

1. **Environment Setup**: Create a `ShortCorridor` instance.

2. **Agent Configuration**: Initialize a `ReinforceAgent` or `ReinforceBaselineAgent` with specific hyperparameters.

3. **Episode Generation**: Run multiple episodes, collecting rewards.

4. **Performance Evaluation**: Average results across multiple trials to evaluate algorithm performance.

The code includes three main experiments:

1. **Example 13.1** (`example_13_1()`): Shows the relationship between policy and state value.
2. **Figure 13.1** (`figure_13_1()`): Compares different learning rates for REINFORCE.
3. **Figure 13.2** (`figure_13_2()`): Compares REINFORCE with and without baseline.

Sources: [chapter13/short_corridor.py:164-268]()

## Results and Interpretation

The experiments demonstrate several important aspects of the REINFORCE algorithm:

### Learning Rate Sensitivity

Figure 13.1 shows the effect of different learning rates:

- α = 2e-4: Achieves good performance (optimal rate)
- α = 2e-5: Too slow, inadequate learning
- α = 2e-3: Too fast, causes instability

### Baseline Effectiveness

Figure 13.2 compares REINFORCE with and without baseline:

- **Without Baseline**: Higher variance in updates, slower learning
- **With Baseline**: Reduced variance, faster and more stable learning

The baseline implementation achieves better performance by reducing the variance of gradient estimates while preserving the expected gradient direction.

Sources: [chapter13/short_corridor.py:215-268](), [images/figure_13_1.png](), [images/figure_13_2.png]()

## Implementation Details

The most critical part of the implementation is the policy update in the `episode_end()` method:

For basic REINFORCE:
```python
def episode_end(self, last_reward):
    self.rewards.append(last_reward)
    
    # Calculate returns
    G = np.zeros(len(self.rewards))
    G[-1] = self.rewards[-1]
    
    for i in range(2, len(G) + 1):
        G[-i] = self.gamma * G[-i + 1] + self.rewards[-i]
    
    gamma_pow = 1
    
    # Update policy parameters
    for i in range(len(G)):
        j = 1 if self.actions[i] else 0
        pmf = self.get_pi()
        grad_ln_pi = self.x[:, j] - np.dot(self.x, pmf)
        update = self.alpha * gamma_pow * G[i] * grad_ln_pi
        
        self.theta += update
        gamma_pow *= self.gamma
```

For REINFORCE with baseline, the key addition is:
```python
# Update baseline
self.w += self.alpha_w * gamma_pow * (G[i] - self.w)

# Use baseline in policy update
update = self.alpha * gamma_pow * (G[i] - self.w) * grad_ln_pi
```

These implementations faithfully reproduce the REINFORCE algorithm as presented in the Sutton & Barto textbook, applying it to the Short Corridor environment to demonstrate policy gradient methods.

Sources: [chapter13/short_corridor.py:108-127](), [chapter13/short_corridor.py:148-159]()

---

# Page: Baseline Functions

# Baseline Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter13/short_corridor.py](chapter13/short_corridor.py)
- [images/figure_12_10.png](images/figure_12_10.png)
- [images/figure_12_11.png](images/figure_12_11.png)
- [images/figure_13_1.png](images/figure_13_1.png)
- [images/figure_13_2.png](images/figure_13_2.png)

</details>



This page explains how baseline functions are implemented in the repository to reduce variance in policy gradient methods. Baseline functions are a key enhancement to algorithms like REINFORCE that help improve learning stability and efficiency. For information about the basic REINFORCE algorithm without baseline, see [REINFORCE Algorithm](#6.1).

## What are Baseline Functions?

In policy gradient methods like REINFORCE, high variance in gradient estimates can slow down learning or cause instability. Baseline functions address this issue by subtracting an estimate of expected returns from the actual returns, reducing variance without introducing bias.

A good baseline function should correlate with returns - a common choice is to use an estimate of the state value function.

Sources: [chapter13/short_corridor.py:132-162]()

## Implementation in the Codebase

The codebase implements baseline functions in the context of the REINFORCE algorithm via the `ReinforceBaselineAgent` class, which extends the standard `ReinforceAgent`.

### Architecture Overview

The following diagram illustrates the relationship between the standard REINFORCE implementation and the baseline-enhanced version:

```mermaid
graph TD
    subgraph "Policy Gradient Agents"
        A["ReinforceAgent"] -- "extends" --> B["ReinforceBaselineAgent"]
    end

    A -- "uses" --> C["Vanilla REINFORCE update rule"]
    B -- "uses" --> D["Baseline-adjusted update rule"]

    C["update = alpha * gamma_pow * G[i] * grad_ln_pi"]
    D["update = alpha * gamma_pow * (G[i] - w) * grad_ln_pi"]

    B -- "maintains" --> E["w (baseline estimate)"]
    E -- "updated via" --> F["w += alpha_w * gamma_pow * (G[i] - w)"]
```

Sources: [chapter13/short_corridor.py:64-131](), [chapter13/short_corridor.py:132-162]()

### `ReinforceBaselineAgent` Class

The `ReinforceBaselineAgent` class extends `ReinforceAgent` and adds a baseline function:

```mermaid
classDiagram
    ReinforceAgent <|-- ReinforceBaselineAgent
    
    class ReinforceAgent {
        +theta: array
        +alpha: float
        +gamma: float
        +x: array
        +rewards: list
        +actions: list
        +get_pi()
        +get_p_right()
        +choose_action(reward)
        +episode_end(last_reward)
    }
    
    class ReinforceBaselineAgent {
        +alpha_w: float
        +w: float
        +episode_end(last_reward)
    }
```

The key difference is in the initialization and the `episode_end` method:

1. **Initialization**: `ReinforceBaselineAgent` adds an `alpha_w` learning rate parameter and initializes the baseline value `w` to zero:
   ```python
   def __init__(self, alpha, gamma, alpha_w):
       super(ReinforceBaselineAgent, self).__init__(alpha, gamma)
       self.alpha_w = alpha_w
       self.w = 0
   ```

2. **Update Rule**: While the standard REINFORCE simply uses the return `G[i]` to scale the policy gradient, the baseline version subtracts the baseline estimate `self.w` from the return:
   ```python
   # Standard REINFORCE update
   update = self.alpha * gamma_pow * G[i] * grad_ln_pi
   
   # REINFORCE with baseline update
   update = self.alpha * gamma_pow * (G[i] - self.w) * grad_ln_pi
   ```

3. **Baseline Update**: The baseline itself is updated using a simple moving average rule:
   ```python
   self.w += self.alpha_w * gamma_pow * (G[i] - self.w)
   ```

Sources: [chapter13/short_corridor.py:132-162]()

## Experimental Results

The codebase evaluates the effectiveness of baseline functions in the Short Corridor environment.

### Short Corridor Environment

The Short Corridor is a simple environment with 4 states, where the agent encounters unexpected state transitions:

```mermaid
graph LR
    S0["State 0"] -- "right→" --> S1["State 1"]
    S0 -- "left→" --> S0
    S1 -- "right→" --> S0
    S1 -- "left→" --> S2["State 2"]
    S2 -- "right→" --> S3["Terminal State"]
    S2 -- "left→" --> S1
```

This environment is challenging because in the second state, actions have the opposite effect to what's expected (going right moves the agent left).

Sources: [chapter13/short_corridor.py:26-58]()

### Performance Comparison

The function `figure_13_2()` runs experiments comparing REINFORCE with and without baseline. The implementation uses:

1. 100 independent trials
2. 1000 episodes per trial
3. Alpha = 2e-4 for standard REINFORCE
4. Alpha = 2e-4 * 10 for REINFORCE with baseline
5. Alpha_w = 2e-4 * 100 for the baseline update

The experiment configuration code shows how the agents are created:

```python
agent_generators = [lambda : ReinforceAgent(alpha=alpha, gamma=gamma),
                    lambda : ReinforceBaselineAgent(alpha=alpha*10, gamma=gamma, alpha_w=alpha*100)]
```

The resulting performance graph (figure_13_2.png) demonstrates that REINFORCE with baseline converges faster and achieves better performance than the standard REINFORCE algorithm.

Sources: [chapter13/short_corridor.py:243-268]()

## Implementation Details

### Gradient Calculation

In both implementations, the gradient of the log-probability of taking the selected action is calculated as:

```python
grad_ln_pi = self.x[:, j] - np.dot(self.x, pmf)
```

where:
- `x` is a feature vector
- `j` is the index of the selected action (0 for left, 1 for right)
- `pmf` is the probability mass function over actions

This gradient is then used to update the policy parameters `theta`.

Sources: [chapter13/short_corridor.py:119-127](), [chapter13/short_corridor.py:153-158]()

### Return Calculation

Both implementations compute the returns `G` using the same method - a backwards accumulation of rewards with discounting:

```python
G = np.zeros(len(self.rewards))
G[-1] = self.rewards[-1]

for i in range(2, len(G) + 1):
    G[-i] = self.gamma * G[-i + 1] + self.rewards[-i]
```

This provides the returns used in the policy update rules.

Sources: [chapter13/short_corridor.py:112-116](), [chapter13/short_corridor.py:142-146]()

## Key Takeaways

1. **Variance Reduction**: Baseline functions reduce variance in policy gradient estimates without introducing bias.

2. **Implementation Simplicity**: Adding a baseline requires minimal code changes to the standard REINFORCE algorithm.

3. **Performance Improvement**: The empirical results show that adding a baseline significantly improves learning speed and stability.

4. **Parameterization**: The baseline is typically a scalar value (as in this implementation) or a function of state (in more complex implementations).

5. **Learning Rate Adjustment**: When using a baseline, it's often beneficial to use a higher learning rate for the policy parameters, as shown in the implementation where `alpha` is multiplied by 10 for the baseline version.

Sources: [chapter13/short_corridor.py:132-162](), [chapter13/short_corridor.py:243-268]()

---

# Page: Games and Simple Environments

# Games and Simple Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter01/tic_tac_toe.py](chapter01/tic_tac_toe.py)
- [chapter02/ten_armed_testbed.py](chapter02/ten_armed_testbed.py)
- [chapter03/grid_world.py](chapter03/grid_world.py)

</details>



This document provides technical details on the various game environments and testbeds implemented in the reinforcement learning codebase. These environments serve as foundational examples for testing and illustrating different reinforcement learning algorithms. For information on specific algorithms that use these environments, see [Tabular Solution Methods](#3) and [Multi-armed Bandits](#2).

## Overview of Implemented Environments

The codebase implements several classic reinforcement learning environments, each designed to demonstrate specific concepts and algorithms:

```mermaid
graph TD
    subgraph "Games and Simple Environments"
        TicTacToe["Tic-Tac-Toe\n(Chapter 1)"]
        Bandit["Multi-armed Bandit\n(Chapter 2)"]
        GridWorld["Grid World\n(Chapter 3)"]
    end
    
    TicTacToe --> |"demonstrates"| TD["TD Learning\nwith Value Function"]
    Bandit --> |"demonstrates"| ActionSelection["Action Selection\nStrategies"]
    GridWorld --> |"demonstrates"| DP["Dynamic Programming\nMethods"]
    
    subgraph "Key Components"
        TD --> ValueEstimation["Value Estimation"]
        ActionSelection --> Exploration["Exploration vs Exploitation"]
        DP --> PolicyEvaluation["Policy Evaluation"]
        DP --> ValueIteration["Value Iteration"]
    end
```

Sources: [chapter01/tic_tac_toe.py](), [chapter02/ten_armed_testbed.py](), [chapter03/grid_world.py]()

## Tic-Tac-Toe Implementation

The Tic-Tac-Toe environment implements a complete game that serves as an introduction to reinforcement learning concepts. It allows training an RL agent that learns through self-play and can compete against human players.

### Game Structure

```mermaid
classDiagram
    class State {
        +data: np.array
        +winner: int
        +hash_val: int
        +end: bool
        +hash()
        +is_end()
        +next_state(i, j, symbol)
        +print_state()
    }
    
    class Judger {
        +p1: Player
        +p2: Player
        +current_player: Player
        +current_state: State
        +reset()
        +alternate()
        +play(print_state)
    }
    
    class Player {
        +estimations: dict
        +step_size: float
        +epsilon: float
        +states: list
        +greedy: list
        +symbol: int
        +reset()
        +set_state(state)
        +set_symbol(symbol)
        +backup()
        +act()
    }
    
    class HumanPlayer {
        +symbol: int
        +keys: list
        +state: State
        +reset()
        +set_state(state)
        +set_symbol(symbol)
        +act()
    }
    
    Judger --> "2" Player: manages
    Judger --> State: uses
    Player --> State: uses
    HumanPlayer --> State: uses
```

Sources: [chapter01/tic_tac_toe.py:19-284]()

### State Representation

The `State` class represents the game board as a 3×3 numpy array where:
- `1` represents player 1's moves
- `-1` represents player 2's moves
- `0` represents empty positions

The class provides methods to:
- Generate a unique hash value for each state to enable efficient lookup
- Check if the game has ended (win, loss, or tie)
- Generate the next state after an action
- Display the current state

Sources: [chapter01/tic_tac_toe.py:19-102]()

### AI Player Implementation

The `Player` class implements a reinforcement learning agent that:
1. Maintains value estimates for all possible game states
2. Uses a temporal-difference (TD) learning approach to update these estimates
3. Employs an epsilon-greedy strategy for balancing exploration and exploitation

```python
# Update value estimation (TD learning)
def backup(self):
    states = [state.hash() for state in self.states]
    for i in reversed(range(len(states) - 1)):
        state = states[i]
        td_error = self.greedy[i] * (
            self.estimations[states[i + 1]] - self.estimations[state]
        )
        self.estimations[state] += self.step_size * td_error
```

The value update uses a simplified TD(0) method, where the current state's value is updated based on the difference between its current estimate and the estimate of the next state.

Sources: [chapter01/tic_tac_toe.py:176-247]()

### Training and Evaluation

The implementation includes functions for:
- Training two AI agents against each other (`train`)
- Evaluating trained policies by having agents compete (`compete`)
- Allowing a human to play against a trained agent (`play`)

The training process involves repeatedly playing games and updating the agents' value estimates through TD learning. The trained policy can be saved and loaded for later use.

Sources: [chapter01/tic_tac_toe.py:287-346]()

## Grid World Environment

The Grid World environment is a simple 5×5 grid with special state transitions that demonstrate key dynamic programming concepts.

### Environment Structure

```mermaid
graph TD
    subgraph "Grid World Structure"
        Grid["5×5 Grid"]
        A["State A (0,1)"]
        APrime["State A' (4,1)"]
        B["State B (0,3)"]
        BPrime["State B' (2,3)"]
        Actions["Actions:\nleft, up, right, down"]
    end
    
    A -->|"Transition\nReward: +10"| APrime
    B -->|"Transition\nReward: +5"| BPrime
    Grid --> A
    Grid --> B
    Grid --> APrime
    Grid --> BPrime
    Grid --> Actions
```

Sources: [chapter03/grid_world.py:16-28]()

### State Transitions and Rewards

The environment defines the following special transitions:
- State A (0,1) → State A' (4,1) with reward +10
- State B (0,3) → State B' (2,3) with reward +5

For regular states:
- If an action would take the agent off the grid, the state remains unchanged and a reward of -1 is received
- Otherwise, the agent moves to the next state with reward 0

These dynamics are implemented in the `step` function:

```python
def step(state, action):
    if state == A_POS:
        return A_PRIME_POS, 10
    if state == B_POS:
        return B_PRIME_POS, 5

    next_state = (np.array(state) + action).tolist()
    x, y = next_state
    if x < 0 or x >= WORLD_SIZE or y < 0 or y >= WORLD_SIZE:
        reward = -1.0
        next_state = state
    else:
        reward = 0
    return next_state, reward
```

Sources: [chapter03/grid_world.py:34-47]()

### Visualization and Algorithms

The Grid World implementation includes functions to visualize:
- Value functions across the grid (`draw_image`)
- Policies that indicate the best action in each state (`draw_policy`)

The environment is used to demonstrate:
- Policy evaluation (Figure 3.2)
- Policy evaluation using linear system solution
- Value iteration (Figure 3.5)

Sources: [chapter03/grid_world.py:50-189]()

## Multi-armed Bandit

The Multi-armed Bandit implementation provides a testbed for evaluating different action selection strategies.

### Bandit Class Structure

```mermaid
classDiagram
    class Bandit {
        +k: int
        +step_size: float
        +sample_averages: bool
        +indices: np.array
        +time: int
        +UCB_param: float
        +gradient: bool
        +gradient_baseline: bool
        +average_reward: float
        +true_reward: float
        +epsilon: float
        +initial: float
        +q_true: np.array
        +q_estimation: np.array
        +action_count: np.array
        +best_action: int
        +reset()
        +act()
        +step(action)
    }
```

Sources: [chapter02/ten_armed_testbed.py:19-98]()

### Action Selection Strategies

The implementation supports several action selection strategies:

1. **Epsilon-Greedy**: Selects the highest-valued action with probability (1-ε) and a random action with probability ε

```python
if np.random.rand() < self.epsilon:
    return np.random.choice(self.indices)
```

2. **Upper Confidence Bound (UCB)**: Selects actions that maximize both value estimates and uncertainty

```python
UCB_estimation = self.q_estimation + \
    self.UCB_param * np.sqrt(np.log(self.time + 1) / (self.action_count + 1e-5))
```

3. **Gradient Bandit**: Uses a softmax policy to select actions based on preference values

```python
exp_est = np.exp(self.q_estimation)
self.action_prob = exp_est / np.sum(exp_est)
return np.random.choice(self.indices, p=self.action_prob)
```

Sources: [chapter02/ten_armed_testbed.py:58-74]()

### Simulation and Analysis

The `simulate` function runs experiments to compare different algorithms:

```python
def simulate(runs, time, bandits):
    rewards = np.zeros((len(bandits), runs, time))
    best_action_counts = np.zeros(rewards.shape)
    for i, bandit in enumerate(bandits):
        for r in trange(runs):
            bandit.reset()
            for t in range(time):
                action = bandit.act()
                reward = bandit.step(action)
                rewards[i, r, t] = reward
                if action == bandit.best_action:
                    best_action_counts[i, r, t] = 1
    mean_best_action_counts = best_action_counts.mean(axis=1)
    mean_rewards = rewards.mean(axis=1)
    return mean_best_action_counts, mean_rewards
```

This function tracks:
- Average rewards over time
- Percentage of optimal action selections

The implementation includes functions to recreate all the figures from Chapter 2 of the textbook, comparing different parameter settings and algorithms.

Sources: [chapter02/ten_armed_testbed.py:101-115](), [chapter02/ten_armed_testbed.py:118-236]()

## Environment Selection Guide

The following table summarizes which environment is appropriate for demonstrating different reinforcement learning concepts:

| Environment | Best For Demonstrating | Key Characteristics |
|-------------|------------------------|---------------------|
| Tic-Tac-Toe | - TD Learning<br>- Self-play<br>- Value function approximation | - Perfect information game<br>- Deterministic transitions<br>- Sparse rewards |
| Grid World | - Dynamic Programming<br>- Policy Evaluation<br>- Value Iteration | - Deterministic environment<br>- Special state transitions<br>- Both immediate and delayed rewards |
| Multi-armed Bandit | - Exploration vs. Exploitation<br>- Action selection methods<br>- Online learning | - No state transitions<br>- Stationary/non-stationary rewards<br>- Single-step decision making |

Sources: [chapter01/tic_tac_toe.py](), [chapter02/ten_armed_testbed.py](), [chapter03/grid_world.py]()

## Relationship Between Environments and Algorithms

```mermaid
flowchart TD
    subgraph "Environments"
        TicTacToe["Tic-Tac-Toe\n(chapter01/tic_tac_toe.py)"]
        Bandit["Multi-armed Bandit\n(chapter02/ten_armed_testbed.py)"]
        GridWorld["Grid World\n(chapter03/grid_world.py)"]
    end
    
    subgraph "Algorithms"
        TD["TD Learning"]
        EpsGreedy["Epsilon-Greedy"]
        UCB["Upper Confidence Bound"]
        GradientBandit["Gradient Bandit"]
        PolicyEval["Policy Evaluation"]
        ValueIter["Value Iteration"]
    end
    
    TicTacToe --> TD
    Bandit --> EpsGreedy
    Bandit --> UCB
    Bandit --> GradientBandit
    GridWorld --> PolicyEval
    GridWorld --> ValueIter
```

Sources: [chapter01/tic_tac_toe.py](), [chapter02/ten_armed_testbed.py](), [chapter03/grid_world.py]()

These environments form the foundation for testing and illustrating various reinforcement learning algorithms throughout the codebase, with increasing complexity as the chapters progress.

---

# Page: Tic-Tac-Toe

# Tic-Tac-Toe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter01/tic_tac_toe.py](chapter01/tic_tac_toe.py)
- [chapter02/ten_armed_testbed.py](chapter02/ten_armed_testbed.py)
- [chapter03/grid_world.py](chapter03/grid_world.py)

</details>



This document describes the Tic-Tac-Toe implementation in the repository, which serves as an introductory example of reinforcement learning. This implementation demonstrates how to create a self-improving agent that learns to play Tic-Tac-Toe through experience, without being explicitly programmed with a strategy.

## System Overview

The Tic-Tac-Toe implementation is a practical example from Chapter 1 of Sutton and Barto's "Reinforcement Learning: An Introduction." It demonstrates fundamental reinforcement learning concepts including state value estimation, temporal difference learning, and exploration-exploitation trade-offs. The system allows for training AI agents, competition between trained agents, and human play against trained AI.

```mermaid
graph TD
    subgraph "Tic-Tac-Toe System"
        State["State"]
        Player["Player (AI)"]
        HumanPlayer["HumanPlayer"]
        Judger["Judger"]
        AllStates["all_states Dictionary"]
        
        State -- "hash()" --> AllStates
        AllStates -- "provides" --> Player
        AllStates -- "provides" --> Judger
        
        Player -- "gets/updates state" --> State
        HumanPlayer -- "gets state" --> State
        
        Judger -- "manages game between" --> Player
        Judger -- "manages game between" --> HumanPlayer
        
        Player -- "updates" --> ValueEstimations["State Value Estimations"]
        Player -- "uses" --> TDLearning["TD Learning"]
        Player -- "implements" --> EpsilonGreedy["ε-greedy Policy"]
    end
```

Sources: [chapter01/tic_tac_toe.py:19-346]()

## State Representation

The game state is represented by a 3×3 matrix where:
- `1` represents the first player's move
- `-1` represents the second player's move
- `0` represents an empty position

Each unique board configuration is hashed to a single value, allowing for efficient state lookups and value storage.

```mermaid
graph LR
    subgraph "State Representation"
        BoardMatrix["3×3 Board Matrix"] -- "hash()" --> HashValue["Unique Hash Value"]
        HashValue -- "maps to" --> StateValue["State Value Estimation"]
        BoardMatrix -- "checks" --> GameEnd["Game End Condition"]
        GameEnd -- "determines" --> Winner["Winner (1, -1, or 0 for tie)"]
    end
```

Sources: [chapter01/tic_tac_toe.py:19-103]()

## Key Components

### State Class

The `State` class represents the game board and provides methods to:
- Track the current board configuration in a 3×3 matrix
- Determine if the game has ended and who the winner is
- Generate unique hash values for each board state
- Create new states after a move
- Display the current board

```
State
├── data: 3×3 numpy array (board representation)
├── winner: 1, -1, 0 (tie), or None
├── hash_val: Unique identifier for the state
├── end: Boolean indicating if game has ended
├── hash(): Generate unique hash for the state
├── is_end(): Check if game has ended
├── next_state(i, j, symbol): Return new state after move
└── print_state(): Display the board
```

Sources: [chapter01/tic_tac_toe.py:19-103]()

### Player Class

The `Player` class implements the reinforcement learning agent that learns to play Tic-Tac-Toe through experience. Key features include:

- State value estimation dictionary
- Temporal difference learning via the `backup()` method
- Epsilon-greedy action selection
- Policy saving and loading capabilities

The player learns by updating its value estimations based on the temporal difference between consecutive states:

```
For each state in reverse order:
    TD Error = Value(next_state) - Value(current_state)
    Value(current_state) += step_size * TD Error
```

The player's action selection balances exploration and exploitation:
- With probability `epsilon`: Random action (exploration)
- Otherwise: Choose action with highest estimated value (exploitation)

Sources: [chapter01/tic_tac_toe.py:176-256]()

### Judger Class

The `Judger` class manages the game between two players by:
- Tracking the current game state
- Alternating turns between players
- Getting actions from the current player
- Updating the game state
- Determining when the game ends and who the winner is

```mermaid
sequenceDiagram
    participant Judger
    participant Player1
    participant Player2
    participant State
    
    Judger->>State: Create initial state
    Judger->>Player1: Set state
    Judger->>Player2: Set state
    
    loop Until game ends
        Judger->>Player1: Your turn
        Player1->>Judger: Action (i, j, symbol)
        Judger->>State: Apply action
        Judger->>Player1: Update state
        Judger->>Player2: Update state
        Judger->>State: Check if game ends
        
        alt Game continues
            Judger->>Player2: Your turn
            Player2->>Judger: Action (i, j, symbol)
            Judger->>State: Apply action
            Judger->>Player1: Update state
            Judger->>Player2: Update state
            Judger->>State: Check if game ends
        end
    end
    
    Judger->>Judger: Return winner
```

Sources: [chapter01/tic_tac_toe.py:131-173]()

### HumanPlayer Class

The `HumanPlayer` class provides an interface for human players to interact with the game:
- Maps keyboard inputs to board positions
- Handles human action input
- Maintains the current game state

The keyboard mapping is:
```
| q | w | e |
| a | s | d |
| z | x | c |
```

Sources: [chapter01/tic_tac_toe.py:259-284]()

## All Possible States Generation

The system pre-computes all possible game states to make lookups efficient:

```mermaid
graph TD
    subgraph "State Space Generation"
        InitialState["Empty Board"] -- "recursive exploration" --> AllStates["all_states Dictionary"]
        AllStates -- "key: hash_value" --> StateTuple["(state, is_end)"]
    end
```

The state space is generated recursively:
1. Start with an empty board
2. For each empty position, place a symbol and create a new state
3. Continue recursively with the opposite player's symbol
4. Store each unique state in the `all_states` dictionary

Sources: [chapter01/tic_tac_toe.py:105-128]()

## Learning Algorithm

The system uses temporal difference (TD) learning to improve the player's strategy:

```mermaid
graph LR
    subgraph "TD Learning Process"
        State1["State t"] -- "action" --> State2["State t+1"]
        State2 -- "value" --> Vt1["V(t+1)"]
        State1 -- "value" --> Vt["V(t)"]
        Vt1 -- "compare" --> TDError["TD Error = V(t+1) - V(t)"]
        TDError -- "update" --> NewVt["V(t) += step_size * TD Error"]
    end
```

Value initialization:
- Win states: 1.0
- Lose states: 0.0
- Tie states: 0.5
- Non-terminal states: 0.5 (initially)

Sources: [chapter01/tic_tac_toe.py:211-219]()

## Training Process

The system trains through self-play between two `Player` instances:

```mermaid
flowchart TD
    subgraph "Training Process"
        Train["train()"] --> Init["Initialize two players"]
        Init --> Play["Play game"]
        Play --> Winner["Determine winner"]
        Winner --> Backup["Update value estimates\nvia TD learning"]
        Backup --> Reset["Reset for next game"]
        Reset --> EpochCheck["Check if epochs complete"]
        EpochCheck --> |"No"| Play
        EpochCheck --> |"Yes"| SavePolicy["Save trained policies"]
    end
```

The training function:
1. Creates two `Player` instances with exploration rate `epsilon`
2. Has them play against each other for a specified number of epochs
3. After each game, both players update their value estimates using TD learning
4. Periodically reports win rates
5. Saves the learned policies to disk

Sources: [chapter01/tic_tac_toe.py:287-306]()

## Evaluation and Play

After training, the system provides functions to:

1. `compete()`: Evaluate trained agents against each other
2. `play()`: Allow a human to play against a trained agent

```mermaid
sequenceDiagram
    participant Human
    participant AI as "AI Player"
    participant Game as "Judger"
    
    Human->>Game: Start game
    Game->>AI: Load policy
    
    loop Until game ends
        Game->>Human: Display board
        Human->>Game: Select position
        Game->>Game: Update state
        Game->>AI: Your turn
        AI->>Game: Select best move
        Game->>Game: Update state
        Game->>Game: Check if game ends
    end
    
    Game->>Human: Announce result
```

Sources: [chapter01/tic_tac_toe.py:308-346]()

## Usage Example

To use the system:

1. Train the agents (this may take some time):
   ```python
   train(int(1e5))  # Train for 100,000 episodes
   ```

2. Evaluate the trained agents:
   ```python
   compete(int(1e3))  # Have agents compete in 1,000 games
   ```

3. Play against the trained agent:
   ```python
   play()  # Start human vs. AI game
   ```

The training process progressively improves the agent's policy. Since Tic-Tac-Toe is a solved game with optimal play leading to a draw, a well-trained agent should never lose and will win whenever its opponent makes a mistake.

Sources: [chapter01/tic_tac_toe.py:344-346]()

## Summary

The Tic-Tac-Toe implementation demonstrates fundamental reinforcement learning concepts in a simple, understandable domain. Key aspects include:

1. State representation and evaluation
2. Temporal difference learning for policy improvement
3. Exploration-exploitation balance through epsilon-greedy strategy
4. Self-play for training
5. Policy persistence through saving/loading

This serves as an introductory example before moving on to more complex reinforcement learning algorithms and environments in the repository.

---

# Page: GridWorld

# GridWorld

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter01/tic_tac_toe.py](chapter01/tic_tac_toe.py)
- [chapter02/ten_armed_testbed.py](chapter02/ten_armed_testbed.py)
- [chapter03/grid_world.py](chapter03/grid_world.py)

</details>



GridWorld is a classic reinforcement learning environment implemented in this codebase to demonstrate dynamic programming algorithms such as policy evaluation and value iteration. This document explains the implementation and usage of the GridWorld environment in chapter 3 of the Sutton and Barto textbook.

For information about other grid-based environments like the Tic-Tac-Toe game, see [Tic-Tac-Toe](#7.1).

## Environment Overview

The GridWorld implementation is a 5×5 grid with special states that demonstrate state transitions, rewards, and value computations. This environment serves as a testbed for fundamental dynamic programming algorithms in reinforcement learning.

```mermaid
graph TD
    subgraph "GridWorld Environment"
        Grid["5x5 Grid"]
        A["State A (0,1)"]
        APrime["State A' (4,1)"]
        B["State B (0,3)"]
        BPrime["State B' (2,3)"]
        Actions["Actions: ←, ↑, →, ↓"]
        Trans["Transition Function step()"]
        Rewards["Rewards: \n- A to A': +10\n- B to B': +5\n- Invalid move: -1\n- Other: 0"]
    end

    A -->|"Transition regardless of action"| APrime
    B -->|"Transition regardless of action"| BPrime
    Grid --> A
    Grid --> B
    Grid --> Actions
    Actions --> Trans
    Trans --> Rewards
```

Sources: [chapter03/grid_world.py:16-47]()

## Environment Structure

### Grid Layout and Special States

The GridWorld is a 5×5 grid with two special state pairs:
- State A at position [0, 1] - When the agent reaches this state, it automatically teleports to A' at [4, 1] and receives a reward of 10
- State B at position [0, 3] - When reached, the agent teleports to B' at [2, 3] and receives a reward of 5

### Actions and Dynamics

The agent can take four possible actions:

| Action | Direction | Vector Representation | Symbol |
|--------|-----------|------------------|--------|
| Left   | ←         | [0, -1]          | ←      |
| Up     | ↑         | [-1, 0]          | ↑      |
| Right  | →         | [0, 1]           | →      |
| Down   | ↓         | [1, 0]           | ↓      |

The transition dynamics are implemented in the `step` function:
- For states A and B, the agent teleports to A' or B' respectively, regardless of the action
- For other states, the agent moves in the direction of the action
- If an action would move the agent outside the grid, the agent stays in place and receives a -1 reward

Sources: [chapter03/grid_world.py:24-47]()

## Code Implementation Details

The GridWorld implementation includes key components that define the environment and support dynamic programming algorithms:

```mermaid
classDiagram
    class "grid_world.py" {
        +WORLD_SIZE = 5
        +A_POS = [0, 1]
        +A_PRIME_POS = [4, 1]
        +B_POS = [0, 3]
        +B_PRIME_POS = [2, 3]
        +DISCOUNT = 0.9
        +ACTIONS
        +ACTIONS_FIGS
        +ACTION_PROB = 0.25
        +step(state, action)
        +draw_image(image)
        +draw_policy(optimal_values)
        +figure_3_2()
        +figure_3_2_linear_system()
        +figure_3_5()
    }
```

The core functions are:

1. `step(state, action)`: Implements the transition dynamics, taking a state and action as input and returning the next state and reward
2. `draw_image(image)`: Visualizes the grid with state values
3. `draw_policy(optimal_values)`: Visualizes the policy showing optimal actions in each state
4. Algorithm implementations:
   - `figure_3_2()`: Implements policy evaluation (iterative)
   - `figure_3_2_linear_system()`: Implements policy evaluation using linear equations
   - `figure_3_5()`: Implements value iteration

Sources: [chapter03/grid_world.py:34-47](), [chapter03/grid_world.py:50-125](), [chapter03/grid_world.py:127-189]()

## Reinforcement Learning Algorithms

The GridWorld environment is used to demonstrate three key dynamic programming algorithms:

### Policy Evaluation

Policy evaluation computes the state values for a given policy. In this implementation, the policy being evaluated is the equiprobable random policy where each action has a 0.25 probability.

The iterative implementation follows the Bellman equation:

```
V(s) = Σ π(a|s) Σ p(s',r|s,a)[r + γV(s')]
```

In code, this is implemented as:

```python
for action in ACTIONS:
    (next_i, next_j), reward = step([i, j], action)
    new_value[i, j] += ACTION_PROB * (reward + DISCOUNT * value[next_i, next_j])
```

Sources: [chapter03/grid_world.py:127-143]()

### Policy Evaluation via Linear System

An alternative implementation uses a system of linear equations. This method directly solves the Bellman equations without iterative updates.

Sources: [chapter03/grid_world.py:145-166]()

### Value Iteration

Value iteration computes the optimal value function and derives the optimal policy. It uses the Bellman optimality equation:

```
V(s) = max_a Σ p(s',r|s,a)[r + γV(s')]
```

In the implementation, this is done by computing the maximum value over all actions:

```python
values = []
for action in ACTIONS:
    (next_i, next_j), reward = step([i, j], action)
    values.append(reward + DISCOUNT * value[next_i, next_j])
new_value[i, j] = np.max(values)
```

Sources: [chapter03/grid_world.py:168-189]()

## Visualization Methods

The GridWorld environment includes two visualization methods:

1. `draw_image`: Renders the grid with state values in a table
2. `draw_policy`: Visualizes the optimal policy by showing the best action(s) for each state

These visualizations help in understanding the value function and policy computed by the algorithms.

```mermaid
flowchart TD
    subgraph "GridWorld Visualization Flow"
        A["Algorithm (policy_evaluation/value_iteration)"]
        B["Compute State Values/Policy"]
        C["draw_image() / draw_policy()"]
        D["Matplotlib Table Visualization"]
        E["Final Image Output"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [chapter03/grid_world.py:50-125]()

## Running GridWorld Examples

The GridWorld examples can be run by executing the `grid_world.py` script. This will generate images illustrating:

1. The state values under the random policy (Figure 3.2)
2. The state values computed using the linear system method
3. The optimal state values and optimal policy (Figure 3.5)

These images are saved in the `images/` directory and correspond to figures in Chapter 3 of the Sutton and Barto textbook.

```mermaid
sequenceDiagram
    participant Main as "Main Function"
    participant PE as "Policy Evaluation"
    participant LS as "Linear System"
    participant VI as "Value Iteration"
    participant Viz as "Visualization"
    
    Main->>PE: Call figure_3_2()
    PE->>PE: Iterate until convergence
    PE->>Viz: Call draw_image()
    Viz->>Main: Save to figure_3_2.png
    
    Main->>LS: Call figure_3_2_linear_system()
    LS->>LS: Solve linear equations
    LS->>Viz: Call draw_image()
    Viz->>Main: Save to figure_3_2_linear_system.png
    
    Main->>VI: Call figure_3_5()
    VI->>VI: Iterate until convergence
    VI->>Viz: Call draw_image()
    Viz->>Main: Save to figure_3_5.png
    VI->>Viz: Call draw_policy()
    Viz->>Main: Save to figure_3_5_policy.png
```

Sources: [chapter03/grid_world.py:191-196]()

## Integration with Other Components

The GridWorld environment demonstrates fundamental RL concepts that are built upon in other parts of the codebase. While it is a standalone example for Chapter 3, the principles and algorithms demonstrated here (such as value iteration and policy evaluation) form the foundation for more complex algorithms in later chapters.

The GridWorld implementation also demonstrates a common pattern in the codebase: creating self-contained environments that can be used to test and visualize reinforcement learning algorithms.

Sources: [chapter03/grid_world.py:1-196]()