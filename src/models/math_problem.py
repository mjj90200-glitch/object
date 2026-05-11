"""
================================================================================
【面向对象概念：抽象数据类型 ADT】
================================================================================
MathProblem 是一个 不可变(frozen) 的抽象数据类型，它将"一道算术题"这一领域概念
封装为一个独立的值对象(Value Object)。

ADT 的核心特征：
  1. 数据与操作封装在一起 —— 操作数(a,b)、运算符、答案计算都在同一个类中
  2. 隐藏内部表示 —— 使用 dataclass 的 frozen=True 保证不可变，外界无法修改
  3. 通过方法暴露行为 —— get_answer() 和 __str__() 是唯一对外暴露的操作接口
  4. 不依赖任何具体实现 —— MathProblem 是纯数据模型，不依赖任何外部类

封装体现：属性都是私有的(dataclass 默认 public，但 frozen=True 保证了只读)，
         外界只能通过 __str__() 获取格式化输出，通过 get_answer() 获取答案。
         如果未来要改变内部表示（如把 int 改成 Fraction），只需修改这个类。
================================================================================
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class MathProblem:
    """
    不可变值对象 —— 代表一道算术题。

    【多态】: 通过 operator_symbol 字段实现运算符的多态行为 ─
              同一个 get_answer() 方法根据不同的运算符执行不同的运算。
              这是一种"以数据代替子类化"的轻量级多态。

    【封装】: frozen=True 使得对象创建后不可修改，外部代码无法意外篡改题目数据，
              这保证了题目在生成、传递、存储全过程中的一致性。
    """

    operand_a: int          # 左操作数
    operand_b: int          # 右操作数
    operator_symbol: str    # 运算符: "+" 或 "-"

    def __str__(self) -> str:
        """格式化输出，如 '45 + 23 = ' —— 小学生可直接阅读的格式。"""
        return f"{self.operand_a} {self.operator_symbol} {self.operand_b} = "

    def get_answer(self) -> int:
        """
        根据运算符动态计算答案。

        【多态体现】: 同一个方法名，根据 operator_symbol 的值执行不同运算。
                      这是"参数化多态"，避免为加法和减法分别创建子类。
        """
        if self.operator_symbol == "+":
            return self.operand_a + self.operand_b
        if self.operator_symbol == "-":
            return self.operand_a - self.operand_b
        raise ValueError(f"Unsupported operator: {self.operator_symbol}")
