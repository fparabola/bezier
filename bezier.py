import numbers
from typing import Union

Number = Union[int, float]

def _is_iterable_point(x):
	return isinstance(x, (list, tuple))

def lerp(a, b, t: float, clamp: bool = True):
	"""
	线性插值。

	参数:
	- a, b: 标量（int/float）或等长点（list/tuple），支持2D/3D等。
	- t: 插值参数，0 返回 a，1 返回 b。
	- clamp: 是否将 t 限制到 [0, 1]（默认 True）。

	返回与 a/b 类型匹配的插值结果。
	"""
	if clamp:
		t = max(0.0, min(1.0, float(t)))

	if isinstance(a, numbers.Real) and isinstance(b, numbers.Real):
		return a + (b - a) * t

	if _is_iterable_point(a) and _is_iterable_point(b):
		if len(a) != len(b):
			raise ValueError("Point lengths differ: {} vs {}".format(len(a), len(b)))
		# 对每个分量做插值；递归时禁用 clamp（顶层已经处理）
		result = [lerp(ai, bi, t, clamp=False) for ai, bi in zip(a, b)]
		return type(a)(result)

	raise TypeError("Unsupported types for lerp: {} and {}".format(type(a), type(b)))


def interpolate_points(points, t: float, clamp: bool = True):
	"""
	对一组点进行线性插值。相邻两两之间组成线段，沿各线段进行插值。

	参数:
	- points: 点的列表（每个点为标量、tuple 或 list）。
	- t: 插值参数（0 返回原点列表，1 返回往下一层迭代的结果）。
	- clamp: 是否限制 t 到 [0, 1]（默认 True）。

	返回: 与输入等长的插值后点列表。
	"""
	if len(points) < 2:
		return list(points)

	if clamp:
		t = max(0.0, min(1.0, float(t)))

	# 对相邻两两点进行 lerp
	result = [lerp(points[i], points[i + 1], t, clamp=False) for i in range(len(points) - 1)]
	return result


def bezier(points, t: float, clamp: bool = True):
	"""
	使用 De Casteljau 算法计算贝塞尔曲线上的点。

	参数:
	- points: 控制点列表（标量、tuple 或 list）。
	- t: 曲线参数，0 返回第一个控制点，1 返回最后一个控制点。
	- clamp: 是否限制 t 到 [0, 1]（默认 True）。

	返回: 曲线上的插值点，类型同输入点。
	"""
	if len(points) == 0:
		raise ValueError("At least one control point required")

	if clamp:
		t = max(0.0, min(1.0, float(t)))

	current = list(points)
	while len(current) > 1:
		current = interpolate_points(current, t, clamp=False)

	return current[0]


def bezier_curve(points, step: float = 0.1):
	"""
	生成贝塞尔曲线上的所有点。

	参数:
	- points: 控制点列表。
	- step: t 的增量步长，范围 (0, 1]。越小采样点越多。

	返回: 从 t=0 到 t=1 的曲线点列表。
	"""
	if step <= 0 or step > 1:
		raise ValueError("step must be in (0, 1]")

	curve_points = []
	t = 0.0
	while t <= 1.0 + 1e-9:  # 浮点数精度容差
		curve_points.append(bezier(points, t, clamp=False))
		t += step

	return curve_points


if __name__ == '__main__':
	# 示例与简单测试
	print('Scalar lerp 0 -> 10 at t=0.25:', lerp(0, 10, 0.25))
	print('2D lerp (0,0) -> (10,20) at t=0.5:', lerp((0, 0), (10, 20), 0.5))
	print('3D lerp [0,0,0] -> [1,2,3] at t=0.1:', lerp([0, 0, 0], [1, 2, 3], 0.1))
	print('t outside [0,1] clamped (t=1.5):', lerp(0, 10, 1.5))
	print('no clamp (t=1.5) -> allows extrapolation:', lerp(0, 10, 1.5, clamp=False))
	
	print('\n--- interpolate_points tests ---')
	# 测试标量点序列
	scalars = [0, 10, 5]
	print('Scalars [0, 10, 5] at t=0.5:', interpolate_points(scalars, 0.5))
	
	# 测试 2D 点序列
	points_2d = [(0, 0), (10, 10), (20, 0)]
	print('2D points at t=0.5:', interpolate_points(points_2d, 0.5))
	print('2D points at t=0.25:', interpolate_points(points_2d, 0.25))
	
	# 测试 3D 点序列
	points_3d = [[0, 0, 0], [1, 1, 1], [2, 0, 2]]
	print('3D points at t=0.3:', interpolate_points(points_3d, 0.3))
	
	# 边界情况
	print('Single point [5]:', interpolate_points([5], 0.5))
	print('Two points [(0, 0), (10, 10)] at t=0.5:', interpolate_points([(0, 0), (10, 10)], 0.5))
	
	print('\n--- bezier curve tests ---')
	# 二次贝塞尔曲线（3个控制点）
	quad_points = [(0, 0), (5, 10), (10, 0)]
	print('Quadratic bezier at t=0.0:', bezier(quad_points, 0.0))
	print('Quadratic bezier at t=0.5:', bezier(quad_points, 0.5))
	print('Quadratic bezier at t=1.0:', bezier(quad_points, 1.0))
	
	# 三次贝塞尔曲线（4个控制点）
	cubic_points = [(0, 0), (5, 10), (10, 10), (15, 0)]
	print('\nCubic bezier at t=0.0:', bezier(cubic_points, 0.0))
	print('Cubic bezier at t=0.25:', bezier(cubic_points, 0.25))
	print('Cubic bezier at t=0.5:', bezier(cubic_points, 0.5))
	print('Cubic bezier at t=0.75:', bezier(cubic_points, 0.75))
	print('Cubic bezier at t=1.0:', bezier(cubic_points, 1.0))
	
	# 3D 贝塞尔曲线
	curve_3d = [[0, 0, 0], [5, 5, 10], [10, 0, 5]]
	print('\n3D quadratic bezier at t=0.5:', bezier(curve_3d, 0.5))
	
	# 生成曲线采样点（动画或绘制用）
	print('\n--- Bezier curve sampling ---')
	samples = [bezier(cubic_points, t/10) for t in range(11)]
	print('Cubic bezier sampled at t=0.0,0.1,...,1.0:')
	for i, pt in enumerate(samples):
		print(f'  t={i*0.1:.1f}: {pt}')
	
	print('\n--- bezier_curve function tests ---')
	# 步长 0.25
	curve_025 = bezier_curve(quad_points, step=0.25)
	print(f'Quadratic bezier with step=0.25 ({len(curve_025)} points):')
	for i, pt in enumerate(curve_025):
		print(f'  {i}: {pt}')
	
	# 步长 0.1
	curve_01 = bezier_curve(cubic_points, step=0.1)
	print(f'\nCubic bezier with step=0.1 ({len(curve_01)} points):')
	for i, pt in enumerate(curve_01):
		print(f'  {i}: {pt}')
	
	# 3D 曲线
	curve_3d_fine = bezier_curve(curve_3d, step=0.2)
	print(f'\n3D quadratic bezier with step=0.2 ({len(curve_3d_fine)} points):')
	for i, pt in enumerate(curve_3d_fine):
		print(f'  {i}: {pt}')



