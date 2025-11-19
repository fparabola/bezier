"""
贝塞尔曲线编辑器应用程序入口点。

负责：
- 应用程序初始化
- 主窗口创建和显示
- 事件循环管理
"""

import sys
from PyQt5.QtWidgets import QApplication

from ui import BezierGUI


def main():
	"""应用程序主函数。"""
	app = QApplication(sys.argv)
	gui = BezierGUI()
	gui.show()
	sys.exit(app.exec_())


if __name__ == '__main__':
	main()
