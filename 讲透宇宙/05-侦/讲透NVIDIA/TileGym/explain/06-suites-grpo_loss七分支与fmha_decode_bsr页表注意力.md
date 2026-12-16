# 06 suites：grpo_loss 七 loss_type 与 fmha_decode_bsr 页表注意力

## 角色定位

src/tilegym/suites/ 把三个生态成熟内核库（flashinfer/liger/unsloth）纳入 TileGym 的同一分派/评测框架——suites/__init__.py:28-40 的 list_available() 用 try-import 探测三者。这不是简单 re-export：每个套件的经典 kernel 都用 cuTile 重写并 @register_impl 注册（命名带套件前缀防撞，如 "liger.grpo_loss"、"flashinfer.attention.decode_attention_kv_paged"），从而进同一套 test_op+test_perf+基准回归体系。两件镇仓文件各代表一个技术深水区：liger/cutile/grpo_loss.py（1277 行）=GRPO 系 RL 损失上 GPU；flashinfer/cutile/fmha_decode_bsr.py（1853 行）=分页 KV 解码注意力。

## 内部结构（带行号）

**grpo_loss.py（1277 行）**。入口 `@register_impl("liger.grpo_loss", backend="cutile")`（grpo_loss.py:1228-1229）的 grpo_loss() 编排 fwd/bwd 两阶段。七种 loss_type 的收敛点在 `_str_to_loss_type` 映射（grpo_loss.py:43-51）：**grpo/dapo/bnpo/dr_grpo 四个字符串名都映射 _LOSS_TYPE_GRPO，cispo/sapo/vespo 各占一码**——即七个外部名收敛为四个 kernel 内编译期分支（ct.Constant[int] loss_type，grpo_loss.py:77）；GRPO 家族内部的 dapo（normalizer 换 global token 数，grpo_loss.py:776 的 _compute_dapo_normalizer）/bnpo/dr_grpo 差异在 host 侧归一化与参数，kernel 分支共用 PPO 裁剪。前向 kernel `_grpo_loss_fwd_ct`（grpo_loss.py:55-207）：算 importance ratio coef_1=exp(logp-old_logp)，然后按 loss_type 分支——loss_type==0 GRPO 标准 PPO 裁剪（grpo_loss.py:144）、==1 CISPO（grpo_loss.py:158）、==2 SAPO（grpo_loss.py:162，温度按 advantage 正负取 sapo_temp_pos/neg，sigmoid 门控系数 sig*4/temp）、==3 VESPO（grpo_loss.py:177，per-sequence gamma 权重 detach 处理）。反向 `_grpo_loss_bwd_ct`（grpo_loss.py:209-347）对称四分支（GRPO grpo_loss.py:274/CISPO grpo_loss.py:289/SAPO grpo_loss.py:292 微分/VESPO grpo_loss.py:301）。编译期 occupancy 特化 `_bwd_occ_small/_bwd_occ_large = ByTarget(sm_100=4/12)`（grpo_loss.py:349）。host 侧另有序列感知变体 `_grpo_loss_fwd/bwd_seq_ct`（grpo_loss.py:574/672）与包装（grpo_loss.py:814/900）、dapo normalizer（grpo_loss.py:776）、_reduce_loss（grpo_loss.py:798，按 loss_type 选 token/序列级归约）。

**fmha_decode_bsr.py（1853 行）**。两对注册入口：`decode_attention_kv_paged`（fmha_decode_bsr.py:1336-1337，GQA 管线）与 `decode_mla_kv_paged`（:1581-1582，MLA 管线）。页表访问核心 `_load_page`（:250-408）：从 block_tables 按页偏移 gather 页 id（:296 单页 .item()、:310/:320/…多页批量变体 1/2/4 页），padding_value=0 兜底越界；MLA 版 `_load_page_mla`（fmha_decode_bsr.py:712）+wrapper（fmha_decode_bsr.py:847）。decode kernel 两条：`_decode_attention_kv_paged_kernel`（fmha_decode_bsr.py:448，GQA）与 `_decode_mla_kv_paged_kernel`（fmha_decode_bsr.py:883，MLA）。split-KV 归并 `_splitk_reduce_kernel`（:83，LSE=log-sum-exp 加权合并各 KV 切分中结果）+head-tile 变体 `_splitk_reduce_kernel_htile`（fmha_decode_bsr.py:131，一 CTA 合 BLOCK_H 头，capability≥9 启用，fmha_decode_bsr.py:210）；`_splitk_reduce_with_seq_len`（fmha_decode_bsr.py:185）按实际序列长 padding 处理。调参：`_get_gqa_decode_autotune_configs`（fmha_decode_bsr.py:1193，按 query_group_size 收缩）与 `_mla_decode_autotune_configs`（fmha_decode_bsr.py:1450，按 trans_qk 开关）；模块级 tune cache 注释（fmha_decode_bsr.py:19）记录分页管线调参的坑。**capability 渐进探测**是本文件的设计签名：`_supports_trans_qk`（:53-59，H100 与数据中心 Blackwell 开、A100 无收益、sm120/121 无宽 MMA 反回退）与 `_supports_gather_page_load`（:62-79，gather-TMA 在 sm100 实测快 10-74%、在 sm120/121 慢 29-83% 且随 NUM_PAGES 恶化，故 `_SM120_LIKE=[(12,0),(12,1)]`（fmha_decode_bsr.py:48）显式排除）——消费级与数据中心 Blackwell 同代不同命，靠运行时 capability 分叉。配套：`_mla_dummy_lse`（fmha_decode_bsr.py:25）、mla 页表加载 wrapper（fmha_decode_bsr.py:410）。

