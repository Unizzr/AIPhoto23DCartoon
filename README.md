# 3D卡通摆件小工具

一个轻量级的照片转3D卡通摆件工具，使用Python、PyVista和轻量化CV技术开发，纯本地运行，无需大型模型。

## ✨ 核心功能

### 📸 图片上传
- 支持上传人像、物品等常规照片
- 支持多种格式：JPG、PNG、BMP、GIF等
- 批量上传多张图片

### 🎨 AI卡通化
- 使用轻量化CV技术实现卡通风格转换
- 不依赖大型深度学习模型，纯本地运行
- 支持多种颜色风格：
  - **鲜艳 (Vibrant)**：色彩饱和度高，适合卡通风格
  - **柔和 (Pastel)**：低饱和度，柔和色调
  - **暖色 (Warm)**：偏红黄色调，温暖感觉
  - **冷色 (Cool)**：偏蓝绿色调，清爽感觉
  - **单色 (Monochrome)**：黑白效果

### 🎯 3D模型生成
- 基于卡通图自动生成带纹理贴图的3D模型
- 支持高度图生成，模拟立体效果
- 多种底座样式可选：
  - 圆形底座
  - 方形底座
  - 长方形底座
  - 心形底座
  - 星形底座

### 👀 实时预览
- 使用PyVista实现3D交互式预览
- 支持鼠标操作：
  - 旋转：左键拖动
  - 缩放：滚轮
  - 平移：中键拖动
- 显示坐标轴和网格辅助查看

### ⚙️ 参数调节
- **平滑度**：调整3D模型表面的平滑程度
- **尺寸比例**：调整模型的整体大小
- **配色方案**：选择不同的颜色风格
- **饱和度**：调整颜色的鲜艳程度
- **底座样式**：选择不同形状的底座
- **底座高度**：调整底座的高度

### 📤 模型导出
- 支持导出 **OBJ** 格式（带纹理）
- 支持导出 **STL** 格式（适合3D打印）
- 可直接用于3D打印软件

### 📦 批量处理
- 支持批量导入多张图片
- 一键批量生成3D卡通摆件
- 批量导出OBJ/STL格式

## 🛠️ 技术栈

- **Python 3.8+**：核心开发语言
- **OpenCV**：图片处理和卡通风格转换
- **PyVista**：3D模型生成和可视化
- **VTK**：底层3D渲染引擎
- **Pillow**：图片格式处理
- **NumPy**：数值计算
- **Tkinter**：GUI界面（Python内置）

## 📦 安装指南

### 环境要求
- Python 3.8 或更高版本
- pip 包管理器

### 步骤1：克隆或下载项目
```bash
# 如果使用git
git clone <repository-url>
cd cartoon3d-tool

# 或者直接下载并解压到目标文件夹
```

### 步骤2：创建虚拟环境（推荐）
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 步骤3：安装依赖
```bash
pip install -r requirements.txt
```

### 常见依赖安装问题

#### 1. PyVista/VTK安装问题
如果安装PyVista时遇到问题：
```bash
# 尝试单独安装VTK
pip install vtk
pip install pyvista

# 或者使用conda（如果使用Anaconda）
conda install -c conda-forge pyvista
```

#### 2. OpenCV安装问题
```bash
# 安装opencv-python
pip install opencv-python
pip install opencv-contrib-python  # 可选，包含更多功能
```

#### 3. Windows系统缺少Visual C++
如果提示缺少DLL文件：
- 安装 [Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe)

## 🚀 快速开始

### 启动程序
```bash
python main.py
```

### 使用流程

#### 单张图片处理
1. **上传图片**：点击"上传单张图片"按钮，选择一张照片
2. **卡通风格转换**：点击"卡通风格转换"按钮，将原图转为卡通风格
3. **参数调节**（可选）：在右侧面板调整平滑度、尺寸、配色等参数
4. **生成3D模型**：点击"生成3D模型"按钮
5. **实时预览**：点击"实时预览"查看3D效果
6. **导出模型**：点击"导出OBJ模型"或"导出STL模型"保存

#### 批量处理
1. **批量上传**：点击"批量上传图片"，选择多张图片
2. **参数设置**：在右侧面板设置好想要的参数
3. **批量导出**：点击"批量导出"，选择输出目录
4. **等待完成**：程序会自动处理所有图片并导出

## 📁 项目结构

```
cartoon3d-tool/
├── main.py                 # 主程序入口
├── requirements.txt        # 依赖列表
├── README.md              # 说明文档
├── core/                  # 核心模块
│   ├── __init__.py
│   ├── image_processor.py    # 图片处理器
│   ├── cartoonizer.py        # 卡通风格转换器
│   ├── model_generator.py    # 3D模型生成器
│   └── preview_window.py     # 3D预览窗口
├── utils/                 # 工具模块
│   ├── __init__.py
│   ├── config.py             # 配置管理
│   └── logger.py             # 日志记录
└── extensions/            # 扩展模块
    ├── __init__.py
    ├── base_extension.py     # 基础扩展接口
    ├── style_extensions.py   # 风格扩展
    │   ├── AnimeStyleExtension      # 动漫风格
    │   └── WatercolorStyleExtension # 水彩风格
    └── model_extensions.py   # 模型扩展
        ├── ReliefModelExtension    # 浮雕模型
        └── ExtrusionModelExtension # 挤出模型
```

