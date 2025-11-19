import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QSlider, QLabel, QSpinBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QPainter, QPen, QBrush
from bezier import bezier, bezier_curve


class BezierCanvas(QWidget):
	"""贝塞尔曲线绘制画布"""
	
	def __init__(self):
		super().__init__()
		self.control_points = []
		self.step = 0.05
		self.point_radius = 5
		self.curve_points = []
		self.dragged_point_idx = None  # 当前拖动的点索引
		self.setMouseTracking(True)
		self.initUI()
	
	def initUI(self):
		self.setMinimumSize(800, 600)
		self.setStyleSheet("background-color: white;")
	
	def mousePressEvent(self, event):
		"""鼠标点击添加或选择控制点"""
		if event.button() == Qt.LeftButton:
			x = event.x()
			y = event.y()
			
			# 检查是否点击了现有的控制点
			clicked_idx = None
			for i, point in enumerate(self.control_points):
				dist = ((point[0] - x) ** 2 + (point[1] - y) ** 2) ** 0.5
				if dist <= self.point_radius + 5:
					clicked_idx = i
					break
			
			if clicked_idx is not None:
				# 点击了已存在的点，开始拖动
				self.dragged_point_idx = clicked_idx
			else:
				# 没有点击已存在的点，添加新点
				self.control_points.append((x, y))
				self.update_curve()
				self.update()
		
		elif event.button() == Qt.RightButton:
			# 右键删除最后一个点
			if self.control_points:
				self.control_points.pop()
				self.dragged_point_idx = None
				self.update_curve()
				self.update()
	
	def mouseMoveEvent(self, event):
		"""鼠标移动时更新拖动的控制点"""
		if self.dragged_point_idx is not None:
			x = event.x()
			y = event.y()
			# 更新拖动的点位置
			points_list = list(self.control_points)
			points_list[self.dragged_point_idx] = (x, y)
			self.control_points = points_list
			self.update_curve()
			self.update()
	
	def mouseReleaseEvent(self, event):
		"""鼠标释放时结束拖动"""
		if event.button() == Qt.LeftButton:
			self.dragged_point_idx = None
			self.update()
	
	def update_curve(self):
		"""更新曲线采样点"""
		if len(self.control_points) >= 2:
			try:
				self.curve_points = bezier_curve(self.control_points, step=self.step)
			except Exception as e:
				print(f"Error drawing curve: {e}")
				self.curve_points = []
		else:
			self.curve_points = []
	
	def set_step(self, step):
		"""设置采样步长"""
		self.step = max(0.01, min(step, 1.0))
		self.update_curve()
		self.update()
	
	def clear_points(self):
		"""清空所有控制点"""
		self.control_points = []
		self.curve_points = []
		self.dragged_point_idx = None
		self.update()
	
	def paintEvent(self, event):
		"""绘制画布"""
		painter = QPainter(self)
		
		# 绘制曲线
		if len(self.curve_points) >= 2:
			painter.setPen(QPen(QColor(0, 0, 255), 2))  # 蓝色曲线
			for i in range(len(self.curve_points) - 1):
				p1 = self.curve_points[i]
				p2 = self.curve_points[i + 1]
				painter.drawLine(int(p1[0]), int(p1[1]), int(p2[0]), int(p2[1]))
		
		# 绘制控制点连线
		if len(self.control_points) >= 2:
			painter.setPen(QPen(QColor(200, 200, 200), 1))  # 浅灰色虚线
			for i in range(len(self.control_points) - 1):
				p1 = self.control_points[i]
				p2 = self.control_points[i + 1]
				painter.drawLine(int(p1[0]), int(p1[1]), int(p2[0]), int(p2[1]))
		
		# 绘制控制点
		for i, point in enumerate(self.control_points):
			if i == self.dragged_point_idx:
				# 被拖动的点用黄色显示
				painter.setPen(QPen(QColor(255, 200, 0), 3))
				painter.setBrush(QBrush(QColor(255, 255, 100)))
				painter.drawEllipse(int(point[0]) - self.point_radius - 2, 
								   int(point[1]) - self.point_radius - 2,
								   (self.point_radius + 2) * 2, (self.point_radius + 2) * 2)
			else:
				# 普通控制点用红色显示
				painter.setPen(QPen(QColor(255, 0, 0), 2))
				painter.setBrush(QBrush(QColor(255, 100, 100)))
				painter.drawEllipse(int(point[0]) - self.point_radius, 
								   int(point[1]) - self.point_radius,
								   self.point_radius * 2, self.point_radius * 2)
		
		# 绘制点的坐标标签
		painter.setPen(QPen(QColor(0, 0, 0)))
		for i, point in enumerate(self.control_points):
			label_text = f"P{i}({int(point[0])},{int(point[1])})"
			painter.drawText(int(point[0]) + 10, int(point[1]) - 5, label_text)


class BezierGUI(QMainWindow):
	"""贝塞尔曲线编辑器主窗口"""
	
	def __init__(self):
		super().__init__()
		self.canvas = BezierCanvas()
		self.initUI()
	
	def initUI(self):
		self.setWindowTitle('贝塞尔曲线编辑器')
		self.setGeometry(100, 100, 1000, 700)
		
		# 主窗口布局
		central_widget = QWidget()
		self.setCentralWidget(central_widget)
		main_layout = QVBoxLayout()
		
		# 控制面板
		control_layout = QHBoxLayout()
		
		# 步长标签和滑块
		step_label = QLabel('采样步长:')
		control_layout.addWidget(step_label)
		
		self.step_slider = QSlider(Qt.Horizontal)
		self.step_slider.setMinimum(1)
		self.step_slider.setMaximum(100)
		self.step_slider.setValue(5)  # 对应 0.05
		self.step_slider.setMaximumWidth(200)
		self.step_slider.valueChanged.connect(self.on_step_changed)
		control_layout.addWidget(self.step_slider)
		
		self.step_display = QLabel('0.05')
		self.step_display.setMinimumWidth(50)
		control_layout.addWidget(self.step_display)
		
		# 点数显示
		control_layout.addStretch()
		self.point_count_label = QLabel('控制点: 0')
		control_layout.addWidget(self.point_count_label)
		
		# 清空按钮
		clear_btn = QPushButton('清空')
		clear_btn.clicked.connect(self.on_clear_clicked)
		control_layout.addWidget(clear_btn)
		
		main_layout.addLayout(control_layout)
		
		# 添加画布
		main_layout.addWidget(self.canvas)
		
		# 说明文本
		info_label = QLabel('左键点击添加控制点，拖动已有点移动它，右键删除最后一个点。被拖动的点显示为黄色。')
		main_layout.addWidget(info_label)
		
		central_widget.setLayout(main_layout)
		
		# 定时更新点数显示
		self.timer = QTimer()
		self.timer.timeout.connect(self.update_info)
		self.timer.start(100)
	
	def on_step_changed(self, value):
		"""步长滑块改变"""
		step = value / 100.0
		self.canvas.set_step(step)
		self.step_display.setText(f'{step:.2f}')
	
	def on_clear_clicked(self):
		"""清空按钮点击"""
		self.canvas.clear_points()
		self.update_info()
	
	def update_info(self):
		"""更新信息显示"""
		point_count = len(self.canvas.control_points)
		self.point_count_label.setText(f'控制点: {point_count}')


def main():
	app = QApplication(sys.argv)
	gui = BezierGUI()
	gui.show()
	sys.exit(app.exec_())


if __name__ == '__main__':
	main()
