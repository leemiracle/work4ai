# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [xvfb](xvfb)

</details>



This page provides a comprehensive introduction to the Practical_RL repository, a structured educational resource on reinforcement learning. For specific details on installation, see [Installation & Environment Setup](#1.1), and for course structure details, see [Course Syllabus & Structure](#1.2).

## Purpose and Scope

The Practical_RL repository is an open course on reinforcement learning designed with a focus on practical implementation. It serves as the foundation for courses taught at HSE and YSDA while remaining accessible to online students (both English and Russian speakers). The repository progresses systematically from fundamental reinforcement learning concepts to advanced state-of-the-art algorithms, emphasizing hands-on implementation and experimentation.

Sources: [README.md:3-4]()

## Educational Philosophy

The course follows three core principles that define its approach to teaching reinforcement learning:

1. **Optimize for the curious** - Providing additional resources and links for students who want to explore topics in greater depth
2. **Practicality first** - Focusing on techniques essential to solving real-world reinforcement learning problems, including practical heuristics
3. **Git-course** - Encouraging community contributions and improvements through pull requests

Sources: [README.md:7-10]()

## Repository Structure

The repository is organized into weekly modules, each covering specific reinforcement learning topics with increasing complexity:

```mermaid
graph TD
    A["Practical_RL Repository"] --> B["week01_intro: Introduction to RL"]
    A --> C["week02_value_based: Value-based Methods"]
    A --> D["week03_model_free: Model-free RL"]
    A --> E["week04_approx_rl: Approximate RL"]
    A --> F["week05_explore: Exploration Techniques"]
    A --> G["week06_policy_based: Policy Gradient Methods"]
    A --> H["week07_seq2seq: RL for Sequence Models"]
    A --> I["week08_pomdp: Partially Observable MDPs"]
    A --> J["week09_policy_II: Advanced Policy Methods"]
    A --> K["week10_planning: Model-based RL & Planning"]
    
    B --> B1["CEM Algorithm Implementation"]
    C --> C1["MDP & Value/Policy Iteration"]
    D --> D1["Q-Learning & SARSA Implementations"]
    E --> E1["DQN & Variants Implementation"]
    F --> F1["UCB & Thompson Sampling"]
    G --> G1["REINFORCE & Actor-Critic"]
    H --> H1["RNN-based RL Models"]
    I --> I1["POMDP Solvers & Deep POMDP Models"]
    J --> J1["TRPO, PPO, DDPG Implementations"]
    K --> K1["Planning Algorithms & MCTS"]
```

Each week typically includes:
- Lecture materials covering theoretical concepts
- Seminar code with practical implementations
- Homework assignments for hands-on practice

Sources: [README.md:30-83]()

## Algorithm Progression

The repository implements a comprehensive set of reinforcement learning algorithms, organized in a progressive learning path:

```mermaid
flowchart TD
    A["MDP Framework"] --> B["Value-Based Methods"]
    A --> C["Policy-Based Methods"]
    
    B --> D["Value Iteration (week02)"]
    B --> E["Q-Learning (week03)"]
    B --> F["Deep Q-Networks (week04)"]
    
    C --> G["Crossentropy Method (week01)"]
    C --> H["Policy Gradient (week06)"]
    
    H --> I["REINFORCE"]
    H --> J["Actor-Critic (A2C)"]
    H --> K["Advanced Policy Methods (week09)"]
    
    K --> L["PPO"]
    K --> M["TRPO"] 
    K --> N["DDPG"]
    
    F --> O["DQN Variants"]
    O --> P["Double DQN"]
    O --> Q["Dueling DQN"]
    O --> R["Prioritized Experience Replay"]
    
    S["Exploration Techniques (week05)"] --> T["Multi-Armed Bandits"]
    S --> U["UCB"]
    S --> V["Thompson Sampling"]
    
    W["Planning (week10)"] --> X["Monte Carlo Tree Search"]
    W --> Y["Model-Based RL"]
```

The progression follows a logical sequence from foundational concepts (MDP, value-based methods) to advanced policy optimization techniques, with exploration strategies and planning methods integrated throughout.

Sources: [README.md:34-79]()

## Implementation Architecture

The repository supports multiple implementation frameworks and provides utilities for various reinforcement learning environments:

```mermaid
graph TD
    A["Neural Network Implementations"] --> B["PyTorch"]
    A --> C["TensorFlow"]
    
    B --> D["DQN Implementations"]
    B --> E["Policy Gradient Methods"]
    B --> F["Recurrent Networks"]
    
    C --> G["Alternative Implementations"]
    
    H["Environment Interfaces"] --> I["OpenAI Gym/Gymnasium"]
    H --> J["Atari Environments"]
    H --> K["Box2D Environments"]
    H --> L["MuJoCo Environments"]
    
    M["Utilities"] --> N["Experience Replay Buffer"]
    M --> O["Environment Wrappers"]
    M --> P["Visualization Tools"]
```

The codebase primarily uses PyTorch for neural network implementations but provides TensorFlow alternatives for some algorithms. It interfaces with various environment types through standardized wrappers.

Sources: [README.md:20-23]()

## Technical Environment

The repository can be used in several environments:

| Environment | Description | Best For |
|-------------|-------------|----------|
| Google Colab | Cloud-based Jupyter notebooks | Quick experimentation, no local setup required |
| Local Installation | Running code on your machine | Full control, better performance |
| Azure Notebooks | Alternative cloud platform | Alternative to Google Colab |

The repository includes utilities like `xvfb` for running graphical environments in headless server configurations, allowing for training agents that require visual input without a display.

Sources: [README.md:20-23](), [xvfb:1-41]()

## Additional Resources

The repository includes supplementary materials to enhance the learning experience:

1. Reading group materials for deeper exploration of RL papers
2. External resources and references to related courses
3. Anonymous feedback mechanisms for course improvement

The project acknowledges contributions from various sources, including Berkeley AI course materials, CS294, and community contributors.

Sources: [README.md:26-27](), [README.md:98-105]()

## Next Steps

To start using the Practical_RL repository:

1. Explore the [Installation & Environment Setup](#1.1) page for detailed setup instructions
2. Review the [Course Syllabus & Structure](#1.2) page to understand the learning progression
3. Begin with Week 1 materials focusing on the introduction and Cross-Entropy Method

Sources: [README.md:16-23]()

---

# Page: Installation & Environment Setup

# Installation & Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/deeplearning.yaml](docker/deeplearning.yaml)
- [docker/run_jupyter.sh](docker/run_jupyter.sh)
- [xvfb](xvfb)

</details>



This document provides comprehensive instructions for setting up the development environment required to work with the Practical_RL repository. It covers several installation options ranging from cloud-based solutions with minimal setup to local installations with full control.

For information about the course structure and syllabus, see [Course Syllabus & Structure](#1.2).

## Installation Options Overview

The Practical_RL repository offers several ways to set up your working environment:

```mermaid
flowchart TD
    subgraph "Installation Options"
        A["Google Colab"] -->|"No setup<br>Limited session time"| E["Working Environment"]
        B["Local Installation"] -->|"Full control<br>More setup time"| E
        C["Docker Container"] -->|"Containerized<br>Consistent environment"| E
        D["Azure Notebooks"] -->|"Alternative<br>cloud option"| E
    end
    
    E --> F["Practical_RL Assignments"]
```

Sources: [README.md:19-23]()

## Option 1: Using Google Colab (Recommended for Beginners)

Google Colab provides a zero-setup environment where you can run Jupyter notebooks directly in your browser.

### Setup Steps:

1. Go to [Google Colab](https://colab.research.google.com/)
2. Click **Open Notebook**
3. Select the **GitHub** tab
4. Enter `yandexdataschool/practical_rl` in the repository field
5. Choose the appropriate branch
6. Select the notebook you want to work with

```mermaid
sequenceDiagram
    participant User
    participant Colab as "Google Colab"
    participant GitHub as "GitHub Repository"
    
    User->>Colab: Visit colab.research.google.com
    User->>Colab: Select "Open" → "GitHub"
    User->>Colab: Enter "yandexdataschool/practical_rl"
    Colab->>GitHub: Request repository contents
    GitHub->>Colab: Return repository structure
    User->>Colab: Select notebook
    Colab->>GitHub: Fetch notebook content
    Colab->>User: Display interactive notebook
```

**Advantages:**
- No installation required
- GPU acceleration available for free
- Work from any device with a browser

**Limitations:**
- Session time limits
- Limited disk space
- May require reinstalling dependencies each session

Sources: [README.md:21]()

## Option 2: Local Installation (Recommended for Full Course)

Installing dependencies directly on your local machine gives you the most control and persistence.

### Requirements:

- Python 3.6+
- pip or conda package manager

### Installation Steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/yandexdataschool/Practical_RL.git
   cd Practical_RL
   ```

2. Install dependencies using conda (recommended):
   
   Create a new conda environment using the provided configuration:
   ```bash
   conda env create -f docker/deeplearning.yaml
   conda activate deeplearning
   ```

3. If you prefer pip, install the key packages:
   ```bash
   pip install tensorflow numpy scipy tqdm matplotlib seaborn 
   pip install gym gym[box2d] gym[atari] scikit-image imageio
   pip install torch torchvision opencv-python
   ```

**Key Dependencies:**

| Category | Libraries |
|----------|-----------|
| Deep Learning | TensorFlow, PyTorch, Keras |
| Reinforcement Learning | Gym, Atari-py |
| Visualization | Matplotlib, Seaborn |
| Utilities | NumPy, SciPy, tqdm, OpenCV |

Sources: [docker/deeplearning.yaml:1-32](), [README.md:22]()

## Option 3: Docker Installation (Recommended for Consistent Environment)

Docker provides a consistent environment regardless of your host system.

### Prerequisites:

- Docker installed on your system
- NVIDIA Container Toolkit (for GPU support)

### Setup Options:

#### A. Using Pre-built Docker Image (Simplest)

```bash
docker run --rm -it -v /path/to/your/repo:/notebooks -p 8888:8888 dmittov/practical_rl:spring2020-cpu
```

For GPU support:
```bash
docker run --rm -it -v /path/to/your/repo:/notebooks -p 8888:8888 --gpus all dmittov/practical_rl:spring2020-cuda-10.2
```

#### B. Using Kitematic (GUI)

1. Install [Kitematic](https://kitematic.com/)
2. Search for "dmittov/practical_rl"
3. Download and launch the container
4. Access Jupyter through the web preview or port settings

#### C. Building Your Own Container

```bash
# Clone the repository
git clone https://github.com/yandexdataschool/Practical_RL.git
cd Practical_RL/docker

# Build for CPU
docker build -t practical_rl --build-arg device=cpu .

# Or build for GPU
docker build -t practical_rl --build-arg device=gpu .

# Run the container
docker run --rm -it -v `pwd`:/notebooks -p 8888:8888 practical_rl
```

### Docker Container Architecture

```mermaid
graph TD
    subgraph "Docker Container"
        A["Ubuntu 18.04 Base"] --> B["Anaconda Python"]
        B --> C["Jupyter Notebook Server"]
        B --> D["deeplearning Environment"]
        
        D --> E["TensorFlow/PyTorch"]
        D --> F["Gym Environments"]
        D --> G["Visualization Tools"]
        
        C --> H["Jupyter Notebook Interface<br>Port 8888"]
    end
    
    subgraph "Host System"
        I["Local Directory"] -->|"Volume Mount"| J["Container /notebooks"]
        K["Browser"] -->|"localhost:8888"| H
    end
```

Sources: [docker/Dockerfile:1-65](), [docker/README.md:1-53](), [docker/run_jupyter.sh:1-2]()

## Option 4: Azure Notebooks (Alternative Cloud Option)

Azure Notebooks provides another cloud-based option for running the notebooks without local setup.

1. Go to [Azure Notebooks](https://notebooks.azure.com/)
2. Create a new project
3. Import from GitHub: `https://github.com/yandexdataschool/Practical_RL`

Sources: [README.md:23]()

## Environment Components

The Practical_RL environment consists of these key components:

### Core Libraries

| Component | Purpose |
|-----------|---------|
| TensorFlow/PyTorch | Deep learning frameworks |
| Gym | Reinforcement learning environments |
| Atari-py | Atari game environments |
| Box2D | Physics simulation environments |
| NumPy/SciPy | Scientific computing |
| Matplotlib/Seaborn | Visualization |

### Environment Architecture

```mermaid
graph TD
    subgraph "Practical_RL Environment"
        A["Python Runtime"] --> B["Deep Learning Frameworks"]
        A --> C["RL Environments"]
        A --> D["Utility Libraries"]
        
        B --> B1["TensorFlow 1.13.1"]
        B --> B2["PyTorch"]
        B --> B3["Keras"]
        
        C --> C1["OpenAI Gym"]
        C1 --> C2["Atari Environments"]
        C1 --> C3["Box2D Environments"]
        C1 --> C4["Classic Control"]
        
        D --> D1["NumPy/SciPy"]
        D --> D2["Visualization<br>matplotlib/seaborn"]
        D --> D3["Image Processing<br>OpenCV/scikit-image"]
    end
```

Sources: [docker/deeplearning.yaml:1-32]()

## Virtual Display Support (for Graphical Environments)

Some reinforcement learning environments require a display for rendering. In headless setups (like cloud servers), you can use Xvfb:

```bash
# Start virtual framebuffer X server
./xvfb start

# Set display for the virtual server
export DISPLAY=:1

# Run your RL script
python your_rl_script.py

# Stop virtual server when done
./xvfb stop
```

The Xvfb script creates a virtual display buffer that RL environments can use for rendering.

Sources: [xvfb:1-42]()

## Troubleshooting

### Common Issues

1. **GPU not detected in Docker**
   - Ensure NVIDIA Container Toolkit is installed
   - Verify NVIDIA drivers are installed and working
   - Use `--gpus all` flag when running the container

2. **Missing dependencies**
   - If using Colab, run the setup cell at the beginning of each notebook
   - For local installation, verify that your conda environment is activated

3. **Environment rendering problems**
   - Use Xvfb for headless systems
   - Set `DISPLAY` environment variable correctly

4. **Jupyter notebook access**
   - When using Docker, look for the token in the console output
   - Access using `http://localhost:8888/?token=<token_value>`

### Getting Help

If you encounter issues not covered here, check the technical issues thread in the repository or submit a new issue on GitHub.

Sources: [README.md:16]()

---

# Page: Course Syllabus & Structure

# Course Syllabus & Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [xvfb](xvfb)
- [youtube_dl_lectures.sh](youtube_dl_lectures.sh)

</details>



This document outlines the weekly structure of the Practical Reinforcement Learning course, detailing the learning objectives, topics covered, and available materials for each module. For information about installation and environment setup, see [Installation & Environment Setup](#1.1).

## Purpose and Educational Philosophy

The Practical Reinforcement Learning course is designed with three key principles, as outlined in the repository's manifesto:

1. **Optimize for the curious** - Providing links to additional materials and resources for those who want to explore topics further
2. **Practicality first** - Focusing on practical implementation of reinforcement learning concepts through hands-on labs
3. **Git-course** - Encouraging community contributions and improvements

The course is taught on-campus at [HSE](https://cs.hse.ru) and [YSDA](https://yandexdataschool.com/) while maintaining accessibility for online students in both English and Russian.

Sources: [README.md:7-10]()

## Course Structure Overview

The Practical RL course is organized into weekly modules, with each module focusing on a specific aspect of reinforcement learning. The course follows a logical progression from fundamental concepts to advanced techniques.

### Weekly Module Structure

```mermaid
graph TD
    W["Weekly Module"] --> L["Lecture"]
    W --> S["Seminar"]
    W --> H["Homework"]
    
    L --> LS["Slides (.pdf)"]
    L --> LV["Video Lectures (.mp4)"]
    
    S --> SN["Jupyter Notebooks (.ipynb)"]
    S --> SC["Code Examples (.py)"]
    
    H --> HT["Tasks (README.md)"]
    H --> HC["Starter Code"]
```

Each weekly module typically includes:
- **Lectures**: Theoretical material with accompanying slides and video references
- **Seminars**: Practical sessions with Jupyter notebooks and code examples
- **Homework**: Assignments to reinforce learning with starter code and clear guidelines

Sources: [README.md:34-82](), [youtube_dl_lectures.sh:1-59]()

## Course Progression and Dependencies

The following diagram illustrates how concepts build upon each other throughout the course:

```mermaid
graph LR
    w1["week01_intro: CrossEntropy"] --> w2["week02_value_based: MDPs"]
    w2 --> w3["week03_model_free: Q-learning"]
    w3 --> w4["week04_recap_deep_learning"]
    w3 --> w5["week04_approx_rl: DQN"]
    w4 --> w5
    w5 --> w6["week05_explore: Exploration"]
    w5 --> w7["week06_policy_based: Policy Gradient"]
    w7 --> w8["week07_seq2seq: RNNs"]
    w7 --> w9["week08_pomdp: Partial Observability"]
    w7 --> w10["week09_policy_II: Advanced Policy"]
    w2 --> w11["week10_planning: Model-based RL"]
```

Sources: [README.md:30-82]()

## Weekly Syllabus Breakdown

The following table provides a detailed breakdown of each week's content:

| Week | Topic | Lecture Content | Seminar Focus | Repository Folder |
|------|-------|----------------|---------------|-------------------|
| 1 | Introduction | RL problems, decision processes, CEM, parameter vs action space search | OpenAI Gym, tabular & deep CEM | `week01_intro/` |
| 2 | Value-based methods | MDPs, value/policy iteration, discounted reward | Value iteration implementation | `week02_value_based/` |
| 3 | Model-free RL | Q-learning, SARSA, on/off-policy, N-step, TD(λ) | Comparing Q-learning, SARSA, Expected SARSA | `week03_model_free/` |
| 4 | Deep Learning Recap | Deep learning fundamentals | Pytorch/Tensorflow intro, CNN image classification | `week04_[recap]_deep_learning/` |
| 5 | Approximate (Deep) RL | Value function approximation, DQN variants, experience replay | DQN with experience replay on CartPole/Atari | `week04_approx_rl/` |
| 6 | Exploration | Contextual bandits, UCB, Thompson sampling, MCTS | Bayesian exploration, UCB for MCTS | `week05_explore/` |
| 7 | Policy Gradient methods | Policy gradient, REINFORCE, actor-critic, GAE | REINFORCE, advantage actor-critic implementation | `week06_policy_based/` |
| 8 | Sequential Models | RNNs, BPTT, vanishing gradients, LSTM, GRU | Character-level RNN language model | `week07_seq2seq/` |
| 9 | POMDP | Partially Observable MDPs, agents with memory, POMCP | Recurrent A3C and DRQN for complex environments | `week08_pomdp/` |
| 10 | Advanced Policy methods | TRPO, PPO, Deterministic policy gradient, DDPG | Approximate TRPO for robot control | `week09_policy_II/` |
| 11 | Planning & Model-based RL | Model-based RL, planning, imitation learning, inverse RL | MCTS for toy tasks | `week10_planning/` |

Sources: [README.md:34-82]()

## Repository Structure

The repository is organized to mirror the course structure, with each weekly module having its own directory containing lecture materials, seminar notebooks, and homework assignments.

```mermaid
graph TD
    repo["Practical_RL Repository"] --> weekFolders["Weekly Module Folders"]
    repo --> scripts["Utility Scripts"]
    repo --> docs["Documentation"]
    
    weekFolders --> w1["week01_intro/"]
    weekFolders --> w2["week02_value_based/"]
    weekFolders --> w3["week03_model_free/"]
    weekFolders --> wRest["...other weeks"]
    
    w1 --> w1L["lect/"]
    w1 --> w1S["seminar_gym/"]
    w1 --> w1H["homework/"]
    w1 --> w1README["README.md"]
    
    scripts --> ytdl["youtube_dl_lectures.sh"]
    scripts --> xvfbScript["xvfb"]
```

Each week's folder contains:
- `lect/`: Lecture materials including slides and references to videos
- `seminar_*/`: Seminar materials including Jupyter notebooks and example code
- `homework/`: Homework assignments with starter code and instructions
- `README.md`: Overview of the week's content and learning objectives

Sources: [README.md:34-82](), [youtube_dl_lectures.sh:1-59]()

## Educational Resources and Formats

### Lecture Materials

Each week includes lecture materials with theoretical explanations of reinforcement learning concepts. Video lectures are referenced and can be downloaded using the provided script.

```bash
# Example of lecture video references
youtube-dl 'https://www.youtube.com/watch?v=2pWv7GOvuf0' --output 'week01_intro/lect/Lecture1_Silver.mp4'
```

Sources: [youtube_dl_lectures.sh:8-10]()

### Running Environment

The course supports multiple environments for running the code:

1. **Google Colab**: Access notebooks directly from GitHub by setting open -> github -> yandexdataschool/practical_rl
2. **Local Installation**: Recommended for best performance, with dependencies documented
3. **Azure Notebooks**: Alternative cloud environment

Sources: [README.md:20-23]()

## Additional Course Resources

The repository includes several additional resources to support learning:

1. **FAQ and Technical Issues**: Available in the repository wiki
2. **Lecture Slides**: Hosted for download
3. **Reading Group**: Supplementary materials for deeper exploration
4. **Anonymous Feedback Form**: For course improvement

Sources: [README.md:16-27]()

## Course Progression Recommendations

For optimal learning, it's recommended to follow the weekly progression as designed, as each week builds upon concepts from previous weeks. The approximate syllabus may have slight variations in topic order or timing based on the specific course offering.

For additional reading and exploration beyond the course content, refer to the "RL reading group" resources and the "yet_another_week" folder which contains topics not fully covered in the main course.

Sources: [README.md:26-82]()

---

# Page: Fundamental RL Concepts

# Fundamental RL Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/crossentropy_method.ipynb](week01_intro/crossentropy_method.ipynb)
- [week02_value_based/mdp.py](week02_value_based/mdp.py)
- [week02_value_based/seminar_vi.ipynb](week02_value_based/seminar_vi.ipynb)
- [week03_model_free/homework.ipynb](week03_model_free/homework.ipynb)
- [week04_[recap]_deep_learning/seminar_pytorch.ipynb](week04_[recap]_deep_learning/seminar_pytorch.ipynb)
- [week07_seq2seq/basic_model_tf.py](week07_seq2seq/basic_model_tf.py)
- [week07_seq2seq/basic_model_torch.py](week07_seq2seq/basic_model_torch.py)
- [week07_seq2seq/voc.py](week07_seq2seq/voc.py)
- [week08_pomdp/atari_util.py](week08_pomdp/atari_util.py)
- [week08_pomdp/env_pool.py](week08_pomdp/env_pool.py)
- [week10_planning/seminar_MCTS.ipynb](week10_planning/seminar_MCTS.ipynb)

</details>



This page provides an overview of core reinforcement learning (RL) concepts implemented in the Practical_RL repository. It covers the mathematical foundations and algorithmic approaches that form the basis of more advanced RL techniques. For information about deep reinforcement learning implementations, see [Deep Q-Networks](#3); for policy gradient methods, see [Policy Gradient Methods](#4); and for exploration techniques, see [Exploration Techniques](#5).

## Reinforcement Learning Framework

Reinforcement learning is a computational approach to learning from interaction with an environment. In this framework, an agent takes actions in an environment, receives observations and rewards, and learns to optimize its behavior to maximize cumulative reward over time.

```mermaid
flowchart LR
    subgraph "Reinforcement Learning Framework"
    A["Agent"] -->|"Action a<sub>t</sub>"|B["Environment"]
    B -->|"State s<sub>t+1</sub>, Reward r<sub>t+1</sub>"|A
    end
```

Sources: [week01_intro/crossentropy_method.ipynb:8-11](), [week03_model_free/homework.ipynb:197-203]()

## Markov Decision Processes (MDPs)

Markov Decision Processes provide the formal mathematical framework for most RL problems. An MDP is defined by:

- A set of states S
- A set of actions A
- Transition probabilities P(s'|s,a)
- Reward function R(s,a,s')
- Discount factor γ ∈ [0,1]

The goal in an MDP is to find a policy π that maximizes the expected cumulative discounted reward.

```mermaid
classDiagram
    class MDP {
        +transition_probs: dict
        +rewards: dict
        +initial_state: state
        +get_all_states()
        +get_possible_actions(state)
        +get_next_states(state, action)
        +get_reward(state, action, next_state)
        +get_transition_prob(state, action, next_state)
        +is_terminal(state)
        +reset()
        +step(action)
    }
    class FrozenLakeEnv {
        +MAPS: dict
        +desc: array
        +slip_chance: float
    }
    
    FrozenLakeEnv --|> MDP
```

Sources: [week02_value_based/seminar_vi.ipynb:7-13](), [week02_value_based/mdp.py:15-138]()

The MDP implementation in the codebase provides methods to:
- Query states and available actions
- Determine transition probabilities
- Calculate rewards
- Check if states are terminal
- Reset the environment
- Take steps in the environment

### Example: Creating an MDP

```python
transition_probs = {
    's0': {
        'a0': {'s0': 0.5, 's2': 0.5},
        'a1': {'s2': 1}
    },
    's1': {
        'a0': {'s0': 0.7, 's1': 0.1, 's2': 0.2},
        'a1': {'s1': 0.95, 's2': 0.05}
    },
    's2': {
        'a0': {'s0': 0.4, 's2': 0.6},
        'a1': {'s0': 0.3, 's1': 0.3, 's2': 0.4}
    }
}
rewards = {
    's1': {'a0': {'s0': +5}},
    's2': {'a1': {'s0': -1}}
}

from mdp import MDP
mdp = MDP(transition_probs, rewards, initial_state='s0')
```

Sources: [week02_value_based/seminar_vi.ipynb:50-70]()

## Value-Based Methods

Value-based methods in RL focus on estimating the value of states or state-action pairs to derive optimal policies.

### Value Iteration

Value Iteration is a dynamic programming algorithm that computes the optimal value function by iteratively applying the Bellman optimality equation:

V(s) = max_a [ ∑_s' P(s'|s,a) * (R(s,a,s') + γ * V(s')) ]

```mermaid
flowchart TD
    A["Initialize V(s)=0 for all states"] --> B["For each state s"]
    B --> C["For each action a from s"]
    C --> D["Calculate Q(s,a) = ∑ P(s'|s,a) * [R(s,a,s') + γ*V(s')]"]
    D --> E["V(s) = max_a Q(s,a)"]
    E --> F["Check if V changed significantly"]
    F -- "Yes" --> B
    F -- "No" --> G["Extract policy π(s) = argmax_a Q(s,a)"]
```

Sources: [week02_value_based/seminar_vi.ipynb:365-402](), [week02_value_based/seminar_vi.ipynb:620-641]()

Value Iteration Implementation:

```python
def value_iteration(mdp, state_values=None, gamma=0.9, num_iter=1000, min_difference=1e-5):
    state_values = state_values or {s: 0 for s in mdp.get_all_states()}
    for i in range(num_iter):
        new_state_values = {
            s: get_new_state_value(mdp, state_values, s, gamma) 
            for s in mdp.get_all_states()
        }
        
        diff = max(abs(new_state_values[s] - state_values[s]) 
                   for s in mdp.get_all_states())
        
        state_values = new_state_values
        if diff < min_difference:
            break
            
    return state_values
```

Sources: [week02_value_based/seminar_vi.ipynb:620-641]()

### Q-Learning

Q-Learning is a model-free algorithm that learns the action-value function Q(s,a) directly from interactions with the environment. It updates Q-values using the formula:

Q(s,a) := (1 - α) * Q(s,a) + α * (r + γ * max_a' Q(s',a'))

```mermaid
flowchart LR
    subgraph "Q-Learning Algorithm"
    A["Observe state s"] --> B["Select action a<br>(ε-greedy)"]
    B --> C["Take action a,<br>observe r, s'"]
    C --> D["Update Q(s,a) using<br>observed reward"]
    D --> A
    end
```

Sources: [week03_model_free/homework.ipynb:197-203](), [week03_model_free/homework.ipynb:219-341]()

Key Q-Learning implementation components:

```python
class QLearningAgent:
    def __init__(self, alpha, epsilon, discount, env):
        self.env = env
        self._qvalues = defaultdict(lambda: defaultdict(lambda: 0))
        self.alpha = alpha  # learning rate
        self.epsilon = epsilon  # exploration rate
        self.discount = discount  # discount factor
    
    def get_value(self, state):
        # V(s) = max_a Q(s,a)
        possible_actions = self.get_legal_actions(state)
        if len(possible_actions) == 0:
            return 0.0
        return max([self.get_qvalue(state, a) for a in possible_actions])
    
    def update(self, state, action, reward, next_state):
        # Q(s,a) := (1-alpha) * Q(s,a) + alpha * (r + gamma * V(s'))
        gamma = self.discount
        learning_rate = self.alpha
        new_q_value = (1-learning_rate) * self.get_qvalue(state, action) + \
                      learning_rate * (reward + gamma * self.get_value(next_state))
        self.set_qvalue(state, action, new_q_value)
```

Sources: [week03_model_free/homework.ipynb:219-294]()

## Policy-Based Methods

Policy-based methods directly optimize the policy without explicitly computing value functions.

### Cross-Entropy Method

The Cross-Entropy Method (CEM) is a simple policy optimization algorithm that:
1. Samples trajectories using the current policy
2. Selects elite trajectories (those with highest rewards)
3. Updates the policy based on actions from elite trajectories

```mermaid
flowchart TD
    A["Initialize policy (random)"] --> B["Generate N episodes<br>using current policy"]
    B --> C["Select elite episodes<br>(top percentile by reward)"]
    C --> D["Update policy based<br>on elite episodes"]
    D --> E["Check convergence"]
    E -- "Not converged" --> B
    E -- "Converged" --> F["Return optimized policy"]
```

Sources: [week01_intro/crossentropy_method.ipynb:217-222](), [week01_intro/crossentropy_method.ipynb:311-332]()

CEM implementation highlights:

```python
# Select elite trajectories
def select_elites(states_batch, actions_batch, rewards_batch, percentile):
    reward_threshold = np.percentile(rewards_batch, percentile)
    elite_indices = [i for i in range(len(rewards_batch)) if rewards_batch[i] >= reward_threshold]
    elite_states = [state for i in elite_indices for state in states_batch[i]]
    elite_actions = [action for i in elite_indices for action in actions_batch[i]]
    return elite_states, elite_actions

# Update policy based on elite trajectories
def get_new_policy(elite_states, elite_actions):
    new_policy = np.zeros([n_states, n_actions])
    
    # Count state-action occurrences
    for state, action in zip(elite_states, elite_actions):
        new_policy[state][action] += 1
    
    # Normalize
    for s in range(n_states):
        if sum(new_policy[s]) == 0:
            new_policy[s] = np.ones(n_actions) / n_actions
        else:
            new_policy[s] /= sum(new_policy[s])
    
    return new_policy
```

Sources: [week01_intro/crossentropy_method.ipynb:228-300](), [week01_intro/crossentropy_method.ipynb:311-369]()

## Monte Carlo Tree Search (MCTS)

Monte Carlo Tree Search is a planning algorithm that builds a search tree incrementally by performing random simulations to estimate state values.

```mermaid
flowchart TD
    A["Root Node (Current State)"] --> B["Selection<br>Choose child based on UCB"]
    B --> C["Expansion<br>Add new nodes to tree"]
    C --> D["Simulation<br>Random rollout to terminal state"]
    D --> E["Backpropagation<br>Update node statistics"]
    E --> B
```

Sources: [week10_planning/seminar_MCTS.ipynb:13-62]()

MCTS consists of four main steps:

1. **Selection**: Starting from the root, select nodes using a tree policy (typically UCB1) until reaching a leaf node.
   ```
   UCB1 = Q(s,a) + C_p * sqrt(2 * log(N) / n_a)
   ```
   where Q(s,a) is the estimated value, N is the parent visit count, n_a is the action visit count, and C_p is an exploration parameter.

2. **Expansion**: Add one or more child nodes to the tree.

3. **Simulation**: Perform a rollout from the expanded node using a default policy until reaching a terminal state.

4. **Backpropagation**: Update the statistics (visit counts and values) for all nodes in the traversed path.

Sources: [week10_planning/seminar_MCTS.ipynb:13-62](), [week10_planning/seminar_MCTS.ipynb:286-415]()

## Relationship Between RL Concepts

The following diagram illustrates the relationship between the fundamental RL concepts covered in this repository:

```mermaid
graph TD
    MDP["Markov Decision Process"] --> VB["Value-Based Methods"]
    MDP --> PB["Policy-Based Methods"]
    MDP --> MB["Model-Based Methods"]
    
    VB --> VI["Value Iteration<br>week02_value_based"]
    VB --> QL["Q-Learning<br>week03_model_free"]
    
    PB --> CEM["Cross-Entropy Method<br>week01_intro"]
    
    MB --> MCTS["Monte Carlo Tree Search<br>week10_planning"]
    
    VI -.-> DQN["Deep Q-Networks<br>week04+"]
    QL -.-> DQN
    CEM -.-> PG["Policy Gradient Methods<br>week04+"]
    
    classDef implemented stroke:#333,stroke-width:2px;
    classDef advanced stroke-dasharray: 5 5;
    
    class MDP,VI,QL,CEM,MCTS implemented;
    class DQN,PG advanced;
```

Sources: [All provided files]()

## Code Implementation Structure

This diagram shows how the fundamental RL concepts are organized in the codebase:

```mermaid
classDiagram
    class MDP {
        +transition_probs: dict
        +rewards: dict
        +get_all_states()
        +get_possible_actions(state)
        +step(action)
    }
    
    class QLearningAgent {
        +_qvalues: defaultdict
        +alpha: float
        +epsilon: float
        +discount: float
        +get_value(state)
        +update(state, action, reward, next_state)
        +get_best_action(state)
        +get_action(state)
    }
    
    class CrossEntropyMethod {
        +policy: numpy.ndarray
        +initialize_policy()
        +generate_session()
        +select_elites()
        +get_new_policy()
    }
    
    class MCTS {
        +root: MCTSNode
        +search(state, n_iters)
        +select_leaf()
        +expand_node(node, state)
        +simulate(state)
        +backpropagate(node, value)
    }
    
    MDP --> QLearningAgent: environment for
    MDP --> CrossEntropyMethod: environment for
    MDP --> MCTS: environment for
```

Sources: [week02_value_based/mdp.py:15-138](), [week03_model_free/homework.ipynb:219-341](), [week01_intro/crossentropy_method.ipynb:228-369](), [week10_planning/seminar_MCTS.ipynb:286-415]()

## Mathematical Foundation

The table below summarizes the key mathematical components of the fundamental RL algorithms:

| Algorithm | Key Equation | Update Rule |
|-----------|-------------|-------------|
| Value Iteration | V(s) = max_a ∑_s' P(s'\|s,a) * (R(s,a,s') + γ * V(s')) | Iteratively apply Bellman optimality equation |
| Q-Learning | Q(s,a) = (1-α) * Q(s,a) + α * (r + γ * max_a' Q(s',a')) | Sample-based temporal difference learning |
| Cross-Entropy Method | π(a\|s) = count(s,a) / ∑_a' count(s,a') | Update based on elite trajectories |
| MCTS (UCB1) | a* = argmax_a (Q(s,a) + C_p * sqrt(2 * log(N) / n_a)) | Tree search with Monte Carlo evaluation |

Sources: [week02_value_based/seminar_vi.ipynb:365-402](), [week03_model_free/homework.ipynb:279-294](), [week01_intro/crossentropy_method.ipynb:311-332](), [week10_planning/seminar_MCTS.ipynb:13-62]()

## Conclusion

These fundamental RL concepts form the building blocks for more advanced reinforcement learning algorithms. The repository implements these concepts in a way that makes them accessible for learning and experimentation, while serving as a foundation for more complex approaches involving function approximation, deep learning, and advanced exploration techniques.

---

# Page: Markov Decision Processes

# Markov Decision Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week02_value_based/mdp.py](week02_value_based/mdp.py)
- [week07_seq2seq/basic_model_tf.py](week07_seq2seq/basic_model_tf.py)
- [week07_seq2seq/basic_model_torch.py](week07_seq2seq/basic_model_torch.py)
- [week07_seq2seq/voc.py](week07_seq2seq/voc.py)
- [week08_pomdp/atari_util.py](week08_pomdp/atari_util.py)
- [week08_pomdp/env_pool.py](week08_pomdp/env_pool.py)

</details>



This document explains the Markov Decision Process (MDP) framework implemented in the Practical_RL repository, which serves as the foundational mathematical model for all reinforcement learning algorithms in the codebase. The MDP implementation provides a structured way to represent sequential decision-making problems where outcomes are partly random and partly under the control of a decision-maker.

## Core MDP Concepts

A Markov Decision Process is formally defined as a 5-tuple (S, A, P, R, γ) where:

- S: Set of possible states
- A: Set of possible actions
- P: State transition probability matrix
- R: Reward function
- γ: Discount factor (not explicitly defined in the base implementation, but used in algorithms)

```mermaid
flowchart LR
    subgraph "MDP Framework"
        S["States (S)"] --> P["Transition Probabilities (P)"]
        A["Actions (A)"] --> P
        P --> S'["Next States (S')"]
        S --> R["Rewards (R)"]
        A --> R
        S' --> R
    end
    Agent --> A
    S --> Agent
    R --> Agent
```

Sources: [week02_value_based/mdp.py:15-137]()

## MDP Class Implementation

The MDP class provides a comprehensive implementation that can represent any discrete MDP and is compatible with the gym environment interface.

```mermaid
classDiagram
    class MDP {
        +transition_probs
        +rewards
        +initial_state
        +current_state
        +n_states
        +__init__(transition_probs, rewards, initial_state, seed)
        +get_all_states()
        +get_possible_actions(state)
        +is_terminal(state)
        +get_next_states(state, action)
        +get_transition_prob(state, action, next_state)
        +get_reward(state, action, next_state)
        +reset()
        +step(action)
        +render()
    }
```

Sources: [week02_value_based/mdp.py:15-110]()

### Key Components

The MDP class is initialized with three main components:

1. **Transition Probabilities**: A nested dictionary structure representing P(s'|s,a) - the probability of transitioning to state s' when taking action a in state s.
2. **Rewards**: A nested dictionary structure representing r(s,a,s') - the reward received when transitioning from state s to s' by taking action a.
3. **Initial State**: The starting state for each episode (optional).

```python
# Example transition probabilities structure
transition_probs = {
    's0': {
        'a0': {'s0': 0.5, 's2': 0.5},
        'a1': {'s2': 1}
    },
    's1': {
        'a0': {'s0': 0.7, 's1': 0.1, 's2': 0.2},
        'a1': {'s1': 0.95, 's2': 0.05}
    },
    's2': {
        'a0': {'s0': 0.4, 's2': 0.6},
        'a1': {'s0': 0.3, 's1': 0.3, 's2': 0.4}
    }
}

# Example rewards structure
rewards = {
    's1': {'a0': {'s0': +5}},
    's2': {'a1': {'s0': -1}}
}
```

Sources: [week02_value_based/mdp.py:32-49]()

### Core Methods

The MDP class provides several essential methods for interacting with the environment:

| Method | Description |
|--------|-------------|
| `get_all_states()` | Returns all possible states in the MDP |
| `get_possible_actions(state)` | Returns all valid actions for a given state |
| `is_terminal(state)` | Checks if a state is terminal (has no available actions) |
| `get_next_states(state, action)` | Returns possible next states and their probabilities |
| `get_reward(state, action, next_state)` | Gets the reward for a state-action-next_state tuple |
| `reset()` | Resets the environment to the initial state |
| `step(action)` | Takes an action in the current state and returns next state, reward, done flag, and info |

Sources: [week02_value_based/mdp.py:59-106]()

### Environment Interaction Flow

```mermaid
sequenceDiagram
    participant Agent
    participant MDP
    
    Agent->>MDP: reset()
    MDP-->>Agent: initial_state
    
    loop Until episode ends
        Agent->>MDP: step(action)
        Note over MDP: Sample next state based on transition probabilities
        Note over MDP: Calculate reward
        Note over MDP: Check if terminal state
        MDP-->>Agent: next_state, reward, is_done, info
    end
```

Sources: [week02_value_based/mdp.py:85-106]()

## FrozenLakeEnv Implementation

The repository includes a classic Frozen Lake environment as an example of an MDP implementation.

```mermaid
graph TD
    subgraph "FrozenLakeEnv Class Structure"
        MDP_Class["MDP Base Class"]
        FrozenLake["FrozenLakeEnv Class"]
        
        MDP_Class --> FrozenLake
        
        Map["Grid Map (e.g. 4x4 or 8x8)"] --> FrozenLake
        States["States (i,j coordinates)"] --> FrozenLake
        Actions["Actions (left, down, right, up)"] --> FrozenLake
        Transitions["Transitions (including slip chance)"] --> FrozenLake
        Rewards["Rewards (1 at goal, 0 elsewhere)"] --> FrozenLake
    end
```

Sources: [week02_value_based/mdp.py:140-249]()

### Environment Description

FrozenLakeEnv models a grid-world where:
- S: Start position (safe)
- F: Frozen surface (safe)
- H: Hole (fall to doom)
- G: Goal (where the frisbee is located)

Example 4x4 grid:
```
SFFF
FHFH
FFFH
HFFG
```

The agent's objective is to navigate from S to G without falling into any holes. The environment is slippery, meaning that when the agent takes an action, there's a chance (defined by `slip_chance`, default 0.2) that the agent will move in a different direction than intended.

Sources: [week02_value_based/mdp.py:142-163]()

### FrozenLakeEnv Construction

When creating a FrozenLakeEnv:

1. The environment parses the grid map (either from a predefined map like "4x4" or a custom description)
2. Identifies all valid states as (row, column) coordinates
3. Defines four actions: "left", "down", "right", "up"
4. Builds the transition probability and reward dictionaries based on the grid structure and slip chance
5. Creates an MDP with these components

The reward structure is simple: 1.0 for reaching the goal (G), and 0 otherwise.

Sources: [week02_value_based/mdp.py:185-244]()

## MDP Visualization

The repository provides functions to visualize MDPs as directed graphs, which is particularly useful for understanding small MDPs.

```mermaid
graph LR
    subgraph "MDP Visualization Functions"
        plot_graph["plot_graph(mdp)"]
        plot_values["plot_graph_with_state_values(mdp, state_values)"]
        plot_strategy["plot_graph_optimal_strategy_and_state_values(mdp, state_values, get_action_value)"]
    end
    
    MDP_Instance["MDP Instance"] --> plot_graph
    MDP_Instance --> plot_values
    MDP_Instance --> plot_strategy
    
    State_Values["State Values Dictionary"] --> plot_values
    State_Values --> plot_strategy
    
    Action_Value_Function["Action-Value Function"] --> plot_strategy
```

Sources: [week02_value_based/mdp.py:252-357]()

### Visualization Components

The visualization functions use the graphviz library to create directed graphs where:
- States are represented as double-circle nodes
- Actions are represented as circle nodes
- Transitions between states through actions are shown as edges
- Probabilities and rewards are displayed on transition edges
- State values can be shown inside state nodes
- Optimal actions can be highlighted with thicker edges

These visualizations help in understanding the structure of the MDP and the results of various RL algorithms applied to it.

Sources: [week02_value_based/mdp.py:252-320]()

## Integration with RL Algorithms

The MDP implementation serves as the foundation for various reinforcement learning algorithms in the repository. The diagram below shows how MDPs are integrated into the broader RL framework:

```mermaid
flowchart TD
    subgraph "Core MDP Framework"
        MDP_Class["MDP Class"]
        FrozenLake["FrozenLakeEnv"]
        MDP_Class --> FrozenLake
    end
    
    subgraph "Value-Based Methods"
        VI["Value Iteration"]
        QL["Q-Learning"]
        VI --> MDP_Class
        QL --> MDP_Class
    end
    
    subgraph "Policy-Based Methods"
        CE["Cross-Entropy Method"]
        PG["Policy Gradient"]
        CE --> MDP_Class
        PG --> MDP_Class
    end
    
    subgraph "Advanced Planning"
        MCTS["Monte Carlo Tree Search"]
        MCTS --> MDP_Class
    end
```

Sources: [week02_value_based/mdp.py:15-137]()

The MDP implementation provides the common interface that allows different RL algorithms to interact with environments in a standardized way. Algorithms can:

1. Access the state space via `get_all_states()`
2. Determine available actions with `get_possible_actions(state)`
3. Compute expected outcomes using `get_next_states(state, action)`
4. Evaluate transitions with `get_reward(state, action, next_state)` 
5. Interact with the environment using `reset()` and `step(action)`

This consistency enables the implementation of both model-based algorithms (like Value Iteration, which uses the MDP's transition and reward models directly) and model-free algorithms (like Q-Learning, which interacts with the MDP through experience).

For more detailed information on specific algorithms that use this MDP framework, see:
- Value Iteration and Q-Learning [page 2.3](#2.3)
- Cross-Entropy Method [page 2.2](#2.2)
- Monte Carlo Tree Search [page 2.4](#2.4)

---

# Page: Cross-Entropy Method

# Cross-Entropy Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/README.md](week01_intro/README.md)
- [week01_intro/crossentropy_method.ipynb](week01_intro/crossentropy_method.ipynb)
- [week01_intro/project_starter_evolution_strategies.ipynb](week01_intro/project_starter_evolution_strategies.ipynb)
- [week02_value_based/seminar_vi.ipynb](week02_value_based/seminar_vi.ipynb)
- [week03_model_free/homework.ipynb](week03_model_free/homework.ipynb)
- [week04_[recap]_deep_learning/seminar_pytorch.ipynb](week04_[recap]_deep_learning/seminar_pytorch.ipynb)
- [week10_planning/seminar_MCTS.ipynb](week10_planning/seminar_MCTS.ipynb)

</details>



The Cross-Entropy Method (CEM) is a Monte Carlo optimization technique used in reinforcement learning to find optimal policies. This page explains how the Cross-Entropy Method is implemented and used within the Practical RL repository, with a focus on its application to discrete action spaces. For information about deep reinforcement learning implementations, see the Deep Q-Networks section.

## Overview

The Cross-Entropy Method works by iteratively refining a probability distribution over possible solutions. In the context of reinforcement learning, it:

1. Maintains a stochastic policy (probability distribution over actions)
2. Generates episodes using the current policy
3. Selects the best episodes (elite episodes) based on total rewards
4. Updates the policy to increase the probability of actions from elite episodes
5. Repeats until convergence

Unlike value-based methods which estimate action values, CEM directly searches in policy space, making it a policy-based method.

## Algorithm

The Cross-Entropy Method follows these key steps:

```mermaid
flowchart TD
    A["Initialize Policy
    Uniform Distribution π(s,a)"] --> B["Generate Sessions
    Play Episodes with Policy"]
    B --> C["Evaluate Sessions
    Get Total Rewards"]
    C --> D["Select Elite Sessions
    Rewards ≥ Percentile Threshold"]
    D --> E["Update Policy
    Based on Elite Sessions"]
    E --> F{"Converged?"}
    F -- "No" --> B
    F -- "Yes" --> G["Return Final Policy"]
```

Sources: [week01_intro/crossentropy_method.ipynb:1-490]()

## Implementation Details

### Policy Representation

The policy is represented as a 2D array where each element `policy[s,a]` is the probability of taking action `a` in state `s`.

```mermaid
flowchart TD
    subgraph "Policy Matrix π(s,a)"
        S1["State 0"] --> A11["Action 0: p00"]
        S1 --> A12["Action 1: p01"]
        S1 --> A13["..."]
        S1 --> A14["Action n-1: p0(n-1)"]
        
        S2["State 1"] --> A21["Action 0: p10"]
        S2 --> A22["Action 1: p11"]
        S2 --> A23["..."]
        S2 --> A24["Action n-1: p1(n-1)"]
        
        S3["..."] --> A31["..."]
        
        Sm["State m-1"] --> Am1["Action 0: p(m-1)0"]
        Sm --> Am2["Action 1: p(m-1)1"]
        Sm --> Am3["..."]
        Sm --> Am4["Action n-1: p(m-1)(n-1)"]
    end
```

The policy is initialized with uniform probabilities:

```python
policy = np.ones([n_states, n_actions]) / n_actions
```

Sources: [week01_intro/crossentropy_method.ipynb:105-112]()

### Session Generation

Sessions are trajectories generated by interacting with the environment using the current policy:

```mermaid
flowchart LR
    A["Policy π(s,a)"] --> B["Environment
    Interaction"]
    B --> C["Record:
    - States
    - Actions
    - Rewards"]
    C --> D["Calculate
    Total Reward"]
    D --> E["Return Session Data"]
```

The `generate_session` function:
1. Resets the environment to get initial state
2. For each step:
   - Samples an action based on the policy
   - Takes the action and observes the next state and reward
   - Records state, action, and reward
3. Returns the sequence of states, actions, and total reward

Sources: [week01_intro/crossentropy_method.ipynb:146-174]()

### Elite Session Selection

Elite sessions are those with the highest rewards:

```mermaid
flowchart TD
    A["All Sessions"] --> B["Sort by Total Reward"]
    B --> C["Select Sessions
    with Rewards ≥ Percentile"]
    C --> D["Extract States and Actions
    from Elite Sessions"]
    D --> E["Return Elite
    States and Actions"]
```

The selection process:
1. Calculate the reward threshold based on a percentile (e.g., 70th percentile)
2. Filter sessions where reward ≥ threshold
3. Extract states and actions from these elite sessions

Sources: [week01_intro/crossentropy_method.ipynb:228-247]()

### Policy Update

The policy is updated based on the frequency of state-action pairs in elite sessions:

```mermaid
flowchart LR
    A["Elite States
    and Actions"] --> B["Count State-Action
    Pairs in Elite Sessions"]
    B --> C["Normalize Counts
    to Form Probabilities"]
    C --> D["Handle Unvisited
    States: Use Uniform Policy"]
    D --> E["New Policy
    Distribution"]
    F["Old Policy"] --> G["Apply Learning Rate
    to Balance Old and New"]
    E --> G
    G --> H["Updated Policy"]
```

The update process:
1. Count how many times each state-action pair appears in elite sessions
2. For each state, convert counts to probabilities by normalizing
3. For states never visited, use a uniform distribution
4. Apply a learning rate to balance the old and new policy:
   `policy = learning_rate * new_policy + (1 - learning_rate) * policy`

Sources: [week01_intro/crossentropy_method.ipynb:312-333](), [week01_intro/crossentropy_method.ipynb:445-462]()

### Code Structure and Flow

```mermaid
flowchart TD
    A["initialize_policy()"] --> B["policy[s,a]"]
    B --> C["generate_session()"]
    C --> D["states, actions, rewards"]
    D --> E["select_elites()"]
    E --> F["elite_states, elite_actions"]
    F --> G["get_new_policy()"]
    G --> H["new_policy"]
    H --> I["policy update with learning rate"]
    I --> J["iterate until convergence"]
```

Sources: [week01_intro/crossentropy_method.ipynb:445-462]()

## Training Process

The training loop consists of:

1. Generating multiple sessions using the current policy
2. Selecting elite sessions based on reward
3. Computing a new policy from elite sessions
4. Updating the policy with a learning rate
5. Repeating until the policy converges

```python
for i in range(100):
    sessions = [generate_session(env, policy) for _ in range(n_sessions)]
    states_batch, actions_batch, rewards_batch = zip(*sessions)
    elite_states, elite_actions = select_elites(states_batch, actions_batch, rewards_batch, percentile)
    new_policy = get_new_policy(elite_states, elite_actions)
    policy = learning_rate * new_policy + (1 - learning_rate) * policy
```

The progress is monitored by tracking:
- Mean reward across all sessions
- Reward threshold (percentile)
- The distribution of rewards

Sources: [week01_intro/crossentropy_method.ipynb:445-462]()

## Policy Evolution Example

```mermaid
flowchart TD
    A["Initial Policy
    π₀(s,a) = 1/n_actions"] --> B["Generate Sessions"]
    B --> C["Elite Selection
    (Top 50% of sessions)"]
    C --> D["Update Policy π₁"]
    D --> E["Generate New Sessions"]
    E --> F["Elite Selection
    (Top 50% of sessions)"]
    F --> G["Update Policy π₂"]
    G --> H["Continue Until
    Performance Plateaus"]
```

Sources: [week01_intro/crossentropy_method.ipynb:445-462]()

## Application to Taxi-v3 Environment

The notebook demonstrates CEM on the Taxi-v3 environment:

1. **Environment**: A 5x5 grid where a taxi must pick up and drop off passengers
2. **State Space**: 500 discrete states (taxi position, passenger position, destination)
3. **Action Space**: 6 discrete actions (move directions, pickup, dropoff)
4. **Reward**: +20 for successful dropoff, -1 per timestep, -10 for illegal actions

The algorithm typically converges after 20-30 iterations, achieving high rewards (> 8) consistently.

Sources: [week01_intro/crossentropy_method.ipynb:54-58](), [week01_intro/crossentropy_method.ipynb:445-462]()

## Reflection and Limitations

The notebook includes a reflection on why performance might degrade after initial convergence:

1. The environment has randomness in starting states
2. If CEM fails to learn optimal actions for certain starting conditions, it may discard those sessions
3. This creates a bias where the policy doesn't account for rare states

Suggested improvements:
- Reduce the elite threshold
- Evaluate each action by averaging rewards across multiple episodes with the same starting state and action

Sources: [week01_intro/crossentropy_method.ipynb:472-479]()

## Extensions

The notebook links to `deep_crossentropy_method.ipynb`, which extends CEM to neural networks for handling more complex environments with large state spaces.

Sources: [week01_intro/crossentropy_method.ipynb:487-492](), [week01_intro/README.md:25-32]()

## Advantages and Limitations

### Advantages:
- Simple to implement and understand
- Directly optimizes the policy
- Works well for discrete, small action spaces
- Requires no gradient computation

### Limitations:
- Requires many sample trajectories
- Struggles with highly stochastic environments
- Limited exploration capability
- Doesn't scale well to large state/action spaces without function approximation
- Sensitive to the percentile parameter

Sources: [week01_intro/crossentropy_method.ipynb:472-479]()

---

# Page: Value Iteration and Q-Learning

# Value Iteration and Q-Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/crossentropy_method.ipynb](week01_intro/crossentropy_method.ipynb)
- [week02_value_based/seminar_vi.ipynb](week02_value_based/seminar_vi.ipynb)
- [week03_model_free/homework.ipynb](week03_model_free/homework.ipynb)
- [week04_[recap]_deep_learning/seminar_pytorch.ipynb](week04_[recap]_deep_learning/seminar_pytorch.ipynb)
- [week05_explore/README.md](week05_explore/README.md)
- [week05_explore/deep_see.png](week05_explore/deep_see.png)
- [week05_explore/q_learning_agent.py](week05_explore/q_learning_agent.py)
- [week05_explore/replay_buffer.py](week05_explore/replay_buffer.py)
- [week10_planning/seminar_MCTS.ipynb](week10_planning/seminar_MCTS.ipynb)

</details>



This wiki page explains two fundamental value-based reinforcement learning algorithms: Value Iteration and Q-Learning. These algorithms form the backbone of many reinforcement learning systems, providing methods to find optimal policies in decision-making problems.

Value Iteration is a model-based method that requires complete knowledge of the environment, while Q-Learning is a model-free approach that learns directly from experience. Both algorithms aim to find optimal value functions from which we can derive optimal policies.

For information about the Markov Decision Process (MDP) framework on which these algorithms are built, see [Markov Decision Processes](#2.1). For information about the Cross-Entropy Method, a policy-based approach to reinforcement learning, see [Cross-Entropy Method](#2.2).

## Markov Decision Processes and Value Functions

Before diving into the algorithms, let's briefly review how value functions relate to Markov Decision Processes.

```mermaid
graph TD
    classDef node font-family:Arial, sans-serif;

    MDP["MDP Framework"] --> SV["State Values V(s)"]
    MDP --> SAV["State-Action Values Q(s,a)"]
    MDP --> Policy["Policy π(a|s)"]
    
    SV --> VI["Value Iteration"]
    SAV --> QL["Q-Learning"]
    
    VI --> OptPolicy["Optimal Policy π*"]
    QL --> OptPolicy
    
    subgraph "Model-Based"
      VI
    end
    
    subgraph "Model-Free"
      QL
    end
    
    subgraph "Value Functions"
      SV
      SAV
    end
```

In an MDP:
- V(s) represents the expected future reward from being in state s and following a policy
- Q(s,a) represents the expected future reward from taking action a in state s and then following a policy
- The optimal policy π* chooses actions that maximize these values

Sources: [week02_value_based/seminar_vi.ipynb:104-129](), [week03_model_free/homework.ipynb:197-204]()

## Value Iteration

Value Iteration is an algorithm to compute the optimal value function and corresponding policy for an MDP when the complete model (transition probabilities, rewards) is known.

### Algorithm

```mermaid
flowchart TB
    classDef node font-family:Arial, sans-serif;

    Start["Initialize V(s)=0 for all states"] --> Loop["For each iteration"]
    Loop --> StateLoop["For each state s"]
    StateLoop --> ActionLoop["For each action a"]
    ActionLoop --> ComputeQ["Compute Q(s,a) = ∑ P(s'|s,a)[r(s,a,s') + γV(s')]"]
    ComputeQ --> end1[""]
    end1 --> UpdateV["Update V(s) = max_a Q(s,a)"]
    UpdateV --> Check["Check convergence"]
    Check -->|"Not converged"| Loop
    Check -->|"Converged"| Extract["Extract policy π(s) = argmax_a Q(s,a)"]
    Extract --> End["End"]
```

### Implementation Details

Value Iteration consists of the following key components:

1. **Computing Action Values**: 
   The function `get_action_value` computes Q(s,a) for a given state-action pair, summing over all possible next states:

```
Q(s,a) = ∑_s' P(s'|s,a) * [r(s,a,s') + γ*V(s')]
```

2. **Computing State Values**:
   The function `get_new_state_value` computes V(s) by maximizing over all actions:

```
V(s) = max_a Q(s,a)
```

3. **Determining Optimal Actions**:
   After value iteration converges, `get_optimal_action` determines the best action for each state:

```
π*(s) = argmax_a Q(s,a)
```

4. **Iteration Loop**:
   The main loop repeatedly updates state values until convergence:
   
```python
for i in range(num_iter):
    new_state_values = {s: get_new_state_value(mdp, state_values, s, gamma) 
                      for s in mdp.get_all_states()}
    # Check for convergence
    diff = max(abs(new_state_values[s] - state_values[s]) 
             for s in mdp.get_all_states())
    state_values = new_state_values
    if diff < min_difference:
        break
```

Sources: [week02_value_based/seminar_vi.ipynb:397-431](), [week02_value_based/seminar_vi.ipynb:474-497](), [week02_value_based/seminar_vi.ipynb:540-547]()

### Practical Example: Frozen Lake

Value Iteration can be applied to environments like Frozen Lake, where it iteratively computes the value of each state and eventually determines the optimal path through the grid.

```mermaid
graph LR
    classDef node font-family:Arial, sans-serif;

    subgraph "Frozen Lake Environment"
        S["S: Start"] --> A["Safe Tile"]
        A --> B["Safe Tile"]
        B --> G["G: Goal"]
        A --> H["H: Hole"]
    end

    subgraph "Value Iteration Process"
        V1["Initial V(s)=0"] --> V2["After iterations"]
        V2 --> V3["Converged Values"]
        V3 --> P["Optimal Policy"]
    end
```

Sources: [week02_value_based/seminar_vi.ipynb:620-641](), [week02_value_based/seminar_vi.ipynb:732-750]()

## Q-Learning

Q-Learning is a model-free reinforcement learning algorithm that learns the optimal action-value function (Q-function) directly through experience, without requiring a model of the environment.

### Algorithm

```mermaid
flowchart TB
    classDef node font-family:Arial, sans-serif;

    Start["Initialize Q(s,a) arbitrarily"] --> Loop["For each episode"]
    Loop --> InitS["Initialize state s"]
    InitS --> ActionLoop["Choose action a using policy derived from Q"]
    ActionLoop --> TakeAction["Take action a, observe r, s'"]
    TakeAction --> UpdateQ["Update Q(s,a) = (1-α)Q(s,a) + α[r + γ·max_a' Q(s',a')]"]
    UpdateQ --> NextState["s ← s'"]
    NextState --> Check["Is s' terminal?"]
    Check -->|"No"| ActionLoop
    Check -->|"Yes"| Loop
    Loop --> EndCondition["Until convergence"]
    EndCondition --> End["End"]
```

### Implementation Details

Q-Learning consists of the following key components:

1. **State Value Computation**:
   The method `get_value` computes the value of a state by maximizing over Q-values:

```python
def get_value(self, state):
    possible_actions = self.get_legal_actions(state)
    if len(possible_actions) == 0:
        return 0.0
    value = max([self.get_qvalue(state, a) for a in possible_actions])
    return value
```

2. **Q-Value Update**:
   The method `update` implements the Q-learning update equation:

```python
def update(self, state, action, reward, next_state, done):
    gamma = self.discount
    learning_rate = self.alpha
    
    q = reward + gamma * (1 - done) * self.get_value(next_state)
    q = (1 - learning_rate) * self.get_qvalue(state, action) + learning_rate * q

    self.set_qvalue(state, action, q)
```

3. **Action Selection**:
   The method `get_action` implements the exploration strategy (epsilon-greedy):

```python
def get_action(self, state):
    possible_actions = self.get_legal_actions(state)
    if len(possible_actions) == 0:
        return None
    
    epsilon = self.epsilon
    if np.random.rand() < epsilon:
        return np.random.choice(possible_actions)
    return self.get_best_action(state)
```

4. **Experience Collection**:
   The function `generate_session` collects experience by interacting with the environment:

```python
def generate_session(env, agent, t_max=10**4):
    states, actions = [], []
    total_reward = 0.0
    
    s, _ = env.reset()
    
    for t in range(t_max):
        a = agent.get_action(s)
        new_s, r, terminated, truncated, _ = env.step(a)
        
        states.append(s)
        actions.append(a)
        total_reward += r
        
        agent.update(s, a, r, new_s, terminated)
        
        s = new_s
        if terminated or truncated:
            break
            
    return states, actions, total_reward
```

Sources: [week05_explore/q_learning_agent.py:43-112](), [week03_model_free/homework.ipynb:146-174](), [week03_model_free/homework.ipynb:260-295]()

### Exploration-Exploitation Tradeoff

In Q-Learning, balancing exploration (trying new actions) and exploitation (choosing the best known action) is crucial. The algorithm typically uses an epsilon-greedy strategy:

- With probability ε, choose a random action (exploration)
- With probability 1-ε, choose the action with the highest Q-value (exploitation)

```mermaid
graph TD
    classDef node font-family:Arial, sans-serif;

    A["Agent in state s"] --> B{"Exploration or Exploitation?"}
    B -->|"Probability ε: Explore"| C["Choose random action"]
    B -->|"Probability 1-ε: Exploit"| D["Choose action with max Q-value"]
    C --> E["Take action, observe reward and next state"]
    D --> E
    E --> F["Update Q-value using observed reward"]
    F --> G["Move to next state"]
    G --> A
```

Sources: [week05_explore/README.md:5-23](), [week05_explore/q_learning_agent.py:87-112]()

## Comparison: Value Iteration vs. Q-Learning

| Feature | Value Iteration | Q-Learning |
|---------|----------------|------------|
| **Knowledge Required** | Full model (transition probabilities and rewards) | No model required |
| **Learning Method** | Iterative computation based on Bellman equation | Learning from experiences |
| **Computation Type** | Dynamic programming | Temporal difference learning |
| **Memory Requirements** | Must store full model | Only stores Q-values |
| **Exploration** | Not needed (uses the model) | Required (e.g., epsilon-greedy) |
| **Convergence Speed** | Typically faster with known model | Depends on exploration efficiency |
| **Suitability** | Small, known environments | Unknown, complex environments |

### When to Use Which Algorithm

```mermaid
flowchart TD
    classDef node font-family:Arial, sans-serif;

    Start["Problem Requires Value-Based Solution"] --> ModelQ{"Is Model Known?"}
    ModelQ -->|"Yes"| SizeQ{"Is State Space Small?"}
    ModelQ -->|"No"| QL["Use Q-Learning"]
    SizeQ -->|"Yes"| VI["Use Value Iteration"]
    SizeQ -->|"No"| ApproxQ{"Need Approximation?"}
    ApproxQ -->|"Yes"| DQN["Consider Deep Q-Networks"]
    ApproxQ -->|"No"| QL
    
    VI -->|"For Planning Tasks"| MCTS["Can combine with MCTS for planning"]
    QL -->|"For Control Tasks"| RL["Can extend with experience replay"]
```

Sources: [week02_value_based/seminar_vi.ipynb:368-380](), [week03_model_free/homework.ipynb:197-204]()

## Conclusion

Value Iteration and Q-Learning are foundational algorithms in reinforcement learning:

- **Value Iteration** efficiently computes optimal policies when the environment model is completely known
- **Q-Learning** learns optimal policies through trial-and-error interaction with the environment

Both algorithms converge to the optimal policy, but they approach the problem differently. Value Iteration is typically faster when the model is available, while Q-Learning is more versatile and can be applied in unknown environments.

The choice between them depends on the specific problem characteristics, particularly whether a model of the environment is available and the size of the state space.

---

# Page: Monte Carlo Tree Search

# Monte Carlo Tree Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/crossentropy_method.ipynb](week01_intro/crossentropy_method.ipynb)
- [week02_value_based/seminar_vi.ipynb](week02_value_based/seminar_vi.ipynb)
- [week03_model_free/homework.ipynb](week03_model_free/homework.ipynb)
- [week04_[recap]_deep_learning/seminar_pytorch.ipynb](week04_[recap]_deep_learning/seminar_pytorch.ipynb)
- [week10_planning/seminar_MCTS.ipynb](week10_planning/seminar_MCTS.ipynb)

</details>



This document explains the Monte Carlo Tree Search (MCTS) algorithm implementation in this codebase. MCTS is a heuristic search algorithm that shows impressive results in challenging domains like Go and chess. The algorithm builds a search tree, iteratively traverses it, and evaluates nodes using Monte Carlo simulations.

For information about other planning approaches like Value Iteration, see [Value Iteration and Q-Learning](#2.3).

## Overview

Monte Carlo Tree Search combines tree search with random sampling to achieve an effective balance between exploration and exploitation. It's particularly useful for problems with large state spaces where traditional search methods like Value Iteration become infeasible.

The implementation in this repository focuses on using MCTS for planning in discrete action space environments. It provides a framework to save and load environment states, which is crucial for MCTS's ability to backtrack and explore different trajectories.

Sources: [week10_planning/seminar_MCTS.ipynb:6-13]()

## Core Components and Algorithm

### Key MCTS Steps

MCTS works by repeatedly executing four steps:

1. **Selection**: Starting from the root, recursively select the most promising nodes according to a tree policy (typically UCB1) until reaching a leaf node.

2. **Expansion**: Add one or more child nodes to the selected leaf node based on available actions.

3. **Simulation**: From the newly added node, perform a simulation to estimate the value of the node, typically using a rollout policy.

4. **Backpropagation**: Update the statistics of all nodes in the path from the expanded node to the root based on the simulation result.

Sources: [week10_planning/seminar_MCTS.ipynb:19-62]()

### UCB1 Tree Policy

During the selection phase, MCTS uses the UCB1 (Upper Confidence Bound 1) formula to balance exploration and exploitation:

$$\dot{a} = \argmax_{a} \dot{Q}(s, a)$$

$$\dot{Q}(s, a) = Q(s, a) + C_p \sqrt{\frac{2 \log {N}}{n_a}}$$

Where:
- $Q(s, a)$ is the estimated value of taking action $a$ in state $s$
- $N$ is the number of times state $s$ has been visited
- $n_a$ is the number of times action $a$ has been taken from state $s$
- $C_p$ is the exploration parameter (theoretically optimal at $1/\sqrt{2}$ for rewards in [0,1])

Sources: [week10_planning/seminar_MCTS.ipynb:25-47]()

## MCTS Algorithm Structure

The following diagram illustrates the MCTS algorithm's core components and their interactions:

```mermaid
flowchart TD
    subgraph "MCTS Algorithm"
        A["MCTSAgent.plan()"] --> B["Selection"]
        B --> C["Expansion"]
        C --> D["Simulation"]
        D --> E["Backpropagation"]
        E --> F["Best Action Selection"]
    end
    
    subgraph "Tree Representation"
        G["TreeNode"] --- H["get_ucb_score()"]
        G --- I["is_leaf()"]
        G --- J["is_terminal()"]
        G --- K["expand()"]
        G --- L["update()"]
    end
    
    A -.-> G
    B -.-> H
    B -.-> I
    B -.-> J
    C -.-> K
    E -.-> L
```

Sources: [week10_planning/seminar_MCTS.ipynb:19-62](), [week10_planning/seminar_MCTS.ipynb:249-315]()

## Environment Wrapper for State Management

MCTS requires the ability to save and load environment states to facilitate backtracking during tree search. The `WithSnapshots` wrapper enables this functionality for Gymnasium environments.

### WithSnapshots Wrapper

This wrapper adds three primary methods:

1. `get_snapshot()`: Captures the current environment state
2. `load_snapshot(snapshot)`: Restores a previously captured environment state
3. `get_result(snapshot, action)`: Applies an action to a snapshot and returns the result

```mermaid
classDiagram
    class WithSnapshots {
        +env
        +get_snapshot(render) : snapshot
        +load_snapshot(snapshot, render)
        +get_result(snapshot, action) : ActionResult
    }
    
    class ActionResult {
        +snapshot
        +observation
        +reward
        +is_done
        +info
    }
    
    WithSnapshots --> ActionResult : returns
```

Sources: [week10_planning/seminar_MCTS.ipynb:112-190]()

### State Handling Implementation

The `WithSnapshots` wrapper uses Python's `pickle` module to serialize the environment state. This approach ensures that the environment can be reliably restored to any previous state, which is essential for MCTS's tree-based planning.

Key implementation details:
- Environment state is serialized using `pickle.dumps()`
- State is restored using `pickle.loads()`
- Special handling for render components that cannot be pickled

Sources: [week10_planning/seminar_MCTS.ipynb:137-175]()

## Tree Structure

The MCTS algorithm uses a tree structure to represent the search space:

```mermaid
classDiagram
    class TreeNode {
        +state_snapshot
        +parent
        +action_from_parent
        +children
        +visits
        +mean_value
        +get_ucb_score()
        +is_leaf()
        +is_terminal()
        +expand(env)
        +update(value)
        +select_best_child(c_param)
    }
    
    TreeNode --> TreeNode : parent/children
```

Each `TreeNode` represents a state in the environment and contains:
- The snapshot of the environment state
- Reference to parent node and action that led to this node
- Child nodes
- Statistics like visit count and mean value
- Methods for UCB scoring, expansion, and selection

Sources: [week10_planning/seminar_MCTS.ipynb:249-315]()

## Monte Carlo Tree Search Agent

The `MCTSAgent` class implements the full MCTS algorithm:

```mermaid
classDiagram
    class MCTSAgent {
        +env
        +root_node
        +c_param
        +plan(n_simulations)
        +simulation(node)
        +select_best_action()
    }
    
    class TreeNode {
        +state_snapshot
        +parent
        +action_from_parent
        +children
        +visits
        +mean_value
    }
    
    MCTSAgent --> TreeNode : uses
```

The agent performs planning by:
1. Creating a root node with the current environment state
2. Running multiple simulations (selection, expansion, simulation, backpropagation)
3. Selecting the best action based on the most visited child

Sources: [week10_planning/seminar_MCTS.ipynb:318-420]()

## Implementation Details

### Selection Implementation

The selection phase uses UCB1 to balance exploration and exploitation, implemented in the `TreeNode.get_ucb_score()` and `TreeNode.select_best_child()` methods.

### Expansion Implementation

The `TreeNode.expand()` method creates child nodes for all valid actions from the current state, using the environment wrapper to get the next states.

### Simulation Implementation

The `MCTSAgent.simulation()` method estimates the value of a node by running a rollout policy (typically random) until a terminal state or a depth limit is reached.

### Backpropagation Implementation

The `TreeNode.update()` method updates the statistics of a node based on the simulation result, and this update is propagated upward through the tree.

Sources: [week10_planning/seminar_MCTS.ipynb:249-420]()

## Example Usage

To use MCTS for planning:

1. Create an environment and wrap it with `WithSnapshots`
2. Create an `MCTSAgent` with the environment
3. Call the `plan()` method to run MCTS
4. Get the best action using `select_best_action()`
5. Apply the action to the environment

```python
env = WithSnapshots(gym.make("Taxi-v3"))
agent = MCTSAgent(env)
agent.plan(n_simulations=1000)
action = agent.select_best_action()
```

The notebook also includes visualization functions to debug and inspect the MCTS tree, helping to understand how the algorithm explores the state space.

Sources: [week10_planning/seminar_MCTS.ipynb:423-464]()

## Performance Considerations

Several factors affect MCTS performance:

1. **Number of simulations**: More simulations generally lead to better planning but require more computation time
2. **Exploration parameter**: The $C_p$ value in UCB1 controls the balance between exploration and exploitation
3. **Rollout policy**: Better rollout policies can significantly improve MCTS performance
4. **Tree reuse**: Reusing parts of the tree between planning steps can improve efficiency

The implementation in this codebase allows for experimentation with these factors to optimize MCTS for specific environments.

Sources: [week10_planning/seminar_MCTS.ipynb:19-62](), [week10_planning/seminar_MCTS.ipynb:318-420]()

## Relation to Other Algorithms

MCTS is a planning algorithm that can be combined with learning approaches:

- Unlike Value Iteration, MCTS doesn't require building a complete model of the environment
- Unlike Q-learning, MCTS doesn't rely on learning value functions over time
- MCTS can be enhanced with learned value functions (similar to AlphaGo's approach)

In the context of this repository, MCTS provides a sample-based planning approach that complements the other reinforcement learning algorithms covered.

Sources: [week10_planning/seminar_MCTS.ipynb:6-13]()

## Limitations and Extensions

Standard MCTS has some limitations:

1. **Discrete action spaces**: The basic implementation works with discrete action spaces
2. **Deterministic environments**: Works best in deterministic environments, though it can handle stochasticity
3. **Computation time**: Requires significant computation for complex environments

Possible extensions include:
- Using learned value functions to guide tree search
- Parallel MCTS for increased efficiency
- Adapting MCTS for continuous action spaces

Sources: [week10_planning/seminar_MCTS.ipynb:19-62]()

---

# Page: Deep Q-Networks

# Deep Q-Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/deep_crossentropy_method.ipynb](week01_intro/deep_crossentropy_method.ipynb)
- [week04_approx_rl/homework_pytorch_debug.ipynb](week04_approx_rl/homework_pytorch_debug.ipynb)
- [week04_approx_rl/homework_pytorch_main.ipynb](week04_approx_rl/homework_pytorch_main.ipynb)
- [week04_approx_rl/homework_tf.ipynb](week04_approx_rl/homework_tf.ipynb)
- [week04_approx_rl/seminar_pytorch.ipynb](week04_approx_rl/seminar_pytorch.ipynb)
- [week04_approx_rl/seminar_tf.ipynb](week04_approx_rl/seminar_tf.ipynb)
- [week06_policy_based/reinforce_pytorch.ipynb](week06_policy_based/reinforce_pytorch.ipynb)
- [week06_policy_based/reinforce_tensorflow.ipynb](week06_policy_based/reinforce_tensorflow.ipynb)
- [week08_pomdp/practice_pytorch.ipynb](week08_pomdp/practice_pytorch.ipynb)
- [week08_pomdp/practice_tensorflow.ipynb](week08_pomdp/practice_tensorflow.ipynb)

</details>



Deep Q-Networks (DQN) is a fundamental algorithm in deep reinforcement learning that combines Q-learning with deep neural networks. This page documents the implementation of DQN in the Practical_RL repository, focusing on its application to Atari games like Breakout. For simpler environments using approximate Q-learning, see [Approximate RL Concepts](#2.3).

## DQN Overview

Deep Q-Networks (DQN) is an algorithm developed by DeepMind that achieved human-level performance on Atari games using only raw pixels as input. DQN's key innovations include:

1. Using convolutional neural networks to approximate the Q-function from high-dimensional sensory inputs
2. Experience replay for stable and efficient learning
3. Target networks to reduce correlation between target and predicted Q-values

The implementation in this repository demonstrates these concepts applied to classic Atari games.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:8-19]()

## Algorithm Components

```mermaid
flowchart TD
    subgraph "DQN Algorithm Components"
        A["Input Processing"] --> B["Q-Network"]
        B --> C["Action Selection"]
        C --> D["Experience Collection"]
        D --> E["Replay Buffer"]
        E --> F["Batch Sampling"]
        F --> G["Loss Computation"]
        G --> H["Network Update"]
        H --> B
        
        I["Target Network"] --> G
        B -- "Periodic Copy" --> I
    end
```

### Environment Preprocessing

Before feeding game frames to the neural network, several preprocessing steps are applied:

1. **Image Conversion**: RGB frames are converted to grayscale and resized to 84×84 pixels
2. **Frame Stacking**: 4 consecutive frames are stacked to provide temporal information
3. **Specific Game Wrappers**:
   - `EpisodicLifeEnv`: Makes each game life a separate episode
   - `FireResetEnv`: Automatically fires to start the game
   - `FrameStackObservation`: Efficiently stacks frames using LazyFrames for memory optimization

The preprocessing pipeline reduces input dimensionality while preserving essential information for learning.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:343-362](), [week04_approx_rl/homework_pytorch_main.ipynb:384-402](), [week04_approx_rl/homework_pytorch_main.ipynb:410-432]()

### Network Architecture

```mermaid
flowchart TD
    subgraph "Dueling DQN Architecture"
        A["Input State<br>(4×84×84)"] --> B["InputScaler"]
        B --> C["Convolutional<br>Backbone"]
        C --> D["GradScaler"]
        D --> E["Feature Vector"]
        
        E --> F["Value Stream"]
        E --> G["Advantage Stream"]
        
        F --> H["V(s)"]
        G --> I["A(s,a)"]
        
        H --> J["Q-Value Combination"]
        I --> J
        
        J -->|"Q(s,a) = V(s) + A(s,a) - mean(A(s,a'))"| K["Final Q-Values"]
    end
```

The implementation uses a **Dueling DQN** architecture, which separates the estimation of state value and action advantages:

1. **Convolutional Backbone**: Processes visual input through convolutional layers
2. **Value Stream**: Estimates the value of being in a state regardless of actions
3. **Advantage Stream**: Estimates the advantage of each action relative to others
4. **Combined Q-Value**: Q(s,a) = V(s) + A(s,a) - mean(A(s,a'))

This architecture helps learn which states are valuable without having to learn the effect of each action for each state.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:556-574](), [week04_approx_rl/homework_pytorch_main.ipynb:622-648](), [week04_approx_rl/homework_pytorch_main.ipynb:700-748]()

### Experience Replay

```mermaid
flowchart TD
    subgraph "Experience Replay Mechanism"
        A["Agent Interaction"] -->|"(s, a, r, s', done)"| B["Replay Buffer"]
        B -->|"Random Sample"| C["Batch of Experiences"]
        C --> D["Network Training"]
        D --> A
    end
```

Experience replay is a crucial component that:

1. Stores transitions (state, action, reward, next_state, done) in a buffer
2. Randomly samples batches for training, breaking temporal correlations
3. Enables more efficient use of experiences through multiple updates
4. Improves stability by reducing correlations between consecutive training samples

The implementation uses a `ReplayBuffer` class that manages a fixed-size buffer of experiences.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:912-929](), [week04_approx_rl/homework_pytorch_main.ipynb:966-1050]()

### Target Networks

Target networks stabilize the training process by keeping a separate copy of the Q-network that is updated less frequently. When computing the target Q-values, the target network is used instead of the online network, which prevents the "moving target" problem.

The target network's parameters are periodically updated by copying from the online network. This implementation performs a direct copy of parameters rather than using soft updates.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:1300-1309]()

## Training Process

```mermaid
flowchart TD
    subgraph "DQN Training Loop"
        A["Initialize Networks"] --> B["Fill Replay Buffer<br>with Random Actions"]
        B --> C["Main Training Loop"]
        
        subgraph "Main Training Loop"
            D["Collect Experiences<br>with ε-greedy Policy"] --> E["Sample Batch<br>from Replay Buffer"]
            E --> F["Compute TD Loss"]
            F --> G["Update Network<br>Parameters"]
            G --> H["Periodically Update<br>Target Network"]
            H --> D
        end
        
        C --> I["Evaluate Agent<br>Performance"]
    end
```

The training process follows these steps:

1. **Initialization**:
   - Initialize the online and target networks
   - Fill the replay buffer with initial random experiences

2. **Training Loop**:
   - Collect experiences using ε-greedy policy
   - Sample random batches from replay buffer
   - Compute TD loss between target and predicted Q-values
   - Update network parameters using gradient descent
   - Periodically update target network
   - Decay exploration rate (ε) over time

3. **TD Loss Computation**:
   - Predict Q-values for current states
   - Predict next-state Q-values using target network
   - Compute target Q-values: r + γ·max(Q(s',a'))
   - Calculate mean squared error between target and predicted Q-values

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:1194-1238](), [week04_approx_rl/homework_pytorch_main.ipynb:1244-1337](), [week04_approx_rl/homework_pytorch_main.ipynb:1375-1419]()

## Agent Implementation

The `DQNAgent` class encapsulates the model and policy:

1. **Q-Network**: Neural network that approximates the Q-function
2. **ε-greedy Policy**: Balances exploration and exploitation
   - With probability ε: select random action
   - With probability 1-ε: select action with highest Q-value
3. **Forward Pass**: Computes Q-values for given states
4. **Action Selection**: Samples actions based on computed Q-values

The agent's exploration rate (ε) typically starts high and decreases over time as the agent learns more accurate Q-values.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:794-840](), [week04_approx_rl/homework_pytorch_main.ipynb:862-867]()

## Evaluation and Analysis

DQN performance is evaluated using several metrics:

1. **Mean Reward**: Average reward per episode
2. **TD Loss**: The temporal difference loss during training
3. **Initial State Value**: Maximum Q-value for the initial state
4. **Gradient Norm**: Magnitude of parameter updates

These metrics provide insights into the learning progress and can help identify issues with the training process.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:1338-1347](), [week04_approx_rl/homework_pytorch_main.ipynb:1348-1374]()

## Implementation Details

### Key Classes and Functions

| Component | Class/Function | Description |
|-----------|---------------|-------------|
| Network Architecture | `ConvBackbone` | Convolutional layers for processing visual input |
|  | `DuelingDqnHead` | Implements value and advantage streams |
|  | `DQNetworkDueling` | Combines network components with scaling |
| Agent | `DQNAgent` | Implements policy and Q-value computation |
| Experience Collection | `play_and_record` | Collects transitions through environment interaction |
| Storage | `ReplayBuffer` | Stores and samples transitions for training |
| Training | `compute_td_loss` | Calculates loss for network updates |

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:622-648](), [week04_approx_rl/homework_pytorch_main.ipynb:700-748](), [week04_approx_rl/homework_pytorch_main.ipynb:794-840](), [week04_approx_rl/homework_pytorch_main.ipynb:966-1050]()

### Optimizations and Enhancements

The implementation includes several optimizations:

1. **Memory Efficiency**:
   - Uses `LazyFrames` to avoid redundant storage of frames
   - Stores observations as uint8 rather than float32

2. **Input Preprocessing**:
   - Grayscale conversion and resizing reduce input dimensionality
   - Frame stacking provides temporal information

3. **Gradient Stability**:
   - `GradScaler` scales gradients for more stable training
   - Target networks reduce moving target problem

4. **Dueling Architecture**:
   - Separates value and advantage estimation for more efficient learning

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:700-738](), [week04_approx_rl/homework_pytorch_main.ipynb:410-466]()

## Extensions and Variations

The DQN algorithm has several extensions and variations that improve upon the original:

1. **Double DQN**: Uses online network to select actions and target network to evaluate them, reducing overestimation bias
2. **Prioritized Experience Replay**: Samples transitions based on TD error magnitude
3. **Dueling DQN**: Separates state value and advantage estimations (implemented in this codebase)
4. **Rainbow DQN**: Combines multiple improvements including the above plus distributional RL and noisy networks

The implementation in this repository focuses on Dueling DQN but allows for incorporating additional enhancements.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:556-574](), [week04_approx_rl/homework_pytorch_main.ipynb:14-19]()

## References

The implementation is based on several key papers in deep reinforcement learning:

1. Original DQN paper (2013): https://arxiv.org/pdf/1312.5602.pdf
2. Nature DQN paper (2015): https://web.stanford.edu/class/psych209/Readings/MnihEtAlHassibis15NatureControlDeepRL.pdf
3. Rainbow DQN paper (2017): https://arxiv.org/pdf/1710.02298.pdf

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:14-19]()

---

# Page: DQN Architecture

# DQN Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/deep_crossentropy_method.ipynb](week01_intro/deep_crossentropy_method.ipynb)
- [week04_[recap]_deep_learning/seminar_tensorflow.ipynb](week04_[recap]_deep_learning/seminar_tensorflow.ipynb)
- [week04_approx_rl/homework_pytorch_debug.ipynb](week04_approx_rl/homework_pytorch_debug.ipynb)
- [week04_approx_rl/homework_pytorch_main.ipynb](week04_approx_rl/homework_pytorch_main.ipynb)
- [week04_approx_rl/homework_tf.ipynb](week04_approx_rl/homework_tf.ipynb)
- [week04_approx_rl/seminar_pytorch.ipynb](week04_approx_rl/seminar_pytorch.ipynb)
- [week04_approx_rl/seminar_tf.ipynb](week04_approx_rl/seminar_tf.ipynb)
- [week06_policy_based/reinforce_pytorch.ipynb](week06_policy_based/reinforce_pytorch.ipynb)
- [week06_policy_based/reinforce_tensorflow.ipynb](week06_policy_based/reinforce_tensorflow.ipynb)
- [week07_[recap]_rnn/seminar_tf.ipynb](week07_[recap]_rnn/seminar_tf.ipynb)
- [week08_pomdp/practice_pytorch.ipynb](week08_pomdp/practice_pytorch.ipynb)
- [week08_pomdp/practice_tensorflow.ipynb](week08_pomdp/practice_tensorflow.ipynb)

</details>



This page explains the architecture of Deep Q-Networks (DQN) as implemented in the Practical_RL repository. It covers the neural network structure, dueling architecture, and implementation details for approximating Q-values in reinforcement learning tasks.

For implementation details on experience replay and training processes, see [Experience Replay and Training](#3.2).

## Overview

Deep Q-Networks combine traditional Q-learning with deep neural networks to approximate the action-value function. The architecture described here is designed to process visual inputs from Atari games, particularly focusing on the Breakout environment.

```mermaid
flowchart TD
    subgraph "DQN Architecture"
        A["Input: Stacked Frames"] --> B["Input Scaling Layer"]
        B --> C["Convolutional Backbone"]
        C --> D["Gradient Scaler"]
        D --> E["Dueling Network Head"]
        E --> F["Output: Q-values"]
    end
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:583-748]()

## Input Processing

### Frame Stacking

To capture temporal information and object motion, DQN uses a stack of consecutive frames as input instead of a single frame. Typically, 4 frames are stacked together, allowing the network to infer velocities and directions of moving objects.

```mermaid
flowchart LR
    subgraph "Frame Stack (N=4)"
        F1["Frame t-3"] --> |"Stack"| FS["Stacked Input"]
        F2["Frame t-2"] --> |"Stack"| FS
        F3["Frame t-1"] --> |"Stack"| FS
        F4["Frame t"] --> |"Stack"| FS
    end
    FS --> NN["Neural Network"]
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:418-449]()

### Input Scaling

Game observations are typically stored as `uint8` arrays with values from 0-255. Before processing, these values are normalized to the [0,1] range to improve neural network training stability.

```python
class InputScaler(nn.Module):
    def __init__(self, mult=1 / MAX_UINT_8):
        super().__init__()
        self.mult = mult

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x * self.mult
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:702-711]()

## Feature Extraction Backbone

The convolutional backbone extracts spatial features from the visual input. This component transforms the raw pixel data into higher-level representations that capture relevant game state information.

```mermaid
flowchart TD
    subgraph "ConvBackbone"
        I["Input (4×84×84)"] --> C1["Conv2D Layer 1"]
        C1 --> C2["Conv2D Layer 2"]
        C2 --> C3["Conv2D Layer 3"]
        C3 --> F["Flatten Layer"]
        F --> E["Output: Feature Vector"]
    end
```

The backbone typically consists of:
- Multiple convolutional layers with strided convolutions to reduce spatial dimensions
- ReLU or similar activations between layers
- A flatten operation to convert spatial features to a vector

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:615-627]()

## Dueling Architecture

The dueling architecture separates the estimation of state value and action advantages, which can lead to better policy evaluation. It consists of two streams after the convolutional feature extraction:

```mermaid
flowchart LR
    subgraph "DuelingDqnHead"
        I["Features"] --> V["Value Stream"]
        I --> A["Advantage Stream"]
        V --> VS["V(s)"]
        A --> AS["A(s,a)"]
        VS --> Q["Q-Value Calculation"]
        AS --> Q
        Q --> O["Q(s,a)"]
    end
```

The Q-value is calculated as:

Q(s,a) = V(s) + A(s,a) - mean(A(s,a'))

Where:
- V(s) estimates the value of being in state s
- A(s,a) estimates the advantage of taking action a in state s
- mean(A(s,a')) normalizes the advantages

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:630-648](), [week04_approx_rl/homework_pytorch_main.ipynb:557-573]()

## Complete Architecture Flow

The complete DQN architecture combines all the components in sequence:

```mermaid
flowchart TD
    subgraph "DQNetworkDueling"
        I["Input: Stacked Frames (uint8)"] --> S["Input Scaler (÷255)"]
        S --> C["ConvBackbone"]
        C --> G["Gradient Scaler (1/√2)"]
        G --> D["DuelingDqnHead"]
        D --> Q["Output: Q-values per Action"]
    end
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:742-748]()

## Implementation Details

### Network Components

The DQN architecture is implemented with these key components:

1. **InputScaler**: Normalizes input values from uint8 range [0-255] to [0-1]
2. **ConvBackbone**: Convolutional layers for feature extraction
3. **GradScaler**: Scales gradients for numerical stability (specific to dueling networks)
4. **DuelingDqnHead**: Implements the dueling architecture

```mermaid
classDiagram
    class DQNetworkDueling {
        +forward(state_t)
    }
    class InputScaler {
        +forward(x)
    }
    class ConvBackbone {
        +forward(x)
    }
    class GradScaler {
        +forward(x)
    }
    class DuelingDqnHead {
        +forward(x)
    }
    
    DQNetworkDueling --> InputScaler
    DQNetworkDueling --> ConvBackbone
    DQNetworkDueling --> GradScaler
    DQNetworkDueling --> DuelingDqnHead
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:742-748]()

### Agent Interface

The `DQNAgent` class wraps the neural network architecture and implements epsilon-greedy action selection:

```python
class DQNAgent(nn.Module):
    def __init__(self, q_network: nn.Module, epsilon=1) -> None:
        # Initialize agent with q_network and exploration rate
        
    def forward(self, state_t):
        # Forward pass through the network
        
    def get_qvalues(self, states):
        # Get Q-values for states
        
    def sample_actions_by_qvalues(self, qvalues, greedy=False):
        # Select actions using epsilon-greedy policy
        
    def sample_actions(self, states):
        # Combine get_qvalues and sample_actions_by_qvalues
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:794-840]()

## Variants and Extensions

The basic DQN architecture has several notable extensions and variants:

1. **Target Networks**: Use a separate, periodically updated network for the target Q-values to improve training stability
2. **Double DQN**: Address overestimation bias by decoupling action selection and evaluation
3. **Prioritized Experience Replay**: Sample transitions based on their importance rather than uniformly
4. **Noisy Networks**: Add parametric noise to network weights for better exploration
5. **Distributional DQN**: Model the distribution of Q-values rather than just the expected value

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:15-19]()

## Memory Considerations

Since DQN typically stores a large replay buffer of experiences, memory efficiency is important:

- Observations are stored as uint8 (8-bit integers) to save memory
- Frame stacking uses `LazyFrames` which share memory between consecutive states
- When fed into the neural network, frames are converted to float32 and normalized

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:458-463]()

## Algorithm Flow

The overall algorithm using this architecture follows these steps:

```mermaid
flowchart TD
    I["Initialize DQN Network"] --> P["Play & Record Experiences"]
    P --> S["Sample Batch from Replay Buffer"]
    S --> F["Forward Pass: Compute Q-values"]
    F --> L["Compute TD Loss"]
    L --> B["Backward Pass: Update Network"]
    B --> P
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:1027-1049]()

---

# Page: Experience Replay and Training

# Experience Replay and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/deep_crossentropy_method.ipynb](week01_intro/deep_crossentropy_method.ipynb)
- [week01_intro/pong.py](week01_intro/pong.py)
- [week04_[recap]_deep_learning/mnist.py](week04_[recap]_deep_learning/mnist.py)
- [week04_[recap]_deep_learning/notmnist.py](week04_[recap]_deep_learning/notmnist.py)
- [week04_approx_rl/homework_pytorch_debug.ipynb](week04_approx_rl/homework_pytorch_debug.ipynb)
- [week04_approx_rl/homework_pytorch_main.ipynb](week04_approx_rl/homework_pytorch_main.ipynb)
- [week04_approx_rl/homework_tf.ipynb](week04_approx_rl/homework_tf.ipynb)
- [week04_approx_rl/seminar_pytorch.ipynb](week04_approx_rl/seminar_pytorch.ipynb)
- [week04_approx_rl/seminar_tf.ipynb](week04_approx_rl/seminar_tf.ipynb)
- [week06_policy_based/reinforce_pytorch.ipynb](week06_policy_based/reinforce_pytorch.ipynb)
- [week06_policy_based/reinforce_tensorflow.ipynb](week06_policy_based/reinforce_tensorflow.ipynb)
- [week08_pomdp/practice_pytorch.ipynb](week08_pomdp/practice_pytorch.ipynb)
- [week08_pomdp/practice_tensorflow.ipynb](week08_pomdp/practice_tensorflow.ipynb)

</details>



This document explains the experience replay mechanism and training process for deep reinforcement learning algorithms, specifically within the context of the Deep Q-Network (DQN) implementation in the Practical_RL repository. Experience replay is a critical component that enables stable and efficient training of deep reinforcement learning agents by breaking the correlation between consecutive experiences.

For information about DQN architecture specifically, see [DQN Architecture](#3.1). For details about DQN extensions like Dueling DQN, prioritized replay, and other improvements, see [DQN Extensions and Improvements](#3.3).

## Experience Replay Buffer

The experience replay buffer is a data structure that stores transitions (state, action, reward, next_state, done) experienced by the agent. These stored experiences can later be randomly sampled for training, which helps break temporal correlations between sequential experiences and improves learning stability.

### ReplayBuffer Implementation

The ReplayBuffer class is implemented as a simple circular buffer with a fixed capacity:

```mermaid
classDiagram
    class "ReplayBuffer" {
        +int capacity
        +list _storage
        +int _next_idx
        +add(obs_t, action, reward, obs_tp1, done)
        +sample(batch_size)
        +__len__()
    }
```

Key components of the ReplayBuffer:
- `capacity`: Maximum number of transitions that can be stored
- `_storage`: List that stores transition tuples
- `add()`: Method to add new transitions to the buffer
- `sample()`: Method to randomly sample a batch of transitions
- `__len__()`: Method to get the current size of the buffer

When the buffer is full, new transitions overwrite the oldest ones, ensuring that the agent always trains on relatively recent experiences.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:929-947](), [week04_approx_rl/dqn/replay_buffer.py]()

### Buffer Interface and Usage

The replay buffer has a simple interface:

```
exp_replay.add(obs, act, rw, next_obs, done)  # Add a transition to the buffer
obs_batch, act_batch, reward_batch, next_obs_batch, is_done_batch = exp_replay.sample(batch_size)  # Sample a batch
```

The buffer is typically initialized with a large capacity (10⁵-10⁶ entries) to store a diverse set of experiences:

```python
REPLAY_BUFFER_SIZE = 10**6
exp_replay = ReplayBuffer(REPLAY_BUFFER_SIZE)
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:915-946]()

## Agent-Environment Interaction

The agent interacts with the environment and stores transitions in the replay buffer using the `play_and_record` function. This function plays the game for a specified number of steps, recording every (s, a, r, s', done) tuple to the replay buffer.

### Action Sampling and Data Collection

```mermaid
flowchart TD
    A["Initial State (s)"] --> B["ActionSampler"]
    B --> C["Choose Action (a)"]
    C --> D["Apply action to environment"]
    D --> E["Observe (r, s', done)"]
    E --> F["Store (s, a, r, s', done) in ReplayBuffer"]
    E --> G{"is done?"}
    G -- "Yes" --> H["Reset environment"]
    H --> A
    G -- "No" --> I["s = s'"]
    I --> B
```

During exploration, actions are sampled according to an epsilon-greedy policy:
- `DqnActionSampler`: Uses a DQNAgent to sample actions from states following epsilon-greedy policy
- `RandomActionSampler`: Used initially to fill the buffer with random experiences

The `play_and_record` function iteratively:
1. Samples an action using the action sampler
2. Applies the action to the environment to obtain reward, next state, and done flag
3. Stores the transition in the replay buffer
4. Resets the environment if episode terminated

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:977-1050]()

## TD Loss Computation

The Temporal Difference (TD) loss is the core learning objective for the DQN algorithm. It computes the difference between the predicted Q-value for the current state-action pair and the target Q-value derived from the reward and next state's maximum Q-value.

### Computing Target Q-Values

The target Q-value is computed as:

```
Q_target(s,a) = r + γ * max_a' Q_target(s', a')
```

Where:
- r is the immediate reward
- γ is the discount factor
- max_a' Q_target(s', a') is the maximum Q-value for the next state

For terminal states (where done=True), the target is simply the reward:

```
Q_target(s,a) = r
```

### Loss Function Implementation

```mermaid
flowchart LR
    A["Current States"] --> B["Agent Network"]
    B --> C["Q-values Q(s,a)"]
    D["Next States"] --> E["Target Network"]
    E --> F["Q-values Q(s',a')"]
    F --> G["max_a' Q(s',a')"]
    G --> H["r + γ * max_a' Q(s',a')"]
    H --> I["TD Target"]
    C --> J["TD Error"]
    I --> J
    J --> K["Mean Squared Error"]
```

The TD loss is implemented as a mean squared error between the predicted Q-values and the target Q-values:

```python
loss = torch.mean((predicted_qvalues_for_actions - target_qvalues_for_actions.detach()) ** 2)
```

Note the use of `detach()` on the target Q-values, which prevents gradients from flowing through the target network. This stabilizes training by avoiding moving both the prediction and the target simultaneously.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:627-648](), [week04_approx_rl/homework_pytorch_debug.ipynb:479-527]()

## Training Process

The training process consists of iteratively collecting experiences, sampling batches from the replay buffer, computing the TD loss, and updating the network parameters.

### Training Loop

```mermaid
flowchart TD
    A["Initialize agent"] --> B["Initialize replay buffer"]
    B --> C["Fill buffer with random experiences"]
    C --> D["Main training loop"]
    D --> E["Collect experiences with current policy"]
    E --> F["Sample batch from replay buffer"]
    F --> G["Compute TD loss"]
    G --> H["Update network parameters"]
    H --> I["Periodically update target network"]
    I --> J{"Evaluation criteria met?"}
    J -- "No" --> E
    J -- "Yes" --> K["End training"]
```

Key steps in the main training loop:
1. Collect experiences using `play_and_record`
2. Sample a batch of transitions from the replay buffer
3. Compute the TD loss using the current network and target network
4. Update the network parameters using gradient descent
5. Periodically copy the current network weights to the target network
6. Evaluate the agent's performance
7. Update exploration parameter (epsilon) according to a schedule

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:750-817](), [week04_approx_rl/homework_pytorch_debug.ipynb:580-817]()

### Target Network Updates

The target network is a copy of the agent's network that is used to compute the target Q-values. It is updated less frequently than the agent's network to stabilize training:

```python
if step % refresh_target_network_freq == 0:
    target_network.load_state_dict(agent.state_dict())
```

This prevents the target from moving too quickly and helps avoid the "moving target" problem in Q-learning.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:777](), [week04_approx_rl/homework_pytorch_debug.ipynb:776-779]()

### Key Hyperparameters

| Hyperparameter | Typical Value | Description |
|----------------|---------------|-------------|
| `batch_size` | 32 | Number of transitions sampled for each update |
| `learning_rate` | 1e-4 | Learning rate for optimizer (Adam) |
| `gamma` | 0.99 | Discount factor for future rewards |
| `init_epsilon` | 1.0 | Initial exploration rate |
| `final_epsilon` | 0.1 | Final exploration rate |
| `decay_steps` | 10⁶ | Number of steps to decay epsilon from initial to final value |
| `refresh_target_network_freq` | 1000 | Frequency of target network updates |
| `replay_buffer_size` | 10⁶ | Capacity of the replay buffer |

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:692-706](), [week04_approx_rl/homework_pytorch_debug.ipynb:692-706]()

## Integration with DQN Architecture

Experience replay is a key component of the DQN algorithm, working alongside the neural network architecture and target network mechanism to enable stable learning.

### Complete DQN Training Pipeline

```mermaid
flowchart TB
    subgraph "Agent Components"
        A1["DQN Network (Q)"]
        A2["Target Network (Q_target)"]
    end
    
    subgraph "Experience Collection"
        B1["Environment"]
        B2["Agent Policy (ε-greedy)"]
        B3["play_and_record function"]
    end
    
    subgraph "Memory"
        C1["Experience Replay Buffer"]
    end
    
    subgraph "Learning"
        D1["compute_td_loss function"]
        D2["Optimizer (Adam)"]
    end
    
    B1 -- "state (s)" --> B2
    B2 -- "action (a)" --> B1
    B1 -- "reward (r), next_state (s'), done" --> B3
    B3 -- "store (s,a,r,s',done)" --> C1
    C1 -- "sample batch" --> D1
    A1 -- "Q(s,a)" --> D1
    A2 -- "Q_target(s',a')" --> D1
    D1 -- "loss" --> D2
    D2 -- "update" --> A1
    A1 -- "periodic copy" --> A2
    B2 -- "get Q-values" --> A1
```

The integration shows how:
1. The agent collects experiences through interaction with the environment
2. Experiences are stored in the replay buffer
3. Random batches are sampled from the buffer for training
4. The TD loss is computed using both the current network and target network
5. The current network is updated through gradient descent
6. The target network is periodically updated with the current network's weights

Key benefits of this integration:
- Breaking temporal correlations between consecutive experiences
- More efficient use of experiences through reuse
- Increased stability by using a target network
- Reduced variance in the updates through batch learning

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:568-822](), [week04_approx_rl/homework_pytorch_debug.ipynb:186-817]()

### Experience Replay in Different Frameworks

The experience replay mechanism is implemented across different deep learning frameworks in the repository:

| Framework | Implementation File |
|-----------|---------------------|
| PyTorch | [week04_approx_rl/homework_pytorch_main.ipynb]() |
| PyTorch (Debug) | [week04_approx_rl/homework_pytorch_debug.ipynb]() |
| TensorFlow | [week04_approx_rl/homework_tf.ipynb]() |

While the specific implementations differ based on the framework, the core concepts remain the same:
- Storing transitions in a replay buffer
- Randomly sampling batches for training
- Computing TD loss using current and target networks
- Updating network parameters through gradient descent

Sources: [week04_approx_rl/homework_pytorch_main.ipynb](), [week04_approx_rl/homework_pytorch_debug.ipynb](), [week04_approx_rl/homework_tf.ipynb]()

---

# Page: DQN Extensions and Improvements

# DQN Extensions and Improvements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/deep_crossentropy_method.ipynb](week01_intro/deep_crossentropy_method.ipynb)
- [week04_approx_rl/homework_pytorch_debug.ipynb](week04_approx_rl/homework_pytorch_debug.ipynb)
- [week04_approx_rl/homework_pytorch_main.ipynb](week04_approx_rl/homework_pytorch_main.ipynb)
- [week04_approx_rl/homework_tf.ipynb](week04_approx_rl/homework_tf.ipynb)
- [week04_approx_rl/seminar_pytorch.ipynb](week04_approx_rl/seminar_pytorch.ipynb)
- [week04_approx_rl/seminar_tf.ipynb](week04_approx_rl/seminar_tf.ipynb)
- [week06_policy_based/reinforce_pytorch.ipynb](week06_policy_based/reinforce_pytorch.ipynb)
- [week06_policy_based/reinforce_tensorflow.ipynb](week06_policy_based/reinforce_tensorflow.ipynb)
- [week08_pomdp/practice_pytorch.ipynb](week08_pomdp/practice_pytorch.ipynb)
- [week08_pomdp/practice_tensorflow.ipynb](week08_pomdp/practice_tensorflow.ipynb)

</details>



This page documents the various extensions and improvements to the basic Deep Q-Network (DQN) algorithm implemented in the Practical_RL repository. These enhancements aim to address limitations of the original DQN algorithm and improve performance in terms of sample efficiency, stability, and final performance. For the basic DQN architecture, see [DQN Architecture](#3.1), and for training procedures, see [Experience Replay and Training](#3.2).

## Overview of DQN Extensions

DQN has seen numerous improvements since the original paper. This repository implements several key extensions:

```mermaid
flowchart TB
    classDef main fill:#eee,stroke:#333,stroke-width:1px
    
    A["Basic DQN"] --> B["Dueling Architecture"]
    A --> C["Target Networks"]
    A --> D["Experience Replay"]
    
    B --> E["DuelingDqnHead Class"]
    E --> F["Value Stream"]
    E --> G["Advantage Stream"]
    
    C --> H["Target Network Updates"]
    H --> I["Periodic Copying"]
    
    D --> J["ReplayBuffer Class"]
    J --> K["Sample/Add Operations"]
    
    A --> L["Gradient Scaling"]
    
    class A,B,C,D main
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:600-648](), [week04_approx_rl/homework_pytorch_main.ipynb:702-748]()

## Dueling DQN Architecture

The Dueling DQN architecture is one of the most significant improvements to the original DQN. It separates the estimation of state values and action advantages, leading to better policy evaluation.

### Theory and Motivation

The traditional DQN architecture uses a single network to estimate Q-values directly. Dueling DQN decomposes this into two streams:

1. **Value Stream**: Estimates V(s), the value of being in a state
2. **Advantage Stream**: Estimates A(s,a), the advantage of taking action a in state s

These are then combined to produce Q-values using the formula:

$$Q_{\theta}(s, a) = V_{\eta}(f_{\xi}(s)) + A_{\psi}(f_{\xi}(s), a) - \frac{\sum_{a'}A_{\psi}(f_{\xi}(s), a')}{N_{actions}}$$

Where:
- $\xi$ parameters are for the shared feature extractor
- $\eta$ parameters are for the value stream
- $\psi$ parameters are for the advantage stream

This design allows the network to better learn which states are valuable, without having to learn the effect of each action simultaneously.

```mermaid
flowchart TB
    classDef component fill:#eee,stroke:#333,stroke-width:1px
    
    A["Input State"] --> B["Convolutional Backbone"]
    B --> C["Features"]
    C --> D["Value Stream"]
    C --> E["Advantage Stream"]
    D --> F["V(s)"]
    E --> G["A(s,a)"]
    F --> H["Q-Value Calculation"]
    G --> H
    H --> I["Q(s,a)"]
    
    class B,D,E,H component
```

### Implementation Details

The Dueling architecture is implemented in the `DuelingDqnHead` class:

```python
class DuelingDqnHead(nn.Module):
    def __init__(self, n_actions, inp_size=64 * 7 * 7, hidden_size=512):
        super().__init__()
        self.adv_stream = nn.Sequential(...)  # Advantage stream
        self.value_stream = nn.Sequential(...) # Value stream

    def forward(self, x):
        # Calculate value and advantage
        # Combine using the formula above
```

The complete DQN network combines a convolutional backbone, gradient scaling, and the dueling head:

```python
class DQNetworkDueling(nn.Sequential):
    def __init__(self, c_in, n_actions):
        input_scaler = InputScaler()
        backbone = ConvBackbone(c_in=c_in)
        grad_scaler = GradScaler(1 / 2**0.5)
        head = DuelingDqnHead(n_actions=n_actions)
        super().__init__(input_scaler, backbone, grad_scaler, head)
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:630-648](), [week04_approx_rl/homework_pytorch_main.ipynb:742-749]()

## Target Networks

Target networks are a critical stabilizing component in DQN training. They address the issue of moving targets during Q-learning updates.

### Purpose

In Q-learning, the same network is used to:
1. Predict the current Q-values Q(s,a)
2. Predict the next-state Q-values Q(s',a') for the target calculation

This creates a harmful correlation between the target and the prediction, leading to instability. Target networks break this correlation by using a separate network for computing target values.

### Implementation

The implementation maintains two identical network architectures:
1. **Main Network**: Updated through gradient descent
2. **Target Network**: Periodically updated to match the main network

```mermaid
flowchart LR
    classDef network fill:#eee,stroke:#333,stroke-width:1px
    
    A["Main DQN Network"] -->|"Periodic Copy\n(every N steps)"| B["Target DQN Network"]
    C["Current State"] --> A
    D["Next State"] --> B
    A --> E["Q(s,a) Prediction"]
    B --> F["Q(s',a') Target"]
    E --> G["TD Loss Calculation"]
    F --> G
    G -->|"Backpropagation"| A
    
    class A,B network
```

The target network parameters are periodically updated to match the main network:

```python
# In training loop
if step % refresh_target_network_freq == 0:
    target_network.load_state_dict(agent.state_dict())
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:777-779](), [week04_approx_rl/homework_pytorch_debug.ipynb:429-433]()

## Experience Replay

Experience replay is a technique that stores and reuses past experiences to improve sample efficiency and break harmful correlations between sequential samples.

### Motivation

Direct online updates in reinforcement learning suffer from:
1. Strong correlation between consecutive samples
2. Inefficient use of experiences (each sample is used only once)
3. Potential for oscillation and divergence

Experience replay addresses these issues by storing experiences in a buffer and randomly sampling from it during training.

### Implementation

The repository implements experience replay through the `ReplayBuffer` class:

```mermaid
flowchart TB
    classDef component fill:#eee,stroke:#333,stroke-width:1px
    
    A["Agent Interaction"] -->|"(s,a,r,s',done)"| B["ReplayBuffer"]
    B -->|"Store"| C["Memory Buffer"]
    C -->|"Random Sample"| D["Training Batch"]
    D --> E["DQN Update"]
    E --> A
    
    class B,C component
```

The replay buffer provides key operations:
- `add(obs, act, rw, next_obs, done)`: Stores a transition
- `sample(batch_size)`: Randomly samples a batch of transitions
- Buffer has a fixed capacity, with oldest samples discarded when full

The interaction with the environment uses the `play_and_record` function, which collects experiences and stores them in the buffer:

```python
def play_and_record(initial_state, action_sampler, env, exp_replay, n_steps=1):
    """
    Play the game for n_steps, record experiences to replay buffer.
    Returns sum of rewards and final state.
    """
    # Record (s,a,r,s',done) tuples to the buffer
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:938-1051](), [week04_approx_rl/homework_pytorch_debug.ipynb:335-352]()

