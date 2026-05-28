"""
================================================================================
[检查要点：接口抽象与OCP] ─ IStorage 数据存储抽象接口

定义数据持久化的抽象契约。当前实现为 CSV 文件存储，
未来可无缝切换为 SQLite/MySQL 等关系型数据库，体现开闭原则(OCP)。

接口隔离原则(ISP)：只定义存储相关方法，不与其他职责（生成、判题）混合。
================================================================================
"""
from abc import ABC, abstractmethod
from typing import List

from src.models.exercise_book import ExerciseBook
from src.models.history_record import HistoryRecord


class IStorage(ABC):
    """
    数据存储抽象接口。

    对扩展开放（新增 SQLiteStorage 实现此接口即可），
    对修改封闭（上层代码只依赖此接口，不受存储变更影响）。

    [检查要点2：CSV格式存储] ─ 当前由 CsvStorage 实现
    """

    @abstractmethod
    def save_exercise_book(self, book: ExerciseBook, filename: str = "") -> str:
        """
        保存习题集。

        前置条件: book 非空
        后置条件: 返回保存的文件路径
        """

    @abstractmethod
    def load_exercise_book(self, filename: str) -> ExerciseBook:
        """
        加载习题集。

        前置条件: filename 指向有效的 CSV 文件
        后置条件: 返回包含所有 Formula 的 ExerciseBook 对象
        """

    @abstractmethod
    def save_history_record(self, record: HistoryRecord, filename: str = "") -> str:
        """
        保存答题历史记录。

        后置条件: 返回保存的文件路径
        """

    @abstractmethod
    def load_history_records(self, student_name: str = "") -> List[HistoryRecord]:
        """
        加载指定学生的所有历史记录。

        若 student_name 为空，加载全部记录。
        """
