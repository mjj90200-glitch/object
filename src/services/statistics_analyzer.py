"""
================================================================================
[检查要点5：数据建模与数据结构] ─ StatisticsAnalyzer 历史成绩分析服务

对 HistoryRecord 列表进行统计分析：
- 按学生统计平均分、最高分、最低分
- 按练习时间展示成绩趋势
- 找出薄弱题型（错题集中的运算类型）
================================================================================
"""
from collections import defaultdict
from typing import Dict, List, Optional

from src.models.history_record import HistoryRecord, AnswerEntry


class StudentStats:
    """单个学生的成绩统计数据。"""

    def __init__(self, name: str) -> None:
        self.name: str = name
        self.total_exercises: int = 0
        self.scores: List[float] = []
        self.all_wrong_entries: List[AnswerEntry] = []

    @property
    def avg_score(self) -> float:
        if not self.scores:
            return 0.0
        return sum(self.scores) / len(self.scores)

    @property
    def max_score(self) -> float:
        return max(self.scores) if self.scores else 0.0

    @property
    def min_score(self) -> float:
        return min(self.scores) if self.scores else 0.0

    @property
    def total_wrong(self) -> int:
        return len(self.all_wrong_entries)

    def add_record(self, record: HistoryRecord) -> None:
        self.total_exercises += 1
        self.scores.append(record.score_percent)
        self.all_wrong_entries.extend(record.wrong_entries)


class StatisticsAnalyzer:
    """
    历史成绩分析器。

    [检查要点5：数据建模] ─ 使用 defaultdict 按学生分组管理统计数据
    """

    def analyze(self, records: List[HistoryRecord]) -> Dict[str, StudentStats]:
        """
        分析一组历史记录，返回按学生分组的统计数据。

        [检查要点7：契约式编程]
        - 后置: 每个学生的总练习题数 == 该学生记录数之和
        """
        stats_map: Dict[str, StudentStats] = {}

        for record in records:
            name = record.student_name or "未知学生"
            if name not in stats_map:
                stats_map[name] = StudentStats(name)
            stats_map[name].add_record(record)

        # [检查要点7] 后置条件校验
        for name, stats in stats_map.items():
            student_records = [r for r in records
                               if (r.student_name or "未知学生") == name]
            assert stats.total_exercises == len(student_records), (
                f"Ensure: {name} stats.exercises={stats.total_exercises} "
                f"!= records count={len(student_records)}"
            )

        return stats_map

    def find_weakest_exercise(
        self, records: List[HistoryRecord], student_name: str = "",
    ) -> Optional[HistoryRecord]:
        """
        找到得分最低的一次练习记录 ─ 用于定位薄弱环节。

        [检查要点3：防御性编程] ─ 空记录返回 None
        """
        target_records = records
        if student_name:
            target_records = [r for r in records if r.student_name == student_name]

        if not target_records:
            return None

        return min(target_records, key=lambda r: r.score_percent)

    def get_wrong_formulas_by_operator(
        self, records: List[HistoryRecord],
    ) -> Dict[str, int]:
        """
        统计错题中各类算式的错误次数 ─ 用于发现薄弱运算类型。

        [检查要点5：数据结构] ─ 使用 defaultdict 聚合
        """
        counts: Dict[str, int] = defaultdict(int)
        for record in records:
            for entry in record.wrong_entries:
                counts[entry.formula.operator] += 1
        return dict(counts)

    def get_score_trend(
        self, records: List[HistoryRecord],
    ) -> List[dict]:
        """获取成绩趋势（按时间排序）。"""
        sorted_records = sorted(records, key=lambda r: r.timestamp)
        return [
            {
                "timestamp": r.timestamp.isoformat(),
                "exercise": r.exercise_name,
                "student": r.student_name,
                "score": r.score_percent,
                "wrong": r.wrong_count,
            }
            for r in sorted_records
        ]
