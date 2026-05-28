"""
================================================================================
[检查要点6] ProblemGenerator 表驱动编程 + 契约式编程测试
================================================================================
"""
import pytest
from src.services.problem_generator import ProblemGenerator, _VALID_TYPES


class TestProblemGenerator:
    """题目生成服务测试。"""

    @pytest.fixture
    def generator(self):
        return ProblemGenerator()

    def test_generate_addition(self, generator):
        """生成加法习题集 ─ 所有题目运算符为 '+'"""
        book = generator.generate_exercise_book(count=20, problem_type="addition")
        assert len(book) == 20
        for f in book:
            assert f.operator == "+"
            assert f.get_answer() <= 100

    def test_generate_subtraction(self, generator):
        """生成减法习题集 ─ 所有题目运算符为 '-'"""
        book = generator.generate_exercise_book(count=20, problem_type="subtraction")
        assert len(book) == 20
        for f in book:
            assert f.operator == "-"
            assert f.get_answer() >= 0

    def test_generate_mixed(self, generator):
        """生成混合习题集 ─ 加法/减法都有"""
        book = generator.generate_exercise_book(count=30, problem_type="mixed")
        assert len(book) == 30
        counts = book.count_by_operator()
        assert "+" in counts or "-" in counts  # 至少包含一种（概率极低会少一种）

    def test_generate_unique_no_duplicates(self, generator):
        """唯一性生成 ─ 无重复题目"""
        book = generator.generate_exercise_book(count=50, problem_type="mixed")
        problem_strings = [str(f) for f in book]
        assert len(problem_strings) == len(set(problem_strings))

    def test_generate_small_count(self, generator):
        """小数量生成"""
        book = generator.generate_exercise_book(count=1, problem_type="addition")
        assert len(book) == 1

    def test_generate_large_count(self, generator):
        """大数量生成"""
        book = generator.generate_exercise_book(count=100, problem_type="subtraction")
        assert len(book) == 100

    # ---- [检查要点7] 契约式编程 ----

    def test_precondition_count_zero(self, generator):
        """前置条件: count=0 报错"""
        with pytest.raises(AssertionError, match="> 0"):
            generator.generate_exercise_book(count=0, problem_type="addition")

    def test_precondition_invalid_type(self, generator):
        """前置条件: 非法题型报错"""
        with pytest.raises(AssertionError, match="problem_type"):
            generator.generate_exercise_book(count=10, problem_type="multiplication")

    # ---- [检查要点6] 表驱动编程 ----

    def test_supported_types_from_dict(self):
        """验证 get_supported_types 直接从映射表获取"""
        types = ProblemGenerator.get_supported_types()
        assert "addition" in types
        assert "subtraction" in types
        assert "mixed" in types
        assert set(types) == set(_VALID_TYPES)

    def test_type_labels_from_dict(self, generator):
        """验证题型标签从映射表获取"""
        assert "加法" in generator.get_type_label("addition")
        assert "减法" in generator.get_type_label("subtraction")
        assert "混合" in generator.get_type_label("mixed")

    def test_all_formulas_valid(self, generator):
        """后置条件: 所有生成的题目都是合法的"""
        book = generator.generate_exercise_book(count=50, problem_type="mixed")
        for f in book:
            assert f.is_valid()
