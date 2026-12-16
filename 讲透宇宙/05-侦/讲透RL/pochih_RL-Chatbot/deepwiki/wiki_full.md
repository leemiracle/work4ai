# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive introduction to the RL-Chatbot system, an open-source conversational agent that combines sequence-to-sequence learning with reinforcement learning techniques to generate human-like responses in dialogues. For specific installation instructions, see [Installation and Requirements](#1.1).

## Project Purpose and Scope

RL-Chatbot implements a chatbot that first learns conversational patterns through supervised sequence-to-sequence (Seq2Seq) training and then refines its responses using reinforcement learning (RL) to optimize specific conversation metrics. The system aims to overcome limitations of purely supervised approaches by encouraging the generation of more diverse, engaging, and contextually appropriate responses.

Key capabilities of the system include:
- Training chatbot models on dialogue datasets (primarily Cornell Movie-Dialogs Corpus)
- Generating single responses to user inputs
- Simulating multi-turn conversations
- Optimizing responses based on custom reward functions

Sources: [README.md:4-21]()

## System Architecture Overview

The RL-Chatbot system consists of several interconnected components that handle data processing, model training, and inference. The following diagram illustrates the high-level architecture:

**System Architecture Diagram**
```mermaid
graph TD
    subgraph "Data Processing"
        A["Cornell Movie-Dialogs Corpus"] --> B["parse.sh"]
        B --> C["Processed Dialog Data"]
    end
    
    subgraph "Models & Training"
        C --> D["train.sh<br>(Seq2Seq Training)"]
        D --> E["Seq2Seq_chatbot<br>(model.py)"]
        E --> F["train_RL.sh<br>(RL Training)"]
        F --> G["PolicyGradient_chatbot<br>(RL/rl_model.py)"]
        H["Reversed Seq2Seq Model"] --> F
        I["Word Vectors<br>(word_vector.bin)"] -.- D
        I -.- F
    end
    
    subgraph "Inference & Evaluation"
        E --> J["Response Generation"]
        G --> J
        J --> K["Single Response<br>(run.sh)"]
        J --> L["Dialog Simulation<br>(simulate.sh)"]
    end
    
    M["Configuration<br>(config.py)"] -.- D
    M -.- F
    M -.- J
```

Sources: [README.md:164-266](), [README.md:78-125](), [README.md:128-161]()

## Core Technologies

RL-Chatbot leverages two primary machine learning approaches:

1. **Sequence-to-Sequence Learning**: Implemented using an encoder-decoder architecture with LSTM cells, where the encoder and decoder share weights. This foundation model maps input sequences (user utterances) to output sequences (chatbot responses) through supervised learning.

2. **Reinforcement Learning**: Uses policy gradient techniques to optimize the chatbot's responses based on specific reward functions. The reward calculation incorporates factors such as ease of answering and semantic coherence.

**Model Architecture Comparison**
```mermaid
graph TD
    subgraph "Seq2Seq_chatbot"
        A1["Input Word Vectors"] --> B1["Encoder LSTM"]
        B1 --> C1["Context Vector"]
        C1 --> D1["Decoder LSTM"]
        D1 --> E1["Output Word Probabilities"]
    end
    
    subgraph "PolicyGradient_chatbot"
        A2["Input Word Vectors"] --> B2["Policy Network"]
        B2 --> C2["Generated Response"]
        C2 --> D2["Reward Function"]
        D2 --> E2["Policy Gradient Update"]
        E2 --> B2
    end
```

Sources: [README.md:6-13](), [README.md:15-21]()

## Training Workflow

The training process follows a sequential approach where the Seq2Seq model must be trained first, followed by the RL model that builds upon it:

**Training Workflow Diagram**
```mermaid
flowchart TD
    A["Download Cornell Movie-Dialogs Corpus"] --> B["Run parse.sh"]
    B --> C["Processed Data"]
    
    C --> D["Train Seq2Seq Model<br>./script/train.sh"]
    D --> E["Trained Seq2Seq Model"]
    
    C --> F["Train Reversed Seq2Seq Model<br>(Optional)"]
    F --> G["Reversed Model"]
    
    E --> H["Train RL Model<br>./script/train_RL.sh"]
    G --> H
    H --> I["Trained RL Model"]
    
    J["Word Vectors<br>word_vector.bin"] -.- D
    J -.- F
    J -.- H
    
    K["Configuration<br>python/config.py"] -.- D
    K -.- F
    K -.- H
    
    subgraph "Sequential Training Steps"
        D
        F
        H
    end
```

Sources: [README.md:164-246]()

## Inference Capabilities

The system provides two main ways to interact with trained models:

1. **Single Response Generation**: Generates one response for each input using either the Seq2Seq or RL model
2. **Dialog Simulation**: Creates multi-turn conversations with configurable context awareness

**Inference Workflow**
```mermaid
flowchart LR
    A["User Input"] --> B{"Model Selection"}
    B -->|"Seq2Seq<br>(S2S)"| C["Seq2Seq_chatbot"]
    B -->|"RL"| D["PolicyGradient_chatbot"]
    
    C --> E{"Generation Type"}
    D --> E
    
    E -->|"Single Response"| F["run.sh"]
    E -->|"Dialog Simulation"| G["simulate.sh"]
    
    G --> H{"Simulation Type"}
    H -->|"1"| I["Consider Last Sentence"]
    H -->|"2"| J["Consider Last Two Sentences"]
    
    I --> K["Generated Response"]
    J --> K
    F --> K
```

Sources: [README.md:78-125](), [README.md:128-161]()

## Code Structure and Implementation

The repository is organized into several key directories and files that implement the different components of the system:

**Code Structure Diagram**
```mermaid
graph TD
    A["requirements.txt"] -.- B["Python Dependencies"]
    
    C["README.md"] -.- D["Documentation"]
    
    E["python/model.py"] --> F["Seq2Seq_chatbot"]
    G["python/RL/rl_model.py"] --> H["PolicyGradient_chatbot"]
    
    I["python/train.py"] --> E
    J["python/RL/train.py"] --> G
    J --> E
    
    K["python/test.py"] --> E
    L["python/feature_extracter.py"] --> M["Data Preprocessing"]
    
    N["model/word_vector.bin"] -.- E
    N -.- G
    
    O["script/*.sh"] -.- I
    O -.- J
    O -.- K
    
    P["python/config.py"] -.- I
    P -.- J
    P -.- K
```

Sources: [README.md:165-172]()

## Component Interaction

The following table summarizes the key components of the system and their primary responsibilities:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Seq2Seq Model | `python/model.py` | Implements sequence-to-sequence learning with shared-weight LSTM encoder-decoder |
| RL Model | `python/RL/rl_model.py` | Implements policy gradient reinforcement learning on top of Seq2Seq model |
| Data Processing | `script/parse.sh` | Processes Cornell Movie-Dialogs Corpus into training data format |
| Configuration | `python/config.py` | Central configuration file for model parameters and training settings |
| Training Scripts | `script/train.sh`, `script/train_RL.sh` | Execute the training process for Seq2Seq and RL models |
| Inference Scripts | `script/run.sh`, `script/simulate.sh` | Generate single responses or simulate dialogues with trained models |
| Word Vectors | `model/word_vector.bin` | Pre-trained word embeddings providing semantic understanding |

Sources: [README.md:172-246]()

## Example Results

The system can generate coherent multi-turn dialogues. Below is a sample conversation between two instances of the chatbot (A and B):

```
A: I didn't do it! I haven't got a gun!
B: You liar. You still want to get your money back.
A: Something wrong with the truth.
B: I don't want any money just a little I can't take just out of this.
A: What's wrong.
B: Listen to me. I'm scared now.
A: Ah you'll need all the money I need your help.
```

Sources: [README.md:25-71]()

## System Requirements

The system was developed and tested on the following environment:
- OS: CentOS Linux release 7.3.1611 (Core)
- GPU: GeForce GTX 1070 8GB
- Memory: 16GB DDR3
- Python dependencies: TensorFlow 1.0.1, Gensim 1.0.1, NumPy 1.12.*

Sources: [README.md:268-274](), [requirements.txt:1-4]()