## Gradient Scaling

A specific enhancement for dueling networks is gradient scaling, which helps balance the learning between the value and advantage streams.

### Purpose

The dueling architecture combines value and advantage streams. Without proper scaling, one stream might dominate the gradients, slowing down learning.

### Implementation

The repository implements gradient scaling through custom autograd functions:

```python
class GradScalerFunctional(torch.autograd.Function):
    """
    A torch.autograd.Function works as Identity on forward pass
    and scales the gradient by scale_factor on backward pass.
    """
    @staticmethod
    def forward(ctx, input, scale_factor):
        ctx.scale_factor = scale_factor
        return input

    @staticmethod
    def backward(ctx, grad_output):
        scale_factor = ctx.scale_factor
        grad_input = grad_output * scale_factor
        return grad_input, None
```

This is wrapped in a module for easier use:

```python
class GradScaler(nn.Module):
    def __init__(self, scale_factor: float):
        super().__init__()
        self.scale_factor = scale_factor

    def forward(self, x):
        return GradScalerFunctional.apply(x, self.scale_factor)
```

The dueling network uses this with a scaling factor of `1/√2` to provide balanced gradients to both streams:

```python
class DQNetworkDueling(nn.Sequential):
    def __init__(self, c_in: int, n_actions: int) -> None:
        input_scaler = InputScaler()
        backbone = ConvBackbone(c_in=c_in)
        grad_scaler = GradScaler(1 / 2**0.5)  # Scale by 1/√2
        head = DuelingDqnHead(n_actions=n_actions)
        super().__init__(input_scaler, backbone, grad_scaler, head)
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:702-748]()

## Training Process with Extensions

The complete training process incorporating all these extensions follows this pattern:

```mermaid
flowchart TB
    classDef component fill:#eee,stroke:#333,stroke-width:1px
    
    A["Initialize Networks"] --> B["Fill Replay Buffer\nwith Random Actions"]
    B --> C["Main Training Loop"]
    
    subgraph LOOP["Training Loop"]
        D["Collect Experiences\n(play_and_record)"] --> E["Sample Batch\nfrom Replay Buffer"]
        E --> F["Compute TD Loss\nusing Target Network"]
        F --> G["Update Main Network"]
        G --> H["Periodically Update\nTarget Network"]
        H --> D
    end
    
    C --> LOOP
    
    class A,LOOP component
