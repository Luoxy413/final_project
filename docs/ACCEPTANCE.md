# 验收记录

| 场景 | 预期 | 实际 | 命令及证据路径 | 提交编号 |
|---|---|---|---|---|
| 教师基准演示 | 正常运行两个节点、八个请求的基准场景，输出任务派发过程及性能指标 | random、round_robin 和 least_load 的按时完成率均为87.5%，单位成功成本分别为4.86、4.29和5.43 | `py -3.12 demo.py --baseline --trace`，初始终端输出 | 7bb6e88 |
| 初始公开测试 | 交换机尚未实现，公开测试通过数为0 | 通过0/30，基础功能得分0.00/50，各测试均在首次注册事件处返回 None | `py -3.12 run_public_tests.py`，初始终端输出 | 7bb6e88 |
| 自拟测试一：满载排队与资源释放（实现前） | 节点达到并发上限后任务进入等待队列，释放资源后按入队顺序重新调度 | FAIL。首次派发任务 T1 时预期返回 start 动作，实际返回 None，尚未执行后续排队断言 | `py -3.12 -m unittest discover -s student_tests -p test_switch.py -v`，student_tests/evidence/before.txt | 98d0dba |
| 自拟测试二：截止时间与完成时刻相同（实现前） | 到期事件优先于完成事件处理，超时后释放资源并调度等待任务 | FAIL。首次派发任务 T1 时预期返回 start 动作，实际返回 None，尚未执行后续超时断言 | `py -3.12 -m unittest discover -s student_tests -p test_switch.py -v`，student_tests/evidence/before.txt | 98d0dba |
| 自拟测试三：故障改路与旧回执（实现前） | 节点下线后重新派发任务，忽略旧回执及重复回执，保证结果只交付一次 | FAIL。首次派发任务 T1 时预期返回 start 动作，实际返回 None，尚未执行后续故障改路断言 | `py -3.12 -m unittest discover -s student_tests -p test_switch.py -v`，student_tests/evidence/before.txt | 98d0dba |
| 第一阶段公开测试 | 实现节点注册、服务发现、任务派发、资源管理及基本故障处理功能 | 通过26/30项，基础功能得分43.33/50，未通过第15、16、25、26项 | `py -3.12 run_public_tests.py`，student_tests/evidence/stage1_public.txt | cb5297c |
| 第一阶段专项验收 | 注册 A 和 B，查询 math 服务，指定 B 执行 T1，验证结果唯一交付及资源释放 | 全部通过。查询结果按 ID 升序排列，任务正确派发至 B，首次回执成功交付，重复回执返回空列表，最终 active 为空 | `py -3.12 -m student_tests.check_stage1`，student_tests/evidence/stage1.txt | cb5297c |
| 自拟测试一：满载排队与资源释放（第一阶段） | 节点满载后任务进入等待队列，释放资源后按照入队顺序调度 | PASS。节点 A 同时执行两个任务，后续任务正确排队，资源释放后依次完成重新调度 | `py -3.12 -m unittest discover -s student_tests -p test_switch.py -v`，student_tests/evidence/stage1_tests.txt | cb5297c |
| 自拟测试二：截止时间与完成时刻相同（第一阶段） | 到期事件优先处理，超时后释放资源并调度等待任务 | FAIL。任务 T1 到期时预期返回 expire 和 start 动作，实际返回空列表，尚未实现超时处理功能 | `py -3.12 -m unittest discover -s student_tests -p test_switch.py -v`，student_tests/evidence/stage1_tests.txt | cb5297c |
| 自拟测试三：故障改路与旧回执（第一阶段） | 节点下线后重新派发任务，忽略旧回执及重复回执 | PASS。节点 A 下线后任务成功改派至 B，旧回执被忽略，有效回执只交付一次，重复回执未影响后续任务 | `py -3.12 -m unittest discover -s student_tests -p test_switch.py -v`，student_tests/evidence/stage1_tests.txt | cb5297c |
| 第二阶段公开测试（超时与取消） | 超时或取消先产生终态动作，再派发等待任务 | 第25、26项通过，共28/30，基础功能46.67/50。第15项最小负载、第16项轮询仍未通过。 | `py -3.12 -X utf8 run_public_tests.py`，student_tests/evidence/stage2_public.txt | 5cd756b |
| 自拟测试二及全组复测 | T1 在截止时刻到期，T2 接替执行，T1 的旧回执不能影响 T2 | 三项均通过。第6秒依次返回 expire T1 和 start T2 A，随后收到 T1 的回执时返回空列表。 | `py -3.12 -X utf8 -m unittest discover -s student_tests -p test_switch.py -v`，student_tests/evidence/after.txt | 5cd756b |
| 第一阶段专项回归 | 注册、发现、指定节点派发、唯一交付、资源释放及快照仍应通过 | 六项均通过。首次回执交付一次，重复回执无动作，最终 active 为空。 | `py -3.12 -X utf8 -m student_tests.check_stage1`，student_tests/evidence/stage2_regression.txt | 5cd756b |
| 接入五种策略后复测 | 修复最小负载和轮询，保留原有协议行为 | 公开测试30/30，基础功能50.00/50 | `py -3.12 -X utf8 run_public_tests.py`，student_tests/evidence/stage3_public.txt | ef9e435 |
| 自拟测试复测 | 排队、到期和旧回执场景均通过 | 3/3 通过 | `py -3.12 -X utf8 -m unittest discover -s student_tests -p test_switch.py -v`，student_tests/evidence/stage3_tests.txt | ef9e435 |
| 基本接续回归 | 首次交付有效，重复回执无动作，释放后 active 为空 | 6 项通过 | `py -3.12 -X utf8 -m student_tests.check_stage1`，student_tests/evidence/stage3_regression.txt | ef9e435 |
| 小规模仿真 | 查看事件与动作，比较四种策略 | 各策略均按时完成20个任务，custom 单位成功成本4.55 | `py -3.12 -X utf8 demo.py --group 1 --size 20 --seed 42 --trace`，results/group1_20_seed42.txt | ef9e435 |
| 混合业务仿真 | 用相同的600个请求比较四种策略 | custom 按时完成594个任务，按时完成率99.00% | `py -3.12 -X utf8 demo.py --group 8 --size 600 --seed 42`，results/group8_600_seed42.txt | ef9e435 |

