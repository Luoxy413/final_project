# 验收记录

| 场景 | 预期 | 实际 | 命令及证据路径 | 提交编号 |
|---|---|---|---|---|
| 教师基准演示 | 正常运行两个节点、八个请求的基准场景，输出任务派发过程及性能指标 | random、round_robin 和 least_load 的按时完成率均为87.5%，单位成功成本分别为4.86、4.29和5.43 | `py -3.12 demo.py --baseline --trace`，初始终端输出 | 7bb6e88 |
| 初始公开测试 | 交换机尚未实现，公开测试通过数为0 | 通过0/30，基础功能得分0.00/50，各测试均在首次注册事件处返回 None | `py -3.12 run_public_tests.py`，初始终端输出 | 7bb6e88 |
| 自拟测试一：满载排队与资源释放（实现前） | 节点达到并发上限后任务进入等待队列，释放资源后按入队顺序重新调度 | FAIL。首次派发任务 T1 时预期返回 start 动作，实际返回 None，尚未执行后续排队断言 | `py -3.12 -m unittest discover -s student_tests -p test_switch.py -v`，student_tests/evidence/before.txt | 98d0dba |
| 自拟测试二：截止时间与完成时刻相同（实现前） | 到期事件优先于完成事件处理，超时后释放资源并调度等待任务 | FAIL。首次派发任务 T1 时预期返回 start 动作，实际返回 None，尚未执行后续超时断言 | `py -3.12 -m unittest discover -s student_tests -p test_switch.py -v`，student_tests/evidence/before.txt | 98d0dba |
| 自拟测试三：故障改路与旧回执（实现前） | 节点下线后重新派发任务，忽略旧回执及重复回执，保证结果只交付一次 | FAIL。首次派发任务 T1 时预期返回 start 动作，实际返回 None，尚未执行后续故障改路断言 | `py -3.12 -m unittest discover -s student_tests -p test_switch.py -v`，student_tests/evidence/before.txt | 98d0dba |

## 自拟测试失败原因分析

在交换机核心功能实现之前，使用 unittest 框架运行三个自拟测试，共执行3项测试，失败3项。

检查初始 student.py 文件发现，Switch 类中的 step() 和 snapshot() 方法均直接返回 None，尚未实现节点注册、任务派发及状态维护等功能。

三个自拟测试均在首次任务派发动作的断言处失败，预期结果为 [['start', 'T1', 'A']]，实际结果为 None。

原始失败记录保存在 student_tests/evidence/before.txt 中。

## 当前剩余问题

1. 尚未实现节点注册、服务发现及任务派发功能。
2. 尚未实现并发控制、等待队列及资源释放机制。
3. 尚未实现任务超时、取消、故障改路及依赖管理。
4. 尚未实现五种调度策略及交互操作台。
5. 后续完成核心功能后，需要使用相同的自拟测试进行验证，保留测试通过记录并与初始结果进行对比。