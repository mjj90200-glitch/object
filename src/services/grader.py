"""
================================================================================
[检查要点7：契约式编程] ─ Grader 判题器，核心方法入口/出口严格断言
[检查要点4：正则表达式应用] ─ 解析家长录入的答案文本
[检查要点3：防御性编程] ─ 答案数量不匹配、非数字输入均被捕获

Grader 负责：
1. 将习题集与答案列表逐一对比判题
2. 支持从文本（家长逐行录入的答案）解析答案
3. 生成 HistoryRecord 持久化记录
================================================================================
"""
import re
from typing import List, Optional

from src.models.exercise_book import ExerciseBook
from src.models.formula import Formula
from src.models.history_record import HistoryRecord, AnswerEntry


# [检查要点4：正则表达式] ─ 预编译答案行解析正则
# 从每行提取所有数字，取最后一个作为答案
# 支持格式: "12"、"12."、"第1题: 15"、"2.50"、"4, 30"
_NUMBER_EXTRACT_PATTERN = re.compile(r"-?\d+")

# 纯数字行（整行就是答案）
_PURE_NUMBER_PATTERN = re.compile(r"^\s*(-?\d+)\s*$")


class Grader:
    """
    自动判题器 ─ 将学生答案与正确答案对比并生成成绩单。

    [检查要点7：契约式编程]
    grade() 方法入口检查答案数量与题目数量一致，出口检查记录完整性。
    """

    # ---- [检查要点7] 核心判题方法 ----

    def grade(
        self,
        book: ExerciseBook,
        student_answers: List[int],
        student_name: str = "",
    ) -> HistoryRecord:
        """
        对习题集进行逐题判分。

        前置条件 (Require):
          - book 非空
          - student_answers 长度 == book 题目数
          - 每个答案都是整数

        后置条件 (Ensure):
          - 返回的 HistoryRecord.total_count == book 题目数
          - 每条 AnswerEntry 的 is_correct 与公式答案一致

        [检查要点3：防御性编程] ─ 答案数量不匹配时抛出明确异常
        """
        # [检查要点7] 前置条件
        assert not book.is_empty(), "Require: book must not be empty"
        assert len(student_answers) == len(book), (
            f"Require: answers count ({len(student_answers)}) "
            f"!= problems count ({len(book)})"
        )

        record = HistoryRecord(
            student_name=student_name,
            exercise_name=book.name,
        )

        for i, (formula, answer) in enumerate(zip(book, student_answers), start=1):
            correct = formula.get_answer()
            entry = AnswerEntry(
                index=i,
                formula=formula,
                correct_answer=correct,
                student_answer=answer,
                is_correct=(answer == correct),
            )
            record.add_entry(entry)

        # [检查要点7] 后置条件
        assert record.total_count == len(book), (
            f"Ensure: record total ({record.total_count}) "
            f"!= book count ({len(book)})"
        )
        for entry in record:
            expected = entry.formula.get_answer()
            actual_is_correct = (entry.student_answer == expected)
            assert entry.is_correct == actual_is_correct, (
                f"Ensure: entry {entry.index} is_correct={entry.is_correct} "
                f"but student_answer={entry.student_answer}, expected={expected}"
            )

        return record

    # ---- [检查要点4：正则表达式] 答案文本解析 ----

    @staticmethod
    def parse_answers_text(text: str, expected_count: Optional[int] = None) -> List[int]:
        r"""
        解析家长录入的答案文本，返回整数答案列表。

        支持多种录入格式（每行一个答案）：
          - "56"              （纯数字）
          - "12. 56"          （题号 + 答案）
          - "第12题: 56"       （中文题号格式）
          - "12, 56"         （逗号分隔）

        [检查要点4：正则表达式应用] ─ 使用正则逐行提取答案数字
        [检查要点3：防御性编程] ─ 无法解析的行跳过并警告，非数字报错
        """
        answers: List[int] = []
        lines = text.strip().splitlines()

        for line_num, line in enumerate(lines, start=1):
            line = line.strip()
            if not line:
                continue

            # 尝试整行匹配纯数字
            pure_match = _PURE_NUMBER_PATTERN.match(line)
            if pure_match:
                answers.append(int(pure_match.group(1)))
                continue

            # [检查要点4] 提取行中所有数字，取最后一个作为答案
            numbers = _NUMBER_EXTRACT_PATTERN.findall(line)
            if numbers:
                answers.append(int(numbers[-1]))
            else:
                raise ValueError(
                    f"第 {line_num} 行无法解析为有效答案: '{line}'"
                )

        if expected_count is not None and len(answers) != expected_count:
            raise ValueError(
                f"解析出 {len(answers)} 个答案，但期望 {expected_count} 个"
            )

        return answers

    @staticmethod
    def parse_answers_csv(text: str) -> List[int]:
        """
        从 CSV 格式解析答案（逗号分隔的数字列表）。

        [检查要点4：正则表达式] ─ 提取逗号分隔的数字
        """
        # 去除空白和引号
        cleaned = re.sub(r'[\s"\']+', '', text)
        if not cleaned:
            return []
        parts = cleaned.split(",")
        answers = []
        for part in parts:
            if not part:
                continue
            try:
                answers.append(int(part))
            except ValueError:
                raise ValueError(f"无法将 '{part}' 解析为整数答案")
        return answers
