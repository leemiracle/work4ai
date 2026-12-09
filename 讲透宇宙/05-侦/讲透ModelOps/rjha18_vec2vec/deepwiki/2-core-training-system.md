<!-- source: DeepWiki mcp.deepwiki.com · repo rjha18/vec2vec · page 2 Core Training System · fetched 2026-11-28 -->

# Core Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



The Core Training System serves as the main orchestrator for adversarial training of embedding translators in the vec2vec framework. This system implements a sophisticated GAN-based approach to learn mappings between different embedding spaces using multiple discriminators and various loss functions. For information about the specific translator architectures, see [Translator Models](#3.1). For GAN implementation details, see [GAN Framework](#2.2). For evaluation components, see [Evaluation System](#4).

## Training Pipeline Overview

The training system follows a multi-stage pipeline that coordinates data loading, model initialization, adversarial training, and evaluation. The main entry point is the `main()` function which orchestrates the entire process.

### Training Pipeline Flow

```mermaid
flowchart TD
    start["main()"] --> config["Load TOML config"]
    config --> setup["Setup accelerator, seeds, mixed precision"]
    setup --> load_encs["Load sup_encs and unsup_enc encoders"]
    load_encs --> load_translator["load_n_translator()"]
    load_translator --> load_data["Load streaming embeddings"]
    load_data --> create_datasets["MultiencoderTokenizedDataset creation"]
    create_datasets --> create_loaders["DataLoader with TokenizedCollator"]
    create_loaders --> setup_discs["Setup 4 discriminators"]
    setup_discs --> setup_gans["Create VanillaGAN/LeastSquaresGAN/RelativisticGAN instances"]
    setup_gans --> training_loop["training_loop_()"]
    training_loop --> eval_phase["eval_loop_() validation"]
    eval_phase --> early_stop{"EarlyStopper check"}
    early_stop -->|continue| training_loop
    early_stop -->|stop| save["save_everything()"]
    save --> end["Training complete"]
    
    subgraph "Config Variables"
        cfg_sup["cfg.sup_emb"]
        cfg_unsup["cfg.unsup_emb"] 
        cfg_bs["cfg.bs"]
        cfg_lr["cfg.lr"]
    end
    
    subgraph "Key Objects"
        translator_obj["translator"]
        disc_obj["disc, sup_disc, latent_disc, similarity_disc"]
        gan_obj["gan, sup_gan, latent_gan, similarity_gan"]
    end
```

Sources: [train.py:218-592]()

## Training Loop Architecture

The core training happens in the `training_loop_()` function, which implements a sophisticated adversarial training process with multiple discriminators and loss components.

### Training Loop Components

```mermaid
graph TB
    subgraph "Input Processing"
        sup_batch["sup_batch"]
        unsup_batch["unsup_batch"]
        process_batch_fn["process_batch()"]
        ins["ins dictionary"]
    end
    
    subgraph "Forward Pass"
        translator_forward["translator(ins, noise_level, include_reps=True)"]
        recons["recons"]
        translations["translations"]
        reps["reps"]
    end
    
    subgraph "GAN Training Steps"
        gan_step["gan.step(real_data, fake_data)"]
        sup_gan_step["sup_gan.step(real_data, fake_data)"]
        latent_gan_step["latent_gan.step(reps[sup_emb], reps[unsup_emb])"]
        similarity_gan_step["similarity_gan.step(real_sims, fake_sims)"]
    end
    
    subgraph "Loss Calculation"
        rec_loss_fn_call["rec_loss_fn(ins, recons)"]
        vsp_loss_fn_call["vsp_loss_fn(ins, recons_as_translations)"]
        cc_losses["Cycle consistency losses"]
        total_loss["Combined weighted loss"]
    end
    
    subgraph "Optimization"
        opt_zero_grad["opt.zero_grad()"]
        accelerator_backward["accelerator.backward(loss)"]
        clip_grad_norm["accelerator.clip_grad_norm_()"]
        opt_step["opt.step()"]
        scheduler_step["scheduler.step()"]
    end
    
    sup_batch --> process_batch_fn
    unsup_batch --> process_batch_fn
    process_batch_fn --> ins
    ins --> translator_forward
    translator_forward --> recons
    translator_forward --> translations
    translator_forward --> reps
    
    translations --> gan_step
    translations --> sup_gan_step
    reps --> latent_gan_step
    translations --> similarity_gan_step
    
    ins --> rec_loss_fn_call
    recons --> rec_loss_fn_call
    ins --> vsp_loss_fn_call
    translations --> cc_losses
    
    rec_loss_fn_call --> total_loss
    vsp_loss_fn_call --> total_loss
    cc_losses --> total_loss
    gan_step --> total_loss
    
    total_loss --> opt_zero_grad
    opt_zero_grad --> accelerator_backward
    accelerator_backward --> clip_grad_norm
    clip_grad_norm --> opt_step
    opt_step --> scheduler_step
```

Sources: [train.py:29-216](), [train.py:64-167]()

## Multiple Discriminator System

The training system employs four different discriminators, each serving a specific purpose in the adversarial training process:

| Discriminator | Purpose | Input Data | Variables |
|---------------|---------|------------|-----------|
| Standard | Distinguish real vs translated embeddings | `ins[cfg.unsup_emb]` vs `translations[cfg.unsup_emb][cfg.sup_emb]` | `disc`, `gan` |
| Supervised | Distinguish real vs translated supervised embeddings | `ins[cfg.sup_emb]` vs `translations[cfg.sup_emb][cfg.unsup_emb]` | `sup_disc`, `sup_gan` |
| Latent | Align latent representations | `reps[cfg.sup_emb]` vs `reps[cfg.unsup_emb]` | `latent_disc`, `latent_gan` |
| Similarity | Preserve similarity structure | `real_sims_A,B` vs `fake_sims_A,B` | `similarity_disc`, `similarity_gan` |

### Discriminator Setup and Configuration

```mermaid
graph LR
    subgraph "Discriminator Creation"
        disc_class["Discriminator(latent_dim, discriminator_dim, depth)"]
        disc_opt["torch.optim.Adam(disc.parameters())"]
        disc_scheduler["LambdaLR(disc_opt)"]
    end
    
    subgraph "GAN Wrapper Creation"
        gan_cls["VanillaGAN/LeastSquaresGAN/RelativisticGAN"]
        gan_init["gan_cls(cfg, translator, disc, disc_opt, disc_scheduler)"]
    end
    
    subgraph "Training Step"
        gan_step_method["gan.step(real_data, fake_data)"]
        outputs["disc_r1_penalty, disc_loss, gen_loss, disc_acc_real, disc_acc_fake, gen_acc"]
    end
    
    disc_class --> disc_opt
    disc_opt --> disc_scheduler
    disc_scheduler --> gan_init
    gan_cls --> gan_init
    gan_init --> gan_step_method
    gan_step_method --> outputs
```

Sources: [train.py:391-512](), [train.py:76-112]()

## Loss Function Composition

The training system combines multiple loss functions with configurable coefficients to achieve effective translation learning:

### Loss Components

| Loss Type | Function | Purpose | Config Variable |
|-----------|----------|---------|-----------------|
| Reconstruction | `rec_loss_fn(ins, recons)` | Ensure same-space translations preserve content | `cfg.loss_coefficient_rec` |
| Reverse Reconstruction | `rec_loss_fn(ins_reversed, translations_as_recons)` | Bidirectional consistency | `cfg.loss_coefficient_reverse_rec` |
| VSP (Vector Space Preservation) | `vsp_loss_fn(ins, recons_as_translations)` | Preserve vector space properties | `cfg.loss_coefficient_vsp` |
| Cycle Consistency | `rec_loss_fn(ins, cc_recons)` | Cross-domain cycle consistency | `cfg.loss_coefficient_cc_rec` |
| Generator Adversarial | `gen_loss` from GAN step | Fool discriminators | `cfg.loss_coefficient_gen` |
| Latent Adversarial | `latent_gen_loss` | Align latent spaces | `cfg.loss_coefficient_latent_gen` |
| Similarity Adversarial | `similarity_gen_loss` | Preserve similarity structure | `cfg.loss_coefficient_similarity_gen` |

### Total Loss Calculation

The final loss combines all components with their respective coefficients:

```python
loss = (
    + (rec_loss * cfg.loss_coefficient_rec)
    + (reverse_rec_loss * cfg.loss_coefficient_reverse_rec)  
    + (vsp_loss * cfg.loss_coefficient_vsp)
    + (cc_vsp_loss * cfg.loss_coefficient_cc_vsp)
    + (cc_rec_loss * cfg.loss_coefficient_cc_rec)
    + (cc_trans_loss * cfg.loss_coefficient_cc_trans)
    + (gen_loss * cfg.loss_coefficient_gen)
    + (sup_gen_loss * cfg.loss_coefficient_gen)
    + (latent_gen_loss * cfg.loss_coefficient_latent_gen)
    + (similarity_gen_loss * cfg.loss_coefficient_similarity_gen)
)
```

Sources: [train.py:114-154](), [train.py:24]()

## Data Processing Pipeline

The training system handles multiple encoders simultaneously through specialized data processing components:

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Data Sources" 
        streaming["load_streaming_embeddings(cfg.dataset)"]
        mimic["load_from_disk('data/mimic')"]
    end
    
    subgraph "Dataset Splitting"
        train_test_split["dset.train_test_split(test_size=cfg.val_size)"]
        supset_select["dset.select(range(cfg.num_points))"]
        unsupset_select["dset.select(range(cfg.num_points, cfg.num_points * 2))"]
    end
    
    subgraph "Tokenized Datasets"
        sup_tokenized["MultiencoderTokenizedDataset(supset, sup_encs)"]
        unsup_tokenized["MultiencoderTokenizedDataset(unsupset, unsup_enc)"]
        val_tokenized["MultiencoderTokenizedDataset(valset, {**unsup_enc, **sup_encs})"]
    end
    
    subgraph "Data Loaders"
        sup_dataloader["DataLoader(sup_tokenized, collate_fn=TokenizedCollator())"]
        unsup_dataloader["DataLoader(unsup_tokenized, collate_fn=TokenizedCollator())"]
        valloader["DataLoader(val_tokenized, collate_fn=TokenizedCollator())"]
    end
    
    streaming --> train_test_split
    mimic --> train_test_split
    train_test_split --> supset_select
    train_test_split --> unsupset_select
    supset_select --> sup_tokenized
    unsupset_select --> unsup_tokenized
    train_test_split --> val_tokenized
    
    sup_tokenized --> sup_dataloader
    unsup_tokenized --> unsup_dataloader  
    val_tokenized --> valloader
```

Sources: [train.py:301-386](), [train.py:329-365]()

## Evaluation and Early Stopping

The training system includes comprehensive evaluation capabilities with early stopping functionality:

### Validation Process

During training, the system periodically evaluates the model using `eval_loop_()` and tracks performance metrics:

- **Reconstruction metrics**: Cosine similarity for same-space translations
- **Translation metrics**: Various metrics for cross-space translations 
- **Visualization**: Heatmaps and t-SNE plots logged to WandB
- **Early stopping**: Based on average top-rank performance across translation tasks

The `EarlyStopper` monitors validation performance and triggers early termination when no improvement is observed for a configurable patience period.

Sources: [train.py:518-560](), [train.py:525-549]()

## Configuration and Environment Setup

The training system is highly configurable through TOML configuration files:

### Key Configuration Categories

| Category | Examples | Purpose |
|----------|----------|---------|
| Model Architecture | `cfg.sup_emb`, `cfg.unsup_emb`, `cfg.d_adapter` | Define encoder types and dimensions |
| Training Hyperparameters | `cfg.lr`, `cfg.disc_lr`, `cfg.bs`, `cfg.epochs` | Control training dynamics |
| Loss Coefficients | `cfg.loss_coefficient_*` | Weight different loss components |
| GAN Configuration | `cfg.gan_style`, `cfg.disc_dim`, `cfg.disc_depth` | Configure adversarial training |
| Data Configuration | `cfg.dataset`, `cfg.num_points`, `cfg.val_size` | Specify data sources and splits |

The system supports mixed precision training via Accelerate and includes comprehensive logging through WandB integration.

Sources: [train.py:220-248](), [train.py:473-512]()

---

