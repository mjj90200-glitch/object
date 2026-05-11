"""
================================================================================
【面向对象概念：策略模式 Strategy Pattern & 里氏代换原则 LSP】
================================================================================
AdditionStrategy 是策略模式中的"具体策略"角色。

策略模式的结构：
  - Context (GeneratorContext) ─── 持有策略引用，调用 generate()
  - Strategy (IProblemGenerator) ─ 抽象接口
  - ConcreteStrategy (AdditionStrategy) ─ 具体实现

里氏代换原则(LSP)：
  AdditionStrategy 可以替换任何使用 IProblemGenerator 的地方，程序行为不会异常。
  例如：context.set_strategy(AdditionStrategy()) 换成 SubtractionStrategy()
  都能正常运行，返回值都满足 MathProblem 的约定。

开闭原则(OCP)：
  如果要新增乘法运算，只需新建 MultiplicationStrategy 类实现 IProblemGenerator。
  本文件完全不需要修改 ─ 对修改关闭，对扩展开放。
================================================================================
"""
import random

from src.interfaces.problem_generator import IProblemGenerator
from src.models.math_problem import MathProblem


class AdditionStrategy(IProblemGenerator):
    """
    加法题目生成策略：保证 a + b ≤ 100。

    【继承 + 多态】:
      - 继承 IProblemGenerator，获得"题目生成器"的类型身份
      - 重写 generate() 提供具体的加法生成算法
      - 调用方通过 IProblemGenerator 接口调用，不感知这是在执行加法

    【单一职责 SRP】:
      这个类只有一个变化原因 ─ 加法题目的生成规则变了。
      文件写入、终端交互等其他职责的变化不会影响这个类。
    """

    def generate(self) -> MathProblem:
        # 先随机左操作数 a ∈ [0, 100]
        a = random.randint(0, 100)
        # 右操作数 b 的范围受限于 100 - a，保证 a + b ≤ 100
        b = random.randint(0, 100 - a)
        return MathProblem(operand_a=a, operand_b=b, operator_symbol=self.get_operator_symbol())

    def get_operator_symbol(self) -> str:
        return "+"
