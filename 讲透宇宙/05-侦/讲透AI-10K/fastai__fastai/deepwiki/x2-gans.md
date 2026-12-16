<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · extra page GANs · fetched 2026-11-19 -->

# GANs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/vision/gan.py](fastai/vision/gan.py)
- [nbs/24_vision.gan.ipynb](nbs/24_vision.gan.ipynb)

</details>



## Purpose and Scope

The fastai library provides basic support for training Generative Adversarial Networks (GANs) through its vision module `fastai/vision/gan.py` [fastai/vision/gan.py:1-3]. This infrastructure includes model wrappers (`GANModule`), standard generator and critic architectures (`basic_generator`, `basic_critic`, `gan_critic`) [fastai/vision/gan.py:8-11], loss wrappers (`GANLoss`) [fastai/vision/gan.py:130-152], training callbacks (`GANTrainer`, switchers) [fastai/vision/gan.py:8-11], and a specialized learner (`GANLearner`) [fastai/vision/gan.py:8-11] to coordinate adversarial training loops.

Sources: `fastai/vision/gan.py:1-152`

---

## Core Modules and Wrappers

### `GANModule`
`GANModule` is a subclass of PyTorch's `Module` designed to encapsulate both a generator and a critic (discriminator) [fastai/vision/gan.py:18-37]. It introduces a `gen_mode` boolean flag that determines whether forward passes are routed to the generator or the critic [fastai/vision/gan.py:23-30].

- `__init__(generator, critic, gen_mode)`: Stores references to the sub-modules and initializes the `gen_mode` state [fastai/vision/gan.py:20-27].
- `forward(*args)`: Evaluates `self.generator(*args)` if `gen_mode` is `True`, otherwise evaluates `self.critic(*args)` [fastai/vision/gan.py:29-30].
- `switch(gen_mode)`: Toggles or explicitly sets the `gen_mode` state, switching the module between generator and critic behaviors [fastai/vision/gan.py:32-37].

```mermaid
graph TD
    A["Input Data (*args)"] --> B["GANModule.forward"]
    B --> C{"gen_mode == True"}
    C -- Yes --> D["generator(*args)"]
    C -- No --> E["critic(*args)"]
    
    sub: "Code Entity Relationships"
    style B fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Control flow of `GANModule` dispatching inputs based on `gen_mode`.*

Sources: `fastai/vision/gan.py:18-37`

### Architectures: Generators and Critics
Fastai provides utility functions to construct baseline convolutional generators and critics:
- `basic_critic`: Constructs a sequential critic network using `ConvLayer` blocks downsampling input images to a single scalar prediction [fastai/vision/gan.py:39-57].
- `basic_generator`: Constructs a sequential generator using transposed convolutions to map an input noise vector (`in_sz`) to target image dimensions [fastai/vision/gan.py:66-85].
- `gan_critic`: Builds an advanced critic incorporating spectral normalization (`NormType.Spectral`), self-attention layers, and dense residual blocks (`DenseResBlock`) [fastai/vision/gan.py:95-127].

Sources: `fastai/vision/gan.py:39-127`

---

## Loss Infrastructure (`GANLoss`)

`GANLoss` inherits from `GANModule` and serves as a container for separate generator and critic loss functions [fastai/vision/gan.py:130-152]. 

- `generator(output, target)`: Evaluates generator-produced fake images through the critic (`self.gan_model.critic(output)`) and applies `self.gen_loss_func` [fastai/vision/gan.py:140-147].
- `critic(real_pred, input)`: Evaluates real versus fake predictions to compute the discriminator loss using `self.crit_loss_func` [fastai/vision/gan.py:149-152].

Sources: `fastai/vision/gan.py:130-152`

---

## Training Infrastructure and Execution Flow

Adversarial training requires alternating updates between the critic and the generator. Fastai orchestrates this via `GANTrainer`, switchers (`FixedGANSwitcher`, `AdaptiveGANSwitcher`), and `GANLearner`.

```mermaid
graph TD
    sub: "Natural Language Space to Code Entity Space"
    NL_Train["Adversarial Training Loop"] --> Code_Learner["GANLearner"]
    Code_Learner --> Code_Trainer["GANTrainer (Callback)"]
    Code_Trainer --> Code_Switch["FixedGANSwitcher / AdaptiveGANSwitcher"]
    Code_Switch --> Code_Module["GANModule.switch()"]
    
    Code_Module --> Code_Crit["Critic Training Step"]
    Code_Module --> Code_Gen["Generator Training Step"]
    
    Code_Crit --> Code_LossCrit["GANLoss.critic()"]
    Code_Gen --> Code_LossGen["GANLoss.generator()"]
    
    style Code_Learner fill:none,stroke:#000,stroke-width:1px
    style Code_Trainer fill:none,stroke:#000,stroke-width:1px
    style Code_Switch fill:none,stroke:#000,stroke-width:1px
    style Code_Module fill:none,stroke:#000,stroke-width:1px
    style Code_LossCrit fill:none,stroke:#000,stroke-width:1px
    style Code_LossGen fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Mapping from adversarial training concepts to concrete classes and methods in `fastai/vision/gan.py`.*

Sources: `fastai/vision/gan.py:1-152`

---

