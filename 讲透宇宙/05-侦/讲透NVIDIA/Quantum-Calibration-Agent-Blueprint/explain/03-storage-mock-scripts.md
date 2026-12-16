# 03 · storage 双引擎 + mock 实验库：数据面与物理参数种子

## 角色定位

core/storage.py（628 行）是 QCAB 的数据面：SQLite 做索引、HDF5 做正文的双层存储，让"列出最近 N 条实验"免开大文件、"读全量数组"一次到位。scripts/ 是五个 mock 量子实验 + 一个参数工厂，既是 discovery 的天然靶标，也是工作流测试与前端演示的数据源——它们模拟真实校准实验的墙钟耗时与日志节奏，让整条 agent 链路可以在没有量子硬件的机器上完整演练。

## 内部结构

**storage 六类操作**：
- 写：`save_experiment`（storage.py:64）解析 ISO 时间戳（storage.py:72，"Z"→"+00:00" 兼容），按 `experiments/YYYY/MM/DD/HHMMSS_type.h5` 建目录（storage.py:75-86）；HDF5 根 attrs 存 id/type/timestamp/status/target/params/results/notes 八元数据（storage.py:91-98，params/results 走 json.dumps），`arrays` group 每数组一 dataset（storage.py:101-104），`plots` group 把 str/dict/bytes 三形态统一转 uint8 字节流并挂 format 属性（storage.py:115-127）。随后 `_init_db` 建表（storage.py:41-55，experiments 表九列+type/timestamp 双索引 storage.py:57-58）并 INSERT OR REPLACE（storage.py:135-152）。
- 读：`load_experiment`（storage.py:158）先查 SQLite 拿 file_path（storage.py:174），缺行或文件丢失都返回 None（storage.py:178-183）；HDF5 读回时 arrays 用 `[:].tolist()`（storage.py:201），plotly 格式 json.loads 还原、base64 保持字符串（storage.py:212-216）。
- 查：`search_experiments`（storage.py:235）动态拼 WHERE（storage.py:259-274），type/target 过滤+timestamp 倒序+LIMIT。
- 修：`reindex`（storage.py:300）清表后 rglob 全部 .5 重建（storage.py:321），坏文件跳过不中断（storage.py:357-359）；`delete_experiment`（storage.py:362）删文件+删行。
- 数组细读：`list_arrays` 报 shape/dtype（storage.py:424-431）、`get_array` 支持切片（storage.py:480-483）、`get_array_stats`（storage.py:488）算 min/max/mean/std——空数组返回 count:0 的 None 统计而非抛错（storage.py:528-535，注释明言 reductions 对零长输入会 raise）。
- 绘图：`list_plots`/`get_plot`（storage.py:546/584）对称读回。

**mock 实验库**：五实验 resonator_spectroscopy/qubit_spectroscopy/rabi_oscillation/t1_measurement/ramsey_measurement。以 rabi_oscillation.py 为例：签名全带 `Annotated` 范围（rabi_oscillation.py:31-36），进度 `_log` 打到 stderr（rabi_oscillation.py:28，保持 stdout 纯 JSON 供 runner 解析）；执行时间按参数估算模拟真实感（rabi_oscillation.py:69-73），分阶段 `time.sleep` + 时间戳日志（resonator_spectroscopy.py:95-96）。

**参数工厂**：scripts/qubit_params.py:22 `_get_qubit_params(qubit)` 从 ID 串提数字（qubit_params.py:32 正则 `r'\d+'`），`np.random.default_rng(seed=qubit_num)` 建可复现 RNG（qubit_params.py:36），产 qubit_freq/resonator_freq/pi_amp/t1/t2_star/q_factor 六物理参数（qubit_params.py:39-46）——Q0 与 Q12 各自参数稳定但互不相同。

## 外部连接

上游：runner 归一化后的 result dict → lab_tool 的 run 动作（lab_tool.py:224-240）调 storage.save_experiment 落盘；server 的 /history/* 端点（server.py:975-1070）直接透传 storage 查询；cli.py:1080-1217 history 子命令与 server 同源。下游：Experiments 视图按日期分组消费 search_experiments；VLM 线 vlm_tool.py:98 `storage.list_plots` 取绘图交 providers 分析；前端 ExperimentEmbed 拉 /api/history 间接读到这里。qubit_params 被五实验相对导入（rabi_oscillation.py:26 `from .qubit_params import get_qubit_params`），这正是 runner 往子进程 sys.path 插 scripts 父目录的原因（runner.py:173-178）。

## 数据流

实验 stdout JSON → runner 归一 → ExperimentResult（models.py:88）→ HDF5 正文 + SQLite 索引行 → 查询侧 list/search 走 SQLite、详情/数组/绘图走 HDF5。设计上 SQLite 行冗余存了 params/results JSON（storage.py:147-148），让列表页完全不碰 HDF5。

## 设计决策

1. **索引/正文分离**：列表高频、详情低频；SQLite 免开文件的索引换列表性能，HDF5 的分层数组承载大体积正文。日期分目录（storage.py:75-81）让文件系统本身可读、可归档、可 rm。
2. **种子 RNG 造"设备个性"**：每个量子比特用 ID 播种的 default_rng（qubit_params.py:36）生成确定性参数——重启、跨机器、重跑结果一致，这是演示与测试可复现的基石；比全局 random.seed 的隔离性好（多实验并发不互相污染流）。
3. **双重防发现**：参数工厂绝不能被 discovery 当成实验——函数名 `_get_qubit_params` 下划线（discovery.py:92 跳过）+ `get_qubit_params = _get_qubit_params` 是 Assign 非 FunctionDef（qubit_params.py:49-50 注释自述），两道闸冗余。
4. **坏数据宽容**：reindex 跳过坏文件（storage.py:357-359）、stats 对空数组给零统计（storage.py:528-535）——存储层不让单条脏数据炸掉全局查询。
5. **mock 的诚实性**：sleep 与日志节奏模拟真实实验时长，让 runner 的超时/流式日志路径（runner.py:240-279）在测试中被真实锻炼，而非只有瞬时返回的假对象。

## 新人提示

先跑 `qca experiments run rabi_oscillation`（cli.py:971）再 `qca history list`（cli.py:1080），对照 `data/experiments/` 下新生成的 .h5 与 index.db 行，storage 的双层结构一目了然；h5dump 或 python h5py 打开看 attrs/arrays/plots 三段。想加第六个实验：抄 rabi 的骨架（Annotated 范围+stderr 日志+dict 返回），需要个性化参数就从 `get_qubit_params(qubit)` 取。排查"历史里看不到实验"先查 file_path 列是否还指向存在的文件（storage.py:182 文件丢失静默返回 None 是常见迷惑点），再考虑 reindex 重建。
