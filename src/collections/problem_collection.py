"""
================================================================================
【面向对象概念：迭代器模式 Iterator Pattern & 封装】
================================================================================
ProblemCollection 实现了迭代器模式，封装了一组 MathProblem 对象的存储和遍历。

迭代器模式的核心思想：
  将"集合的遍历方式"与"集合的存储方式"分离。
  - 内部使用 List 存储数据（也可以换成 Set、LinkedList 等）
  - 对外通过 __iter__() 暴露统一的迭代接口
  - 调用方不需要知道底层是 List 还是其他数据结构

Python 的迭代器协议：
  实现 __iter__() 方法使对象可被 for...in 遍历。
  实现 __getitem__() 方法支持索引访问 collection[i]。
  这个类遵循了 Python 的迭代器约定，与语言生态无缝集成。

封装体现：
  _problems 是私有属性（前缀 _ 表示 protected），外部不能直接操作内部列表。
  只能通过 add() 添加、通过迭代器遍历、通过 __getitem__ 按索引访问。
================================================================================
"""
from collections.abc import Iterator
from typing import List

from src.models.math_problem import MathProblem


class ProblemCollection:
    """
    题目集合 —— 管理一组 MathProblem，支持迭代访问。

    【迭代器模式实现】:
      __iter__()  →  返回一个迭代器，使外部可以 for problem in collection
      __len__()   →  返回题目数量
      __getitem__() → 支持索引访问 collection[0]

    【为什么不用普通 list？】
      普通 list 暴露了所有方法(insert, pop, remove, sort...)，
      调用方可能意外修改数据。ProblemCollection 只暴露 add/迭代/索引，
      控制了可执行的操作范围，这就是封装。
    """

    def __init__(self) -> None:
        self._problems: List[MathProblem] = []   # 私有存储，外部不可直接访问

    def add(self, problem: MathProblem) -> None:
        """向集合中添加一道题目。"""
        self._problems.append(problem)

    def __iter__(self) -> Iterator[MathProblem]:
        """实现迭代器协议：返回一个可以遍历所有题目的迭代器。"""
        return iter(self._problems)

    def __len__(self) -> int:
        """返回集合中的题目数量。"""
        return len(self._problems)

    def __getitem__(self, index: int) -> MathProblem:
        """按索引访问题目，如 collection[5]。"""
        return self._problems[index]
