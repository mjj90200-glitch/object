"""
================================================================================
Formula ADT 单元测试 ─ 覆盖构造、解析、契约边界、正则表达式
================================================================================
"""
import pytest
from src.models.formula import Formula


class TestFormulaConstruction:
    """测试 Formula 构造与契约式编程。"""

    def test_valid_addition(self):
        """合法加法: 45 + 23 = 68"""
        f = Formula(45, 23, "+")
        assert f.operand_a == 45
        assert f.operand_b == 23
        assert f.operator == "+"
        assert f.get_answer() == 68

    def test_valid_subtraction(self):
        """合法减法: 67 - 15 = 52"""
        f = Formula(67, 15, "-")
        assert f.get_answer() == 52

    def test_boundary_addition_100(self):
        """边界: 100 + 0 = 100 (上限)"""
        f = Formula(100, 0, "+")
        assert f.get_answer() == 100

    def test_boundary_subtraction_0(self):
        """边界: 50 - 50 = 0 (下限)"""
        f = Formula(50, 50, "-")
        assert f.get_answer() == 0

    def test_boundary_subtraction_100(self):
        """边界: 100 - 100 = 0"""
        f = Formula(100, 100, "-")
        assert f.get_answer() == 0

    # ---- [检查要点7] 契约式编程：前置条件违反测试 ----

    def test_precondition_addition_exceeds_100(self):
        """违反前置条件: 80 + 30 = 110 > 100"""
        with pytest.raises(AssertionError, match="> 100"):
            Formula(80, 30, "+")

    def test_precondition_subtraction_negative(self):
        """违反前置条件: 10 - 30 = -20 < 0"""
        with pytest.raises(AssertionError, match="< 0"):
            Formula(10, 30, "-")

    def test_precondition_invalid_operator(self):
        """违反前置条件: 非法运算符 '*'"""
        with pytest.raises(AssertionError, match="operator"):
            Formula(10, 5, "*")

    def test_precondition_operand_too_large(self):
        """违反前置条件: 操作数 > 100"""
        with pytest.raises(AssertionError, match="operand_a"):
            Formula(150, 10, "+")

    def test_precondition_operand_negative(self):
        """违反前置条件: 操作数为负数"""
        with pytest.raises(AssertionError, match="operand_a"):
            Formula(-5, 10, "+")

    def test_str_format(self):
        """格式化输出"""
        f = Formula(45, 23, "+")
        assert str(f) == "45 + 23 = "

    def test_is_valid(self):
        """is_valid 方法"""
        assert Formula(10, 5, "+").is_valid() is True
        # 由于 frozen=True 和 __post_init__ 断言，无效对象无法构造
        # is_valid 主要用于检查从外部数据构造的对象
        assert Formula(10, 5, "+").is_valid() is True


class TestFormulaParsing:
    """[检查要点4] 正则表达式解析测试。"""

    def test_parse_simple_addition(self):
        """解析 '45 + 23'"""
        f = Formula.from_string("45 + 23")
        assert f.operand_a == 45
        assert f.operator == "+"
        assert f.operand_b == 23

    def test_parse_simple_subtraction(self):
        """解析 '67 - 15'"""
        f = Formula.from_string("67 - 15")
        assert f.operand_a == 67
        assert f.operator == "-"
        assert f.operand_b == 15

    def test_parse_with_extra_spaces(self):
        """解析带多余空格的算式 '  12  +  34  '"""
        f = Formula.from_string("  12  +  34  ")
        assert f.operand_a == 12
        assert f.operand_b == 34

    def test_parse_invalid_format(self):
        """非法格式应抛出 ValueError"""
        with pytest.raises(ValueError, match="无法解析算式"):
            Formula.from_string("hello world")

    def test_parse_empty_string(self):
        """空字符串抛出异常"""
        with pytest.raises(ValueError, match="无法解析算式"):
            Formula.from_string("")

    def test_parse_multiplication(self):
        """乘法运算符不被支持"""
        with pytest.raises(ValueError, match="无法解析算式"):
            Formula.from_string("3 × 4")

    def test_from_csv_row_valid(self):
        """CSV行数据构造"""
        f = Formula.from_csv_row("45", "23", "+")
        assert f.get_answer() == 68

    def test_from_csv_row_invalid(self):
        """CSV行非数字抛出异常"""
        with pytest.raises(ValueError, match="非数字操作数"):
            Formula.from_csv_row("abc", "23", "+")

    def test_to_csv_row(self):
        """导出为CSV行"""
        f = Formula(45, 23, "+")
        assert f.to_csv_row() == "45,+,23"
