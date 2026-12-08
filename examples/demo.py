"""Realistic workplace demo: a product manager's Wednesday backlog.

Run:  PYTHONPATH=src python3 examples/demo.py
"""

from datetime import date

from task_priority_manager import (
    Quadrant,
    Status,
    generate_daily_plan,
    group_by_quadrant,
    import_from_json,
    rank_tasks,
    render_summary,
    topological_sort,
    urgency_score,
)

TODAY = date(2026, 12, 9)  # Wednesday

BACKLOG_JSON = """[
  {"id": "t1", "title": "修复支付页崩溃（线上故障）", "importance": 5, "due_date": "2026-12-09", "estimated_minutes": 90},
  {"id": "t2", "title": "提交季度预算表给财务", "importance": 4, "due_date": "2026-12-10", "estimated_minutes": 45},
  {"id": "t3", "title": "撰写新功能 PRD 初稿", "importance": 5, "due_date": "2026-12-16", "estimated_minutes": 120},
  {"id": "t4", "title": "评审 PRD 并同步研发", "importance": 4, "due_date": "2026-12-17", "estimated_minutes": 60, "dependencies": ["t3"]},
  {"id": "t5", "title": "回复客户工单（3 条）", "importance": 2, "due_date": "2026-12-09", "estimated_minutes": 30},
  {"id": "t6", "title": "整理会议纪要并归档", "importance": 1, "due_date": "2026-12-20", "estimated_minutes": 25},
  {"id": "t7", "title": "补交上周报销单", "importance": 2, "due_date": "2026-12-07", "estimated_minutes": 15},
  {"id": "t8", "title": "准备周五客户演示 PPT", "importance": 5, "due_date": "2026-12-11", "estimated_minutes": 80},
  {"id": "t9", "title": "晨会同步进度", "importance": 3, "due_date": "2026-12-09", "estimated_minutes": 20, "status": "completed", "completed_date": "2026-12-09"},
  {"id": "t10", "title": "更新产品路线图文档", "importance": 4, "due_date": "2026-12-08", "estimated_minutes": 50, "status": "completed", "completed_date": "2026-12-08"}
]"""


def main() -> None:
    tasks = import_from_json(BACKLOG_JSON)
    print("=== 任务优先级管理演示：产品经理的周三待办 ===")
    print(f"基准日期：{TODAY.isoformat()}，共导入 {len(tasks)} 项任务")
    print()

    print("--- 四象限分类（艾森豪威尔矩阵）---")
    groups = group_by_quadrant(tasks, TODAY)
    for quadrant in Quadrant:
        members = groups[quadrant]
        names = "、".join(t.title for t in members) or "（空）"
        print(f"{quadrant.value} {quadrant.label}：{len(members)} 项 — {names}")
    print()

    print("--- 优先级排行（未完成任务）---")
    for i, task in enumerate(rank_tasks(tasks, TODAY), 1):
        due = task.due_date.isoformat() if task.due_date else "无截止"
        print(f"{i}. {task.title}（截止 {due}，紧迫度 {urgency_score(task, TODAY):.0f}）")
    print()

    print("--- 依赖拓扑顺序（前置在前）---")
    print(" → ".join(t.title for t in topological_sort(tasks)))
    print()

    print("--- 今日计划（可用 240 分钟）---")
    plan = generate_daily_plan(tasks, TODAY, available_minutes=240)
    print(plan.render())
    print()

    print("--- 完成率统计 ---")
    print(render_summary(tasks, TODAY))


if __name__ == "__main__":
    main()
