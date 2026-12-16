<!-- source: DeepWiki mcp.deepwiki.com · repo labmlai/annotated_deep_learning_paper_implementations · page 8 Other Models · fetched 2026-11-13 -->

# Other Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/graphs/gat/index.html](docs/graphs/gat/index.html)
- [docs/graphs/gatv2/experiment.html](docs/graphs/gatv2/experiment.html)
- [docs/graphs/gatv2/index.html](docs/graphs/gatv2/index.html)
- [labml_nn/adaptive_computation/ponder_net/__init__.py](labml_nn/adaptive_computation/ponder_net/__init__.py)
- [labml_nn/capsule_networks/__init__.py](labml_nn/capsule_networks/__init__.py)
- [labml_nn/capsule_networks/mnist.py](labml_nn/capsule_networks/mnist.py)
- [labml_nn/experiments/cifar10.py](labml_nn/experiments/cifar10.py)
- [labml_nn/graphs/gat/__init__.py](labml_nn/graphs/gat/__init__.py)
- [labml_nn/graphs/gat/experiment.py](labml_nn/graphs/gat/experiment.py)
- [labml_nn/graphs/gatv2/__init__.py](labml_nn/graphs/gatv2/__init__.py)
- [labml_nn/graphs/gatv2/experiment.py](labml_nn/graphs/gatv2/experiment.py)
- [labml_nn/hypernetworks/experiment.py](labml_nn/hypernetworks/experiment.py)
- [labml_nn/sketch_rnn/__init__.py](labml_nn/sketch_rnn/__init__.py)

</details>



This page provides an overview of diverse neural network architectures implemented in the repository that don't fit into the major categories of transformers, GANs, diffusion models, recurrent networks, or fine-tuning techniques. These implementations demonstrate specialized architectural approaches that address specific challenges in deep learning.

## 1. Sketch RNN

Sketch RNN is a sequence-to-sequence variational autoencoder designed to generate stroke-based drawings. It learns to reconstruct and generate sketches by predicting a series of strokes.

### Architecture

```mermaid
flowchart TD
    subgraph "Sketch RNN Architecture"
        Input["Input Strokes Sequence 
        (Δx, Δy, p1, p2, p3)"] --> Encoder
        
        subgraph "EncoderRNN"
            Encoder["Bidirectional LSTM"] --> |"h"| MuSigma["mu_head & sigma_head"]
            MuSigma --> |"μ, σ"| ZSampling["z = μ + σ⋅N(0,I)"]
        end
        
        ZSampling --> |"z"| Decoder
        
        subgraph "DecoderRNN"
            Decoder["LSTM"] --> |"outputs"| MixtureHeads["Mixture & q_head"]
            MixtureHeads --> |"(π, μx, μy, σx, σy, ρxy), q"| Output["Predicted strokes
            & halting probabilities"]
        end
    end
```

Sources: [labml_nn/sketch_rnn/__init__.py:197-238](), [labml_nn/sketch_rnn/__init__.py:241-309]()

### Key Components

1. **Encoder**: A bidirectional LSTM that encodes the input sketch sequence into a latent vector z.
2. **Decoder**: An LSTM that generates parameters for a mixture of bivariate Gaussians at each step.
3. **Bivariate Gaussian Mixture**: Models the distribution of the next stroke's coordinates.

The model generates sketches by sampling from these distributions:

```mermaid
flowchart LR
    subgraph "Generation Process"
        z["Latent Vector z"] --> DecoderState["Initial Decoder State"]
        DecoderState --> Loop["For each timestep"]
        
        Loop --> |"Decode"| Params["Mixture Parameters
        π, μx, μy, σx, σy, ρxy"]
        
        Params --> |"Sample"| Stroke["Next Stroke
        (Δx, Δy, p1, p2, p3)"]
        
        Stroke --> |"Update"| DecoderState
        Stroke --> |"Accumulate"| Drawing["Final Drawing"]
    end
```

Sources: [labml_nn/sketch_rnn/__init__.py:363-455]()

### Implementation Details

SketchRNN processes stroke data where each stroke is a 5-dimensional vector:
- (Δx, Δy): The displacement along x and y axes
- (p₁, p₂, p₃): Pen state indicators (pen down, pen up, end of sketch)

The model uses a custom loss function combining:
- Reconstruction loss for strokes and pen states
- KL divergence to regularize the latent space

```python
# Loss functions
loss_stroke = -torch.mean(mask * torch.log(1e-5 + probs))
loss_pen = -torch.mean(target[:, :, 2:] * q_logits)
loss_R = loss_stroke + loss_pen
loss_KL = -0.5 * torch.mean(1 + sigma_hat - mu ** 2 - torch.exp(sigma_hat))
```

Sources: [labml_nn/sketch_rnn/__init__.py:312-360]()

## 2. Capsule Networks

Capsule Networks are neural networks that model hierarchical relationships by grouping neurons into capsules that represent entities and their properties.

### Theory and Motivation

