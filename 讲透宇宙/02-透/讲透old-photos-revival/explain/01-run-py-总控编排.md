# explain 01：run.py —— 一键修复总控编排

## 角色定位
全仓唯一的"总导演"：79 行参数解析 + 4 段 subprocess 命令拼装，把三条子线（Global 全图修复、Face_Detection 检测对齐、Face_Enhancement 人脸增强）串成一条管道。它不含任何模型代码，只负责切目录、拼命令行、建中间目录——Dockerfile 的 `CMD ["python3", "run.py"]` 把它定为容器默认入口（Dockerfile 末行）。

## 内部结构
- `run.py:10` `run_cmd()`：`subprocess.call` 的薄封装，捕获 KeyboardInterrupt。
- `run.py:30-31` `--with_scratch/--HR` 两个开关决定走哪条命令分支；`run.py:29` `--checkpoint_name` 默认 `Setting_9_epoch_100`。
- Stage1（`run.py:45-106`）：`os.chdir("./Global")` 后，无划痕时单命令 `test.py --test_mode Full --Quality_restore`（`run.py:54-62`）；有划痕时两连发——先 `detection.py --input_size full_size` 出 mask（`run.py:73-81`），再 `test.py --Scratch_and_Quality_restore --test_mask`（`run.py:84-94`），`--HR` 以字符串后缀注入（`run.py:83-86`）。
- 无脸兜底（`run.py:98-105`）：把 stage1 结果直接拷进 `final_output`——照片里没有可检测人脸时仍交付全图修复产物。
- Stage2（`run.py:109-127`）：切到 Face_Detection，按 `opts.HR` 拼 `detect_all_dlib_HR.py --url ... --save_url ...`（`:120-123`）或标准版（`:124-127`）。
- Stage3（`run.py:129-168`）：切到 Face_Enhancement 跑 `test_face.py`。HR 档强制 `opts.checkpoint_name='FaceSR_512'`（`:139`）+`--load_size 512 --batchSize 1`；标准档 `--load_size 256 --batchSize 4`（`:154-164`）。**两档都传 `--no_parsing_map` 且 `old_face_label_folder="./"` 占位**——SPADE 生成器的语义 parsing 注入在 run.py 主线上是关闭的。
- Stage4（`run.py:171-198`）：切回 Face_Detection 跑 `align_warp_back_multiple_dlib(_HR).py --origin_url ... --replace_url ... --save_url ...`（`:188-196`）。

## 外部连接
下游 4 个子脚本；上游是用户 CLI 与 GUI/predict 两个兄弟入口（后两者逐字复刻这里的命令拼装，见 `GUI.py:64-164`、`predict.py:51-186`）。

## 数据流
目录即协议：`input_folder` → `stage_1_restore_output/restored_image`（+`masks/input`、`masks/mask`）→ `stage_2_detection_output`（对齐脸）→ `stage_3_face_output/each_img`（修复脸，`run.py:178` 消费）→ `final_output`。每阶段落盘下一阶段扫描，进程间零 API。

## 设计决策
- subprocess 而非 import：各子线有自己的 argparse/chdir/checkpoint 逻辑，进程隔离最省事，代价是每阶段付一次 Python 解释器+权重加载启动成本。
- 阶段间用文件系统解耦，任何一阶段可以单独重跑调试——研究代码的实用主义。
- HR 分档不动子脚本、只换命令参数（checkpoint 名/load_size/HR 后缀）：变体管理收敛在一个文件里。
- 命令是字符串拼接非列表，路径带空格即碎（继承自研究代码的粗糙面）。

## 新人提示
- 改管线逻辑时记住三入口复制关系：run.py / GUI.py / predict.py 要同步改；GUI 只有非 HR 线（`GUI.py` 不拼 `--HR`）。
- 中间产物都在 output_folder 下的子目录里，按图索骥最快；`with_scratch` 的 mask 在 `stage_1_restore_output/masks/`。
- GPU 参数是字符串透传（`--gpu_ids`），`-1` 表示 CPU；`run.py:36` 后的 `os.chdir` 依赖从仓根启动，工作目录错了全链路崩。
