<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/PettingZoo · extra page Recording and Multi-Episode Wrappers · fetched 2026-11-13 -->

# Recording and Multi-Episode Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/wrappers/record_video.md](docs/api/wrappers/record_video.md)
- [pettingzoo/utils/wrappers/multi_episode_env.py](pettingzoo/utils/wrappers/multi_episode_env.py)
- [pettingzoo/utils/wrappers/multi_episode_parallel_env.py](pettingzoo/utils/wrappers/multi_episode_parallel_env.py)
- [pettingzoo/utils/wrappers/record_video.py](pettingzoo/utils/wrappers/record_video.py)
- [pettingzoo/utils/wrappers/record_video_parallel.py](pettingzoo/utils/wrappers/record_video_parallel.py)
- [test/wrapper_record_video_test.py](test/wrapper_record_video_test.py)
- [test/wrapper_test.py](test/wrapper_test.py)

</details>



## Purpose and Scope

This page covers the technical implementation, data flow, and usage of PettingZoo's video recording and multi-episode environment wrappers. These utilities are located in `pettingzoo/utils/wrappers/` and provide automated video rendering capture via MoviePy (`RecordVideo` [pettingzoo/utils/wrappers/record_video.py:19](), `RecordVideoParallel` [pettingzoo/utils/wrappers/record_video_parallel.py:19]()) and automatic multi-episode chaining for evaluation and training workflows (`MultiEpisodeEnv` [pettingzoo/utils/wrappers/multi_episode_env.py:12](), `MultiEpisodeParallelEnv` [pettingzoo/utils/wrappers/multi_episode_parallel_env.py:12]()).

---

## 1. Video Recording Wrappers (`RecordVideo` & `RecordVideoParallel`)

The video recording wrappers intercept environment execution to record visual renderings as MP4 files. `RecordVideo` is designed for Agent Environment Cycle (AEC) environments inheriting from `BaseWrapper` [pettingzoo/utils/wrappers/record_video.py:19](), while `RecordVideoParallel` targets parallel environments inheriting from `BaseParallelWrapper` [pettingzoo/utils/wrappers/record_video_parallel.py:19]().

### Implementation Details

1. **Render Mode Validation**: Upon initialization, both wrappers inspect `env.render_mode`. If the mode is `None`, `"human"`, or `"ansi"`, a `ValueError` is raised, because recording requires an image-producing render mode such as `"rgb_array"` [pettingzoo/utils/wrappers/record_video.py:61-65](), [pettingzoo/utils/wrappers/record_video_parallel.py:61-65]().
2. **Dependency Check**: Both classes verify that `moviepy` is installed. If import fails, a `DependencyNotInstalled` exception prompts the user to install optional dependencies (`pip install "pettingzoo[other]"`) [pettingzoo/utils/wrappers/record_video.py:102-107](), [pettingzoo/utils/wrappers/record_video_parallel.py:102-107]().
3. **Triggers**: Users can supply `episode_trigger` and `step_trigger` callables. If both are `None`, a default cubic progression schedule is used for episodes (`episode_id` cubed milestones or every 1000 episodes) [pettingzoo/utils/wrappers/record_video.py:67-73](), [pettingzoo/utils/wrappers/record_video_parallel.py:67-73]().
4. **Frame Capture**: During `step()` and `reset()`, `_capture_frame()` calls `self.env.render()` and appends the resulting NumPy image array to `self.recorded_frames` [pettingzoo/utils/wrappers/record_video.py:109-125](), [pettingzoo/utils/wrappers/record_video_parallel.py:109-125](). When recording stops, frames are compiled and written to disk.

### Diagram: Video Recording Data Flow

```mermaid
graph TD
  UserCall["UserCallsEnvStep"] --> StepMethod["RecordVideo.step / RecordVideoParallel.step"]
  StepMethod --> CheckTrigger{"step_trigger or episode_trigger matches?"}
  CheckTrigger -->|Yes| StartRec["start_recording()"]
  CheckTrigger -->|No| CheckActive{"self.recording is True?"}
  StartRec --> CheckActive
  CheckActive -->|Yes| CaptureFrame["_capture_frame() -> env.render()"]
  CaptureFrame --> AppendFrame["self.recorded_frames.append(frame)"]
  AppendFrame --> CheckLength{"len(frames) > video_length?"}
  CheckLength -->|Yes| StopRec["stop_recording() -> Write MP4"]
  CheckLength -->|No| Continue["Continue Execution"]
  CheckActive -->|No| Continue
```

