<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/WebGLM · page 4 Training · fetched 2026-11-19 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [train_retriever.py](train_retriever.py)

</details>



This page documents the training processes for WebGLM's core components. WebGLM requires training of two primary components: the Bootstrapped Generator and the LLM-augmented Retriever. For general usage information of the trained system, see [Usage](#3).

## Training Overview

WebGLM's training consists of two separate training pipelines:

1. **Generator Training**: Training the GLM-based language model to produce high-quality responses based on retrieved references
2. **Retriever Training**: Training the retriever component to effectively identify and rank relevant web content

```mermaid
flowchart TD
    subgraph "WebGLM Training"
        direction TB
        
        subgraph "Generator Training"
            WebGLMQA["WebGLM-QA Dataset"] --> GLMTraining["GLM seq2seq Training"]
            GLMTraining --> WebGLMModel["WebGLM-2B/10B Models"]
        end
        
        subgraph "Retriever Training"
            RetrieverData["Retriever Training Dataset"] --> ContrastiveLearning["Contrastive Learning"]
            ContrastiveLearning --> QRDModel["QuestionReferenceDensity Model"]
        end
    end
    
    WebGLMModel --> DeployedSystem["Deployable WebGLM System"]
    QRDModel --> DeployedSystem
```

Sources: [README.md:153-186]()

## Generator Training

The generator component is based on the GLM architecture and is trained using a seq2seq approach.

### Dataset Preparation

To train the generator, you need the WebGLM-QA dataset which contains question-answer pairs with web references.

1. Download the training data:
```bash
python download.py generator-training-data
```

This command downloads and preprocesses the data into a seq2seq format stored in the `./download` directory.

### Training Process

The Generator training follows the seq2seq training process from the GLM repository. WebGLM provides two model sizes:

- WebGLM-2B: A smaller model with 2 billion parameters
- WebGLM-10B: A larger model with 10 billion parameters

For specific training parameters and configuration, refer to the [GLM repository's seq2seq training documentation](https://github.com/THUDM/GLM#train-with-your-own-data).

```mermaid
flowchart LR
    WebGLMQA["WebGLM-QA Dataset"] --> Preprocess["Seq2seq Preprocessing"]
    Preprocess --> GLMTraining["GLM Training Process"]
    GLMTraining --> WebGLMModel["WebGLM Model Checkpoint"]
    
    subgraph "GLM Training Components"
        GLMTraining
        GLMConfig["Training Config:\n- Seq2seq format\n- GLM architecture"]
    end
```

Sources: [README.md:156-168]()

## Retriever Training

The retriever component uses a contrastive learning approach to improve the semantic matching between questions and relevant web references.

### Dataset Preparation

To train the retriever, you need to download the retriever-specific training dataset:

```bash
python download.py retriever-training-data
```

This dataset contains examples with:
- Questions
- Positive references (relevant to the question)
- Negative references (irrelevant to the question)

### QuestionReferenceDensity Model

The core of the retriever is the `QuestionReferenceDensity` model which contains:

1. A question encoder based on Facebook's Contriever model
2. A reference encoder with the same architecture

```mermaid
classDiagram
    class QuestionReferenceDensity {
        +question_encoder: AutoModel
        +reference_encoder: AutoModel
        +mean_pooling(token_embeddings, mask)
        +forward(question, pos, neg)
        +loss(l_pos, l_neg)
        +num_correct(l_pos, l_neg)
        +acc(l_pos, l_neg)
    }
    
    class AutoModel {
        +from_pretrained()
    }
    
    QuestionReferenceDensity --> "1" AutoModel : question_encoder
    QuestionReferenceDensity --> "1" AutoModel : reference_encoder
```

Sources: [train_retriever.py:10-52]()

### Training Process

The retriever training uses a contrastive learning approach:

1. For each question, the model computes embeddings for:
   - The question itself
   - A positive reference (relevant to the question)
   - A negative reference (irrelevant to the question)
   
2. The model is trained to maximize similarity between questions and their positive references while minimizing similarity with negative references.

```mermaid
sequenceDiagram
    participant Q as Question
    participant P as Positive Reference
    participant N as Negative Reference
    participant M as QuestionReferenceDensity Model
    
    Q->>M: Encode question
    P->>M: Encode positive reference
    N->>M: Encode negative reference
    
    M->>M: Calculate similarity scores
    M->>M: Contrastive loss calculation
    M->>M: Backpropagate
    M->>M: Update model parameters
```

Sources: [train_retriever.py:106-134]()

### Training Configuration

The retriever training accepts several configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| max_epoch | 3 | Number of training epochs |
| temp | 0.05 | Temperature for scaling similarity scores |
| train_batch_size | 64 | Batch size for training |
| eval_batch_size | 32 | Batch size for evaluation |
| lr | 1e-6 | Learning rate |
| warmup | 100 | Steps for learning rate warmup |
| save_dir | ./retriever_runs | Directory to save model checkpoints |

To train the retriever, run:

```bash
python train_retriever.py --train_data_dir ./download/retriever-training-data
```

The model checkpoints will be saved in `./retriever_runs` by default, with timestamps for each run.

Sources: [train_retriever.py:135-174]()

## Performance Evaluation

During retriever training, the model's performance is periodically evaluated on a validation set. The primary metric is accuracy, which measures how often the model correctly ranks positive references higher than negative ones.

Training progress is printed at regular intervals:
```
Step xxxx, Loss, Acc: x.xxxxxx, x.xxxxxx
EVALUATION, Acc: x.xxxxxx
```

For detailed evaluation of the complete WebGLM system, see [Evaluation](#4) section.

Sources: [train_retriever.py:87-99](), [train_retriever.py:117-119]()

## Integrating Trained Components

After training both components:

1. The generator checkpoint (WebGLM-2B or WebGLM-10B) is used directly as the core language model
2. The retriever checkpoint is loaded using the `WEBGLM_RETRIEVER_CKPT` environment variable:

```bash
export WEBGLM_RETRIEVER_CKPT=./path/to/retriever-checkpoint
```

This configures the system to use your trained retriever for the content filtering process.

Sources: [README.md:116-121]()

---

