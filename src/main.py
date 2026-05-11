"""
================================================================================
【面向对象概念：组合根 Composition Root & 控制反转 IoC】
================================================================================
main.py 是整个应用程序的"组合根"(Composition Root)，负责：
  1. 创建所有具体对象（策略、上下文、导出器、答题器）
  2. 将对象组合（注入依赖）在一起
  3. 启动应用程序流程

控制反转(IoC) / 依赖注入(DI):
  main.py 是唯一知道"具体类"的地方。
  其他模块（GeneratorContext, InteractiveQuiz）只依赖抽象接口，
  不知道具体实现类的存在。具体类在 main.py 中创建并注入。

对比"反模式":
  ❌ 在 GeneratorContext 内部 new AdditionStrategy() ─ 硬编码依赖
  ✅ 在 main.py 创建后通过 set_strategy() 注入 ─ 依赖可替换

这保证了其他模块可以独立编译、独立测试、独立复用。
================================================================================
"""
from src.strategies.addition_strategy import AdditionStrategy
from src.strategies.subtraction_strategy import SubtractionStrategy
from src.exporters.text_file_exporter import TextFileExporter
from src.exporters.test_data_exporter import TestDataExporter
from src.context.generator_context import GeneratorContext
from src.quiz.interactive_quiz import InteractiveQuiz

PROBLEM_COUNT = 50


def main() -> None:
    # ---- 创建具体策略对象 ----
    addition = AdditionStrategy()        # 加法策略
    subtraction = SubtractionStrategy()  # 减法策略

    # ---- 依赖注入：将策略注入 Context ----
    context = GeneratorContext()
    context.generate_unique_mixed_batch(PROBLEM_COUNT, addition, subtraction)

    # ---- 导出为 .txt（打印用） ----
    txt_exporter = TextFileExporter()
    txt_path = txt_exporter.export(context.get_collection())

    # ---- 导出为 .json（测试数据，保证可复现） ----
    json_exporter = TestDataExporter()
    json_path = json_exporter.export(context.get_collection())

    # ---- 组合：将题目集合注入答题引擎 ----
    quiz = InteractiveQuiz(context.get_collection())
    result = quiz.run()

    print(f"  📄 题目已保存至: {txt_path}")
    print(f"  📋 测试数据已保存至: {json_path}")
    print()


if __name__ == "__main__":
    main()
