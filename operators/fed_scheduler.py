#!/usr/bin/env python3
"""联邦记忆池 · 任务调度层
统一分发进化任务（蒸馏、提炼、归纳、清洗）到分布式 Worker 节点。
"""
import time
import uuid
from enum import Enum


class TaskType(Enum):
    CLEAN = "素材清洗降噪"
    DISTILL = "业务事实真值蒸馏"
    INDUCE = "知识结构化归纳"
    MERGE = "记忆碎片合并提炼"


class FedTask:
    def __init__(self, task_type, payload, source_node="local"):
        self.task_id = str(uuid.uuid4())[:12]
        self.task_type = task_type if isinstance(task_type, TaskType) else TaskType(task_type)
        self.payload = payload
        self.source_node = source_node
        self.created_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        self.status = "pending"
        self.result = None
        self.assigned_to = None


class FedScheduler:
    def __init__(self):
        self.tasks: list[FedTask] = []
        self.workers: list = []

    def register_worker(self, worker):
        self.workers.append(worker)

    def dispatch(self, task_type, payload):
        task = FedTask(task_type, payload)
        self.tasks.append(task)
        return task

    def batch_dispatch(self, items, task_type=TaskType.CLEAN):
        return [self.dispatch(task_type, item) for item in items]

    def assign(self, task):
        available = [w for w in self.workers if w.is_available()]
        if not available:
            return None
        worker = min(available, key=lambda w: w.queue_size())
        worker.enqueue(task)
        task.assigned_to = worker.name
        task.status = "assigned"
        return worker

    def collect_results(self):
        return [t.result for t in self.tasks if t.status == "completed" and t.result]

    def stats(self):
        return {
            "total": len(self.tasks),
            "pending": sum(1 for t in self.tasks if t.status == "pending"),
            "assigned": sum(1 for t in self.tasks if t.status == "assigned"),
            "completed": sum(1 for t in self.tasks if t.status == "completed"),
            "workers": len(self.workers),
        }
