# 05 · competitive_programming 子包：把 IOI/Codeforces 变成 RL 奖励的评测机器

（锚约定：本篇文件均在 src/open_r1/utils/competitive_programming/ 下，锚省略该前缀。）

## 一、角色定位

本子包把 IOI 与 Codeforces 竞赛题变成可验证奖励，支撑 rewards.py 的 `ioi_code_reward`（src/open_r1/rewards.py:367）与 `cf_code_reward`（:420）。与 04 篇的 E2B 通用沙箱不同，这是专用评测协议：引擎是 Piston（engineer-man/piston 的 fork）跑定制 cms_ioi/codeforces 语言包，语义覆盖 subtask 聚合、部分分、批量早停；morph_client.py（742 行全仓最大）把整套协议移植到 MorphCloud 微 VM。

## 二、内部结构

`__init__.py` 桶导出九个符号（__init__.py:1-19）。评分内核 ioi_scoring.py：`TestResult`（ioi_scoring.py:10-25）记单点三要素；`SubtaskResult` 的 `status` 按 CE<RE<WA<MLE<TLE<PA<AC 优先级取最差、SKIPPED 垫底（:49-59），`score` 取各测试分数 min（:62-73）——IOI"subtask 内一个点挂全挂"。`score_subtask`（:164）把未缓存测试 `batched` 分批（:223）逐批 gather，任一 0 分立即 break（:239-241）；`run_submission` 组装 `graders/<问题id>.cpp`+input.txt+correct_output.txt（:283-293）。

ioi_utils.py：`add_includes` 补 `bits/stdc++.h`+问题头+`using namespace std;`（ioi_utils.py:7-22）；`load_ioi_tests_for_year` lru_cache 装载 open-r1/ioi-test-cases（:25-34）。cf_scoring.py：`get_generated_contest_tests` alru_cache(32) 从 `CF_TESTS_FOLDER` 读 `test_cases_{contest_id:04d}.parquet`（cf_scoring.py:58/:65/:74）；`score_submission` 合并 official 与生成测试（:106），编译失败 -0.1、无提交 -1.0 负哨兵（:111-112/:127-128），scoring_mode 三式：pass_fail 0/1、partial 通过率、weighted_sum=全过 1.0+0.1×通过率（:137-146）。

piston_client.py：`PistonClient` 多端点令牌队列负载均衡（piston_client.py:36，队列 :72/:74-76）；`send_execute` 指数退避±10% 抖动、封顶 10 秒（:137/:172-174），识别过载信号（:164-165），失败端点睡 5 秒探活后摘入不健康集（:124-135/:178-179）；PISTON_ENDPOINTS=slurm 时 squeue 找 piston-worker-<port> 拼端点（:201-224），多卡按 `[gpu_nb::world]` 分片（:26-30）。

morph_client.py：`MorphCloudExecutionClient` 移植 Piston 协议（morph_client.py:30）。快照缓存 `_get_or_create_base_snapshot`（:337-406）：Lock 防重创（:340），digest="ioi-evaluation-morph" 查（:341），首次建 2vCPU/4GB/10GB 盘装编译链（:347-352/:382）再固化（:397）。`execute` 4 次重试退避封顶 30 秒（:282/:310/:327）：astart→aupload→./compile→timeout ./run，退出码 124/137/143 判 TLE（:200-206）。

code_patcher.py：`patch_code` 按语言分流（code_patcher.py:89-96）；`fix_python3_imports` 十余条正则做 Python3 版本迁移：`collections import Mapping`→`collections.abc`（:18-20）、`import imp`→`importlib`（:22）、fractions.gcd→math.gcd 四连（:35-41）；:62-63 注入 `sys.set_int_max_str_digits(0)`——Python 3.11 大整数转字符串 4300 位上限会把竞赛大数输出判 RE。utils.py 的 `batched` 是 islice 分批生成器、早停地基（utils.py:4-11）。

## 三、外部连接

上游：ioi_code_reward 分流客户端（morph 否则 piston）并先 `add_includes`（rewards.py:380-390）；cf_code_reward 在 patch_code 开关下预修补（:439-441）。configs.py 提供 `ioi_provider` choices ["piston","morph"]、`code_eval_test_batch_size`、`code_eval_scoring_mode`（src/open_r1/configs.py:316-322/:276-285）。自托管见 slurm/piston/README.md：`launch_piston_workers.sh N` 发 N 个 piston-worker-<port> 作业（slurm/piston/README.md:7-10），curl 装 cms_ioi/codeforces 语言包（:23-29），`PISTON_ENDPOINTS=slurm` 自动发现（:35），docker 单 worker（:48-65）。

## 四、数据流

IOI 线：completions → rewards.py:388 抽 ```cpp 块加 add_includes → kwargs 还原 problems_data（:399）→ score_subtask 分批并发 → send_execute → 分数打 stdout、feedback 打 stderr → subtask.score=min → 返回奖励（:417）。CF 线：official+parquet 测试 → cf_python3/c++17 语言包（cf_scoring.py:49）→ checker 输出 "1"/"0" → 计通过数 → weighted_sum。Morph 线同协议，落微 VM 执行。

## 五、设计决策

"status 取最差 + score 取 min"忠实还原 IOI 语义，副作用是奖励天然稀疏——正是 RLVR 要的信号形状。早停把评测成本压向正确解，test_batch_size 是吞吐旋钮。令牌队列比轮询公平且自带背压，但 README.md:39 诚实提醒该限制仅本地有效，分布式无全局协调。Morph 快照把 apt 装环境的一次性成本摊销进快照。怪味：code_patcher.py:41 直接删 `from fractions import gcd` 整行，:57-60 又按关键词补 import math——两套补法并存，中置写法靠 :37-39 正则兜底。

## 六、新人提示

PISTON_ENDPOINTS 未设在 piston_client.py:19-22 直接 ValueError；CF_TESTS_FOLDER 未设在 cf_scoring.py:66-69 同样炸。自托管先读 slurm/piston/README.md 三步（发 worker→装包→设变量）；Morph 线确认 MORPH_API_KEY 后先手跑一次预热快照。code_patcher.py:99-123 有内置 tests 可直跑验证。看到 "All endpoints are unhealthy"（piston_client.py:135）先查 squeue 与网络；status 全 SKIPPED 多半是空提交（extract_code 没抽到代码）。
