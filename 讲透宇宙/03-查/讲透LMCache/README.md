# 讲透 LMCache

> LMCache/LMCache：LLM 推理 KVCache 层缓存引擎（vLLM/SGLang/TensorRT-LLM/Atom 集成），A 线第二正主仓（第一为 Mooncake）。

## 知识产物状态表（2026-11-22 understand 全链开工）

| 产物 | 状态 | 说明 |
|---|---|---|
| deepwiki | ⏳ 未做 | 本轮未含 deepwiki 步（可后补） |
| understand 图谱 | 🔄 进行中 | 46 批 992 文件 @b1f50a83（2026-11-22 最新） |
| ONBOARDING | ⏳ 待图谱 | 8 节 4000-6000 字 |
| explain | ⏳ 待图谱 | 12 篇（六节+行号锚） |

## 快速导航

- 图谱：仓内 `.understand-anything/knowledge-graph.json`
- 台账：`/usr-data/data2/repos/agent-repos/deepwiki-batch/understand-lmcache.md`
- 派发模板：仓内 `.understand-anything/DISPATCH-TEMPLATE.md`

## 仓结构速览

- `lmcache/`（753 py）：v1 核心 549（distributed=l1/l2/serde/eviction、multiprocess、platform 79、gpu_connector、kv_codec、memory_orchestrator/allocators）+ cli 102 + integration 37（vllm/sglang/tensorrt_llm/atom）
- `csrc/`（91）：CUDA/MUSA/SYCL kernels + lmcache_native C++ 扩展 + storage_backends C++ 连接器（fs/redis/nixl/hf3ds）
- `rust/raw_block`（2 rs）+ `operator/`（65，K8s LMCacheCluster CRD controller）
- 构建面：setup.py + setup_extensions/（多后端 build profiles）
