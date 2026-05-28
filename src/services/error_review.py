"""
================================================================================
[检查要点：错题重练] ─ ErrorReviewGenerator 错题重练集生成

从历史记录中提取答错的题目，生成新的"错题重练"习题集。
支持：
- 单次练习的错题集
- 多次练习的合并错题集
- 按学生筛选的错题集
================================================================================
"""
from typing import List, Optional

from src.models.exercise_book import ExerciseBook
from src.models.formula import Formula
from src.models.history_record import HistoryRecord


class ErrorReviewGenerator:
    """
    错题重练集生成器。

    [检查要点7：契约式编程]
    - 前置: 记录列表非空
    - 后置: 生成的习题集每道题在原始记录中都是答错的
    """

    def generate_from_record(self, record: HistoryRecord) -> ExerciseBook:
        """
        从单次答题记录生成错题集。

        [检查要点7：契约式编程] ─ 确保所有错题都被收录
        """
        wrong = record.wrong_formulas
        # [检查要点7] 前置条件
        assert record.total_count > 0, "Require: record must have entries"

        book = ExerciseBook(
            name=f"错题重练 - {record.exercise_name}",
            problem_type="mixed",
        )
        for formula in wrong:
            book.add(formula)

        # [检查要点7] 后置条件
        assert len(book) == record.wrong_count, (
            f"Ensure: error book count ({len(book)}) "
            f"!= record wrong count ({record.wrong_count})"
        )

        return book

    def generate_from_records(
        self, records: List[HistoryRecord], student_name: str = "",
    ) -> ExerciseBook:
        """
        从多次答题记录合并生成错题集（自动去重）。

        [检查要点3：防御性编程] ─ 空记录列表处理
        """
        if not records:
            raise ValueError("历史记录列表为空，无法生成错题集")

        target = records
        if student_name:
            target = [r for r in records if r.student_name == student_name]

        if not target:
            raise ValueError(f"未找到学生 '{student_name}' 的历史记录")

        # [检查要点5：数据结构] 使用 Set 去重（以字符串形式）
        seen: set = set()
        book = ExerciseBook(
            name=f"错题重练 - {student_name or '全部学生'} (合并)",
            problem_type="mixed",
        )

        for record in target:
            for formula in record.wrong_formulas:
                key = str(formula)
                if key not in seen:
                    seen.add(key)
                    book.add(formula)

        # [检查要点7] 后置条件：所有收录的题目在原始数据中都答错过
        for formula in book:
            found_wrong = any(
                str(formula) == str(e.formula) and not e.is_correct
                for r in target
                for e in r.get_entries()
            )
            assert found_wrong, (
                f"Ensure: formula '{formula}' in review book "
                f"was not found as wrong in source records"
            )

        return book

    def generate_from_weakest(
        self, records: List[HistoryRecord], student_name: str = "",
    ) -> Optional[ExerciseBook]:
        """
        从得分最低的一次练习生成错题集。

        [检查要点3：防御性编程] ─ 无记录时返回 None
        """
        target = records
        if student_name:
            target = [r for r in records if r.student_name == student_name]

        if not target:
            return None

        weakest = min(target, key=lambda r: r.score_percent)
        return self.generate_from_record(weakest)
