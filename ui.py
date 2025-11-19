"""
贝塞尔曲线编辑器的 UI 窗口模块。

负责：
- 主窗口布局和管理
- 控制面板（滑块、按钮等）
- 与画布的事件交互
"""

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QSlider, QLabel)
from PyQt5.QtCore import Qt, QTimer

from canvas import BezierCanvas


class BezierGUI(QMainWindow):
	"""贝塞尔曲线编辑器的主窗口。
	
	组成：
	- 顶部控制面板：采样步长滑块、清空按钮、点数显示
	- 中心画布：交互式贝塞尔曲线编辑器
	- 底部说明：使用说明文字
	"""
	
	# 窗口配置常量
	WINDOW_TITLE = '贝塞尔曲线编辑器'
	WINDOW_WIDTH = 1000
	WINDOW_HEIGHT = 700
	WINDOW_X = 100
	WINDOW_Y = 100
	
	# UI 更新频率
	UPDATE_INTERVAL_MS = 100
	
	def __init__(self):
		super().__init__()
		self.canvas = BezierCanvas()
		self._init_ui()
		self._setup_connections()
		self._start_timers()
	
	def _init_ui(self):
		"""初始化 UI 布局和组件。"""
		self.setWindowTitle(self.WINDOW_TITLE)
		self.setGeometry(self.WINDOW_X, self.WINDOW_Y, 
						self.WINDOW_WIDTH, self.WINDOW_HEIGHT)
		
		# 主窗口和中央布局
		central_widget = QWidget()
		self.setCentralWidget(central_widget)
		main_layout = QVBoxLayout()
		
		# 顶部控制面板
		control_layout = self._create_control_panel()
		main_layout.addLayout(control_layout)
		
		# 中心画布
		main_layout.addWidget(self.canvas)
		
		# 底部说明
		info_label = self._create_info_label()
		main_layout.addWidget(info_label)
		
		central_widget.setLayout(main_layout)
	
	def _create_control_panel(self) -> QHBoxLayout:
		"""创建顶部控制面板。
		
		返回：
			包含所有控制组件的水平布局
		"""
		layout = QHBoxLayout()
		
		# 步长控制
		step_label = QLabel('采样步长:')
		layout.addWidget(step_label)
		
		self.step_slider = QSlider(Qt.Horizontal)
		self.step_slider.setMinimum(1)
		self.step_slider.setMaximum(100)
		self.step_slider.setValue(5)  # 对应 0.05
		self.step_slider.setMaximumWidth(200)
		layout.addWidget(self.step_slider)
		
		self.step_display = QLabel('0.05')
		self.step_display.setMinimumWidth(50)
		layout.addWidget(self.step_display)
		
		# 填充间隔
		layout.addStretch()
		
		# 点数显示
		self.point_count_label = QLabel('控制点: 0')
		layout.addWidget(self.point_count_label)
		
		# 清空按钮
		clear_btn = QPushButton('清空')
		layout.addWidget(clear_btn)
		
		# 连接信号
		self.step_slider.valueChanged.connect(self._on_step_changed)
		clear_btn.clicked.connect(self._on_clear_clicked)
		
		return layout
	
	@staticmethod
	def _create_info_label() -> QLabel:
		"""创建底部说明标签。
		
		返回：
			包含使用说明的标签
		"""
		info_text = (
			'红色点：普通控制点 | 绿色点：可吸附的点（靠近自动吸附）| '
			'黄色点：被拖动的点。左键点击添加/拖动点，右键删除最后一个点。'
		)
		return QLabel(info_text)
	
	def _setup_connections(self):
		"""连接 canvas 信号到 UI 更新。"""
		self.canvas.points_changed.connect(self._on_points_changed)
	
	def _start_timers(self):
		"""启动定时器以定期更新 UI。"""
		self.timer = QTimer()
		self.timer.timeout.connect(self._update_display)
		self.timer.start(self.UPDATE_INTERVAL_MS)
	
	# ========== 信号处理 ==========
	
	def _on_step_changed(self, value: int):
		"""步长滑块改变时的处理。
		
		参数：
			value: 滑块值 (1-100)
		"""
		step = value / 100.0
		self.canvas.set_step(step)
		self.step_display.setText(f'{step:.2f}')
	
	def _on_clear_clicked(self):
		"""清空按钮点击时的处理。"""
		self.canvas.clear_points()
		self._update_display()
	
	def _on_points_changed(self, count: int):
		"""当控制点数改变时的处理。
		
		参数：
			count: 当前控制点数量
		"""
		self.point_count_label.setText(f'控制点: {count}')
	
	def _update_display(self):
		"""更新 UI 显示信息。"""
		# 这里可以扩展以显示其他实时信息
		# 当前通过 points_changed 信号已经处理了点数更新
		pass