For further details on individual components, refer to the specific wiki pages for [System Architecture](#2), [Model Architecture](#3), [Training Process](#4), and [Inference and Evaluation](#5).

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides detailed instructions for setting up the RL-Chatbot system on your local machine. It covers system requirements, installation process, downloading pre-trained models, and basic verification steps. For information about running the chatbot after installation, see [Inference and Evaluation](#5).

## System Requirements

The RL-Chatbot system was developed and tested with the following technical specifications:

| Component | Requirement |
|-----------|-------------|
| Operating System | CentOS Linux release 7.3.1611 (Core) |
| CPU | Intel(R) Xeon(R) CPU E3-1230 v3 @ 3.30GHz |
| GPU | GeForce GTX 1070 8GB |
| Memory | 16GB DDR3 |
| Python | Python 3 (for data parser) & Python 2.7 (for all other components) |

While the system may work on other configurations, these specifications are recommended for optimal performance, especially during model training.

Sources: [README.md:268-274]()

### Software Dependencies

The RL-Chatbot relies on the following Python packages with specific version requirements:

| Package | Version | Purpose |
|---------|---------|---------|
| tensorflow | 1.0.1 | Machine learning framework |
| tensorflow-gpu | 1.0.1 | GPU acceleration for TensorFlow |
| gensim | 1.0.1 | Word vector processing |
| numpy | 1.12.* | Numerical operations |

These dependencies are specified in the repository's requirements file.

Sources: [requirements.txt:1-4]()

## Installation Workflow

The following diagram illustrates the complete installation and setup process:

```mermaid
flowchart TD
    A["Prerequisites\n(Python2.7 & Python3)"] --> B["Clone Repository"]
    B --> C["Install Dependencies\n(pip install -r requirements.txt)"]
    C --> D["Download Pre-trained Models\n(script/download.sh)"]
    D --> E1["System Ready for Inference"]
    D --> E2["Optional: Prepare Cornell Corpus\n(Move .txt files to data/)"]
    E2 --> E3["Optional: Parse Data\n(script/parse.sh)"]
    E3 --> F["Optional: Train Models"]
    F --> F1["Train Seq2Seq\n(script/train.sh)"]
    F1 --> F2["Train RL\n(script/train_RL.sh)"]
```

Sources: [README.md:85-95](), [README.md:176-195]()

## Basic Installation

### Step 1: Clone the Repository

First, clone the RL-Chatbot repository to your local machine:

```bash
git clone https://github.com/pochih/RL-Chatbot.git
cd RL-Chatbot
```

### Step 2: Install Dependencies

Install the required Python packages using pip:

```bash
pip install -r requirements.txt
```

This command installs TensorFlow, TensorFlow-GPU, Gensim, and NumPy with the specific versions listed in the requirements.txt file.

Sources: [README.md:86](), [requirements.txt:1-4]()

### Step 3: Download Pre-trained Models

The repository includes a script to download pre-trained models:

```bash
./script/download.sh
```

This script downloads the necessary pre-trained models and word vectors. Note that the script uses the `-nc` parameter, which skips downloading if the file already exists. Ensure there are no interruptions during download to avoid incomplete files.

Sources: [README.md:88-93]()

## System Components and Directory Structure

After installation, your directory structure will contain the following key components:

```mermaid
graph TD
    A["RL-Chatbot/"] --> B["data/\n(Cornell Movie Dialog Corpus)"]
    A --> C["model/\n(Pre-trained Models)"]
    C --> C1["model/Seq2Seq/model-77\n(Seq2Seq_chatbot)"]
    C --> C2["model/RL/model-56-3000\n(PolicyGradient_chatbot)"]
    C --> C3["model/word_vector.bin\n(Word Embeddings)"]
    A --> D["python/\n(Python Scripts)"]
    D --> D1["python/config.py\n(Configuration Parameters)"]
    D --> D2["python/model.py\n(Seq2Seq_chatbot Implementation)"]
    D --> D3["python/RL/rl_model.py\n(PolicyGradient_chatbot Implementation)"]
    A --> E["script/\n(Shell Scripts)"]
    E --> E1["script/download.sh\n(Download Models)"]
    E --> E2["script/run.sh\n(Generate Responses)"]
    E --> E3["script/simulate.sh\n(Simulate Dialogs)"]
    E --> E4["script/train.sh\n(Train Seq2Seq)"]
    E --> E5["script/train_RL.sh\n(Train RL Model)"]
```

Sources: [README.md:98-102](), [README.md:133-160]()

## Using Pre-trained Models

After installation, you can immediately use the pre-trained models to generate responses or simulate dialogs without having to train models yourself.

### Generate Single Responses

To generate a single response for each input line:

```bash
./script/run.sh <TYPE> <INPUT_FILE> <OUTPUT_FILE>
```

Where:
- `<TYPE>` is either `S2S` (for `Seq2Seq_chatbot`) or `RL` (for `PolicyGradient_chatbot`)
- `<INPUT_FILE>` is the path to the input file (e.g., `result/sample_input_new.txt`)
- `<OUTPUT_FILE>` is the path where responses will be saved

Sources: [README.md:141-160]()

### Simulate Dialogs

To simulate a full dialog:

```bash
./script/simulate.sh <PATH_TO_MODEL> <SIMULATE_TYPE> <INPUT_FILE> <OUTPUT_FILE>
```

Where:
- `<PATH_TO_MODEL>` is the path to the model (e.g., `model/Seq2Seq/model-77` or `model/RL/model-56-3000`)
- `<SIMULATE_TYPE>` is either `1` (consider only the last sentence) or `2` (consider the last two sentences)
- `<INPUT_FILE>` is the path to the input file (e.g., `result/sample_input_new.txt`)
- `<OUTPUT_FILE>` is the path where the dialog will be saved

Sources: [README.md:95-124]()

## Training Models from Scratch (Optional)

If you want to train the chatbot from scratch instead of using pre-trained models, follow these additional steps:

### Training Data Pipeline and Workflow

The following diagram illustrates the complete training pipeline:

```mermaid
flowchart TD
    A["Cornell Movie-Dialogs\nCorpus (.txt files)"] --> B["Data Parser\n(script/parse.sh)"]
    B --> C["Processed Dialog Data"]
    C --> D["Seq2Seq Training\n(train.py)"]
    C --> E["Reversed Model Training\n(for source prediction)"]
    D --> F["Seq2Seq_chatbot Model\n(model/Seq2Seq/)"]
    E --> G["Reversed Model"]
    F --> H["RL Training\n(RL/train.py)"]
    G --> H
    H --> I["PolicyGradient_chatbot Model\n(model/RL/)"]
    J["Word Vectors\n(word_vector.bin)"] --> D
    J --> H
    K["Configuration Parameters\n(config.py)"] --> D
    K --> H
```

Sources: [README.md:171-240]()

### Step 1: Configure Training Parameters

Review and adjust the training configuration parameters in `python/config.py` as needed. This file contains all the hyperparameters for both `Seq2Seq_chatbot` and `PolicyGradient_chatbot` training.

Sources: [README.md:172]()

### Step 2: Prepare the Cornell Movie-Dialogs Corpus

1. Download the [Cornell Movie-Dialogs Corpus](https://www.cs.cornell.edu/~cristian/Cornell_Movie-Dialogs_Corpus.html)
2. Unzip the downloaded file
3. Move all the `.txt` files into the `data/` directory of your RL-Chatbot installation

Sources: [README.md:177-180]()

### Step 3: Parse the Data

```bash
./script/parse.sh
```

This script uses Python 3 to parse the Cornell Movie-Dialogs Corpus into a format suitable for training.

Sources: [README.md:186-189]()

### Step 4: Train the Seq2Seq Model

```bash
./script/train.sh
```

This script runs `python/train.py`, which trains the `Seq2Seq_chatbot` model defined in `python/model.py`.

Sources: [README.md:192-194]()

### Step 5: Train the RL Model (Optional)

To train using reinforcement learning, first ensure you have a well-trained `Seq2Seq_chatbot` model. Then:

1. Change the `training_type` parameter in `python/config.py` from 'normal' to 'pg' (policy gradient)
2. Download the reversed model (or train it yourself):
   ```bash
   ./script/download_reversed.sh
   ```
3. Start RL training:
   ```bash
   ./script/train_RL.sh
   ```

This script runs `python/RL/train.py`, which trains the `PolicyGradient_chatbot` model defined in `python/RL/rl_model.py`.

Sources: [README.md:219-240]()

## Troubleshooting

Here are solutions to common installation issues:

### TensorFlow GPU Issues

If you encounter issues with TensorFlow-GPU:

1. Ensure you have compatible CUDA and cuDNN versions installed for TensorFlow 1.0.1
2. Check that your GPU is properly detected by running:
   ```bash
   python -c "import tensorflow as tf; print(tf.test.is_gpu_available())"
   ```

### Word Vector Download Problems

If the word vector download breaks or you encounter errors related to word vectors:

1. Delete the partially downloaded file from the `model/` directory
2. Run the download script again:
   ```bash
   ./script/download.sh
   ```

Sources: [README.md:91-93]()

### Permission Issues with Shell Scripts

If you encounter permission issues with the shell scripts:

```bash
chmod +x script/*.sh
```

This makes all the shell scripts in the `script/` directory executable.

## License

RL-Chatbot is released under the MIT License, which permits use, modification, and distribution with proper attribution.

Sources: [LICENSE:1-21]()

## Next Steps

After successfully installing the RL-Chatbot system, you can:

- Generate single responses using pre-trained models (see [Single Response Generation](#5.1))
- Simulate full dialogs (see [Dialog Simulation](#5.2))
- Train your own models (see [Training Process](#4))

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/RL/rl_model.py](python/RL/rl_model.py)
- [python/model.py](python/model.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a high-level overview of the RL-Chatbot system architecture, detailing the major components and their interactions. The RL-Chatbot implements a conversational agent that utilizes both sequence-to-sequence (Seq2Seq) learning and reinforcement learning (RL) to generate responses that are more engaging and contextually appropriate than traditional Seq2Seq models alone.

For information about specific model implementations, see [Model Architecture](#3). For workflow details, see [Workflow and Data Flow](#2.1).

## System Overview

The system architecture consists of several interconnected components that work together to process dialog data, train models, and generate responses.

```mermaid
graph TD
    subgraph "Data Processing"
        A["Cornell Movie-Dialogs Corpus"] --> B["parse.sh Script"]
        B --> C["Processed Dialog Data (train.enc/train.dec)"]
    end
    
    subgraph "Core Models"
        D["Seq2Seq_chatbot Class"] --> F["PolicyGradient_chatbot Class"]
        G["Reversed Seq2Seq Model"] --> F
    end
    
    subgraph "Training"
        C --> H["train.py"]
        H --> D
        C --> I["RL/train.py"]
        I --> F
        D --> I
        G --> I
    end
    
    subgraph "Inference"
        J["User Input"] --> K["test.py/simulate.py"]
        D --> K
        F --> K
        K --> L["Generated Response"]
    end
    
    M["Word Vectors (word_vector.bin)"] --> D
    M --> F
    M --> G
    
    N["config.py Parameters"] --> H
    N --> I
    N --> K
```

Sources: [README.md:5-22](), [python/model.py:6-30](), [python/RL/rl_model.py:6-30]()

## Core Components

The RL-Chatbot system consists of the following core components:

1. **Model Classes**:
   - `Seq2Seq_chatbot`: The base model for sequence-to-sequence learning
   - `PolicyGradient_chatbot`: The reinforcement learning model that extends Seq2Seq

2. **Data Processing**:
   - Parsing scripts to process the Cornell Movie-Dialogs Corpus into training data
   - Word vector embeddings to represent semantic meaning

3. **Training Pipeline**:
   - Sequential training approach: first Seq2Seq, then RL
   - Reversed model for enhancing reward calculation

4. **Inference System**:
   - Single response generation
   - Dialog simulation capabilities

### Model Classes

The system implements two primary model classes:

#### Seq2Seq_chatbot

The `Seq2Seq_chatbot` class defined in [python/model.py:6-148]() implements a sequence-to-sequence model with two LSTM layers.

```mermaid
graph TD
    subgraph "Seq2Seq_chatbot Architecture"
        A["Input Word Vectors"] --> B["Encoder (LSTM1)"]
        B --> C["Context Vector"]
        C --> D["Decoder (LSTM2)"]
        D --> E["Output Word Probabilities"]
    end
    
    subgraph "Key Methods"
        F["build_model()"] --> G["build_generator()"]
    end
    
    subgraph "Key Components"
        H["Wemb: Word Embedding Matrix"] --> A
        I["encode_vector_W/b: Encoding Weights/Bias"] --> B
        J["embed_word_W/b: Decoding Weights/Bias"] --> E
    end
```

Sources: [python/model.py:6-30](), [python/model.py:31-96](), [python/model.py:97-148]()

The `Seq2Seq_chatbot` initialization [python/model.py:7-30]() sets up the TensorFlow variables and LSTM cells. The model includes:

- Word embedding matrix (`Wemb`) for converting word indices to vectors
- Two LSTM cells for encoding and decoding
- Encoding and decoding weight matrices for transforming between word vectors and hidden states
- Methods for building the training model and the generation model

#### PolicyGradient_chatbot

The `PolicyGradient_chatbot` class defined in [python/RL/rl_model.py:6-166]() extends the Seq2Seq architecture with reinforcement learning capabilities:

```mermaid
graph TD
    subgraph "PolicyGradient_chatbot Architecture"
        A["Input Word Vectors"] --> B["Encoder (LSTM1)"]
        B --> C["Context Vector"]
        C --> D["Decoder (LSTM2)"]
        D --> E["Output Word Probabilities"]
        E --> F["Reward Function"]
        F --> G["Policy Gradient Update"]
        G --> B
    end
    
    subgraph "Key Methods"
        H["build_model()"] --> I["build_generator()"]
    end
    
    subgraph "Key Variables"
        J["reward: Reward Placeholder"] --> F
        K["entropies: Cross-Entropy Losses"] --> G
        L["pg_loss: Policy Gradient Loss"] --> G
    end
```

Sources: [python/RL/rl_model.py:6-30](), [python/RL/rl_model.py:31-106](), [python/RL/rl_model.py:107-166]()

The RL model adds:
- A reward placeholder [python/RL/rl_model.py:41]() to receive feedback on generated responses
- Policy gradient loss calculation [python/RL/rl_model.py:86-89]() to update the model based on rewards
- The same encoding-decoding structure as the Seq2Seq model, but with optimizations guided by the reward signal

## Component Interactions

The following class diagram illustrates how the components interact with each other:

```mermaid
classDiagram
    class Seq2Seq_chatbot {
        +dim_wordvec
        +n_words
        +dim_hidden
        +batch_size
        +build_model()
        +build_generator()
    }
    
    class PolicyGradient_chatbot {
        +dim_wordvec
        +n_words
        +dim_hidden
        +batch_size
        +build_model()
        +build_generator()
    }
    
    class DataReader {
        +generate_training_batch()
        +get_batch_num()
    }
    
    class WordVectors {
        +model/word_vector.bin
    }
    
    class Scripts {
        +train.sh
        +train_RL.sh
        +test.sh
        +test_RL.sh
        +simulate.sh
        +run.sh
    }
    
    class Config {
        +python/config.py
    }
    
    Seq2Seq_chatbot -- WordVectors : uses
    PolicyGradient_chatbot -- WordVectors : uses
    Seq2Seq_chatbot -- DataReader : trains on
    PolicyGradient_chatbot -- DataReader : trains on
    Scripts -- Seq2Seq_chatbot : manages
    Scripts -- PolicyGradient_chatbot : manages
    Config -- Scripts : configures
    PolicyGradient_chatbot -- Seq2Seq_chatbot : builds upon
```

Sources: [python/model.py:6-30](), [python/RL/rl_model.py:6-30](), [README.md:78-125](), [README.md:128-161]()

## Training and Inference Pipelines

### Training Workflow

The training process follows a sequential approach, with the Seq2Seq model trained first, followed by the RL model:

```mermaid
flowchart TD
    A["Download Cornell Movie-Dialogs Corpus"] --> B["Run parse.sh"]
    B --> C["Processed Data (train.enc/train.dec)"]
    
    C --> D["Train Seq2Seq Model (train.sh)"]
    D --> E["Trained Seq2Seq Model"]
    
    C --> F["Train Reversed Seq2Seq Model"]
    F --> G["Reversed Model"]
    
    E --> H["Train RL Model (train_RL.sh)"]
    G --> H
    H --> I["Trained RL Model"]
    
    J["Word Vectors (word_vector.bin)"] --> D
    J --> F
    J --> H
    
    K["config.py Parameters"] --> D
    K --> F
    K --> H
```

Sources: [README.md:164-246]()

Key aspects of the training workflow:

1. **Data Preparation**: The Cornell Movie-Dialogs Corpus is processed into encoder/decoder format pairs
2. **Seq2Seq Training**: The base sequence-to-sequence model is trained first
3. **Reversed Model Training**: A separate model that predicts source from target is also trained
4. **RL Training**: The policy gradient model builds upon the pre-trained Seq2Seq model and uses the reversed model for reward calculation

The training process requires setting appropriate parameters in `config.py`, including the training type ('normal' for Seq2Seq, 'pg' for policy gradient).

### Inference Workflow

For generating responses, the system provides two main options:

```mermaid
flowchart LR
    A["User Input"] --> B{"Model Selection"}
    B -->|"Seq2Seq (S2S)"| C["run.sh (S2S)"]
    B -->|"RL"| D["run.sh (RL)"]
    
    C --> E{"Generation Type"}
    D --> E
    
    E -->|"Single Response"| F["run.sh"]
    E -->|"Dialog Simulation"| G["simulate.sh"]
    
    G --> H{"Simulation Type"}
    H -->|"1"| I["Consider Last Sentence"]
    H -->|"2"| J["Consider Last Two Sentences"]
    
    I --> K["Generated Response"]
    J --> K
    F --> K
```

Sources: [README.md:78-125](), [README.md:128-161]()

The inference pipeline allows:

1. **Model Selection**: Choose between Seq2Seq and RL models
2. **Generation Mode**: Generate either a single response or simulate a dialog
3. **Context Consideration**: For dialog simulation, specify whether to consider only the last sentence (type 1) or the last two sentences (type 2)

## File Structure

The following table outlines the key files in the repository and their roles:

| File | Description |
|------|-------------|
| python/model.py | Implements the `Seq2Seq_chatbot` class |
| python/RL/rl_model.py | Implements the `PolicyGradient_chatbot` class |
| python/config.py | Contains configuration parameters for training and inference |
| python/train.py | Script for training the Seq2Seq model |
| python/RL/train.py | Script for training the RL model |
| python/test.py | Script for testing the Seq2Seq model |
| python/RL/test.py | Script for testing the RL model |
| script/train.sh | Shell script for running the Seq2Seq training pipeline |
| script/train_RL.sh | Shell script for running the RL training pipeline |
| script/test.sh | Shell script for testing the Seq2Seq model |
| script/simulate.sh | Shell script for simulating dialogs |
| script/run.sh | Shell script for generating single responses |
| requirements.txt | Lists dependencies: TensorFlow, Gensim, NumPy |

Sources: [README.md](), [requirements.txt:1-4]()

## System Dependencies

The system relies on the following key dependencies listed in [requirements.txt:1-4]():

- TensorFlow 1.0.1 (CPU and GPU versions)
- Gensim 1.0.1 (for word vector processing)
- NumPy 1.12.* (for numerical operations)

The system is designed to run with Python 2.7 for most components, while data parsing scripts use Python 3.

Sources: [README.md:268-274](), [requirements.txt:1-4]()

## Data Flow

```mermaid
flowchart LR
    A["Cornell Movie-Dialogs Corpus"] --> B["parse.sh"]
    B --> C["Processed Dialog Data (train.enc/train.dec)"]
    
    C --> D["train.py"]
    D --> E["Trained Seq2Seq Model"]
    
    C --> F["RL/train.py"]
    E --> F
    F --> G["Trained RL Model"]
    
    H["User Input"] --> I["test.py/simulate.py"]
    E --> I
    G --> I
    I --> J["Generated Response"]
    
    K["Word Vectors (word_vector.bin)"] --> D
    K --> F
```

Sources: [README.md:78-125](), [README.md:164-267]()

The data flow begins with raw conversation data from the Cornell Movie-Dialogs Corpus, which is processed into encoder-decoder pairs. These pairs, along with word vectors, are used to train the Seq2Seq model. The trained Seq2Seq model then serves as a foundation for training the RL model. During inference, user input flows through either the Seq2Seq or RL model to generate responses.

---

# Page: Workflow and Data Flow

# Workflow and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/feature_extracter.py](python/feature_extracter.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the workflow and data flow within the RL-Chatbot system. It explains how data moves through the system from initial processing of the Cornell Movie-Dialogs Corpus through training of both Seq2Seq and Reinforcement Learning models to the final inference process for generating responses. This page focuses on the system's operational flow rather than the specific model architectures, which are covered in [Model Architecture](#3).

## High-Level System Workflow

The RL-Chatbot system follows a sequential workflow that consists of data processing, model training, and inference phases. The diagram below illustrates the complete pipeline.

### Overall System Workflow

```mermaid
flowchart TD
    A["Cornell Movie-Dialogs Corpus"] --> B["Data Parser (parse.sh)"]
    B --> C["Processed Dialog Data"]
    
    C --> D["Seq2Seq Training (train.sh)"]
    D --> E["Seq2Seq Model"]
    
    C --> F["Reversed Seq2Seq Training"]
    F --> G["Reversed Model"]
    
    E --> H["RL Training (train_RL.sh)"]
    G --> H
    H --> I["RL Model"]
    
    E --> J["Inference"]
    I --> J
    
    J --> K["Single Response (run.sh)"]
    J --> L["Dialog Simulation (simulate.sh)"]
    
    M["Word Vectors"] --> D
    M --> F
    M --> H
```

Sources: [README.md:169-249]()

## Data Processing Pipeline

The data processing pipeline transforms the raw Cornell Movie-Dialogs Corpus into structured training data suitable for neural network training.

### Data Processing Flow

```mermaid
flowchart TD
    A["Raw Cornell Movie-Dialogs Corpus"] --> B["parse.sh"]
    B --> C["Data Parser (Python3)"]
    
    C --> D["utterance_dict"]
    C --> E["tokenized_all_words.txt"]
    
    E --> F["feature_extracter.py"]
    D --> F
    
    F --> G["word_vector.bin"]
    F --> H["conversations_lenmax22"]
    F --> I["conversations_lenmax22_former_sents2"]
    F --> J["reversed_conversations_lenmax22"]
```

Sources: [feature_extracter.py:1-171](), [README.md:186-190]()

### Key Data Processing Components

1. **parse.sh**: Script that initiates the data parsing process.
2. **utterance_dict**: Dictionary mapping unique utterance IDs to text content.
3. **tokenized_all_words.txt**: File containing all words from the corpus for word vector training.
4. **feature_extracter.py**: Transforms raw dialog data into various formats needed for training:
   - Creates word vectors using word2vec
   - Generates standard conversation pairs (for Seq2Seq)
   - Generates reversed conversation pairs (for calculating rewards in RL)
   - Processes multi-turn conversations (for considering previous context)
5. **Word vector generation**: Builds semantic representations for words using word2vec.

Sources: [feature_extracter.py:10-20]()

### Data Filtering and Preparation

The system applies several filters to the data:
- Maximum utterance length of 22 words
- Text refinement to remove special characters
- Lowercase conversion for consistency

These processed datasets are stored as pickle files for efficient loading during training.

Sources: [feature_extracter.py:46-47](), [feature_extracter.py:162-163]()

## Training Workflow

The training process follows a sequential approach where the Seq2Seq model is trained first and then used as a foundation for the RL model.

### Training Process Flow

```mermaid
flowchart TD
    A["Processed Dialog Data"] --> B["train.py"]
    
    B --> C{"training_type?"}
    
    C -->|"normal"| D["Seq2Seq_chatbot Training"]
    D --> E["model.py (Seq2Seq_chatbot)"]
    E --> F["Trained Seq2Seq Model"]
    
    C -->|"pg"| G["PolicyGradient_chatbot Training"]
    G --> H["rl_model.py (PolicyGradient_chatbot)"]
    F --> H
    I["Reversed Model"] --> H
    H --> J["Trained RL Model"]
    
    K["word_vector.bin"] --> E
    K --> H
    
    L["config.py"] -.-> B
```

Sources: [README.md:192-195](), [README.md:219-229]()

### Training Stages

1. **Seq2Seq Training**:
   - Uses `train.sh` to initiate training
   - Config parameter `training_type` set to 'normal'
   - Uses standard conversation pairs (question->answer)
   - Optimizes using supervised learning (cross-entropy loss)

2. **Reversed Model Training** (for RL reward calculation):
   - Similar to Seq2Seq but trained on reversed conversation pairs (answer->question)
   - Used to evaluate "ease of answering" in RL rewards
   - Pre-trained model can be downloaded using `download_reversed.sh`

3. **RL Model Training**:
   - Uses `train_RL.sh` to initiate training
   - Config parameter `training_type` set to 'pg' (policy gradient)
   - Builds upon pre-trained Seq2Seq model
   - Uses reversed model to calculate rewards
   - Optimizes using policy gradient to maximize rewards

Sources: [README.md:224-240]()

### Configuration

Training configurations are centralized in `config.py`, which includes:
- Network hyperparameters (dimensions, hidden units)
- Training parameters (batch size, learning rate)
- Word vector settings
- Training type selection (normal/pg)

Sources: [README.md:172-174]()

## Inference Workflow

The inference process allows the trained models to generate responses either as single responses or as part of a simulated conversation.

### Inference Process Flow

```mermaid
flowchart TD
    A["User Input"] --> B{"Model Selection"}
    
    B -->|"S2S"| C["Seq2Seq Model"]
    B -->|"RL"| D["RL Model"]
    
    C --> E{"Inference Type"}
    D --> E
    
    E -->|"Single Response"| F["run.sh"]
    E -->|"Dialog Simulation"| G["simulate.sh"]
    
    G --> H{"Simulation Type"}
    H -->|"1"| I["Consider Last Sentence"]
    H -->|"2"| J["Consider Last Two Sentences"]
    
    I --> K["Generated Response"]
    J --> K
    F --> K
```

Sources: [README.md:126-160](), [README.md:92-126]()

### Inference Methods

The system offers two main inference methods:

1. **Single Response Generation** (`run.sh`):
   - Directly generates one response for each input
   - Command syntax: `./script/run.sh <TYPE> <INPUT_FILE> <OUTPUT_FILE>`
   - TYPE can be "S2S" (Seq2Seq) or "RL" (Reinforcement Learning)

2. **Dialog Simulation** (`simulate.sh`):
   - Simulates a multi-turn conversation
   - Command syntax: `./script/simulate.sh <PATH_TO_MODEL> <SIMULATE_TYPE> <INPUT_FILE> <OUTPUT_FILE>`
   - SIMULATE_TYPE can be:
     - 1: Considers only the last sentence (user's utterance)
     - 2: Considers the last two sentences (user's utterance + chatbot's previous response)

Sources: [README.md:95-113](), [README.md:140-160]()

### Input and Output Format

For both inference methods:
- Input file contains one sentence per line, each representing the beginning of a dialog
- Output file contains the generated responses
- Example input file is available at `result/sample_input_new.txt`

## Data Flow in Code Entities

To help connect the conceptual workflow to actual code implementation, the following diagram illustrates how data flows through key code entities:

```mermaid
classDiagram
    class DataReader {
        +generate_training_batch()
        +get_batch_num()
    }
    
    class Seq2Seq_chatbot {
        +build_model()
        +train()
        +test()
        +generate_response()
    }
    
    class PolicyGradient_chatbot {
        +build_model()
        +train()
        +test()
        +generate_response()
        +calculate_reward()
    }
    
    class WordVector {
        +word_vector.bin
        +lookup(word)
    }
    
    class ConfigParams {
        +dim_wordvec
        +dim_hidden
        +n_words
        +batch_size
        +training_type
    }
    
    DataReader --> Seq2Seq_chatbot: Provides training batches
    DataReader --> PolicyGradient_chatbot: Provides training batches
    WordVector --> Seq2Seq_chatbot: Provides word embeddings
    WordVector --> PolicyGradient_chatbot: Provides word embeddings
    ConfigParams --> Seq2Seq_chatbot: Configures model
    ConfigParams --> PolicyGradient_chatbot: Configures model
    Seq2Seq_chatbot --> PolicyGradient_chatbot: Initialization weights
```

Sources: [README.md:7-13](), [README.md:15-21]()

## Key Scripts and Their Roles

The following table outlines the important scripts in the system and their roles in the workflow:

| Script | Purpose | Usage |
|--------|---------|-------|
| `parse.sh` | Parses the raw Cornell Movie-Dialogs Corpus | Used at the start of data processing |
| `train.sh` | Trains the Seq2Seq model | Used for initial model training |
| `train_RL.sh` | Trains the RL model | Used after Seq2Seq model is trained |
| `run.sh` | Generates single responses | Used for inference with trained models |
| `simulate.sh` | Simulates multi-turn conversations | Used for testing dialog capabilities |
| `download.sh` | Downloads pre-trained models | Used to skip training phase |
| `download_reversed.sh` | Downloads pre-trained reversed model | Used for RL training |

Sources: [README.md:85-94](), [README.md:194-195](), [README.md:227-240]()

## Word Vector Integration

Word vectors play a crucial role throughout the workflow:

```mermaid
flowchart TD
    A["tokenized_all_words.txt"] --> B["word2vec Training"]
    B --> C["word_vector.bin"]
    
    C --> D["Seq2Seq Model Training"]
    C --> E["RL Model Training"]
    C --> F["Response Generation"]
    
    G["feature_extracter.py"] --> B
```

Sources: [feature_extracter.py:16-20]()

The word vectors provide semantic understanding to the models, allowing them to process and generate meaningful responses based on word meanings and relationships.

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/RL/rl_model.py](python/RL/rl_model.py)
- [python/model.py](python/model.py)
- [requirements.txt](requirements.txt)

</details>



This document describes the neural network architectures used in the RL-Chatbot system. The system implements two primary models: a Sequence-to-Sequence (Seq2Seq) model for basic conversational response generation, and a Policy Gradient Reinforcement Learning (RL) model that builds upon the Seq2Seq foundation to optimize responses based on specific reward signals.

For information about the training process for these models, see [Training Process](#4). For details on inference and response generation, see [Inference and Evaluation](#5).

## Overview

The RL-Chatbot implements a dual-model approach:

1. **Seq2Seq Model**: A supervised learning model trained to predict the next sentence in a conversation
2. **Policy Gradient RL Model**: A reinforcement learning model that fine-tunes the Seq2Seq model using reward signals

Both models share a similar underlying architecture with an encoder-decoder framework using LSTM (Long Short-Term Memory) cells, but the RL model extends this with a policy gradient approach to optimize for specific conversational qualities.

```mermaid
flowchart TD
    subgraph "Model Architecture Overview"
        A["Input Utterance"] --> B["Word Vectors"]
        B --> C["Seq2Seq Model"]
        C --> D["Basic Response"]
        
        B --> E["Policy Gradient RL Model"]
        C -.-> E
        E --> F["Optimized Response"]
        
        G["Reward Function"] --> E
    end
```

Sources: [python/model.py](), [python/RL/rl_model.py]()

## Common Architecture Elements

Both the Seq2Seq and Policy Gradient RL models share key architectural components:

| Component | Description |
|-----------|-------------|
| Word Embeddings | 300-dimensional word vectors representing each word in the vocabulary |
| LSTM Cells | Two LSTM cells (lstm1 and lstm2) for encoding and decoding |
| Encoder-Decoder | Encoder processes input sentences, decoder generates responses |
| Shared Weights | The encoder and decoder share weights, similar to the approach in "Sequence to Sequence -- Video to Text" |

The models use two LSTM cells with the following structure:

```mermaid
classDiagram
    class LSTM1 {
        +Process input words
        +Generate internal representations
    }
    
    class LSTM2 {
        +Process concat(embedding, output1)
        +Generate output words
    }
    
    class WordEmbedding {
        +Word to vector mapping
        +Dimension: dim_hidden
    }
    
    class EncodeVector {
        +W: dim_wordvec x dim_hidden
        +b: dim_hidden
    }
    
    class EmbedWord {
        +W: dim_hidden x n_words
        +b: n_words
    }
    
    WordEmbedding --> LSTM1: word vectors
    LSTM1 --> LSTM2: output1
    LSTM2 --> EmbedWord: output2
    EncodeVector --> LSTM1: transforms input
```

Sources: [python/model.py:16-29](), [python/RL/rl_model.py:16-29]()

## Seq2Seq Model Architecture

The Seq2Seq model follows a standard encoder-decoder architecture using LSTM cells. This model is implemented in the `Seq2Seq_chatbot` class.

### Model Initialization

The model is initialized with the following parameters:

```
dim_wordvec: dimension of word embedding vectors
n_words: vocabulary size
dim_hidden: dimension of hidden state in LSTM
batch_size: number of samples per batch
n_encode_lstm_step: number of LSTM steps for encoder
n_decode_lstm_step: number of LSTM steps for decoder
```

Sources: [python/model.py:7-14]()

### Detailed Architecture

```mermaid
flowchart TD
    subgraph "Seq2Seq Model Architecture"
        A["Input Word Vectors"] --> B["Embedding Layer"]
        B --> C["LSTM1 (Encoder)"]
        C --> D["LSTM State"]
        D --> E["LSTM2 (Decoder)"]
        F["Word Embedding"] --> E
        E --> G["Output Word Probabilities"]
        G --> H["Generated Response"]
    end
```

The Seq2Seq model operates in two stages:

1. **Encoding Stage**:
   - Input sentences are converted to word vectors
   - Word vectors are processed through the LSTM1 cell
   - LSTM2 cell takes concatenated output from LSTM1 and a padding vector
   - The final state captures the meaning of the input sentence

2. **Decoding Stage**:
   - Starting with a beginning-of-sentence token
   - For each time step:
     - Current word embedding is fed to LSTM2 with LSTM1's output
     - Output probabilities are calculated for each word in vocabulary
     - The word with highest probability is selected
     - This word becomes input for the next time step

Sources: [python/model.py:31-95](), [python/model.py:97-147]()

### Model Components

```mermaid
flowchart LR
    subgraph "Seq2Seq_chatbot Components"
        A["Wemb (Word Embeddings)"] --> B["LSTM1"]
        A --> C["LSTM2"]
        B --> C
        
        D["encode_vector_W/b"] --> E["Input Transformation"]
        E --> B
        
        C --> F["embed_word_W/b"]
        F --> G["Word Probabilities"]
    end
```

Sources: [python/model.py:16-29]()

## Policy Gradient RL Model Architecture

The Policy Gradient RL model extends the Seq2Seq model by incorporating a reward function and policy gradient learning approach. This model is implemented in the `PolicyGradient_chatbot` class.

### Model Differences from Seq2Seq

While the core architecture remains similar to the Seq2Seq model, the RL model adds:

1. A reward placeholder to associate rewards with generated responses
2. A policy gradient loss calculation that incorporates the reward signal
3. Different handling of batch processing for reinforcement learning

```mermaid
flowchart TD
    subgraph "Policy Gradient RL Model"
        A["Input Word Vectors"] --> B["Seq2Seq Architecture"]
        B --> C["Generated Response"]
        C --> D["Reward Calculation"]
        D --> E["Policy Gradient Loss"]
        E --> F["Model Update"]
        F -.-> B
    end
```

Sources: [python/RL/rl_model.py:31-105]()

### Reward Calculation

The reward function evaluates generated responses based on multiple criteria, as described in the paper "Deep Reinforcement Learning for Dialogue Generation":

1. **Ease of Answering**: Penalizes responses that are difficult to answer
2. **Semantic Coherence**: Rewards responses that are semantically consistent with the conversation
3. **Information Flow**: Encourages more meaningful and diverse responses

The policy gradient approach uses these rewards to adjust the model parameters, prioritizing responses that maximize the expected reward.

```mermaid
flowchart LR
    subgraph "RL Reward Structure"
        A["Input Utterance"] --> B["Policy Network"]
        B --> C["Generated Response"]
        C --> D["Reward Function"]
        D --> E["Policy Gradient"]
        E --> F["Model Update"]
        
        subgraph "Reward Components"
            G["Ease of Answering"]
            H["Semantic Coherence"]
            I["Information Flow"]
        end
        
        G --> D
        H --> D
        I --> D
    end
```

Sources: [python/RL/rl_model.py:41-89](), [README.md:15-21]()

## Core Implementation Details

### Encoding Process

```mermaid
sequenceDiagram
    participant Input as "Input Word Vectors"
    participant Emb as "Word Embedding Layer"
    participant LSTM1 as "LSTM1 Cell"
    participant LSTM2 as "LSTM2 Cell"
    participant State as "Hidden State"
    
    Input->>Emb: Transform with encode_vector_W/b
    loop For each word in input sequence
        Emb->>LSTM1: Feed embedding at time t
        LSTM1->>State: Update hidden state
        LSTM1->>LSTM2: Pass output1
        LSTM2->>State: Update hidden state
    end
    Note right of State: Final state contains encoded meaning of input
```

Sources: [python/model.py:49-58](), [python/RL/rl_model.py:51-61]()

### Decoding Process

```mermaid
sequenceDiagram
    participant State as "Encoder Final State"
    participant Emb as "Word Embedding"
    participant LSTM1 as "LSTM1 Cell"
    participant LSTM2 as "LSTM2 Cell"
    participant Out as "Output Distribution"
    
    Note over Emb: Begin with <BOS> token
    loop For each step in output sequence
        Emb->>LSTM1: Pass padding
        State->>LSTM1: Pass encoder state
        LSTM1->>LSTM2: Pass output1
        Emb->>LSTM2: Pass current word embedding
        LSTM2->>Out: Generate word probabilities
        Out->>Emb: Select highest probability word
    end
```

Sources: [python/model.py:61-85](), [python/RL/rl_model.py:63-89]()

## Model Parameters and Hyperparameters

The model architecture is configurable through several key parameters:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `dim_wordvec` | Dimension of word embedding vectors | 300 |
| `n_words` | Vocabulary size | ~20,000 |
| `dim_hidden` | Dimension of hidden state in LSTM | 1000 |
| `batch_size` | Number of samples per batch | 64 |
| `n_encode_lstm_step` | Maximum number of words in encoder | 22 |
| `n_decode_lstm_step` | Maximum number of words in decoder | 22 |
| `lr` | Learning rate | 0.0001 |

These parameters can be adjusted in the config.py file to optimize model performance for different use cases or computational constraints.

Sources: [python/model.py:7-14](), [python/RL/rl_model.py:7-14]()

## Technical Implementation Details

The implementation uses TensorFlow 1.x with the following specific characteristics:

1. The LSTM cells are implemented using TensorFlow's `tf.contrib.rnn.BasicLSTMCell`
2. The model uses `state_is_tuple=False` for LSTM state representation
3. Word embeddings are initialized randomly in the range [-0.1, 0.1]
4. The Adam optimizer is used for both models with a learning rate of 0.0001

Both models have a dedicated generator function (`build_generator`) for inference, which allows for the generation of responses without calculating loss, making the inference process more efficient.

Sources: [python/model.py:19-20](), [python/RL/rl_model.py:19-20](), [requirements.txt:1-2]()

---

# Page: Seq2Seq Model

# Seq2Seq Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/model.py](python/model.py)
- [requirements.txt](requirements.txt)

</details>



This page details the implementation of the sequence-to-sequence (Seq2Seq) model in the RL-Chatbot system. The Seq2Seq model serves as the foundation for the chatbot's response generation capabilities, and is later enhanced using reinforcement learning techniques. For information about the Policy Gradient Reinforcement Learning model that builds upon this Seq2Seq model, see [Policy Gradient RL Model](#3.2).

## 1. Overview of Seq2Seq Model

The Seq2Seq model in RL-Chatbot is implemented as a neural machine translation architecture that transforms input sentences into output responses. Unlike traditional vanilla Seq2Seq implementations where encoder and decoder are separate models, this implementation uses two LSTM cells that share weights between encoding and decoding phases, similar to the approach described in the ICCV '15 paper "Sequence to Sequence -- Video to Text".

The model is designed to:
1. Encode input sentences into a fixed-length vector representation
2. Decode this representation into a target response
3. Learn to map conversational inputs to appropriate outputs

Sources: [README.md:5-13](). [python/model.py:6-14]()

## 2. Model Architecture

```mermaid
graph TD
    subgraph "Seq2Seq_chatbot"
        A[["Input Word Vectors"]] --> B["Encoder"]
        B --> C[["Context State"]]
        C --> D["Decoder"]
        D --> E[["Generated Response"]]
        
        subgraph "Encoder Components"
            B --> F["LSTM1"]
            F --> G["LSTM2"]
        end
        
        subgraph "Decoder Components"
            D --> H["LSTM1"]
            H --> I["LSTM2"]
            I --> J["Word Probability Layer"]
        end
        
        K[["Word Embeddings\n(Wemb)"]] -.-> D
    end
```

The Seq2Seq model is implemented in the `Seq2Seq_chatbot` class with the following key components:

1. **Input Processing**: Converts input words into vectors
2. **Encoder**: Two LSTM cells that process input word vectors sequentially
3. **Context State**: The final state of the encoder LSTMs that captures the meaning of the input
4. **Decoder**: The same two LSTM cells that generate output words one by one
5. **Word Probability Layer**: Calculates the probability distribution over the vocabulary

Sources: [python/model.py:6-29](), [README.md:11-13]()

### 2.1 Core Components

```mermaid
classDiagram
    class Seq2Seq_chatbot {
        +dim_wordvec
        +n_words
        +dim_hidden
        +batch_size
        +n_encode_lstm_step
        +n_decode_lstm_step
        +lr
        +Wemb
        +lstm1
        +lstm2
        +encode_vector_W
        +encode_vector_b
        +embed_word_W
        +embed_word_b
        +build_model()
        +build_generator()
    }
```

The model consists of these essential components:

1. **Word Embeddings (`Wemb`)**: A matrix that maps word indices to vectors
2. **LSTM Cells**: Two LSTM cells (`lstm1` and `lstm2`) for capturing sequential relationships
3. **Encoding Matrix**: Transforms word vectors (`encode_vector_W`, `encode_vector_b`)
4. **Output Projection**: Maps LSTM outputs to word probabilities (`embed_word_W`, `embed_word_b`)

These components are initialized in the constructor of the `Seq2Seq_chatbot` class.

Sources: [python/model.py:6-29]()

## 3. Encoding Process

```mermaid
sequenceDiagram
    participant I as "Input Words"
    participant WV as "Word Vectors"
    participant L1 as "LSTM1"
    participant L2 as "LSTM2"
    participant S as "Final State"
    
    I->>WV: Transform to vectors
    loop For each time step
        WV->>L1: Process word vector
        L1->>L2: Pass output
        L2->>S: Update state
    end
```

The encoding process transforms the input sentence into a fixed-length vector representation:

1. Word vectors are processed through a projection layer (using `encode_vector_W` and `encode_vector_b`)
2. The projected vectors are fed sequentially into the first LSTM cell (`lstm1`)
3. The output of `lstm1` is combined with padding and fed into the second LSTM cell (`lstm2`)
4. This process continues for `n_encode_lstm_step` steps
5. The final states of both LSTMs capture the meaning of the entire input sequence

In the code, this corresponds to the encoding stage section of the `build_model` method:

```python
# Encoding Stage
for i in range(0, self.n_encode_lstm_step):
    if i > 0:
        tf.get_variable_scope().reuse_variables()

    with tf.variable_scope("LSTM1"):
        output1, state1 = self.lstm1(wordvec_emb[:, i, :], state1)

    with tf.variable_scope("LSTM2"):
        output2, state2 = self.lstm2(tf.concat([padding, output1], 1), state2)
```

Sources: [python/model.py:49-58]()

## 4. Decoding Process

```mermaid
sequenceDiagram
    participant S as "Encoder State"
    participant E as "Word Embedding"
    participant L1 as "LSTM1"
    participant L2 as "LSTM2"
    participant O as "Output Word"
    
    S->>L1: Initialize with encoder state
    loop For each time step
        E->>L2: Current word embedding
        L1->>L2: LSTM1 output
        L2->>O: Calculate word probabilities
        O->>E: Next word embedding
    end
```

The decoding process generates the output response word by word:

1. The decoder starts with the encoder's final state
2. At each step:
   - For the first step, a special start token embedding is used
   - For subsequent steps, the embedding of the previously generated word is used
3. The current word embedding and the output of `lstm1` are fed into `lstm2`
4. The output of `lstm2` is projected to vocabulary size (using `embed_word_W` and `embed_word_b`)
5. The word with the highest probability is selected
6. This process repeats for `n_decode_lstm_step` steps or until an end token is generated

The implementation can be found in the decoding stage section of the `build_model` method:

```python
# Decoding Stage
for i in range(0, self.n_decode_lstm_step):
    with tf.device("/cpu:0"):
        current_embed = tf.nn.embedding_lookup(self.Wemb, caption[:, i])

    tf.get_variable_scope().reuse_variables()

    with tf.variable_scope("LSTM1"):
        output1, state1 = self.lstm1(padding, state1)

    with tf.variable_scope("LSTM2"):
        output2, state2 = self.lstm2(tf.concat([current_embed, output1], 1), state2)

    # Calculate loss and probabilities...
```

Sources: [python/model.py:60-85]()

## 5. Training Process

The training process for the Seq2Seq model involves:

1. **Input Preparation**: 
   - Converting input sentences to word vectors
   - Preparing target responses with appropriate masking

2. **Forward Pass**:
   - Encoding the input sentence
   - Decoding to generate predictions
   - Computing cross-entropy loss between predictions and target responses

3. **Backward Pass**:
   - Computing gradients of the loss with respect to model parameters
   - Updating parameters using the Adam optimizer

```mermaid
flowchart TD
    A[["Training Data"]] --> B["Word Vectors & Targets"]
    B --> C["Encoder"]
    C --> D["Context State"]
    D --> E["Decoder"]
    E --> F["Word Probabilities"]
    G[["Target Words"]] --> H["Cross-Entropy Loss"]
    F --> H
    H --> I["Adam Optimizer"]
    I --> J["Update Model Parameters"]
```

The model's loss function is cross-entropy, which measures the difference between the predicted probability distribution and the target distribution. The model is optimized using Adam optimizer with a learning rate of `lr` (default: 0.0001).

Sources: [python/model.py:31-95](), [requirements.txt:1-2]()

## 6. Generation Process

```mermaid
flowchart TD
    A[["Input Sentence"]] --> B["Word Vectors"]
    B --> C["Encoder"]
    C --> D["Encoder State"]
    D --> E["Decoder"]
    
    F[["Start Token"]] --> E
    E --> G["Word Probability"]
    G --> H["Select Max Probability Word"]
    H --> I{{"Is EOS or\nMax Length?"}}
    I -->|"No"| J["Embed Selected Word"]
    J --> E
    I -->|"Yes"| K[["Complete Response"]]
```

The generation process, implemented in the `build_generator` method, produces responses for new inputs:

1. The input sentence is encoded as in the training process
2. Generation starts with a special start token (index 1)
3. At each step:
   - The current token is embedded
   - The embedded vector is fed through the decoder
   - The decoder outputs a probability distribution over the vocabulary
   - The word with the highest probability is selected
   - This word is used as input for the next step
4. The process continues until an end token is generated or the maximum length is reached

This process enables the model to generate conversational responses to unseen inputs.

Sources: [python/model.py:97-147]()

## 7. Seq2Seq Model Usage in the System

The Seq2Seq model serves two primary roles in the RL-Chatbot system:

1. **Standalone Chatbot**: It can function as a complete chatbot, generating responses based on input sentences.

2. **Foundation for RL Model**: More importantly, it serves as the starting point for the reinforcement learning model, which further optimizes responses using policy gradients.

```mermaid
flowchart TD
    A[["Training Data"]] --> B["Seq2Seq Model Training"]
    B --> C[["Trained Seq2Seq Model"]]
    
    subgraph "Usage Paths"
        C --> D["Direct Response Generation"]
        C --> E["RL Model Training"]
        E --> F["RL Model"]
        F --> G["Enhanced Response Generation"]
    end
    
    subgraph "Scripts"
        H["train.sh"]
        I["test.sh"]
        J["simulate.sh"]
        K["train_RL.sh"]
    end
    
    H --> B
    I --> D
    J --> D
    K --> E
```

To use the Seq2Seq model for generating responses, you can run:

```bash
./script/run.sh S2S <INPUT_FILE> <OUTPUT_FILE>
```

Or to simulate a dialogue:

```bash
./script/simulate.sh model/Seq2Seq/model-77 <SIMULATE_TYPE> <INPUT_FILE> <OUTPUT_FILE>
```

The system recommends training the Seq2Seq model for at least 30 epochs before transitioning to RL training, ensuring the base model has learned stable conversation patterns.

Sources: [README.md:91-125](), [README.md:220-226]()

## 8. Technical Implementation Details

The Seq2Seq model is implemented using TensorFlow 1.0.1 and requires several dependencies:

- TensorFlow 1.0.1 (CPU and GPU versions)
- Gensim 1.0.1 (for word vectors)
- NumPy 1.12.*

The model is designed to run on both CPU and GPU, with specific operations explicitly assigned to the CPU when necessary (such as embedding lookups).

Key hyperparameters for the model include:
- Word vector dimension (`dim_wordvec`)
- Number of words in vocabulary (`n_words`)
- Hidden state dimension (`dim_hidden`)
- Batch size (`batch_size`)
- Number of encoding and decoding steps (`n_encode_lstm_step`, `n_decode_lstm_step`)
- Learning rate (`lr`)

These hyperparameters can be configured in the `python/config.py` file.

Sources: [python/model.py:6-29](), [requirements.txt:1-4](), [README.md:172-174]()

---

# Page: Policy Gradient RL Model

# Policy Gradient RL Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/RL/rl_model.py](python/RL/rl_model.py)
- [python/RL/train.py](python/RL/train.py)
- [requirements.txt](requirements.txt)

</details>



## Overview and Purpose

The Policy Gradient Reinforcement Learning (RL) model in this system builds upon the sequence-to-sequence (Seq2Seq) model to generate more engaging and contextually appropriate responses. While the Seq2Seq model is trained using supervised learning with fixed dialog pairs, the Policy Gradient model uses reinforcement learning to optimize responses based on specific reward signals that encourage desirable conversational qualities.

This document explains the architecture, training process, and reward mechanisms of the Policy Gradient model. For information about the underlying Seq2Seq model, see [Seq2Seq Model](#3.1).

Sources: [README.md:15-21](), [python/RL/rl_model.py:6-15]()

## Model Architecture

The Policy Gradient RL model is implemented as the `PolicyGradient_chatbot` class. It maintains a similar core architecture to the Seq2Seq model but adds reinforcement learning capabilities.

```mermaid
graph TD
    subgraph "PolicyGradient_chatbot Architecture"
        A["Input Word Vectors"] --> B["Encoder LSTM1"]
        B --> C["Encoder State"]
        A --> D["Word Vector Embedding Layer"]
        D --> B
        C --> E["Decoder LSTM1"]
        F["Previous Word"] --> G["Word Embedding Layer"]
        G --> H["Decoder LSTM2"]
        E --> H
        H --> I["Output Word Probabilities"]
        I --> J["Action Selection"]
        J --> K["Reward Calculation"]
        K --> L["Policy Gradient Update"]
        L --> E
    end
```

Key components:
- **Word Embeddings**: Word vectors of dimension `dim_wordvec` (300)
- **Encoder**: A two-layer LSTM network that processes input sequences
- **Decoder**: A two-layer LSTM network that generates output sequences
- **Policy Network**: The combined encoder-decoder architecture acts as the policy network
- **Action Selection**: Selecting words based on output probabilities
- **Reward Function**: Evaluates generated responses and provides feedback signals

Sources: [python/RL/rl_model.py:6-28](), [python/RL/rl_model.py:31-105]()

## Training Process Flow

The Policy Gradient model is trained after initial Seq2Seq training. The training process follows these steps:

```mermaid
flowchart TD
    A["Load Pretrained Seq2Seq Model"] --> B["Initialize Policy Gradient Model"]
    B --> C["Load Reversed Seq2Seq Model"]
    C --> D["Process Input Batch"]
    D --> E["Generate Responses\nusing Current Policy"]
    E --> F["Calculate Rewards"]
    F --> G["Update Policy using\nPolicy Gradient"]
    G --> H["Repeat for Next Batch"]
    H --> D
    
    subgraph "Reward Calculation"
        F1["Calculate Ease of Answering"] --> F
        F2["Calculate Semantic Coherence"] --> F
    end
```

The policy gradient training process differs from standard sequence-to-sequence training by incorporating a reward signal that guides the model toward generating better responses according to specific criteria.

Sources: [python/RL/train.py:264-470](), [README.md:218-227]()

## Reward Function

The reward function evaluates the quality of generated responses based on multiple criteria:

```mermaid
graph TD
    subgraph "Reward Calculation Process"
        A["Generated Response"] --> B["Ease of Answering\nPenalty"]
        A --> C["Semantic Coherence\nMeasurement"]
        B --> D["Combined Reward Score"]
        C --> D
        D --> E["Normalized Reward via Sigmoid"]
    end
```

The reward components include:

1. **Ease of Answering**: Penalizes generic, dull responses by measuring similarity to a predefined set of dull responses. Lower similarity means higher reward.
   
2. **Semantic Coherence**: Measures how well the response relates to the input. Uses both forward and backward models:
   - Forward coherence: How likely is this response given the input?
   - Backward coherence: How likely is the input given this response?

3. **Information Flow**: (Commented in code but not actively used) Would measure the semantic relationship between consecutive turns.

These rewards are combined and normalized using a sigmoid function to create the final reward signal used for policy gradient updates.

Sources: [python/RL/train.py:214-262](), [README.md:19-21]()

## Implementation Details

### PolicyGradient_chatbot Class

The `PolicyGradient_chatbot` class implements the core model architecture with two main methods:

1. **build_model()**: Creates the computation graph for training
   - Takes word vectors, captions, caption masks, and rewards as inputs
   - Returns training operation, loss, and intermediate values

2. **build_generator()**: Creates the computation graph for inference
   - Takes word vectors as input
   - Returns generated words and associated features

```mermaid
classDiagram
    class PolicyGradient_chatbot {
        +dim_wordvec
        +n_words
        +dim_hidden
        +batch_size
        +n_encode_lstm_step
        +n_decode_lstm_step
        +lr
        +Wemb
        +lstm1
        +lstm2
        +encode_vector_W
        +encode_vector_b
        +embed_word_W
        +embed_word_b
        +build_model()
        +build_generator()
    }
```

The class maintains dimensionality parameters, model weights, and LSTM cells required for the encoder-decoder architecture.

Sources: [python/RL/rl_model.py:6-165]()

### Policy Gradient Training Loop

The training loop for policy gradient follows these steps:

1. Generate responses using the current policy
2. Evaluate responses using the reward function
3. Update the policy using rewards to guide learning

```
For each batch:
  1. Process input batch (word vectors, captions)
  2. Generate responses using current policy
  3. Calculate rewards for generated responses:
     - Ease of answering (dull loss)
     - Semantic coherence (forward and backward entropy)
  4. Update policy using rewards
```

This reinforcement learning approach allows the model to improve beyond what is possible with pure supervised learning.

Sources: [python/RL/train.py:326-467]()

## Model Configuration and Training Options

The training process is configured through parameters in the config file, with key settings including:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| training_type | Type of training ('normal' or 'pg') | Configured in config.py |
| dim_wordvec | Dimension of word vectors | 300 |
| dim_hidden | Dimension of hidden layers | 1000 |
| n_encode_lstm_step | Number of encoder LSTM steps | 44 (22+22) |
| n_decode_lstm_step | Number of decoder LSTM steps | 22 |
| learning_rate | Learning rate for optimization | 0.0001 |
| batch_size | Batch size for training | From config.py |

The training process requires both a pre-trained Seq2Seq model and a reversed Seq2Seq model (which predicts input from output) for reward calculation.

Sources: [python/RL/train.py:25-59](), [README.md:219-245]()

## Integration with Seq2Seq Model

The Policy Gradient RL model builds upon the Seq2Seq model, using it as a foundation:

```mermaid
graph TD
    subgraph "Training Pipeline"
        A["Cornell Movie Dialog\nCorpus"] --> B["Data Processing"]
        B --> C["Seq2Seq Training\n(Normal Mode)"]
        C --> D["Pre-trained\nSeq2Seq Model"]
        D --> E["Policy Gradient Training\n(PG Mode)"]
        E --> F["Final RL-enhanced\nChatbot Model"]
        G["Reversed Seq2Seq Model"] --> E
    end
```

Key integration points:
1. Initial model weights come from the pre-trained Seq2Seq model
2. The reversed Seq2Seq model is used for semantic coherence reward calculation
3. The same vocabulary and word embeddings are used across both models

The recommended training process involves first training with the 'normal' mode (standard Seq2Seq) for at least 30 epochs until stable, then switching to 'pg' mode (Policy Gradient) to optimize the reward function.

Sources: [README.md:219-227](), [python/RL/train.py:285-324]()

## Usage for Response Generation

Once trained, the Policy Gradient model can be used to generate responses in two ways:

1. **Single Response Generation**: Generating a direct reply to an input sentence
   ```bash
   ./script/run.sh RL <INPUT_FILE> <OUTPUT_FILE>
   ```

2. **Dialog Simulation**: Simulating a conversation with multiple turns
   ```bash
   ./script/simulate.sh model/RL/model-56-3000 <SIMULATE_TYPE> <INPUT_FILE> <OUTPUT_FILE>
   ```
   
   Where `<SIMULATE_TYPE>` can be 1 (considering only the last sentence) or 2 (considering the last two sentences).

The Policy Gradient model generally produces more interesting and contextually appropriate responses compared to the basic Seq2Seq model, as it has been optimized for conversational qualities beyond simple prediction accuracy.

Sources: [README.md:78-126](), [README.md:246-266]()

---

# Page: Word Vectors

# Word Vectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/word_vector.bin](model/word_vector.bin)
- [requirements.txt](requirements.txt)

</details>



## Purpose

This document describes the word vector component in the RL-Chatbot system and how it enables semantic understanding for both the Seq2Seq and Policy Gradient models. Word vectors serve as the foundation for natural language processing by mapping words to numerical representations that capture semantic relationships. For information about the specific model architectures that use these vectors, see [Seq2Seq Model](#3.1) and [Policy Gradient RL Model](#3.2).

## Word Vector Overview

Word vectors (also known as word embeddings) are dense vector representations that map words to a continuous vector space where semantically similar words are positioned close together. In the RL-Chatbot system, these vectors are a critical component that bridges natural language text to the numerical form required by neural networks.

```mermaid
graph LR
    subgraph "Natural Language"
        A["Input Words"]
    end
    
    subgraph "Word Vector Component"
        B["Word Vector Lookup"]
        C["model/word_vector.bin"]
    end
    
    subgraph "Neural Network Space"
        D["Numerical Vectors"]
        E["Embedding Layer"]
    end
    
    A --> B
    C --> B
    B --> D
    D --> E
```

Sources: `README.md:85-87`, `requirements.txt:3`

## Implementation in RL-Chatbot

The RL-Chatbot system uses gensim (version 1.0.1) to load and manipulate pre-trained word vectors stored in a binary file at `model/word_vector.bin`. This file is obtained during the setup process via the download.sh script.

```mermaid
flowchart TD
    A["script/download.sh"] --> B["Downloads word_vector.bin"]
    B --> C["model/word_vector.bin"]
    C --> D["gensim.models.KeyedVectors"]
    D --> E["Embedding Layer"]
    E --> F["Seq2Seq_chatbot.build_model()"]
    E --> G["PolicyGradient_chatbot.build_model()"]
```

Sources: `README.md:88-93`, `requirements.txt:3`

## Configuration Parameters

Word vector implementation in the RL-Chatbot system is controlled by several parameters defined in the configuration file:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `dim_wordvec` | Dimensionality of word vectors | Defined in config.py |
| `n_words` | Vocabulary size | Defined in config.py |

These parameters are used during model initialization to set up the embedding layers and vocabulary size.

Sources: `README.md:172-174`

## Integration with Models

### Word Vector Flow in Training

Word vectors are essential during both training phases in the RL-Chatbot system. The following diagram illustrates how word vectors are used during model training:

```mermaid
sequenceDiagram
    participant Data as Data_Reader
    participant WV as Word_Vector
    participant S2S as Seq2Seq_chatbot
    participant RL as PolicyGradient_chatbot
    
    Data->>S2S: Provide training batches
    WV->>S2S: Provide word embeddings
    S2S->>S2S: Train on text data
    
    S2S->>RL: Provide trained model
    Data->>RL: Provide training examples
    WV->>RL: Provide word embeddings
    RL->>RL: Train with policy gradients
```

Sources: `README.md:218-226`

### Word Vector Flow in Inference

During inference, word vectors bridge the gap between user input text and the model's internal representation:

```mermaid
graph TD
    A["User Input Text"] --> B["Tokenization"]
    B --> C["Word to ID Mapping"]
    C --> D["Word Vector Lookup"]
    D --> E["Vector Representation"]
    
    F["model/word_vector.bin"] --> D
    
    E --> G["Seq2Seq Model Encoder/Decoder"]
    E --> H["RL Model Policy Network"]
    
    G --> I["Generated Response (S2S)"]
    H --> J["Generated Response (RL)"]
```

Sources: `README.md:128-142`

## Code Structure and Dependencies

The word vector component interacts with multiple parts of the codebase:

```mermaid
classDiagram
    class Seq2Seq_chatbot {
        +dim_wordvec
        +n_words
        +build_model()
        +build_generator()
    }
    
    class PolicyGradient_chatbot {
        +dim_wordvec
        +n_words
        +build_model()
        +build_generator()
    }
    
    class Word_Vector {
        +model/word_vector.bin
        +provides semantic vectors
    }
    
    class Config {
        +dim_wordvec
        +n_words
    }
    
    Word_Vector --> Seq2Seq_chatbot: provides embeddings
    Word_Vector --> PolicyGradient_chatbot: provides embeddings
    Config --> Seq2Seq_chatbot: configures
    Config --> PolicyGradient_chatbot: configures
```

Sources: `README.md:172-174`, `requirements.txt:3`

## Semantic Understanding in the RL Model

In the RL model, word vectors play a crucial role in the reward calculation, especially for measuring semantic coherence between queries and responses:

```mermaid
flowchart LR
    A["User Question"] --> B["Word Vectors"]
    C["Generated Response"] --> D["Word Vectors"]
    
    B --> E["Semantic Coherence\nCalculation"]
    D --> E
    
    E --> F["Reward Function"]
    G["Ease of Answering"] --> F
    H["Information Flow"] --> F
    
    F --> I["Policy Gradient Update"]
```

Sources: `README.md:15-21`

## System Requirements

The word vector component contributes to the system's memory requirements. The pre-trained word vector file can be substantial in size, and loading it into memory requires adequate RAM:

| Requirement | Specification | Relevance to Word Vectors |
|-------------|--------------|----------------------------|
| Memory | 16GB DDR3 (recommended) | Needed to load word vectors into memory |
| Storage | Varies based on vector file size | For storing the word_vector.bin file |
| GPU | GeForce GTX 1070 8GB (recommended) | For efficient vector operations during training |

Sources: `README.md:269-273`

## Acquisition and Installation

The pre-trained word vectors are downloaded during the initial setup:

```bash
pip install -r requirements.txt  # Installs gensim for working with word vectors
./script/download.sh             # Downloads word_vector.bin file
```

When training a new model or using a pre-trained one, these word vectors provide the semantic foundation necessary for understanding and generating human-like text.

Sources: `README.md:85-93`, `requirements.txt:3`

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/RL/train.py](python/RL/train.py)
- [python/train.py](python/train.py)
- [requirements.txt](requirements.txt)

</details>



This document explains the training process for the RL-Chatbot system, which involves a two-stage approach: first training a sequence-to-sequence (Seq2Seq) model using supervised learning, and then training a reinforcement learning (RL) model using policy gradient techniques. For information about data preprocessing, see [Data Preprocessing](#4.1), and for details about the specific model architectures, see [Model Architecture](#3).

## Training Workflow Overview

The RL-Chatbot system follows a sequential training process that builds multiple models in stages:

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Train Seq2Seq Model"]
    B --> C["Train Reversed Seq2Seq Model\n(Optional for RL)"]
    B --> D["Train RL Model"]
    C --> D
    
    subgraph "Training Types"
        E["'normal' training mode\n(Standard supervised learning)"]
        F["'pg' training mode\n(Policy gradient RL)"]
    end
    
    E --> B
    E --> C
    F --> D
    
    G["Word Vector Embeddings"] --> B
    G --> C
    G --> D
    
    H["Configuration Parameters\n(python/config.py)"] -.-> B
    H -.-> C
    H -.-> D
```

Sources: [python/train.py:85-194](), [python/RL/train.py:264-470](), [README.md:164-245]()

## Seq2Seq Model Training

The Seq2Seq model is trained first using supervised learning on the processed Cornell Movie-Dialogs Corpus.

```mermaid
sequenceDiagram
    participant DR as "Data_Reader"
    participant Model as "Seq2Seq_chatbot"
    participant WV as "Word_Vector"
    participant TF as "TensorFlow Session"
    
    Note over Model: Build encoder-decoder model
    Model->>TF: Register model architecture
    
    loop For each epoch
        loop For each batch
            DR->>Model: batch_X, batch_Y = generate_training_batch()
            WV->>Model: Convert words to vectors
            Model->>TF: Forward pass (train_op)
            TF->>Model: Compute loss
            TF->>Model: Backpropagate and update weights
        end
        Model->>TF: Save model checkpoint
    end
```

### Training Process Flow

1. Initialize the `Seq2Seq_chatbot` model with configuration parameters
2. Build the model architecture with an encoder and decoder
3. For each epoch:
   - Generate batches of input-output pairs using `Data_Reader`
   - Convert input words to word vectors using pre-trained embeddings
   - Compute loss and update model weights using TensorFlow's optimizer
   - Save model checkpoints periodically

### Key Implementation Details

The Seq2Seq training is implemented in `train.py` and includes:

- Word vector embedding lookups for input sequences
- Padding sequences to fixed length
- Masking for variable-length sequences
- Cross-entropy loss computation
- Gradient descent optimization

Sources: [python/train.py:85-192](), [README.md:192-196]()

## Reinforcement Learning Training

After the Seq2Seq model is trained to stability, the RL model is trained using policy gradient techniques to optimize a reward function.

```mermaid
flowchart TD
    A["Pretrained Seq2Seq Model"] --> B["PolicyGradient_chatbot"]
    C["Reversed Seq2Seq Model"] --> D["Reward Calculation"]
    
    B --> E["Generate Response\n(Action Sampling)"]
    E --> D
    
    D --> F["Reward Function"]
    F --> G["Policy Gradient Update"]
    G --> B
    
    subgraph "Reward Components"
        H["Ease of Answering"]
        I["Semantic Coherence"]
    end
    
    H --> F
    I --> F
    
    J["Word Vector Embeddings"] --> B
    K["Configuration Parameters"] -.-> B
    K -.-> F
```

### RL Training Process Flow

1. Initialize the `PolicyGradient_chatbot` model, building upon the pre-trained Seq2Seq model
2. Load a pre-trained reversed Seq2Seq model (predicts source from target)
3. For each training iteration:
   - Sample responses (actions) from the current policy
   - Evaluate actions using the reward function
   - Calculate policy gradients with respect to the rewards
   - Update the policy network parameters

### Policy Gradient Training Modes

The RL training supports two modes controlled by the `training_type` parameter in `config.py`:

| Training Type | Description |
|---------------|-------------|
| 'normal' | Standard supervised learning (same as Seq2Seq training) |
| 'pg' | Policy gradient reinforcement learning |

The training type needs to be set to 'normal' first to establish a stable model before switching to 'pg' mode for policy optimization.

Sources: [python/RL/train.py:264-468](), [README.md:218-224]()

## Reward Function Design

The reward function for the RL model combines multiple objectives to encourage responses that are both coherent and engaging.

```mermaid
flowchart LR
    A["Generated Response"] --> B["Reward Calculation"]
    
    subgraph "Reward Components"
        C["Ease of Answering\n(Avoid dull responses)"]
        D["Semantic Coherence\n(Forward & Backward model entropy)"]
        E["Information Flow\n(Optional component)"]
    end
    
    C --> B
    D --> B
    E -.-> B
    
    B --> F["Sigmoid Normalization"]
    F --> G["Final Reward Values"]
    
    H["Dull Response Set"] --> C
    I["Forward Model"] --> D
    J["Backward Model"] --> D
```

### Reward Component Details

1. **Ease of Answering**: Penalizes generic/dull responses
   - Uses a predefined set of dull responses
   - Calculates how similar the generated response is to these dull responses
   - Adds negative weight if too similar

2. **Semantic Coherence**: Rewards meaningful and contextually appropriate responses
   - Forward model: How well does the source predict the target?
   - Backward model: How well does the target predict the source?
   - Uses entropy measures from both models

3. **Information Flow**: Optional component that measures information transfer
   - Not fully implemented in the current version

The final reward is obtained by combining these components and applying a sigmoid function to normalize values.

Sources: [python/RL/train.py:217-262](), [python/RL/train.py:378-422]()

## Training Configuration and Hyperparameters

The training process is controlled by various configuration parameters defined in `config.py`.

### Common Training Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `dim_wordvec` | Dimension of word embeddings | 300 |
| `dim_hidden` | Dimension of hidden layers | 1000 |
| `n_encode_lstm_step` | Maximum number of encoding steps | 22 + 22 |
| `n_decode_lstm_step` | Maximum number of decoding steps | 22 |
| `learning_rate` | Learning rate for optimization | 0.0001 |
| `batch_size` | Number of samples per batch | 100 |
| `word_count_threshold` | Minimum word frequency to include in vocabulary | Varies |

### Training Control Parameters

| Parameter | Description |
|-----------|-------------|
| `CHECKPOINT` | Whether to resume from a checkpoint |
| `training_type` | Training type ('normal' or 'pg') |
| `start_epoch` | Starting epoch number |
| `start_batch` | Starting batch number |
| `MAX_TURNS` | Maximum dialog simulation turns |

### Training Scripts

Two main scripts control the training process:
- `./script/train.sh`: Trains the Seq2Seq model
- `./script/train_RL.sh`: Trains the RL model with policy gradient

Sources: [python/train.py:17-35](), [python/RL/train.py:25-59](), [README.md:171-240]()

## Training Progression Visualization

The following diagram shows how a model progresses through the training phases:

```mermaid
gantt
    title "RL-Chatbot Training Timeline"
    dateFormat X
    axisFormat %s
    
    section "Seq2Seq Training"
    Initial Training           :a1, 0, 30
    Fine-tuning               :a2, after a1, 10
    
    section "Reversed Model"
    Training (Optional)       :b1, 0, 30
    
    section "RL Training"
    Initial RL Integration    :c1, after a2, 10
    Policy Gradient Training  :c2, after c1, 20
    Final Tuning              :c3, after c2, 10
```

Sources: [README.md:218-224](), [python/RL/train.py:264-470]()

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/feature_extracter.py](python/feature_extracter.py)
- [requirements.txt](requirements.txt)

</details>



This document explains how the Cornell Movie-Dialogs Corpus is processed to create training data for the RL-Chatbot system. The preprocessing pipeline transforms raw movie dialog data into multiple structured formats suitable for training both the Seq2Seq and Reinforcement Learning models.

For information about using this processed data to train the Seq2Seq model, see [Seq2Seq Training](#4.2). For details on training the RL model with this data, see [Reinforcement Learning Training](#4.3).

## Data Source

The system uses the Cornell Movie-Dialogs Corpus, which contains a large collection of fictional conversations extracted from movie scripts. To set up the data source:

1. Download the Cornell Movie-Dialogs Corpus
2. Unzip it
3. Move all *.txt files into the data/ directory

The main files needed from this corpus are:
- movie_lines.txt - Contains individual dialog lines
- movie_conversations.txt - Contains conversation flows (sequences of lines)

```bash
pip install -r requirements.txt
./script/parse.sh
```

Sources: [README.md:177-190](), [requirements.txt:1-4]()

## Preprocessing Pipeline

### Pipeline Overview

The data preprocessing transforms raw dialog data into trainable conversation pairs through several steps.

**Data Preprocessing Workflow**
```mermaid
flowchart TD
    A["Cornell Movie-Dialogs Corpus"] --> B["script/parse.sh"]
    B --> C["data/movie_lines.txt"]
    B --> D["data/movie_conversations.txt"]
    C --> E["data/utterance_dict"]
    D --> F["raw_movie_conversations"]
    E --> G["python/feature_extracter.py"]
    F --> G
    G --> H["word2vec.Word2Vec()"]
    H --> I["model/word_vector.bin"]
    G --> J["refine() Function"]
    J --> K["data/conversations_lenmax22"]
    J --> L["data/reversed_conversations_lenmax22"]
    J --> M["data/conversations_lenmax22_former_sents2"]
```

Sources: [python/feature_extracter.py:12-21](), [README.md:177-190]()

### Word Vector Creation

Word vectors provide numerical representations of words, enabling the neural network to process natural language. The system uses Word2Vec with the following configuration:

- Vector size: 300 dimensions
- Input: tokenized_all_words.txt (generated by parse.sh)
- Output: model/word_vector.bin

The word vector model is created using the gensim library:

```python
corpus = word2vec.Text8Corpus("data/tokenized_all_words.txt")
word_vector = word2vec.Word2Vec(corpus, size=WORD_VECTOR_SIZE)
word_vector.wv.save_word2vec_format("model/word_vector.bin", binary=True)
```

Sources: [python/feature_extracter.py:16-21]()

### Text Refinement

All text undergoes refinement through the `refine()` function to standardize and clean the input data:

**Text Refinement Process**
```mermaid
flowchart LR
    A["Raw Text"] --> B["refine(data)"]
    B --> C["re.findall('[a-zA-Z\'-]+', data)"]
    C --> D["''.join(word.split('\\''))"]
    D --> E["' '.join(words)"]
    E --> F["Refined Text"]
```

The refinement process:
1. Extracts only alphabetic characters and certain punctuation using regex
2. Removes apostrophes to simplify the vocabulary
3. Joins the words back together with spaces

Sources: [python/feature_extracter.py:24-29]()

## Conversation Processing

The system processes conversations into multiple formats to support different training needs. All formats limit sentence length to a maximum of 22 words.

**Conversation Processing Types**
```mermaid
graph TD
    A["raw_movie_conversations"] --> B["feature_extracter.py"]
    B --> C["Standard Conversations"]
    B --> D["Reversed Conversations"]
    B --> E["Context Conversations"]
    
    C --> F["(con_a, con_b)"]
    D --> G["(con_b, con_a)"]
    E --> H["(con_a_1 + con_a_2, con_b)"]
```

### Standard Conversations

The standard conversation format pairs consecutive utterances, where each input sentence expects the following sentence as its target response.

```python
# Process standard conversations (A->B format)
conversations = []
for conversation in raw_movie_conversations:
    # Parse conversation IDs
    for i in range(len(conversation)-1):
        con_a = utterance_dict[conversation[i]]
        con_b = utterance_dict[conversation[i+1]]
        if len(con_a.split()) <= 22 and len(con_b.split()) <= 22:
            con_a = [refine(w) for w in con_a.lower().split()]
            conversations.append((con_a, con_b))
```

This format is saved to `data/conversations_lenmax22`.

Sources: [python/feature_extracter.py:147-171]()

### Reversed Conversations

The reversed conversation format switches input and target sentences, creating pairs where the response becomes the input and vice versa. This is primarily used for training the reverse model needed during reinforcement learning.

```python
# Process reversed conversations (B->A format)
conversations = []
for conversation in raw_movie_conversations:
    # Parse conversation IDs
    for i in range(len(conversation)-1):
        con_a = utterance_dict[conversation[i+1]].strip()
        con_b = utterance_dict[conversation[i]].strip()
        if len(con_a.split()) <= 22 and len(con_b.split()) <= 22:
            con_a = [refine(w) for w in con_a.lower().split()]
            conversations.append((con_a, con_b))
```

This format is saved to `data/reversed_conversations_lenmax22`.

Sources: [python/feature_extracter.py:31-55]()

### Context-Aware Conversations

The context-aware format includes previous utterances as context for the input, allowing the model to generate more contextually appropriate responses.

```python
# Process context-aware conversations (A+A'->B format)
conversations = []
for conversation in raw_movie_conversations:
    # Parse conversation IDs
    con_a_1 = ''
    for i in range(len(conversation)-1):
        con_a_2 = utterance_dict[conversation[i]]
        con_b = utterance_dict[conversation[i+1]]
        if len(con_a_1.split()) <= 22 and len(con_a_2.split()) <= 22 and len(con_b.split()) <= 22:
            con_a = "{} {}".format(con_a_1, con_a_2)
            con_a = [refine(w) for w in con_a.lower().split()]
            conversations.append((con_a, con_b))
        con_a_1 = con_a_2
```

This format is saved to `data/conversations_lenmax22_former_sents2`.

Sources: [python/feature_extracter.py:116-145]()

## Data Statistics and Constraints

To ensure effective training, the system applies several constraints to the data:

- Maximum sentence length of 22 words
- Only alphabetic characters and specific punctuation are preserved
- All text is converted to lowercase

Statistics about the processed data are calculated and saved:

```python
# Calculate statistics
max_a = -1
max_b = -1
sum_a = 0.
sum_b = 0.
len_a_list = []
len_b_list = []
for i in range(len(conversations)):
    len_a = len(conversations[i][0])
    len_b = len(conversations[i][1].split())
    # Track max and average lengths
    sum_a += len_a
    sum_b += len_b
    len_a_list.append(len_a)
    len_b_list.append(len_b)
```

These statistics help understand the characteristics of the training data and inform model architecture decisions.

Sources: [python/feature_extracter.py:58-82]()

## Summary

The data preprocessing workflow transforms raw movie dialog data from the Cornell Movie-Dialogs Corpus into structured conversation pairs suitable for training the chatbot models. Key aspects include:

1. Creating word vectors for semantic understanding
2. Cleaning and refining text through the `refine()` function
3. Generating multiple conversation formats:
   - Standard (A→B)
   - Reversed (B→A)
   - Context-aware (A+A'→B)
4. Applying length constraints (max 22 words)
5. Calculating statistics on the training data

The processed data serves as input for both the Seq2Seq model training and the subsequent Reinforcement Learning training.

Sources: [python/feature_extracter.py:1-171](), [README.md:177-190]()

---

# Page: Seq2Seq Training

# Seq2Seq Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/train.py](python/train.py)
- [requirements.txt](requirements.txt)

</details>



This document details the Sequence-to-Sequence (Seq2Seq) training process in the RL-Chatbot system. Seq2Seq training is the foundational first phase of training that must be completed before applying reinforcement learning. For information about the subsequent reinforcement learning phase, see [Reinforcement Learning Training](#4.3).

## 1. Overview of Seq2Seq Training

The Seq2Seq model in this repository is implemented as a neural network with encoder-decoder architecture using Long Short-Term Memory (LSTM) cells. Unlike traditional Seq2Seq models where encoder and decoder are separate networks, this implementation uses two LSTMs with shared weights, similar to the approach described in the ICCV '15 paper "Sequence to Sequence -- Video to Text."

```mermaid
flowchart TD
    subgraph "Seq2Seq Training Process"
        A["Parse Cornell Movie Dataset"] --> B["Build Word Vocabulary"]
        B --> C["Load Word Vectors"]
        C --> D["Initialize Seq2Seq Model"]
        D --> E["Training Loop"]
        E --> F["Save Trained Model"]
    end
    
    E -->|"For each epoch"| G["Generate Batches"]
    G --> H["Process Word Vectors"]
    H --> I["Create Caption Matrices"]
    I --> J["Run Training Operation"]
    J --> K["Calculate Loss"]
    K --> G
```

Sources: [python/train.py:85-192](), [README.md:185-195]()

## 2. Training Parameters

The Seq2Seq training process uses several key parameters defined in the code. These parameters control the model size, training duration, and learning behavior.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `dim_wordvec` | 300 | Dimension of word vectors |
| `dim_hidden` | 1000 | Dimension of hidden layer in LSTM |
| `n_encode_lstm_step` | 44 (22+22) | Number of LSTM steps for encoder |
| `n_decode_lstm_step` | 22 | Number of LSTM steps for decoder |
| `epochs` | 500 | Maximum number of training epochs |
| `batch_size` | 100 | Number of examples per batch |
| `learning_rate` | 0.0001 | Learning rate for optimization |

Training parameters can be modified in `python/config.py` before starting the training process.

Sources: [python/train.py:26-35]()

## 3. Model Architecture

The Seq2Seq model architecture consists of an encoder and decoder with shared weights implemented using LSTM cells.

```mermaid
flowchart LR
    subgraph "Seq2Seq_chatbot Model"
        subgraph "Encoder"
            A["Input Word Vectors"] --> B["LSTM Cell 1"]
            B --> C["LSTM Cell 2"]
            C --> D["..."]
            D --> E["LSTM Cell n"]
            E --> F["Context Vector"]
        end
        
        subgraph "Decoder"
            F --> G["LSTM Cell 1"]
            G --> H["LSTM Cell 2"]
            H --> I["..."]
            I --> J["LSTM Cell n"]
            J --> K["Word Probabilities"]
        end
    end
    
    L["Word Vector Mapping"] --> A
    K --> M["Generated Response"]
```

The model is instantiated in the training script with the following parameters:

```python
model = Seq2Seq_chatbot(
        dim_wordvec=dim_wordvec,
        n_words=len(wordtoix),
        dim_hidden=dim_hidden,
        batch_size=batch_size,
        n_encode_lstm_step=n_encode_lstm_step,
        n_decode_lstm_step=n_decode_lstm_step,
        bias_init_vector=bias_init_vector,
        lr=learning_rate)
```

Sources: [python/train.py:89-97]()

## 4. Data Preparation

Before training begins, the system processes the Cornell Movie-Dialogs Corpus to create conversation pairs suitable for training.

### 4.1 Word Vocabulary Construction

```mermaid
flowchart TD
    A["Raw Dialog Data"] --> B["Parse Data"]
    B --> C["Count Word Frequencies"]
    C --> D["Filter Words by Threshold"]
    D --> E["Create Word-to-Index Map"]
    E --> F["Create Index-to-Word Map"]
    F --> G["Initialize Bias Vector"]
    G --> H["wordtoix, ixtoword, bias_init_vector"]
```

The system builds a vocabulary from the dialog data by:
1. Parsing the Cornell Movie-Dialogs Corpus
2. Counting word frequencies
3. Filtering words below a threshold (`word_count_threshold`)
4. Creating mapping dictionaries between words and indices
5. Initializing a bias vector for the model

Sources: [python/train.py:86]()

### 4.2 Word Vector Loading

The system loads pre-trained word vectors from `model/word_vector.bin` using the Gensim library. These vectors provide semantic meaning to the words in the vocabulary.

```python
word_vector = KeyedVectors.load_word2vec_format('model/word_vector.bin', binary=True)
```

Sources: [python/train.py:87]()

## 5. Training Process

The training process consists of iteratively processing batches of dialog data to train the Seq2Seq model.

### 5.1 Training Loop

```mermaid
flowchart TD
    A["Start Training"] --> B["Initialize Model"]
    B --> C["Create TensorFlow Session"]
    
    C --> D{"Checkpoint Exists?"}
    D -->|"Yes"| E["Restore Model"]
    D -->|"No"| F["Initialize Variables"]
    
    E --> G["Training Epochs Loop"]
    F --> G
    
    G --> H["Get Batch Number"]
    H --> I["Batch Processing Loop"]
    I --> J["Generate Training Batch"]
    J --> K["Convert Words to Vectors"]
    K --> L["Pad Sequences"]
    L --> M["Create Caption Matrices"]
    M --> N["Run Training Operation"]
    
    N --> O{"Batch % 100 == 0?"}
    O -->|"Yes"| P["Calculate & Display Loss"]
    O -->|"No"| Q["Continue Training"]
    
    P --> R{"Last Batch?"}
    Q --> R
    
    R -->|"No"| I
    R -->|"Yes"| S["Save Model"]
    
    S --> T{"Last Epoch?"}
    T -->|"No"| G
    T -->|"Yes"| U["End Training"]
```

The training process follows these steps:
1. Initialize the model and TensorFlow session
2. Restore from checkpoint if available, otherwise initialize variables
3. For each epoch:
   a. Get the number of batches
   b. For each batch:
      i. Generate a training batch from the Data_Reader
      ii. Convert words to vectors using the pre-trained word vectors
      iii. Pad sequences to the required length
      iv. Create caption matrices and masks
      v. Run the training operation
      vi. Periodically calculate and display the loss
   c. Save the model after each epoch

Sources: [python/train.py:103-192]()

### 5.2 Batch Processing

For each training batch, the following operations are performed:

1. **Get batch data**:
   ```python
   batch_X, batch_Y = dr.generate_training_batch(batch_size)
   ```

2. **Convert words to vectors**:
   ```python
   for i in range(len(batch_X)):
       batch_X[i] = [word_vector[w] if w in word_vector else np.zeros(dim_wordvec) for w in batch_X[i]]
   ```

3. **Padding sequences** to ensure uniform length:
   ```python
   if len(batch_X[i]) > n_encode_lstm_step:
       batch_X[i] = batch_X[i][:n_encode_lstm_step]
   else:
       for _ in range(len(batch_X[i]), n_encode_lstm_step):
           batch_X[i].append(np.zeros(dim_wordvec))
   ```

4. **Process captions** by adding special tokens and cleaning:
   - Add beginning-of-sequence (`<bos>`) token
   - Remove punctuation
   - Add end-of-sequence (`<eos>`) token
   - Truncate if too long

5. **Convert captions to indices** using the word-to-index mapping:
   ```python
   for cap in current_captions:
       current_word_ind = []
       for word in cap.lower().split(' '):
           if word in wordtoix:
               current_word_ind.append(wordtoix[word])
           else:
               current_word_ind.append(wordtoix['<unk>'])
       current_caption_ind.append(current_word_ind)
   ```

6. **Create caption matrices and masks** for training:
   ```python
   current_caption_matrix = pad_sequences(current_caption_ind, padding='post', maxlen=n_decode_lstm_step)
   current_caption_masks = np.zeros((current_caption_matrix.shape[0], current_caption_matrix.shape[1]))
   ```

Sources: [python/train.py:117-171]()

### 5.3 Training Operation

The actual training is performed by running the training operation with the prepared data:

```python
_, loss_val = sess.run(
        [train_op, tf_loss],
        feed_dict={
            word_vectors: current_feats,
            tf_caption: current_caption_matrix,
            tf_caption_mask: current_caption_masks
        })
```

The system periodically (every 100 batches) calculates and displays the loss value to monitor training progress.

Sources: [python/train.py:172-187]()

## 6. Model Saving and Resuming

### 6.1 Saving the Model

After each epoch, the model is saved to allow for later resumption of training or for use in inference:

```python
saver.save(sess, os.path.join(model_path, 'model'), global_step=epoch)
```

This creates checkpoint files in the specified model directory.

Sources: [python/train.py:190-191]()

### 6.2 Resuming Training

The training script supports resuming from a checkpoint by setting the appropriate parameters in `config.py`:

```python
if checkpoint:
    print("Use Model {}.".format(model_name))
    saver.restore(sess, os.path.join(model_path, model_name))
    print("Model {} restored.".format(model_name))
else:
    print("Restart training...")
    tf.global_variables_initializer().run()
```

This allows for training to be stopped and resumed without losing progress.

Sources: [python/train.py:105-111]()

## 7. Running the Training

To start the Seq2Seq training process, use the provided script:

```bash
./script/train.sh
```

This script executes the `python/train.py` script with the appropriate configuration.

Sources: [README.md:193-195]()

## 8. Next Steps

After successfully training the Seq2Seq model for at least 30 epochs (as recommended in the README), you can:

1. Test the Seq2Seq model with:
   ```bash
   ./script/test.sh <PATH TO MODEL> <INPUT FILE> <OUTPUT FILE>
   ```

2. Simulate a dialog using the Seq2Seq model:
   ```bash
   ./script/simulate.sh <PATH TO MODEL> <SIMULATE TYPE> <INPUT FILE> <OUTPUT FILE>
   ```

3. Proceed to train a reinforcement learning model by changing the training type to 'pg' in `python/config.py`. See [Reinforcement Learning Training](#4.3) for more details.

Sources: [README.md:197-216]()

---

# Page: Reinforcement Learning Training

# Reinforcement Learning Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/RL/train.py](python/RL/train.py)
- [requirements.txt](requirements.txt)

</details>



## Overview and Purpose

This document details the reinforcement learning (RL) training process for the RL-Chatbot system. The RL training builds upon a pre-trained sequence-to-sequence (Seq2Seq) model to optimize dialogue responses using policy gradient techniques. This approach allows the chatbot to generate more engaging and contextually appropriate responses by optimizing for specific reward criteria rather than just predicting the most likely next words.

For information about the prerequisite Seq2Seq training, see [Seq2Seq Training](#4.2).

Sources: [README.md:15-21](), [python/RL/train.py:45-46]()

## Prerequisites for RL Training

Before beginning reinforcement learning training, the following prerequisites must be met:

1. **Pre-trained Seq2Seq Model**: A stable sequence-to-sequence model trained for at least 30 epochs.
2. **Reversed Model**: A model trained to predict source sentences from target sentences, used for evaluating semantic coherence.
3. **Word Vectors**: Pre-trained word embeddings (word_vector.bin).
4. **Configuration**: The `training_type` parameter in config.py must be set to 'pg' for policy gradient.

```mermaid
flowchart TD
    A["Trained Seq2Seq Model<br>(model/Seq2Seq/model-*)"] --> D["RL Training Process"]
    B["Reversed Model<br>(model/reversed/model-*)"] --> D
    C["Word Vectors<br>(model/word_vector.bin)"] --> D
    E["Config Parameters<br>(python/config.py)"] --> D
    D --> F["Trained RL Model<br>(model/RL/model-*)"]
```
**Diagram: RL Training Prerequisites and Outputs**

Sources: [README.md:219-240](), [python/RL/train.py:26-37]()

## RL Model Architecture

The reinforcement learning model uses the `PolicyGradient_chatbot` class, which extends the base Seq2Seq architecture with policy gradient methods.

```mermaid
classDiagram
    class PolicyGradient_chatbot {
        +dim_wordvec
        +n_words
        +dim_hidden
        +batch_size
        +n_encode_lstm_step
        +n_decode_lstm_step
        +bias_init_vector
        +build_model()
        +build_generator()
    }
    
    class Seq2Seq_chatbot {
        +dim_wordvec
        +n_words
        +dim_hidden
        +batch_size
        +n_encode_lstm_step
        +n_decode_lstm_step
        +bias_init_vector
        +build_model()
        +build_generator()
    }
    
    PolicyGradient_chatbot --|> Seq2Seq_chatbot : extends
```
**Diagram: PolicyGradient_chatbot Class Structure**

The key architectural components include:

- **Policy Network**: Generates dialogue responses based on current parameters
- **Reward Function**: Evaluates generated responses across multiple metrics
- **Policy Gradient**: Updates model parameters based on rewards to optimize future responses

Sources: [python/RL/train.py:287-307]()

## Reward Function

The reward function is critical to RL training and evaluates responses based on three main criteria:

```mermaid
flowchart LR
    A["Generated Response"] --> B["Reward Calculation<br>count_rewards()"]
    B --> C["Total Reward"]
    
    subgraph "Reward Components"
        D["Ease of Answering<br>(dull_loss)"] --> B
        E["Semantic Coherence<br>(forward_entropy)"] --> B
        F["Backward Coherence<br>(backward_entropy)"] --> B
    end
```
**Diagram: Reward Function Components**

1. **Ease of Answering**: Penalizes responses that are generic and could apply to many inputs
   - Uses a pre-defined list of dull responses for comparison
   - Higher penalty for responses similar to generic phrases

2. **Semantic Coherence**: Measures how logically the response follows from the input
   - Uses the forward model (seq2seq) to calculate coherence entropy
   - Lower entropy indicates a more predictable, coherent response

3. **Information Flow**: Although referenced in the code, this component appears to be commented out in the current implementation

The final reward is calculated using a sigmoid function to normalize values and weight each component appropriately.

Sources: [python/RL/train.py:214-262](), [python/RL/train.py:378-422]()

## Training Process

The RL training process follows these main steps:

```mermaid
flowchart TD
    A["Load Pre-trained Models"] --> B["Generate Batch of Input Data"]
    B --> C["Generate Response Actions<br>Using Current Policy"]
    C --> D["Calculate Rewards for<br>Generated Responses"]
    D --> E["Update Policy Using<br>Policy Gradient"]
    E --> F{"More Batches?"}
    F -->|"Yes"| B
    F -->|"No"| G["Save Model"]
    
    subgraph "Reward Calculation Steps"
        H["Compute Ease of<br>Answering Score"] --> D
        I["Compute Forward<br>Coherence Score"] --> D
        J["Compute Backward<br>Coherence Score"] --> D
    end
```
**Diagram: RL Training Process Flow**

### Detailed Training Steps

1. **Load Models and Data**:
   - Initialize the policy gradient model and restore checkpoint if available
   - Load the reversed model for backward coherence evaluation
   - Initialize data reader for batch generation

2. **For Each Batch**:
   - Generate training data batch with input-response pairs
   - Convert word sequences to feature vectors using word embeddings

3. **Policy Gradient Training** (when `training_type='pg'`):
   - Generate candidate responses using current policy
   - Evaluate responses using reward components:
     - Calculate dull_loss for ease of answering
     - Calculate forward_entropies for semantic coherence
     - Calculate backward_entropies for coherence using reversed model
   - Combine rewards and apply sigmoid normalization
   - Update policy parameters using rewards

4. **Model Saving**:
   - Save model checkpoint periodically during training
   - Save final model after each epoch

Sources: [python/RL/train.py:264-468]()

## Configuration Options

The RL training process has several configurable parameters in `config.py`:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `training_type` | 'normal' for seq2seq, 'pg' for policy gradient | 'pg' |
| `dim_wordvec` | Dimension of word embeddings | 300 |
| `dim_hidden` | Hidden layer dimension | 1000 |
| `n_encode_lstm_step` | Maximum encoder sequence length | 44 |
| `n_decode_lstm_step` | Maximum decoder sequence length | 22 |
| `learning_rate` | Learning rate for optimization | 0.0001 |
| `batch_size` | Number of examples per batch | Configurable |
| `word_count_threshold` | Minimum word frequency | Configurable |

Sources: [python/RL/train.py:25-58]()

## Practical Usage

To train the RL model, follow these steps:

1. Ensure you have a trained Seq2Seq model (minimum 30 epochs recommended)
2. Set the `training_type` to 'pg' in `config.py`
3. Run the training script:

```bash
./script/train_RL.sh
```

If you don't have a reversed model, you can download a pre-trained one:

```bash
./script/download_reversed.sh
```

Training progress is logged with loss values every 10 batches, and models are saved after each epoch and every 1000 batches.

Sources: [README.md:218-240]()

## RL Training in the Overall System

```mermaid
flowchart TD
    A["Data Preprocessing<br>Cornell Movie-Dialogs"] --> B["Seq2Seq Training<br>train.py"]
    A --> C["Reversed Model Training"]
    B --> D["RL Training<br>RL/train.py"]
    C --> D
    D --> E["Trained RL Model<br>for Inference"]
    
    subgraph "PolicyGradient Training"
        F["PolicyGradient_chatbot<br>RL/rl_model.py"] --> D
        G["Reward Function<br>count_rewards()"] --> D
        H["Policy Updates<br>train_op"] --> D
    end
```
**Diagram: RL Training in Overall System Context**

Sources: [README.md:164-240]()

In summary, reinforcement learning training builds upon the seq2seq foundation to optimize dialogue responses for specific reward criteria. This approach helps generate more engaging and contextually appropriate responses by moving beyond simple likelihood maximization to targeted optimization of conversational quality metrics.

---

# Page: Inference and Evaluation

# Inference and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/test.py](python/test.py)
- [requirements.txt](requirements.txt)

</details>



This document describes how to use the RL-Chatbot system for generating responses and evaluating the trained models. It covers both single response generation and dialog simulation capabilities, explaining the workflow and necessary scripts to operate the system. For information about the training process, see [Training Process](#4).

## Overview

The RL-Chatbot supports two primary inference modes:

1. **Single Response Generation**: Generating individual responses to input sentences using either the Seq2Seq or RL model
2. **Dialog Simulation**: Creating multi-turn conversations by recursively feeding generated responses back into the system

These capabilities allow you to interact with the trained models and evaluate their performance in different conversational contexts.

```mermaid
flowchart LR
    A["User Input"] --> B["Input Processing"]
    B --> C{"Model Selection"}
    C -->|"Seq2Seq"| D["Seq2Seq Model"]
    C -->|"RL"| E["RL Model"]
    D --> F["Response Generation"]
    E --> F
    F --> G["Post-processing"]
    G --> H["Output Response"]
    
    subgraph "Simulation Mode"
        H -->|"Dialog Simulation"| I["Context Building"]
        I --> B
    end
```

Sources: [README.md:128-161](https://github.com/pochih/RL-Chatbot/blob/master/README.md#L128-L161), [README.md:78-125](https://github.com/pochih/RL-Chatbot/blob/master/README.md#L78-L125)

## Response Generation Process

The response generation process consists of several key steps that transform user input into coherent responses:

```mermaid
sequenceDiagram
    participant U as "User"
    participant I as "Input Processor"
    participant M as "Model (Seq2Seq/RL)"
    participant P as "Post-processor"
    
    U->>I: Provide input text
    I->>I: Tokenize and refine text
    I->>I: Convert words to vectors
    I->>I: Pad sequence
    I->>M: Send processed input
    M->>M: Generate word indices
    M->>P: Return word indices and probabilities
    P->>P: Replace <unk> tokens
    P->>P: Remove special tokens
    P->>P: Format sentence
    P->>U: Return processed response
```

The core steps include:

1. **Input Processing**: Input text is tokenized, refined (removing special characters), and converted to word vectors using the pre-trained word embeddings
2. **Response Generation**: Processed input is fed into either the Seq2Seq or RL model to generate word indices
3. **Post-processing**: Generated word indices are converted back to text, unknown tokens are replaced, and the text is formatted for readability

Sources: [python/test.py:46-132](https://github.com/pochih/RL-Chatbot/blob/master/python/test.py#L46-L132)

## System Components

The inference and evaluation system integrates several components to generate responses:

```mermaid
classDiagram
    class "run.sh" {
        +Process arguments
        +Call appropriate test script
    }
    
    class "simulate.sh" {
        +Process arguments
        +Call simulation script
        +Handle conversation context
    }
    
    class "test.py" {
        +Load word vectors
        +Restore model
        +Generate responses
        +Post-process text
    }
    
    class "Seq2Seq_chatbot" {
        +build_generator()
        +Generate responses
    }
    
    class "Word_Vector" {
        +word_vector.bin
        +Provide word embeddings
    }
    
    "run.sh" --> "test.py" : Calls
    "simulate.sh" --> "test.py" : Calls
    "test.py" --> "Seq2Seq_chatbot" : Uses
    "test.py" --> "Word_Vector" : Uses
```

Sources: [README.md:128-161](https://github.com/pochih/RL-Chatbot/blob/master/README.md#L128-L161), [python/test.py:1-139](https://github.com/pochih/RL-Chatbot/blob/master/python/test.py#L1-L139)

## Single Response Generation

The single response generation mode produces one response for each input sentence. This mode is useful for testing the model's response to specific inputs.

### Using run.sh Script

To generate single responses:

```bash
./script/run.sh <TYPE> <INPUT_FILE> <OUTPUT_FILE>
```

Where:
- `<TYPE>`: `S2S` for Seq2Seq model or `RL` for Reinforcement Learning model
- `<INPUT_FILE>`: A text file with input sentences (one per line)
- `<OUTPUT_FILE>`: The file where responses will be written

### Example

Input file (sample_input.txt):
```
Can you do me a favor?
I didn't do it! I haven't got a gun!
I forgot to get the Coca-Cola.
```

Command:
```bash
./script/run.sh S2S sample_input.txt sample_output.txt
```

Output file (sample_output.txt):
```
Anything.
You liar. You still want to get your money back.
I got something stuck in the head.
```

### Internal Process

When using run.sh, the system:

1. Loads the specified model (Seq2Seq or RL)
2. Processes each input line:
   - Refines the text (removes special characters)
   - Converts words to vectors using the pre-trained word embeddings
   - Adds padding if necessary
3. Feeds the processed input to the model
4. Post-processes the generated response:
   - Replaces unknown tokens with the second most probable word
   - Removes special tokens like `<bos>` and `<eos>`
   - Formats the text with proper capitalization and punctuation
5. Writes the response to the output file

Sources: [README.md:128-161](https://github.com/pochih/RL-Chatbot/blob/master/README.md#L128-L161), [python/test.py:46-132](https://github.com/pochih/RL-Chatbot/blob/master/python/test.py#L46-L132)

## Dialog Simulation

The dialog simulation mode creates multi-turn conversations by using previous sentences as context for generating new responses. This allows for testing the model's ability to maintain context in a conversation.

### Using simulate.sh Script

To simulate dialogs:

```bash
./script/simulate.sh <PATH_TO_MODEL> <SIMULATE_TYPE> <INPUT_FILE> <OUTPUT_FILE>
```

Where:
- `<PATH_TO_MODEL>`: Path to the trained model, e.g., `model/Seq2Seq/model-77` or `model/RL/model-56-3000`
- `<SIMULATE_TYPE>`: `1` or `2`, indicating how many previous sentences to consider
- `<INPUT_FILE>`: A text file with starting sentences (one per line)
- `<OUTPUT_FILE>`: The file where generated dialogs will be written

### Simulation Types

The system supports two simulation types:

| Type | Description | Use Case |
|------|-------------|----------|
| 1 | Considers only the last sentence | Simpler context, focuses on direct question-answer pairs |
| 2 | Considers the last two sentences (one from user, one from chatbot) | More complex context, better for coherent multi-turn dialog |

```mermaid
flowchart TD
    A["Input Sentence"] --> B{"Simulation Type"}
    
    B -->|"Type 1"| C["Consider Only Last Sentence"]
    B -->|"Type 2"| D["Consider Last Two Sentences"]
    
    C --> E["Generate Response"]
    D --> E
    
    E --> F["Add to Dialog History"]
    F --> G{"Continue Simulation?"}
    
    G -->|"Yes"| H["Use Generated Response as Input"]
    G -->|"No"| I["Output Final Dialog"]
    
    H --> B
```

Sources: [README.md:78-125](https://github.com/pochih/RL-Chatbot/blob/master/README.md#L78-L125), [README.md:204-266](https://github.com/pochih/RL-Chatbot/blob/master/README.md#L204-L266)

### Examples of Generated Dialogs

The system can generate conversational exchanges like:

**Example Dialog (Using Type 2 Simulation):**
```
A: Can you do me a favor?
B: Anything.
A: I want you to bend a father.
B: Of course.
A: I'm so sorry I didn't mean to be rude but.
B: Don't get it at least it's about as much as I can.
```

The dialog simulation demonstrates how the chatbot can maintain context across multiple turns, creating more natural-sounding conversations.

Sources: [README.md:25-72](https://github.com/pochih/RL-Chatbot/blob/master/README.md#L25-L72)

## Model Evaluation

The primary method for evaluating the chatbot models is qualitative assessment of generated responses and dialog simulations. The system does not include automated metrics for evaluating response quality, relying instead on human judgment to assess factors like:

1. Coherence - Does the response make sense in the given context?
2. Relevance - Is the response addressing the input appropriately?
3. Diversity - Does the model generate varied and interesting responses?
4. Naturalness - Do the responses sound human-like?

```mermaid
flowchart LR
    A["Training Models"] --> B["Inference & Evaluation"]
    B --> C["Qualitative Assessment"]
    
    subgraph "Evaluation Factors"
        D["Coherence"]
        E["Relevance"]
        F["Diversity"]
        G["Naturalness"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
```

The README shows examples of generated dialogs that demonstrate the system's capabilities, highlighting the differences between responses generated by the Seq2Seq model and those generated by the RL model. The RL model tends to produce more interesting and diverse responses due to its reward function optimization.

Sources: [README.md:25-72](https://github.com/pochih/RL-Chatbot/blob/master/README.md#L25-L72)

## Technical Implementation Details

The inference process is implemented in the `test.py` file. Key aspects of the implementation include:

1. **Word Vector Processing**:
   ```python
   word_vector = KeyedVectors.load_word2vec_format('model/word_vector.bin', binary=True)
   ```
   The system loads pre-trained word vectors to convert words to their vector representations.

2. **Model Loading**:
   ```python
   saver = tf.train.Saver()
   saver.restore(sess, model_path)
   ```
   The trained model is restored from the specified path.

3. **Response Generation**:
   ```python
   generated_word_index, prob_logit = sess.run([caption_tf, probs], feed_dict={word_vectors: question})
   ```
   The model generates word indices and their probabilities based on the input.

4. **Unknown Token Handling**:
   ```python
   # replace <unk> with second highest probability word
   if generated_word_index[i] == 3:
       sort_prob_logit = sorted(prob_logit[i][0])
       secmaxindex = np.where(prob_logit[i][0] == sort_prob_logit[-2])[0][0]
       generated_word_index[i] = secmaxindex
   ```
   Unknown tokens are replaced with the word that has the second highest probability.

5. **Response Formatting**:
   ```python
   # modify the output sentence
   generated_sentence = generated_sentence.replace('<bos> ', '')
   generated_sentence = generated_sentence.replace(' <eos>', '')
   ```
   Special tokens are removed, and proper formatting is applied to make the response more readable.

Sources: [python/test.py:46-132](https://github.com/pochih/RL-Chatbot/blob/master/python/test.py#L46-L132)

## Requirements

The inference and evaluation system requires the following dependencies:

```
tensorflow==1.0.1
tensorflow-gpu==1.0.1
gensim==1.0.1
numpy==1.12.*
```

These dependencies are specified in the `requirements.txt` file and can be installed using pip:

```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1-4](https://github.com/pochih/RL-Chatbot/blob/master/requirements.txt#L1-L4)

---

# Page: Single Response Generation

# Single Response Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/test.py](python/test.py)
- [requirements.txt](requirements.txt)

</details>



This document explains how to use the RL-Chatbot system to generate individual responses to input prompts, as opposed to simulating complete multi-turn dialogs (which is covered in [Dialog Simulation](#5.2)). Single response generation allows you to quickly test the model's capabilities by providing an input text and receiving a single generated response.

## Overview

Single response generation takes a set of input sentences and produces a single response for each sentence using either the Seq2Seq or Reinforcement Learning model. The process involves loading pre-trained models, converting text to word vectors, generating responses, and post-processing the output to make it more readable.

```mermaid
flowchart LR
    A["Input Text"] --> B["Text Preprocessing"]
    B --> C["Word Vector Conversion"]
    C --> D{"Model Selection"}
    D -->|"Seq2Seq (S2S)"| E["Seq2Seq Model"]
    D -->|"RL"| F["RL Model"]
    E --> G["Response Generation"]
    F --> G
    G --> H["Text Post-processing"]
    H --> I["Final Response"]
```

*Diagram: Single Response Generation Workflow*

Sources: [README.md:128-161](), [python/test.py:46-132]()

## Usage

The single response generation feature is accessed through the `run.sh` script. The script requires several parameters to operate correctly:

```
./script/run.sh <TYPE> <INPUT FILE> <OUTPUT FILE>
```

Where:

| Parameter | Description | Options |
|-----------|-------------|---------|
| TYPE | Specifies which model to use | "S2S" (Seq2Seq model) or "RL" (Reinforcement Learning model) |
| INPUT FILE | Path to the input file containing queries | Each line contains one input sentence |
| OUTPUT FILE | Path where the generated responses will be saved | Will be created if it doesn't exist |

Sources: [README.md:141-160]()

### Example Command

```bash
./script/run.sh S2S result/sample_input_new.txt my_responses.txt
```

This command will generate responses using the Seq2Seq model for each line in `result/sample_input_new.txt` and save the results to `my_responses.txt`.

Sources: [README.md:141-160]()

## Implementation Architecture

The single response generation functionality builds upon several components in the codebase. The following diagram illustrates how these components interact:

```mermaid
classDiagram
    class "run.sh" {
        Calls test.py or test_RL.py
        Passes parameters
    }
    class "test.py" {
        Processes input text
        Loads Seq2Seq model
        Generates responses
    }
    class "test_RL.py" {
        Processes input text
        Loads RL model
        Generates responses
    }
    class "Seq2Seq_chatbot" {
        build_generator()
        Process inputs
        Generate words
    }
    class "PolicyGradient_chatbot" {
        build_generator()
        Process inputs
        Generate words
    }
    class "Word Vector Model" {
        word_vector.bin
        Maps words to vectors
    }
    class "Config" {
        WC_threshold
        Model parameters
    }

    "run.sh" --> "test.py" : calls with S2S type
    "run.sh" --> "test_RL.py" : calls with RL type
    "test.py" --> "Seq2Seq_chatbot" : instantiates
    "test_RL.py" --> "PolicyGradient_chatbot" : instantiates
    "Seq2Seq_chatbot" --> "Word Vector Model" : uses
    "PolicyGradient_chatbot" --> "Word Vector Model" : uses
    "test.py" --> "Config" : uses parameters
    "test_RL.py" --> "Config" : uses parameters
```

*Diagram: Response Generation System Architecture*

Sources: [python/test.py:1-138](), [README.md:140-160]()

## Text Processing Pipeline

The response generation process involves several steps to transform raw text input into a coherent response. Below is a detailed view of this pipeline:

```mermaid
flowchart TD
    A["Raw Input Text"] --> B["Text Refinement\n(refine function)"]
    B --> C["Word to Vector Conversion"]
    C --> D["Add Random Normal Vector\nat First Position"]
    D --> E["Padding/Truncating\nto Fixed Length"]
    E --> F["Feed to Model"]
    F --> G["Generate Word Indices"]
    G --> H["Replace Unknown Tokens\nwith Second Best"]
    H --> I["Convert Indices to Words"]
    I --> J["Find End-of-Sentence\nand Truncate"]
    J --> K["Apply Text Formatting\n(Capitalization, Punctuation)"]
    K --> L["Final Generated Response"]
```

*Diagram: Text Processing Steps in Response Generation*

Sources: [python/test.py:46-132]()

### Input Processing

The input text undergoes the following processing steps:

1. **Refinement** - Only alphabetical characters and apostrophes are retained using regex pattern matching
2. **Word Vector Conversion** - Each word is converted to a 300-dimensional word vector 
3. **Sequence Preparation** - A random normal vector is added as the first step, and the sequence is padded or truncated to match the expected length (22 words + 1 random normal)

Sources: [python/test.py:39-91]()

### Response Generation

The response generation process:

1. **Model Inference** - The processed input is fed through the model to produce word indices and probability logits
2. **Unknown Token Replacement** - Any `<unk>` tokens (index 3) are replaced with the word having the second-highest probability
3. **Word Sequence Building** - Word indices are converted back to words using the index-to-word mapping
4. **Sentence Termination** - The sequence is truncated at the `<eos>` (end of sentence) token

Sources: [python/test.py:92-108]()

### Output Post-processing

The generated text is further refined with these post-processing steps:

1. **Tag Removal** - `<bos>` (beginning of sentence) and `<eos>` (end of sentence) tags are removed
2. **Formatting** - Double hyphens and double spaces are removed, and the text is split into sentences
3. **Capitalization** - First letter of each sentence is capitalized, and a period is added
4. **Pronoun Correction** - Instances of "i", "i'm", "i'd", etc. are corrected to their proper capitalized forms

Sources: [python/test.py:111-128]()

## Example Usage

Below is a complete example of using the single response generation feature:

1. Ensure all requirements are installed:
```bash
pip install -r requirements.txt
```

2. Download the pre-trained models:
```bash
./script/download.sh
```

3. Prepare an input file (e.g., `my_questions.txt`) with questions/prompts, one per line:
```
Can you do me a favor?
I didn't do it! I haven't got a gun!
I forgot to get the Coca-Cola.
```

4. Run the generation script:
```bash
./script/run.sh S2S my_questions.txt my_responses.txt
```

5. View the generated responses in `my_responses.txt`.

Sources: [README.md:128-161]()

## Configuration Parameters

The response generation uses the following key parameters defined in `config.py`:

| Parameter | Value | Description |
|-----------|-------|-------------|
| dim_wordvec | 300 | Dimension of word vectors |
| dim_hidden | 1000 | Dimension of hidden layer in LSTM |
| n_encode_lstm_step | 22+1 | Number of encoding steps (plus one random normal) |
| n_decode_lstm_step | 22 | Number of decoding steps |
| batch_size | 1 | Batch size for inference (always 1 for single responses) |
| WC_threshold | Defined in config.py | Word count threshold for vocabulary |

Sources: [python/test.py:20-36](), [python/config.py]()

## Pre-trained Models

The system comes with pre-trained models that can be used for response generation:

| Model | Path | Description |
|-------|------|-------------|
| Seq2Seq | model/Seq2Seq/model-77 | Basic sequence-to-sequence model |
| RL | model/RL/model-56-3000 | Model trained with reinforcement learning |

Sources: [README.md:100-102]()

## Common Issues and Solutions

- **Word not in vocabulary**: If input contains words not in the vocabulary, they will be represented as zero vectors, potentially affecting response quality
- **Long inputs**: Inputs longer than 22 words will be truncated
- **Short inputs**: Inputs shorter than 22 words will be padded with zero vectors

Sources: [python/test.py:84-88]()

---

# Page: Dialog Simulation

# Dialog Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/test.py](python/test.py)
- [requirements.txt](requirements.txt)

</details>



Dialog Simulation is a feature of the RL-Chatbot system that allows you to generate multi-turn conversations between two agents (or simulated users). Unlike single response generation (see [Single Response Generation](#5.1)), which produces just one reply to each input, Dialog Simulation creates extended back-and-forth conversations starting from seed sentences.

## Purpose and Functionality

Dialog Simulation enables users to:
- Generate complete conversations for evaluation purposes
- Test the contextual understanding of the chatbot over multiple turns
- Compare conversation capabilities between different models (Seq2Seq vs. RL)
- Evaluate the chatbot's ability to maintain coherence across multiple exchanges

The system supports two simulation modes:
- One-turn context: The chatbot considers only the most recent sentence
- Two-turn context: The chatbot considers both the previous user input and its own last response

Sources: [README.md:78-125](). [README.md:206-266]()

## Dialog Simulation Architecture

Below is a diagram showing how dialog simulation works in the RL-Chatbot system:

```mermaid
flowchart TD
    A["Input Seed Sentences
    (sample_input_new.txt)"] --> B["simulate.sh Script"]
    
    B --> C{"Simulation Type?"}
    
    C -->|"Type 1: One-turn Context"| D["Consider Only
    Last Sentence"]
    
    C -->|"Type 2: Two-turn Context"| E["Consider Last Two
    Sentences"]
    
    D --> F["Model Processing
    (Seq2Seq or RL)"]
    
    E --> F
    
    F --> G["Generate Response"]
    
    G --> H{"Continue Dialog?"}
    
    H -->|"Yes"| I["Add Response to Context"]
    I --> J["Generate Next Turn"]
    J --> G
    
    H -->|"No"| K["Complete Dialog
    Output File"]
```

Sources: [README.md:94-124]()

## Simulation Types

The RL-Chatbot provides two different simulation types, which determine how much context the model considers when generating responses:

### Type 1: One-turn Context

In this mode, the chatbot only considers the last sentence from the "user" when generating its response. This is similar to single response generation but in an automated loop to create a conversation.

```mermaid
sequenceDiagram
    participant "User Input" as UI
    participant "Chatbot" as CB
    
    Note over UI, CB: "Type 1: One-turn Context"
    
    UI->>CB: "Can you do me a favor?"
    Note right of CB: Only considers<br/>"Can you do me a favor?"
    CB->>UI: "Anything."
    
    UI->>CB: "I want you to bend a father."
    Note right of CB: Only considers<br/>"I want you to bend a father."
    CB->>UI: "Of course."
```

### Type 2: Two-turn Context

In this mode, the chatbot considers both the last user input and its own previous response when generating the next response. This allows for more contextually coherent conversations.

```mermaid
sequenceDiagram
    participant "User Input" as UI
    participant "Chatbot" as CB
    
    Note over UI, CB: "Type 2: Two-turn Context"
    
    UI->>CB: "Can you do me a favor?"
    Note right of CB: Only considers<br/>"Can you do me a favor?"
    CB->>UI: "Anything."
    
    UI->>CB: "I want you to bend a father."
    Note right of CB: Considers both<br/>"I want you to bend a father."<br/>and its response "Anything."
    CB->>UI: "Of course."
```

Sources: [README.md:104-113](), [README.md:257-265]()

## Using the Simulate Script

The dialog simulation feature is accessed through the `simulate.sh` script in the repository.

### Command Syntax

```
./script/simulate.sh <PATH TO MODEL> <SIMULATE TYPE> <INPUT FILE> <OUTPUT FILE>
```

### Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| PATH TO MODEL | Path to the trained model to use | `model/Seq2Seq/model-77` or `model/RL/model-56-3000` |
| SIMULATE TYPE | The type of simulation (1 or 2) | `1` (one-turn context) or `2` (two-turn context) |
| INPUT FILE | File containing seed sentences | `result/sample_input_new.txt` |
| OUTPUT FILE | Where to save generated dialogs | `my_simulated_dialog.txt` |

### Example Usage

```bash
# Generate dialog using Seq2Seq model with one-turn context
./script/simulate.sh model/Seq2Seq/model-77 1 result/sample_input_new.txt seq2seq_dialog.txt

# Generate dialog using RL model with two-turn context
./script/simulate.sh model/RL/model-56-3000 2 result/sample_input_new.txt rl_dialog.txt
```

Sources: [README.md:94-124]()

## Input and Output Format

### Input Format

The input file contains seed sentences, each on a separate line. These sentences serve as the starting point for conversations. Each line generates a separate conversation.

Example input format:
```
Can you do me a favor?
I didn't do it! I haven't got a gun!
I forgot to get the Coca-Cola.
```

### Output Format

The output file contains the simulated dialogs, with alternating lines representing different speakers in the conversation. The system formats the output with sentence case, proper punctuation, and corrected common pronouns like "I".

Example output:
```
A: Can you do me a favor?
B: Anything.
A: I want you to bend a father.
B: Of course.
A: I'm so sorry I didn't mean to be rude but.
B: Don't get it at least it's about as much as I can.

A: I didn't do it! I haven't got a gun!
B: You liar. You still want to get your money back.
A: Something wrong with the truth.
B: I don't want any money just a little I can't take just out of this.
A: What's wrong.
B: Listen to me. I'm scared now.
```

Sources: [README.md:29-72](), [README.md:115-124]()

## Implementation Details

The following diagram illustrates how dialog simulation is implemented in the codebase:

```mermaid
graph TD
    subgraph "Dialog Simulation Process"
        A["simulate.sh Script"] --> B["Python Generator Module"]
        B --> C["Load Model
        (Seq2Seq or RL)"]
        C --> D["Process Input Seed Sentences"]
        D --> E["Initialize Conversation"]
        
        E --> F["Generate Response
        (test.py-like functionality)"]
        
        F --> G{"Simulation Type?"}
        
        G -->|"Type 1"| H["Use Last User Input
        for Next Generation"]
        
        G -->|"Type 2"| I["Use Last User Input + 
        Last Bot Response"]
        
        H --> J["Continue Conversation Loop"]
        I --> J
        J --> F
        
        J -->|"Dialog Complete"| K["Format and Save Output"]
    end
    
    subgraph "Model Components"
        L["Seq2Seq_chatbot
        (model.py)"] -.-> F
        M["PolicyGradient_chatbot
        (RL/rl_model.py)"] -.-> F
        N["Word Vectors
        (word_vector.bin)"] -.-> F
    end
```

Based on the test.py file, the dialog simulation likely uses similar code for generating each response, but in a loop with contextual awareness:

1. The system loads the specified model (Seq2Seq or RL)
2. It reads the seed sentences from the input file
3. For each seed sentence, it initializes a conversation
4. It generates responses in a loop:
   - Processes the input text (refining words, converting to word vectors)
   - Feeds the processed input to the model
   - Generates and formats the response
   - Adds the response to the conversation history
   - Based on the simulation type, selects the appropriate context for the next turn
5. The conversation continues for a predetermined number of turns
6. The complete dialog is written to the output file

Sources: [python/test.py:46-132](), [README.md:206-265]()

## Sample Results

The RL-Chatbot repository includes several examples of conversations generated through dialog simulation. Here's an excerpt from one dialog:

```
A: Can you do me a favor?
B: Anything.
A: I want you to bend a father.
B: Of course.
A: I'm so sorry I didn't mean to be rude but.
B: Don't get it at least it's about as much as I can.
```

This demonstrates how the dialog simulation feature can create multi-turn conversations that have a degree of coherence, though they may sometimes produce unusual or unexpected responses due to the nature of the training data and model limitations.

Sources: [README.md:29-72]()

## Best Practices and Tips

### When to Use Each Simulation Type

- **Type 1 (One-turn Context)**: Use when you want to test the chatbot's ability to respond to individual statements without maintaining a longer conversational thread.
- **Type 2 (Two-turn Context)**: Use when you want to evaluate the chatbot's ability to maintain conversational context and coherence across multiple turns.

### Choosing Between Seq2Seq and RL Models

- The Seq2Seq model typically produces more predictable responses based on its training data.
- The RL model is optimized for more engaging responses based on the reward function.
- For evaluation purposes, it's often useful to generate dialogs with both models and compare the results.

### Interpreting Results

When evaluating dialog simulation results, consider:
- **Coherence**: Do the responses make sense in the context of the conversation?
- **Engagement**: Are the responses interesting and likely to continue the conversation?
- **Appropriateness**: Are the responses suitable given the previous turns?

Due to the nature of the training data (Cornell Movie-Dialogs Corpus), the generated conversations may sometimes include dramatic or unusual statements that reflect the dialogue style of movies rather than natural everyday conversation.

Sources: [README.md:29-72](), [README.md:257-265]()