Traditional CNNs suffer from limitations in understanding spatial hierarchies. Capsule Networks address this by:
1. Representing entities as vectors (capsules)
2. Using dynamic routing to establish part-whole relationships
3. Preserving more spatial information than pooling operations

### Architecture Components

```mermaid
flowchart TD
    subgraph "Capsule Network Core Components"
        Input["Input Tensor"] --> Conv["Convolutional Layers"]
        Conv --> PrimaryCaps["Primary Capsules
        (Initial feature detection)"]
        PrimaryCaps --> |"Dynamic Routing"| DigiCaps["Digit Capsules
        (Classification capsules)"]
        DigiCaps --> |"Length"| Output["Class Probabilities"]
        DigiCaps --> |"Masked"| Decoder["Reconstruction Decoder"]
        Decoder --> Reconstruction["Reconstructed Input"]
    end
```

Sources: [labml_nn/capsule_networks/__init__.py:39-135](), [labml_nn/capsule_networks/mnist.py:29-97]()

### Key Components

1. **Squash Function**: Non-linear activation that normalizes vectors while preserving direction
   ```python
   # Squash function: shrink vectors with small magnitudes to near 0
   # and vectors with large magnitudes to unit vectors
   return (s2 / (1 + s2)) * (s / torch.sqrt(s2 + self.epsilon))
   ```

2. **Router**: Implements dynamic routing algorithm
   ```python
   # Dynamic routing iteratively refines agreement between
   # lower and higher level capsules
   for i in range(self.iterations):
       c = self.softmax(b)  # coupling coefficients
       s = torch.einsum('bij,bijm->bjm', c, u_hat)  # weighted sum
       v = self.squash(s)  # squash function to get output vector
       a = torch.einsum('bjm,bijm->bij', v, u_hat)  # agreement
       b = b + a  # update logits
   ```

3. **MarginLoss**: Loss function for class existence
   ```python
   # Loss function for class existence with margin
   loss = labels * F.relu(self.m_positive - v_norm) + \
          self.lambda_ * (1.0 - labels) * F.relu(v_norm - self.m_negative)
   ```

### MNIST Capsule Network

The implementation includes a complete model for MNIST classification using Capsule Networks:

```mermaid
flowchart TD
    subgraph "MNIST CapsNet Implementation"
        Input["Input: 28×28 Image"] --> Conv1["Conv Layer (256 filters)"]
        Conv1 --> Conv2["PrimaryCapsules (32×8 capsules)"]
        Conv2 --> Router["Dynamic Routing"]
        Router --> DigitCaps["Digit Capsules (10×16 vectors)"]
        DigitCaps --> |"Vector Length"| Output["Classification Output"]
        DigitCaps --> |"Mask"| Decoder["Reconstruction Decoder
        (3 fully connected layers)"]
        Decoder --> Recon["Reconstructed Image"]
    end
```

Sources: [labml_nn/capsule_networks/mnist.py:29-97]()

## 3. Graph Attention Networks

Graph Attention Networks (GAT) are designed to work with graph-structured data, using attention mechanisms to aggregate information from neighboring nodes.

### Architecture and Variants

The repository implements two variants:
1. **GAT**: Original Graph Attention Network
2. **GATv2**: Enhanced version fixing the "static attention" problem

```mermaid
flowchart TD
    subgraph "Graph Attention Networks"
        Input["Input Node Features
        h = {h₁, h₂, ..., hₙ}"] --> |"Linear Transform"| Transformed["Transformed Features
        g = {g₁, g₂, ..., gₙ}"]
        
        Transformed --> Attention["Attention Mechanism"]
        AdjMat["Adjacency Matrix"] --> Attention
        
        Attention --> |"Masked Attention Scores"| AttnCoef["Attention Coefficients
        α = softmax(e)"]
        
        AttnCoef --> |"Weighted Aggregation"| Output["Output Node Features
        h' = {h'₁, h'₂, ..., h'ₙ}"]
    end
```

Sources: [labml_nn/graphs/gat/__init__.py:34-198](), [labml_nn/graphs/gatv2/__init__.py:63-237]()

### Attention Mechanisms

#### GAT vs GATv2

The key difference between GAT and GATv2 is how they compute attention:

| Model | Attention Mechanism | Characteristic |
|-------|---------------------|----------------|
| GAT   | eᵢⱼ = LeakyReLU(aᵀ[Whᵢ ‖ Whⱼ]) | Static attention ranking for all queries |
| GATv2 | eᵢⱼ = aᵀLeakyReLU(W[hᵢ ‖ hⱼ]) | Dynamic attention ranking |

```mermaid
flowchart LR
    subgraph "Attention Mechanisms Comparison"
        direction TB
        
        subgraph "GAT"
            GATh1["Node Features"] --> GATt["Linear Transform"]
            GATt --> GATc["Concatenate Pairs"] 
            GATc --> GATa["LeakyReLU"]
            GATa --> GATw["aᵀ(activation)"]
            GATw --> GATm["Masked Attention"]
        end
        
        subgraph "GATv2"
            Gh1["Node Features"] --> Gt["Linear Transform"]
            Gt --> Gc["Concatenate Pairs"]
            Gc --> Ga["LeakyReLU"]
            Ga --> Gw["aᵀ(activation)"]
            Gw --> Gm["Masked Attention"]
        end
    end
```

