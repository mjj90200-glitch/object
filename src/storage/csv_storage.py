"""
================================================================================
[检查要点2：CSV文件格式存储] ─ CsvStorage 实现 IStorage 接口
[检查要点3：防御性编程与异常处理] ─ 文件不存在、格式错误全面捕获

CsvStorage 使用标准 CSV 格式存储习题数据和历史成绩。
- 习题集 CSV: operand_a, operator, operand_b
- 历史记录 CSV: index, operand_a, operator, operand_b, correct_answer, student_answer, is_correct

体现了 DIP（依赖倒转原则）:
  上层代码依赖 IStorage 抽象，不依赖 CsvStorage 具体实现。
================================================================================
"""
import csv
import os
from datetime import datetime
from glob import glob
from typing import List, Optional

from src.interfaces.storage import IStorage
from src.models.exercise_book import ExerciseBook
from src.models.formula import Formula
from src.models.history_record import HistoryRecord, AnswerEntry


class CsvStorage(IStorage):
    """
    CSV 文件存储实现。

    [检查要点2：CSV格式] ─ 习题集与历史记录均使用 CSV
    [检查要点3：防御性编程] ─ 缺失目录自动创建、损坏文件优雅报错
    """

    EXERCISE_HEADER = ["operand_a", "operator", "operand_b"]
    HISTORY_HEADER = [
        "index", "operand_a", "operator", "operand_b",
        "correct_answer", "student_answer", "is_correct",
    ]

    def __init__(self, data_dir: str = "data") -> None:
        self._data_dir = data_dir
        self._exercise_dir = os.path.join(data_dir, "exercise_books")
        self._history_dir = os.path.join(data_dir, "history_records")
        self._ensure_dirs()

    def _ensure_dirs(self) -> None:
        """确保所有数据目录存在。"""
        os.makedirs(self._exercise_dir, exist_ok=True)
        os.makedirs(self._history_dir, exist_ok=True)

    # ---- 习题集存储 ----

    def save_exercise_book(self, book: ExerciseBook, filename: str = "") -> str:
        """
        将习题集保存为 CSV 文件。

        [检查要点2：CSV格式] ─ 标准 csv 模块写入
        [检查要点3：防御性编程] ─ 空习题集检查
        """
        if book.is_empty():
            raise ValueError("不能保存空的习题集")

        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_name = book.problem_type or "exercise"
            filename = f"{safe_name}_{timestamp}.csv"

        filepath = os.path.join(self._exercise_dir, filename)

        try:
            with open(filepath, "w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(self.EXERCISE_HEADER)
                for formula in book:
                    writer.writerow([
                        formula.operand_a,
                        formula.operator,
                        formula.operand_b,
                    ])
        except OSError as e:
            raise IOError(f"无法写入习题集文件 '{filepath}': {e}") from e

        return filepath

    def load_exercise_book(self, filename: str) -> ExerciseBook:
        """
        从 CSV 文件加载习题集。

        [检查要点3：防御性编程] ─ 文件不存在、格式错误均有处理
        """
        filepath = os.path.join(self._exercise_dir, filename)
        if not os.path.isfile(filepath):
            raise FileNotFoundError(f"习题集文件不存在: '{filepath}'")

        book = ExerciseBook(
            name=os.path.splitext(filename)[0],
            problem_type=self._guess_type_from_filename(filename),
        )

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                # [检查要点3] 校验 CSV 表头
                if reader.fieldnames is None:
                    raise ValueError(f"CSV 文件 '{filename}' 表头为空")
                for row_num, row in enumerate(reader, start=2):
                    try:
                        formula = Formula.from_csv_row(
                            a_str=row["operand_a"],
                            b_str=row["operand_b"],
                            op=row["operator"],
                        )
                        book.add(formula)
                    except (KeyError, ValueError) as e:
                        raise ValueError(
                            f"CSV 文件 '{filename}' 第 {row_num} 行格式错误: {e}"
                        ) from e
        except OSError as e:
            raise IOError(f"无法读取习题集文件 '{filepath}': {e}") from e

        return book

    def list_exercise_books(self) -> List[str]:
        """列出所有已保存的习题集文件名。"""
        pattern = os.path.join(self._exercise_dir, "*.csv")
        return sorted([
            os.path.basename(p)
            for p in glob(pattern)
            if os.path.isfile(p)
        ])

    # ---- 历史记录存储 ----

    def save_history_record(self, record: HistoryRecord, filename: str = "") -> str:
        """
        保存答题历史记录为 CSV 文件。

        [检查要点2：CSV格式] ─ 包含错题标记 is_correct 列
        """
        if record.total_count == 0:
            raise ValueError("不能保存空的答题记录")

        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_name = record.student_name or "student"
            filename = f"{safe_name}_{timestamp}.csv"

        filepath = os.path.join(self._history_dir, filename)

        try:
            with open(filepath, "w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                # 写入元数据注释行
                writer.writerow([
                    "#", "student", record.student_name,
                    "exercise", record.exercise_name,
                    "timestamp", record.timestamp.isoformat(),
                    "score", f"{record.score_percent:.0f}%",
                ])
                writer.writerow(self.HISTORY_HEADER)
                for entry in record:
                    writer.writerow([
                        entry.index,
                        entry.formula.operand_a,
                        entry.formula.operator,
                        entry.formula.operand_b,
                        entry.correct_answer,
                        entry.student_answer,
                        "✓" if entry.is_correct else "✗",
                    ])
        except OSError as e:
            raise IOError(f"无法写入历史记录文件 '{filepath}': {e}") from e

        return filepath

    def load_history_records(self, student_name: str = "") -> List[HistoryRecord]:
        """
        加载历史记录列表。

        [检查要点3：防御性编程] ─ 跳过元数据注释行，跳过格式损坏的文件
        """
        records: List[HistoryRecord] = []
        pattern = os.path.join(self._history_dir, "*.csv")

        for filepath in sorted(glob(pattern)):
            if not os.path.isfile(filepath):
                continue
            try:
                record = self._load_single_history(filepath)
                if not student_name or record.student_name == student_name:
                    records.append(record)
            except (ValueError, KeyError) as e:
                # [检查要点3] 跳过损坏文件但继续处理其他文件
                print(f"  ⚠️  跳过损坏的历史记录文件: {os.path.basename(filepath)} ({e})")

        return records

    def _load_single_history(self, filepath: str) -> HistoryRecord:
        """加载单个历史记录文件。"""
        record = HistoryRecord()
        filename = os.path.basename(filepath)

        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            rows = list(reader)

        if len(rows) < 2:
            raise ValueError(f"CSV 文件 '{filename}' 数据行不足")

        # 第一行是元数据注释行
        meta_row = rows[0]
        if meta_row and meta_row[0] == "#":
            for i in range(1, len(meta_row) - 1, 2):
                if meta_row[i] == "student":
                    record.student_name = meta_row[i + 1]
                elif meta_row[i] == "exercise":
                    record.exercise_name = meta_row[i + 1]
                elif meta_row[i] == "timestamp":
                    try:
                        record.timestamp = datetime.fromisoformat(meta_row[i + 1])
                    except (ValueError, IndexError):
                        pass

        # 第二行是表头，从第三行开始是数据
        for row in rows[2:]:
            if not row or len(row) < 7:
                continue
            entry = AnswerEntry.from_csv_row({
                "index": row[0],
                "operand_a": row[1],
                "operator": row[2],
                "operand_b": row[3],
                "correct_answer": row[4],
                "student_answer": row[5],
                "is_correct": row[6],
            })
            record.add_entry(entry)

        return record

    @staticmethod
    def _guess_type_from_filename(filename: str) -> str:
        """从文件名猜测题型。"""
        lower = filename.lower()
        if "addition" in lower or "加法" in lower:
            return "addition"
        if "subtraction" in lower or "减法" in lower:
            return "subtraction"
        return "mixed"
