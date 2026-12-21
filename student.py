"""AgentSwitch 第一阶段：基本接续与静态选路。"""


class Switch:
    def __init__(self):
        self.agents = {}       # 在线节点：节点编号 -> 节点信息
        self.tasks = {}        # 已接收的任务，用于查重和查询任务信息
        self.waiting = []      # 按入队顺序保存任务编号
        self.active = {}       # 正在执行：任务编号 -> 节点编号
        self.completed = set()  # 已成功交付的任务

    def _match(self, skill, target):
        # 服务发现时，忙节点也应出现在查询结果中
        matches = []

        for aid, agent in self.agents.items():
            if target is not None and aid != target:
                continue

            if skill is not None and skill not in agent["skills"]:
                continue

            matches.append(aid)

        return sorted(matches)

    def _dispatch(self):
        # 先统计各个节点当前占用了多少个并发位
        used = {aid: 0 for aid in self.agents}

        for aid in self.active.values():
            used[aid] += 1

        actions = []
        pending = []

        for tid in self.waiting:
            task = self.tasks[tid]

            # 前驱任务尚未全部成功，继续等待
            if not self.completed.issuperset(task.get("deps", [])):
                pending.append(tid)
                continue

            # 当前阶段采用 static，选择 ID 最小的可用节点
            matches = self._match(task["skill"], task.get("target"))

            for aid in matches:
                if used[aid] < self.agents[aid]["capacity"]:
                    self.active[tid] = aid
                    used[aid] += 1
                    actions.append(["start", tid, aid])
                    break
            else:
                # 遍历完所有候选节点也没有找到空位
                pending.append(tid)

        self.waiting = pending
        return actions

    def step(self, event):
        kind = event["type"]
        actions = []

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

            return [["found", matches]]

        # 3. 任务请求
        elif kind == "request":
            task = event["task"]
            tid = task["id"]

            # 忽略重复任务
            if tid in self.tasks:
                return []

            self.tasks[tid] = task.copy()

            # 没有匹配节点，立即拒绝
            if not self._match(task["skill"], task.get("target")):
                return [["reject", tid]]

            # 加入等待队列，等待统一调度
            self.waiting.append(tid)

        # 4. 任务完成
        elif kind == "done":
            tid = event["id"]

            # 忽略旧回执和重复回执
            if self.active.get(tid) != event["agent"]:
                return []

            # 释放资源并记录成功任务
            del self.active[tid]
            self.completed.add(tid)

            actions.append(["result", tid])

        # 5. 节点下线
        elif kind == "offline":
            aid = event["id"]

            # 从在线节点注册表中移除
            self.agents.pop(aid, None)

            # 将受影响的任务重新放入等待队列
            for tid, node in list(self.active.items()):
                if node == aid:
                    del self.active[tid]
                    self.waiting.append(tid)

        else:
            return []

        # 先返回完成动作，再返回重新调度产生的动作
        actions.extend(self._dispatch())

        return actions

    def snapshot(self):
        # 返回当前交换机状态
        return {
            "online": sorted(self.agents),
            "waiting": self.waiting.copy(),
            "active": self.active.copy()
        }