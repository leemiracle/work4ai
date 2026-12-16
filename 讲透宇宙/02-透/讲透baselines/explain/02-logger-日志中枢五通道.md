# logger.py — 日志中枢五通道

> 仓内路径 `baselines/logger.py`（502 行）。所有行号锚经源码逐条核实。

## ① 角色定位

`logger.py` 是全仓共享的进程级日志中枢，九个算法包都往这里写指标。产品形态是"免费函数 + 隐藏单例"：调用侧只写 `logger.logkv('fps', 300)`，模块内转发到 `Logger.CURRENT` 单例；一次 `dumpkvs()` 同时扇出到五个输出通道（stdout/log/json/csv/tensorboard，见 make_output_format logger.py:174-187），并内建 MPI 多进程指标加权聚合。它不依赖仓内任何模块（仅被依赖），是仓库最底层的可复用件。

## ② 内部结构

源码用横幅注释分四区（API 区界 logger.py:189-191、Backend 区界 logger.py:285-287），外加读者层：

**写出器层（两个协议 + 五个实现）**：抽象协议 KVWriter.writekvs（logger.py:19，键值表）与 SeqWriter.writeseq（logger.py:23，文本序列）。HumanOutputFormat（logger.py:27）双协议实现：writekvs 把浮数格式化 `%-8.3g`（logger.py:41-42）、按最长键值对齐画竖线表格（logger.py:52-66）、超 30 字符截断加省略号（logger.py:71-73）；writeseq 空格拼接逐元素写出（logger.py:75-82）。JSONOutputFormat（logger.py:88）逐行 json.dumps，带 numpy 标量的 dtype 嗅探转 float（logger.py:94-95）。CSVOutputFormat（logger.py:102）最巧：出现新键时 seek(0) 读回全文件、重写表头、旧行末尾补逗号占位（logger.py:110-125），零 pandas 依赖支持 schema 演进。TensorBoardOutputFormat（logger.py:139）不走公开 API，直接 import tensorflow.python.pywrap_tensorflow 私有层构造 EventsWriter（logger.py:149-156），自维护 step 计数（logger.py:146/167）。工厂 make_output_format（logger.py:174-187）按字符串分发五种格式：stdout(177)/log(179)/json(181)/csv(183)/tensorboard(185)。

**API 层（logger.py:193-282）**：logkv/logkv_mean/logkvs/dumpkvs/getkvs（193-221）管键值指标；log/debug/info/warn/error（224-240）管文本流，级别常量 DEBUG..DISABLED 在 12-17；set_level（243）/get_dir（252）；历史别名 `record_tabular = logkv`、`dump_tabular = dumpkvs`（logger.py:259-260）——rllab 时代的 tabular 措辞；性能剖析 profile_kv 上下文管理器（logger.py:262-269）与 @profile 装饰器（logger.py:271-282），把耗时记成 `wait_<name>` 指标。

**后端层（logger.py:289-419）**：get_current（289）懒初始化默认 logger（291）；Logger 类（296）核心是 name2val/name2cnt 双 defaultdict（302-303）+ output_formats 列表；logkv_mean 用增量式 `old*cnt/(cnt+1) + val/(cnt+1)` 合并（314-317）；dumpkvs（319-335）：有 MPI comm 时惰性 import mpi_util 调 mpi_weighted_mean、以各进程样本计数为权重（323-326），非 root 进程塞 dummy 键防空 dict 警告（327-328），随后扇出所有 KVWriter 并清空缓冲（330-334）；文本 log 只过级别门（337-339）发 SeqWriter（358-361）。

**配置层（logger.py:363-419）**：get_rank_without_mpi_import（363-369）嗅探 PMI_RANK/OMPI_COMM_WORLD_RANK 环境变量而非 import mpi4py；configure（372-399）：日志目录三级默认——显式参数→OPENAI_LOGDIR 环境变量（377）→tempfile+时间戳名（379-380）；rank>0 自动加 `-rank%03i` 后缀防互踩（385-387）；默认格式 rank0='stdout,log,csv'、MPI 子进程='log'（389-393，可被 OPENAI_LOG_FORMAT(_MPI) 覆盖）；reset（405）与 scoped_configure（411-419）处理恢复与嵌套。

**读者层（logger.py:456-499）**：read_json/read_csv/read_tb 把落盘文件读回 pandas DataFrame；read_tb 手写 events 解析填 NaN 矩阵（483-499）。文件尾 _demo（423-449）可 `python baselines/logger.py` 直接跑自演示。

