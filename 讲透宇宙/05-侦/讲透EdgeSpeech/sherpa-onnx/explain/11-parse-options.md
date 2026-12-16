# 11 · 命令行与配置文件解析——parse-options.h + parse-options.cc：Kaldi 血统的 `ParseOptions`，两遍扫描 argv，配置文件只认 `--x=y`

> 基于 commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 `sherpa-onnx/csrc/parse-options.h` 259 行、`sherpa-onnx/csrc/parse-options.cc` 704 行）。

## 角色定位

`ParseOptions` 是所有 sherpa-onnx 命令行工具的统一参数底座，从 Kaldi 拷贝修改（`sherpa-onnx/csrc/parse-options.h:5`）；全仓 101 个文件 include 它（csrc 下 100，另一个是 `.github/scripts/as-cmake-sub-project/main.cc`；grep 现查）——每个 `XxxConfig::Register(ParseOptions *)` 都把选项登记到这里。主程序只三步：构造 → `po.Read(argc, argv)`（`sherpa-onnx/csrc/sherpa-onnx.cc:101`）→ `GetArg()` 取位置参数。

## 内部结构

- 构造（`sherpa-onnx/csrc/parse-options.h:20-40`）：把 stderr 设为行缓冲，并注册三个标准选项 `--config`（可重复）、`--print-args`、`--help`；第二个构造（前缀版）把注册转给另一个解析器并加 `prefix.`。
- 存储（`sherpa-onnx/csrc/parse-options.h:176-200`）：7 张 `unordered_map<string, T*>`，值是**指向用户变量的裸指针**（Register 时传入，不拥有）；`doc_map_` 存名字与帮助文案（含默认值）。不可拷贝。
- 注册链（`sherpa-onnx/csrc/parse-options.cc:80-107`）：`RegisterTmpl`（有前缀则改名转发）→ `RegisterCommon`（归一化名字、重名只告警）→ 7 个 `RegisterSpecific`（写表 + 拼帮助文案，`sherpa-onnx/csrc/parse-options.cc:117-177`）。
- `Read`（`sherpa-onnx/csrc/parse-options.cc:314-382`）、`PrintUsage`/`PrintConfig`（`sherpa-onnx/csrc/parse-options.cc:384-451`）、`ReadConfigFile`（`sherpa-onnx/csrc/parse-options.cc:453-495`）。
- 解析原语：`SplitLongArg`/`NormalizeArgName`/`Trim`（`sherpa-onnx/csrc/parse-options.cc:497-545`）、`SetOption` 与 6 个 `ToX` 转换（`sherpa-onnx/csrc/parse-options.cc:547-640`）、bash 转义三件套 `MustBeQuoted`/`QuoteAndEscape`/`Escape`（`sherpa-onnx/csrc/parse-options.cc:228-312`）。

## 外部连接

.cc 只 include 自身头 + STL，加 `file-utils.h`/`log.h`/`macros.h`/`text-utils.h`（`sherpa-onnx/csrc/parse-options.cc:22-25`）；调 `OpenInputFile`（`sherpa-onnx/csrc/file-utils.h:59`）、`ConvertStringToInteger`/`ConvertStringToReal`（`sherpa-onnx/csrc/text-utils.h:37`、`sherpa-onnx/csrc/text-utils.h:132`）。

## 数据流

1. 第一遍扫描（`sherpa-onnx/csrc/parse-options.cc:320-338`）：只认 `--config=文件`（立即 `ReadConfigFile`）与 `--help`（打印用法后 `EXIT(0)`）；因此**所有配置文件都先于任何命令行选项生效**，与出现顺序无关。
2. 第二遍（`sherpa-onnx/csrc/parse-options.cc:340-363`）：每个 `--k=v` 经 `SplitLongArg` 拆键值 → `NormalizeArgName`（`_`→`-` 且转小写，`sherpa-onnx/csrc/parse-options.cc:518-532`，所以 `--max_active_paths` ≡ `--max-active-paths`）→ `Trim` → `SetOption`；失败则打印用法 + `Invalid option xxx` 后 `EXIT(-1)`。
3. 遇到第一个不以 `--` 开头的参数即停止具名选项，剩余全部进 `positional_args_`（`sherpa-onnx/csrc/parse-options.cc:365-372`）；单独的 `--` 只是被吞掉。
4. `--print-args=true`（默认）把整条命令行经 bash 转义回显到 stderr（`sherpa-onnx/csrc/parse-options.cc:375-380`）。
5. `ReadConfigFile`：逐行剥掉 `#` 注释、`Trim`、跳过空行；每行必须以 `--` 开头（`sherpa-onnx/csrc/parse-options.cc:473-481`），然后复用同一套 `SetOption`；`bool` 由 `ToBool` 判定（`sherpa-onnx/csrc/parse-options.cc:578-595`）：小写后 `true/t/1/空串` 为真，`false/f/0` 为假，其它值退出。

## 设计决策

1. **配置先于命令行、两遍扫描**：保证命令行永远覆盖配置文件，`--config` 可重复且后者覆盖前者；代价是 `--help` 在第一遍就退出，不能用于查看"合并配置后"的结果。
2. **注册只存裸指针**：`Register("x", &config.x, doc)` 零拷贝，Read 直接写回用户结构体；代价是用户对象必须活过 `Read`，且本类不可拷贝。
3. **重名静默忽略**（`sherpa-onnx/csrc/parse-options.cc:101-103`）：同一选项注册两次只打 `Registering option twice` 日志，第二次丢弃；两个子配置不小心用同名选项时很难发现。
4. **一切错误走 `SHERPA_ONNX_EXIT(-1)`**：非法值、打不开的文件、未知选项都直接退进程，没有异常或错误码；不适合嵌到长驻服务里复用。
5. **帮助顺序不保证**：`doc_map_` 是 `unordered_map`（`sherpa-onnx/csrc/parse-options.h:199-200`），`--help` 里选项顺序是哈希序。

## 新人提示

- 配置文件里**不能嵌套包含**：`--config=b.txt` 写在 a.txt 里只是把 `config_` 这个字符串赋值（`sherpa-onnx/csrc/parse-options.h:34-36` 注册的普通 string 选项），不会去读 b.txt。
- 字符串选项必须带 `=`：`--tokens x.txt` 报 `Invalid option --tokens (option format is --x=y)` 并退出（`sherpa-onnx/csrc/parse-options.cc:566-570`）；空串写 `--tokens=`。
- bool 写 `--debug`、`--debug=true`、`--debug=True` 都行；`--debug=` 在 `sherpa-onnx/csrc/parse-options.cc:550-553` 报 `Invalid option`，`yes/no` 在 `sherpa-onnx/csrc/parse-options.cc:578-595` 退出。
- `PrintConfig` 与 `ReadConfigFromFile`/`ReadConfigsFromFile` 在仓内零调用（grep 现查）。
- `#` 之后的内容在配置文件里一律当注释（`sherpa-onnx/csrc/parse-options.cc:465-468`），路径里不能含 `#`。

## 附：勘误与未核实项

1. 任务书线索称配置文件写法是 `xxx=`：源码要求 `--xxx=y`，否则报 `should be of the form --x=y`（`sherpa-onnx/csrc/parse-options.cc:473-481`）。
2. 任务书线索"`--config` 文件的包含关系"与图谱"级联读取"：源码无嵌套包含，只有命令行上的重复 `--config`。
3. 图谱对这两个文件的 imports 边 105 条、calls 边仅 6 条：源码全仓 101 个文件 include（csrc 下 100），`Register` 调用方远不止 2 个。
4. 未核实：无。
