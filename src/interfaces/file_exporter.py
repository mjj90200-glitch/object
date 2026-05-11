"""
================================================================================
【面向对象概念：接口隔离原则 ISP & 依赖倒转原则 DIP】
================================================================================
IFileExporter 是文件导出行为的抽象契约。

接口隔离原则(ISP)：
  - 与 IProblemGenerator 完全分离 ─ 生成和导出是两个不同的职责
  - 它们被隔离在两个接口中，实现类可以只实现自己需要的接口
  - 这避免了"胖接口"问题：如果有一个包含 generate() + export() 的大接口，
    那么纯导出类(如 PDF 导出器)就不得不实现无关的 generate()

依赖倒转原则(DIP)：
  - InteractiveQuiz / main.py 依赖 IFileExporter 抽象，不依赖具体导出器
  - TextFileExporter 和未来的 PDFExporter 都实现此接口
  - 替换导出格式只需更换实现类，调用方代码零修改

TYPE_CHECKING 的作用：
  - from __future__ import annotations 或 TYPE_CHECKING 用于解决循环引用
  - 在类型注解中引用 ProblemCollection 但不会在运行时真正导入它
================================================================================
"""
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.collections.problem_collection import ProblemCollection


class IFileExporter(ABC):
    """
    文件导出器的抽象接口。

    【为什么导出也要抽象化？】
      如果直接在 main 函数里写文件写入代码，未来改成 PDF 导出就需要重写整个 main。
      抽象化后，main 只依赖 IFileExporter 接口，切换导出格式只需一行代码。
    """

    @abstractmethod
    def export(self, collection: "ProblemCollection") -> str:
        """
        将题目集合导出为文件。

        参数使用抽象类型 ProblemCollection 而非具体类型 List，
        这保证了导出器可以处理任何实现了迭代协议的问题集合。

        返回值: 导出文件的完整路径。
        """