```

The main training loop handles:
1. Environment interaction to gather experiences
2. Storing experiences in replay buffer
3. Computing TD loss using target network
4. Gradient updates to main network
5. Periodic copying of parameters to target network

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:1212-1306](), [week04_approx_rl/homework_pytorch_debug.ipynb:750-811]()

## Performance Improvements

These extensions provide significant benefits over the basic DQN algorithm:

1. **Dueling Architecture**: Better policy evaluation, especially for states where actions don't affect the environment significantly
2. **Target Networks**: Increased training stability and prevention of harmful oscillations
3. **Experience Replay**: Improved sample efficiency and breaking of temporal correlations
4. **Gradient Scaling**: More balanced learning between value and advantage streams

Together, these extensions enable the agent to learn more efficiently and achieve higher performance in complex environments like Atari games.

Sources: [week04_approx_rl/homework_pytorch_main.ipynb:549-574](), [week04_approx_rl/homework_pytorch_debug.ipynb:154-160]()

---

# Page: Policy Gradient Methods

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week06_policy_based/a2c-optional.ipynb](week06_policy_based/a2c-optional.ipynb)
- [week06_policy_based/atari_wrappers.py](week06_policy_based/atari_wrappers.py)
- [week06_policy_based/env_batch.py](week06_policy_based/env_batch.py)
- [week06_policy_based/runners.py](week06_policy_based/runners.py)
- [week09_policy_II/README.md](week09_policy_II/README.md)
- [week09_policy_II/mujoco_wrappers.py](week09_policy_II/mujoco_wrappers.py)
- [week09_policy_II/ppo.ipynb](week09_policy_II/ppo.ipynb)
- [week09_policy_II/seminar_TRPO_pytorch.ipynb](week09_policy_II/seminar_TRPO_pytorch.ipynb)
- [week09_policy_II/seminar_TRPO_tensorflow.ipynb](week09_policy_II/seminar_TRPO_tensorflow.ipynb)
- [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb](week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb)
- [week09_policy_II/td3_and_sac/logger.py](week09_policy_II/td3_and_sac/logger.py)

</details>



This document provides an overview of policy gradient (PG) methods, a family of reinforcement learning algorithms that directly optimize a parameterized policy without explicitly maintaining a value function. Policy gradient methods are particularly useful for continuous action spaces and stochastic policies, making them versatile solutions for complex reinforcement learning problems.

## Introduction to Policy Gradient Methods

Policy gradient methods focus on directly learning a parameterized policy function that maps states to actions (or action probabilities). Unlike value-based methods like Q-learning that compute an optimal policy from a learned value function, policy-based methods optimize the policy directly using gradient ascent.

```mermaid
flowchart LR
    subgraph "Policy Gradient Methods"
        PG["Basic Policy Gradient"]
        AC["Actor-Critic Methods"]
        APO["Advanced Policy Optimization"]
    end
    
    PG --> AC --> APO
    
    subgraph "Specific Algorithms"
        REINFORCE["REINFORCE"]
        A2C["Advantage Actor-Critic"]
        TRPO["Trust Region Policy Optimization"]
        PPO["Proximal Policy Optimization"]
    end
    
    PG --- REINFORCE
    AC --- A2C
    APO --- TRPO
    APO --- PPO
