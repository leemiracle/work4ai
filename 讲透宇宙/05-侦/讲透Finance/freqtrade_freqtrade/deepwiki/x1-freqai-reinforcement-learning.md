<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade · extra page FreqAI Reinforcement Learning · fetched 2026-11-12 -->

# FreqAI Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/freqai_algorithm-diagram.jpg](docs/assets/freqai_algorithm-diagram.jpg)
- [docs/assets/freqai_inlier-metric.jpg](docs/assets/freqai_inlier-metric.jpg)
- [docs/freqai-configuration.md](docs/freqai-configuration.md)
- [docs/freqai-developers.md](docs/freqai-developers.md)
- [docs/freqai-feature-engineering.md](docs/freqai-feature-engineering.md)
- [docs/freqai-parameter-table.md](docs/freqai-parameter-table.md)
- [docs/freqai-reinforcement-learning.md](docs/freqai-reinforcement-learning.md)
- [docs/freqai-running.md](docs/freqai-running.md)
- [freqtrade/freqai/RL/Base3ActionRLEnv.py](freqtrade/freqai/RL/Base3ActionRLEnv.py)
- [freqtrade/freqai/RL/Base4ActionRLEnv.py](freqtrade/freqai/RL/Base4ActionRLEnv.py)
- [freqtrade/freqai/RL/Base5ActionRLEnv.py](freqtrade/freqai/RL/Base5ActionRLEnv.py)
- [freqtrade/freqai/RL/BaseEnvironment.py](freqtrade/freqai/RL/BaseEnvironment.py)
- [freqtrade/freqai/RL/BaseReinforcementLearningModel.py](freqtrade/freqai/RL/BaseReinforcementLearningModel.py)
- [freqtrade/freqai/base_models/BasePyTorchModel.py](freqtrade/freqai/base_models/BasePyTorchModel.py)
- [freqtrade/freqai/prediction_models/PyTorchMLPClassifier.py](freqtrade/freqai/prediction_models/PyTorchMLPClassifier.py)
- [freqtrade/freqai/prediction_models/PyTorchMLPRegressor.py](freqtrade/freqai/prediction_models/PyTorchMLPRegressor.py)
- [freqtrade/freqai/prediction_models/PyTorchTransformerRegressor.py](freqtrade/freqai/prediction_models/PyTorchTransformerRegressor.py)
- [freqtrade/freqai/prediction_models/ReinforcementLearner.py](freqtrade/freqai/prediction_models/ReinforcementLearner.py)
- [freqtrade/freqai/prediction_models/ReinforcementLearner_multiproc.py](freqtrade/freqai/prediction_models/ReinforcementLearner_multiproc.py)
- [freqtrade/freqai/torch/PyTorchDataConvertor.py](freqtrade/freqai/torch/PyTorchDataConvertor.py)
- [freqtrade/freqai/torch/PyTorchMLPModel.py](freqtrade/freqai/torch/PyTorchMLPModel.py)
- [freqtrade/freqai/torch/PyTorchModelTrainer.py](freqtrade/freqai/torch/PyTorchModelTrainer.py)
- [freqtrade/freqai/torch/PyTorchTrainerInterface.py](freqtrade/freqai/torch/PyTorchTrainerInterface.py)

</details>



The Reinforcement Learning (RL) extension for FreqAI enables the training of adaptive agents that learn optimal trading policies through interaction with a simulated market environment. Unlike standard classifiers or regressors that predict fixed targets, RL agents learn to maximize a custom reward function by executing actions (Long, Short, Neutral, Exit) candle-by-candle [docs/freqai-reinforcement-learning.md:9-11]().

## System Architecture

The RL implementation is built on top of `stable-baselines3` (SB3) and `gymnasium` (formerly OpenAI Gym). It bridges the FreqAI data pipeline with RL training loops by treating the trading process as a Markov Decision Process (MDP) [docs/freqai-reinforcement-learning.md:23-24]().

### RL Data Flow and Component Mapping

The following diagram illustrates how FreqAI components map to Reinforcement Learning entities and the flow of data from the strategy to the agent.

**RL Entity Mapping**
```mermaid
graph TD
    subgraph "Freqtrade Strategy Space"
        A["IStrategy.feature_engineering_*"] -->|"%-features"| B["IFreqaiModel.train()"]
        C["IStrategy.set_freqai_targets"] -->|"&-action (neutral)"| B
    end

    subgraph "FreqAI RL Space"
        B --> D["BaseReinforcementLearningModel"]
        D --> E["BaseEnvironment (gym.Env)"]
        E -->|"Step Reward"| F["SB3 Agent (PPO/DQN/etc)"]
        F -->|"Action"| E
        E -->|"Observation (Window)"| F
    end

    subgraph "Code Entities"
        D --- D_Class["BaseReinforcementLearningModel.py"]
        E --- E_Class["BaseEnvironment.py"]
        F --- F_Lib["stable_baselines3"]
    end
```
**Sources:** [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:40-79](), [docs/freqai-reinforcement-learning.md:39-71]()

## Core Classes and Implementation

### BaseReinforcementLearningModel
The `BaseReinforcementLearningModel` inherits from `IFreqaiModel` and serves as the primary orchestrator for RL operations. It manages the integration with `stable-baselines3` and `sb3_contrib` [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:40-69]().

