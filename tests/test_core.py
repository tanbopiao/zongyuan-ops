import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from zongyuan_ops.core import run, log


def test_run_logs_everything():
    r = run("add", lambda x, y: x + y, x=1, y=2)
    assert r["ok"] and r["result"] == 3 and len(log()) == 1
    r2 = run("boom", lambda: 1/0)
    assert not r2["ok"] and len(log()) == 2  # 异常也入账
