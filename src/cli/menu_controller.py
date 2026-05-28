"""
================================================================================
[检查要点6：表驱动编程] ─ MenuController 使用字典映射菜单指令到处理函数
[检查要点1：交互流程控制] ─ 完整闭环：生成→导出→读入答案→判题→保存

通过 MENU_ACTIONS 字典将菜单项映射到对应的处理方法，
替代了传统的 if/elif/elif 链。新增功能只需在字典中加一项。
================================================================================
"""
from typing import Callable, Dict, List, Tuple

from src.services.problem_generator import ProblemGenerator
from src.services.grader import Grader
from src.services.statistics_analyzer import StatisticsAnalyzer
from src.services.error_review import ErrorReviewGenerator
from src.storage.csv_storage import CsvStorage
from src.models.exercise_book import ExerciseBook
from src.models.history_record import HistoryRecord


class MenuController:
    """
    终端交互菜单控制器。

    [检查要点6：表驱动编程]
    _MENU_ACTIONS 字典将菜单键映射到 (标签, 处理方法)，
    菜单展示和分发都基于此表，无需 if/elif 分支。

    [检查要点1：交互流程控制]
    完整闭环：
      1. 生成习题集 → 2. 导出 CSV → 3. 录入答案 →
      4. 自动判题 → 5. 保存历史 → 6. 分析统计 → 7. 错题重练
    """

    def __init__(self) -> None:
        self._generator = ProblemGenerator()
        self._grader = Grader()
        self._storage = CsvStorage()
        self._analyzer = StatisticsAnalyzer()
        self._error_review = ErrorReviewGenerator()

        # 当前会话状态
        self._current_book: ExerciseBook | None = None
        self._current_record: HistoryRecord | None = None

        # [检查要点6：表驱动编程]
        # 菜单键 → (标签, 方法, 说明) 的映射表
        self._MENU_ACTIONS: Dict[str, Tuple[str, Callable, str]] = {
            "1": ("生成习题集", self._do_generate, "生成加法/减法/混合练习题"),
            "2": ("导出习题集", self._do_export, "将当前习题集导出为CSV文件"),
            "3": ("加载习题集", self._do_load, "从CSV文件加载已有习题集"),
            "4": ("录入答案并判题", self._do_grade, "输入学生答案，自动判题打分"),
            "5": ("查看当前成绩", self._do_show_result, "显示最近一次判题结果"),
            "6": ("保存历史记录", self._do_save_history, "将判题结果保存为CSV"),
            "7": ("成绩统计分析", self._do_analyze, "查看所有历史成绩的统计信息"),
            "8": ("生成错题重练", self._do_error_review, "从历史错题生成重练习题集"),
            "9": ("显示当前习题集", self._do_show_book, "查看当前习题集内容"),
            "0": ("退出系统", self._do_exit, "退出程序"),
        }

    # ---- 主循环 ----

    def run(self) -> None:
        """启动菜单主循环。"""
        self._print_banner()
        while True:
            self._print_menu()
            choice = input("  请选择操作 [0-9]: ").strip()
            print()
            if choice in self._MENU_ACTIONS:
                _, handler, _ = self._MENU_ACTIONS[choice]    # [检查要点6] 表驱动分发
                should_exit = handler()
                if should_exit:
                    break
            else:
                print(f"  ⚠️  无效选项 '{choice}'，请输入 0-9 之间的数字")
            print()

    # ---- 菜单方法 ----

    def _print_banner(self) -> None:
        print()
        print("=" * 56)
        print("    🎒  口算练习软件 - 阶段4：数据处理软件构造  🎒")
        print("    生成 → 导出 → 录入 → 判题 → 存储 → 分析 → 重练")
        print("=" * 56)

    def _print_menu(self) -> None:
        """[检查要点6] 从映射表动态生成菜单，无需硬编码菜单项"""
        print()
        print("-" * 56)
        for key in sorted(self._MENU_ACTIONS.keys()):
            label, _, desc = self._MENU_ACTIONS[key]
            print(f"    [{key}] {label:<12} ─ {desc}")
        print("-" * 56)

    # ---- [检查要点1] 各流程步骤 ----

    def _do_generate(self) -> bool:
        """步骤1: 生成习题集 ─ [检查要点6] 表驱动选择题型"""
        # [检查要点6：表驱动编程] ─ 题型映射表，替代 if/elif
        type_menu = {
            "1": ("addition", "加法 (a + b ≤ 100)"),
            "2": ("subtraction", "减法 (a - b ≥ 0)"),
            "3": ("mixed", "加减混合"),
        }

        print("  选择题型:")
        for key, (_, desc) in type_menu.items():
            print(f"    [{key}] {desc}")

        type_choice = input("  请选择 [1-3]: ").strip()
        if type_choice not in type_menu:
            print("  ⚠️  无效选择，返回主菜单")
            return False

        problem_type, _ = type_menu[type_choice]            # [检查要点6] 表查找

        try:
            count_str = input("  请输入题目数量 (默认50): ").strip()
            count = int(count_str) if count_str else 50
        except ValueError:
            print("  ⚠️  无效数量，使用默认 50")
            count = 50

        print(f"  正在生成 {count} 道{self._generator.get_type_label(problem_type)}...")
        try:
            self._current_book = self._generator.generate_exercise_book(
                count=count, problem_type=problem_type, ensure_unique=True,
            )
            print(f"  ✅ 已生成 {len(self._current_book)} 道题目")
            add_count = self._current_book.count_by_operator().get("+", 0)
            sub_count = self._current_book.count_by_operator().get("-", 0)
            if add_count:
                print(f"     加法题: {add_count} 道")
            if sub_count:
                print(f"     减法题: {sub_count} 道")
        except (ValueError, RuntimeError) as e:
            print(f"  ❌ 生成失败: {e}")

        return False

    def _do_export(self) -> bool:
        """步骤2: 导出习题集为CSV。"""
        if self._current_book is None or self._current_book.is_empty():
            print("  ⚠️  没有可导出的习题集，请先生成或加载习题集")
            return False

        try:
            filepath = self._storage.save_exercise_book(self._current_book)
            print(f"  ✅ 习题集已导出至: {filepath}")
        except (IOError, ValueError) as e:
            print(f"  ❌ 导出失败: {e}")

        return False

    def _do_load(self) -> bool:
        """从 CSV 加载已有习题集。"""
        files = self._storage.list_exercise_books()
        if not files:
            print("  ⚠️  没有已保存的习题集文件")
            return False

        print("  已保存的习题集:")
        for i, fname in enumerate(files, start=1):
            print(f"    [{i}] {fname}")

        try:
            idx_str = input("  请选择文件编号: ").strip()
            idx = int(idx_str) - 1
            if idx < 0 or idx >= len(files):
                print("  ⚠️  无效编号")
                return False
        except ValueError:
            print("  ⚠️  请输入数字")
            return False

        try:
            self._current_book = self._storage.load_exercise_book(files[idx])
            print(f"  ✅ 已加载习题集 '{self._current_book.name}'")
            print(f"     共 {len(self._current_book)} 道题目")
        except (FileNotFoundError, ValueError, IOError) as e:
            print(f"  ❌ 加载失败: {e}")

        return False

    def _do_grade(self) -> bool:
        """步骤3-4: 录入答案并自动判题。"""
        if self._current_book is None or self._current_book.is_empty():
            print("  ⚠️  没有习题集，请先生成或加载习题集")
            return False

        student = input("  请输入学生姓名: ").strip()
        print()
        print(f"  当前习题集: {self._current_book.name}")
        print(f"  共 {len(self._current_book)} 道题目")
        print()
        print("  请选择答案录入方式:")
        print("    [1] 逐题终端录入 (交互式)")
        print("    [2] 批量粘贴录入 (每行一个答案)")

        mode = input("  请选择 [1-2]: ").strip()

        try:
            if mode == "2":
                self._grade_from_text(student)
            else:
                self._grade_interactive(student)
        except ValueError as e:
            print(f"  ❌ 判题失败: {e}")
            return False

        print()
        print(f"  ✅ 判题完成! 得分: {self._current_record.score_percent:.0f}%")
        print(f"     正确: {self._current_record.correct_count}/{self._current_record.total_count}")

        # 自动保存
        try:
            filepath = self._storage.save_history_record(self._current_record)
            print(f"  📋 成绩已自动保存至: {filepath}")
        except (IOError, ValueError) as e:
            print(f"  ⚠️  成绩保存失败: {e}")

        return False

    def _grade_interactive(self, student: str) -> None:
        """逐题交互式答题。"""
        answers = []
        print()
        for i, formula in enumerate(self._current_book, start=1):
            while True:
                raw = input(f"  第{i:2d}题: {formula}").strip()
                try:
                    answers.append(int(raw))
                    break
                except ValueError:
                    print(f"    ⚠️  请输入整数，你输入的是 '{raw}'")

        self._current_record = self._grader.grade(
            self._current_book, answers, student_name=student,
        )

    def _grade_from_text(self, student: str) -> None:
        """批量粘贴答案。"""
        print()
        print("  请粘贴答案（每行一个数字），输入完成后按 Ctrl+D (Unix) 或 Ctrl+Z (Windows) 结束:")
        print()
        lines: List[str] = []
        try:
            while True:
                line = input()
                lines.append(line)
        except EOFError:
            pass

        text = "\n".join(lines)
        answers = self._grader.parse_answers_text(
            text, expected_count=len(self._current_book),
        )
        self._current_record = self._grader.grade(
            self._current_book, answers, student_name=student,
        )

    def _do_show_result(self) -> bool:
        """显示当前判题结果。"""
        if self._current_record is None:
            print("  ⚠️  没有判题结果，请先录入答案并判题")
            return False

        r = self._current_record
        print()
        print("=" * 52)
        print(f"  📊  {r.student_name} 的成绩单")
        print("=" * 52)
        print(f"  练习: {r.exercise_name}")
        print(f"  时间: {r.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  总分: {r.correct_count}/{r.total_count} ({r.score_percent:.0f}%)")
        print(f"  正确: {r.correct_count} 题")
        print(f"  错误: {r.wrong_count} 题")
        print("=" * 52)

        if r.wrong_entries:
            print()
            print("  🔍 错题回顾:")
            for entry in r.wrong_entries:
                f = entry.formula
                print(f"    第{entry.index:2d}题: {f}"
                      f"你的答案={entry.student_answer}, "
                      f"正确答案={entry.correct_answer}")
        else:
            print()
            print("  🏆 全部正确! 满分!")

        return False

    def _do_save_history(self) -> bool:
        """保存当前判题记录。"""
        if self._current_record is None:
            print("  ⚠️  没有判题结果可保存")
            return False

        try:
            filepath = self._storage.save_history_record(self._current_record)
            print(f"  ✅ 成绩已保存至: {filepath}")
        except (IOError, ValueError) as e:
            print(f"  ❌ 保存失败: {e}")

        return False

    def _do_analyze(self) -> bool:
        """成绩统计分析。"""
        records = self._storage.load_history_records()
        if not records:
            print("  ⚠️  没有历史记录可供分析")
            return False

        stats_map = self._analyzer.analyze(records)
        wrong_by_op = self._analyzer.get_wrong_formulas_by_operator(records)

        print()
        print("=" * 52)
        print("  📈  成绩统计分析")
        print("=" * 52)

        for name, stats in stats_map.items():
            print(f"  👤 学生: {name}")
            print(f"     练习次数: {stats.total_exercises}")
            print(f"     平均分:   {stats.avg_score:.0f}%")
            print(f"     最高分:   {stats.max_score:.0f}%")
            print(f"     最低分:   {stats.min_score:.0f}%")
            print(f"     累计错题: {stats.total_wrong} 道")
            print()

        if wrong_by_op:
            print("  📊 错题分布（按运算类型）:")
            for op, cnt in sorted(wrong_by_op.items()):
                label = "加法" if op == "+" else "减法" if op == "-" else op
                print(f"     {label}: {cnt} 道")

        # 找出最弱练习
        weakest = self._analyzer.find_weakest_exercise(records)
        if weakest:
            print()
            print(f"  ⬇️  得分最低的练习: {weakest.exercise_name}")
            print(f"     学生: {weakest.student_name}")
            print(f"     得分: {weakest.score_percent:.0f}% "
                  f"({weakest.correct_count}/{weakest.total_count})")

        print("=" * 52)

        return False

    def _do_error_review(self) -> bool:
        """生成错题重练集。"""
        records = self._storage.load_history_records()
        if not records:
            print("  ⚠️  没有历史记录")
            return False

        student = input("  请输入学生姓名 (直接回车=全部学生): ").strip()

        try:
            if student:
                review_book = self._error_review.generate_from_records(
                    records, student_name=student,
                )
            else:
                review_book = self._error_review.generate_from_records(records)

            print(f"  ✅ 已生成错题重练集: '{review_book.name}'")
            print(f"     包含 {len(review_book)} 道错题")

            if len(review_book) > 0:
                self._current_book = review_book
                save = input("  是否保存此错题集? [y/N]: ").strip().lower()
                if save == "y":
                    filepath = self._storage.save_exercise_book(review_book)
                    print(f"  📄 错题集已保存至: {filepath}")
                print("  💡 提示: 当前习题集已更新为错题集，可选择 [4] 开始重练")
        except ValueError as e:
            print(f"  ❌ 生成失败: {e}")

        return False

    def _do_show_book(self) -> bool:
        """显示当前习题集。"""
        if self._current_book is None or self._current_book.is_empty():
            print("  ⚠️  没有习题集")
            return False

        print(f"  习题集: {self._current_book.name}")
        print(f"  题型:   {self._current_book.problem_type}")
        print(f"  创建时间: {self._current_book.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  题目数量: {len(self._current_book)}")
        counts = self._current_book.count_by_operator()
        if counts:
            print(f"  题目分布: {counts}")
        print()
        print("  题目列表:")
        for i, formula in enumerate(self._current_book, start=1):
            print(f"    {i:2d}. {formula} (答案: {formula.get_answer()})")

        return False

    @staticmethod
    def _do_exit() -> bool:
        """退出系统。"""
        print("  再见! 👋")
        print()
        return True
