<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/SALMONN · page 6 Quality Assessment · fetched 2026-12-09 -->

# Quality Assessment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quality_assessment/data_scripts/generate_bvcc_data.py](quality_assessment/data_scripts/generate_bvcc_data.py)
- [quality_assessment/data_scripts/generate_nisqa_data.py](quality_assessment/data_scripts/generate_nisqa_data.py)
- [quality_assessment/data_scripts/generate_somos_data.py](quality_assessment/data_scripts/generate_somos_data.py)
- [quality_assessment/data_scripts/generate_voxsim_data.py](quality_assessment/data_scripts/generate_voxsim_data.py)
- [quality_assessment/prompts/test_prompts.json](quality_assessment/prompts/test_prompts.json)
- [quality_assessment/prompts/train_prompts.json](quality_assessment/prompts/train_prompts.json)

</details>



## Purpose and Scope

The Quality Assessment system in SALMONN evaluates the model's ability to accurately assess speech and audio quality, serving as both an evaluation benchmark and a demonstration of SALMONN's audio understanding capabilities. This system provides standardized methods to measure the model's performance on Mean Opinion Score (MOS) evaluations, speaker similarity assessments, and comparative (AB) testing of speech samples.

For information about benchmarking video-audio understanding capabilities, see [SAVEBench](#7).

Sources: [quality_assessment/data_scripts/generate_nisqa_data.py](), [quality_assessment/data_scripts/generate_bvcc_data.py](), [quality_assessment/data_scripts/generate_somos_data.py](), [quality_assessment/data_scripts/generate_voxsim_data.py](), [quality_assessment/prompts/test_prompts.json](), [quality_assessment/prompts/train_prompts.json]()

## System Overview

The Quality Assessment framework consists of dataset preparation scripts and specialized prompting templates that enable SALMONN to perform various speech quality evaluation tasks.

### Quality Assessment Framework Architecture

```mermaid
flowchart TD
    subgraph "Quality Assessment System"
        subgraph "Dataset Generation"
            nisqa["generate_nisqa_data.py"]
            bvcc["generate_bvcc_data.py"]
            somos["generate_somos_data.py"]
            voxsim["generate_voxsim_data.py"]
        end

        subgraph "Prompt Templates"
            test["test_prompts.json"]
            train["train_prompts.json"]
        end

        subgraph "Evaluation Tasks"
            mos["MOS Evaluation"]
            spk["Speaker Similarity"]
            ab["AB Testing"]
        end

        nisqa --> mos
        bvcc --> mos
        somos --> mos
        somos --> ab
        voxsim --> spk

        test --> mos
        test --> spk
        test --> ab
        train --> mos
        train --> spk
        train --> ab
    end

    SALMONN["SALMONN Model"] --- "Quality Assessment System"
```

Sources: [quality_assessment/data_scripts/generate_nisqa_data.py](), [quality_assessment/data_scripts/generate_bvcc_data.py](), [quality_assessment/data_scripts/generate_somos_data.py](), [quality_assessment/data_scripts/generate_voxsim_data.py](), [quality_assessment/prompts/test_prompts.json](), [quality_assessment/prompts/train_prompts.json]()

## Evaluation Tasks

The Quality Assessment system supports three main types of evaluation tasks:

### MOS Evaluation

Mean Opinion Score (MOS) evaluation tasks measure the model's ability to assess the overall quality of speech samples on a scale (typically 1-5), mirroring human subjective quality ratings.

```mermaid
graph TD
    subgraph "MOS Evaluation Tasks"
        A["mos_evaluation_description"] --> D["Descriptive Quality Assessment"]
        B["mos_evaluation_onlyscore"] --> E["Numeric Score Only"]
        C["Dataset-specific MOS"] --> F["NISQA standards"]
        C --> G["SOMOS standards"]
        C --> H["BVCC standards"]
    end
```

Types of MOS evaluations:
- **Descriptive evaluation**: Provides natural language descriptions of speech quality aspects
- **Score-only evaluation**: Outputs only a numeric quality score
- **Dataset-specific evaluations**: Evaluations tailored to specific dataset standards (NISQA, SOMOS, BVCC)

Sources: [quality_assessment/prompts/test_prompts.json:2-8](), [quality_assessment/prompts/train_prompts.json:2-26]()

### Speaker Similarity Evaluation

Speaker similarity evaluation measures the model's ability to compare voice characteristics between two speakers and determine their similarity level.

```mermaid
graph LR
    A["spk_evaluation_onlyscore"] --> B["VoxSim Dataset"]
    B --> C["Speaker Similarity Score"]
```

Sources: [quality_assessment/data_scripts/generate_voxsim_data.py](), [quality_assessment/prompts/test_prompts.json:5](), [quality_assessment/prompts/train_prompts.json:33-35]()

### AB Testing

AB testing evaluates the model's ability to compare two speech samples and determine which one has better quality.

```mermaid
graph LR
    A["mos_ABtest"] --> B["SOMOS Dataset"]
    B --> C["Comparative Quality Assessment"]
```

Sources: [quality_assessment/data_scripts/generate_somos_data.py:15-76](), [quality_assessment/prompts/test_prompts.json:5](), [quality_assessment/prompts/train_prompts.json:27-32]()

## Prompt Templates

The Quality Assessment system relies on specialized prompt templates to instruct the model on how to perform each evaluation task.

### Test Prompts

Test prompts are concise instructions used during evaluation to direct the model to perform specific quality assessment tasks.

Example test prompts:
- MOS Description: `<Speech><SpeechHere></Speech> Please evaluate the quality of the speech sample.`
- Speaker Similarity: `<Speech><SpeechHere></Speech> Please give a score of the speaker similarity of the voices in the audio.`

Sources: [quality_assessment/prompts/test_prompts.json]()

### Training Prompts

Training prompts provide a variety of instruction phrasings for each task type to improve the model's generalization capabilities.

Example training prompts for MOS evaluation:
```
[
    "<Speech><SpeechHere></Speech> Please evaluate the quality of the speech sample.",
    "<Speech><SpeechHere></Speech> Could you please evaluate the quality of this speech sample?",
    "<Speech><SpeechHere></Speech> Give me an assessment of the quality of this speech sample."
]
```

Sources: [quality_assessment/prompts/train_prompts.json]()

## Dataset Generation

The Quality Assessment system includes scripts for generating evaluation data from four primary datasets: NISQA, BVCC, SOMOS, and VoxCeleb (for speaker similarity).

### Dataset Generation Process

```mermaid
flowchart TD
    subgraph "Dataset Generation Process"
        input["Input Datasets"] --> scripts["Data Generation Scripts"]
        scripts --> output["JSON Annotation Files"]
        scripts --> tasks["Task Assignment"]
        tasks --> prompts["Prompt Selection"]
        output --> evaluation["Evaluation Data"]
    end
    
    subgraph "Input Datasets"
        nisqa_data["NISQA Dataset"]
        bvcc_data["BVCC Dataset"]
        somos_data["SOMOS Dataset"]
        voxceleb_data["VoxCeleb Dataset"]
    end
    
    subgraph "Data Generation Scripts"
        gen_nisqa["generate_nisqa_data.py"]
        gen_bvcc["generate_bvcc_data.py"]
        gen_somos["generate_somos_data.py"]
        gen_voxsim["generate_voxsim_data.py"]
    end
    
    nisqa_data --> gen_nisqa
    bvcc_data --> gen_bvcc
    somos_data --> gen_somos
    voxceleb_data --> gen_voxsim
```

Sources: [quality_assessment/data_scripts/generate_nisqa_data.py](), [quality_assessment/data_scripts/generate_bvcc_data.py](), [quality_assessment/data_scripts/generate_somos_data.py](), [quality_assessment/data_scripts/generate_voxsim_data.py]()

## Dataset Details

### NISQA Dataset

The NISQA (Non-Intrusive Speech Quality Assessment) dataset is used for comprehensive speech quality evaluation, including multiple quality dimensions:

- Background noise assessment
- Coloration (spectral distortion)
- Discontinuity assessment
- Overall quality evaluation

The data generation script ([generate_nisqa_data.py]()) creates two types of evaluation data:
1. Description-based assessments with natural language descriptions of quality aspects
2. Score-only assessments with just numeric quality ratings

Example templates used for natural language description:
- Coloration/Distortion: "The speech sample is {very/fairly/somewhat/slightly/not} distorted and {discontinuous/smooth/fluent}."
- Noise: "The background noise is {very intrusive/somewhat intrusive/noticeable but not intrusive/slightly noticeable/not noticeable}."
- Overall: "The overall quality of the speech sample is {bad/poor/fair/good/excellent}."

Sources: [quality_assessment/data_scripts/generate_nisqa_data.py]()

### BVCC Dataset

The BVCC (ByteVoice Corpus Collection) dataset is used for MOS evaluations, focused solely on score-only assessments.

The data generation script ([generate_bvcc_data.py]()) creates JSON annotation files with paths to audio samples and corresponding quality scores.

Sources: [quality_assessment/data_scripts/generate_bvcc_data.py]()

### SOMOS Dataset

The SOMOS (Speech Overall MOS) dataset is used for two types of evaluations:
1. Score-only MOS evaluations
2. AB testing (comparative quality assessments)

For AB testing, the script pairs speech samples with different quality levels and generates prompts asking which sample has better quality.

Example AB test response templates:
- "The first is better."
- "The latter is better."
- "It's a tie."

Sources: [quality_assessment/data_scripts/generate_somos_data.py]()

### VoxSim Dataset

The VoxSim dataset, derived from VoxCeleb, is used for speaker similarity evaluations. The data generation script ([generate_voxsim_data.py]()) creates pairs of speech samples from the same or different speakers and assigns similarity scores.

Sources: [quality_assessment/data_scripts/generate_voxsim_data.py]()

## Data Format

All dataset generation scripts produce JSON annotation files with a common structure:

```json
{
  "annotation": [
    {
      "path": "/path/to/audio/file.wav",
      "task": "task_type",
      "text": "expected response",
      "expand_wav": ["/path/to/second/audio.wav"]  // for tasks requiring multiple audio files
    }
  ]
}
```

The `task` field specifies the evaluation type (e.g., `mos_evaluation_description`, `spk_evaluation_onlyscore`, `mos_ABtest`), which corresponds to the prompt templates defined in the test and training prompt files.

Sources: [quality_assessment/data_scripts/generate_nisqa_data.py:31-44](), [quality_assessment/data_scripts/generate_bvcc_data.py:11-29](), [quality_assessment/data_scripts/generate_somos_data.py:78-98](), [quality_assessment/data_scripts/generate_voxsim_data.py:10-36]()

## Integration with SALMONN

### Quality Assessment Evaluation Flow

```mermaid
sequenceDiagram
    participant Audio as "Audio Sample(s)"
    participant SALMONN as "SALMONN Model"
    participant Prompt as "Quality Assessment Prompt"
    participant Response as "Quality Assessment Response"
    
    Audio->>SALMONN: Input audio sample(s)
    Prompt->>SALMONN: Task-specific prompt
    SALMONN->>Response: Generate quality assessment
    Note over Response: Score or comparative judgment
```

The quality assessment evaluation workflow:
1. One or more audio samples are provided to the SALMONN model
2. A task-specific prompt template instructs the model on what type of quality assessment to perform
3. The model generates a response containing either a quality score or a comparative judgment
4. This response is compared against the expected output (ground truth) for evaluation

Sources: [quality_assessment/prompts/test_prompts.json](), [quality_assessment/prompts/train_prompts.json]()

## Conclusion

The Quality Assessment system provides a comprehensive framework for evaluating SALMONN's ability to understand and assess speech quality, matching human perceptual judgments. By leveraging multiple datasets and evaluation tasks, it enables thorough benchmarking of the model's audio processing capabilities across different dimensions of speech quality.

---

