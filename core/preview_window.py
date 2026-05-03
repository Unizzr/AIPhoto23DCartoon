#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
3D预览窗口模块
使用PyVista实现交互式3D预览（改进版：优化光照、阴影效果）
"""

import numpy as np
import pyvista as pv
from typing import Optional, Any
from PIL import Image


class PreviewWindow:
    """3D预览窗口类（改进版）"""
    
    def __init__(self, title="3D卡通摆件预览", size=(900, 700)):
        """
        初始化预览窗口
        
        Args:
            title: 窗口标题
            size: 窗口尺寸 (width, height)
        """
        self.title = title
        self.size = size
        self.plotter: Optional[Any] = None
        self.current_mesh = None
        self.background_color = '#f0f0f5'  # 更柔和的背景色
        self._use_background = False
        
        # 尝试导入pyvistaqt用于后台预览
        try:
            from pyvistaqt import BackgroundPlotter
            self._BackgroundPlotter = BackgroundPlotter
            self._use_background = True
        except ImportError:
            self._BackgroundPlotter = None
            self._use_background = False
            
    def _create_plotter(self):
        """创建绘图器（改进版：优化光照和渲染）"""
        if self._use_background and self._BackgroundPlotter:
            # 使用后台绘图器（支持多窗口）
            plotter = self._BackgroundPlotter(
                title=self.title,
                window_size=self.size,
                auto_update=False
            )
        else:
            # 使用标准绘图器
            plotter = pv.Plotter(
                title=self.title,
                window_size=self.size
            )
            
        # 优化设置
        self._setup_advanced_lighting(plotter)
        
        return plotter
        
    def _setup_advanced_lighting(self, plotter):
        """
        设置高级光照效果（改进版）
        配置多光源、阴影、材质效果
        """
        # 设置背景颜色
        plotter.set_background(self.background_color)
        
        # 启用抗锯齿
        try:
            plotter.enable_anti_aliasing()
        except:
            pass
        
        # 配置多个光源
        try:
            # 移除默认光源
            plotter.remove_all_lights()
            
            # 主光源（偏右上，模拟自然光）
            key_light = pv.Light(
                position=(1, 1, 1),
                focal_point=(0, 0, 0),
                color='white',
                intensity=0.8
            )
            plotter.add_light(key_light)
            
            # 补光源（左下，减少阴影过暗）
            fill_light = pv.Light(
                position=(-1, -0.5, 0.5),
                focal_point=(0, 0, 0),
                color='white',
                intensity=0.4
            )
            plotter.add_light(fill_light)
            
            # 背光源（增加立体感）
            rim_light = pv.Light(
                position=(0, -1, 1),
                focal_point=(0, 0, 0),
                color='white',
                intensity=0.3
            )
            plotter.add_light(rim_light)
            
            # 环境光
            plotter.enable_lightkit()  # 使用PyVista的高级光照系统
            
        except Exception as e:
            # 如果高级光照失败，回退到默认
            try:
                plotter.enable_eye_dome_lighting()  # 简单的增强效果
            except:
                pass
                
    def show(self, mesh, texture_image=None, show_axes=True, show_grid=True):
        """
        显示3D模型（改进版）
        
        Args:
            mesh: 3D网格 (pyvista.PolyData)
            texture_image: 纹理图片 (可选)
            show_axes: 是否显示坐标轴
            show_grid: 是否显示网格
        """
        self.current_mesh = mesh
        
        # 创建绘图器
        if self.plotter is None:
            self.plotter = self._create_plotter()
        elif self._use_background:
            # 后台模式下可以检查是否打开
            if hasattr(self.plotter, 'is_open') and not self.plotter.is_open():
                self.plotter = self._create_plotter()
                
        # 清除之前的内容
        if hasattr(self.plotter, 'clear'):
            self.plotter.clear()
        
        # 准备纹理
        texture = None
        
        # 优先使用mesh中保存的纹理图片
        if hasattr(mesh, '_texture_image') and mesh._texture_image is not None:
            texture_image = mesh._texture_image
            
        if texture_image is not None:
            texture = self._create_texture_from_image(texture_image)
        
        # 安全检查网格是否有纹理坐标
        has_tcoords = self._check_has_texture_coords(mesh)
        
        # 绘制网格
        self._add_mesh_with_improved_rendering(
            mesh, 
            texture, 
            has_tcoords
        )
                
        # 添加坐标轴
        if show_axes:
            try:
                self.plotter.add_axes(
                    line_width=2,
                    color='black',
                    x_color='red',
                    y_color='green',
                    z_color='blue'
                )
            except:
                self.plotter.add_axes()
            
        # 添加网格
        if show_grid:
            try:
                self.plotter.show_grid(
                    color='gray',
                    location='outer',
                    grid='back',
                    all_edges=False
                )
            except:
                self.plotter.show_grid()
            
        # 添加方向标志
        try:
            self.plotter.add_orientation_widget()
        except:
            pass
        
        # 设置相机位置（更好的初始视角）
        try:
            self.plotter.camera_position = [
                (1.5, 1.5, 1.5),  # 相机位置
                (0, 0, 0),         # 焦点
                (0, 0, 1)          # 上方向
            ]
        except:
            self.plotter.view_isometric()
        
        # 显示
        if self._use_background:
            self.plotter.show(auto_close=False)
        else:
            self.plotter.show()
            
    def _create_texture_from_image(self, image):
        """从图片创建纹理"""
        if isinstance(image, np.ndarray):
            if image.dtype == np.float32:
                image = (image * 255).clip(0, 255).astype(np.uint8)
            pil_image = Image.fromarray(image)
        else:
            pil_image = image
            
        return pv.numpy_to_texture(np.array(pil_image))
            
    def _check_has_texture_coords(self, mesh):
        """安全检查网格是否有纹理坐标"""
        has_tcoords = False
        try:
            # 方法1: 检查 point_data 中是否有 TCoords
            if hasattr(mesh, 'point_data') and mesh.point_data.has_array('TCoords'):
                has_tcoords = True
            # 方法2: 尝试访问 active_t_coords_name
            elif hasattr(mesh, 'active_t_coords_name'):
                active_name = mesh.active_t_coords_name
                if active_name is not None:
                    has_tcoords = True
        except:
            has_tcoords = False
            
        return has_tcoords
        
    def _add_mesh_with_improved_rendering(self, mesh, texture, has_tcoords):
        """
        使用改进的渲染设置添加网格
        """
        # 基本渲染参数
        render_kwargs = {
            'show_edges': False,
            'smooth_shading': True,
            'specular': 0.3,        # 高光强度
            'specular_power': 20,    # 高光锐度
            'ambient': 0.2,          # 环境光
            'diffuse': 0.8,          # 漫反射
        }
        
        # 如果有纹理
        if texture is not None and has_tcoords:
            self.plotter.add_mesh(
                mesh,
                texture=texture,
                **render_kwargs
            )
        elif has_tcoords:
            # 有纹理坐标但没有纹理图片
            self.plotter.add_mesh(
                mesh,
                cmap='viridis',
                **render_kwargs
            )
        else:
            # 没有纹理坐标，使用纯色
            self.plotter.add_mesh(
                mesh,
                color='lightblue',
                cmap='viridis',
                **render_kwargs
            )
            
    def close(self):
        """关闭预览窗口"""
        if self.plotter is not None:
            try:
                if hasattr(self.plotter, 'close'):
                    self.plotter.close()
            except:
                pass
            self.plotter = None
            
    def is_open(self):
        """
        检查窗口是否打开
        
        Returns:
            bool: 窗口是否打开
        """
        if self.plotter is None:
            return False
        if self._use_background and hasattr(self.plotter, 'is_open'):
            return self.plotter.is_open()
        return True
        
    def set_background_color(self, color):
        """
        设置背景颜色
        
        Args:
            color: 颜色值 (可以是RGB元组或颜色名称)
        """
        self.background_color = color
        if self.plotter is not None:
            try:
                self.plotter.set_background(color)
            except:
                pass
            
    def take_screenshot(self, file_path):
        """
        截取当前窗口截图
        
        Args:
            file_path: 保存路径
        """
        if self.plotter is not None:
            try:
                self.plotter.screenshot(file_path, transparent_background=False)
            except:
                try:
                    self.plotter.screenshot(file_path)
                except:
                    pass


class InteractivePreview:
    """交互式预览类（提供更丰富的交互功能）"""
    
    def __init__(self):
        """初始化交互式预览"""
        self.plotter = None
        self.callbacks = {}
        
    def create_plotter(self, title="3D交互式预览"):
        """
        创建绘图器
        
        Args:
            title: 窗口标题
            
        Returns:
            pyvista.Plotter: 绘图器对象
        """
        self.plotter = pv.Plotter(title=title)
        
        # 设置高级光照
        try:
            self.plotter.enable_anti_aliasing()
            self.plotter.enable_lightkit()
        except:
            pass
            
        return self.plotter
        
    def add_mesh_with_slider(self, mesh, param_name='smoothness', range_min=0, range_max=1, callback=None):
        """
        添加带滑动条控制的网格
        
        Args:
            mesh: 3D网格
            param_name: 参数名称
            range_min: 最小值
            range_max: 最大值
            callback: 回调函数
        """
        if self.plotter is None:
            self.create_plotter()
            
        # 添加网格
        actor = self.plotter.add_mesh(
            mesh,
            show_edges=False,
            smooth_shading=True,
            specular=0.3
        )
        
        # 定义滑动条回调
        def slider_callback(value):
            nonlocal actor
            if callback is not None:
                new_mesh = callback(value)
                if new_mesh is not None:
                    # 更新网格
                    self.plotter.remove_actor(actor)
                    new_actor = self.plotter.add_mesh(
                        new_mesh,
                        show_edges=False,
                        smooth_shading=True,
                        specular=0.3
                    )
                    # 替换actor引用
                    
                    actor = new_actor
                    
        # 添加滑动条
        try:
            self.plotter.add_slider_widget(
                slider_callback,
                [range_min, range_max],
                title=param_name,
                pointa=(0.1, 0.1),
                pointb=(0.9, 0.1)
            )
        except:
            pass
        
    def show(self):
        """显示预览窗口"""
        if self.plotter is not None:
            # 设置相机
            try:
                self.plotter.camera_position = [
                    (1.5, 1.5, 1.5),
                    (0, 0, 0),
                    (0, 0, 1)
                ]
            except:
                self.plotter.view_isometric()
                
            self.plotter.show()
