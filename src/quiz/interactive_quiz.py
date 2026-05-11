"""
================================================================================
【面向对象概念：单一职责原则 SRP & 封装 & 组合优于继承】
================================================================================
InteractiveQuiz 负责终端交互式答题流程，QuizResult 负责存储答题成绩。

单一职责原则(SRP)：
  InteractiveQuiz ── 负责"交互流程"(展示题目→读取输入→反馈→统计)
  QuizResult      ── 负责"成绩数据"(正确数/错误题/百分比)
  两者职责分离，各自独立变化。

组合优于继承(Composition over Inheritance)：
  InteractiveQuiz 包含一个 QuizResult (组合)，而不是继承它。
  InteractiveQuiz 不是一个 QuizResult (is-a 不成立)，它只是持有一个结果。
  如果继承，会暴露不应存在的父类方法，破坏封装。

封装体现：
  - _print_header / _ask_question / _print_correct / _print_wrong / _print_summary
    都是私有方法，外部只能调用 run() 启动完整流程。
  - InteractiveQuiz 内部的交互细节（打印格式、输入处理）对外透明。
================================================================================
"""
from typing import List, Tuple

from src.collections.problem_collection import ProblemCollection
from src.models.math_problem import MathProblem


class QuizResult:
    """
    答题成绩单 ─ 纯数据类，记录答题统计信息。

    【ADT 抽象数据类型】:
      数据(total, correct, wrong_items)和操作(wrong_count, score_percent)封装在一起。
      外部通过 property 访问派生数据，而不直接计算。

    【封装】:
      wrong_count 和 score_percent 是计算属性(property)，不是存储字段。
      外部无需知道它们是如何得出的，只需调用 .score_percent。
    """

    def __init__(self) -> None:
        self.total: int = 0                       # 总题数
        self.correct: int = 0                     # 答对题数
        self.wrong_items: List[Tuple[MathProblem, int]] = []  # 错题列表

    @property
    def wrong_count(self) -> int:
        """答错题数 ─ 由 wrong_items 列表长度派生，无需单独存储。"""
        return len(self.wrong_items)

    @property
    def score_percent(self) -> float:
        """得分百分比 (0~100) ─ 由 total 和 correct 计算得来。"""
        if self.total == 0:
            return 0.0
        return (self.correct / self.total) * 100


class InteractiveQuiz:
    """
    交互式答题引擎 ─ 在终端中逐题展示、收集答案并给出反馈。

    【组合关系】:
      InteractiveQuiz 组合了 ProblemCollection (题目) 和 QuizResult (成绩)。
      - 通过构造函数传入 ProblemCollection ─ 依赖注入
      - QuizResult 在内部创建 ─ 生命周期由 Quiz 管理

    【迭代器模式的使用】:
      for i, problem in enumerate(self._collection, start=1):
      这里直接使用 ProblemCollection 的迭代器接口，无需知道底层是 List。

    【单一职责】:
      这个类只管"答题交互"，不管"题目生成"或"文件保存"。
    """

    def __init__(self, collection: ProblemCollection) -> None:
        self._collection = collection                # 组合：题目来源
        self._result = QuizResult()                  # 组合：成绩记录

    def run(self) -> QuizResult:
        """
        启动答题流程 ─ 对外唯一暴露的方法。

        【封装】: 调用方只需调用 run()，无需关心内部流程细节。
        """
        self._print_header()

        for i, problem in enumerate(self._collection, start=1):   # 迭代器模式
            user_answer = self._ask_question(i, problem)
            correct_answer = problem.get_answer()                  # ADT 方法

            if user_answer == correct_answer:
                self._print_correct()
                self._result.correct += 1
            else:
                self._print_wrong(correct_answer)
                self._result.wrong_items.append((problem, user_answer))

            self._result.total += 1

        self._print_summary()
        return self._result

    def get_result(self) -> QuizResult:
        """获取答题结果（用于测试或程序化读取）。"""
        return self._result

    # ---- 以下为私有方法，封装内部交互细节 ----

    def _print_header(self) -> None:
        print()
        print("=" * 52)
        print("    🎒  小学生算术练习 - 100以内加减法  🎒")
        print("=" * 52)
        print(f"    共 {len(self._collection)} 道题目，请输入每道题的答案")
        print("    准备好了吗？开始吧！")
        print("=" * 52)
        print()

    def _ask_question(self, index: int, problem: MathProblem) -> int:
        """展示一道题目并读取用户输入，直到输入合法整数。"""
        while True:
            raw = input(f" 第 {index:2d} 题:  {problem}").strip()
            try:
                return int(raw)
            except ValueError:
                print(f"    ⚠️  请输入一个整数，你输入的是: '{raw}'，请重新输入")

    def _print_correct(self) -> None:
        print("    ✅ 太棒了，回答正确！\n")

    def _print_wrong(self, correct_answer: int) -> None:
        print(f"    ❌ 不对哦，正确答案是: {correct_answer}\n")

    def _print_summary(self) -> None:
        """展示成绩单和错题回顾。"""
        r = self._result
        print("=" * 52)
        print("    📊  答题结束，成绩单  📊")
        print("=" * 52)
        print(f"    总题数: {r.total}")
        print(f"    正确:   {r.correct} 题")
        print(f"    错误:   {r.wrong_count} 题")
        print(f"    得分:   {r.score_percent:.0f} 分")
        print("=" * 52)

        if r.wrong_items:
            print()
            print("  🔍 错题回顾:")
            for problem, your_answer in r.wrong_items:
                print(f"    {problem}{your_answer}  (正确答案: {problem.get_answer()})")

        print()
        if r.score_percent == 100:
            print("  🏆  满分! 你是算术小天才!")
        elif r.score_percent >= 90:
            print("  🌟  非常优秀! 继续保持!")
        elif r.score_percent >= 60:
            print("  💪  不错! 再多加练习会更好!")
        else:
            print("  📖  别灰心! 多多练习，一定会进步的!")
        print()
