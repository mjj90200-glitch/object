"""
================================================================================
[检查要点6：表驱动编程] ─ ProblemGenerator 使用字典映射替代 if-else

通过字典将题型名称映射到对应的策略创建函数，避免繁琐的 if/elif 链。
新增题型只需在字典中加一行，无需修改 generate_batch() 等核心方法。

[检查要点7：契约式编程] ─ 生成时 assert 数量合法
================================================================================
"""
import random
from typing import Callable, Dict, List

from src.interfaces.problem_generator import IProblemGenerator
from src.strategies.addition_strategy import AdditionStrategy
from src.strategies.subtraction_strategy import SubtractionStrategy
from src.models.exercise_book import ExerciseBook
from src.models.formula import Formula

# [检查要点6：表驱动编程]
# 题型 → 策略工厂函数的映射表，替代 if/elif 分支
_STRATEGY_FACTORY: Dict[str, Callable[[], IProblemGenerator]] = {
    "addition":     AdditionStrategy,
    "subtraction":  SubtractionStrategy,
}

# [检查要点6：表驱动编程]
# 题型 → 人性化描述映射
_TYPE_LABELS: Dict[str, str] = {
    "addition":     "加法练习题",
    "subtraction":  "减法练习题",
    "mixed":        "加减混合练习题",
}

# 有效题型集合
_VALID_TYPES = frozenset(["addition", "subtraction", "mixed"])


class ProblemGenerator:
    """
    题目生成服务 ─ 编排策略生成习题集。

    [检查要点6：表驱动编程]
    使用 _STRATEGY_FACTORY 字典查找对应的策略类，
    替代了 if type == "addition": ... elif type == "subtraction": ...
    """

    MAX_GENERATION_ATTEMPTS = 5000

    def generate_exercise_book(
        self,
        count: int,
        problem_type: str,
        ensure_unique: bool = True,
    ) -> ExerciseBook:
        """
        生成指定题型、指定数量的习题集。

        [检查要点7：契约式编程]
        - 前置: count > 0, problem_type 是合法值
        - 后置: 返回的 ExerciseBook 包含 count 道合法题目

        [检查要点3：防御性编程] ─ 非法题型立即抛出明确错误
        """
        # [检查要点7] 前置条件
        assert count > 0, f"Require: count={count} must be > 0"
        assert problem_type in _VALID_TYPES, \
            f"Require: problem_type='{problem_type}' not in {_VALID_TYPES}"

        book = ExerciseBook(
            name=_TYPE_LABELS.get(problem_type, "习题集"),
            problem_type=problem_type,
        )

        if problem_type == "mixed":
            self._generate_mixed(book, count, ensure_unique)
        else:
            strategy = _STRATEGY_FACTORY[problem_type]()   # [检查要点6] 表驱动查找
            self._generate_with_strategy(book, count, strategy, ensure_unique)

        # [检查要点7] 后置条件：生成数量正确 + 所有题目合法
        assert len(book) == count, \
            f"Ensure: expected {count} problems, got {len(book)}"
        for f in book:
            assert f.is_valid(), f"Ensure: invalid formula {f}"

        return book

    def _generate_with_strategy(
        self, book: ExerciseBook, count: int,
        strategy: IProblemGenerator, ensure_unique: bool,
    ) -> None:
        """使用单一策略生成题目。"""
        if ensure_unique:
            seen = set()
            attempts = 0
            while len(seen) < count:
                if attempts >= self.MAX_GENERATION_ATTEMPTS:
                    raise RuntimeError(
                        f"无法在{self.MAX_GENERATION_ATTEMPTS}次内生成"
                        f"{count}道不重复题目"
                    )
                f = strategy.generate()
                key = str(f)
                if key not in seen:
                    seen.add(key)
                    book.add(f)
                attempts += 1
        else:
            for _ in range(count):
                book.add(strategy.generate())

    def _generate_mixed(
        self, book: ExerciseBook, count: int, ensure_unique: bool,
    ) -> None:
        """混合题型生成 ─ 随机在加法和减法之间切换。"""
        strategies: List[IProblemGenerator] = [
            AdditionStrategy(),
            SubtractionStrategy(),
        ]
        if ensure_unique:
            seen = set()
            attempts = 0
            while len(seen) < count:
                if attempts >= self.MAX_GENERATION_ATTEMPTS:
                    raise RuntimeError(
                        f"无法在{self.MAX_GENERATION_ATTEMPTS}次内生成"
                        f"{count}道不重复混合题目"
                    )
                s = random.choice(strategies)       # 随机选择策略
                f = s.generate()
                key = str(f)
                if key not in seen:
                    seen.add(key)
                    book.add(f)
                attempts += 1
        else:
            for _ in range(count):
                s = random.choice(strategies)
                book.add(s.generate())

    # ---- [检查要点6：表驱动编程] 获取题型列表 ----

    @staticmethod
    def get_supported_types() -> List[str]:
        """返回支持的题型列表 ─ 从映射表键直接获取。"""
        return list(_VALID_TYPES)

    @staticmethod
    def get_type_label(problem_type: str) -> str:
        """返回题型的中文描述 ─ 表驱动查找。"""
        return _TYPE_LABELS.get(problem_type, problem_type)
