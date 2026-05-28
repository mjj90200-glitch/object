"""
================================================================================
[检查要点1：交互流程控制] ─ Composition Root（组合根）

main.py 是整个应用程序的组合根，负责：
1. 创建所有服务对象（生成器、判题器、存储、分析器）
2. 将依赖注入到 MenuController
3. 启动应用程序主循环

体现了控制反转（IoC）:
  - MenuController 不创建具体服务对象，由 main.py 创建并注入
  - 服务之间通过抽象接口通信，而非具体实现
================================================================================
"""
from src.cli.menu_controller import MenuController


def main() -> None:
    """应用程序入口 ─ 创建控制器并启动主循环。"""
    controller = MenuController()
    controller.run()


if __name__ == "__main__":
    main()
