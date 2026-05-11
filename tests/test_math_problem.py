import pytest

from src.models.math_problem import MathProblem


class TestMathProblem:
    def test_addition_formatting(self):
        problem = MathProblem(45, 23, "+")
        assert str(problem) == "45 + 23 = "

    def test_subtraction_formatting(self):
        problem = MathProblem(89, 14, "-")
        assert str(problem) == "89 - 14 = "

    def test_addition_answer(self):
        problem = MathProblem(45, 23, "+")
        assert problem.get_answer() == 68

    def test_subtraction_answer(self):
        problem = MathProblem(89, 14, "-")
        assert problem.get_answer() == 75

    def test_immutability(self):
        problem = MathProblem(10, 5, "+")
        with pytest.raises(Exception):
            problem.operand_a = 20

    def test_unsupported_operator_raises(self):
        problem = MathProblem(10, 5, "*")
        with pytest.raises(ValueError, match="Unsupported operator"):
            problem.get_answer()
