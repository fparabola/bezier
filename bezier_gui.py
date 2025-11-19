"""
贝塞尔曲线编辑器应用（向后兼容包装）。

此模块为了向后兼容而保留。
新代码应该直接导入和使用：
- canvas.py: BezierCanvas 绘制画布
- ui.py: BezierGUI 主窗口
- main.py: 应用程序入口

使用方式（旧）：
    python bezier_gui.py

使用方式（新，推荐）：
    python main.py
"""

import sys
from PyQt5.QtWidgets import QApplication

# 导入新的模块结构
from ui import BezierGUI
from canvas import BezierCanvas

__all__ = ['BezierGUI', 'BezierCanvas', 'main']


def main():
	"""应用程序主函数。"""
	app = QApplication(sys.argv)
	gui = BezierGUI()
	gui.show()
	sys.exit(app.exec_())


if __name__ == '__main__':
	main()

