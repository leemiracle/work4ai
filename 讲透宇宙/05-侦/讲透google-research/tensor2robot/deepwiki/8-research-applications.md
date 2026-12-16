<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tensor2robot · page 8 Research Applications · fetched 2026-11-24 -->

# Research Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [export_generators/default_export_generator_test.py](export_generators/default_export_generator_test.py)
- [research/bcz/model.py](research/bcz/model.py)
- [research/bcz/model_test.py](research/bcz/model_test.py)
- [research/bcz/pose_components_lib.py](research/bcz/pose_components_lib.py)
- [research/grasp2vec/grasp2vec_model.py](research/grasp2vec/grasp2vec_model.py)
- [research/grasp2vec/networks.py](research/grasp2vec/networks.py)
- [research/pose_env/pose_env_maml_models.py](research/pose_env/pose_env_maml_models.py)
- [research/pose_env/pose_env_models.py](research/pose_env/pose_env_models.py)
- [research/vrgripper/vrgripper_env_meta_models.py](research/vrgripper/vrgripper_env_meta_models.py)
- [research/vrgripper/vrgripper_env_models.py](research/vrgripper/vrgripper_env_models.py)
- [research/vrgripper/vrgripper_env_wtl_models.py](research/vrgripper/vrgripper_env_wtl_models.py)

</details>



This document covers the concrete research implementations and applications built using the Tensor2Robot (T2R) framework. These applications demonstrate how the core framework components can be composed to create specific robotics research systems, from language-conditioned behavior cloning to unsupervised grasp learning.

