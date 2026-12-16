<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 11 Troubleshooting and FAQ · fetched 2026-11-13 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/_static/versions.json](docs/source-en/_static/versions.json)
- [docs/source-en/rst_source/resources/blog/index.rst](docs/source-en/rst_source/resources/blog/index.rst)
- [docs/source-en/rst_source/resources/blog/musa_wovr.rst](docs/source-en/rst_source/resources/blog/musa_wovr.rst)
- [docs/source-en/rst_source/resources/blog/worldloop_topreward.rst](docs/source-en/rst_source/resources/blog/worldloop_topreward.rst)
- [docs/source-en/rst_source/resources/faq.rst](docs/source-en/rst_source/resources/faq.rst)
- [docs/source-en/rst_source/resources/publications/index.rst](docs/source-en/rst_source/resources/publications/index.rst)
- [docs/source-en/rst_source/resources/publications/pi_rl.rst](docs/source-en/rst_source/resources/publications/pi_rl.rst)
- [docs/source-en/rst_source/resources/publications/rlinf_co.rst](docs/source-en/rst_source/resources/publications/rlinf_co.rst)
- [docs/source-en/rst_source/resources/publications/rlinf_user.rst](docs/source-en/rst_source/resources/publications/rlinf_user.rst)
- [docs/source-en/rst_source/resources/publications/rlinf_vla.rst](docs/source-en/rst_source/resources/publications/rlinf_vla.rst)
- [docs/source-en/rst_source/resources/publications/wovr.rst](docs/source-en/rst_source/resources/publications/wovr.rst)
- [docs/source-en/rst_source/resources/release_v0.3.rst](docs/source-en/rst_source/resources/release_v0.3.rst)
- [docs/source-en/rst_source/start/vla.rst](docs/source-en/rst_source/start/vla.rst)
- [docs/source-zh/_static/versions.json](docs/source-zh/_static/versions.json)
- [docs/source-zh/rst_source/resources/blog/index.rst](docs/source-zh/rst_source/resources/blog/index.rst)
- [docs/source-zh/rst_source/resources/blog/musa_wovr.rst](docs/source-zh/rst_source/resources/blog/musa_wovr.rst)
- [docs/source-zh/rst_source/resources/blog/worldloop_topreward.rst](docs/source-zh/rst_source/resources/blog/worldloop_topreward.rst)
- [docs/source-zh/rst_source/resources/faq.rst](docs/source-zh/rst_source/resources/faq.rst)
- [rlinf/scheduler/collective/multi_channel_pg.py](rlinf/scheduler/collective/multi_channel_pg.py)
- [tests/unit_tests/test_comm.py](tests/unit_tests/test_comm.py)

</details>



This page provides systematic guidance for resolving common issues encountered when installing, configuring, and running RLinf. It covers installation diagnostics, breakpoint debugging workflows, GPU and EGL rendering errors, distributed networking and CUDA failures, performance optimization strategies, and frequently asked questions. 

As a parent page, it introduces core troubleshooting domains and links to dedicated child pages for release governance and documentation contribution workflows.

```mermaid
graph TB
    subgraph Natural_Language_Space
        UserInquiry["User Troubleshooting / FAQ Inquiry"] --> IssueCategory["Issue Categorization"]
    end

    subgraph Code_Entity_Space
        IssueCategory --> DebuggingTools["Debugging & Breakpoints<br/>rlinf/scheduler/cluster.py"]
        IssueCategory --> HardwareRender["Rendering & Hardware Shim<br/>rlinf/scheduler/hardware/accelerators/nvidia_gpu.py<br/>rlinf/utils/robosuite_compat.py"]
        IssueCategory --> CommBackends["Distributed Communication<br/>rlinf/scheduler/collective/multi_channel_pg.py"]
        IssueCategory --> ReleaseDocs["Release History & Publications<br/>docs/source-en/_static/versions.json"]
    end

    DebuggingTools -.-> cluster_py["rlinf/scheduler/cluster.py:1-100"]
    HardwareRender -.-> nvidia_gpu_py["rlinf/scheduler/hardware/accelerators/nvidia_gpu.py:46-131"]
    CommBackends -.-> multi_channel_pg_py["rlinf/scheduler/collective/multi_channel_pg.py:56-165"]
    ReleaseDocs -.-> versions_json["docs/source-en/_static/versions.json:1-27"]
```
Sources: [rlinf/scheduler/cluster.py:1-100](), [rlinf/scheduler/hardware/accelerators/nvidia_gpu.py:46-131](), [rlinf/scheduler/collective/multi_channel_pg.py:56-165](), [docs/source-en/_static/versions.json:1-27]()

