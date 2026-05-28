"""
================================================================================
[检查要点5：数据建模与数据结构] ─ Formula (算式) 不可变值对象
[检查要点7：契约式编程] ─ 构造时 assert 确保数据合法性

Formula 是系统的核心 ADT（抽象数据类型），代表一道算术题。
- 不可变对象 (frozen=True)：创建后无法修改，保证线程安全与数据一致性
- 封装：通过 get_answer() 和 __str__() 暴露行为，隐藏内部表示
================================================================================
"""
from dataclasses import dataclass
import re

# [检查要点4：正则表达式] ─ 预编译算式校验正则，格式如 "45 + 23" 或 "67 - 15"
_FORMULA_PATTERN = re.compile(
    r"^\s*(?P<a>\d{1,3})\s*(?P<op>[+\-])\s*(?P<b>\d{1,3})\s*$"
)


@dataclass(frozen=True)
class Formula:
    """
    不可变值对象 ─ 代表一道算术题。

    [检查要点7：契约式编程]
    - 前置条件: operand_a ∈ [0, 100], operand_b ∈ [0, 100]
    - 前置条件: operator 为 '+' 或 '-'
    - 后置条件: 加法时 a + b ≤ 100, 减法时 a - b ≥ 0
    """

    operand_a: int
    operand_b: int
    operator: str       # "+" 或 "-"

    def __post_init__(self):
        """构造后立即执行契约检查。"""
        # [检查要点7] 前置条件：操作数范围
        assert 0 <= self.operand_a <= 100, \
            f"Require: operand_a={self.operand_a} not in [0, 100]"
        assert 0 <= self.operand_b <= 100, \
            f"Require: operand_b={self.operand_b} not in [0, 100]"
        # [检查要点7] 前置条件：运算符合法
        assert self.operator in ("+", "-"), \
            f"Require: operator='{self.operator}' not in ['+', '-']"
        # [检查要点7] 后置条件：运算结果合法
        answer = self.get_answer()
        if self.operator == "+":
            assert answer <= 100, \
                f"Ensure: {self.operand_a}+{self.operand_b}={answer} > 100"
        else:
            assert answer >= 0, \
                f"Ensure: {self.operand_a}-{self.operand_b}={answer} < 0"

    def __str__(self) -> str:
        """格式化输出，如 '45 + 23 = '"""
        return f"{self.operand_a} {self.operator} {self.operand_b} = "

    def get_answer(self) -> int:
        """根据运算符计算正确答案。"""
        if self.operator == "+":
            return self.operand_a + self.operand_b
        return self.operand_a - self.operand_b

    # ---- [检查要点4：正则表达式] 解析方法 ----

    @classmethod
    def from_string(cls, text: str) -> "Formula":
        """
        从字符串解析算式，如 "45 + 23" → Formula(45, 23, "+")。

        [检查要点4：正则表达式应用] ─ 使用预编译正则提取操作数和运算符
        [检查要点3：防御性编程] ─ 解析失败时抛出明确异常
        """
        match = _FORMULA_PATTERN.match(text.strip())
        if not match:
            raise ValueError(
                f"无法解析算式: '{text}'，"
                f"期望格式: '<数字> <+或-> <数字>'，如 '45 + 23'"
            )
        return cls(
            operand_a=int(match.group("a")),
            operand_b=int(match.group("b")),
            operator=match.group("op"),
        )

    @classmethod
    def from_csv_row(cls, a_str: str, b_str: str, op: str) -> "Formula":
        """
        从 CSV 行数据构造 Formula。

        [检查要点3：防御性编程] ─ 捕获非数字输入并给出清晰错误信息
        """
        try:
            a = int(a_str.strip())
            b = int(b_str.strip())
        except ValueError as e:
            raise ValueError(
                f"CSV 行包含非数字操作数: a='{a_str}', b='{b_str}'"
            ) from e
        op = op.strip()
        return cls(operand_a=a, operand_b=b, operator=op)

    def to_csv_row(self) -> str:
        """导出为 CSV 行（不含答案）。"""
        return f"{self.operand_a},{self.operator},{self.operand_b}"

    def is_valid(self) -> bool:
        """验证算式合法性（用于从外部数据构造后的检查）。"""
        try:
            self.__post_init__()
            return True
        except AssertionError:
            return False
