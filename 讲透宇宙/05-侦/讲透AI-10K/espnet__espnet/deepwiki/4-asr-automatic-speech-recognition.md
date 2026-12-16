<!-- source: DeepWiki mcp.deepwiki.com · repo espnet/espnet · page 4 ASR: Automatic Speech Recognition · fetched 2026-11-19 -->

# ASR: Automatic Speech Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/test_flake8.sh](ci/test_flake8.sh)
- [egs/ljspeech/tts1/conf/tuning/decode_fastspeech.yaml](egs/ljspeech/tts1/conf/tuning/decode_fastspeech.yaml)
- [egs2/an4/asr1/README.md](egs2/an4/asr1/README.md)
- [egs2/an4/asr1/conf/decode_asr.yaml](egs2/an4/asr1/conf/decode_asr.yaml)
- [egs2/an4/asr1/conf/train_asr_transformer.yaml](egs2/an4/asr1/conf/train_asr_transformer.yaml)
- [egs2/an4/asr1/run.sh](egs2/an4/asr1/run.sh)
- [egs2/mini_an4/asr1/asr.sh](egs2/mini_an4/asr1/asr.sh)
- [egs2/mini_an4/asr1/scripts/audio/format_wav_scp.sh](egs2/mini_an4/asr1/scripts/audio/format_wav_scp.sh)
- [egs2/mini_an4/tts1/tts.sh](egs2/mini_an4/tts1/tts.sh)
- [espnet/asr/asr_mix_utils.py](espnet/asr/asr_mix_utils.py)
- [espnet/asr/asr_utils.py](espnet/asr/asr_utils.py)
- [espnet/asr/chainer_backend/asr.py](espnet/asr/chainer_backend/asr.py)
- [espnet/asr/pytorch_backend/asr.py](espnet/asr/pytorch_backend/asr.py)
- [espnet/asr/pytorch_backend/asr_mix.py](espnet/asr/pytorch_backend/asr_mix.py)
- [espnet/bin/asr_enhance.py](espnet/bin/asr_enhance.py)
- [espnet/bin/asr_recog.py](espnet/bin/asr_recog.py)
- [espnet/bin/asr_train.py](espnet/bin/asr_train.py)
- [espnet/bin/lm_train.py](espnet/bin/lm_train.py)
- [espnet/bin/mt_train.py](espnet/bin/mt_train.py)
- [espnet/bin/mt_trans.py](espnet/bin/mt_trans.py)
- [espnet/bin/st_train.py](espnet/bin/st_train.py)
- [espnet/bin/st_trans.py](espnet/bin/st_trans.py)
- [espnet/bin/tts_decode.py](espnet/bin/tts_decode.py)
- [espnet/bin/tts_train.py](espnet/bin/tts_train.py)
- [espnet/lm/chainer_backend/lm.py](espnet/lm/chainer_backend/lm.py)
- [espnet/lm/lm_utils.py](espnet/lm/lm_utils.py)
- [espnet/lm/pytorch_backend/lm.py](espnet/lm/pytorch_backend/lm.py)
- [espnet/mt/mt_utils.py](espnet/mt/mt_utils.py)
- [espnet/mt/pytorch_backend/mt.py](espnet/mt/pytorch_backend/mt.py)
- [espnet/nets/asr_interface.py](espnet/nets/asr_interface.py)
- [espnet/nets/chainer_backend/asr_interface.py](espnet/nets/chainer_backend/asr_interface.py)
- [espnet/nets/chainer_backend/e2e_asr.py](espnet/nets/chainer_backend/e2e_asr.py)
- [espnet/nets/chainer_backend/e2e_asr_transformer.py](espnet/nets/chainer_backend/e2e_asr_transformer.py)
- [espnet/nets/e2e_asr_common.py](espnet/nets/e2e_asr_common.py)
- [espnet/nets/mt_interface.py](espnet/nets/mt_interface.py)
- [espnet/nets/pytorch_backend/e2e_asr.py](espnet/nets/pytorch_backend/e2e_asr.py)
- [espnet/nets/pytorch_backend/e2e_asr_mix.py](espnet/nets/pytorch_backend/e2e_asr_mix.py)
- [espnet/nets/pytorch_backend/e2e_asr_mulenc.py](espnet/nets/pytorch_backend/e2e_asr_mulenc.py)
- [espnet/nets/pytorch_backend/e2e_asr_transformer.py](espnet/nets/pytorch_backend/e2e_asr_transformer.py)
- [espnet/nets/pytorch_backend/e2e_mt.py](espnet/nets/pytorch_backend/e2e_mt.py)
- [espnet/nets/pytorch_backend/e2e_mt_transformer.py](espnet/nets/pytorch_backend/e2e_mt_transformer.py)
- [espnet/nets/pytorch_backend/e2e_st.py](espnet/nets/pytorch_backend/e2e_st.py)
- [espnet/nets/pytorch_backend/e2e_st_transformer.py](espnet/nets/pytorch_backend/e2e_st_transformer.py)
- [espnet/nets/tts_interface.py](espnet/nets/tts_interface.py)
- [espnet/optimizer/chainer.py](espnet/optimizer/chainer.py)
- [espnet/scheduler/chainer.py](espnet/scheduler/chainer.py)
- [espnet/st/pytorch_backend/st.py](espnet/st/pytorch_backend/st.py)
- [espnet/tts/pytorch_backend/tts.py](espnet/tts/pytorch_backend/tts.py)
- [espnet/utils/deterministic_utils.py](espnet/utils/deterministic_utils.py)
- [espnet/utils/dummy_chainer.py](espnet/utils/dummy_chainer.py)
- [espnet/utils/spec_augment.py](espnet/utils/spec_augment.py)
- [espnet/utils/training/evaluator.py](espnet/utils/training/evaluator.py)
- [espnet/utils/training/iterators.py](espnet/utils/training/iterators.py)
- [espnet/utils/training/tensorboard_logger.py](espnet/utils/training/tensorboard_logger.py)
- [espnet/utils/training/train_utils.py](espnet/utils/training/train_utils.py)
- [espnet2/asr/espnet_model.py](espnet2/asr/espnet_model.py)
- [espnet2/bin/aggregate_stats_dirs.py](espnet2/bin/aggregate_stats_dirs.py)
- [espnet2/bin/asr_inference.py](espnet2/bin/asr_inference.py)
- [espnet2/bin/lm_calc_perplexity.py](espnet2/bin/lm_calc_perplexity.py)
- [espnet2/bin/tokenize_text.py](espnet2/bin/tokenize_text.py)
- [espnet2/layers/global_mvn.py](espnet2/layers/global_mvn.py)
- [espnet2/tasks/abs_task.py](espnet2/tasks/abs_task.py)
- [espnet2/tasks/asr.py](espnet2/tasks/asr.py)
- [espnet2/tasks/lm.py](espnet2/tasks/lm.py)
- [espnet2/tasks/tts.py](espnet2/tasks/tts.py)
- [espnet2/text/sentencepiece_tokenizer.py](espnet2/text/sentencepiece_tokenizer.py)
- [espnet2/torch_utils/recursive_op.py](espnet2/torch_utils/recursive_op.py)
- [espnet2/train/dataset.py](espnet2/train/dataset.py)
- [espnet2/train/reporter.py](espnet2/train/reporter.py)
- [espnet2/train/trainer.py](espnet2/train/trainer.py)
- [espnet2/utils/types.py](espnet2/utils/types.py)
- [test/espnet2/schedulers/test_noam_lr.py](test/espnet2/schedulers/test_noam_lr.py)
- [test/espnet2/train/test_collate_fn.py](test/espnet2/train/test_collate_fn.py)
- [test/espnet2/train/test_reporter.py](test/espnet2/train/test_reporter.py)
- [test/espnet2/utils/test_get_default_kwargs.py](test/espnet2/utils/test_get_default_kwargs.py)
- [test/espnet2/utils/test_nested_dict_action.py](test/espnet2/utils/test_nested_dict_action.py)
- [test/espnet2/utils/test_types.py](test/espnet2/utils/test_types.py)
- [test/espnet2/utils/test_yaml_no_alias_safe_dump.py](test/espnet2/utils/test_yaml_no_alias_safe_dump.py)
- [test/test_e2e_asr_conformer.py](test/test_e2e_asr_conformer.py)
- [test/test_e2e_asr_maskctc.py](test/test_e2e_asr_maskctc.py)
- [test/test_e2e_asr_mulenc.py](test/test_e2e_asr_mulenc.py)
- [test/test_e2e_asr_transformer.py](test/test_e2e_asr_transformer.py)
- [test/test_e2e_mt_transformer.py](test/test_e2e_mt_transformer.py)
- [test/test_e2e_st.py](test/test_e2e_st.py)
- [test/test_e2e_st_conformer.py](test/test_e2e_st_conformer.py)
- [test/test_e2e_st_transformer.py](test/test_e2e_st_transformer.py)
- [test/test_lm.py](test/test_lm.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide to Automatic Speech Recognition (ASR) functionality in ESPnet. It covers the complete ASR pipeline from raw audio input to text transcription, including model architectures, training procedures, and inference mechanisms. The focus is primarily on ESPnet2's modern ASR implementation, with references to ESPnet1 for backward compatibility context.

For information about specific ASR architectures, see:
- Hybrid CTC-Attention models: [4.1](#4.1)
- Transducer-based models (RNN-T): [4.2](#4.2)
- Self-supervised learning with HuBERT: [4.3](#4.3)

For related speech processing tasks, see:
- Speech Translation: [ST Task (not in TOC but referenced)]
- Text-to-Speech: [5](#5)
- Speech Enhancement: [6](#6)

---

## ASR System Architecture Overview

ESPnet provides two generations of ASR systems: ESPnet1 (legacy) and ESPnet2 (modern). The primary focus here is ESPnet2, which offers a modular, task-based architecture.

### High-Level ASR Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        Audio["Raw Audio<br/>torch.Tensor<br/>(batch, samples)"]
        Frontend["Frontend Module<br/>DefaultFrontend/S3prlFrontend"]
        Features["Features<br/>(batch, time, freq)"]
    end
    
    subgraph "Feature Processing"
        SpecAug["SpecAugment<br/>espnet2.asr.specaug.specaug.SpecAug"]
        Normalize["Normalization<br/>GlobalMVN/UtteranceMVN"]
        Preenc["Preencoder (optional)<br/>LinearProjection/LightweightSincConvs"]
    end
    
    subgraph "Encoder"
        Encoder["Encoder<br/>ConformerEncoder/TransformerEncoder"]
        PostEnc["Postencoder (optional)<br/>HuggingFaceTransformersPostEncoder"]
        EncOut["Encoder Output<br/>(batch, time', enc_dim)"]
    end
    
    subgraph "Decoder Branches"
        CTC["CTC Branch<br/>espnet2.asr.ctc.CTC"]
        AttDecoder["Attention Decoder<br/>TransformerDecoder/RNNDecoder"]
        Transducer["Transducer Branch<br/>TransducerDecoder + JointNetwork"]
    end
    
    subgraph "Output"
        CTCLoss["CTC Loss"]
        AttLoss["Attention Loss<br/>LabelSmoothingLoss"]
        TransLoss["RNN-T Loss"]
        Prediction["Text Prediction"]
    end
    
    Audio --> Frontend
    Frontend --> Features
    Features --> SpecAug
    SpecAug --> Normalize
    Normalize --> Preenc
    Preenc --> Encoder
    Encoder --> PostEnc
    PostEnc --> EncOut
    
    EncOut --> CTC
    EncOut --> AttDecoder
    EncOut --> Transducer
    
    CTC --> CTCLoss
    AttDecoder --> AttLoss
    Transducer --> TransLoss
    
    CTCLoss --> Prediction
    AttLoss --> Prediction
    TransLoss --> Prediction
```

**Sources:** [espnet2/asr/espnet_model.py:46-223](), [espnet2/tasks/asr.py:218-243]()

---

## ESPnet2 ASR Task System

The ASR task in ESPnet2 is implemented through the `ASRTask` class, which follows the factory pattern to build models from configuration.

### ASRTask Class Structure

```mermaid
graph TB
    subgraph "Task Definition"
        ASRTask["ASRTask<br/>espnet2/tasks/asr.py:218"]
        AbsTask["AbsTask<br/>espnet2/tasks/abs_task.py:214"]
        ASRTask -.inherits.-> AbsTask
    end
    
    subgraph "ClassChoices Components"
        Frontend["frontend_choices<br/>lines 96-110"]
        SpecAug["specaug_choices<br/>lines 111-119"]
        Normalize["normalize_choices<br/>lines 120-129"]
        Model["model_choices<br/>lines 130-139"]
        Preencoder["preencoder_choices<br/>lines 140-149"]
        Encoder["encoder_choices<br/>lines 150-174"]
        Postencoder["postencoder_choices<br/>lines 175-184"]
        Decoder["decoder_choices<br/>lines 185-206"]
        Preprocessor["preprocessor_choices<br/>lines 207-215"]
    end
    
    subgraph "Key Methods"
        AddArgs["add_task_arguments()<br/>lines 248-418"]
        BuildModel["build_model()<br/>lines 447-694"]
        BuildCollate["build_collate_fn()<br/>lines 421-427"]
        BuildPreprocess["build_preprocess_fn()<br/>lines 430-444"]
        Required["required_data_names()<br/>lines 695-711"]
        Optional["optional_data_names()<br/>lines 713-723"]
    end
    
    ASRTask --> Frontend
    ASRTask --> SpecAug
    ASRTask --> Normalize
    ASRTask --> Model
    ASRTask --> Preencoder
    ASRTask --> Encoder
    ASRTask --> Postencoder
    ASRTask --> Decoder
    ASRTask --> Preprocessor
    
    ASRTask --> AddArgs
    ASRTask --> BuildModel
    ASRTask --> BuildCollate
    ASRTask --> BuildPreprocess
    ASRTask --> Required
    ASRTask --> Optional
```

**Sources:** [espnet2/tasks/asr.py:218-723](), [espnet2/tasks/abs_task.py:214-297]()

### Component Selection via ClassChoices

The `ASRTask` uses the `ClassChoices` pattern to enable flexible component selection through configuration. Each component type has a registry of available implementations:

| Component | ClassChoices Variable | Available Options |
|-----------|----------------------|-------------------|
| Frontend | `frontend_choices` | `default`, `sliding_window`, `s3prl`, `espnet_ssl`, `fused`, `whisper`, `huggingface`, `wav2vec_cnn` |
| SpecAug | `specaug_choices` | `specaug` |
| Normalize | `normalize_choices` | `global_mvn`, `utterance_mvn` |
| Model | `model_choices` | `espnet`, `maskctc`, `pit_espnet` |
| Preencoder | `preencoder_choices` | `sinc`, `linear` |
| Encoder | `encoder_choices` | `conformer`, `transformer`, `vgg_rnn`, `rnn`, `wav2vec2`, `hubert`, `longformer`, `branchformer`, `whisper`, `e_branchformer`, `avhubert`, `multiconv_conformer`, `beats` |
| Postencoder | `postencoder_choices` | `hugging_face_transformers`, `length_adaptor` |
| Decoder | `decoder_choices` | `transformer`, `lightweight_conv`, `dynamic_conv`, `rnn`, `transducer`, `mlm`, `whisper`, `hugging_face_transformers`, `s4`, `linear_decoder` |

**Sources:** [espnet2/tasks/asr.py:96-215]()

---

## ESPnetASRModel Architecture

The core ASR model is implemented in `ESPnetASRModel`, which supports hybrid CTC-attention, pure CTC, pure attention, and transducer architectures.

### ESPnetASRModel Class Diagram

```mermaid
graph TB
    subgraph "Model Class"
        ESPnetASR["ESPnetASRModel<br/>espnet2/asr/espnet_model.py:46"]
        AbsESPnet["AbsESPnetModel<br/>espnet2/train/abs_espnet_model.py"]
        ESPnetASR -.inherits.-> AbsESPnet
    end
    
    subgraph "Model Components"
        Frontend["frontend: Optional[AbsFrontend]"]
        SpecAug["specaug: Optional[AbsSpecAug]"]
        Normalize["normalize: Optional[AbsNormalize]"]
        Preencoder["preencoder: Optional[AbsPreEncoder]"]
        Encoder["encoder: Optional[AbsEncoder]"]
        Postencoder["postencoder: Optional[AbsPostEncoder]"]
        Decoder["decoder: Optional[AbsDecoder]"]
        CTC["ctc: CTC"]
        JointNetwork["joint_network: Optional[JointNetwork]"]
    end
    
    subgraph "Key Attributes"
        VocabSize["vocab_size: int"]
        TokenList["token_list: List[str]"]
        CTCWeight["ctc_weight: float<br/>(0.0 to 1.0)"]
        InterCTCWeight["interctc_weight: float"]
        BlankID["blank_id: int"]
        SOS["sos: int"]
        EOS["eos: int"]
        IgnoreID["ignore_id: int"]
    end
    
    subgraph "Methods"
        Forward["forward()<br/>lines 224-411"]
        Encode["encode()<br/>lines 413-486"]
        CalcCTC["_calc_ctc_loss()<br/>lines 488-512"]
        CalcAtt["_calc_att_loss()<br/>lines 514-555"]
        CollectFeats["collect_feats()<br/>lines 557-610"]
    end
    
    ESPnetASR --> Frontend
    ESPnetASR --> SpecAug
    ESPnetASR --> Normalize
    ESPnetASR --> Preencoder
    ESPnetASR --> Encoder
    ESPnetASR --> Postencoder
    ESPnetASR --> Decoder
    ESPnetASR --> CTC
    ESPnetASR --> JointNetwork
    
    ESPnetASR --> VocabSize
    ESPnetASR --> TokenList
    ESPnetASR --> CTCWeight
    ESPnetASR --> InterCTCWeight
    
    ESPnetASR --> Forward
    ESPnetASR --> Encode
    ESPnetASR --> CalcCTC
    ESPnetASR --> CalcAtt
    ESPnetASR --> CollectFeats
```

**Sources:** [espnet2/asr/espnet_model.py:46-610]()

### Forward Pass Implementation

The `forward()` method orchestrates the complete training pass:

```mermaid
graph TB
    Input["Input:<br/>speech: (B, T)<br/>speech_lengths: (B,)<br/>text: (B, L)<br/>text_lengths: (B,)"]
    
    Encode["encode(speech, speech_lengths)<br/>returns encoder_out, encoder_out_lens"]
    
    CheckTransducer{"use_transducer_decoder?"}
    CheckLinear{"use_linear_decoder?"}
    
    TransducerPath["Transducer Path<br/>_calc_transducer_loss()"]
    LinearPath["Linear Decoder Path<br/>Classification Loss"]
    HybridPath["Hybrid CTC-Attention Path"]
    
    CalcCTC["_calc_ctc_loss()<br/>if ctc_weight != 0.0"]
    CalcInterCTC["Calculate Intermediate CTC<br/>if interctc_weight != 0.0"]
    CalcAtt["_calc_att_loss()<br/>if ctc_weight < 1.0"]
    
    CombineLoss["Combine Losses:<br/>loss = ctc_weight*ctc + (1-ctc_weight)*att"]
    
    Output["Output:<br/>loss: torch.Tensor<br/>stats: Dict[str, torch.Tensor]<br/>weight: torch.Tensor"]
    
    Input --> Encode
    Encode --> CheckTransducer
    
    CheckTransducer -->|Yes| TransducerPath
    CheckTransducer -->|No| CheckLinear
    
    CheckLinear -->|Yes| LinearPath
    CheckLinear -->|No| HybridPath
    
    HybridPath --> CalcCTC
    HybridPath --> CalcInterCTC
    HybridPath --> CalcAtt
    
    CalcCTC --> CombineLoss
    CalcAtt --> CombineLoss
    CalcInterCTC --> CombineLoss
    
    TransducerPath --> Output
    LinearPath --> Output
    CombineLoss --> Output
```

**Sources:** [espnet2/asr/espnet_model.py:224-411]()

---

## Training Pipeline

### Training Data Flow

The training pipeline processes data through several stages before reaching the model:

```mermaid
graph LR
    subgraph "Data Loading"
        RawData["Raw Data Files<br/>wav.scp, text"]
        ESPnetDataset["ESPnetDataset<br/>espnet2/train/dataset.py"]
        Preprocessor["CommonPreprocessor<br/>Token conversion, audio loading"]
    end
    
    subgraph "Batching"
        BatchSampler["BatchSampler<br/>Folded/Sorted/Length-based"]
        DataLoader["PyTorch DataLoader"]
        CollateFn["CommonCollateFn<br/>Padding & tensor conversion"]
    end
    
    subgraph "Model Input"
        Batch["Mini-batch Dict:<br/>speech, speech_lengths<br/>text, text_lengths"]
    end
    
    RawData --> ESPnetDataset
    ESPnetDataset --> Preprocessor
    Preprocessor --> BatchSampler
    BatchSampler --> DataLoader
    DataLoader --> CollateFn
    CollateFn --> Batch
```

**Sources:** [espnet2/train/dataset.py:1-800](), [espnet2/tasks/asr.py:421-444]()

### Training Loop in Trainer

The `Trainer` class implements the training loop with automatic mixed precision, gradient accumulation, and distributed training support:

```mermaid
graph TB
    subgraph "Trainer.run()"
        StartEpoch["For iepoch in range(start_epoch, max_epoch)"]
        SetSeed["set_all_random_seed(seed + iepoch)"]
        TrainEpoch["train_one_epoch()<br/>espnet2/train/trainer.py:343"]
        ValidEpoch["validate_one_epoch()<br/>espnet2/train/trainer.py:357"]
        PlotAtt["plot_attention() (optional)"]
        LRScheduler["LR Scheduler step"]
        SaveCheckpoint["Save checkpoint.pth"]
        SaveEpoch["Save {iepoch}epoch.pth"]
        CheckBest["Check best model criteria"]
        EarlyStopping{"Early Stopping?"}
    end
    
    subgraph "train_one_epoch() Details"
        IterData["Iterate over training data"]
        ToDevice["Move batch to device"]
        Forward["model(*batch) -> loss, stats"]
        UseAMP{"use_amp?"}
        ScaleLoss["scaler.scale(loss).backward()"]
        NormalBwd["loss.backward()"]
        AccumCheck{"accum_grad reached?"}
        ClipGrad["torch.nn.utils.clip_grad_norm_()"]
        OptStep["optimizer.step()"]
        OptZero["optimizer.zero_grad()"]
        ReportStats["reporter.register(stats)"]
    end
    
    StartEpoch --> SetSeed
    SetSeed --> TrainEpoch
    TrainEpoch --> ValidEpoch
    ValidEpoch --> PlotAtt
    PlotAtt --> LRScheduler
    LRScheduler --> SaveCheckpoint
    SaveCheckpoint --> SaveEpoch
    SaveEpoch --> CheckBest
    CheckBest --> EarlyStopping
    EarlyStopping -->|No| StartEpoch
    EarlyStopping -->|Yes| End["Training Complete"]
    
    TrainEpoch --> IterData
    IterData --> ToDevice
    ToDevice --> Forward
    Forward --> UseAMP
    UseAMP -->|Yes| ScaleLoss
    UseAMP -->|No| NormalBwd
    ScaleLoss --> AccumCheck
    NormalBwd --> AccumCheck
    AccumCheck -->|Yes| ClipGrad
    AccumCheck -->|No| IterData
    ClipGrad --> OptStep
    OptStep --> OptZero
    OptZero --> ReportStats
    ReportStats --> IterData
```

**Sources:** [espnet2/train/trainer.py:181-467]()

---

## Inference Pipeline

### Speech2Text Class

The `Speech2Text` class in `espnet2/bin/asr_inference.py` provides the main inference interface:

```mermaid
graph TB
    subgraph "Initialization"
        Init["Speech2Text.__init__()"]
        LoadASR["Load ASR model from checkpoint<br/>ASRTask.build_model_from_file()"]
        LoadLM["Load Language Model (optional)"]
        LoadNgram["Load N-gram Model (optional)"]
        BuildBeamSearch["Build BeamSearch/BeamSearchTransducer"]
        BuildTokenizer["Build Tokenizer & Converter"]
    end
    
    subgraph "Inference Call"
        Call["Speech2Text.__call__(speech)"]
        PrepBatch["Prepare batch:<br/>speech.unsqueeze(0)"]
        ToDevice["to_device(batch, device)"]
        Encode["asr_model.encode(**batch)<br/>returns enc, enc_olens"]
        DecodeSingle["_decode_single_sample(enc[0])"]
    end
    
    subgraph "Decoding Branch"
        CheckType{"Decoder Type?"}
        TransducerDec["beam_search_transducer(enc)<br/>RNN-T decoding"]
        HFDec["hugging_face_model.generate()<br/>HF Transformers"]
        StandardDec["beam_search(enc)<br/>Standard beam search"]
    end
    
    subgraph "Beam Search"
        BeamInit["Initialize beam with <sos>"]
        BeamLoop["For each time step"]
        ScoreCTC["CTCPrefixScorer.score()"]
        ScoreLM["LM.score()"]
        ScoreAtt["Decoder.score()"]
        CombineScores["Weighted sum of scores"]
        SelectBest["Select top-k hypotheses"]
        CheckEnd{"End condition?"}
    end
    
    Output["Return:<br/>List[(text, tokens, token_int, hyp)]"]
    
    Init --> LoadASR
    LoadASR --> LoadLM
    LoadLM --> LoadNgram
    LoadNgram --> BuildBeamSearch
    BuildBeamSearch --> BuildTokenizer
    
    Call --> PrepBatch
    PrepBatch --> ToDevice
    ToDevice --> Encode
    Encode --> DecodeSingle
    
    DecodeSingle --> CheckType
    CheckType -->|Transducer| TransducerDec
    CheckType -->|HuggingFace| HFDec
    CheckType -->|Standard| StandardDec
    
    StandardDec --> BeamInit
    BeamInit --> BeamLoop
    BeamLoop --> ScoreCTC
    BeamLoop --> ScoreLM
    BeamLoop --> ScoreAtt
    ScoreCTC --> CombineScores
    ScoreLM --> CombineScores
    ScoreAtt --> CombineScores
    CombineScores --> SelectBest
    SelectBest --> CheckEnd
    CheckEnd -->|No| BeamLoop
    CheckEnd -->|Yes| Output
    
    TransducerDec --> Output
    HFDec --> Output
```

**Sources:** [espnet2/bin/asr_inference.py:75-687]()

### Beam Search Scorer Interface

The beam search uses multiple scorers that implement the `ScorerInterface`:

| Scorer | Class | Purpose | Weight Parameter |
|--------|-------|---------|------------------|
| Decoder | `decoder` (from model) | Attention-based scoring | `1.0 - ctc_weight` |
| CTC | `CTCPrefixScorer` | CTC prefix probability | `ctc_weight` |
| LM | `lm.lm` | Language model | `lm_weight` |
| N-gram | `NgramFullScorer`/`NgramPartScorer` | N-gram LM | `ngram_weight` |
| Length Bonus | `LengthBonus` | Encourage longer outputs | `penalty` |

**Sources:** [espnet2/bin/asr_inference.py:146-396](), [espnet/nets/beam_search.py]()

---

## Loss Functions and Training Objectives

### Hybrid CTC-Attention Loss

The most common training approach combines CTC and attention losses:

```
total_loss = ctc_weight × CTC_loss + (1 - ctc_weight) × attention_loss
```

Where:
- `ctc_weight` (α) ∈ [0.0, 1.0] controls the balance
- `ctc_weight = 1.0`: Pure CTC mode
- `ctc_weight = 0.0`: Pure attention mode  
- `ctc_weight = 0.3-0.5`: Typical hybrid configuration

**Implementation:**

```mermaid
graph TB
    subgraph "CTC Loss Calculation"
        CTCInput["CTC Input:<br/>encoder_out: (B, T, enc_dim)<br/>text: (B, L)"]
        CTCLinear["Linear layer: enc_dim -> vocab_size"]
        CTCLogSoftmax["Log softmax"]
        CTCLoss["torch.nn.CTCLoss<br/>or warpctc_pytorch.CTCLoss"]
        CTCOutput["CTC Loss: scalar"]
    end
    
    subgraph "Attention Loss Calculation"
        AttInput["Attention Input:<br/>encoder_out: (B, T, enc_dim)<br/>text: (B, L)"]
        AddSOSEOS["add_sos_eos(text)<br/>Prepend <sos>, append <eos>"]
        DecoderFwd["decoder.forward()<br/>Teacher forcing"]
        AttLogits["Logits: (B, L, vocab_size)"]
        LabelSmooth["LabelSmoothingLoss<br/>lsm_weight parameter"]
        AttOutput["Attention Loss: scalar"]
    end
    
    subgraph "Loss Combination"
        WeightCTC["loss_ctc × ctc_weight"]
        WeightAtt["loss_att × (1 - ctc_weight)"]
        FinalLoss["total_loss = weighted sum"]
    end
    
    CTCInput --> CTCLinear
    CTCLinear --> CTCLogSoftmax
    CTCLogSoftmax --> CTCLoss
    CTCLoss --> CTCOutput
    
    AttInput --> AddSOSEOS
    AddSOSEOS --> DecoderFwd
    DecoderFwd --> AttLogits
    AttLogits --> LabelSmooth
    LabelSmooth --> AttOutput
    
    CTCOutput --> WeightCTC
    AttOutput --> WeightAtt
    WeightCTC --> FinalLoss
    WeightAtt --> FinalLoss
```

**Sources:** [espnet2/asr/espnet_model.py:488-555]()

### Intermediate CTC

Intermediate CTC applies CTC loss at intermediate encoder layers to improve convergence:

```
interctc_loss = interctc_weight × Σ CTC_loss(intermediate_layer_output)
total_loss += interctc_loss
```

This is enabled when `interctc_weight > 0.0` and `encoder.interctc_layer_idx` is specified.

**Sources:** [espnet2/asr/espnet_model.py:280-318]()

### Transducer Loss

For transducer models, RNN-T loss is used:

```python
# From espnet2/asr/espnet_model.py
self.criterion_transducer = RNNTLoss(
    blank=self.blank_id,
    fastemit_lambda=0.0,
)
```

Supports standard RNN-T and multi-blank variants.

**Sources:** [espnet2/asr/espnet_model.py:127-164]()

---

## ESPnet1 ASR System

### Architecture Comparison

| Aspect | ESPnet1 | ESPnet2 |
|--------|---------|---------|
| Main Module | `espnet.asr.pytorch_backend.asr` | `espnet2.tasks.asr.ASRTask` |
| Training Entry | `train()` function | `Trainer.run()` method |
| Model Definition | `E2E` class in various files | `ESPnetASRModel` |
| Config System | Command-line arguments | YAML config + ClassChoices |
| Data Format | JSON with Kaldi scp files | Same, with optional Lhotse |
| Updater | `CustomUpdater` (Chainer-style) | `Trainer` (pure PyTorch) |
| Evaluator | `CustomEvaluator` | Built into `Trainer` |
| DDP Support | Basic via `--use-ddp` | Advanced with ShardedDDP |

**Sources:** [espnet/asr/pytorch_backend/asr.py:1-1450](), [espnet2/tasks/asr.py](), [espnet2/train/trainer.py]()

### ESPnet1 Training Flow

```mermaid
graph TB
    subgraph "ESPnet1 Training"
        Args["Parse arguments<br/>get_parser()"]
        LoadData["Load train/valid JSON"]
        BuildModel["Build model from args<br/>dynamic_import(args.model_module)"]
        SetupOpt["Setup optimizer<br/>adadelta/adam/noam"]
        Converter["CustomConverter<br/>Batch conversion"]
        MakeBatch["make_batchset()<br/>Variable length batching"]
        Iterator["ChainerDataLoader"]
        Updater["CustomUpdater<br/>Training step logic"]
        ChainerTrainer["chainer.training.Trainer"]
        Evaluator["CustomEvaluator"]
        Extensions["Extensions:<br/>snapshot, PlotAttention, etc."]
        Run["trainer.run()"]
    end
    
    Args --> LoadData
    LoadData --> BuildModel
    BuildModel --> SetupOpt
    SetupOpt --> Converter
    Converter --> MakeBatch
    MakeBatch --> Iterator
    Iterator --> Updater
    Updater --> ChainerTrainer
    ChainerTrainer --> Evaluator
    ChainerTrainer --> Extensions
    Extensions --> Run
```

**Sources:** [espnet/asr/pytorch_backend/asr.py:471-1031]()

---

## Configuration Examples

### Basic Hybrid CTC-Attention ASR

```yaml
# Typical configuration for Conformer-based ASR
# In practice, passed via --config to espnet2/bin/asr_train.py

# Model components
encoder: conformer
encoder_conf:
    output_size: 256
    attention_heads: 4
    linear_units: 2048
    num_blocks: 12
    dropout_rate: 0.1
    
decoder: transformer
decoder_conf:
    attention_heads: 4
    linear_units: 2048
    num_blocks: 6
    
# Loss configuration
ctc_weight: 0.3  # 30% CTC, 70% attention
lsm_weight: 0.1  # Label smoothing

# Frontend
frontend: default
frontend_conf:
    n_fft: 512
    hop_length: 128
    
specaug: specaug
specaug_conf:
    apply_time_warp: true
    time_warp_window: 5
    time_mask_width_range: [0, 30]
    freq_mask_width_range: [0, 27]
    num_time_mask: 2
    num_freq_mask: 2
```

**Sources:** Configuration structure from [espnet2/tasks/asr.py:447-694]()

### Transducer ASR Configuration

```yaml
# RNN-T configuration
model: espnet  # ESPnetASRModel supports transducers

encoder: conformer
decoder: transducer  # TransducerDecoder
decoder_conf:
    rnn_type: lstm
    num_layers: 1
    hidden_size: 256

# Joint network for RNN-T
joint_net_conf:
    joint_space_size: 512

# No attention decoder, pure transducer
ctc_weight: 0.0  # Not used in pure transducer
```

**Sources:** [espnet2/asr/decoder/transducer_decoder.py](), [espnet2/asr_transducer/joint_network.py]()

---

## Key Classes and Functions Reference

### Core Classes

| Class | File Path | Purpose |
|-------|-----------|---------|
| `ASRTask` | [espnet2/tasks/asr.py:218]() | Task factory for building ASR models |
| `ESPnetASRModel` | [espnet2/asr/espnet_model.py:46]() | Main ASR model implementation |
| `Speech2Text` | [espnet2/bin/asr_inference.py:75]() | Inference wrapper class |
| `CTC` | [espnet2/asr/ctc.py]() | CTC implementation |
| `TransformerDecoder` | [espnet2/asr/decoder/transformer_decoder.py]() | Transformer-based decoder |
| `ConformerEncoder` | [espnet2/asr/encoder/conformer_encoder.py]() | Conformer encoder |
| `BeamSearch` | [espnet/nets/beam_search.py]() | Beam search algorithm |
| `CTCPrefixScorer` | [espnet/nets/scorers/ctc.py]() | CTC prefix scoring for beam search |

### Key Functions

| Function | File Path | Purpose |
|----------|-----------|---------|
| `build_model()` | [espnet2/tasks/asr.py:447-694]() | Builds complete ASR model from args |
| `encode()` | [espnet2/asr/espnet_model.py:413-486]() | Encoder forward pass |
| `_calc_ctc_loss()` | [espnet2/asr/espnet_model.py:488-512]() | CTC loss calculation |
| `_calc_att_loss()` | [espnet2/asr/espnet_model.py:514-555]() | Attention loss calculation |
| `train_one_epoch()` | [espnet2/train/trainer.py:468-626]() | Single epoch training loop |

---

## Data Format

### Required Data Names

The `ASRTask.required_data_names()` method specifies mandatory inputs:

- **Training/Validation:** `("speech", "text")`
- **Inference:** `("speech",)`

**Sources:** [espnet2/tasks/asr.py:695-711]()

### Optional Data Names

Optional inputs include:
- `"lang_id"` - Language ID for multilingual models
- Auxiliary CTC task inputs (when configured)

**Sources:** [espnet2/tasks/asr.py:713-723]()

### Data File Format

```bash
# wav.scp (Kaldi format)
utt_id_1 /path/to/audio1.wav
utt_id_2 /path/to/audio2.flac

# text
utt_id_1 THIS IS THE TRANSCRIPTION
utt_id_2 ANOTHER EXAMPLE TEXT

# utt2spk (optional)
utt_id_1 speaker_1
utt_id_2 speaker_2
```

These files are processed by `ESPnetDataset` which handles loading and batching.

**Sources:** [espnet2/train/dataset.py:184-800]()

---

## Training Script Usage

### ESPnet2 Training Command

```bash
python espnet2/bin/asr_train.py \
    --config conf/train_asr.yaml \
    --train_data_path_and_name_and_type dump/train/wav.scp,speech,sound \
    --train_data_path_and_name_and_type dump/train/text,text,text \
    --valid_data_path_and_name_and_type dump/valid/wav.scp,speech,sound \
    --valid_data_path_and_name_and_type dump/valid/text,text,text \
    --output_dir exp/asr_train_conformer
```

**Sources:** [espnet2/bin/asr_train.py]() (references main training entry point)

### ESPnet2 Inference Command

```bash
python espnet2/bin/asr_inference.py \
    --asr_train_config exp/asr_train_conformer/config.yaml \
    --asr_model_file exp/asr_train_conformer/valid.acc.ave.pth \
    --lm_train_config exp/lm_train/config.yaml \
    --lm_file exp/lm_train/valid.loss.best.pth \
    --data_path_and_name_and_type dump/test/wav.scp,speech,sound \
    --key_file dump/test/utt2spk \
    --result_dir exp/asr_train_conformer/decode_test
```

**Sources:** [espnet2/bin/asr_inference.py:689-1050]()

---

## Summary

The ESPnet ASR system provides a comprehensive, modular framework for speech recognition:

1. **Task System**: `ASRTask` acts as a factory to build models from configuration using `ClassChoices`
2. **Model Architecture**: `ESPnetASRModel` supports multiple paradigms (CTC, attention, hybrid, transducer)
3. **Training**: Managed by `Trainer` with support for DDP, mixed precision, and gradient accumulation
4. **Inference**: `Speech2Text` class provides high-level API with beam search and LM integration
5. **Flexibility**: Extensive component choices for encoder, decoder, frontend, and training objectives

The system is designed for both research experimentation (through easy component swapping) and production deployment (through model export and inference optimization).

---

