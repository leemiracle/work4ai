<div align="center">
  <img width="100%" src="figures/logo.jpeg" alt="MiniMax M4 — Scaling Model Intelligence Under Compute Constraints">
</div>
<p align="center">
  <a href="https://agent.minimax.io/" target="_blank"><img src="https://img.shields.io/badge/MiniMax%20Code-FF6C37?style=for-the-badge&logo=minimax&logoColor=white" alt="MiniMax Code"></a>
  <a href="https://platform.minimax.io/docs/guides/text-generation" target="_blank"><img src="https://img.shields.io/badge/API-FF6C37?style=for-the-badge&logo=minimax&logoColor=white" alt="API"></a>
  <a href="https://www.minimax.io" target="_blank"><img src="https://img.shields.io/badge/MiniMax%20Website-FF6C37?style=for-the-badge&logo=minimax&logoColor=white" alt="MiniMax Website"></a>
  <br>
  <a href="https://modelscope.cn/organization/minimax" target="_blank" rel="noopener noreferrer"><img alt="ModelScope MiniMax AI" src="https://img.shields.io/badge/ModelScope-MiniMax%20AI-white?labelColor=%23EF3D5D"/></a>
  <a href="https://platform.minimaxi.com/docs/faq/contact-us" target="_blank"><img src="https://img.shields.io/badge/WeChat-07C160?style=for-the-badge&logo=wechat&logoColor=white" alt="WeChat"></a>
  <a href="https://discord.com/invite/DPC4AHFCBw" target="_blank"><img src="https://img.shields.io/badge/Discord-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Discord"></a>
  <a href="https://github.com/MiniMax-AI/MiniMax-M4" target="_blank"><img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"></a>
</p>

## Release Status

We will release the weights soon.

## Introducing MiniMax M4.

[MiniMax-M4 Technical Report (PDF)](docs/MiniMax_M4_Technical_Report.pdf)

We present MiniMax-M4, an open-weight, natively multimodal Mixture-of-Experts (MoE) model with
2.74T total parameters, 66B active parameters per token, and a 1M-token context window. To con-
tinue scaling model intelligence, we maximize compute efficiency through deep model–system co-
design while expanding our usable compute capacity across a broader range of accelerators. Through
hardware-aware model design, we push training and inference workloads to the hardware power wall,
achieving high compute utilization. To mitigate HBM capacity constraints across diverse hardware, we
introduce MiniMax Sparse Attention 2 (MSA2) alongside MFlashKV, enabling runtime KV caches to be
offloaded directly to SSDs without compromising latency. Building on these foundations, we adopt a
scale-out-then-scale-in strategy to scale the compute devoted to reinforcement learning (RL): we scale
out across multiple clusters, collaborating with domain experts to train specialized models in paral-
lel, and then scale in by consolidating their capabilities into a single unified model via multi-teacher
on-policy distillation (MOPD). Evaluations show that M4 advances the intelligence frontier of open-
weight models, demonstrating competitive performance on long-horizon coding and agentic tasks. At
the same time, it delivers high inference efficiency—on the Ascend 950DT accelerator, M4 achieves
higher throughput and lower latency than many smaller open-weight models running on GB300.

![MiniMax-M4 agentic benchmark results and decoding throughput](figures/M4.png)

## Contact Us

For model inquiries, email [model@minimax.io](mailto:model@minimax.io).
