#!/usr/bin/env python3
"""交付物体检（试运行版）：对 out/ 下三张表做 fail-closed 断言。

用法：python3 scripts/check_deliverable.py [--scan]
  --scan  先重跑 scan.py 再体检
退出码 0 = 全 PASS；1 = 有 FAIL（原因逐条打印）。
正式交付时把 mock/ 换成 34 页真实抓取结果，本脚本不用改。
"""
from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
KINDS = {"动作", "状态", "字段", "提示", "空态", "错误态"}


def read(name: str) -> list[dict]:
    p = OUT / name
    if not p.exists():
        raise FileNotFoundError(f"缺文件 {p}")
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> int:
    if "--scan" in sys.argv:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "scan.py")], check=True)

    fails: list[str] = []

    texts = read("ui_texts.csv")
    pages = {r["页面编号"] for r in texts}
    kinds = {r["类别"] for r in texts}
    print(f"[1] 页面覆盖 {len(pages)} 页 (样例=3) 文案 {len(texts)} 条")
    if len(pages) < 3:
        fails.append("页面覆盖不足 3 页")
    missing = KINDS - kinds
    if missing:
        fails.append(f"六类抓取缺类别: {sorted(missing)}")
    for r in texts:
        if not r["定位路径"].strip():
            fails.append(f"缺定位路径: {r['页面']} {r['原文案']}")

    issues = read("问题清单_样章.csv")
    sevs = {r["严重度"] for r in issues}
    print(f"[2] 问题 {len(issues)} 条 (样例>=6, 高{sum(1 for r in issues if r['严重度']=='高')})")
    if len(issues) < 6:
        fails.append("问题条目不足 6 条")
    if not {"高", "中", "低"} <= sevs:
        fails.append("严重度三档不全")
    for i, r in enumerate(issues, 1):
        for col in ("建议文案", "原因", "判据号"):
            if not r[col].strip():
                fails.append(f"第{i}条缺 {col}")
        if len(r["建议文案"].strip()) < 4:
            fails.append(f"第{i}条建议文案过短")

    groups = read("用词对照表_样章.csv")
    print(f"[3] 对照表 {len(groups)} 组 (样例>=4)")
    if len(groups) < 4:
        fails.append("对照表不足 4 组")
    for i, r in enumerate(groups, 1):
        for col in ("出现写法", "统一为", "理由", "首次出现页面"):
            if not r[col].strip():
                fails.append(f"对照表第{i}组缺 {col}")

    if fails:
        print("\nRESULT: FAIL")
        for f in fails:
            print("  -", f)
        return 1
    print("\nRESULT: PASS  (3/3 表通过, 0 FAIL)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
