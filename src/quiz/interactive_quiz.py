from typing import List, Tuple

from src.collections.problem_collection import ProblemCollection
from src.models.math_problem import MathProblem


class QuizResult:
    """Holds the results of an interactive quiz session."""

    def __init__(self) -> None:
        self.total: int = 0
        self.correct: int = 0
        self.wrong_items: List[Tuple[MathProblem, int]] = []

    @property
    def wrong_count(self) -> int:
        return len(self.wrong_items)

    @property
    def score_percent(self) -> float:
        if self.total == 0:
            return 0.0
        return (self.correct / self.total) * 100


class InteractiveQuiz:
    """Runs an interactive terminal quiz for a student to answer problems."""

    def __init__(self, collection: ProblemCollection) -> None:
        self._collection = collection
        self._result = QuizResult()

    def run(self) -> QuizResult:
        self._print_header()

        for i, problem in enumerate(self._collection, start=1):
            user_answer = self._ask_question(i, problem)
            correct_answer = problem.get_answer()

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
        return self._result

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
