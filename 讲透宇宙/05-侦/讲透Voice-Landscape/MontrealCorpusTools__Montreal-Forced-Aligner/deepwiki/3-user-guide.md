<!-- source: DeepWiki mcp.deepwiki.com · repo MontrealCorpusTools/Montreal-Forced-Aligner · page 3 User Guide · fetched 2026-12-09 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/changelog/changelog_2.2.rst](docs/source/changelog/changelog_2.2.rst)
- [montreal_forced_aligner/command_line/adapt.py](montreal_forced_aligner/command_line/adapt.py)
- [montreal_forced_aligner/command_line/align.py](montreal_forced_aligner/command_line/align.py)
- [montreal_forced_aligner/command_line/create_segments.py](montreal_forced_aligner/command_line/create_segments.py)
- [montreal_forced_aligner/command_line/diarize_speakers.py](montreal_forced_aligner/command_line/diarize_speakers.py)
- [montreal_forced_aligner/command_line/mfa.py](montreal_forced_aligner/command_line/mfa.py)
- [montreal_forced_aligner/command_line/train_dictionary.py](montreal_forced_aligner/command_line/train_dictionary.py)
- [montreal_forced_aligner/command_line/train_ivector_extractor.py](montreal_forced_aligner/command_line/train_ivector_extractor.py)
- [montreal_forced_aligner/command_line/transcribe.py](montreal_forced_aligner/command_line/transcribe.py)
- [montreal_forced_aligner/command_line/validate.py](montreal_forced_aligner/command_line/validate.py)
- [montreal_forced_aligner/data.py](montreal_forced_aligner/data.py)
- [montreal_forced_aligner/exceptions.py](montreal_forced_aligner/exceptions.py)
- [montreal_forced_aligner/helper.py](montreal_forced_aligner/helper.py)
- [montreal_forced_aligner/utils.py](montreal_forced_aligner/utils.py)
- [tests/test_commandline_align.py](tests/test_commandline_align.py)

</details>



This document provides comprehensive guidance for end users of the Montreal Forced Aligner (MFA) command-line interface. It covers all available CLI operations, common workflows, configuration options, and best practices for achieving reliable speech-text alignment results.

