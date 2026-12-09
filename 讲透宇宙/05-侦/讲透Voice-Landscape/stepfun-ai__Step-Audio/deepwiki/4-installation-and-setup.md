<!-- source: DeepWiki mcp.deepwiki.com · repo stepfun-ai/Step-Audio · page 4 Installation and Setup · fetched 2026-12-09 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for installing and setting up the Step-Audio system. It covers system requirements, installation steps, and configuration for both standard and distributed inference. For information about using the installed system after setup, see [Usage](#5).

## System Requirements

Before installing Step-Audio, ensure your system meets the following hardware and software requirements.

### Hardware Requirements

The following table shows the minimum GPU memory requirements for running each Step-Audio component with batch size = 1:

| Model | Setting (sample frequency) | Minimum GPU Memory |
|-------|----------------------------|-------------------|
| Step-Audio-Tokenizer | 41.6Hz | 1.5GB |
| Step-Audio-Chat | 41.6Hz | 265GB |
| Step-Audio-TTS-3B | 41.6Hz | 8GB |

Additional hardware requirements:
- An NVIDIA GPU with CUDA support is required
- The system has been tested on four A800 80G GPUs
- **Recommended Configuration**: 4xA800/H800 GPUs with 80GB memory each for optimal generation quality

Sources: [README.md:97-106]()

### Software Requirements

- **Operating System**: Linux (tested)
- **Python**: >= 3.10.0 (Anaconda or Miniconda recommended)
- **PyTorch**: >= 2.3-cu121
- **CUDA Toolkit**

Sources: [README.md:110-113](), [requirements.txt:1-4]()

## Installation Process

The installation process involves several steps, including cloning the repository, setting up the environment, and downloading the models.

### Installation Workflow Diagram

```mermaid
flowchart TD
    Clone["Clone Repository<br>git clone https://github.com/stepfun-ai/Step-Audio.git"] --> CreateEnv["Create Environment<br>conda create -n stepaudio python=3.10"]
    CreateEnv --> ActivateEnv["Activate Environment<br>conda activate stepaudio"]
    ActivateEnv --> InstallDeps["Install Dependencies<br>pip install -r requirements.txt"]
    InstallDeps --> DownloadModels["Download Models<br>git lfs install<br>git clone model repositories"]
    DownloadModels --> Ready["Ready for Use"]
```

Sources: [README.md:114-126]()

### Step 1: Clone the Repository

```bash
git clone https://github.com/stepfun-ai/Step-Audio.git
```

### Step 2: Create and Activate Conda Environment

```bash
conda create -n stepaudio python=3.10
conda activate stepaudio
```

### Step 3: Install Dependencies

```bash
cd Step-Audio
pip install -r requirements.txt
```

The `requirements.txt` file includes all necessary Python packages, including:
- torch==2.3.1
- torchaudio==2.3.1
- transformers==4.48.3
- accelerate==1.3.0
- And other required libraries

Sources: [requirements.txt:1-21]()

### Step 4: Download Models

```bash
git lfs install
git clone https://huggingface.co/stepfun-ai/Step-Audio-Tokenizer
git clone https://huggingface.co/stepfun-ai/Step-Audio-Chat
git clone https://huggingface.co/stepfun-ai/Step-Audio-TTS-3B
```

After downloading, your directory structure should look like:

```
your_download_directory/
├── Step-Audio-Tokenizer/
├── Step-Audio-Chat/
├── Step-Audio-TTS-3B/
```

Sources: [README.md:122-135]()

### Docker Installation (Alternative)

Step-Audio can also be set up using Docker:

```bash
# Build Docker image
docker build . -t step-audio

# Run Docker container
docker run --rm -ti --gpus all \
    -v /your/code/path:/app -v /your/model/path:/model \
    -p 7860:7860 \
    step-audio \
    -- bash
```

For vLLM-specific Docker setup:

```bash
# Build vLLM docker
docker build -f Dockerfile-vllm -t step-audio-vllm .

# Run vLLM docker
docker run --rm -ti --gpus all \
    -v /your/code/path:/app -v /your/model/path:/model \
    -p 7860:7860 \
    -p 8000:8000 \
    step-audio-vllm \
    -- bash
```

Sources: [README.md:137-162]()

## System Components and Entry Points

After installation, you'll have access to the following system components and entry points:

### Component Architecture Diagram

```mermaid
flowchart TD
    User["User"] --> App["app.py<br>(Chat Demo)"]
    User --> TTSApp["tts_app.py<br>(TTS Demo)"]
    User --> OfflineInference["offline_inference.py<br>(End-to-end inference)"]
    User --> TTSInference["tts_inference.py<br>(TTS & Voice Cloning)"]
    User --> VLLMServer["vLLM Server<br>(Tensor Parallel Inference)"]
    
    App --> StepAudio["StepAudio Class<br>(Central orchestrator)"]
    TTSApp --> StepAudioTTS["StepAudioTTS Class"]
    OfflineInference --> StepAudio
    TTSInference --> StepAudioTTS
    VLLMServer --> StepAudioChat["Step-Audio-Chat Model<br>(130B parameters)"]
    
    StepAudio --> AudioTokenizer["Step-Audio-Tokenizer<br>(Dual-codebook framework)"]
    StepAudio --> StepAudioChat
    StepAudioTTS --> AudioTokenizer
```

Sources: [README.md:165-195]()

## vLLM Setup for Distributed Inference

For the 130B parameter Step-Audio-Chat model, it's recommended to use vLLM for tensor parallel inference. This approach is more memory-efficient and allows for distributed inference across multiple GPUs.

### vLLM Integration Diagram

```mermaid
flowchart TD
    User["User"] --> VLLMServe["vllm serve command"]
    User --> CallChat["call_vllm_chat.py"]
    
    VLLMServe --> VLLMServer["vLLM Server Process"]
    CallChat --> VLLMAPIClient["vLLM API Client"]
    VLLMAPIClient --> VLLMServer
    
    VLLMServer --> TensorParallel["Tensor Parallel Module"]
    TensorParallel --> GPU1["GPU 1"]
    TensorParallel --> GPU2["GPU 2"]
    TensorParallel --> GPUn["GPU n"]
    
    subgraph "Environment Setup"
        CustomLib["OPTIMUS_LIB_PATH<br>Custom Flash Attention Library"]
    end
    
    CustomLib --> VLLMServer
```

Sources: [README.md:197-212]()

### Installing vLLM

Currently, the official vLLM release does not support the Step 1 model. You need to use the development branch:

```bash
# Clone the development branch
git clone https://github.com/stepfun-ai/vllm.git -b add-step1-model
cd vllm
pip install -e .
```

### Setting Up Custom Flash Attention

The Step-Audio-Chat model uses a variant of the ALIBI attention mechanism that requires a custom flash attention library:

```bash
# Set the environment variable to the custom library path
export OPTIMUS_LIB_PATH=where_you_download_dir/Step-Audio-Chat/lib
```

### Running vLLM Server

```bash
# Start the vLLM server with tensor parallelism
vllm serve where_you_download_dir/Step-Audio-Chat --dtype auto -tp $tp --served-model-name step-audio-chat --trust-remote-code
```

Replace `$tp` with the number of GPUs you want to use for tensor parallelism.

### Using the vLLM Server

You can use the provided example script to interact with the vLLM server:

```bash
python call_vllm_chat.py
```

Sources: [README.md:201-212]()

## Testing the Installation

After installation, you can verify that everything is working correctly by running one of the demo scripts:

### Chat Demo

```bash
python app.py --model-path where_you_download_dir
```

This launches a Gradio web interface for the chat demo, accessible at http://localhost:7860.

### TTS Demo

```bash
python tts_app.py --model-path where_you_download_dir
```

This launches a Gradio web interface for the TTS demo, also accessible at http://localhost:7860.

### Offline Inference

For end-to-end audio/text input and audio/text output:

```bash
python offline_inference.py --model-path where_you_download_dir
```

### TTS Inference

For TTS with default speaker or voice cloning:

```bash
python tts_inference.py --model-path where_you_download_dir --output-path where_you_save_audio_dir --synthesis-type use_tts_or_clone
```

For voice cloning, you'll need to provide a speaker information dictionary with the following format:

```
{
    "speaker": "speaker id",
    "prompt_text": "content of prompt wav",
    "wav_path": "prompt wav path"
}
```

Sources: [README.md:166-183]()

This completes the installation and setup of the Step-Audio system. For information on how to use these components, see [Usage](#5).

---