## 自拟测试失败原因分析

在交换机核心功能实现之前，使用 unittest 框架运行三个自拟测试，共执行3项测试，失败3项。

检查初始 student.py 文件发现，Switch 类中的 step() 和 snapshot() 方法均直接返回 None，尚未实现节点注册、任务派发及状态维护等功能。

三个自拟测试均在首次任务派发动作的断言处失败，预期结果为 [['start', 'T1', 'A']]，实际结果为 None。

原始失败记录保存在 student_tests/evidence/before.txt 中。

## 第一阶段验收结果分析

完成交换机基本功能后，重新运行公开测试及自拟测试。公开测试通过数由0/30提高至26/30，基础功能得分由0分提高至43.33分。三个自拟测试中已有两个由失败变为通过。

### 1. 满载排队与资源释放

实现前，交换机无法正常派发任务，首次任务请求返回 None。

实现后，通过维护等待队列及统计节点已用并发容量，实现节点满载时的任务排队。当执行中的任务完成后，交换机释放对应资源，并按照等待任务的入队顺序重新调度。该测试由 FAIL 变为 PASS。

### 2. 故障改路与旧回执

实现前，交换机无法建立任务与执行节点之间的关联。

实现后，通过活动任务表记录任务与当前执行节点之间的对应关系。节点下线时，将受影响的任务重新加入等待队列并尝试改派。收到完成回执时，检查回执来源是否与当前执行节点一致，从而避免旧回执及重复回执造成错误交付或资源释放。该测试由 FAIL 变为 PASS。

### 3. 截止时间与完成时刻相同

第一阶段尚未实现超时处理功能。任务达到截止时间时，交换机未返回 expire 动作，也未释放资源并调度等待任务。该测试仍为 FAIL，后续需要完善到期检查及事件处理顺序。

### 4. 第一阶段状态快照

| 状态字段 | 任务完成前 | 任务完成后 |
|---|---|---|
| online | ['A', 'B'] | ['A', 'B'] |
| waiting | [] | [] |
| active | {'T1': 'B'} | {} |

两次状态快照表明，任务 T1 正确派发至指定节点 B，任务完成后对应的执行关联被清除，节点保持在线状态。重复发送完成回执时未产生新的交付动作。

### 5. 测试证据

| 验证内容 | 证据路径 |
|---|---|
| 初始自拟测试失败记录 | student_tests/evidence/before.txt |
| 第一阶段自拟测试记录 | student_tests/evidence/stage1_tests.txt |
| 第一阶段公开测试记录 | student_tests/evidence/stage1_public.txt |
| 第一阶段专项验收及状态快照 | student_tests/evidence/stage1.txt |

初始自拟测试受测版本为98d0dba，第一阶段受测版本为cb5297c。

## 第二阶段记录（超时与取消）

初始受测版本为 `98d0dba`，初始失败日志在 `3cc277a` 提交。第一阶段受测版本为 `cb5297c`，本次受测版本为 `5cd756b`。下表对应 student_tests/evidence/ 中的三份自拟测试记录。

| 自拟测试 | before.txt | stage1_tests.txt | after.txt |
|---|---|---|---|
| 满载排队与资源释放 | FAIL | PASS | PASS |
| 截止时间与完成时刻相同 | FAIL | FAIL | PASS |
| 故障改路与旧回执 | FAIL | PASS | PASS |