```

The general process in policy gradient methods involves:
1. Sampling trajectories from the environment using the current policy
2. Calculating the objective function (typically expected return)
3. Computing the gradient of the objective with respect to policy parameters
4. Updating policy parameters using gradient ascent

Sources: [week06_policy_based/a2c-optional.ipynb](), [week09_policy_II/ppo.ipynb](), [week09_policy_II/seminar_TRPO_pytorch.ipynb]()

## Core Components of Policy Gradient Methods

### Policy Network Architecture

At the heart of policy gradient methods is the policy network that outputs either a probability distribution over actions (for discrete action spaces) or means and standard deviations (for continuous action spaces).

```mermaid
flowchart LR
    State["State Input"] --> PolicyNetwork["Policy Network θ"]
    PolicyNetwork --> ActionProbs["Action Probabilities"]
    ActionProbs --> Action["Sampled Action"]
    Action --> Environment["Environment"]
    Environment --> Reward["Reward"]
    Environment --> NextState["Next State"]
    Reward & NextState --> UpdatePolicy["Update Policy Parameters"]
    UpdatePolicy --> PolicyNetwork
```

In the Practical RL codebase, policy networks are typically implemented as multi-layer neural networks. For example, in PPO:

```mermaid
flowchart LR
    Input["Input Layer\n(state features)"] --> Hidden1["Hidden Layer 1\n(64 units, tanh)"] 
    Hidden1 --> Hidden2["Hidden Layer 2\n(64 units, tanh)"]
    Hidden2 --> PolicyHead["Policy Head\n(means & variances)"]
    Hidden2 --> ValueHead["Value Head\n(scalar value)"]
```

Sources: [week09_policy_II/ppo.ipynb:211-234]()

### Trajectory Collection

Policy gradient methods collect trajectories (sequences of states, actions, and rewards) by interacting with the environment. This is done using an environment runner component that tracks interactions with the environment.

```mermaid
classDiagram
    class EnvRunner {
        +env
        +policy
        +nsteps
        +transforms
        +get_next()
        +reset()
    }
    
    class Environment {
        +observation_space
        +action_space
        +step(action)
        +reset()
    }
    
    class Policy {
        +act(inputs)
    }
    
    EnvRunner --> Environment : interacts with
    EnvRunner --> Policy : uses
```

The `EnvRunner` class provides a standard interface for collecting trajectories across different policy gradient implementations:

Sources: [week06_policy_based/runners.py:6-71](), [week09_policy_II/ppo.ipynb:349-415]()

## Advantage Actor-Critic (A2C)

A2C is a policy gradient method that combines policy optimization with value function learning to reduce variance. It uses two networks:

1. **Actor** (policy network): Outputs action probabilities
2. **Critic** (value network): Estimates value function

```mermaid
flowchart LR
    State["State s_t"] --> Actor["Actor (Policy Network)"]
    State --> Critic["Critic (Value Network)"]
    
    Actor --> Action["Action a_t"]
    Critic --> Value["Value V(s_t)"]
    
    Action --> Environment["Environment"]
    Environment --> Reward["Reward r_t"]
    Environment --> NextState["Next State s_{t+1}"]
    
    NextState --> Critic
    Value & Reward & NextState --> Advantage["Advantage A(s_t, a_t)"]
    Advantage --> PolicyLoss["Policy Loss"]
    Value & Reward & NextState --> ValueLoss["Value Loss"]
```

### A2C Loss Functions

The A2C algorithm uses two loss functions:

1. **Value Loss**: MSE between predicted values and target values
```
L_value = (V(s_t) - (r_t + γ*V(s_{t+1})))²
```

2. **Policy Loss**: Negative log probability of actions taken multiplied by advantages
```
L_policy = -log(π(a_t|s_t)) * A(s_t, a_t)
```

Where `A(s_t, a_t)` is the advantage function, often implemented as:
```
A(s_t, a_t) = r_t + γ*V(s_{t+1}) - V(s_t)
```

Sources: [week06_policy_based/a2c-optional.ipynb:186-222](), [week06_policy_based/a2c-optional.ipynb:282-315]()

## Proximal Policy Optimization (PPO)

PPO is an advanced policy gradient method that improves upon A2C by ensuring policy updates are stable and conservative. It introduces a clipped surrogate objective that prevents large policy changes.

### PPO Architecture

```mermaid
flowchart TB
    subgraph "PPO Components"
        direction TB
        PolicyModel["PolicyModel"]
        Policy["Policy Wrapper"]
        EnvRunner["Environment Runner"]
        GAE["Generalized Advantage Estimator"]
        TrajectorySampler["Trajectory Sampler"]
        PPO["PPO Algorithm"]
    end
    
    PolicyModel --> Policy
    Policy --> EnvRunner
    EnvRunner --> GAE
    EnvRunner --> TrajectorySampler
    GAE --> TrajectorySampler
    TrajectorySampler --> PPO
    Policy --> PPO
```

The PPO implementation in the codebase includes:

1. **PolicyModel**: A neural network with separate heads for policy (means and variances for actions) and value function
2. **Policy Wrapper**: Encapsulates the policy model and provides sampling functionality
3. **EnvRunner**: Collects trajectories by interacting with the environment
4. **GAE**: Computes generalized advantage estimates to reduce variance
5. **TrajectorySampler**: Samples minibatches from collected trajectories
6. **PPO Algorithm**: Implements the PPO optimization

Sources: [week09_policy_II/ppo.ipynb:214-234](), [week09_policy_II/ppo.ipynb:277-302](), [week09_policy_II/ppo.ipynb:349-415](), [week09_policy_II/ppo.ipynb:485-497](), [week09_policy_II/ppo.ipynb:555-609](), [week09_policy_II/ppo.ipynb:720-756]()

### PPO Loss Functions

PPO uses a clipped surrogate objective for the policy loss:

```
L_policy = -min(ratio * advantage, clip(ratio, 1-ε, 1+ε) * advantage)
```

Where:
- `ratio = π_new(a|s) / π_old(a|s)` - the ratio of new to old policy probabilities
- `clip(ratio, 1-ε, 1+ε)` - clips the ratio to stay within a small range around 1
- `advantage` - the advantage estimate
- `ε` - a hyperparameter, often set to 0.2

The value function loss is also clipped in PPO:

```
L_value = max(L_simple, L_clipped)
```

Where:
- `L_simple = (V_new(s) - target)²`
- `L_clipped = (V_old(s) + clip(V_new(s) - V_old(s), -ε, ε) - target)²`

This clipping mechanism ensures that both policy and value function updates are conservative, leading to more stable learning.

Sources: [week09_policy_II/ppo.ipynb:674-745]()

### Generalized Advantage Estimation (GAE)

PPO uses GAE to compute advantage estimates with reduced variance:

```mermaid
flowchart LR
    Rewards["Rewards r_t...r_{t+n}"] --> GAE["Generalized Advantage Estimator"]
    Values["Values V(s_t)...V(s_{t+n})"] --> GAE
    TerminalFlags["Terminal Flags"] --> GAE
    GAE --> Advantages["Advantages A_t...A_{t+n}"]
    GAE --> ValueTargets["Value Targets"]
```

The GAE formula:
```
A_t^GAE(γ,λ) = ∑(γλ)^l * δ_{t+l}^V
```

Where:
- `δ_t^V = r_t + γV(s_{t+1}) - V(s_t)` - TD error
- `γ` - discount factor
- `λ` - GAE parameter that controls the bias-variance tradeoff

Sources: [week09_policy_II/ppo.ipynb:452-476](), [week09_policy_II/ppo.ipynb:485-497]()

## Trust Region Policy Optimization (TRPO)

TRPO is another advanced policy gradient method that ensures policy updates remain within a "trust region" by enforcing a constraint on the KL divergence between old and new policies. Unlike PPO, which uses a simpler clipping approach, TRPO solves a constrained optimization problem.

```mermaid
flowchart TB
    subgraph "TRPO Components"
        direction TB
        TRPOAgent["TRPO Agent"]
        Rollout["Rollout Collector"]
        ConjugateGradient["Conjugate Gradient Solver"]
        LineSearch["Line Search"]
        FisherVectorProduct["Fisher Vector Product"]
    end
    
    TRPOAgent --> Rollout
    Rollout --> ConcatenateData["Concatenate Data"]
    ConcatenateData --> ComputeGradient["Compute Policy Gradient"]
    ComputeGradient --> ComputeSearchDirection["Compute Search Direction"]
    ComputeSearchDirection --> FisherVectorProduct
    FisherVectorProduct --> ConjugateGradient
    ConjugateGradient --> LineSearch
    LineSearch --> UpdatePolicy["Update Policy Parameters"]
    UpdatePolicy --> TRPOAgent
```

### TRPO Optimization Process

1. **Collect trajectories** using the current policy
2. **Compute policy gradient** using surrogate loss
3. **Compute Fisher-vector product** which approximates the Hessian
4. **Solve the system of equations** using conjugate gradient to find the update direction
5. **Perform line search** along the direction to ensure the KL constraint is satisfied
6. **Update policy parameters** with the found solution

Sources: [week09_policy_II/seminar_TRPO_pytorch.ipynb:97-156](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:293-409](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:487-512](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:550-616](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:636-671]()

## Continuous Control with Policy Gradients

Policy gradient methods are naturally suited for continuous action spaces. The codebase implements two state-of-the-art continuous control algorithms:

1. **Soft Actor-Critic (SAC)**: Incorporates entropy regularization for improved exploration
2. **Twin Delayed DDPG (TD3)**: Uses twin critics and delayed policy updates to stabilize learning

```mermaid
flowchart LR
    subgraph "Continuous Control Components"
        Actor["Actor Network"]
        Critics["Twin Critics"]
        ReplayBuffer["Experience Replay Buffer"]
        TargetNetworks["Target Networks"]
    end
    
    State["Environment State"] --> Actor
    Actor --> Action["Action"]
    Action --> Environment["Environment"]
    Environment --> Reward["Reward"]
    Environment --> NextState["Next State"]
    
    State & Action --> Critics
    Critics --> QValues["Q-Values"]
    State & Action & Reward & NextState --> ReplayBuffer
    
    ReplayBuffer --> SampleBatch["Sample Batch"]
    SampleBatch --> Critics
    SampleBatch --> Actor
    
    Critics -.-> TargetNetworks
    Actor -.-> TargetNetworks
    TargetNetworks --> ComputeTargets["Compute Q-Targets"]
```

### Key Implementation Differences

| Feature | SAC | TD3 |
|---------|-----|-----|
| Policy Type | Stochastic (Gaussian) | Deterministic with noise |
| Exploration | Automatic via entropy | Explicit noise added to actions |
| Critic Target | Min of twin Q plus entropy bonus | Min of twin Q with clipped noise |
| Policy Update | Every step | Delayed updates (typically every 2 steps) |
| Special Feature | Temperature parameter α | Clipped noise in target policy |

Sources: [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:251-322](), [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:358-395](), [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:725-748]()

## Common Implementation Patterns

Despite the differences in algorithms, several common patterns emerge in the implementation of policy gradient methods:

### Trajectory Processing

```mermaid
flowchart LR
    EnvRunner["Environment Runner"] --> Trajectory["Raw Trajectory"]
    Trajectory --> Preprocess["Preprocess\n(AsArray, GAE)"]
    Preprocess --> ProcessedTrajectory["Processed Trajectory"]
    ProcessedTrajectory --> Sampler["Sample Minibatches"]
    Sampler --> OptimizationLoop["Optimization Loop"]
```

### Network Updates

```mermaid
flowchart LR
    ComputeLoss["Compute Loss"] --> Gradient["Compute Gradient"]
    Gradient --> ClipGradient["Clip Gradient Norm"]
    ClipGradient --> OptimizerStep["Optimizer Step"]
    OptimizerStep --> TargetNetworkUpdate["Update Target Networks\n(if applicable)"]
```

Sources: [week09_policy_II/ppo.ipynb:720-756](), [week06_policy_based/a2c-optional.ipynb:291-315](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:550-616]()

## Conclusion

Policy gradient methods represent a powerful family of reinforcement learning algorithms that directly optimize policies. The Practical RL repository implements several key policy gradient methods:

1. **A2C**: Basic actor-critic with advantage function
2. **TRPO**: Advanced method with trust region constraint
3. **PPO**: Simplified version of TRPO with clipped objective
4. **SAC/TD3**: State-of-the-art methods for continuous control

These implementations follow similar patterns but with key differences in how they balance exploration vs. exploitation, handle variance, and ensure stable learning.

Sources: [week09_policy_II/README.md:1-24]()

---

# Page: REINFORCE Algorithm

# REINFORCE Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/deep_crossentropy_method.ipynb](week01_intro/deep_crossentropy_method.ipynb)
- [week04_approx_rl/homework_pytorch_debug.ipynb](week04_approx_rl/homework_pytorch_debug.ipynb)
- [week04_approx_rl/homework_pytorch_main.ipynb](week04_approx_rl/homework_pytorch_main.ipynb)
- [week04_approx_rl/homework_tf.ipynb](week04_approx_rl/homework_tf.ipynb)
- [week04_approx_rl/seminar_pytorch.ipynb](week04_approx_rl/seminar_pytorch.ipynb)
- [week04_approx_rl/seminar_tf.ipynb](week04_approx_rl/seminar_tf.ipynb)
- [week06_policy_based/reinforce_pytorch.ipynb](week06_policy_based/reinforce_pytorch.ipynb)
- [week06_policy_based/reinforce_tensorflow.ipynb](week06_policy_based/reinforce_tensorflow.ipynb)
- [week08_pomdp/practice_pytorch.ipynb](week08_pomdp/practice_pytorch.ipynb)
- [week08_pomdp/practice_tensorflow.ipynb](week08_pomdp/practice_tensorflow.ipynb)

</details>



The REINFORCE algorithm is a fundamental policy gradient method in reinforcement learning. This document explains the theoretical foundation, implementation details, and practical considerations of REINFORCE as implemented in the Practical_RL repository. For more advanced policy gradient methods like A2C, see [Advantage Actor-Critic (A2C)](#4.2).

## Algorithm Overview

REINFORCE (Monte-Carlo Policy Gradient) is a policy-based reinforcement learning algorithm that directly optimizes the policy without using a value function. It works by sampling complete episodes, computing cumulative rewards, and updating the policy parameters to increase the probability of actions that led to high rewards.

```mermaid
flowchart TD
    A["Initialize Policy Parameters θ"] --> B["Sample Episodes Using Current Policy πθ"]
    B --> C["Compute Cumulative Rewards Gt"]
    C --> D["Update Policy Parameters θ"]
    D --> B
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [week06_policy_based/reinforce_pytorch.ipynb:6-450]()

## Mathematical Formulation

The REINFORCE algorithm aims to maximize the expected cumulative reward J(θ) by adjusting policy parameters θ. The policy gradient is given by:

$$\nabla_\theta J(\theta) \approx \frac{1}{N} \sum_{i=1}^{N} \sum_{t=1}^{T_i} \nabla_\theta \log \pi_\theta(a_{i,t}|s_{i,t}) \cdot G_{i,t}$$

Where:
- $\pi_\theta(a|s)$ is the policy (probability of taking action $a$ in state $s$)
- $G_{i,t}$ is the cumulative reward from timestep $t$ in episode $i$
- $N$ is the number of sampled episodes

The cumulative reward $G_t$ at timestep $t$ is defined as:

$$G_t = r_t + \gamma r_{t+1} + \gamma^2 r_{t+2} + ... = \sum_{k=0}^{\infty} \gamma^k r_{t+k}$$

Where $\gamma$ is the discount factor.

Sources: [week06_policy_based/reinforce_pytorch.ipynb:242-250]()

## Implementation Components

The implementation consists of several key components that work together to realize the REINFORCE algorithm:

```mermaid
graph TD
    A["Policy Network"] --> B["Action Sampling"]
    B --> C["Episode Generation"]
    C --> D["Cumulative Reward Calculation"]
    D --> E["Policy Gradient Computation"]
    E --> F["Parameter Update"]
    F --> A
    
    A["Policy Network"] -- "Forward Pass" --> B
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

### Policy Network

The policy is parameterized by a neural network that takes a state as input and outputs action probabilities. In the PyTorch implementation, this is a simple feedforward neural network:

```mermaid
graph LR
    A["State Input"] --> B["Hidden Layer(s)"]
    B --> C["Output Layer (logits)"]
    C --> D["Softmax"]
    D --> E["Action Probabilities"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The network outputs raw logits, which are then converted to probabilities using the softmax function:

$$\pi_\theta(a|s) = \frac{e^{f_\theta(s, a)}}{\sum_{a'} e^{f_\theta(s, a')}}$$

Sources: [week06_policy_based/reinforce_pytorch.ipynb:118-122](), [week06_policy_based/reinforce_tensorflow.ipynb:122-128]()

### Action Sampling

Given the action probabilities from the policy network, actions are sampled proportionally to their probabilities:

```python
action_probs = predict_probs(np.array([s]))[0]
a = np.random.choice(len(action_probs), p=action_probs)
```

This implements stochastic action selection according to the policy $\pi_\theta(a|s)$.

Sources: [week06_policy_based/reinforce_pytorch.ipynb:206-212](), [week06_policy_based/reinforce_tensorflow.ipynb:184-186]()

### Cumulative Reward Calculation

The algorithm computes cumulative rewards (returns) for each timestep in an episode. This is done efficiently by iterating backwards through the rewards:

```python
def get_cumulative_rewards(rewards, gamma=0.99):
    cumulative_rewards = []
    current_reward = 0
    for r in reversed(rewards):
        current_reward = r + gamma * current_reward
        cumulative_rewards.append(current_reward)
    return list(reversed(cumulative_rewards))
```

Sources: [week06_policy_based/reinforce_pytorch.ipynb:258-275](), [week06_policy_based/reinforce_tensorflow.ipynb:231-245]()

### Policy Gradient Computation and Update

The policy gradient objective function is implemented as:

$$J(\theta) \approx \frac{1}{N} \sum_{i} \log \pi_\theta(a_i|s_i) \cdot G_i$$

In PyTorch, this is computed as:

```python
log_probs_for_actions = torch.sum(log_probs * F.one_hot(actions, n_actions), dim=1)
loss = -torch.mean(log_probs_for_actions * cumulative_returns)
```

Additionally, an entropy term is often added to encourage exploration:

```python
entropy = -torch.sum(probs * log_probs, dim=1).mean()
loss = -(J + entropy_coef * entropy)
```

Sources: [week06_policy_based/reinforce_pytorch.ipynb:330-356](), [week06_policy_based/reinforce_tensorflow.ipynb:308-334]()

## REINFORCE Algorithm Workflow

The complete REINFORCE algorithm workflow is:

```mermaid
sequenceDiagram
    participant Agent as "Policy Network (Agent)"
    participant Environment as "Environment"
    participant Optimizer as "Optimizer"
    
    loop For each episode
        Agent->>Environment: Take action a ~ π(a|s)
        Environment->>Agent: Return new state s', reward r
        Note over Agent,Environment: Store (s, a, r)
        
        alt If episode ends
            Agent->>Agent: Compute G_t for all timesteps
            Agent->>Optimizer: Compute loss ∇_θ log π_θ(a_t|s_t) · G_t
            Optimizer->>Agent: Update policy parameters θ
        end
    end
    
    Note over Agent,Optimizer: Continue until convergence
```

This workflow is implemented in the training loop:

```python
for i in range(100):
    rewards = [train_on_session(*generate_session(env)) for _ in range(100)]
    print("mean reward: %.3f" % (np.mean(rewards)))
    if np.mean(rewards) > 500:
        print("You Win!")
        break
```

Sources: [week06_policy_based/reinforce_pytorch.ipynb:380-386](), [week06_policy_based/reinforce_tensorflow.ipynb:388-396]()

## Implementation Specifics

### PyTorch Implementation

The PyTorch implementation defines the following components:

1. **Policy Network**: A neural network that maps states to action logits
2. **predict_probs**: Function to compute action probabilities using the policy network
3. **generate_session**: Function to collect trajectories by interacting with the environment
4. **get_cumulative_rewards**: Function to compute discounted returns
5. **train_on_session**: Function that computes the policy gradient loss and updates the network

Sources: [week06_policy_based/reinforce_pytorch.ipynb:100-364]()

### TensorFlow Implementation

The TensorFlow implementation follows the same structure but with TensorFlow-specific code:

1. **Policy Network**: Defined using Keras or TensorFlow layers
2. **Placeholders**: For states, actions, and returns
3. **Loss Function**: Using TensorFlow operations
4. **Training Op**: Using TensorFlow optimizers

Sources: [week06_policy_based/reinforce_tensorflow.ipynb:108-345]()

## Practical Considerations

### Entropy Regularization

To prevent premature convergence to suboptimal policies, an entropy term is added to the objective function:

$$L = -J(\theta) - \alpha H(\pi_\theta)$$

Where $H(\pi_\theta) = -\sum_a \pi_\theta(a|s) \log \pi_\theta(a|s)$ is the entropy of the policy, and $\alpha$ is a coefficient that controls the strength of the regularization.

```python
entropy = -torch.sum(probs * log_probs, dim=1).mean()
loss = -(J + entropy_coef * entropy)
```

Sources: [week06_policy_based/reinforce_pytorch.ipynb:356](), [week06_policy_based/reinforce_tensorflow.ipynb:332-333]()

### High Variance Problem

REINFORCE suffers from high variance in the gradient estimates, which can make training unstable. This is because the algorithm uses complete episode returns which can vary significantly. Advanced methods like Actor-Critic try to address this issue by introducing a baseline (typically a value function).

Sources: [week06_policy_based/reinforce_pytorch.ipynb:301-318]()

## Relationship to Other Algorithms

REINFORCE is a foundational algorithm in the policy gradient family. Its variants and extensions include:

```mermaid
graph TD
    A["REINFORCE (Monte-Carlo Policy Gradient)"] --> B["REINFORCE with Baseline"]
    B --> C["Actor-Critic Methods (A2C)"]
    C --> D["Proximal Policy Optimization (PPO)"]
    C --> E["Trust Region Policy Optimization (TRPO)"]
    
    A --> F["Deep Deterministic Policy Gradient (DDPG)"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The main differences:

1. **REINFORCE**: Uses complete episode returns for gradient estimation
2. **REINFORCE with Baseline**: Reduces variance by subtracting a baseline (typically a value function)
3. **Actor-Critic**: Uses TD learning with a value function critic to provide lower-variance gradient estimates
4. **PPO/TRPO**: Add constraints to ensure policy updates don't change the policy too drastically

Sources: [week06_policy_based/reinforce_pytorch.ipynb:6-12]()

## Summary

REINFORCE is a policy gradient algorithm that:

1. Directly optimizes the policy without using a value function
2. Uses Monte Carlo sampling to estimate the policy gradient
3. Updates the policy to increase the probability of actions that led to high returns
4. Suffers from high variance but is simple to implement

Despite its simplicity, REINFORCE can solve many reinforcement learning problems and serves as a foundation for understanding more advanced policy gradient methods.

Sources: [week06_policy_based/reinforce_pytorch.ipynb:6-450](), [week06_policy_based/reinforce_tensorflow.ipynb:7-396]()

---

# Page: Advantage Actor-Critic (A2C)

# Advantage Actor-Critic (A2C)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week06_policy_based/a2c-optional.ipynb](week06_policy_based/a2c-optional.ipynb)
- [week06_policy_based/atari_wrappers.py](week06_policy_based/atari_wrappers.py)
- [week06_policy_based/env_batch.py](week06_policy_based/env_batch.py)
- [week06_policy_based/runners.py](week06_policy_based/runners.py)

</details>



## Purpose and Scope

This document explains the Advantage Actor-Critic (A2C) algorithm implementation in the Practical_RL repository. A2C is a policy gradient method that combines value-based and policy-based approaches for reinforcement learning. It uses an actor (policy) to determine actions and a critic (value function) to evaluate states, reducing variance in policy gradient estimates by using the advantage function.

For basic policy gradient methods like REINFORCE, see [REINFORCE Algorithm](#4.1). For more advanced policy methods like PPO, TRPO, and SAC, see [Advanced Policy Methods](#4.3).

## Algorithm Overview

A2C improves upon basic policy gradient methods by using a value function to reduce variance in the gradient estimates, without introducing bias. The key insight is using the "advantage" function - the difference between the action-value function Q(s,a) and the state-value function V(s) - instead of just returns.

```mermaid
graph TB
    A["Environment"] --> B["State (s)"]
    B --> C["Actor (Policy π)"]
    B --> D["Critic (Value Function V)"]
    C --> E["Action (a)"]
    E --> A
    A --> F["Reward (r)"]
    F --> G["Advantage Computation"]
    D --> G
    G --> H["Policy Update"]
    G --> I["Value Function Update"]
    H --> C
    I --> D
```

*Diagram: A2C Algorithm Flow*

Sources: [week06_policy_based/a2c-optional.ipynb:49-64]()

## Architecture Components

### 1. Environment Setup

The implementation trains on multiple Atari environments running in parallel, using environment wrappers for preprocessing:

```mermaid
flowchart LR
    A["nature_dqn_env"] --> B["ParallelEnvBatch"]
    B --> C["Multiple Atari Environments"]
    
    subgraph "Environment Wrappers"
        D["EpisodicLife"] --> E["FireReset"]
        E --> F["StartWithRandomActions"]
        F --> G["MaxBetweenFrames"]
        G --> H["SkipFrames"]
        H --> I["ImagePreprocessing"]
        I --> J["QueueFrames"]
        J --> K["SwapImageAxes"]
        K --> L["ClipReward"]
    end
    
    C --> D
```

*Diagram: Environment Setup in A2C Implementation*

Sources: [week06_policy_based/atari_wrappers.py:379-418](), [week06_policy_based/env_batch.py:165-244]()

### 2. Actor-Critic Network

The neural network architecture follows the design from the Nature DQN paper but with dual output heads:

```mermaid
flowchart TB
    A["Input\n(4x84x84 image)"] --> B["Conv Layer 1\n32 filters, 8x8, stride 4"]
    B --> C["Conv Layer 2\n64 filters, 4x4, stride 2"]
    C --> D["Conv Layer 3\n64 filters, 3x3, stride 1"]
    D --> E["Flatten"]
    E --> F["Hidden Layer\n512 units"]
    
    F --> G["Policy Head\n(Actor)"]
    F --> H["Value Head\n(Critic)"]
    
    G --> I["Action Logits\n(num_actions units)"]
    H --> J["State Value\n(1 unit)"]
```

*Diagram: Actor-Critic Network Architecture*

Sources: [week06_policy_based/a2c-optional.ipynb:95-111]()

### 3. Policy Implementation

The Policy class wraps the neural network model and handles action selection:

```mermaid
classDiagram
    class Policy {
        +model
        +act(inputs) dict
    }
    
    class act_return {
        +actions: np.ndarray
        +logits: tensor
        +log_probs: tensor
        +values: tensor
    }
    
    Policy --> act_return: returns
```

*Diagram: Policy Class Structure*

Sources: [week06_policy_based/a2c-optional.ipynb:132-141]()

### 4. Trajectory Collection

The `EnvRunner` class handles collecting trajectories from the environment:

```mermaid
flowchart LR
    A["EnvRunner"] --> B["get_next()"]
    B --> C["Collect trajectory\n(nsteps interactions)"]
    C --> D["Apply Transforms\n(ComputeValueTargets,\nMergeTimeBatch)"]
    D --> E["Return processed\ntrajectory"]
```

*Diagram: Trajectory Collection Process*

Sources: [week06_policy_based/runners.py:6-72](), [week06_policy_based/a2c-optional.ipynb:182-188]()

## Implementation Details

### Value Target Computation

Value targets are computed using:

$$\hat{v}(s_t) = \left( \sum_{t'=0}^{T - 1} \gamma^{t'}r_{t+t'} \right) + \gamma^T \hat{v}(s_{t+T})$$

The implementation needs to handle environment resets appropriately:

```python
# Pseudocode for computing value targets
for t in range(nsteps):
    discounted_return = 0
    for i in range(t, nsteps):
        # Add discounted rewards
        discounted_return += gamma**(i-t) * rewards[i]
        if resets[i]:  # Episode ended
            # No bootstrap value
            break
    else:  # Episode didn't end
        # Add bootstrap value
        discounted_return += gamma**(nsteps-t) * bootstrap_value
    
    value_targets[t] = discounted_return
