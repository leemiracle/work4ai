<!-- source: DeepWiki mcp.deepwiki.com · repo stepfun-ai/Step-Audio · page 7 Additional Resources · fetched 2026-12-09 -->

# Additional Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JP.md](README_JP.md)

</details>



This page provides links to external resources, model repositories, documentation, and tools related to the Step-Audio system. For information about using the models, see [Usage](#5), and for information about system architecture, see [System Architecture](#2).

## Model Repositories

Step-Audio's components are available through both HuggingFace and ModelScope repositories. These repositories contain the model weights, configuration files, and documentation needed to use each component.

### HuggingFace Repositories

| Model | Purpose | Link |
|-------|---------|------|
| Step-Audio-Chat | 130B parameter language model for audio conversation | https://huggingface.co/stepfun-ai/Step-Audio-Chat |
| Step-Audio-TTS-3B | 3B parameter TTS model for efficient speech synthesis | https://huggingface.co/stepfun-ai/Step-Audio-TTS-3B |
| Step-Audio-Tokenizer | Dual-codebook tokenizer for audio processing | https://huggingface.co/stepfun-ai/Step-Audio-Tokenizer |
| StepEval-Audio-360 | Multi-turn audio benchmark dataset | https://huggingface.co/datasets/stepfun-ai/StepEval-Audio-360 |

### ModelScope Repositories

| Model | Purpose | Link |
|-------|---------|------|
| Step-Audio-Chat | 130B parameter language model for audio conversation | https://modelscope.cn/models/stepfun-ai/Step-Audio-Chat |
| Step-Audio-TTS-3B | 3B parameter TTS model for efficient speech synthesis | https://modelscope.cn/models/stepfun-ai/Step-Audio-TTS-3B |
| Step-Audio-Tokenizer | Dual-codebook tokenizer for audio processing | https://modelscope.cn/models/stepfun-ai/Step-Audio-Tokenizer |

### Model Repository Architecture

This diagram illustrates the relationship between the three main Step-Audio components and their repositories:

```mermaid
flowchart TD
    subgraph "Model Components"
        SATokenizer["Step-Audio-Tokenizer"]
        SAChat["Step-Audio-Chat\n(130B parameters)"]
        SATTS["Step-Audio-TTS-3B\n(3B parameters)"]
    end

    subgraph "HuggingFace"
        HFTokenizer["stepfun-ai/Step-Audio-Tokenizer"]
        HFChat["stepfun-ai/Step-Audio-Chat"]
        HFTTS["stepfun-ai/Step-Audio-TTS-3B"]
        HFEval["stepfun-ai/StepEval-Audio-360"]
    end

    subgraph "ModelScope"
        MSTokenizer["stepfun-ai/Step-Audio-Tokenizer"]
        MSChat["stepfun-ai/Step-Audio-Chat"]
        MSTTS["stepfun-ai/Step-Audio-TTS-3B"]
    end

    SATokenizer --> HFTokenizer
    SATokenizer --> MSTokenizer
    
    SAChat --> HFChat
    SAChat --> MSChat
    
    SATTS --> HFTTS
    SATTS --> MSTTS
    
    SAChat -.- HFEval
```

Sources: [README.md:79-92](), [README_CN.md:89-101]()

## Research and Documentation

### Technical Report

The Step-Audio technical report is available on arXiv and provides comprehensive information about the system architecture, training methodology, and evaluation results.

- Technical Report: [Step-Audio: Unified Understanding and Generation in Intelligent Speech Interaction](https://arxiv.org/abs/2502.11946)

### Citation Information

If you use Step-Audio in your research, please cite the following paper:

```
@misc{huang2025stepaudiounifiedunderstandinggeneration,
      title={Step-Audio: Unified Understanding and Generation in Intelligent Speech Interaction},
      author={Ailin Huang and Boyong Wu and Bruce Wang and Chao Yan and Chen Hu and Chengli Feng and Fei Tian and Feiyu Shen and Jingbei Li and Mingrui Chen and Peng Liu and Ruihang Miao and Wang You and Xi Chen and Xuerui Yang and Yechang Huang and Yuxiang Zhang and Zheng Gong and Zixin Zhang and Brian Li and Changyi Wan and Hanpeng Hu and Ranchen Ming and Song Yuan and Xuelin Zhang and Yu Zhou and Bingxin Li and Buyun Ma and Kang An and Wei Ji and Wen Li and Xuan Wen and Yuankai Ma and Yuanwei Liang and Yun Mou and Bahtiyar Ahmidi and Bin Wang and Bo Li and Changxin Miao and Chen Xu and Chengting Feng and Chenrun Wang and Dapeng Shi and Deshan Sun and Dingyuan Hu and Dula Sai and Enle Liu and Guanzhe Huang and Gulin Yan and Heng Wang and Haonan Jia and Haoyang Zhang and Jiahao Gong and Jianchang Wu and Jiahong Liu and Jianjian Sun and Jiangjie Zhen and Jie Feng and Jie Wu and Jiaoren Wu and Jie Yang and Jinguo Wang and Jingyang Zhang and Junzhe Lin and Kaixiang Li and Lei Xia and Li Zhou and Longlong Gu and Mei Chen and Menglin Wu and Ming Li and Mingxiao Li and Mingyao Liang and Na Wang and Nie Hao and Qiling Wu and Qinyuan Tan and Shaoliang Pang and Shiliang Yang and Shuli Gao and Siqi Liu and Sitong Liu and Tiancheng Cao and Tianyu Wang and Wenjin Deng and Wenqing He and Wen Sun and Xin Han and Xiaomin Deng and Xiaojia Liu and Xu Zhao and Yanan Wei and Yanbo Yu and Yang Cao and Yangguang Li and Yangzhen Ma and Yanming Xu and Yaqiang Shi and Yilei Wang and Yinmin Zhong and Yu Luo and Yuanwei Lu and Yuhe Yin and Yuting Yan and Yuxiang Yang and Zhe Xie and Zheng Ge and Zheng Sun and Zhewei Huang and Zhichao Chang and Zidong Yang and Zili Zhang and Binxing Jiao and Daxin Jiang and Heung-Yeung Shum and Jiansheng Chen and Jing Li and Shuchang Zhou and Xiangyu Zhang and Xinhao Zhang and Yibo Zhu},
      year={2025},
      eprint={2502.11946},
      archivePrefix={arXiv},
      primaryClass={cs.CL},
      url={https://arxiv.org/abs/2502.11946},
}
```

Sources: [README.md:702-719](), [README_CN.md:710-719]()

### Benchmark Dataset

StepEval-Audio-360 is a comprehensive benchmark for evaluating multi-turn audio interactions. It consists of 137 multi-turn Chinese prompts sourced from real users and evaluates generated responses across multiple dimensions:

- Voice Instruction Following
- Voice Understanding
- Logical Reasoning
- Role-playing
- Creativity
- Singing
- Language Ability
- Speech Emotion Control
- Gaming

```mermaid
flowchart LR
    subgraph "StepEval-Audio-360"
        VIF["Voice Instruction\nFollowing"]
        VU["Voice\nUnderstanding"]
        LR["Logical\nReasoning"]
        RP["Role-playing"]
        CR["Creativity"]
        SG["Singing"]
        LA["Language\nAbility"]
        SEC["Speech Emotion\nControl"]
        GM["Gaming"]
    end
    
    subgraph "Evaluation Methods"
        GPT["GPT-4o\nJudgment"]
        Human["Human\nEvaluation"]
    end
    
    StepEval[("StepEval-Audio-360\nDataset")] --> VIF & VU & LR & RP & CR & SG & LA & SEC & GM
    VIF & VU & LR & RP & CR & SG & LA & SEC & GM --> GPT
    VIF & VU & LR & RP & CR & SG & LA & SEC & GM --> Human
    
    GPT --> Metrics["Factuality\nRelevance\nChat Score"]
    Human --> RadarChart["Multi-dimensional\nRadar Chart"]
```

Sources: [README.md:479-534](), [README_CN.md:489-534]()

## Community Resources

### Social Media

- X.com (Twitter): [@StepFun_ai](https://x.com/StepFun_ai)

### Mobile Application

The Step-Audio technology is integrated into the YueWen (跃问) mobile app, which provides access to the online version of Step-Audio with interactive examples.

- YueWen Mobile App: [https://yuewen.cn](https://yuewen.cn)

Sources: [README.md:649-652](), [README_CN.md:658-661]()

## Related Projects and Dependencies

Step-Audio builds upon and incorporates code from several open-source projects:

| Project | Purpose | Link |
|---------|---------|------|
| CosyVoice | Voice synthesis foundation | https://github.com/FunAudioLLM/CosyVoice |
| Transformers | Model architecture foundation | https://github.com/huggingface/transformers |
| FunASR | Automatic speech recognition | https://github.com/modelscope/FunASR |

### Related Projects Architecture

```mermaid
flowchart TD
    subgraph "Step-Audio Components"
        SATokenizer["Step-Audio-Tokenizer"]
        SAChat["Step-Audio-Chat"]
        SATTS["Step-Audio-TTS-3B"]
    end

    subgraph "External Dependencies"
        CV["CosyVoice\n(Voice synthesis)"]
        HFT["Transformers\n(Model architecture)"]
        FASR["FunASR\n(Speech recognition)"]
    end

    CV --> SATTS
    HFT --> SATokenizer
    HFT --> SAChat
    HFT --> SATTS
    FASR --> SATokenizer
    
    subgraph "Inference Scripts"
        OI["offline_inference.py"]
        TI["tts_inference.py"]
        APP["app.py"]
        TAPP["tts_app.py"]
    end
    
    SATokenizer --> OI
    SAChat --> OI
    SATTS --> TI
    
    SATokenizer --> APP
    SAChat --> APP
    SATTS --> TAPP
```

Sources: [README.md:688-693](), [README_CN.md:696-701]()

## Custom Tools and Extensions

### vLLM Integration

For efficient inference with the 130B parameter Step-Audio-Chat model, a customized version of vLLM is provided to support tensor parallelism. This allows the model to be split across multiple GPUs for faster inference.

The official vLLM does not currently support the Step-1 model architecture used by Step-Audio-Chat. A development branch is available for local installation:

- Development Branch: [https://github.com/stepfun-ai/vllm/tree/add-step1-model](https://github.com/stepfun-ai/vllm/tree/add-step1-model)

#### Custom Flash Attention Library

Step-Audio-Chat uses a variant of the ALIBI attention mechanism that is incompatible with the official flash attention library. A custom flash attention library is provided in the Step-Audio-Chat repository to address this compatibility issue.

To use the custom flash attention library:

```bash
export OPTIMUS_LIB_PATH=where_you_download_dir/Step-Audio-Chat/lib
```

#### Tensor Parallelism with vLLM

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line\nInterface"]
        WebUI["Web\nInterface"]
    end
    
    subgraph "vLLM Server"
        VLLMServer["vllm serve"]
        PythonClient["call_vllm_chat.py"]
    end
    
    subgraph "GPU Resources"
        GPU1["GPU 1"]
        GPU2["GPU 2"]
        GPU3["GPU 3"]
        GPU4["GPU 4"]
    end
    
    CLI --> PythonClient
    WebUI --> PythonClient
    PythonClient --> VLLMServer
    
    VLLMServer --> TensorParallel["Tensor Parallelism"]
    TensorParallel --> GPU1 & GPU2 & GPU3 & GPU4
    
    SAChat["Step-Audio-Chat\n(130B parameters)"] --> VLLMServer
    CustomLib["Custom Flash Attention\nLibrary"] --> VLLMServer
```

Sources: [README.md:197-222](), [README_CN.md:207-221]()

## License Information

The Step-Audio system has specific licensing requirements for different components:

- **Model Weights**: The use of weights for Step-Audio related models requires following the licenses in the respective repositories:
  - [Step-Audio-Chat](https://huggingface.co/stepfun-ai/Step-Audio-Chat/tree/main)
  - [Step-Audio-Tokenizer](https://huggingface.co/stepfun-ai/Step-Audio-Tokenizer/tree/main)
  - [Step-Audio-TTS-3B](https://huggingface.co/stepfun-ai/Step-Audio-TTS-3B/tree/main)

- **Code**: The code in the Step-Audio repository is licensed under the [Apache 2.0](LICENSE) License.

Sources: [README.md:695-699](), [README_CN.md:704-707]()