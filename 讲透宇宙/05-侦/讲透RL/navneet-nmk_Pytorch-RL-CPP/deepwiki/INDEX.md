# DeepWiki 索引 — navneet-nmk/Pytorch-RL-CPP

> 通道 mcp.deepwiki.com API（网页端被 Vercel 盾，MCP 直连可用）· 抓取 2026-12-07
> 结构 21 页 · 全文 112023 字符

- [1 Overview](1-overview.md)
  - [1.1 Supported Algorithms and Research Background](1.1-supported-algorithms-and-research-background.md)
  - [1.2 Supported Environments and Atari ROMs](1.2-supported-environments-and-atari-roms.md)
- [2 Build System and Project Setup](2-build-system-and-project-setup.md)
  - [2.1 CMake Configuration](2.1-cmake-configuration.md)
  - [2.2 Installing Dependencies](2.2-installing-dependencies.md)
- [3 Core Architecture](3-core-architecture.md)
  - [3.1 Application Entrypoint (main.cpp)](3.1-application-entrypoint-main.cpp.md)
  - [3.2 Trainer: Training Loop Orchestration](3.2-trainer-training-loop-orchestration.md)
  - [3.3 Double DQN Optimization (compute_td_loss)](3.3-double-dqn-optimization-compute-td-loss.md)
- [4 Neural Network Architectures](4-neural-network-architectures.md)
  - [4.1 DQN: Convolutional Q-Network](4.1-dqn-convolutional-q-network.md)
  - [4.2 CategoricalDQN: Distributional Reinforcement Learning (C51)](4.2-categoricaldqn-distributional-reinforcement-learning-c51.md)
  - [4.3 NoisyLinear: Factorized Gaussian Noise for Exploration](4.3-noisylinear-factorized-gaussian-noise-for-exploration.md)
- [5 Experience Replay Memory](5-experience-replay-memory.md)
  - [5.1 ExperienceReplay: Uniform Circular Buffer](5.1-experiencereplay-uniform-circular-buffer.md)
  - [5.2 PrioritizedExperienceReplay: TD-Error Priority Queue](5.2-prioritizedexperiencereplay-td-error-priority-queue.md)
- [6 Development Environment and Tooling](6-development-environment-and-tooling.md)
  - [6.1 CLion / IntelliJ Project Configuration](6.1-clion-intellij-project-configuration.md)
  - [6.2 Repository Configuration (.gitattributes)](6.2-repository-configuration-.gitattributes.md)
- [7 Glossary](7-glossary.md)