```

Sources: [week06_policy_based/a2c-optional.ipynb:211-223]()

### A2C Loss Functions

The A2C algorithm consists of three main loss components:

1. **Policy Loss**: Uses advantages to update the policy
2. **Value Loss**: Minimizes the difference between value predictions and targets
3. **Entropy Loss**: Encourages exploration by maximizing policy entropy

The total loss is a weighted sum of these components:

$$L = L_{\text{policy}} + c_1 L_{\text{value}} - c_2 L_{\text{entropy}}$$

Where:
- $L_{\text{policy}} = -\log \pi(a|s) \cdot A(s,a)$
- $L_{\text{value}} = \frac{1}{2}(V(s) - \hat{V}(s))^2$
- $L_{\text{entropy}} = \sum_a \pi(a|s) \log \pi(a|s)$

Sources: [week06_policy_based/a2c-optional.ipynb:292-315]()

### Implementation Structure

The A2C class handles the algorithm implementation:

```mermaid
classDiagram
    class A2C {
        +policy
        +optimizer
        +value_loss_coef
        +entropy_coef
        +max_grad_norm
        +policy_loss(trajectory)
        +value_loss(trajectory)
        +loss(trajectory)
        +step(trajectory)
    }
```

*Diagram: A2C Class Structure*

Sources: [week06_policy_based/a2c-optional.ipynb:292-315]()

## Training Process

The training loop follows these steps:

1. Initialize the environment, model, policy, and optimizer
2. Set up the `EnvRunner` with transforms for computing value targets
3. For each iteration:
   - Collect a batch of experiences using `runner.get_next()`
   - Compute the advantage as the difference between value targets and predictions
   - Update the policy and value function using the A2C algorithm
   - Optionally log metrics and save checkpoints

### Optimization Parameters

The recommended optimization settings are:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Optimizer | RMSProp | Optimization algorithm |
| Learning Rate | 7e-4 (linearly decayed to 0) | Step size for optimization |
| Smoothing Constant | 0.99 | α in PyTorch or decay in TensorFlow |
| Epsilon | 1e-5 | For numerical stability |
| Value Loss Coefficient | 0.25 | Weight for value loss |
| Entropy Coefficient | 0.01 | Weight for entropy bonus |
| Max Gradient Norm | 0.5 | For gradient clipping |

Sources: [week06_policy_based/a2c-optional.ipynb:324-342](), [week06_policy_based/a2c-optional.ipynb:292-315]()

## Target Networks and A2C

Unlike DQN, the original A2C algorithm doesn't use target networks. There are several reasons for this:

1. In A2C, actions are selected based on the policy, not using epsilon-greedy exploration which can be sensitive to small errors in function approximation
2. The advantage function $A(s_t, a_t) = Q(s_t, a_t) - V(s_t)$ may help cancel out bias in value approximation
3. Computational efficiency considerations

This is a design choice that differs from value-based methods like DQN but works well for A2C's policy gradient approach.

Sources: [week06_policy_based/a2c-optional.ipynb:371-383]()

## Environment and Preprocessing

The implementation uses extensive environment wrappers to:

1. Preprocess observations (resize, grayscale, frame stacking)
2. Handle lives in Atari games
3. Process rewards (clipping)
4. Skip frames for efficiency
5. Run multiple environments in parallel

These preprocessing steps are crucial for good performance on Atari environments and follow standard practices established in the DQN literature.

Sources: [week06_policy_based/atari_wrappers.py:18-418]()

---

# Page: Advanced Policy Methods

# Advanced Policy Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week09_policy_II/README.md](week09_policy_II/README.md)
- [week09_policy_II/mujoco_wrappers.py](week09_policy_II/mujoco_wrappers.py)
- [week09_policy_II/ppo.ipynb](week09_policy_II/ppo.ipynb)
- [week09_policy_II/seminar_TRPO_pytorch.ipynb](week09_policy_II/seminar_TRPO_pytorch.ipynb)
- [week09_policy_II/seminar_TRPO_tensorflow.ipynb](week09_policy_II/seminar_TRPO_tensorflow.ipynb)
- [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb](week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb)
- [week09_policy_II/td3_and_sac/logger.py](week09_policy_II/td3_and_sac/logger.py)

</details>



This page documents the advanced policy gradient methods implemented in the Practical RL repository, focusing on algorithms that go beyond basic policy optimization. These methods represent state-of-the-art approaches for solving complex reinforcement learning tasks, especially in continuous control domains.

This section covers Proximal Policy Optimization (PPO), Trust Region Policy Optimization (TRPO), and advanced actor-critic methods like Soft Actor-Critic (SAC) and Twin Delayed Deep Deterministic Policy Gradient (TD3). For basic policy gradient methods like REINFORCE and A2C, see [Policy Gradient Methods](#4) and [Advantage Actor-Critic](#4.2).

## Core Concepts and Motivation

Advanced policy methods were developed to address key challenges in reinforcement learning:

1. **Sample Efficiency**: Making better use of collected experience
2. **Stability**: Preventing destructive policy updates
3. **Exploration**: Better handling of the exploration-exploitation tradeoff
4. **Continuous Control**: Effective optimization in continuous action spaces

The following diagram illustrates how these advanced methods relate to basic policy gradient approaches:

```mermaid
flowchart TD
    subgraph "Policy Gradient Methods"
        PG["Basic Policy Gradient\n(REINFORCE)"]
        A2C["Advantage Actor-Critic\n(A2C)"]
        
        PG --> A2C
    end
    
    subgraph "Trust Region Methods"
        TRPO["Trust Region Policy\nOptimization (TRPO)"]
        PPO["Proximal Policy\nOptimization (PPO)"]
        
        TRPO --> PPO
    end
    
    subgraph "Advanced Actor-Critic"
        DDPG["Deep Deterministic\nPolicy Gradient (DDPG)"]
        TD3["Twin Delayed DDPG\n(TD3)"]
        SAC["Soft Actor-Critic\n(SAC)"]
        
        DDPG --> TD3
        DDPG --> SAC
    end
    
    PG ----> TRPO
    A2C ----> PPO
    A2C ----> DDPG
```

Sources: [week09_policy_II/README.md:1-25](). [week09_policy_II/ppo.ipynb:38-49]()

## Proximal Policy Optimization (PPO)

PPO is a policy gradient method that constrains policy updates to prevent overly large changes, resulting in more stable training. PPO was used to train OpenAI Five, which defeated world champions in Dota 2.

### PPO Architecture

```mermaid
graph TD
    subgraph "PPO Algorithm"
        direction TB
        Input["Environment States"] --> PolicyNetwork["Policy Network\n(Actor π_θ)"]
        Input --> ValueNetwork["Value Network\n(Critic V_φ)"]
        
        PolicyNetwork --> Actions["Actions"]
        Actions --> Environment["Environment Interaction"]
        
        Environment --> Rewards["Rewards"]
        Environment --> NextStates["Next States"]
        
        Rewards --> GAEComputation["GAE Computation"]
        NextStates --> GAEComputation
        ValueNetwork --> GAEComputation
        
        GAEComputation --> Advantages["Advantage Estimates"]
        
        Advantages --> PPOLoss["PPO Loss Computation\nClipped Surrogate Objective"]
        PolicyNetwork --> PPOLoss
        
        PPOLoss --> PolicyUpdate["Policy Update"]
        PolicyUpdate --> PolicyNetwork
        
        Advantages --> ValueTargets["Value Targets"]
        ValueNetwork --> ValueLoss["Value Loss Computation"]
        ValueTargets --> ValueLoss
        
        ValueLoss --> ValueUpdate["Value Network Update"]
        ValueUpdate --> ValueNetwork
    end
```

Sources: [week09_policy_II/ppo.ipynb:38-49](), [week09_policy_II/ppo.ipynb:213-234](), [week09_policy_II/ppo.ipynb:449-476]()

### Policy and Value Networks

PPO uses two separate networks:
1. **Policy Network**: Outputs action probabilities or deterministic actions
2. **Value Network**: Estimates the value function V(s)

For continuous control tasks, the policy typically models a multivariate normal distribution with diagonal covariance.

```mermaid
graph TB
    subgraph "PPO Network Architecture"
        direction TB
        State["State Input"] --> PolicyHidden["Policy Hidden Layers\n(MLP with tanh)"]
        State --> ValueHidden["Value Hidden Layers\n(MLP with tanh)"]
        
        PolicyHidden --> MeanOutput["Action Mean"]
        PolicyHidden --> VarOutput["Action Variance"]
        
        MeanOutput --> ActionDistribution["Multivariate Normal\nDistribution"]
        VarOutput --> ActionDistribution
        
        ActionDistribution --> ActionSampling["Action Sampling"]
        ActionDistribution --> LogProb["Log Probability"]
        
        ValueHidden --> ValueOutput["Value Estimate"]
    end
```

Sources: [week09_policy_II/ppo.ipynb:180-234](), [week09_policy_II/ppo.ipynb:277-302]()

### Generalized Advantage Estimation (GAE)

PPO uses GAE to provide better advantage estimates for policy optimization. GAE calculates advantages as an exponentially weighted average of temporal difference errors:

$A_t^{GAE(\gamma, \lambda)} = \sum_{l=0}^{T-1-t} (\gamma\lambda)^l \delta_{t+l}^V$

where $\delta_t^V = r_t + \gamma V(s_{t+1}) - V(s_t)$ is the TD error at step t.

Implementation in the codebase:

```python
class GAE:
    """Generalized Advantage Estimator."""
    def __init__(self, policy, gamma=0.99, lambda_=0.95):
        self.policy = policy
        self.gamma = gamma
        self.lambda_ = lambda_
```

Sources: [week09_policy_II/ppo.ipynb:449-498]()

### PPO Loss Function

PPO's core innovation is the clipped surrogate objective that limits the policy update:

$L_{CLIP}(\theta) = \hat{E}_t[\min(r_t(\theta) \hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon) \hat{A}_t)]$

where $r_t(\theta) = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{old}}(a_t|s_t)}$ is the probability ratio.

The implementation includes both the policy loss and a separate value function loss:

```python
class PPO:
    def __init__(self, policy, optimizer,
               cliprange=0.2,
               value_loss_coef=0.25,
               max_grad_norm=0.5):
        # ...

    def policy_loss(self, trajectory, act):
        # Clipped surrogate objective implementation

    def value_loss(self, trajectory, act):
        # Value function loss implementation
```

Sources: [week09_policy_II/ppo.ipynb:674-757]()

### Training Process

PPO training allows multiple epochs of optimization on the same batch of data, which improves sample efficiency:

```mermaid
graph TD
    subgraph "PPO Training Process"
        direction TB
        StartTraining["Begin Training"] --> CollectTrajectory["Collect Trajectory\nwith Current Policy"]
        CollectTrajectory --> ComputeGAE["Compute GAE\nAdvantages"]
        ComputeGAE --> Buffer["Store in Experience Buffer"]
        
        Buffer --> MinibatchSampling["Sample Minibatches"]
        MinibatchSampling --> OptimizeForEpochs["Optimize for\nMultiple Epochs"]
        
        OptimizeForEpochs --> ComputePolicyLoss["Compute Clipped\nSurrogate Loss"]
        ComputePolicyLoss --> UpdatePolicy["Update Policy"]
        
        OptimizeForEpochs --> ComputeValueLoss["Compute Value Loss"]
        ComputeValueLoss --> UpdateValue["Update Value Function"]
        
        UpdatePolicy --> NextIteration["Next Iteration"]
        UpdateValue --> NextIteration
        
        NextIteration --> CollectTrajectory
    end
```

Sources: [week09_policy_II/ppo.ipynb:540-610](), [week09_policy_II/ppo.ipynb:824-849]()

## Trust Region Policy Optimization (TRPO)

TRPO is a policy gradient method that uses a constraint on the KL divergence between the old and new policies to prevent destructive updates.

### TRPO Architecture

```mermaid
graph TD
    subgraph "TRPO Algorithm"
        direction TB
        State["Environment States"] --> PolicyNetwork["Policy Network π_θ"]
        
        PolicyNetwork --> ActionProbabilities["Action Probabilities"]
        ActionProbabilities --> Environment["Environment Interaction"]
        
        Environment --> Rewards["Rewards"]
        Environment --> NextStates["Next States"]
        
        Rewards --> ReturnCalculation["Cumulative Return\nCalculation"]
        ReturnCalculation --> PolicyGradient["Surrogate Loss\nComputation"]
        
        PolicyNetwork --> PolicyGradient
        PolicyGradient --> FisherMatrix["Fisher Information\nMatrix (FIM)"]
        
        PolicyGradient --> ConjugateGradient["Conjugate Gradient\nOptimization"]
        FisherMatrix --> ConjugateGradient
        
        ConjugateGradient --> SearchDirection["Search Direction"]
        SearchDirection --> LineSearch["Line Search with\nKL Constraint"]
        
        LineSearch --> PolicyUpdate["Policy Update"]
        PolicyUpdate --> PolicyNetwork
    end
```

Sources: [week09_policy_II/seminar_TRPO_pytorch.ipynb:27-33](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:82-156]()

### Natural Policy Gradient

TRPO uses the natural policy gradient, which accounts for the curvature of the policy parameter space. This is implemented using the Fisher Information Matrix and conjugate gradient optimization.

```mermaid
graph TD
    subgraph "Natural Policy Gradient Computation"
        direction TB
        PolicyParams["Policy Parameters θ"] --> ComputeGradient["Compute Policy Gradient g"]
        PolicyParams --> ComputeFIM["Compute Fisher\nInformation Matrix F"]
        
        ComputeGradient --> ConjugateGradient["Solve F·x = g\nusing Conjugate Gradient"]
        ComputeFIM --> ConjugateGradient
        
        ConjugateGradient --> NaturalGradient["Natural Gradient\nStep Direction"]
        NaturalGradient --> StepSize["Compute Appropriate\nStep Size"]
        
        StepSize --> LineSearch["Line Search with\nKL Constraint"]
        LineSearch --> UpdatedParams["Updated Policy\nParameters θ'"]
    end
```

Sources: [week09_policy_II/seminar_TRPO_pytorch.ipynb:319-407](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:480-512]()

### KL Divergence Constraint

TRPO enforces a constraint on the KL divergence between the old and new policies:

$D_{KL}(\pi_{\theta_{old}} || \pi_{\theta}) \leq \delta$

This is implemented as:

```python
def get_kl(agent, observations, actions, cumulative_returns, old_probs):
    """
    Computes KL-divergence between network policy and old policy
    """
    # Computation of KL divergence between policy distributions
```

Sources: [week09_policy_II/seminar_TRPO_pytorch.ipynb:330-408]()

### Conjugate Gradient and Line Search

TRPO uses conjugate gradient to efficiently compute the natural gradient direction:

```python
def conjugate_gradient(f_Ax, b, cg_iters=10, residual_tol=1e-10):
    """
    This method solves system of equation Ax=b using an iterative method called conjugate gradients
    """
```

Line search ensures the policy update satisfies the KL constraint:

```python
def linesearch(f, x, fullstep, max_kl, max_backtracks=10, backtrack_coef=0.5):
    """
    Linesearch finds the best parameters of neural networks in the direction of fullstep contrainted by KL divergence.
    """
```

Sources: [week09_policy_II/seminar_TRPO_pytorch.ipynb:452-468](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:487-511]()

### TRPO Training Loop

The main TRPO training loop involves collecting trajectories, computing policy gradients, performing natural gradient updates, and updating the policy with line search:

```python
# Main TRPO loop
for i in count(1):
    # Generate rollouts
    paths = rollout(env, agent)
    
    # Update policy using TRPO
    loss, kl = update_step(agent, observations, actions, returns, old_probs, max_kl)
```

Sources: [week09_policy_II/seminar_TRPO_pytorch.ipynb:541-616](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:634-671]()

## Continuous Control Methods: SAC and TD3

Soft Actor-Critic (SAC) and Twin Delayed DDPG (TD3) are state-of-the-art off-policy algorithms for continuous control.

```mermaid
graph TD
    subgraph "Advanced Actor-Critic Architecture"
        direction TB
        State["State Input"] --> Actor["Actor Network"]
        State --> Critic1["Critic Network 1"]
        State --> Critic2["Critic Network 2"]
        
        Actor --> Action["Action"]
        
        Action --> Critic1
        Action --> Critic2
        State --> Critic1
        State --> Critic2
        
        Critic1 --> QValue1["Q-Value 1"]
        Critic2 --> QValue2["Q-Value 2"]
        
        QValue1 --> MinQ["Min(Q1, Q2)"]
        QValue2 --> MinQ
        
        MinQ --> ActorUpdate["Actor Update"]
        MinQ --> CriticTarget["Critic Target"]
        
        ActorUpdate --> Actor
    end
```

Sources: [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:31-46](), [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:211-244]()

### Key Components of Both Algorithms

Both SAC and TD3 share some key elements:
1. Off-policy learning with experience replay
2. Actor-critic architecture
3. Twin critics to reduce overestimation bias
4. Target networks with soft updates

### Twin Delayed DDPG (TD3)

TD3 is a deterministic policy gradient algorithm with three key improvements over DDPG:
1. **Twin Critics**: Uses two Q-networks and takes the minimum to reduce overestimation bias
2. **Delayed Policy Updates**: Updates the policy less frequently than the critic
3. **Target Policy Smoothing**: Adds clipped noise to target actions to make the algorithm more robust

```python
class TD3_Actor(nn.Module):
    def __init__(self, state_dim, action_dim):
        # Deterministic policy implementation
        
    def get_action(self, states, std_noise=0.1):
        # Used for data collection with exploration noise
        
    def get_best_action(self, states):
        # Used for policy optimization
        
    def get_target_action(self, states, std_noise=0.2, clip_eta=0.5):
        # Used for target computation with clipped noise
```

Sources: [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:271-322]()

### Soft Actor-Critic (SAC)

SAC is a stochastic policy gradient algorithm that incorporates entropy maximization for better exploration:
1. **Entropy Regularization**: Encourages exploration by maximizing entropy
2. **Stochastic Policy**: Models a Gaussian policy for better exploration
3. **Reparameterization Trick**: For efficient gradient computation

```python
class SAC_Actor(nn.Module):
    def __init__(self, state_dim, action_dim):
        # Stochastic policy implementation
    
    def apply(self, states):
        # Samples actions and returns log probabilities
        
    def get_action(self, states):
        # Used for environment interaction
```

Sources: [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:330-395]()

### Target Computation and Critic Update

Both algorithms use target networks for stable training, with SAC adding entropy regularization:

```python
def compute_critic_target(rewards, next_states, is_done):
    '''
    Important: use target networks for this method!
    '''
    with torch.no_grad():
        # For TD3: min of twin target Q-values with clipped noise
        # For SAC: min of twin target Q-values minus entropy term
```

Sources: [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:726-774]()

### Actor Optimization

The actor is optimized differently in each algorithm:

```python
def compute_actor_loss(states):
    '''
    Returns actor loss on batch of states
    '''
    # For TD3: Maximize Q(s, π(s))
    # For SAC: Maximize Q(s, π(s)) - α * log π(a|s)
```

Sources: [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:790-812]()

### Training Loop

The training loop involves experience collection, target computation, and separate updates for critics and actor:

```mermaid
graph TD
    subgraph "SAC/TD3 Training Loop"
        direction TB
        StartTraining["Begin Training"] --> CollectExperience["Collect Experience\nwith Exploration"]
        CollectExperience --> StoreInReplay["Store in\nExperience Replay"]
        
        StoreInReplay --> SampleBatch["Sample Batch\nfrom Buffer"]
        SampleBatch --> ComputeTargets["Compute Q-Value\nTargets"]
        
        ComputeTargets --> UpdateCritic1["Update Critic 1"]
        ComputeTargets --> UpdateCritic2["Update Critic 2"]
        
        UpdateCritic1 --> CheckPolicyUpdate["Policy Update\nFrequency Check"]
        UpdateCritic2 --> CheckPolicyUpdate
        
        CheckPolicyUpdate -->|"TD3: Every n steps\nSAC: Every step"| UpdateActor["Update Actor"]
        
        UpdateActor --> UpdateTargetNetworks["Update Target\nNetworks"]
        CheckPolicyUpdate -->|"Skip"| NextIteration["Next Iteration"]
        
        UpdateTargetNetworks --> NextIteration
        NextIteration --> CollectExperience
    end
```

Sources: [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:850-894]()

## Algorithm Comparison

### Key Properties

| Algorithm | Policy Type | Learning Type | Sample Efficiency | Implementation Complexity | Continuous Actions |
|-----------|-------------|---------------|-------------------|---------------------------|-------------------|
| PPO | Stochastic | On-policy | Medium | Medium | Yes |
| TRPO | Stochastic | On-policy | Low | High | Yes |
| TD3 | Deterministic | Off-policy | High | Medium | Yes |
| SAC | Stochastic | Off-policy | High | Medium | Yes |

Sources: [week09_policy_II/README.md:1-25](), [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:31-46]()

### When to Use Each Algorithm

- **PPO**: Good general-purpose algorithm, easier to implement than TRPO, works well across many environments
- **TRPO**: When stability of learning is critical and computational complexity is not a concern
- **TD3**: For continuous control tasks when sample efficiency is important and deterministic policies are acceptable
- **SAC**: For continuous control tasks requiring good exploration and sample efficiency

Sources: [week09_policy_II/README.md:1-25](), [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:31-46]()

## Implementation Tips

1. **Hyperparameter Sensitivity**:
   - PPO: `cliprange`, `gamma`, `lambda_` parameters are critical
   - TRPO: `max_kl` parameter controls update size
   - SAC: Temperature parameter `alpha` balances exploration vs. exploitation
   - TD3: Noise parameters and policy update frequency need tuning

2. **Normalization**:
   - Normalize observations and rewards for stability
   - Normalize advantages in PPO and TRPO

3. **Twin Critics**:
   - When using SAC or TD3, the twin critic architecture is crucial for preventing overestimation bias

Sources: [week09_policy_II/ppo.ipynb:613-634](), [week09_policy_II/seminar_TRPO_pytorch.ipynb:396-408](), [week09_policy_II/td3_and_sac/hw-continuous-control_pytorch.ipynb:592-596]()

---

# Page: Exploration Techniques

# Exploration Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week03_model_free/README.md](week03_model_free/README.md)
- [week05_explore/README.md](week05_explore/README.md)
- [week05_explore/deep_see.png](week05_explore/deep_see.png)
- [week05_explore/q_learning_agent.py](week05_explore/q_learning_agent.py)
- [week05_explore/replay_buffer.py](week05_explore/replay_buffer.py)
- [week05_explore/week5.ipynb](week05_explore/week5.ipynb)
- [week07_seq2seq/README.md](week07_seq2seq/README.md)
- [week07_seq2seq/practice_tf.ipynb](week07_seq2seq/practice_tf.ipynb)
- [week07_seq2seq/practice_torch.ipynb](week07_seq2seq/practice_torch.ipynb)
- [week10_planning/README.md](week10_planning/README.md)

</details>



This page documents the exploration techniques implemented in the Practical RL codebase. Exploration techniques are strategies used in reinforcement learning to balance between exploiting current knowledge and exploring new possibilities. For information about value-based methods, see [Value Iteration and Q-Learning](#2.3), and for policy gradient methods, see [Policy Gradient Methods](#4).

## Overview of Exploration-Exploitation Dilemma

In reinforcement learning, an agent must balance two competing objectives:
- **Exploitation**: Using existing knowledge to maximize rewards
- **Exploration**: Gathering new information that might improve future decisions

Without adequate exploration, agents may get stuck in suboptimal solutions. Without enough exploitation, agents waste resources trying suboptimal actions when better ones are known.

```mermaid
flowchart TD
    A["Reinforcement Learning Agent"] --> B["Exploration-Exploitation Dilemma"]
    B --> C["Exploitation\n(Use what we know)"]
    B --> D["Exploration\n(Learn more)"]
    
    C --> E["Higher immediate reward"]
    D --> F["Better long-term policy"]
    
    G["Exploration Techniques"] --> H["Multi-Armed Bandits"]
    G --> I["MDP Exploration"]
    
    H --> J["Epsilon-Greedy"]
    H --> K["UCB"]
    H --> L["Thompson Sampling"]
    
    I --> M["Epsilon-Greedy Q-Learning"]
    I --> N["Reward Shaping"]
    I --> O["Curiosity-Driven"]
```

Sources: [week05_explore/week5.ipynb:153-191](). [week05_explore/README.md:1-31]()

## Multi-Armed Bandits

The multi-armed bandit problem represents a simplified scenario where an agent must repeatedly choose between different actions (arms) with unknown reward distributions. This serves as a fundamental testbed for exploration strategies.

### Bernoulli Bandit Environment

The codebase implements a `BernoulliBandit` class that simulates a bandit with arms that produce binary rewards (0 or 1) with unknown probabilities.

```mermaid
classDiagram
    class BernoulliBandit {
        -_probs: array
        +action_count(): int
        +pull(action): float
        +optimal_reward(): float
        +action_value(action): float
    }
    
    class AbstractAgent {
        +init_actions(n_actions)
        +get_action(): int
        +update(action, reward)
    }
    
    AbstractAgent <|-- RandomAgent
    AbstractAgent <|-- EpsilonGreedyAgent
    AbstractAgent <|-- UCBAgent
    AbstractAgent <|-- ThompsonSamplingAgent
    
    BernoulliBandit -- AbstractAgent : interacts with >
```

Sources: [week05_explore/week5.ipynb:194-226](). [week05_explore/week5.ipynb:227-267]()

### Epsilon-Greedy Strategy

The epsilon-greedy strategy balances exploration and exploitation by:
- With probability ε: Choose a random action (exploration)
- With probability 1-ε: Choose the best action according to current estimates (exploitation)

Implementation in the codebase:

```python
def get_action(self):
    if np.random.random() < self._epsilon:
        return np.random.randint(len(self._successes))  # Explore
    else:
        return np.argmax(self._successes / (self._successes + self._failures + 0.1))  # Exploit
```

Sources: [week05_explore/week5.ipynb:273-312](). [week05_explore/q_learning_agent.py:87-112]()

### UCB (Upper Confidence Bound)

UCB balances exploration and exploitation by selecting actions that maximize the sum of:
1. Current estimate of the action's value
2. A bonus that encourages exploration of less-frequent actions

The formula used is:
`UCB(a) = Q(a) + c * sqrt(log(t) / N(a))`

Where:
- Q(a) is the estimated value of action a
- t is the total number of actions taken so far
- N(a) is the number of times action a has been taken
- c is a parameter controlling exploration

Implementation in the codebase:

```python
def get_action(self):
    pulls = self._successes + self._failures + 0.1
    return np.argmax(self._successes / pulls + np.sqrt(2 * np.log(self._total_pulls + 0.1) / pulls))
```

Sources: [week05_explore/week5.ipynb:318-354]()

### Thompson Sampling

Thompson sampling takes a Bayesian approach to exploration by:
1. Maintaining a probability distribution over the possible reward probabilities for each action
2. Sampling from these distributions
3. Selecting the action with the highest sampled value

Implementation in the codebase:

```python
def get_action(self):
    return np.argmax(np.random.beta(self._successes + 1, self._failures + 1))
```

Sources: [week05_explore/week5.ipynb:360-394]()

### Performance Comparison

The codebase includes functionality to measure regret (the difference between rewards received by an optimal strategy and the actual strategy) to compare different exploration techniques.

```mermaid
graph LR
    A["Regret Comparison"] --> B["RandomAgent\n(High Regret)"]
    A --> C["EpsilonGreedyAgent\n(Medium-High Regret)"]
    A --> D["UCBAgent\n(Medium-Low Regret)"]
    A --> E["ThompsonSamplingAgent\n(Low Regret)"]
    
    F["Key Metrics"] --> G["Cumulative Regret"]
    F --> H["Average Reward"]
    F --> I["Best Arm Identification"]
```

Sources: [week05_explore/week5.ipynb:396-442](). [week05_explore/week5.ipynb:443-457]()

## Exploration in Markov Decision Processes (MDPs)

MDPs extend beyond simple bandits to sequential decision-making problems where actions affect both immediate rewards and future states.

### Epsilon-Greedy Q-Learning

The Q-learning agent in the codebase uses epsilon-greedy exploration to balance exploration and exploitation in MDPs:

```python
def get_action(self, state):
    possible_actions = self.get_legal_actions(state)
    
    if len(possible_actions) == 0:
        return None
        
    epsilon = self.epsilon
    
    if np.random.rand() < epsilon:
        return np.random.choice(possible_actions)  # Explore
    
    return self.get_best_action(state)  # Exploit
```

The agent updates Q-values using the standard Q-learning update rule:

```python
def update(self, state, action, reward, next_state, done):
    gamma = self.discount
    learning_rate = self.alpha
    
    q = reward + gamma * (1 - done) * self.get_value(next_state)
    q = (1 - learning_rate) * self.get_qvalue(state, action) + learning_rate * q
    
    self.set_qvalue(state, action, q)
```

Sources: [week05_explore/q_learning_agent.py:7-112](). [week05_explore/week5.ipynb:1152-1264]()

### Experience Replay

Experience replay improves learning efficiency by:
1. Storing transitions (state, action, reward, next_state, done) in a replay buffer
2. Sampling random batches from this buffer for training
3. Breaking correlations between sequential experiences

The `ReplayBuffer` class in the codebase implements this functionality:

```mermaid
classDiagram
    class ReplayBuffer {
        -_storage: list
        -_maxsize: int
        -_next_idx: int
        +add(obs_t, action, reward, obs_tp1, done)
        +sample(batch_size): tuple
    }
    
    class QLearningAgent {
        +update(state, action, reward, next_state, done)
    }
    
    QLearningAgent --> ReplayBuffer : uses >
```

Sources: [week05_explore/replay_buffer.py:1-75](). [week05_explore/week5.ipynb:1265-1308]()

### Reward Shaping

Reward shaping adds auxiliary rewards to guide exploration, particularly useful in sparse-reward environments. Common forms include:

1. **State visitation counts**:
   - Track how often each state is visited
   - Provide bonus rewards for less-visited states
   
2. **Novelty-based exploration**:
   - Measure the "novelty" of a state
   - Reward exploring novel states

Implementation typically involves modifying the reward function:

```python
def shaped_reward(original_reward, state, next_state):
    # Add exploration bonus based on state visitation counts
    exploration_bonus = 1.0 / sqrt(state_visit_counts[next_state] + 1)
    return original_reward + exploration_bonus
```

Sources: [week05_explore/week5.ipynb:1309-1378]()

### Curiosity-Driven Exploration

Curiosity-driven exploration generates intrinsic rewards based on an agent's ability to predict the consequences of its actions. The core idea is:

1. Train a model to predict state transitions
2. Use prediction errors as intrinsic rewards
3. Encourage the agent to seek experiences that its current knowledge cannot predict well

```mermaid
flowchart TD
    A["Agent"] --> B["Actions"]
    B --> C["Environment"]
    C --> D["External Reward"]
    C --> E["Next State"]
    
    E --> F["Prediction Model"]
    F --> G["Predicted Next State"]
    
    E -- "Compare" --> G
    H["Prediction Error"] --> I["Intrinsic Reward"]
    
    D --> J["Total Reward"]
    I --> J
    
    J --> A
```

Sources: [week05_explore/week5.ipynb:1379-1565]()

### Random Network Distillation

Random Network Distillation (RND) is a more advanced curiosity-driven exploration technique that:

1. Uses a fixed, randomly initialized target network to generate embeddings of states
2. Trains a predictor network to match these embeddings
3. Uses the prediction error as an intrinsic reward signal

This technique avoids some pitfalls of standard prediction-error approaches, like the "noisy TV problem" where agents get stuck watching unpredictable noise.

Sources: [week05_explore/week5.ipynb:1566-1622]()

## Applications and Advanced Techniques

### Exploration in Deep Reinforcement Learning

In deep RL, exploration techniques need to scale to high-dimensional state spaces:

1. **Parameter space noise**: Adding noise to the agent's parameters rather than actions
2. **Bootstrapped DQN**: Maintaining multiple value function heads to represent uncertainty
3. **Noisy Networks**: Adding noise to network parameters for state-dependent exploration

### Integration with Planning Algorithms

Exploration techniques can be integrated with planning algorithms like Monte Carlo Tree Search (MCTS):

```mermaid
flowchart TD
    A["Monte Carlo Tree Search"] --> B["Selection\n(UCB)"]
    B --> C["Expansion"]
    C --> D["Simulation"]
    D --> E["Backpropagation"]
    E --> B
    
    F["Exploration Parameters"] --> B
    F --> D
```

MCTS uses the UCB formula for tree exploration, balancing the exploitation of promising moves with the exploration of less-visited branches.

Sources: [week10_planning/README.md:1-27]()

### Exploration in Sequential Decision Problems

For sequence-to-sequence learning problems (like those in week07), exploration techniques help find optimal sequences:

1. **Self-critical sequence training**: Using the model's own outputs during training as a baseline
2. **Beam search with exploration**: Modifying beam search to include some randomness

Sources: [week07_seq2seq/practice_tf.ipynb:32-62](). [week07_seq2seq/practice_torch.ipynb:7-31]()

## Summary of Exploration Techniques

| Technique | Environment | Key Idea | Advantages | Disadvantages |
|-----------|-------------|----------|------------|--------------|
| Epsilon-Greedy | Bandits, MDPs | Random action with probability ε | Simple, effective | Uniform exploration regardless of uncertainty |
| UCB | Bandits | Optimism in the face of uncertainty | Provably efficient | Requires careful tuning of exploration constant |
| Thompson Sampling | Bandits | Bayesian posterior sampling | Natural uncertainty handling | Requires maintaining distributions |
| Count-based Exploration | MDPs | Reward novelty based on visit counts | Simple, intuitive | Struggles in large state spaces |
| Curiosity-driven | MDPs | Reward prediction errors | Works in sparse reward settings | Can focus on irrelevant details |
| RND | MDPs | Prediction error of random features | Robust to stochasticity | Computational overhead |
| Experience Replay | MDPs | Sample from past experiences | Breaks correlations | Memory intensive |

Sources: [week05_explore/README.md:1-31](). [week05_explore/week5.ipynb:153-191]()

---

# Page: Multi-Armed Bandits

# Multi-Armed Bandits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week03_model_free/README.md](week03_model_free/README.md)
- [week05_explore/week5.ipynb](week05_explore/week5.ipynb)
- [week07_seq2seq/README.md](week07_seq2seq/README.md)
- [week07_seq2seq/practice_tf.ipynb](week07_seq2seq/practice_tf.ipynb)
- [week07_seq2seq/practice_torch.ipynb](week07_seq2seq/practice_torch.ipynb)
- [week10_planning/README.md](week10_planning/README.md)

</details>



This page documents the implementation and theory of multi-armed bandit algorithms in the Practical_RL codebase. Multi-armed bandits represent a fundamental class of problems in reinforcement learning that address the exploration-exploitation dilemma. While lacking state transitions of full Markov Decision Processes (MDPs), bandits provide the foundation for understanding exploration strategies that are essential in more complex reinforcement learning scenarios. For more advanced exploration techniques in MDPs, see [Exploration Techniques](#5).

## Problem Formulation

The multi-armed bandit problem is named after casino slot machines (one-armed bandits), but with multiple arms instead of just one. The agent faces a set of actions (arms), each associated with an unknown reward distribution. The objective is to maximize the cumulative reward over time by balancing exploration (trying different arms to learn about their distributions) and exploitation (choosing the arms that are believed to give the highest reward).

```mermaid
graph LR
    A["Agent"] -- "Pull Arm k" --> B["Bandit Environment"]
    B -- "Reward r ~ p(r|k)" --> A
    A -- "Update Estimates" --> A
    
    subgraph "Simulation Components"
        C["BernoulliBandit Class"] -.-> B
        D["AbstractAgent Class"] -.-> A
    end
