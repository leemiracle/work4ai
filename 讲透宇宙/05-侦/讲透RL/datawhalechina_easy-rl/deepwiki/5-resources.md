<!-- source: DeepWiki mcp.deepwiki.com · repo datawhalechina/easy-rl · page 5 Resources · fetched 2026-11-13 -->

# Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [docs/chapter14/chapter14.md](docs/chapter14/chapter14.md)
- [docs/index.html](docs/index.html)
- [docs/res/qrcode_dangdang.png](docs/res/qrcode_dangdang.png)
- [docs/res/qrcode_jingdong.jpg](docs/res/qrcode_jingdong.jpg)
- [docs/res/qrcode_jingdong.png](docs/res/qrcode_jingdong.png)
- [papers/Policy_gradient/A Distributional Perspective on Reinforcement Learning.md](papers/Policy_gradient/A Distributional Perspective on Reinforcement Learning.md)
- [papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md](papers/Policy_gradient/Addressing Function Approximation Error in Actor-Critic Methods.md)
- [papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md](papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md)
- [papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md](papers/Policy_gradient/Deterministic Policy Gradient Algorithms.md)
- [papers/Policy_gradient/High-Dimensional Continuous Control Using Generalized Advantage Estimation.md](papers/Policy_gradient/High-Dimensional Continuous Control Using Generalized Advantage Estimation.md)
- [papers/Policy_gradient/Proximal Policy Optimization Algorithms.md](papers/Policy_gradient/Proximal Policy Optimization Algorithms.md)
- [papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored.md](papers/Policy_gradient/Scalable trust-region method for deep reinforcement learning using Kronecker-factored.md)
- [papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md](papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md)
- [papers/Policy_gradient/Trust Region Policy Optimization.md](papers/Policy_gradient/Trust Region Policy Optimization.md)

</details>



This page provides an overview of the various additional materials and resources available in the EasyRL repository beyond the core instructional content. These resources include research paper interpretations, algorithm implementations, external references, and purchasing options for the physical book. For information about specific reinforcement learning algorithms, see the respective chapter pages in the main documentation.

## Resource Types Overview

The EasyRL repository offers a variety of supplementary resources designed to enhance the learning experience:

```mermaid
graph TD
    Resources["EasyRL Resources"] --> Documentation["Documentation Resources"]
    Resources --> Implementation["Implementation Resources"]
    Resources --> External["External Resources"]
    Resources --> Papers["Research Papers"]
    
    Documentation --> PDFDownloads["PDF Downloads"]
    Documentation --> Errata["Errata & Updates"]
    
    Implementation --> Notebooks["Jupyter Notebooks"]
    Implementation --> JoyRL["JoyRL Framework"]
    
    External --> PurchaseLinks["Book Purchase Links"]
    External --> RelatedRepos["Related Repositories"]
    External --> Videos["Tutorial Videos"]
    
    Papers --> PolicyGradient["Policy Gradient Papers"]
    Papers --> VisualRL["Visual RL Papers"]
```

Sources: [docs/README.md:45-56](), [docs/README.md:89-95]()

## PDF Downloads

The complete textbook is available as a downloadable PDF in different versions:

| Version | Description | Link |
|---------|-------------|------|
| Standard | Complete book with high-resolution images | GitHub Releases or Baidu Cloud Disk (access code: us6a) |
| Compressed | Smaller file size with lower image resolution | Baidu Cloud Disk (access code: tzds) |

The PDF version is the initial draft of the book, while the physical version published by Posts & Telecom Press has undergone additional professional editing.

Sources: [docs/README.md:48-54]()

## Research Paper Interpretations

The repository includes interpretations and explanations of key research papers in reinforcement learning, organized by algorithm type:

```mermaid
graph TD
    Papers["Research Papers"] --> PG["Policy Gradient Papers"]
    Papers --> DQN["DQN Papers"]
    Papers --> AC["Actor-Critic Papers"]
    Papers --> Visual["Visual RL Papers"]
    
    PG --> PPO["PPO - Proximal Policy Optimization"]
    PG --> TRPO["TRPO - Trust Region Policy Optimization"]
    PG --> A3C["A3C - Asynchronous Advantage Actor-Critic"]
    
    AC --> SAC["SAC - Soft Actor-Critic"]
    AC --> DDPG["DDPG - Deep Deterministic Policy Gradient"]
    AC --> TD3["TD3 - Twin Delayed DDPG"]
    
    Visual --> VRLList["Awesome Visual RL Paper List"]
```

The paper summaries provide:
- Author information and institution
- Key contributions
- Algorithm explanations
- Experimental results
- Critical analysis

To access the paper interpretations, visit the `papers` directory in the repository.

Sources: [docs/README.md:88-90](), [docs/chapter14/chapter14.md:1](), [papers/Policy_gradient/Soft Actor-Critic_Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor.md:1-158](), [papers/Policy_gradient/Asynchronous Methods for Deep Reinforcement Learning.md:1-151]()

## Code Implementations

The repository contains two main sources of code implementations:

1. **Book Companion Code**: Located in the `notebooks` directory, these implementations correspond directly to algorithms discussed in the book.
2. **JoyRL Framework**: An independently maintained reinforcement learning framework with both offline and online versions.

The implementations cover a wide range of algorithms:

| Algorithm Category | Implementations |
|--------------------|-----------------|
| Tabular Methods | Value Iteration, Q-learning, Sarsa, Monte Carlo |
| Policy Gradient | Basic Policy Gradient, PPO |
| Value-Based | DQN, Double DQN, Dueling DQN, Prioritized Experience Replay DQN, Noisy DQN |
| Actor-Critic | A2C, DDPG |

