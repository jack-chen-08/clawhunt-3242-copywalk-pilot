#!/usr/bin/env python3
"""3242 试点：从 mock 页面集抽取 6 类界面文案，按 9 条判据扫出问题，并归并用词对照表。

输入：mock/pages.json（3 页 × 12–14 条，虚构数据）
输出：out/ui_texts.csv、out/问题清单_样章.csv、out/用词对照表_样章.csv
无第三方依赖，只用标准库；同一输入必得同一输出。
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "mock" / "pages.json"
OUT = ROOT / "out"

KINDS = ("动作", "状态", "字段", "提示", "空态", "错误态")

# 词表：同一语义出现两种以上写法时进对照表
GROUPS = [
    ("新建", ["新建", "新增", "创建", "添加"], "新建",
     "四个词在页面里混用；「添加」仅作列表内追加入口（添加子项）保留，其余统一「新建」"),
    ("删除", ["删除", "移除", "清除"], "删除",
     "「移除」在会员标签页指针解除关联而非删数据，保留「移除」专指解除关联"),
    ("保存/提交", ["保存", "提交", "确定"], "保存 / 提交 / 确定",
     "「保存」留在本页、「提交」流转出去、「确定」只用于二次确认弹窗，三种动作必须分开"),
    ("搜索", ["搜索", "查询", "查找"], "搜索 / 筛选",
     "关键字定位用「搜索」，按条件拉列表改叫「筛选」"),
    ("导出", ["导出", "下载", "保存为"], "导出",
     "「下载」只用于下载附件文件，不用于导出表格"),
    ("停用", ["停用", "禁用", "关闭", "下架"], "停用 / 下架",
     "账号与配置用「停用」，资源对外用「下架」，业务后果不同不能合"),
    ("负责人", ["负责人", "跟进人", "归属人", "owner"], "负责人",
     "英文 owner 出现在表头，中文界面统一为「负责人」"),
    ("金额", ["金额", "价格", "费用", "报价", "¥", "元"], "金额 / 报价",
     "「报价」仅指招商环节给客户的价，其余一律「金额」"),
]

# 判据规则：命中即出问题条目（严重度 / 判据号 / 建议 / 原因）
def classify(el: dict) -> tuple[str, str, str, str] | None:
    text = el["text"].strip()
    page, kind = el["page"], el["kind"]

    if text == "删除所选":
        return ("高", "5",
                "删除所选会员（确认框：将同时删除 N 名会员的联系人与跟进记录，不可恢复）",
                "当前文案没说删的是什么、也没说连带删什么，高危批量操作与单条删除共用提示")
    if text == "提交" and page == "资源审核":
        return ("高", "7", "提交至下一步：审核通过",
                "按钮只写「提交」，用户点之前不知道提交到哪一步、会发生什么")
    if text == "提交" and page == "工作台首页":
        return ("中", "7", "提交至下一环节", "同上：按钮指向动作本身而非结果")
    if text == "暂无数据":
        return ("中", "4",
                f"本来为空：还没有{page}记录，点「新建」开始第一条；筛选后：当前条件下没有匹配结果，试试清空筛选",
                "「暂无数据」不区分「本来为空」与「筛选无结果」，也不给下一步")
    if text in ("Error 500", "409 Conflict", "UNIQUE constraint failed: resource.code", "操作失败"):
        return ("中", "3", "数据加载失败，请稍后重试；如持续失败请联系管理员并提供页面名称",
                "直接暴露后端状态码/约束名，业务人员看不懂且无行动指引")
    if re.fullmatch(r"[a-z_]+", text) and re.search(r"_[a-z]+|^owner$", text):
        return ("中", "8", "所属组织 / 创建人 / 负责人",
                "表头用数据库字段名，业务人员需猜测含义")
    if text == "状态 3":
        return ("中", "9", "待审核 / 已通过 / 已驳回（并带颜色区分）",
                "状态用编号不可自解释")
    if text in ("¥1,200", "1200元", "1,200.00"):
        return ("低", "6", "¥1,200.00（以分为单位存储）",
                "同一数值出现两种写法，核对时容易多数或漏数一个零")
    if re.fullmatch(r"\d{4}/\d{2}/\d{2}", text) or text == "12月13日":
        return ("低", "6", "表格内 YYYY-MM-DD，卡片与正文用 12月13日（跨年补年份）",
                "同屏出现多种日期格式，排序与扫读都受影响")
    return None


def main() -> None:
    data = json.loads(SRC.read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    rows, issues = [], []
    first_seen: dict[str, str] = {}

    for p in data["pages"]:
        for el in p["elements"]:
            assert el["kind"] in KINDS, el
            rows.append([p["id"], p["menu"], p["page"], el["kind"], el["block"],
                         el["path"], el["text"]])
            hit = classify({**el, "page": p["page"], "menu": p["menu"]})
            if hit:
                sev, rule, suggestion, reason = hit
                issues.append([sev, p["page"], el["block"], el["path"], el["text"],
                               suggestion, reason, rule])

    with (OUT / "ui_texts.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["页面编号", "一级菜单", "页面", "类别", "区块", "定位路径", "原文案"])
        w.writerows(rows)

    order = {"高": 0, "中": 1, "低": 2}
    issues.sort(key=lambda r: (order[r[0]], r[1]))
    with (OUT / "问题清单_样章.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["严重度", "页面", "区块", "定位路径", "原文案", "建议文案", "原因", "判据号"])
        w.writerows(issues)

    # 对照表：按词表命中统计出现写法，首次出现页面取第一处
    all_texts = [(r[0], r[2], r[6]) for r in rows]
    groups_out = []
    for name, variants, unified, reason in GROUPS:
        hits = {}
        for pid, page, text in all_texts:
            for v in variants:
                if v in text:
                    hits.setdefault(v, (pid, page, text)).__class__
        if len(hits) >= 2:
            first = min(hits.values(), key=lambda t: t[0])
            groups_out.append([name, "/".join(hits.keys()), unified, reason,
                               f"{first[0]} {first[1]}"])
    with (OUT / "用词对照表_样章.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["组", "出现写法", "统一为", "理由", "首次出现页面"])
        w.writerows(groups_out)

    pages_cov = sorted({r[0] for r in rows})
    print(f"pages={len(pages_cov)} texts={len(rows)} issues={len(issues)} groups={len(groups_out)}")
    for sev in ("高", "中", "低"):
        print(f"  {sev}: {sum(1 for i in issues if i[0] == sev)}")


if __name__ == "__main__":
    main()
