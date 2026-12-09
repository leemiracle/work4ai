<!-- source: DeepWiki mcp.deepwiki.com · repo YuanGongND/ast · page 7 Experiment Results · fetched 2026-12-09 -->

# Experiment Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/audioset/exp/ensemble_m.log](egs/audioset/exp/ensemble_m.log)
- [egs/audioset/exp/ensemble_s.log](egs/audioset/exp/ensemble_s.log)
- [egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/args.pkl](egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/args.pkl)
- [egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/progress.pkl](egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/progress.pkl)
- [egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv](egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv)
- [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/eval_result.csv](egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/eval_result.csv)
- [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt](egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt)
- [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv](egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv)

</details>



This document presents a comprehensive analysis of experimental results achieved with the Audio Spectrogram Transformer (AST) model across different datasets. It covers performance metrics, training progression, and model comparisons for AudioSet and Speech Commands datasets. For information on the model architecture, see [AST Model Architecture](#2), and for details on the training process, see [Training and Evaluation](#4).

## AudioSet Performance

The AST model was evaluated on the AudioSet dataset using various configurations. Below is the training progression of the best performing model with frequency stride=10 and time stride=10.

```mermaid
flowchart LR
    subgraph "Training Progression (AudioSet)"
        EP1["Epoch 1"] --> EP5["Epoch 5"] --> EP10["Epoch 10"] --> EP15["Epoch 15"] --> EP20["Epoch 20"] --> EP25["Epoch 25"]
        
        EP1 -.- M1["mAP: 0.017"]
        EP5 -.- M5["mAP: 0.236"]
        EP10 -.- M10["mAP: 0.313"]
        EP15 -.- M15["mAP: 0.333"]
        EP20 -.- M20["mAP: 0.335"]
        EP25 -.- M25["mAP: 0.336"]
    end
```

Sources: `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/progress.pkl`, `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv`

### AudioSet Training Configuration

The best performing individual model on AudioSet was trained with the following parameters:

| Parameter | Value |
|-----------|-------|
| Frequency stride | 10 |
| Time stride | 10 |
| Batch size | 12 |
| Learning rate | 5e-5 |
| Optimizer | Adam |
| Loss function | BCE |
| Primary metric | mAP |
| ImageNet pretrained | True |
| AudioSet pretrained | False |
| Mix-up ratio | 0.5 |

Sources: `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/args.pkl`

### AudioSet Metrics Over Epochs

The training showed consistent improvement over epochs, with diminishing returns after approximately 15 epochs. The best individual model achieved:

- mAP: 0.3357
- AUC: 0.9496
- d-prime: 2.321

```mermaid
graph LR
    subgraph "AudioSet Performance Metrics"
        E["Epochs"] --> M["Metrics"]
        M --> MAP["mAP"]
        M --> AUC["AUC"]
        M --> DP["d-prime"]
        
        E --> LR["Learning Rate"]
        LR --> LR1["Initial: 5e-5"]
        LR --> LR2["Final: 6.25e-6"]
    end
```

Sources: `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv`

### AudioSet Ensemble Results

A significant performance boost was achieved by ensembling multiple models with different configurations. Two ensemble configurations were tested:

#### Small Ensemble (3 Models)
All models used stride=10, but were trained with different random initializations.

| Metric | Value |
|--------|-------|
| mAP | 0.4751 |
| AUC | 0.9794 |
| d-prime | 2.8883 |

#### Large Ensemble (6 Models)
Includes the 3 models from the small ensemble plus additional models with different stride configurations (12, 14, and 16).

| Metric | Value |
|--------|-------|
| mAP | 0.4849 |
| AUC | 0.9810 |
| d-prime | 2.9338 |

```mermaid
flowchart TD
    subgraph "AST Ensemble Architecture"
        M1["Model 1<br>stride=10"] --- ENS["Ensemble<br>Output"]
        M2["Model 2<br>stride=10"] --- ENS
        M3["Model 3<br>stride=10"] --- ENS
        M4["Model 4<br>stride=12"] --- ENS
        M5["Model 5<br>stride=14"] --- ENS
        M6["Model 6<br>stride=16"] --- ENS
    end
    
    ENS --> RES["mAP: 0.4849<br>AUC: 0.9810"]
```

Sources: `egs/audioset/exp/ensemble_s.log`, `egs/audioset/exp/ensemble_m.log`

## Speech Commands Performance

The AST model was also evaluated on the Speech Commands dataset, which is a classification task with 35 classes.

```mermaid
flowchart LR
    subgraph "Training Progression (Speech Commands)"
        EP1["Epoch 1"] --> EP5["Epoch 5"] --> EP10["Epoch 10"] --> EP15["Epoch 15"] --> EP20["Epoch 20"] --> EP25["Epoch 25"] --> EP30["Epoch 30"]
        
        EP1 -.- A1["Acc: 0.943"]
        EP5 -.- A5["Acc: 0.964"]
        EP10 -.- A10["Acc: 0.975"]
        EP15 -.- A15["Acc: 0.978"]
        EP20 -.- A20["Acc: 0.979"]
        EP25 -.- A25["Acc: 0.980"]
        EP30 -.- A30["Acc: 0.980"]
    end
```

Sources: `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv`, `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt`

### Speech Commands Training Configuration

The Speech Commands model was trained with the following parameters:

| Parameter | Value |
|-----------|-------|
| Frequency stride | 10 |
| Time stride | 10 |
| Batch size | 128 |
| Learning rate | 2.5e-4 |
| Optimizer | Adam with scheduler |
| Loss function | BCEWithLogitsLoss |
| Classes | 35 |
| ImageNet pretrained | True |
| Mix-up ratio | 0.5 |
| Data augmentation | Frequency/time masking, noise addition |

Sources: `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt`

### Speech Commands Learning Rate Schedule

The training employed a learning rate scheduler that gradually reduced the learning rate:

```mermaid
graph LR
    subgraph "Learning Rate Schedule"
        LR1["Initial: 2.5e-4"] --> LR5["Epoch 5: 2.125e-4"]
        LR5 --> LR6["Epoch 6: 1.806e-4"]
        LR6 --> LR7["Epoch 7: 1.535e-4"]
        LR7 --> LR8["Epoch 8: 1.305e-4"]
        LR8 --> LR30["..."]
        LR30 --> LRF["Final: 8.24e-6"]
    end
```

Sources: `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt`

### Speech Commands Final Performance

The final model achieved excellent performance on both validation and test sets:

| Dataset | Accuracy | AUC |
|---------|----------|-----|
| Validation | 0.9802 | 0.9997 |
| Test | 0.9813 | 0.9998 |

```mermaid
flowchart TD
    subgraph "Speech Commands Model Evaluation"
        TRN["Training<br>30 epochs"] --> VAL["Validation<br>Acc: 98.02%"]
        TRN --> TST["Test<br>Acc: 98.13%"]
    end
```

Sources: `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/eval_result.csv`

## Performance Comparison and Insights

### Impact of Training Duration

Both datasets show significant improvements in early epochs with diminishing returns later. For AudioSet, most gains occur within the first 15 epochs, while Speech Commands shows rapid improvement in the first 10 epochs.

```mermaid
flowchart TB
    subgraph "Performance vs Training Duration"
        direction LR
        subgraph "AudioSet"
            AS1["Early<br>epochs"] -- "Rapid gain" --> AS2["Mid<br>epochs"] -- "Moderate gain" --> AS3["Late<br>epochs"] -- "Minimal gain" --> ASF["Final<br>mAP: 0.336"]
        end
        
        subgraph "Speech Commands"
            SC1["Early<br>epochs"] -- "Rapid gain" --> SC2["Mid<br>epochs"] -- "Small gain" --> SC3["Late<br>epochs"] -- "Minimal gain" --> SCF["Final<br>Acc: 0.981"]
        end
    end
```

Sources: `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv`, `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv`

### Effect of Model Ensembling

The most significant performance boost for AudioSet came from model ensembling. The large ensemble (6 models) achieved an mAP of 0.4849, which is a 44.4% relative improvement over the best single model (mAP of 0.336).

```mermaid
flowchart LR
    subgraph "Ensemble vs Single Model Performance (AudioSet)"
        S1["Single Model"] --> S1P["mAP: 0.336"]
        S3["Small Ensemble<br>(3 models)"] --> S3P["mAP: 0.475<br>+41.4%"]
        S6["Large Ensemble<br>(6 models)"] --> S6P["mAP: 0.485<br>+44.4%"]
    end
```

Sources: `egs/audioset/exp/ensemble_s.log`, `egs/audioset/exp/ensemble_m.log`

### Impact of Model Architecture Variations

For the large ensemble, different stride configurations were used to capture different aspects of the audio data. Models with smaller strides (10) had slightly better individual performance than models with larger strides (12-16), but combining them provided complementary information.

| Model Configuration | mAP | AUC | d-prime |
|---------------------|-----|-----|---------|
| Stride 10 (Model 1) | 0.4495 | 0.9748 | 2.7662 |
| Stride 10 (Model 2) | 0.4483 | 0.9743 | 2.7553 |
| Stride 10 (Model 3) | 0.4475 | 0.9739 | 2.7451 |
| Stride 12 | 0.4467 | 0.9733 | 2.7322 |
| Stride 14 | 0.4431 | 0.9728 | 2.7196 |
| Stride 16 | 0.4422 | 0.9732 | 2.7306 |
| **6-Model Ensemble** | **0.4849** | **0.9810** | **2.9338** |

Sources: `egs/audioset/exp/ensemble_m.log`

## Key Takeaways

1. **Model Architecture**: The AST model achieves strong performance on both AudioSet (multi-label audio classification) and Speech Commands (single-label audio classification) datasets.

2. **Training Progression**: Performance improvements follow a logarithmic curve, with most gains achieved in early epochs.

3. **Ensembling**: Model ensembling provides substantial performance improvements, especially for the more challenging AudioSet task.

4. **Stride Configurations**: Models with different stride settings capture complementary information, making them effective ensemble components.

5. **Transfer Learning**: All models benefit from ImageNet pretraining, demonstrating effective transfer learning from vision to audio domains.

6. **Learning Rate**: A carefully scheduled learning rate decay helps achieve optimal performance, especially for the Speech Commands dataset.

Sources: `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv`, `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv`, `egs/audioset/exp/ensemble_m.log`

---

