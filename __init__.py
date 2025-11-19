"""
贝塞尔曲线编辑器包。

提供交互式贝塞尔曲线编辑功能和相关算法。

模块：
- bezier: 贝塞尔曲线算法核心
- canvas: 绘制画布 (BezierCanvas)
- ui: 应用窗口 (BezierGUI)
- main: 应用程序入口

示例：
    # 作为应用运行
    python -m bezier.main
    
    # 使用算法
    from bezier import bezier_curve
    points = [(0, 0), (5, 10), (10, 0)]
    curve = bezier_curve(points, step=0.1)
    
    # 使用 UI 组件
    from bezier.canvas import BezierCanvas
    from bezier.ui import BezierGUI
"""

__version__ = '1.0.0'
__author__ = 'Bezier Editor Contributors'

from .bezier import lerp, interpolate_points, bezier, bezier_curve

__all__ = [
    'lerp',
    'interpolate_points',
    'bezier',
    'bezier_curve',
]
