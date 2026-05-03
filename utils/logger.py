#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志记录模块
负责应用程序的日志记录和管理
"""

import os
import sys
import logging
from datetime import datetime
from pathlib import Path


class Logger:
    """日志记录器类"""
    
    def __init__(self, name='Cartoon3D', log_level='INFO', log_dir=None):
        """
        初始化日志记录器
        
        Args:
            name: 日志记录器名称
            log_level: 日志级别 ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL')
            log_dir: 日志文件目录 (可选)
        """
        self.name = name
        self.log_level = self._get_level(log_level)
        
        # 创建日志记录器
        self.logger = logging.getLogger(name)
        self.logger.setLevel(self.log_level)
        
        # 避免重复添加处理器
        if not self.logger.handlers:
            # 创建格式器
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            
            # 添加控制台处理器
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(self.log_level)
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
            
            # 添加文件处理器 (如果指定了目录)
            if log_dir:
                self._add_file_handler(log_dir, formatter)
                
    def _get_level(self, level_str):
        """
        获取日志级别常量
        
        Args:
            level_str: 日志级别字符串
            
        Returns:
            logging级别常量
        """
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        return level_map.get(level_str.upper(), logging.INFO)
        
    def _add_file_handler(self, log_dir, formatter):
        """
        添加文件处理器
        
        Args:
            log_dir: 日志目录
            formatter: 格式器
        """
        try:
            log_path = Path(log_dir)
            log_path.mkdir(parents=True, exist_ok=True)
            
            # 按日期命名日志文件
            log_file = log_path / f"{datetime.now().strftime('%Y-%m-%d')}.log"
            
            file_handler = logging.FileHandler(
                log_file, 
                encoding='utf-8',
                mode='a'
            )
            file_handler.setLevel(self.log_level)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
            
        except Exception as e:
            self.logger.warning(f"无法创建日志文件: {str(e)}")
            
    def debug(self, message):
        """
        记录DEBUG级别日志
        
        Args:
            message: 日志消息
        """
        self.logger.debug(message)
        
    def info(self, message):
        """
        记录INFO级别日志
        
        Args:
            message: 日志消息
        """
        self.logger.info(message)
        
    def warning(self, message):
        """
        记录WARNING级别日志
        
        Args:
            message: 日志消息
        """
        self.logger.warning(message)
        
    def error(self, message):
        """
        记录ERROR级别日志
        
        Args:
            message: 日志消息
        """
        self.logger.error(message)
        
    def critical(self, message):
        """
        记录CRITICAL级别日志
        
        Args:
            message: 日志消息
        """
        self.logger.critical(message)
        
    def set_level(self, level_str):
        """
        设置日志级别
        
        Args:
            level_str: 日志级别字符串
        """
        self.log_level = self._get_level(level_str)
        self.logger.setLevel(self.log_level)
        
        # 更新所有处理器的级别
        for handler in self.logger.handlers:
            handler.setLevel(self.log_level)
            
    def get_logger(self):
        """
        获取底层logging.Logger对象
        
        Returns:
            logging.Logger: 日志记录器对象
        """
        return self.logger


# 创建默认日志记录器实例
_default_logger = None


def get_logger(name='Cartoon3D'):
    """
    获取默认日志记录器
    
    Args:
        name: 日志记录器名称
        
    Returns:
        Logger: 日志记录器实例
    """
    global _default_logger
    
    if _default_logger is None:
        _default_logger = Logger(name)
        
    return _default_logger


# 便捷函数
def debug(message):
    """便捷函数：记录DEBUG日志"""
    get_logger().debug(message)


def info(message):
    """便捷函数：记录INFO日志"""
    get_logger().info(message)


def warning(message):
    """便捷函数：记录WARNING日志"""
    get_logger().warning(message)


def error(message):
    """便捷函数：记录ERROR日志"""
    get_logger().error(message)


def critical(message):
    """便捷函数：记录CRITICAL日志"""
    get_logger().critical(message)