For information about the core framework components that these applications build upon, see [Core Framework](#2). For details about meta-learning capabilities used in several applications, see [Meta-Learning](#6).

## Research Application Architecture

The research applications in T2R follow a common architectural pattern where domain-specific models extend the core framework abstractions while leveraging shared infrastructure for training, evaluation, and deployment.

```mermaid
graph TB
    subgraph "Core T2R Framework"
        AM["AbstractT2RModel"]
        TS["TensorSpecStruct"]
        TE["train_eval_model"]
        EG["Export Generators"]
    end
    
    subgraph "Research Applications"
        BCZ["BCZModel<br/>Language-conditioned<br/>behavior cloning"]
        G2V["Grasp2VecModel<br/>Unsupervised grasp<br/>embeddings"]
        VRG["VRGripperRegressionModel<br/>Simulated manipulation"]
        POSE["PoseEnvRegressionModel<br/>Pose prediction"]
    end
    
    subgraph "Meta-Learning Extensions"
        MAML["MAMLModel"]
        TEC["VRGripperEnvTecModel<br/>Task-Embedded Control"]
        PMAML["PoseEnvRegressionModelMAML"]
    end
    
    subgraph "Specialized Components"
        FILM["ResNet + FiLM"]
        SPATIAL["Spatial Softmax"]
        MDN["MDN Decoders"]
        TRIPLET["Triplet Loss"]
    end
    
    AM --> BCZ
    AM --> G2V
    AM --> VRG
    AM --> POSE
    
    MAML --> TEC
    MAML --> PMAML
    
    BCZ --> FILM
    BCZ --> SPATIAL
    VRG --> MDN
    G2V --> TRIPLET
    
    TS --> BCZ
    TS --> G2V
    TS --> VRG
    TS --> POSE
    
    TE --> BCZ
    TE --> G2V
    TE --> VRG
    TE --> POSE
```

Sources: [research/bcz/model.py:641-711](), [research/grasp2vec/grasp2vec_model.py:136-155](), [research/vrgripper/vrgripper_env_models.py:140-178](), [research/pose_env/pose_env_models.py:231-261]()

## Application Data Flow

Research applications process different types of input data through specialized preprocessors and models, ultimately producing domain-specific outputs for robotics tasks.

```mermaid
flowchart LR
    subgraph "Input Data Types"
        IMG["Images<br/>(RGB, Depth)"]
        LANG["Language<br/>(Embeddings, Task IDs)"]
        POSE["Poses<br/>(Gripper, Object)"]
        TRAJ["Trajectories<br/>(Action sequences)"]
    end
    
    subgraph "Preprocessors"
        BCZP["BCZPreprocessor<br/>Image cropping, mixup"]
        G2VP["Grasp2VecPreprocessor<br/>Multi-image cropping"]
        VRGP["DefaultVRGripperPreprocessor<br/>Distortion, normalization"]
        POSEP["PoseEnvPreprocessor<br/>Image dtype conversion"]
    end
    
    subgraph "Models"
        BCZM["BCZModel<br/>resnet_film_network"]
        G2VM["Grasp2VecModel<br/>Embedding networks"]
        VRGM["VRGripperRegressionModel<br/>Vision + FC layers"]
        POSEM["PoseEnvRegressionModel<br/>CNN + regression"]
    end
    
    subgraph "Outputs"
        ACTIONS["Action Trajectories<br/>(xyz, quaternion, gripper)"]
        EMBED["Grasp Embeddings<br/>(pre/post/goal vectors)"]
        CONT["Continuous Control<br/>(pose predictions)"]
        QVALS["Q-Values<br/>(state-action values)"]
    end
    
    IMG --> BCZP
    LANG --> BCZP
    POSE --> BCZP
    TRAJ --> BCZP
    
    IMG --> G2VP
    IMG --> VRGP
    IMG --> POSEP
    POSE --> VRGP
    POSE --> POSEP
    
    BCZP --> BCZM
    G2VP --> G2VM
    VRGP --> VRGM
    POSEP --> POSEM
    
    BCZM --> ACTIONS
    G2VM --> EMBED
    VRGM --> CONT
    POSEM --> CONT
    POSEM --> QVALS
```

Sources: [research/bcz/model.py:69-194](), [research/grasp2vec/grasp2vec_model.py:76-132](), [research/vrgripper/vrgripper_env_models.py:40-136](), [research/pose_env/pose_env_models.py:41-88]()

## BC-Z: Language-Conditioned Behavior Cloning

BC-Z implements language-conditioned behavior cloning using ResNet with FiLM conditioning for multi-task robotics manipulation.

### Core Components

The `BCZModel` class extends `AbstractT2RModel` and supports configurable action components, multi-waypoint prediction, and language conditioning.

| Component | Class | Purpose |
|-----------|-------|---------|
| Model | `BCZModel` | Main model class for behavior cloning |
| Preprocessor | `BCZPreprocessor` | Image preprocessing and augmentation |
| Network | `resnet_film_network` | ResNet-50 with FiLM conditioning |
| Alternative Network | `spatial_softmax_network` | Spatial softmax-based architecture |

### Action Components

BC-Z uses a configurable action space defined by `ActionComponent` tuples:

```python
# (name, size, is_residual, loss_weight)
DEFAULT_ACTION_COMPONENTS = [
    ('xyz', 3, True, 100.),
    ('quaternion', 4, False, 10.),
    ('target_close', 1, False, 1.),
]
```

### Language Conditioning

The model supports two conditioning modes:
- `ONEHOT_TASKID`: One-hot encoded task identifiers
- `LANGUAGE_EMBEDDING`: 512-dimensional sentence embeddings

```mermaid
graph LR
    subgraph "Language Conditioning"
        TASKID["subtask_id<br/>One-hot encoding"]
        LANGEMB["sentence_embedding<br/>512-dim vector"]
    end
    
    subgraph "Vision Processing"
        IMG["image<br/>100x100x3"]
        RESNET["ResNet-50"]
        FILM["FiLM Conditioning"]
    end
    
    subgraph "Action Prediction"
        MLP["Multi-Head MLP"]
        ACTIONS["Action Components<br/>xyz, quaternion, gripper"]
    end
    
    TASKID --> FILM
    LANGEMB --> FILM
    IMG --> RESNET
    RESNET --> FILM
    FILM --> MLP
    MLP --> ACTIONS
```

Sources: [research/bcz/model.py:641-711](), [research/bcz/model.py:244-285](), [research/bcz/pose_components_lib.py:29-34]()

## Grasp2Vec: Unsupervised Grasp Embeddings

Grasp2Vec learns visual embeddings for grasp understanding using triplet learning on pregrasp, postgrasp, and goal images.

### Model Architecture

The `Grasp2VecModel` processes three image types through shared ResNet-50 encoders:

| Image Type | Purpose | Processing |
|------------|---------|------------|
| Pregrasp | Scene before grasp | ResNet-50 → spatial features |
| Postgrasp | Scene after grasp | ResNet-50 → spatial features |
| Goal | Target scene state | ResNet-50 → spatial features |

### Embedding Learning

The model uses unsupervised learning with configurable loss functions:

```python
embedding_loss_fn = losses.NPairsLoss  # or losses.TripletLoss
```

The loss encourages pregrasp and goal embeddings to be similar, while postgrasp embeddings are pushed away.

```mermaid
graph TB
    subgraph "Input Images"
        PRE["pregrasp_image<br/>472x472x3"]
        POST["postgrasp_image<br/>472x472x3"]
        GOAL["goal_image<br/>472x472x3"]
    end
    
    subgraph "Embedding Networks"
        SCENE["Scene Encoder<br/>ResNet-50"]
        GOALENC["Goal Encoder<br/>ResNet-50"]
    end
    
    subgraph "Embeddings"
        PREV["pre_vector"]
        POSTV["post_vector"]
        GOALV["goal_vector"]
        PRES["pre_spatial"]
        POSTS["post_spatial"]
        GOALS["goal_spatial"]
    end
    
    subgraph "Loss Computation"
        LOSS["NPairsLoss<br/>Triplet Learning"]
    end
    
    PRE --> SCENE
    POST --> SCENE
    GOAL --> GOALENC
    
    SCENE --> PREV
    SCENE --> POSTV
    SCENE --> PRES
    SCENE --> POSTS
    GOALENC --> GOALV
    GOALENC --> GOALS
    
    PREV --> LOSS
    POSTV --> LOSS
    GOALV --> LOSS
```

Sources: [research/grasp2vec/grasp2vec_model.py:136-155](), [research/grasp2vec/grasp2vec_model.py:180-217](), [research/grasp2vec/networks.py:24-42]()

## VRGripper Environment

The VRGripper environment provides a simulated manipulation testbed with support for both standard and meta-learning models.

### Model Variants

| Model Class | Purpose | Meta-Learning |
|-------------|---------|---------------|
| `VRGripperRegressionModel` | Basic regression model | No |
| `VRGripperEnvTecModel` | Task-Embedded Control | Yes |
| `VRGripperEnvRegressionModelMAML` | MAML-based adaptation | Yes |
| `VRGripperEnvSimpleTrialModel` | Simple trial learning | Yes |

### Task-Embedded Control (TEC)

The `VRGripperEnvTecModel` implements Task-Embedded Control networks that learn task embeddings for rapid adaptation:

```python
def _embed_episode(self, episode_data):
    """Produces embeddings from episode data."""
    image_embedding = meta_tfdata.multi_batch_apply(
        tec.embed_condition_images, 3,
        episode_data.features.image,
        'image_embedding')
    embedding = meta_tfdata.multi_batch_apply(
        tec.reduce_temporal_embeddings, 2,
        image_embedding, self._fc_embed_size, 'fc_reduce')
    return tf.math.l2_normalize(embedding, axis=-1)
```

### Meta-Learning Data Flow

```mermaid
graph TB
    subgraph "Episode Data"
        DEMO["Demonstration<br/>Episodes"]
        TRIAL["Trial<br/>Episodes"]
    end
    
    subgraph "Feature Packing"
        PACK["pack_vrgripper_meta_features"]
        COND["condition/features"]
        INF["inference/features"]
    end
    
    subgraph "Model Processing"
        EMBED["Episode Embedding<br/>TEC networks"]
        ADAPT["Policy Adaptation<br/>MAML gradients"]
    end
    
    subgraph "Outputs"
        ACTION["Action Prediction"]
        LOSS["Adaptation Loss"]
    end
    
    DEMO --> PACK
    TRIAL --> PACK
    PACK --> COND
    PACK --> INF
    
    COND --> EMBED
    EMBED --> ADAPT
    INF --> ADAPT
    
    ADAPT --> ACTION
    ADAPT --> LOSS
```

Sources: [research/vrgripper/vrgripper_env_models.py:140-194](), [research/vrgripper/vrgripper_env_meta_models.py:117-135](), [research/vrgripper/vrgripper_env_meta_models.py:234-244]()

## PoseEnv: Pose Prediction

The PoseEnv application focuses on pose prediction tasks, supporting both regression and critic models with optional meta-learning capabilities.

### Model Types

| Model Class | Type | Purpose |
|-------------|------|---------|
| `PoseEnvRegressionModel` | Regression | Direct pose prediction |
| `PoseEnvContinuousMCModel` | Critic | Q-value estimation |
| `PoseEnvRegressionModelMAML` | Meta-learning | Few-shot adaptation |

### Architecture

The regression model uses a CNN-based architecture for pose prediction:

```python
def a_func(self, features, scope, mode, **kwargs):
    """State to action regression function."""
    image = tf.image.convert_image_dtype(features.state, tf.float32)
    with tf.variable_scope(scope, reuse=reuse, use_resource=True):
        feature_points, _ = vision_layers.BuildImagesToFeaturesModel(
            image, is_training=is_training)
        estimated_pose, _ = vision_layers.BuildImageFeaturesToPoseModel(
            feature_points, num_outputs=self._action_size)
    return {'inference_output': estimated_pose}
```

### Meta-Learning Integration

The MAML variant enables few-shot learning for new pose prediction tasks:

```mermaid
graph LR
    subgraph "Input Processing"
        STATE["state<br/>64x64x3 image"]
        CONTEXT["prev_episode_data<br/>Demonstration"]
    end
    
    subgraph "Feature Extraction"
        CNN["CNN Layers<br/>vision_layers"]
        FEAT["feature_points"]
    end
    
    subgraph "Meta-Learning"
        MAML["MAML Adaptation<br/>Inner/outer loops"]
        ADAPT["Task Adaptation"]
    end
    
    subgraph "Output"
        POSE["estimated_pose<br/>2D coordinates"]
        REWARD["reward<br/>Success signal"]
    end
    
    STATE --> CNN
    CONTEXT --> MAML
    CNN --> FEAT
    FEAT --> MAML
    MAML --> ADAPT
    ADAPT --> POSE
    ADAPT --> REWARD
```

Sources: [research/pose_env/pose_env_models.py:231-261](), [research/pose_env/pose_env_models.py:268-318](), [research/pose_env/pose_env_maml_models.py:28-49]()

## Common Patterns and Utilities

### Vision Processing

All research applications leverage common vision processing utilities:

- `vision_layers.BuildImagesToFeaturesModel`: Converts images to feature representations
- `vision_layers.BuildImageFeaturesToPoseModel`: Maps features to pose predictions
- Spatial softmax for feature point extraction
- ResNet architectures with optional FiLM conditioning

### Data Preprocessing

Research applications use specialized preprocessors:

- Image cropping and resizing
- Data augmentation (mixup, cutout)
- Dtype conversions (uint8 → float32)
- Multi-modal input handling

### Export and Deployment

All applications inherit export capabilities through the core framework:

- `SavedModel` export for inference
- TensorFlow Serving compatibility
- Flexible input receivers for different deployment scenarios

Sources: [research/bcz/model.py:197-241](), [research/grasp2vec/grasp2vec_model.py:113-132](), [research/vrgripper/vrgripper_env_models.py:103-136](), [research/pose_env/pose_env_models.py:79-88]()

---

