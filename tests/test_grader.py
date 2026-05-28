"""
================================================================================
Grader 判题器单元测试 ─ 覆盖判题逻辑、答案解析、正则表达式、契约边界
================================================================================
"""
import pytest
from src.models.exercise_book import ExerciseBook
from src.models.formula import Formula
from src.services.grader import Grader


class TestGraderCore:
    """核心判题逻辑测试。"""

    def test_all_correct(self):
        """全部答对的情况。"""
        book = ExerciseBook("测试习题集", "mixed")
        book.add(Formula(10, 5, "+"))
        book.add(Formula(80, 30, "-"))
        book.add(Formula(45, 23, "+"))

        grader = Grader()
        record = grader.grade(book, [15, 50, 68], student_name="小明")

        assert record.total_count == 3
        assert record.correct_count == 3
        assert record.wrong_count == 0
        assert record.score_percent == 100.0

    def test_all_wrong(self):
        """全部答错的情况。"""
        book = ExerciseBook("测试", "mixed")
        book.add(Formula(10, 5, "+"))
        book.add(Formula(20, 10, "-"))

        grader = Grader()
        record = grader.grade(book, [999, 0], student_name="小明")

        assert record.total_count == 2
        assert record.correct_count == 0
        assert record.wrong_count == 2
        assert record.score_percent == 0.0

    def test_mixed_results(self):
        """部分正确、部分错误。"""
        book = ExerciseBook("测试", "mixed")
        book.add(Formula(10, 5, "+"))    # 答案=15
        book.add(Formula(80, 30, "-"))   # 答案=50
        book.add(Formula(45, 23, "+"))   # 答案=68
        book.add(Formula(90, 60, "-"))   # 答案=30

        grader = Grader()
        record = grader.grade(book, [15, 999, 68, 30], student_name="小红")

        assert record.total_count == 4
        assert record.correct_count == 3
        assert record.wrong_count == 1
        assert 70 < record.score_percent < 80   # 3/4 = 75%

    # ---- [检查要点7] 契约式编程 ----

    def test_precondition_empty_book(self):
        """前置条件: 空习题集应报错"""
        grader = Grader()
        book = ExerciseBook("空的", "mixed")
        with pytest.raises(AssertionError, match="must not be empty"):
            grader.grade(book, [], student_name="小明")

    def test_precondition_answer_count_mismatch(self):
        """前置条件: 答案数量与题目数不一致"""
        grader = Grader()
        book = ExerciseBook("测试", "mixed")
        book.add(Formula(10, 5, "+"))
        with pytest.raises(AssertionError, match="answers count"):
            grader.grade(book, [15, 999], student_name="小明")

    def test_postcondition_record_total(self):
        """后置条件: 记录总数等于题目数"""
        book = ExerciseBook("测试", "mixed")
        for _ in range(5):
            book.add(Formula(10, 5, "+"))

        grader = Grader()
        record = grader.grade(book, [15, 15, 15, 15, 15])
        assert record.total_count == 5

    def test_wrong_entries_collection(self):
        """验证错题收集正确。"""
        book = ExerciseBook("测试", "mixed")
        book.add(Formula(10, 5, "+"))    # 答案=15
        book.add(Formula(80, 30, "-"))   # 答案=50

        grader = Grader()
        record = grader.grade(book, [15, 999])

        wrong = record.wrong_entries
        assert len(wrong) == 1
        assert wrong[0].index == 2
        assert wrong[0].student_answer == 999
        assert wrong[0].correct_answer == 50


class TestAnswerParsing:
    """[检查要点4] 正则表达式答案解析测试。"""

    def test_parse_pure_numbers(self):
        """纯数字解析"""
        text = "15\n50\n68\n30"
        answers = Grader.parse_answers_text(text)
        assert answers == [15, 50, 68, 30]

    def test_parse_with_index_prefix(self):
        """带题号前缀 '12. 56'"""
        text = "1. 15\n2. 50\n3. 68"
        answers = Grader.parse_answers_text(text)
        assert answers == [15, 50, 68]

    def test_parse_chinese_format(self):
        """中文题号格式 '第1题: 56'"""
        text = "第1题: 15\n第2题: 50\n第3题: 68"
        answers = Grader.parse_answers_text(text)
        assert answers == [15, 50, 68]

    def test_parse_mixed_format(self):
        """混合格式"""
        text = "15\n2.50\n第3题:68\n4, 30"
        answers = Grader.parse_answers_text(text)
        assert answers == [15, 50, 68, 30]

    def test_parse_empty_lines(self):
        """含空行的文本"""
        text = "15\n\n50\n\n68"
        answers = Grader.parse_answers_text(text)
        assert answers == [15, 50, 68]

    def test_parse_count_mismatch(self):
        """答案数量不匹配"""
        with pytest.raises(ValueError, match="期望"):
            Grader.parse_answers_text("15\n50", expected_count=5)

    def test_parse_invalid_line(self):
        """无法解析的行"""
        with pytest.raises(ValueError, match="无法解析"):
            Grader.parse_answers_text("hello world")

    def test_parse_csv_answers(self):
        """CSV格式答案解析"""
        answers = Grader.parse_answers_csv("15, 50, 68, 30")
        assert answers == [15, 50, 68, 30]

    def test_parse_csv_with_quotes(self):
        """带引号的CSV答案"""
        answers = Grader.parse_answers_csv('"15","50","68"')
        assert answers == [15, 50, 68]

    def test_parse_csv_invalid(self):
        """非法CSV答案"""
        with pytest.raises(ValueError, match="解析为整数"):
            Grader.parse_answers_csv("15, abc, 68")
