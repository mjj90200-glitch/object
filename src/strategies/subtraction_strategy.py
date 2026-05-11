"""
================================================================================
【面向对象概念：策略模式 + 里氏代换原则 LSP + 开闭原则 OCP】
================================================================================
SubtractionStrategy 与 AdditionStrategy 互为"兄弟类"，都实现同一接口。

多态的真正价值：
  GeneratorContext 调用 strategy.generate() 时，实际执行的是加法还是减法？
  Context 不知道，也不需知道 ─ 这正是多态的核心：
  "调用方只关心接口契约，不关心具体实现"

对比"反模式"(不看OOP的写法)：
  ```python
  def generate_problem(mode):     # 用 if/else 判断类型 ─ 违反 OCP
      if mode == "add": ...
      elif mode == "sub": ...
      elif mode == "mul": ...     # 每次新增都要改这个函数!
  ```
  使用策略模式后，新增运算 = 新增一个类，现有代码零修改。
================================================================================
"""
import random

from src.interfaces.problem_generator import IProblemGenerator
from src.models.math_problem import MathProblem


class SubtractionStrategy(IProblemGenerator):
    """
    减法题目生成策略：保证 a - b ≥ 0 (不出现负数)。

    【里氏代换 LSP 验证】:
      测试文件 test_strategies.py::test_lsp_substitution 专门验证：
      将 SubtractionStrategy 赋值给 IProblemGenerator 类型的变量后，
      其行为完全符合基类契约 ─ generate() 返回合法的 MathProblem，
      答案不会为负数，格式化输出正确。

    【封装】:
      生成算法的细节 (随机数范围、边界保证) 被封装在类内部。
      外部调用方只需要调用 generate()，不需要知道算法细节。
    """

    def generate(self) -> MathProblem:
        # 先随机被减数 a ∈ [0, 100]
        a = random.randint(0, 100)
        # 减数 b ∈ [0, a]，保证 a - b ≥ 0
        b = random.randint(0, a)
        return MathProblem(operand_a=a, operand_b=b, operator_symbol=self.get_operator_symbol())

    def get_operator_symbol(self) -> str:
        return "-"