*   **Supported Models:** Includes standard SB3 models (`PPO`, `A2C`, `DQN`) and contrib models (`TRPO`, `ARS`, `RecurrentPPO`, `MaskablePPO`, `QRDQN`) [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:36-37]().
*   **Thread Management:** Automatically calculates `max_threads` based on `cpu_count` in `rl_config` to optimize environment vectorization [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:47-51]().
*   **Outlier Removal:** RL training requires continuous time-series data; therefore, standard FreqAI outlier removal methods (SVM, DBSCAN, DI_threshold) are forcibly deactivated to maintain data integrity [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:81-98]().

### Reinforcement Learning Environments
The environment defines the "rules" of the market. FreqAI provides several base environments varying by action complexity:

| Class | File | Actions | Description |
| :--- | :--- | :--- | :--- |
| `BaseEnvironment` | `BaseEnvironment.py` | N/A | Abstract base class for all FreqAI RL environments [freqtrade/freqai/RL/BaseEnvironment.py:40](). |
| `Base3ActionRLEnv` | `Base3ActionRLEnv.py` | 3 | Neutral, Long, Exit. |
| `Base4ActionRLEnv` | `Base4ActionRLEnv.py` | 4 | Neutral, Exit, Long_enter, Short_enter [freqtrade/freqai/RL/Base4ActionRLEnv.py:12-17](). |
| `Base5ActionRLEnv` | `Base5ActionRLEnv.py` | 5 | Neutral, Long_enter, Long_exit, Short_enter, Short_exit [freqtrade/freqai/RL/Base5ActionRLEnv.py:12-18](). |

**Sources:** [freqtrade/freqai/RL/BaseEnvironment.py:40-45](), [freqtrade/freqai/RL/Base5ActionRLEnv.py:20-27]()

## The RL Training Loop

The training process involves the agent stepping through a `window_size` of historical data.

**Reinforcement Learning Training Sequence**
```mermaid
sequenceDiagram
    participant DK as FreqaiDataKitchen
    participant BRLM as BaseReinforcementLearningModel
    participant ENV as MyRLEnv (gym.Env)
    participant SB3 as SB3 Model (e.g., PPO)

    DK->>BRLM: train(unfiltered_df)
    BRLM->>BRLM: build_ohlc_price_dataframes()
    BRLM->>ENV: set_train_and_eval_environments()
    BRLM->>SB3: fit(data_dictionary)
    
    loop Training Cycles
        SB3->>ENV: step(action)
        ENV->>ENV: update_unrealized_total_profit()
        ENV->>ENV: calculate_reward(action)
        ENV->>SB3: observation, reward, done, info
    end
    
    SB3-->>BRLM: trained model
    BRLM-->>DK: return model
```
**Sources:** [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:99-151](), [freqtrade/freqai/RL/Base5ActionRLEnv.py:32-116]()

## Customizing Rewards

Users typically interact with the RL system by overriding the `calculate_reward` method in a custom `MyRLEnv` class inside their `ReinforcementLearner` implementation [freqtrade/freqai/prediction_models/ReinforcementLearner.py:106-112]().

Key environmental attributes available for reward calculation:
*   `self._position`: Current agent position (`Long`, `Short`, `Neutral`) [freqtrade/freqai/RL/BaseEnvironment.py:144]().
*   `self.get_unrealized_profit()`: Current PnL of the open trade [freqtrade/freqai/prediction_models/ReinforcementLearner.py:132]().
*   `self._current_tick`: Current candle index in the training window [freqtrade/freqai/RL/Base5ActionRLEnv.py:45]().
*   `self._last_trade_tick`: The index when the current trade was opened [freqtrade/freqai/prediction_models/ReinforcementLearner.py:145]().

**Example Logic:**
A common pattern is to penalize invalid actions (e.g., trying to exit when no position is open) and reward realized profit while discouraging long trade durations [freqtrade/freqai/prediction_models/ReinforcementLearner.py:127-163]().

## Configuration and Setup

### Dependencies
RL requires the `torch` and `stable-baselines3` packages. These are included in the `_freqairl` Docker images or can be installed via `./setup.sh -i` by selecting the FreqAI-RL option [docs/freqai-reinforcement-learning.md:3-5]().

### Strategy Integration
Strategies must define a neutral target column `&-action` and provide raw price data in `feature_engineering_standard` for the environment to calculate PnL [docs/freqai-reinforcement-learning.md:40-69]().

```python
def set_freqai_targets(self, dataframe, **kwargs) -> DataFrame:
    dataframe["&-action"] = 0  # Neutral filler
    return dataframe

def feature_engineering_standard(self, dataframe: DataFrame, **kwargs) -> DataFrame:
    dataframe[f"%-raw_close"] = dataframe["close"]
    dataframe[f"%-raw_open"] = dataframe["open"]
    return dataframe
```
**Sources:** [docs/freqai-reinforcement-learning.md:40-69]()

### RL Configuration Parameters
Parameters are defined under the `freqai.rl_config` section of the configuration file [docs/freqai-parameter-table.md:9-12]().

| Parameter | Description |
| :--- | :--- |
| `model_type` | The SB3 algorithm to use (e.g., "PPO") [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:56](). |
| `reward_params` | Dictionary of user-defined weights for `calculate_reward` [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:52](). |
| `train_cycles` | Number of times the agent iterates over the training data [freqtrade/freqai/prediction_models/ReinforcementLearner.py:57](). |
| `add_state_info` | If true, adds trade state (profit, duration, position) to the observation tensor (Live/Dry only) [freqtrade/freqai/RL/BaseEnvironment.py:80](). |
| `net_arch` | The neural network architecture (e.g., `[128, 128]`) [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:75](). |

**Sources:** [freqtrade/freqai/RL/BaseReinforcementLearningModel.py:47-79](), [freqtrade/freqai/RL/BaseEnvironment.py:78-83]()

---