```

In the specific implementation, we focus on the Bernoulli bandit, where each arm produces a 1.0 reward with probability θₖ (0 ≤ θₖ ≤ 1) and 0 otherwise. The agent's objective is to minimize regret over a fixed number T of action selections:

ρ = T·θ* - Σ_{t=1}^T θ_{a_t}

Where θ* = max_k{θ_k} is the maximum reward probability across all arms, and θ_{a_t} is the reward probability of the chosen action a_t at each step.

Sources: [week05_explore/week5.ipynb:171-185]()

## Implementation Architecture

The codebase implements the bandit environment and several exploration strategies. The core classes are:

### Environment: BernoulliBandit

```python
class BernoulliBandit:
    def __init__(self, n_actions=5):
        self._probs = np.random.random(n_actions)  # Random reward probabilities

    @property
    def action_count(self):
        return len(self._probs)

    def pull(self, action):
        if np.any(np.random.random() > self._probs[action]):
            return 0.0
        return 1.0

    def optimal_reward(self):
        return np.max(self._probs)

    def action_value(self, action):
        return self._probs[action]
```

Sources: [week05_explore/week5.ipynb:194-223]()

### Agent Base Class

```python
class AbstractAgent(metaclass=ABCMeta):
    def init_actions(self, n_actions):
        self._successes = np.zeros(n_actions)
        self._failures = np.zeros(n_actions)
        self._total_pulls = 0

    @abstractmethod
    def get_action(self):
        pass

    def update(self, action, reward):
        self._total_pulls += 1
        if reward == 1:
            self._successes[action] += 1
        else:
            self._failures[action] += 1
```

Sources: [week05_explore/week5.ipynb:233-261]()

```mermaid
graph TD
    A["AbstractAgent"] --> B["init_actions()"]
    A --> C["get_action() <abstract>"]
    A --> D["update(action, reward)"]
    
    A --> E["RandomAgent"]
    A --> F["EpsilonGreedyAgent"]
    A --> G["UCBAgent"]
    A --> H["ThompsonSamplingAgent"]
    
    I["BernoulliBandit"] --> J["action_count()"]
    I --> K["pull(action)"]
    I --> L["optimal_reward()"]
    I --> M["action_value(action)"]
```

Sources: [week05_explore/week5.ipynb:233-266](), [week05_explore/week5.ipynb:300-312](), [week05_explore/week5.ipynb:350-353](), [week05_explore/week5.ipynb:391-393]()

## Exploration Strategies

### Epsilon-Greedy Agent

The epsilon-greedy strategy balances exploration and exploitation by:
- Choosing a random action with probability ε (exploration)
- Choosing the action with highest estimated value with probability 1-ε (exploitation)

```python
class EpsilonGreedyAgent(AbstractAgent):
    def __init__(self, epsilon=0.01):
        self._epsilon = epsilon

    def get_action(self):
        if np.random.random() < self._epsilon:
            return np.random.randint(len(self._successes))
        else:
            return np.argmax(self._successes / (self._successes + self._failures + 0.1))
```

The algorithm updates its estimates of each arm's expected reward and gradually focuses on the best-performing arms while maintaining some exploration.

Sources: [week05_explore/week5.ipynb:273-292](), [week05_explore/week5.ipynb:300-312]()

### UCB (Upper Confidence Bound) Agent

UCB is a deterministic algorithm that handles the exploration-exploitation trade-off by selecting actions based on both their estimated value and the uncertainty in that estimation:

```python
class UCBAgent(AbstractAgent):
    def get_action(self):
        pulls = self._successes + self._failures + 0.1
        return np.argmax(self._successes / pulls + np.sqrt(2 * np.log(self._total_pulls + 0.1) / pulls))
```

For each arm k, UCB calculates:
w_k = μ_k + √(2log(t) / n_k)

Where μ_k is the estimated mean reward, t is the total number of pulls so far, and n_k is the number of times arm k has been pulled.

Sources: [week05_explore/week5.ipynb:319-353]()

### Thompson Sampling

Thompson sampling is a Bayesian approach that:
1. Maintains a Beta distribution for each arm's reward probability
2. Samples from these distributions
3. Chooses the arm with the highest sampled value

```python
class ThompsonSamplingAgent(AbstractAgent):
    def get_action(self):
        return np.argmax(np.random.beta(self._successes + 1, self._failures + 1))
```

The Beta distribution serves as a natural prior for Bernoulli bandits, as it represents the uncertainty about the true reward probability of each arm.

Sources: [week05_explore/week5.ipynb:362-393]()

```mermaid
graph LR
    subgraph "Decision Process by Strategy"
        A["Epsilon-Greedy"] --> A1["Random with probability ε<br>Best with probability 1-ε"]
        B["UCB"] --> B1["Choose arm with highest<br>mean + uncertainty bonus"]
        C["Thompson Sampling"] --> C1["Sample from Beta distributions<br>Choose arm with highest sample"]
    end
    
    subgraph "Information Used"
        A1 --> D1["Simple reward estimates"]
        B1 --> D2["Reward estimates + pull counts"]
        C1 --> D3["Full posterior distributions"]
    end
```

Sources: [week05_explore/week5.ipynb:300-393]()

## Evaluation Framework

The codebase includes a framework for evaluating different bandit algorithms by computing their regret:

```python
def get_regret(env, agents, n_steps=5000, n_trials=50):
    scores = OrderedDict({
        agent.name: [0.0 for step in range(n_steps)] for agent in agents
    })

    for trial in range(n_trials):
        env.reset()
        for a in agents:
            a.init_actions(env.action_count)

        for i in range(n_steps):
            optimal_reward = env.optimal_reward()

            for agent in agents:
                action = agent.get_action()
                reward = env.pull(action)
                agent.update(action, reward)
                scores[agent.name][i] += optimal_reward - env.action_value(action)

    for agent in agents:
        scores[agent.name] = np.cumsum(scores[agent.name]) / n_trials

    return scores
```

This function runs multiple trials, computes the regret (difference between optimal and actual reward) at each step, and returns the cumulative regret over time.

Sources: [week05_explore/week5.ipynb:401-441]()

## Strategy Comparison

| Strategy | Exploration Mechanism | Advantages | Limitations |
|----------|----------------------|------------|-------------|
| Epsilon-Greedy | Random exploration with fixed probability | Simple to implement, intuitive | Parameter ε needs tuning, uniform exploration regardless of uncertainty |
| UCB | Deterministic exploration based on uncertainty | No randomness, theoretical guarantees | May over-explore in some cases, sensitive to scale of rewards |
| Thompson Sampling | Probabilistic exploration based on posterior uncertainty | Often performs well in practice, adapts exploration to uncertainty | More computationally intensive, requires proper priors |

The effectiveness of these strategies is typically visualized by plotting cumulative regret over time:

```python
def plot_regret(agents, scores):
    for agent in agents:
        plt.plot(scores[agent.name])
    plt.legend([agent.name for agent in agents])
    plt.ylabel("regret")
    plt.xlabel("steps")
    plt.show()
```

Sources: [week05_explore/week5.ipynb:401-441]()

## Extensions and Applications

### Nonstationary Bandits

The codebase supports nonstationary bandits through the `step()` and `reset()` methods in the `BernoulliBandit` class, allowing for scenarios where reward distributions change over time. This is particularly relevant in real-world applications where the environment dynamics might shift.

Sources: [week05_explore/week5.ipynb:222-224]()

### Real-World Applications

Multi-armed bandits have numerous practical applications, including:
- Clinical trials - testing different treatments to find the most effective one
- Website optimization - testing different layouts or features to maximize user engagement
- Online advertising - selecting ads to display to maximize click-through rates
- Resource allocation - deciding how to distribute limited resources among competing projects

Sources: [week05_explore/week5.ipynb:183-185]()

## Relation to Full Reinforcement Learning

Multi-armed bandits represent a simplified reinforcement learning problem without state transitions. The exploration strategies developed for bandits (ε-greedy, UCB, Thompson sampling) can be extended to full reinforcement learning settings. The exploration-exploitation trade-off remains a core challenge in both contexts, though in full RL, the agent must also consider long-term consequences of actions.

For more advanced exploration techniques in full MDPs, see [Exploration in MDP](#5.2).

---

# Page: Advanced Exploration Strategies

# Advanced Exploration Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week03_model_free/README.md](week03_model_free/README.md)
- [week05_explore/week5.ipynb](week05_explore/week5.ipynb)
- [week07_seq2seq/README.md](week07_seq2seq/README.md)
- [week07_seq2seq/practice_tf.ipynb](week07_seq2seq/practice_tf.ipynb)
- [week07_seq2seq/practice_torch.ipynb](week07_seq2seq/practice_torch.ipynb)
- [week10_planning/README.md](week10_planning/README.md)

</details>



This document covers advanced techniques for exploration in reinforcement learning beyond basic strategies like ε-greedy. These methods help agents effectively balance exploration and exploitation when faced with uncertainty. For basic exploration approaches like ε-greedy, see [Basic Exploration Methods](#5.1). For exploration specifically in Q-learning, see [Q-Learning with Exploration](#5.3).

## Overview of Exploration Challenges

The exploration-exploitation dilemma is a fundamental challenge in reinforcement learning: agents must decide whether to exploit current knowledge to maximize immediate rewards or explore to gather more information that may lead to better long-term returns. Advanced exploration strategies provide sophisticated approaches to address this challenge.

```mermaid
flowchart TD
    subgraph "Exploration-Exploitation Dilemma"
        A["Exploration"] -- "Discover better policies" --> D["Balance"]
        B["Exploitation"] -- "Maximize known rewards" --> D
    end
    
    subgraph "Advanced Strategies" 
        D --> E["Bandit Algorithms"]
        D --> F["Curiosity-Driven"]
        D --> G["UCB Methods"]
        D --> H["Thompson Sampling"]
        D --> I["Reward Shaping"]
    end
```

Sources: [week05_explore/week5.ipynb:155-166]()

## Multi-Armed Bandit Algorithms

Before diving into more complex methods, it's important to understand advanced approaches for the multi-armed bandit problem, which forms the foundation for many exploration strategies.

### Upper Confidence Bound (UCB)

The UCB algorithm addresses the exploration-exploitation trade-off by selecting actions that maximize an upper confidence bound on the potential reward. UCB algorithms prioritize actions with both high expected rewards and high uncertainty.

```mermaid
flowchart TD
    A["Select action with highest UCB score"] --> B["Compute UCB for each action k:"]
    B --> C["UCB(k) = Q(k) + c√(log(t)/N(k))"]
    C --> D["Q(k): estimated value\nN(k): number of pulls\nt: total pulls\nc: exploration parameter"]
    D --> E["Take action with highest UCB"]
    E --> F["Update estimates"]
    F --> A
```

The UCB1 algorithm formula is:

$$w_k = \frac{\alpha_k}{\alpha_k + \beta_k} + \sqrt{\frac{2\log(t)}{\alpha_k + \beta_k}}$$

Where:
- $\alpha_k$ and $\beta_k$ represent successful and failed attempts
- $t$ is the total number of attempts so far

In code, this is implemented as:

```python
def get_action(self):
    pulls = self._successes + self._failures + 0.1
    return np.argmax(self._successes / pulls + np.sqrt(2 * np.log(self._total_pulls + 0.1) / pulls))
```

Sources: [week05_explore/week5.ipynb:320-353]()

### Thompson Sampling

Thompson sampling is a Bayesian approach to exploration that maintains a probability distribution over the expected reward of each action. The algorithm selects actions by sampling from these distributions and choosing the action with the highest sample.

For Bernoulli bandits, Thompson sampling uses the Beta distribution:

```mermaid
flowchart TD
    A["For each action k"] --> B["Sample θₖ ~ Beta(αₖ, βₖ)"]
    B --> C["Choose action with max sampled θₖ"]
    C --> D["Observe reward r"]
    D --> E["Update αₖ, βₖ based on reward"]
    E --> A
```

The implementation is elegantly simple:

```python
def get_action(self):
    return np.argmax(np.random.beta(self._successes + 1, self._failures + 1))
```

Thompson sampling can outperform UCB in practice, especially for problems with noisy rewards or non-stationary environments.

Sources: [week05_explore/week5.ipynb:362-394]()

## Exploration in Full MDPs

Beyond bandits, we explore strategies for full Markov Decision Processes (MDPs) that require more sophisticated approaches.

### Epsilon-Greedy Q-learning

While ε-greedy is a simple baseline, it's worth noting that in the context of MDPs, a key limitation is that it selects random actions with equal probability regardless of their potential value or uncertainty.

### Reward Shaping

Reward shaping modifies the reward function to encourage exploration behavior while preserving the optimal policy. The shaped reward function is defined as:

$$ R'(s, a, s') = R(s, a, s') + F(s, a, s') $$

Where F is a potential-based function that satisfies certain conditions to ensure policy invariance:

$$ F(s, a, s') = \gamma \Phi(s') - \Phi(s) $$

Reward shaping can be particularly useful in sparse reward environments by providing intermediate guidance signals.

Sources: [week05_explore/week5.ipynb:162-163]()

### Curiosity-Driven Exploration

Intrinsic motivation through curiosity is a powerful exploration strategy that encourages agents to visit states they are uncertain about.

```mermaid
flowchart LR
    A["Environment"] --> |"State s"| B["Agent"]
    B --> |"Action a"| A
    A --> |"Extrinsic reward r_e"| C["Reward Function"]
    D["Curiosity Module"] --> |"Intrinsic reward r_i"| C
    B --> |"State s"| D
    C --> |"Total reward r = r_e + r_i"| B
```

The curiosity mechanism can be implemented in several ways:

1. **Prediction error**: Measure the error in predicting the next state given the current state and action
2. **Count-based approaches**: Encourage visiting rarely seen states
3. **Information gain**: Maximize the reduction in uncertainty about environment dynamics

The total reward becomes:
$$ R_{total}(s, a, s') = R_{extrinsic}(s, a, s') + \beta \cdot R_{intrinsic}(s, a, s') $$

Where $\beta$ is a hyperparameter balancing intrinsic and extrinsic rewards.

Sources: [week05_explore/week5.ipynb:164]()

### Random Network Distillation (RND)

RND is a novel exploration strategy that uses the prediction error of a randomly initialized neural network as an intrinsic reward signal.

The approach works as follows:

1. Initialize two neural networks:
   - A fixed, randomly initialized target network f
   - A predictor network g trained to predict the outputs of f

2. The intrinsic reward is the prediction error:
   $$ r_i(s) = ||f(s) - g(s)||^2 $$

3. As the agent visits states more frequently, the predictor network becomes better at predicting the target network's output for those states, reducing the intrinsic reward and encouraging the agent to explore new states.

```mermaid
flowchart TD
    A["Input State s"] --> B["Fixed Random\nTarget Network f"]
    A --> C["Predictor\nNetwork g"]
    B --> |"Target Features f(s)"| D["Compare"]
    C --> |"Predicted Features g(s)"| D
    D --> |"Prediction Error\n||f(s) - g(s)||²"| E["Intrinsic Reward"]
```

RND is particularly effective in environments with sparse rewards and has been successfully applied in complex environments like Montezuma's Revenge.

Sources: [week05_explore/week5.ipynb:165]()

## Comparison of Exploration Strategies

| Strategy | Type | Uncertainty Estimation | Computational Cost | Sample Efficiency | Non-stationary Support |
|---|---|---|---|---|---|
| ε-greedy | Simple | None | Low | Low | Limited |
| UCB | Bandit | Confidence Intervals | Medium | Medium | Limited |
| Thompson Sampling | Bandit | Bayesian | Medium | High | Good |
| Reward Shaping | MDP | Domain Knowledge | Variable | Improved | Depends on design |
| Curiosity-Driven | MDP | Prediction Error | High | High | Good |
| RND | MDP | Neural Network | Very High | Very High | Excellent |

## Implementation Considerations

When implementing advanced exploration strategies, consider the following:

1. **Computational efficiency**: Some methods like Thompson sampling are computationally efficient, while neural network-based approaches require more resources

2. **Hyperparameter sensitivity**: Methods like UCB and curiosity-driven exploration require careful tuning of hyperparameters

3. **Environment characteristics**: 
   - For environments with deterministic dynamics, count-based methods work well
   - For stochastic environments, Bayesian approaches like Thompson sampling may be more appropriate
   - For large state spaces, function approximation-based methods like RND are necessary

4. **Non-stationarity**: If the environment is non-stationary, consider methods that adapt to changing dynamics, such as discounted UCB or adaptive Thompson sampling

```mermaid
flowchart TD
    A["Choose Exploration Strategy"] --> B{"Environment\nCharacteristics"}
    B --> |"Small state space"| C["Tabular Methods:\nUCB, Thompson Sampling"]
    B --> |"Large state space"| D["Function Approximation:\nRND, Curiosity-Driven"]
    B --> |"Sparse rewards"| E["Intrinsic Motivation:\nCuriosity, RND"]
    B --> |"Non-stationary"| F["Adaptive Methods:\nDiscounted UCB"]
```

Sources: [week05_explore/week5.ipynb]()

## Integration with Deep Reinforcement Learning

Advanced exploration strategies can be integrated with deep reinforcement learning algorithms to handle complex environments with large state spaces.

```mermaid
flowchart TD
    A["Deep RL Algorithm\n(DQN, A2C, PPO)"] --> B["Action Selection"]
    C["Exploration Strategy"] --> B
    B --> D["Environment"]
    D --> |"State, Reward"| E["Experience Buffer"]
    E --> F["Neural Network Training"]
    F --> A
    D --> |"State"| G["Intrinsic Reward Calculation"]
    G --> C
```

Some notable combinations:
- DQN with pseudocount-based exploration
- A2C with RND
- PPO with curiosity-driven exploration

These integrations have led to state-of-the-art performance in challenging exploration problems like Montezuma's Revenge and other sparse-reward environments.

Sources: [week05_explore/week5.ipynb]()

## Conclusion

Advanced exploration strategies provide powerful tools for addressing the exploration-exploitation dilemma in reinforcement learning. From Bayesian approaches like Thompson sampling to intrinsic motivation techniques like curiosity-driven exploration and RND, these methods enable agents to efficiently explore complex environments and learn optimal policies.

The choice of exploration strategy depends on the specific characteristics of the environment and the available computational resources. Understanding the strengths and limitations of each approach allows practitioners to select the most appropriate method for their specific reinforcement learning task.

Sources: [week05_explore/week5.ipynb]()

---

# Page: Q-Learning with Exploration

# Q-Learning with Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week03_model_free/README.md](week03_model_free/README.md)
- [week05_explore/README.md](week05_explore/README.md)
- [week05_explore/deep_see.png](week05_explore/deep_see.png)
- [week05_explore/q_learning_agent.py](week05_explore/q_learning_agent.py)
- [week05_explore/replay_buffer.py](week05_explore/replay_buffer.py)
- [week05_explore/week5.ipynb](week05_explore/week5.ipynb)
- [week07_seq2seq/README.md](week07_seq2seq/README.md)
- [week07_seq2seq/practice_tf.ipynb](week07_seq2seq/practice_tf.ipynb)
- [week07_seq2seq/practice_torch.ipynb](week07_seq2seq/practice_torch.ipynb)
- [week10_planning/README.md](week10_planning/README.md)

</details>



This page documents how exploration strategies are incorporated into Q-learning implementations in the Practical RL codebase. Exploration is a critical component of reinforcement learning algorithms as it allows agents to discover optimal policies by trying new actions rather than always exploiting current knowledge. For information on more general exploration techniques, see [Multi-Armed Bandits](#5.1) and [Advanced Exploration Strategies](#5.2).

## Overview of Q-Learning with Exploration

Q-learning is a model-free reinforcement learning algorithm that learns an action-value function (Q-function) representing the expected utility of taking a specific action in a given state. However, solely updating Q-values based on observed rewards leads to suboptimal policies due to insufficient exploration of the state-action space.

To address this challenge, exploration strategies are integrated into Q-learning to encourage the discovery of potentially better actions, creating a balance between exploration (trying new actions) and exploitation (using known good actions).

### Q-Learning with Exploration Process

```mermaid
graph TD
    A["Initialize Q(s,a)"] --> B["Observe state s"]
    B --> C["Choose action a using exploration strategy"]
    C --> D["Execute action a"]
    D --> E["Observe reward r and next state s'"]
    E --> F["Update Q(s,a) using Bellman equation"]
    F --> G["s = s'"]
    G --> B
```

Sources: [week05_explore/q_learning_agent.py](), [week05_explore/week5.ipynb]()

## Exploration Strategies in Q-Learning

### Epsilon-Greedy Exploration

The most common exploration strategy used in Q-learning is epsilon-greedy. This approach balances exploration and exploitation by:
- With probability ε (epsilon), selecting a random action (exploration)
- With probability 1-ε, selecting the action with the highest Q-value (exploitation)

```mermaid
graph TD
    A["get_action(state)"] --> B["Random < epsilon?"]
    B --> |"Yes"| C["Choose random action: np.random.choice(possible_actions)"]
    B --> |"No"| D["Choose best action: get_best_action(state)"]
    C --> E["Return selected action"]
    D --> E
```

Sources: [week05_explore/q_learning_agent.py:87-112]()

### UCB (Upper Confidence Bound)

UCB is another exploration strategy that balances exploration and exploitation by selecting actions with high estimated values or high uncertainty. The UCB algorithm selects actions that maximize:

Q(a) + c × √(2×log(t)/N(a))

Where:
- Q(a) is the estimated value of action a
- c controls the degree of exploration
- t is the total number of time steps
- N(a) is the number of times action a has been selected

Sources: [week05_explore/week5.ipynb:320-354]()

### Thompson Sampling

Thompson sampling is a Bayesian approach to exploration. It maintains a probability distribution over the possible values of the Q-function and samples from this distribution to select actions. This naturally balances exploration and exploitation based on uncertainty.

Sources: [week05_explore/week5.ipynb:360-394]()

## Implementation in the Codebase

The codebase implements Q-learning with exploration primarily through the `QLearningAgent` class.

### Code Structure and Components

```mermaid
graph TD
    A["QLearningAgent Class"] --> B["Q-Value Storage: _qvalues"]
    A --> C["Exploration Parameter: epsilon"]
    A --> D["Learning Rate: alpha"]
    A --> E["Discount Factor: discount"]
    
    B --> F["get_qvalue(state, action)"]
    B --> G["set_qvalue(state, action, value)"]
    
    C --> H["get_action(state)"]
    
    D --> I["update(state, action, reward, next_state, done)"]
    
    E --> I
    
    H --> J["Random Exploration: np.random.rand() < epsilon"]
    H --> K["Exploitation: get_best_action(state)"]
```

Sources: [week05_explore/q_learning_agent.py:7-112]()

### Key Methods

1. **Q-Value Storage and Access**:
   ```python
   self._qvalues = defaultdict(lambda: defaultdict(lambda: 0))
   ```
   The agent stores Q-values in a nested defaultdict, accessed via `get_qvalue` and `set_qvalue` methods.

2. **Q-Value Update (Temporal Difference Learning)**:
   ```python
   q = reward + gamma * (1 - done) * self.get_value(next_state)
   q = (1 - learning_rate) * self.get_qvalue(state, action) + learning_rate * q
   ```
   The `update` method implements the Q-learning update rule.

3. **Action Selection with Exploration**:
   ```python
   if np.random.rand() < epsilon:
       return np.random.choice(possible_actions)
   return self.get_best_action(state)
   ```
   The `get_action` method implements epsilon-greedy exploration.

Sources: [week05_explore/q_learning_agent.py:35-112]()

## Exploration-Exploitation Tradeoff

The exploration-exploitation tradeoff is central to reinforcement learning. Different exploration strategies manage this tradeoff in different ways:

```mermaid
graph TD
    A["Exploration-Exploitation Strategies"] --> B["Epsilon-Greedy"]
    A --> C["UCB"]
    A --> D["Thompson Sampling"]
    
    B --> E["Simple, controlled by epsilon parameter"]
    B --> F["Higher epsilon = more exploration"]
    
    C --> G["Based on uncertainty and visit counts"]
    C --> H["Automatically reduces exploration over time"]
    
    D --> I["Bayesian approach using probability distributions"]
    D --> J["Naturally balances based on uncertainty"]
```

Sources: [week05_explore/week5.ipynb:273-394]()

## Advanced Exploration Techniques

### Reward Shaping

Reward shaping modifies the reward function to guide exploration by providing additional rewards for visiting unexplored or important states. This can be implemented by:

```
R'(s, a, s') = R(s, a, s') + F(s, a, s')
```

Where F is a shaping function that satisfies the potential-based shaping requirement to preserve the optimal policy.

### Curiosity-Driven Exploration

Curiosity-driven exploration adds an intrinsic reward to encourage exploration of states that are surprising or novel to the agent. This is often implemented by:

1. Building a model of the environment
2. Measuring prediction errors of this model
3. Using these errors as intrinsic rewards

### Random Network Distillation

Random Network Distillation (RND) is another approach for generating intrinsic rewards for exploration, using prediction errors from a fixed random network as a measure of novelty.

Sources: [week05_explore/week5.ipynb:162-165]()

## Practical Considerations

When implementing Q-learning with exploration:

1. **Annealing Epsilon**: Reducing epsilon over time helps transition from exploration to exploitation as the agent learns.

2. **Impact of Learning Rate**: The learning rate (alpha) affects how quickly the agent incorporates new information.

3. **Balancing Parameters**: Epsilon, learning rate, and discount factor must be balanced for effective learning.

4. **Exploration in Large State Spaces**: In large state spaces, more sophisticated exploration strategies may be necessary.

Sources: [week05_explore/q_learning_agent.py:8-33](), [week05_explore/week5.ipynb]()

## Extensions

The exploration concepts covered here can be extended to other reinforcement learning algorithms beyond Q-learning. Many advanced algorithms like DQN (Deep Q-Networks) also incorporate exploration strategies, often building on these fundamental approaches.

For experience replay and more complex Q-learning implementations, see [week05_explore/replay_buffer.py]() which provides a replay buffer implementation that can be used with Q-learning agents.

---

# Page: Specialized Topics

# Specialized Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week04_[recap]_deep_learning/README.md](week04_[recap]_deep_learning/README.md)
- [week07_[recap]_rnn/README.md](week07_[recap]_rnn/README.md)
- [week07_[recap]_rnn/arxiv_data.csv](week07_[recap]_rnn/arxiv_data.csv)
- [week07_[recap]_rnn/mtg_card_names.txt](week07_[recap]_rnn/mtg_card_names.txt)
- [week07_[recap]_rnn/names](week07_[recap]_rnn/names)
- [week07_[recap]_rnn/rnn.png](week07_[recap]_rnn/rnn.png)
- [week07_[recap]_rnn/seminar_pytorch.ipynb](week07_[recap]_rnn/seminar_pytorch.ipynb)
- [yet_another_week/README.md](yet_another_week/README.md)
- [yet_another_week/_resource/cliffworld.png](yet_another_week/_resource/cliffworld.png)
- [yet_another_week/_resource/conv_salary_architecture.odp](yet_another_week/_resource/conv_salary_architecture.odp)
- [yet_another_week/_resource/conv_salary_architecture.png](yet_another_week/_resource/conv_salary_architecture.png)
- [yet_another_week/_resource/do_something_scst.png](yet_another_week/_resource/do_something_scst.png)
- [yet_another_week/_resource/dqn_arch.odp](yet_another_week/_resource/dqn_arch.odp)
- [yet_another_week/_resource/dqn_arch.png](yet_another_week/_resource/dqn_arch.png)

</details>



This page covers advanced and specialized reinforcement learning topics implemented in the Practical_RL repository. These topics extend beyond the core reinforcement learning algorithms, offering more specialized approaches for complex sequential decision-making problems. The material includes sequence-to-sequence models in reinforcement learning, partially observable MDPs, and additional advanced topics like multi-agent RL, hierarchical RL, and imitation learning.

## Sequence-to-Sequence Models

Sequence-to-sequence models provide a powerful framework for processing sequential data, which can be particularly valuable in reinforcement learning contexts where observations or actions form sequences over time.

### Recurrent Neural Networks for Sequence Modeling

The repository includes an implementation of character-level recurrent neural networks that demonstrates the core principles of sequence modeling. While this example is focused on text generation rather than RL directly, the same principles apply when processing sequential observations or generating sequential actions in RL settings.

#### RNN Architecture and Implementation

The diagram below illustrates the core components of the RNN implementation found in the repository:

```mermaid
graph TD
    subgraph "Character-Level RNN in repository"
        Input["Input Token x_t"] --> Embed["CharRNNCell.embedding"]
        Embed --> Concat["Concatenate with h_prev"]
        h_prev["Previous Hidden State h_prev"] --> Concat
        Concat --> RNNUpdate["CharRNNCell.rnn_update"]
        RNNUpdate --> Tanh["tanh activation"]
        Tanh --> h_next["Next Hidden State h_next"]
        h_next --> Logits["CharRNNCell.rnn_to_logits"]
        Logits --> Softmax["log_softmax"]
        Softmax --> Output["Next Token Probabilities"]
    end

    subgraph "Sequential Processing"
        SeqInput["Input Sequence"] --> RNNLoop["rnn_loop function"]
        RNNLoop --> SeqOutput["Output Probabilities Sequence"]
    end

    subgraph "Generation"
        Seed["Seed Phrase"] --> GenFunc["generate_sample function"]
        GenFunc --> GenOutput["Generated Sequence"]
    end
```

Sources: [week07_[recap]_rnn/seminar_pytorch.ipynb]()

The core components include:

1. `CharRNNCell` - Implements a single step of recurrent processing:
   - Takes a character token and previous hidden state as input
   - Embeds the token into a vector representation
   - Updates the hidden state based on the embedding and previous state
   - Outputs log probabilities for the next character

2. `rnn_loop` - Applies the RNN cell repeatedly to process sequences:
   - Takes a batch of sequences as input
   - Iteratively applies the RNN cell to each token in the sequence
   - Returns a sequence of probability distributions

3. `generate_sample` - Uses the trained RNN to generate new sequences:
   - Takes a seed phrase as input
   - Iteratively samples new tokens based on model predictions
   - Returns a complete generated sequence

The repository also includes more advanced implementations like `CharRNNLoop` and `CharLSTMCell` that leverage PyTorch's built-in RNN modules.

### Application to Reinforcement Learning

In the context of reinforcement learning, sequence models can be applied in several ways:

```mermaid
graph LR
    subgraph "RL with Sequence Models"
        Obs["Observation Sequence"] --> SeqEncoder["Sequence Encoder RNN"]
        SeqEncoder --> State["Hidden State Representation"]
        State --> Policy["Policy Network"]
        Policy --> Actions["Action Sequence"]
        Actions --> Environment["Environment"]
        Environment --> Reward["Reward Signal"]
        Environment --> Obs
    end
```

Sources: [week07_[recap]_rnn/seminar_pytorch.ipynb](), [week07_[recap]_rnn/README.md]()

Key applications include:

1. **Processing sequential observations**: In environments where observations form sequences (like text, speech, or video), RNNs can encode these into meaningful state representations.

2. **Maintaining memory of past events**: Unlike standard feed-forward networks, RNNs can maintain information about past observations, which is crucial in partially observable environments.

3. **Generating sequential actions**: For tasks requiring sequential actions (like text generation, robot control sequences), RNNs can generate coherent action sequences.

4. **Language-based RL**: In text-based environments or dialogue systems, character or word-level language models like those demonstrated in the repository can be fine-tuned for RL objectives.

The repository's implementation can be trained on various sequential datasets, including names ([week07_[recap]_rnn/names]()), MTG card names ([week07_[recap]_rnn/mtg_card_names.txt]()), or academic paper titles ([week07_[recap]_rnn/arxiv_data.csv]()).

## Partially Observable MDPs (POMDPs)

Standard reinforcement learning assumes full observability of the environment state. However, many real-world problems involve partial observability, where the agent only receives incomplete information about the true state of the environment.

### POMDP Framework

```mermaid
graph TD
    subgraph "POMDP Framework"
        S["True State (hidden)"] --> T["Transition Function"]
        T --> S'["Next True State (hidden)"]
        S --> O["Observation Function"]
        O --> Z["Observation"]
        A["Agent Action"] --> T
        S --> R["Reward Function"]
        R --> Rew["Reward"]
        Z --> Agent["Agent (Policy)"]
        Agent --> A
        Agent --> BeliefState["Belief State (probability distribution over states)"]
        BeliefState --> Agent
    end
```

Sources: [yet_another_week/README.md]()

In a POMDP:
- The agent doesn't directly observe the true state of the environment
- Instead, it receives observations that provide incomplete information
- The agent must maintain a "belief state" - a probability distribution over possible underlying states
- Decisions are made based on this belief state rather than a known state

### Approaches for Dealing with Partial Observability

Several approaches can address partial observability in reinforcement learning:

1. **Recurrent Policies**: Using RNNs (like those implemented in [week07_[recap]_rnn/seminar_pytorch.ipynb]()) to maintain information about past observations and actions.

2. **Belief State Methods**: Explicitly modeling a distribution over possible states.

3. **Memory-Augmented Networks**: Adding external memory structures to allow the agent to store and retrieve relevant information.

4. **State Representation Learning**: Learning compact state representations that capture the relevant information from past observations.

## Additional Advanced Topics

The repository covers several other specialized topics in reinforcement learning that extend beyond the standard algorithms.

### Hierarchical Reinforcement Learning

Hierarchical RL decomposes complex tasks into simpler subtasks organized in a hierarchical structure, allowing for more efficient learning and better generalization.

```mermaid
graph TD
    subgraph "Hierarchical RL Architecture"
        Env["Environment"] --> Obs["Observations"]
        Obs --> HighLevel["High-Level Controller (Manager)"]
        HighLevel --> Goals["Goals/Subgoals"]
        Goals --> LowLevel["Low-Level Controller (Worker)"]
        LowLevel --> Actions["Primitive Actions"]
        Actions --> Env
        Env --> Reward["Reward Signal"]
        Reward --> LowLevel
        Reward --> HighLevel
    end
```

Sources: [yet_another_week/README.md]()

Key approaches mentioned in the repository include:
- **Feudal Networks**: A hierarchical approach where a manager module sets goals for a worker module to achieve
- Other hierarchical frameworks that decompose tasks into multiple levels of abstraction

### Multi-Agent Reinforcement Learning

Multi-agent RL involves multiple agents learning simultaneously in a shared environment, which introduces additional challenges like coordination, competition, and non-stationarity.

```mermaid
graph TD
    subgraph "Multi-Agent RL Framework"
        Env["Shared Environment"] --> Obs1["Observations Agent 1"]
        Env --> Obs2["Observations Agent 2"]
        Env --> ObsN["Observations Agent N"]
        
        Obs1 --> Agent1["Agent 1 Policy"]
        Obs2 --> Agent2["Agent 2 Policy"]
        ObsN --> AgentN["Agent N Policy"]
        
        Agent1 --> Action1["Actions Agent 1"]
        Agent2 --> Action2["Actions Agent 2"]
        AgentN --> ActionN["Actions Agent N"]
        
        Action1 --> Env
        Action2 --> Env
        ActionN --> Env
        
        Env --> Reward1["Reward Agent 1"]
        Env --> Reward2["Reward Agent 2"]
        Env --> RewardN["Reward Agent N"]
        
        Reward1 --> Agent1
        Reward2 --> Agent2
        RewardN --> AgentN
    end
```

Sources: [yet_another_week/README.md]()

Key challenges in multi-agent RL include:
- **Non-stationarity**: As all agents learn simultaneously, the environment appears non-stationary from each agent's perspective
- **Credit assignment**: Determining which agent's actions led to which outcomes
- **Coordination**: Enabling agents to work together effectively
- **Competition**: Handling situations where agents have conflicting objectives

### Inverse Reinforcement Learning and Imitation Learning

Instead of learning from a reward signal, these approaches learn from expert demonstrations, either by inferring the reward function (inverse RL) or directly mimicking the expert behavior (imitation learning).

```mermaid
graph TD
    subgraph "Inverse RL Framework"
        Demos["Expert Demonstrations"] --> Feature["Feature Extraction"]
        Feature --> IRL["Inverse RL Algorithm"]
        IRL --> RewardFunc["Inferred Reward Function"]
        RewardFunc --> RL["Standard RL Algorithm"]
        RL --> Policy["Learned Policy"]
        Policy --> Actions["Agent Actions"]
        Actions --> Env["Environment"]
        Env --> Obs["Observations"]
        Obs --> RL
    end
