<!-- source: DeepWiki mcp.deepwiki.com · repo aikorea/awesome-rl · page 5 Learning Resources · fetched 2026-11-19 -->

# Learning Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the two educational and interactive sub-sections of the awesome-rl repository: **Tutorials / Websites** and **Online Demos**. These are practitioner-facing resources — written guides, blog posts, and browser-based demonstrations — as distinguished from formal academic materials.

For academic lecture series and video courses, see [Theory Resources](#2). For runnable code libraries and frameworks, see [Code and Tools](#4). For simulation environments used in research, see [Open Source Platforms and Environments](#4.2).

---

## Tutorials and Websites

[README.md:238-264]()

The tutorials and websites listed range from introductory academic PDFs to step-by-step blog series covering specific algorithm implementations. They are organized below by audience level and format.

### Academic and Survey-Style Tutorials

| Title | Author(s) | Format |
|---|---|---|
| Reinforcement Learning: A Tutorial | Harmon & Harmon | PDF |
| Reinforcement Learning in a Nutshell | Igel, Riedmiller, et al. (ESANN 2007) | Conference paper |
| UNSW Reinforcement Learning (CS9417ML) | UNSW | Multi-page web tutorial |
| POMDP for Dummies | Brown University CS | Web |
| Scholarpedia: Reinforcement Learning | Scholarpedia | Encyclopedia article |
| Scholarpedia: Temporal Difference Learning | Scholarpedia | Encyclopedia article |
| Bibliography on Reinforcement Learning | LIINWWW / IRA KA | Curated bibliography |

The UNSW CS9417ML tutorial is structured with dedicated sub-pages for TD-Learning, Q-Learning and SARSA, and includes an interactive "Cat and Mouse" Java applet.

### Course Websites

| Title | Institution / Author | Repository / URL |
|---|---|---|
| CS294: Deep Reinforcement Learning (Fall 2015) | UC Berkeley (Schulman, Abbeel) | `rll.berkeley.edu/deeprlcourse` |
| Practical_RL | Yandex Data School | `yandexdataschool/Practical_RL` |

`Practical_RL` is a GitHub-hosted course that includes lectures, coding labs, and projects, making it a hybrid tutorial-and-code resource. Note that the CS294 course website also appears in the Lectures sub-section of Theory [README.md:81]().

### Blog Posts and Practitioner Guides

| Title | Author | Topic Coverage |
|---|---|---|
| Blog Posts on RL, Parts 1–4 | Travis DeWolf | Q-learning and exploration strategies |
| Deep Reinforcement Learning: Pong from Pixels | Andrej Karpathy | Policy gradient from scratch |
| Demystifying Deep Reinforcement Learning | Nervana Systems | DQN conceptual walkthrough |
| Let's make a DQN | Jaromír Janisch | DQN theory and Keras/TF implementation |
| Simple Reinforcement Learning with TensorFlow, Parts 0–8 | Arthur Juliani | Q-tables → neural nets → actor-critic using TensorFlow |
| How to Structure, Organize, Track and Manage RL Projects | Neptune.ai | Project organization practices |

### Tool References and Directories

| Title | Notes |
|---|---|
| The Arcade Learning Environment | Atari 2600 environment for AI agents (also listed under platforms) |
| RLenv.directory | Discovery directory for RL environments |
| MATLAB Software, Presentations, Demo Videos | Repository maintained by Busoniu |
| ROS Reinforcement Learning Tutorial | Integration guide on `wiki.ros.org/reinforcement_learning` |
| Reinforcement Learning Cheat Sheet | Summary PDF of key concepts and algorithms |
| Katja Hofmann's NeurIPS '19 Talk | "RL: Past, Present and Future Perspectives" (SlidesLive) |

Sources: [README.md:238-264]()

---

## Online Demos

[README.md:268-272]()

The online demos are browser-accessible demonstrations that allow users to observe RL algorithms training in real time without local installation. All JavaScript-based demos run entirely in the browser.

| Demo | Underlying Library / Repo | Algorithm Demonstrated |
|---|---|---|
| Real-world RL Demonstrations | — | Various (TU Delft DCSC) |
| Deep Q-Learning Demo | `ConvNetJS` (JavaScript) | DQN |
| Deep Q-Learning with TensorFlow | `tensorflow-deepq` (`nivwusquorum/tensorflow-deepq`) | DQN |
| Reinforcement Learning Demo | `reinforcejs` (JavaScript, Karpathy) | DQN, DPG, and others |

Note that `tensorflow-deepq` (`nivwusquorum/tensorflow-deepq`) appears in both the Codes section [README.md:56]() and the Online Demos section [README.md:271](), serving as both an implementation reference and an interactive demonstration.

Sources: [README.md:268-272](), [README.md:56]()

---

## Diagrams

### Diagram: Tutorials / Websites Mapped to RL Topics and Code Entities

```mermaid
graph LR
    TUTORIALS["Tutorials / Websites\nREADME.md:238-264"]

    TUTORIALS --> INTRO["Introductory / Academic"]
    TUTORIALS --> DEEPRL["Deep RL Practitioner"]
    TUTORIALS --> COURSES["Course Material"]
    TUTORIALS --> SPECIALIZED["Specialized / Tools"]

    INTRO --> TD_PAGE["UNSW CS9417ML: tdlearning"]
    INTRO --> QSARSA_PAGE["UNSW CS9417ML: algorithms\n(Q-Learning, SARSA)"]
    INTRO --> APPLET["UNSW CS9417ML: applet\n(Cat and Mouse Java applet)"]

    DEEPRL --> PONG["karpathy.github.io/rl\n(Pong from Pixels)"]
    DEEPRL --> DQN_BLOG["jaromiru.com/lets-make-a-dqn\n(Let's make a DQN)"]
    DEEPRL --> TF_SERIES["medium.com/emergent-future\n(Juliani TensorFlow Parts 0-8)"]

    COURSES --> CS294["rll.berkeley.edu/deeprlcourse\n(CS294 Fall 2015)"]
    COURSES --> PRACTICAL_RL["yandexdataschool/Practical_RL\n(lectures, labs, projects)"]

    SPECIALIZED --> ALE["arcadelearningenvironment.org\n(Atari 2600 env)"]
    SPECIALIZED --> RLENV_DIR["rlenv.directory"]
    SPECIALIZED --> ROS_TUT["wiki.ros.org/reinforcement_learning\n(ROS Tutorial)"]
```

Sources: [README.md:238-264]()

---

### Diagram: Online Demos Mapped to JavaScript Libraries and Repositories

```mermaid
graph TD
    DEMOS["Online Demos\nREADME.md:268-272"]

    DEMOS --> CONVNETJS_DEMO["Deep Q-Learning Demo\ncs.stanford.edu/karpathy/convnetjs/demo/rldemo.html"]
    DEMOS --> TFDEEPQ_DEMO["Deep Q-Learning with TensorFlow\ngithub.com/nivwusquorum/tensorflow-deepq"]
    DEMOS --> REINFORCEJS_DEMO["Reinforcement Learning Demo\ncs.stanford.edu/karpathy/reinforcejs"]
    DEMOS --> TUDELFT_DEMO["Real-world RL Demonstrations\ndcsc.tudelft.nl"]

    CONVNETJS_DEMO -->|"powered by"| CONVNETJS["ConvNetJS\n(browser JavaScript library)"]
    TFDEEPQ_DEMO -->|"powered by"| TFDEEPQ_REPO["tensorflow-deepq\n(nivwusquorum/tensorflow-deepq)"]
    REINFORCEJS_DEMO -->|"powered by"| REINFORCEJS["reinforcejs\n(browser JavaScript library)"]

    TFDEEPQ_REPO -->|"depends on"| TENSORFLOW["TensorFlow"]
    CONVNETJS -->|"runtime"| BROWSER["Browser\n(JavaScript)"]
    REINFORCEJS -->|"runtime"| BROWSER
```

Sources: [README.md:268-272]()

---

## Cross-Section Overlaps

Several resources in this section also appear in other sections of the repository. The table below documents notable duplicates.

| Resource | Appears In | Notes |
|---|---|---|
| `tensorflow-deepq` (`nivwusquorum/tensorflow-deepq`) | Codes [README.md:56]() and Online Demos [README.md:271]() | Listed as both a code library and an interactive demo |
| CS294 (UC Berkeley, Fall 2015) | Lectures [README.md:81]() and Tutorials [README.md:253]() | Course website linked in both sub-sections |
| Arcade Learning Environment | Tutorials [README.md:255]() and implicitly via Atari game applications | Functions as both a tutorial environment and a research platform |
| `Practical_RL` (`yandexdataschool/Practical_RL`) | Tutorials [README.md:260]() | Contains executable code labs; overlaps conceptually with the Codes section |

Sources: [README.md:56](), [README.md:81](), [README.md:238-272]()

---

