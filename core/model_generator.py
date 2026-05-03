#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
3D模型生成模块
使用PyVista从卡通图片生成带纹理的3D模型
"""

import os
import numpy as np
import pyvista as pv
from PIL import Image
import cv2


class ModelGenerator:
    """3D模型生成器类"""
    
    def __init__(self):
        """初始化模型生成器"""
        self.default_resolution = 100
        self.texture_resolution = 512
        
    def generate(self, cartoon_image, smoothness=0.5, size=1.0, base_style='circle', base_height=0.2):
        """
        从卡通图片生成3D模型
        
        Args:
            cartoon_image: 卡通图片 (numpy.ndarray 或 PIL.Image)
            smoothness: 平滑度 (0.0-1.0)
            size: 尺寸比例
            base_style: 底座样式 ('circle', 'square', 'rectangle', 'heart', 'star')
            base_height: 底座高度比例
            
        Returns:
            pyvista.PolyData: 生成的3D模型
        """
        # 转换为numpy数组
        if isinstance(cartoon_image, Image.Image):
            cartoon_image = np.array(cartoon_image)
            
        # 预处理图片
        processed_image = self._preprocess_image(cartoon_image)
        
        # 生成高度图
        height_map = self._create_height_map(processed_image, smoothness)
        
        # 生成主体模型 (平面变形)
        main_mesh = self._create_main_mesh(height_map, size)
        
        # 生成底座
        base_mesh = self._create_base(base_style, size, base_height)
        
        # 合并模型
        combined_mesh = self._combine_meshes(main_mesh, base_mesh)
        
        # 应用纹理
        textured_mesh = self._apply_texture(combined_mesh, processed_image)
        
        # 平滑处理
        if smoothness > 0.3:
            textured_mesh = self._smooth_mesh(textured_mesh, smoothness)
            
        return textured_mesh
        
    def _preprocess_image(self, image):
        """
        预处理图片用于3D生成
        
        Args:
            image: 输入图片
            
        Returns:
            numpy.ndarray: 预处理后的图片
        """
        # 确保是3通道
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
            
        # 调整尺寸
        target_size = (self.texture_resolution, self.texture_resolution)
        image = cv2.resize(image, target_size, interpolation=cv2.INTER_AREA)
        
        return image
        
    def _create_height_map(self, image, smoothness=0.5):
        """
        从图片创建高度图
        
        Args:
            image: 输入图片
            smoothness: 平滑度
            
        Returns:
            numpy.ndarray: 高度图
        """
        # 转换为灰度
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 归一化到 [0, 1]
        height_map = gray.astype(np.float32) / 255.0
        
        # 应用高斯模糊
        blur_size = int(smoothness * 10) * 2 + 1  # 必须是奇数
        if blur_size > 1:
            height_map = cv2.GaussianBlur(height_map, (blur_size, blur_size), 0)
            
        # 调整高度范围
        height_map = height_map * 0.3 + 0.05  # 最小高度0.05，最大0.35
        
        return height_map
        
    def _create_main_mesh(self, height_map, size=1.0):
        """
        创建主体网格 (从高度图生成平面变形)
        
        Args:
            height_map: 高度图
            size: 尺寸比例
            
        Returns:
            pyvista.PolyData: 主体网格
        """
        # 创建平面
        resolution = height_map.shape[0]
        plane = pv.Plane(
            center=(0, 0, 0),
            direction=(0, 0, 1),
            i_size=size,
            j_size=size,
            i_resolution=resolution-1,
            j_resolution=resolution-1
        )
        
        # 获取点坐标
        points = plane.points
        
        # 应用高度图
        for i in range(resolution):
            for j in range(resolution):
                idx = i * resolution + j
                # 调整高度 (Z轴)
                points[idx, 2] = height_map[i, j] * size * 0.5
                
        # 更新点坐标
        plane.points = points
        
        # 计算法线
        plane = plane.compute_normals()
        
        return plane
        
    def _create_base(self, style='circle', size=1.0, height=0.2):
        """
        创建底座
        
        Args:
            style: 底座样式
            size: 尺寸比例
            height: 高度比例
            
        Returns:
            pyvista.PolyData: 底座网格
        """
        base_size = size * 0.6
        base_height = height * size
        
        if style == 'circle':
            # 圆形底座
            cylinder = pv.Cylinder(
                center=(0, 0, -base_height/2),
                direction=(0, 0, 1),
                radius=base_size/2,
                height=base_height,
                resolution=64
            )
            return cylinder
            
        elif style == 'square':
            # 方形底座
            cube = pv.Cube(
                center=(0, 0, -base_height/2),
                x_length=base_size,
                y_length=base_size,
                z_length=base_height
            )
            return cube
            
        elif style == 'rectangle':
            # 长方形底座
            cube = pv.Cube(
                center=(0, 0, -base_height/2),
                x_length=base_size * 1.2,
                y_length=base_size * 0.8,
                z_length=base_height
            )
            return cube
            
        elif style == 'heart':
            # 心形底座 (使用参数方程近似)
            return self._create_heart_base(base_size, base_height)
            
        elif style == 'star':
            # 星形底座
            return self._create_star_base(base_size, base_height)
            
        else:
            # 默认圆形
            cylinder = pv.Cylinder(
                center=(0, 0, -base_height/2),
                direction=(0, 0, 1),
                radius=base_size/2,
                height=base_height,
                resolution=64
            )
            return cylinder
            
    def _create_heart_base(self, size, height):
        """
        创建心形底座
        
        Args:
            size: 尺寸
            height: 高度
            
        Returns:
            pyvista.PolyData: 心形底座
        """
        # 使用参数方程生成心形
        theta = np.linspace(0, 2*np.pi, 100)
        x = 16 * np.sin(theta)**3
        y = 13 * np.cos(theta) - 5 * np.cos(2*theta) - 2 * np.cos(3*theta) - np.cos(4*theta)
        
        # 归一化
        max_val = max(np.max(np.abs(x)), np.max(np.abs(y)))
        x = x / max_val * size / 2
        y = y / max_val * size / 2
        
        # 创建多边形
        points = np.column_stack([x, y, np.zeros_like(x)])
        poly = pv.PolyData(points)
        
        # 三角化
        poly = poly.delaunay_2d()
        
        # 挤出
        base = poly.extrude([0, 0, -height], capping=True)
        
        return base
        
    def _create_star_base(self, size, height, n_points=5):
        """
        创建星形底座
        
        Args:
            size: 尺寸
            height: 高度
            n_points: 星形点数
            
        Returns:
            pyvista.PolyData: 星形底座
        """
        # 生成星形点
        angles = np.linspace(0, 2*np.pi, n_points*2, endpoint=False)
        radii = np.array([size/2, size/4] * n_points)
        
        x = radii * np.cos(angles)
        y = radii * np.sin(angles)
        
        # 创建多边形
        points = np.column_stack([x, y, np.zeros_like(x)])
        poly = pv.PolyData(points)
        
        # 三角化
        poly = poly.delaunay_2d()
        
        # 挤出
        base = poly.extrude([0, 0, -height], capping=True)
        
        return base
        
    def _combine_meshes(self, mesh1, mesh2):
        """
        合并多个网格
        
        Args:
            mesh1: 第一个网格
            mesh2: 第二个网格
            
        Returns:
            pyvista.PolyData: 合并后的网格
        """
        # 使用Boolean操作合并
        try:
            combined = mesh1.boolean_union(mesh2)
        except:
            # 如果Boolean操作失败，简单合并点和面
            combined = mesh1 + mesh2
            
        return combined
        
    def _apply_texture(self, mesh, image):
        """
        应用纹理到网格
        
        Args:
            mesh: 网格
            image: 纹理图片
            
        Returns:
            pyvista.PolyData: 带纹理的网格
        """
        # 确保图片是正确的格式
        if isinstance(image, np.ndarray):
            # 转换为PIL Image
            if image.dtype == np.float32:
                image = (image * 255).clip(0, 255).astype(np.uint8)
            pil_image = Image.fromarray(image)
        else:
            pil_image = image
            
        # 创建纹理
        texture = pv.numpy_to_texture(np.array(pil_image))
        
        # 生成纹理坐标 (平面映射)
        # 获取点的边界
        bounds = mesh.bounds
        min_x, max_x = bounds[0], bounds[1]
        min_y, max_y = bounds[2], bounds[3]
        
        # 计算纹理坐标
        points = mesh.points
        tcoords = np.zeros((len(points), 2))
        
        tcoords[:, 0] = (points[:, 0] - min_x) / (max_x - min_x) if max_x != min_x else 0.5
        tcoords[:, 1] = (points[:, 1] - min_y) / (max_y - min_y) if max_y != min_y else 0.5
        
        # 应用纹理坐标 (PyVista规范方式)
        # 使用 point_data 设置纹理坐标，然后激活
        mesh.point_data['TCoords'] = tcoords
        # 设置为活动纹理坐标
        if hasattr(mesh, 'active_t_coords_name'):
            mesh.active_t_coords_name = 'TCoords'
        
        return mesh
        
    def _smooth_mesh(self, mesh, smoothness=0.5):
        """
        平滑网格
        
        Args:
            mesh: 输入网格
            smoothness: 平滑度 (0.0-1.0)
            
        Returns:
            pyvista.PolyData: 平滑后的网格
        """
        # 计算迭代次数
        n_iter = int(smoothness * 20)
        
        if n_iter > 0:
            # 使用Taubin平滑
            mesh = mesh.smooth(n_iter=n_iter, relaxation_factor=0.1)
            
        return mesh
        
    def export(self, mesh, file_path, format_type='obj'):
        """
        导出网格到文件
        
        Args:
            mesh: 网格对象
            file_path: 输出文件路径
            format_type: 格式类型 ('obj', 'stl')
        """
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # 根据格式导出
        if format_type.lower() == 'obj':
            mesh.save(file_path, binary=False)
        elif format_type.lower() == 'stl':
            mesh.save(file_path, binary=True)
        else:
            raise ValueError(f"不支持的格式: {format_type}")
            
    def generate_simple_model(self, image, size=1.0):
        """
        生成简单的3D模型 (备用方法)
        
        Args:
            image: 输入图片
            size: 尺寸比例
            
        Returns:
            pyvista.PolyData: 简单模型
        """
        if isinstance(image, Image.Image):
            image = np.array(image)
            
        # 创建简单的平面
        plane = pv.Plane(
            center=(0, 0, 0),
            direction=(0, 0, 1),
            i_size=size,
            j_size=size,
            i_resolution=10,
            j_resolution=10
        )
        
        # 应用纹理
        if isinstance(image, np.ndarray):
            if image.dtype == np.float32:
                image = (image * 255).clip(0, 255).astype(np.uint8)
            pil_image = Image.fromarray(image)
        else:
            pil_image = image
            
        texture = pv.numpy_to_texture(np.array(pil_image))
        
        # 生成纹理坐标
        points = plane.points
        tcoords = np.zeros((len(points), 2))
        tcoords[:, 0] = (points[:, 0] + size/2) / size
        tcoords[:, 1] = (points[:, 1] + size/2) / size
        
        # 应用纹理坐标 (PyVista规范方式)
        plane.point_data['TCoords'] = tcoords
        if hasattr(plane, 'active_t_coords_name'):
            plane.active_t_coords_name = 'TCoords'
        
        return plane
        
    def add_decoration(self, mesh, decoration_type='border', size=1.0):
        """
        添加装饰元素
        
        Args:
            mesh: 输入网格
            decoration_type: 装饰类型
            size: 尺寸比例
            
        Returns:
            pyvista.PolyData: 带装饰的网格
        """
        if decoration_type == 'border':
            # 添加边框
            border = pv.Cylinder(
                center=(0, 0, 0.01),
                direction=(0, 0, 1),
                radius=size*0.55,
                height=0.02,
                capping=False,
                resolution=64
            )
            # 合并
            try:
                mesh = mesh.boolean_union(border)
            except:
                mesh = mesh + border
                
        return mesh
