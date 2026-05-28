"""
================================================================================
[检查要点：接口抽象与OCP] ─ IProblemGenerator 题目生成抽象接口

策略模式 + 表驱动编程的基础接口。
所有题目生成策略（加法、减法、混合）都实现此接口。
================================================================================
"""
from abc import ABC, abstractmethod

from src.models.formula import Formula


class IProblemGenerator(ABC):
    """题目生成策略的抽象接口。"""

    @abstractmethod
    def generate(self) -> Formula:
        """生成一道算术题。"""

    @abstractmethod
    def get_operator_symbol(self) -> str:
        """返回运算符符号。"""
