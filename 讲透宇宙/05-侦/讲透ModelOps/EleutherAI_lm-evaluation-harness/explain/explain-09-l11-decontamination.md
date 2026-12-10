# explain-09 · 去污染流水线（图谱层 11，12 文件）

## 角色定位

这一层解决「评测集混进训练集」的作弊检测：GPT-3 论文式的 13-gram 重叠法在仓内有两套实现——`lm_eval/decontamination/` 三文件的运行时查询侧（评测时对测试文档算 n-gram、与预生成的训练集 n-gram 库比对），和 `scripts/clean_training_data/` 九文件的离线制备侧（把 The Pile 切成 13-gram、分桶排序、压缩成比对用的档案库）。两套共用根目录的 `pile_statistics.json`（层 1，`pile_statistics.json:3` 的 210,607,728 文档计数与 `pile_statistics.json:5` 的字节偏移表）。这是全仓「研究基建」最重的部分，与评测主循环完全解耦——不开启去污染参数时零开销。

## 内部结构

- **`lm_eval/decontamination/janitor.py`（329 行）**：n-gram 工具箱。`form_ngrams`（`lm_eval/decontamination/janitor.py:25`）从序列产 n 元组；`word_ngrams`（`lm_eval/decontamination/janitor.py:42`）对字符串分词后套用；带位置变体 `split_indices`（`lm_eval/decontamination/janitor.py:74`）与 `word_ngrams_indices`（`lm_eval/decontamination/janitor.py:81`）输出「n-gram→在原文的字符区间」——命中后能定位到具体哪句话撞了训练集。`Janitor` 类（`lm_eval/decontamination/janitor.py:109`）把清洗（去标点、小写、数字归一）与 n-gram 化打包成可配置流水线。
- **`lm_eval/decontamination/decontaminate.py`（166 行）**：查询入口。`get_train_overlap`（`lm_eval/decontamination/decontaminate.py:37`）收「按任务分组的测试文档＋ngram 库路径＋limit」，返回每任务的重叠统计；`get_train_overlap_stub`（`lm_eval/decontamination/decontaminate.py:14`）是空壳回退——库不可用时保底不炸。
- **`lm_eval/decontamination/archiver.py`（174 行）**：专用序列化格式。四个类两两成对：`Archive`/`Reader`（`lm_eval/decontamination/archiver.py:23`/`lm_eval/decontamination/archiver.py:50`）存取通用对象流；`TextArchive`/`TextReader`（`lm_eval/decontamination/archiver.py:84`/`lm_eval/decontamination/archiver.py:104`）针对海量短文本行（n-gram 桶的形态）；`ZStdTextReader`（`lm_eval/decontamination/archiver.py:164`）读 zstd 压缩档；`json_serial`（`lm_eval/decontamination/archiver.py:14`）兜非标准类型。不走 SQLite/pickle 而自造追加式二进制档，是为几十亿 n-gram 的流式扫描。
- **离线侧九文件**：`generate_13_grams.py`（215 行）是头道工序——`yield_pile`（`scripts/clean_training_data/generate_13_grams.py:51`）按 `pile_statistics.json` 的偏移量流式读 Pile 分片，`do_ngrams_in_buckets`（`scripts/clean_training_data/generate_13_grams.py:121`）把 13-gram 哈希进 `Buckets`（`scripts/clean_training_data/generate_13_grams.py:86`）桶文件；它直接 import 运行时侧的 `Reader`/`TextArchive`（`scripts/clean_training_data/generate_13_grams.py:37`）与 `Janitor`/`word_ngrams`（`scripts/clean_training_data/generate_13_grams.py:38`）——两侧共用同一套定义，杜绝口径漂移。`sort_13_gram_buckets.py`（62 行，主函数 `scripts/clean_training_data/sort_13_gram_buckets.py:33`）桶内排序；`process_sorted_buckets.py`（129 行，`process_bucket` 在 `scripts/clean_training_data/process_sorted_buckets.py:35`、总装在 `scripts/clean_training_data/process_sorted_buckets.py:97`）合并去重；`compress_and_package.py`（73 行，`process_task` 在 `scripts/clean_training_data/compress_and_package.py:16`）zstd 压缩打包；`investigate_pile.py`（95 行，`get_stats` 在 `scripts/clean_training_data/investigate_pile.py:43`）做档案库统计巡检。`janitor_util.cpp` 是 n-gram 切分的 C++ 加速件，`__init__.py`/`README.md` 为空占位与说明。