## ③ 外部连接

**调用方遍布全仓**：run.py:195-199 的 configure_logger 是训练前标准初始化，MPI 子进程传 format_strs=[] 静音（run.py:214）；ppo2/ppo2.py:196-199 用 logkv 记 misc/serial_timesteps、misc/nupdates、fps 等指标、ppo2.py:139 用 logger.info 打进度；deepq/deepq.py:312-314 用的还是旧名 record_tabular，deepq.py:58 用 logger.get_dir() 把 model.pkl 存进日志目录；shmem_vec_env.py:35 甚至用 scoped_configure(format_strs=[]) 抑制构造 dummy env 时的输出噪声。
**下游消费链**：common/plot_util.py:9 `from baselines.logger import read_json, read_csv`，plot_util.py:197/200 把 progress.json/csv 读回 DataFrame 供画学习曲线。**唯一仓内依赖**是 MPI 聚合路径上的 baselines.common.mpi_util（logger.py:323-324；mpi_weighted_mean 定义在 mpi_util.py:110）。

## ④ 数据流

一次 PPO2 update 的日志之旅：runner 走完 nsteps → ppo2.py:196-199 连发四个 logkv → 暂存 name2val（同键多次写 last-wins；logkv_mean 则增量平均并记 name2cnt）→ update 末尾 dumpkvs() →（MPI 场景）各进程指标带计数加权归一，仅 root 得到全局均值（logger.py:323-328）→ 各 KVWriter 并行落盘：stdout 与 log.txt 双落对齐表格、progress.json 追加一行、progress.csv 补列或追加、TB 写一个 event → 缓冲清空（333-334）等下一轮。文本流（logger.info）则即时：当场过级别门直写 SeqWriter，不参与排队。

## ⑤ 设计决策

- **隐藏单例而非传 logger 实例**：算法代码三字母前缀就能记数；若显式传 handle，九个算法包的 learn 签名全得加参数。代价是全局状态——测试与嵌套场景用 reset/scoped_configure 兜底（405/411）。
- **logkv 的 last-wins 与 logkv_mean 的 mean-wins 双语义**：一次迭代内多次采样（如每 episode 记 reward）必须用 mean 版否则只剩最后一条；name2cnt 顺手充当 MPI 加权权重（325），一份数据两用。
- **CSV 全文件重写看似笨实为稳**：仅新键出现才触发重写（112 判断），常态纯追加；不把 pandas 拉进依赖，且任何时刻文件都是合法 CSV。
- **TB 走 pywrap 私有 API**：2017 年 TF1 没有稳定的纯 Python summary writer 入口，直接用 C++ 层 EventsWriter（156）换来零 Session 依赖；代价是绑定 TF 内部结构，TF2 下即碎。
- **rank 探测用环境变量而非 import**（363-369 注释明说）：import mpi4py 会触发 MPI_Init，multiprocessing 子进程会被误认成 MPI 进程导致挂死——与 vec_env.py:207 clear_mpi_env_vars 是同一问题的两面。
- **-rank%03i 后缀**（387）+ 子进程默认只留 log 格式（393）：MPI 多进程写同目录不互踩、文件数不爆炸。

## ⑥ 新人提示

- **先跑 _demo**：`python baselines/logger.py`（423-449），十行看清 last-wins、增量平均、30 字符截断三个行为。
- **忘 dumpkvs = 全丢**：缓冲只在 dumpkvs 时落盘并被清空（333-334），没有定时器兜底。
- **读曲线的正确姿势**：progress.csv 用 read_csv（464）、TB 目录用 read_tb（468），别手解析；plot_util 的 load_results 是现成封装。
- **DISABLED=50 的用途**：set_level(DISABLED) 一键静音文本流但不关指标通道。
- **老代码翻译表**：见 record_tabular/dump_tabular 即 logkv/dumpkvs（259-260），复现 rllab 时代论文时高频出现。
- **与后世对照**：SB3 的 stable_baselines/logger.py 是本文件直系后代——同款竖线表格、同款 KVWriter/SeqWriter 协议名、configure(format_strings) 同参数，仅把 pywrap EventsWriter 换成 torch.utils.tensorboard.SummaryWriter、CSV 重写换临时文件搬运。读懂这里等于免费读懂 SB3 日志层。
