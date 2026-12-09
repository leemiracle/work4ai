<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/Amphion · page 7 Training · fetched 2026-12-09 -->

# Training and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/valle.json](config/valle.json)
- [egs/tts/VALLE/README.md](egs/tts/VALLE/README.md)
- [egs/tts/VALLE/exp_config.json](egs/tts/VALLE/exp_config.json)
- [egs/tts/VITS/README.md](egs/tts/VITS/README.md)
- [egs/tts/VITS/run.sh](egs/tts/VITS/run.sh)
- [models/base/base_dataset.py](models/base/base_dataset.py)
- [models/base/base_sampler.py](models/base/base_sampler.py)
- [models/tts/base/tts_trainer.py](models/tts/base/tts_trainer.py)
- [models/tts/valle/valle_dataset.py](models/tts/valle/valle_dataset.py)
- [models/tts/valle/valle_inference.py](models/tts/valle/valle_inference.py)
- [models/tts/valle/valle_trainer.py](models/tts/valle/valle_trainer.py)
- [models/tts/vits/vits_inference.py](models/tts/vits/vits_inference.py)
- [utils/tokenizer.py](utils/tokenizer.py)

</details>



This page documents the training and inference systems in Amphion, providing a comprehensive overview of how models are trained and used to generate audio outputs. These systems form the core operational components of the Amphion toolkit, enabling users to build, train, and deploy various audio generation models.

