#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础扩展模块
定义扩展接口和扩展管理器
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import importlib
import os


class BaseExtension(ABC):
    """
    基础扩展抽象类
    所有自定义扩展都应该继承此类
    """
    
    # 扩展元数据
    name: str = "BaseExtension"
    version: str = "1.0.0"
    description: str = "基础扩展类"
    author: str = "Anonymous"
    
    def __init__(self):
        """初始化扩展"""
        self._enabled = True
        self._config: Dict[str, Any] = {}
        
    @abstractmethod
    def initialize(self) -> bool:
        """
        初始化扩展
        
        Returns:
            bool: 是否初始化成功
        """
        pass
        
    @abstractmethod
    def execute(self, *args, **kwargs) -> Any:
        """
        执行扩展功能
        
        Args:
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            Any: 执行结果
        """
        pass
        
    def cleanup(self) -> None:
        """清理扩展资源"""
        pass
        
    def get_config(self, key: str, default: Any = None) -> Any:
        """
        获取配置项
        
        Args:
            key: 配置键
            default: 默认值
            
        Returns:
            Any: 配置值
        """
        return self._config.get(key, default)
        
    def set_config(self, key: str, value: Any) -> None:
        """
        设置配置项
        
        Args:
            key: 配置键
            value: 配置值
        """
        self._config[key] = value
        
    @property
    def enabled(self) -> bool:
        """获取扩展是否启用"""
        return self._enabled
        
    @enabled.setter
    def enabled(self, value: bool) -> None:
        """设置扩展是否启用"""
        self._enabled = value
        
    def get_info(self) -> Dict[str, str]:
        """
        获取扩展信息
        
        Returns:
            Dict: 扩展信息字典
        """
        return {
            'name': self.name,
            'version': self.version,
            'description': self.description,
            'author': self.author,
            'enabled': self._enabled
        }


class ExtensionManager:
    """
    扩展管理器
    负责加载、管理和执行扩展
    """
    
    def __init__(self):
        """初始化扩展管理器"""
        self._extensions: Dict[str, BaseExtension] = {}
        self._extension_paths: List[str] = []
        
    def register_extension(self, extension: BaseExtension) -> bool:
        """
        注册扩展
        
        Args:
            extension: 扩展实例
            
        Returns:
            bool: 是否注册成功
        """
        try:
            if extension.initialize():
                self._extensions[extension.name] = extension
                return True
            return False
        except Exception as e:
            print(f"注册扩展 {extension.name} 失败: {str(e)}")
            return False
            
    def unregister_extension(self, name: str) -> bool:
        """
        注销扩展
        
        Args:
            name: 扩展名称
            
        Returns:
            bool: 是否注销成功
        """
        if name in self._extensions:
            try:
                self._extensions[name].cleanup()
            except:
                pass
            del self._extensions[name]
            return True
        return False
        
    def get_extension(self, name: str) -> Optional[BaseExtension]:
        """
        获取扩展
        
        Args:
            name: 扩展名称
            
        Returns:
            Optional[BaseExtension]: 扩展实例或None
        """
        return self._extensions.get(name)
        
    def list_extensions(self) -> List[Dict[str, str]]:
        """
        列出所有注册的扩展
        
        Returns:
            List[Dict]: 扩展信息列表
        """
        return [ext.get_info() for ext in self._extensions.values()]
        
    def execute_extension(self, name: str, *args, **kwargs) -> Any:
        """
        执行指定扩展
        
        Args:
            name: 扩展名称
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            Any: 执行结果
        """
        extension = self._extensions.get(name)
        if extension and extension.enabled:
            return extension.execute(*args, **kwargs)
        return None
        
    def load_from_directory(self, directory: str) -> int:
        """
        从目录加载扩展
        
        Args:
            directory: 扩展目录路径
            
        Returns:
            int: 成功加载的扩展数量
        """
        loaded_count = 0
        
        if not os.path.exists(directory):
            return loaded_count
            
        # 添加到搜索路径
        if directory not in self._extension_paths:
            self._extension_paths.append(directory)
            
        # 遍历目录中的Python文件
        for filename in os.listdir(directory):
            if filename.endswith('.py') and not filename.startswith('_'):
                module_name = filename[:-3]
                try:
                    # 动态导入模块
                    spec = importlib.util.spec_from_file_location(
                        module_name, 
                        os.path.join(directory, filename)
                    )
                    if spec and spec.loader:
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        
                        # 查找模块中的扩展类
                        for attr_name in dir(module):
                            attr = getattr(module, attr_name)
                            if (isinstance(attr, type) and 
                                issubclass(attr, BaseExtension) and 
                                attr != BaseExtension):
                                # 实例化并注册
                                extension = attr()
                                if self.register_extension(extension):
                                    loaded_count += 1
                                    
                except Exception as e:
                    print(f"加载扩展 {filename} 失败: {str(e)}")
                    
        return loaded_count
        
    def enable_extension(self, name: str) -> bool:
        """
        启用扩展
        
        Args:
            name: 扩展名称
            
        Returns:
            bool: 是否成功
        """
        if name in self._extensions:
            self._extensions[name].enabled = True
            return True
        return False
        
    def disable_extension(self, name: str) -> bool:
        """
        禁用扩展
        
        Args:
            name: 扩展名称
            
        Returns:
            bool: 是否成功
        """
        if name in self._extensions:
            self._extensions[name].enabled = False
            return True
        return False
        
    def cleanup_all(self) -> None:
        """清理所有扩展"""
        for extension in self._extensions.values():
            try:
                extension.cleanup()
            except:
                pass
        self._extensions.clear()


# 全局扩展管理器实例
_global_manager: Optional[ExtensionManager] = None


def get_global_manager() -> ExtensionManager:
    """
    获取全局扩展管理器
    
    Returns:
        ExtensionManager: 全局扩展管理器实例
    """
    global _global_manager
    if _global_manager is None:
        _global_manager = ExtensionManager()
    return _global_manager
