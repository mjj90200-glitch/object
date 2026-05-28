"""
================================================================================
[检查要点7：契约式编程] ─ 减法策略：前置条件保证 a - b ≥ 0
================================================================================
"""
import random

from src.interfaces.problem_generator import IProblemGenerator
from src.models.formula import Formula


class SubtractionStrategy(IProblemGenerator):
    """减法题目生成策略 ─ 保证 a - b ≥ 0（不出现负数）。"""

    def generate(self) -> Formula:
        a = random.randint(0, 100)
        b = random.randint(0, a)
        # [检查要点7] Formula 构造函数自动执行 assert a - b ≥ 0
        return Formula(operand_a=a, operand_b=b, operator="-")

    def get_operator_symbol(self) -> str:
        return "-"