For system architecture details, see [System Architecture](#2). For information about extending or contributing to MFA, see [Development Guide](#6).

## Overview

MFA provides a unified command-line interface through the `mfa` command, which dispatches to specialized sub-commands for different workflows. The system follows a modular architecture where each command corresponds to a specific class that handles the underlying processing.

### Core Command Structure

The main entry point [`montreal_forced_aligner/command_line/mfa.py:113-167`]() defines the central `mfa_cli` function that orchestrates all operations. Commands are organized into functional categories:

```mermaid
graph TD
    subgraph "MFA CLI Entry Point"
        mfa_cli["mfa_cli()"]
    end
    
    subgraph "Core Alignment Commands"
        align_corpus_cli["align_corpus_cli"]
        align_one_cli["align_one_cli"]
        validate_corpus_cli["validate_corpus_cli"]
    end
    
    subgraph "Training Commands"
        train_acoustic_model_cli["train_acoustic_model_cli"]
        train_g2p_cli["train_g2p_cli"]
        train_dictionary_cli["train_dictionary_cli"]
        train_ivector_cli["train_ivector_cli"]
    end
    
    subgraph "Transcription Commands"
        transcribe_corpus_cli["transcribe_corpus_cli"]
        transcribe_speechbrain_cli["transcribe_speechbrain_cli"]
        transcribe_whisper_cli["transcribe_whisper_cli"]
    end
    
    subgraph "Model Management"
        model_cli["model_cli"]
        adapt_model_cli["adapt_model_cli"]
    end
    
    subgraph "Utility Commands"
        g2p_cli["g2p_cli"]
        configure_cli["configure_cli"]
        server_cli["server_cli"]
        history_cli["history_cli"]
    end
    
    mfa_cli --> align_corpus_cli
    mfa_cli --> align_one_cli
    mfa_cli --> validate_corpus_cli
    mfa_cli --> train_acoustic_model_cli
    mfa_cli --> train_g2p_cli
    mfa_cli --> train_dictionary_cli
    mfa_cli --> train_ivector_cli
    mfa_cli --> transcribe_corpus_cli
    mfa_cli --> transcribe_speechbrain_cli
    mfa_cli --> transcribe_whisper_cli
    mfa_cli --> model_cli
    mfa_cli --> adapt_model_cli
    mfa_cli --> g2p_cli
    mfa_cli --> configure_cli
    mfa_cli --> server_cli
    mfa_cli --> history_cli
```

Sources: [`montreal_forced_aligner/command_line/mfa.py:180-205`]()

### Command-to-Class Mapping

Each CLI command delegates to a corresponding worker class that implements the core functionality:

```mermaid
graph LR
    subgraph "CLI Commands"
        align["align_corpus_cli"]
        validate["validate_corpus_cli"]
        transcribe["transcribe_corpus_cli"]
        train_acoustic["train_acoustic_model_cli"]
        adapt["adapt_model_cli"]
        train_dict["train_dictionary_cli"]
        diarize["diarize_speakers_cli"]
    end
    
    subgraph "Worker Classes"
        PretrainedAligner["PretrainedAligner"]
        TrainingValidator["TrainingValidator"]
        PretrainedValidator["PretrainedValidator"]
        Transcriber["Transcriber"]
        TrainableAligner["TrainableAligner"]
        AdaptingAligner["AdaptingAligner"]
        DictionaryTrainer["DictionaryTrainer"]
        SpeakerDiarizer["SpeakerDiarizer"]
    end
    
    align --> PretrainedAligner
    validate --> TrainingValidator
    validate --> PretrainedValidator
    transcribe --> Transcriber
    train_acoustic --> TrainableAligner
    adapt --> AdaptingAligner
    train_dict --> DictionaryTrainer
    diarize --> SpeakerDiarizer
```

Sources: [`montreal_forced_aligner/command_line/align.py:113`](), [`montreal_forced_aligner/command_line/validate.py:131-142`](), [`montreal_forced_aligner/command_line/transcribe.py:124`]()

## Common Workflows

### Corpus Alignment

The primary MFA workflow aligns audio files with their corresponding text transcriptions using a pronunciation dictionary and acoustic model.

#### Basic Alignment Command

```bash
mfa align corpus_directory dictionary.txt acoustic_model.zip output_directory
```

The `align` command is implemented in [`montreal_forced_aligner/command_line/align.py:22-165`]() and accepts these core arguments:

| Argument | Type | Description |
|----------|------|-------------|
| `corpus_directory` | Path | Directory containing audio and text files |
| `dictionary_path` | Path/String | Pronunciation dictionary file or model name |
| `acoustic_model_path` | Path/String | Acoustic model file or model name |
| `output_directory` | Path | Directory for alignment outputs |

#### Alignment Options

| Option | Default | Description |
|--------|---------|-------------|
| `--config_path` | None | YAML configuration file path |
| `--speaker_characters` | "0" | Characters from filename for speaker ID |
| `--audio_directory` | None | Separate audio directory root |
| `--output_format` | "long_textgrid" | Output format: `long_textgrid`, `short_textgrid`, `json`, `csv` |
| `--include_original_text` | False | Include original text in output |
| `--fine_tune` | False | Enable fine-tuning stage |

Sources: [`montreal_forced_aligner/command_line/align.py:40-91`]()

#### Example Usage

```bash
# Basic alignment with pretrained models
mfa align my_corpus english_us_arpa english_us_arpa alignments

# Alignment with custom configuration
mfa align my_corpus custom_dict.txt custom_model.zip alignments --config_path config.yaml

# Fine-tuned alignment with evaluation
mfa align my_corpus dict.txt model.zip alignments --fine_tune --reference_directory reference_alignments
```

Sources: [`tests/test_commandline_align.py:198-234`]()

### Corpus Validation

Validation helps diagnose corpus issues before running alignment or training workflows.

#### Validation Command Structure

```bash
mfa validate corpus_directory dictionary_path [acoustic_model_path] --output_directory validation_output
```

The validation system uses different classes based on whether an acoustic model is provided:

- `PretrainedValidator`: When acoustic model provided [`montreal_forced_aligner/command_line/validate.py:131-136`]()
- `TrainingValidator`: Without acoustic model [`montreal_forced_aligner/command_line/validate.py:138-142`]()

#### Validation Options

| Option | Description |
|--------|-------------|
| `--ignore_acoustics` | Skip acoustic feature validation |
| `--test_transcriptions` | Test transcription accuracy with language models |
| `--phone_groups_path` | Path to phone grouping configuration |
| `--rules_path` | Path to phonological rules configuration |

Sources: [`montreal_forced_aligner/command_line/validate.py:89-102`]()

### Speech Transcription

MFA provides multiple transcription backends for converting audio to text without requiring existing transcriptions.

#### Standard Transcription

Uses MFA's Kaldi-based pipeline with acoustic model, language model, and pronunciation dictionary:

```bash
mfa transcribe corpus_directory dictionary.txt acoustic_model.zip language_model.arpa output_directory
```

#### Whisper Transcription

Direct integration with OpenAI's Whisper model via faster-whisper:

```bash
mfa transcribe_whisper input_audio output_text --architecture base --language english
```

#### SpeechBrain Transcription

Uses SpeechBrain's pretrained ASR models:

```bash
mfa transcribe_speechbrain corpus_directory arabic output_directory --architecture wav2vec2
```

Sources: [`montreal_forced_aligner/command_line/transcribe.py:29-144`](), [`montreal_forced_aligner/command_line/transcribe.py:248-368`](), [`montreal_forced_aligner/command_line/transcribe.py:146-245`]()

### Model Training

#### Acoustic Model Training

```bash
mfa train_acoustic_model corpus_directory dictionary.txt output_model.zip
```

#### G2P Model Training

```bash
mfa train_g2p dictionary.txt output_g2p_model.zip
```

#### Dictionary Training

Calculates pronunciation probabilities from alignment data:

```bash
mfa train_dictionary corpus_directory dictionary.txt acoustic_model.zip output_directory
```

Sources: [`montreal_forced_aligner/command_line/train_dictionary.py:19-92`]()

## Configuration System

### Configuration Sources

MFA uses a hierarchical configuration system that combines:

1. Built-in defaults
2. Configuration files (YAML/JSON)
3. Command-line arguments
4. Environment variables

The configuration loading occurs in [`montreal_forced_aligner/command_line/mfa.py:124`]() via `config.load_configuration()`.

### Configuration File Format

Configuration files use YAML or JSON format and can specify parameters for any MFA component:

```yaml
# Alignment configuration
beam: 100
retry_beam: 400
uses_speaker_adaptation: true

# Feature configuration
features:
  type: mfcc
  low_frequency: 20
  high_frequency: 7800
  num_mel_bins: 23
  uses_deltas: true
  uses_delta_deltas: true

# Database configuration
use_postgres: true
```

### Common Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `beam` | int | 10 | Beam size for alignment |
| `retry_beam` | int | 40 | Retry beam for failed alignments |
| `uses_speaker_adaptation` | bool | true | Enable speaker adaptation |
| `num_jobs` | int | 3 | Number of parallel jobs |
| `use_postgres` | bool | true | Use PostgreSQL backend |
| `clean` | bool | false | Clean temporary files |

Sources: [`montreal_forced_aligner/helper.py:95-119`]()

## Input and Output Formats

### Corpus Structure

MFA expects corpora to follow specific directory structures with paired audio and text files:

```
corpus/
├── speaker1/
│   ├── utterance1.wav
│   ├── utterance1.txt
│   ├── utterance2.wav
│   └── utterance2.txt
└── speaker2/
    ├── utterance3.wav
    └── utterance3.txt
```

### Supported Audio Formats

MFA handles various audio formats through its sound file detection system [`montreal_forced_aligner/data.py:316-322`]():

- WAV files (direct support)
- Formats requiring SoX preprocessing (MP3, FLAC, etc.)

### Text File Types

The system supports multiple text file formats [`montreal_forced_aligner/data.py:287-298`]():

- `.txt` and `.lab`: Plain text transcriptions
- `.TextGrid`: Praat TextGrid format (long and short)
- `.json`: JSON format annotations

### Dictionary Format

Pronunciation dictionaries follow this format:

```
WORD	W ER D
EXAMPLE	IH G Z AE M P AH L
PRONUNCIATION	P R AH N AH N S IY EY SH AH N
```

With optional pronunciation probabilities:

```
WORD	0.8	W ER D
WORD	0.2	W ER
```

Sources: [`montreal_forced_aligner/utils.py:148-209`]()

### Output Formats

Alignment results can be exported in multiple formats controlled by the `--output_format` option:

| Format | Extension | Description |
|--------|-----------|-------------|
| `long_textgrid` | `.TextGrid` | Praat's verbose TextGrid format |
| `short_textgrid` | `.TextGrid` | Praat's compact TextGrid format |  
| `json` | `.json` | JSON with timing and label information |
| `csv` | `.csv` | Comma-separated values format |

Sources: [`montreal_forced_aligner/command_line/align.py:71-74`]()

## Error Handling and Debugging

### Common Error Types

MFA implements a comprehensive exception hierarchy [`montreal_forced_aligner/exceptions.py:24-69`]():

| Exception Class | Purpose |
|-----------------|---------|
| `MFAError` | Base exception class |
| `ThirdpartyError` | Issues with Kaldi/OpenFst dependencies |
| `CorpusError` | Corpus loading and parsing problems |
| `DictionaryError` | Dictionary format and content issues |
| `AlignmentError` | Alignment process failures |
| `ModelError` | Model loading and validation problems |

### Debugging Options

Common debugging flags available across commands:

| Flag | Purpose |
|------|---------|
| `--debug` | Enable detailed logging |
| `--verbose` | Increase output verbosity |
| `--clean` | Clean temporary files before running |
| `--no_use_mp` | Disable multiprocessing for debugging |

### Log Files and History

MFA maintains execution history and detailed logs. The `ExitHooks` class [`montreal_forced_aligner/command_line/mfa.py:53-111`]() captures:

- Command execution time
- Exit codes and exceptions
- Full command arguments
- MFA version information

Access command history via:

```bash
mfa history
```

Sources: [`montreal_forced_aligner/command_line/mfa.py:84-108`]()

## Advanced Features

### Speaker Diarization

Cluster utterances by speaker using ivector extractors:

```bash
mfa diarize corpus_directory ivector_extractor.zip output_directory
```

Options include:
- `--cluster_type`: Algorithm choice (mfa, kmeans, hdbscan, etc.)
- `--expected_num_speakers`: Known speaker count
- `--classify/--cluster`: Classification vs. clustering mode

Sources: [`montreal_forced_aligner/command_line/diarize_speakers.py:17-125`]()

### Model Adaptation

Adapt existing acoustic models to new datasets:

```bash
mfa adapt corpus_directory dictionary.txt acoustic_model.zip adapted_model.zip
```

This creates a speaker-adapted version of the base model optimized for the target corpus.

Sources: [`montreal_forced_aligner/command_line/adapt.py:20-117`]()

### Segmentation

Create speech segments from long audio files:

```bash
# VAD-based segmentation
mfa segment_vad corpus_directory output_directory

# Transcription-guided segmentation  
mfa segment corpus_directory dictionary.txt acoustic_model.zip output_directory
```

Sources: [`montreal_forced_aligner/command_line/create_segments.py:19-158`]()

---

