# 05 · PathManager：lean/full 缓存清理策略

> 对象：`demo/utils/path_manager.py`（550 行，fanIn=11 fanOut=11 双料 hub）。共享缓存目录的管家与清道夫。

## 角色定位

多管线共用一个 cache_dir 时三个问题：同一 ONNX 别重复下载、旧模型要不要删、删错文件怎么办。PathManager 用"目录布局约定 + `.cache_state.json` 累积记账 + lean/full 双模式 + 删除白名单"四件套作答。它与 ModelRegistry 明确分家（`model_registry.py:20-22`：注册表管定义，PathManager 管路径与文件操作）。

## 内部结构（带行号）

**目录与状态**：布局 docstring（`path_manager.py:52-70`）——`cache_dir/shared/{onnx,engines}/model_id/precision/`，引擎目录混放 static/dynamic 两套 `.engine`+`.metadata.json`，根下 `.cache_state.json`（:69）持久化全部管线状态。`__init__`（:72-98）：cache_mode 只许 lean/full（:80-81），建 shared 两目录（:91），加载历史状态（:95）。`ModelConfig` 是 NamedTuple(model_id, precision, shape_mode)（:41-46）——**shape_mode 是清理粒度的关键维**。

**路径生成器**：`get_onnx_path`（:173-176）固定 `{model_id}.onnx`；`get_engine_path`（:178-182）拼 `{model_id}{_weightless}_{shape_mode}.engine`（weightless 变体 :181）；`get_metadata_path`（:184-187）。侧车全家福 `_get_engine_cache_paths`（:193-204）：normal/weightless/native(.safetensors.engine) 三类 plan，各带 `.checkpoint.json`/`.weights.json`/`.weights.bin` 三 sidecar——**native plan 名是把 .engine 后缀前的 stem 加 ".safetensors"**（:200）。

**记账双模式**：`set_pipeline_models`（:428-448）接受 ModelConfig 或 tuple（`_convert_config_input` :412-426，缺 shape_mode 补 "static"）。full 模式只把当前管线并入累积状态并落盘（:444-448）；lean 模式转 `_handle_lean_mode_cleanup`（:450-483）：先取历史全部模型集合（:455），清空状态只留当前管线（:463-464），差集 = 待清理（:470），逐个 `_cleanup_unused_model`（:472-476），最后落盘（:483）。

**条件删除**：`_cleanup_unused_model`（:509-524）两步走——引擎侧车无条件删（:515，注释明说"引擎或 manifest 缺失也要回收孤儿权重备份"）；ONNX 只在同 model+precision **没有其他活跃 shape_mode** 时才删（`_has_other_active_shape_modes` :496-507 查询当前状态）。底层删除带防护：`_safe_delete_file`（:215-232）后缀白名单 {.onnx,.engine,.json,.data,.weights.bin,…}（:222），白名单外只 warning 不删（:229-231）；`delete_cached_onnx_files` 逐文件过防护（:243-247）后 `_cleanup_empty_dirs` 回收空目录（:526-540，两级 rmdir :538-540）。

**ONNX 获取**：`acquire_onnx_file`（:375-410）本地路径优先、HF 仓兜底（:404-407）；`_copy_local_files`（:308-333）整目录全量复制（:324-327，外部 .data 文件必须跟上）；`_download_from_repository`（:335-373）snapshot_download 进临时目录（:342-350）再改名搬运（:361-368，ONNX 主文件重命名为 `{model_id}.onnx`）。已存在直接短路返回（:397-399）。

## 外部连接

被 Pipeline.__init__ 构造（`demo/utils/pipeline.py:85`）；FluxPipeline 的消费点：`_prepare_engine` 取 onnx/engine 路径并 acquire（`flux_pipeline.py:225-246`）、缓存引擎加载失败时 delete_cached_engine_files（:272）、load_engines 记账 set_pipeline_models（:468）、verbose 时 print_cache_summary（:490）。flux2 不用 PathManager（自带 `cache_dir/hf`+`torchtrt_engines` 布局，`flux2_pipeline.py:384`）。测试：`test_cache_modes.py`（lean/full 行为）、`test_cache_consistency.py`、`test_cache_safety.py`（白名单防护）、`test_onnx_acquisition.py`。

## 数据流

管线启动 → set_pipeline_models：full 模式状态只增不减；lean 模式"旧集合−新集合"立即清算。模型准备期 → check_cached_files（:206-213，onnx/engine/metadata 三存在性）→ acquire_onnx_file 补缺 → 引擎构建后由 EngineMetadata 落 sidecar。重编译触发时 → delete_cached_engine_files 连 sidecar 一起清。进程退出后 `.cache_state.json` 留在盘上，下次会话 `_load_pipeline_states`（:117-145，损坏即 warning 后从零开始 :143-145）恢复记忆。

## 设计决策

1. **累积状态而非当前快照**：full 模式记下"历史上谁用过什么"，lean 清理据此判断"这次不再用的"——两级时间视图让 lean 不误删共享模型。
2. **shape_mode 感知的 ONNX 保留**：static 与 dynamic 引擎共享同一份 ONNX，删 ONNX 前必须确认没有别的 shape_mode 还活着（:496-507）。
3. **删除白名单宁可漏删不可误删**：未知后缀一律跳过并警告（:229-231），把人工裁决留给用户。
4. **engine 侧车枚举驱动清理**：新增 sidecar 类型只改 `_get_engine_cache_paths` 一处，删留逻辑不动。
5. **下载走临时目录再改名**：snapshot_download 的缓存布局与共享目录约定解耦。

## 新人提示

调试用 `print_cache_summary`（:295-306）与 `list_cached_models`（:271-293）直接看家底。勘误与坑：`model_registry.py:281` 的 onnx_local_path 恒 None，所以 acquire 永远走 `_download_from_repository`，`_copy_local_files` 实际是预留死路；lean 模式在**第一次** set_pipeline_models 时旧状态为空、无物可清，清理效果从第二条管线开始显现；managed_weights 的 manifest 若走调度器默认命名（`managed_weights.py:695` → .bin.json）不在 :203 的 sidecar 枚举里，会成为清理死角——FluxPipeline 显式传 .weights.json（`flux_pipeline.py:369`）才对齐，扩展 sidecar 时务必两处同改。
