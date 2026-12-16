<!-- source: DeepWiki mcp.deepwiki.com · repo oxford-cs-deepnlp-2017/lectures · extra page Feature Extraction and Acoustic Modeling · fetched 2026-11-19 -->

# Feature Extraction and Acoustic Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lecture 9 - Speech Recognition.pdf](Lecture 9 - Speech Recognition.pdf)

</details>



## Purpose and Scope

This document details the feature extraction and acoustic modeling components that form the foundation of automatic speech recognition (ASR) systems. Feature extraction transforms raw audio signals into compact, discriminative representations that capture essential speech characteristics. Acoustic modeling then maps these features to phonetic units using statistical models, typically neural networks. Together, these components enable the transformation from acoustic signals to phonetic representations for subsequent decoding.

For information about how these components integrate with language models during recognition, see [Decoding and Language Model Integration](#4.1.2).

## ASR System Architecture

Speech Recognition Pipeline

```mermaid
flowchart LR
    A["audioSignal"] --> B["preprocess()"]
    B --> C["extractFeatures()"]
    C --> D["acousticModel.forward()"]
    D --> E["decoder.decode()"]
    F["languageModel.getProbability()"] --> E
    G["pronunciationDict.lookup()"] --> E
    E --> H["recognizedText"]
    
    subgraph "Focus of this Document"
        C
        D
    end
```

## Feature Extraction

Feature extraction converts raw audio waveforms into representations that capture the essential characteristics of speech while discarding irrelevant information. These features serve as the input to acoustic models.

### Signal Processing Pipeline

Feature Extraction Pipeline

```mermaid
flowchart LR
    A["audioWaveform"] --> B["PreEmphasis.apply()"]
    B --> C["FrameExtractor.process()"]
    C --> D["WindowFunction.apply()"]
    D --> E["FFT.compute()"]
    E --> F["MelFilterBank.process()"]
    F --> G["LogCompressor.apply()"]
    
    subgraph "MFCC Pipeline"
        G --> H["DCT.transform()"]
        H --> I["MFCCFeatures"]
    end
    
    subgraph "FilterBank Pipeline"
        G --> J["FilterBankFeatures"]
    end
    
    I --> K["DeltaComputer.compute()"]
    J --> K
    K --> L["FeatureVector"]
```

The feature extraction process typically involves these steps:

1. **Pre-emphasis**: Applies a first-order high-pass filter to boost higher frequencies:
   ```
   y[n] = x[n] - α * x[n-1]
   ```
   where α is typically 0.97.

2. **Framing**: Divides the continuous signal into overlapping frames (typically 20-30ms with 10ms stride).

3. **Windowing**: Applies a window function (often Hamming) to each frame:
   ```
   w[n] = 0.54 - 0.46 * cos(2πn/(N-1))
   ```
   where N is the frame length.

4. **Spectral Analysis**: Converts time-domain frames to frequency domain using Fast Fourier Transform (FFT).

### Feature Types

#### Mel-Frequency Cepstral Coefficients (MFCCs)

MFCCs are common speech features created through:

1. Computing power spectrum from FFT
2. Applying Mel-scaled filter bank (typically 20-40 filters)
3. Taking logarithm of filter bank energies
4. Applying Discrete Cosine Transform (DCT)
5. Retaining first 12-13 coefficients plus energy

The Mel scale approximates human auditory perception:
```
mel(f) = 2595 * log10(1 + f/700)
```

#### Filter Bank Features

Often used with deep learning approaches:

1. Similar to MFCCs but skip the DCT step
2. Preserve more spectral information
3. Typically use 40-80 dimensional features

#### Feature Enhancement

Feature vectors are often enhanced with:

1. **Dynamic Features**: First and second derivatives (delta and delta-delta):
   ```
   Δx[t] = ∑_{θ=1}^Θ θ(x[t+θ] - x[t-θ]) / 2∑_{θ=1}^Θ θ²
   ```

2. **Normalization Techniques**:
   - Cepstral Mean Normalization (CMN)
   - Cepstral Variance Normalization (CVN)
   - Vocal Tract Length Normalization (VTLN)

## Acoustic Modeling

Acoustic modeling maps acoustic features to phonetic units (typically phone states). Modern systems use neural networks for this task.

### Evolution of Acoustic Models

Evolution of Acoustic Modeling Approaches

```mermaid
flowchart TD
    A["Traditional GMM-HMM"] --> B["Hybrid DNN-HMM"]
    B --> C["RNN/LSTM-HMM"]
    C --> D["End-to-End Neural Models"]
    
    subgraph "Model Types"
        E["GMMModel"]
        F["DNNModel"]
        G["LSTMModel"]
        H["CTCModel"]
        I["AttentionEncoderDecoder"]
    end
    
    E -.-> A
    F -.-> B
    G -.-> C
    H -.-> D
    I -.-> D
```

Acoustic modeling approaches have evolved from:

1. **GMM-HMM Systems** (Traditional):
   - Gaussian Mixture Models for emission probabilities
   - Hidden Markov Models for temporal dynamics
   - Context-dependent phone models (triphones)

2. **Hybrid DNN-HMM Systems**:
   - Deep Neural Networks replace GMMs
   - HMMs still handle temporal dynamics

3. **End-to-End Neural Systems**:
   - Connectionist Temporal Classification (CTC)
   - Attention-based encoder-decoder models
   - Direct acoustic-to-word modeling

### Neural Network Architectures

Acoustic Model Architecture

```mermaid
flowchart LR
    A["FeatureVector"] --> B["AcousticModel.forward()"]
    B --> C["phoneStateProbabilities"]
    C --> D["HMMDecoder.process()"]
    D --> E["phoneSequence"]
    
    subgraph "Neural Network Types"
        F["DNNModel"]
        G["LSTMModel"]
        H["CNNModel"]
        I["TDNNModel"]
    end
    
    F -.-> B
    G -.-> B
    H -.-> B
    I -.-> B
```

Common neural network architectures include:

#### Deep Neural Networks (DNNs)
- Feedforward networks with multiple hidden layers
- ReLU or sigmoid activation functions
- Softmax output layer producing phone state probabilities

#### Recurrent Neural Networks (RNNs)
- Capture temporal dependencies through recurrent connections
- Better suited for sequential data like speech

#### Long Short-Term Memory (LSTM) Networks
- RNN variant with gating mechanisms
- Better at capturing long-range dependencies
- Often bidirectional (BLSTM)

#### Time-Delay Neural Networks (TDNNs)
- Model temporal relationships with different time scales
- Implemented through dilated convolutions
- Efficient context modeling with fewer parameters than RNNs

### Training Approaches

Acoustic models are trained using various objectives:

#### Frame-Level Training
- Cross-entropy (CE) training with frame-level targets
- Targets from forced alignment using GMM-HMM system

#### Sequence Discriminative Training
- Maximum Mutual Information (MMI)
- State-level Minimum Bayes Risk (sMBR)
- Minimum Phone Error (MPE)
- Better aligned with word error rate (WER) objective

#### End-to-End Training
- Connectionist Temporal Classification (CTC) loss
- Attention-based encoder-decoder models
- Direct optimization without separate alignment

## Integration with ASR Pipeline

ASR System Integration

```mermaid
flowchart TD
    A["audioSignal"] --> B["FeatureExtractor.process()"]
    B --> C["featureVector"]
    C --> D["AcousticModel.forward()"]
    D --> E["phoneStateProbabilities"]
    E --> F["Decoder.decode()"]
    G["LanguageModel.getProbability()"] --> F
    H["PronunciationDict.lookup()"] --> F
    F --> I["recognizedText"]
    
    subgraph "Data Flow"
        J["Raw Audio"]
        K["Feature Vectors"]
        L["Phonetic Probabilities"]
        M["Word Sequence"]
    end
    
    J -.-> A
    K -.-> C
    L -.-> E
    M -.-> I
```

Feature extraction and acoustic modeling integrate with other ASR components:

- Feature vectors feed into the acoustic model
- Acoustic model outputs phonetic probabilities
- During decoding, these are combined with language model scores
- Pronunciation dictionary maps words to phone sequences

This integration is critical for building a complete speech recognition system. For details on the decoding process, see [Decoding and Language Model Integration](#4.1.2).

## Implementation Considerations

When implementing feature extraction and acoustic modeling, consider:

| Aspect | Considerations | Typical Values |
|--------|----------------|----------------|
| Window Size | Affects frequency resolution | 20-30ms |
| Frame Shift | Affects temporal resolution | 10ms |
| Feature Dimension | Balances information and complexity | 13 (MFCC), 40-80 (Filter banks) |
| Model Size | Scales with dataset size | 5-10 hidden layers, 512-2048 units per layer |
| Context Window | Captures phonetic context | ±5-10 frames |
| Training Data | More data typically improves performance | 100-10,000 hours |

---

