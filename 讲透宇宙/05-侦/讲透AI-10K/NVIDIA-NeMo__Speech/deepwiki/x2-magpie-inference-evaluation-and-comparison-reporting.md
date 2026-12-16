<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · extra page Magpie Inference, Evaluation and Comparison Reporting · fetched 2026-11-19 -->

# Magpie Inference, Evaluation and Comparison Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tts/magpietts.rst](docs/source/tts/magpietts.rst)
- [examples/tts/evalset_config.json](examples/tts/evalset_config.json)
- [examples/tts/magpietts_inference.py](examples/tts/magpietts_inference.py)
- [nemo/collections/tts/data/text_to_speech_dataset.py](nemo/collections/tts/data/text_to_speech_dataset.py)
- [nemo/collections/tts/modules/magpietts_inference/__init__.py](nemo/collections/tts/modules/magpietts_inference/__init__.py)
- [nemo/collections/tts/modules/magpietts_inference/evaluate_generated_audio.py](nemo/collections/tts/modules/magpietts_inference/evaluate_generated_audio.py)
- [nemo/collections/tts/modules/magpietts_inference/evaluation.py](nemo/collections/tts/modules/magpietts_inference/evaluation.py)
- [nemo/collections/tts/modules/magpietts_inference/evaluation_config.py](nemo/collections/tts/modules/magpietts_inference/evaluation_config.py)
- [nemo/collections/tts/modules/magpietts_inference/inference.py](nemo/collections/tts/modules/magpietts_inference/inference.py)
- [nemo/collections/tts/modules/magpietts_inference/utils.py](nemo/collections/tts/modules/magpietts_inference/utils.py)
- [scripts/tts_comparison_report/reporting/components/boxplots.py](scripts/tts_comparison_report/reporting/components/boxplots.py)
- [scripts/tts_comparison_report/reporting/components/stat_tests.py](scripts/tts_comparison_report/reporting/components/stat_tests.py)
- [scripts/tts_comparison_report/reporting/constants.py](scripts/tts_comparison_report/reporting/constants.py)
- [scripts/tts_comparison_report/reporting/metrics/registry.py](scripts/tts_comparison_report/reporting/metrics/registry.py)
- [scripts/tts_comparison_report/reporting/metrics/specs.py](scripts/tts_comparison_report/reporting/metrics/specs.py)
- [scripts/tts_comparison_report/reporting/models.py](scripts/tts_comparison_report/reporting/models.py)
- [scripts/tts_comparison_report/reporting/storage.py](scripts/tts_comparison_report/reporting/storage.py)
- [tests/collections/tts/models/test_easy_magpietts_do_tts.py](tests/collections/tts/models/test_easy_magpietts_do_tts.py)
- [tests/collections/tts/modules/magpietts_inference/test_magpietts_inference.py](tests/collections/tts/modules/magpietts_inference/test_magpietts_inference.py)
- [tests/collections/tts/modules/magpietts_inference/test_precomputed_context_config.py](tests/collections/tts/modules/magpietts_inference/test_precomputed_context_config.py)

</details>



This page covers the inference, evaluation, and comparison reporting infrastructure for Magpie-TTS and EasyMagpie-TTS models within the NVIDIA NeMo Speech codebase. This includes model loading configuration (`nemo/collections/tts/modules/magpietts_inference/utils.py`), inference execution scripts (`examples/tts/magpietts_inference.py`), evaluation configuration and metrics calculation (`nemo/collections/tts/modules/magpietts_inference/evaluation_config.py`), and the automated comparison reporting pipeline (`scripts/tts_comparison_report`).

---

## 1. Model Loading and Inference Pipeline

The inference pipeline handles loading model checkpoints or NeMo archives, configuring inference parameters, and executing batch text-to-speech generation. 

### Model Loading Configuration

The `ModelLoadConfig` dataclass defines all parameters required to instantiate and configure a MagpieTTS or EasyMagpieTTS model from disk [nemo/collections/tts/modules/magpietts_inference/utils.py:133-157](). It supports two distinct loading modes:
1. **Checkpoint Mode**: Requires both `hparams_file` and `checkpoint_file` paths.
2. **NeMo Archive Mode**: Requires a single `.nemo` archive file (`nemo_file`).