同套件其余：liger/ops.py（824 行）25 个 @dispatch 算子（cross_entropy/fused_linear_ce/jsd/sparsemax/tiled_mlp…）+liger/cutile/ 26 个实现模块；flashinfer 另有 fmha_prefill_bsr/gemm/量化线；unsloth 12 件（ops.py 390 行 15 算子：swiglu/geglu 四式/fp8 三件套/rope 双式等）。

## 外部连接

上游：ops.py 不直接暴露 suites 算子——它们经 `from tilegym.suites import liger` 类命名空间访问（suites/__init__.py:14-17 docstring 示例）。下游测试：tests/suites/liger/ 26 件含 test_grpo_loss.py（完整 GRPO 参考实现：importance 裁剪+KL 惩罚）；tests/suites/flashinfer/ 8 件分页注意力四测试类按 block_tables gather 手写参考、test_utils/bsr_attention_sample.py 提供 cudnn 对照样本。CI 基准（tests/benchmark/suites/ 8 件）消费性能数据。外部语义参照：liger-kernel 原版（GRPO 系损失的 PyTorch/Triton 实现）与 flashinfer 原版（分页注意力 API 签名）——本套件保持 API 兼容使上游用户零成本切换。

## 数据流

grpo 一次训练步：logps/old_logps/ref_logps/advantages/completion_mask 入 →fwd kernel 算 per-token loss（按 loss_type 分支）→可选 KL 惩罚→_reduce_loss 归约（token 级或序列级）→bwd kernel 反传 dlogp 系梯度出。paged decode 一次调用：q+kcache/vcache+block_tables+页大小入 →按 seq_len 算 KV 切分数→decode kernel 按页 gather 加载 K/V 分块算部分注意力+LSE→split-KV 归并（LSE 加权）→输出 (B,H,D)。两条管线都走模块级 tune cache：首调 autotune、后续直命中。

## 设计决策

①**一名多义的编译期收敛**：七 loss_type 字符串→四 kernel 分支——外部 API 保丰富（生态兼容），kernel 保少（编译次数、调参空间可控），家族内差异下沉到 host 参数。②**实测数据写进注释当分叉依据**：sm120 的 29-83% 回退不是理论推断而是 benchmark 记录（:44-80），capability 门控因此可信且可追溯——改动这些门控必须重测注释里的数字。③**页表 gather 的批量变体族**（1/2/4 页）按 NUM_PAGES 静态选择，用编译膨胀换运行时分支消除。④**套件前缀命名空间**：liger./flashinfer. 前缀让多套件共存于一个 _REGISTRY 而不撞名，代价是调用路径长——换来「任一套件可整体下线不影响他人」。

## 新人提示

读 grpo_loss 先掌握四个分支的数学（GRPO 裁剪/CISPO/SAPO 温度/VESPO gamma），对照 tests/suites/liger/test_grpo_loss.py 的参考实现逐分支验证；调 loss_type 时注意 host 侧 dapo/bnpo 的归一化差异不在 kernel 里。读 fmha_decode_bsr 从 `_load_page` 的三种批量变体入手，再追 split-KV 归并的 LSE 数学；换硬件（尤其消费级 Blackwell RTX 50 系=sm120）先看 `_SM120_LIKE` 排除表——在那类卡上部分优化路径刻意关闭，不是 bug。跑 suites 前先 `from tilegym.suites import list_available` 确认套件加载成功；test_op 与 test_perf 分档跑（quick/full）见 tests/config.py。
