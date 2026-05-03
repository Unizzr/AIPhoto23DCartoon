#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
扩展模块包
提供可扩展的接口，用于添加新的卡通风格、3D模型生成器等
"""

from .base_extension import BaseExtension, ExtensionManager
from .style_extensions import BaseStyleExtension
from .model_extensions import BaseModelExtension

__all__ = ['BaseExtension', 'ExtensionManager', 'BaseStyleExtension', 'BaseModelExtension']
