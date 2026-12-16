# 讲透 rdmapp

[liuhaohua/rdmapp](https://github.com/liuhaohua/rdmapp) @def70e7 · RDMA++（现代 C++20 协程封装 IB 队列对：把 verbs 回调式 API 变成 co_await 直线代码，Apache 2.0）

| 产物 | 状态 | 明细 |
|---|---|---|
| deepwiki | ✅ | NOT_INDEXED → repo-docs 兜底非空 |
| understand 图谱 | ✅ | 176n/387e/14 层/16 步 tour · validator 0 issues · fingerprints 48 files@def70e74（merge 零 drop 最干净一轮） |
| onboarding | ✅ | 5971 字 8 节 · 70 锚内容抽验 10/10 中（6 轮压缩 10126→5971） |
| explain | ✅ | 12 篇 60,194 字符 · 533 锚（组1 320+组2 213）全 PASS |

## 源码级勘误精选

- **eager 协程**：task.h:25 `initial_suspend` 返回 `suspend_never`——task 一创建就跑，co_await 只是等完成（协程帧五类是 tree-sitter 盲区手补）
- **wr_id 塞回调指针 hack**：qp.cc:303 `send_wr.wr_id = reinterpret_cast<uint64_t>(callback)`——完成路径直接解回回调；PSN 从 1 起（qp.cc:35）
- **cq_poller 纯忙轮询无休眠**（cq_poller.cc:29-46）——CPU 换延迟的设计取舍；cq 构造 cq_context=this 预留（cq.cc:20）
- **acceptor accept() 实为 examples/acceptor.cc:51-61**（组1 修正 onboard 的 47-58）：先 recv_qp 再用远端四元组构造 qp（构造内自动 rtr+rts）
- **图谱 srq"EBUSY 重试"与源码不符**（组2 甄别）：`~srq`（srq.cc:29-40）与 `~pd`/`~cq` 实际无重试逻辑
- **scanner 引号 #include "..." 系统性漏抓 25 条**（按 CMake -I examples/include 逐条磁盘验证补齐）；Doxyfile 模板占比实测 87.4%（2658 行仅 335 行生效，批分析 96% 为粗估）
- noncopyable 继承者实际九个且 srq/channel 不在内（组2 纠图谱）；serdes 实为 5 模板+6 helper（任务书"六 enable_if"修正）；wc 状态 24 种非 25
- 构建兼容矩阵：gcc<11 需 -fcoroutines 与 CI build.yml 强制 gcc-10 互为印证；device.cc:85 gid_index 硬编码
