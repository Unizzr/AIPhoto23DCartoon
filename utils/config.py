#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块
负责应用程序配置的加载、保存和管理
"""

import os
import json
from pathlib import Path


class Config:
    """配置管理类"""
    
    def __init__(self, config_file=None):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径 (可选)
        """
        # 默认配置文件路径
        if config_file is None:
            # 使用用户目录下的配置文件
            home_dir = Path.home()
            config_dir = home_dir / '.cartoon3d'
            config_dir.mkdir(exist_ok=True)
            self.config_file = config_dir / 'config.json'
        else:
            self.config_file = Path(config_file)
            
        # 默认配置
        self.default_config = {
            'app': {
                'theme': 'clam',
                'language': 'zh_CN',
                'auto_save': True
            },
            'image': {
                'target_size': [512, 512],
                'supported_formats': ['jpg', 'jpeg', 'png', 'bmp', 'gif']
            },
            'cartoon': {
                'color_style': 'vibrant',
                'saturation': 1.0,
                'edge_strength': 1.0,
                'n_colors': 32
            },
            'model': {
                'smoothness': 0.5,
                'size': 1.0,
                'thickness': 0.12,
                'edge_rounded': True,
                'base_style': 'circle',
                'base_height': 0.2,
                'texture_resolution': 512
            },
            'export': {
                'default_format': 'obj',
                'binary_stl': True,
                'include_texture': True
            },
            'preview': {
                'window_size': [800, 600],
                'background_color': '#eeeeee',
                'show_axes': True,
                'show_grid': True
            }
        }
        
        # 当前配置
        self._config = self.default_config.copy()
        
        # 加载配置文件
        self.load()
        
    def load(self):
        """
        从配置文件加载配置
        
        Returns:
            bool: 是否成功加载
        """
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # 合并配置 (保留默认值中不存在的键)
                    self._config = self._deep_merge(self.default_config, loaded_config)
                return True
            else:
                # 配置文件不存在，使用默认配置
                self.save()
                return True
        except Exception as e:
            print(f"加载配置文件失败: {str(e)}")
            # 使用默认配置
            self._config = self.default_config.copy()
            return False
            
    def save(self):
        """
        保存配置到文件
        
        Returns:
            bool: 是否成功保存
        """
        try:
            # 确保目录存在
            self.config_file.parent.mkdir(exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {str(e)}")
            return False
            
    def get(self, key, default=None):
        """
        获取配置值
        
        Args:
            key: 配置键 (支持点分隔符，如 'model.smoothness')
            default: 默认值 (如果键不存在)
            
        Returns:
            配置值或默认值
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
                
        return value
        
    def set(self, key, value):
        """
        设置配置值
        
        Args:
            key: 配置键 (支持点分隔符)
            value: 配置值
        """
        keys = key.split('.')
        config = self._config
        
        # 导航到最后一级
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
            
        # 设置值
        config[keys[-1]] = value
        
    def reset(self):
        """重置为默认配置"""
        self._config = self.default_config.copy()
        self.save()
        
    def _deep_merge(self, default, override):
        """
        深度合并两个字典
        
        Args:
            default: 默认字典
            override: 覆盖字典
            
        Returns:
            dict: 合并后的字典
        """
        result = default.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
                
        return result
        
    def get_all(self):
        """
        获取所有配置
        
        Returns:
            dict: 完整的配置字典
        """
        return self._config.copy()
        
    def update(self, config_dict):
        """
        批量更新配置
        
        Args:
            config_dict: 配置字典
        """
        self._config = self._deep_merge(self._config, config_dict)
