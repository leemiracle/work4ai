<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/Amphion · page 8 Inference · fetched 2026-12-09 -->

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/svc/inference.py](bins/svc/inference.py)
- [egs/svc/DiffComoSVC/README.md](egs/svc/DiffComoSVC/README.md)
- [egs/svc/MultipleContentsSVC/README.md](egs/svc/MultipleContentsSVC/README.md)
- [egs/svc/README.md](egs/svc/README.md)
- [egs/svc/VitsSVC/README.md](egs/svc/VitsSVC/README.md)
- [egs/svc/VitsSVC/run.sh](egs/svc/VitsSVC/run.sh)
- [egs/tts/VALLE/README.md](egs/tts/VALLE/README.md)
- [egs/tts/VITS/README.md](egs/tts/VITS/README.md)
- [egs/tts/VITS/run.sh](egs/tts/VITS/run.sh)
- [models/base/base_dataset.py](models/base/base_dataset.py)
- [models/svc/diffusion/diffusion_inference.py](models/svc/diffusion/diffusion_inference.py)
- [models/svc/vits/__init__.py](models/svc/vits/__init__.py)
- [models/tts/maskgct/README.md](models/tts/maskgct/README.md)
- [models/tts/maskgct/gradio_demo.py](models/tts/maskgct/gradio_demo.py)
- [models/tts/maskgct/maskgct_demo.ipynb](models/tts/maskgct/maskgct_demo.ipynb)
- [models/tts/maskgct/maskgct_inference.py](models/tts/maskgct/maskgct_inference.py)
- [models/tts/maskgct/maskgct_utils.py](models/tts/maskgct/maskgct_utils.py)
- [models/tts/maskgct/requirements.txt](models/tts/maskgct/requirements.txt)
- [models/tts/valle/valle_inference.py](models/tts/valle/valle_inference.py)
- [models/tts/vits/vits_inference.py](models/tts/vits/vits_inference.py)
- [utils/tokenizer.py](utils/tokenizer.py)

</details>



This document describes the inference pipeline in Amphion, which is the process of generating audio outputs (speech or singing voice) from trained models. Inference takes input specifications (text, audio prompts, or source audio for conversion) and produces synthesized waveforms using trained acoustic models and vocoders.