---

## 1. Breakpoint Debugging

RLinf supports debugging distributed Ray actors and tasks using two primary modes depending on development environment capabilities [docs/source-en/rst_source/resources/faq.rst:6-13]().

### 1.1 Ray Distributed Debugger (Recommended)
When developing in VSCode or Cursor, interactive debugging can be attached directly to distributed Ray workers [docs/source-en/rst_source/resources/faq.rst:9-13]().
1.  **Preparation**: Install `debugpy` in the active environment via `uv pip install debugpy` [docs/source-en/rst_source/resources/faq.rst:18-18]().
2.  **Extension Registration**: Install the "Ray Distributed Debugger" extension and register the active cluster endpoint (default `127.0.0.1:8265`) [docs/source-en/rst_source/resources/faq.rst:22-26]().
3.  **Breakpoints**: Insert standard `breakpoint()` calls in target execution paths (e.g., inside observation transforms or rollouts) [docs/source-en/rst_source/resources/faq.rst:30-38]().
4.  **Attachment**: When execution pauses, inspect the Ray extension sidebar under "Paused Tasks" and click attach to start an interactive debugging session [docs/source-en/rst_source/resources/faq.rst:50-54]().

### 1.2 Ray Legacy Debugger (Fallback)
If extension-based debugging is unavailable, use CLI-based legacy debugging [docs/source-en/rst_source/resources/faq.rst:62-65]().
1.  Launch scripts with the environment variable `RAY_DEBUG=legacy` [docs/source-en/rst_source/resources/faq.rst:81-85]().
2.  When the program halts with the prompt `use 'ray debug' to connect ...`, open a separate terminal and execute `ray debug` [docs/source-en/rst_source/resources/faq.rst:87-92]().

Sources: [docs/source-en/rst_source/resources/faq.rst:6-93]()

---

## 2. Rendering and GPU Issues

### 2.1 EGL Device Mapping and Namespace Disparity
RLinf assigns each environment worker a dedicated rendering device by querying the driver for the EGL index corresponding to the allocated CUDA ordinal [docs/source-en/rst_source/resources/faq.rst:98-103](). 

CUDA device IDs and EGL device indices belong to separate namespaces. In containerized environments possessing a subset of node GPUs, CUDA device `0` is frequently not EGL device `0` [rlinf/scheduler/hardware/accelerators/nvidia_gpu.py:48-53](). 

*   **Implementation**: `_query_egl_index_by_cuda_ordinal()` in `rlinf/scheduler/hardware/accelerators/nvidia_gpu.py` uses `ctypes` to invoke `eglQueryDevicesEXT` and query `_EGL_CUDA_DEVICE_NV` (`0x323A`), mapping CUDA ordinals to EGL enumeration indices [rlinf/scheduler/hardware/accelerators/nvidia_gpu.py:72-131]().
*   **Robosuite Compatibility Shim**: `robosuite` performs an import-time check assuming CUDA and EGL identifiers match [rlinf/utils/robosuite_compat.py:15-32](). RLinf uses `install_robosuite_egl_device_shim()` via `rlinf/utils/robosuite_compat.py` to temporarily intercept module loading (`_RobosuiteBindingsFinder`) and hide `MUJOCO_EGL_DEVICE_ID` during imports of `robosuite.utils.binding_utils` [rlinf/utils/robosuite_compat.py:56-109]().

### 2.2 Common Rendering Errors
*   **MUJOCO_EGL_DEVICE_ID Range Error**: Caused by missing host NVIDIA graphics capabilities or missing EGL vendor JSON files [docs/source-en/rst_source/resources/faq.rst:113-118]().
    *   *Fix*: Ensure `/usr/lib/x86_64-linux-gnu/libEGL_nvidia.so.0` and `/usr/share/glvnd/egl_vendor.d/10_nvidia.json` exist, and export `NVIDIA_DRIVER_CAPABILITIES="all"` [docs/source-en/rst_source/resources/faq.rst:120-138]().
*   **Vulkan Incompatible Driver**: Common in ManiSkill simulators [docs/source-en/rst_source/resources/faq.rst:145-148]().
    *   *Fix*: Validate driver versions via `nvidia-smi` (Ampere GPUs recommend driver 535; Hopper GPUs recommend driver 570) [docs/source-en/rst_source/resources/faq.rst:149-159]().

