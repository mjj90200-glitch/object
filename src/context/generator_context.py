"""
================================================================================
【面向对象概念：策略模式的 Context 角色 & 依赖倒转原则 DIP】
================================================================================
GeneratorContext 是策略模式中的"上下文"角色，也是整个题目生成流程的编排者。

策略模式的三要素：
  1. Strategy (IProblemGenerator)      ── 抽象策略接口
  2. ConcreteStrategy (Addition/Subtraction) ── 具体策略
  3. Context (GeneratorContext)        ── 持有策略引用，编排调用

依赖倒转原则(DIP) ── 这是本项目最关键的 OOP 体现：
  GeneratorContext 的 _strategy 字段类型是 IProblemGenerator (抽象接口)，
  而不是 AdditionStrategy 或 SubtractionStrategy (具体类)。
  这意味着：
    ✅ 高层模块(Context)不依赖低层模块(具体策略)
    ✅ 两者都依赖抽象(IProblemGenerator)
    ✅ 新增策略类无需修改 Context 的任何代码

多态的运用：
  self._strategy.generate() ─ 这里的 generate() 是哪个类的实现？
  Context 不知道，也不需要知道。运行时可能是加法，也可能是减法。
  这就是多态：同一个方法调用，根据实际对象类型执行不同的行为。

对比：如果不使用策略模式而用 if/else:
  ```python
  if mode == "add":     # 每次新增运算都要改这里 ─ 违反 OCP
      ...
  elif mode == "sub":
      ...
  ```
================================================================================
"""
import random
from typing import Set

from src.interfaces.problem_generator import IProblemGenerator
from src.collections.problem_collection import ProblemCollection

MAX_GENERATION_ATTEMPTS = 5000    # 防止极端情况下无限循环


class GeneratorContext:
    """
    题目生成上下文 ─ 使用策略生成题目批次。

    【聚合关系】:
      Context 与 IProblemGenerator 是聚合关系 (has-a):
      - 策略对象从外部注入 (set_strategy)，而非在内部创建
      - Context 的生命周期不负责创建/销毁策略
      - 这使得策略可以在运行时动态切换

    【唯一性保证】:
      _generate_unique() 使用 Set 记录已生成的题目字符串，
      确保同一次批次中不会出现重复题目。
    """

    def __init__(self) -> None:
        # 依赖倒转：字段类型是抽象接口 IProblemGenerator，而非具体类
        self._strategy: IProblemGenerator | None = None
        self._collection = ProblemCollection()

    def set_strategy(self, strategy: IProblemGenerator) -> None:
        """
        注入策略对象（依赖注入 ─ 控制反转 IoC 的一种形式）。
        Context 不创建策略，策略由外部传入，降低了耦合。
        """
        self._strategy = strategy

    # ---- 基础生成（可重复） ----

    def generate_batch(self, count: int) -> None:
        """使用当前策略生成指定数量的题目（可能重复）。"""
        if self._strategy is None:
            raise RuntimeError("Strategy not set. Call set_strategy() first.")
        for _ in range(count):
            problem = self._strategy.generate()      # 多态调用
            self._collection.add(problem)

    def generate_mixed_batch(self, count: int, *strategies: IProblemGenerator) -> None:
        """使用多个策略随机混合生成题目（可能重复）。"""
        if not strategies:
            raise ValueError("At least one strategy is required.")
        for _ in range(count):
            strategy = random.choice(strategies)      # 随机选择策略 ─ 多态
            problem = strategy.generate()
            self._collection.add(problem)

    # ---- 唯一性生成（不重复） ----

    def generate_unique_batch(self, count: int) -> None:
        """使用当前策略生成不重复的题目。"""
        if self._strategy is None:
            raise RuntimeError("Strategy not set. Call set_strategy() first.")
        self._generate_unique(count, lambda: self._strategy.generate())

    def generate_unique_mixed_batch(self, count: int, *strategies: IProblemGenerator) -> None:
        """使用多个策略随机混合生成不重复的题目。"""
        if not strategies:
            raise ValueError("At least one strategy is required.")
        self._generate_unique(count, lambda: random.choice(strategies).generate())

    def _generate_unique(self, count: int, generate_fn) -> None:
        """
        去重生成的核心算法 ─ 使用 Set 追踪已出现的题目字符串。

        【封装】: 此方法是私有的，外部不可调用。去重逻辑对外透明。
        """
        seen: Set[str] = {str(p) for p in self._collection}
        needed = count
        attempts = 0
        while needed > 0:
            if attempts >= MAX_GENERATION_ATTEMPTS:
                raise RuntimeError(
                    f"Could not generate {count} unique problems "
                    f"after {MAX_GENERATION_ATTEMPTS} attempts."
                )
            problem = generate_fn()         # 通过函数闭包实现策略调用
            key = str(problem)              # 以字符串形式作为唯一标识
            if key not in seen:
                seen.add(key)
                self._collection.add(problem)
                needed -= 1
            attempts += 1

    def get_collection(self) -> ProblemCollection:
        """返回生成的问题集合（供导出器和答题模块使用）。"""
        return self._collection
