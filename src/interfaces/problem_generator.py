"""
================================================================================
【面向对象概念：接口隔离原则 ISP & 依赖倒转原则 DIP】
================================================================================
IProblemGenerator 是一个抽象基类(接口)，它定义了"题目生成"这一行为的契约。

接口隔离原则(ISP)：
  - 这个接口只包含两个抽象方法：generate() 和 get_operator_symbol()
  - 接口足够小且专注，不强迫实现类依赖它们不需要的方法
  - 如果未来需要"只读题库生成器"，它可以实现另一个接口，不受此接口约束

依赖倒转原则(DIP)：
  - 高层模块(GeneratorContext)只依赖这个抽象接口，而不依赖具体策略类
  - 低层模块(AdditionStrategy, SubtractionStrategy)实现这个接口
  - 两者都依赖于抽象(IProblemGenerator)，这就是"倒转"的含义

【抽象类与接口的定义方式】:
  - 使用 Python 的 ABC (Abstract Base Class) + @abstractmethod 装饰器
  - 继承 ABC 使该类无法被直接实例化
  - @abstractmethod 强制子类必须实现被标记的方法，否则子类也无法实例化
================================================================================
"""
from abc import ABC, abstractmethod

from src.models.math_problem import MathProblem


class IProblemGenerator(ABC):
    """
    题目生成策略的抽象接口。

    【为什么用抽象基类而非具体类？】
      如果直接写一个 ProblemGenerator 类并在其中用 if/else 判断加减法，
      那么每增加一种运算(乘法、除法)就要修改原有代码，违反开闭原则(OCP)。
      使用抽象接口后，新增运算只需新增一个实现类，无需修改现有代码。

    【继承】: 所有具体策略类(AdditionStrategy, SubtractionStrategy)都继承此接口，
             这是 "is-a" 关系 ─ 每一个具体策略都是一个 IProblemGenerator。
    """

    @abstractmethod
    def generate(self) -> MathProblem:
        """
        生成一道算术题。

        @abstractmethod 强制所有子类必须实现此方法。
        这是多态的基础 ─ 调用方无需知道具体策略类型，只需调用 generate()。
        """

    @abstractmethod
    def get_operator_symbol(self) -> str:
        """返回运算符符号，如 '+' 或 '-'。"""
