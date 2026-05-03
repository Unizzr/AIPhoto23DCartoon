#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
3D预览窗口模块
使用PyVista实现交互式3D预览
"""

import numpy as np
import pyvista as pv
from typing import Optional, Any


class PreviewWindow:
    """3D预览窗口类"""
    
    def __init__(self, title="3D卡通摆件预览", size=(800, 600)):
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
        self.background_color = '#eeeeee'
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
        """创建绘图器"""
        if self._use_background and self._BackgroundPlotter:
            # 使用后台绘图器（支持多窗口）
            return self._BackgroundPlotter(
                title=self.title,
                window_size=self.size,
                auto_update=False
            )
        else:
            # 使用标准绘图器
            return pv.Plotter(
                title=self.title,
                window_size=self.size
            )
            
    def show(self, mesh, texture_image=None, show_axes=True, show_grid=True):
        """
        显示3D模型
        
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
        
        # 设置背景颜色
        self.plotter.set_background(self.background_color)
        
        # 准备纹理
        texture = None
        if texture_image is not None:
            from PIL import Image
            if isinstance(texture_image, np.ndarray):
                if texture_image.dtype == np.float32:
                    texture_image = (texture_image * 255).clip(0, 255).astype(np.uint8)
                pil_image = Image.fromarray(texture_image)
            else:
                pil_image = texture_image
            texture = pv.numpy_to_texture(np.array(pil_image))
            
        # 绘制网格
        if texture is not None:
            self.plotter.add_mesh(
                mesh,
                texture=texture,
                show_edges=False,
                smooth_shading=True
            )
        else:
            # 安全检查网格是否有纹理坐标
            # 使用 has_array 检查，而不是直接访问 active_t_coords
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
                # 如果任何检查失败，假设没有纹理坐标
                has_tcoords = False
                
            if has_tcoords:
                self.plotter.add_mesh(
                    mesh,
                    show_edges=False,
                    smooth_shading=True
                )
            else:
                # 使用颜色映射
                self.plotter.add_mesh(
                    mesh,
                    cmap='viridis',
                    show_edges=False,
                    smooth_shading=True,
                    color='lightblue'
                )
                
        # 添加坐标轴
        if show_axes:
            self.plotter.add_axes()
            
        # 添加网格
        if show_grid:
            self.plotter.show_grid()
            
        # 添加方向标志
        try:
            self.plotter.add_orientation_widget()
        except:
            pass  # 如果不支持则跳过
        
        # 设置相机位置
        self.plotter.view_isometric()
        
        # 显示
        if self._use_background:
            self.plotter.show(auto_close=False)
        else:
            self.plotter.show()
            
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
        return True  # 标准模式下假设是打开的
        
    def update_mesh(self, mesh):
        """
        更新显示的网格
        
        Args:
            mesh: 新的3D网格
        """
        if self.plotter is not None and self.plotter.is_open():
            self.current_mesh = mesh
            self.show(mesh)
            
    def set_background_color(self, color):
        """
        设置背景颜色
        
        Args:
            color: 颜色值 (可以是RGB元组或颜色名称)
        """
        self.background_color = color
        if self.plotter is not None and self.plotter.is_open():
            self.plotter.set_background(color)
            
    def take_screenshot(self, file_path):
        """
        截取当前窗口截图
        
        Args:
            file_path: 保存路径
        """
        if self.plotter is not None and self.plotter.is_open():
            self.plotter.screenshot(file_path)
            
    def add_annotation(self, text, position='upper_left', font_size=12):
        """
        添加文字注释
        
        Args:
            text: 注释文字
            position: 位置 ('upper_left', 'upper_right', 'lower_left', 'lower_right')
            font_size: 字体大小
        """
        if self.plotter is not None and self.plotter.is_open():
            self.plotter.add_text(
                text,
                position=position,
                font_size=font_size,
                color='black'
            )


class InteractivePreview:
    """交互式预览类 (提供更丰富的交互功能)"""
    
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
        actor = self.plotter.add_mesh(mesh)
        
        # 定义滑动条回调
        def slider_callback(value):
            nonlocal actor
            if callback is not None:
                new_mesh = callback(value)
                if new_mesh is not None:
                    # 更新网格
                    self.plotter.remove_actor(actor)
                    new_actor = self.plotter.add_mesh(new_mesh)
                    # 替换actor引用
                    actor = new_actor
                    
        # 添加滑动条
        self.plotter.add_slider_widget(
            slider_callback,
            [range_min, range_max],
            title=param_name,
            pointa=(0.1, 0.1),
            pointb=(0.9, 0.1)
        )
        
    def add_color_selector(self, callback):
        """
        添加颜色选择器
        
        Args:
            callback: 颜色选择回调函数
        """
        if self.plotter is None:
            self.create_plotter()
            
        # 这里可以添加自定义颜色选择逻辑
        # 简化版：添加预设颜色按钮
        pass
        
    def show(self):
        """显示预览窗口"""
        if self.plotter is not None:
            self.plotter.show()