## 外部连接

- **运行时触发**：评测侧带 ngram 库路径时，`simple_evaluate`（`lm_eval/evaluator.py:55`）调 `get_train_overlap`（`lm_eval/decontamination/decontaminate.py:37`），结果作为 `word_perplexity` 之外的污染率指标并入结果 dict。
- **过滤器侧的空接口**：层 8 注册的 `decontaminate` 过滤器是存根（`lm_eval/filters/decontamination.py:21` 空实现）——真正的去污染不走过滤器管道，别被同名误导。
- **根数据依赖**：`pile_statistics.json:5` 的偏移表被 `generate_13_grams.py`（`scripts/clean_training_data/generate_13_grams.py:122`）与 `investigate_pile.py:80` 双点消费；文档数（`pile_statistics.json:3`）用于进度条与分片校验。
- **历史锚点**：这套 13-gram 流程继承自 GPT-3 论文的去污染方法，本仓把它保留为可复现基建而非默认路径——与层 4 `Instance`（`lm_eval/api/instance.py:11`）的请求流零耦合。

## 数据流

离线制备（一次性、跑在下载好的 Pile 上）：Pile 原文 → `yield_pile` 流式切文档（偏移来自 `pile_statistics.json:5`）→ `Janitor` 清洗＋`word_ngrams` 切 13-gram → 哈希分桶写 `TextArchive`（`lm_eval/decontamination/archiver.py:84`）→ 桶内排序（`scripts/clean_training_data/sort_13_gram_buckets.py:33`）→ 合并去重（`scripts/clean_training_data/process_sorted_buckets.py:97`）→ zstd 档案（`scripts/clean_training_data/compress_and_package.py:31`）。运行时查询（每次评测）：测试文档 → `word_ngrams_indices`（`lm_eval/decontamination/janitor.py:81`）产带位置的 13-gram → `ZStdTextReader`（`lm_eval/decontamination/archiver.py:164`）流式扫训练库 → 命中的文档按任务聚合 → 污染率进 results JSON。两侧的 n-gram 定义、大小写、标点处理完全同源（`lm_eval/decontamination/janitor.py:109` 的 `Janitor`），否则比对无意义。

## 设计决策

- **运行时/离线分离**：几十亿 n-gram 的库不可能在线建，制备脚本与查询 API 分居 `scripts/` 与 `lm_eval/`，但共享 janitor/archiver 两件底层——「同一算法、两种部署形态」。
- **自造 Archive 格式而非通用库**：扫描负载是「顺序读海量定长短行」，追加式文本档＋zstd（`lm_eval/decontamination/archiver.py:164`）比通用数据库少两个数量级的索引开销。
- **带位置索引的 n-gram**（`lm_eval/decontamination/janitor.py:74`）：重叠报告能指到原句——审计价值远高于只给比例，这是论文级去污染报告的刚需。
- **stub 保底**（`lm_eval/decontamination/decontaminate.py:14`）：库路径无效时静默降级而非崩评测——去污染是可选增强，不该阻断主流程。
- **`process_sorted_buckets.py:28` 有一条死 import**（清理残留）——读离线脚本时别按 import 推功能，以函数体为准。

## 新人提示

想给自己的训练集建库，照 `scripts/clean_training_data/README.md` 的顺序跑四步（generate→sort→process→compress）；`generate_13_grams.py` 的检查点机制让它可断点续跑（`scripts/clean_training_data/generate_13_grams.py:51` 的 checkpoint 参数）。评测时只要重叠比例不要逐句报告，可把 limit 调小（`lm_eval/decontamination/decontaminate.py:37` 的第三参）。排查「明明有泄漏却报零」先核对两侧 n 大小写口径——`Janitor`（`lm_eval/decontamination/janitor.py:109`）的清洗配置任何一侧改动都会让比对静默失配。zstd 档的读取依赖机器上的 `zstd` 命令行工具（`ZStdTextReader` 先 `os.system("zstd -d …")` 壳解压再 mmap 读，`lm_eval/decontamination/archiver.py:171`），换机器前先确认装了它。最后记住：这套代码绑定 The Pile 的统计文件（`pile_statistics.json:3`），换训练语料必须重新生成统计与库，直接换数据路径只会得到全零的假干净结果。
