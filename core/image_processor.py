#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片处理器模块
负责图片的加载、预处理和后处理
"""

import os
import numpy as np
from PIL import Image
import cv2


class ImageProcessor:
    """图片处理器类"""
    
    def __init__(self, target_size=(512, 512)):
        """
        初始化图片处理器
        
        Args:
            target_size: 目标尺寸，默认为(512, 512)
        """
        self.target_size = target_size
        
    def load_image(self, file_path):
        """
        加载图片文件
        
        Args:
            file_path: 图片文件路径
            
        Returns:
            numpy.ndarray: 加载的图片数组
            
        Raises:
            FileNotFoundError: 如果文件不存在
            ValueError: 如果文件不是有效的图片格式
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"图片文件不存在: {file_path}")
            
        # 尝试使用PIL加载
        try:
            img = Image.open(file_path)
            # 转换为RGB模式
            if img.mode != 'RGB':
                img = img.convert('RGB')
            # 转换为numpy数组
            img_array = np.array(img)
            return img_array
        except Exception as e:
            # 尝试使用OpenCV加载
            try:
                img_array = cv2.imread(file_path)
                if img_array is None:
                    raise ValueError(f"无法加载图片文件: {file_path}")
                # 转换为RGB
                img_array = cv2.cvtColor(img_array, cv2.COLOR_BGR2RGB)
                return img_array
            except:
                raise ValueError(f"无法加载图片文件: {file_path}, 错误: {str(e)}")
                
    def preprocess(self, image, normalize=True):
        """
        图片预处理
        
        Args:
            image: 输入图片 (numpy.ndarray 或 PIL.Image)
            normalize: 是否归一化到 [0, 1] 范围
            
        Returns:
            numpy.ndarray: 预处理后的图片
        """
        # 转换为numpy数组
        if isinstance(image, Image.Image):
            image = np.array(image)
            
        # 确保是3通道
        if len(image.shape) == 2:
            # 灰度图转换为RGB
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:
            # RGBA转换为RGB
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
            
        # 调整尺寸
        if self.target_size:
            image = cv2.resize(image, self.target_size, interpolation=cv2.INTER_AREA)
            
        # 归一化
        if normalize:
            image = image.astype(np.float32) / 255.0
            
        return image
        
    def postprocess(self, image, denormalize=True):
        """
        图片后处理
        
        Args:
            image: 输入图片 (numpy.ndarray)
            denormalize: 是否反归一化到 [0, 255] 范围
            
        Returns:
            numpy.ndarray: 后处理后的图片
        """
        # 反归一化
        if denormalize and image.dtype == np.float32:
            image = (image * 255).clip(0, 255).astype(np.uint8)
            
        # 确保是3通道
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            
        return image
        
    def resize(self, image, size, keep_aspect_ratio=True):
        """
        调整图片尺寸
        
        Args:
            image: 输入图片
            size: 目标尺寸 (width, height)
            keep_aspect_ratio: 是否保持宽高比
            
        Returns:
            numpy.ndarray: 调整尺寸后的图片
        """
        if isinstance(image, Image.Image):
            image = np.array(image)
            
        if not keep_aspect_ratio:
            return cv2.resize(image, size, interpolation=cv2.INTER_AREA)
            
        # 保持宽高比
        h, w = image.shape[:2]
        target_w, target_h = size
        
        # 计算缩放比例
        scale = min(target_w / w, target_h / h)
        new_w = int(w * scale)
        new_h = int(h * scale)
        
        # 调整尺寸
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
        
        # 填充到目标尺寸
        result = np.zeros((target_h, target_w, 3), dtype=np.uint8)
        start_x = (target_w - new_w) // 2
        start_y = (target_h - new_h) // 2
        result[start_y:start_y+new_h, start_x:start_x+new_w] = resized
        
        return result
        
    def save_image(self, image, file_path):
        """
        保存图片
        
        Args:
            image: 输入图片 (numpy.ndarray 或 PIL.Image)
            file_path: 保存路径
        """
        if isinstance(image, np.ndarray):
            # 确保是8位无符号整数
            if image.dtype == np.float32:
                image = (image * 255).clip(0, 255).astype(np.uint8)
            # 转换为PIL图像
            image = Image.fromarray(image)
            
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # 保存
        image.save(file_path)
        
    def get_image_info(self, image):
        """
        获取图片信息
        
        Args:
            image: 输入图片
            
        Returns:
            dict: 图片信息字典
        """
        if isinstance(image, Image.Image):
            image = np.array(image)
            
        info = {
            'shape': image.shape,
            'height': image.shape[0] if len(image.shape) >= 2 else 0,
            'width': image.shape[1] if len(image.shape) >= 2 else 0,
            'channels': image.shape[2] if len(image.shape) >= 3 else 1,
            'dtype': str(image.dtype),
            'min': float(image.min()),
            'max': float(image.max()),
            'mean': float(image.mean())
        }
        
        return info
        
    def convert_to_pil(self, image):
        """
        转换为PIL图像
        
        Args:
            image: 输入图片 (numpy.ndarray)
            
        Returns:
            PIL.Image: PIL图像对象
        """
        if isinstance(image, np.ndarray):
            # 确保是8位无符号整数
            if image.dtype == np.float32:
                image = (image * 255).clip(0, 255).astype(np.uint8)
            return Image.fromarray(image)
        return image
        
    def convert_to_numpy(self, image):
        """
        转换为numpy数组
        
        Args:
            image: 输入图片 (PIL.Image)
            
        Returns:
            numpy.ndarray: numpy数组
        """
        if isinstance(image, Image.Image):
            return np.array(image)
        return image
