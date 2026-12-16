<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VLA · page 6 References and Citation · fetched 2026-11-18 -->

# References and Citation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/demo_95m.mp4](assets/demo_95m.mp4)

</details>



This page provides the formal citation information, external links, and the full team credits for the **Qwen-VLA** project. Qwen-VLA is a unified vision-language-action generalist model designed to handle diverse robotic tasks and environments within a single architectural framework.

## Technical Report and BibTeX

The technical details of Qwen-VLA, including its progressive training recipe and unified action-and-trajectory framework, are documented in the official technical report.

### Citation Format
If you utilize Qwen-VLA in your research or find the codebase/model helpful, please cite the following work:

```bibtex
@misc{qwenvla,
      title={Qwen-VLA: Unifying Vision-Language-Action Modeling across Tasks, Environments, and Robot Embodiments}, 
      author={Qiuyue Wang and Mingsheng Li and Jian Guan and Jinhui Ye and Sicheng Xie and Yitao Liu and Junhao Chen and Zhixuan Liang and Jie Zhang and Xintong Hu and Xuhong Huang and Pei Lin and Junyang Lin and Dayiheng Liu and Shuai Bai and Jingren Zhou and Jiazhao Zhang and Haoqi Yuan and Gengze Zhou and Hang Yin and Ye Wang and Yiyang Huang and Zixing Lei and Wujian Peng and Delin Chen and Yingming Zheng and Jingyang Fan and Xianwei Zhuang and Xin Zhou and Haoyang Li and Anzhe Chen and Tong Zhang and Xuejing Liu and Yuchong Sun and Ruizhe Chen and Zhaohai Li and Chenxu Lü and Zhibo Yang and Tao Yu and Xionghui Chen},
      year={2026},
      eprint={2605.30280},
      archivePrefix={arXiv},
      primaryClass={cs.RO},
      url={https://arxiv.org/abs/2605.30280}, 
}
```
[README.md:107-117]()

**Sources:**
- [README.md:103-117]()

---

## External Resources

The following resources provide high-level summaries, visual demonstrations, and the formal scientific publication for Qwen-VLA.

| Resource | Description | Link |
| :--- | :--- | :--- |
| **Technical Report** | Full scientific paper hosted on arXiv. | [arXiv:2605.30280](https://arxiv.org/abs/2605.30280) |
| **Official Blog** | High-level overview and key insights from the Qwen Team. | [Qwen Blog](https://qwen.ai/blog?id=qwenvla) |
| **Demo Video** | Video demonstrations of Qwen-VLA across different tasks. | [Watch Demo](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen-VLA/demo.mp4) |

[README.md:14-16]()

**Sources:**
- [README.md:14-17]()
- [assets/demo_95m.mp4:1-29]()

---

## Project Context and Data Flow

The repository serves as a central hub for information regarding the Qwen-VLA model family, which includes `Qwen-VLA-Base` and `Qwen-VLA-Instruct` [README.md:65-66](). The model architecture bridges the gap between discrete natural language and continuous robotic actions.

### Data Flow: From Paper to Model
The following diagram illustrates the relationship between the technical concepts presented in the paper and the high-level system components described in the repository.

**Diagram: Conceptual Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["Natural Language Instruction"]
        RobotPrompt["Embodiment-Aware Prompt"]
    end

    subgraph "Code Entity Space"
        VLB["Qwen3.5-4B (Vision-Language Backbone)"]
        AD["1.15B DiT (Action Decoder)"]
        Framework["Unified Action-and-Trajectory Framework"]
    end

    Instruction --> VLB
    RobotPrompt --> VLB
    VLB --> Framework
    Framework --> AD
    AD --> Action["Continuous Action Trajectory"]

    style Instruction fill:none
    style RobotPrompt fill:none
    style VLB fill:none
    style AD fill:none
    style Framework fill:none
    style Action fill:none
```
[README.md:41-43]()

**Sources:**
- [README.md:41-55]()

---

## The Qwen Team

The development of Qwen-VLA is a collaborative effort by the **Qwen Team** [README.md:10]().

### Full Author List
The following individuals contributed to the research and development of the Qwen-VLA framework:

*   **Lead Authors:** Qiuyue Wang, Mingsheng Li, Jian Guan, Jinhui Ye, Sicheng Xie, Yitao Liu, Junhao Chen, Zhixuan Liang, Jie Zhang, Xintong Hu.
*   **Core Contributors:** Xuhong Huang, Pei Lin, Junyang Lin, Dayiheng Liu, Shuai Bai, Jingren Zhou, Jiazhao Zhang, Haoqi Yuan, Gengze Zhou, Hang Yin, Ye Wang, Yiyang Huang, Zixing Lei, Wujian Peng, Delin Chen, Yingming Zheng, Jingyang Fan, Xianwei Zhuang, Xin Zhou, Haoyang Li, Anzhe Chen, Tong Zhang, Xuejing Liu, Yuchong Sun, Ruizhe Chen, Zhaohai Li, Chenxu Lü, Zhibo Yang, Tao Yu, Xionghui Chen.

[README.md:110-110]()

### Institutional Relationship
The project integrates various benchmarks and platforms into a single evaluation suite, including:
*   **Manipulation:** LIBERO, RoboCasa-GR1, Simpler-WidowX, RoboTwin [README.md:63]().
*   **Navigation:** R2R (Room-to-Room), RxR (Room-Across-Room) [README.md:63]().

**Diagram: Unified Evaluation Mapping**
```mermaid
graph LR
    subgraph "Benchmarks"
        M1["LIBERO"]
        M2["RoboCasa-GR1"]
        N1["R2R/RxR"]
    end

    subgraph "Unified Model"
        QVLA["Qwen-VLA-Instruct"]
    end

    M1 --- QVLA
    M2 --- QVLA
    N1 --- QVLA

    style M1 fill:none
    style M2 fill:none
    style N1 fill:none
    style QVLA fill:none
```
[README.md:61-66]()

**Sources:**
- [README.md:10-11]()
- [README.md:63-66]()
- [README.md:110-110]()

---