```

Sources: [yet_another_week/README.md]()

Key approaches include:
- **Behavioral cloning**: Directly learning a policy from demonstration data using supervised learning
- **Inverse reinforcement learning**: Inferring the reward function that the expert is optimizing
- **Generative adversarial imitation learning**: Using adversarial training to match the distribution of expert trajectories

## Resources and Further Reading

The repository provides several resources for further exploration of these specialized topics:

1. **Sequence-to-Sequence Models**:
   - Course lectures on RNNs and sequence models
   - Practical implementations of character-level RNNs

2. **POMDPs and Advanced Topics**:
   - Lecture slides on inverse/imitation RL, multi-agent RL, and hierarchical RL
   - Links to papers and online resources

3. **External Resources**:
   - References to Berkeley's CS294 course on deep reinforcement learning
   - Silver's RL course
   - Sutton & Barto's RL book

The repository structure organizes these specialized topics in a way that builds upon the core reinforcement learning concepts covered in earlier sections, allowing for a progressive exploration of increasingly advanced techniques.

Sources: [yet_another_week/README.md](), [week07_[recap]_rnn/README.md]()

---

# Page: Sequence-to-Sequence Models

# Sequence-to-Sequence Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week03_model_free/README.md](week03_model_free/README.md)
- [week04_[recap]_deep_learning/README.md](week04_[recap]_deep_learning/README.md)
- [week05_explore/week5.ipynb](week05_explore/week5.ipynb)
- [week07_[recap]_rnn/README.md](week07_[recap]_rnn/README.md)
- [week07_[recap]_rnn/arxiv_data.csv](week07_[recap]_rnn/arxiv_data.csv)
- [week07_[recap]_rnn/mtg_card_names.txt](week07_[recap]_rnn/mtg_card_names.txt)
- [week07_[recap]_rnn/names](week07_[recap]_rnn/names)
- [week07_[recap]_rnn/rnn.png](week07_[recap]_rnn/rnn.png)
- [week07_[recap]_rnn/seminar_pytorch.ipynb](week07_[recap]_rnn/seminar_pytorch.ipynb)
- [week07_seq2seq/README.md](week07_seq2seq/README.md)
- [week07_seq2seq/practice_tf.ipynb](week07_seq2seq/practice_tf.ipynb)
- [week07_seq2seq/practice_torch.ipynb](week07_seq2seq/practice_torch.ipynb)
- [week10_planning/README.md](week10_planning/README.md)

</details>



This document provides an overview of sequence-to-sequence (seq2seq) models and their implementation in the Practical RL codebase. Seq2seq models are a class of neural network architectures designed to transform input sequences into output sequences, with potential differences in length and structure. This page focuses on how these models are implemented and applied to problems like language translation, with emphasis on reinforcement learning approaches for sequence generation.

## Introduction

Sequence-to-sequence models are neural networks that map an input sequence to an output sequence. They were originally developed for machine translation but have since been applied to a wide range of tasks including speech recognition, text summarization, and question answering.

In the Practical RL repository, seq2seq models are implemented with both TensorFlow and PyTorch backends. The codebase focuses specifically on a character-level translation task (Hebrew to English transliteration) as a demonstration of applying reinforcement learning to sequence generation problems.

```mermaid
graph TB
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px

    A["Input Sequence"] --> B["Encoder"]
    B --> C["Context Vector"]
    C --> D["Decoder"]
    D --> E["Output Sequence"]
    
    F["Reinforcement Learning"] --> D
    G["Supervised Learning"] --> D
```

Sources: [week07_seq2seq/practice_tf.ipynb:36-60](). [week07_seq2seq/practice_torch.ipynb:7-31]()

## Architecture Overview

The seq2seq architecture consists of two main components: an encoder and a decoder. The encoder processes the input sequence and compresses it into a context vector, which the decoder then uses to generate the output sequence.

```mermaid
graph LR
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px

    subgraph "Encoder"
        IN["Input Tokens"] --> EMB1["Embedding Layer"]
        EMB1 --> RNN1["RNN Layers"]
        RNN1 --> CV["Context Vector"]
    end
    
    subgraph "Decoder"
        CV --> RNN2["RNN Layers"]
        BOS["Begin-of-Sequence Token"] --> EMB2["Embedding Layer"]
        EMB2 --> RNN2
        RNN2 --> OUT["Output Layer"]
        OUT --> NEXT["Next Token"]
        NEXT --"Feeding back"--> EMB2
    end
```

The architecture implements:
- **Encoder**: Reads the input sequence and produces a fixed-length context vector
- **Context Vector**: Represents the compressed information from the input sequence
- **Decoder**: Generates the output sequence one token at a time using the context vector

In the Practical RL implementation, the models are built with classes that provide a consistent interface across frameworks:

- TensorFlow: `BasicTranslationModel` with methods `symbolic_translate` and `symbolic_score`
- PyTorch: `BasicTranslationModel` with methods `translate` and direct model call for scoring

Sources: [week07_seq2seq/practice_tf.ipynb:226-266](). [week07_seq2seq/practice_torch.ipynb:212-226]()

## Data Processing for Sequence Tasks

Before feeding data into the model, several preprocessing steps are necessary:

1. **Loading the dataset**: Parsing input-output pairs (Hebrew words and their English transliterations)
2. **Building vocabularies**: Creating mappings between characters and numerical indices
3. **Tokenization**: Converting text sequences into sequences of token indices
4. **Batching**: Arranging data into batches for efficient training

```mermaid
flowchart TD
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px

    A["Raw Text Data"] --> B["Load Dataset"]
    B --> C["Build Vocabulary"]
    C --> D["to_matrix() Tokenization"]
    D --> E["Batch Processing"]
    E --> F["Model Input"]
```

The implementation uses a `Vocab` class to handle vocabulary creation and tokenization:

```
inp_voc = Vocab.from_lines(''.join(all_words), bos=bos, eos=eos, sep='')
out_voc = Vocab.from_lines(''.join(all_translations), bos=bos, eos=eos, sep='')
```

Key data processing components include:
- **Vocabulary creation**: `Vocab.from_lines()` creates mapping between characters and indices
- **Matrix conversion**: `to_matrix()` converts text to token indices
- **Line conversion**: `to_lines()` converts token indices back to text

Sources: [week07_seq2seq/practice_tf.ipynb:97-194](). [week07_seq2seq/practice_torch.ipynb:86-205]()

## Model Implementation

### Basic Translation Model

The core of the seq2seq implementation is the `BasicTranslationModel` class, which manages the encoder-decoder architecture. The model is implemented in both TensorFlow and PyTorch frameworks.

#### TensorFlow Implementation

In TensorFlow, the model provides two key methods:

1. `symbolic_translate(inp, **flags) -> out, logp`: Takes a batch of source sequences and produces target sequences either greedily or by sampling.
2. `symbolic_score(inp, out, **flags) -> logp`: Computes log-probabilities of target sequences given source sequences.

#### PyTorch Implementation

In PyTorch, the model provides similar functionality through:

1. `model.translate(inp, **flags) -> out, logp`: Generates translations from input sequences.
2. `model(inp, out) -> logp`: Computes log-probabilities directly through model forward pass.

Both implementations follow the same high-level design:

```mermaid
graph TD
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px

    subgraph "BasicTranslationModel"
        init["__init__()"] --> setup["Setup Encoder-Decoder"]
        
        subgraph "TensorFlow Methods"
            tf1["symbolic_translate()"]
            tf2["symbolic_score()"]
        end
        
        subgraph "PyTorch Methods"
            pt1["translate()"]
            pt2["__call__()"]
        end
        
        setup --> tf1
        setup --> tf2
        setup --> pt1
        setup --> pt2
    end
```

Sources: [week07_seq2seq/practice_tf.ipynb:249-296](). [week07_seq2seq/practice_torch.ipynb:245-266]()

## Training Methodologies

The repository implements two primary training approaches for seq2seq models:

1. **Supervised Learning**: Traditional training with cross-entropy loss
2. **Reinforcement Learning**: Using Levenshtein distance as a reward signal

### Supervised Training

Supervised training involves:
1. Sampling batches of input-output pairs
2. Computing log-probabilities of correct outputs
3. Minimizing cross-entropy loss

```mermaid
flowchart TD
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px

    A["Input-Output Pairs"] --> B["Batch Sampling"]
    B --> C["Forward Pass"]
    C --> D["Compute Cross-Entropy Loss"]
    D --> E["Backpropagation"]
    E --> F["Update Model Parameters"]
    F --> B
```

The supervised training implementation includes:
- `compute_loss_on_batch()`: Calculates cross-entropy loss for a batch
- `sample_batch()`: Creates random batches of word-translation pairs

Sources: [week07_seq2seq/practice_tf.ipynb:417-442](). [week07_seq2seq/practice_torch.ipynb:394-471]()

### Reinforcement Learning Approach

The RL approach addresses limitations of supervised learning by directly optimizing for translation quality:

1. **Non-differentiable metric**: Uses edit distance (Levenshtein distance) as a reward signal
2. **Policy gradient**: Optimizes model to minimize edit distance through policy gradient methods

```mermaid
flowchart TD
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px

    A["Input Sequence"] --> B["Model Translation"]
    B --> C["Compute Levenshtein Distance"]
    B --> D["Sample Alternative Translations"]
    C --> E["Compute Reward"]
    D --> F["Score Translations"]
    E --> G["Policy Gradient Update"]
    F --> G
    G --> A
```

Key components:
- `get_distance()`: Calculates edit distance between generated translation and reference
- `compute_levenshtein()`: Wrapper to integrate the non-differentiable edit distance into training
- `py_func()`: TensorFlow operation to include custom Python functions in computation graph

Sources: [week07_seq2seq/practice_tf.ipynb:580-633](). [week07_seq2seq/practice_torch.ipynb:387-423]()

## Evaluation and Testing

The model's performance is evaluated using:

1. **Levenshtein distance**: Measures the minimum number of single-character edits required to change the model's output into the correct translation
2. **Cross-entropy loss**: Monitors the model's training progress

```
def score(words, bsize=100):
    batch_words = np.random.choice(words, size=bsize, replace=False)
    batch_trans = translate(batch_words)
    distances = list(map(get_distance, batch_words, batch_trans))
    return np.array(distances, dtype='float32')
```

The `score()` function samples random words and evaluates the model's translations against the ground truth using Levenshtein distance.

Sources: [week07_seq2seq/practice_tf.ipynb:366-389](). [week07_seq2seq/practice_torch.ipynb:344-366]()

## Practical Usage

### Translation Function

To use the trained model for translation, a `translate()` function is implemented:

```python
def translate(lines):
    # Convert lines to matrix of indices
    lines_ix = inp_voc.to_matrix(lines)
    
    # Compute translations using the model
    trans_ix = model.translate(lines_ix, greedy=True)[0]
    
    # Convert back to strings
    return out_voc.to_lines(trans_ix)
```

This function:
1. Converts input text to token indices
2. Passes tokens through the model for translation
3. Converts output token indices back to text

Sources: [week07_seq2seq/practice_tf.ipynb:304-323](). [week07_seq2seq/practice_torch.ipynb:287-302]()

### Training Loop

The training loop integrates supervised and reinforcement learning approaches:

1. **Supervised pre-training**: Uses cross-entropy loss to get a reasonable initial policy
2. **Reinforcement fine-tuning**: Optimizes for Levenshtein distance through policy gradient

The implementation includes visualization of training progress with plots for:
- Training loss over time
- Validation score distribution
- Mean validation score over time

Sources: [week07_seq2seq/practice_tf.ipynb:496-533](). [week07_seq2seq/practice_torch.ipynb:504-532]()

## Relationship to Other Modules

Sequence-to-sequence models build upon concepts from recurrent neural networks (RNNs) covered in the course. They extend basic RNN functionality to handle sequence generation tasks.

- **RNN Fundamentals**: Covered in [RNN Recap](#7) wiki page
- **Deep Learning Basics**: Covered in [Deep Learning Recap](#4.1) wiki page
- **Reinforcement Learning in Sequential Decision Making**: Relates to approaches in [Policy Gradient Methods](#4) wiki page

The seq2seq module serves as a bridge between traditional supervised learning and reinforcement learning approaches for sequence generation tasks.

## Conclusion

Sequence-to-sequence models provide a powerful framework for tasks involving variable-length input and output sequences. The implementation in the Practical RL repository demonstrates how reinforcement learning techniques can be applied to sequence generation problems to optimize for non-differentiable metrics like edit distance.

The combination of supervised pre-training and reinforcement learning fine-tuning represents a pattern applicable to many NLP tasks where the true objective (e.g., translation quality) cannot be directly optimized through standard backpropagation.

---

# Page: Partially Observable MDPs

# Partially Observable MDPs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/deep_crossentropy_method.ipynb](week01_intro/deep_crossentropy_method.ipynb)
- [week04_approx_rl/homework_pytorch_debug.ipynb](week04_approx_rl/homework_pytorch_debug.ipynb)
- [week04_approx_rl/homework_pytorch_main.ipynb](week04_approx_rl/homework_pytorch_main.ipynb)
- [week04_approx_rl/homework_tf.ipynb](week04_approx_rl/homework_tf.ipynb)
- [week04_approx_rl/seminar_pytorch.ipynb](week04_approx_rl/seminar_pytorch.ipynb)
- [week04_approx_rl/seminar_tf.ipynb](week04_approx_rl/seminar_tf.ipynb)
- [week06_policy_based/reinforce_pytorch.ipynb](week06_policy_based/reinforce_pytorch.ipynb)
- [week06_policy_based/reinforce_tensorflow.ipynb](week06_policy_based/reinforce_tensorflow.ipynb)
- [week08_pomdp/practice_pytorch.ipynb](week08_pomdp/practice_pytorch.ipynb)
- [week08_pomdp/practice_tensorflow.ipynb](week08_pomdp/practice_tensorflow.ipynb)
- [yet_another_week/README.md](yet_another_week/README.md)
- [yet_another_week/_resource/cliffworld.png](yet_another_week/_resource/cliffworld.png)
- [yet_another_week/_resource/conv_salary_architecture.odp](yet_another_week/_resource/conv_salary_architecture.odp)
- [yet_another_week/_resource/conv_salary_architecture.png](yet_another_week/_resource/conv_salary_architecture.png)
- [yet_another_week/_resource/do_something_scst.png](yet_another_week/_resource/do_something_scst.png)
- [yet_another_week/_resource/dqn_arch.odp](yet_another_week/_resource/dqn_arch.odp)
- [yet_another_week/_resource/dqn_arch.png](yet_another_week/_resource/dqn_arch.png)

</details>



This page documents the implementation and concepts of Partially Observable Markov Decision Processes (POMDPs) in the Practical RL repository. POMDPs extend standard MDPs by acknowledging that agents often cannot directly observe the full state of their environment, a common scenario in real-world reinforcement learning applications.

The implementation focuses on using recurrent neural networks to handle partial observability in Atari game environments. For information about standard fully observable MDPs, see [Markov Decision Processes](#2.1).

## Understanding POMDPs

In a standard Markov Decision Process (MDP), the agent always knows the exact state of the environment. However, in many real-world scenarios, agents only receive incomplete observations of the true underlying state. This partial observability creates additional challenges for reinforcement learning algorithms.

```mermaid
graph LR
    classDef default stroke:#333,stroke-width:1px

    A["Regular MDP"] --> B["Agent observes full state s"]
    B --> C["Select action based on s"]
    C --> D["Transition to new state"]
    
    E["POMDP"] --> F["Agent observes partial observation o"]
    F --> G["Must infer or remember information"]
    G --> H["Select action based on belief state"]
    H --> I["Transition to new hidden state"]
```

Sources: [week08_pomdp/practice_pytorch.ipynb](), [week08_pomdp/practice_tensorflow.ipynb]()

Key differences between MDPs and POMDPs:

| Aspect | MDP | POMDP |
|--------|-----|-------|
| State Observability | Full state is observable | Only partial observations available |
| Decision Process | Based on current state | Based on current observation and history |
| Model | s, a → s', r | s, a → s', o, r (s is hidden) |
| Solution Approach | Value or policy optimization | Requires memory or belief state tracking |

Sources: [week08_pomdp/practice_pytorch.ipynb](), [week08_pomdp/practice_tensorflow.ipynb]()

## POMDP Challenges and Solutions

### Common Challenges in POMDPs

1. **State Aliasing**: Different states may generate identical observations
2. **Hidden Information**: Critical information may not be present in the current observation
3. **Temporal Dependencies**: Need to integrate information over time
4. **Long-term Memory Requirements**: Some decisions depend on observations from far in the past

### Approaches to Solving POMDPs

```mermaid
graph TD
    classDef default stroke:#333,stroke-width:1px

    A["POMDP Solution Approaches"] --> B["History-based Methods"]
    A --> C["Belief State Methods"]
    A --> D["Recurrent Neural Networks"]
    
    B --> B1["Frame Stacking"]
    B --> B2["Sequence Models"]
    
    C --> C1["Bayesian Methods"]
    C --> C2["Particle Filters"]
    
    D --> D1["LSTM/GRU Networks"]
    D --> D2["Attention Mechanisms"]
```

Sources: [week08_pomdp/practice_pytorch.ipynb](), [week08_pomdp/practice_tensorflow.ipynb]()

## Implementation in This Repository

The repository implements POMDP handling primarily through the use of:

1. **Frame stacking** - Combining multiple consecutive frames to capture temporal information
2. **Recurrent neural networks** - Using memory cells to maintain information across timesteps
3. **Specialized preprocessing** - Transforming raw observations to make the task more manageable

### Environment: Atari Kung-Fu Master

The repository uses the Atari Kung-Fu Master game as an example POMDP environment. This game is partially observable because:

- The screen shows only a portion of the game level
- Enemy intentions and upcoming attacks are not always visible
- The agent needs to remember previous observations to infer game state

```mermaid
graph LR
    classDef default stroke:#333,stroke-width:1px

    A["Atari Environment"] --> B["PreprocessAtari Wrapper"]
    B --> C["Resize to 42x42"]
    B --> D["Convert to Grayscale"]
    B --> E["Crop Irrelevant Areas"]
    B --> F["Frame Stacking"]
    F --> G["Final Observation"]
```

Sources: [week08_pomdp/practice_pytorch.ipynb:64-86](), [week08_pomdp/practice_tensorflow.ipynb:71-86]()

### POMDP Agent Architecture

The repository implements both standard feedforward agents (for comparison) and recurrent agents designed specifically for POMDPs:

```mermaid
graph TD
    classDef default stroke:#333,stroke-width:1px

    A["Agent Types"] --> B["FeedforwardAgent"]
    A --> C["RecurrentAgent"]
    
    B --> B1["Convolutional Layers"]
    B1 --> B2["Dense Layers"]
    B2 --> B3["Policy & Value Outputs"]
    
    C --> C1["Convolutional Layers"]
    C1 --> C2["LSTM/GRU Layer"]
    C2 --> C3["Dense Layers"]
    C3 --> C4["Policy & Value Outputs"]
    
    D["Hidden State h"] --> C2
    C2 --> D
```

Sources: [week08_pomdp/practice_pytorch.ipynb:287-366](), [week08_pomdp/practice_tensorflow.ipynb:138-227]()

### Recurrent Agent Implementation Details

The recurrent agent implementation uses LSTM (Long Short-Term Memory) or GRU (Gated Recurrent Unit) cells to maintain information across timesteps. This allows the agent to effectively handle partial observability by integrating information over time.

Key components of the recurrent agent:

1. **Initial preprocessing**: Convert raw Atari frames to a manageable format
2. **Convolutional layers**: Extract visual features from the preprocessed frames
3. **Recurrent layer**: Maintain information across timesteps
4. **Policy and value heads**: Determine actions and estimate state values

The agent's internal memory state is maintained both across steps within an episode and reset at the beginning of each new episode.

Sources: [week08_pomdp/practice_pytorch.ipynb:287-366](), [week08_pomdp/practice_tensorflow.ipynb:228-293]()

## Training Methodology

The agents are trained using a variant of the Advantage Actor-Critic (A2C) algorithm, adapted for recurrent networks:

1. **Forward pass**: Run the agent on a batch of sequences, maintaining recurrent state
2. **Advantage calculation**: Compute advantages using rewards and value estimates
3. **Policy gradient loss**: Update policy to maximize expected rewards
4. **Value loss**: Minimize error in value function estimation
5. **Entropy bonus**: Encourage exploration by adding entropy regularization

```mermaid
graph TD
    classDef default stroke:#333,stroke-width:1px

    A["POMDP Training Process"] --> B["Collect Episodes"]
    B --> C["Compute Returns & Advantages"]
    C --> D["Train Recurrent Network"]
    D --> E["Policy Gradient Loss"]
    D --> F["Value Function Loss"]
    D --> G["Entropy Regularization"]
    E --> H["Network Update"]
    F --> H
    G --> H
    H --> B
```

Sources: [week08_pomdp/practice_pytorch.ipynb:370-435](), [week08_pomdp/practice_tensorflow.ipynb:295-367]()

### Handling Recurrent State During Training

Training recurrent networks for POMDPs requires special attention to the handling of hidden states:

```mermaid
graph LR
    classDef default stroke:#333,stroke-width:1px
    
    A["Episode Start"] --> B["Initialize hidden state h0"]
    B --> C["Process observation o1"]
    C --> D["Get action a1, update h1"]
    D --> E["Execute a1, get o2, r1"]
    E --> F["Process observation o2"]
    F --> G["Get action a2, update h2"]
    G --> H["Continue episode..."]
    
    I["Training"] --> J["Process sequence of observations"]
    J --> K["Pass hidden states through time"]
    K --> L["Compute losses on entire sequences"]
```

Sources: [week08_pomdp/practice_pytorch.ipynb:450-505](), [week08_pomdp/practice_tensorflow.ipynb:368-430]()

## Comparison: Feedforward vs. Recurrent Agents

The repository enables comparison between standard feedforward agents (which assume full observability) and recurrent agents (designed for partial observability):

| Agent Type | Handles Partial Observability | Memory Mechanism | Performance in POMDPs |
|------------|-------------------------------|------------------|----------------------|
| Feedforward | Limited (only through frame stacking) | None | Suboptimal for most POMDPs |
| Recurrent | Yes | LSTM/GRU internal states | Better able to integrate temporal information |

Sources: [week08_pomdp/practice_pytorch.ipynb:512-568](), [week08_pomdp/practice_tensorflow.ipynb:432-487]()

## Relation to Other RL Components

POMDPs are related to several other components in the Practical RL repository:

```mermaid
graph TD
    classDef default stroke:#333,stroke-width:1px

    A["Partially Observable MDPs"] --> B["Standard MDPs"]
    A --> C["Deep Q-Networks"]
    A --> D["Policy Gradients"]
    A --> E["Actor-Critic Methods"]
    
    B --- B1["State representation"]
    C --- C1["Experience replay considerations"]
    D --- D1["Policy networks with memory"]
    E --- E1["Advantage computation"]
```

Sources: [week04_approx_rl/homework_pytorch_main.ipynb](), [week06_policy_based/reinforce_pytorch.ipynb]()

## Implementation Example

Here's a high-level overview of how to implement a recurrent agent for POMDPs using this repository:

1. **Create the environment with appropriate preprocessing**:
   ```python
   env = gym.make("KungFuMasterDeterministic-v0")
   env = PreprocessAtari(env, height=42, width=42, crop=lambda img: img[60:-30, 15:], color=False)
   ```

2. **Define a recurrent agent architecture**:
   ```python
   class RecurrentAgent(nn.Module):
       def __init__(self, input_shape, n_actions):
           # Convolutional layers for visual processing
           # LSTM layer for temporal memory
           # Policy and value output heads
   ```

3. **Train using a modified A2C algorithm**:
   ```python
   # Initialize hidden state
   # Collect episode data with recurrent state tracking
   # Compute advantages and returns
   # Update policy and value networks
   ```

4. **Evaluate the agent**:
   ```python
   # Reset hidden state at episode start
   # Step through environment, updating hidden state
   # Compare performance against feedforward baseline
   ```

Sources: [week08_pomdp/practice_pytorch.ipynb:287-366](), [week08_pomdp/practice_tensorflow.ipynb:228-293]()

## Advanced Considerations

When working with POMDPs, consider the following advanced topics:

1. **Memory efficiency**: LSTM/GRU states can consume significant memory in large batches
2. **Handling multiple environments**: Managing recurrent states across parallel environments
3. **Recurrent architecture choices**: LSTM vs GRU, sequence lengths, hidden state sizes
4. **Addressing vanishing/exploding gradients**: Gradient clipping and careful initialization
5. **Balancing exploration vs exploitation**: Entropy regularization becomes more important

Sources: [week08_pomdp/practice_pytorch.ipynb:370-435](), [week08_pomdp/practice_tensorflow.ipynb:295-367]()

Through these implementations, the repository demonstrates how recurrent neural networks can be effectively used to handle partial observability in reinforcement learning tasks.

---

# Page: Additional Advanced Topics

# Additional Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/README.md](week01_intro/README.md)
- [week01_intro/project_starter_evolution_strategies.ipynb](week01_intro/project_starter_evolution_strategies.ipynb)
- [yet_another_week/README.md](yet_another_week/README.md)
- [yet_another_week/_resource/cliffworld.png](yet_another_week/_resource/cliffworld.png)
- [yet_another_week/_resource/conv_salary_architecture.odp](yet_another_week/_resource/conv_salary_architecture.odp)
- [yet_another_week/_resource/conv_salary_architecture.png](yet_another_week/_resource/conv_salary_architecture.png)
- [yet_another_week/_resource/do_something_scst.png](yet_another_week/_resource/do_something_scst.png)
- [yet_another_week/_resource/dqn_arch.odp](yet_another_week/_resource/dqn_arch.odp)
- [yet_another_week/_resource/dqn_arch.png](yet_another_week/_resource/dqn_arch.png)

</details>



This document covers advanced reinforcement learning topics that extend beyond the core algorithms discussed in the main track. These topics represent cutting-edge research areas that expand RL capabilities into new domains and paradigms. For information about Sequence-to-Sequence models and Partially Observable MDPs, refer to [Sequence-to-Sequence Models](#6.1) and [Partially Observable MDPs](#6.2) respectively.

## Imitation and Inverse Reinforcement Learning

Imitation Learning (IL) and Inverse Reinforcement Learning (IRL) focus on learning from expert demonstrations rather than reward signals. While standard RL assumes a reward function is provided, these approaches learn directly from expert behavior.

### Key Techniques

- **Behavioral Cloning**: Direct supervised learning from state-action pairs
- **Generative Adversarial Imitation Learning (GAIL)**: Uses adversarial training to match expert behavior
- **Maximum Entropy IRL**: Infers the most general reward function that explains expert behavior

**Diagram: Imitation/Inverse RL Paradigms**

```mermaid
graph TD
    subgraph "Learning Paradigms"
        StandardRL["Standard RL"]
        IL["Imitation Learning"]
        IRL["Inverse RL"]
    end
    
    subgraph "Components"
        ExpertDemos["Expert Demonstrations"]
        RewardFunc["Reward Function"]
        Policy["Policy"]
    end
    
    ExpertDemos --> IL
    ExpertDemos --> IRL
    IL --> Policy
    IRL --> RewardFunc
    RewardFunc --> StandardRL
    StandardRL --> Policy
```

Sources: yet_another_week/README.md

## Multi-Agent Reinforcement Learning (MARL)

Multi-Agent RL deals with environments containing multiple learning agents that interact with each other. MARL introduces unique challenges not found in single-agent settings, such as non-stationarity (other agents are also learning) and coordination requirements.

### Key Challenges

- **Non-stationarity**: The environment appears non-stationary as other agents learn and change their policies
- **Partial observability**: Agents typically have limited observations of the full environment state
- **Credit assignment**: Determining individual agent contributions to team success
- **Coordination**: Enabling effective cooperation between agents

### Approaches

1. **Independent Learning**: Each agent learns independently, treating other agents as part of the environment
2. **Centralized Training with Decentralized Execution**: Train with full information but execute based on local observations
3. **Fully Centralized**: Treat the multi-agent problem as a single-agent problem with a joint action space

**Diagram: Multi-Agent RL System Architecture**

```mermaid
graph TD
    subgraph "Environment"
        GlobalState["Global State"]
    end
    
    subgraph "Agent 1"
        Obs1["Observation 1"]
        Policy1["Policy 1"]
        Action1["Action 1"]
    end
    
    subgraph "Agent 2"
        Obs2["Observation 2"]
        Policy2["Policy 2"]
        Action2["Action 2"]
    end
    
    subgraph "Training Systems"
        CentralizedCritic["Centralized Critic"]
        RewardShaping["Reward Shaping"]
        CommProtocol["Communication Protocol"]
    end
    
    GlobalState --> Obs1
    GlobalState --> Obs2
    
    Obs1 --> Policy1
    Obs2 --> Policy2
    
    Policy1 --> Action1
    Policy2 --> Action2
    
    Action1 --> GlobalState
    Action2 --> GlobalState
    
    GlobalState --> CentralizedCritic
    CentralizedCritic --> Policy1
    CentralizedCritic --> Policy2
    
    RewardShaping --> Policy1
    RewardShaping --> Policy2
    
    Policy1 <--> CommProtocol
    Policy2 <--> CommProtocol
```

Sources: yet_another_week/README.md

## Hierarchical Reinforcement Learning

Hierarchical RL introduces temporal abstraction to reinforcement learning by organizing policies into hierarchies. This enables more efficient learning on complex tasks with long horizons or sparse rewards.

### Key Frameworks

- **Options Framework**: Defines temporally extended actions (options) with their own policies, termination conditions
- **Feudal Networks (FEUdal Networks)**: Manager-worker hierarchy where high-level policies set goals for low-level policies
- **MAXQ Decomposition**: Decomposes a task into a hierarchy of subtasks

Hierarchical RL helps with:
- Exploration in sparse reward environments
- Transfer learning between related tasks
- Learning long-horizon tasks

Sources: yet_another_week/README.md

## Evolution Strategies

Evolution Strategies (ES) provide a gradient-free alternative to policy gradient methods. Instead of using backpropagation to compute policy gradients, ES applies random perturbations to policy parameters and evaluates them in parallel.

### Evolution Strategies Implementation

ES can be implemented in parallel across multiple CPUs or machines, making it highly scalable. The repository includes a project starter for implementing ES.

**Diagram: Evolution Strategies Implementation**

```mermaid
graph TD
    ES["Evolution Strategies"]
    
    subgraph "Implementation Components"
        PolicyParams["Policy Parameters θ"]
        Noise["Random Noise Generation"]
        Evaluation["Parallel Evaluation\nusing joblib"]
        ParamUpdate["Parameter Update\nθ ← θ + α(1/nσ)∑Riεi"]
    end
    
    subgraph "Repository Functions"
        dumps["dumps() - Redis Storage\nproject_starter_evolution_strategies.ipynb"]
        loads["loads() - Redis Loading\nproject_starter_evolution_strategies.ipynb"]
        make_pong["make_pong() - Environment Creator\nproject_starter_evolution_strategies.ipynb"]
    end
    
    subgraph "Implementation Milestones"
        SingleThread["Basic ES Prototype\nSingle Thread on CartPole"]
        Parallel["Parallel ES Implementation"]
        Distributed["Distributed ES on Multiple PCs"]
        Atari["ES for Atari Pong"]
    end
    
    ES --> PolicyParams
    PolicyParams --> Noise
    Noise --> Evaluation
    Evaluation --> ParamUpdate
    ParamUpdate --> PolicyParams
    
    Evaluation --> make_pong
    dumps <--> ParamUpdate
    loads <--> PolicyParams
    
    ES --> SingleThread
    SingleThread --> Parallel
    Parallel --> Distributed
    Distributed --> Atari
```

The repository provides a starter notebook with these implementation objectives:
- Basic single-thread ES implementation for CartPole
- Parallel implementation using joblib
- Distributed implementation across multiple machines using Redis
- Application to Atari Pong environment

Sources: week01_intro/project_starter_evolution_strategies.ipynb

## Distributional Reinforcement Learning

Distributional RL moves beyond learning expected returns to learn the full distribution of possible returns. This approach captures the inherent uncertainty and multimodality in returns.

### Key Algorithms

- **C51**: Represents return distributions with a fixed set of atoms
- **QR-DQN**: Uses quantile regression to estimate the return distribution
- **IQN**: Implicit quantile networks for flexible distribution modeling

Distributional RL has shown performance improvements over traditional RL methods on various tasks and provides better uncertainty estimation.

Sources: yet_another_week/README.md

## World Models for RL

World Models involve learning a model of environment dynamics to enable planning and improved sample efficiency. They can be used for:

1. **Imagination-based planning**: Simulating trajectories to evaluate policies without environment interaction
2. **Model-based RL**: Using the learned model to optimize policies directly
3. **Data augmentation**: Generating synthetic experience to improve sample efficiency

The repository references the [World Models GitHub](https://worldmodels.github.io/) as a resource for further exploration.

Sources: yet_another_week/README.md

## Knowledge Transfer in RL

Knowledge transfer enables learning from one task to accelerate learning on related tasks. Techniques include:

1. **Transfer Learning**: Transferring knowledge from a source task to a target task
2. **Multi-task Learning**: Learning multiple tasks simultaneously to find common structure
3. **Meta-Learning**: Learning to learn, enabling rapid adaptation to new tasks

Sources: yet_another_week/README.md

## Additional Resources

The repository compiles several useful resources for exploring these advanced topics:

| Topic | Type | Resource Link |
|-------|------|--------------|
| Imitation Learning | Assignment | Berkeley CS294 [homework](http://rll.berkeley.edu/deeprlcourse/docs/hw1.pdf) |
| Inverse RL | Video | Chelsea Finn's [lecture](https://www.youtube.com/watch?v=d9DlQSJQAoI) |
| Inverse RL | Video | Udacity [videos](https://www.youtube.com/watch?v=h7uGyBcIeII) |
| Distributional RL | Video | [Lecture](https://www.youtube.com/watch?v=bsuvM1jO-4w) |
| World Models | Blog | [World Models GitHub](https://worldmodels.github.io/) |
| Knowledge Transfer | Video | Berkeley CS294 [lecture](https://www.youtube.com/watch?v=Hx4XpVdJOI0) |
| Hierarchical RL | Paper | Feudal Networks [arxiv](https://arxiv.org/abs/1703.01161) |
| Hierarchical RL | Video | Roy Fox [lecture](https://www.youtube.com/watch?v=x_QjJry0hTc) |
| Multi-Agent RL | Video | Thoro Graepel [lecture](https://www.youtube.com/watch?v=CvL-KV3IBcM) |
| Multi-Agent RL | Video | Balaraman Ravindran [lecture](https://www.youtube.com/watch?v=K5MlmO0UJtI) |

Other useful resource collections:
- [awesome_rl](https://github.com/aikorea/awesome-rl/) - A curated list of resources
- [junhyukoh's list](https://github.com/junhyukoh/deep-reinforcement-learning-papers)
- [muupan's list](https://github.com/muupan/deep-reinforcement-learning-papers)

Sources: yet_another_week/README.md

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/pong.py](week01_intro/pong.py)
- [week02_value_based/mdp.py](week02_value_based/mdp.py)
- [week04_[recap]_deep_learning/mnist.py](week04_[recap]_deep_learning/mnist.py)
- [week04_[recap]_deep_learning/notmnist.py](week04_[recap]_deep_learning/notmnist.py)
- [week07_seq2seq/basic_model_tf.py](week07_seq2seq/basic_model_tf.py)
- [week07_seq2seq/basic_model_torch.py](week07_seq2seq/basic_model_torch.py)
- [week07_seq2seq/voc.py](week07_seq2seq/voc.py)
- [week08_pomdp/atari_util.py](week08_pomdp/atari_util.py)
- [week08_pomdp/env_pool.py](week08_pomdp/env_pool.py)

</details>



This page documents the development and utility tools included in the Practical_RL repository. These tools provide essential infrastructure for building, testing, and experimenting with reinforcement learning algorithms. Unlike the algorithm implementations, these utilities focus on data processing, environment management, visualization, and common helper functions.

For information about specific reinforcement learning algorithms, please refer to [Fundamental RL Concepts](#2) or [Deep Q-Networks](#3). For environment wrappers specifically for specialized topics like POMDPs, see [Specialized Topics](#6).

## Environment Management Tools

Environment management tools provide standardized interfaces and preprocessing capabilities for different reinforcement learning environments.

### MDP Framework

The repository includes a flexible Markov Decision Process (MDP) framework that serves as the foundation for many of the tabular and basic reinforcement learning algorithms.

```mermaid
classDiagram
    class "MDP" {
        +__init__(transition_probs, rewards, initial_state, seed)
        +get_all_states()
        +get_possible_actions(state)
        +is_terminal(state)
        +get_next_states(state, action)
        +get_transition_prob(state, action, next_state)
        +get_reward(state, action, next_state)
        +reset()
        +step(action)
        +render()
    }
    
    class "FrozenLakeEnv" {
        +__init__(desc, map_name, slip_chance, seed)
        +render()
    }
    
    MDP <|-- FrozenLakeEnv