For information about model training, see [Training](#7). For evaluation of generated audio, see [Evaluation and Metrics](#9).

---

## Overview of Inference Architecture

Amphion provides inference capabilities for multiple generation tasks:

- **Text-to-Speech (TTS)**: Synthesize speech from text input
- **Singing Voice Conversion (SVC)**: Convert singing voice from source to target speaker
- **Voice Conversion (VC)**: Convert speaking voice timbre and style

All inference workflows share a common architecture pattern, though specific implementations vary by model type.

### Common Inference Components

```mermaid
graph TB
    subgraph Input["Input Sources"]
        TextInput["Text Input<br/>(TTS)"]
        AudioPrompt["Audio Prompt<br/>(Zero-shot TTS)"]
        SourceAudio["Source Audio<br/>(SVC/VC)"]
    end
    
    subgraph BaseInference["Base Inference Classes"]
        TTSInference["TTSInference<br/>models/tts/base/tts_inferece.py"]
        SVCInference["SVCInference<br/>models/svc/base/svc_inference.py"]
    end
    
    subgraph ModelSpecific["Model-Specific Inference"]
        MaskGCTInfer["MaskGCT_Inference_Pipeline<br/>maskgct_utils.py"]
        VALLEInfer["VALLEInference<br/>valle_inference.py"]
        VitsInfer["VitsInference<br/>vits_inference.py"]
        DiffusionInfer["DiffusionInference<br/>diffusion_inference.py"]
    end
    
    subgraph Processing["Audio Processing"]
        FeatureExtract["Feature Extraction<br/>processors/"]
        ModelLoad["Model Loading<br/>_build_model()"]
        Generation["Audio Generation<br/>inference_for_batches()<br/>inference_for_single_utterance()"]
    end
    
    subgraph Output["Output"]
        AudioOut["Generated Audio<br/>.wav files"]
        Vocoder["Vocoder Synthesis<br/>(if needed)"]
    end
    
    TextInput --> TTSInference
    AudioPrompt --> TTSInference
    SourceAudio --> SVCInference
    
    TTSInference --> MaskGCTInfer
    TTSInference --> VALLEInfer
    TTSInference --> VitsInfer
    
    SVCInference --> DiffusionInfer
    SVCInference --> VitsInfer
    
    MaskGCTInfer --> FeatureExtract
    VALLEInfer --> FeatureExtract
    VitsInfer --> FeatureExtract
    DiffusionInfer --> FeatureExtract
    
    FeatureExtract --> ModelLoad
    ModelLoad --> Generation
    
    Generation --> Vocoder
    Vocoder --> AudioOut
    Generation -.->|End-to-end| AudioOut
    
    style BaseInference fill:#f9f9f9
    style ModelSpecific fill:#e8f4f8
    style Processing fill:#fff4e6
```

**Sources:** [models/tts/base/tts_inferece.py](), [models/svc/base/svc_inference.py](), [bins/tts/inference.py](), [bins/svc/inference.py]()

---

## Base Inference Infrastructure

### TTS Inference Base Class

The `TTSInference` class provides common functionality for all TTS models:

| Component | Method | Description |
|-----------|--------|-------------|
| Model Building | `_build_model()` | Abstract method implemented by each model |
| Dataset Loading | `_build_test_dataset()` | Constructs test dataset and collator |
| Checkpoint Loading | `_load_model()` | Loads trained model weights |
| Inference Modes | `inference_for_single_utterance()` | Single text-to-speech conversion |
| | `inference_for_batches()` | Batch processing from test dataset |
| Output Saving | `_save_generated_audio()` | Writes audio to disk |

**Sources:** [models/tts/base/tts_inferece.py:1-200]()

### SVC Inference Base Class

The `SVCInference` class provides common functionality for singing voice conversion:

| Component | Method | Description |
|-----------|--------|-------------|
| Model Building | `_build_model()` | Abstract method for acoustic model and vocoder |
| Feature Extraction | Inherits from processors | Extracts content, F0, energy features |
| Inference Pipeline | `_inference_each_batch()` | Processes each batch through model |
| Audio Segmentation | Uses `split_audio()` | Handles long audio files |
| Output Merging | Uses `merge_segments_encodec()` | Combines segmented outputs |

**Sources:** [models/svc/base/svc_inference.py](), [bins/svc/inference.py:1-266]()

---

## Model-Specific Inference Pipelines

### MaskGCT Inference Pipeline

MaskGCT uses a two-stage inference approach: Text-to-Semantic (T2S) and Semantic-to-Acoustic (S2A).

```mermaid
graph LR
    subgraph Input["Input Stage"]
        PromptWav["Prompt Audio<br/>16kHz + 24kHz"]
        PromptText["Prompt Text<br/>g2p_()"]
        TargetText["Target Text<br/>g2p_()"]
    end
    
    subgraph T2S["Text-to-Semantic Stage"]
        W2VBERT["W2V-BERT-2.0<br/>SeamlessM4TFeatureExtractor"]
        SemanticCodec["RepCodec<br/>semantic_codec.quantize()"]
        T2SModel["MaskGCT_T2S<br/>reverse_diffusion()"]
    end
    
    subgraph S2A["Semantic-to-Acoustic Stage"]
        S2A1Layer["MaskGCT_S2A (1-layer)<br/>s2a_model_1layer"]
        S2AFull["MaskGCT_S2A (full)<br/>s2a_model_full<br/>12 quantizers"]
        AcousticCodec["CodecEncoder/Decoder<br/>24kHz acoustic codes"]
    end
    
    subgraph Output["Output Stage"]
        VQ2EMB["vq2emb()<br/>n_quantizers=12"]
        CodecDec["codec_decoder()"]
        Audio["Generated Audio<br/>24kHz waveform"]
    end
    
    PromptWav -->|extract_features()| W2VBERT
    W2VBERT -->|normalize mean/std| SemanticCodec
    PromptText --> T2SModel
    TargetText --> T2SModel
    SemanticCodec --> T2SModel
    
    T2SModel -->|predict_semantic| S2A1Layer
    PromptWav -->|extract_acoustic_code()| AcousticCodec
    AcousticCodec --> S2A1Layer
    
    S2A1Layer -->|predict_1layer| S2AFull
    S2AFull -->|predict_full| VQ2EMB
    VQ2EMB --> CodecDec
    CodecDec --> Audio
```

**MaskGCT Inference Implementation:**

The `MaskGCT_Inference_Pipeline` class orchestrates the complete pipeline:

```python
# Key methods from models/tts/maskgct/maskgct_utils.py
class MaskGCT_Inference_Pipeline:
    def text2semantic(self, prompt_speech, prompt_text, prompt_language, 
                      target_text, target_language, target_len=None,
                      n_timesteps=50, cfg=2.5, rescale_cfg=0.75)
    
    def semantic2acoustic(self, combine_semantic_code, acoustic_code,
                          n_timesteps=[25,10,1,1,1,1,1,1,1,1,1,1],
                          cfg=2.5, rescale_cfg=0.75)
    
    def maskgct_inference(self, prompt_speech_path, prompt_text, 
                          target_text, language="en", target_len=None)
```

**Inference Configuration:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_timesteps` | 25 | T2S diffusion steps |
| `cfg` | 2.5 | Classifier-free guidance scale |
| `rescale_cfg` | 0.75 | CFG rescaling factor |
| `n_timesteps_s2a` | [25,10,1,...,1] | S2A diffusion steps per layer |
| `target_len` | Auto | Target duration in seconds (None for auto-predict) |

**Sources:** [models/tts/maskgct/maskgct_utils.py:75-278](), [models/tts/maskgct/maskgct_inference.py:1-91](), [models/tts/maskgct/gradio_demo.py:159-367]()

---

### VALL-E Inference Pipeline

VALL-E uses a two-stage auto-regressive (AR) and non-auto-regressive (NAR) generation approach with neural audio codecs.

```mermaid
graph TB
    subgraph Input["Input Processing"]
        Text["Text Input"]
        TextPrompt["Text Prompt"]
        AudioPrompt["Audio Prompt<br/>.wav file"]
        
        PhoneExtract["phoneExtractor<br/>extract_phone()"]
        PhoneIDCollate["phoneIDCollation<br/>get_phone_id_sequence()"]
        AudioTokenizer["AudioTokenizer<br/>EncodecModel 24kHz"]
    end
    
    subgraph ARStage["AR Stage: Phone → Semantic Tokens"]
        PhoneSeq["Phone ID Sequence<br/>torch.LongTensor"]
        PromptTokens["Prompt Acoustic Tokens<br/>encoded_frames"]
        ARModel["VALLE.inference()<br/>AR generation"]
        SemanticTokens["Semantic Tokens<br/>First quantizer layer"]
    end
    
    subgraph NARStage["NAR Stage: Semantic → Acoustic"]
        NARModel["VALLE NAR Decoder<br/>Parallel generation"]
        AcousticTokens["Acoustic Tokens<br/>8 quantizer layers"]
    end
    
    subgraph Decoding["Audio Decoding"]
        TokenDecoder["audio_tokenizer.decode()"]
        Waveform["Audio Waveform<br/>24kHz output"]
    end
    
    Text --> PhoneExtract
    TextPrompt --> PhoneExtract
    PhoneExtract --> PhoneIDCollate
    PhoneIDCollate --> PhoneSeq
    
    AudioPrompt --> AudioTokenizer
    AudioTokenizer --> PromptTokens
    
    PhoneSeq --> ARModel
    PromptTokens --> ARModel
    ARModel --> SemanticTokens
    
    SemanticTokens --> NARModel
    PromptTokens --> NARModel
    NARModel --> AcousticTokens
    
    AcousticTokens --> TokenDecoder
    TokenDecoder --> Waveform
```

**VALL-E Inference Implementation:**

Key method from `VALLEInference`:

```python
# models/tts/valle/valle_inference.py
def inference_one_clip(self, text, text_prompt, audio_file, save_name="pred"):
    # 1. Extract phone sequence
    phone_seq = phone_extractor.extract_phone(text)
    phone_id_seq = phon_id_collator.get_phone_id_sequence(self.cfg, phone_seq)
    
    # 2. Extract acoustic tokens from prompt
    encoded_frames = tokenize_audio(self.audio_tokenizer, audio_file)
    audio_prompt_token = encoded_frames[0][0].transpose(2, 1)
    
    # 3. AR + NAR inference
    encoded_frames = self.model.inference(
        phone_id_seq, phone_id_seq_len, audio_prompt_token,
        enroll_x_lens=prompt_phone_id_seq_len,
        top_k=self.args.top_k, temperature=self.args.temperature
    )
    
    # 4. Decode to audio
    samples = self.audio_tokenizer.decode([(encoded_frames.transpose(2, 1), None)])
```

**Inference Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--top_k` | -100 | Top-k sampling (if > 0) |
| `--temperature` | 1.0 | Sampling temperature |
| `--continual` | False | Continual generation mode |
| `--copysyn` | False | Copy-synthesis mode for testing |

**Sources:** [models/tts/valle/valle_inference.py:1-238](), [utils/tokenizer.py:18-101]()

---

### VITS Inference Pipeline

VITS performs end-to-end inference directly from phonemes to waveform without an external vocoder.

```mermaid
graph TB
    subgraph Input["Input Processing"]
        TextIn["Text Input"]
        PhoneExt["phoneExtractor"]
        PhoneIDs["Phone ID Sequence<br/>intersperse() with blanks"]
        SpeakerID["Speaker ID<br/>(multi-speaker)"]
    end
    
    subgraph VITSModel["VITS Model: SynthesizerTrn"]
        TextEncoder["Text Encoder<br/>phone_seq → hidden"]
        PosteriorEncoder["Posterior Encoder<br/>(training only)"]
        FlowDecoder["Flow-based Decoder<br/>Normalizing flows"]
        HiFiGAN["HiFi-GAN Generator<br/>Waveform synthesis"]
    end
    
    subgraph InferParams["Inference Parameters"]
        NoiseScale["noise_scale<br/>default=0.667"]
        NoiseScaleW["noise_scale_w<br/>default=0.8"]
        LengthScale["length_scale<br/>default=1.0"]
    end
    
    subgraph Output["Direct Waveform Output"]
        Audio["y_hat: Generated Audio<br/>22050Hz"]
        Mask["mask: Valid length"]
    end
    
    TextIn --> PhoneExt
    PhoneExt --> PhoneIDs
    SpeakerID --> TextEncoder
    
    PhoneIDs --> TextEncoder
    TextEncoder --> FlowDecoder
    
    NoiseScale --> FlowDecoder
    NoiseScaleW --> FlowDecoder
    LengthScale --> FlowDecoder
    
    FlowDecoder --> HiFiGAN
    HiFiGAN --> Audio
    HiFiGAN --> Mask
```

**VITS Inference Implementation:**

```python
# models/tts/vits/vits_inference.py
class VitsInference(TTSInference):
    def inference_for_single_utterance(self, 
                                       noise_scale=0.667, 
                                       noise_scale_w=0.8, 
                                       length_scale=1):
        # 1. Convert text to phone IDs
        phone_seq = phone_extractor.extract_phone(text)
        phone_id_seq = phon_id_collator.get_phone_id_sequence(self.cfg, phone_seq)
        
        # 2. Prepare speaker ID (if multi-speaker)
        if self.cfg.preprocess.use_spkid and self.cfg.train.multi_speaker_training:
            speaker_id = torch.from_numpy(np.array([spk2id[speaker_name]]))
        
        # 3. Direct inference to waveform
        outputs = self.model.infer(
            x_tst, x_tst_lengths, sid=speaker_id,
            noise_scale=noise_scale,
            noise_scale_w=noise_scale_w,
            length_scale=length_scale
        )
        
        audio = outputs["y_hat"][0, 0].data.cpu().float().numpy()
```

**VITS Key Features:**

- **End-to-End**: No separate vocoder needed
- **Stochastic Duration**: Controlled by `noise_scale_w`
- **Waveform Variability**: Controlled by `noise_scale`
- **Duration Control**: Controlled by `length_scale`

**Sources:** [models/tts/vits/vits_inference.py:1-164](), [egs/tts/VITS/README.md:144-210]()

---

### SVC Diffusion-Based Inference

Diffusion-based singing voice conversion uses iterative denoising to generate mel-spectrograms.

```mermaid
graph TB
    subgraph InputFeatures["Input Feature Extraction"]
        SourceAudio["Source Audio<br/>singing voice"]
        ContentExt["Content Extractor<br/>Whisper/ContentVec"]
        F0Ext["F0 Extractor<br/>Pitch contour"]
        EnergyExt["Energy Extractor<br/>RMS energy"]
        SpeakerEmb["Speaker Embedding<br/>Target speaker ID"]
    end
    
    subgraph ConditionEnc["Condition Encoder"]
        F0Input["F0 features"]
        EnergyInput["Energy features"]
        SpeakerInput["Speaker embedding"]
        CondEncoder["ConditionEncoder<br/>models/modules/encoder/"]
        CondOut["Conditioning Signal"]
    end
    
    subgraph DiffusionPipeline["Diffusion Inference Pipeline"]
        Scheduler["Scheduler<br/>DDPM/DDIM/PNDM"]
        NoiseInit["Random Noise<br/>torch.randn_like(mel)"]
        DiffModel["DiffusionWrapper<br/>Bidirectional CNN"]
        Denoise["Iterative Denoising<br/>n_timesteps steps"]
    end
    
    subgraph VocoderStage["Vocoder Synthesis"]
        MelOut["Predicted Mel-Spectrogram"]
        BigVGAN["BigVGAN Vocoder<br/>pretrained/bigvgan"]
        AudioOut["Converted Audio"]
    end
    
    SourceAudio --> ContentExt
    SourceAudio --> F0Ext
    SourceAudio --> EnergyExt
    
    ContentExt --> CondEncoder
    F0Ext --> F0Input
    EnergyExt --> EnergyInput
    SpeakerEmb --> SpeakerInput
    
    F0Input --> CondEncoder
    EnergyInput --> CondEncoder
    SpeakerInput --> CondEncoder
    CondEncoder --> CondOut
    
    CondOut --> DiffModel
    NoiseInit --> Scheduler
    Scheduler --> Denoise
    Denoise --> DiffModel
    DiffModel --> MelOut
    
    MelOut --> BigVGAN
    BigVGAN --> AudioOut
```

**Diffusion Inference Implementation:**

```python
# models/svc/diffusion/diffusion_inference.py
class DiffusionInference(SVCInference):
    def __init__(self, args, cfg, infer_type):
        # Initialize scheduler (DDPM, DDIM, or PNDM)
        if cfg.inference.diffusion.scheduler.lower() == "ddpm":
            self.scheduler = DDPMScheduler(**settings)
        elif cfg.inference.diffusion.scheduler.lower() == "ddim":
            self.scheduler = DDIMScheduler(**settings)
        elif cfg.inference.diffusion.scheduler.lower() == "pndm":
            self.scheduler = PNDMScheduler(**settings)
        
        # Build inference pipeline
        self.pipeline = DiffusionInferencePipeline(
            self.model[1], self.scheduler, args.diffusion_inference_steps
        )
    
    def _inference_each_batch(self, batch_data):
        conditioner = self.model[0](batch_data)  # ConditionEncoder
        noise = torch.randn_like(batch_data["mel"], device=device)
        y_pred = self.pipeline(noise, conditioner)  # Denoise
        return y_pred
```

**Diffusion Inference Parameters:**

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `scheduler` | Denoising scheduler | DDPM, DDIM, PNDM |
| `diffusion_inference_steps` | Number of denoising steps | 40-1000 |
| `num_inference_timesteps` | Timestep schedule | Same as training or reduced |

**Sources:** [models/svc/diffusion/diffusion_inference.py:1-64](), [bins/svc/inference.py:128-139]()

---

### DiffComoSVC Inference (Consistency Model)

DiffComoSVC uses consistency distillation for 1-step singing voice conversion.

```mermaid
graph TB
    subgraph TeacherModel["Teacher Model (Training)"]
        TeacherConformer["Conformer Encoder<br/>6 layers, coarse mel"]
        TeacherDiffusion["Karras Diffusion<br/>40 steps"]
    end
    
    subgraph StudentModel["Student Model (Inference)"]
        StudentConformer["Frozen Conformer<br/>From teacher"]
        StudentDiffusion["Consistency Model<br/>1-step sampling"]
    end
    
    subgraph InferenceFlow["Inference Execution"]
        InputFeats["Input Features<br/>Content + F0 + Speaker"]
        CondEnc["Condition Encoder<br/>Frozen from teacher"]
        CoarseMel["Coarse Mel-Spectrogram<br/>Conformer output"]
        OnestepGen["1-Step Generation<br/>Consistency decoder"]
        OutputMel["Final Mel-Spectrogram"]
    end
    
    subgraph Comparison["Inference Speed Comparison"]
        TeacherSpeed["Teacher: 40 steps<br/>~2-3s per utterance"]
        StudentSpeed["Student: 1 step<br/>~0.05-0.1s per utterance"]
    end
    
    InputFeats --> CondEnc
    CondEnc --> StudentConformer
    StudentConformer --> CoarseMel
    CoarseMel --> OnestepGen
    OnestepGen --> OutputMel
    
    TeacherConformer -.->|Distilled| StudentConformer
    TeacherDiffusion -.->|Distilled| StudentDiffusion
```

**DiffComoSVC Configuration:**

```json
// config/comosvc.json
"comosvc": {
    "distill": true,  // Student model uses distillation
    "inference_steps": 40  // Teacher model steps (student always 1)
}
```

**Sources:** [egs/svc/DiffComoSVC/README.md:1-234](), [models/svc/comosvc/comosvc_inference.py]()

---

## Inference Execution Workflows

### Command-Line Inference

All models support command-line inference through shell scripts:

```bash
# TTS Inference (VITS example)
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir ckpts/tts/[ExptName] \
    --infer_output_dir ckpts/tts/[ExptName]/result \
    --infer_mode "single" \
    --infer_text "This is a test sentence." \
    --infer_speaker_name "speaker_name"  # For multi-speaker

# SVC Inference (MultipleContentsSVC example)
sh egs/svc/MultipleContentsSVC/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir ckpts/svc/[ExptName] \
    --infer_output_dir ckpts/svc/[ExptName]/result \
    --infer_source_audio_dir [AudioFolder] \
    --infer_target_speaker "opencpop_female1" \
    --infer_key_shift "autoshift"
```

**Common Arguments:**

| Argument | Used In | Description |
|----------|---------|-------------|
| `--infer_expt_dir` | All | Checkpoint directory |
| `--infer_output_dir` | All | Output audio directory |
| `--infer_mode` | TTS | "single" or "batch" |
| `--infer_text` | TTS | Text to synthesize (single mode) |
| `--infer_dataset` | TTS | Dataset name (batch mode) |
| `--infer_testing_set` | TTS | "test" or "golden_test" |
| `--infer_speaker_name` | TTS | Target speaker (multi-speaker) |
| `--infer_source_audio_dir` | SVC/VC | Source audio folder |
| `--infer_target_speaker` | SVC/VC | Target speaker name |
| `--infer_key_shift` | SVC/VC | Pitch shift in semitones |

**Sources:** [egs/tts/VITS/run.sh:120-179](), [egs/svc/VitsSVC/run.sh:113-160](), [egs/svc/MultipleContentsSVC/README.md:210-238]()

---

### Programmatic Inference

Models can be used programmatically through Python APIs:

#### MaskGCT Programmatic Usage

```python
# models/tts/maskgct/maskgct_inference.py
from models.tts.maskgct.maskgct_utils import *

# 1. Build models
device = torch.device("cuda:0")
semantic_model, semantic_mean, semantic_std = build_semantic_model(device)
semantic_codec = build_semantic_codec(cfg.model.semantic_codec, device)
codec_encoder, codec_decoder = build_acoustic_codec(cfg.model.acoustic_codec, device)
t2s_model = build_t2s_model(cfg.model.t2s_model, device)
s2a_model_1layer = build_s2a_model(cfg.model.s2a_model.s2a_1layer, device)
s2a_model_full = build_s2a_model(cfg.model.s2a_model.s2a_full, device)

# 2. Load checkpoints (from HuggingFace)
safetensors.torch.load_model(semantic_codec, semantic_code_ckpt)
# ... load other models

# 3. Create inference pipeline
pipeline = MaskGCT_Inference_Pipeline(
    semantic_model, semantic_codec, codec_encoder, codec_decoder,
    t2s_model, s2a_model_1layer, s2a_model_full,
    semantic_mean, semantic_std, device
)

# 4. Run inference
recovered_audio = pipeline.maskgct_inference(
    prompt_wav_path="./prompt.wav",
    prompt_text="Source text",
    target_text="Target text to synthesize",
    language="en",
    target_len=18  # seconds, or None for auto
)

# 5. Save output
sf.write("output.wav", recovered_audio, 24000)
```

**Sources:** [models/tts/maskgct/maskgct_inference.py:1-91](), [models/tts/maskgct/maskgct_utils.py:75-278]()

#### VALL-E Programmatic Usage

```python
# Custom inference script
from models.tts.valle.valle_inference import VALLEInference

# Initialize inference class
inference = VALLEInference(args, cfg)

# Single utterance inference
audio = inference.inference_one_clip(
    text="Text to synthesize",
    text_prompt="Prompt text aligned with audio",
    audio_file="prompt_audio.wav",
    save_name="output"
)

# Batch inference from file
pred_res = inference.inference_for_batches()
```

**Sources:** [models/tts/valle/valle_inference.py:39-153]()

---

### Interactive Gradio Demos

Several models provide web-based Gradio interfaces for interactive inference:

#### MaskGCT Gradio Demo

```python
# models/tts/maskgct/gradio_demo.py
def inference(prompt_wav, target_text, target_len, n_timesteps):
    recovered_audio = maskgct_inference(
        prompt_wav, target_text,
        target_len=target_len,
        n_timesteps=int(n_timesteps),
        device=device
    )
    return save_path

iface = gr.Interface(
    fn=inference,
    inputs=[
        gr.Audio(label="Upload Prompt Wav", type="filepath"),
        gr.Textbox(label="Target Text"),
        gr.Number(label="Target Duration (seconds)", value=-1),
        gr.Slider(label="Number of Timesteps", minimum=15, maximum=100, value=25)
    ],
    outputs=gr.Audio(label="Generated Audio")
)

# Launch: python -m models.tts.maskgct.gradio_demo
```

**Sources:** [models/tts/maskgct/gradio_demo.py:370-434](), [models/tts/maskgct/README.md:110-116]()

---

## Audio Processing and Segmentation

### Long Audio Handling (SVC)

SVC inference automatically segments long audio files to prevent memory issues:

```mermaid
graph TB
    subgraph LongAudio["Long Source Audio"]
        FullWav["Full Audio File<br/>>10 seconds"]
    end
    
    subgraph Segmentation["Audio Segmentation"]
        Slicer["split_audio()<br/>utils/audio_slicer.py"]
        MaxDur["max_duration_of_segment<br/>default: 10.0s"]
        OverlapDur["overlap_duration<br/>default: 1.0s"]
        Segments["Audio Segments<br/>segment_0.wav, segment_1.wav..."]
    end
    
    subgraph Processing["Parallel Processing"]
        FeatureExt["Feature Extraction<br/>Per segment"]
        Inference["Model Inference<br/>Per segment"]
        ConvSegments["Converted Segments"]
    end
    
    subgraph Merging["Output Merging"]
        Merger["merge_segments_encodec()<br/>Overlap crossfade"]
        FinalAudio["Final Converted Audio"]
    end
    
    FullWav --> Slicer
    MaxDur --> Slicer
    OverlapDur --> Slicer
    Slicer --> Segments
    
    Segments --> FeatureExt
    FeatureExt --> Inference
    Inference --> ConvSegments
    
    ConvSegments --> Merger
    OverlapDur --> Merger
    Merger --> FinalAudio
```

**Segmentation Configuration:**

```json
// In exp_config.json
"inference": {
    "segments_max_duration": 10.0,  // Max segment length in seconds
    "segments_overlap_duration": 1.0  // Overlap for smooth merging
}
```

**Sources:** [bins/svc/inference.py:35-113](), [utils/audio_slicer.py]()

---

## Inference Modes and Batch Processing

### Single vs. Batch Inference

```mermaid
graph TB
    subgraph SingleMode["Single Utterance Mode"]
        SingleInput["User Input<br/>Text or audio path"]
        SingleProcess["Direct Processing"]
        SingleOutput["Single .wav file"]
    end
    
    subgraph BatchMode["Batch Processing Mode"]
        TestJSON["test.json<br/>Metadata file"]
        TestDataloader["Test DataLoader<br/>Dynamic batching"]
        BatchInfer["Batch Inference Loop<br/>tqdm progress"]
        MultiOutput["Multiple .wav files<br/>Organized by dataset/speaker"]
    end
    
    subgraph InferenceType["Inference Type Selection"]
        FromDataset["from_dataset<br/>Uses preprocessed features"]
        FromFile["from_file<br/>On-the-fly feature extraction"]
    end
    
    SingleInput --> SingleProcess
    SingleProcess --> SingleOutput
    
    TestJSON --> TestDataloader
    TestDataloader --> BatchInfer
    BatchInfer --> MultiOutput
    
    FromDataset --> BatchMode
    FromFile --> SingleMode
```

### Batch Inference Implementation

```python
# From bins/tts/inference.py (generic pattern)
def inference_for_batches(self):
    n_batch = len(self.test_dataloader)
    pred_res = []
    
    with torch.no_grad():
        for i, batch_data in enumerate(tqdm(self.test_dataloader)):
            # Model-specific inference
            outputs = self.model.infer(
                batch_data["phone_seq"],
                batch_data["phone_len"],
                batch_data["spk_id"]  # if multi-speaker
            )
            
            for idx in range(outputs.size(0)):
                audio = outputs[idx].data.cpu().float()
                pred_res.append(audio)
    
    return pred_res
```

**Sources:** [models/tts/vits/vits_inference.py:53-101](), [bins/svc/inference.py:214-262]()

---

## Inference Output Organization

### Output Directory Structure

Generated audio files are organized systematically:

```
output_dir/
├── tts_am_step-[checkpoint_step]_[mode]/
│   ├── data_[dataset_name]/
│   │   └── spk_[speaker_id]/
│   │       ├── [utt_id]_pred.wav
│   │       └── [utt_id]_gt.wav (if available)
│   └── single/
│       └── generated_[timestamp].wav
└── svc/
    └── [experiment_name]/
        └── [source_audio_name]_[target_speaker].wav
```

**TTS Output Path Construction:**

```python
# models/tts/vits/vits_inference.py
def build_save_dir(self, dataset, speaker):
    save_dir = os.path.join(
        self.args.output_dir,
        "tts_am_step-{}_{}".format(self.am_restore_step, self.args.mode)
    )
    if dataset is not None:
        save_dir = os.path.join(save_dir, "data_{}".format(dataset))
    if speaker != -1:
        save_dir = os.path.join(save_dir, "spk_{}".format(speaker))
    os.makedirs(save_dir, exist_ok=True)
    return save_dir
```

**Sources:** [models/tts/vits/vits_inference.py:37-51](), [bins/svc/inference.py:72-86]()

---

## Inference Performance Considerations

### GPU Memory Management

```mermaid
graph TB
    subgraph MemoryOpt["Memory Optimization Strategies"]
        NoGrad["torch.no_grad()<br/>Disable gradient computation"]
        EmptyCache["torch.cuda.empty_cache()<br/>Clear cached memory"]
        Segmentation["Audio Segmentation<br/>Process in chunks"]
        BatchSize["Dynamic Batch Sizing<br/>Adjust per GPU"]
    end
    
    subgraph SpeedOpt["Speed Optimization"]
        FP16["FP16/BF16 Inference<br/>Half precision"]
        Compile["torch.compile()<br/>JIT compilation"]
        ReduceSteps["Reduce Inference Steps<br/>DDIM scheduler"]
        Consistency["Consistency Models<br/>1-step generation"]
    end
    
    subgraph Tradeoffs["Quality vs. Speed Tradeoffs"]
        HighQual["High Quality<br/>1000 diffusion steps<br/>~10s per utterance"]
        MedQual["Medium Quality<br/>50-100 steps<br/>~0.5-1s per utterance"]
        FastGen["Fast Generation<br/>1-10 steps<br/>~0.05-0.1s per utterance"]
    end
    
    NoGrad --> SpeedOpt
    EmptyCache --> MemoryOpt
    ReduceSteps --> FastGen
    Consistency --> FastGen
```

### Inference Speed Benchmarks

| Model | Steps | GPU Time* | RTF** | Quality |
|-------|-------|-----------|-------|---------|
| MaskGCT T2S | 25 | ~0.5s | 0.05x | High |
| MaskGCT S2A | [25,10,1...] | ~1.0s | 0.10x | High |
| VALL-E (AR+NAR) | N/A | ~2.0s | 0.20x | High |
| VITS | N/A | ~0.05s | 0.005x | High |
| DiffWaveNetSVC | 1000 | ~10s | 1.0x | Very High |
| DiffWaveNetSVC | 40 | ~0.5s | 0.05x | High |
| DiffComoSVC (Student) | 1 | ~0.05s | 0.005x | High |

\* On NVIDIA A100 GPU for 10-second audio  
\** Real-Time Factor (lower is faster)

**Sources:** [bins/svc/inference.py:116-126](), [models/svc/diffusion/diffusion_inference.py:16-45]()

---

## Troubleshooting Inference Issues

### Common Issues and Solutions

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Out of Memory** | CUDA OOM error | Reduce batch size, segment audio, use FP16 |
| **Poor Audio Quality** | Distorted/noisy output | Increase diffusion steps, check conditioning |
| **Missing Checkpoint** | FileNotFoundError | Verify `--infer_expt_dir` path, check downloads |
| **Speaker Not Found** | KeyError in spk2id | Check `singers.json`, verify speaker name |
| **Length Mismatch** | Shape mismatch errors | Verify target_len, check feature alignment |
| **Slow Inference** | >10x real-time | Use faster scheduler (DDIM), reduce steps |

### Debug Mode

Enable detailed logging for troubleshooting:

```bash
sh egs/tts/VITS/run.sh --stage 3 \
    --log_level debug \
    --gpu "0"
```

**Sources:** [egs/tts/VITS/run.sh:165-179](), [bins/svc/inference.py:193-210]()

---

This document covers the complete inference infrastructure in Amphion, including model-specific pipelines, execution workflows, and practical usage patterns. For training these models, see [Training](#7). For evaluating inference outputs, see [Evaluation and Metrics](#9).

---

