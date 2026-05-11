import pytest

from src.strategies.addition_strategy import AdditionStrategy
from src.strategies.subtraction_strategy import SubtractionStrategy
from src.interfaces.problem_generator import IProblemGenerator


class TestAdditionStrategy:
    def setup_method(self):
        self.strategy = AdditionStrategy()

    def test_implements_interface(self):
        assert isinstance(self.strategy, IProblemGenerator)

    def test_operator_symbol(self):
        assert self.strategy.get_operator_symbol() == "+"

    def test_sum_never_exceeds_100(self):
        for _ in range(500):
            problem = self.strategy.generate()
            assert problem.operand_a + problem.operand_b <= 100

    def test_operands_non_negative(self):
        for _ in range(200):
            problem = self.strategy.generate()
            assert problem.operand_a >= 0
            assert problem.operand_b >= 0

    def test_operands_within_100(self):
        for _ in range(200):
            problem = self.strategy.generate()
            assert 0 <= problem.operand_a <= 100
            assert 0 <= problem.operand_b <= 100

    def test_generates_varied_problems(self):
        problems = {self.strategy.generate() for _ in range(50)}
        assert len(problems) > 1


class TestSubtractionStrategy:
    def setup_method(self):
        self.strategy = SubtractionStrategy()

    def test_implements_interface(self):
        assert isinstance(self.strategy, IProblemGenerator)

    def test_operator_symbol(self):
        assert self.strategy.get_operator_symbol() == "-"

    def test_result_never_negative(self):
        for _ in range(500):
            problem = self.strategy.generate()
            assert problem.operand_a - problem.operand_b >= 0

    def test_operands_non_negative(self):
        for _ in range(200):
            problem = self.strategy.generate()
            assert problem.operand_a >= 0
            assert problem.operand_b >= 0

    def test_operands_within_100(self):
        for _ in range(200):
            problem = self.strategy.generate()
            assert 0 <= problem.operand_a <= 100
            assert 0 <= problem.operand_b <= 100

    def test_lsp_substitution(self):
        """Liskov Substitution: subtraction strategy must work wherever IProblemGenerator is expected."""
        strategy: IProblemGenerator = SubtractionStrategy()
        problem = strategy.generate()
        assert strategy.get_operator_symbol() == "-"
        assert problem.get_answer() >= 0