## 🔧 核心模块说明

### ImageProcessor (图片处理器)
- 负责图片的加载、保存、预处理
- 支持多种图片格式
- 提供尺寸调整、格式转换等功能

### Cartoonizer (卡通风格转换器)
使用经典CV技术实现卡通效果，无需大型模型：
1. **颜色量化**：使用K-Means聚类减少颜色数量
2. **边缘检测**：使用Canny或Laplacian检测边缘
3. **风格调整**：调整饱和度、对比度、颜色偏移
4. **后处理**：双边滤波平滑，保留边缘

### ModelGenerator (3D模型生成器)
- 从图片生成高度图
- 创建带底座的3D网格
- 应用纹理贴图
- 支持多种底座形状

### PreviewWindow (3D预览窗口)
- 基于PyVista的交互式3D查看器
- 支持旋转、缩放、平移
- 可截图保存

## 🔌 扩展开发

本工具支持自定义扩展，你可以添加新的风格或模型生成方式。

### 创建新的风格扩展

1. 在 `extensions/` 目录下创建新文件，如 `my_style.py`

2. 继承 `BaseStyleExtension` 类：

```python
from extensions.style_extensions import BaseStyleExtension
import numpy as np
import cv2

class MyCustomStyle(BaseStyleExtension):
    name = "MyCustomStyle"
    version = "1.0.0"
    description = "我的自定义卡通风格"
    author = "Your Name"
    style_type = "custom"
    
    def __init__(self):
        super().__init__()
        self.set_config('my_param', 1.0)
        
    def initialize(self) -> bool:
        # 初始化代码（如加载模型）
        return True
        
    def apply_style(self, image: np.ndarray, **kwargs) -> np.ndarray:
        # 实现你的风格转换逻辑
        # image 是 RGB 格式的 numpy 数组
        # 返回处理后的图片
        
        # 示例：简单的反色效果
        return 255 - image
```

3. 在主程序中注册使用

### 创建新的模型扩展

类似地，你可以创建自定义的3D模型生成器：

```python
from extensions.model_extensions import BaseModelExtension
import numpy as np
import pyvista as pv

class MyCustomModel(BaseModelExtension):
    name = "MyCustomModel"
    version = "1.0.0"
    description = "我的自定义3D模型生成器"
    author = "Your Name"
    model_type = "custom"
    
    def initialize(self) -> bool:
        return True
        
    def generate_model(self, image: np.ndarray, **kwargs):
        # 实现你的模型生成逻辑
        # 返回 pyvista.PolyData 对象
        
        # 示例：创建一个简单的平面
        plane = pv.Plane(i_size=1.0, j_size=1.0)
        return plane
```

## 📝 配置说明

配置文件默认保存在用户目录下：
- Windows: `C:\Users\<用户名>\.cartoon3d\config.json`
- Linux/Mac: `~/.cartoon3d/config.json`

### 主要配置项

```json
{
    "app": {
        "theme": "clam",
        "language": "zh_CN",
        "auto_save": true
    },
    "image": {
        "target_size": [512, 512],
        "supported_formats": ["jpg", "jpeg", "png", "bmp", "gif"]
    },
    "cartoon": {
        "color_style": "vibrant",
        "saturation": 1.0,
        "edge_strength": 1.0,
        "n_colors": 32
    },
    "model": {
        "smoothness": 0.5,
        "size": 1.0,
        "base_style": "circle",
        "base_height": 0.2,
        "texture_resolution": 512
    },
    "export": {
        "default_format": "obj",
        "binary_stl": true,
        "include_texture": true
    },
    "preview": {
        "window_size": [800, 600],
        "background_color": "#eeeeee",
        "show_axes": true,
        "show_grid": true
    }
}
```

## ❓ 常见问题

### Q1: 程序启动失败，提示缺少模块？
**A:** 确保已安装所有依赖：
```bash
pip install -r requirements.txt
```
如果仍有问题，尝试单独安装失败的模块。

### Q2: 卡通效果不如预期？
**A:** 本工具使用轻量化CV技术，效果可能不如大型AI模型。你可以：
- 调整"饱和度"和"颜色风格"参数
- 尝试不同的图片（高对比度图片效果更好）
- 开发自定义风格扩展

### Q3: 3D预览窗口打不开？
**A:** 可能是VTK/PyVista安装问题：
```bash
pip uninstall vtk pyvista
pip install vtk pyvista
```
或者检查显卡驱动是否正常。

### Q4: 导出的STL模型没有颜色？
**A:** STL格式本身不支持颜色/纹理。如果需要带颜色的模型：
- 导出OBJ格式（支持纹理）
- 使用支持纹理的3D打印软件

### Q5: 批量处理很慢？
**A:** 批量处理时间取决于：
- 图片数量和大小
- 电脑性能
- 参数设置（高分辨率会更慢）

建议：
- 分批处理大量图片
- 适当降低 `texture_resolution` 配置

## 🐛 问题反馈

如果遇到问题：
1. 查看控制台输出的错误信息
2. 检查日志文件（用户目录下 `.cartoon3d/logs/`）
3. 确保依赖版本正确

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

**提示**：这是一个轻量化工具，适合快速原型和教育用途。如果需要更高质量的3D效果，建议结合专业的3D建模软件使用。