```python
@dataclass
class ModelLoadConfig:
    hparams_file: Optional[str] = None
    checkpoint_file: Optional[str] = None
    nemo_file: Optional[str] = None
    codecmodel_path: Optional[str] = None
    legacy_codebooks: bool = False
    legacy_text_conditioning: bool = False
    hparams_from_wandb: bool = False
    phoneme_tokenizer_path: Optional[str] = None
    disable_cas_for_context_text: bool = False
```
[nemo/collections/tts/modules/magpietts_inference/utils.py:133-157]()

The validation logic ensures that either the checkpoint pair or the `.nemo` archive is explicitly specified [nemo/collections/tts/modules/magpietts_inference/utils.py:158-164]().

### Inference CLI Script and Runners

The entry point script `examples/tts/magpietts_inference.py` provides a Command Line Interface (CLI) supporting both encoder-decoder `MagpieTTS` and decoder-only `EasyMagpieTTS` models [examples/tts/magpietts_inference.py:16-55](). Model-specific behaviors (such as dataset construction and inference loops) are decoupled into dedicated runner classes like `MagpieInferenceRunner` and `EasyMagpieInferenceRunner` [nemo/collections/tts/modules/magpietts_inference/utils.py:44-52]() to avoid conditional branching in the main loop.

The core execution function `run_inference_and_evaluation` manages dataset iteration, repeat loops for confidence interval estimation, and distributed rank synchronization [examples/tts/magpietts_inference.py:106-171]().

### Diagram: Magpie Inference Data Flow

```mermaid
graph TD
    CLI["examples/tts/magpietts_inference.py"] --> Config["ModelLoadConfig"]
    Config --> Loader["load_magpie_model / load_easy_magpie_model"]
    Loader --> Runner["MagpieInferenceRunner / EasyMagpieInferenceRunner"]
    Runner --> Inference["BaseInferenceRunner.run_inference"]
    Inference --> Eval["evaluate_generated_audio_dir"]
    Eval --> Metrics["CSV & JSON Metrics Output"]

    sub_utils["nemo/collections/tts/modules/magpietts_inference/utils.py"]
    sub_inf["nemo/collections/tts/modules/magpietts_inference/inference.py"]
```
**Sources:** `examples/tts/magpietts_inference.py:106-171`, `nemo/collections/tts/modules/magpietts_inference/utils.py:133-164`

---

## 2. Evaluation Configuration and Generated Audio Metrics

Evaluation of generated audio compares predicted outputs against reference ground-truth audio and transcripts.

### Evaluation Configuration Schema

The `EvaluationConfig` dataclass specifies configuration options for automated speech recognition (ASR) transcription, speaker verification (SV), end-of-utterance (EoU) detection, and perceptual quality scoring [nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:45-92]().

```python
@dataclass
class EvaluationConfig:
    sv_model: str = "titanet"
    asr_model_name: str = "nvidia/parakeet-tdt-1.1b"
    asr_model_type: str = "nemo"
    eou_model_name: str = "facebook/wav2vec2-base-960h"
    language: str = "en"
    with_utmosv2: bool = True
    with_fcd: bool = True
    codec_model_path: str = None
    with_prosody_metrics: bool = False
    prosody_model_size: str = "small"
    strip_text_annotations_for_metrics: bool = False
    device: str = "cuda"
    asr_batch_size: int = 32
    eou_batch_size: int = 32
```
[nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:78-92]()

### Per-Dataset Evaluation Validation

To prevent silent misconfigurations during dataset-specific overrides, `validate_evalset_entry` enforces strict typing on keys such as `language`, `asr_model`, `strip_text_annotations_for_metrics`, and `precomputed_context_audio_embedding_key` [nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:94-114](). Recognized entry keys are strictly bounded by `EVALSET_ENTRY_KEYS` [nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:32-42]().

### Evaluated Metrics

The evaluation suite computes several categories of metrics:
- **Text Accuracy**: Character Error Rate (CER) and Word Error Rate (WER) computed via ASR transcription of generated audio.
- **Acoustic Similarity**: Structural Similarity Index Measure (SSIM) computed between predicted audio and ground truth or context audio.
- **Perceptual Quality**: UTMOSv2 for Mean Opinion Score (MOS) prediction.
- **Distribution Distance**: Fréchet Codec Distance (FCD) computed using codec embeddings when `with_fcd` is enabled [nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:57-60]().

**Sources:** `nemo/collections/tts/modules/magpietts_inference/evaluation_config.py:32-114`

