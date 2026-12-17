"""3242 试点交付物自检：3 条 pytest 用例，只用标准库 + pytest。"""
from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"


def _rows(name: str) -> list[dict]:
    with (OUT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def test_three_pages_six_kinds():
    rows = _rows("ui_texts.csv")
    assert len({r["页面编号"] for r in rows}) == 3
    assert {"动作", "状态", "字段", "提示", "空态", "错误态"} == {r["类别"] for r in rows}
    assert all(r["定位路径"].strip() for r in rows)


def test_issues_have_suggestion_and_reason():
    issues = _rows("问题清单_样章.csv")
    assert len(issues) >= 6
    assert {"高", "中", "低"} <= {r["严重度"] for r in issues}
    assert all(r["建议文案"].strip() and r["原因"].strip() for r in issues)


def test_check_deliverable_passes():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_deliverable.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "RESULT: PASS" in r.stdout
