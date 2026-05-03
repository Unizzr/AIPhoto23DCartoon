#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
风格扩展模块
定义卡通风格扩展接口
"""

from abc import abstractmethod
from typing import Dict, Any, Optional
import numpy as np
from PIL import Image

from .base_extension import BaseExtension


class BaseStyleExtension(BaseExtension):
    """
    基础风格扩展类
    所有自定义卡通风格都应该继承此类
    """
    
    # 风格类型标识
    style_type: str = "custom"
    
    @abstractmethod
    def apply_style(self, image: np.ndarray, **kwargs) -> np.ndarray:
        """
        应用风格到图片
        
        Args:
            image: 输入图片 (numpy.ndarray)
            **kwargs: 额外参数
            
        Returns:
            np.ndarray: 风格化后的图片
        """
        pass
        
    def execute(self, *args, **kwargs) -> Optional[np.ndarray]:
        """
        执行扩展功能
        
        Args:
            *args: 位置参数，第一个参数应该是图片
            **kwargs: 关键字参数
            
        Returns:
            Optional[np.ndarray]: 处理后的图片或None
        """
        if not args:
            return None
            
        image = args[0]
        
        # 转换为numpy数组
        if isinstance(image, Image.Image):
            image = np.array(image)
            
        return self.apply_style(image, **kwargs)


class AnimeStyleExtension(BaseStyleExtension):
    """
    动漫风格扩展
    提供更强烈的动漫风格效果
    """
    
    name = "AnimeStyle"
    version = "1.0.0"
    description = "动漫风格扩展 - 提供更强烈的动漫风格效果"
    author = "Cartoon3D Team"
    style_type = "anime"
    
    def __init__(self):
        """初始化动漫风格扩展"""
        super().__init__()
        self.set_config('edge_strength', 1.5)
        self.set_config('color_quantization', 16)
        self.set_config('smoothness', 0.3)
        
    def initialize(self) -> bool:
        """初始化扩展"""
        # 这里可以加载预训练模型或配置
        return True
        
    def apply_style(self, image: np.ndarray, **kwargs) -> np.ndarray:
        """
        应用动漫风格
        
        Args:
            image: 输入图片
            
        Returns:
            np.ndarray: 动漫风格图片
        """
        import cv2
        
        # 获取参数
        edge_strength = kwargs.get('edge_strength', self.get_config('edge_strength'))
        n_colors = kwargs.get('n_colors', self.get_config('color_quantization'))
        
        # 确保是3通道
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
            
        # 1. 颜色量化 (更激进的量化)
        quantized = self._quantize_colors(image, n_colors)
        
        # 2. 强边缘检测
        edges = self._detect_strong_edges(image, edge_strength)
        
        # 3. 颜色增强 (更鲜艳的颜色)
        enhanced = self._enhance_anime_colors(quantized)
        
        # 4. 融合
        result = cv2.bitwise_and(enhanced, edges)
        
        # 5. 后处理
        result = self._post_process_anime(result)
        
        return result
        
    def _quantize_colors(self, image, n_colors):
        """颜色量化"""
        import cv2
        
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB).astype(np.float32)
        pixels = lab.reshape(-1, 3)
        
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
        _, labels, centers = cv2.kmeans(pixels, n_colors, None, criteria, 10, cv2.KMEANS_PP_CENTERS)
        
        centers = centers.astype(np.uint8)
        quantized = centers[labels.flatten()]
        quantized = quantized.reshape(image.shape)
        
        return cv2.cvtColor(quantized, cv2.COLOR_LAB2RGB)
        
    def _detect_strong_edges(self, image, strength):
        """强边缘检测"""
        import cv2
        
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # 使用Laplacian检测边缘
        edges = cv2.Laplacian(blurred, cv2.CV_8U, ksize=5)
        
        # 调整强度
        edges = (edges.astype(np.float32) * strength).clip(0, 255).astype(np.uint8)
        
        # 二值化
        _, edges = cv2.threshold(edges, 30, 255, cv2.THRESH_BINARY)
        
        # 反转
        edges = cv2.bitwise_not(edges)
        
        # 转换为3通道
        edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
        
        return edges
        
    def _enhance_anime_colors(self, image):
        """增强动漫风格颜色"""
        import cv2
        
        # 转换为HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV).astype(np.float32)
        
        # 增强饱和度
        hsv[:, :, 1] = hsv[:, :, 1] * 1.5
        hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
        
        # 增强亮度
        hsv[:, :, 2] = hsv[:, :, 2] * 1.1
        hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)
        
        # 转换回RGB
        result = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
        
        return result
        
    def _post_process_anime(self, image):
        """动漫风格后处理"""
        import cv2
        
        # 轻微平滑
        smoothed = cv2.bilateralFilter(image, 3, 30, 30)
        
        # 对比度增强
        lab = cv2.cvtColor(smoothed, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)
        
        # 应用CLAHE
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        
        lab = cv2.merge((l, a, b))
        result = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        
        return result


class WatercolorStyleExtension(BaseStyleExtension):
    """
    水彩风格扩展
    提供水彩画风格效果
    """
    
    name = "WatercolorStyle"
    version = "1.0.0"
    description = "水彩风格扩展 - 提供水彩画风格效果"
    author = "Cartoon3D Team"
    style_type = "watercolor"
    
    def __init__(self):
        """初始化水彩风格扩展"""
        super().__init__()
        self.set_config('blur_strength', 5)
        self.set_config('edge_sensitivity', 0.5)
        
    def initialize(self) -> bool:
        """初始化扩展"""
        return True
        
    def apply_style(self, image: np.ndarray, **kwargs) -> np.ndarray:
        """
        应用水彩风格
        
        Args:
            image: 输入图片
            
        Returns:
            np.ndarray: 水彩风格图片
        """
        import cv2
        
        blur_strength = kwargs.get('blur_strength', self.get_config('blur_strength'))
        
        # 确保是3通道
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
            
        # 1. 均值偏移滤波 (模拟水彩效果)
        blurred = cv2.pyrMeanShiftFiltering(image, 20, 40)
        
        # 2. 边缘检测
        gray = cv2.cvtColor(blurred, cv2.COLOR_RGB2GRAY)
        edges = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_MEAN_C,
            cv2.THRESH_BINARY,
            9, 2
        )
        edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
        
        # 3. 融合
        result = cv2.bitwise_and(blurred, edges)
        
        # 4. 颜色柔和化
        result = self._soften_colors(result)
        
        return result
        
    def _soften_colors(self, image):
        """柔和化颜色"""
        import cv2
        
        # 轻微高斯模糊
        blurred = cv2.GaussianBlur(image, (3, 3), 0)
        
        # 降低饱和度
        hsv = cv2.cvtColor(blurred, cv2.COLOR_RGB2HSV).astype(np.float32)
        hsv[:, :, 1] = hsv[:, :, 1] * 0.85
        hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
        
        result = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
        
        return result


# 可用风格列表
AVAILABLE_STYLES = {
    'anime': AnimeStyleExtension,
    'watercolor': WatercolorStyleExtension
}
