<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-2.1 · page 3 Deployment & Environment · fetched 2026-11-18 -->

# Deployment & Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompt_rewrite/requirements.txt](prompt_rewrite/requirements.txt)

</details>



The purpose of this page is to provide a high-level overview of the runtime environments, dependency management strategies, and high-performance serving stacks required to execute both the Qwen-Image-2.1 generation pipeline and its associated prompt rewriting subsystem. 

Because this is a parent page, deep configuration steps and installation nuances are kept brief. For comprehensive details, refer to the designated child pages:
- For specific version constraints and framework alignment, see [Dependencies and Versions](#3.1).
- For serving frameworks like `vLLM-Omni` and `SGLang`, see [High-Performance Serving (vLLM-Omni, SGLang, FlagOS)](#3.2).

---

## 3.1 Dependencies and Versions

Running Qwen-Image-2.1 and its prompt rewriter requires carefully matched library versions. Specifically, the prompt rewriting subsystem relies on components tailored for the `qwen3_5` architecture family, making version alignment critical [prompt_rewrite/requirements.txt:1-3](). 

The ecosystem utilizes pinned dependencies for PyTorch, Transformers, and vLLM to maintain stability across offline batch processing, interactive pipelines, and online server deployments [prompt_rewrite/requirements.txt:1-18](). Standard interactive setups also require `diffusers` integrated via Day-0 pull requests, alongside `accelerate` and `pillow` for image handling [README.md:40-46]().

For a complete breakdown of version requirements, rationale for specific pins, and compatibility tables, see [Dependencies and Versions](#3.1).

```mermaid
graph TD
    sub5["NaturalLanguageSpace:EnvironmentSetup"] --> ent5["CodeEntitySpace:prompt_rewrite/requirements.txt"]
    sub6["NaturalLanguageSpace:DayZeroDiffusers"] --> ent6["CodeEntitySpace:README.md"]
    
    ent5 -->|"pins"| v1["transformers==5.4.0"]
    ent5 -->|"pins"| v2["vllm==0.19.1"]
    ent5 -->|"pins"| v3["torch==2.10.0"]
    ent6 -->|"requires"| d1["diffusers>=0.x"]
    ent6 -->|"requires"| d2["accelerate"]

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
    style ent5 fill:none,stroke:#000,stroke-width:1px
    style ent6 fill:none,stroke:#000,stroke-width:1px
    style v1 fill:none,stroke:#000,stroke-width:1px
    style v2 fill:none,stroke:#000,stroke-width:1px
    style v3 fill:none,stroke:#000,stroke-width:1px
    style d1 fill:none,stroke:#000,stroke-width:1px
    style d2 fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Mapping natural language environment requirements to configuration code entities (`prompt_rewrite/requirements.txt` and `README.md`).*

Sources: `prompt_rewrite/requirements.txt:1-19`, `README.md:38-46`

---

## 3.2 High-Performance Serving (vLLM-Omni, SGLang, FlagOS)

Production deployment of Qwen-Image-2.1 benefits from high-throughput serving engines capable of advanced optimizations such as prefix KV caching, Tensor Parallelism (TP), Ulysses/Ring parallelism, and CUDA Graph execution [README.md:32-33](). 

Day-0 integrations provide multiple pathways for serving:
- **vLLM-Omni**: Powers high-performance REST APIs via `vllm serve --omni`, supporting step-wise execution and FP8 quantization [README.md:32]().
- **SGLang**: Offers specialized CLI options and component offloading for diffusion workloads [README.md:33]().
- **Alternative Runtimes**: LightX2V and ComfyUI offer accelerated execution and community workflow templates for image editing and text-to-image tasks [README.md:31-34]().

For detailed deployment instructions, server configurations, and hardware acceleration guides (including non-NVIDIA environments), see [High-Performance Serving (vLLM-Omni, SGLang, FlagOS)](#3.2).

```mermaid
graph TD
    sub7["NaturalLanguageSpace:ProductionServing"] --> ent7["CodeEntitySpace:README.md"]
    
    ent7 -->|"supports"| s1["vLLM-Omni"]
    ent7 -->|"supports"| s2["SGLang"]
    ent7 -->|"supports"| s3["LightX2V"]
    ent7 -->|"supports"| s4["ComfyUI"]
    
    s1 -->|"enables"| f1["PrefixKVCache"]
    s2 -->|"enables"| f2["CUDAGraphs"]

    style sub7 fill:none,stroke:#000,stroke-width:1px
    style ent7 fill:none,stroke:#000,stroke-width:1px
    style s1 fill:none,stroke:#000,stroke-width:1px
    style s2 fill:none,stroke:#000,stroke-width:1px
    style s3 fill:none,stroke:#000,stroke-width:1px
    style s4 fill:none,stroke:#000,stroke-width:1px
    style f1 fill:none,stroke:#000,stroke-width:1px
    style f2 fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Mapping production serving frameworks mentioned in the README to execution backend features.*

Sources: `README.md:30-34`

---

