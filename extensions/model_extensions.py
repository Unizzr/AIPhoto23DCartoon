#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模型扩展模块
定义3D模型生成扩展接口
"""

from abc import abstractmethod
from typing import Dict, Any, Optional, Tuple
import numpy as np
from PIL import Image

from .base_extension import BaseExtension


class BaseModelExtension(BaseExtension):
    """
    基础模型扩展类
    所有自定义3D模型生成器都应该继承此类
    """
    
    # 模型类型标识
    model_type: str = "custom"
    
    @abstractmethod
    def generate_model(self, image: np.ndarray, **kwargs) -> Any:
        """
        从图片生成3D模型
        
        Args:
            image: 输入图片 (numpy.ndarray)
            **kwargs: 额外参数
            
        Returns:
            Any: 生成的3D模型 (通常是pyvista.PolyData)
        """
        pass
        
    def execute(self, *args, **kwargs) -> Optional[Any]:
        """
        执行扩展功能
        
        Args:
            *args: 位置参数，第一个参数应该是图片
            **kwargs: 关键字参数
            
        Returns:
            Optional[Any]: 生成的模型或None
        """
        if not args:
            return None
            
        image = args[0]
        
        # 转换为numpy数组
        if isinstance(image, Image.Image):
            image = np.array(image)
            
        return self.generate_model(image, **kwargs)


class ReliefModelExtension(BaseModelExtension):
    """
    浮雕模型扩展
    生成更有立体感的浮雕效果3D模型
    """
    
    name = "ReliefModel"
    version = "1.0.0"
    description = "浮雕模型扩展 - 生成更有立体感的浮雕效果3D模型"
    author = "Cartoon3D Team"
    model_type = "relief"
    
    def __init__(self):
        """初始化浮雕模型扩展"""
        super().__init__()
        self.set_config('height_scale', 0.3)
        self.set_config('detail_level', 1.0)
        self.set_config('smoothness', 0.5)
        
    def initialize(self) -> bool:
        """初始化扩展"""
        return True
        
    def generate_model(self, image: np.ndarray, **kwargs) -> Any:
        """
        生成浮雕模型
        
        Args:
            image: 输入图片
            
        Returns:
            pyvista.PolyData: 生成的3D模型
        """
        import pyvista as pv
        import cv2
        
        # 获取参数
        height_scale = kwargs.get('height_scale', self.get_config('height_scale'))
        detail_level = kwargs.get('detail_level', self.get_config('detail_level'))
        smoothness = kwargs.get('smoothness', self.get_config('smoothness'))
        
        # 确保是3通道
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
            
        # 1. 生成高度图 (浮雕效果)
        height_map = self._create_relief_height_map(image, height_scale, detail_level)
        
        # 2. 生成网格
        mesh = self._create_mesh_from_height_map(height_map, smoothness)
        
        # 3. 应用纹理
        mesh = self._apply_texture(mesh, image)
        
        return mesh
        
    def _create_relief_height_map(self, image, height_scale, detail_level):
        """创建浮雕高度图"""
        import cv2
        
        # 转换为灰度
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 边缘检测用于浮雕效果
        edges = cv2.Laplacian(gray, cv2.CV_64F)
        edges = cv2.convertScaleAbs(edges)
        
        # 归一化
        edges = edges.astype(np.float32) / 255.0
        gray = gray.astype(np.float32) / 255.0
        
        # 组合灰度和边缘信息
        height_map = gray * 0.6 + edges * 0.4 * detail_level
        
        # 应用高斯模糊平滑
        blur_size = int(smoothness * 10) * 2 + 1
        if blur_size > 1:
            height_map = cv2.GaussianBlur(height_map, (blur_size, blur_size), 0)
            
        # 缩放高度
        height_map = height_map * height_scale + 0.02
        
        return height_map
        
    def _create_mesh_from_height_map(self, height_map, smoothness):
        """从高度图创建网格"""
        import pyvista as pv
        import numpy as np
        
        resolution = height_map.shape[0]
        
        # 创建平面
        plane = pv.Plane(
            center=(0, 0, 0),
            direction=(0, 0, 1),
            i_size=1.0,
            j_size=1.0,
            i_resolution=resolution-1,
            j_resolution=resolution-1
        )
        
        # 获取点坐标
        points = plane.points
        
        # 应用高度图
        for i in range(resolution):
            for j in range(resolution):
                idx = i * resolution + j
                points[idx, 2] = height_map[i, j]
                
        # 更新点坐标
        plane.points = points
        
        # 计算法线
        plane = plane.compute_normals()
        
        # 平滑处理
        if smoothness > 0.3:
            n_iter = int(smoothness * 15)
            plane = plane.smooth(n_iter=n_iter)
            
        return plane
        
    def _apply_texture(self, mesh, image):
        """应用纹理"""
        import pyvista as pv
        import numpy as np
        import cv2
        
        # 调整图片尺寸
        texture_size = 512
        texture_image = cv2.resize(image, (texture_size, texture_size), interpolation=cv2.INTER_AREA)
        
        # 创建纹理
        texture = pv.numpy_to_texture(texture_image)
        
        # 生成纹理坐标
        bounds = mesh.bounds
        min_x, max_x = bounds[0], bounds[1]
        min_y, max_y = bounds[2], bounds[3]
        
        points = mesh.points
        tcoords = np.zeros((len(points), 2))
        
        tcoords[:, 0] = (points[:, 0] - min_x) / (max_x - min_x) if max_x != min_x else 0.5
        tcoords[:, 1] = (points[:, 1] - min_y) / (max_y - min_y) if max_y != min_y else 0.5
        
        # 应用纹理坐标 (PyVista规范方式)
        mesh.point_data['TCoords'] = tcoords
        if hasattr(mesh, 'active_t_coords_name'):
            mesh.active_t_coords_name = 'TCoords'
        
        return mesh


class ExtrusionModelExtension(BaseModelExtension):
    """
    挤出模型扩展
    生成基于轮廓挤出的3D模型
    """
    
    name = "ExtrusionModel"
    version = "1.0.0"
    description = "挤出模型扩展 - 生成基于轮廓挤出的3D模型"
    author = "Cartoon3D Team"
    model_type = "extrusion"
    
    def __init__(self):
        """初始化挤出模型扩展"""
        super().__init__()
        self.set_config('extrusion_height', 0.3)
        self.set_config('smoothing', True)
        self.set_config('add_base', True)
        
    def initialize(self) -> bool:
        """初始化扩展"""
        return True
        
    def generate_model(self, image: np.ndarray, **kwargs) -> Any:
        """
        生成挤出模型
        
        Args:
            image: 输入图片
            
        Returns:
            pyvista.PolyData: 生成的3D模型
        """
        import pyvista as pv
        import cv2
        import numpy as np
        
        # 获取参数
        extrusion_height = kwargs.get('extrusion_height', self.get_config('extrusion_height'))
        smoothing = kwargs.get('smoothing', self.get_config('smoothing'))
        add_base = kwargs.get('add_base', self.get_config('add_base'))
        
        # 确保是3通道
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
            
        # 1. 提取轮廓
        contours = self._extract_contours(image)
        
        if not contours:
            # 如果没有轮廓，返回简单平面
            return self._create_simple_plane(image)
            
        # 2. 创建挤出模型
        mesh = self._create_extruded_mesh(contours, extrusion_height, smoothing)
        
        # 3. 添加底座
        if add_base:
            base = self._create_base(extrusion_height)
            try:
                mesh = mesh.boolean_union(base)
            except:
                mesh = mesh + base
                
        # 4. 应用纹理
        mesh = self._apply_texture_to_extrusion(mesh, image)
        
        return mesh
        
    def _extract_contours(self, image):
        """提取轮廓"""
        import cv2
        import numpy as np
        
        # 转换为灰度
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 二值化
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # 查找轮廓
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # 过滤小轮廓
        min_area = 100
        filtered_contours = [cnt for cnt in contours if cv2.contourArea(cnt) > min_area]
        
        return filtered_contours
        
    def _create_extruded_mesh(self, contours, extrusion_height, smoothing):
        """创建挤出网格"""
        import pyvista as pv
        import numpy as np
        
        # 简化：创建一个简单的挤出矩形作为示例
        # 实际实现中可以根据轮廓创建多边形并挤出
        
        # 创建一个中心多边形
        points = []
        n_points = 64  # 圆形的点数
        
        for i in range(n_points):
            angle = 2 * np.pi * i / n_points
            x = np.cos(angle) * 0.4
            y = np.sin(angle) * 0.4
            points.append([x, y, 0])
            
        points = np.array(points)
        
        # 创建多边形数据
        poly = pv.PolyData(points)
        
        # 三角化
        poly = poly.delaunay_2d()
        
        # 挤出
        extruded = poly.extrude([0, 0, extrusion_height], capping=True)
        
        # 平滑
        if smoothing:
            extruded = extruded.smooth(n_iter=10)
            
        return extruded
        
    def _create_base(self, extrusion_height):
        """创建底座"""
        import pyvista as pv
        
        base = pv.Cylinder(
            center=(0, 0, -extrusion_height/2 - 0.1),
            direction=(0, 0, 1),
            radius=0.5,
            height=0.2,
            resolution=64
        )
        
        return base
        
    def _create_simple_plane(self, image):
        """创建简单平面"""
        import pyvista as pv
        import numpy as np
        import cv2
        
        plane = pv.Plane(
            center=(0, 0, 0),
            direction=(0, 0, 1),
            i_size=1.0,
            j_size=1.0,
            i_resolution=50,
            j_resolution=50
        )
        
        # 应用纹理
        texture_image = cv2.resize(image, (512, 512), interpolation=cv2.INTER_AREA)
        texture = pv.numpy_to_texture(texture_image)
        
        points = plane.points
        tcoords = np.zeros((len(points), 2))
        tcoords[:, 0] = (points[:, 0] + 0.5) / 1.0
        tcoords[:, 1] = (points[:, 1] + 0.5) / 1.0
        
        # 应用纹理坐标 (PyVista规范方式)
        plane.point_data['TCoords'] = tcoords
        if hasattr(plane, 'active_t_coords_name'):
            plane.active_t_coords_name = 'TCoords'
        
        return plane
        
    def _apply_texture_to_extrusion(self, mesh, image):
        """应用纹理到挤出模型"""
        import pyvista as pv
        import numpy as np
        import cv2
        
        texture_image = cv2.resize(image, (512, 512), interpolation=cv2.INTER_AREA)
        texture = pv.numpy_to_texture(texture_image)
        
        # 生成简单的纹理坐标
        bounds = mesh.bounds
        min_x, max_x = bounds[0], bounds[1]
        min_y, max_y = bounds[2], bounds[3]
        
        points = mesh.points
        tcoords = np.zeros((len(points), 2))
        
        tcoords[:, 0] = (points[:, 0] - min_x) / (max_x - min_x) if max_x != min_x else 0.5
        tcoords[:, 1] = (points[:, 1] - min_y) / (max_y - min_y) if max_y != min_y else 0.5
        
        # 应用纹理坐标 (PyVista规范方式)
        mesh.point_data['TCoords'] = tcoords
        if hasattr(mesh, 'active_t_coords_name'):
            mesh.active_t_coords_name = 'TCoords'
        
        return mesh


# 可用模型生成器列表
AVAILABLE_MODELS = {
    'relief': ReliefModelExtension,
    'extrusion': ExtrusionModelExtension
}