Sources: [rlinf/scheduler/hardware/accelerators/nvidia_gpu.py:46-167](), [rlinf/utils/robosuite_compat.py:1-109](), [docs/source-en/rst_source/resources/faq.rst:95-159](), [rlinf/scheduler/hardware/accelerators/accelerator.py:127-187]()

---

## 3. Training Backend, Distributed, and CUDA Issues

### 3.1 Accelerator and Collective Communication Timeouts
When training via distributed backends, `MultiChannelProcessGroup` manages multi-channel communications across `AcceleratorManager` bindings [rlinf/scheduler/collective/multi_channel_pg.py:56-115](), [rlinf/scheduler/hardware/accelerators/accelerator.py:127-187]().
*   **Watchdog Timeouts**: Default PyTorch process groups install backend watchdogs. RLinf integrates timeout configurations via `Cluster.get_collective_timeout()` to prevent premature collective watchdog termination [rlinf/scheduler/collective/multi_channel_pg.py:156-165]().
*   **Hardware Abstraction**: Cross-backend accelerator support (`NvidiaGPUManager`, `AMDGPUManager`, `IntelGPUManager`, `MUSAGPUManager`) ensures device capability detection and environment variable injection (`CUDA_VISIBLE_DEVICES`, `HIP_VISIBLE_DEVICES`, `ONEAPI_DEVICE_SELECTOR`, `MTHREADS_VISIBLE_DEVICES`) [rlinf/scheduler/hardware/accelerators/amd_gpu.py:128-166](), [rlinf/scheduler/hardware/accelerators/intel_gpu.py:36-72](), [rlinf/scheduler/hardware/accelerators/musa_gpu.py:1-100]().

### 3.2 CUDA and Networking Errors
*   **NCCL "cuda invalid argument"**: 
    *   *Task Migration*: If occurring during peer-to-peer weight transfers or state migration, restart the Ray cluster via `ray stop` [docs/source-en/rst_source/resources/faq.rst:183-187]().
    *   *SGLang Weight Loading*: Usually caused by placement mismatches where training and generation backends collide on identical GPU ordinals [docs/source-en/rst_source/resources/faq.rst:189-196]().
*   **SGLang Memory Errors (`CUresult error result=2`)**: Triggered in `torch_memory_saver.cpp` during cache restoration under low VRAM conditions [docs/source-en/rst_source/resources/faq.rst:198-204]().
    *   *Fix*: Lower `gpu_memory_utilization` or ensure prior inference weights are fully unloaded [docs/source-en/rst_source/resources/faq.rst:206-210]().
*   **Gloo / Distributed Timeouts**: Caused by upstream SGLang or worker crashes leaving collective groups hanging [docs/source-en/rst_source/resources/faq.rst:211-225]().

Sources: [rlinf/scheduler/collective/multi_channel_pg.py:56-165](), [rlinf/scheduler/hardware/accelerators/accelerator.py:127-187](), [rlinf/scheduler/hardware/accelerators/amd_gpu.py:128-166](), [rlinf/scheduler/hardware/accelerators/intel_gpu.py:36-72](), [rlinf/scheduler/hardware/accelerators/musa_gpu.py:1-100](), [docs/source-en/rst_source/resources/faq.rst:160-238]()

---

## 4. Performance Optimization Tips and FAQ

