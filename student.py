"""AgentSwitch：静态选路、到期处理与任务取消。"""

import heapq
from collections import Counter


class Switch:
    def __init__(self):
        self.agents = {}       # 在线节点
        self.tasks = {}        # 已收到的任务，保留记录用于查重
        self.waiting = {}      # 等待任务，字典保留入队顺序
        self.active = {}       # 任务编号 -> 当前执行节点
        self.completed = set()  # 仅记录成功交付的任务
        self.deadlines = []    # 按截止时间排序的最小堆

    def _match(self, skill, target):
        # 服务发现也要返回满载节点
        matches = []

        for aid, agent in self.agents.items():
            if target is not None and aid != target:
                continue

            if skill is not None and skill not in agent["skills"]:
                continue

            matches.append(aid)

        return sorted(matches)

    def _remove(self, tid):
        # 只有执行中或等待中的任务可以被取消或判为超时
        if tid in self.active:
            del self.active[tid]

        elif tid in self.waiting:
            del self.waiting[tid]

        else:
            return False

        return True

    def _expire(self, now):
        # 处理所有已经到达截止时间的任务
        actions = []

        while self.deadlines and self.deadlines[0][0] <= now:
            _, _, tid = heapq.heappop(self.deadlines)

            if self._remove(tid):
                actions.append(["expire", tid])

        return actions

    def _dispatch(self):
        # 没有等待任务时，无需调度
        if not self.waiting:
            return []

        # 统计各个节点已使用的并发位
        used = Counter(self.active.values())
        actions = []

        # 复制编号列表，便于派发成功后从等待队列中删除任务
        for tid in list(self.waiting):
            task = self.waiting[tid]

            # 前驱任务尚未全部成功，继续等待
            if not self.completed.issuperset(task.get("deps", [])):
                continue

            # 查找匹配节点
            matches = self._match(
                task["skill"],
                task.get("target")
            )

            # 当前阶段采用 static 静态选路
            for aid in matches:
                if used[aid] < self.agents[aid]["capacity"]:
                    del self.waiting[tid]
                    self.active[tid] = aid

                    used[aid] += 1

                    actions.append(["start", tid, aid])
                    break

        return actions

    def step(self, event):
        kind = event["type"]
        now = event["time"]

        # 所有事件先检查到期任务，tick 也在这里处理
        actions = self._expire(now)

        # 1. 节点注册
        if kind == "register":
            agent = event["agent"]
            self.agents[agent["id"]] = agent.copy()

        # 2. 服务发现
        elif kind == "discover":
            matches = self._match(
                event.get("skill"),
                event.get("target")
            )

            actions.append(["found", matches])

        # 3. 任务请求
        elif kind == "request":
            task = event["task"]
            tid = task["id"]

            # 忽略重复请求
            if tid not in self.tasks:
                self.tasks[tid] = task.copy()
                deadline = task["deadline"]

                # 请求到达时已经超时
                if deadline <= now:
                    actions.append(["expire", tid])

                # 不存在匹配节点，立即拒绝
                elif not self._match(
                    task["skill"],
                    task.get("target")
                ):
                    actions.append(["reject", tid])

                else:
                    # 加入等待队列
                    self.waiting[tid] = self.tasks[tid]

                    # 截止时间相同时，按请求到达顺序处理
                    order = len(self.tasks)

                    heapq.heappush(
                        self.deadlines,
                        (deadline, order, tid)
                    )

        # 4. 任务完成
        elif kind == "done":
            tid = event["id"]

            # 仅接受当前执行节点的有效回执
            if tid in self.active and self.active[tid] == event["agent"]:
                del self.active[tid]

                self.completed.add(tid)

                actions.append(["result", tid])

        # 5. 任务取消
        elif kind == "cancel":
            tid = event["id"]

            if self._remove(tid):
                actions.append(["cancelled", tid])

        # 6. 节点下线
        elif kind == "offline":
            aid = event["id"]

            # 删除下线节点
            self.agents.pop(aid, None)

            # 将受影响的任务重新加入等待队列
            for tid, node in list(self.active.items()):
                if node == aid:
                    del self.active[tid]
                    self.waiting[tid] = self.tasks[tid]

        # 先输出终态动作，再派发已就绪的等待任务
        actions.extend(self._dispatch())

        return actions

    def snapshot(self):
        # 返回当前交换机状态
        return {
            "online": sorted(self.agents),
            "waiting": list(self.waiting),
            "active": self.active.copy()
        }