```

The `MDP` class provides a general framework for defining Markov Decision Processes with the following key features:
- Support for arbitrary state and action spaces
- Methods for defining transition probabilities and rewards
- Standard interface compatible with OpenAI Gym
- Methods for querying the MDP structure

The `FrozenLakeEnv` extends the base MDP class to implement the classic FrozenLake environment with customizable maps and slippage probability.

Sources: [week02_value_based/mdp.py:15-138](), [week02_value_based/mdp.py:140-249]()

### Environment Preprocessing

The repository includes utilities for preprocessing environment observations, particularly for pixel-based environments like Atari games.

```mermaid
classDiagram
    class "PreprocessAtari" {
        +__init__(env, height, width, color, crop, n_frames, dim_order, reward_scale)
        +reset()
        +step(action)
        +update_buffer(img)
        +preproc_image(img)
    }
    
    class "Gymnasium.Wrapper" {
        +__init__(env)
    }
    
    Gymnasium.Wrapper <|-- PreprocessAtari
```

The `PreprocessAtari` wrapper provides:
- Image resizing to a standardized format
- Grayscale conversion (optional)
- Frame stacking for temporal information
- Support for different dimension orderings (PyTorch vs TensorFlow)
- Reward scaling

Sources: [week08_pomdp/atari_util.py:7-63](), [week01_intro/pong.py:14-47]()

### Environment Pooling

For algorithms that benefit from parallel environment interactions, the repository provides an environment pooling mechanism.

```mermaid
flowchart TD
    A["EnvPool"] -->|"creates"| B["Multiple Environments"]
    A -->|"maintains"| C["Agent State"]
    A -->|"provides"| D["interact() method"]
    D -->|"returns"| E["Observation Sequences"]
    D -->|"returns"| F["Action Sequences"]
    D -->|"returns"| G["Reward Sequences"]
    D -->|"returns"| H["Is-alive Sequences"]
```

The `EnvPool` class:
- Maintains multiple parallel environment instances
- Keeps track of agent memory states for recurrent policies
- Handles automatic environment resets when episodes terminate
- Returns batched interaction sessions suitable for batch training

Sources: [week08_pomdp/env_pool.py:11-111]()

## Data Processing Utilities

The repository includes utilities for loading, preprocessing, and manipulating various types of data required for different RL tasks.

### Dataset Loaders

For supervised learning tasks (often used as baselines or for pretraining), the repository includes utilities for loading common datasets.

```mermaid
flowchart TD
    A["load_notmnist()"] -->|"returns"| B["X_train, y_train, X_test, y_test"]
    A -->|"processes"| C["notMNIST_small directory"]
    C -->|"contains"| D["Images of letters A-J"]
    
    E["load_dataset()"] -->|"returns"| F["X_train, y_train, X_val, y_val, X_test, y_test"]
    E -->|"downloads"| G["MNIST files"]
    G -->|"contain"| H["Images of digits 0-9"]
```

Key dataset loading utilities:
- `load_notmnist()`: Loads the notMNIST dataset (letters A-J in different fonts)
- `load_dataset()`: Loads the standard MNIST dataset (handwritten digits)

Both utilities handle:
- Automatic downloading of datasets if missing
- Image preprocessing (resizing, normalization)
- Train/test splitting
- Optional one-hot encoding of labels

Sources: [week04_[recap]_deep_learning/notmnist.py:10-52](), [week04_[recap]_deep_learning/mnist.py:8-58]()

### Sequence Processing

For sequence-based tasks (like those in the seq2seq section), the repository includes utilities for processing text and other sequential data.

```mermaid
classDiagram
    class "Vocab" {
        +__init__(tokens, bos, eos, sep)
        +from_lines(lines, bos, eos, sep)
        +tokenize(string)
        +to_matrix(lines, max_len)
        +to_lines(matrix, crop)
    }
```

The `Vocab` class provides:
- Management of token vocabularies with special tokens (BOS, EOS)
- Tokenization and detokenization of sequences
- Conversion between text and matrix representations
- Padding and cropping of sequences to fixed lengths

Sources: [week07_seq2seq/voc.py:4-72]()

## Neural Network Utilities

The repository contains utilities for building and manipulating neural networks in both PyTorch and TensorFlow.

### Sequence Masking and Processing

For handling variable-length sequences in neural network models:

```mermaid
flowchart LR
    A["infer_mask()"] -->|"creates"| B["Binary mask matrix"]
    C["infer_length()"] -->|"computes"| D["Sequence length vector"]
    E["to_one_hot()"] -->|"converts"| F["Indices to one-hot vectors"]
```

Key utilities:
- `infer_mask`: Creates attention masks based on sequence ending tokens
- `infer_length`: Computes actual sequence lengths for variable-length batches
- `to_one_hot`: Converts integer indices to one-hot encoded vectors

These utilities are available in both PyTorch and TensorFlow implementations, with similar interfaces but framework-specific implementations.

Sources: [week07_seq2seq/basic_model_torch.py:132-185](), [week07_seq2seq/basic_model_tf.py:198-240]()

## Model Architecture Tools

The repository provides building blocks for creating common architectures used in reinforcement learning.

### Basic Sequence Models

For sequence-to-sequence tasks, the repository provides basic model implementations that can be extended:

```mermaid
classDiagram
    class "BasicTranslationModel" {
        +__init__(inp_voc, out_voc, emb_size, hid_size)
        +encode(inp, **flags)
        +decode(prev_state, prev_tokens, **flags)
        +forward(inp, out, eps, **flags)
        +translate(inp, greedy, max_len, eps, **flags)
    }
```

These models implement:
- Encoder-decoder architecture with recurrent neural networks
- Embedding layers for input and output tokens
- Greedy and sampling-based sequence generation
- Log-probability calculation for training

Sources: [week07_seq2seq/basic_model_torch.py:10-127](), [week07_seq2seq/basic_model_tf.py:14-173]()

## Visualization Tools

The repository includes tools for visualizing Markov Decision Processes and their solutions.

```mermaid
flowchart TD
    A["plot_graph()"] -->|"creates"| B["Basic MDP graph visualization"]
    C["plot_graph_with_state_values()"] -->|"creates"| D["MDP graph with state values"]
    E["plot_graph_optimal_strategy_and_state_values()"] -->|"creates"| F["MDP graph with optimal policy and values"]
```

These visualization tools:
- Represent states and actions as nodes in a directed graph
- Show transition probabilities and rewards on the edges
- Optionally visualize state values and optimal policies
- Use the graphviz library for rendering

Sources: [week02_value_based/mdp.py:252-357]()

## Integration Patterns

These development tools are designed to work together in a modular fashion, supporting the entire reinforcement learning workflow.

```mermaid
flowchart TD
    A["Environment Wrappers"] -->|"provide"| B["Standardized Interface"]
    B -->|"used by"| C["RL Algorithms"]
    
    D["Data Utilities"] -->|"feed into"| E["Neural Network Models"]
    E -->|"used by"| C
    
    F["Environment Pool"] -->|"enables"| G["Parallel Training"]
    G -->|"accelerates"| C
    
    H["Visualization Tools"] -->|"help debug"| C
```

Common integration patterns include:
1. Wrapping environments for preprocessing before passing to algorithms
2. Using data utilities to prepare batches for neural network training
3. Using environment pools for collecting experience in parallel
4. Visualizing MDPs and policies to understand algorithm behavior

## Best Practices

When using these development tools, the following best practices are recommended:

1. **Environment Standardization**: Always wrap environments to ensure consistent observation and action spaces across different environments.

2. **Batch Processing**: Use batched operations where possible to maximize computational efficiency, especially on GPUs.

3. **Memory Management**: Be mindful of memory usage when collecting experiences, especially with high-dimensional observations like images.

4. **Framework Consistency**: When building custom components, maintain consistent interfaces with the existing tools to enable interoperability.

5. **Error Handling**: Add appropriate error checking when processing data to catch common issues early (e.g., checking for NaN values, validating input shapes).

By leveraging these development tools, reinforcement learning practitioners can focus on algorithm development rather than infrastructure concerns.

---

# Page: Data Loading and Preprocessing

# Data Loading and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/pong.py](week01_intro/pong.py)
- [week04_[recap]_deep_learning/mnist.py](week04_[recap]_deep_learning/mnist.py)
- [week04_[recap]_deep_learning/notmnist.py](week04_[recap]_deep_learning/notmnist.py)

</details>



## Purpose and Scope

This document explains the data loading and preprocessing utilities available in the Practical_RL repository. It covers how various types of data (images, game frames) are loaded, normalized, and transformed to prepare them for reinforcement learning algorithms. For information about environment-specific wrappers, see [Environment Wrappers](#7.2).

## Overview of Data Preprocessing in RL

Data preprocessing is a critical step in reinforcement learning pipelines that transforms raw inputs into a format suitable for learning algorithms. In the Practical_RL repository, preprocessing utilities handle tasks such as:

- Loading and preprocessing standard machine learning datasets (MNIST, notMNIST)
- Processing Atari game frames for reinforcement learning tasks
- Normalizing and transforming input data to stabilize training

The general preprocessing workflow in the repository follows this pattern:

```mermaid
flowchart LR
    A["Raw Data"] --> B["Loading"]
    B --> C["Initial Processing"]
    C --> D["Normalization"]
    D --> E["Formatting"]
    E --> F["Train/Test Split"]
    F --> G["Preprocessed Data"]
```

Sources: [week04_[recap]_deep_learning/notmnist.py]()), [week04_[recap]_deep_learning/mnist.py](), [week01_intro/pong.py]()

## Dataset-Specific Preprocessing

### MNIST Dataset Preprocessing

The MNIST dataset contains 28x28 grayscale images of handwritten digits (0-9). The preprocessing pipeline is implemented in the `load_dataset()` function:

```mermaid
flowchart TD
    A["Binary MNIST Files"] --> B["load_mnist_images()"]
    C["Binary Label Files"] --> D["load_mnist_labels()"]
    B --> E["Reshape to (N,1,28,28)"]
    E --> F["Normalize by 256"]
    D --> G["Convert to Integer Arrays"]
    F --> H["Split Data"]
    G --> H
    H --> I["Training Set (50k)"]
    H --> J["Validation Set (10k)"]
    H --> K["Test Set (10k)"]
```

Key preprocessing steps:
1. The data is loaded from compressed binary files with `gzip.open()`
2. Images are reshaped to (examples, channels, rows, columns) format
3. Pixel values are normalized to [0,1] range by dividing by 256
4. Data is split into training, validation, and test sets

Sources: [week04_[recap]_deep_learning/mnist.py:23-58]()

### notMNIST Dataset Preprocessing

The notMNIST dataset contains grayscale images of letters A-J from various fonts. The `load_notmnist()` function implements the preprocessing:

```mermaid
flowchart TD
    A["notMNIST Directory"] --> B["glob() to Find Image Files"]
    B --> C["imread() and resize()"]
    C --> D["Stack Images"]
    D --> E["Z-score Normalization"]
    B --> F["Extract Class Labels"]
    F --> G["Convert to Integers/One-hot"]
    E --> H["train_test_split()"]
    G --> H
    H --> I["Training Set"]
    H --> J["Test Set"]
```

Key preprocessing steps:
1. Images are loaded from files using `imread()` 
2. Each image is resized to the specified dimensions (default: 28x28)
3. Images are stacked into a 4D array and normalized using Z-score normalization
4. Class labels are converted to integers or one-hot encoded vectors
5. Data is split into training and test sets using `train_test_split()`

Sources: [week04_[recap]_deep_learning/notmnist.py:10-52]()

### Atari Game Frame Preprocessing

The `PreprocessAtari` wrapper class handles preprocessing of Atari game frames for reinforcement learning:

```mermaid
flowchart TD
    A["Raw Game Frame"] --> B["preproc_image()"]
    B --> C["Crop Frame"]
    C --> D["Resize to (42,42)"]
    D --> E["Convert to Grayscale"]
    E --> F["Normalize (/255)"]
    F --> G["update_buffer()"]
    G --> H["Frame Buffer (n_frames)"]
```

Key preprocessing steps:
1. Raw frames are cropped to remove irrelevant areas
2. Cropped frames are resized to smaller dimensions (default: 42x42)
3. Frames are converted to grayscale
4. Pixel values are normalized to [0,1] range
5. Processed frames are stored in a buffer that maintains the last n frames

Sources: [week01_intro/pong.py:14-47]()

## Integration with RL Systems

Preprocessing is tightly integrated into the reinforcement learning workflow. For Atari environments, the preprocessing is encapsulated in an environment wrapper:

```mermaid
flowchart LR
    A["gym.make('PongDeterministic-v0')"] --> B["PreprocessAtari Wrapper"]
    B --> C["Environment with Integrated Preprocessing"]
    
    D["Agent"] -- "action" --> C
    C -- "preprocessed observation, reward, done, info" --> D
```

The `PreprocessAtari` wrapper standardizes the observation format by:
1. Implementing the Gym interface (`reset()`, `step()`)
2. Automatically applying preprocessing to all observations
3. Maintaining a buffer of recent frames to provide temporal context

Sources: [week01_intro/pong.py:9-47]()

## Preprocessing Techniques

### Normalization Methods

The repository employs two primary normalization techniques:

1. **Division by Maximum Value**:
   ```python
   # Normalize to [0,1] by dividing by 255
   img = img.astype('float32') / 255.
   ```

2. **Z-score Normalization**:
   ```python
   # Normalize to mean 0, std 1
   data = (data - np.mean(data)) / np.std(data)
   ```

Sources: [week01_intro/pong.py:46](), [week04_[recap]_deep_learning/notmnist.py:36-37]()

### Frame Stacking

For sequential environments, the repository implements frame stacking to provide temporal context:

```mermaid
flowchart TD
    A["New Frame"] --> B["preproc_image()"]
    B --> C["Processed Frame"]
    C --> D["update_buffer()"]
    D --> E["Frame Buffer"]
    E --> F["Stacked Frames (Observation)"]
    
    subgraph "Buffer Contents"
    G["Frame t (newest)"]
    H["Frame t-1"]
    I["Frame t-2"]
    J["Frame t-3 (oldest)"]
    end
    
    E --- G
    E --- H
    E --- I
    E --- J
```

The implementation uses a numpy array to store multiple consecutive frames, with new frames replacing the oldest ones in the buffer.

Sources: [week01_intro/pong.py:38-40]()

## Implementation Details

### MNIST Loading

The MNIST loader downloads and processes files in Yann LeCun's binary format:

```python
# Loading image data from binary file
with gzip.open(filename, 'rb') as f:
    data = np.frombuffer(f.read(), np.uint8, offset=16)
data = data.reshape(-1, 1, 28, 28)
return data / np.float32(256)
```

Sources: [week04_[recap]_deep_learning/mnist.py:23-35]()

### notMNIST Loading

The notMNIST loader works with a directory structure where each subfolder represents a class:

```python
# Iterate through images
for img_path in glob(os.path.join(path, '*/*')):
    class_i = img_path.split(os.sep)[-2]
    # Process each image
    data.append(resize(imread(img_path), img_shape))
    labels.append(class_i)
```

Sources: [week04_[recap]_deep_learning/notmnist.py:24-34]()

### Atari Frame Processing

The `PreprocessAtari` class applies several transformations to raw game frames:

```python
def preproc_image(self, img):
    """what happens to the observation"""
    img = self.crop(img)
    img = imresize(img, self.img_size).mean(-1)
    img = img.astype('float32') / 255.
    return img
```

Sources: [week01_intro/pong.py:42-47]()

## Best Practices

When using the preprocessing utilities in Practical_RL, consider these best practices:

1. **Consistent preprocessing**: Always apply the same preprocessing during training and evaluation
2. **Parameter tuning**: Experiment with preprocessing parameters (image dimensions, normalization methods)
3. **Validation**: Visualize preprocessed data to verify that important features are preserved
4. **Memory efficiency**: For large datasets, consider batch processing to manage memory usage
5. **Custom preprocessing**: When implementing preprocessing for new environments, follow existing patterns for consistency

## Summary

The Practical_RL repository provides specialized utilities for data loading and preprocessing that address the specific needs of reinforcement learning tasks. These utilities handle various data formats and transform them into standardized representations suitable for RL algorithms. Understanding these preprocessing techniques is essential for implementing effective reinforcement learning systems with the repository.

Sources: [week04_[recap]_deep_learning/notmnist.py](), [week04_[recap]_deep_learning/mnist.py](), [week01_intro/pong.py]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week02_value_based/mdp.py](week02_value_based/mdp.py)
- [week06_policy_based/a2c-optional.ipynb](week06_policy_based/a2c-optional.ipynb)
- [week06_policy_based/atari_wrappers.py](week06_policy_based/atari_wrappers.py)
- [week06_policy_based/env_batch.py](week06_policy_based/env_batch.py)
- [week06_policy_based/runners.py](week06_policy_based/runners.py)
- [week07_seq2seq/basic_model_tf.py](week07_seq2seq/basic_model_tf.py)
- [week07_seq2seq/basic_model_torch.py](week07_seq2seq/basic_model_torch.py)
- [week07_seq2seq/voc.py](week07_seq2seq/voc.py)
- [week08_pomdp/atari_util.py](week08_pomdp/atari_util.py)
- [week08_pomdp/env_pool.py](week08_pomdp/env_pool.py)

</details>



Environment wrappers are a crucial component in reinforcement learning that allow for modifying environment behavior without changing the underlying environment code. This page documents the various environment wrappers implemented in the Practical RL repository, their purposes, and how they work together to facilitate preprocessing, batching, and monitoring of RL environments.

## Overview

The Practical RL repository provides a set of wrappers that extend functionality of environments from the Gymnasium library. These wrappers are primarily used to:

1. Preprocess observations (especially for image-based environments like Atari)
2. Modify rewards for better training stability
3. Handle episode termination conditions
4. Enable parallel environment execution
5. Collect and report statistics

```mermaid
flowchart TD
    subgraph "Environment Wrappers System"
        A["Base Environment"] --> B["Observation Wrappers"]
        B --> C["Action Wrappers"]
        C --> D["Reward Wrappers"]
        D --> E["Monitoring Wrappers"]
        
        F["Batching & Parallelization"] -.-> A
        
        G["nature_dqn_env()"] --> H["Standard Wrapper Stack"]
    end
    
    A --> |"Provides raw data"| B
    B --> |"Processed observations"| C
    C --> |"Modified actions"| D
    D --> |"Shaped rewards"| E
    E --> |"Metrics & logs"| I["Agent"]
    
    G --> |"Creates complete wrapper chain"| I
```

Sources: [week06_policy_based/atari_wrappers.py:1-418]()

## Core Wrapper Types

The wrapper system builds on Gymnasium's wrapper classes. The key categories are:

| Wrapper Type | Purpose | Examples |
|-------------|---------|----------|
| `Wrapper` | Basic wrapper that can modify any aspect | `EpisodicLife`, `FireReset` |
| `ObservationWrapper` | Specifically modifies observations | `ImagePreprocessing`, `MaxBetweenFrames` |
| `RewardWrapper` | Modifies reward values | `ClipReward` |
| `ActionWrapper` | Modifies agent actions | *(Not implemented in this codebase)* |

Sources: [week06_policy_based/atari_wrappers.py:7-8]()

### Wrapper Stacking

Wrappers are designed to be stacked to create processing pipelines. The following diagram shows how wrappers can be chained together:

```mermaid
graph LR
    E["Environment"] --> W1["Wrapper 1"]
    W1 --> W2["Wrapper 2"]
    W2 --> W3["Wrapper 3"]
    W3 --> A["Agent"]
    
    subgraph "Wrapper Application Process"
        S1["step(action)"] --> |"modified by wrappers"| S2["processed step"]
        R1["reset()"] --> |"modified by wrappers"| R2["processed reset"]
    end
```

Sources: [week06_policy_based/atari_wrappers.py:379-418]()

## Observation Preprocessing Wrappers

### Image Preprocessing

For image-based environments like Atari, several observation wrappers are provided to process raw frames:

```mermaid
graph TD
    subgraph "Image Preprocessing Pipeline"
        Raw["Raw RGB Frame"] --> MP["MaxBetweenFrames"]
        MP --> SF["SkipFrames"]
        SF --> IP["ImagePreprocessing"]
        IP --> QF["QueueFrames"]
        QF --> SA["SwapImageAxes"]
    end
    
    Raw --> |"High dimensional RGB"| MP
    MP --> |"Reduced flickering"| SF
    SF --> |"Temporal downsampling"| IP
    IP --> |"Grayscale + resize"| QF
    QF --> |"Frame stacking"| SA
    SA --> |"Channel-first format"| Agent["Agent Input"]
```

Sources: [week06_policy_based/atari_wrappers.py:108-182](), [week08_pomdp/atari_util.py:7-63]()

Key image preprocessing wrappers include:

1. **`ImagePreprocessing`** - Handles grayscale conversion and resizing of images.
   ```python
   # Example configuration
   env = ImagePreprocessing(env, height=84, width=84, grayscale=True)
   ```

2. **`MaxBetweenFrames`** - Reduces flickering in games by taking the maximum pixel value between consecutive frames.

3. **`QueueFrames`** - Stacks multiple frames together, providing temporal information to the agent.

4. **`SwapImageAxes`** - Rearranges dimensions for frameworks like PyTorch that expect channel-first format.

Sources: [week06_policy_based/atari_wrappers.py:108-237]()

### Frame Stacking and Temporal Processing

Frame stacking is essential for environments where motion or temporal information is important:

| Wrapper | Purpose | Configuration |
|---------|---------|---------------|
| `QueueFrames` | Stacks N frames together | `nframes` - Number of frames to stack |
| `SkipFrames` | Repeats the same action for N frames | `nskip` - Number of frames to skip |
| `MaxBetweenFrames` | Takes maximum of 2 consecutive frames | Required for flickering reduction |

Sources: [week06_policy_based/atari_wrappers.py:141-211]()

## Episode Management Wrappers

Several wrappers modify how episodes are handled:

1. **`EpisodicLife`** - Makes the agent lose a life considered as episode termination, which can improve learning in games with multiple lives.

2. **`FireReset`** - Automatically fires the FIRE action on reset for games that require this to start.

3. **`StartWithRandomActions`** - Performs random actions at the beginning of episodes to introduce stochasticity.

```mermaid
graph TD
    Reset["env.reset()"] --> EL["EpisodicLife Wrapper"]
    EL --> FR["FireReset Wrapper"]
    FR --> SRA["StartWithRandomActions Wrapper"]
    SRA --> Agent["Agent receives initial state"]
    
    EL --> |"Handles life termination"| Terminal["Episode termination"]
    Terminal --> EL
```

Sources: [week06_policy_based/atari_wrappers.py:18-106]()

## Reward Modification

Reward shaping is often necessary for stable training:

- **`ClipReward`** - Clips rewards to {-1, 0, 1} by taking the sign of the reward, reducing variance and preventing value function instability.

Sources: [week06_policy_based/atari_wrappers.py:213-217]()

## Parallel Environment Execution

The repository provides multiple approaches to parallelizing environments:

### Environment Batching

```mermaid
graph TD
    subgraph "Parallel Environment System"
        A["ParallelEnvBatch"] --> B1["Worker Process 1"]
        A --> B2["Worker Process 2"]
        A --> B3["Worker Process n"]
        
        B1 --> C1["Environment 1"]
        B2 --> C2["Environment 2"]
        B3 --> C3["Environment n"]
    end
    
    A --> |"step(actions)"| D["Batched step"]
    D --> |"Observations"| E["Agent"]
    E --> |"Batched actions"| A
```

Sources: [week06_policy_based/env_batch.py:165-244]()

The key classes for parallel execution are:

1. **`EnvBatch`** - Base class for batched environments.

2. **`ParallelEnvBatch`** - Uses multiprocessing to run environments in parallel.

3. **`SingleEnvBatch`** - Wrapper to present a single environment with the same interface as a batched environment.

Sources: [week06_policy_based/env_batch.py:44-138](), [week08_pomdp/env_pool.py:11-111]()

## Monitoring and Logging

The repository provides wrappers for collecting and reporting environment statistics:

### Summary Wrappers

- **`SummariesBase`** - Base class for summary collection.
- **`TensorboardSummaries`** - Writes environment statistics to TensorBoard.
- **`NumpySummaries`** - Collects statistics in NumPy arrays.

These wrappers track metrics like:
- Episode total rewards
- Moving average rewards
- Episode lengths
- Min/max rewards

Sources: [week06_policy_based/atari_wrappers.py:239-348]()

## Nature DQN Environment

The repository provides a ready-to-use function to create an environment with the same preprocessing as in the DeepMind Nature DQN paper:

```mermaid
graph TD
    subgraph "nature_dqn_env Function"
        A["Raw Atari Environment"] --> B["EpisodicLife"]
        B --> C["FireReset*"]
        C --> D["StartWithRandomActions"]
        D --> E["MaxBetweenFrames"]
        E --> F["SkipFrames"]
        F --> G["ImagePreprocessing"]
        G --> H["QueueFrames"]
        H --> I["SwapImageAxes"]
        I --> J["ClipReward*"]
    end
    
    A --> |"raw observations"| B
    J --> |"processed observations"| K["Agent"]
    
    note["* FireReset only if needed\n* ClipReward if enabled"]
```

Sources: [week06_policy_based/atari_wrappers.py:379-418]()

The `nature_dqn_env` function creates a complete wrapper stack for Atari environments:

```python
# Example usage
env = nature_dqn_env(
    env_id="BreakoutNoFrameskip-v4", 
    nenvs=8,               # Number of parallel environments
    summaries="Tensorboard", # Logging method
    clip_reward=True       # Whether to clip rewards
)
```

This function also supports creating batched environments that run in parallel for more efficient training.

Sources: [week06_policy_based/atari_wrappers.py:379-418](), [week06_policy_based/a2c-optional.ipynb:75-87]()

## Usage in the Repository

Environment wrappers are used throughout the repository, particularly in:

1. **Policy-based methods** such as A2C, where parallel environments enhance training efficiency.

2. **POMDP experiments** where observation preprocessing is critical.

3. **Sequence-to-sequence models** where environment interaction needs to be standardized.

For example, in the A2C implementation, environment wrappers are used to create a batch of parallel environments:

```python
env = nature_dqn_env(env_name, nenvs=nenvs, summaries=summaries)
```

This creates a complete environment setup with all necessary preprocessing and parallel execution.

Sources: [week06_policy_based/a2c-optional.ipynb:75-87](), [week06_policy_based/runners.py:6-71]()

## Integration with Runner Systems

The repository implements "runner" classes that coordinate interaction between agents and wrapped environments:

```mermaid
graph TD
    subgraph "Runner System"
        A["EnvRunner"] --> B["get_next()"]
        B --> C["policy.act()"]
        C --> D["env.step()"]
        D --> E["Apply transforms"]
        E --> F["Return trajectory"]
    end
    
    G["Agent"] --> |"Uses"| A
    A --> |"Interacts with"| H["Wrapped Environment"]
    F --> |"Training data"| G
```

Sources: [week06_policy_based/runners.py:6-71]()

The `EnvRunner` class facilitates interaction between agents and environments, while handling trajectory collection and transformation.

## Conclusion

Environment wrappers are a fundamental part of the Practical RL codebase, enabling standardized preprocessing, parallelization, and monitoring of reinforcement learning environments. The modular design allows for easy composition of wrappers to suit specific needs, while the `nature_dqn_env` function provides a convenient way to create a complete environment setup matching that used in published research.

For information about environment modeling with MDPs, see the [Markov Decision Processes](#2.1) page.

---

# Page: Educational Resources

# Educational Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [xvfb](xvfb)
- [youtube_dl_lectures.sh](youtube_dl_lectures.sh)

</details>



## Purpose and Scope

This document describes the extensive educational materials available in the Practical_RL repository, detailing how they're organized, where to find specific resources, and how to effectively use them for learning reinforcement learning concepts. The page focuses on the supplementary learning materials rather than the code implementation details, which are covered in other wiki sections such as [Fundamental RL Concepts](#2) and [Development Tools](#7).

## Resource Organization

The Practical_RL repository is structured as a comprehensive course with a variety of educational resources organized by topic and complexity level.

### Overall Structure

```mermaid
flowchart TD
    A["Practical_RL Educational Resources"] --> B["Weekly Materials"]
    A --> C["External References"]
    A --> D["Online Learning Environments"]
    A --> E["Community Resources"]
    
    B --> F["Lectures"]
    B --> G["Seminars"]
    B --> H["Homework Assignments"]
    
    F --> I["Video Lectures"]
    F --> J["Lecture Slides"]
    F --> K["Supplementary Readings"]
    
    C --> L["Reading Group Materials"]
    C --> M["Referenced Courses"]
    C --> N["Academic Papers"]
    
    D --> O["Google Colab Integration"]
    D --> P["Local Environment Setup"]
    D --> Q["Azure Notebooks Option"]
    
    E --> R["Feedback Mechanisms"]
    E --> S["Contribution Guidelines"]
```

Sources: [README.md:14-26](), [README.md:26-28]()

### Weekly Structure

Educational materials are organized into a progressive weekly structure, with each week building on concepts from previous weeks.

```mermaid
graph LR
    W1["week01_intro"] --> W2["week02_value_based"]
    W2 --> W3["week03_model_free"]
    W3 --> W4a["week04_[recap]_deep_learning"]
    W4a --> W4b["week04_approx_rl"]
    W4b --> W5["week05_explore"]
    W5 --> W6["week06_policy_based"]
    W6 --> W7a["week07_seq2seq"]
    W7a --> W8["week08_pomdp"]
    W8 --> W9["week09_policy_II"]
    W9 --> W10["week10_planning"]
    W10 --> WAD["yet_another_week"]
    
    subgraph "Weekly folder structure"
        WF["Week folder"] --> LF["lect/"]
        WF --> SF["seminar_*/"]
        WF --> HF["homework/"]
        WF --> RF["README.md"]
    end
```

Sources: [README.md:30-82]()

## Lecture Materials

### Video Lectures

The repository includes a script to download high-quality video lectures from established reinforcement learning educators, including David Silver (DeepMind), Pieter Abbeel (UC Berkeley), and John Schulman (OpenAI).

```mermaid
flowchart TD
    A["Video Lectures"] --> B["Primary Lectures"]
    A --> C["Alternative Lectures"]
    A --> D["Bonus/Supplementary Lectures"]
    
    B --> B1["David Silver's RL Course"]
    B --> B2["John Schulman's Lectures"]
    
    C --> C1["Pieter Abbeel's Lectures"]
    C --> C2["Balaraman Ravindran's Lectures"]
    
    D --> D1["Deep Learning Basics"]
    D --> D2["RNN/Sequence Modeling"]
    D --> D3["POMDPs (Ng & Baveja)"]
    
    subgraph "Download Script"
        DS["youtube_dl_lectures.sh"]
    end
```

Sources: [youtube_dl_lectures.sh:1-59](), [README.md:30-82]()

The script downloads lectures to the appropriate week folders for easy reference. For example:

| Week | Lecture Topics | Primary Source | Alternative Sources |
|------|----------------|----------------|---------------------|
| Week 1 | Introduction to RL | Silver Lecture 1 | Schulman Intro |
| Week 2 | Value-based methods | Silver MDPs | Abbeel Value Functions |
| Week 3 | Model-free RL | Silver Model-free | Abbeel/Schulman |
| Week 4 | Deep Learning/Approx. RL | DL fundamentals | Silver Function Approximation |
| Week 5 | Exploration | Silver Exploration | Schulman Exploration |
| Week 6 | Policy Gradient methods | Silver Policy Gradient | Schulman Policy Optimization |
| Week 7-8 | RNNs/POMDPs | CS231n RNNs, Ng POMDPs | Bengio, Ravindran |
| Week 9 | Advanced Policy Methods | Schulman's Lecture | - |

Sources: [youtube_dl_lectures.sh:8-58]()

### Lecture Slides

Lecture slides are referenced in the main README and available through:
- A Yandex.Disk shared folder (mentioned in the README)
- Individual lecture folders (`lect/` subdirectories)

Sources: [README.md:16]()

## Practical Learning Components

### Seminars

Each week includes seminar materials designed to provide hands-on experience with the concepts covered in lectures:

| Week | Seminar Focus | Implementation |
|------|---------------|----------------|
| Week 1 | OpenAI Gym environments, Tabular CEM | Taxi-v0, Box2D |
| Week 2 | Value iteration implementation | MDP environments |
| Week 3 | Q-learning vs SARSA comparison | Various environments |
| Week 4 | Deep Learning & Approximate Q-learning | CartPole, Atari |
| Week 5 | Bayesian exploration, MCTS | Contextual bandits, Search trees |
| Week 6 | Policy gradient implementations | REINFORCE, Actor-Critic |
| Week 7 | Sequence modeling | RNN language models |
| Week 8 | POMDP agents | A3C and DRQN for Doom/Kung-Fu |
| Week 9 | Trust region methods | Robot control with TRPO |
| Week 10 | Planning algorithms | MCTS implementations |

Sources: [README.md:34-82]()

### Homework Assignments

Homework assignments follow the course's "practicality first" philosophy, emphasizing implementation and experimentation:

- Each weekly folder contains a README with homework description
- Assignments include both required and bonus sections for deeper exploration
- Focus on practical implementation of theoretical concepts
- Many assignments use OpenAI Gym environments for standardized testing

Sources: [README.md:7-10](), [README.md:36-38]()

## Virtual Learning Environments

The course supports multiple ways to interact with the materials:

```mermaid
flowchart LR
    A["Virtual Learning Environment Options"] --> B["Google Colab"]
    A --> C["Local Installation"]
    A --> D["Azure Notebooks"]
    
    B --> E["open -> github -> yandexdataschool/practical_rl -> branch"]
    
    C --> F["Install Dependencies"]
    C --> G["Clone Repository"]
    
    subgraph "Execution Environment"
        H["Xvfb for GUI-less rendering"]
    end
```

Sources: [README.md:20-23](), [xvfb:1-42]()

### Google Colab Integration

The primary recommended online environment is Google Colab, which allows students to:
- Access notebooks directly from GitHub
- Run computationally intensive experiments on GPU/TPU hardware
- Save progress and share results

Sources: [README.md:21]()

### Local Installation

For students who prefer working locally, the repository includes:
- Dependency information (described in the Technical Issues thread)
- Helper utilities like `xvfb` for headless rendering on servers
- `.gitignore` configurations for clean workspace management

Sources: [README.md:22](), [xvfb:1-42](), [.gitignore:1-78]()

## Community and Additional Resources

### Reading Group

The repository maintains a [RL reading group](https://github.com/yandexdataschool/Practical_RL/wiki/RL-reading-group) for deeper exploration of reinforcement learning papers and concepts.

Sources: [README.md:27]()

### Online Student Resources

Several resources specifically target online learners:
- [Online Student Survival Guide](https://github.com/yandexdataschool/Practical_RL/wiki/Online-student's-survival-guide)
- Anonymous [feedback form](https://docs.google.com/forms/d/e/1FAIpQLSdurWw97Sm9xCyYwC8g3iB5EibITnoPJW2IkOVQYE_kcXPh6Q/viewform)
- Technical issues thread for troubleshooting

Sources: [README.md:16-18]()

### Course Philosophy

The educational materials reflect three core principles:

1. **Optimize for the curious** - Materials include links to deeper resources for students wanting to explore further
2. **Practicality first** - Focus on practical application of concepts, including implementation tricks and heuristics
3. **Git-course** - Encourages student contributions and improvements to the course materials

Sources: [README.md:7-10]()

## External References and Influences

The course materials acknowledge their intellectual influences, including:

- Berkeley AI course (visual materials)
- CS294 Deep RL course (conceptual framework)
- Various contributors (see GitHub contributors page)

This approach ensures students have access to diverse perspectives on reinforcement learning concepts.

Sources: [README.md:99-105]()

## Contributing to Educational Materials

The repository encourages contributions to educational materials, following the "Git-course" philosophy:

- Fixing typos in formulas
- Suggesting useful links
- Making code more readable
- Creating versions for alternative frameworks

This collaborative approach helps keep the educational resources current and comprehensive.

Sources: [README.md:7-10]()