| Symptom / Error | Root Cause | Resolution / Tip |
| :--- | :--- | :--- |
| **Gloo Timeout / Unbound Buffer** | Upstream SGLang OOM or worker crash left peer hanging [docs/source-en/rst_source/resources/faq.rst:211-219]() | Resolve underlying SGLang memory error and restart Ray cluster [docs/source-en/rst_source/resources/faq.rst:220-225]() |
| **Extremely Slow Rollouts** | Simulator fallback to CPU rendering (`osmesa`) [docs/source-en/rst_source/resources/faq.rst:137-143]() | Ensure `MUJOCO_GL="egl"` and correct EGL driver libraries are installed [docs/source-en/rst_source/resources/faq.rst:114-138]() |
| **FSDP Watchdog Termination** | Collective operations exceeding default PyTorch timeout [tests/unit_tests/test_comm.py:1-3958]() | Configure timeout thresholds via `Cluster.get_collective_timeout()` in initialization [rlinf/scheduler/collective/multi_channel_pg.py:156-165]() |
| **Environment Unregistered** | Unknown string passed to supported env registry [rlinf/envs/__init__.py:25-47]() | Verify environment name and check initialization requirements in `get_env_cls` [rlinf/envs/__init__.py:65-182]() |
| **MUSA: MCCL Broadcast Hangs** | Communication compatibility issues on MUSA [docs/source-en/rst_source/resources/blog/musa_wovr.rst:92-93]() | Use CPU memory for weight synchronization (`transport_device: cpu`) [docs/source-en/rst_source/resources/blog/musa_wovr.rst:109-111]() |
| **MUSA: OpenVLA-OFT Attention Mismatch** | Causal attention used instead of bidirectional attention in Transformers 4.40.1 without OFT patches [docs/source-en/rst_source/resources/blog/musa_wovr.rst:140-144]() | Ensure `is_causal=False` and pure padding mask are applied to align attention behavior [docs/source-en/rst_source/resources/blog/musa_wovr.rst:140-144]() |
| **SGLang Evaluation Throughput** | Serial execution of CPU simulation and GPU inference [docs/source-en/rst_source/resources/blog/cosmos3_sft_and_sglang_evaluate.rst:129-134]() | Utilize RLinf's pipelined execution for parallel CPU simulation and GPU inference [docs/source-en/rst_source/resources/blog/cosmos3_sft_and_sglang_evaluate.rst:135-162]() |

Sources: [rlinf/envs/__init__.py:25-182](), [tests/unit_tests/test_comm.py:1-3958](), [rlinf/scheduler/collective/multi_channel_pg.py:156-165](), [docs/source-en/rst_source/resources/faq.rst:1-278](), [docs/source-en/rst_source/resources/blog/musa_wovr.rst:92-144](), [docs/source-en/rst_source/resources/blog/cosmos3_sft_and_sglang_evaluate.rst:129-162]()

---

## 5. Support Requests and Issue Reporting

When reporting issues or submitting support requests, ensure technical context is provided via GitHub issue templates [.github/ISSUE_TEMPLATE/troubleshooting.yml:1-13]().

```mermaid
graph LR
    subgraph Natural_Language_Space
        SupportRequest["Support Request & Bug Report"] --> TemplateValidation["Issue Template Validation"]
    end

    subgraph Code_Entity_Space
        TemplateValidation --> IssueYaml[".github/ISSUE_TEMPLATE/troubleshooting.yml"]
        TemplateValidation --> UnitTestCheck["tests/unit_tests/test_comm.py"]
        TemplateValidation --> FaqDocs["docs/source-en/rst_source/resources/faq.rst"]
    end

    IssueYaml -.-> troubleshooting_yml[".github/ISSUE_TEMPLATE/troubleshooting.yml:1-80"]
    UnitTestCheck -.-> test_comm_py["tests/unit_tests/test_comm.py:1-50"]
    FaqDocs -.-> faq_rst["docs/source-en/rst_source/resources/faq.rst:1-100"]
```
Sources: [.github/ISSUE_TEMPLATE/troubleshooting.yml:1-80](), [tests/unit_tests/test_comm.py:1-50](), [docs/source-en/rst_source/resources/faq.rst:1-100]()

**Required Support Checklist**:
1.  **Configuration YAML**: Provide the exact configuration file or overrides used [.github/ISSUE_TEMPLATE/troubleshooting.yml:16-25]().
2.  **Log File**: Attach full log output from `logs/` or experiment output directories [.github/ISSUE_TEMPLATE/troubleshooting.yml:30-41]().
3.  **Environment Details**: Output of `python -V`, `uv pip list`, and `nvidia-smi` [.github/ISSUE_TEMPLATE/troubleshooting.yml:46-62]().

Sources: [.github/ISSUE_TEMPLATE/troubleshooting.yml:1-80]()

---

## 6. Child Pages Overview

For detailed release histories, publication bibliographies, and documentation contribution procedures, refer to the child pages:

- **[Release Notes and Publications](#11.1)** — Detailed release history across v0.1 to v0.4, peer-reviewed publications (`STEAM`, `RLinf-USER`, `RLinf-VLA`, `WoVR`, `WideSeek-R1`), blog posts, and maintainer policies.
- **[Documentation Contribution Workflow](#11.2)** — Guidelines for maintaining the bilingual documentation tree, style guides, agent skills for PR reviews, and versioning configurations (`versions.json`).

---

