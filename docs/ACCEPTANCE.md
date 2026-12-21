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

## 当前剩余问题

1. 第15、16项仍未通过。当前版本只按静态规则选路，需接入最小负载、轮询和随机策略，并实现自定义策略。
2. 第17项仅验证唯一可用节点的情形，还需要验证多节点下的自定义选路。
3. 继续验证故障恢复、并发和依赖管理，完成操作台、对照实验及报告。