第一阶段的截止边界测试在第6秒收到空列表。加入到期检查后，交换机先移除 T1，再派发 T2。此时 T1 已不在活动任务表内，因此同一时刻到达的完成回执不会再次交付。第11秒 T2 正常交付，活动任务表清空。

## 五种调度策略的验证

受测版本 `ef9e435`。第15项按占用比例选择节点，第16项按成功派发次数推进游标，两项均通过。公开测试第17项只检查唯一候选节点，另用两组仿真观察多候选节点下的性能。

| Group 8，种子 42 | 按时成功数 | 按时完成率 | 平均归一化时延 | 单位成功成本 | 公平性指数 |
|---|---|---|---|---|---|
| random | 561 | 93.50% | 0.3871 | 5.9323 | 0.7606 |
| round_robin | 544 | 90.67% | 0.3769 | 5.9449 | 0.7683 |
| least_load | 561 | 93.50% | 0.3316 | 5.4866 | 0.6881 |
| custom | 594 | 99.00% | 0.2229 | 4.2172 | 0.7107 |

本组 custom 比 least_load 多按时完成 33 个任务，但公平性低于 round_robin。两组运行只反映指定场景及种子下的本地结果。

## 本地网页操作台验收

前端提交为 `9451788`，沿用 `ef9e435` 的交换机核心。验收环境为 Windows、Python 3.12.5 和 Chrome。

- 自动化检查。在项目根目录运行 `py -3.12 -X utf8 -m frontend.check_console`，10 项全部通过，保存的这次运行耗时 0.531 秒。输出见 [frontend_tests.txt](../student_tests/evidence/frontend_tests.txt)，断言见 [check_console.py](../frontend/check_console.py)。
- 人工检查。运行 `py -3.12 -m frontend.app`，在浏览器打开 `http://127.0.0.1:8765`。按下表操作，对照拓扑、任务列表、统计栏和事件日志。启动方法与操作说明见 [frontend/README.md](../frontend/README.md)。

| 场景与操作 | 预期行为 | 浏览器实测结果 |
|---|---|---|
| 综合接续，从第 4 秒推进至第 7 秒 | B 完成交付后接替等待任务 | 第 4 秒有 3 个执行、1 个等待、1 个已交付。第 7 秒 T2 交付，T4 派往 B，等待数降至 0，累计费用从 15 增至 17。 |
| 故障改路，第 3 秒关闭 A，在第 7 秒查看日志 | 选择备用节点，忽略原节点的旧回执，只交付一次 | 日志显示第 1 秒 T1 派往 A，第 3 秒改派至 B，第 5 秒忽略 A 的旧回执，第 7 秒交付。任务路径 A → B，已交付 1/1，累计费用 8。 |
| 满载排队，第 0 秒将 A 的容量从 1 调至 2，随后取消 T1 | 新增或释放的并发位应立即用于等待任务 | 扩容后 T3 派往 A，T4 等待，累计费用 14。取消 T1 后 T4 派往 A，A 占用 2/2，等待数为 0，累计费用 20。 |
| 并行汇合，依次观察第 4、7、9 秒 | 两个分支都成功后才允许 T4 启动 | 第 4 秒 T1 交付，T2 和 T3 同时派往 C 和 D。第 7 秒 T2 已交付，A、B 空闲，T4 仍等待。第 9 秒 T3 交付，T4 派往 A，累计费用 19。 |
| 截止边界，观察第 4 秒和第 8 秒 | 同刻先处理到期，再处理完成回执，旧回执不影响接替任务 | 第 4 秒 T1 超时，T2 派往 A，随后忽略 T1 的回执。第 8 秒 T2 交付，A 占用 0/1，已交付 1/2。T2 等待 4 秒、执行 4 秒，服务时延为 8 秒。两次派发合计费用 12。 |
| 空白场景，关闭 D 后发起图像请求，再恢复 D 并发起新请求 | 无匹配节点时拒绝请求，恢复后可处理新请求 | 第 0 秒 T1 被拒绝，等待数和费用均为 0。D 恢复后 T2 派往 D，第 5 秒交付。T1 仍为已拒绝，已交付 1/2，累计费用 4。 |

自动化检查与人工操作分别记录。例如，人工检查在扩容后取消 T1，接替任务为 T4。自动化用例 `test_cancel` 先取消等待中的 T4，再取消 T1，接替任务为 T3。两种操作下，交换机均将释放的并发位分配给当时队列中最早可执行的任务。

## 当前剩余工作

1. 控制到达率、节点数与故障比例开展正式对照实验，比较单位成功成本，保存原始数据、参数、脚本和至少四张图。
2. 按学校模板完成报告，补充算法伪代码、复杂度、反例、PR 链接及受测代码版本。
