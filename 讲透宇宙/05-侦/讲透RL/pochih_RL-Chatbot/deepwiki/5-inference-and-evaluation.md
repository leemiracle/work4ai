<!-- source: DeepWiki mcp.deepwiki.com · repo pochih/RL-Chatbot · page 5 Inference and Evaluation · fetched 2026-12-07 -->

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

