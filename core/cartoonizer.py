#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
卡通风格转换模块
使用轻量化CV技术实现图片卡通化，不依赖大型深度学习模型
"""

import numpy as np
import cv2
from PIL import Image


class Cartoonizer:
    """卡通风格转换器类"""
    
    def __init__(self):
        """初始化卡通转换器"""
        # 颜色风格预设
        self.color_styles = {
            'vibrant': {'saturation': 1.3, 'contrast': 1.1, 'brightness': 0},
            'pastel': {'saturation': 0.7, 'contrast': 0.9, 'brightness': 10},
            'warm': {'saturation': 1.2, 'contrast': 1.0, 'brightness': 5, 'color_shift': (10, 5, -5)},
            'cool': {'saturation': 1.1, 'contrast': 1.0, 'brightness': 0, 'color_shift': (-5, 0, 10)},
            'monochrome': {'saturation': 0.0, 'contrast': 1.2, 'brightness': 0}
        }
        
    def cartoonize(self, image, color_style='vibrant', saturation=1.0, edge_strength=1.0):
        """
        将图片转换为卡通风格
        
        Args:
            image: 输入图片 (numpy.ndarray 或 PIL.Image)
            color_style: 颜色风格 ('vibrant', 'pastel', 'warm', 'cool', 'monochrome')
            saturation: 饱和度调整 (0.0-2.0)
            edge_strength: 边缘强度 (0.0-2.0)
            
        Returns:
            numpy.ndarray: 卡通化后的图片
        """
        # 转换为numpy数组
        if isinstance(image, Image.Image):
            image = np.array(image)
            
        # 确保是3通道
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
            
        # 保存原始尺寸
        original_size = (image.shape[1], image.shape[0])
        
        # 1. 颜色量化 (减少颜色数量，模拟卡通效果)
        quantized = self._quantize_colors(image, n_colors=32)
        
        # 2. 边缘检测 (增强边缘，模拟卡通线条)
        edges = self._detect_edges(image, strength=edge_strength)
        
        # 3. 颜色风格调整
        styled = self._adjust_color_style(quantized, color_style, saturation)
        
        # 4. 融合边缘和颜色
        cartoon = self._blend_edges(styled, edges)
        
        # 5. 后处理优化
        cartoon = self._post_process(cartoon)
        
        return cartoon
        
    def _quantize_colors(self, image, n_colors=32):
        """
        颜色量化 - 使用K-Means聚类减少颜色数量
        
        Args:
            image: 输入图片
            n_colors: 目标颜色数量
            
        Returns:
            numpy.ndarray: 颜色量化后的图片
        """
        # 转换为LAB颜色空间以便更好的聚类
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB).astype(np.float32)
        
        # 重塑为2D数组
        pixels = lab.reshape(-1, 3)
        
        # 使用K-Means聚类
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        _, labels, centers = cv2.kmeans(pixels, n_colors, None, criteria, 5, cv2.KMEANS_PP_CENTERS)
        
        # 将每个像素替换为其聚类中心
        centers = centers.astype(np.uint8)
        quantized = centers[labels.flatten()]
        
        # 重塑回原始形状
        quantized = quantized.reshape(image.shape)
        
        # 转换回RGB颜色空间
        quantized = cv2.cvtColor(quantized, cv2.COLOR_LAB2RGB)
        
        return quantized
        
    def _detect_edges(self, image, strength=1.0):
        """
        边缘检测 - 模拟卡通风格的黑色轮廓
        
        Args:
            image: 输入图片
            strength: 边缘强度
            
        Returns:
            numpy.ndarray: 边缘掩膜
        """
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 应用高斯模糊减少噪声
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # 使用Canny边缘检测
        edges = cv2.Canny(blurred, 50, 150)
        
        # 调整边缘强度
        if strength != 1.0:
            edges = (edges.astype(np.float32) * strength).clip(0, 255).astype(np.uint8)
            
        # 膨胀边缘使其更明显
        kernel = np.ones((2, 2), np.uint8)
        edges = cv2.dilate(edges, kernel, iterations=1)
        
        # 反转边缘 (黑色边缘，白色背景)
        edges = cv2.bitwise_not(edges)
        
        return edges
        
    def _adjust_color_style(self, image, style, saturation=1.0):
        """
        调整颜色风格
        
        Args:
            image: 输入图片
            style: 颜色风格名称
            saturation: 额外的饱和度调整
            
        Returns:
            numpy.ndarray: 调整后的图片
        """
        # 获取风格参数
        style_params = self.color_styles.get(style, self.color_styles['vibrant'])
        
        # 转换为HSV颜色空间
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV).astype(np.float32)
        
        # 调整饱和度
        sat_factor = style_params['saturation'] * saturation
        hsv[:, :, 1] = (hsv[:, :, 1] * sat_factor).clip(0, 255)
        
        # 转换回RGB
        result = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
        
        # 调整对比度和亮度
        alpha = style_params['contrast']  # 对比度
        beta = style_params['brightness']  # 亮度
        result = cv2.convertScaleAbs(result, alpha=alpha, beta=beta)
        
        # 颜色偏移 (如果有)
        if 'color_shift' in style_params:
            shift = style_params['color_shift']
            result = result.astype(np.int16)
            result[:, :, 0] = (result[:, :, 0] + shift[0]).clip(0, 255)
            result[:, :, 1] = (result[:, :, 1] + shift[1]).clip(0, 255)
            result[:, :, 2] = (result[:, :, 2] + shift[2]).clip(0, 255)
            result = result.astype(np.uint8)
            
        return result
        
    def _blend_edges(self, color_image, edges):
        """
        融合颜色和边缘
        
        Args:
            color_image: 颜色图片
            edges: 边缘掩膜
            
        Returns:
            numpy.ndarray: 融合后的图片
        """
        # 确保边缘是3通道
        if len(edges.shape) == 2:
            edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
            
        # 简单的乘法融合
        result = cv2.bitwise_and(color_image, edges)
        
        return result
        
    def _post_process(self, image):
        """
        后处理优化
        
        Args:
            image: 输入图片
            
        Returns:
            numpy.ndarray: 优化后的图片
        """
        # 轻微的双边滤波平滑，保留边缘
        smoothed = cv2.bilateralFilter(image, 5, 50, 50)
        
        # 轻微增强对比度
        lab = cv2.cvtColor(smoothed, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)
        
        # 直方图均衡化增强亮度通道
        l = cv2.equalizeHist(l)
        
        # 合并通道
        lab = cv2.merge((l, a, b))
        result = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        
        return result
        
    def cartoonize_simple(self, image):
        """
        简单快速的卡通化方法 (备用方案)
        
        Args:
            image: 输入图片
            
        Returns:
            numpy.ndarray: 卡通化后的图片
        """
        if isinstance(image, Image.Image):
            image = np.array(image)
            
        # 转换为灰度
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # 中值滤波
        gray = cv2.medianBlur(gray, 5)
        
        # 边缘检测
        edges = cv2.adaptiveThreshold(
            gray, 255, 
            cv2.ADAPTIVE_THRESH_MEAN_C, 
            cv2.THRESH_BINARY, 9, 9
        )
        
        # 颜色量化
        color = cv2.bilateralFilter(image, 9, 300, 300)
        
        # 融合
        cartoon = cv2.bitwise_and(color, color, mask=edges)
        
        return cartoon
        
    def apply_effect(self, image, effect_type):
        """
        应用特定效果
        
        Args:
            image: 输入图片
            effect_type: 效果类型 ('cartoon', 'sketch', 'oil_paint')
            
        Returns:
            numpy.ndarray: 处理后的图片
        """
        if isinstance(image, Image.Image):
            image = np.array(image)
            
        if effect_type == 'cartoon':
            return self.cartoonize(image)
        elif effect_type == 'sketch':
            return self._sketch_effect(image)
        elif effect_type == 'oil_paint':
            return self._oil_paint_effect(image)
        else:
            return image
            
    def _sketch_effect(self, image):
        """
        素描效果
        
        Args:
            image: 输入图片
            
        Returns:
            numpy.ndarray: 素描效果图片
        """
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        inverted = cv2.bitwise_not(gray)
        blurred = cv2.GaussianBlur(inverted, (21, 21), 0)
        inverted_blur = cv2.bitwise_not(blurred)
        sketch = cv2.divide(gray, inverted_blur, scale=256.0)
        
        # 转换为3通道
        sketch = cv2.cvtColor(sketch, cv2.COLOR_GRAY2RGB)
        
        return sketch
        
    def _oil_paint_effect(self, image):
        """
        油画效果
        
        Args:
            image: 输入图片
            
        Returns:
            numpy.ndarray: 油画效果图片
        """
        # 使用OpenCV的油画滤镜
        oil_paint = cv2.ximgproc.oilPainting(image, 4, 1, cv2.COLOR_RGB2BGR)
        
        return oil_paint
