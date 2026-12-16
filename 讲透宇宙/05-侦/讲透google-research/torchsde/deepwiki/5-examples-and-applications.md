<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/torchsde · page 5 Examples and Applications · fetched 2026-11-24 -->

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [README.md](README.md)
- [examples/cont_ddpm.py](examples/cont_ddpm.py)
- [examples/latent_sde.py](examples/latent_sde.py)
- [examples/latent_sde_lorenz.py](examples/latent_sde_lorenz.py)
- [examples/sde_gan.py](examples/sde_gan.py)
- [setup.py](setup.py)
- [tests/__init__.py](tests/__init__.py)
- [torchsde/_core/methods/log_ode.py](torchsde/_core/methods/log_ode.py)
- [torchsde/_core/methods/reversible_heun.py](torchsde/_core/methods/reversible_heun.py)

</details>



This page provides an overview of real-world applications of torchsde in machine learning and scientific computing. It showcases how the library's core functionality can be applied to solve practical problems across different domains, from time series modeling to generative models.

The examples demonstrate key patterns for using torchsde effectively, including SDE definition, integration methods, adjoint computation, and advanced techniques like variational inference. For detailed implementation tutorials, see [Latent SDEs for Time Series](#5.1), [Neural SDEs as GANs](#5.2), and [Continuous Diffusion Models](#5.3).

## Application Domains

torchsde serves three primary application domains, each leveraging different aspects of the library's capabilities:

```mermaid
graph TB
    subgraph "Machine Learning Applications"
        LATENT["Latent SDEs<br/>Time Series Modeling"]
        GAN["Neural SDE GANs<br/>Generative Modeling"] 
        DIFFUSION["Diffusion Models<br/>Score Matching"]
    end
    
    subgraph "Scientific Computing"
        CHAOTIC["Chaotic Systems<br/>Lorenz Attractor"]
        INFERENCE["Variational Inference<br/>Uncertainty Quantification"]
    end
    
    subgraph "Core torchsde Features"
        SDEINT["sdeint / sdeint_adjoint"]
        METHODS["Numerical Methods"]
        BROWNIAN["Brownian Motion"]
        ADJOINT["Adjoint Methods"]
    end
    
    LATENT --> SDEINT
    LATENT --> ADJOINT
    GAN --> SDEINT
    GAN --> METHODS
    DIFFUSION --> SDEINT
    DIFFUSION --> METHODS
    
    CHAOTIC --> SDEINT
    INFERENCE --> ADJOINT
    
    SDEINT --> BROWNIAN
    ADJOINT --> BROWNIAN
```

Sources: [README.md:19-78](), [examples/latent_sde.py:1-418](), [examples/sde_gan.py:1-442](), [examples/cont_ddpm.py:1-345]()

## Example Code Structure

The examples follow consistent patterns for SDE definition and integration:

```mermaid
graph TB
    subgraph "SDE Definition Pattern"
        BASE_SDE["torchsde.SDEIto<br/>torchsde.SDEStratonovich"]
        USER_SDE["User SDE Class<br/>f(), g(), h() methods"]
        PROPERTIES["noise_type, sde_type<br/>class attributes"]
    end
    
    subgraph "Integration Patterns"
        FORWARD["torchsde.sdeint<br/>Forward Integration"]
        ADJOINT_INT["torchsde.sdeint_adjoint<br/>Memory-Efficient Training"]
        METHODS_USED["euler, milstein, srk<br/>reversible_heun"]
    end
    
    subgraph "Example Implementations"
        LATENT_CLASS["LatentSDE"]
        GENERATOR_CLASS["GeneratorFunc"]
        SCORE_CLASS["ScoreMatchingSDE"]
        LORENZ_CLASS["StochasticLorenz"]
    end
    
    BASE_SDE --> USER_SDE
    USER_SDE --> PROPERTIES
    
    USER_SDE --> FORWARD
    USER_SDE --> ADJOINT_INT
    FORWARD --> METHODS_USED
    ADJOINT_INT --> METHODS_USED
    
    LATENT_CLASS -.-> USER_SDE
    GENERATOR_CLASS -.-> USER_SDE  
    SCORE_CLASS -.-> USER_SDE
    LORENZ_CLASS -.-> USER_SDE
```

Sources: [examples/latent_sde.py:85-181](), [examples/sde_gan.py:77-102](), [examples/cont_ddpm.py:69-156](), [examples/latent_sde_lorenz.py:56-97]()

## Latent SDEs for Time Series

The latent SDE approach treats time series modeling as a variational inference problem where both prior and posterior are SDEs. This enables uncertainty quantification and handling of irregular time series data.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **Prior SDE** | `h(t, y)` method | Ornstein-Uhlenbeck process |
| **Posterior SDE** | `f(t, y)` method | Neural network with positional encoding |
| **Shared Diffusion** | `g(t, y)` method | Fixed noise level |
| **KL Computation** | `f_aug`, `g_aug` methods | Path-wise KL divergence |

The `LatentSDE` class in [examples/latent_sde.py:85-181]() demonstrates this pattern:

```mermaid
graph LR
    subgraph "Data Flow"
        DATA["Irregular Time Series<br/>ts_, ys_"]
        ENCODING["Positional Encoding<br/>sin(t), cos(t)"]
        POSTERIOR["Posterior Drift<br/>self.net(...)"]
    end
    
    subgraph "SDE Components" 
        PRIOR_DRIFT["h(): Prior Drift<br/>theta * (mu - y)"]
        POST_DRIFT["f(): Posterior Drift<br/>Neural Network"]
        DIFFUSION["g(): Shared Diffusion<br/>sigma parameter"]
    end
    
    subgraph "Training Objectives"
        LIKELIHOOD["Log Likelihood<br/>Normal/Laplace"]
        KL_DIV["KL Divergence<br/>logqp0 + logqp_path"]
        LOSS["Total Loss<br/>-logpy + kl * scheduler"]
    end
    
    DATA --> ENCODING
    ENCODING --> POSTERIOR
    POSTERIOR --> POST_DRIFT
    
    POST_DRIFT --> LIKELIHOOD
    PRIOR_DRIFT --> KL_DIV  
    DIFFUSION --> KL_DIV
    
    LIKELIHOOD --> LOSS
    KL_DIV --> LOSS
```

Sources: [examples/latent_sde.py:85-181](), [examples/latent_sde.py:341-367]()

## Neural SDEs as GANs

The SDE GAN approach uses SDEs as generators and neural CDEs as discriminators. This creates a continuous-time generative model that can handle irregular time series data.

The generator architecture in [examples/sde_gan.py:77-138]() follows this structure:

| Layer | Class | Function |
|-------|-------|----------|
| **Initial Condition** | `MLP` | Maps noise to hidden state |
| **SDE Dynamics** | `GeneratorFunc` | Defines drift and diffusion |
| **Readout** | `Linear` | Projects to data space |
| **Interpolation** | `torchcde.linear_interpolation_coeffs` | Creates CDE input |

```mermaid
graph TB
    subgraph "Generator Pipeline"
        NOISE["Initial Noise<br/>torch.randn(batch, noise_size)"]
        INITIAL["self._initial<br/>MLP(noise_size, hidden_size)"]
        SDE_SOLVE["torchsde.sdeint_adjoint<br/>method='reversible_heun'"]
        READOUT["self._readout<br/>Linear(hidden, data_size)"]
        INTERP["torchcde.linear_interpolation_coeffs<br/>Add time channel"]
    end
    
    subgraph "SDE Definition"
        F_DRIFT["f_and_g()<br/>_drift MLP"]
        G_DIFF["f_and_g()<br/>_diffusion MLP"] 
        TANH["Tanh Activation<br/>Constrains dynamics"]
    end
    
    subgraph "Discriminator Pipeline"
        CDE_INPUT["Linear Interpolation<br/>Time + Data channels"]
        CDE_SOLVE["torchcde.cdeint<br/>Neural CDE discriminator"]
        SCORE["Final Score<br/>Real vs Generated"]
    end
    
    NOISE --> INITIAL
    INITIAL --> SDE_SOLVE
    SDE_SOLVE --> READOUT
    READOUT --> INTERP
    
    F_DRIFT --> SDE_SOLVE
    G_DIFF --> SDE_SOLVE
    TANH --> F_DRIFT
    TANH --> G_DIFF
    
    INTERP --> CDE_INPUT
    CDE_INPUT --> CDE_SOLVE
    CDE_SOLVE --> SCORE
```

Sources: [examples/sde_gan.py:107-138](), [examples/sde_gan.py:149-188]()

## Continuous Diffusion Models  

The continuous DDPM implementation demonstrates score-based generative modeling using the variance preserving SDE formulation. This connects discrete denoising diffusion models to continuous-time SDEs.

The `ScoreMatchingSDE` class in [examples/cont_ddpm.py:69-156]() implements:

| Method | Purpose | Mathematical Form |
|--------|---------|------------------|
| `f(t, y)` | Forward drift | `-0.5 * β(t) * y` |
| `g(t, y)` | Forward diffusion | `√β(t)` |
| `analytical_sample` | Sampling from transition | `N(mean_coeff * x₀, var)` |
| `analytical_score` | True score function | `-(x_t - mean) / var` |

```mermaid
graph TB
    subgraph "Forward SDE Process"
        BETA["β(t) Schedule<br/>beta_min to beta_max"]
        FORWARD_DRIFT["f(t,y) = -0.5*β(t)*y<br/>Drift toward origin"]
        FORWARD_DIFF["g(t,y) = √β(t)<br/>Isotropic diffusion"]
    end
    
    subgraph "Score Network Training"
        SCORE_NET["self.denoiser<br/>UNet architecture"]
        ANALYTICAL["analytical_score<br/>Ground truth score"]
        SCORE_LOSS["Score Matching Loss<br/>λ(t) * ||s_θ - ∇log p||²"]
    end
    
    subgraph "Reverse Sampling"
        REVERSE_SDE["ReverseDiffeqWrapper<br/>Reverse-time SDE"]
        ODE_SAMPLE["ode_sample<br/>torchdiffeq.odeint"]
        SDE_SAMPLE["sde_sample<br/>torchsde.sdeint"]
        TWEEDIE["tweedie_correction<br/>One-step denoising"]
    end
    
    BETA --> FORWARD_DRIFT
    BETA --> FORWARD_DIFF
    
    FORWARD_DRIFT --> ANALYTICAL
    FORWARD_DIFF --> ANALYTICAL
    ANALYTICAL --> SCORE_LOSS
    SCORE_NET --> SCORE_LOSS
    
    SCORE_NET --> REVERSE_SDE
    REVERSE_SDE --> ODE_SAMPLE
    REVERSE_SDE --> SDE_SAMPLE
    SDE_SAMPLE --> TWEEDIE
```

Sources: [examples/cont_ddpm.py:69-156](), [examples/cont_ddpm.py:158-230]()

## Scientific Computing Applications

### Stochastic Lorenz Attractor

The Lorenz example in [examples/latent_sde_lorenz.py:56-97]() demonstrates modeling chaotic dynamical systems with stochastic perturbations:

```mermaid
graph LR
    subgraph "Lorenz SDE Definition"
        PARAMS_A["Parameters a<br/>(10, 28, 8/3)"]
        PARAMS_B["Noise levels b<br/>(0.1, 0.28, 0.3)"]
        DRIFT_EQ["f(t,y): Lorenz equations<br/>σ(x₂-x₁), ρx₁-x₂-x₁x₃, x₁x₂-βx₃"]
        NOISE_EQ["g(t,y): Diagonal noise<br/>b₁x₁, b₂x₂, b₃x₃"]
    end
    
    subgraph "Learning Pipeline"
        ENCODER_GRU["Encoder: GRU<br/>Process irregular data"]
        LATENT_SDE_NET["LatentSDE<br/>f_net, h_net, g_nets"]
        PROJECTOR["Projector<br/>latent → observation"]
    end
    
    PARAMS_A --> DRIFT_EQ
    PARAMS_B --> NOISE_EQ
    DRIFT_EQ --> ENCODER_GRU
    NOISE_EQ --> ENCODER_GRU
    ENCODER_GRU --> LATENT_SDE_NET
    LATENT_SDE_NET --> PROJECTOR
```

Sources: [examples/latent_sde_lorenz.py:56-97](), [examples/latent_sde_lorenz.py:111-209]()

## Integration with Advanced Methods

All examples leverage torchsde's advanced numerical methods and adjoint computation capabilities:

| Example | Method Used | Adjoint | Purpose |
|---------|------------|---------|---------|
| **Latent SDE** | `euler`, `milstein`, `srk` | `sdeint_adjoint` | Memory-efficient training |
| **SDE GAN** | `reversible_heun` | `sdeint_adjoint` | Accurate gradients |
| **Continuous DDPM** | `euler` | Not used | Fast sampling |
| **Lorenz** | `euler` | `sdeint_adjoint` | Parameter learning |

The reversible Heun method used in SDE GANs provides exact gradients through algebraic reversibility, as implemented in [torchsde/_core/methods/reversible_heun.py:48-74]().

Sources: [examples/latent_sde.py:149-172](), [examples/sde_gan.py:129-130](), [examples/cont_ddpm.py:186-189](), [torchsde/_core/methods/reversible_heun.py:48-74]()

---

