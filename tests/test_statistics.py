"""
================================================================================
[检查要点5] StatisticsAnalyzer 统计分析 + ErrorReviewGenerator 错题重练测试
================================================================================
"""
import pytest
from src.models.exercise_book import ExerciseBook
from src.models.formula import Formula
from src.models.history_record import HistoryRecord
from src.services.grader import Grader
from src.services.statistics_analyzer import StatisticsAnalyzer
from src.services.error_review import ErrorReviewGenerator


class TestStatisticsAnalyzer:
    """统计分析器测试。"""

    @pytest.fixture
    def records(self):
        """构造多条历史记录用于分析"""
        grader = Grader()

        book1 = ExerciseBook("练习一", "addition")
        book1.add(Formula(10, 5, "+"))
        book1.add(Formula(45, 23, "+"))
        book1.add(Formula(80, 20, "+"))

        book2 = ExerciseBook("练习二", "subtraction")
        book2.add(Formula(50, 30, "-"))
        book2.add(Formula(90, 40, "-"))
        book2.add(Formula(100, 50, "-"))
        book2.add(Formula(60, 10, "-"))

        r1 = grader.grade(book1, [15, 68, 100], student_name="小明")  # 正确3/3=100%
        r2 = grader.grade(book2, [20, 999, 999, 50], student_name="小明")  # 正确2/4=50%
        return [r1, r2]

    def test_analyze_by_student(self, records):
        """按学生分组分析"""
        analyzer = StatisticsAnalyzer()
        stats_map = analyzer.analyze(records)

        assert "小明" in stats_map
        stats = stats_map["小明"]
        assert stats.total_exercises == 2
        assert stats.total_wrong == 2  # r2错2道
        assert 70 < stats.avg_score < 80  # (100+50)/2 = 75

    def test_find_weakest_exercise(self, records):
        """找到得分最低的练习"""
        analyzer = StatisticsAnalyzer()
        weakest = analyzer.find_weakest_exercise(records, student_name="小明")
        assert weakest is not None
        assert weakest.score_percent == 50.0

    def test_get_wrong_by_operator(self, records):
        """按运算符统计错题"""
        analyzer = StatisticsAnalyzer()
        wrong_by_op = analyzer.get_wrong_formulas_by_operator(records)
        assert "-" in wrong_by_op
        assert wrong_by_op["-"] == 2  # r2的减法错了2道

    def test_get_score_trend(self, records):
        """成绩趋势"""
        analyzer = StatisticsAnalyzer()
        trend = analyzer.get_score_trend(records)
        assert len(trend) == 2
        assert trend[0]["score"] == 100.0
        assert trend[1]["score"] == 50.0


class TestErrorReviewGenerator:
    """错题重练生成器测试。"""

    @pytest.fixture
    def records(self):
        grader = Grader()

        book1 = ExerciseBook("练习一", "mixed")
        book1.add(Formula(10, 5, "+"))    # 答案=15
        book1.add(Formula(80, 30, "-"))   # 答案=50
        book1.add(Formula(45, 23, "+"))   # 答案=68

        book2 = ExerciseBook("练习二", "mixed")
        book2.add(Formula(90, 60, "-"))   # 答案=30
        book2.add(Formula(100, 0, "+"))   # 答案=100
        book2.add(Formula(70, 40, "-"))   # 答案=30

        r1 = grader.grade(book1, [15, 999, 68], student_name="小明")   # 错第2题
        r2 = grader.grade(book2, [999, 100, 30], student_name="小明")  # 错第1题
        return [r1, r2]

    def test_generate_from_single_record(self, records):
        """从单次记录生成错题集"""
        gen = ErrorReviewGenerator()
        review = gen.generate_from_record(records[0])
        assert len(review) == 1  # 只有第2题错了
        assert str(list(review)[0]) == str(Formula(80, 30, "-"))

    def test_generate_merged_review(self, records):
        """合并多次记录的错题"""
        gen = ErrorReviewGenerator()
        review = gen.generate_from_records(records, student_name="小明")
        assert len(review) == 2  # 两道不同的错题

    def test_generate_from_weakest(self, records):
        """从最差练习生成错题"""
        gen = ErrorReviewGenerator()
        review = gen.generate_from_weakest(records, student_name="小明")
        assert review is not None
        assert len(review) == 1  # 两个记录错题数一样，取第一个

    def test_precondition_empty_records(self):
        """空记录列表抛出异常"""
        gen = ErrorReviewGenerator()
        with pytest.raises(ValueError, match="空"):
            gen.generate_from_records([])

    def test_postcondition_all_wrong_in_source(self, records):
        """后置条件: 错题集中的题在原记录中都是答错的"""
        gen = ErrorReviewGenerator()
        review = gen.generate_from_records(records, student_name="小明")
        for formula in review:
            found = False
            for record in records:
                for entry in record.wrong_entries:
                    if str(formula) == str(entry.formula):
                        found = True
            assert found, f"Formula {formula} not found in source wrong entries"
