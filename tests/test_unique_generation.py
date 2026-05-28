"""
================================================================================
去重逻辑测试 ─ 使用新的 Formula 和 ProblemGenerator API
================================================================================
"""
import pytest

from src.services.problem_generator import ProblemGenerator


class TestUniqueGeneration:
    """唯一性生成测试。"""

    @pytest.fixture
    def generator(self):
        return ProblemGenerator()

    def test_unique_batch_has_no_duplicates(self, generator):
        """加法去重：无重复题目"""
        book = generator.generate_exercise_book(count=50, problem_type="addition")
        problem_strings = [str(f) for f in book]
        assert len(problem_strings) == len(set(problem_strings))

    def test_mixed_batch_has_no_duplicates(self, generator):
        """混合去重：无重复题目"""
        book = generator.generate_exercise_book(count=100, problem_type="mixed")
        problem_strings = [str(f) for f in book]
        assert len(problem_strings) == len(set(problem_strings))
        assert len(book) == 100

    def test_addition_respects_constraints(self, generator):
        """后置条件：所有加法题 a + b ≤ 100"""
        book = generator.generate_exercise_book(count=50, problem_type="addition")
        for f in book:
            assert f.operand_a + f.operand_b <= 100
            assert f.get_answer() <= 100

    def test_subtraction_respects_constraints(self, generator):
        """后置条件：所有减法题 a - b ≥ 0"""
        book = generator.generate_exercise_book(count=50, problem_type="subtraction")
        for f in book:
            assert f.operand_a - f.operand_b >= 0
            assert f.get_answer() >= 0

    def test_mixed_respects_constraints(self, generator):
        """后置条件：混合题各类型都合法"""
        book = generator.generate_exercise_book(count=50, problem_type="mixed")
        for f in book:
            if f.operator == "+":
                assert f.operand_a + f.operand_b <= 100
            else:
                assert f.operand_a - f.operand_b >= 0

    def test_cannot_exceed_possible_combinations(self):
        """当需要数量超出可能组合时，应抛出异常。"""
        # 使用小范围参数测试
        gen = ProblemGenerator()
        # 尝试生成大量不重复题目，但将最大尝试次数设小
        gen.MAX_GENERATION_ATTEMPTS = 10
        with pytest.raises(RuntimeError, match="无法在"):
            gen.generate_exercise_book(count=10000, problem_type="addition")
