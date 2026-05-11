"""
================================================================================
【面向对象概念：依赖倒转原则 DIP 的实现 & 单一职责原则 SRP】
================================================================================
TextFileExporter 实现了 IFileExporter 接口，负责将题目导出为 .txt 文件。

依赖倒转原则(DIP)的实现：
  - TextFileExporter 依赖抽象(IFileExporter) ─ 通过实现接口来遵守契约
  - main.py / InteractiveQuiz 依赖抽象(IFileExporter) ─ 通过接口类型调用
  - 两者之间没有直接耦合，通过接口解耦

单一职责原则(SRP)：
  这个类只有一个变化原因 ─ 文件导出格式或路径变了。
  题目如何生成(MathProblem)、如何收集(ProblemCollection)、如何展示(InteractiveQuiz)
  的变化都不会影响这个类。

【为什么 .txt 导出和 .json 导出要分成两个类？】
  因为它们的变化原因不同：.txt 格式变 ≠ .json 格式变。
  合在一起违反 SRP，分开则各自独立演化。
================================================================================
"""
import os
from datetime import datetime

from src.interfaces.file_exporter import IFileExporter
from src.collections.problem_collection import ProblemCollection


class TextFileExporter(IFileExporter):
    """
    文本文件导出器 ─ 将题目写入带时间戳的 .txt 文件。

    【继承 + 多态】:
      继承 IFileExporter，实现 export() 方法。
      调用方持有 IFileExporter 类型的引用，实际调用的是 TextFileExporter.export()。
      如果未来换成 PDFExporter，调用方代码完全不需要修改。

    【封装】:
      _output_dir 和 _ensure_output_dir() 是私有成员，外部不可见。
      外部只需要调用 export(collection)，不需要关心目录如何创建。
    """

    def __init__(self, output_dir: str = "output") -> None:
        self._output_dir = output_dir     # 私有属性，封装输出路径

    def export(self, collection: ProblemCollection) -> str:
        """按序号逐行写入题目，格式：' 1. 45 + 23 = '"""
        self._ensure_output_dir()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"problems_{timestamp}.txt"
        filepath = os.path.join(self._output_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            for i, problem in enumerate(collection, start=1):
                f.write(f"{i:2d}. {problem}\n")

        return filepath

    def _ensure_output_dir(self) -> None:
        """确保输出目录存在，若不存在则自动创建。"""
        os.makedirs(self._output_dir, exist_ok=True)
