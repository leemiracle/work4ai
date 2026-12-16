<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/identity-grpo · page 9 Reference · fetched 2026-12-07 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [vace_reward/inference.py](vace_reward/inference.py)

</details>



This page provides reference materials for the Identity-GRPO project, including licensing information, academic citation details, acknowledgements to upstream projects, and documentation of included assets and example resources. For technical API documentation, see [API Reference](#6). For configuration parameters, see [Configuration Reference](#5).

---

## License

The Identity-GRPO codebase is released under the **MIT License**, which permits free use, modification, and distribution with minimal restrictions.

### License Terms

[LICENSE:1-22]()

```
MIT License

Copyright (c) 2025 Alibaba

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### Usage Implications

| Permission | Allowed |
|------------|---------|
| **Commercial Use** | ✓ Yes |
| **Modification** | ✓ Yes |
| **Distribution** | ✓ Yes |
| **Private Use** | ✓ Yes |
| **Sublicensing** | ✓ Yes (under MIT terms) |

**Requirements:**
- Include the original copyright notice and license text in all copies or substantial portions
- No warranty provided; software is "as-is"

**Sources:** [LICENSE:1-22]()

---

## Citation and Paper

### Academic Citation

If you use Identity-GRPO in your research or projects, please cite the following paper:

[README.md:125-134]()

```bibtex
@article{meng2025identity,
  title={Identity-GRPO: Optimizing Multi-Human Identity-preserving Video Generation via Reinforcement Learning},
  author={Meng, Xiangyu and Zhang, Zixian and Zhang, Zhenghao and Liao, Junchao and Qin, Long and Wang, Weizhi},
  journal={arXiv preprint arXiv:2510.14256},
  year={2025}
}
```

### Publication Details

| Field | Value |
|-------|-------|
| **Title** | Identity-GRPO: Optimizing Multi-Human Identity-preserving Video Generation via Reinforcement Learning |
| **Authors** | Xiangyu Meng*, Zixian Zhang*, Zhenghao Zhang, Junchao Liao, Long Qin, Weizhi Wang<br/>*Equal contribution |
| **Venue** | arXiv preprint |
| **ArXiv ID** | 2510.14256 |
| **Year** | 2025 |

### External Links

**Reference Diagram: Citation and Documentation Ecosystem**

```mermaid
graph TB
    subgraph External_Resources["External Resources"]
        ARXIV["arXiv:2510.14256<br/>(Research Paper)"]
        PROJECT_PAGE["ali-videoai.github.io/identity_page/<br/>(Project Page with Videos)"]
        GITHUB["github.com/alibaba/identity-grpo<br/>(Source Repository)"]
    end
    
    subgraph Repository_Content["Repository Content"]
        README["README.md<br/>(lines 1-135)"]
        LICENSE_FILE["LICENSE<br/>(MIT License)"]
        ASSETS_DIR["assets/<br/>├── curve.webp<br/>└── vis.jpg"]
    end
    
    subgraph Citation_Usage["Citation Usage"]
        BIBTEX["BibTeX Entry<br/>(README.md:128-133)"]
        AUTHORS["Author List<br/>(README.md:6-8)"]
        BADGES["Status Badges<br/>(README.md:11-14)"]
    end
    
    README --> BIBTEX
    README --> AUTHORS
    README --> BADGES
    
    ARXIV -.linked from.-> BADGES
    PROJECT_PAGE -.linked from.-> BADGES
    GITHUB -.linked from.-> BADGES
    
    PROJECT_PAGE -.showcases videos from.-> ASSETS_DIR
    README -.embeds images from.-> ASSETS_DIR
```

**Sources:** [README.md:1-135]()

---

## Acknowledgements

Identity-GRPO builds upon several foundational projects in the video generation and reinforcement learning domains. The codebase integrates and extends components from these upstream repositories.

### Upstream Project Dependencies

**Dependency Diagram: Upstream Project Integration**

```mermaid
graph TB
    subgraph Core_Dependencies["Core Dependencies (README.md:116)"]
        FLOW_GRPO["Flow-GRPO<br/>github.com/yifan123/flow_grpo<br/>(GRPO Training Framework)"]
        VIDEO_ALIGN["VideoAlign<br/>github.com/KwaiVGI/VideoAlign<br/>(Video Reward Models)"]
        WAN["Wan2.1<br/>github.com/Wan-Video/Wan2.1<br/>(Base Video Model)"]
        VACE["VACE<br/>github.com/ali-vilab/VACE<br/>(Identity-Preserving Model)"]
        PHANTOM["Phantom<br/>github.com/Phantom-video/Phantom<br/>(Alternative Base Model)"]
    end
    
    subgraph Identity_GRPO_Components["Identity-GRPO Components"]
        FLOW_GRPO_PKG["flow_grpo/<br/>(Package Directory)"]
        DIFFUSERS_PATCH["flow_grpo/diffusers_patch/<br/>(Custom Pipelines)"]
        REWARD_MODULE["vace_reward/<br/>(Reward Model)"]
        TRAIN_SCRIPT["train_wan2_1_vace.py<br/>(Training Entrypoint)"]
        TEST_SCRIPT["test_wan2_1_vace.py<br/>(Inference Entrypoint)"]
    end
    
    FLOW_GRPO -.GRPO algorithm.-> FLOW_GRPO_PKG
    VIDEO_ALIGN -.reward modeling.-> REWARD_MODULE
    WAN -.model architecture.-> DIFFUSERS_PATCH
    VACE -.identity preservation.-> TRAIN_SCRIPT
    PHANTOM -.alternative backend.-> TEST_SCRIPT
```

[README.md:115-117]()

| Project | Repository | Contribution to Identity-GRPO |
|---------|-----------|-------------------------------|
| **Flow-GRPO** | [github.com/yifan123/flow_grpo](https://github.com/yifan123/flow_grpo) | GRPO training framework and policy optimization algorithms |
| **VideoAlign** | [github.com/KwaiVGI/VideoAlign](https://github.com/KwaiVGI/VideoAlign) | Video-language reward model architecture and training methodology |
| **Wan2.1** | [github.com/Wan-Video/Wan2.1](https://github.com/Wan-Video/Wan2.1) | Base diffusion model architecture and inference pipelines |
| **VACE** | [github.com/ali-vilab/VACE](https://github.com/ali-vilab/VACE) | Identity-preserving video generation techniques |
| **Phantom** | [github.com/Phantom-video/Phantom](https://github.com/Phantom-video/Phantom) | Alternative base model for multi-subject video generation |

### Related Alibaba Projects

[README.md:119-122]()

The authors also reference their previous work in video generation:

| Project | Venue/Status | Description |
|---------|--------------|-------------|
| **Tora2** | In Development | Motion and Appearance Customized Diffusion Transformer for Multi-Entity Video Generation<br/>[ali-videoai.github.io/Tora2_page/](https://ali-videoai.github.io/Tora2_page/) |
| **Tora** | CVPR 2025 | Trajectory-oriented Diffusion Transformer for Video Generation<br/>[github.com/alibaba/Tora](https://github.com/alibaba/Tora) |
| **AnimateAnything** | Open Source | Fine Grained Open Domain Image Animation with Motion Guidance<br/>[github.com/alibaba/animate-anything](https://github.com/alibaba/animate-anything) |

**Sources:** [README.md:115-122]()

---

## Assets and Examples

The repository includes visualization assets, example data, and training metrics to demonstrate system capabilities.

### Asset Directory Structure

**Asset Organization Diagram**

```mermaid
graph TB
    subgraph Repository_Root["Repository Root"]
        ASSETS["assets/"]
        DATASET["dataset/"]
        OUTPUTS["outputs/"]
    end
    
    subgraph Assets_Directory["assets/ (README.md:104,109)"]
        CURVE["curve.webp<br/>(Training Performance Curves)"]
        VIS["vis.jpg<br/>(Qualitative Comparison)"]
    end
    
    subgraph Dataset_Directory["dataset/"]
        GEN_IMG["generated_img/"]
        TRAIN_CSV["generated_img/train.csv<br/>(Training Data Index)"]
        TEST_CSV["generated_img/test.csv<br/>(Test Data Index)"]
        REF_IMGS["generated_img/reference_img*.jpg<br/>(Identity Reference Images)"]
    end
    
    subgraph Output_Directory["outputs/ (README.md:38-57)"]
        GRPO_OUT["identity_grpo/"]
        REWARD_OUT["identity_reward/"]
        
        GRPO_CKPT["identity_grpo/ckpt/vace/lora/<br/>(Trained LoRA Weights)"]
        GRPO_LOGS["identity_grpo/logs/vace/<br/>(TensorBoard Logs)"]
        GRPO_VID_TRAIN["identity_grpo/save_video_train/vace/<br/>(Training Samples)"]
        GRPO_VID_TEST["identity_grpo/save_video_test/vace/<br/>(Test Outputs)"]
        
        REWARD_CKPT["identity_reward/checkpoint-xxx/<br/>(Reward Model Weights)"]
        REWARD_CONFIG["identity_reward/config.json<br/>(Data Config)"]
        REWARD_MODEL_CONFIG["identity_reward/model_config.json<br/>(Model Architecture)"]
    end
    
    ASSETS --> CURVE
    ASSETS --> VIS
    
    DATASET --> GEN_IMG
    GEN_IMG --> TRAIN_CSV
    GEN_IMG --> TEST_CSV
    GEN_IMG --> REF_IMGS
    
    OUTPUTS --> GRPO_OUT
    OUTPUTS --> REWARD_OUT
    
    GRPO_OUT --> GRPO_CKPT
    GRPO_OUT --> GRPO_LOGS
    GRPO_OUT --> GRPO_VID_TRAIN
    GRPO_OUT --> GRPO_VID_TEST
    
    REWARD_OUT --> REWARD_CKPT
    REWARD_OUT --> REWARD_CONFIG
    REWARD_OUT --> REWARD_MODEL_CONFIG
```

### Visualization Assets

[README.md:38-57](), [README.md:102-113]()

| Asset | Path | Description | Purpose |
|-------|------|-------------|---------|
| **Training Curves** | `assets/curve.webp` | ID-Consistency reward curves for VACE-1.3B and Phantom-1.3B | Demonstrates clear upward trend in identity preservation during GRPO training |
| **Qualitative Comparison** | `assets/vis.jpg` | Side-by-side comparison grids showing baseline vs Identity-GRPO results | Shows visual quality improvements across VACE-1.3B and Phantom-1.3B baselines |
| **Video Showcases** | External link | Full video gallery | Available at [ali-videoai.github.io/identity_page](https://ali-videoai.github.io/identity_page) |

### Example Data Format

The repository includes example CSV files demonstrating the required data format for training and inference.

**Example Dataset Entry (train.csv/test.csv format):**

[README.md:69-71]()

```csv
ref_paths,prompt,video_path
"['reference_img001.jpg', 'reference_img002.jpg']","Two people seated at a dining table using chopsticks",output_video.mp4
```

| Column | Type | Description |
|--------|------|-------------|
| `ref_paths` | List[str] | List of reference image paths for identity ground truth |
| `prompt` | str | Text description of the desired video scene |
| `video_path` | str | (Optional) Path to generated video output |

### Example Reward Model Usage

[vace_reward/inference.py:209-238]()

The repository includes a complete example demonstrating reward model inference:

**Example Input Structure:**

```python
# From vace_reward/inference.py:217-234
video_paths = [
    "./数据/a4156e42-MAGREF-VACE14B/A.mp4",
    "./数据/a4156e42-MAGREF-VACE14B/B.mp4",
]

prompts = [
    "The video shows two people, a woman in a red sweater...",
    "The video shows two people, a woman in a red sweater...",
]

reference_images_paths = [
    ["./数据/a4156e42-MAGREF-VACE14B/reference_img001.jpg", 
     "./数据/a4156e42-MAGREF-VACE14B/reference_img002.jpg"],
    ["./数据/a4156e42-MAGREF-VACE14B/reference_img001.jpg", 
     "./数据/a4156e42-MAGREF-VACE14B/reference_img002.jpg"],
]
```

**Example Usage Pattern:**

```python
# From vace_reward/inference.py:210-216, 236-238
inferencer = VideoVLMRewardInference(
    load_from_pretrained="outputs/identity_reward",
    load_from_pretrained_step=-1,
    device="cuda:0",
    dtype=torch.bfloat16
)

with torch.no_grad():
    rewards = inferencer(reference_images_paths, video_paths, prompts, use_norm=False)
```

### Performance Metrics

[README.md:102-105]()

The training curves (`assets/curve.webp`) demonstrate:
- Clear upward trend in ID-Consistency rewards
- Consistent improvement across both VACE-1.3B and Phantom-1.3B base models
- Up to **18.9% improvement** in human consistency metrics over baselines

**Sources:** [README.md:38-57](), [README.md:69-71](), [README.md:102-113](), [vace_reward/inference.py:209-238]()

---

## Download Links

### Pretrained Model Weights

[README.md:60-66]()

| Component | Download Link | Destination Path | Size |
|-----------|---------------|------------------|------|
| **Base Models** | Hugging Face | `models/` | - |
| - VACE 1.3B | [Wan-AI/Wan2.1-VACE-1.3B-diffusers](https://huggingface.co/Wan-AI/Wan2.1-VACE-1.3B-diffusers) | Configure in `config/dgx.py` | ~5GB |
| - Qwen2.5-VL-3B | [Qwen/Qwen2.5-VL-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct) | Configure in `config/dgx.py` | ~6GB |
| **Identity-GRPO LoRA** | [lora_best.tgz](https://cloudbook-public-daily.oss-cn-hangzhou.aliyuncs.com/identity_grpo/lora_best.tgz) | `outputs/identity_grpo/ckpt/vace/` | - |
| **Identity-Reward Model** | [identity_reward.tgz](https://cloudbook-public-daily.oss-cn-hangzhou.aliyuncs.com/identity_grpo/identity_reward.tgz) | `outputs/identity_reward/` | - |

**Installation Steps:**

1. Download base models from Hugging Face
2. Extract LoRA weights: `tar -xzf lora_best.tgz -C outputs/identity_grpo/ckpt/vace/`
3. Extract reward weights: `tar -xzf identity_reward.tgz -C outputs/identity_reward/`
4. Update paths in `config/dgx.py`

**Sources:** [README.md:60-66]()

---

## Quick Reference Commands

### Inference Command

[README.md:82-87]()

```bash
accelerate launch \
  --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=1 \
  --main_process_port 29501 \
  test_wan2_1_vace.py \
  --config config/dgx.py:vace
```

### Training Command

[README.md:95-100]()

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 \
accelerate launch \
  --config_file scripts/accelerate_configs/multi_gpu.yaml \
  --num_processes=8 \
  --main_process_port 29502 \
  train_wan2_1_vace.py \
  --config config/dgx.py:vace
```

**Sources:** [README.md:82-100]()

---

