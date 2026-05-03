#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安装验证脚本
用于验证3D卡通摆件小工具的依赖是否正确安装
"""

import sys
import importlib.util


def check_module(module_name, package_name=None):
    """
    检查模块是否可用
    
    Args:
        module_name: 模块导入名
        package_name: 包安装名（可选）
        
    Returns:
        tuple: (是否可用, 版本号或错误信息)
    """
    if package_name is None:
        package_name = module_name
        
    try:
        spec = importlib.util.find_spec(module_name)
        if spec is None:
            return False, f"模块 {module_name} 未找到"
        
        module = importlib.import_module(module_name)
        version = getattr(module, '__version__', '未知')
        return True, version
        
    except ImportError as e:
        return False, f"导入错误: {str(e)}"
    except Exception as e:
        return False, f"错误: {str(e)}"


def main():
    """主函数"""
    print("=" * 60)
    print("3D卡通摆件小工具 - 依赖验证")
    print("=" * 60)
    print()
    
    # 核心依赖列表
    core_dependencies = [
        ('numpy', 'numpy'),
        ('cv2', 'opencv-python'),
        ('PIL', 'Pillow'),
        ('pyvista', 'pyvista'),
        ('vtk', 'vtk'),
    ]
    
    # 可选依赖列表
    optional_dependencies = [
        ('scipy', 'scipy'),
        ('skimage', 'scikit-image'),
        ('pyvistaqt', 'pyvistaqt'),
    ]
    
    # Python版本检查
    print(f"Python 版本: {sys.version}")
    print()
    
    # 检查核心依赖
    print("【核心依赖】")
    print("-" * 40)
    
    all_core_ok = True
    for module_name, package_name in core_dependencies:
        ok, info = check_module(module_name, package_name)
        status = "✓ 已安装" if ok else "✗ 缺失"
        print(f"{status} {package_name} ({module_name}): {info}")
        if not ok:
            all_core_ok = False
            
    print()
    
    # 检查可选依赖
    print("【可选依赖】")
    print("-" * 40)
    
    for module_name, package_name in optional_dependencies:
        ok, info = check_module(module_name, package_name)
        status = "✓ 已安装" if ok else "- 未安装"
        print(f"{status} {package_name} ({module_name}): {info}")
        
    print()
    
    # 检查项目模块
    print("【项目模块】")
    print("-" * 40)
    
    project_modules = [
        'core',
        'utils',
        'extensions',
    ]
    
    all_project_ok = True
    for module_name in project_modules:
        ok, info = check_module(module_name)
        status = "✓ 可用" if ok else "✗ 错误"
        print(f"{status} {module_name}: {info}")
        if not ok:
            all_project_ok = False
            
    print()
    
    # 总结
    print("=" * 60)
    print("验证结果总结")
    print("=" * 60)
    
    if all_core_ok and all_project_ok:
        print("\n✓ 所有核心依赖和项目模块已正确安装！")
        print("  可以运行 'python main.py' 启动程序。")
    else:
        print("\n✗ 存在未满足的依赖：")
        if not all_core_ok:
            print("  - 核心依赖缺失，请运行: pip install -r requirements.txt")
        if not all_project_ok:
            print("  - 项目模块有问题，请检查文件结构")
            
    print()
    print("提示：")
    print("  - 如果pyvista/vtk安装有问题，尝试: pip install vtk pyvista")
    print("  - 如果需要后台多窗口预览，安装: pip install pyvistaqt")
    print()


if __name__ == "__main__":
    main()
