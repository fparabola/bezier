"""
贝塞尔曲线编辑器的绘制画布模块。

负责：
- 控制点的管理和交互
- 贝塞尔曲线的绘制
- 鼠标事件处理（点击、拖动、吸附）
"""

from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor, QPainter, QPen, QBrush, QCursor

from bezier import bezier_curve


class BezierCanvas(QWidget):
	"""贝塞尔曲线交互绘制画布。
	
	功能：
	- 左键点击添加控制点
	- 左键拖动已有点移动
	- 右键删除最后一个点
	- 靠近控制点时自动吸附
	- 实时绘制贝塞尔曲线
	"""
	
	# 信号：当控制点数改变时发出
	points_changed = pyqtSignal(int)
	
	# UI 配置常量
	POINT_RADIUS = 5
	SNAP_DISTANCE = 15
	MIN_STEP = 0.01
	MAX_STEP = 1.0
	DEFAULT_STEP = 0.05
	
	# 颜色配置
	COLOR_CURVE = QColor(0, 0, 255)
	COLOR_CONTROL_LINE = QColor(200, 200, 200)
	COLOR_POINT_NORMAL = QColor(255, 0, 0)
	COLOR_POINT_NORMAL_BG = QColor(255, 100, 100)
	COLOR_POINT_HOVERED = QColor(0, 200, 0)
	COLOR_POINT_HOVERED_BG = QColor(100, 255, 100)
	COLOR_POINT_DRAGGED = QColor(255, 200, 0)
	COLOR_POINT_DRAGGED_BG = QColor(255, 255, 100)
	COLOR_POINT_LABEL = QColor(0, 0, 0)
	
	def __init__(self):
		super().__init__()
		self.control_points = []
		self.step = self.DEFAULT_STEP
		self.curve_points = []
		self.dragged_point_idx = None
		self.hovered_point_idx = None
		self.setMouseTracking(True)
		self._init_ui()
	
	def _init_ui(self):
		"""初始化 UI 样式。"""
		self.setMinimumSize(800, 600)
		self.setStyleSheet("background-color: white;")
	
	# ========== 公共接口 ==========
	
	def get_control_points(self):
		"""获取所有控制点副本。"""
		return list(self.control_points)
	
	def set_step(self, step: float):
		"""设置曲线采样步长。
		
		参数：
			step: 步长值，自动限制到 [MIN_STEP, MAX_STEP]
		"""
		self.step = max(self.MIN_STEP, min(step, self.MAX_STEP))
		self._update_curve()
		self.update()
	
	def get_step(self) -> float:
		"""获取当前采样步长。"""
		return self.step
	
	def clear_points(self):
		"""清空所有控制点和曲线。"""
		self.control_points = []
		self.curve_points = []
		self.dragged_point_idx = None
		self.hovered_point_idx = None
		self.points_changed.emit(0)
		self.update()
	
	# ========== 鼠标交互 ==========
	
	def mousePressEvent(self, event):
		"""处理鼠标按下事件。"""
		if event.button() == Qt.LeftButton:
			self._handle_left_click(event)
		elif event.button() == Qt.RightButton:
			self._handle_right_click(event)
	
	def mouseMoveEvent(self, event):
		"""处理鼠标移动事件。"""
		x, y = event.x(), event.y()
		
		if self.dragged_point_idx is not None:
			self._update_dragged_point(x, y)
		else:
			self._detect_snap(x, y)
	
	def mouseReleaseEvent(self, event):
		"""处理鼠标释放事件。"""
		if event.button() == Qt.LeftButton:
			self.dragged_point_idx = None
			self.update()
	
	# ========== 私有方法 ==========
	
	def _handle_left_click(self, event):
		"""左键点击：吸附或添加控制点。"""
		x, y = event.x(), event.y()
		
		if self.hovered_point_idx is not None:
			# 吸附到悬停的点
			self.dragged_point_idx = self.hovered_point_idx
		else:
			# 检查是否点击了控制点
			clicked_idx = self._find_point_at(x, y)
			if clicked_idx is not None:
				self.dragged_point_idx = clicked_idx
			else:
				# 添加新点
				self.control_points.append((x, y))
				self._update_curve()
				self.points_changed.emit(len(self.control_points))
				self.update()
	
	def _handle_right_click(self, event):
		"""右键点击：删除最后一个点。"""
		if self.control_points:
			self.control_points.pop()
			self.dragged_point_idx = None
			self._update_curve()
			self.points_changed.emit(len(self.control_points))
			self.update()
	
	def _detect_snap(self, x: int, y: int):
		"""检测是否靠近任何控制点（用于吸附）。"""
		self.hovered_point_idx = None
		for i, point in enumerate(self.control_points):
			dist = self._distance(point[0], point[1], x, y)
			if dist <= self.SNAP_DISTANCE:
				self.hovered_point_idx = i
				break
		
		# 更新鼠标游标
		if self.hovered_point_idx is not None:
			self.setCursor(Qt.OpenHandCursor)
		else:
			self.setCursor(Qt.CrossCursor)
		
		self.update()
	
	def _update_dragged_point(self, x: int, y: int):
		"""更新被拖动点的位置。"""
		points_list = list(self.control_points)
		points_list[self.dragged_point_idx] = (x, y)
		self.control_points = points_list
		self._update_curve()
		self.update()
	
	def _find_point_at(self, x: int, y: int):
		"""查找指定位置附近的控制点索引。
		
		返回：
			点的索引，若未找到则返回 None
		"""
		for i, point in enumerate(self.control_points):
			dist = self._distance(point[0], point[1], x, y)
			if dist <= self.POINT_RADIUS + 5:
				return i
		return None
	
	@staticmethod
	def _distance(x1: float, y1: float, x2: float, y2: float) -> float:
		"""计算两点间距离。"""
		return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
	
	def _update_curve(self):
		"""重新计算贝塞尔曲线采样点。"""
		if len(self.control_points) >= 2:
			try:
				self.curve_points = bezier_curve(self.control_points, step=self.step)
			except Exception as e:
				print(f"Error drawing curve: {e}")
				self.curve_points = []
		else:
			self.curve_points = []
	
	# ========== 绘制 ==========
	
	def paintEvent(self, event):
		"""绘制整个画布。"""
		painter = QPainter(self)
		
		self._draw_curve(painter)
		self._draw_control_lines(painter)
		self._draw_control_points(painter)
		self._draw_point_labels(painter)
	
	def _draw_curve(self, painter: QPainter):
		"""绘制贝塞尔曲线。"""
		if len(self.curve_points) < 2:
			return
		
		painter.setPen(QPen(self.COLOR_CURVE, 2))
		for i in range(len(self.curve_points) - 1):
			p1 = self.curve_points[i]
			p2 = self.curve_points[i + 1]
			painter.drawLine(int(p1[0]), int(p1[1]), int(p2[0]), int(p2[1]))
	
	def _draw_control_lines(self, painter: QPainter):
		"""绘制控制点之间的连线。"""
		if len(self.control_points) < 2:
			return
		
		painter.setPen(QPen(self.COLOR_CONTROL_LINE, 1))
		for i in range(len(self.control_points) - 1):
			p1 = self.control_points[i]
			p2 = self.control_points[i + 1]
			painter.drawLine(int(p1[0]), int(p1[1]), int(p2[0]), int(p2[1]))
	
	def _draw_control_points(self, painter: QPainter):
		"""绘制所有控制点，根据状态使用不同颜色。"""
		for i, point in enumerate(self.control_points):
			if i == self.dragged_point_idx:
				self._draw_point(painter, point, self.COLOR_POINT_DRAGGED, 
								self.COLOR_POINT_DRAGGED_BG, size_offset=2)
			elif i == self.hovered_point_idx:
				self._draw_point(painter, point, self.COLOR_POINT_HOVERED,
								self.COLOR_POINT_HOVERED_BG, size_offset=3)
				self._draw_snap_radius(painter, point)
			else:
				self._draw_point(painter, point, self.COLOR_POINT_NORMAL,
								self.COLOR_POINT_NORMAL_BG)
	
	def _draw_point(self, painter: QPainter, point: tuple, pen_color: QColor,
					brush_color: QColor, size_offset: int = 0):
		"""绘制单个控制点。"""
		painter.setPen(QPen(pen_color, 2 if size_offset == 0 else 3))
		painter.setBrush(QBrush(brush_color))
		
		r = self.POINT_RADIUS + size_offset
		painter.drawEllipse(int(point[0]) - r, int(point[1]) - r, r * 2, r * 2)
	
	def _draw_snap_radius(self, painter: QPainter, point: tuple):
		"""绘制吸附范围圆。"""
		painter.setPen(QPen(self.COLOR_POINT_HOVERED, 1))
		painter.setBrush(QBrush(Qt.NoBrush))
		painter.drawEllipse(int(point[0]) - self.SNAP_DISTANCE,
						  int(point[1]) - self.SNAP_DISTANCE,
						  self.SNAP_DISTANCE * 2, self.SNAP_DISTANCE * 2)
	
	def _draw_point_labels(self, painter: QPainter):
		"""绘制点的坐标标签。"""
		painter.setPen(QPen(self.COLOR_POINT_LABEL))
		for i, point in enumerate(self.control_points):
			label_text = f"P{i}({int(point[0])},{int(point[1])})"
			painter.drawText(int(point[0]) + 10, int(point[1]) - 5, label_text)
