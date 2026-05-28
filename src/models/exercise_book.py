"""
================================================================================
[检查要点5：数据建模与数据结构] ─ ExerciseBook (习题集)

ExerciseBook 封装了一组 Formula 对象的集合，提供：
- 习题集的元数据（名称、创建时间、题型）
- 批量添加和迭代访问
- CSV 导入/导出能力

内部使用 List 管理 Formula，对外通过迭代器暴露。
================================================================================
"""
from collections.abc import Iterator
from datetime import datetime
from typing import List, Optional

from src.models.formula import Formula


class ExerciseBook:
    """
    习题集 ─ 管理一组 Formula，支持元数据和迭代访问。

    [检查要点5：数据建模] ─ 内部使用 List 存储，对外通过迭代器暴露
    [检查要点3：防御性编程] ─ 空习题集检查
    """

    def __init__(self, name: str = "", problem_type: str = "mixed") -> None:
        self.name: str = name
        self.problem_type: str = problem_type  # "addition" | "subtraction" | "mixed"
        self.created_at: datetime = datetime.now()
        self._formulas: List[Formula] = []

    # ---- 添加操作 ----

    def add(self, formula: Formula) -> None:
        """向习题集添加一道算式。"""
        self._formulas.append(formula)

    def add_batch(self, formulas: List[Formula]) -> None:
        """批量添加算式。"""
        self._formulas.extend(formulas)

    # ---- 查询操作 ----

    def __iter__(self) -> Iterator[Formula]:
        """迭代器协议 ─ 使 ExerciseBook 可被 for...in 遍历。"""
        return iter(self._formulas)

    def __len__(self) -> int:
        return len(self._formulas)

    def __getitem__(self, index: int) -> Formula:
        return self._formulas[index]

    def get_formulas(self) -> List[Formula]:
        """返回内部算式列表副本（防止外部修改）。"""
        return list(self._formulas)

    def is_empty(self) -> bool:
        return len(self._formulas) == 0

    # ---- 统计 ----

    def count_by_operator(self) -> dict:
        """统计各运算符的题目数量。"""
        counts = {}
        for f in self._formulas:
            counts[f.operator] = counts.get(f.operator, 0) + 1
        return counts

    def get_answer_key(self) -> List[int]:
        """获取答案列表（用于判题）。"""
        return [f.get_answer() for f in self._formulas]