---

## 3. Comparison Reporting Pipeline

The reporting package located under `scripts/tts_comparison_report` aggregates benchmark evaluation outputs across multiple models, runs statistical significance tests, and generates comparative tables and box plots.

### Storage Backends

Artifact retrieval is abstracted through the `BaseStorage` interface, allowing reports to read from local paths or remote SFTP servers [scripts/tts_comparison_report/reporting/storage.py:25-95]().
- `LocalStorage`: Wraps standard `pathlib.Path` operations for local filesystem access [scripts/tts_comparison_report/reporting/storage.py:96-128]().
- `SFTPStorage`: Implements remote file stat, directory iteration, and file streaming using Paramiko SFTP clients [scripts/tts_comparison_report/reporting/storage.py:129-196]().

### Benchmarks and Metric Registries

The constant registry `BENCHMARK_META` lists supported benchmark names along with their target language codes [scripts/tts_comparison_report/reporting/constants.py:21-66](). Metrics shown in evaluation summaries and statistical analysis are defined via `MetricsRegistry` and `DistributionMetricsRegistry` [scripts/tts_comparison_report/reporting/metrics/registry.py:18-38](). Each metric specification dictates rounding rules, scaling multipliers, winner directionality (`lower_is_better`), and axis ranges for plots [scripts/tts_comparison_report/reporting/metrics/specs.py:19-56]().

### Statistical Testing

Statistical comparison between a baseline model and a candidate model uses the Mann-Whitney U test (`scipy.stats.mannwhitneyu`) implemented in `_run_single_stat_test` [scripts/tts_comparison_report/reporting/components/stat_tests.py:35-74]().

```python
def _run_single_stat_test(
    baseline: list[float],
    candidate: list[float],
    lower_is_better: bool,
) -> tuple[Winner, _Alternative, float]:
    ...
    p_val_two_sided = mannwhitneyu(baseline, candidate, alternative="two-sided", method="auto").pvalue
    if p_val_two_sided >= _SIGNIFICANCE_LEVEL:
        return Winner.tie, _Alternative.two_sided, round(p_val_two_sided, P_VAL_ROUND_DIGITS)
    ...
```
[scripts/tts_comparison_report/reporting/components/stat_tests.py:35-74]()

The test determines whether distributions differ significantly ($p < 0.05$) and assigns a `Winner` (`baseline`, `candidate`, or `tie`) based on metric directionality [scripts/tts_comparison_report/reporting/components/stat_tests.py:53-74]().

### Box Plot Visualization

The `prepare_boxplots` function generates in-memory PNG figures comparing metric distributions between baseline and candidate models [scripts/tts_comparison_report/reporting/components/boxplots.py:163-200](). It incorporates styling via `BoxPlotsConfig` [scripts/tts_comparison_report/reporting/components/boxplots.py:28-56](), adds mean/confidence interval text labels [scripts/tts_comparison_report/reporting/components/boxplots.py:77-102](), and highlights winning models [scripts/tts_comparison_report/reporting/components/boxplots.py:57-75]().

### Diagram: Comparison Reporting Storage and Statistical Analysis Pipeline

```mermaid
graph TD
    StorageChoice["BaseStorage (LocalStorage / SFTPStorage)"] --> BenchmarkData["BenchmarkData.from_storage"]
    BenchmarkData --> MetricsLoad["Load JSON Metrics & Filewise Samples"]
    MetricsLoad --> StatTests["run_stat_tests (mannwhitneyu)"]
    StatTests --> StatResults["StatTestResult (Winner, p-value)"]
    StatResults --> Boxplots["prepare_boxplots (Matplotlib)"]
    StatResults --> Tables["prepare_stat_tests_table_rows"]
    Boxplots --> Output["In-Memory PNG Buffer"]
    Tables --> OutputHTML["Rendered Report"]

    sub_store["scripts/tts_comparison_report/reporting/storage.py"]
    sub_tests["scripts/tts_comparison_report/reporting/components/stat_tests.py"]
    sub_plots["scripts/tts_comparison_report/reporting/components/boxplots.py"]
```
**Sources:** `scripts/tts_comparison_report/reporting/storage.py:25-197`, `scripts/tts_comparison_report/reporting/components/stat_tests.py:35-131`, `scripts/tts_comparison_report/reporting/components/boxplots.py:163-200`

---

