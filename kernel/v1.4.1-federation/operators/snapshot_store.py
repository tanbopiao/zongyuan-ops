"""快照断点持久存储算子（L2 能力项 3）。

将任务执行状态以 JSON 快照形式持久化到本地文件，
支持从中断点恢复，天然满足"会话中断不丢状态"的 L2 要求。

用法:
    from snapshot_store import SnapshotStore
    store = SnapshotStore(base_dir="./.snapshots")
    store.save("mission-7", {"step": 3, "done": ["a", "b", "c"]})
    state = store.load("mission-7")

来源: L2_STEADY_KERNEL_PACK V1.0 -> L2 完整内核
"""

import json
import os
import threading
import time


class SnapshotStore:
    """进程内线程安全的快照存储，落地为 JSON 文件。"""

    def __init__(self, base_dir: str = ".snapshots"):
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)
        self._lock = threading.RLock()

    def _path(self, key: str) -> str:
        # 防目录穿越：仅允许字母数字中划线
        safe = "".join(c for c in key if c.isalnum() or c in "-_").strip()
        if not safe:
            raise ValueError(f"非法快照键: {key}")
        return os.path.join(self.base_dir, f"{safe}.json")

    def save(self, key: str, state: dict) -> str:
        """写快照，返回快照文件路径。"""
        with self._lock:
            record = {
                "key": key,
                "saved_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "state": state,
            }
            path = self._path(key)
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(record, f, ensure_ascii=False, indent=2)
            os.replace(tmp, path)  # 原子替换，避免半写
            return path

    def load(self, key: str) -> dict:
        """恢复快照；不存在时返回空 dict。"""
        path = self._path(key)
        if not os.path.exists(path):
            return {}
        with open(path, encoding="utf-8") as f:
            return json.load(f)["state"]

    def delete(self, key: str) -> bool:
        with self._lock:
            path = self._path(key)
            if os.path.exists(path):
                os.remove(path)
                return True
            return False

    def keys(self) -> list:
        return [
            f[:-5] for f in os.listdir(self.base_dir) if f.endswith(".json")
        ]


if __name__ == "__main__":
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        store = SnapshotStore(base_dir=os.path.join(td, "snap"))
        p = store.save("mission-7", {"step": 3, "done": ["a", "b", "c"]})
        assert os.path.exists(p), "快照文件应存在"
        assert store.load("mission-7")["step"] == 3, "状态应完整恢复"
        # 模拟中断后恢复
        store.save("mission-7", {"step": 4, "done": ["a", "b", "c", "d"]})
        assert store.load("mission-7")["step"] == 4, "断点续传应取最新快照"
        assert store.delete("mission-7") is True, "清理应成功"
        assert "mission-7" not in store.keys(), "删除后不应残留"
    print("[PASS] 快照持久存储：写入 / 原子替换 / 恢复 / 清理 全部通过")