Sources: `pettingzoo/utils/wrappers/record_video.py`, `pettingzoo/utils/wrappers/record_video_parallel.py`, `test/wrapper_record_video_test.py`

---

## 2. Multi-Episode Wrappers (`MultiEpisodeEnv` & `MultiEpisodeParallelEnv`)

When evaluating reinforcement learning agents, it is often convenient to run an environment across multiple episodes automatically without requiring explicit manual calls to `reset()` in the evaluation loop. `MultiEpisodeEnv` and `MultiEpisodeParallelEnv` encapsulate this behavior.

### Implementation Details

1. **Validation**: Both wrappers verify that `num_episodes >= 1` during initialization, raising a `ValueError` if non-positive integers are passed [pettingzoo/utils/wrappers/multi_episode_env.py:39-40](), [pettingzoo/utils/wrappers/multi_episode_parallel_env.py:41-42]().
2. **Automatic Reset**: 
   - In `MultiEpisodeEnv.step()`, when `self.env.agents` is empty (indicating episode completion), the wrapper checks if `self._episodes_elapsed >= self._num_episodes`. If target episodes are met, truncations are set to `True` for all agents. Otherwise, `_episodes_elapsed` increments, the seed advances (`self._seed = self._seed + 1`), and `super().reset()` is automatically invoked [pettingzoo/utils/wrappers/multi_episode_env.py:75-88]().
   - In `MultiEpisodeParallelEnv.step()`, a similar check on `self.agents` triggers an automatic reset and seed increment if more episodes remain, replacing the observation and info dictionaries [pettingzoo/utils/wrappers/multi_episode_parallel_env.py:99-118]().
3. **Non-Markovian Nature**: Because the environment resets transparently under the hood when an episode finishes, the resulting wrapper stack is non-Markovian across the automatic reset boundary [pettingzoo/utils/wrappers/multi_episode_env.py:16-19](), [pettingzoo/utils/wrappers/multi_episode_parallel_env.py:16-19]().

### Diagram: Multi-Episode Wrapper Control Flow

```mermaid
graph TD
  StepCall["MultiEpisodeEnv.step() / MultiEpisodeParallelEnv.step()"] --> CheckAgents{"self.env.agents is empty?"}
  CheckAgents -->|No| ReturnStep["Return observation, reward, termination, truncation, info"]
  CheckAgents -->|Yes| CheckCount{"_episodes_elapsed >= _num_episodes?"}
  CheckCount -->|Yes| SetTrunc["Force truncations = True for remaining agents"]
  CheckCount -->|No| Increment["_episodes_elapsed += 1, _seed += 1"]
  Increment --> InternalReset["super().reset(seed=self._seed)"]
  InternalReset --> ReturnStep
```

Sources: `pettingzoo/utils/wrappers/multi_episode_env.py`, `pettingzoo/utils/wrappers/multi_episode_parallel_env.py`, `test/wrapper_test.py`

---

## 3. Wrapper Testing and Validation

Test suites in `test/wrapper_test.py` and `test/wrapper_record_video_test.py` validate the correct behavior of recording and multi-episode wrappers.

### Test Coverage Summary

- **Multi-Episode AEC and Parallel Tests**: `test_multi_episode_env_wrapper` and `test_multi_episode_parallel_env_wrapper` verify that wrapping environments with `num_episodes=N` yields precisely `N * episode_length` total steps before concluding [test/wrapper_test.py:18-76]().
- **Non-Positive Episode Rejection**: Ensures initializing multi-episode wrappers with `0` or negative values correctly raises `ValueError` [test/wrapper_test.py:79-95]().
- **Video Filename Generation**: `test_video_folder_and_filenames_base` and `test_video_folder_and_filenames_parallel` check that expected `.mp4` video files are created matching `step_trigger` and `episode_trigger` conditions [test/wrapper_record_video_test.py:13-79]().
- **Incompatible Render Mode Handling**: Confirms that initializing `RecordVideo` or `RecordVideoParallel` on environments with `render_mode=None` raises a clean `ValueError` referencing image-producing render modes [test/wrapper_record_video_test.py:81-110]().

Sources: `test/wrapper_test.py`, `test/wrapper_record_video_test.py`

---