Sources: [labml_nn/graphs/gat/__init__.py:86-179](), [labml_nn/graphs/gatv2/__init__.py:122-221]()

### Implementation for Node Classification

Both implementations include models for node classification on the Cora citation network dataset:

```mermaid
flowchart LR
    subgraph "GAT/GATv2 for Node Classification"
        Input["Node Features"] --> |"Dropout"| Layer1["GAT/GATv2 Layer
        (Multi-head, Concatenated)"]
        
        Layer1 --> |"Activation (ELU)"| Dropout["Dropout"]
        
        Dropout --> Layer2["GAT/GATv2 Layer
        (Single-head, Averaged)"]
        
        Layer2 --> Output["Class Logits"]
    end
```

Sources: [labml_nn/graphs/gat/experiment.py:109-150](), [labml_nn/graphs/gatv2/experiment.py:21-66]()

## 4. HyperNetworks

HyperNetworks are neural networks that generate weights for another network (target network). They provide a way to create dynamic network architectures where parameters are context-dependent.

### Architecture

```mermaid
flowchart TD
    subgraph "HyperLSTM Architecture"
        Input["Input x"] --> LSTM["Main LSTM Cell"]
        
        Input --> HyperNet["HyperNetwork
        (weight generator)"]
        
        HyperNet --> |"Generated Weights"| LSTM
        
        LSTM --> Output["Output & Next State"]
    end
```

Sources: [labml_nn/hypernetworks/experiment.py:13-30]()

### Key Components

1. **HyperNetwork**: A smaller network that generates parameters for the main network
2. **Target Network**: The network that uses the generated weights (LSTM in this implementation)

The implementation uses a `HyperLSTM` as an autoregressive model for next token prediction:

```python
# Auto-regressive model with HyperLSTM
x = self.src_embed(x)
res, state = self.lstm(x)  # lstm is a HyperLSTM
return self.generator(res), state
```

While the full hypernetwork implementation is not shown in the provided files, the experiment demonstrates how to use a `HyperLSTM` for language modeling on the Tiny Shakespeare dataset.

Sources: [labml_nn/hypernetworks/experiment.py:13-30]()

## 5. PonderNet

PonderNet is an adaptive computation model that dynamically decides how many computational steps to apply based on the input.

### Concept and Implementation

```mermaid
flowchart TD
    subgraph "PonderNet Architecture"
        Input["Input x"] --> State1["Initial State h₁"]
        
        State1 --> Step1["Step Function s(x, h₁)"]
        Step1 --> |"Prediction ŷ₁"| Out1["Prediction"]
        Step1 --> |"Halting λ₁"| Halt1{"Halt?"}
        Step1 --> |"Next State h₂"| State2["State h₂"]
        
        Halt1 -->|"Yes"| End["End Computation"]
        Halt1 -->|"No"| State2
        
        State2 --> Step2["Step Function s(x, h₂)"]
        Step2 --> |"..."| Continue["..."]
    end
```

Sources: [labml_nn/adaptive_computation/ponder_net/__init__.py:71-177]()

### Key Elements

1. **Step Function**: Produces a prediction, next state, and halting probability at each step
   ```python
   # Step function in PonderNet
   h = self.gru(x, h)  # Update state
   lambda_n = self.lambda_prob(self.lambda_layer(h))[:, 0]  # Halting probability
   y_n = self.output_layer(h)[:, 0]  # Prediction
   ```

2. **Halting Mechanism**: Computes probability of stopping at each step
   ```python
   # Halting probability at step n
   p_n = un_halted_prob * lambda_n
   un_halted_prob = un_halted_prob * (1 - lambda_n)
   ```

3. **Loss Functions**:
   - Reconstruction Loss: Weighted sum of losses at each step
   - Regularization Loss: KL divergence between halting distribution and a target geometric distribution

Sources: [labml_nn/adaptive_computation/ponder_net/__init__.py:180-268]()

PonderNet is implemented for the Parity Task, where the model learns to count the number of 1s in a binary sequence and determine if it's odd or even.

## Summary

These diverse model architectures demonstrate specialized approaches to various deep learning challenges:

| Model | Purpose | Key Innovation |
|-------|---------|----------------|
| SketchRNN | Sketch generation | Seq2seq VAE with mixture density network |
| Capsule Networks | Object recognition | Vector-based capsules with dynamic routing |
| GAT/GATv2 | Graph node classification | Self-attention for graphs |
| HyperNetworks | Dynamic weight generation | Network that generates weights for another network |
| PonderNet | Adaptive computation | Dynamic number of computational steps |

Each model represents a unique approach to neural network design, addressing specific limitations of traditional architectures or tackling specialized tasks.

---

