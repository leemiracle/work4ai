<!-- source: DeepWiki mcp.deepwiki.com · repo datawhalechina/easy-rl · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [docs/README.md](docs/README.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [docs/chapter14/chapter14.md](docs/chapter14/chapter14.md)
- [docs/index.html](docs/index.html)
- [docs/res/qrcode_dangdang.png](docs/res/qrcode_dangdang.png)
- [docs/res/qrcode_jingdong.jpg](docs/res/qrcode_jingdong.jpg)
- [docs/res/qrcode_jingdong.png](docs/res/qrcode_jingdong.png)

</details>



This document provides an introduction to the Easy-RL repository (蘑菇书EasyRL), a comprehensive educational resource for reinforcement learning. This repository contains educational materials, algorithm implementations, and practical projects designed to help learners understand and apply reinforcement learning concepts.

## Purpose and Scope

Easy-RL serves as a structured educational resource for reinforcement learning, combining theoretical knowledge with practical implementations. The repository is also known as the "Mushroom Book" (蘑菇书), symbolizing how it aims to inject vitality into readers' learning journey, allowing them to explore reinforcement learning with enthusiasm and grow stronger in the field of artificial intelligence.

The material draws from multiple authoritative sources:
- Chapters 4-11 are based on Li Hongyi's "Deep Reinforcement Learning" course
- Chapters 1-2 are based on Zhou Bolei's "Reinforcement Learning Outline"
- Chapters 3 and 12 are based on Li Kejiao's "World Champion Teaches Reinforcement Learning from Scratch"

For more detailed information about specific reinforcement learning algorithms, see the corresponding pages in this wiki: [Reinforcement Learning Fundamentals](#2) and [Reinforcement Learning Algorithms](#3).

Sources: [docs/README.md:7-15]()

## Repository Structure

Easy-RL is organized into three main components:

```mermaid
graph TD
    subgraph "EasyRL Repository Structure"
        EasyRL["EasyRL Repository"] --> Documentation["Documentation System"]
        EasyRL --> Algorithms["Algorithm Implementations"]
        EasyRL --> Projects["Projects & Examples"]
        
        Documentation --> Chapters["Chapter Content"]
        Documentation --> Website["Online Documentation"]
        Documentation --> PDF["PDF Downloads"]
        Documentation --> Errata["Corrections & Updates"]
        
        Algorithms --> QLearning["Q-Learning"]
        Algorithms --> DQN["Deep Q-Networks"]
        Algorithms --> PolicyGradient["Policy Gradient"]
        Algorithms --> ActorCritic["Actor-Critic Methods"]
        
        Projects --> CliffWalking["Project 1: CliffWalking (Q-learning)"]
        Projects --> CartPole["Project 2: CartPole (DQN)"]
        Projects --> Pendulum["Project 3: Pendulum (Policy-Based)"]
    end
```

Sources: [docs/README.md:62-78]()

### Documentation System

The documentation includes 13 chapters covering various reinforcement learning topics, from basic concepts to advanced algorithms. The content is available in multiple formats:

1. **Online Documentation**: Available at https://datawhalechina.github.io/easy-rl/
2. **PDF Downloads**: Available through GitHub releases and Baidu Cloud
3. **Print Version**: Available through JD.com and Dangdang.com
4. **Errata and Updates**: Corrections to the content are maintained online

Sources: [docs/README.md:42-52](), [docs/README.md:17-41]()

### Algorithm Implementations

The repository includes implementations of various reinforcement learning algorithms:

```mermaid
graph TD
    subgraph "Algorithm Implementations"
        RL["Reinforcement Learning Algorithms"] --> Tabular["Tabular Methods"]
        RL --> DQN["Deep Q-Networks"]
        RL --> PolicyBased["Policy-Based Methods"]
        RL --> ActorCritic["Actor-Critic Methods"]
        
        Tabular --> QLearning["Q-Learning"]
        Tabular --> SARSA["SARSA"]
        Tabular --> MC["Monte Carlo"]
        
        DQN --> DoubleDQN["Double DQN"]
        DQN --> DuelingDQN["Dueling DQN"]
        DQN --> PrioritizedDQN["Prioritized Experience Replay DQN"]
        DQN --> NoisyDQN["Noisy DQN"]
        
        PolicyBased --> VanillaPG["Vanilla Policy Gradient"]
        PolicyBased --> PPO["Proximal Policy Optimization"]
        
        ActorCritic --> A2C["Advantage Actor-Critic"]
        ActorCritic --> DDPG["Deep Deterministic Policy Gradient"]
    end
```

These implementations are available in Jupyter notebooks in the repository, providing practical examples of the theoretical concepts discussed in the chapters.

Sources: [docs/README.md:80-86](), [docs/README.md:66-78]()

### Projects and Examples

The repository includes three main practical projects:

1. **Project 1**: Implementation of Q-learning algorithm for solving the Cliff-Walking problem
2. **Project 2**: Implementation of DQN algorithm for the CartPole-v0 environment
3. **Project 3**: Implementation of Policy-Based methods for the Pendulum-v0 environment

Additionally, there are two categories of code implementations:
- **Book Code**: Code samples accompanying the chapters in the mushroom book
- **JoyRL**: A separate reinforcement learning framework with both offline and online versions

Sources: [docs/README.md:80-86](), [docs/README.md:67-77]()

## Content Organization

The educational content is organized into 13 chapters, covering a broad range of reinforcement learning topics:

| Chapter | Topic | Description |
|---------|-------|-------------|
| 1 | Reinforcement Learning Basics | Introduction to fundamental RL concepts |
| 2 | Markov Decision Processes | Mathematical framework underlying RL |
| 3 | Tabular Methods | Basic RL algorithms using tabular representations |
| 4 | Policy Gradient | Methods that directly optimize policy performance |
| 5 | Proximal Policy Optimization | The PPO algorithm |
| 6 | Deep Q-Network (Basic) | Fundamental concepts of DQN |
| 7 | Deep Q-Network (Advanced) | Advanced techniques for DQN |
| 8 | Continuous Action Spaces | Handling continuous actions in RL |
| 9 | Actor-Critic Methods | Combining policy-based and value-based approaches |
| 10 | Sparse Rewards | Dealing with sparse reward signals |
| 11 | Imitation Learning | Learning from demonstrations |
| 12 | Deep Deterministic Policy Gradient | The DDPG algorithm |
| 13 | AlphaStar Paper Review | Analysis of the AlphaStar system |

Each chapter is accompanied by exercises, and some chapters include practical projects that implement the concepts discussed.

Sources: [docs/README.md:62-78](), [docs/_sidebar.md:1-30]()

## Accessing the Materials

### Online Resources

1. **Online Documentation**: https://datawhalechina.github.io/easy-rl/
2. **GitHub Repository**: https://github.com/datawhalechina/easy-rl
3. **PDF Downloads**: Available through GitHub releases and Baidu Cloud
4. **Source Code**: Available in the GitHub repository

### Print Version

The book is published by Posts & Telecom Press and is available for purchase through JD.com and Dangdang.com.

Sources: [docs/README.md:17-52]()

## Additional Resources

### Paper Interpretations

The repository includes interpretations of classic reinforcement learning papers, which can be accessed in the `papers` folder of the repository.

### Visual Reinforcement Learning

For those interested in Visual Reinforcement Learning (VRL), which is learning control policies directly from images, there is a curated list of relevant papers available: [Awesome Visual RL](https://github.com/qiwang067/awesome-visual-rl).

### Related Resources

- **Minecraft Reinforcement Learning**: For those interested in reinforcement learning in Minecraft, see [LS-Imagine](https://github.com/qiwang067/LS-Imagine)
- **Deep Learning**: For those interested in deep learning, see [LeeDL-Tutorial](https://github.com/datawhalechina/leedl-tutorial)

Sources: [docs/README.md:89-96](), [docs/chapter14/chapter14.md:1]()

## License and Citation

The repository is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0).

When citing the material, please use:

```
Wang, Q., Yang, Y., & Jiang, J. (2022). Easy RL: Reinforcement Learning Tutorial. Posts & Telecom Press. https://github.com/datawhalechina/easy-rl
```

Sources: [docs/README.md:128-159](), [LICENSE:1-436]()

## Community and Support

The Easy-RL project is maintained by Datawhale, an open-source organization focused on AI education. The primary contributors to the project are:

- Qi Wang (Education design, chapters 1-12)
- Yiyuan Yang (Exercise design and chapter 13)
- John Jim (Algorithm implementation)

For support or to join the community discussion, you can scan the QR code in the repository to join the "Easy-RL Reader Exchange Group" WeChat channel.

Sources: [docs/README.md:104-126](), [docs/README.md:169-171]()

---

