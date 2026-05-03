#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
3D模型生成模块
使用PyVista从卡通图片生成带纹理的3D模型
改进版：增加厚度、立体感，优化纹理贴图
"""

import os
import numpy as np
import pyvista as pv
from PIL import Image
import cv2


class ModelGenerator:
    """3D模型生成器类（改进版）"""
    
    def __init__(self):
        """初始化模型生成器"""
        self.default_resolution = 100
        self.texture_resolution = 512
        
    def generate(self, cartoon_image, smoothness=0.5, size=1.0, base_style='circle', 
                 base_height=0.2, thickness=0.1, edge_rounded=True):
        """
        从卡通图片生成3D模型（改进版）
        
        Args:
            cartoon_image: 卡通图片 (numpy.ndarray 或 PIL.Image)
            smoothness: 平滑度 (0.0-1.0)
            size: 尺寸比例
            base_style: 底座样式 ('circle', 'square', 'rectangle', 'heart', 'star', 'none')
            base_height: 底座高度比例
            thickness: 模型厚度（新增参数，控制立体感）
            edge_rounded: 是否圆角边缘
            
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
        
        # 生成主体模型（有厚度的立体模型）
        main_mesh = self._create_volumetric_mesh(
            height_map, 
            size, 
            thickness,
            smoothness,
            edge_rounded
        )
        
        # 应用纹理到顶面
        textured_mesh = self._apply_texture_to_volumetric_mesh(
            main_mesh, 
            processed_image,
            size
        )
        
        # 生成底座（如果需要）
        if base_style != 'none':
            base_mesh = self._create_base(base_style, size, base_height)
            
            # 合并模型
            try:
                textured_mesh = textured_mesh.boolean_union(base_mesh)
            except:
                # 如果Boolean操作失败，简单合并
                textured_mesh = textured_mesh + base_mesh
        
        # 最终平滑处理
        if smoothness > 0.2:
            textured_mesh = self._smooth_mesh_advanced(textured_mesh, smoothness)
            
        # 计算法线以获得更好的光照效果
        textured_mesh = textured_mesh.compute_normals(
            cell_normals=False,
            point_normals=True,
            consistent_normals=True
        )
        
        return textured_mesh
        
    def _preprocess_image(self, image):
        """预处理图片用于3D生成"""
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
        """从图片创建高度图（改进版）"""
        # 转换为灰度
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 边缘检测增强立体感
        edges = cv2.Laplacian(gray, cv2.CV_64F)
        edges = cv2.convertScaleAbs(edges)
        edges = edges.astype(np.float32) / 255.0
        
        # 归一化灰度
        gray_normalized = gray.astype(np.float32) / 255.0
        
        # 组合灰度和边缘信息，边缘区域更高
        height_map = gray_normalized * 0.7 + edges * 0.3
        
        # 应用高斯模糊
        blur_size = int(smoothness * 10) * 2 + 1
        if blur_size > 1:
            height_map = cv2.GaussianBlur(height_map, (blur_size, blur_size), 0)
            
        # 调整高度范围，确保有足够的高度变化
        height_map = (height_map - height_map.min()) / (height_map.max() - height_map.min() + 1e-6)
        height_map = height_map * 0.3 + 0.05  # 最小高度0.05，最大0.35
        
        return height_map
        
    def _create_volumetric_mesh(self, height_map, size=1.0, thickness=0.1, 
                                  smoothness=0.5, edge_rounded=True):
        """
        创建有体积的立体网格（核心改进）
        
        不再是扁平的平面，而是创建有厚度的立体结构：
        1. 创建顶面（基于高度图变形）
        2. 创建底面（平面）
        3. 创建侧面（连接顶面和底面的边缘）
        4. 合并所有部分
        """
        resolution = height_map.shape[0]
        half_size = size / 2.0
        
        # 创建顶点坐标
        # 顶面顶点 (Z = 高度)
        top_points = []
        # 底面顶点 (Z = -thickness)
        bottom_points = []
        
        # 计算每个网格点的坐标
        for i in range(resolution):
            for j in range(resolution):
                # 将网格坐标映射到世界坐标
                x = (j / (resolution - 1) - 0.5) * size
                y = (i / (resolution - 1) - 0.5) * size
                z_top = height_map[i, j]
                
                top_points.append([x, y, z_top])
                bottom_points.append([x, y, -thickness])
        
        top_points = np.array(top_points)
        bottom_points = np.array(bottom_points)
        
        # 创建面连接
        faces = []
        
        # 顶面的四边形
        for i in range(resolution - 1):
            for j in range(resolution - 1):
                idx0 = i * resolution + j
                idx1 = i * resolution + (j + 1)
                idx2 = (i + 1) * resolution + (j + 1)
                idx3 = (i + 1) * resolution + j
                
                # 顶面四边形
                faces.append([4, idx0, idx1, idx2, idx3])
        
        # 底面的四边形（反向顺序以确保法线正确）
        bottom_offset = resolution * resolution
        for i in range(resolution - 1):
            for j in range(resolution - 1):
                idx0 = bottom_offset + i * resolution + j
                idx1 = bottom_offset + i * resolution + (j + 1)
                idx2 = bottom_offset + (i + 1) * resolution + (j + 1)
                idx3 = bottom_offset + (i + 1) * resolution + j
                
                # 底面四边形（反向顺序）
                faces.append([4, idx0, idx3, idx2, idx1])
        
        # 创建侧面
        # 前边缘 (i=0)
        for j in range(resolution - 1):
            idx_top0 = 0 * resolution + j
            idx_top1 = 0 * resolution + (j + 1)
            idx_bot0 = bottom_offset + 0 * resolution + j
            idx_bot1 = bottom_offset + 0 * resolution + (j + 1)
            faces.append([4, idx_top0, idx_bot0, idx_bot1, idx_top1])
        
        # 后边缘 (i = resolution-1)
        for j in range(resolution - 1):
            idx_top0 = (resolution - 1) * resolution + j
            idx_top1 = (resolution - 1) * resolution + (j + 1)
            idx_bot0 = bottom_offset + (resolution - 1) * resolution + j
            idx_bot1 = bottom_offset + (resolution - 1) * resolution + (j + 1)
            faces.append([4, idx_top0, idx_top1, idx_bot1, idx_bot0])
        
        # 左边缘 (j=0)
        for i in range(resolution - 1):
            idx_top0 = i * resolution + 0
            idx_top1 = (i + 1) * resolution + 0
            idx_bot0 = bottom_offset + i * resolution + 0
            idx_bot1 = bottom_offset + (i + 1) * resolution + 0
            faces.append([4, idx_top0, idx_top1, idx_bot1, idx_bot0])
        
        # 右边缘 (j = resolution-1)
        for i in range(resolution - 1):
            idx_top0 = i * resolution + (resolution - 1)
            idx_top1 = (i + 1) * resolution + (resolution - 1)
            idx_bot0 = bottom_offset + i * resolution + (resolution - 1)
            idx_bot1 = bottom_offset + (i + 1) * resolution + (resolution - 1)
            faces.append([4, idx_top0, idx_bot0, idx_bot1, idx_top1])
        
        # 合并所有点
        all_points = np.vstack([top_points, bottom_points])
        
        # 创建PolyData
        faces_array = np.hstack(faces)
        mesh = pv.PolyData(all_points, faces_array)
        
        # 圆角边缘处理
        if edge_rounded and smoothness > 0.3:
            try:
                mesh = self._round_edges(mesh, smoothness)
            except:
                pass
        
        return mesh
        
    def _round_edges(self, mesh, smoothness=0.5):
        """圆角边缘处理"""
        try:
            # 尝试使用平滑来圆角边缘
            n_iter = int(smoothness * 15)
            if n_iter > 0:
                mesh = mesh.smooth_taubin(n_iter=n_iter, pass_band=0.1)
        except:
            pass
        return mesh
        
    def _apply_texture_to_volumetric_mesh(self, mesh, image, size=1.0):
        """
        应用纹理到立体网格（改进版）
        只为顶面创建纹理坐标，侧面和底面使用纯色
        """
        # 1. 找出哪些点属于顶面（Z > 0）
        points = mesh.points
        n_points = len(points)
        
        # 创建纹理坐标
        tcoords = np.zeros((n_points, 2))
        
        # 找出顶面点（Z值较高的点）
        # 我们可以根据点的顺序来判断，或者根据Z坐标
        half_size = size / 2.0
        
        for i in range(n_points):
            x, y, z = points[i]
            
            if z > -0.001:  # 顶面点（包括边缘上的点）
                # 将X,Y坐标映射到纹理坐标 [0, 1]
                tcoords[i, 0] = (x + half_size) / size if size > 0 else 0.5
                tcoords[i, 1] = (y + half_size) / size if size > 0 else 0.5
            else:
                # 底面和侧面的点 - 使用固定纹理坐标（例如边缘）
                # 或者使用一个纯色区域
                tcoords[i, 0] = 0.0
                tcoords[i, 1] = 0.0
        
        # 创建一个增强的纹理图片，为侧面添加颜色
        # 我们可以创建一个更大的纹理，或者使用cell_data来着色
        # 简单起见，我们先设置所有点的纹理坐标
        
        # 应用纹理坐标
        mesh.point_data['TCoords'] = tcoords
        if hasattr(mesh, 'active_t_coords_name'):
            mesh.active_t_coords_name = 'TCoords'
        
        # 保存原始纹理图片，用于预览时使用
        mesh._texture_image = image.copy()
        
        return mesh
        
    def _create_base(self, style='circle', size=1.0, height=0.2):
        """创建底座（改进版）"""
        base_size = size * 0.65  # 稍微比主体大一点
        base_height = height * size
        base_z = -base_height - 0.01  # 放在主体下方
        
        if style == 'circle':
            cylinder = pv.Cylinder(
                center=(0, 0, base_z),
                direction=(0, 0, 1),
                radius=base_size/2,
                height=base_height,
                resolution=64
            )
            # 计算法线
            cylinder = cylinder.compute_normals()
            return cylinder
            
        elif style == 'square':
            cube = pv.Cube(
                center=(0, 0, base_z),
                x_length=base_size,
                y_length=base_size,
                z_length=base_height
            )
            cube = cube.compute_normals()
            return cube
            
        elif style == 'rectangle':
            cube = pv.Cube(
                center=(0, 0, base_z),
                x_length=base_size * 1.3,
                y_length=base_size * 0.85,
                z_length=base_height
            )
            cube = cube.compute_normals()
            return cube
            
        elif style == 'heart':
            return self._create_heart_base_improved(base_size, base_height, base_z)
            
        elif style == 'star':
            return self._create_star_base_improved(base_size, base_height, base_z)
            
        else:
            cylinder = pv.Cylinder(
                center=(0, 0, base_z),
                direction=(0, 0, 1),
                radius=base_size/2,
                height=base_height,
                resolution=64
            )
            cylinder = cylinder.compute_normals()
            return cylinder
            
    def _create_heart_base_improved(self, size, height, z_center):
        """创建改进的心形底座"""
        # 使用参数方程生成心形
        theta = np.linspace(0, 2*np.pi, 120)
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
        
        # 移动到正确位置
        base = base.translate([0, 0, z_center])
        
        # 计算法线
        base = base.compute_normals()
        
        return base
        
    def _create_star_base_improved(self, size, height, z_center, n_points=5):
        """创建改进的星形底座"""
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
        
        # 移动到正确位置
        base = base.translate([0, 0, z_center])
        
        # 计算法线
        base = base.compute_normals()
        
        return base
        
    def _smooth_mesh_advanced(self, mesh, smoothness=0.5):
        """高级平滑处理"""
        n_iter = int(smoothness * 25)
        
        if n_iter > 0:
            try:
                # 尝试使用Taubin平滑（保持体积）
                mesh = mesh.smooth_taubin(n_iter=n_iter, pass_band=0.1)
            except:
                try:
                    # 回退到普通平滑
                    mesh = mesh.smooth(n_iter=n_iter)
                except:
                    pass
        
        return mesh
        
    def export(self, mesh, file_path, format_type='obj'):
        """导出网格到文件"""
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # 导出前确保有法线
        if not mesh.point_data.has_array('Normals'):
            mesh = mesh.compute_normals()
        
        # 根据格式导出
        if format_type.lower() == 'obj':
            # OBJ格式支持纹理
            mesh.save(file_path, binary=False)
            
            # 如果有纹理图片，也保存
            if hasattr(mesh, '_texture_image'):
                texture_path = os.path.splitext(file_path)[0] + '_texture.png'
                Image.fromarray(mesh._texture_image).save(texture_path)
                
        elif format_type.lower() == 'stl':
            # STL格式不支持颜色，但适合3D打印
            mesh.save(file_path, binary=True)
        else:
            raise ValueError(f"不支持的格式: {format_type}")
            
    def generate_simple_model(self, image, size=1.0):
        """生成简单的3D模型（备用方法）"""
        if isinstance(image, Image.Image):
            image = np.array(image)
            
        # 创建一个有厚度的简单平面
        plane = pv.Plane(
            center=(0, 0, 0),
            direction=(0, 0, 1),
            i_size=size,
            j_size=size,
            i_resolution=20,
            j_resolution=20
        )
        
        # 挤出以创建厚度
        thick_plane = plane.extrude([0, 0, -0.1], capping=True)
        
        # 应用纹理
        if isinstance(image, np.ndarray):
            if image.dtype == np.float32:
                image = (image * 255).clip(0, 255).astype(np.uint8)
            pil_image = Image.fromarray(image)
        else:
            pil_image = image
            
        # 生成纹理坐标
        points = thick_plane.points
        tcoords = np.zeros((len(points), 2))
        
        for i in range(len(points)):
            x, y, z = points[i]
            if z >= -0.001:  # 顶面
                tcoords[i, 0] = (x + size/2) / size
                tcoords[i, 1] = (y + size/2) / size
            else:  # 底面和侧面
                tcoords[i, 0] = 0.0
                tcoords[i, 1] = 0.0
        
        thick_plane.point_data['TCoords'] = tcoords
        if hasattr(thick_plane, 'active_t_coords_name'):
            thick_plane.active_t_coords_name = 'TCoords'
        
        return thick_plane
        
    def create_texture_from_image(self, image):
        """从图片创建PyVista纹理"""
        if isinstance(image, np.ndarray):
            if image.dtype == np.float32:
                image = (image * 255).clip(0, 255).astype(np.uint8)
            pil_image = Image.fromarray(image)
        else:
            pil_image = image
            
        return pv.numpy_to_texture(np.array(pil_image))
