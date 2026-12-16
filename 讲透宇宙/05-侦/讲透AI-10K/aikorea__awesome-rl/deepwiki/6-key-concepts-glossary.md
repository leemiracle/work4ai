<!-- source: DeepWiki mcp.deepwiki.com · repo aikorea/awesome-rl · page 6 Key Concepts Glossary · fetched 2026-11-19 -->

# Key Concepts Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page defines the core reinforcement learning terminology used throughout the `awesome-rl` resource list. Understanding these terms is necessary to navigate the Theory, Applications, and Code sections effectively.

This page covers algorithmic concepts and theoretical foundations only. For curated resources covering these topics (papers, lectures, books), see [Theory Resources](#2) and [Research Papers and Theses](#2.4). For software implementations of these algorithms, see [Libraries and Implementations](#4.1).

---

## The Reinforcement Learning Problem

All RL methods share a common problem formulation: an **agent** interacts with an **environment** by selecting **actions**, receiving **rewards**, and observing **states**. The goal is to learn a **policy** — a mapping from states to actions — that maximizes cumulative reward over time.

**Fundamental RL Loop Diagram**

```mermaid
graph LR
    A["Agent"] -->|"Action a_t"| E["Environment"]
    E -->|"State s_{t+1}"| A
    E -->|"Reward r_{t+1}"| A
```

Sources: [README.md:120-163]()

---

## Concept Reference Table

The table below summarizes all key concepts, their category, and where they appear in the repository.

| Concept | Category | On/Off-Policy | README.md Lines |
|---|---|---|---|
| Markov Decision Process | Framework | — | 74–77, 122–123 |
| Dynamic Programming | Model-Based | — | 126–128 |
| Monte Carlo | Model-Free | Both | 129–131 |
| Temporal-Difference Learning | Model-Free | Both | 132–133 |
| Q-Learning | Model-Free | Off-policy | 133–134 |
| Sarsa | Model-Free | On-policy | 135–138 |
| Policy Gradient / Policy Search | Model-Free | On-policy | 143–152 |
| Function Approximation | Technique | — | 140–142 |
| Hierarchical RL | Framework | — | 153–155 |
| Deep Reinforcement Learning | Framework | Both | 156–163 |
| Credit Assignment Problem | Problem | — | 122 |

Sources: [README.md:120-163]()

---

## Algorithm Taxonomy Diagram

**RL Method Taxonomy with README.md Section Anchors**

```mermaid
graph TD
    MDP["Markov Decision Process\n(mathematical foundation)"]
    MDP --> MB["Model-Based"]
    MDP --> MF["Model-Free"]

    MB --> DP["Dynamic Programming\nREADME.md L126-128"]

    MF --> MC["Monte Carlo\nREADME.md L129-131"]
    MF --> TD["Temporal-Difference\nREADME.md L132-133"]
    MF --> PG["Policy Gradient\nREADME.md L143-152"]

    TD --> QL["Q-Learning (off-policy)\nREADME.md L133-134"]
    TD --> SR["Sarsa (on-policy)\nREADME.md L135-138"]

    PG --> FA["Function Approximation\nREADME.md L140-142"]
    QL --> FA

    FA --> DRL["Deep Reinforcement Learning\nREADME.md L156-163"]
    DRL --> HRL["Hierarchical RL\nREADME.md L153-155"]
```

Sources: [README.md:120-163]()

---

## Concept Definitions

### Markov Decision Process (MDP)

An MDP is the mathematical framework underlying almost all RL algorithms. It is defined by a 5-tuple:

| Symbol | Name | Description |
|---|---|---|
| `S` | State space | Set of all possible states |
| `A` | Action space | Set of all possible actions |
| `P(s'|s,a)` | Transition function | Probability of reaching state `s'` from `s` via action `a` |
| `R(s,a)` | Reward function | Expected reward for taking action `a` in state `s` |
| `γ` | Discount factor | Weighting of future rewards (0 to 1) |

The **Markov property** states that the next state depends only on the current state and action, not on history.

**Key resource in README.md:** Csaba Szepesvari's *Algorithms for Reinforcement Learning* [README.md:101]() and UC Berkeley CS188 Lectures 8–9 [README.md:74–77]() cover MDPs directly. The `Reinforcement Learning in R` code entry [README.md:46]() implements MDP and Value Iteration explicitly.

---

### Credit Assignment Problem

The **credit assignment problem** is the challenge of determining which past actions are responsible for a currently observed reward. Because rewards may be delayed many steps after the actions that caused them, attributing credit correctly is non-trivial.

**First discussed** in: Marvin Minsky, *Steps toward Artificial Intelligence* (1961) [README.md:122]().

This problem motivates the design of TD learning, Monte Carlo methods, and policy gradient algorithms — each offering different tradeoffs in how they propagate reward signals backward through time.

---

### Dynamic Programming (DP)

Dynamic Programming solves MDPs when the model (transition function and reward function) is **known**. It uses the **Bellman equations** to iteratively compute value functions.

Two primary algorithms:
- **Policy Evaluation**: computes the value function for a fixed policy.
- **Policy Iteration / Value Iteration**: alternates between evaluation and improvement until convergence.

**Key resource in README.md:** Watkins, *Learning from Delayed Rewards*, Ph.D. Thesis, Cambridge, 1989 [README.md:127–128](). The Mutual Information lecture series includes a dedicated episode on Bellman Equations and Dynamic Programming [README.md:94]().

DP is a **model-based** method and is typically used as a theoretical baseline. Practical RL methods (MC, TD) extend DP ideas to settings where the model is unknown.

---

### Monte Carlo Methods

Monte Carlo (MC) methods learn from **complete episodes** of experience. They do not require a model of the environment and estimate value functions by averaging observed returns.

Key property: updates occur only at the **end of an episode**, making MC unsuitable for continuing (non-episodic) tasks.

**Variants:**
- **Every-visit MC**: averages return over every time the state is visited.
- **First-visit MC**: averages return only from the first visit per episode.
- **Off-policy MC**: learns about one policy while following another using importance sampling.

**Key resource in README.md:** Barto & Duff, *Monte Carlo Inversion and Reinforcement Learning*, NIPS 1994 [README.md:129](). Singh & Sutton, *Reinforcement Learning with Replacing Eligibility Traces*, 1996 [README.md:130]().

---

### Temporal-Difference (TD) Learning

TD learning combines the model-free sampling of Monte Carlo with the **bootstrapping** of Dynamic Programming. Rather than waiting for a complete episode, TD updates value estimates using the **TD error**:

```
δ_t = r_{t+1} + γ * V(s_{t+1}) - V(s_t)
```

Updates occur at **every time step**, making TD applicable to both episodic and continuing tasks.

**Key resource in README.md:** Sutton, *Learning to predict by the methods of temporal differences*, Machine Learning 1988 [README.md:132](). Ian Witten's 1977 paper is identified as the earliest publication on the TD rule [README.md:123]().

TD is the foundation for both Q-Learning and Sarsa.

---

### Q-Learning

Q-Learning is an **off-policy** TD algorithm that learns the **action-value function** `Q(s, a)` — the expected return of taking action `a` in state `s` and then following the optimal policy.

The update rule is:

```
Q(s,a) ← Q(s,a) + α [r + γ * max_a' Q(s',a') - Q(s,a)]
```

The `max` over `a'` makes this **off-policy**: the algorithm learns the optimal Q-values regardless of which policy is used to collect data.

**Key resource in README.md:** Watkins, *Learning from Delayed Rewards*, Cambridge 1989 [README.md:134](). The `Q-learning Controller` simulation code [README.md:42]() and `PIQLE` platform [README.md:54]() implement Q-learning directly.

**Deep Q-Network (DQN)** applies Q-learning with a neural network as the function approximator — see [Deep Reinforcement Learning](#deep-reinforcement-learning) below.

---

### Sarsa

Sarsa is an **on-policy** TD algorithm. Like Q-learning, it learns `Q(s, a)`, but uses the **actual next action taken** rather than the greedy maximum:

```
Q(s,a) ← Q(s,a) + α [r + γ * Q(s',a') - Q(s,a)]
```

The name comes from the tuple `(s, a, r, s', a')` used in the update. Because it uses `a'` (the action actually taken under the current policy), Sarsa evaluates the policy being followed rather than the optimal policy.

**Key resources in README.md:** Rummery & Niranjan, *On-line Q-learning using connectionist systems*, 1994 [README.md:136](). Sutton, *Generalization in Reinforcement Learning: Successful examples using sparse coding*, NIPS 1996 [README.md:137](). The UNSW tutorial [README.md:244]() covers Q-Learning and SARSA side-by-side.

---

### Policy Gradient / Policy Search

Policy Gradient methods directly parameterize and optimize the **policy** `π(a|s; θ)` rather than learning a value function. The policy parameters `θ` are updated by gradient ascent on expected return:

```
θ ← θ + α * ∇_θ J(θ)
```

**Variants covered in README.md:**

| Algorithm | Reference | README.md Line |
|---|---|---|
| REINFORCE / Policy Gradient with FA | Sutton et al., NIPS 1999 | [README.md:144]() |
| Natural Actor-Critic | Peters et al., ECML 2005 | [README.md:145]() |
| Policy Search for Motor Primitives | Kober & Peters, NIPS 2009 | [README.md:146]() |
| Relative Entropy Policy Search | Peters et al., AAAI 2010 | [README.md:147]() |
| PI²-CMA | Stulp & Sigaud, ICML 2012 | [README.md:148]() |
| PILCO (model-based policy search) | Deisenroth & Rasmussen, ICML 2011 | [README.md:150]() |

A dedicated MATLAB toolbox for policy gradient methods is listed at [README.md:53]().

---

### Function Approximation

In large or continuous state spaces, it is infeasible to store exact value estimates for every state. **Function approximation** replaces the lookup table with a parameterized function (e.g., linear model, neural network) that generalizes across states.

**Linear methods (LSTD/LSPI):**
- Bradtke & Barto, *Linear Least-Squares Algorithms for Temporal Difference Learning*, 1996 [README.md:141]()
- Lagoudakis & Parr, *Model-Free Least Squares Policy Iteration*, NIPS 2001 [README.md:142]()

**Neural network function approximation** leads directly to Deep RL — see below.

The `RLPy Framework` [README.md:50]() is specifically described as a "Value-Function-Based Reinforcement Learning Framework."

---

### Hierarchical Reinforcement Learning (HRL)

HRL decomposes complex tasks into **sub-tasks** organized in a hierarchy. A high-level policy selects **options** (temporally extended actions), and low-level policies execute those options. This enables:
- Reuse of learned sub-policies across tasks.
- More tractable exploration in large state spaces.
- Transfer of skills between environments.

**Key resources in README.md:**

| Paper | Reference | README.md Line |
|---|---|---|
| Options framework (Semi-MDPs) | Sutton, Precup & Singh, AI 1999 | [README.md:154]() |
| Building Portable Options | Konidaris & Barto, IJCAI 2007 | [README.md:155]() |

---

### Deep Reinforcement Learning (Deep RL)

Deep RL combines **deep neural networks** as function approximators with RL algorithms. The key innovation is using convolutional or fully-connected networks to approximate `Q(s,a)` or `π(a|s)` directly from raw inputs (e.g., pixels).

**Relationship to other concepts:**

**Deep RL Architecture Diagram**

```mermaid
graph LR
    INPUT["Raw Input\n(pixels, sensor data)"] --> NN["Deep Neural Network\n(CNN, MLP, RNN)"]
    NN --> VF["Value Function\nQ(s,a) or V(s)"]
    NN --> POL["Policy\npi(a|s; theta)"]
    VF -->|"Q-Learning update"| DQN["DQN family\nREADME.md L157-162"]
    POL -->|"Policy gradient update"| A3C["A3C / Actor-Critic\nREADME.md L162"]
```

**Key papers in README.md:**

| Algorithm | Paper | README.md Line |
|---|---|---|
| DQN | Mnih et al., Nature 2015 | [README.md:157]() |
| Deep MC Tree Search | Guo et al., NIPS 2014 | [README.md:158]() |
| End-to-end visuomotor | Levine et al., ArXiv 2015 | [README.md:159]() |
| Prioritized Experience Replay | Schaul et al., ArXiv 2015 | [README.md:160]() |
| Double DQN | van Hasselt et al., ArXiv 2015 | [README.md:161]() |
| A3C | Mnih et al., ArXiv 2016 | [README.md:162]() |

**Code libraries implementing Deep RL** (see [Libraries and Implementations](#4.1)):

| Library | Framework | README.md Line |
|---|---|---|
| `OpenAI Baselines` | TensorFlow | [README.md:60]() |
| `PyTorch Deep RL` | PyTorch | [README.md:61]() |
| `ChainerRL` | Chainer | [README.md:62]() |
| `AgentNet` | Theano+Lasagne | [README.md:58]() |
| `Jumanji` | JAX | [README.md:65]() |

---

## Concept Relationship Summary

**RL Concepts to README.md Paper/Code Entries**

```mermaid
graph TD
    subgraph "README.md: Papers / Thesis section"
        P1["Minsky 1961\nL122"]
        P2["Witten 1977\nL123"]
        P3["Watkins 1989\nL127,134"]
        P4["Sutton 1988\nL132"]
        P5["Rummery 1994\nL136"]
        P6["Sutton et al. 1999\nL144,154"]
        P7["Mnih et al. 2015\nL157"]
        P8["Bradtke 1996\nL141"]
    end

    subgraph "README.md: Codes section"
        C1["PIQLE L54\nQ-Learning platform"]
        C2["RLPy L50\nValue-Function framework"]
        C3["OpenAI Baselines L60"]
        C4["PyTorch Deep RL L61"]
        C5["Q-learning Controller L42"]
    end

    P1 -->|"identifies"| CAP["Credit Assignment Problem"]
    P2 -->|"introduces"| TD["Temporal-Difference Learning"]
    P4 -->|"formalizes"| TD
    P3 -->|"introduces"| DP["Dynamic Programming"]
    P3 -->|"introduces"| QL["Q-Learning"]
    P5 -->|"introduces"| SR["Sarsa"]
    P6 -->|"introduces"| PG["Policy Gradient"]
    P6 -->|"introduces"| HRL["Hierarchical RL"]
    P8 -->|"introduces"| FA["Function Approximation\n(LSTD)"]
    P7 -->|"introduces"| DRL["Deep RL (DQN)"]

    QL --> C1
    FA --> C2
    DRL --> C3
    DRL --> C4
    QL --> C5
```

Sources: [README.md:120-163](), [README.md:32-65]()

---

## On-Policy vs. Off-Policy

A key distinction across TD algorithms:

| Property | On-Policy | Off-Policy |
|---|---|---|
| Definition | Learns value of the policy being followed | Learns value of a different (often optimal) policy |
| Example algorithms | Sarsa | Q-Learning |
| Advantage | More stable convergence | Can reuse experience from other policies |
| Risk | Learns suboptimal exploratory policy | May diverge with function approximation |

Both families appear in the `awesome-rl` paper list [README.md:133-138]() and are implemented in libraries such as `OpenAI Baselines` [README.md:60]() and `RLPy` [README.md:50]().

---

## Further Reading

The glossary terms above correspond directly to subsections of the Papers/Thesis section in `README.md` [README.md:120-163](). For lecture-based introductions to these concepts, see [Lectures and Courses](#2.1). For book-length treatments, see [Books](#2.2). For survey papers that cover multiple concepts together, see [Survey Papers](#2.3).