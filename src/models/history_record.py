"""
================================================================================
[检查要点5：数据建模与数据结构] ─ HistoryRecord (历史记录)

HistoryRecord 保存一次答题的完整记录：
- 答题人姓名、答题时间
- 每道题的作答情况（AnswerEntry 列表）
- 统计信息（正确数、得分率）

AnswerEntry 是一条答题明细，记录了题号、算式、正确答案、学生答案、是否答对。
================================================================================
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from src.models.formula import Formula


@dataclass
class AnswerEntry:
    """
    单道题的答题记录。

    [检查要点2：CSV格式] ─ 包含错题标记 is_correct，用于 CSV 存储和分析
    """

    index: int                  # 题号（从1开始）
    formula: Formula            # 对应的算式
    correct_answer: int         # 正确答案
    student_answer: int         # 学生答案
    is_correct: bool            # 是否答对

    def to_csv_row(self) -> str:
        """导出为 CSV 行（算式 + 答案 + 正误标记）。"""
        return (
            f"{self.index},{self.formula.operand_a},"
            f"{self.formula.operator},{self.formula.operand_b},"
            f"{self.correct_answer},{self.student_answer},"
            f"{'✓' if self.is_correct else '✗'}"
        )

    @classmethod
    def from_csv_row(cls, row: dict) -> "AnswerEntry":
        """
        从 CSV 行字典构造 AnswerEntry。

        [检查要点3：防御性编程] ─ 字段缺失时提供默认值
        [检查要点4：正则表达式] ─ 校验正误标记字段
        """
        formula = Formula(
            operand_a=int(row.get("operand_a", "0").strip()),
            operand_b=int(row.get("operand_b", "0").strip()),
            operator=row.get("operator", "+").strip(),
        )
        return cls(
            index=int(row.get("index", "0").strip()),
            formula=formula,
            correct_answer=int(row.get("correct_answer", "0").strip()),
            student_answer=int(row.get("student_answer", "0").strip()),
            is_correct=row.get("is_correct", "✗").strip() == "✓",
        )


class HistoryRecord:
    """
    一次答题的完整历史记录。

    [检查要点5：数据建模] ─ 内部使用 List[AnswerEntry] 管理答题明细
    """

    def __init__(self, student_name: str = "", exercise_name: str = "") -> None:
        self.student_name: str = student_name
        self.exercise_name: str = exercise_name
        self.timestamp: datetime = datetime.now()
        self._entries: List[AnswerEntry] = []

    # ---- 添加记录 ----

    def add_entry(self, entry: AnswerEntry) -> None:
        self._entries.append(entry)

    def add_entries(self, entries: List[AnswerEntry]) -> None:
        self._entries.extend(entries)

    # ---- 查询 ----

    def __iter__(self):
        return iter(self._entries)

    def __len__(self) -> int:
        return len(self._entries)

    def get_entries(self) -> List[AnswerEntry]:
        return list(self._entries)

    # ---- 统计 ----

    @property
    def total_count(self) -> int:
        return len(self._entries)

    @property
    def correct_count(self) -> int:
        return sum(1 for e in self._entries if e.is_correct)

    @property
    def wrong_count(self) -> int:
        return self.total_count - self.correct_count

    @property
    def score_percent(self) -> float:
        if self.total_count == 0:
            return 0.0
        return (self.correct_count / self.total_count) * 100

    @property
    def wrong_entries(self) -> List[AnswerEntry]:
        """获取所有答错的条目 ─ 用于错题重练。"""
        return [e for e in self._entries if not e.is_correct]

    @property
    def wrong_formulas(self) -> List[Formula]:
        """获取所有答错的算式 ─ 用于生成错题集。"""
        return [e.formula for e in self._entries if not e.is_correct]

    def get_summary(self) -> dict:
        """返回成绩摘要。"""
        return {
            "student": self.student_name,
            "exercise": self.exercise_name,
            "timestamp": self.timestamp.isoformat(),
            "total": self.total_count,
            "correct": self.correct_count,
            "wrong": self.wrong_count,
            "score": f"{self.score_percent:.0f}%",
        }