For detailed information about specific model architectures, please refer to their respective pages such as [VALL-E and VALL-E V2](#2.1), [VITS](#2.3), or [Voice Conversion Systems](#3).

## Training Architecture

Amphion implements a hierarchical training architecture that provides a consistent interface while allowing for model-specific customizations.

### Trainer Class Hierarchy

```mermaid
classDiagram
    class BaseTrainer {
        +__init__(args, cfg)
        +train_loop()
        +_train_epoch()
        +_valid_epoch()
        +_build_model()*
        +_build_dataset()*
        +_build_dataloader()
        +_build_optimizer()*
        +_build_scheduler()*
        +_train_step()*
        +_valid_step()*
    }
    
    class TTSTrainer {
        +__init__(args, cfg)
        +_build_dataset()
        +_build_criterion()
        +_build_dataloader()
        +_build_speaker_lut()
        +_build_utt2spk_dict()
    }
    
    class VALLETrainer {
        +__init__(args, cfg)
        +_build_model()
        +_build_optimizer()
        +_build_scheduler()
        +_train_step()
        +_valid_step()
        +_build_dataloader()
    }
    
    BaseTrainer <|-- TTSTrainer
    TTSTrainer <|-- VALLETrainer
```

- **BaseTrainer**: The foundational class that defines common functionality for all trainers
- **TTSTrainer**: Extends BaseTrainer with functionality specific to text-to-speech tasks
- **Model-specific Trainers**: Extend TTSTrainer with implementations for specific model architectures (VALLETrainer shown as example)

Methods marked with an asterisk (*) are abstract methods that must be implemented by subclasses.

Sources: [models/tts/base/tts_trainer.py](). [models/tts/valle/valle_trainer.py]()

## Training Pipeline

The training pipeline in Amphion follows a systematic flow from data preparation to model checkpointing.

### Pipeline Overview

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.sh"
    participant Trainer as "BaseTrainer"
    participant Model
    participant Dataset
    participant Optimizer
    participant Scheduler
    
    User->>RunScript: Execute with parameters
    RunScript->>Trainer: Initialize
    Trainer->>Model: _build_model()
    Trainer->>Dataset: _build_dataset()
    Trainer->>Optimizer: _build_optimizer()
    Trainer->>Scheduler: _build_scheduler()
    
    RunScript->>Trainer: train_loop()
    
    loop For each epoch
        Trainer->>Trainer: _train_epoch()
        loop For each batch
            Trainer->>Model: _train_step()
            Model-->>Trainer: loss
            Trainer->>Optimizer: step()
            Trainer->>Scheduler: step()
        end
        
        Trainer->>Trainer: _valid_epoch()
        loop For each batch
            Trainer->>Model: _valid_step()
            Model-->>Trainer: loss
        end
        
        Trainer->>Trainer: Save checkpoint if needed
    end
    
    Trainer-->>RunScript: Return trained model
    RunScript-->>User: Training complete
```

Sources: [models/tts/base/tts_trainer.py:338-470]()

### Key Components

#### 1. Trainer Initialization

The initialization process sets up all required components for training:

```python
# Main initialization procedure
def __init__(self, args=None, cfg=None):
    # Initialize accelerator for distributed training
    self._init_accelerator()
    
    # Build dataset and dataloader
    self.train_dataloader, self.valid_dataloader = self._build_dataloader()
    
    # Build model
    self.model = self._build_model()
    
    # Build optimizer and scheduler
    self.optimizer = self._build_optimizer()
    self.scheduler = self._build_scheduler()
    
    # Build criterion (loss function)
    self.criterion = self._build_criterion()
    
    # Handle resume/finetune
    self._check_resume()
    
    # Prepare for distributed training
    self._accelerator_prepare()
```

Sources: [models/tts/base/tts_trainer.py:33-159]()

#### 2. Dataset and Dataloader Construction

The standard dataset and dataloader construction process:

```python
def _build_dataloader(self):
    """Build dataloader which merges a series of datasets."""
    # Build dataset instance for each dataset and combine them by ConcatDataset
    Dataset, Collator = self._build_dataset()

    # Build train set
    datasets_list = []
    for dataset in self.cfg.dataset:
        subdataset = Dataset(self.cfg, dataset, is_valid=False)
        datasets_list.append(subdataset)
    train_dataset = ConcatDataset(datasets_list)
    train_collate = Collator(self.cfg)
    _, batch_sampler = build_samplers(train_dataset, self.cfg, self.logger, "train")
    train_loader = DataLoader(
        train_dataset,
        collate_fn=train_collate,
        batch_sampler=batch_sampler,
        num_workers=self.cfg.train.dataloader.num_worker,
        pin_memory=self.cfg.train.dataloader.pin_memory,
    )

    # Build validation set (similar process)
    # ...
    
    return train_loader, valid_loader
```

For models like VALLE, a dynamic batch size approach can be used:

```python
def _build_dataloader(self):
    if not self.cfg.train.use_dynamic_batchsize:
        return super()._build_dataloader()
    
    # Custom batch sampling logic for variable sequence lengths
    batch_sampler = batch_by_size(
        train_dataset.num_frame_indices,
        train_dataset.get_num_frames,
        max_tokens=self.cfg.train.max_tokens * self.accelerator.num_processes,
        max_sentences=self.cfg.train.max_sentences * self.accelerator.num_processes,
        required_batch_size_multiple=self.accelerator.num_processes,
    )
    # ...
```

Sources: [models/tts/base/tts_trainer.py:253-289](), [models/tts/valle/valle_trainer.py:265-325](), [models/tts/valle/valle_dataset.py:238-291]()

#### 3. Training Loop

The main training loop operates at both epoch and step levels:

```python
def train_loop(self):
    """Training loop. The public entry of training process."""
    while self.epoch < self.max_epoch:
        # Train for one epoch
        train_total_loss, train_losses = self._train_epoch()
        
        # Validate for one epoch
        valid_total_loss, valid_losses = self._valid_epoch()
        
        # Log metrics
        self.logger.info("  |- Train/Loss: {:.6f}".format(train_total_loss))
        self.logger.info("  |- Valid/Loss: {:.6f}".format(valid_total_loss))
        self.accelerator.log({"Epoch/Train Loss": train_total_loss, 
                            "Epoch/Valid Loss": valid_total_loss}, 
                            step=self.epoch)
        
        # Save checkpoint if needed
        # ...
        
        # Update epoch counter
        self.epoch += 1
```

Sources: [models/tts/base/tts_trainer.py:338-470]()

#### 4. Model-Specific Training Steps

Each model implements its own training step logic. For example, VALLE:

```python
def _train_step(self, batch, is_training=True):
    text_tokens = batch["phone_seq"].to(self.device)
    text_tokens_lens = batch["phone_len"].to(self.device)
    audio_features = batch["acoustic_token"].to(self.device)
    audio_features_lens = batch["target_len"].to(self.device)
    
    with torch.set_grad_enabled(is_training):
        loss, losses = self.model(
            x=text_tokens,
            x_lens=text_tokens_lens,
            y=audio_features,
            y_lens=audio_features_lens,
            train_stage=self.args.train_stage,
        )
    
    # Loss calculation
    frames_sum = (audio_features_lens).sum()
    avg_loss = loss / frames_sum
    
    # Prepare loss dictionary
    loss_dict = {}
    loss_dict["loss"] = avg_loss.detach().cpu().item()
    for l in losses:
        loss_dict[l] = losses[l].detach().cpu().item() / frames_sum.item()
    
    return avg_loss, loss_dict
```

Sources: [models/tts/valle/valle_trainer.py:219-248]()

## Checkpointing and Resuming Training

Amphion provides robust checkpointing and resumption capabilities to support long training runs and model reuse.

### Checkpoint Management

The trainer automatically manages checkpoints according to configuration:

```python
# Check if it's time to save a checkpoint
save_checkpoint = False
hit_dix = []
for i, num in enumerate(self.save_checkpoint_stride):
    if self.epoch % num == 0:
        save_checkpoint = True
        hit_dix.append(i)
        run_eval |= self.run_eval[i]

# Save checkpoint
if save_checkpoint:
    path = os.path.join(
        self.checkpoint_dir,
        "epoch-{:04d}_step-{:07d}_loss-{:.6f}".format(
            self.epoch, self.step, train_total_loss
        ),
    )
    self.accelerator.save_state(path)
    
    # Manage checkpoint history
    for idx in hit_dix:
        self.checkpoints_path[idx].append(path)
        while len(self.checkpoints_path[idx]) > self.keep_last[idx]:
            to_remove.append((idx, self.checkpoints_path[idx].pop(0)))
```

Sources: [models/tts/base/tts_trainer.py:386-434]()

### Resuming Training

Amphion supports both resuming training and finetuning from checkpoints:

```python
def _load_model(self, checkpoint_dir, checkpoint_path=None, resume_type="resume"):
    """Load model from checkpoint. If a folder is given, it will
    load the latest checkpoint in checkpoint_dir. If a path is given
    it will load the checkpoint specified by checkpoint_path.
    """
    if checkpoint_path is None or checkpoint_path == "":
        ls = [str(i) for i in Path(checkpoint_dir).glob("*")]
        ls.sort(key=lambda x: int(x.split("_")[-3].split("-")[-1]), reverse=True)
        checkpoint_path = ls[0]
    
    if resume_type == "resume":
        # Resume all states (model, optimizer, scheduler, etc.)
        self.accelerator.load_state(checkpoint_path)
        self.epoch = int(checkpoint_path.split("_")[-3].split("-")[-1]) + 1
        self.step = int(checkpoint_path.split("_")[-2].split("-")[-1]) + 1
    elif resume_type == "finetune":
        # Only load model weights
        self.model.load_state_dict(
            torch.load(os.path.join(checkpoint_path, "pytorch_model.bin"))
        )
        self.model.cuda(self.accelerator.device)
    else:
        raise ValueError("Unsupported resume type: {}".format(resume_type))
```

Sources: [models/tts/base/tts_trainer.py:297-335]()

## Inference Architecture

Amphion's inference system is designed to complement the training architecture, providing a similar hierarchical structure for generating outputs from trained models.

### Inference Class Hierarchy

```mermaid
classDiagram
    class TTSInference {
        +__init__(args, cfg)
        +inference_for_single_utterance()*
        +inference_for_batches()*
        +_build_model()*
        +_build_test_dataset()*
    }
    
    class VitsInference {
        +__init__(args, cfg)
        +_build_model()
        +_build_test_dataset()
        +inference_for_single_utterance()
        +inference_for_batches()
    }
    
    class VALLEInference {
        +__init__(args, cfg)
        +_build_model()
        +_build_test_dataset()
        +inference_for_single_utterance()
        +inference_for_batches()
        +inference_one_clip()
    }
    
    TTSInference <|-- VitsInference
    TTSInference <|-- VALLEInference
```

- **TTSInference**: Base class for TTS inference operations
- **Model-specific Inference Classes**: Extend TTSInference with model-specific implementations

Sources: [models/tts/vits/vits_inference.py](), [models/tts/valle/valle_inference.py]()

## Inference Pipeline

The inference pipeline processes inputs through the model to generate audio outputs.

### Pipeline Overview

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.sh"
    participant Inference as "TTSInference"
    participant Model
    participant TestDataset
    
    User->>RunScript: Execute with parameters
    RunScript->>Inference: Initialize
    Inference->>Model: _build_model()
    Inference->>TestDataset: _build_test_dataset()
    
    alt Single Utterance Inference
        RunScript->>Inference: inference_for_single_utterance()
        Inference->>Model: Process text input
        Inference->>Model: Generate audio
        Model-->>Inference: Return generated audio
        Inference-->>RunScript: Return processed output
    else Batch Inference
        RunScript->>Inference: inference_for_batches()
        loop For each batch
            Inference->>Model: Process batch inputs 
            Inference->>Model: Generate audio
            Model-->>Inference: Return generated audio
        end
        Inference-->>RunScript: Return all outputs
    end
    
    RunScript-->>User: Save outputs to disk
```

Sources: [models/tts/vits/vits_inference.py:53-163](), [models/tts/valle/valle_inference.py:115-151]()

### Inference Modes

Amphion supports two primary inference modes:

#### 1. Single Utterance Inference

Used to generate one audio clip from a given text input:

```python
def inference_for_single_utterance(self):
    text = self.args.text
    
    # Process text to phoneme sequence
    phone_extractor = phoneExtractor(self.cfg)
    phone_seq = phone_extractor.extract_phone(text)
    phone_id_seq = phon_id_collator.get_phone_id_sequence(self.cfg, phone_seq)
    
    # Add blank tokens if needed
    if self.cfg.preprocess.add_blank:
        phone_id_seq = intersperse(phone_id_seq, 0)
    
    # Convert to tensor
    phone_id_seq = torch.from_numpy(np.array(phone_id_seq))
    
    # Get speaker ID for multi-speaker models
    speaker_id = None
    if self.cfg.preprocess.use_spkid and self.cfg.train.multi_speaker_training:
        # Load speaker mapping
        with open(spk2id_file, "r") as f:
            spk2id = json.load(f)
            speaker_id = spk2id[self.args.speaker_name]
            speaker_id = torch.from_numpy(np.array([speaker_id])).unsqueeze(0)
    
    # Generate audio
    with torch.no_grad():
        x_tst = phone_id_seq.to(self.device).unsqueeze(0)
        x_tst_lengths = torch.LongTensor([phone_id_seq.size(0)]).to(self.device)
        outputs = self.model.infer(
            x_tst,
            x_tst_lengths,
            sid=speaker_id,
            noise_scale=noise_scale,
            noise_scale_w=noise_scale_w,
            length_scale=length_scale,
        )
        audio = outputs["y_hat"][0, 0].data.cpu().float().numpy()
    
    return audio
```

For models like VALLE that require audio prompts:

```python
def inference_for_single_utterance(self):
    text = self.args.text
    text_prompt = self.args.text_prompt
    audio_file = self.args.audio_prompt
    
    # Generate audio using model-specific method
    audio = self.inference_one_clip(text, text_prompt, audio_file)
    
    return audio
```

Sources: [models/tts/vits/vits_inference.py:103-163](), [models/tts/valle/valle_inference.py:115-129]()

#### 2. Batch Inference

Used to generate multiple audio clips from a dataset:

```python
def inference_for_batches(self):
    n_batch = len(self.test_dataloader)
    self.model.eval()
    
    pred_res = []
    with torch.no_grad():
        for i, batch_data in enumerate(tqdm(self.test_dataloader)):
            # Get speaker ID if needed
            spk_id = None
            if self.cfg.preprocess.use_spkid and self.cfg.train.multi_speaker_training:
                spk_id = batch_data["spk_id"]
            
            # Generate audio
            outputs = self.model.infer(
                batch_data["phone_seq"],
                batch_data["phone_len"],
                spk_id,
                noise_scale=noise_scale,
                noise_scale_w=noise_scale_w,
                length_scale=length_scale,
            )
            
            # Process outputs
            audios = outputs["y_hat"]
            masks = outputs["mask"]
            
            # Extract individual audio clips
            for idx in range(audios.size(0)):
                audio = audios[idx, 0, :].data.cpu().float()
                mask = masks[idx, :, :]
                audio_length = mask.sum([0, 1]).long() * self.cfg.preprocess.hop_size
                audio_length = audio_length.cpu().numpy()
                audio = audio[:audio_length]
                pred_res.append(audio)
    
    return pred_res
```

Sources: [models/tts/vits/vits_inference.py:53-101]()

## Running Training and Inference

Amphion provides shell scripts to streamline the training and inference process.

### Training Execution

The `run.sh` script enables easy model training:

```bash
# Start a new training run
sh egs/tts/VITS/run.sh --stage 2 --name YourExperimentName

# Resume training from latest checkpoint
sh egs/tts/VITS/run.sh --stage 2 --name YourExperimentName --resume true

# Fine-tune from a specific checkpoint
sh egs/tts/VITS/run.sh --stage 2 --name YourExperimentName \
    --resume true \
    --resume_from_ckpt_path "path/to/checkpoint" \
    --resume_type "finetune"
```

For models like VALLE that require multiple training stages:

```bash
# Train AR model (stage 1)
sh egs/tts/VALLE/run.sh --stage 2 --model_train_stage 1 --name YourExperimentName

# Train NAR model (stage 2)
sh egs/tts/VALLE/run.sh --stage 2 --model_train_stage 2 \
    --ar_model_ckpt_dir "path/to/AR/model" --name YourExperimentName
```

Sources: [egs/tts/VITS/run.sh:84-118](), [egs/tts/VALLE/run.sh]()

### Inference Execution

The same `run.sh` script provides inference capabilities:

#### Single Utterance Inference

```bash
# VITS single utterance inference
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir path/to/experiment \
    --infer_output_dir path/to/output \
    --infer_mode "single" \
    --infer_text "This is a test sentence."

# Multi-speaker VITS single utterance inference
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir path/to/experiment \
    --infer_output_dir path/to/output \
    --infer_mode "single" \
    --infer_text "This is a test sentence." \
    --infer_speaker_name "speaker_id"

# VALLE single utterance inference (requires text and audio prompts)
sh egs/tts/VALLE/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir path/to/experiment \
    --infer_output_dir path/to/output \
    --infer_mode "single" \
    --infer_text "This is a test sentence." \
    --infer_text_prompt "This is a prompt sentence." \
    --infer_audio_prompt path/to/prompt/audio.wav
```

#### Batch Inference

```bash
# VITS batch inference
sh egs/tts/VITS/run.sh --stage 3 --gpu "0" \
    --infer_expt_dir path/to/experiment \
    --infer_output_dir path/to/output \
    --infer_mode "batch" \
    --infer_dataset "LJSpeech" \
    --infer_testing_set "test"
```

Sources: [egs/tts/VITS/run.sh:120-176](), [egs/tts/VALLE/run.sh]()

## Configuration Options

Amphion uses JSON configuration files to control both training and inference behavior. Here's a summary of key configuration options:

### Training Configuration

| Parameter | Description | Example |
|-----------|-------------|---------|
| `model_type` | Type of model to train | `"VALLE"`, `"VITS"` |
| `dataset` | List of datasets to use | `["LJSpeech"]`, `["libritts"]` |
| `train.batch_size` | Batch size for training | `16` |
| `train.optimizer` | Optimizer type | `"Adam"`, `"AdamW"`, `"ScaledAdam"` |
| `train.scheduler` | Learning rate scheduler | `"noam"`, `"cosine"` |
| `train.max_epoch` | Maximum number of epochs | `20` |
| `train.gradient_accumulation_step` | Number of batches to accumulate gradients | `2` |
| `train.save_checkpoint_stride` | When to save checkpoints | `[1, 5]` |
| `model.n_speakers` | Number of speakers (multi-speaker models) | `10` |
| `train.multi_speaker_training` | Enable multi-speaker training | `true` |

### Inference Configuration

| Parameter | Description | Example |
|-----------|-------------|---------|
| `infer_expt_dir` | Path to experiment directory | `"ckpts/tts/YourExptName"` |
| `infer_output_dir` | Where to save generated audio | `"ckpts/tts/YourExptName/result"` |
| `infer_mode` | Inference mode | `"single"`, `"batch"` |
| `infer_text` | Text to synthesize (single mode) | `"This is a test sentence."` |
| `infer_speaker_name` | Speaker to use (multi-speaker models) | `"hifitts_92"` |
| `infer_dataset` | Dataset for batch inference | `"LJSpeech"` |
| `infer_testing_set` | Test set for batch inference | `"test"`, `"golden_test"` |
| `infer_text_prompt` | Text prompt (VALLE) | `"Prompt sentence."` |
| `infer_audio_prompt` | Audio prompt (VALLE) | `"path/to/prompt.wav"` |

Sources: [egs/tts/VITS/exp_config.json](), [egs/tts/VALLE/exp_config.json](), [config/valle.json]()

---

