<!-- source: DeepWiki mcp.deepwiki.com · repo oxford-cs-deepnlp-2017/lectures · page 4 Speech Processing · fetched 2026-11-19 -->

# Speech Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lecture 9 - Speech Recognition.pdf](Lecture 9 - Speech Recognition.pdf)

</details>



## Purpose and Scope

This document provides an overview of speech processing technologies covered in the Oxford CS Deep NLP 2017 course. Speech processing sits at the intersection of signal processing, machine learning, and natural language processing, and encompasses two main components: Speech Recognition (converting speech to text) and Text-to-Speech (converting text to spoken language).

This page serves as a high-level overview. For detailed information on specific topics, refer to:
- [Speech Recognition Systems](#4.1) for detailed ASR architecture
- [Text-to-Speech Synthesis](#4.2) for TTS implementation details
- [Deep Neural Networks](#2) for neural network concepts used in speech processing
- [Language Modeling](#3.2) for language models integrated with speech recognition

## Speech Processing Overview

```mermaid
flowchart LR
    A["Audio Signal"] --> B["ASR System"]
    B --> C["Text"]
    C --> D["TTS System"]
    D --> E["Synthesized Speech"]
    
    subgraph "Speech Processing Pipeline"
        B
        C
        D
    end
```

Title: High-level Speech Processing Pipeline

The speech processing pipeline consists of two primary systems:
1. **Automatic Speech Recognition (ASR)**: Converts spoken language into written text
2. **Text-to-Speech Synthesis (TTS)**: Converts written text into spoken language

Sources: N/A

## Speech Recognition System Architecture

```mermaid
flowchart LR
    A["AudioInput"] --> B["FrontEndProcessor"]
    B --> C["FeatureExtractor"]
    C --> D["AcousticModel"]
    D --> F["Decoder"]
    E["LanguageModel"] --> F
    G["PronunciationDictionary"] --> F
    F --> H["TextOutput"]
```

Title: ASR System Components

The ASR process involves several key components working together:

| Component | Description | Implementation |
|-----------|-------------|---------------|
| FrontEndProcessor | Preprocesses audio to remove noise and normalize input | Signal processing algorithms |
| FeatureExtractor | Transforms audio into feature vectors | MFCC (Mel-frequency cepstral coefficients) |
| AcousticModel | Maps acoustic features to phonetic units | Deep neural networks (typically RNNs/LSTMs) |
| LanguageModel | Provides probabilities for word sequences | N-gram models or neural language models |
| PronunciationDictionary | Maps words to phonetic representations | Phonetic lookup tables |
| Decoder | Combines outputs of acoustic and language models | Search algorithms (Viterbi, beam search) |

Sources: N/A

### Feature Extraction Pipeline

```mermaid
flowchart TD
    A["RawAudioSignal"] --> B["PreEmphasisFilter"]
    B --> C["WindowingFunction"]
    C --> D["FastFourierTransform"]
    D --> E["MelFilterbank"]
    E --> F["LogCompression"]
    F --> G["DiscreteCosineTransform"]
    G --> H["MFCC_Features"]
    H --> I["AcousticModel"]
```

Title: Feature Extraction Process for Speech Recognition

Feature extraction transforms raw audio signals into representations suitable for machine learning models. The standard pipeline produces Mel-frequency cepstral coefficients (MFCCs), which capture the spectral characteristics of speech in a compact form that neural networks can effectively process.

Sources: N/A

### Neural Acoustic Modeling

```mermaid
flowchart LR
    A["MFCC_Features"] --> B["RNN_InputLayer"]
    B --> C["LSTM_Layer_1"]
    C --> D["LSTM_Layer_2"]
    D --> E["OutputLayer"]
    E --> F["PhonemeStateProbabilities"]
    F --> G["Decoder"]
```

Title: Neural Network-based Acoustic Model

Modern speech recognition systems use recurrent neural networks, particularly LSTM (Long Short-Term Memory) networks, for acoustic modeling. These networks process the sequence of audio features and output probabilities for phonetic states, which are then processed by the decoder.

Sources: N/A

### Decoding Process

```mermaid
flowchart TD
    A["PhonemeStateProbabilities"] --> B["DecoderEngine"]
    C["LanguageModel"] --> B
    D["PronunciationDictionary"] --> B
    B --> E["SearchGraph"]
    E --> F["BeamSearch"]
    F --> G["RecognizedText"]
```

Title: ASR Decoding Process

The decoder combines the acoustic model outputs with language model probabilities and pronunciation information to determine the most likely text sequence. This typically involves constructing a search graph and using algorithms like beam search to find the optimal path through the graph.

Sources: N/A

## Text-to-Speech Synthesis

```mermaid
flowchart LR
    A["TextInput"] --> B["TextNormalizer"]
    B --> C["LinguisticProcessor"]
    C --> D["ProsodyModel"]
    D --> E["AcousticModel_TTS"]
    E --> F["WaveformGenerator"]
    F --> G["SynthesizedSpeech"]
```

Title: Traditional TTS System Architecture

The TTS process involves multiple stages to convert text into natural-sounding speech:

| Component | Description | Implementation |
|-----------|-------------|---------------|
| TextNormalizer | Processes text to expand abbreviations, numbers, etc. | Rule-based systems |
| LinguisticProcessor | Determines phonetic transcriptions | Grapheme-to-phoneme models |
| ProsodyModel | Predicts rhythm, stress, and intonation | Statistical or neural models |
| AcousticModel_TTS | Maps linguistic features to acoustic parameters | DNNs, RNNs |
| WaveformGenerator | Produces the final audio waveform | Vocoders, neural networks |

Sources: N/A

### Modern Neural TTS Architecture

```mermaid
flowchart LR
    A["TextInput"] --> B["TextEncoder"]
    B --> C["AttentionMechanism"]
    C --> D["AcousticDecoder"]
    D --> E["MelSpectrogram"]
    E --> F["NeuralVocoder"]
    F --> G["SynthesizedSpeech"]
```

Title: End-to-End Neural TTS System

Modern TTS systems often use end-to-end neural approaches such as Tacotron or Transformer-based models. These systems use:
1. A text encoder that processes input text
2. An attention mechanism that aligns text with acoustic features
3. A decoder that generates acoustic representations (spectrograms)
4. A neural vocoder (like WaveNet) that converts spectrograms to waveforms

Sources: N/A

## Neural Networks in Speech Processing

```mermaid
flowchart TD
    A["NeuralNetworkTypes"] --> B["FeedforwardNetworks"]
    A --> C["ConvolutionalNetworks"]
    A --> D["RecurrentNetworks"]
    
    D --> E["LSTM_Networks"]
    D --> F["GRU_Networks"]
    
    C --> G["FeatureExtraction"]
    E --> H["AcousticModeling"]
    F --> H
    
    E --> I["LanguageModeling"]
    I --> J["SpeechRecognition"]
    H --> J
    
    I --> K["TextToSpeech"]
    E --> K
```

Title: Neural Network Architectures for Speech Processing

Speech processing utilizes various neural network architectures:

| Network Type | Applications in Speech Processing |
|--------------|-----------------------------------|
| Feedforward Networks | Simple classification tasks, frame-level phoneme recognition |
| Convolutional Networks | Feature extraction from spectrograms, local pattern recognition |
| Recurrent Networks | Sequence modeling for both ASR and TTS |
| LSTM/GRU | Capturing long-term dependencies in speech and language |

Sources: N/A

## Integration with Language Models

```mermaid
flowchart LR
    A["AcousticModel"] --> B["DecoderEngine"]
    C["LanguageModel"] --> B
    B --> D["RecognizedText"]
    
    subgraph "LanguageModelTypes"
        E["StatisticalNGram"]
        F["RNN_LanguageModel"]
        G["LSTM_LanguageModel"]
    end
    
    E --> C
    F --> C
    G --> C
```

Title: Language Model Integration in Speech Recognition

Language models play a crucial role in improving ASR accuracy by providing context and constraining the possible word sequences. They can be:
1. Statistical N-gram models (traditional approach)
2. Neural language models (RNN, LSTM-based)
3. Transformer-based models (recent advances)

The language model provides probabilities of word sequences to help disambiguate between similar-sounding phrases (e.g., "recognize speech" vs. "wreck a nice beach").

Sources: N/A

## End-to-End Speech Processing

```mermaid
flowchart LR
    A["AudioInput"] --> B["EndToEndASR"]
    B --> C["Text"]
    C --> D["EndToEndTTS"]
    D --> E["SynthesizedSpeech"]
    
    subgraph "End-to-End Models"
        F["DeepSpeech"]
        G["Listen-Attend-Spell"]
        H["Tacotron"]
        I["WaveNet"]
    end
    
    F --> B
    G --> B
    H --> D
    I --> D
```

Title: End-to-End Speech Processing Models

Recent advances in neural networks have enabled end-to-end approaches that simplify traditional pipelines:

| Model | Type | Description |
|-------|------|-------------|
| DeepSpeech | ASR | Uses RNNs to map directly from audio to text |
| Listen-Attend-Spell | ASR | Encoder-decoder model with attention mechanism |
| Tacotron | TTS | Sequence-to-sequence model for generating spectrograms |
| WaveNet | TTS | Dilated convolutional model for generating raw waveforms |

End-to-end models eliminate the need for separate feature extraction, pronunciation dictionaries, and other components of traditional systems, simplifying the pipeline and potentially improving performance.

Sources: N/A

## Evaluation Metrics

Speech processing systems are evaluated using various metrics:

| System | Primary Metrics | Description |
|--------|----------------|-------------|
| ASR | Word Error Rate (WER) | Percentage of words incorrectly recognized |
| ASR | Sentence Error Rate (SER) | Percentage of sentences with at least one error |
| TTS | Mean Opinion Score (MOS) | Human-rated naturalness on a 1-5 scale |
| TTS | Word Error Rate (WER) | Intelligibility measured by ASR system |

Lower WER/SER indicates better ASR performance, while higher MOS indicates more natural-sounding TTS.

## Conclusion

Speech processing technologies enable human-computer interaction through spoken language. The field has advanced significantly with the application of deep learning techniques, particularly recurrent neural networks and transformer models. Both ASR and TTS systems continue to improve in accuracy and naturalness, enabling applications like voice assistants, dictation systems, and accessibility tools.

For practical implementations, refer to the sub-pages on [Speech Recognition Systems](#4.1) and [Text-to-Speech Synthesis](#4.2), which provide more detailed information on specific architectures and techniques.

---

