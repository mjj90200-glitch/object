import random

from src.interfaces.problem_generator import IProblemGenerator
from src.models.math_problem import MathProblem


class AdditionStrategy(IProblemGenerator):
    """Generates addition problems where a + b <= 100."""

    def generate(self) -> MathProblem:
        a = random.randint(0, 100)
        b = random.randint(0, 100 - a)
        return MathProblem(operand_a=a, operand_b=b, operator_symbol=self.get_operator_symbol())

    def get_operator_symbol(self) -> str:
        return "+"