Sources: [docs/README.md:80-86](), [docs/README.md:61-79]()

## Algorithm Implementation Map

The following diagram maps reinforcement learning concepts to their code implementations in the repository:

```mermaid
graph TD
    RL["Reinforcement Learning Algorithms"] --> Tabular["Tabular Methods"]
    RL --> PG["Policy Gradient Methods"]
    RL --> DQN["Deep Q-Networks"]
    RL --> AC["Actor-Critic Methods"]
    
    Tabular --> ValueIter["Value Iteration"]
    Tabular --> QLearning["Q-Learning"]
    Tabular --> Sarsa["SARSA"]
    Tabular --> MC["Monte Carlo"]
    
    PG --> BasicPG["Basic Policy Gradient"]
    PG --> PPO["Proximal Policy Optimization"]
    
    DQN --> BasicDQN["Basic DQN"]
    DQN --> DoubleDQN["Double DQN"]
    DQN --> DuelingDQN["Dueling DQN"]
    DQN --> PERDQN["Prioritized Experience Replay"]
    DQN --> NoisyDQN["Noisy DQN"]
    
    AC --> A2C["Advantage Actor-Critic"]
    AC --> DDPG["Deep Deterministic Policy Gradient"]
    
    ValueIter --> ValueIterCode["notebooks/Value Iteration/value_iteration.ipynb"]
    QLearning --> QLearningCode["notebooks/Q-learning"]
    Sarsa --> SarsaCode["notebooks/Sarsa.ipynb"]
    MC --> MCCode["notebooks/MonteCarlo.ipynb"]
    
    BasicPG --> PGCode["notebooks/PolicyGradient.ipynb"]
    PPO --> PPOCode["notebooks/PPO.ipynb"]
    
    BasicDQN --> DQNCode["notebooks/DQN.ipynb"]
    DoubleDQN --> DoubleDQNCode["notebooks/DoubleDQN.ipynb"]
    DuelingDQN --> DuelingDQNCode["notebooks/DuelingDQN.ipynb"]
    PERDQN --> PERDQNCode["notebooks/PER_DQN.ipynb"]
    NoisyDQN --> NoisyDQNCode["notebooks/NoisyDQN.ipynb"]
    
    A2C --> A2CCode["notebooks/A2C.ipynb"]
    DDPG --> DDPGCode["notebooks/DDPG.ipynb"]
```

Sources: [docs/README.md:63-78]()

## Project Implementations

The repository includes three practical project implementations that demonstrate the application of reinforcement learning algorithms to specific problems:

1. **Project 1: CliffWalking using Q-learning**
   - Demonstrates the application of Q-learning to solve a grid-world navigation problem

2. **Project 2: CartPole using DQN**
   - Shows how to implement DQN to balance a pole on a cart

3. **Project 3: Pendulum using Policy-Based Methods**
   - Illustrates the use of policy-based methods for continuous control of a pendulum

Sources: [docs/README.md:63-78](), [docs/_sidebar.md:8](), [docs/_sidebar.md:17](), [docs/_sidebar.md:28]()

## External Resources

### Book Purchase Options

The physical book "Easy RL: Reinforcement Learning Tutorial" (Chinese title: "蘑菇书EasyRL") is available for purchase through:

1. **JD (京东)**: [https://item.jd.com/13075567.html](https://item.jd.com/13075567.html)
2. **Dangdang (当当)**: [http://product.dangdang.com/29374163.html](http://product.dangdang.com/29374163.html)

QR codes for these purchase options are included in the repository.

### Related Repositories

Additional resources that complement EasyRL:

1. **LS-Imagine**: For reinforcement learning in Minecraft
   - Repository: [https://github.com/qiwang067/LS-Imagine](https://github.com/qiwang067/LS-Imagine)

2. **Awesome Visual RL**: Curated list of papers on visual reinforcement learning
   - Repository: [https://github.com/qiwang067/awesome-visual-rl](https://github.com/qiwang067/awesome-visual-rl)

3. **LeeDL-Tutorial**: Tutorial on deep learning based on Lee Hongyi's course
   - Repository: [https://github.com/datawhalechina/leedl-tutorial](https://github.com/datawhalechina/leedl-tutorial)

### Video Tutorials

Several video tutorials related to EasyRL are available on Bilibili:
1. "EasyRL Reinforcement Learning Tutorial Publication"
2. "Origin of Mushroom Book and RL Beginner's Guide"
3. "EasyRL Open Source Team Learning Activities"
4. "EasyRL Open Source Learning and Growth"

Sources: [docs/README.md:19-41](), [docs/README.md:92-96](), [docs/README.md:98-102]()

## Community and Contributions

You can join the EasyRL reader community by scanning the QR code in the repository and replying with the keyword "Easy-RL Reader Exchange Group" to the Datawhale public account.

For citation purposes, please use the following format:

```
Qi Wang, Yiyuan Yang, Ji Jiang，Easy RL: Reinforcement Learning Tutorial，Posts & Telecom Press，https://github.com/datawhalechina/easy-rl, 2022.
```

Sources: [docs/README.md:169-171](), [docs/README.md:128-156]()

## Additional Resources

- **Book rating on Douban**: [https://book.douban.com/subject/35781275/](https://book.douban.com/subject/35781275/)
- **Errata and updates**: [https://datawhalechina.github.io/easy-rl/#/errata](https://datawhalechina.github.io/easy-rl/#/errata)
- **Online reading**: [https://datawhalechina.github.io/easy-rl/](https://datawhalechina.github.io/easy-rl/)

Sources: [docs/README.md:40-46]()

---

