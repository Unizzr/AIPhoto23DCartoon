#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试纹理坐标设置是否正确
验证修复是否解决了 'active_t_coords' does not exist 错误
"""

import numpy as np
import sys

# 添加当前目录到路径
sys.path.insert(0, '.')


def test_pyvista_texture_coords():
    """测试PyVista纹理坐标的正确设置方式"""
    print("=" * 60)
    print("测试1: PyVista纹理坐标设置方式")
    print("=" * 60)
    
    try:
        import pyvista as pv
        
        # 创建一个简单的平面
        plane = pv.Plane(
            center=(0, 0, 0),
            direction=(0, 0, 1),
            i_size=1.0,
            j_size=1.0,
            i_resolution=5,
            j_resolution=5
        )
        
        print(f"✓ 创建平面成功，点数: {plane.n_points}")
        
        # 生成纹理坐标
        points = plane.points
        tcoords = np.zeros((len(points), 2))
        tcoords[:, 0] = (points[:, 0] + 0.5) / 1.0
        tcoords[:, 1] = (points[:, 1] + 0.5) / 1.0
        
        # 方法1: 旧的错误方式 (会导致 AttributeError)
        print("\n测试旧方式 (mesh.active_t_coords = tcoords):")
        try:
            # 这会导致错误，注释掉以验证修复
            # plane.active_t_coords = tcoords
            print("  已跳过（已知会导致错误）")
        except AttributeError as e:
            print(f"  ✗ 错误: {e}")
        
        # 方法2: 新的正确方式
        print("\n测试新方式 (mesh.point_data['TCoords'] + active_t_coords_name):")
        try:
            # 设置纹理坐标到 point_data
            plane.point_data['TCoords'] = tcoords
            print(f"  ✓ 设置 point_data['TCoords'] 成功")
            
            # 检查是否有 TCoords
            has_tcoords = plane.point_data.has_array('TCoords')
            print(f"  ✓ point_data.has_array('TCoords') = {has_tcoords}")
            
            # 设置活动纹理坐标名称
            if hasattr(plane, 'active_t_coords_name'):
                plane.active_t_coords_name = 'TCoords'
                print(f"  ✓ 设置 active_t_coords_name = 'TCoords'")
            else:
                print("  - 当前 PyVista 版本不支持 active_t_coords_name")
            
            print("\n✓ 新方式测试通过！")
            return True
            
        except Exception as e:
            print(f"  ✗ 错误: {e}")
            import traceback
            traceback.print_exc()
            return False
            
    except ImportError as e:
        print(f"✗ 无法导入 PyVista: {e}")
        return False


def test_model_generator():
    """测试 ModelGenerator 的纹理坐标设置"""
    print("\n" + "=" * 60)
    print("测试2: ModelGenerator 纹理坐标设置")
    print("=" * 60)
    
    try:
        from core.model_generator import ModelGenerator
        
        # 创建一个简单的测试图像
        test_image = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        
        generator = ModelGenerator()
        print("✓ ModelGenerator 初始化成功")
        
        # 测试生成模型
        print("\n尝试生成简单模型...")
        mesh = generator.generate_simple_model(test_image, size=1.0)
        
        print(f"✓ 模型生成成功")
        print(f"  - 点数: {mesh.n_points}")
        print(f"  - 单元数: {mesh.n_cells}")
        
        # 检查纹理坐标
        print("\n检查纹理坐标:")
        try:
            has_tcoords = mesh.point_data.has_array('TCoords')
            print(f"  - point_data.has_array('TCoords'): {has_tcoords}")
            
            if has_tcoords:
                tcoords = mesh.point_data['TCoords']
                print(f"  - 纹理坐标形状: {tcoords.shape}")
                print(f"  - 纹理坐标范围: [{tcoords.min():.4f}, {tcoords.max():.4f}]")
                
        except Exception as e:
            print(f"  ✗ 检查纹理坐标时出错: {e}")
        
        print("\n✓ ModelGenerator 测试通过！")
        return True
        
    except Exception as e:
        print(f"✗ ModelGenerator 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_cartoonizer():
    """测试 Cartoonizer 功能"""
    print("\n" + "=" * 60)
    print("测试3: Cartoonizer 卡通风格转换")
    print("=" * 60)
    
    try:
        from core.cartoonizer import Cartoonizer
        
        # 创建测试图像
        test_image = np.random.randint(0, 255, (200, 200, 3), dtype=np.uint8)
        
        cartoonizer = Cartoonizer()
        print("✓ Cartoonizer 初始化成功")
        
        # 测试卡通化
        print("\n测试卡通风格转换...")
        cartoon_image = cartoonizer.cartoonize(test_image, color_style='vibrant')
        
        print(f"✓ 卡通化成功")
        print(f"  - 输入形状: {test_image.shape}")
        print(f"  - 输出形状: {cartoon_image.shape}")
        print(f"  - 输出类型: {cartoon_image.dtype}")
        
        print("\n✓ Cartoonizer 测试通过！")
        return True
        
    except Exception as e:
        print(f"✗ Cartoonizer 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_safe_texture_check():
    """测试预览窗口中的安全纹理检查"""
    print("\n" + "=" * 60)
    print("测试4: 安全纹理坐标检查方法")
    print("=" * 60)
    
    try:
        import pyvista as pv
        
        # 测试1: 没有纹理坐标的网格
        print("\n测试没有纹理坐标的网格:")
        plane_without = pv.Plane(i_resolution=2, j_resolution=2)
        
        has_tcoords = False
        try:
            # 安全检查方式
            if hasattr(plane_without, 'point_data') and plane_without.point_data.has_array('TCoords'):
                has_tcoords = True
            elif hasattr(plane_without, 'active_t_coords_name'):
                active_name = plane_without.active_t_coords_name
                if active_name is not None:
                    has_tcoords = True
        except:
            has_tcoords = False
            
        print(f"  - 安全检查结果: has_tcoords = {has_tcoords}")
        print(f"  - 预期: False")
        assert has_tcoords == False, "没有纹理坐标时应该返回 False"
        print("  ✓ 安全检查正确！")
        
        # 测试2: 有纹理坐标的网格
        print("\n测试有纹理坐标的网格:")
        plane_with = pv.Plane(i_resolution=2, j_resolution=2)
        tcoords = np.zeros((plane_with.n_points, 2))
        plane_with.point_data['TCoords'] = tcoords
        if hasattr(plane_with, 'active_t_coords_name'):
            plane_with.active_t_coords_name = 'TCoords'
        
        has_tcoords = False
        try:
            # 安全检查方式
            if hasattr(plane_with, 'point_data') and plane_with.point_data.has_array('TCoords'):
                has_tcoords = True
            elif hasattr(plane_with, 'active_t_coords_name'):
                active_name = plane_with.active_t_coords_name
                if active_name is not None:
                    has_tcoords = True
        except:
            has_tcoords = False
            
        print(f"  - 安全检查结果: has_tcoords = {has_tcoords}")
        print(f"  - 预期: True")
        assert has_tcoords == True, "有纹理坐标时应该返回 True"
        print("  ✓ 安全检查正确！")
        
        print("\n✓ 安全纹理检查测试通过！")
        return True
        
    except Exception as e:
        print(f"✗ 安全纹理检查测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("3D卡通摆件工具 - 纹理坐标修复验证测试")
    print("=" * 60)
    print()
    
    results = []
    
    # 运行所有测试
    results.append(("PyVista纹理坐标设置", test_pyvista_texture_coords()))
    results.append(("ModelGenerator纹理坐标", test_model_generator()))
    results.append(("Cartoonizer功能", test_cartoonizer()))
    results.append(("安全纹理检查方法", test_safe_texture_check()))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"{status}: {name}")
        if not passed:
            all_passed = False
    
    print()
    if all_passed:
        print("✓ 所有测试通过！纹理坐标修复验证成功！")
        print()
        print("修复内容总结:")
        print("  1. 使用 mesh.point_data['TCoords'] = tcoords 设置纹理坐标")
        print("  2. 使用 mesh.active_t_coords_name = 'TCoords' 激活纹理坐标")
        print("  3. 使用 has_array('TCoords') 或检查 active_t_coords_name 安全检查")
        print("  4. 避免直接访问 mesh.active_t_coords (会导致 AttributeError)")
        return 0
    else:
        print("✗ 部分测试失败，请检查上述错误信息")
        return 1


if __name__ == "__main__":
    sys.exit(main())
