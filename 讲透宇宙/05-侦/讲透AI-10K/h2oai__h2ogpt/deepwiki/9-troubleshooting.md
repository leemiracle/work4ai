<!-- source: DeepWiki mcp.deepwiki.com · repo h2oai/h2ogpt · page 9 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/README_LINUX.md](docs/README_LINUX.md)
- [docs/README_MACOS.md](docs/README_MACOS.md)
- [docs/README_WINDOWS.md](docs/README_WINDOWS.md)
- [docs/README_quickstart.md](docs/README_quickstart.md)
- [docs/linux_install.sh](docs/linux_install.sh)
- [docs/linux_install_full.sh](docs/linux_install_full.sh)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [openai_server/agent_tools/mermaid_renderer.py](openai_server/agent_tools/mermaid_renderer.py)
- [reqs_optional/reqs_constraints.txt](reqs_optional/reqs_constraints.txt)
- [reqs_optional/requirements_optional_langchain.txt](reqs_optional/requirements_optional_langchain.txt)
- [reqs_optional/requirements_optional_llamacpp_gpt4all.txt](reqs_optional/requirements_optional_llamacpp_gpt4all.txt)
- [requirements.txt](requirements.txt)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)

</details>



This page provides guidance for diagnosing and resolving common issues encountered when using h2oGPT. It covers installation problems, model loading issues, UI/runtime errors, and integration challenges across different operating systems and deployment methods. For questions about installing h2oGPT, see [Installation](#1.1), and for quick startup instructions, see [Quick Start Guide](#1.2).

## Common Issues Flow Chart

```mermaid
flowchart TD
    Start["Issue with h2oGPT"]
    InstallIssues["Installation Issues"]
    ModelIssues["Model Loading Issues"]
    UIIssues["UI/Runtime Issues"]
    InferenceIssues["Inference Server Issues"]
    PlatformIssues["Platform-Specific Issues"]
    IntegrationIssues["Integration Issues"]
    
    Start --> InstallIssues
    Start --> ModelIssues
    Start --> UIIssues
    Start --> InferenceIssues
    Start --> PlatformIssues
    Start --> IntegrationIssues
    
    InstallIssues --> DependencyProblems["Dependency Problems"]
    InstallIssues --> CUDAIssues["CUDA Setup Issues"]
    InstallIssues --> EnvSetupIssues["Environment Setup Issues"]
    
    ModelIssues --> QuantizationProblems["Quantization Issues"]
    ModelIssues --> ChatTemplateIssues["Chat Template Issues"]
    ModelIssues --> GPUMemoryIssues["GPU Memory Issues"]
    
    UIIssues --> LoadingForeverIssue["UI Loading Forever"]
    UIIssues --> GradioErrors["Gradio Server Errors"]
    UIIssues --> BrowserIssues["Browser Compatibility"]
    
    InferenceIssues --> ConnectionProblems["Connection Problems"]
    InferenceIssues --> vLLMIssues["vLLM Server Issues"]
    InferenceIssues --> APIKeyIssues["API Key Authentication"]
    
    PlatformIssues --> LinuxIssues["Linux-Specific Issues"]
    PlatformIssues --> WindowsIssues["Windows-Specific Issues"]
    PlatformIssues --> MacOSIssues["macOS-Specific Issues"]
    
    IntegrationIssues --> DockerProblems["Docker Issues"]
    IntegrationIssues --> OpenWebUIIssues["Open Web UI Issues"]
    IntegrationIssues --> OLLamaProblems["OLLama Integration Issues"]
```

Sources: `docs/FAQ.md`, `docs/README_LINUX.md`, `docs/README_WINDOWS.md`, `docs/README_MACOS.md`, `docs/README_DOCKER.md`, `docs/README_InferenceServers.md`

## Installation Issues

### Dependency Conflicts

Common dependency conflicts include:

1. **PyTorch Version Mismatches**: When using GPU acceleration, ensure PyTorch is installed with the correct CUDA version.

   ```bash
   # For CUDA 12.1
   export PIP_EXTRA_INDEX_URL="https://download.pytorch.org/whl/cu121 https://huggingface.github.io/autogptq-index/whl/cu121"
   # For CUDA 11.8
   export PIP_EXTRA_INDEX_URL="https://download.pytorch.org/whl/cu118 https://huggingface.github.io/autogptq-index/whl/cu118"
   ```

2. **Package Version Constraints**: h2oGPT requires specific dependency versions which are defined in `reqs_optional/reqs_constraints.txt`.

3. **Flash Attention Issues**: If you encounter undefined symbols with Flash Attention:

   ```bash
   # Fix Flash Attention related issues
   pip uninstall flash_attn autoawq autoawq-kernels -y
   pip install flash_attn autoawq autoawq-kernels --no-cache-dir
   ```

Sources: `docs/README_LINUX.md:235-241`, `requirements.txt`, `docs/linux_install.sh:241-242`, `reqs_optional/reqs_constraints.txt`

### CUDA and GPU Setup

1. **Driver Requirements**: For vLLM >= 0.5.0, CUDA 12.4+ driver is required. For older CUDA versions, use `vllm/vllm-openai:v0.4.2` Docker image instead.

2. **Undefined Symbols Errors**: If you see errors like `/home/jon/miniconda3/envs/h2ogpt/lib/python3.10/site-packages/flash_attn_2_cuda.cpython-310-x86_64-linux-gnu.so: undefined symbol: _ZN2at4_ops5zeros4call...`, ensure your `CUDA_HOME` environment variable matches the CUDA version used during installation.

   ```bash
   export CUDA_HOME=/usr/local/cuda-12.1
   pip uninstall flash_attn autoawq autoawq-kernels -y
   pip install flash_attn autoawq autoawq-kernels --no-cache-dir
   ```

3. **GPU Utilization**: For NVIDIA GPUs, check GPU utilization using `nvidia-smi`. If the GPU is not being used or shows low utilization, check model configuration parameters.

Sources: `docs/FAQ.md:3-10`, `docs/README_LINUX.md:229-241`

### Platform-Specific Installation Issues

#### Linux

1. **Old Ubuntu Issues**: For Ubuntu 18, consider upgrading packages but note this may cause system issues:

   ```bash
   apt-get clean all
   apt-get update
   apt-get -y full-upgrade
   apt-get -y dist-upgrade
   apt-get -y autoremove
   apt-get clean all
   ```

2. **GCC Version Conflicts**: NVIDIA CUDA requires GCC version 11 or earlier:

   ```bash
   MAX_GCC_VERSION=11
   sudo apt install gcc-$MAX_GCC_VERSION g++-$MAX_GCC_VERSION
   sudo update-alternatives --config gcc
   sudo update-alternatives --config g++
   ```

Sources: `docs/README_LINUX.md:197-207`, `docs/linux_install.sh:272-280`

#### Windows

1. **SSL Certificate Failure**: When connecting to Hugging Face:
   - Try: https://stackoverflow.com/a/75111104
   - Or: https://github.com/huggingface/transformers/issues/17611#issuecomment-1619582900
   - Consider using a proxy server

2. **Import Problems**: Set `PYTHONPATH` in a `.bat` file:
   ```shell
   SET PYTHONPATH=.:src:$PYTHONPATH
   python generate.py ...
   ```

Sources: `docs/README_WINDOWS.md:84-95`

#### macOS

1. **Metal Compatibility**: For Metal M1/M2, verify whether torch uses MPS:
   ```python
   import torch
   if torch.backends.mps.is_available():
       mps_device = torch.device("mps")
       x = torch.ones(1, device=mps_device)
       print(x)
   else:
       print("MPS device not found.")
   ```

2. **Link Errors**: If you see `ld: library not found for -lSystem`, set:
   ```bash
   export LDFLAGS=-L/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/lib
   ```

3. **Architecture Flags**: For Intel Macs with clang compiler issues:
   ```bash
   ARCHFLAGS="-arch x86_64" pip install -r requirements.txt -c reqs_optional/reqs_constraints.txt
   ```

4. **BFloat16 Errors**: If you see `TypeError: Trying to convert BFloat16 to the MPS backend but it does not have support for that dtype.`, update torch:
   ```bash
   pip install -U torch==2.3.1
   pip install -U torchvision==0.18.1
   ```
   Note: BFloat16 support requires macOS Sonoma (14.0) or newer.

Sources: `docs/README_MACOS.md:92-131`

## Model Loading Issues

### Model Troubleshooting Flow

```mermaid
flowchart TD
    Start["Model Loading Issue"]
    CheckModel["Check Model Type"]
    
    HFModel["Hugging Face Model"]
    LLamaModel["LLama.cpp Model"]
    GPT4AllModel["GPT4All Model"]
    QuantizedModel["Quantized Model (GPTQ/AWQ)"]
    
    HFIssue["HF Model Issues"]
    LLamaIssue["LLama.cpp Issues"]
    GPT4AllIssue["GPT4All Issues"]
    QuantizedIssue["Quantization Issues"]
    
    HFSolutions["Solutions:
    1. Check prompt_type
    2. Verify tokenizer
    3. Check for chat template"]
    
    LLamaSolutions["Solutions:
    1. Verify GGUF path
    2. Check tokenizer_base_model
    3. Verify max_seq_len
    4. Check CUDA setup for GPU"]
    
    GPT4AllSolutions["Solutions:
    1. Check model path
    2. Verify model download
    3. Check environment variables"]
    
    QuantizedSolutions["Solutions:
    1. Check for CUDA extension
    2. Verify GPU compatibility
    3. Try different quantization
    4. Check memory requirements"]
    
    Start --> CheckModel
    CheckModel --> HFModel
    CheckModel --> LLamaModel
    CheckModel --> GPT4AllModel
    CheckModel --> QuantizedModel
    
    HFModel --> HFIssue --> HFSolutions
    LLamaModel --> LLamaIssue --> LLamaSolutions
    GPT4AllModel --> GPT4AllIssue --> GPT4AllSolutions
    QuantizedModel --> QuantizedIssue --> QuantizedSolutions
```

Sources: `docs/FAQ.md:186-204`, `docs/README_CPU.md`, `docs/README_GPU.md`

### Chat Template Based Models

For newer models like LLaMa-3 that use Hugging Face chat templates:

1. **Direct HF Models**: Use without specifying a prompt type:
   ```bash
   python generate.py --base_model=meta-llama/Meta-Llama-3-8B-Instruct
   ```

2. **GGUF Models**: For accurate prompting, specify the tokenizer from HF:
   ```bash
   python generate.py --base_model=llama --model_path_llama=Meta-Llama-3-8B-Instruct.Q5_K_M.gguf --tokenizer_base_model=meta-llama/Meta-Llama-3-8B-Instruct --max_seq_len=8192
   ```

3. **Offline Mode**: For running without internet access:
   ```bash
   TRANSFORMERS_OFFLINE=1 python generate.py --base_model=llama --model_path_llama=Meta-Llama-3-8B-Instruct.Q5_K_M.gguf --tokenizer_base_model=meta-llama/Meta-Llama-3-8B-Instruct --max_seq_len=8192 --gradio_offline_level=2 --share=False --add_disk_models_to_ui=False
   ```

4. **Phi Models**: For Microsoft Phi models:
   ```bash
   python generate.py --tokenizer_base_model=microsoft/Phi-3-mini-4k-instruct --base_model=llama --llama_cpp_model=Phi-3-mini-4k-instruct-q4.gguf --max_seq_len=4096
   ```

Sources: `docs/FAQ.md:186-204`

### Quantized Model Issues

#### Mixtral AWQ Issues

Many AWQ Mixtral builds have issues (repeats with RAG or no output). One known working model is `casperhansen/mixtral-instruct-awq`. For vLLM, use:

```bash
... --port=5000 --host=0.0.0.0 --model casperhansen/mixtral-instruct-awq --seed 1234 --tensor-parallel-size=2 --max-num-batched-tokens=8192 --max-log-len=100 --trust-remote-code --worker-use-ray --enforce-eager --gpu-memory-utilization 0.98 --quantization awq
```

For 8x22b, use `mistral-community/Mixtral-8x22B-v0.1-AWQ`.

Sources: `docs/FAQ.md:215-222`

#### GPTQ/AWQ/Exllama Issues

1. **CUDA Extension Missing**: If you see `CUDA extension not installed` when loading GPTQ models, recompile the extensions.

2. **AutoGPTQ Example**:
   ```bash
   python generate.py --base_model=TheBloke/Nous-Hermes-13B-GPTQ --score_model=None --load_gptq=model --use_safetensors=True --prompt_type=instruct --langchain_mode=UserData
   ```

3. **AutoAWQ Example**:
   ```bash
   CUDA_VISIBLE_DEVICES=0 python generate.py --base_model=TheBloke/Llama-2-13B-chat-AWQ --score_model=None --load_awq=model --use_safetensors=True --prompt_type=llama2
   ```

4. **Exllama with RoPE Scaling**:
   ```bash
   python generate.py --base_model=TheBloke/Llama-2-7b-Chat-GPTQ --load_gptq="model" --use_safetensors=True --prompt_type=llama2 --save_dir='save' --load_exllama=True --revision=gptq-4bit-32g-actorder_True --rope_scaling="{'alpha_value':4}"
   ```

Sources: `docs/README_GPU.md:31-146`

## UI and Runtime Issues

### UI Loading Forever

If the UI gets stuck loading indefinitely, check the Chrome developer console. If you see errors like:

```
Failed to load resource: the server responded with a status of 404 (Not Found)
127.0.0.1/:1 Uncaught (in promise) TypeError: Failed to fetch dynamically imported module: http://127.0.0.1:7860/custom_component/c866d1d814ade494ac522de29fd71dcd/component/index.js
```

This is likely due to cache issues. Delete your Chrome cache to resolve this problem.

Sources: `docs/FAQ.md:177-184`

### JSON Mode and Guided Generations

For JSON output from models, several approaches are available:

1. **Basic JSON Mode**: Pass `response_format=json_object` at CLI or API or UI for best-effort JSON generation.

2. **Code Block JSON**: Pass `response_format=json_code` to get JSON via code block extraction and special prompting.

3. **Schema-Guided JSON**: Pass a `guided_json` schema to specify the format:
   ```python
   guided_json = {
       "type": "object",
       "properties": {
           "name": {
               "type": "string"
           },
           "age": {
               "type": "integer"
           },
           # more properties...
       },
       "required": ["name", "age"]
   }
   ```

4. **Other Guided Formats**: Can also use `guided_regex`, `guided_choice`, and `guided_grammar` for similar control.

For strict schema enforcement, you need vLLM >= 0.4.0.

Sources: `docs/FAQ.md:224-286`

## Inference Server Integration Issues

### Common Inference Server Problems

```mermaid
flowchart TD
    Start["Inference Server Issue"]
    Server["Choose Server Type"]
    
    OLLama["OLLama"]
    vLLM["vLLM Server"]
    HFTGI["HF Text Generation Inference"]
    OpenAI["OpenAI API Proxy"]
    Azure["Azure OpenAI"]
    Gradio["Gradio Server"]
    
    OLLamaIssues["OLLama Issues:
    1. System prompt not changeable
    2. Parameter control limited
    3. CUDA memory issues"]
    
    vLLMIssues["vLLM Issues:
    1. Driver requirements (CUDA 12.4+)
    2. GPU memory utilization
    3. AWQ compatibility
    4. Docker configuration"]
    
    HFTGIIssues["HF TGI Issues:
    1. Docker setup
    2. GPU compatibility
    3. Port configuration
    4. Sharding setup"]
    
    OpenAIIssues["OpenAI Issues:
    1. API key authentication
    2. Port conflicts
    3. Connection timeouts"]
    
    AzureIssues["Azure Issues:
    1. Deployment configuration
    2. Endpoint and key setup"]
    
    GradioIssues["Gradio Issues:
    1. Connection issues
    2. Prompt type mismatches
    3. Authorization"]
    
    Start --> Server
    Server --> OLLama --> OLLamaIssues
    Server --> vLLM --> vLLMIssues
    Server --> HFTGI --> HFTGIIssues
    Server --> OpenAI --> OpenAIIssues
    Server --> Azure --> AzureIssues
    Server --> Gradio --> GradioIssues
```

Sources: `docs/README_InferenceServers.md`, `docs/FAQ.md:302-364`

### OLLama Integration

When using OLLama as an inference server:

1. **Server Setup**:
   ```bash
   sudo systemctl stop ollama.service
   CUDA_VISIBLE_DEVICES=0 OLLAMA_HOST=0.0.0.0:11434 ollama serve
   ollama run mistral:v0.3
   ```

2. **h2oGPT Connection**:
   ```bash
   python generate.py --base_model=mistral:v0.3 --inference_server=vllm_chat:http://localhost:11434/v1/ --prompt_type=openai_chat --max_seq_len=8094
   ```

3. **Limitations**:
   - Cannot change system prompt at runtime
   - Parameter changes like temperature not supported
   - Check `ollama.log` for CUDA memory issues if performance is slow

Sources: `docs/FAQ.md:302-364`

### vLLM Server Issues

1. **Driver Requirements**: vLLM >= 0.5.0 requires CUDA 12.4+ drivers or use `vllm/vllm-openai:v0.4.2` for older drivers.

2. **Starting vLLM Server**:
   ```bash
   export NCCL_IGNORE_DISABLED_P2P=1
   python -m vllm.entrypoints.openai.api_server --port=5000 --host=0.0.0.0 --model h2oai/h2ogpt-4096-llama2-70b-chat --tokenizer=hf-internal-testing/llama-tokenizer --tensor-parallel-size=4 --seed 1234 --trust-remote-code --max-num-batched-tokens=8192
   ```

3. **Checking Status**: Server is ready when you see `INFO: Uvicorn running on http://0.0.0.0:5000 (Press CTRL+C to quit)`.

4. **Connecting h2oGPT**:
   ```bash
   python generate.py --base_model=h2oai/h2ogpt-4096-llama2-70b-chat --inference_server=vllm:111.111.111.111:5005
   ```

Sources: `docs/README_InferenceServers.md:252-334`, `docs/FAQ.md:3-10`

### OpenAI API Proxy Configuration

When using h2oGPT's OpenAI-compatible API server:

1. **Server Setup with API Keys**:
   ```bash
   python generate.py --score_model=None --base_model=openchat/openchat-3.5-1210 --h2ogpt_api_keys=h2ogpt_api_keys.json --auth_filename=auth.json --enforce_h2ogpt_api_key=True --enforce_h2ogpt_ui_key=True --add_disk_models_to_ui=False
   ```

2. **Client Connection**:
   ```python
   import os
   from openai import OpenAI
   base_url = 'http://<IP>:5000/v1'
   client_args = dict(base_url=base_url, api_key='<API_KEY>')
   openai_client = OpenAI(**client_args)
   
   messages = [{'role': 'user', 'content': 'Who are you?'}]
   client_kwargs = dict(model='h2oai/h2ogpt-4096-llama2-70b-chat', max_tokens=200, stream=False, messages=messages)
   client = openai_client.chat.completions
   
   responses = client.create(**client_kwargs)
   text = responses.choices[0].message.content
   print(text)
   ```

3. **API Key Management**:
   - If `--enforce_h2ogpt_api_key=True`, client must provide valid API key
   - Environment variable `H2OGPT_OPENAI_API_KEY` can be used to set the key
   - Default port on MacOS is 5001 due to AirPlay using ports 5000 and 7000

Sources: `docs/README_InferenceServers.md:221-261`, `tests/test_inference_servers.py:421-514`

## Docker Deployment Issues

### Common Docker Problems

1. **vLLM Driver Requirements**: For vLLM Docker containers, ensure proper CUDA driver version:
   ```bash
   nvidia-smi # Verify driver version supports CUDA 12.1+
   ```

2. **Docker Container Communication**:
   - For h2oGPT + vLLM, ensure network settings allow communication:
   ```bash
   --network host # Use host network mode for simplest setup
   ```

3. **GPU Visibility Issues**:
   - Use `--gpus all` or specify devices with `--gpus '"device=0,1"'`
   - For multi-GPU models, use tensor parallelism with `--tensor-parallel-size=2`

4. **Disk Space Problems**:
   - If root partition (`/`) is too small, move Docker data directory:
   ```json
   {
       "runtimes": {
           "nvidia": {
               "args": [],
               "path": "nvidia-container-runtime"
           }
       },
       "data-root": "/ephemeral/docker-data"
   }
   ```
   Then run:
   ```bash
   docker image prune -a
   sudo systemctl restart docker
   ```

Sources: `docs/README_DOCKER.md`, `docs/setup_docker_linux.sh:49-63`

### Docker Image Issues

1. **Building Custom Images**:
   - For Metal M1/M2 support of llama.cpp GGUF files, change `CMAKE_ARGS` in docker build script:
   ```bash
   export CMAKE_ARGS="-DLLAMA_METAL=on"
   ```
   - Remove `GGML_CUDA=1` for Metal compatibility

2. **Running Images**:
   - Mount necessary volumes for persistent data and model caching:
   ```bash
   -v "${HOME}"/.cache/huggingface/hub/:/workspace/.cache/huggingface/hub
   -v "${HOME}"/save:/workspace/save
   -v "${HOME}"/user_path:/workspace/user_path
   ```

3. **Network and Permission Issues**:
   - Set proper user permissions to avoid file access issues:
   ```bash
   -v /etc/passwd:/etc/passwd:ro
   -v /etc/group:/etc/group:ro
   -u `id -u`:`id -g`
   ```

Sources: `docs/README_DOCKER.md:65-145`

## Open Web UI Integration

### Open Web UI Configuration

When using Open Web UI with h2oGPT backend:

1. **h2oGPT Server Setup**:
   ```bash
   python generate.py --save_dir=savegpt3internal --base_model=meta-llama/Meta-Llama-3-8B-Instruct --score_model=None --top_k_docs=-1 --add_disk_models_to_ui=False --enable_tts=True --enable_stt=True --enable_image=True --visible_image_models=['sdxl_turbo'] --pre_load_embedding_model=True --openai_server=True
   ```

2. **Open Web UI Docker Setup**:
   ```bash
   docker run -d -p 3000:8080 -e WEBUI_NAME='h2oGPT' \
   -e DEFAULT_MODELS=meta-llama/Meta-Llama-3-8B-Instruct \
   -e OPENAI_API_BASE_URL=http://0.0.0.0:5000/v1 \
   -e OPENAI_API_KEY=$api_key \
   -e ENABLE_IMAGE_GENERATION=True \
   -e IMAGE_GENERATION_ENGINE='openai' \
   -e IMAGES_OPENAI_API_BASE_URL=http://0.0.0.0:5000/v1 \
   -e IMAGE_GENERATION_MODEL='sdxl_turbo' \
   -e IMAGES_OPENAI_API_KEY=$api_key \
   -e AUDIO_STT_ENGINE='openai' \
   -e AUDIO_STT_OPENAI_API_BASE_URL=http://0.0.0.0:5000/v1 \
   -e AUDIO_STT_OPENAI_API_KEY=$api_key \
   -e AUDIO_TTS_ENGINE='openai' \
   -e AUDIO_TTS_OPENAI_API_BASE_URL=http://0.0.0.0:5000/v1 \
   -e AUDIO_TTS_OPENAI_API_KEY=$api_key \
   -e AUDIO_TTS_OPENAI_API_VOICE='SLT (female)' \
   -e AUDIO_TTS_OPENAI_API_MODEL='microsoft/speecht5_tts' \
   --network host -v open-webui:/app/backend/data --name open-webui --restart always ghcr.io/open-webui/open-webui:main
   ```

3. **Issues with Open Web UI**:
   - Chat history is not used if any document is in chat history
   - Hyperparameters must be changed through settings → general → advanced parameters
   - `max_tokens` needs to be set to reasonable value for the model (less than 4096 for many models)
   - No per-model settings available

Sources: `docs/FAQ.md:30-176`

## Command-Line Troubleshooting Tips

### GPU Memory Troubleshooting

1. **NVIDIA-SMI**: Check GPU utilization and memory usage:
   ```bash
   nvidia-smi
   ```

2. **Reduce GPU Memory Usage**:
   - Use quantized models (4-bit or 8-bit)
   - For LLama.cpp, control offloaded layers: `--llamacpp_dict="{'n_gpu_layers':20}"`
   - Set `--max_seq_len=2048` or lower to reduce context size
   - For vLLM, adjust `--max-num-batched-tokens`

3. **Multi-GPU Setup**:
   - Use `CUDA_VISIBLE_DEVICES=0,1` to select specific GPUs
   - For LLaMa.cpp models use `CUDA_VISIBLE_DEVICES=0` as they can't choose specific GPUs otherwise
   - For tensor parallelism, specify `--tensor-parallel-size=2`

Sources: `docs/README_LINUX.md:134-140`, `docs/README_GPU.md:103-166`

### Specific Model Debugging

1. **T5 Conditional Models**:
   ```bash
   python generate.py --base_model=CohereForAI/aya-101 --load_4bit=True --add_disk_models_to_ui=False --force_seq2seq_type=True
   ```
   or
   ```bash
   python generate.py --base_model=CohereForAI/aya-101 --load_4bit=True --add_disk_models_to_ui=False --force_t5_type=True
   ```

2. **GPT4All Not Producing Output**:
   - Known issue with some GPT4All models
   - Try different model or use alternate models like LLama.cpp GGUF

3. **Low Memory Systems**:
   - For LLama.cpp on low memory systems:
   ```bash
   python generate.py --base_model=llama --model_path_llama=llama-2-7b-chat.Q6_K.gguf --llamacpp_dict="{'use_mlock':False,'n_batch':256}" --max_seq_len=512
   ```

Sources: `docs/FAQ.md:298-301`, `docs/README_CPU.md:41-42`, `docs/README_CPU.md:23-27`

## Platform-Specific Troubleshooting

### Linux Environment Issues

For dealing with environment and subprocess issues in Linux:

1. **Conda Environment Conflicts**:
   - Ensure you activate the correct environment: `conda activate h2ogpt`
   - Avoid path conflicts: `echo 'export path=$path;c:\MinGW\msys\1.0\bin\'`

2. **Subprocess Control**:
   - When running Docker containers, make sure the user permissions match:
   ```bash
   -v /etc/passwd:/etc/passwd:ro
   -v /etc/group:/etc/group:ro
   -u `id -u`:`id -g`
   ```

3. **For Mermaid Diagram Rendering Issues**:
   - Check Chrome headless shell availability:
   ```python
   def find_chrome_path():
       home_dir = os.path.expanduser("~")
       cache_dir = os.path.join(home_dir, ".cache", "puppeteer")
       try:
           cmd = f"find {shlex.quote(cache_dir)} -name chrome-headless-shell -type f | sort -V | tail -n 1"
           result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
           chrome_path = result.stdout.strip()
           return chrome_path
       except subprocess.CalledProcessError as e:
           print(f"Error finding Chrome: {e}")
           return None
   ```
   - Use no-sandbox mode if facing permission issues:
   ```python
   with open(config_file, 'wt') as f:
       f.write('{"args": ["--no-sandbox"]}')
   ```

Sources: `openai_server/agent_tools/mermaid_renderer.py:12-104`, `docs/README_LINUX.md`

### Windows Environment Issues

For Windows-specific environment troubleshooting:

1. **Setting Environment Variables**:
   - Use `set` instead of `export` for command line variables
   - For Python code, set before `main_h2ogpt()` is called: `os.environ['name'] = 'value'`

2. **Controlling Resources**:
   - Set thread count for LLaMa: `os.environ['OMP_NUM_THREADS'] = '10'`
   - Control GPU devices: `os.environ['CUDA_VISIBLE_DEVICES'] = '0'`
   - Change Gradio IP for LAN access: `os.environ['h2ogpt_server_name'] = '192.168.1.172'`

3. **Firewall Issues**:
   - Allow access through Windows Defender firewall if using `h2ogpt_server_name`

Sources: `docs/README_WINDOWS.md:97-108`

### macOS Metal Acceleration

For macOS Metal acceleration issues:

1. **Verifying Metal Support**:
   ```python
   import torch
   if torch.backends.mps.is_available():
       mps_device = torch.device("mps")
       x = torch.ones(1, device=mps_device)
       print(x)
   else:
       print("MPS device not found.")
   ```

2. **LLama.cpp Metal Support**:
   - Ensure llama-cpp-python is compiled with Metal support:
   ```bash
   export CMAKE_ARGS="-DLLAMA_METAL=on"
   export FORCE_CMAKE=1
   pip install -r reqs_optional/requirements_optional_llamacpp_gpt4all.txt -c reqs_optional/reqs_constraints.txt --no-cache-dir
   ```

3. **BFloat16 Support**:
   - Only available on macOS Sonoma (14.0) or newer
   - Update torch to fix compatibility issues:
   ```bash
   pip install -U torch==2.3.1
   pip install -U torchvision==0.18.1
   ```

Sources: `docs/README_MACOS.md:92-132`

## Advanced Troubleshooting Techniques

### Debugging System Deployment

When deploying h2oGPT at scale (like gpt.h2o.ai), advanced troubleshooting includes:

1. **Process Management**:
   ```bash
   pkill -f "$SAVE_DIR" --signal 15
   pkill -f "$SAVE_DIR" --signal 9
   ```

2. **Inference Server Configuration**:
   - For 8*A100 80GB with 4 GPUs for LLaMa2-70B:
   ```bash
   docker run -d \
       --runtime=nvidia \
       --gpus '"device=0,1,2,3"' \
       --shm-size=10.24gb \
       -p 5000:5000 \
       -e NCCL_IGNORE_DISABLED_P2P=1 \
       -e HUGGING_FACE_HUB_TOKEN=$HUGGING_FACE_HUB_TOKEN \
       --network host \
       vllm/vllm-openai:latest \
           --port=5000 \
           --host=0.0.0.0 \
           --model=h2oai/h2ogpt-4096-llama2-70b-chat \
           --tokenizer=hf-internal-testing/llama-tokenizer \
           --tensor-parallel-size=4 \
           --seed 1234 \
           --trust-remote-code \
           --max-num-batched-tokens 8192 \
           --download-dir=/workspace/.cache/huggingface/hub
   ```

3. **Ngrok Setup** for external access:
   ```bash
   ngrok http --domain=gpt.h2o.ai $GRADIO_SERVER_PORT
   ```

Sources: `docs/FAQ.md:408-601`

### API Authorization Issues

For API key authentication problems:

1. **Testing Invalid Keys**:
   ```python
   # First try without key
   ret1, ret2, ret3, ret4, ret5, ret6, ret7 = run_client_many(prompt_type=None)
   assert 'Invalid Access Key' in ret1['response']
   # Try with incorrect key
   ret1, ret2, ret3, ret4, ret5, ret6, ret7 = run_client_many(prompt_type=None, h2ogpt_key='foo')
   assert 'Invalid Access Key' in ret1['response']
   ```

2. **Secure Key Management**:
   - Store keys in a dedicated file like `h2ogpt_api_keys.json`
   - Use `--enforce_h2ogpt_api_key=True` for API access
   - Use `--enforce_h2ogpt_ui_key=True` for UI access

3. **Environment Variables**:
   - Set `H2OGPT_OPENAI_API_KEY` to override default key behavior
   - Be careful with file locations and access permissions

Sources: `tests/test_inference_servers.py:102-116`, `docs/FAQ.md:30-168`

## Quick Resolution Reference Table

| Issue | Symptom | Possible Solution |
|-------|---------|-------------------|
| Chrome Cache | UI loading forever | Delete Chrome cache |
| CUDA Drivers | vLLM failing with CUDA error | Ensure driver support for CUDA 12.4+ or use vllm:v0.4.2 |
| Package Conflicts | Undefined symbols in Flash Attention | Run `pip uninstall flash_attn autoawq autoawq-kernels -y && pip install flash_attn autoawq autoawq-kernels --no-cache-dir` |
| Mixtral AWQ | Repeats or no output | Use `casperhansen/mixtral-instruct-awq` model instead |
| GPTQ Loading | "CUDA extension not installed" | Recompile extensions |
| LLaMa.cpp GPU | Not using GPU | Check `n_gpu_layers` setting and CUDA setup |
| Low Memory | Model crashes or OOM errors | Reduce `max_seq_len`, use quantized models, reduce batch size |
| SSL Certificates | Connection failures to HF | Use proxy or update certificates |
| OLLama Integration | Can't change parameters | Use h2oGPT's OpenAI server instead |
| Metal Support | Not using M1/M2 acceleration | Verify MPS availability and compile with `-DLLAMA_METAL=on` |
| Inference Server Connection | Can't connect to server | Check port accessibility, network settings, API keys |

Sources: Combined from multiple files including `docs/FAQ.md`, `docs/README_LINUX.md`, `docs/README_WINDOWS.md`, `docs/README_MACOS.md`, `tests/test_inference_servers.py`